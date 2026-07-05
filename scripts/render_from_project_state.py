#!/usr/bin/env python3
"""Render final video from unified project_state.json and motion preset registry."""

from __future__ import annotations

import argparse
import html
import json
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "motion-preset-library/05_registry/presets.json"
PRESET_ROOT = ROOT / "motion-preset-library"
FALLBACK_FONT = Path("/System/Library/Fonts/STHeiti Medium.ttc")
OVERLAY_GREEN = "00ff00"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def display_path(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT.resolve()))
    except ValueError:
        return str(resolved)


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


def hyperframes_env() -> dict[str, str]:
    env = os.environ.copy()
    for key in ["HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"]:
        env.pop(key, None)
    env.setdefault("NO_PROXY", "127.0.0.1,localhost,::1")
    env.setdefault("no_proxy", "127.0.0.1,localhost,::1")
    return env


def registry_by_id() -> dict[str, dict]:
    registry = load_json(REGISTRY_PATH) if REGISTRY_PATH.exists() else {"presets": []}
    return {preset.get("id", ""): preset for preset in registry.get("presets", []) if preset.get("id")}


def preset_package(preset: dict) -> Path | None:
    rel = preset.get("hyperframes_path")
    if not rel:
        return None
    package = (PRESET_ROOT / rel).resolve()
    if not (package / "index.html").exists():
        return None
    return package


def shot_preset(shot: dict, presets: dict[str, dict]) -> dict | None:
    if shot.get("type") == "cta_card" and not shot.get("text_motion_id"):
        return presets.get("cta_logo_sting_001") or presets.get("apple_minimal_reveal_001") or next(iter(presets.values()), None)
    for key in ("text_motion_id", "shot_motion_id"):
        preset_id = shot.get(key)
        if preset_id and preset_id in presets:
            return presets[preset_id]
    return presets.get("apple_minimal_reveal_001") or next(iter(presets.values()), None)


def shot_text(shot: dict, index: int) -> str:
    return str(shot.get("text") or shot.get("subtitle") or shot.get("narrative_role") or f"Shot {index + 1}").strip()


def render_hyperframes_shot(
    package: Path,
    preset: dict,
    shot: dict,
    output: Path,
    variables_path: Path,
    fps: int,
    quality: str,
    index: int,
) -> None:
    editable = preset.get("editable_params", {})
    duration = float(shot.get("duration") or preset.get("duration_default") or editable.get("duration") or 2.4)
    text = shot_text(shot, index)
    variables = {
        **editable,
        "headline": text,
        "subtitle": " ",
        "eyebrow": "",
        "duration": duration,
        "brand_color": editable.get("brand_color") or editable.get("themeColor") or "#7C5CFF",
        "accent_color": editable.get("accent_color") or "#40E0D0",
    }
    write_json(variables_path, variables)
    command = [
        "npx",
        "hyperframes",
        "render",
        str(package),
        "-o",
        str(output.resolve()),
        "--quality",
        quality,
        "--fps",
        str(fps),
        "--workers",
        "1",
        "--variables-file",
        str(variables_path.resolve()),
    ]
    run(command, env=hyperframes_env(), capture=False)


