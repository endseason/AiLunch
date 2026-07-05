#!/usr/bin/env python3
"""Discover motion resources from GitHub and import them into the local library.

The script searches public repositories, stores lightweight local snapshots
(metadata, README, LICENSE), writes source records, and creates preset candidate
records. It intentionally avoids claiming that remote work is adapted or
commercial safe unless the repository license is clearly permissive.
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from _registry import LIBRARY_ROOT, REGISTRY_ROOT, next_source_id, read_json, today_iso, upsert_by_id, write_json


GITHUB_API = "https://api.github.com"

PERMISSIVE_LICENSES = {
    "mit",
    "apache-2.0",
    "bsd-2-clause",
    "bsd-3-clause",
    "isc",
    "cc0-1.0",
    "unlicense",
}

QUERY_SETS = {
    "phase1": [
        "gsap text animation html css",
        "gsap splittext animation",
        "css text reveal animation",
        "css clip-path text animation",
        "kinetic typography javascript",
        "threejs text animation",
        "threejs shader particles",
        "webgl text animation",
        "lottie animation svg",
        "svg stroke animation",
        "canvas particle animation",
        "motion design web animation",
        "product launch animation",
        "landing page animation threejs",
    ],
    "hyperframes": [
        "hyperframes",
        "hyperframe composition",
        "hyperframes video",
    ],
}


def slugify(value: str, max_len: int = 80) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = value.strip("-")
    return (value or "untitled")[:max_len].strip("-")


def github_request(path_or_url: str, token: str = "", retries: int = 1, timeout: int = 8) -> dict | list | str | None:
    url = path_or_url if path_or_url.startswith("http") else f"{GITHUB_API}{path_or_url}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "AiLunch-Motion-Preset-Library",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                content_type = response.headers.get("Content-Type", "")
                data = response.read()
                if "application/json" in content_type:
                    return json.loads(data.decode("utf-8"))
                return data.decode("utf-8", errors="replace")
        except urllib.error.HTTPError as error:
            if error.code in {403, 429} and attempt < retries:
                reset = error.headers.get("X-RateLimit-Reset")
                if reset and reset.isdigit():
                    delay = max(2, min(30, int(reset) - int(time.time()) + 1))
                else:
                    delay = 4 + attempt * 4
                time.sleep(delay)
                continue
            print(f"request failed {error.code}: {url}", flush=True)
            return None
        except urllib.error.URLError:
            if attempt < retries:
                time.sleep(2 + attempt * 2)
                continue
            print(f"request url error: {url}", flush=True)
            return None
        except TimeoutError:
            if attempt < retries:
                time.sleep(2 + attempt * 2)
                continue
            print(f"request timeout: {url}", flush=True)
            return None
    return None


def search_repositories(query: str, token: str, per_page: int) -> list[dict]:
    print(f"searching: {query}", flush=True)
    params = urllib.parse.urlencode(
        {
            "q": query,
            "sort": "stars",
            "order": "desc",
            "per_page": per_page,
        }
    )
    result = github_request(f"/search/repositories?{params}", token=token)
    if isinstance(result, dict):
        items = result.get("items", [])
        print(f"found {len(items)} repos for: {query}", flush=True)
        return items
    print(f"found 0 repos for: {query}", flush=True)
    return []


def get_content(owner: str, repo: str, path: str, token: str) -> str:
    result = github_request(f"/repos/{owner}/{repo}/contents/{urllib.parse.quote(path)}", token=token)
    if not isinstance(result, dict):
        return ""
    if result.get("encoding") != "base64" or "content" not in result:
        return ""
    try:
        return base64.b64decode(result["content"]).decode("utf-8", errors="replace")
    except Exception:
        return ""


def first_existing_content(owner: str, repo: str, names: list[str], token: str) -> tuple[str, str]:
    for name in names:
        content = get_content(owner, repo, name, token)
        if content:
            return name, content
    return "", ""


def infer_resource_type(text: str) -> str:
    low = text.lower()
    if "lottie" in low:
        return "lottie_animation"
    if "three" in low or "webgl" in low or "shader" in low:
        return "webgl_animation"
    if "svg" in low and "text" not in low:
        return "svg_animation"
    if "text" in low or "typography" in low or "splittext" in low:
        return "text_animation"
    if "particle" in low or "background" in low:
        return "background_animation"
    return "web_animation"


def infer_category(resource_type: str, text: str) -> tuple[str, str]:
    low = text.lower()
    if resource_type == "text_animation":
        if "glitch" in low:
            return "text", "glitch-assemble"
        if "typewriter" in low:
            return "text", "typewriter-command"
        if "stagger" in low or "splittext" in low:
            return "text", "word-stagger"
        if "mask" in low or "reveal" in low or "clip" in low:
            return "text", "mask-reveal"
        return "text", "kinetic-stack"
    if resource_type in {"webgl_animation", "background_animation"}:
        if "particle" in low:
            return "background", "particle-field"
        if "shader" in low or "noise" in low:
            return "background", "shader-noise"
        return "background", "gradient-grid"
    if resource_type in {"lottie_animation", "svg_animation"}:
        if "logo" in low:
            return "logo-motion", "logo-sting"
        return "ui-motion", "feature-highlight"
    return "scene", "feature-reveal"


def infer_tech_stack(repo: dict, text: str) -> list[str]:
    low = text.lower()
    stack = []
    language = repo.get("language")
    if language:
        stack.append(str(language))
    checks = [
        ("HTML", ["html"]),
        ("CSS", ["css"]),
        ("JavaScript", ["javascript", "js"]),
        ("TypeScript", ["typescript", "ts"]),
        ("GSAP", ["gsap", "greensock", "splittext"]),
        ("Three.js", ["three.js", "threejs", "react-three-fiber"]),
        ("WebGL", ["webgl"]),
        ("Shader", ["shader", "glsl"]),
        ("SVG", ["svg"]),
        ("Lottie", ["lottie"]),
        ("Canvas", ["canvas"]),
    ]
    for label, needles in checks:
        if label not in stack and any(needle in low for needle in needles):
            stack.append(label)
    return stack or ["unknown"]


def infer_tags(text: str, resource_type: str) -> tuple[list[str], list[str]]:
    low = text.lower()
    best_for = []
    visual_style = []
    if "launch" in low or "landing" in low:
        best_for.append("product launch")
    if "text" in low or "typography" in low:
        best_for.append("hero title")
    if "dashboard" in low or "ui" in low:
        best_for.append("app demo")
    if "three" in low or "shader" in low or "webgl" in low:
        visual_style.extend(["Premium dark tech", "Futuristic glass"])
    if "minimal" in low:
        visual_style.append("minimal")
    if "particle" in low:
        visual_style.append("Cyberpunk data")
    if not best_for:
        best_for = ["feature reveal"]
    if not visual_style:
        visual_style = ["clean"]
    if resource_type == "text_animation" and "hero title" not in best_for:
        best_for.append("hero title")
    return best_for, visual_style


def license_state(repo: dict) -> tuple[str, bool, str]:
    license_info = repo.get("license") or {}
    spdx = (license_info.get("spdx_id") or "NOASSERTION").lower()
    name = license_info.get("name") or "unknown"
    if spdx in PERMISSIVE_LICENSES:
        return "commercial_safe", True, name
    if spdx in {"noassertion", "other", ""}:
        return "unknown", False, name
    return "reference_only", False, name


def source_exists(sources: list[dict], url: str) -> bool:
    return any(source.get("source_url") == url for source in sources)


def preset_exists(presets: list[dict], preset_id: str) -> bool:
    return any(preset.get("id") == preset_id for preset in presets)


def unique_preset_id(presets: list[dict], base_id: str, owner: str) -> str:
    if not preset_exists(presets, base_id):
        return base_id
    owner_suffix = slugify(owner, 24).replace("-", "_")
    candidate = f"{base_id}_{owner_suffix}"
    if not preset_exists(presets, candidate):
        return candidate
    index = 2
    while preset_exists(presets, f"{candidate}_{index}"):
        index += 1
    return f"{candidate}_{index}"


def write_snapshot(source_dir: Path, repo: dict, readme: tuple[str, str], license_file: tuple[str, str]) -> None:
    source_dir.mkdir(parents=True, exist_ok=True)
    (source_dir / "metadata.json").write_text(json.dumps(repo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if readme[1]:
        (source_dir / readme[0]).write_text(readme[1], encoding="utf-8")
    if license_file[1]:
        (source_dir / license_file[0]).write_text(license_file[1], encoding="utf-8")
    notes = [
        f"# {repo.get('full_name')}",
        "",
        repo.get("description") or "",
        "",
        f"- URL: {repo.get('html_url')}",
        f"- Stars: {repo.get('stargazers_count')}",
        f"- Language: {repo.get('language')}",
        f"- License: {(repo.get('license') or {}).get('spdx_id') or 'unknown'}",
    ]
    (source_dir / "notes.md").write_text("\n".join(notes) + "\n", encoding="utf-8")


def import_repo(repo: dict, source_registry: dict, preset_registry: dict, token: str, fetch_files: bool) -> bool:
    sources = source_registry.setdefault("sources", [])
    presets = preset_registry.setdefault("presets", [])
    url = repo.get("html_url", "")
    if not url or source_exists(sources, url):
        return False

    full_name = repo.get("full_name", "")
    if "/" not in full_name:
        return False
    owner, repo_name = full_name.split("/", 1)
    slug = f"{slugify(owner)}__{slugify(repo_name)}"
    source_dir = LIBRARY_ROOT / "01_sources" / "github" / slug

    readme = ("README.md", "")
    license_file = ("LICENSE", "")
    if fetch_files:
        readme = first_existing_content(owner, repo_name, ["README.md"], token)
        license_file = first_existing_content(owner, repo_name, ["LICENSE"], token)
    write_snapshot(source_dir, repo, readme, license_file)

    text = " ".join(
        [
            repo.get("name") or "",
            repo.get("description") or "",
            " ".join(repo.get("topics") or []),
            readme[1][:5000],
        ]
    )
    resource_type = infer_resource_type(text)
    category, subcategory = infer_category(resource_type, text)
    tech_stack = infer_tech_stack(repo, text)
    best_for, visual_style = infer_tags(text, resource_type)
    commercial_state, commercial_safe, license_name = license_state(repo)

    source_id = next_source_id(sources)
    local_path = str(source_dir.relative_to(LIBRARY_ROOT))
    source = {
        "id": source_id,
        "name": repo.get("name") or full_name,
        "source_url": url,
        "source_platform": "GitHub",
        "creator": owner,
        "license": license_name,
        "download_date": today_iso(),
        "resource_type": resource_type,
        "tech_stack": tech_stack,
        "local_path": local_path + "/",
        "preview_path": "",
        "status": "collected",
        "commercial_state": commercial_state,
        "commercial_safe": commercial_safe,
        "notes": f"Discovered from GitHub. Stars: {repo.get('stargazers_count', 0)}. Needs adaptation before HyperFrames use.",
    }
    source_registry["sources"] = upsert_by_id(sources, source)

    preset_id = f"{category}_{subcategory}_{slugify(repo.get('name') or repo_name, 36)}"
    preset_id = unique_preset_id(presets, preset_id.replace("-", "_"), owner)
    if not preset_exists(presets, preset_id):
        preset = {
            "id": preset_id,
            "name": repo.get("name") or full_name,
            "category": category,
            "subcategory": subcategory,
            "source_ids": [source_id],
            "status": "collected",
            "best_for": best_for,
            "visual_style": visual_style,
            "motion_traits": [subcategory.replace("-", " ")],
            "tech_stack": tech_stack,
            "duration_default": 2.4,
            "aspect_ratios_supported": ["16:9"],
            "editable_params": {
                "headline": "Launch faster with AI agents",
                "subtitle": "From screen recording to cinematic product video",
                "brand_color": "#7C5CFF",
                "duration": 2.4,
            },
            "hyperframes_path": f"03_hyperframes_adapted/{category}/{preset_id}/",
            "preview_mp4": "",
            "thumbnail": "",
            "commercial_safe": commercial_safe,
            "license_note": f"GitHub license: {license_name}. Adaptation and asset review required.",
        }
        preset_registry["presets"] = upsert_by_id(presets, preset)

    return True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=int, default=50)
    parser.add_argument("--per-query", type=int, default=10)
    parser.add_argument("--query-set", choices=sorted(QUERY_SETS), default="phase1")
    parser.add_argument("--token", default="")
    parser.add_argument("--sleep", type=float, default=1.0)
    parser.add_argument("--fetch-files", action="store_true", help="Also fetch README.md and LICENSE via GitHub contents API.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    token = args.token
    source_path = REGISTRY_ROOT / "sources.json"
    preset_path = REGISTRY_ROOT / "presets.json"
    source_registry = read_json(source_path, {"version": "0.1.0", "updated_at": today_iso(), "sources": []})
    preset_registry = read_json(preset_path, {"version": "0.1.0", "updated_at": today_iso(), "presets": []})

    imported = 0
    seen_repos = set()
    for query in QUERY_SETS[args.query_set]:
        if imported >= args.target:
            break
        repos = search_repositories(query, token, args.per_query)
        for repo in repos:
            full_name = repo.get("full_name")
            if not full_name or full_name in seen_repos:
                continue
            seen_repos.add(full_name)
            if import_repo(repo, source_registry, preset_registry, token, args.fetch_files):
                imported += 1
                print(f"imported {imported:02d}: {full_name}", flush=True)
            if imported >= args.target:
                break
            time.sleep(args.sleep)
        time.sleep(args.sleep)

    source_registry["updated_at"] = today_iso()
    preset_registry["updated_at"] = today_iso()
    write_json(source_path, source_registry)
    write_json(preset_path, preset_registry)
    print(
        json.dumps(
            {
                "imported": imported,
                "total_sources": len(source_registry.get("sources", [])),
                "total_presets": len(preset_registry.get("presets", [])),
                "date": date.today().isoformat(),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
