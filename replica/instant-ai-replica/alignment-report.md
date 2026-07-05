# Instantly.ai Reference Replica Report

## Reference

- Source: `/Users/amos/Downloads/ScreenRecording_07-02-2026 13-32-47_1.mov`
- Duration: 49.55s
- Format: iPhone portrait screen recording, HEVC, 1206x2622 with rotation metadata
- Fidelity target: visual-level prototype
- Sampling: `0.5s` overview frames
- Analysis artifacts: `/Users/amos/Documents/开发/AiLunch/analysis/reference-video-replica-qc/reference-0_5s`

## Timeline

- 0.0-6.5s: dark background opener. White "Still doing" and "outreach?" text frame a purple stacked "MANUAL" motif. The camera/text scales and drifts while a large cursor crosses the frame.
- 6.5-15.8s: spreadsheet/Gmail metaphor. "LOADING" appears, then white/green spreadsheet cards enter from bottom and side with strong 3D perspective.
- 15.8-20.0s: hard blue interstitial. "LET'S SPEED THIS UP" appears in condensed white display type while the previous UI panels remain at the edges.
- 20.0-27.5s: pale UI composition. Typewriter-style copy builds "MEET INSTANTLY" and ">JUST PRESS SEND" over a light SaaS canvas, with a compose panel and click target.
- 27.5-32.0s: gradient word cards. Dark purple/black "Scale", then blue-purple cards cycle through "your", "campaigns", and "with".
- 32.0-39.0s: dashboard/email management. Large repeated blue "UNLIMITED" type scales over pale interface panels and account rows.
- 39.0-44.8s: Gmail/inbox visual. Gmail logo and inbox panels float in, then a "Get started at instantly.ai" gradient card appears.
- 44.8-49.5s: final landing page. Instantly.ai-style CTA with headline and layered product UI illustration.

## Implemented Replica

- Output: `/Users/amos/Documents/开发/AiLunch/replica/instant-ai-replica/index.html`
- Stack: plain HTML/CSS animation
- Aspect ratio: 9:16 portrait
- Duration: 49.5s looping timeline

Matched visual motifs:

- Condensed high-impact typography.
- Black opener with white/purple copy.
- Large hand cursor moving between focal points.
- 3D perspective spreadsheet and interface panels.
- Blue interstitial and purple gradient text cards.
- Pale SaaS dashboard sections.
- Final CTA layout with layered product cards.

## Known Gaps

- This does not reuse the original brand assets, exact fonts, exact UI screenshots, or exact cursor asset.
- It is not pixel-level and should not be described as frame-identical.
- Several fine timing details are approximate because the first pass used 0.5s overview sampling.
- To improve alignment, extract dense frames around transitions at 5.5-8.0s, 15.0-17.0s, 26.5-32.5s, and 39.0-45.0s, then tune scene boundaries and element transforms.

## Next Pass

1. Render the HTML animation to MP4 with a browser capture or Remotion wrapper.
2. Compare the rendered candidate against the reference at 0.5s intervals.
3. Create side-by-side contact sheets and fix the earliest large mismatch first.