def write_overlay_composition(
    shot: dict,
    preset: dict | None,
    package_dir: Path,
    duration: float,
    index: int,
) -> Path:
    text = html.escape(shot_text(shot, index))
    role = html.escape(str(shot.get("narrative_role") or "feature"))
    preset_id = html.escape(str((preset or {}).get("id") or shot.get("text_motion_id") or "minimal"))
    style_class = "decode" if "decode" in preset_id else "minimal"
    if "glitch" in preset_id or role == "trigger":
        style_class = "impact"
    if role in {"reveal", "proof"}:
        style_class = "proof"
    package_dir.mkdir(parents=True, exist_ok=True)
    index_html = package_dir / "index.html"
    index_html.write_text(
        f"""<!doctype html>
<html>
  <head>
    <meta charset=\"utf-8\" />
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
    <title>Launch Overlay</title>
    <style>
      :root {{ --duration: {duration:.3f}s; --brand: #7c5cff; --accent: #40e0d0; }}
      html, body {{ width:100%; height:100%; margin:0; overflow:hidden; background:#{OVERLAY_GREEN}; font-family: Inter, \"SF Pro Display\", -apple-system, BlinkMacSystemFont, \"PingFang SC\", sans-serif; }}
      @font-face {{ font-family:\"PingFang SC\"; src:local(\"PingFang SC\"); }}
      #stage {{ position:relative; width:1920px; height:1080px; overflow:hidden; background:#{OVERLAY_GREEN}; }}
      .caption {{
        position:absolute; left:50%; bottom:88px; transform:translate(-50%, 32px) scale(.96);
        max-width:1280px; padding:26px 40px; border-radius:30px;
        color:#fff; background:linear-gradient(135deg,rgba(24,28,38,.92),rgba(16,20,30,.88)); border:1px solid rgba(255,255,255,.12);
        box-shadow:0 8px 48px rgba(0,0,0,.44);
        text-shadow:0 1px 6px rgba(0,0,0,.3);
        font-size:58px; line-height:1.14; font-weight:780; letter-spacing:0; text-align:center;
        opacity:0; filter:blur(12px); animation:captionIn .56s cubic-bezier(.16,.9,.2,1) .16s forwards, captionOut .42s ease-in calc(var(--duration) - .44s) forwards;
        backdrop-filter:blur(4px);
      }}
      .shine {{ display:none; }}
      body.minimal .shine {{ opacity:0; }}
      body.decode .caption {{ font-family:\"SF Mono\", ui-monospace, Menlo, monospace; text-shadow:0 0 22px rgba(64,224,208,.55),0 1px 6px rgba(0,0,0,.3); }}
      body.impact .caption {{ bottom:104px; font-size:68px; text-transform:none; background:linear-gradient(135deg,rgba(12,14,22,.94),rgba(8,10,18,.90)); animation:impactIn .42s cubic-bezier(.16,.9,.2,1) .10s forwards, captionOut .36s ease-in calc(var(--duration) - .40s) forwards; }}
      body.proof .caption {{ bottom:82px; background:rgba(255,255,255,.96); color:#111827; box-shadow:0 8px 48px rgba(0,0,0,.36); border-color:rgba(255,255,255,.5); text-shadow:none; }}
      @keyframes captionIn {{ to {{ opacity:1; filter:blur(0); transform:translate(-50%,0) scale(1); }} }}
      @keyframes impactIn {{ 0% {{ opacity:0; transform:translate(-50%,28px) scale(.88); filter:blur(14px); }} 76% {{ opacity:1; transform:translate(-50%,-4px) scale(1.04); filter:blur(0); }} 100% {{ opacity:1; transform:translate(-50%,0) scale(1); filter:blur(0); }} }}
      @keyframes captionOut {{ to {{ opacity:0; transform:translate(-50%,-18px) scale(.985); filter:blur(10px); }} }}
      @keyframes sweep {{ 0% {{ left:-36%; opacity:0; }} 20% {{ opacity:.75; }} 100% {{ left:104%; opacity:0; }} }}
    </style>
  </head>
  <body class=\"{style_class}\">
    <div id=\"stage\" data-composition-id=\"launch_overlay_{index + 1:03d}\" data-width=\"1920\" data-height=\"1080\" data-duration=\"{duration:.3f}\" data-start=\"0\">
      <div class=\"shine\"></div>
      <div class=\"caption\">{text}</div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines[\"launch_overlay_{index + 1:03d}\"] = {{ seek(){{}}, pause(){{}}, play(){{}} }};
    </script>
  </body>
</html>
""",
        encoding="utf-8",
    )
    return package_dir


def render_overlay_motion(
    shot: dict,
    preset: dict | None,
    output: Path,
    workdir: Path,
    duration: float,
    fps: int,
    quality: str,
    index: int,
) -> None:
    package = write_overlay_composition(shot, preset, workdir / f"overlay_comp_{index + 1:03d}", duration, index)
    command = [
        "npx",
        "hyperframes",
        "render",
        str(package),
        "-o",
        str(output.resolve()),
        "--quality",
        quality,
        "--fps",
        str(fps),
        "--workers",
        "1",
    ]
    run(command, env=hyperframes_env(), capture=False)


def render_fallback_card(shot: dict, output: Path, duration: float, index: int) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-f",
            "lavfi",
            "-i",
            f"color=c=#10131b:s=1920x1080:d={duration:.3f}:r=30",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            str(output),
        ]
    )


def resolve_project_path(value: str | None) -> Path | None:
    if not value:
        return None
    path = Path(value)
    if not path.is_absolute():
        path = ROOT / path
    return path.resolve()


def active_video_path(state: dict) -> Path | None:
    source = state.get("source", {})
    for key in ("active_video", "selected_core_clip", "trimmed_video", "raw_video"):
        path = resolve_project_path(source.get(key))
        if path and path.exists():
            return path
    return None


def trim_seconds(shot: dict) -> tuple[float, float]:
    trim = shot.get("trim") or {}
    start = float(trim.get("start") or 0)
    end = float(trim.get("end") or 0)
    duration = float(shot.get("duration") or 0)
    if end <= start:
        end = start + (duration if duration > 0 else 2.0)
    return max(0, start), max(0.2, end - start)


