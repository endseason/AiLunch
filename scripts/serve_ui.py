#!/usr/bin/env python3
"""Serve the MVP review UI and connect it to local pipeline artifacts."""

from __future__ import annotations

import json
import mimetypes
import subprocess
import sys
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse, parse_qs


ROOT = Path(__file__).resolve().parents[1]
UI_ROOT = ROOT / "ui_prototype"
MOTION_LIBRARY_ROOT = ROOT / "motion-library"
MOTION_REGISTRY = MOTION_LIBRARY_ROOT / "registry.json"
MOTION_PRESET_LIBRARY_ROOT = ROOT / "motion-preset-library"
MOTION_PRESET_REGISTRY = MOTION_PRESET_LIBRARY_ROOT / "05_registry/presets.json"

EVENT_LOG = ROOT / "tmp/qwen/demo_event_log_qwen_vl_plus_16f.json"
DIRECTOR_BRIEF = ROOT / "tmp/qwen/demo_director_brief_llm_qwen_plus_v2.json"
EDIT_DECISION = ROOT / "tmp/qwen/demo_edit_decision_llm_qwen_plus_v4.json"
VALUE_TRACK = ROOT / "tmp/qwen/demo_value_track_baseline.json"
SOURCE_VIDEO = ROOT / "demo.mov"
RENDER_OUTPUT = ROOT / "tmp/render/ui_generated_hyperframes_final.mp4"
RENDER_WORKDIR = ROOT / "tmp/render/ui_generated_segments"
FRAME_DIR = ROOT / "tmp/qwen/frames_16f"
UPLOAD_DIR = ROOT / "tmp/ui_uploads"
EDITS_PATH = ROOT / "tmp/ui_pipeline" / "user_edits.json"
PROJECT_STATE = ROOT / "tmp/ui_pipeline" / "project_state.json"
PROJECT_INPUT = UPLOAD_DIR / "project_input.json"
CLIP_DIR = UPLOAD_DIR / "clips"
SELECTED_CORE_CLIP = CLIP_DIR / "selected_core_clip.mp4"
ANALYZE_DIR = ROOT / "tmp/ui_pipeline"
ANALYZE_EVENT_LOG = ANALYZE_DIR / "event_log.json"
ANALYZE_DIRECTOR_BRIEF = ANALYZE_DIR / "director_brief.json"
ANALYZE_EDIT_DECISION = ANALYZE_DIR / "edit_decision.json"
ANALYZE_VALUE_TRACK = ANALYZE_DIR / "value_track.json"
ANALYZE_FRAMES = ANALYZE_DIR / "frames"
CLIP_SELECTION = ANALYZE_DIR / "clip_selection.json"
COARSE_FRAMES = ANALYZE_DIR / "coarse_frames"
BUNDLED_PYTHON = Path(
    "/Users/amos/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3"
)

EXISTING_RENDERS = [
    ROOT / "tmp/render/ui_generated_hyperframes_final.mp4",
    ROOT / "tmp/render/ui_generated_preview.mp4",
    ROOT / "tmp/render/demo_mvp_cut_value_track.mp4",
    ROOT / "tmp/render/demo_mvp_cut_styled.mp4",
    ROOT / "tmp/render/demo_mvp_cut.mp4",
]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_edits() -> dict:
    if EDITS_PATH.exists():
        edits = load_json(EDITS_PATH)
        edits.setdefault("highlights", {})
        edits.setdefault("notes", {})
        edits.setdefault("subtitles", {})
        edits.setdefault("merged", [])
        edits.setdefault("motion_assignments", {})
        return edits
    return {"highlights": {}, "notes": {}, "subtitles": {}, "merged": [], "motion_assignments": {}}


def save_edits(edits: dict) -> None:
    write_json(EDITS_PATH, edits)


def load_motion_registry() -> dict:
    if MOTION_REGISTRY.exists():
        return load_json(MOTION_REGISTRY)
    return {"version": "0.0.0", "styles": [], "presets": []}


def normalize_motion_type(raw_type: str) -> str:
    return {
        "text": "text_motion",
        "text_motion": "text_motion",
        "shot": "shot_motion",
        "shot_motion": "shot_motion",
        "transition": "transition",
    }.get(raw_type, raw_type)


def motion_presets(style: str = "", preset_type: str = "") -> list[dict]:
    registry = load_motion_registry()
    normalized_type = normalize_motion_type(preset_type)
    presets = registry.get("presets", [])
    if normalized_type:
        presets = [preset for preset in presets if preset.get("type") == normalized_type]
    if style:
        style_presets = [
            preset for preset in presets
            if style in preset.get("compatible_styles", [])
        ]
        if style_presets:
            presets = style_presets
    return presets


def load_motion_preset_library_registry() -> dict:
    if MOTION_PRESET_REGISTRY.exists():
        return load_json(MOTION_PRESET_REGISTRY)
    return {"version": "0.0.0", "presets": []}


def library_category_to_type(category: str) -> str:
    return {
        "text": "text_motion",
        "scene": "shot_motion",
        "shot": "shot_motion",
        "transition": "transition",
    }.get(category, category)


def library_path_url(relative_path: str | None) -> str | None:
    if not relative_path:
        return None
    path = (MOTION_PRESET_LIBRARY_ROOT / relative_path).resolve()
    try:
        path.relative_to(ROOT.resolve())
    except ValueError:
        return None
    return media_url(path)


def normalize_library_preset(preset: dict) -> dict | None:
    hyperframes_path = preset.get("hyperframes_path") or ""
    package_dir = (MOTION_PRESET_LIBRARY_ROOT / hyperframes_path).resolve() if hyperframes_path else None
    index_html = package_dir / "index.html" if package_dir else None
    if index_html is not None and not index_html.exists():
        return None

    category = preset.get("category", "")
    preset_type = library_category_to_type(category)
    preview_url = library_path_url(preset.get("preview_mp4"))
    thumbnail_url = library_path_url(preset.get("thumbnail"))
    best_for = preset.get("best_for", [])
    traits = preset.get("motion_traits", [])
    styles = preset.get("visual_style", [])
    return {
        "id": preset.get("id", ""),
        "name": preset.get("name") or preset.get("id", ""),
        "type": preset_type,
        "category": category,
        "subcategory": preset.get("subcategory", ""),
        "status": preset.get("status", ""),
        "best_for": best_for,
        "visual_style": styles,
        "motion_traits": traits,
        "duration": preset.get("duration_default", 2.4),
        "strength": min(5, max(1, len(traits) or 3)),
        "desc": " / ".join(best_for[:2]) or "Launch video motion preset",
        "preview": preview_url,
        "thumbnail": thumbnail_url,
        "composition_path": hyperframes_path,
        "composition_url": "/media/" + (MOTION_PRESET_LIBRARY_ROOT / hyperframes_path / "index.html").relative_to(ROOT).as_posix(),
        "editable_params": preset.get("editable_params", {}),
        "commercial_safe": bool(preset.get("commercial_safe")),
        "license_note": preset.get("license_note", ""),
        "source": "motion-preset-library",
    }


