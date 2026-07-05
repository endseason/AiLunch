#!/usr/bin/env python3
"""Render a rough-cut video from edit_decision.timeline[].trim.

This MVP renderer supports hard cuts, basic subtitles, and simple zoom crops.
Advanced motion, transitions, music, and value-track overlays belong to later
rendering passes.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any


DEFAULT_FONT = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
ZOOM_EMPHASIS = {"zoom", "pause_zoom"}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def require_segments(decision: dict[str, Any]) -> list[dict[str, Any]]:
    timeline = decision.get("timeline")
    if not isinstance(timeline, list) or not timeline:
        raise ValueError("edit_decision.timeline must be a non-empty list")

    for segment in timeline:
        segment_id = segment.get("segment_id", "<unknown>")
        trim = segment.get("trim")
        if not isinstance(trim, dict):
            raise ValueError(f"{segment_id} is missing trim")
        start = float(trim.get("start", -1))
        end = float(trim.get("end", -1))
        if start < 0 or end <= start:
            raise ValueError(f"{segment_id} has invalid trim: {trim}")
    return timeline


def run(command: list[str], dry_run: bool) -> None:
    print(" ".join(command))
    if dry_run:
        return
    subprocess.run(command, check=True)


def probe_video_size(source_video: Path) -> tuple[int, int]:
    command = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height",
        "-of",
        "json",
        str(source_video),
    ]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    data = json.loads(result.stdout)
    stream = data["streams"][0]
    return int(stream["width"]), int(stream["height"])


def index_events(event_log: dict[str, Any] | None) -> dict[str, dict[str, Any]]:
    if event_log is None:
        return {}
    return {event["event_id"]: event for event in event_log.get("events", [])}


def segment_offsets(segments: list[dict[str, Any]]) -> list[tuple[float, float]]:
    offsets = []
    cursor = 0.0
    for segment in segments:
        duration = float(segment["duration"])
        start = cursor
        end = cursor + duration
        offsets.append((start, end))
        cursor = end
    return offsets


def concat_file_line(path: Path) -> str:
    escaped = str(path.resolve()).replace("'", "'\\''")
    return f"file '{escaped}'"


def build_zoom_filter(segment: dict[str, Any], event: dict[str, Any] | None, video_size: tuple[int, int]) -> str | None:
    if segment.get("emphasis") not in ZOOM_EMPHASIS:
        return None

    video_width, video_height = video_size
    zoom = 1.22 if segment.get("emphasis") == "pause_zoom" else 1.14
    crop_width = round(video_width / zoom)
    crop_height = round(video_height / zoom)

    region = event.get("ui_region") if event else None
    if isinstance(region, dict):
        center_x = float(region.get("x", 0)) + float(region.get("w", 0)) / 2
        center_y = float(region.get("y", 0)) + float(region.get("h", 0)) / 2
    else:
        center_x = video_width / 2
        center_y = video_height / 2

    crop_x = max(0, min(video_width - crop_width, round(center_x - crop_width / 2)))
    crop_y = max(0, min(video_height - crop_height, round(center_y - crop_height / 2)))
    return f"crop={crop_width}:{crop_height}:{crop_x}:{crop_y},scale={video_width}:{video_height}"


def build_text_overlay(
    text: str,
    overlay_path: Path,
    font_path: Path,
    video_size: tuple[int, int],
    position: str,
    style: str,
    dry_run: bool,
) -> Path | None:
    if not text:
        return None

    if dry_run:
        return overlay_path

    try:
        from PIL import Image, ImageDraw, ImageFont
    except ModuleNotFoundError as error:
        raise RuntimeError(
            "Subtitle rendering requires Pillow. Use the bundled workspace Python "
            "or run with --no-subtitles."
        ) from error

    video_width, video_height = video_size
    image = Image.new("RGBA", video_size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    font_size = 54 if style == "hook" else 44
    font = ImageFont.truetype(str(font_path), font_size)
    text_box = draw.textbbox((0, 0), text, font=font)
    text_width = text_box[2] - text_box[0]
    text_height = text_box[3] - text_box[1]
    padding_x = 34 if style == "hook" else 30
    padding_y = 20 if style == "hook" else 18
    box_width = text_width + padding_x * 2
    box_height = text_height + padding_y * 2
    box_x = round((video_width - box_width) / 2)
    if position == "top":
        box_y = 52
    elif position == "center":
        box_y = round((video_height - box_height) / 2)
    else:
        box_y = video_height - box_height - 72
    radius = 12

    draw.rounded_rectangle(
        [box_x, box_y, box_x + box_width, box_y + box_height],
        radius=radius,
        fill=(0, 0, 0, 182 if style == "hook" else 166),
    )
    text_x = box_x + padding_x
    text_y = box_y + padding_y - text_box[1]
    draw.text((text_x, text_y), text, font=font, fill=(255, 255, 255, 255))
    image.save(overlay_path)
    return overlay_path


def active_value_overlays(
    value_track: dict[str, Any] | None,
    segment_start: float,
    segment_end: float,
) -> list[dict[str, Any]]:
    if not value_track:
        return []

    active = []
    for overlay in value_track.get("overlays", []):
        start = float(overlay["start"])
        end = float(overlay["end"])
        if end <= segment_start or start >= segment_end:
            continue
        active.append(
            {
                **overlay,
                "local_start": max(0.0, start - segment_start),
                "local_end": min(segment_end - segment_start, end - segment_start),
            }
        )
    return active


def build_video_filters(
    segment: dict[str, Any],
    event: dict[str, Any] | None,
    video_size: tuple[int, int],
    workdir: Path,
    font_path: Path,
    with_subtitles: bool,
    with_emphasis: bool,
    value_track: dict[str, Any] | None,
    segment_start: float,
    segment_end: float,
    dry_run: bool,
) -> tuple[str | None, list[tuple[Path, float, float]]]:
    filters = []
    if with_emphasis:
        zoom_filter = build_zoom_filter(segment, event, video_size)
        if zoom_filter:
            filters.append(zoom_filter)

    overlays: list[tuple[Path, float, float]] = []
    if with_subtitles:
        overlay_path = build_text_overlay(
            text=str(segment.get("subtitle", "")),
            overlay_path=workdir / f"{segment['segment_id']}_subtitle.png",
            font_path=font_path,
            video_size=video_size,
            position="bottom",
            style="claim",
            dry_run=dry_run,
        )
        if overlay_path:
            overlays.append((overlay_path, 0.0, segment_end - segment_start))

    for value_overlay in active_value_overlays(value_track, segment_start, segment_end):
        overlay_path = build_text_overlay(
            text=str(value_overlay["text"]),
            overlay_path=workdir / f"{segment['segment_id']}_{value_overlay['overlay_id']}.png",
            font_path=font_path,
            video_size=video_size,
            position=str(value_overlay.get("position", "top")),
            style=str(value_overlay.get("style", "note")),
            dry_run=dry_run,
        )
        if overlay_path:
            overlays.append((overlay_path, float(value_overlay["local_start"]), float(value_overlay["local_end"])))

    return ",".join(filters) if filters else None, overlays


def build_overlay_filter(video_filter: str | None, overlays: list[tuple[Path, float, float]]) -> str:
    if video_filter:
        parts = [f"[0:v]{video_filter}[base0]"]
        current = "base0"
    else:
        parts = []
        current = "0:v"

    for index, (_, start, end) in enumerate(overlays, start=1):
        output_label = "v" if index == len(overlays) else f"base{index}"
        parts.append(
            f"[{current}][{index}:v]overlay=0:0:format=auto:"
            f"enable='between(t,{start:.3f},{end:.3f})'[{output_label}]"
        )
        current = output_label
    return ";".join(parts)


def render_segments(
    source_video: Path,
    segments: list[dict[str, Any]],
    workdir: Path,
    events: dict[str, dict[str, Any]],
    video_size: tuple[int, int],
    font_path: Path,
    with_subtitles: bool,
    with_emphasis: bool,
    value_track: dict[str, Any] | None,
    dry_run: bool,
) -> list[Path]:
    workdir.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []
    offsets = segment_offsets(segments)

    for index, segment in enumerate(segments, start=1):
        segment_start, segment_end = offsets[index - 1]
        trim = segment["trim"]
        start = float(trim["start"])
        end = float(trim["end"])
        output = workdir / f"{index:03d}_{segment['segment_id']}.mp4"
        video_filter, overlays = build_video_filters(
            segment=segment,
            event=events.get(segment.get("source_event")),
            video_size=video_size,
            workdir=workdir,
            font_path=font_path,
            with_subtitles=with_subtitles,
            with_emphasis=with_emphasis,
            value_track=value_track,
            segment_start=segment_start,
            segment_end=segment_end,
            dry_run=dry_run,
        )
        duration = end - start
        command = [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-ss",
            f"{start:.3f}",
            "-to",
            f"{end:.3f}",
            "-i",
            str(source_video),
        ]
        for overlay_path, _, _ in overlays:
            command.extend(["-loop", "1", "-i", str(overlay_path)])

        if overlays:
            command.extend(
                [
                    "-filter_complex",
                    build_overlay_filter(video_filter, overlays),
                    "-map",
                    "[v]",
                    "-map",
                    "0:a?",
                    "-t",
                    f"{duration:.3f}",
                ]
            )
        else:
            command.extend(["-map", "0:v:0", "-map", "0:a?"])
            if video_filter:
                command.extend(["-vf", video_filter])
        command.extend([
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-movflags",
            "+faststart",
            str(output),
        ])
        run(command, dry_run)
        outputs.append(output)

    return outputs


def concat_segments(segment_paths: list[Path], output: Path, workdir: Path, dry_run: bool) -> None:
    concat_path = workdir / "concat.txt"
    if not dry_run:
        concat_path.write_text(
            "\n".join(concat_file_line(path) for path in segment_paths) + "\n",
            encoding="utf-8",
        )

    command = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "warning",
        "-fflags",
        "+genpts",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_path),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-movflags",
        "+faststart",
        str(output),
    ]
    run(command, dry_run)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render a rough-cut video from edit_decision JSON.")
    parser.add_argument("source_video", type=Path, help="Source screen recording.")
    parser.add_argument("edit_decision", type=Path, help="Path to edit_decision JSON.")
    parser.add_argument("--output", "-o", type=Path, required=True, help="Output MP4 path.")
    parser.add_argument("--event-log", type=Path, help="Optional event_log JSON for ui_region-aware zoom.")
    parser.add_argument("--value-track", type=Path, help="Optional value_track JSON for title/value overlays.")
    parser.add_argument("--font", type=Path, default=DEFAULT_FONT, help="Font path used by FFmpeg drawtext.")
    parser.add_argument(
        "--workdir",
        type=Path,
        default=Path("tmp/render/segments"),
        help="Directory for intermediate segment files.",
    )
    parser.add_argument("--no-subtitles", action="store_true", help="Disable subtitle rendering.")
    parser.add_argument("--no-emphasis", action="store_true", help="Disable zoom/pause_zoom rendering.")
    parser.add_argument("--dry-run", action="store_true", help="Print FFmpeg commands without running them.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    decision = load_json(args.edit_decision)
    event_log = load_json(args.event_log) if args.event_log else None
    value_track = load_json(args.value_track) if args.value_track else None
    segments = require_segments(decision)
    args.output.parent.mkdir(parents=True, exist_ok=True)

    segment_paths = render_segments(
        source_video=args.source_video,
        segments=segments,
        workdir=args.workdir,
        events=index_events(event_log),
        video_size=probe_video_size(args.source_video),
        font_path=args.font,
        with_subtitles=not args.no_subtitles,
        with_emphasis=not args.no_emphasis,
        value_track=value_track,
        dry_run=args.dry_run,
    )
    concat_segments(segment_paths, args.output, args.workdir, args.dry_run)


if __name__ == "__main__":
    main()