def screen_motion_filter(shot: dict, fps: int) -> str:
    role = str(shot.get("narrative_role") or "")
    emphasis = str(shot.get("emphasis") or "")
    scale = "1980:1114"
    travel = "12"
    if role in {"trigger", "reveal", "proof"} or emphasis in {"zoom", "pause_zoom"}:
        scale = "2020:1136"
        travel = "22"
    return (
        f"fps={fps},"
        f"scale={scale},"
        f"crop=1920:1080:(iw-ow)/2+{travel}*sin(n/48):(ih-oh)/2"
    )


def render_screen_base(shot: dict, source_video: Path, output: Path, fps: int) -> None:
    start, duration = trim_seconds(shot)
    output.parent.mkdir(parents=True, exist_ok=True)
    motion = screen_motion_filter(shot, fps)
    filter_complex = (
        "[0:v]split=2[raw_bg][raw_fg];"
        "[raw_bg]scale=1920:1080:force_original_aspect_ratio=increase,"
        "crop=1920:1080,boxblur=24:1,eq=brightness=-0.055:saturation=0.82[bg];"
        "[raw_fg]scale=1620:912:force_original_aspect_ratio=decrease,"
        "pad=1660:936:(ow-iw)/2:(oh-ih)/2:color=#0b0d12[fg];"
        "[bg][fg]overlay=130:72,"
        "drawbox=x=130:y=72:w=1660:h=936:color=white@0.20:t=2,"
        "drawbox=x=130:y=72:w=1660:h=936:color=black@0.24:t=3,"
        "drawbox=x=0:y=850:w=1920:h=230:color=black@0.12:t=fill,"
        "drawbox=x=0:y=970:w=1920:h=110:color=black@0.22:t=fill,"
        f"{motion},format=yuv420p[v]"
    )
    run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-ss",
            f"{start:.3f}",
            "-t",
            f"{duration:.3f}",
            "-i",
            str(source_video),
            "-an",
            "-filter_complex",
            filter_complex,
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
            str(output),
        ]
    )


def composite_overlay(base: Path, overlay: Path, output: Path) -> None:
    run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-i",
            str(base),
            "-i",
            str(overlay),
            "-filter_complex",
            f"[1:v]chromakey=0x{OVERLAY_GREEN}:0.18:0.08[ck];[0:v][ck]overlay=0:0:format=auto,format=yuv420p[v]",
            "-map",
            "[v]",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            str(output),
        ]
    )


def render_screen_clip(
    shot: dict,
    source_video: Path,
    output: Path,
    preset: dict | None,
    workdir: Path,
    fps: int,
    quality: str,
    index: int,
) -> dict:
    _, duration = trim_seconds(shot)
    base = workdir / f"shot_{index + 1:03d}_base.mp4"
    overlay = workdir / f"shot_{index + 1:03d}_overlay.mp4"
    render_screen_base(shot, source_video, base, fps)
    if shot_text(shot, index):
        render_overlay_motion(shot, preset, overlay, workdir, duration, fps, quality, index)
        composite_overlay(base, overlay, output)
        return {"base": display_path(base), "overlay": display_path(overlay)}
    base.replace(output)
    return {"base": display_path(output), "overlay": ""}





def get_clip_duration(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True
    )
    for line in result.stdout.split('\n'):
        line = line.strip()
        if line:
            return float(line)
    return 0.0


def crossfade_videos(parts: list[Path], output: Path, workdir: Path, transition_duration: float = 0.12) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    if not parts:
        return
    if len(parts) == 1:
        import shutil
        shutil.copy(str(parts[0]), str(output))
        return
    durations = [get_clip_duration(p) for p in parts]
    input_args = []
    for p in parts:
        input_args.extend(["-i", str(p)])
    filters = []
    for i in range(len(parts) - 1):
        offset = max(0.0, sum(durations[:i + 1]) - (i + 1) * transition_duration)
        prev = "[0:v]" if i == 0 else f"[t{i}]"
        out = "[vf]" if i >= len(parts) - 2 else f"[t{i + 1}]"
        filters.append(f"{prev}[{i + 1}:v]xfade=transition=fade:duration={transition_duration}:offset={offset}{out}")
    filters.append("[vf]fps=24,format=yuv420p[v]")
    run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "warning"]
        + input_args
        + ["-filter_complex", ";".join(filters), "-map", "[v]",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           str(output)]
    )


