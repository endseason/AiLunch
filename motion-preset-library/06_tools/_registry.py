#!/usr/bin/env python3
"""Shared registry helpers for the local motion preset library."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path


LIBRARY_ROOT = Path(__file__).resolve().parents[1]
REGISTRY_ROOT = LIBRARY_ROOT / "05_registry"


def read_json(path: Path, fallback: dict) -> dict:
    if not path.exists():
        return fallback
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def today_iso() -> str:
    return date.today().isoformat()


def next_source_id(sources: list[dict]) -> str:
    max_num = 0
    for source in sources:
        raw = str(source.get("id", ""))
        if raw.startswith("source_"):
            try:
                max_num = max(max_num, int(raw.removeprefix("source_")))
            except ValueError:
                continue
    return f"source_{max_num + 1:04d}"


def upsert_by_id(items: list[dict], item: dict) -> list[dict]:
    item_id = item.get("id")
    replaced = False
    result = []
    for current in items:
        if current.get("id") == item_id:
            result.append(item)
            replaced = True
        else:
            result.append(current)
    if not replaced:
        result.append(item)
    return result

