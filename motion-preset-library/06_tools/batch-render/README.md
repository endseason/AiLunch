# Batch Render Tools

This folder is reserved for batch rendering preset previews and complete launch
video test sequences.

Target usage:

```bash
python3 motion-preset-library/06_tools/batch-render/render_batch.py --status adapted
```

The script should iterate over `05_registry/presets.json`, read each adapted
package manifest, render previews, and update registry preview paths.

