#!/usr/bin/env python3
"""Render the normal edit, then prepend a HyperFrames motion-composition shot."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MOTION_PROJECT = ROOT / "motion-library/text-motions/3d-hero-title"
BUNDLED_PYTHON = Path(
    "/Users/amos/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3"
)


def run(
    command: list[str],
    cwd: Path = ROOT,
    env: dict[str, str] | None = None,
    capture: bool = True,
) -> subprocess.CompletedProcess[str]:
    print(" ".join(command))
    if not capture:
        return subprocess.run(command, cwd=cwd, check=True, env=env)
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, env=env)
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    result.check_returncode()
    return result


def first_frame(source_video: Path, output: Path) -> Path:
    output.parent.mkdir(parents=True, exist_ok=True)
    run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-ss",
            "0",
            "-i",
            str(source_video),
            "-frames:v",
            "1",
            str(output),
        ]
    )
    return output


def render_base(args: argparse.Namespace, base_output: Path) -> None:
    python_bin = str(BUNDLED_PYTHON) if BUNDLED_PYTHON.exists() else sys.executable
    command = [
        python_bin,
        str(ROOT / "scripts/render_from_decision.py"),
        str(args.source_video),
        str(args.edit_decision),
        "--output",
        str(base_output),
        "--workdir",
        str(args.workdir / "base_segments"),
    ]
    if args.event_log:
        command.extend(["--event-log", str(args.event_log)])
    if args.value_track:
        command.extend(["--value-track", str(args.value_track)])
    try:
        run(command, capture=False)
    except subprocess.CalledProcessError:
        if intro_output.exists():
            print(f"HyperFrames subprocess failed; reusing existing intro: {intro_output}")
            return
        raise


def render_hyperframes_intro(args: argparse.Namespace, intro_output: Path, background_frame: Path) -> None:
    assets_dir = MOTION_PROJECT / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    local_background = assets_dir / "background.jpg"
    shutil.copyfile(background_frame, local_background)

    variables_path = args.workdir / "hyperframes_variables.json"
    variables_path.parent.mkdir(parents=True, exist_ok=True)
    variables_path.write_text(
        json.dumps(
            {
                "headline": args.headline,
                "themeColor": args.theme_color,
                "backgroundImage": "./assets/background.jpg",
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    proxy = os.environ.get("AILUNCH_PROXY") or os.environ.get("ALL_PROXY") or "http://127.0.0.1:57890"
    command = [
        "env",
        "-u",
        "HTTP_PROXY",
        "-u",
        "HTTPS_PROXY",
        "-u",
        "http_proxy",
        "-u",
        "https_proxy",
        f"HTTP_PROXY={proxy}",
        f"HTTPS_PROXY={proxy}",
        f"ALL_PROXY={proxy}",
        "npx",
        "hyperframes",
    ]
    command.extend(
        [
            "render",
            str(MOTION_PROJECT),
            "-o",
            str(intro_output),
            "--fps",
            str(args.fps),
            "--quality",
            args.quality,
            "--workers",
            "1",
            "--variables-file",
            str(variables_path),
        ]
    )
    try:
        run(command, capture=False)
    except subprocess.CalledProcessError:
        if intro_output.exists():
            print(f"HyperFrames subprocess failed; reusing existing intro: {intro_output}")
            return
        raise


def concat_intro_and_base(intro: Path, base: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-i",
            str(intro),
            "-i",
            str(base),
            "-filter_complex",
            "[0:v]fps=30,format=yuv420p[v0];"
            "[1:v]fps=30,scale=1920:1080,format=yuv420p[v1];"
            "[v0][v1]concat=n=2:v=1:a=0[v]",
            "-map",
            "[v]",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(output),
        ]
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render final video with a HyperFrames intro shot.")
    parser.add_argument("source_video", type=Path)
    parser.add_argument("edit_decision", type=Path)
    parser.add_argument("--output", "-o", type=Path, required=True)
    parser.add_argument("--event-log", type=Path)
    parser.add_argument("--value-track", type=Path)
    parser.add_argument("--workdir", type=Path, default=ROOT / "tmp/render/hyperframes_pipeline")
    parser.add_argument("--headline", default="Plan your perfect trip in seconds.")
    parser.add_argument("--theme-color", default="#7357FF")
    parser.add_argument("--background-frame", type=Path)
    parser.add_argument("--fps", default=30)
    parser.add_argument("--quality", default="draft")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    args.workdir.mkdir(parents=True, exist_ok=True)
    base_output = args.workdir / "base_edit.mp4"
    intro_output = args.workdir / "hyperframes_intro.mp4"
    background_frame = args.background_frame or first_frame(args.source_video, args.workdir / "background.jpg")

    render_hyperframes_intro(args, intro_output, background_frame)
    render_base(args, base_output)
    concat_intro_and_base(intro_output, base_output, args.output)


if __name__ == "__main__":
    main()
