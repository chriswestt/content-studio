# clip-finder
`clip-finder/run.sh VIDEO [--n 6] [--no-hook-moves] [--captions bold-pop] [--picks picks.json] [--out DIR]`
`clip-finder/run.sh learn` (match posted reels to logged clips and update the learnings) · `clip-finder/run.sh learn mark CLIP_ID SHORTCODE`

1. Transcribes (whisper base.en). 2. Opus 4.7 via `bin/llm` (falls back to Codex, then Grok) (`prompt.md`) reads the timed transcript plus content-principles, the voice guide,
strategy v2, `performance.md` and `clips/clip-learnings.md`, and picks moments, each with a hook, caption, why and score. It may move a
stronger line to the front as the hook. If nothing is strong enough it says so and renders nothing.
3. Renders each as a captioned clip at the chosen aspect: a straight cut of its source range (hook moved to the front if chosen), nothing trimmed inside (the sources are finished videos; `--tighten` brings back pause/retake cutting). 4. Logs every pick to `knowledge/.../pipeline/clips/clip-ledger.jsonl`.
`learn` pulls the IG performance log, fuzzy-matches posted reels to clips, and writes `clips/clip-learnings.md`, which the next run reads.

Use FINISHED videos (published long-form; the VSL only once Chris confirms which file is the final cut). Offer-only videos return no clips by design. Output: `clip_01_<slug>.mp4` ..., `clips.md`, `picks.json`, `transcript_timed.txt`.

Complete thoughts (2026-10-22): the prompt asks for clips that start on a stand-alone sentence and end only when the thought is finished; after picking, `snap_pick` moves ends forward to the next sentence end (or pause / clause break) and starts back to a sentence start, for the main range and the hook. picks.json keeps the model's values as start_picked / end_picked.
