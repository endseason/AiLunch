#!/usr/bin/env python3
"""Generate V2 Edit Decision with a text LLM.

This is the intended Step C implementation. Keep `generate_decision.py` as a
deterministic baseline for comparison.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


DEFAULT_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
DEFAULT_MODEL = "qwen-plus"


def load_env(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_text(path: Path | None) -> str:
    if path is None:
        return ""
    return path.read_text(encoding="utf-8")


def write_json(data: dict[str, Any], path: Path | None) -> None:
    text = json.dumps(data, ensure_ascii=False, indent=2)
    if path is None:
        print(text)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="utf-8")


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


def build_prompt(event_log: dict[str, Any], director_brief: dict[str, Any], rules: str) -> str:
    return f"""
你是 AI Launch Demo Cutter 的 Step C：Edit Decision（剪辑决策层）。

Step A 已经回答“发生了什么”。
Step B 已经回答“什么值得证明”。
你的任务是回答：如何展示它？

请输出 edit_decision.json，字段必须匹配：
- timeline: segment[]
- estimated_total_duration_sec

每个 segment 必须包含：
- segment_id
- source_event
- narrative_role
- trim
- duration
- emphasis
- subtitle
- rationale

严格要求：
1. 只输出 JSON，不要 markdown，不要解释。
2. source_event 必须来自 event_log 中真实存在的 event_id。
3. 不要为了完整性保留所有事件；必须尊重 director_brief.ignore_points。
4. 优先使用 director_brief.highlight_events，但可以加入少量 setup/ending。
5. timeline 必须 4-6 段，最多 7 段；少于 4 段是无效输出。
6. estimated_total_duration_sec 必须在 6-18 秒之间；核心片段很短时允许 6-8 秒的极简 demo。
7. subtitle 要短，中文不超过 14 字；没有必要就输出空字符串。
8. 不要每段都加字幕；通常只在 reveal/proof/ending 使用字幕。
9. narrative_role 只能选择：
   hook, setup, trigger, waiting, reveal, proof, comparison, ending
10. emphasis 只能选择：
   none, hold, pause, fast_forward, jump_cut, zoom, pause_zoom, split_comparison, transition
11. 如果 proof_strategy 是 waiting_reveal，timeline 必须形成：
   setup -> trigger -> reveal -> proof 或 ending
   如果 event_log 没有明确 wait_loading，也必须保留一个 proof/ending 事件来证明结果可用。
   不允许把 proof 合并进 reveal；reveal 后面必须有单独的 proof 或 ending segment。
12. 不要把普通录屏事件命名为 hook。参数输入、初始状态、表单设置都应该是 setup。真正的 hook 后续来自价值轨或标题字幕，不来自录屏本身。
13. 如果 trigger 是核心“一键生成/提交/开始处理”动作，emphasis 应优先使用 pause_zoom，而不是 pause。
14. reveal 字幕必须更短：
   - 中文建议 4-8 字
   - 优先使用类似“三天行程生成”“一键完成”
   - 不要直接照抄 core_claim，除非它已经很短
15. 如果 event_log 没有明确 wait_loading，但 description 显示点击生成后结果出现，也可以用 trigger -> reveal 表达 waiting_reveal。
16. comparison 只在真的需要前后对比时使用；不要因为地图/标签/视图切换就使用 split_comparison。
17. duration 单位是秒，保留一位小数或整数即可。
18. rationale 用一句话说明这一段如何服务 core_claim，不要泛泛而谈。
19. trim 表示从原视频中取用的片段时间，必须包含 start 和 end，单位秒。
20. trim.start 和 trim.end 必须落在 source_event 对应的 timestamp_start/timestamp_end 内。
21. duration 必须等于 trim.end - trim.start，允许四舍五入到 0.1 或 0.01 秒。

waiting_reveal 的最低合格结构示例：
{{
  "timeline": [
    {{"segment_id":"seg_001","source_event":"evt_setup","narrative_role":"setup","trim":{{"start":3.0,"end":5.5}},"duration":2.5,"emphasis":"hold","subtitle":"","rationale":"Establishes the starting point."}},
    {{"segment_id":"seg_002","source_event":"evt_trigger","narrative_role":"trigger","trim":{{"start":9.5,"end":11.0}},"duration":1.5,"emphasis":"pause_zoom","subtitle":"","rationale":"Shows the action that starts generation."}},
    {{"segment_id":"seg_003","source_event":"evt_reveal","narrative_role":"reveal","trim":{{"start":12.0,"end":15.0}},"duration":3.0,"emphasis":"pause_zoom","subtitle":"一键完成","rationale":"Shows the first result reveal."}},
    {{"segment_id":"seg_004","source_event":"evt_proof","narrative_role":"proof","trim":{{"start":15.0,"end":18.0}},"duration":3.0,"emphasis":"zoom","subtitle":"","rationale":"Shows concrete proof that the result is useful."}}
  ],
  "estimated_total_duration_sec": 10.0
}}

上面的 duration 只是格式示例；你的最终 total 仍必须在 6-18 秒之间。

director rules:
{rules}

director_brief:
{json.dumps(director_brief, ensure_ascii=False, indent=2)}

