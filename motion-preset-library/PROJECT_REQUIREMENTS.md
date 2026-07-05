# Local Motion Preset Library Requirements

## Goal

Build a sustainable local Motion Preset Library for HyperFrames video
generation, launch videos, text motion, product promo packaging, and AI Agent
selection.

The library turns internet motion references and local experiments into
manageable, searchable, previewable, parameterized, HyperFrames-ready assets.

## Resource Scope

Priority sources:

- HyperFrames official examples, showcase pieces, demos, tutorials, and runnable
  compositions.
- GSAP, CSS, and JavaScript text motion such as mask reveal, SplitText,
  character stagger, kinetic typography, glitch text, typewriter effects, SVG
  stroke text, clip-path text, and shader typography.
- Three.js, WebGL, and shader motion such as particles, 3D text, data streams,
  scan lines, liquid gradients, distortion transitions, and premium tech
  backgrounds.
- Lottie, SVG, and Rive animations such as icon motion, logo stings, loading
  states, UI micro-interactions, CTA motion, and decorative elements.
- Product launch and brand references from Apple, Linear, Vercel, Stripe,
  Notion, Runway, Perplexity, developer tools, AI SaaS videos, shorts hooks,
  and landing-page motion.

## Required Build Chain

```text
network resource collection
  -> source and license record
  -> local archive
  -> motion breakdown
  -> technical feasibility review
  -> HyperFrames adaptation
  -> parameterized package
  -> preview video/GIF/thumbnail
  -> registry entry
  -> Agent search and invocation
```

## Source Metadata

Every collected resource must have metadata:

```json
{
  "id": "source_0001",
  "name": "GSAP Mask Reveal Text",
  "source_url": "https://example.com",
  "source_platform": "CodePen",
  "creator": "unknown",
  "license": "unknown",
  "download_date": "2026-07-04",
  "resource_type": "text_animation",
  "tech_stack": ["HTML", "CSS", "GSAP"],
  "local_path": "01_sources/codepen/gsap-mask-reveal-text/",
  "preview_path": "04_previews/mp4/source_0001.mp4",
  "status": "collected",
  "commercial_state": "unknown",
  "commercial_safe": false,
  "notes": "Needs license confirmation before commercial use."
}
```

## Preset Metadata

Every adapted preset must be registered:

```json
{
  "id": "text_mask_reveal_001",
  "name": "Premium Mask Reveal",
  "category": "text",
  "subcategory": "mask-reveal",
  "source_ids": ["source_0001"],
  "status": "adapted",
  "best_for": ["AI SaaS", "developer tool", "premium product launch", "hero title"],
  "visual_style": ["minimal", "premium", "clean", "cinematic"],
  "motion_traits": ["mask reveal", "word stagger", "soft blur", "slow push"],
  "duration_default": 2.4,
  "aspect_ratios_supported": ["16:9", "9:16", "1:1"],
  "editable_params": {
    "headline": "Launch faster with AI agents",
    "subtitle": "Turn your demo into a cinematic product video",
    "font": "Inter",
    "brand_color": "#ffffff",
    "background": "dark_gradient",
    "stagger": 0.06,
    "blur": 12,
    "duration": 2.4
  },
  "hyperframes_path": "03_hyperframes_adapted/text/text_mask_reveal_001/",
  "preview_mp4": "04_previews/mp4/text_mask_reveal_001.mp4",
  "thumbnail": "04_previews/thumbnails/text_mask_reveal_001.jpg",
  "commercial_safe": true,
  "license_note": "Adapted from MIT source."
}
```

## Classification

Functional categories:

- `text`
- `scene`
- `background`
- `transition`
- `ui-motion`
- `data-motion`
- `logo-motion`
- `caption`

Scene tags:

- `hero title`
- `product launch`
- `feature reveal`
- `value proposition`
- `problem statement`
- `metric proof`
- `before / after`
- `testimonial`
- `CTA`
- `social hook`
- `app demo`
- `AI SaaS intro`
- `developer tool demo`

Visual style tags:

- `Apple minimal`
- `Linear SaaS`
- `Vercel gradient`
- `Stripe editorial`
- `Runway cinematic`
- `Perplexity clean AI`
- `Cyberpunk data`
- `TikTok kinetic`
- `Enterprise trust`
- `Premium dark tech`
- `Creator economy`
- `Futuristic glass`

Technical tags:

- `HTML`
- `CSS animation`
- `GSAP`
- `Three.js`
- `WebGL`
- `Shader`
- `SVG`
- `Lottie`
- `Rive`
- `Canvas`
- `Video texture`
- `CSS mask`
- `CSS clip-path`

## HyperFrames Adaptation Requirements

Each official preset should:

1. preview locally without external interaction
2. allow text replacement
3. allow font, color, and background replacement
4. expose duration control
5. support 16:9 and aim for 9:16 and 1:1
6. use a timeline instead of scroll or pointer-dependent interaction
7. prefer seekable GSAP timeline or equivalent deterministic structure
8. export an MP4 preview
9. be callable with JSON parameters
10. work as a launch-video scene or sub-composition

## Commercial Rules

Commercial state must be one of:

- `commercial_safe`: confirmed safe for commercial use
- `reference_only`: learning or style reference only
- `unknown`: not cleared for commercial use

Rules:

- record source and license before use
- treat CodePen, Dribbble, and Behance as reference-only by default
- verify licenses for Lottie, SVG, GitHub, and Rive assets
- prefer MIT, Apache, CC0, and original rewrites for customer projects
- never copy brand assets, logos, illustrations, icons, or complete designs
  into commercial deliverables without permission

## First Phase Acceptance

First phase is complete when:

- at least 50 source records exist
- at least 10 presets are adapted into HyperFrames-ready folders
- each adapted preset has a 16:9 MP4 preview and thumbnail
- every preset has editable JSON params
- `presets.json` can be read by an Agent for recommendation
- a natural-language Agent request can select a suitable preset
- HyperFrames renders at least one complete 10-15 second launch-video segment
  using this library

