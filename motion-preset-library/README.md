# Motion Preset Library

Local motion preset infrastructure for HyperFrames-based launch videos, product promos, kinetic typography, UI motion, and future AI Agent video generation.

This is not a loose inspiration folder. The library turns motion references from the web into documented, searchable, previewable, parameterized, and HyperFrames-renderable preset assets.

## Current State

As of 2026-07-05:

- 53 source records in `05_registry/sources.json`
- 52 GitHub source records
- 50 enriched GitHub source folders with local metadata and file manifests
- 63 preset records in `05_registry/presets.json`
- 10 adapted HyperFrames-ready presets
- 10 MP4 previews in `04_previews/mp4/`
- 10 PNG thumbnails in `04_previews/thumbnails/`
- Automated verification scripts for collection integrity and adapted preset readiness

See `COLLECTION_REPORT.md` and `ADAPTATION_REPORT.md` for the latest phase reports.

## What This Library Is For

The long-term goal is to let an Agent receive a natural-language video intent such as:

```json
{
  "product_type": "AI SaaS",
  "scene_type": "hero_title",
  "tone": "premium, futuristic, clean",
  "copy": {
    "headline": "Launch faster with AI agents",
    "subtitle": "From screen recording to cinematic product video"
  },
  "aspect_ratio": "16:9",
  "duration": 4
}
```

Then the Agent can search `05_registry/presets.json`, choose a suitable preset, fill editable params, and render through HyperFrames.

## Workflow

```text
collect web motion resource
  -> record source URL, license status, and local path
  -> classify tags, style, use case, and tech stack
  -> analyze motion language and adaptation feasibility
  -> rewrite as an original HyperFrames-compatible preset
  -> expose editable JSON params
  -> render MP4 preview and thumbnail
  -> register in presets.json
  -> make available for Agent recommendation and video assembly
```

## Directory Map

```text
motion-preset-library/
  01_sources/              Raw and reference resources grouped by origin.
  02_presets/              Design-level preset drafts and notes.
  03_hyperframes_adapted/  Runnable HyperFrames-ready preset packages.
  04_previews/             Preview media: images, GIFs, MP4s, thumbnails.
  05_registry/             Machine-readable registry files.
  06_tools/                Import, discovery, analysis, conversion, and verification tools.
  07_docs/                 Guidelines for design, licensing, adaptation, and Agent calls.
```

## Registry Files

`05_registry/sources.json`
: Every collected source or reference. Each record should include source URL, platform, creator if known, license state, local path, resource type, tech stack, commercial state, and notes.

`05_registry/presets.json`
: Agent-facing preset catalog. Adapted presets should include source IDs, category, style tags, motion traits, default duration, supported aspect ratios, editable params, HyperFrames path, preview MP4, thumbnail, and license note.

`05_registry/licenses.json`
: License categories and commercial-use rules.

`05_registry/tags.json`
: Controlled vocabularies for categories, use cases, visual styles, motion traits, and technical types.

## Adapted Presets

The first 10 adapted presets are:

| ID | Category | Package |
| --- | --- | --- |
| `apple_minimal_reveal_001` | text | `03_hyperframes_adapted/text/apple_minimal_reveal_001/` |
| `linear_saas_word_stagger_001` | text | `03_hyperframes_adapted/text/linear_saas_word_stagger_001/` |
| `vercel_gradient_sweep_001` | text | `03_hyperframes_adapted/text/vercel_gradient_sweep_001/` |
| `runway_cinematic_type_001` | scene | `03_hyperframes_adapted/scene/runway_cinematic_type_001/` |
| `ai_data_decode_001` | text | `03_hyperframes_adapted/text/ai_data_decode_001/` |
| `cyberpunk_glitch_assemble_001` | text | `03_hyperframes_adapted/text/cyberpunk_glitch_assemble_001/` |
| `founder_pitch_bold_hook_001` | text | `03_hyperframes_adapted/text/founder_pitch_bold_hook_001/` |
| `product_feature_card_reveal_001` | scene | `03_hyperframes_adapted/scene/product_feature_card_reveal_001/` |
| `metric_counter_hit_001` | text | `03_hyperframes_adapted/text/metric_counter_hit_001/` |
| `cta_logo_sting_001` | scene | `03_hyperframes_adapted/scene/cta_logo_sting_001/` |

