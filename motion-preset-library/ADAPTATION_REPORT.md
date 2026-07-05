# Adaptation Report

Generated on 2026-07-05.

## Phase 1 Adapted Presets

The first 10 motion presets have been converted into local HyperFrames-ready packages with registry metadata, editable parameter examples, MP4 previews, and thumbnails.

| Preset ID | Category | Preview |
| --- | --- | --- |
| `apple_minimal_reveal_001` | text | `04_previews/mp4/apple_minimal_reveal_001.mp4` |
| `linear_saas_word_stagger_001` | text | `04_previews/mp4/linear_saas_word_stagger_001.mp4` |
| `vercel_gradient_sweep_001` | text | `04_previews/mp4/vercel_gradient_sweep_001.mp4` |
| `runway_cinematic_type_001` | scene | `04_previews/mp4/runway_cinematic_type_001.mp4` |
| `ai_data_decode_001` | text | `04_previews/mp4/ai_data_decode_001.mp4` |
| `cyberpunk_glitch_assemble_001` | text | `04_previews/mp4/cyberpunk_glitch_assemble_001.mp4` |
| `founder_pitch_bold_hook_001` | text | `04_previews/mp4/founder_pitch_bold_hook_001.mp4` |
| `product_feature_card_reveal_001` | scene | `04_previews/mp4/product_feature_card_reveal_001.mp4` |
| `metric_counter_hit_001` | text | `04_previews/mp4/metric_counter_hit_001.mp4` |
| `cta_logo_sting_001` | scene | `04_previews/mp4/cta_logo_sting_001.mp4` |

## Notes

- The packages are original HTML/CSS/JS rewrites inspired by collected source metadata, not direct copies of third-party visual assets.
- Registry license status remains conservative until each source inspiration path is reviewed for commercial use.
- `product_feature_card_reveal_001` uses a static inline overlay fallback because the initial `.cards` class structure rendered as a black frame in HyperFrames streaming capture.

## Verification

Run:

```bash
python3 motion-preset-library/06_tools/analyze-motion/verify_adapted_presets.py --expected-count 10 --lint
```