event_log:
{json.dumps(event_log, ensure_ascii=False, indent=2)}
""".strip()


def call_llm(model: str, prompt: str, max_tokens: int) -> dict[str, Any]:
    api_key = os.environ.get("DECISION_API_KEY") or os.environ.get("DIRECTOR_API_KEY") or os.environ.get("API_KEY")
    if not api_key:
        raise RuntimeError("Missing DECISION_API_KEY, DIRECTOR_API_KEY, or API_KEY in environment or .env")

    base_url = (
        os.environ.get("DECISION_BASE_URL")
        or os.environ.get("DIRECTOR_BASE_URL")
        or os.environ.get("BASE_URL")
        or DEFAULT_BASE_URL
    )
    base_url = base_url.rstrip("/")
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You output strict JSON only. No markdown. No explanations.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        "temperature": 0.2,
        "max_tokens": max_tokens,
    }
    request = urllib.request.Request(
        base_url + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + api_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        body = response.read().decode("utf-8")
    data = json.loads(body)
    content = data["choices"][0]["message"].get("content", "")
    return extract_json(content)


def round_time(value: float) -> float:
    return round(value, 2)


def event_index(event_log: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {event["event_id"]: event for event in event_log["events"]}


def normalize_trim(segment: dict[str, Any], event: dict[str, Any]) -> None:
    event_start = float(event["timestamp_start"])
    event_end = float(event["timestamp_end"])
    event_duration = max(0.0, event_end - event_start)

    trim = segment.get("trim")
    duration = float(segment.get("duration", 0))
    if not isinstance(trim, dict):
        trim_start = event_start
        trim_end = min(event_end, event_start + max(duration, 0.1))
    else:
        trim_start = float(trim.get("start", event_start))
        trim_end = float(trim.get("end", trim_start + max(duration, 0.1)))
        trim_start = max(event_start, min(trim_start, event_end))
        trim_end = max(event_start, min(trim_end, event_end))

    if trim_end <= trim_start:
        fallback_duration = max(0.1, min(duration if duration > 0 else event_duration, event_duration))
        trim_start = event_start
        trim_end = min(event_end, event_start + fallback_duration)

    if trim_end <= trim_start:
        raise ValueError(f"invalid trim for {segment.get('segment_id')}")

    segment["trim"] = {
        "start": round_time(trim_start),
        "end": round_time(trim_end),
    }
    segment["duration"] = round_time(trim_end - trim_start)


def validate_decision(edit_decision: dict[str, Any], event_log: dict[str, Any]) -> None:
    events = event_index(event_log)
    timeline = edit_decision.get("timeline", [])
    if not timeline:
        raise ValueError("timeline must not be empty")
    if not 4 <= len(timeline) <= 7:
        raise ValueError("timeline must contain 4 to 7 segments")

    total = 0.0
    for index, segment in enumerate(timeline, start=1):
        segment["segment_id"] = f"seg_{index:03d}"
        source_event = segment.get("source_event")
        if source_event not in events:
            raise ValueError(f"unknown source_event: {source_event}")
        normalize_trim(segment, events[source_event])
        duration = float(segment.get("duration", 0))
        if duration <= 0:
            raise ValueError(f"segment duration must be positive: {segment.get('segment_id')}")
        total += duration
        subtitle = segment.get("subtitle", "")
        if len(subtitle) > 24:
            raise ValueError(f"subtitle too long in {segment.get('segment_id')}: {subtitle}")

        if segment.get("narrative_role") == "hook":
            segment["narrative_role"] = "setup"
        if segment.get("narrative_role") == "trigger" and segment.get("emphasis") == "pause":
            segment["emphasis"] = "pause_zoom"
        if segment.get("narrative_role") == "reveal" and subtitle == "一键生成三天行程":
            segment["subtitle"] = "三天行程生成"

    estimated = float(edit_decision.get("estimated_total_duration_sec", 0))
    if estimated <= 0:
        raise ValueError("estimated_total_duration_sec must be positive")
    if not 6 <= total <= 18:
        raise ValueError(f"estimated duration must be 6 to 18 seconds, got {total:.1f}")
    edit_decision["estimated_total_duration_sec"] = round(total, 2)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate edit_decision JSON with an LLM.")
    parser.add_argument("event_log", type=Path, help="Path to event_log JSON.")
    parser.add_argument(
        "--director-brief",
        "-d",
        type=Path,
        required=True,
        help="Path to director_brief JSON.",
    )
    parser.add_argument(
        "--rules",
        type=Path,
        default=Path("通用剪辑节奏规则_草案v2.md"),
        help="Optional director/editing rules markdown.",
    )
    parser.add_argument("--model", default=os.environ.get("DECISION_MODEL") or os.environ.get("DIRECTOR_MODEL", DEFAULT_MODEL))
    parser.add_argument("--max-tokens", type=int, default=1800)
    parser.add_argument("--output", "-o", type=Path, help="Optional output JSON path.")
    parser.add_argument("--env", type=Path, default=Path(".env"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    load_env(args.env)

    event_log = load_json(args.event_log)
    director_brief = load_json(args.director_brief)
    rules = load_text(args.rules)
    prompt = build_prompt(event_log, director_brief, rules)

    try:
        edit_decision = call_llm(args.model, prompt, args.max_tokens)
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8")
        raise RuntimeError(f"Decision LLM HTTP {error.code}: {body}") from error

    validate_decision(edit_decision, event_log)
    write_json(edit_decision, args.output)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"error: {error}", file=sys.stderr)
        sys.exit(1)