def motion_preset_library_presets(preset_type: str = "", limit: int | None = None) -> list[dict]:
    normalized_type = normalize_motion_type(preset_type)
    registry = load_motion_preset_library_registry()
    presets = []
    for preset in registry.get("presets", []):
        item = normalize_library_preset(preset)
        if item is None or not item.get("id"):
            continue
        if normalized_type and item.get("type") != normalized_type:
            continue
        presets.append(item)
    if limit:
        return presets[:limit]
    return presets


def recommend_motion_preset_library(payload: dict) -> list[dict]:
    query_terms = " ".join(
        str(payload.get(key, ""))
        for key in ["product_type", "productType", "scene_type", "sceneRole", "tone", "style", "headline"]
    ).lower()
    preset_type = payload.get("type") or payload.get("preset_type") or "text_motion"
    presets = motion_preset_library_presets(preset_type)

    def score(preset: dict) -> tuple[int, str]:
        haystack = " ".join(
            [
                preset.get("name", ""),
                preset.get("subcategory", ""),
                " ".join(preset.get("best_for", [])),
                " ".join(preset.get("visual_style", [])),
                " ".join(preset.get("motion_traits", [])),
            ]
        ).lower()
        value = 0
        for term in query_terms.replace("/", " ").split():
            if term and term in haystack:
                value += 2
        if preset.get("status") == "adapted":
            value += 2
        if preset.get("commercial_safe"):
            value += 1
        return (-value, preset.get("id", ""))

    return sorted(presets, key=score)[: int(payload.get("limit") or 6)]


def recommend_motion_presets(payload: dict) -> list[str]:
    style = payload.get("selectedStyle") or payload.get("style") or ""
    preset_type = normalize_motion_type(payload.get("type") or "text_motion")
    scene_role = payload.get("sceneRole") or payload.get("scene_role") or ""
    recommended_for = payload.get("recommendedFor") or payload.get("recommended_for") or ""
    presets = motion_presets(style, preset_type)

    def score(preset: dict) -> tuple[int, str]:
        value = 0
        if scene_role and scene_role in preset.get("recommended_scene_roles", []):
            value += 3
        if recommended_for and recommended_for in preset.get("recommended_for", []):
            value += 3
        if style and style in preset.get("compatible_styles", []):
            value += 1
        return (-value, preset.get("id", ""))

    return [preset.get("id", "") for preset in sorted(presets, key=score) if preset.get("id")][:4]


def highlight_groups(highlights: dict) -> tuple[list[str], list[str], list[str]]:
    main = [eid for eid, action in highlights.items() if action in {"main", "primary"}]
    auxiliary = [eid for eid, action in highlights.items() if action in {"auxiliary", "support", "highlight"}]
    skipped = [eid for eid, action in highlights.items() if action in {"skip", "ignore"}]
    return main, auxiliary, skipped


def apply_highlight_edits_to_brief(brief: dict, highlights: dict, event_log: dict | None = None) -> dict:
    if not highlights:
        return brief

    main, auxiliary, skipped = highlight_groups(highlights)
    user_highlights = (main[:1] + auxiliary[:2])[:3]
    if user_highlights:
        brief["highlight_events"] = user_highlights
        brief["primary_event"] = user_highlights[0]
        brief["supporting_events"] = user_highlights[1:]

    if skipped:
        existing = brief.get("ignore_points", [])
        event_by_id = {
            event.get("event_id"): event
            for event in (event_log or {}).get("events", [])
        }
        skip_points = [
            event_by_id.get(event_id, {}).get("description") or event_id
            for event_id in skipped
        ]
        brief["ignore_points"] = existing + [pt for pt in skip_points if pt not in existing]
    return brief


def apply_edits(state: dict) -> dict:
    edits = load_edits()
    brief = state.get("director_brief", {})
    highlights = edits.get("highlights", {})
    if highlights:
        state["director_brief"] = apply_highlight_edits_to_brief(
            brief,
            highlights,
            state.get("event_log", {}),
        )
    notes = edits.get("notes", {})
    if notes:
        for event in state.get("event_log", {}).get("events", []):
            if event["event_id"] in notes:
                event["user_note"] = notes[event["event_id"]]
    subtitle_edits = edits.get("subtitles", {})
    if subtitle_edits:
        for seg in state.get("edit_decision", {}).get("timeline", []):
            if seg["segment_id"] in subtitle_edits:
                seg["subtitle"] = subtitle_edits[seg["segment_id"]]
    merged = set(edits.get("merged", []))
    if merged:
        timeline = state.get("edit_decision", {}).get("timeline", [])
        state["edit_decision"]["timeline"] = [s for s in timeline if s["segment_id"] not in merged]
    return state


def merged_edit_decision_path() -> Path:
    return ANALYZE_DIR / "edit_decision_merged.json"


def write_merged_edit_decision(state: dict) -> Path:
    merged = apply_edits({**state})
    path = merged_edit_decision_path()
    write_json(path, merged.get("edit_decision", {}))
    return path

def latest_upload(kind: str) -> Path | None:
    folder = UPLOAD_DIR / kind
    if not folder.exists():
        return None
    files = [path for path in folder.iterdir() if path.is_file()]
    if not files:
        return None
    return max(files, key=lambda path: path.stat().st_mtime)


def project_input() -> dict:
    if PROJECT_INPUT.exists():
        return load_json(PROJECT_INPUT)
    return {
        "product_description": "AI 自动帮用户规划旅行路线。",
        "value_focus": "不用查攻略，一键生成完整行程。",
    }


def media_url(path: Path | None) -> str | None:
    if path is None or not path.exists():
        return None
    return "/media/" + path.resolve().relative_to(ROOT).as_posix()


def rel_path(path: Path | None) -> str:
    if path is None:
        return ""
    try:
        return str(path.resolve().relative_to(ROOT.resolve()))
    except ValueError:
        return str(path)


def latest_render() -> Path | None:
    for path in EXISTING_RENDERS:
        if path.exists():
            return path
    return None


def render_python() -> str:
    if BUNDLED_PYTHON.exists():
        return str(BUNDLED_PYTHON)
    return sys.executable


