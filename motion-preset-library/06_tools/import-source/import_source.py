#!/usr/bin/env python3
"""Add a collected motion resource to 05_registry/sources.json."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from _registry import REGISTRY_ROOT, next_source_id, read_json, today_iso, upsert_by_id, write_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", default="", help="Stable id, defaults to next source_XXXX.")
    parser.add_argument("--name", required=True)
    parser.add_argument("--source-url", required=True)
    parser.add_argument("--platform", default="unknown")
    parser.add_argument("--creator", default="unknown")
    parser.add_argument("--license", default="unknown")
    parser.add_argument("--resource-type", required=True)
    parser.add_argument("--tech-stack", nargs="*", default=[])
    parser.add_argument("--local-path", required=True)
    parser.add_argument("--preview-path", default="")
    parser.add_argument("--status", default="collected")
    parser.add_argument(
        "--commercial-state",
        choices=["commercial_safe", "reference_only", "unknown"],
        default="unknown",
    )
    parser.add_argument("--notes", default="")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    path = REGISTRY_ROOT / "sources.json"
    registry = read_json(path, {"version": "0.1.0", "updated_at": today_iso(), "sources": []})
    sources = registry.setdefault("sources", [])
    source_id = args.id or next_source_id(sources)
    item = {
        "id": source_id,
        "name": args.name,
        "source_url": args.source_url,
        "source_platform": args.platform,
        "creator": args.creator,
        "license": args.license,
        "download_date": today_iso(),
        "resource_type": args.resource_type,
        "tech_stack": args.tech_stack,
        "local_path": args.local_path,
        "preview_path": args.preview_path,
        "status": args.status,
        "commercial_state": args.commercial_state,
        "commercial_safe": args.commercial_state == "commercial_safe",
        "notes": args.notes,
    }
    registry["sources"] = upsert_by_id(sources, item)
    registry["updated_at"] = today_iso()
    write_json(path, registry)
    print(source_id)


if __name__ == "__main__":
    main()

