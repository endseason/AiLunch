#!/usr/bin/env python3
"""Generate a baseline value_track from Director Brief and Edit Decision."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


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


def short_text(text: str, limit: int = 12) -> str:
    text = text.strip()
    if len(text) <= limit:
        return text
    for suffix in ["。", "，", "、"]:
        if suffix in text[: limit + 1]:
            return text.split(suffix, 1)[0][:limit]
    return text[:limit]


def segment_offsets(edit_decision: dict[str, Any]) -> list[tuple[dict[str, Any], float, float]]:
    offsets = []
    cursor = 0.0
    for segment in edit_decision["timeline"]:
        duration = float(segment["duration"])
        start = cursor
        end = cursor + duration
        offsets.append((segment, round_time(start), round_time(end)))
        cursor = end
    return offsets


def find_role(offsets: list[tuple[dict[str, Any], float, float]], role: str) -> tuple[dict[str, Any], float, float] | None:
    for item in offsets:
        if item[0].get("narrative_role") == role:
            return item
    return None


def build_value_track(director_brief: dict[str, Any], edit_decision: dict[str, Any]) -> dict[str, Any]:
    offsets = segment_offsets(edit_decision)
    total = offsets[-1][2] if offsets else 0.0
    core_claim = short_text(director_brief["core_claim"], 12)
    audience_reaction = short_text(director_brief.get("audience_reaction", ""), 12)

    overlays = [
        {
            "overlay_id": "ovl_001",
            "text": core_claim,
            "start": 0.0,
            "end": round_time(min(2.2, total)),
            "position": "top",
            "style": "hook",
        }
    ]

    reveal = find_role(offsets, "reveal")
    if reveal:
        segment, start, end = reveal
        text = segment.get("subtitle") or core_claim
        overlays.append(
            {
                "overlay_id": f"ovl_{len(overlays) + 1:03d}",
                "text": short_text(text, 12),
                "start": start,
                "end": end,
                "position": "bottom",
                "style": "claim",
            }
        )

    proof = find_role(offsets, "proof") or find_role(offsets, "ending")
    if proof and audience_reaction:
        _, start, end = proof
        overlays.append(
            {
                "overlay_id": f"ovl_{len(overlays) + 1:03d}",
                "text": audience_reaction,
                "start": start,
                "end": end,
                "position": "top",
                "style": "proof",
            }
        )

    return {
        "template_id": "launch_demo_minimal_01",
        "overlays": overlays,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate baseline value_track JSON.")
    parser.add_argument("--director-brief", "-d", type=Path, required=True)
    parser.add_argument("--edit-decision", "-e", type=Path, required=True)
    parser.add_argument("--output", "-o", type=Path)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    director_brief = load_json(args.director_brief)
    edit_decision = load_json(args.edit_decision)
    write_json(build_value_track(director_brief, edit_decision), args.output)


if __name__ == "__main__":
    main()