def pipeline_env() -> dict[str, str]:
    env = os.environ.copy()
    proxy = env.get("AILUNCH_PROXY") or env.get("ALL_PROXY") or "http://127.0.0.1:57890"
    if proxy:
        env["HTTP_PROXY"] = proxy
        env["HTTPS_PROXY"] = proxy
        env["ALL_PROXY"] = proxy
        env["http_proxy"] = proxy
        env["https_proxy"] = proxy
        env["all_proxy"] = proxy
        env.setdefault("NO_PROXY", "127.0.0.1,localhost,::1")
        env.setdefault("no_proxy", "127.0.0.1,localhost,::1")
    return env


def active_event_log() -> Path:
    return ANALYZE_EVENT_LOG if ANALYZE_EVENT_LOG.exists() else EVENT_LOG


def active_director_brief() -> Path:
    return ANALYZE_DIRECTOR_BRIEF if ANALYZE_DIRECTOR_BRIEF.exists() else DIRECTOR_BRIEF


def active_edit_decision() -> Path:
    return ANALYZE_EDIT_DECISION if ANALYZE_EDIT_DECISION.exists() else EDIT_DECISION


def active_value_track() -> Path:
    return ANALYZE_VALUE_TRACK if ANALYZE_VALUE_TRACK.exists() else VALUE_TRACK


def active_frames_dir() -> Path:
    return ANALYZE_FRAMES if ANALYZE_FRAMES.exists() else FRAME_DIR


def active_source_video() -> Path:
    input_data = project_input()
    selected_core_clip = input_data.get("selected_core_clip")
    if selected_core_clip:
        candidate = ROOT / str(selected_core_clip)
        if candidate.exists():
            return candidate
    trimmed_video = input_data.get("trimmed_video")
    if trimmed_video:
        candidate = ROOT / str(trimmed_video)
        if candidate.exists():
            return candidate
    return latest_upload("videos") or SOURCE_VIDEO


def active_source_type(input_data: dict, uploaded_video: Path | None) -> str:
    if input_data.get("selected_core_clip") and (ROOT / str(input_data["selected_core_clip"])).exists():
        return "selected_core_clip"
    if input_data.get("trimmed_video") and (ROOT / str(input_data["trimmed_video"])).exists():
        return "trimmed_video"
    if uploaded_video is not None:
        return "uploaded_video"
    return "demo_video"


def compact_topic(text: str) -> str:
    text = str(text or "").strip()
    for prefix in ["AI自动生成", "AI 自动生成", "AI一键生成", "AI 一键生成", "自动生成"]:
        if text.startswith(prefix) and len(text) > len(prefix) + 2:
            return text[len(prefix):].strip()
    return text[:12] if len(text) > 12 else text


def launch_copy_topic(director_brief: dict, input_data: dict, state: dict, event_log: dict) -> str:
    haystack = " ".join(
        [
            str(director_brief.get("core_claim", "")),
            str(input_data.get("product_description", "")),
            str(input_data.get("value_focus", "")),
            " ".join(str(event.get("description", "")) for event in event_log.get("events", [])),
        ]
    )
    if "非遗" in haystack or "剧本杀" in haystack:
        return "非遗剧本杀"
    if "旅行" in haystack or "行程" in haystack or "路线" in haystack:
        return "旅行计划"
    if "减脂" in haystack or "健康" in haystack:
        return "健康减脂计划"
    return compact_topic(director_brief.get("core_claim") or input_data.get("value_focus") or state.get("value_focus") or "产品结果")


def looks_like_placeholder_copy(text: str, topic: str) -> bool:
    text = str(text or "").strip()
    if not text:
        return True
    generic = {"setup", "trigger", "reveal", "proof", "ending", "结果证明", "震撼首发", "点击生成", "结果出现"}
    if text in generic:
        return True
    if len(text) <= 4 and text not in {topic, compact_topic(topic)}:
        return True
    return False


def launch_copy_for_segment(segment: dict, event: dict | None, topic: str, director_brief: dict) -> str:
    role = str(segment.get("narrative_role") or "")
    event_type = str((event or {}).get("type") or "")
    description = str((event or {}).get("description") or segment.get("rationale") or "")

    if role == "setup":
        if "欢迎" in description or "启动" in description:
            return f"开启{topic}体验"
        if "输入" in description or event_type == "text_input":
            return "输入核心需求"
        return f"进入{topic}场景"
    if role == "trigger":
        if "问题" in description:
            return "AI 开始生成问题"
        return "一键开始生成"
    if role == "reveal":
        if "问题" in description and "非遗" in topic:
            return "非遗问题自动生成"
        if "路线" in description:
            return "路线自动规划好"
        return f"{compact_topic(topic)}自动生成"
    if role == "proof":
        if "文化" in description or "非遗" in topic:
            return "内容真实可用"
        return "结果可以直接使用"
    if role == "ending":
        return f"立即体验 AI {compact_topic(topic)}"

    claim = compact_topic(director_brief.get("core_claim") or topic)
    return claim or "核心结果出现"


