# Generate Preview Tools

This folder is reserved for preview generation adapters.

Expected responsibilities:

- render an adapted HyperFrames composition to MP4
- extract a thumbnail frame
- optionally create GIF previews
- write output paths back into `05_registry/presets.json`

The project already has HyperFrames installed through the root `package.json`.
Wire the local render command here once the preferred render invocation is
finalized.

