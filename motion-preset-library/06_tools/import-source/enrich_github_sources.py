#!/usr/bin/env python3
"""Fetch representative source files for collected GitHub resources.

This is a lightweight enrichment step, not a full repository mirror. It stores
small files that are useful for motion analysis and HyperFrames adaptation:
HTML, CSS, JS/TS, SVG, README, and LICENSE files.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from _registry import LIBRARY_ROOT, REGISTRY_ROOT, read_json, today_iso, write_json


GITHUB_API = "https://api.github.com"
RAW_ROOT = "https://raw.githubusercontent.com"
KEEP_SUFFIXES = {".html", ".css", ".js", ".jsx", ".ts", ".tsx", ".svg", ".json", ".md"}
SKIP_PARTS = {
    "node_modules",
    ".git",
    "dist",
    "build",
    ".next",
    "coverage",
    "vendor",
    "public/assets",
}
SKIP_NAMES = {
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "bun.lockb",
    "composer.lock",
}


def request_json(path_or_url: str, token: str = "", timeout: int = 10) -> dict | list | None:
    url = path_or_url if path_or_url.startswith("http") else f"{GITHUB_API}{path_or_url}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "AiLunch-Motion-Preset-Library",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception as error:
        print(f"tree request failed: {url} ({error})", flush=True)
        return None


def request_text(url: str, timeout: int = 10, max_bytes: int = 180_000) -> str:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            data = response.read(max_bytes + 1)
            if len(data) > max_bytes:
                return ""
            return data.decode("utf-8", errors="replace")
    except Exception:
        return ""


def safe_file_path(path: str) -> Path:
    cleaned = re.sub(r"[^A-Za-z0-9._/-]+", "_", path).strip("/")
    return Path(cleaned)


def should_keep(path: str, size: int, max_file_bytes: int) -> bool:
    if size > max_file_bytes:
        return False
    lower = path.lower()
    if any(part in lower for part in SKIP_PARTS):
        return False
    name = lower.rsplit("/", 1)[-1]
    if name in SKIP_NAMES:
        return False
    suffix = Path(name).suffix
    if name.startswith("readme") or name.startswith("license"):
        return True
    return suffix in KEEP_SUFFIXES


def priority(path: str) -> tuple[int, str]:
    lower = path.lower()
    name = lower.rsplit("/", 1)[-1]
    if name.startswith("readme"):
        return (0, path)
    if name.startswith("license"):
        return (1, path)
    if name in {"index.html", "src/index.html"} or lower.endswith("/index.html"):
        return (2, path)
    if lower.endswith((".css", ".js", ".ts", ".jsx", ".tsx")):
        return (3, path)
    if lower.endswith(".svg"):
        return (4, path)
    return (5, path)


def repo_parts(source_url: str) -> tuple[str, str] | None:
    marker = "github.com/"
    if marker not in source_url:
        return None
    rest = source_url.split(marker, 1)[1].strip("/")
    parts = rest.split("/")
    if len(parts) < 2:
        return None
    return parts[0], parts[1]


def enrich_source(source: dict, token: str, max_files: int, max_file_bytes: int) -> dict:
    parts = repo_parts(source.get("source_url", ""))
    if not parts:
        return {"source_id": source.get("id"), "status": "skipped", "reason": "not github"}
    owner, repo = parts
    local_dir = LIBRARY_ROOT / source.get("local_path", "")
    metadata_path = local_dir / "metadata.json"
    if not metadata_path.exists():
        return {"source_id": source.get("id"), "status": "missing_metadata"}
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    branch = metadata.get("default_branch") or "main"
    tree = request_json(f"/repos/{owner}/{repo}/git/trees/{urllib.parse.quote(branch)}?recursive=1", token=token)
    if not isinstance(tree, dict) or not isinstance(tree.get("tree"), list):
        return {"source_id": source.get("id"), "status": "tree_failed"}

    candidates = [
        item
        for item in tree["tree"]
        if item.get("type") == "blob" and should_keep(item.get("path", ""), int(item.get("size") or 0), max_file_bytes)
    ]
    candidates = sorted(candidates, key=lambda item: priority(item.get("path", "")))[:max_files]
    files_dir = local_dir / "files"
    files_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "source_id": source.get("id"),
        "source_url": source.get("source_url"),
        "default_branch": branch,
        "updated_at": today_iso(),
        "files": [],
    }
    for item in candidates:
        path = item.get("path", "")
        raw_url = f"{RAW_ROOT}/{owner}/{repo}/{branch}/{urllib.parse.quote(path)}"
        content = request_text(raw_url, max_bytes=max_file_bytes)
        if not content:
            continue
        target = files_dir / safe_file_path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        manifest["files"].append(
            {
                "repo_path": path,
                "local_path": str(target.relative_to(local_dir)),
                "bytes": len(content.encode("utf-8")),
            }
        )
        time.sleep(0.05)
    (local_dir / "files_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"source_id": source.get("id"), "status": "ok", "files": len(manifest["files"])}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--max-files", type=int, default=8)
    parser.add_argument("--max-file-bytes", type=int, default=180_000)
    parser.add_argument("--token", default="")
    parser.add_argument("--only-missing-files", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    registry = read_json(REGISTRY_ROOT / "sources.json", {"sources": []})
    github_sources = [source for source in registry.get("sources", []) if source.get("source_platform") == "GitHub"]
    if args.only_missing_files:
        github_sources = [
            source for source in github_sources
            if not (LIBRARY_ROOT / source.get("local_path", "") / "files_manifest.json").exists()
        ]
    results = []
    for source in github_sources[: args.limit]:
        result = enrich_source(source, args.token, args.max_files, args.max_file_bytes)
        results.append(result)
        print(json.dumps(result, ensure_ascii=False), flush=True)
        time.sleep(0.1)
    report = {
        "updated_at": today_iso(),
        "total": len(results),
        "ok": sum(1 for result in results if result.get("status") == "ok"),
        "with_files": sum(1 for result in results if result.get("files", 0) > 0),
        "results": results,
    }
    write_json(LIBRARY_ROOT / "01_sources" / "github_enrichment_report.json", report)


if __name__ == "__main__":
    main()