def build_project_state(
    state: dict,
    input_data: dict,
    edits: dict,
    uploaded_video: Path | None,
    uploaded_doc: Path | None,
    source_video: Path,
    event_log_path: Path,
    director_brief_path: Path,
    edit_decision_path: Path,
    value_track_path: Path,
    frames_dir: Path,
) -> dict:
    source_rel = rel_path(source_video) if source_video.exists() else ""
    assignments = edits.get("motion_assignments", {})
    subtitles = edits.get("subtitles", {})
    director_brief = state.get("director_brief", {})
    event_log = state.get("event_log", {})
    events_by_id = {event.get("event_id", ""): event for event in event_log.get("events", [])}
    copy_topic = launch_copy_topic(director_brief, input_data, state, event_log)

    def assignment_text(shot_id: str, fallback: str, prefer_fallback: bool = False) -> tuple[str, str]:
        assignment = assignments.get(shot_id, {})
        manual = str(assignment.get("text") or subtitles.get(shot_id) or "").strip()
        fallback = str(fallback or "").strip()
        if assignment.get("copy_locked") and manual:
            return manual, "manual_locked"
        if prefer_fallback and fallback:
            return fallback, "auto_launch_copy"
        if manual and not looks_like_placeholder_copy(manual, copy_topic):
            return manual, "manual"
        return fallback or manual, "auto_launch_copy"

    def assignment_duration(shot_id: str, fallback: float) -> float:
        assignment = assignments.get(shot_id, {})
        return assignment.get("duration", fallback)

    shots = []
    value_text, value_copy_source = assignment_text(
        "card_value",
        director_brief.get("core_claim") or input_data.get("value_focus") or state.get("value_focus", "") or "产品核心价值",
    )
    shots.append(
        {
            "shot_id": "card_value",
            "type": "value_card",
            "source_event": "",
            "narrative_role": "hook",
            "trim": {},
            "duration": assignment_duration("card_value", 1.5),
            "text": value_text,
            "copy_source": value_copy_source,
            "copy_topic": copy_topic,
            "text_motion_id": assignments.get("card_value", {}).get("text_motion_id", "apple_minimal_reveal_001"),
            "shot_motion_id": assignments.get("card_value", {}).get("shot_motion_id", ""),
            "transition_after": assignments.get("card_value", {}).get("transition_after", "clean-cut"),
            "render_status": "dirty" if "card_value" in assignments else "clean",
        }
    )
    for index, segment in enumerate(state.get("edit_decision", {}).get("timeline", [])):
        shot_id = segment.get("segment_id") or f"shot_{index + 1:03d}"
        assignment = assignments.get(shot_id, {})
        event = events_by_id.get(segment.get("source_event", ""))
        auto_copy = launch_copy_for_segment(segment, event, copy_topic, director_brief)
        text, copy_source = assignment_text(shot_id, auto_copy, prefer_fallback=True)
        shots.append(
            {
                "shot_id": shot_id,
                "type": "screen_clip",
                "source_event": segment.get("source_event", ""),
                "narrative_role": segment.get("narrative_role", ""),
                "emphasis": segment.get("emphasis", ""),
                "trim": segment.get("trim", {}),
                "duration": assignment.get("duration", segment.get("duration", 0)),
                "text": text,
                "copy_source": copy_source,
                "auto_copy": auto_copy,
                "text_motion_id": assignment.get("text_motion_id", ""),
                "shot_motion_id": assignment.get("shot_motion_id", ""),
                "transition_after": assignment.get("transition_after", ""),
                "render_status": "dirty" if assignment or shot_id in subtitles else "clean",
            }
        )
    cta_text, cta_copy_source = assignment_text(
        "card_cta",
        f"立即体验 AI {compact_topic(copy_topic)}",
        prefer_fallback=True,
    )
    shots.append(
        {
            "shot_id": "card_cta",
            "type": "cta_card",
            "source_event": "",
            "narrative_role": "ending",
            "trim": {},
            "duration": assignment_duration("card_cta", 1.5),
            "text": cta_text,
            "copy_source": cta_copy_source,
            "copy_topic": copy_topic,
            "text_motion_id": assignments.get("card_cta", {}).get("text_motion_id", "apple_minimal_reveal_001"),
            "shot_motion_id": assignments.get("card_cta", {}).get("shot_motion_id", "cta_logo_sting_001"),
            "transition_after": assignments.get("card_cta", {}).get("transition_after", "clean-cut"),
            "render_status": "dirty" if "card_cta" in assignments else "clean",
        }
    )

    uploaded_rel = rel_path(uploaded_video) if uploaded_video else ""
    selected_rel = str(input_data.get("selected_core_clip") or "")
    trimmed_rel = str(input_data.get("trimmed_video") or "")
    render_path = latest_render()
    project_state = {
        "schema_version": "0.1.0",
        "project_id": "local_default",
        "project_name": state.get("project_name", "AI Launch Demo"),
        "product": {
            "description": input_data.get("product_description") or state.get("product_description", ""),
            "value_focus": input_data.get("value_focus") or state.get("value_focus", ""),
        },
        "source": {
            "raw_video": uploaded_rel or rel_path(SOURCE_VIDEO),
            "selected_core_clip": selected_rel,
            "trimmed_video": trimmed_rel,
            "active_video": source_rel,
            "active_video_type": active_source_type(input_data, uploaded_video),
            "trim_start": input_data.get("trim_start", 0),
            "trim_end": input_data.get("trim_end", 0),
            "uploaded_document": rel_path(uploaded_doc) if uploaded_doc else "",
        },
        "pipeline": {
            "uploaded": bool(uploaded_video or SOURCE_VIDEO.exists()),
            "coarse_analyzed": CLIP_SELECTION.exists(),
            "clip_selected": bool(selected_rel and (ROOT / selected_rel).exists()),
            "story_analyzed": ANALYZE_EVENT_LOG.exists() and input_data.get("analyzed_source") == source_rel,
            "style_selected": bool(input_data.get("selected_style")),
            "motion_configured": bool(assignments),
            "rendered": render_path is not None,
        },
        "shots": shots,
        "user_edits": {
            "highlights": edits.get("highlights", {}),
            "notes": edits.get("notes", {}),
            "subtitles": subtitles,
            "merged": edits.get("merged", []),
            "motion_assignments": assignments,
        },
        "artifacts": {
            "project_input": rel_path(PROJECT_INPUT),
            "user_edits": rel_path(EDITS_PATH),
            "clip_selection": rel_path(CLIP_SELECTION) if CLIP_SELECTION.exists() else "",
            "event_log": rel_path(event_log_path) if event_log_path.exists() else "",
            "director_brief": rel_path(director_brief_path) if director_brief_path.exists() else "",
            "edit_decision": rel_path(edit_decision_path) if edit_decision_path.exists() else "",
            "value_track": rel_path(value_track_path) if value_track_path.exists() else "",
            "frames_dir": rel_path(frames_dir) if frames_dir.exists() else "",
            "render": rel_path(render_path) if render_path else "",
        },
        "motion_preset_library": state.get("motion_preset_library", {}),
    }
    write_json(PROJECT_STATE, project_state)
    return project_state


