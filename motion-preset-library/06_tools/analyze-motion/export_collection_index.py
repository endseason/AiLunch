#!/usr/bin/env python3
"""Export a compact Markdown index of collected preset candidates."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def file_count(source: dict) -> int:
    manifest_path = ROOT / source.get("local_path", "") / "files_manifest.json"
    if not manifest_path.exists():
        return 0
    return len(load_json(manifest_path).get("files", []))


def main() -> None:
    sources = load_json(ROOT / "05_registry/sources.json").get("sources", [])
    presets = load_json(ROOT / "05_registry/presets.json").get("presets", [])
    source_by_id = {source.get("id"): source for source in sources}
    rows = []
    for preset in presets:
        if preset.get("status") != "collected":
            continue
        source_ids = preset.get("source_ids", [])
        source = source_by_id.get(source_ids[0], {}) if source_ids else {}
        rows.append(
            [
                preset.get("id", ""),
                preset.get("category", ""),
                preset.get("subcategory", ""),
                source.get("name", preset.get("name", "")),
                source.get("commercial_state", ""),
                str(file_count(source)),
                source.get("local_path", ""),
            ]
        )
    lines = [
        "# Collected Preset Index",
        "",
        "| Preset ID | Category | Subcategory | Source | Commercial State | Files | Local Path |",
        "| --- | --- | --- | --- | --- | ---: | --- |",
    ]
    for row in sorted(rows, key=lambda item: item[0]):
        escaped = [cell.replace("|", "\\|") for cell in row]
        lines.append("| " + " | ".join(escaped) + " |")
    output = ROOT / "05_registry/collected_preset_index.md"
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()

