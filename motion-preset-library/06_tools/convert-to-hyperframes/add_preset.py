#!/usr/bin/env python3
"""Add or update a preset in 05_registry/presets.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from _registry import REGISTRY_ROOT, read_json, today_iso, upsert_by_id, write_json


def csv(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--category", required=True)
    parser.add_argument("--subcategory", default="")
    parser.add_argument("--source-ids", default="")
    parser.add_argument("--status", default="planned")
    parser.add_argument("--best-for", default="")
    parser.add_argument("--visual-style", default="")
    parser.add_argument("--motion-traits", default="")
    parser.add_argument("--tech-stack", default="")
    parser.add_argument("--duration", type=float, default=2.4)
    parser.add_argument("--aspect-ratios", default="16:9")
    parser.add_argument("--params-json", default="{}")
    parser.add_argument("--hyperframes-path", default="")
    parser.add_argument("--preview-mp4", default="")
    parser.add_argument("--thumbnail", default="")
    parser.add_argument("--commercial-safe", action="store_true")
    parser.add_argument("--license-note", default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    params = json.loads(args.params_json)
    path = REGISTRY_ROOT / "presets.json"
    registry = read_json(path, {"version": "0.1.0", "updated_at": today_iso(), "presets": []})
    presets = registry.setdefault("presets", [])
    default_path = f"03_hyperframes_adapted/{args.category}/{args.id}/"
    item = {
        "id": args.id,
        "name": args.name,
        "category": args.category,
        "subcategory": args.subcategory,
        "source_ids": csv(args.source_ids),
        "status": args.status,
        "best_for": csv(args.best_for),
        "visual_style": csv(args.visual_style),
        "motion_traits": csv(args.motion_traits),
        "tech_stack": csv(args.tech_stack),
        "duration_default": args.duration,
        "aspect_ratios_supported": csv(args.aspect_ratios),
        "editable_params": params,
        "hyperframes_path": args.hyperframes_path or default_path,
        "preview_mp4": args.preview_mp4,
        "thumbnail": args.thumbnail,
        "commercial_safe": args.commercial_safe,
        "license_note": args.license_note,
    }
    registry["presets"] = upsert_by_id(presets, item)
    registry["updated_at"] = today_iso()
    write_json(path, registry)
    print(args.id)


if __name__ == "__main__":
    main()

