#!/usr/bin/env python3
"""Verify local motion preset library collection integrity."""

from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--min-github-sources", type=int, default=50)
    parser.add_argument("--min-collected-presets", type=int, default=50)
    parser.add_argument("--min-enriched-github-sources", type=int, default=0)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    sources = load_json(ROOT / "05_registry/sources.json").get("sources", [])
    presets = load_json(ROOT / "05_registry/presets.json").get("presets", [])
    github_sources = [source for source in sources if source.get("source_platform") == "GitHub"]
    collected_presets = [preset for preset in presets if preset.get("status") == "collected"]

    missing_local = []
    for source in github_sources:
        local_path = ROOT / source.get("local_path", "")
        if not (local_path / "metadata.json").exists() or not (local_path / "notes.md").exists():
            missing_local.append(source.get("id", ""))

    preset_source_ids = set()
    for preset in collected_presets:
        preset_source_ids.update(preset.get("source_ids", []))
    github_without_preset = [
        source.get("id", "")
        for source in github_sources
        if source.get("id") not in preset_source_ids
    ]
    enriched = []
    enrichment_failed = []
    for source in github_sources:
        manifest_path = ROOT / source.get("local_path", "") / "files_manifest.json"
        if not manifest_path.exists():
            enrichment_failed.append(source.get("id", ""))
            continue
        manifest = load_json(manifest_path)
        if manifest.get("files"):
            enriched.append(source.get("id", ""))
        else:
            enrichment_failed.append(source.get("id", ""))

    report = {
        "total_sources": len(sources),
        "github_sources": len(github_sources),
        "total_presets": len(presets),
        "collected_presets": len(collected_presets),
        "commercial_states": dict(collections.Counter(source.get("commercial_state", "") for source in sources)),
        "source_types": dict(collections.Counter(source.get("resource_type", "") for source in sources)),
        "preset_categories": dict(collections.Counter(preset.get("category", "") for preset in presets)),
        "missing_local_files": missing_local,
        "github_sources_without_collected_preset": github_without_preset,
        "enriched_github_sources": len(enriched),
        "github_sources_without_enriched_files": enrichment_failed,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))

    failed = False
    if len(github_sources) < args.min_github_sources:
        failed = True
    if len(collected_presets) < args.min_collected_presets:
        failed = True
    if len(enriched) < args.min_enriched_github_sources:
        failed = True
    if missing_local or github_without_preset:
        failed = True
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
