# Collection Report

Date: 2026-07-04

## Current State

The first automated GitHub collection pass has been completed.

Verified local state:

- 53 total source records
- 52 GitHub source records
- 63 total preset records
- 52 collected preset candidates generated from GitHub sources
- 50 GitHub source records with enriched local source files
- 1 existing local HyperFrames adapted preset
- 10 planned first-phase target presets
- 0 GitHub sources missing local `metadata.json` / `notes.md`
- 0 GitHub sources without a corresponding collected preset candidate
- 2 GitHub sources retained as metadata-only candidates because GitHub tree
  lookup returned 409

## What Was Stored Locally

Each GitHub resource is stored under:

```text
01_sources/github/<owner>__<repo>/
  metadata.json
  notes.md
  files_manifest.json
  files/
```

The source registry is:

```text
05_registry/sources.json
```

The Agent-facing preset registry is:

```text
05_registry/presets.json
```

## Collection Scope

This pass prioritized GitHub repositories discoverable through motion-related
queries:

- GSAP text animation
- GSAP SplitText animation
- CSS text reveal
- CSS clip-path text animation
- kinetic typography
- Three.js / WebGL text animation

The current collection is intentionally conservative. Most licenses are marked
`unknown`, so these entries are candidates for study, adaptation planning, and
original HyperFrames rewrites rather than direct commercial reuse.

## Verification Command

```bash
python3 motion-preset-library/06_tools/analyze-motion/verify_library.py \
  --min-github-sources 50 \
  --min-collected-presets 50 \
  --min-enriched-github-sources 50
```

## Next Work

To move from collected candidates to production-ready presets:

1. Deep-fetch README/LICENSE/code for shortlisted sources.
2. Generate `motion_analysis.json` for each source.
3. Shortlist 10 high-fit candidates.
4. Rewrite them as original HyperFrames compositions.
5. Render MP4 previews and thumbnails.
6. Promote status from `collected` to `adapted`.
