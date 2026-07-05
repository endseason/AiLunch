#!/usr/bin/env python3
"""Generate launch-demo candidate clips from a long product recording."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
from pathlib import Path
from typing import Any

from generate_event_log_glm import (
    call_vision_model,
    encode_image,
    extract_frame,
    load_env,
    sample_times,
    video_duration,
)


def build_prompt(duration: float, product_description: str, value_focus: str) -> str:
    return f"""
你是 AI Launch Demo Cutter 的核心片段选择模块。

用户上传的是一段较长、较杂的完整产品录屏。你的任务不是剪辑成片，而是粗筛全片，找出 2-4 个最适合继续做 Launch Demo 的候选核心片段。

产品说明：
{product_description or "用户没有填写"}

用户最想让观众记住：
{value_focus or "用户没有填写"}

请重点识别这些画面状态：
- 登录
- 设置
- 输入
- 点击
- 等待
- 结果出现
- 结果证明
- 无关浏览

选择标准：
- 最优先选择“输入需求 → 点击生成 → 结果出现”的完整闭环。
- 次优先选择能证明结果可用的片段，例如列表、地图、可视化、导出、完成态。
- 登录、账号设置、无关浏览、长时间等待通常不适合做主 Demo。
- 候选片段建议 12-45 秒；如果完整闭环更长，可以裁成最有价值的一段。
- 时间戳可以根据抽帧近似估计，但必须在 0 到 {duration:.1f} 秒之间。
- score 为 0-100，越适合作为 Launch Demo 核心片段分数越高。

只输出 JSON，不要 markdown，不要解释。输出格式：
{{
  "raw_video_duration_sec": {duration:.1f},
  "candidate_clips": [
    {{
      "clip_id": "clip_001",
      "start": 18.0,
      "end": 52.0,
      "title": "输入需求到结果出现",
      "summary": "输入需求 → 点击生成 → 结果出现",
      "recommendation": "最适合做主 Demo",
      "use_case": "main_demo",
      "score": 92
    }}
  ],
  "selected_clip_id": "clip_001",
  "manual_adjustment": null
}}
""".strip()


def normalize_clip(raw: dict[str, Any], index: int, duration: float) -> dict[str, Any]:
    start = max(0.0, float(raw.get("start", 0)))
    end = min(duration, float(raw.get("end", start + 20)))
    if end <= start:
        end = min(duration, start + 12)
    if end <= start:
        start = max(0.0, duration - 12)
        end = duration

    score = int(float(raw.get("score", max(60, 95 - index * 8))))
    score = max(0, min(100, score))
    return {
        "clip_id": str(raw.get("clip_id") or f"clip_{index + 1:03d}"),
        "start": round(start, 2),
        "end": round(end, 2),
        "title": str(raw.get("title") or f"候选片段 {index + 1}"),
        "summary": str(raw.get("summary") or raw.get("description") or "产品关键操作片段"),
        "recommendation": str(raw.get("recommendation") or "适合作为 Launch Demo 候选片段"),
        "use_case": str(raw.get("use_case") or "main_demo"),
        "score": score,
    }


def heuristic_selection(duration: float) -> dict[str, Any]:
    windows = []
    if duration <= 45:
        windows.append((0.0, duration, "完整录屏", "完整录屏较短，可直接作为核心 Demo"))
    else:
        windows.extend(
            [
                (duration * 0.12, min(duration * 0.12 + 34, duration), "前段核心操作", "通常包含输入需求和首次触发"),
                (duration * 0.36, min(duration * 0.36 + 32, duration), "中段结果出现", "通常更可能出现生成结果或关键状态"),
                (duration * 0.62, min(duration * 0.62 + 28, duration), "后段结果证明", "适合作为结果证明或细节展示"),
            ]
        )

    clips = []
    for index, (start, end, title, recommendation) in enumerate(windows[:4]):
        clips.append(
            normalize_clip(
                {
                    "clip_id": f"clip_{index + 1:03d}",
                    "start": start,
                    "end": end,
                    "title": title,
                    "summary": "粗略候选片段",
                    "recommendation": recommendation,
                    "use_case": "main_demo" if index == 0 else "proof",
                    "score": 78 - index * 8,
                },
                index,
                duration,
            )
        )
    return {
        "raw_video_duration_sec": round(duration, 2),
        "candidate_clips": clips,
        "selected_clip_id": clips[0]["clip_id"] if clips else "",
        "manual_adjustment": None,
    }


def normalize_selection(data: dict[str, Any], duration: float) -> dict[str, Any]:
    raw_clips = data.get("candidate_clips")
    if not isinstance(raw_clips, list) or not raw_clips:
        return heuristic_selection(duration)

    clips = [normalize_clip(clip, index, duration) for index, clip in enumerate(raw_clips[:4])]
    clips.sort(key=lambda clip: clip["score"], reverse=True)
    selected = str(data.get("selected_clip_id") or clips[0]["clip_id"])
    if selected not in {clip["clip_id"] for clip in clips}:
        selected = clips[0]["clip_id"]
    return {
        "raw_video_duration_sec": round(duration, 2),
        "candidate_clips": clips,
        "selected_clip_id": selected,
        "manual_adjustment": data.get("manual_adjustment") if isinstance(data.get("manual_adjustment"), dict) else None,
    }


def write_json(data: dict[str, Any], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate core clip candidates from a long recording.")
    parser.add_argument("video", type=Path)
    parser.add_argument("--output", "-o", type=Path, required=True)
    parser.add_argument("--product-description", default="")
    parser.add_argument("--value-focus", default="")
    parser.add_argument("--model", default=os.environ.get("VISION_MODEL") or os.environ.get("GLM_VISION_MODEL", "glm-4.6v-flash"))
    parser.add_argument("--fallback-model", default=os.environ.get("FALLBACK_VISION_MODEL", "glm-4.6v"))
    parser.add_argument("--interval", type=float, default=6.0)
    parser.add_argument("--max-frames", type=int, default=32)
    parser.add_argument("--max-tokens", type=int, default=2048)
    parser.add_argument("--keep-frames", type=Path)
    parser.add_argument("--env", type=Path, default=Path(".env"))
    parser.add_argument("--allow-heuristic", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    load_env(args.env)
    duration = video_duration(args.video)
    times = sample_times(duration, args.interval, args.max_frames)

    frames_dir = args.keep_frames
    if frames_dir:
        frames_dir.mkdir(parents=True, exist_ok=True)
    else:
        frames_dir = args.output.parent / "coarse_frames"
        frames_dir.mkdir(parents=True, exist_ok=True)

    frame_paths = []
    for seconds in times:
        frame_path = frames_dir / f"frame_{seconds:06.2f}s.jpg"
        extract_frame(args.video, seconds, frame_path)
        frame_paths.append((seconds, frame_path))

    content = [{"type": "text", "text": build_prompt(duration, args.product_description, args.value_focus)}]
    for seconds, path in frame_paths:
        content.append({"type": "text", "text": f"timestamp={seconds:.1f}s"})
        content.append({"type": "image_url", "image_url": {"url": encode_image(path)}})

    try:
        selection = call_vision_model(args.model, content, args.max_tokens)
    except (RuntimeError, urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError) as error:
        if not args.allow_heuristic:
            raise
        print(f"coarse VLM failed, using heuristic candidates: {error}", file=sys.stderr)
        selection = heuristic_selection(duration)

    normalized = normalize_selection(selection, duration)
    write_json(normalized, args.output)
    print(args.output)


if __name__ == "__main__":
    main()
