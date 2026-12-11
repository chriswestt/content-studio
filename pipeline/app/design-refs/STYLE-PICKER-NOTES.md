# Style picker: API and fields for the Content Studio UI

Written 2026-10-22 by the Content Editor agent. Live in Worker version 74e68bea (deployed 18:03 PT). The current UI is deliberately minimal (one Style select). Restyle freely; keep the fields below.

## Starting a job
`POST /api/jobs` with JSON `{kind, file, options}` (the Worker writes it to R2 `requests/<id>.json`; the box agent picks it up within ~3 s).
- `file`: the R2 key returned by the upload (`uploads/<id>/<name>`).
- `kind: "clips"` (clip finder): `options = {n: 3|6|10, hook: true|false, style?: "<style id>"}`.
  - With `style`, the box finds/cuts clips exactly as before, then edits **every** clip in that style. Optional `style_n` (int, 0 = all, the default) limits it to the N best-scored clips.
  - Without `style`: plain clips, same as before.
- `kind: "reel"` (one raw take): `options = {style?: "<style id>", captions, cuts}`. With `style` → pack edit; `captions`/`cuts` only matter with no style (old quick edit).
- `kind: "styleclips"` (box supports it, no UI now): edit an earlier clip job: `options = {job: "<clip job id>", style, style_n}`.
- Default in the UI: `business-short-form-reels`. Empty or missing `style` means plain.

## Style ids (the box rejects any other id)
business-short-form-reels (Business reel: split + animations) · personal-short-form-reels (fast cut + B-roll) · explainer-panel-reel · glass-explainer-reel · visual-essay-reel · image-cluster-reel · cutout-backdrop-reel · cutout-grid-reel · split-reel · ranking-format · broll-stacked-text-edit. Also accepted, not in the UI: depth-ui-reel, educational-youtube-editor. Source of truth: `STYLES` in `/workspace/pipeline/pack-edit/pack_edit.py`.

## Job status (`GET /api/state` → `jobs[]`; the box pushes it to R2 `state/state.json`)
Each job: `id, kind, title, label, file, options, status ("queued"|"running"|"done"|"failed"|"cancelled"), stage, last, elapsed (s), outputs[], logtail, created, started?, ended?`.
- `stage` is a friendly label from the last log line, e.g. "Transcribing", "Picking moments…", "Rendering clips", "Editing in the chosen style", "Editing clips in the chosen style".
- `state.seen` vs `state.now` close together = box online. `pending` = requests not picked up yet.
- Cancel: `POST /api/jobs/<id>/cancel`.
- Timing: clip finding takes minutes; each styled clip takes about 20–25 min (Claude Opus), done one after another. A 6-clip styled job runs about 2–2.5 h, and outputs appear as each clip finishes.

## Where outputs land (`outputs[]` = `{name, url, mb}`; url = `/r2/outputs/<job>/<name>`, add `?dl=1` to download)
- Plain clips: `clip01_<slug>.mp4` … plus `clips.md`, `picks.json` at the top level.
- Styled clips: `styled/<clipNN_slug>/<Title> - 9x16 Reel.mp4` (1080x1920 master, −14 LUFS), `styled/<clipNN_slug>/<Title> - 9x16 Reel (phone).mp4` or `<Title>… (phone).mp4` (small copy), plus `report.md` (editor notes), `task.md`, `agent.md` in the same folder. Group by the `styled/<clip>/` prefix; match it to the plain clip by the `clipNN` number.
- Reel jobs with a style: `<Title> - 9x16 Reel*.mp4` (+ phone copy) and `report.md` at the top level.
- `work/` is never pushed.
