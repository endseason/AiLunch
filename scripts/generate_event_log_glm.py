#!/usr/bin/env python3
"""Generate an event log from a screen recording with a vision model.

Supports OpenAI-compatible providers via API_KEY, BASE_URL, and VISION_MODEL.
The older GLM_* variables are still supported for compatibility.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


DEFAULT_BASE_URL = "https://open.bigmodel.cn/api/paas/v4"


def load_env(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def run_json(command: list[str]) -> dict[str, Any]:
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def video_duration(video: Path) -> float:
    data = run_json(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(video),
        ]
    )
    return float(data["format"]["duration"])


def timestamp(seconds: float) -> str:
    total = int(round(seconds))
    minutes, sec = divmod(total, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02d}:{minutes:02d}:{sec:02d}"


def sample_times(duration: float, interval: float, max_frames: int) -> list[float]:
    times: list[float] = []
    current = 0.0
    while current < duration and len(times) < max_frames:
        times.append(round(current, 2))
        current += interval
    if duration > 1 and (not times or times[-1] < duration - 2) and len(times) < max_frames:
        times.append(round(max(0, duration - 1), 2))
    return times


def extract_frame(video: Path, seconds: float, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-ss",
            timestamp(seconds),
            "-i",
            str(video),
            "-frames:v",
            "1",
            "-q:v",
            "3",
            str(out),
        ],
        check=True,
    )


def encode_image(path: Path) -> str:
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{data}"


def build_prompt(duration: float) -> str:
    return f"""
你是 AI Launch Demo 半自动剪辑工具的 Step A：视频理解模块。

下面是一段产品录屏的抽帧序列，每张图前都有时间戳。请把录屏切分为带时间戳的事件日志 JSON。

重要要求：
- 只输出 JSON，不要 markdown，不要解释。
- 事件边界按“观众理解到的新动作/新状态”划分，不要逐点击流水账。
- 如果连续画面变化不大，合并成一个事件。
- 必须使用这些事件类型之一：
  context_setup, user_action, text_input, wait_loading, result_reveal, navigation, error_recovery, comparison, final_state, other
- 对 launch demo 有价值的首次结果、地图/路线/列表生成、完成态标为 high。
- 登录、空白等待、无关导航如果出现，标为 low 或省略。
- 时间戳可以根据抽帧近似估计，但必须在 0 到 {duration:.1f} 秒之间。
- 如果有明确值得放大的区域，填 ui_region；坐标按原始画面近似估计即可。

输出格式：
{{
  "source_video": "demo.mov",
  "video_duration_sec": {duration:.1f},
  "events": [
    {{
      "event_id": "evt_001",
      "timestamp_start": 0.0,
      "timestamp_end": 3.0,
      "type": "context_setup",
      "description": "简洁描述屏幕上发生了什么",
      "ui_region": {{"x": 0, "y": 0, "w": 1490, "h": 720}},
      "significance": "medium"
    }}
  ]
}}
""".strip()


def build_content(frame_paths: list[tuple[float, Path]], duration: float) -> list[dict[str, Any]]:
    content: list[dict[str, Any]] = [{"type": "text", "text": build_prompt(duration)}]
    for seconds, path in frame_paths:
        content.append({"type": "text", "text": f"timestamp={seconds:.1f}s"})
        content.append({"type": "image_url", "image_url": {"url": encode_image(path)}})
    return content


def extract_json(text: str) -> dict[str, Any]:
    stripped = text.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        stripped = "\n".join(lines).strip()

    start = stripped.find("{")
    end = stripped.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError(f"No JSON object found in model output: {text[:500]}")
    return json.loads(stripped[start : end + 1])


def call_vision_model(model: str, content: list[dict[str, Any]], max_tokens: int) -> dict[str, Any]:
    api_key = os.environ.get("API_KEY") or os.environ.get("GLM_API_KEY")
    if not api_key:
        raise RuntimeError("Missing API_KEY or GLM_API_KEY in environment or .env")

    base_url = os.environ.get("BASE_URL") or os.environ.get("GLM_BASE_URL", DEFAULT_BASE_URL)
    base_url = base_url.rstrip("/")
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": content}],
        "temperature": 0,
        "max_tokens": max_tokens,
    }
    if model.lower().startswith("glm-"):
        payload["thinking"] = {"type": "disabled"}
    request = urllib.request.Request(
        base_url + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + api_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        body = response.read().decode("utf-8")
    data = json.loads(body)
    message = data["choices"][0]["message"]
    return extract_json(message.get("content", ""))


def write_json(data: dict[str, Any], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate event_log JSON with an OpenAI-compatible VLM.")
    parser.add_argument("video", type=Path)
    parser.add_argument("--output", "-o", type=Path, required=True)
    parser.add_argument(
        "--model",
        default=os.environ.get("VISION_MODEL") or os.environ.get("GLM_VISION_MODEL", "glm-4.6v-flash"),
    )
    parser.add_argument("--fallback-model", default=os.environ.get("FALLBACK_VISION_MODEL", "glm-4.6v"))
    parser.add_argument("--interval", type=float, default=2.0)
    parser.add_argument("--max-frames", type=int, default=24)
    parser.add_argument("--max-tokens", type=int, default=4096)
    parser.add_argument("--keep-frames", type=Path)
    parser.add_argument("--env", type=Path, default=Path(".env"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    load_env(args.env)

    duration = video_duration(args.video)
    times = sample_times(duration, args.interval, args.max_frames)

    if args.keep_frames:
        frames_dir = args.keep_frames
        frames_dir.mkdir(parents=True, exist_ok=True)
        cleanup = None
    else:
        cleanup = tempfile.TemporaryDirectory(prefix="ailunch_frames_")
        frames_dir = Path(cleanup.name)

    frame_paths: list[tuple[float, Path]] = []
    for seconds in times:
        frame_path = frames_dir / f"frame_{seconds:06.2f}s.jpg"
        extract_frame(args.video, seconds, frame_path)
        frame_paths.append((seconds, frame_path))

    content = build_content(frame_paths, duration)
    try:
        event_log = call_vision_model(args.model, content, args.max_tokens)
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8")
        if error.code == 429 and args.fallback_model and args.fallback_model != args.model:
            print(
                f"{args.model} returned 429, retrying with {args.fallback_model}",
                file=sys.stderr,
            )
            event_log = call_vision_model(args.fallback_model, content, args.max_tokens)
        else:
            raise RuntimeError(f"Vision model HTTP {error.code}: {body}") from error

    write_json(event_log, args.output)
    print(args.output)

    if cleanup is not None:
        cleanup.cleanup()


if __name__ == "__main__":
    main()
