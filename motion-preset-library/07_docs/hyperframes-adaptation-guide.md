# HyperFrames Adaptation Guide

## Target Package

```text
03_hyperframes_adapted/<category>/<preset-id>/
  manifest.json
  composition.html
  params.example.json
  README.md
```

## Manifest Basics

Each manifest should include:

- `id`
- `name`
- `category`
- `duration`
- `aspect_ratios_supported`
- `composition`
- `params_schema`
- `preview_mp4`
- `thumbnail`

## Composition Rules

- Use a fixed stage with data attributes:
  - `data-composition-id`
  - `data-width`
  - `data-height`
  - `data-duration`
- Read JSON or query params for editable fields.
- Keep animations deterministic and seekable where possible.
- Avoid scroll-triggered or pointer-triggered motion for render presets.
- Isolate external assets inside the preset folder or registered asset paths.

## Parameter Rules

Required common params:

- `headline`
- `subtitle` when relevant
- `duration`
- `brand_color`
- `font`
- `background`

Optional params:

- `emphasis_words`
- `stagger`
- `blur`
- `intensity`
- `safe_area`
- `aspect_ratio`

