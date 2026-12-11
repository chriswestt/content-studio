# Content Studio: AI video editing + clip finding system

The complete Content Studio stack used by Chris West's AI team (AIOB): the web app, the box pipeline that edits videos and finds clips, every editing and clipping skill, and the training docs the editor, strategist and social agents work from.

**Drop a raw or finished video in the browser, pick what you want (reel edit, long-form edit, clip finder, styled reel), and the box edits it and hands back finished MP4s.**

New here? Start with **[SETUP_FOR_GROKBOT.md](SETUP_FOR_GROKBOT.md)**. It has a copy-paste prompt that makes a Grok Bot install everything.

## What's inside

| Folder | What it is |
|---|---|
| `pipeline/` | The whole Content Studio codebase. It goes to `/workspace/pipeline` on the box. |
| `pipeline/app/worker/` | Cloudflare Worker: login page, dashboard UI (`index.html`), API + private R2 storage (`worker.js`), style preview images. |
| `pipeline/app/` | `box_agent.py` polls the Worker, downloads uploads, runs jobs, uploads results. `server.py` is the job queue and progress parser. `supervise.sh`, `run.sh` and `ensure.sh` keep the agent alive. `design-refs/` has the local mock server and screenshot scripts. |
| `pipeline/clip-finder/` | Clip finder. It transcribes, has the LLM pick the strongest moments (`prompt.md`), snaps them to complete sentences, can move a hook to the front, renders captioned 9:16 clips, and learns from how posted clips perform (`learn.py`). `style_clips.py` re-edits picked clips in a chosen style (default in this copy: `side-head-captions`). |
| `pipeline/reel-edit/` | Raw talking-head to 9:16 reel. Cuts silences, mistakes and retakes, levels to -14 LUFS, burns in captions. |
| `pipeline/longform-edit/` | Long-form cut. Removes retakes, mistakes and dead air, keeps the frame, outputs an EDL and a cut list. |
| `pipeline/pack-edit/` | Runs a styled edit headless and returns a preview and a report. The public copy ships our own styles: `side-head-captions` (scripted) and `ads-reel` (Claude Code + HyperFrames). If a style skill is not installed, it stops with a clear message. |
| `pipeline/youtube-package/` | Outlier research, then titles, a scripted intro, section bullets and thumbnail concepts. |
| `pipeline/thumbnails/` | 1280x720 thumbnail drafts made from real frames: cut-out, big text, card or arrow. |
| `pipeline/perf-log/`, `pipeline/content-pull/` | Pull real Instagram insights into the knowledge base so the clip finder and strategist learn from them. Both are read-only. |
| `pipeline/bin/` | `llm` is the model router (Grok first, then Claude Opus, with hard timeouts). `hf-env` is the HyperFrames/Linux environment. `linux-shims/` holds the ffmpeg/swiftc stand-ins and face models. Also here: `instagram-reel-spam`, `broll-text-reel`, `reel-bg-swap`, transcription, and docx exporters. |
| `pipeline/lib/` | `engine.py` wraps the AttentionOS media-py cut engine. `cx.py` is a read-only Composio executor that refuses any write action. |
| `skills/cli/` | 12 SKILL.md skills for Claude Code / Codex / Grok Build: the 9 HyperFrames engine skills (Apache-2.0), `watch` (MIT), and our own `side-head-captions` and `ads-reel`. They go to `/workspace/skills`, symlinked into `~/.claude/skills`. |
| `skills/creator-profile-example/` | Our filled `~/.claude/creator-profile` (brand, fonts, camera setup, CTA style). Edit it, or fill in your own brand, fonts and camera setup, to make it yours. |
| `skills/grok-bot/` | Grok Bot workflow skills: `instagram-reel-spam` and `speaking-filter`, plus how to install `content-principles` (third-party, linked). |
| `agent-training/` | Everything the agents are trained on: role files for Content Editor, Content Editor 2, Content Strategist and Social Media Manager; the content strategy; speaking-psychology library; hook, script, reel-style and format studies; clip learnings; performance summaries; brand ecosystem and voice guide; story bank; daily reel examples. It goes to `/workspace/knowledge`. |

## How a job flows

1. In the browser (Worker), you upload in 48 MB parts straight to a private R2 bucket, so multi-GB files work.
2. The Worker writes a job request. `box_agent.py` polls every 3 seconds over HTTPS, so the box needs no inbound ports.
3. The box downloads the video and runs the matching CLI tool. Progress streams back to the dashboard.
4. Results go back to R2. The dashboard shows previews, downloads, and a per-job "Export to Desktop" button.
5. One video job runs at a time (about 15 GB of RAM). AI steps go through `bin/llm`, with Grok first, then Claude.

## Rules baked into this system

- **Quality never drops for speed.** Every item in a batch gets the full checks a single item gets.
- **Nothing posts by itself.** The pipeline never posts, DMs or comments. Social access is read-only.
- **No invented facts, no AI faces.** Thumbnails use real frames only.
- Full team rules: `agent-training/TEAM-RULES.md`.

## Not included (on purpose)

- **Secrets.** No keys, tokens, passwords, hashes or account IDs. See `.env.example` for the names.
- **Media.** No personal videos, uploads, outputs, job logs, or frame libraries. Build your own with `thumbnails/run.sh library`.
- **Licensed font.** The dashboard font, Neue Haas Display, is licensed and has been removed. The UI falls back to Helvetica/Arial. To add your own, put base64 `.woff2.b64` files in `pipeline/app/worker/assets/`, import them in `worker.js`, and add `@font-face` rules.
- **Rebuildable environments.** `.venv` and `.venv-vision` are left out. `setup.sh` and `bin/check-deps.sh` rebuild them.
- **Creator Skill Pack styles.** The 21 third-party Creator Skill Pack editing-style skills, and their preview posters on the dashboard style cards, are left out of this public copy on the owner's decision. The dashboard offers our own styles: Ads, Side head, Plain cut and Clean cut. The clip finder itself (our code and prompt) is fully included.
- **Third-party repos.** Install these from source: AttentionOS media-py (MIT, https://github.com/evanbaker315/AttentionOS), the HyperFrames CLI (npm `hyperframes@0.8.186`), and content-principles (https://github.com/aiwithremy/content-principles).

## Licences

- Our code and docs: shared for use by the recipient.
- HyperFrames skills: Apache-2.0. See `skills/cli/NOTICE-HyperFrames.txt`.
- `watch`: MIT. Its licence is inside the skill.
- Bundled fonts in skills (Playfair Display, Caveat, Inter, EB Garamond, JetBrains Mono): SIL OFL.
- Face models in `pipeline/bin/linux-shims/`: OpenCV YuNet and MediaPipe Face Landmarker, both Apache-2.0.