def build_quality_checks(shots: list[dict], render_plan: dict) -> dict:
    durations = [float(item.get("duration") or 0) for item in render_plan.get("shots", [])]
    total = sum(durations)
    screen_items = [item for item in render_plan.get("shots", []) if item.get("type") == "screen_clip"]
    text_lengths = [len(shot_text(shot, index)) for index, shot in enumerate(shots) if shot_text(shot, index)]
    placeholder_copy = {"setup", "trigger", "reveal", "proof", "ending", "结果证明", "震撼首发", "点击生成", "结果出现"}
    screen_texts = [
        shot_text(shot, index)
        for index, shot in enumerate(shots)
        if shot.get("type") == "screen_clip"
    ]
    checks = [
        {
            "id": "duration_launch_range",
            "label": "12-25s launch duration",
            "ok": 12 <= total <= 25,
            "value": round(total, 2),
        },
        {
            "id": "has_value_card",
            "label": "starts with value claim",
            "ok": any(shot.get("type") == "value_card" for shot in shots),
        },
        {
            "id": "has_screen_proof",
            "label": "contains real product footage",
            "ok": len(screen_items) >= 2,
            "value": len(screen_items),
        },
        {
            "id": "has_cta",
            "label": "ends with CTA card",
            "ok": any(shot.get("type") == "cta_card" for shot in shots),
        },
        {
            "id": "screen_overlay_enabled",
            "label": "screen clips include motion text overlays",
            "ok": bool(screen_items) and all(item.get("overlay") for item in screen_items),
        },
        {
            "id": "short_caption_copy",
            "label": "captions are short enough to scan",
            "ok": all(length <= 18 for length in text_lengths),
            "value": max(text_lengths) if text_lengths else 0,
        },
        {
            "id": "value_oriented_copy",
            "label": "screen captions are value-oriented, not event labels",
            "ok": all(text and text not in placeholder_copy and len(text) > 4 for text in screen_texts),
            "value": screen_texts,
        },
        {
            "id": "no_long_dead_clip",
            "label": "no screen clip exceeds 4s",
            "ok": all(
                float(item.get("duration") or 0) <= 4
                for item in render_plan.get("shots", [])
                if item.get("type") == "screen_clip"
            ),
        },
    ]
    return {
        "score": sum(1 for check in checks if check["ok"]),
        "total": len(checks),
        "checks": checks,
    }


def render_project_state(args: argparse.Namespace) -> None:
    state = load_json(args.project_state)
    presets = registry_by_id()
    shots = state.get("shots", [])
    if not shots:
        raise ValueError("project_state.shots is empty")
    source_video = active_video_path(state)

    args.workdir.mkdir(parents=True, exist_ok=True)
    rendered_parts: list[Path] = []
    render_plan = {"source": str(args.project_state), "shots": []}

    for index, shot in enumerate(shots):
        preset = shot_preset(shot, presets)
        package = preset_package(preset or {})
        output = args.workdir / f"shot_{index + 1:03d}.mp4"
        variables_path = args.workdir / f"shot_{index + 1:03d}_variables.json"
        if shot.get("type") == "screen_clip":
            _, duration = trim_seconds(shot)
        else:
            duration = float((preset or {}).get("duration_default") or shot.get("duration") or 2.4)
        plan_item = {
            "shot_id": shot.get("shot_id", f"shot_{index + 1:03d}"),
            "type": shot.get("type", "screen_clip"),
            "text": shot_text(shot, index),
            "duration": duration,
            "preset_id": (preset or {}).get("id", ""),
            "preset_package": display_path(package) if package else "",
            "output": display_path(output),
        }
        try:
            if shot.get("type") == "screen_clip":
                if source_video is None:
                    raise ValueError("Missing active source video for screen clip")
                clip_parts = render_screen_clip(shot, source_video, output, preset, args.workdir, args.fps, args.quality, index)
                plan_item["status"] = "screen_clip"
                plan_item["source_video"] = display_path(source_video)
                plan_item.update(clip_parts)
            elif package is None or preset is None:
                raise ValueError("Missing HyperFrames preset package")
            else:
                render_hyperframes_shot(package, preset, shot, output, variables_path, args.fps, args.quality, index)
                plan_item["status"] = "hyperframes_card"
        except Exception as error:
            if not args.allow_fallback:
                raise RuntimeError(
                    "HyperFrames render failed inside the project-state renderer. "
                    "Run the UI server outside the sandbox or enable --allow-fallback for placeholder output."
                ) from error
            print(f"Shot {index + 1} HyperFrames render failed, using fallback card: {error}", file=sys.stderr)
            render_fallback_card(shot, output, duration, index)
            plan_item["status"] = "fallback_card"
            plan_item["error"] = str(error)
        rendered_parts.append(output)
        render_plan["shots"].append(plan_item)

    crossfade_videos(rendered_parts, args.output, args.workdir)
    render_plan["output"] = display_path(args.output)
    render_plan["quality_checks"] = build_quality_checks(shots, render_plan)
    write_json(args.workdir / "render_plan.json", render_plan)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render final video from project_state.json.")
    parser.add_argument("project_state", type=Path)
    parser.add_argument("--output", "-o", type=Path, required=True)
    parser.add_argument("--workdir", type=Path, default=ROOT / "tmp/render/project_state_render")
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--quality", default="draft")
    parser.add_argument("--allow-fallback", action="store_true")
    return parser.parse_args()


def main() -> None:
    render_project_state(parse_args())


if __name__ == "__main__":
    main()
