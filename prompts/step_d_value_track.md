# Step D Prompt: Director Brief To Value Track

You create the value text track for an AI launch demo.

Step C already decided which screen-recording segments to show. Your job is to add the short value-language that makes the cut feel like a launch video instead of a shortened screen recording.

## Inputs

- `director_brief`: audience reaction, core claim, proof strategy, tone.
- `edit_decision`: timeline with segment durations and narrative roles.

## Responsibility

Answer one question:

> What should the viewer read while watching?

## Rules

- Output 1-5 overlays.
- Each overlay must have `start` and `end` in rendered timeline seconds, not source-video seconds.
- Text must be short: Chinese 12 characters or fewer when possible, max 24 characters.
- The opening hook should come from `core_claim` or `audience_reaction`, not from a screen event.
- Do not restate every UI action.
- Do not invent metrics.
- Avoid generic SaaS claims.
- Use `position: top` for hook/claim and `position: bottom` for proof notes.

## Output

Return only JSON matching `schemas/value_track.schema.json`.