def build_state() -> dict:
    input_data = project_input()
    edits = load_edits()
    uploaded_video = latest_upload("videos")
    uploaded_doc = latest_upload("docs")
    clip_selection = load_json(CLIP_SELECTION) if CLIP_SELECTION.exists() else None
    trimmed_video = Path(str(input_data.get("trimmed_video", ""))) if input_data.get("trimmed_video") else None
    trimmed_video_path = ROOT / trimmed_video if trimmed_video else None
    selected_core_clip = Path(str(input_data.get("selected_core_clip", ""))) if input_data.get("selected_core_clip") else None
    selected_core_clip_path = ROOT / selected_core_clip if selected_core_clip else None
    source_video = active_source_video()
    source_rel = str(source_video.relative_to(ROOT)) if source_video.exists() else ""
    event_log_path = active_event_log()
    director_brief_path = active_director_brief()
    edit_decision_path = active_edit_decision()
    value_track_path = active_value_track()
    frames_dir = active_frames_dir()
    event_log = load_json(event_log_path)
    director_brief = load_json(director_brief_path)
    edit_decision = load_json(edit_decision_path)
    # Apply user edits
    director_brief = {**director_brief}
    highlights = edits.get("highlights", {})
    if highlights:
        director_brief = apply_highlight_edits_to_brief(director_brief, highlights, event_log)
    # Apply user notes to events
    notes = edits.get("notes", {})
    if notes:
        for event in event_log.get("events", []):
            if event["event_id"] in notes:
                event["user_note"] = notes[event["event_id"]]
    # Apply subtitle edits
    subtitle_edits = edits.get("subtitles", {})
    if subtitle_edits and edit_decision.get("timeline"):
        edit_decision = {**edit_decision, "timeline": [s.copy() for s in edit_decision["timeline"]]}
        for seg in edit_decision["timeline"]:
            if seg["segment_id"] in subtitle_edits:
                seg["subtitle"] = subtitle_edits[seg["segment_id"]]
    # Apply merges
    merged = set(edits.get("merged", []))
    if merged and edit_decision.get("timeline"):
        edit_decision = {**edit_decision, "timeline": [s for s in edit_decision["timeline"] if s["segment_id"] not in merged]}
    value_track = load_json(value_track_path) if value_track_path.exists() else None
    events_by_id = {event["event_id"]: event for event in event_log.get("events", [])}

    segments = []
    for segment in edit_decision.get("timeline", []):
        event = events_by_id.get(segment.get("source_event"), {})
        segments.append(
            {
                **segment,
                "event_description": event.get("description", ""),
                "event_type": event.get("type", ""),
                "event_significance": event.get("significance", ""),
            }
        )

    frames = sorted(frames_dir.glob("*.jpg")) if frames_dir.exists() else []
    artifacts = {
        "source_video": {
            "path": source_rel,
            "exists": source_video.exists(),
        },
        "product_input": {
            "path": str(PROJECT_INPUT.relative_to(ROOT)),
            "exists": PROJECT_INPUT.exists(),
        },
        "reference_doc": {
            "path": str(uploaded_doc.relative_to(ROOT)) if uploaded_doc else "",
            "exists": uploaded_doc is not None,
        },
        "event_log": {"path": str(event_log_path.relative_to(ROOT)), "exists": event_log_path.exists()},
        "director_brief": {"path": str(director_brief_path.relative_to(ROOT)), "exists": director_brief_path.exists()},
        "edit_decision": {"path": str(edit_decision_path.relative_to(ROOT)), "exists": edit_decision_path.exists()},
        "value_track": {"path": str(value_track_path.relative_to(ROOT)), "exists": value_track_path.exists()},
        "render": {
            "path": str(RENDER_OUTPUT.relative_to(ROOT)),
            "exists": RENDER_OUTPUT.exists(),
        },
    }

    state = {
        "project_name": "AI Travel Planner",
        "product_description": input_data.get("product_description") or "AI 自动帮用户规划旅行路线。",
        "value_focus": input_data.get("value_focus") or "",
        "source_video_url": media_url(source_video),
        "raw_video_url": media_url(uploaded_video or SOURCE_VIDEO),
        "uploaded_video_url": media_url(uploaded_video),
        "trimmed_video_url": media_url(trimmed_video_path),
        "selected_core_clip_url": media_url(selected_core_clip_path),
        "trim_start": input_data.get("trim_start", 0),
        "trim_end": input_data.get("trim_end", 0),
        "clip_selection": clip_selection,
        "uploaded_doc_name": uploaded_doc.name if uploaded_doc else None,
        "analysis_is_fresh": ANALYZE_EVENT_LOG.exists() and input_data.get("analyzed_source") == source_rel,
        "render_video_url": media_url(latest_render()),
        "frame_urls": [media_url(path) for path in frames[:16]],
        "artifacts": artifacts,
        "event_log": event_log,
        "director_brief": director_brief,
        "edit_decision": {
            **edit_decision,
            "timeline": segments,
        },
        "value_track": value_track,
        "motion_library": {
            "version": load_motion_registry().get("version", "0.0.0"),
            "styles": load_motion_registry().get("styles", []),
        },
        "motion_preset_library": {
            "version": load_motion_preset_library_registry().get("version", "0.0.0"),
            "presets": motion_preset_library_presets(limit=10),
            "registry_path": str(MOTION_PRESET_REGISTRY.relative_to(ROOT)) if MOTION_PRESET_REGISTRY.exists() else "",
        },
        "motion_assignments": edits.get("motion_assignments", {}),
    }
    state["project_state"] = build_project_state(
        state,
        input_data,
        edits,
        uploaded_video,
        uploaded_doc,
        source_video,
        event_log_path,
        director_brief_path,
        edit_decision_path,
        value_track_path,
        frames_dir,
    )
    state["artifacts"]["project_state"] = {
        "path": str(PROJECT_STATE.relative_to(ROOT)),
        "exists": PROJECT_STATE.exists(),
    }
    return state


def safe_path(base: Path, request_path: str) -> Path | None:
    relative = unquote(request_path).lstrip("/")
    candidate = (base / relative).resolve()
    try:
        candidate.relative_to(base.resolve())
    except ValueError:
        return None
    return candidate


