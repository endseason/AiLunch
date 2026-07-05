# Motion Library

This directory is the HyperFrames-ready motion layer for Step 4.

The product UI should not expose HyperFrames directly. It reads `registry.json`,
shows motion presets as visual choices, and stores only preset ids per shot.

Planned preset package shape:

```text
text-motions/<preset-id>/
  manifest.json
  composition.html
  preview.webm

shot-motions/<preset-id>/
  manifest.json
  composition.html
  preview.webm

transitions/<preset-id>/
  manifest.json
  composition.html
  preview.webm
```

For the current MVP, `registry.json` is the source of truth and the UI uses CSS
preview classes as a low-cost stand-in for generated HyperFrames previews.
