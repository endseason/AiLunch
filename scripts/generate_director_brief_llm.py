#!/usr/bin/env python3
"""Generate Director Brief with a text LLM.

This is the intended Step B implementation. Keep
`generate_director_brief.py` as a deterministic baseline for comparison.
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


def build_prompt(product_description: str, event_log: dict[str, Any], rules: str) -> str:
    return f"""
你是 AI Launch Demo Cutter 的 Step B：Director Brief（导演判断层）。

你的任务不是剪辑，也不是解释视频发生了什么。
你的任务是回答：这条 demo 到底值得证明什么？

输入包括：
1. product_description：一句话产品介绍
2. event_log：Step A 生成的纯视觉事件日志
3. director rules：导演判断规则

请输出 director_brief.json，字段必须是：
- audience_reaction
- core_claim
- proof_strategy
- tone
- ignore_points
- highlight_events

严格要求：
1. 只输出 JSON，不要 markdown，不要解释。
2. core_claim 只能有一个，必须短句化：
   - 中文不超过 14 个字
   - 英文不超过 8 words
   - 必须适合做字幕/标题
   - 不要包含完整操作流程
   - 只保留最终价值
   - 好例子：一键生成三天行程 / 从需求到产品 / 自动剪出高光
   - 坏例子：输入目的地、预算和天数，AI一键生成可执行的3日旅行行程
3. audience_reaction 必须口语化，像观众脑子里的反应：
   - 好例子：原来旅行规划这么简单
   - 好例子：居然一步就完成
   - 坏例子：原来输入几个参数，三分钟就拿到完整旅行方案
4. proof_strategy 只能选择：
   waiting_reveal, before_after, step_reduction, comparison, transformation, live_demo, timeline_compression
   选择规则：
   - 有“点击生成 → 等待 → 结果出现”结构时，优先选择 waiting_reveal
   - 只有明确前后对比画面时，才选择 comparison
   - 只有步骤数量明显减少时，才选择 step_reduction
   - 不要因为视频里有地图图层/选项切换就选择 comparison
5. tone 只能选择：
   fast, minimal, premium, playful, technical, calm
6. highlight_events 必须全部来自 event_log 中真实存在的 event_id：
   - 最少 3 个，最多 5 个
   - 必须包含一个 trigger event（如点击生成、提交、开始处理、输入完成）
   - 必须包含一个 reveal/result event（如结果出现、地图生成、文件生成、完成态）
   - 可以包含一个 proof/detail event
7. ignore_points 写应该弱化、删除或不要成为主线的内容：
   - 必须主动舍弃次要功能
   - 不允许为了完整性保留所有卖点
   - 至少 1 条，除非录屏极短且没有明显枝节
8. 不要输出 zoom、pause、subtitle、duration、trim、narrative_role，这些属于 Step C。
9. 如果 event_log 分类有小瑕疵，可以根据 description 做导演判断，不要机械相信 type。

product_description:
{product_description}

director rules:
{rules}

event_log:
{json.dumps(event_log, ensure_ascii=False, indent=2)}
""".strip()


def call_llm(model: str, prompt: str, max_tokens: int) -> dict[str, Any]:
    api_key = os.environ.get("DIRECTOR_API_KEY") or os.environ.get("API_KEY")
    if not api_key:
        raise RuntimeError("Missing DIRECTOR_API_KEY or API_KEY in environment or .env")

    base_url = os.environ.get("DIRECTOR_BASE_URL") or os.environ.get("BASE_URL") or DEFAULT_BASE_URL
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


def repair_highlight_events(director_brief: dict[str, Any], event_log: dict[str, Any]) -> None:
    events_by_id = {event["event_id"]: event for event in event_log["events"]}
    highlight_events = [
        event_id
        for event_id in director_brief.get("highlight_events", [])
        if event_id in events_by_id
    ]

    selected = [events_by_id[event_id] for event_id in highlight_events]
    trigger_types = {"text_input", "user_action"}
    reveal_types = {"result_reveal", "final_state"}
    has_trigger = any(event["type"] in trigger_types for event in selected)
    has_reveal = any(event["type"] in reveal_types for event in selected)

    events = event_log["events"]
    if not has_trigger:
        trigger = next((event for event in events if event["type"] in trigger_types), None)
        if trigger:
            highlight_events.append(trigger["event_id"])
    if not has_reveal:
        reveal = next((event for event in events if event["type"] in reveal_types), None)
        if reveal:
            highlight_events.append(reveal["event_id"])

    target_count = min(3, len(events))
    for significance in ("high", "medium", "low"):
        for event in events:
            event_id = event["event_id"]
            if event_id in highlight_events or event.get("significance") != significance:
                continue
            highlight_events.append(event_id)
            if len(highlight_events) >= target_count:
                break
        if len(highlight_events) >= target_count:
            break

    deduped = []
    for event_id in highlight_events:
        if event_id not in deduped:
            deduped.append(event_id)
    director_brief["highlight_events"] = deduped[:5]


def validate_highlight_events(director_brief: dict[str, Any], event_log: dict[str, Any]) -> None:
    events_by_id = {event["event_id"]: event for event in event_log["events"]}
    event_ids = set(events_by_id)
    highlight_events = director_brief.get("highlight_events", [])
    unknown = [event_id for event_id in highlight_events if event_id not in event_ids]
    if unknown:
        raise ValueError(f"highlight_events contains unknown event IDs: {unknown}")

    min_required = min(3, len(event_ids))
    if not min_required <= len(highlight_events) <= 5:
        raise ValueError(f"highlight_events must contain {min_required} to 5 event IDs")

    selected = [events_by_id[event_id] for event_id in highlight_events]
    trigger_types = {"text_input", "user_action"}
    reveal_types = {"result_reveal", "final_state"}
    has_trigger = any(event["type"] in trigger_types for event in selected)
    has_reveal = any(event["type"] in reveal_types for event in selected)

    if any(event["type"] in trigger_types for event in event_log["events"]) and not has_trigger:
        raise ValueError("highlight_events must include at least one trigger event")
    if any(event["type"] in reveal_types for event in event_log["events"]) and not has_reveal:
        raise ValueError("highlight_events must include at least one reveal/result event")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate director_brief JSON with an LLM.")
    parser.add_argument("event_log", type=Path, help="Path to event_log JSON.")
    parser.add_argument(
        "--product-description",
        "-p",
        required=True,
        help="One-sentence product description.",
    )
    parser.add_argument(
        "--rules",
        type=Path,
        default=Path("通用剪辑节奏规则_草案v2.md"),
        help="Optional director rules markdown.",
    )
    parser.add_argument("--model", default=os.environ.get("DIRECTOR_MODEL", DEFAULT_MODEL))
    parser.add_argument("--max-tokens", type=int, default=1200)
    parser.add_argument("--output", "-o", type=Path, help="Optional output JSON path.")
    parser.add_argument("--env", type=Path, default=Path(".env"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    load_env(args.env)

    event_log = load_json(args.event_log)
    rules = load_text(args.rules)
    prompt = build_prompt(args.product_description, event_log, rules)

    try:
        director_brief = call_llm(args.model, prompt, args.max_tokens)
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8")
        raise RuntimeError(f"Director LLM HTTP {error.code}: {body}") from error

    repair_highlight_events(director_brief, event_log)
    validate_highlight_events(director_brief, event_log)
    write_json(director_brief, args.output)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"error: {error}", file=sys.stderr)
        sys.exit(1)
