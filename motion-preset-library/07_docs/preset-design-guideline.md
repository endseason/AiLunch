# Preset Design Guideline

A preset should be small enough to reuse and opinionated enough to carry a clear
motion style.

## Good Preset Shape

- one primary motion idea
- one obvious use case
- editable copy and colors
- deterministic timeline
- 16:9 first, with responsive layout notes for 9:16 and 1:1
- no required mouse, scroll, or network state

## Naming

Use stable ids:

```text
<category>_<style_or_motion>_<three_digit_number>
```

Examples:

- `text_mask_reveal_001`
- `scene_feature_card_reveal_001`
- `transition_zoom_depth_001`

## Status Values

- `planned`: identified target, not implemented
- `collected`: source exists, not adapted
- `prototype`: local experiment works, registry incomplete
- `adapted_local`: local HyperFrames-ready package exists
- `adapted`: complete preset with preview and registry metadata
- `deprecated`: kept for history, not recommended

