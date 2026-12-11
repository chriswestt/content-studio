# Content Studio

**URL:** https://content-studio.YOUR_SUBDOMAIN.workers.dev  
**Password:** stored on the box at `~/.secrets/content_app_password` (one password; stays signed in for 30 days per browser).

## How it works
The box can only make outbound HTTPS calls (no inbound ports, and Cloudflare Tunnel's port 7844 is blocked), so:
- **Cloudflare Worker `content-studio`** (your Cloudflare account) serves the page, checks the password, and stores files in the **private R2 bucket `content-studio`**. Uploads go from the browser straight to R2 in 48 MB parts (Cloudflare's per-request cap is 100 MB), 3 at a time, with retries, so multi-GB long-form works.
- **Box agent** (`box_agent.py`) polls the Worker every 3 s over HTTPS: picks up new jobs, downloads the video (resumable), runs the same CLI tools, streams progress back, then uploads the results to R2 for playback/download.
- Box ↔ Worker auth: bearer token in `~/.secrets/content_app_box_token`. Cookie signing key: `~/.secrets/content_app_session_key`. Worker secrets: `APP_PASSWORD_SHA256` (only the hash of the password), `SESSION_KEY`, `BOX_TOKEN`.

## Run / restart
The agent runs under `app/supervise.sh` (restarts it within 5 s if it dies). A box restore kills everything: run `app/ensure.sh` (rebuilds the venv/models if missing, then starts the agent).

`/workspace/pipeline/app/run.sh` (restarts the agent; log `app/agent.log`). The page shows "box online/offline" in the top right.
If the box restarts, run it again. Jobs that were running get re-queued automatically.

## Files
- `worker/worker.js`, `worker/index.html`, `worker/login.html`, `worker/assets/*.b64`: the Cloudflare side. Redeploy = upload them as the `content-studio` script (assets as text modules named `assets/<file>.b64`) with `keep_bindings: [secret_text]` + the BUCKET r2 binding, so APP_PASSWORD_SHA256, SESSION_KEY and BOX_TOKEN stay. Script that does it: `backups/2026-10-22-pre-redesign/deploy_code_redesign.js` (regenerate it from the current files before reuse).
- UI (redesign 2026-10-22, plain HTML/JS, no build): hover-expanding sidebar (New edit · Finished · YouTube packages · Reel scripts · Top reels), AIOB brand (white + greens from the AIOB site's globals.css: #014421 sidebar/buttons, #087a42 done, #1ea65a running, #dbffe9 mint, #f7faf5 wash; icon/wordmark in white and #014421; style cards show preview stills `assets/style-<id>.webp` from the pack site's sample posters, Neue Haas Display subset served at `/assets/`, public). New edit: what to make, aspect ratio (9:16/16:9/1:1, styled edits only), style cards in two groups (Short-form, Long-form; skill ids stay internal), drag-and-drop; the job starts when the upload finishes and shows agent-plan style steps from the real job status. Finished: one row per job ("Clipped: Identity Shifting"), videos as a grid of muted previews that play in view/on hover, click = player + download (phone copy too). YouTube packages: small collapsed rows; expanded = title options, thumbnail drafts, description, outlier thumbnails it studied, other sections. No raw .md/.json filenames anywhere.
- Local preview without the Worker: `python design-refs/mock_server.py 8799` (fakes /api/state and /r2/* from box files; `/?demo=1` adds a running, a pending and a failed job). Screenshots: `design-refs/shoot.py` (Playwright + /opt/google/chrome).
- `box_agent.py`: the relay on the box. `server.py`: job queue + progress parsing (also runnable as a local-only app: `uvicorn server:app --port 8787`).
- `jobs/`: one json + log per job. Results: `/workspace/pipeline/out/app/<job id>/`.

## Rollback (UI)
**Live version 4790cfba (2026-12-09 19:04 PT, v2.12: per-job "Export to Desktop" on each finished job row and in Just finished; folder named after the job; all-jobs export removed).** Rollback: bash /workspace/projects/content-studio-export-all/v3/rollback.sh (back to 3e0b509a). Before that: **Live version 3e0b509a (2026-12-09 18:54 PT, v2.11: Export All to Desktop exports every finished video across all finished jobs, filename prefixed with the job title, button with count in Just finished and in the Finished section).** Rollback: `bash /workspace/projects/content-studio-export-all/v2/rollback.sh` (back to 06a0661d). Before that: Live version 06a0661d (2026-12-09 18:34 PT, v2.10: Export All to Desktop button in Just finished). Rollback: `bash /workspace/projects/content-studio-export-all/rollback.sh` (back to 7db607e5, v2.9 with /board). Before that: 7db607e5 (Oct 26 v2.9), 1b1fc4f9 (v2.8). Older notes below are historical. Note: `worker/worker.js` here is now the live v2.9 copy (it was stale before 2026-12-09).

Older: live version baceb634 (2026-10-22 19:06 PT, v2.3: the site's style list + Ads, Split-Screen Lesson, Lesson Document). Before that df24e50a (19:04 PT, Side head card), 889f6ecb (18:40 PT, Fitted captions), 7a46cb12 (18:32 PT, v2: white + AIOB greens, upload box on top, style preview stills). Previous: 9c5f7101 (v1 dark redesign), then 74e68bea (minimal Style dropdown). Roll back with Cloudflare API
`POST /accounts/{id}/workers/scripts/content-studio/deployments` `{"strategy":"percentage","versions":[{"version_id":"<id>","percentage":100}]}`; v1 deploy script in `backups/2026-10-22-pre-v2/` (older: `backups/2026-10-22-pre-redesign/`, version 74e68bea). The box side is backward compatible either way.

## Changing the password
Chris set his own password on 2026-10-22 (stored in `~/.secrets/content_app_password`, chmod 600). To change it: write the new one to that file, then set the
Worker secret `APP_PASSWORD_SHA256` to its SHA-256 hex (Cloudflare API: PUT /accounts/{id}/workers/scripts/content-studio/secrets). Send only the hash:
tool layers may redact a known secret's plaintext, which is why the first plaintext attempt silently stored the wrong value.
Rotating `SESSION_KEY` (and `~/.secrets/content_app_session_key`) signs everyone out.

## Storage
R2 keeps uploads and results. Free tier covers 10 GB; past that it's ~$0.015/GB-month. Clear old `uploads/` from the bucket when it grows.
