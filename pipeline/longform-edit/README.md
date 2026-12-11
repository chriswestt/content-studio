# longform-edit
`longform-edit/run.sh VIDEO [--lufs -14] [--plan-only] [--rotate auto] [--out DIR]`

Cuts retakes, mistakes and dead air (pauses > 0.45 s), keeps the frame (16:9 stays 16:9; a vertical source stays vertical), no captions,
−14 LUFS. `--plan-only` writes the cut list and EDL without rendering, so you can cut in your own editor.

Output (`out/longform/<name>/`): `final.mp4`, `edit.edl` (CMX3600, import into Premiere/Resolve/FCP), `keep_ranges.csv`, `cuts.md`, `transcript.txt` (timed), `summary.json`.
Input is RAW footage (takes with retakes). Don't run it on finished videos: the VSL/main body on the box are finals.
Renders with plain ffmpeg (a 45-min source ran the box out of RAM at two). Note: the 2026-10-21 tests used finished videos (VSL, main body), so their retake counts overstate real cuts. Still to test on true raw long-form.

`--review` (Side head uses it, 2026-12-02): after the cutter, an LLM pass (`engine.llm_review`) removes leftover false starts, restarts, duplicate takes and flubs, keeping the last attempt. Fails loudly if the model can't answer. Same flag on `reel-edit`. Clip-finder clips never use it.
With `--review` the cut runs on `engine.accurate_words()` (faster-whisper large-v3-turbo fp32 + Parakeet edges) instead of whisper-base.en, whose word edges are smeared; `--notes` feeds a reviewer's problems back into the LLM pass (2026-12-03).


**2026-12-03 v2:** with `--review` the kept ranges are then snapped to whole words by `engine.refine_boundaries()` (no clipped first/last word; ranges holding no word are dropped) and `render_plain` fades each segment 12 ms in/out.