Each package contains:

- `index.html`
- `composition.html`
- `manifest.json`
- `params.example.json`
- `README.md`

## Common Commands

Verify the collected source library:

```bash
python3 motion-preset-library/06_tools/analyze-motion/verify_library.py \
  --min-github-sources 50 \
  --min-collected-presets 50 \
  --min-enriched-github-sources 50
```

Verify the 10 adapted presets:

```bash
python3 motion-preset-library/06_tools/analyze-motion/verify_adapted_presets.py \
  --expected-count 10 \
  --lint
```

Recommend presets for an Agent request:

```bash
python3 motion-preset-library/06_tools/analyze-motion/recommend_preset.py \
  --product-type "AI SaaS" \
  --scene-type hero_title \
  --tone "premium futuristic clean" \
  --duration 4 \
  --aspect-ratio "16:9"
```

Render an adapted preset preview:

```bash
npx hyperframes render \
  motion-preset-library/03_hyperframes_adapted/text/apple_minimal_reveal_001 \
  -o motion-preset-library/04_previews/mp4/apple_minimal_reveal_001.mp4 \
  --quality draft \
  --fps 24 \
  --workers 1
```

Regenerate the first 10 adapted preset packages from registry-backed templates:

```bash
python3 motion-preset-library/06_tools/convert-to-hyperframes/adapt_top10_presets.py
```

## Adding A Source

Use the import tool so registry and local folders stay consistent:

```bash
python3 motion-preset-library/06_tools/import-source/import_source.py \
  --name "GSAP Mask Reveal Text" \
  --source-url "https://example.com" \
  --platform "CodePen" \
  --resource-type "text_animation" \
  --tech-stack HTML CSS GSAP \
  --local-path "01_sources/codepen/gsap-mask-reveal-text/" \
  --license unknown \
  --commercial-state unknown
```

Minimum source metadata:

- source URL or clear local source note
- platform
- creator, if known
- license state
- commercial state: `commercial_safe`, `reference_only`, or `unknown`
- local path
- resource type
- tech stack
- notes about adaptation feasibility

## Adding Or Updating A Preset

Use the preset tool for registry updates:

```bash
python3 motion-preset-library/06_tools/convert-to-hyperframes/add_preset.py \
  --id text_mask_reveal_001 \
  --name "Premium Mask Reveal" \
  --category text \
  --subcategory mask-reveal \
  --status planned
```

An adapted preset should have:

- a runnable HyperFrames package under `03_hyperframes_adapted/`
- editable params in `params.example.json`
- registry metadata in `05_registry/presets.json`
- one 16:9 MP4 preview
- one thumbnail
- clear license note and commercial state

## License Policy

Be conservative by default.

- Unknown license means `unknown` or `reference_only`.
- CodePen, Dribbble, Behance, and brand videos are references unless explicitly licensed.
- GitHub sources require license review before commercial use.
- Commercial projects should prefer MIT, Apache, CC0, permissive assets, or original rewrites.
- Do not copy brand assets, logos, illustrations, icons, or complete visual systems.
- Style language may be studied; production presets should be original implementations.

## Design Notes

Adapted presets should be timeline-friendly and Agent-callable:

- replaceable headline and subtitle
- replaceable colors, font family, and background style where practical
- default 16:9 support
- duration control
- JSON-callable params
- no dependency on scroll or pointer interaction
- renderable through `npx hyperframes render`
- suitable as a Launch Video scene or sub-composition

## Key Docs

- `PROJECT_REQUIREMENTS.md`: original project requirements
- `COLLECTION_REPORT.md`: current collection status
- `ADAPTATION_REPORT.md`: first adapted preset batch
- `07_docs/preset-design-guideline.md`: preset design principles
- `07_docs/hyperframes-adaptation-guide.md`: adaptation rules
- `07_docs/license-guideline.md`: licensing rules
- `07_docs/agent-calling-guide.md`: Agent selection and calling pattern
