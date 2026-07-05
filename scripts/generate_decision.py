#!/usr/bin/env python3
"""Generate a V2 edit decision from an event log and Director Brief.

This is a deterministic Stage 1 baseline. It should be beaten by the LLM
version, but it keeps the data flow testable.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROLE_BY_EVENT_TYPE = {
    "context_setup": "setup",
    "text_input": "setup",
    "user_action": "trigger",
    "wait_loading": "waiting",
    "result_reveal": "reveal",
    "navigation": "proof",
    "comparison": "comparison",
    "final_state": "ending",
    "error_recovery": "proof",
    "other": "proof",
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


def round_time(value: float) -> float:
    return round(value, 2)


def event_duration(event: dict[str, Any]) -> float:
    return float(event["timestamp_end"]) - float(event["timestamp_start"])


def is_ignored(event: dict[str, Any], ignore_points: list[str]) -> bool:
    if event.get("significance") == "low" and event["type"] in {"navigation", "other"}:
        return True

    description = event["description"]
    for point in ignore_points:
        if point and point in description:
            return True
    return False


def duration_for_event(event: dict[str, Any], director_brief: dict[str, Any]) -> float:
    base = event_duration(event)
    event_type = event["type"]
    tone = director_brief["tone"]
    is_highlight = event["event_id"] in set(director_brief["highlight_events"])

    if event_type == "wait_loading":
        return 0.8 if tone == "fast" else 1.2
    if is_highlight and event_type == "result_reveal":
        return 2.5 if tone in {"fast", "minimal"} else 3.5
    if is_highlight and event_type in {"final_state", "comparison"}:
        return min(base, 3.0)
    if event_type in {"context_setup", "text_input", "user_action"}:
        return min(base, 2.0 if tone == "fast" else 3.0)
    if event_type == "navigation":
        return min(base, 1.5 if tone == "fast" else 2.5)
    return min(base, 2.0)


def trim_for_event(event: dict[str, Any], duration: float) -> dict[str, float]:
    start = float(event["timestamp_start"])
    end = float(event["timestamp_end"])
    trim_end = min(end, start + duration)
    if trim_end <= start:
        trim_end = end
    return {
        "start": round_time(start),
        "end": round_time(trim_end),
    }


def emphasis_for_event(event: dict[str, Any], director_brief: dict[str, Any]) -> str:
    event_type = event["type"]
    is_highlight = event["event_id"] in set(director_brief["highlight_events"])
    proof_strategy = director_brief["proof_strategy"]

    if event_type == "wait_loading":
        return "fast_forward"
    if is_highlight and event_type == "result_reveal":
        return "pause_zoom" if proof_strategy == "waiting_reveal" else "zoom"
    if is_highlight and event_type == "final_state":
        return "hold"
    if event_type == "comparison":
        return "split_comparison"
    if is_highlight and event_type == "user_action":
        return "pause_zoom"
    if event_type == "context_setup":
        return "hold"
    return "none"


def subtitle_for_event(event: dict[str, Any], director_brief: dict[str, Any]) -> str:
    event_type = event["type"]
    core_claim = director_brief["core_claim"]
    is_highlight = event["event_id"] in set(director_brief["highlight_events"])

    if event_type == "result_reveal" and is_highlight:
        return core_claim[:24]
    if event_type == "wait_loading":
        return "正在生成"
    if event_type == "final_state" and is_highlight:
        return "规划完成" if "旅行" in core_claim else "完成"
    return ""


def rationale_for_event(event: dict[str, Any], role: str, director_brief: dict[str, Any]) -> str:
    if event["event_id"] in set(director_brief["highlight_events"]):
        return f"Proves the core claim: {director_brief['core_claim']}."
    if role == "setup":
        return "Establishes the starting point before the proof."
    if role == "trigger":
        return "Shows the action that starts the transformation."
    if role == "waiting":
        return "Compresses the wait so the reveal feels fast."
    if role == "comparison":
        return "Shows contrast that supports the proof strategy."
    if role == "ending":
        return "Closes on the final state."
    return "Supports the narrative but can be removed during human review."


def build_decision(event_log: dict[str, Any], director_brief: dict[str, Any]) -> dict[str, Any]:
    ignore_points = director_brief.get("ignore_points", [])
    timeline = []

    for event in event_log["events"]:
        if is_ignored(event, ignore_points):
            continue

        role = ROLE_BY_EVENT_TYPE.get(event["type"], "proof")

        duration = round_time(duration_for_event(event, director_brief))
        segment = {
            "segment_id": f"seg_{len(timeline) + 1:03d}",
            "source_event": event["event_id"],
            "narrative_role": role,
            "trim": trim_for_event(event, duration),
            "duration": duration,
            "emphasis": emphasis_for_event(event, director_brief),
            "subtitle": subtitle_for_event(event, director_brief),
            "rationale": rationale_for_event(event, role, director_brief),
        }
        timeline.append(segment)

    estimated_total = sum(float(segment["duration"]) for segment in timeline)
    return {
        "timeline": timeline,
        "estimated_total_duration_sec": round_time(estimated_total),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate V2 edit_decision JSON.")
    parser.add_argument("event_log", type=Path, help="Path to event_log JSON.")
    parser.add_argument(
        "--director-brief",
        "-d",
        type=Path,
        required=True,
        help="Path to director_brief JSON.",
    )
    parser.add_argument("--output", "-o", type=Path, help="Optional output JSON path.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    event_log = load_json(args.event_log)
    director_brief = load_json(args.director_brief)
    decision = build_decision(event_log, director_brief)
    write_json(decision, args.output)


if __name__ == "__main__":
    main()
