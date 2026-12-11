# Content Studio redesign: v2 deployed 2026-10-22 18:32 PT (Worker version 7a46cb12; v1 was 9c5f7101)
`worker/index.html`, `login.html`, `worker.js` and `assets/` are now the live redesign (style picker included: grouped Short-form/Long-form
cards + aspect ratio). `proposed/` is the superseded draft (was live as 74e68bea); do not deploy it again.
Deploy script: `app/backups/2026-10-22-pre-redesign/deploy_code_redesign.js` (PUT script, keep_bindings secret_text, assets as .b64 text modules).
Rollback: POST /accounts/{id}/workers/scripts/content-studio/deployments {"strategy":"percentage","versions":[{"version_id":"<id>","percentage":100}]}
(or re-run backups/2026-10-22-pre-styles/deploy_code.js). Old files: app/backups/2026-10-22-pre-redesign/.

## v2.1 (2026-10-22 18:40 PT): Worker 889f6ecb adds the Fitted captions card (fitted-stacked-captions). Rollback target 7a46cb12; deploy script backups/2026-10-22-pre-v2/deploy_code_v2.js.

## v2.2 (2026-10-22 ~19:04 PT): Worker df24e50a adds the Side head card (side-head-captions, asset style-side-head-captions.webp, all 3 ratios). Rollback target 889f6ecb.
Deploy script backups/2026-10-22-pre-sidehead/deploy_code_v2_2.js, built by backups/2026-10-22-pre-sidehead/make_deploy.py (verified to rebuild v2.1 byte-for-byte).
Rollback: POST /accounts/{id}/workers/scripts/content-studio/deployments {"strategy":"percentage","versions":[{"version_id":"<id>","percentage":100}]}
(or run backups/2026-10-22-pre-sidehead/deploy_code_v2_1_live-889f6ecb.js), and copy backups/2026-10-22-pre-sidehead/pack_edit.py back to pack-edit/ (no restart needed).

## v2.3 (2026-10-22 19:06 PT): Worker baceb634: site style list + Ads / Split-Screen Lesson / Lesson Document. Rollback target df24e50a (Side head); deploy scripts in backups/2026-10-22-pre-ads/.

## v2.9 (2026-10-26 ~1:35 PM PT): Worker 7db607e5 adds `/board/*` (the flywheel whiteboard, static files in R2 `board/`, login required; logging in from /board returns to /board via a `cs_next` cookie). Built from the LIVE v2.8 source (`/workspace/cs-redesign/v2/deploy_code_v2_8.js`), not the older worker.js in this folder. Script: `/workspace/cs-redesign/v2/deploy_code_v2_9.js`. Rollback target <id>. Details: KB flywheel folder `board/whiteboard/README.md`.
