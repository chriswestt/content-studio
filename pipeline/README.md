# Content pipeline (Chris West / AIOB)

One agent, plain tools, one command each. Every model call goes through `bin/llm`: Claude Opus 4.7 first, then Codex, then Grok (Chris's rule, 2026-10-22); the model used is logged. Everything runs on the box. Nothing here posts, DMs or comments anywhere.
Instagram, YouTube and Drive access via Composio is read-only (`lib/cx.py` refuses write actions).

## The front door: Content Studio (web app)
**https://content-studio.YOUR_SUBDOMAIN.workers.dev** · password in `~/.secrets/content_app_password` on the box.
Drag in a video (multi-GB is fine), pick Reel auto-edit / Long-form edit / Clip finder, watch progress, play and download results.
Sidebar: New edit (what to make + aspect ratio + Short-form/Long-form style, then drop), Finished (videos per job as previews), YouTube packages, today's reel scripts and top reels from real IG data. Details: `app/README.md`.

## Tools (all also run from the command line)
| Tool | Command | What it does |
|---|---|---|
| reel-edit | `reel-edit/run.sh VIDEO` | Cuts silences, mistakes and retakes from the Whisper transcript; −14 LUFS; bold burned-in captions; 9:16 |
| longform-edit | `longform-edit/run.sh VIDEO` | Cuts retakes, mistakes and dead air; keeps the frame (16:9 stays 16:9); final.mp4 + CMX3600 EDL + cut list |
| clip-finder | `clip-finder/run.sh VIDEO [--n 6]` · `clip-finder/run.sh learn` | Opus picks the strongest moments, optionally pulls a hook to the front, renders 9:16 captioned clips, logs picks to learn from how posted clips do |
| youtube-package | `youtube-package/run.sh "idea"` · `youtube-package/run.sh ideas` | Outlier research (views vs the channel's own median), then Opus writes 5 titles, the scripted 30-s intro (7-point checklist), section bullets, 3 thumbnail concepts; drafts rendered |
| thumbnails | `thumbnails/run.sh --text "BIG TEXT" --highlight WORD` · `thumbnails/run.sh library` | 1280×720 drafts from real frames of Chris (rembg cut-outs) + big text + card/arrow. 3 variants. Never AI faces |
| perf-log | `perf-log/run.sh` | Pulls every reel's real IG insights → `knowledge/.../pipeline/performance/` (feeds the 8am reel-script routine) |
| app | `app/run.sh` · `app/ensure.sh` | Starts the box agent behind Content Studio (supervised; ensure.sh also rebuilds after a restore) |
| pack-edit | `pack-edit/run.sh VIDEO --style business-short-form-reels` | Creator Skill Pack styles (HyperFrames) via Claude Code headless; preview + report. Linux env: `source bin/hf-env`. See `knowledge/agents/content-editor/ROLE.md` |
| llm | `bin/llm "task"` | Model fallback Opus 4.7 → Codex → Grok for every writing/analysis step (`--tools read/write/shell`) |

Outputs: `out/` (app jobs in `out/app/<job>/`). Shared code: `lib/engine.py` (media-py wrapper), `lib/cx.py` (read-only Composio).
Change history: `CHANGELOG.md`.

## Test footage: treat these as FINISHED videos
Chris says `testdata/raw_vsl.mp4` (Drive "Raw VSL", 45 min), `testdata/main_body.mp4` and the posted reels in `/workspace/media-scratch/` are
already-edited finals, not raw test footage. Don't use them to test reel-edit or longform-edit. The only raw takes known to be on the box are `testdata/raw_hooks/*`.
Open question for Chris: the transcript of `testdata/raw_vsl.mp4` has visible retakes (e.g. "And I've helped hundreds of others..." about 10 times around 4:45-6:00),
so this file may be the raw recording rather than the final cut. Until he confirms, it is NOT used as a clip-finder input either.
`main_body_edited.mp4` is a finished cut, but it is all offer copy, so clip-finder correctly finds nothing in it. For a real clip-finder test, upload a published long-form through the app (YouTube downloads need cookies, which we don't use).
The 2026-10-21 long-form test ran on this VSL file; treat its "75 retakes" count as unreliable.

## After a box restore
Restores drop `.venv`, `~/.cache/attentionos`, and `~/.cache/hyperframes/` (the Parakeet speech model Side head uses for word timing). Run `app/ensure.sh` (rebuilds via `setup.sh` if needed, then starts the app agent). Safe to run any time.
`ensure.sh` → `bin/check-deps.sh` will try to reinstall Parakeet automatically. If it is still missing, run:

    source /workspace/pipeline/bin/hf-env && hyperframes models install parakeet

Keep HyperFrames at **0.8.186** (do not upgrade). If Parakeet is missing and an ElevenLabs key is in the environment, `~/.secrets/elevenlabs_api_key`, or the shell profile, `skills/side-head-captions/scripts/stt.py` falls back to ElevenLabs automatically. There is no ElevenLabs key on the box today.

## Limits worth knowing
- The box can't download from YouTube (YouTube's bot check) and we don't use cookies to get round it. Upload the file instead.
- YouTube Data API search quota is used up most days, so research uses public YouTube search/channel listings (yt-dlp, metadata only).
- One video job runs at a time (RAM is ~15 GB). Long-form renders one part at a time.
