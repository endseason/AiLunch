#!/usr/bin/env python3
"""Recommend presets from 05_registry/presets.json for an Agent request."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from _registry import REGISTRY_ROOT, read_json


STATUS_SCORE = {
    "adapted": 5,
    "adapted_local": 4,
    "prototype": 2,
    "planned": 0,
}


def norm(value: str) -> str:
    return value.lower().replace("_", " ").replace("-", " ").strip()


def token_set(values: list[str] | str) -> set[str]:
    if isinstance(values, str):
        raw = values.replace(",", " ").split()
    else:
        raw = []
        for value in values:
            raw.extend(str(value).replace(",", " ").split())
    return {norm(item) for item in raw if item.strip()}


def score_preset(preset: dict, args: argparse.Namespace) -> tuple[int, str]:
    score = STATUS_SCORE.get(preset.get("status", ""), 0)
    request_terms = token_set([args.product_type, args.scene_type, args.tone])
    preset_terms = token_set(
        preset.get("best_for", [])
        + preset.get("visual_style", [])
        + preset.get("motion_traits", [])
        + [preset.get("category", ""), preset.get("subcategory", "")]
    )
    score += 2 * len(request_terms & preset_terms)
    if args.aspect_ratio in preset.get("aspect_ratios_supported", []):
        score += 2
    if args.commercial and preset.get("commercial_safe"):
        score += 3
    if args.commercial and not preset.get("commercial_safe"):
        score -= 4
    if args.scene_type and norm(args.scene_type) in token_set(preset.get("best_for", [])):
        score += 4
    return (-score, preset.get("id", ""))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--product-type", default="")
    parser.add_argument("--scene-type", default="")
    parser.add_argument("--tone", default="")
    parser.add_argument("--aspect-ratio", default="16:9")
    parser.add_argument("--duration", type=float, default=0)
    parser.add_argument("--headline", default="")
    parser.add_argument("--subtitle", default="")
    parser.add_argument("--brand-color", default="#7C5CFF")
    parser.add_argument("--commercial", action="store_true")
    parser.add_argument("--limit", type=int, default=3)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    registry = read_json(REGISTRY_ROOT / "presets.json", {"presets": []})
    ranked = sorted(registry.get("presets", []), key=lambda item: score_preset(item, args))
    results = []
    for preset in ranked[: args.limit]:
        params = dict(preset.get("editable_params", {}))
        if args.headline:
            params["headline"] = args.headline
        if args.subtitle:
            params["subtitle"] = args.subtitle
        if args.brand_color:
            params["brand_color"] = args.brand_color
            params.setdefault("themeColor", args.brand_color)
        if args.duration:
            params["duration"] = args.duration
        results.append(
            {
                "recommended_preset": preset.get("id"),
                "name": preset.get("name"),
                "status": preset.get("status"),
                "reason": "Matched request terms against best_for, visual_style, motion_traits, aspect ratio, and status.",
                "params": params,
            }
        )
    print(json.dumps({"recommendations": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

