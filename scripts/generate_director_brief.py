#!/usr/bin/env python3
"""Generate a baseline Director Brief from product description and event log."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


PROOF_STRATEGIES = {
    "wait_loading": "waiting_reveal",
    "comparison": "comparison",
    "result_reveal": "transformation",
    "final_state": "live_demo",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(data: dict[str, Any], path: Path | None) -> None:
    text = json.dumps(data, ensure_ascii=False, indent=2)
    if path is None:
        print(text)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="utf-8")


def choose_proof_strategy(events: list[dict[str, Any]]) -> str:
    event_types = [event["type"] for event in events]
    if "wait_loading" in event_types and "result_reveal" in event_types:
        return "waiting_reveal"
    if "comparison" in event_types:
        return "comparison"
    if "text_input" in event_types and "result_reveal" in event_types:
        return "transformation"
    if "final_state" in event_types:
        return "live_demo"
    return "timeline_compression"


def choose_tone(product_description: str, events: list[dict[str, Any]]) -> str:
    text = product_description.lower()
    if any(word in text for word in ["开发", "代码", "api", "agent", "技术"]):
        return "technical"
    if any(word in text for word in ["旅行", "规划", "路线", "自动"]):
        return "fast"
    if len(events) <= 5:
        return "minimal"
    return "fast"


def choose_highlight_events(events: list[dict[str, Any]]) -> list[str]:
    preferred_types = {"user_action", "wait_loading", "result_reveal", "comparison", "final_state"}
    highlights = [
        event["event_id"]
        for event in events
        if event.get("significance") == "high" and event["type"] in preferred_types
    ]
    if len(highlights) >= 2:
        return highlights[:4]

    fallback = [event["event_id"] for event in events if event["type"] in preferred_types]
    return (highlights + [event_id for event_id in fallback if event_id not in highlights])[:4]


def choose_ignore_points(events: list[dict[str, Any]]) -> list[str]:
    ignore_points: list[str] = []
    for event in events:
        description = event["description"]
        if event.get("significance") == "low":
            if "登录" in description:
                ignore_points.append("登录流程")
            elif "图层" in description or "地图视图" in description:
                ignore_points.append("地图图层切换")
            elif "参数" in description:
                ignore_points.append("高级参数")
            elif event["type"] == "navigation":
                ignore_points.append("无关导航")
    return list(dict.fromkeys(ignore_points))


def core_claim_from_description(product_description: str, proof_strategy: str) -> str:
    description = product_description.strip().rstrip("。.")
    if "旅行" in description or "路线" in description:
        return "一分钟完成旅行规划"
    if "代码" in description or "开发" in description:
        return "从一句需求到可运行产品"
    if proof_strategy == "step_reduction":
        return "把复杂流程压缩成一步"
    if proof_strategy == "waiting_reveal":
        return f"{description}，等待后直接看到结果"
    return description


def audience_reaction_from_claim(core_claim: str) -> str:
    if "旅行" in core_claim:
        return "原来旅行规划可以这么简单"
    if "可运行产品" in core_claim:
        return "原来从需求到产品可以这么快"
    if "一步" in core_claim:
        return "居然一步就完成"
    return "我也想试一下"


def build_director_brief(product_description: str, event_log: dict[str, Any]) -> dict[str, Any]:
    events = event_log["events"]
    proof_strategy = choose_proof_strategy(events)
    core_claim = core_claim_from_description(product_description, proof_strategy)
    return {
        "audience_reaction": audience_reaction_from_claim(core_claim),
        "core_claim": core_claim,
        "proof_strategy": proof_strategy,
        "tone": choose_tone(product_description, events),
        "ignore_points": choose_ignore_points(events),
        "highlight_events": choose_highlight_events(events),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate baseline director_brief JSON.")
    parser.add_argument("event_log", type=Path, help="Path to event_log JSON.")
    parser.add_argument(
        "--product-description",
        "-p",
        required=True,
        help="One-sentence product description.",
    )
    parser.add_argument("--output", "-o", type=Path, help="Optional output JSON path.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    event_log = load_json(args.event_log)
    director_brief = build_director_brief(args.product_description, event_log)
    write_json(director_brief, args.output)


if __name__ == "__main__":
    main()
