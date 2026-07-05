# Agent Calling Guide

Agents should read `05_registry/presets.json`, score presets against the user
request, and return a preset id plus editable params.

## Input Shape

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
  "duration": 4,
  "emphasis_words": ["faster", "AI agents"]
}
```

## Output Shape

```json
{
  "recommended_preset": "text_3d_hero_title_local",
  "reason": "Matches AI SaaS hero title use with premium dark tech motion.",
  "params": {
    "headline": "Launch faster with AI agents",
    "subtitle": "From screen recording to cinematic product video",
    "brand_color": "#7C5CFF",
    "duration": 4
  }
}
```

## Recommendation Signals

Score against:

- `best_for`
- `visual_style`
- `motion_traits`
- `category`
- `aspect_ratios_supported`
- status, preferring `adapted` and `adapted_local`
- `commercial_safe` when output is for client work

