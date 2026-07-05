#!/usr/bin/env python3
"""Verify adapted HyperFrames presets and their preview assets."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKIP_IDS = {"text_3d_hero_title_local"}
REQUIRED_PACKAGE_FILES = ("index.html", "composition.html", "manifest.json", "params.example.json", "README.md")


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-count", type=int, default=10)
    parser.add_argument("--lint", action="store_true", help="Run `npx hyperframes lint` for each adapted preset.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    presets = load_json(ROOT / "05_registry/presets.json").get("presets", [])
    adapted = [
        preset
        for preset in presets
        if preset.get("status") == "adapted" and preset.get("id") not in SKIP_IDS
    ]
    failures: list[str] = []

    if len(adapted) != args.expected_count:
        failures.append(f"expected {args.expected_count} adapted presets, found {len(adapted)}")

    report = []
    for preset in adapted:
        preset_id = preset.get("id", "")
        package_path = ROOT / preset.get("hyperframes_path", "")
        preview_path = ROOT / preset.get("preview_mp4", "")
        thumbnail_path = ROOT / preset.get("thumbnail", "")
        missing_files = [
            name for name in REQUIRED_PACKAGE_FILES if not (package_path / name).exists()
        ]
        if missing_files:
            failures.append(f"{preset_id}: missing package files {missing_files}")
        if not preview_path.exists() or preview_path.stat().st_size < 10_000:
            failures.append(f"{preset_id}: preview mp4 missing or too small")
        if not thumbnail_path.exists() or thumbnail_path.stat().st_size < 1_000:
            failures.append(f"{preset_id}: thumbnail missing or too small")
        if not preset.get("editable_params"):
            failures.append(f"{preset_id}: editable_params missing")
        if not preset.get("source_ids"):
            failures.append(f"{preset_id}: source_ids missing")
        if args.lint:
            result = subprocess.run(
                ["npx", "hyperframes", "lint", str(package_path)],
                cwd=ROOT.parent,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
            if result.returncode != 0:
                failures.append(f"{preset_id}: lint failed\n{result.stdout}")
        report.append(
            {
                "id": preset_id,
                "category": preset.get("category", ""),
                "package": str(package_path.relative_to(ROOT)),
                "preview_size": preview_path.stat().st_size if preview_path.exists() else 0,
                "thumbnail_size": thumbnail_path.stat().st_size if thumbnail_path.exists() else 0,
            }
        )

    print(json.dumps({"adapted_count": len(adapted), "presets": report, "failures": failures}, ensure_ascii=False, indent=2))
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
