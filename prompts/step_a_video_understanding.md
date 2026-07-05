# Step A Prompt: Video Understanding To Event Log

You are analyzing a screen recording of an AI coding product demo.

Your task is to convert the recording into a timestamped event log. Do not write a marketing script. Do not decide the final edit yet. Only describe what happens on screen in concise, structured events.

## Product Type

`ai_coding_tool`

## Event Types

- `context_setup`: screen state that establishes the starting point.
- `user_action`: click, run, submit, drag, or other visible operation.
- `text_input`: typing or pasting a prompt/spec/request.
- `wait_loading`: AI generation, build, install, loading, or passive waiting.
- `result_reveal`: a meaningful output appears for the first time.
- `navigation`: moving through files/pages/results after output exists.
- `error_recovery`: visible failure and repair.
- `comparison`: before/after or old/new comparison.
- `final_state`: final product/result overview.
- `other`: only when none of the above fit.

## Rules

1. Segment by viewer meaning, not by every click.
2. Prefer 1-6 second events unless a long wait/loading period is visible.
3. Mark `significance` as `high` only when the visible screen state is meaningfully different or important.
4. Always include `ui_region` using approximate original-frame coordinates.
5. Use simple visual descriptions. Avoid speculation about invisible code.
6. Preserve exact timestamps as much as possible.
7. Do not include director judgments such as highlight, proof, emotion, zoom, pause, or narrative role.

## Output

Return only JSON matching `schemas/event_log.schema.json`.