class Handler(BaseHTTPRequestHandler):
    server_version = "AILaunchUIServer/0.1"

    def log_message(self, format: str, *args: object) -> None:
        print(f"{self.address_string()} - {format % args}")

    def send_json(self, data: dict, status: int = 200) -> None:
        payload = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def send_file(self, path: Path) -> None:
        if not path.exists() or not path.is_file():
            self.send_error(404)
            return

        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/state":
            try:
                self.send_json(build_state())
            except Exception as error:
                self.send_json({"error": str(error)}, status=500)
            return

        if path == "/api/project_state":
            try:
                state = build_state()
                self.send_json({"ok": True, "project_state": state.get("project_state", {})})
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/motion/styles":
            registry = load_motion_registry()
            self.send_json({"ok": True, "styles": registry.get("styles", [])})
            return

        if path == "/motion/presets":
            query = parse_qs(parsed.query)
            style = (query.get("style") or [""])[0]
            preset_type = (query.get("type") or [""])[0]
            self.send_json(
                {
                    "ok": True,
                    "style": style,
                    "type": normalize_motion_type(preset_type),
                    "presets": motion_presets(style, preset_type),
                }
            )
            return

        if path == "/motion-preset-library/presets":
            query = parse_qs(parsed.query)
            preset_type = (query.get("type") or [""])[0]
            limit_raw = (query.get("limit") or [""])[0]
            limit = int(limit_raw) if limit_raw.isdigit() else None
            self.send_json(
                {
                    "ok": True,
                    "version": load_motion_preset_library_registry().get("version", "0.0.0"),
                    "type": normalize_motion_type(preset_type),
                    "presets": motion_preset_library_presets(preset_type, limit),
                }
            )
            return

        if path.startswith("/media/"):
            target = safe_path(ROOT, path.removeprefix("/media/"))
            if target is None:
                self.send_error(403)
                return
            self.send_file(target)
            return

        if path.startswith("/motion-library/"):
            target = safe_path(ROOT, path.lstrip("/"))
            if target is None:
                self.send_error(403)
                return
            self.send_file(target)
            return

        if path in {"/", "/index.html"}:
            self.send_file(UI_ROOT / "index.html")
            return

        target = safe_path(UI_ROOT, path)
        if target is None:
            self.send_error(403)
            return
        self.send_file(target)

    def do_POST(self) -> None:
        path = urlparse(self.path).path

        if path == "/api/save_highlights":
            try:
                payload = self.read_json_body()
                edits = load_edits()
                highlights = edits.setdefault("highlights", {})
                if "event_id" in payload:
                    action = payload.get("action", "normal")
                    if action == "normal":
                        highlights.pop(payload["event_id"], None)
                    else:
                        highlights[payload["event_id"]] = action
                elif "all" in payload:
                    edits["highlights"] = {
                        event_id: action
                        for event_id, action in payload["all"].items()
                        if action != "normal"
                    }
                save_edits(edits)
                self.send_json({"ok": True, "state": build_state()})
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/api/save_note":
            try:
                payload = self.read_json_body()
                edits = load_edits()
                notes = edits.setdefault("notes", {})
                notes[payload.get("event_id", "")] = payload.get("note", "")
                save_edits(edits)
                self.send_json({"ok": True, "state": build_state()})
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/api/save_subtitle":
            try:
                payload = self.read_json_body()
                edits = load_edits()
                subtitles = edits.setdefault("subtitles", {})
                subtitles[payload.get("segment_id", "")] = payload.get("subtitle", "")
                save_edits(edits)
                self.send_json({"ok": True, "state": build_state()})
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/api/merge_segment":
            try:
                payload = self.read_json_body()
                edits = load_edits()
                merged = edits.setdefault("merged", [])
                segment_id = payload.get("segment_id", "")
                if segment_id and segment_id not in merged:
                    merged.append(segment_id)
                save_edits(edits)
                self.send_json({"ok": True, "state": build_state()})
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/api/reset_edits":
            try:
                save_edits({"highlights": {}, "notes": {}, "subtitles": {}, "merged": [], "motion_assignments": {}})
                self.send_json({"ok": True, "state": build_state()})
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/api/save_motion":
            try:
                payload = self.read_json_body()
                shot_id = payload.get("shot_id") or payload.get("segment_id") or ""
                if not shot_id:
                    raise ValueError("Missing shot_id")
                edits = load_edits()
                assignments = edits.setdefault("motion_assignments", {})
                current = assignments.setdefault(shot_id, {})
                for key in ["text_motion_id", "shot_motion_id", "transition_after", "text", "duration"]:
                    if key in payload:
                        current[key] = payload[key]
                save_edits(edits)
                self.send_json({"ok": True, "assignment": current, "state": build_state()})
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/motion/recommend":
            try:
                payload = self.read_json_body()
                self.send_json({"ok": True, "recommended": recommend_motion_presets(payload)})
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/motion-preset-library/recommend":
            try:
                payload = self.read_json_body()
                self.send_json({"ok": True, "recommended": recommend_motion_preset_library(payload)})
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/motion/preview":
            try:
                payload = self.read_json_body()
                preset_id = payload.get("presetId") or payload.get("preset_id") or ""
                preset = next(
                    (item for item in load_motion_registry().get("presets", []) if item.get("id") == preset_id),
                    None,
                )
                if preset is None:
                    raise ValueError("Unknown preset")
                self.send_json(
                    {
                        "ok": True,
                        "presetId": preset_id,
                        "previewUrl": preset.get("preview") or "",
                        "compositionUrl": preset.get("composition") or "",
                        "engine": load_motion_registry().get("engine", "hyperframes-ready"),
                        "status": "registry_preview",
                    }
                )
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/motion/render":
            try:
                payload = self.read_json_body()
                self.send_json(
                    {
                        "ok": True,
                        "status": "queued_for_hyperframes",
                        "request": payload,
                        "renderUrl": "",
                    }
                )
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/api/upload":
            try:
                self.handle_upload()
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/api/analyze":
            try:
                self.handle_analyze()
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/api/coarse_analyze":
            try:
                self.handle_coarse_analyze()
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/api/select_clip":
            try:
                self.handle_select_clip()
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/api/trim":
            try:
                self.handle_trim()
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path == "/api/replan":
            try:
                event_log = active_event_log()
                director_brief = active_director_brief()
                source_video = active_source_video()
                product_desc = project_input().get("product_description", "")
                # Re-run Step B (director brief) with user's highlights
                b_result = subprocess.run(
                    [render_python(), str(ROOT / "scripts/generate_director_brief_llm.py"),
                     str(event_log), "--product-description", product_desc,
                     "--output", str(director_brief), "--env", str(ROOT / ".env")],
                    cwd=ROOT, capture_output=True, text=True, env=pipeline_env(),
                )
                if b_result.returncode != 0:
                    self.send_json({"ok": False, "error": "导演分析失败", "stderr": b_result.stderr[-2000:]}, status=500)
                    return
                director_data = load_json(director_brief)
                event_data = load_json(event_log)
                director_data = apply_highlight_edits_to_brief(
                    director_data,
                    load_edits().get("highlights", {}),
                    event_data,
                )
                write_json(director_brief, director_data)
                # Re-run Step C (edit decision)
                edit_decision = active_edit_decision()
                c_result = subprocess.run(
                    [render_python(), str(ROOT / "scripts/generate_decision_llm.py"),
                     str(event_log), "--director-brief", str(director_brief),
                     "--output", str(edit_decision), "--env", str(ROOT / ".env")],
                    cwd=ROOT, capture_output=True, text=True, env=pipeline_env(),
                )
                if c_result.returncode != 0:
                    self.send_json({"ok": False, "error": "剪辑决策失败", "stderr": c_result.stderr[-2000:]}, status=500)
                    return
                state = apply_edits(build_state())
                self.send_json({"ok": True, "state": state})
            except Exception as error:
                self.send_json({"ok": False, "error": str(error)}, status=500)
            return

        if path != "/api/render":
            self.send_error(404)
            return
    
        state = build_state()
        project_state = PROJECT_STATE
        command = [
            render_python(),
            str(ROOT / "scripts/render_from_project_state.py"),
            str(project_state),
            "--output",
            str(RENDER_OUTPUT),
            "--workdir",
            str(RENDER_WORKDIR),
            "--quality",
            "high",
        ]
        try:
            result = subprocess.run(
                command,
                cwd=ROOT,
                check=True,
                capture_output=True,
                text=True,
                env=pipeline_env(),
            )
            self.send_json(
                {
                    "ok": True,
                    "video_url": media_url(RENDER_OUTPUT),
                    "quality_checks": load_json(RENDER_WORKDIR / "render_plan.json").get("quality_checks", {}),
                    "stdout": result.stdout[-2000:],
                    "stderr": result.stderr[-2000:],
                }
            )
        except subprocess.CalledProcessError as error:
            self.send_json(
                {
                    "ok": False,
                    "error": str(error),
                    "stdout": error.stdout[-2000:] if error.stdout else "",
                    "stderr": error.stderr[-2000:] if error.stderr else "",
                },
                status=500,
            )
    def parse_multipart(self) -> dict[str, list[dict[str, bytes | str]]]:
        content_type = self.headers.get("Content-Type", "")
        marker = "boundary="
        if marker not in content_type:
            raise ValueError("Expected multipart/form-data")
        boundary = content_type.split(marker, 1)[1].strip().strip('"').encode("utf-8")
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        parts: dict[str, list[dict[str, bytes | str]]] = {}

        for raw_part in body.split(b"--" + boundary):
            raw_part = raw_part.strip()
            if not raw_part or raw_part == b"--":
                continue
            if raw_part.endswith(b"--"):
                raw_part = raw_part[:-2].strip()
            header_blob, _, value = raw_part.partition(b"\r\n\r\n")
            headers = header_blob.decode("utf-8", errors="ignore").split("\r\n")
            disposition = next(
                (line for line in headers if line.lower().startswith("content-disposition:")),
                "",
            )
            attrs: dict[str, str] = {}
            for item in disposition.split(";")[1:]:
                if "=" not in item:
                    continue
                key, raw_value = item.strip().split("=", 1)
                attrs[key] = raw_value.strip().strip('"')
            name = attrs.get("name")
            if not name:
                continue
            parts.setdefault(name, []).append(
                {
                    "filename": attrs.get("filename", ""),
                    "value": value.rstrip(b"\r\n"),
                }
            )
        return parts

    def save_upload(self, folder_name: str, field: dict[str, bytes | str]) -> str | None:
        filename = str(field.get("filename") or "").replace("/", "_").replace("\\", "_")
        value = field.get("value")
        if not filename or not isinstance(value, bytes) or not value:
            return None
        target_dir = UPLOAD_DIR / folder_name
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / filename
        if target.exists():
            stem = target.stem
            suffix = target.suffix
            target = target_dir / f"{stem}_{int(target.stat().st_mtime)}{suffix}"
        target.write_bytes(value)
        return str(target.relative_to(ROOT))

    def handle_upload(self) -> None:
        parts = self.parse_multipart()
        text_part = (parts.get("product_description") or [{}])[0].get("value", b"")
        focus_part = (parts.get("value_focus") or [{}])[0].get("value", b"")
        product_description = (
            text_part.decode("utf-8", errors="ignore").strip()
            if isinstance(text_part, bytes)
            else ""
        )
        value_focus = (
            focus_part.decode("utf-8", errors="ignore").strip()
            if isinstance(focus_part, bytes)
            else ""
        )
        saved_video = self.save_upload("videos", (parts.get("video") or [{}])[0])
        saved_doc = self.save_upload("docs", (parts.get("document") or [{}])[0])

        current = project_input()
        if product_description:
            current["product_description"] = product_description
        if value_focus:
            current["value_focus"] = value_focus
        if saved_video:
            current["uploaded_video"] = saved_video
            current.pop("selected_core_clip", None)
            current.pop("trimmed_video", None)
            current.pop("trim_start", None)
            current.pop("trim_end", None)
            current.pop("analyzed_source", None)
        if saved_doc:
            current["uploaded_document"] = saved_doc
        write_json(PROJECT_INPUT, current)
        self.send_json({"ok": True, "input": current, "state": build_state()})

    def read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def handle_coarse_analyze(self) -> None:
        input_data = project_input()
        product_description = input_data.get("product_description") or ""
        value_focus = input_data.get("value_focus") or ""
        vision_model = input_data.get("vision_model") or os.environ.get("AILUNCH_VISION_MODEL") or "qwen-vl-plus"
        source_video = latest_upload("videos") or SOURCE_VIDEO
        if not source_video.exists():
            raise FileNotFoundError("未找到完整录屏")

        ANALYZE_DIR.mkdir(parents=True, exist_ok=True)
        COARSE_FRAMES.mkdir(parents=True, exist_ok=True)
        command = [
            render_python(),
            str(ROOT / "scripts/generate_clip_selection.py"),
            str(source_video),
            "--output",
            str(CLIP_SELECTION),
            "--product-description",
            product_description,
            "--value-focus",
            value_focus,
            "--keep-frames",
            str(COARSE_FRAMES),
            "--interval",
            "6",
            "--max-frames",
            "32",
            "--model",
            vision_model,
            "--env",
            str(ROOT / ".env"),
            "--allow-heuristic",
        ]
        log = self.run_step(command)
        if log["returncode"] != 0:
            self.send_json({"ok": False, "error": "核心片段粗筛失败", "logs": [log]}, status=500)
            return

        current = project_input()
        current.pop("selected_core_clip", None)
        current.pop("trimmed_video", None)
        current.pop("analyzed_source", None)
        write_json(PROJECT_INPUT, current)
        self.send_json({"ok": True, "clip_selection": load_json(CLIP_SELECTION), "logs": [log], "state": build_state()})

    def handle_select_clip(self) -> None:
        if not CLIP_SELECTION.exists():
            raise FileNotFoundError("请先进行核心片段粗筛")

        payload = self.read_json_body()
        selection = load_json(CLIP_SELECTION)
        clip_id = payload.get("clip_id") or selection.get("selected_clip_id")
        clips = selection.get("candidate_clips", [])
        clip = next((item for item in clips if item.get("clip_id") == clip_id), None)
        if clip is None:
            raise ValueError("未找到候选片段")

        raw_duration = float(selection.get("raw_video_duration_sec", 0))
        clip_start = max(0.0, float(clip.get("start", 0)))
        clip_end = float(clip.get("end", clip_start + 20))
        start = max(0.0, float(payload.get("start", clip_start)))
        end = float(payload.get("end", clip_end))
        if raw_duration > 0:
            start = min(start, max(0.0, raw_duration - 1.0))
            end = min(raw_duration, end)
        end = max(start + 1.0, end)
        if raw_duration > 0:
            end = min(raw_duration, end)
        if end - start < 5.0:
            start, end = clip_start, clip_end
            if raw_duration > 0:
                start = min(start, max(0.0, raw_duration - 1.0))
                end = min(raw_duration, max(start + 1.0, end))
        if end - start < 5.0:
            raise ValueError("核心片段至少需要 5 秒，当前片段 %.1f 秒不足。请选择更长的片段或扩大起止范围" % (end - start))

        source_video = latest_upload("videos") or SOURCE_VIDEO
        if not source_video.exists():
            raise FileNotFoundError("未找到完整录屏")

        CLIP_DIR.mkdir(parents=True, exist_ok=True)
        command = [
            "ffmpeg",
            "-y",
            "-ss",
            f"{start:.3f}",
            "-i",
            str(source_video),
            "-t",
            f"{end - start:.3f}",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "23",
            "-c:a",
            "aac",
            "-movflags",
            "+faststart",
            str(SELECTED_CORE_CLIP),
        ]
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        if result.returncode != 0:
            self.send_json(
                {
                    "ok": False,
                    "error": "核心片段裁切失败",
                    "stdout": result.stdout[-2000:],
                    "stderr": result.stderr[-2000:],
                },
                status=500,
            )
            return

        selection["selected_clip_id"] = clip_id
        selection["manual_adjustment"] = {"start": round(start, 3), "end": round(end, 3)}
        if isinstance(payload.get("clip_marks"), dict):
            selection["clip_marks"] = payload["clip_marks"]
        if isinstance(payload.get("clip_notes"), dict):
            selection["clip_notes"] = payload["clip_notes"]
        write_json(CLIP_SELECTION, selection)

        current = project_input()
        current["selected_core_clip"] = str(SELECTED_CORE_CLIP.relative_to(ROOT))
        current["trim_start"] = round(start, 3)
        current["trim_end"] = round(end, 3)
        current.pop("trimmed_video", None)
        current.pop("analyzed_source", None)
        write_json(PROJECT_INPUT, current)
        self.send_json({"ok": True, "clip_url": media_url(SELECTED_CORE_CLIP), "clip_selection": selection, "state": build_state()})

    def handle_trim(self) -> None:
        payload = self.read_json_body()
        start = max(0.0, float(payload.get("start", 0)))
        end = max(start + 1.0, float(payload.get("end", start + 30)))
        if end - start > 30.0:
            end = start + 30.0

        source_video = latest_upload("videos") or SOURCE_VIDEO
        if not source_video.exists():
            raise FileNotFoundError("未找到上传视频")

        CLIP_DIR.mkdir(parents=True, exist_ok=True)
        suffix = source_video.suffix if source_video.suffix.lower() in {".mp4", ".mov", ".m4v"} else ".mp4"
        target = CLIP_DIR / f"{source_video.stem}_clip_{int(start * 1000)}_{int(end * 1000)}{suffix}"
        command = [
            "ffmpeg",
            "-y",
            "-ss",
            f"{start:.3f}",
            "-i",
            str(source_video),
            "-t",
            f"{end - start:.3f}",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "23",
            "-c:a",
            "aac",
            "-movflags",
            "+faststart",
            str(target),
        ]
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        if result.returncode != 0:
            self.send_json(
                {
                    "ok": False,
                    "error": "裁剪失败",
                    "stdout": result.stdout[-2000:],
                    "stderr": result.stderr[-2000:],
                },
                status=500,
            )
            return

        current = project_input()
        current["trimmed_video"] = str(target.relative_to(ROOT))
        current["trim_start"] = round(start, 3)
        current["trim_end"] = round(end, 3)
        write_json(PROJECT_INPUT, current)
        self.send_json({"ok": True, "clip_url": media_url(target), "input": current, "state": build_state()})

    def run_step(self, command: list[str]) -> dict[str, str | int]:
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, env=pipeline_env())
        return {
            "command": " ".join(command),
            "returncode": result.returncode,
            "stdout": result.stdout[-4000:],
            "stderr": result.stderr[-4000:],
        }

    def handle_analyze(self) -> None:
        input_data = project_input()
        product_description = input_data.get("product_description") or "AI 自动帮用户规划旅行路线。"
        vision_model = input_data.get("vision_model") or os.environ.get("AILUNCH_VISION_MODEL") or "qwen-vl-plus"
        source_video = active_source_video()
        ANALYZE_DIR.mkdir(parents=True, exist_ok=True)
        ANALYZE_FRAMES.mkdir(parents=True, exist_ok=True)

        commands = [
            [
                render_python(),
                str(ROOT / "scripts/generate_event_log_glm.py"),
                str(source_video),
                "--output",
                str(ANALYZE_EVENT_LOG),
                "--keep-frames",
                str(ANALYZE_FRAMES),
                "--interval",
                "2.5",
                "--max-frames",
                "18",
                "--model",
                vision_model,
                "--env",
                str(ROOT / ".env"),
            ],
            [
                render_python(),
                str(ROOT / "scripts/generate_director_brief_llm.py"),
                str(ANALYZE_EVENT_LOG),
                "--product-description",
                product_description,
                "--output",
                str(ANALYZE_DIRECTOR_BRIEF),
                "--env",
                str(ROOT / ".env"),
            ],
            [
                render_python(),
                str(ROOT / "scripts/generate_decision_llm.py"),
                str(ANALYZE_EVENT_LOG),
                "--director-brief",
                str(ANALYZE_DIRECTOR_BRIEF),
                "--output",
                str(ANALYZE_EDIT_DECISION),
                "--env",
                str(ROOT / ".env"),
            ],
            [
                render_python(),
                str(ROOT / "scripts/generate_value_track.py"),
                "--director-brief",
                str(ANALYZE_DIRECTOR_BRIEF),
                "--edit-decision",
                str(ANALYZE_EDIT_DECISION),
                "--output",
                str(ANALYZE_VALUE_TRACK),
            ],
        ]

        logs = []
        for command in commands:
            log = self.run_step(command)
            logs.append(log)
            if log["returncode"] != 0:
                self.send_json(
                    {
                        "ok": False,
                        "failed_step": len(logs),
                        "logs": logs,
                    },
                    status=500,
                )
                return

        current = project_input()
        current["analyzed_source"] = str(source_video.relative_to(ROOT))
        write_json(PROJECT_INPUT, current)
        self.send_json({"ok": True, "logs": logs, "state": build_state()})


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5177
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"AI Launch UI: http://127.0.0.1:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
