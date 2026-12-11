# AIOB content pipeline: vision and build plan (2026-10-21)

Owner: Content Strategist bot. Status: plan for Chris to approve. Page: https://cursor.com/canvas/store-<id>/<id>

## Chris's ideal pipeline (his words, summarized)
1. **Daily reels, scripted:** 7 a day. 2 spin-offs of what's going viral on X (and opinions there), 2 helpful to his business/AI audience, 2 philosophical/mindset, 1 likability/personality.
2. **YouTube on demand:** he brings or asks for an idea; we scrape similar outlier videos (titles, thumbnails, everything) and return 5 titles, the full 30-second intro written to the 7-point checklist, bullet points per section, and thumbnails.
3. **Editing:** drop a raw file in, the mistakes get cut, a final version comes back.
4. **Clipping:** drop the final long-form in, get a batch of ready Reels (including pulling a strong moment to the front as the hook), and it learns over time.
5. **Reel auto-edit:** film a reel, drop it in, get it back edited.

## Operating model (Chris's direction, 2026-10-21)
- **One agent:** the Content Strategist bot does research, scripting and planning from the knowledge base (voice guide, strategy v2, story bank, decisions file, 7-point checklist, content-principles skill). CEO bot covers chief-of-staff.
- **AttentionOS is plumbing only.** Its seven agents, deterministic validators and claim ledger are dropped. Chris's claims are used as written (decisions file).
- **Nothing publishes without Chris's approval.**

## Target pipeline
```mermaid
flowchart LR
  X[X connector: trends, search, news] --> R[Research: Content Strategist bot]
  YT[YouTube connection + yt-dlp: outliers, titles, thumbnails] --> R
  IG[Apify via Composio: IG/TikTok outliers] --> R
  KB[Knowledge base: voice guide, strategy v2, story bank, 7-point checklist, content-principles] --> R
  R --> D[Daily 7 reel scripts, chat drop]
  R --> P[YouTube package: 5 titles, 30s intro, section bullets, thumbnail briefs]
  P --> T[Thumbnail compositor: real frames/photos + templates, 3 variants]
  D --> F1[Chris films reels]
  P --> F2[Chris films long-form]
  F1 --> AE[Reel auto-edit: media-py cut-plan, render, finish, QC]
  F2 --> LE[Long-form cut: media-py cut-plan, or Jason's editor in an app]
  LE --> CL[Clipper: transcript, moment picks, hook transplant, 9:16 render]
  AE --> A[Chris approves]
  CL --> A
  T --> A
  A --> PUB[Publish: manual now, Zernio later, always approved]
  PUB --> M[Metrics: own posts + clip ledger]
  M --> R
```

## What the resources really do

### AttentionOS (cloned at /workspace/AttentionOS, commit 89f6781, 2026-10-15)
| Area | Reality |
|---|---|
| X/Twitter trends | **Not built.** Trend radar uses RSS, Google News, Reddit, Hacker News, GitHub; "X via Apify" is listed as planned. Our X connector already covers this. |
| Outlier scoring | Real: `x = metric ÷ creator's rolling median` (mature posts ≥48h, last 120 days, pinned excluded; IG 70% comments/30% views; floors such as 50 comments IG / 20k views TikTok). Built for IG and TikTok; YouTube via yt-dlp is described for Shorts metrics, not long-form title/thumbnail research. Easy to re-implement as a formula; no need to run the stack for it. |
| Scripting validators, claim ledger | Dropped per Chris. (They would also have fought his voice: the validator requires 3–5 hashtags and the original-script skeleton is fixed six beats.) |
| Editing (cut engine) | Real and the most valuable part. `media-py` is a **standalone Python CLI** (JSON in/out, MIT): prep (proxy, whisper.cpp transcript, silence map), cut-plan (dual-threshold silence, last-full-take-wins, spoken "cut that" notes, stutters, fillers, ≤0.15s pauses), render (1080×1920, face-tracked reframing, jump-cut zooms, punch-ins, word-by-word captions, voice chain, music ducking), finish (−14 LUFS), QC. Docs: ~16.5s wall for a 60s clip on an 8-core M3. Tuned for vertical talking-head reels. |
| Clipper / long-to-short | **None.** No clip finder, no long-form editing mode. |
| Trial reels | Real: makes N variations (speed 1.03–1.10×, colour, caption/title styles, hashtags) of a clean reel and checks them; scheduling needs Zernio. `trial-plan/render/verify` are also standalone media-py commands. |
| Thumbnails | Listed under the Art Director, but no thumbnail feature is documented or present in code; images provider is "templates only". |
| Studio dashboard | Requires the full Docker stack (Postgres + worker). Its scripts, edit queue (the Art Director agent writes each edit plan), research teardowns and approvals are agent-driven. **Studio cannot be used meaningfully without the agents.** |
| Scrapers | Adapters for Apify, yt-dlp, IG Graph API exist inside the stack. We already have Apify through Composio, and yt-dlp installs on the box with `uv tool install yt-dlp`. Nothing to gain from the stack here. |
| Publishing | Zernio/Blotato adapters inside the stack. Zernio can be called directly later; no need for the stack. |
| Hosting | Docker Compose; 4 GB RAM min, 8 GB recommended; VPS 2 vCPU/4 GB (8 GB if editing a lot), $10–20/mo. The box has no Docker and ~4 GB RAM free of 15. |

**Verdict:** do not run AttentionOS. Lift `media-py` (cut engine + trial reels) and run it as a CLI on the box (no Docker, no Postgres, no agents). Use a Page as the dashboard.

### Jason Cooperson's Claude Video Editor
- Claude Code project folder: intake → WhisperX rough cut (silences, bad takes, filler, audio polish) → planned graphics (HyperFrames) → subtitles, through 8 steps; works inside Premiere, Resolve, Final Cut or CapCut, or renders with ffmpeg; includes a long-form → 9:16 clipper.
- Free starter prompt = rough cuts only. Full version is inside AI Leverage Lab on Skool: **$75/month** (Skool page; monthly sales final, annual has a 7-day prorated refund).
- Runs on the machine with the editing app (Chris's Mac).
- Strength vs media-py: timeline inside a real editing app, motion graphics, ready-made clipper. Weakness: paid, runs on the Mac, unknown quality on Chris's footage until tried.

### What we already have
X connector (search, trends by WOEID, news, user posts, quote posts; ~1000 reads/day, 25 per call), Composio/Apify (IG/TikTok/YouTube scraping), YouTube connection, Claude Code on Opus 4.7 on the box, faster-whisper via uv on the box (used for 600+ source transcripts), ffmpeg, the knowledge base, scheduled routines, Chris's MacBook Pro registered (file copy to box is capped at 100 MiB per file).

## The five workflows

| # | Workflow | Recommended | Alternative | Today vs setup |
|---|---|---|---|---|
| 1 | Daily 7 reel scripts | Content Strategist bot routine: X trends/search/news + niche watchlist → 7 scripts in the mix (2 X spin-off, 2 business/AI, 2 philosophy, 1 likability), audited with content-principles, in Chris's voice, dropped in chat daily | Same, but IG/TikTok outliers from Apify feed the business/AI slots | **Today.** Needs: drop time, X watchlist |
| 2 | YouTube package on demand | Bot: YouTube connection + yt-dlp outlier search (views ÷ channel median), pull titles + thumbnails → 5 titles, 30s intro (7-point checklist), section bullets, 3 thumbnail concepts | Add Apify YouTube actor for bigger scans | **Today** (yt-dlp install is 1 command) |
| 2b | Thumbnails | Box compositor: hero-frame picker from Chris's footage/photo library + cut-out (segmentation of real pixels, no generative fill) + text/arrow templates → 3 variants at 1280×720 for YouTube Test & Compare (up to 3, winner by watch time, desktop Studio). Thumbnail playbook learned from outlier thumbnails | Templates in Canva/Photoshop that Chris or an editor fills; bot supplies frame pick + text | Setup ~1–2 weeks. Needs a real photo library |
| 3 | Long-form editing | media-py cut-plan on the raw file (retakes, "cut that", fillers, silences; pause limit loosened for long-form) → keep-ranges rendered 16:9 by ffmpeg | Jason's editor in Chris's editing app (timeline + graphics), $75/mo | Pilot needed: media-py is tuned for vertical reels; 16:9 long-form is untested |
| 4 | Clipping | Build on box: transcript → bot picks moments (content-principles + outlier hooks) → hook transplant (strongest line moved to the front) → media-py 9:16 render with face tracking + captions → batch with reasons. Clip ledger + post metrics → learns | Jason's clipper (Leverage Lab) | Setup ~2–3 weeks. Not in AttentionOS |
| 5 | Reel auto-edit | media-py on the box (prep → cut-plan → render → finish → QC), house style set once | Jason's editor on the Mac | Setup ~3–5 days (uv sync + whisper model + pilot on 3 reels) |

## Dashboard: Page vs AttentionOS Studio vs own app
- **Page (recommended now):** a "Content board" Page the bot updates: today's 7 scripts, YouTube packages, edits/clips waiting for approval with links, decisions. Zero hosting, zero cost. Video files go to Chris through chat or a shared folder, since a Page doesn't host his raw footage.
- **AttentionOS Studio:** needs the full Docker stack + agents (dropped). Not worth it.
- **Own small web app (later, only if needed):** drag-and-drop upload + approve buttons. Only worth building if file handoff and approvals in chat become the bottleneck.

## Phased build order
- **Phase 0 (start now):** daily 7-reel script routine; YouTube package on demand; content board Page; install yt-dlp.
- **Phase 1 (week 1–2):** reel auto-edit pilot with media-py on 3 real reels; thumbnail playbook from 30–50 outlier thumbnails; compositor v1; settle file handoff.
- **Phase 2 (week 2–4):** long-form cut pilot (media-py) vs a 1-month Leverage Lab trial if needed; clipper v1 with hook transplant.
- **Phase 3 (month 2):** learning loops (clip ledger, own-post metrics), trial-reel variations, publishing via Zernio with Chris's approval on every post.

## Decisions for Chris
1. **Editing app:** none needed for the box path. Only matters if he wants Jason's editor or a timeline handoff (Premiere/Resolve/Final Cut/CapCut).
2. **Leverage Lab ($75/mo):** recommend holding until the media-py pilot; buy 1 month only if long-form cuts or clips fall short.
3. **Hosting:** box for scripts, reels, clips. Long-form raw files are too big for the 100 MiB copy limit → either a shared cloud folder or run media-py on his Mac. VPS ($10–20) only if the box runs out of room.
4. **File handoff:** where he drops raw files (cloud folder or a Mac folder).
5. **Publishing:** Zernio later (first 2 accounts free, $6 each for accounts 3–10), every post approved.
6. **Daily drop:** time of day, and his X accounts/topics to watch.
7. **Thumbnails:** a photo session for a hero-expression library; box compositor vs Canva/Photoshop templates.
8. **Cadence check:** 7 scripts/day vs strategy v2's proposed 1–2 IG reels/day; hashtag policy still open (voice guide).

## Rough monthly costs (docs only)
| Item | Cost | Source |
|---|---|---|
| Claude plan (already in use) | $20+ | AttentionOS costs.md |
| X connector, faster-whisper, ffmpeg, media-py, yt-dlp | $0 | connector / costs.md / ytdlp.md |
| Apify | $0–29 | AttentionOS costs.md |
| Zernio (later) | $0 for 2 accounts, $6 each for accounts 3–10 | costs.md (prices checked 2026-10-10) |
| VPS (only if needed) | $10–20 | costs.md, level-4.md |
| AI Leverage Lab (optional) | $75 | skool.com/leveragelab/about |
| Editing app | not priced here | Chris to choose |

> 2026-10-21 23:50 PT: the plan Page was rewritten as the "AIOB Content Hub" (same link). The primary interface is now the Content Studio app: https://content-studio.YOUR_SUBDOMAIN.workers.dev (see /workspace/pipeline/README.md).

> 2026-10-22 18:16 PT: Content Studio redesigned (AIOB-branded sidebar dashboard). Chris picks what to make, the aspect ratio (9:16 / 16:9 / 1:1) and an editing style (Short-form or Long-form group, plain names) before dropping a video; progress shows as live steps; finished jobs show their videos as playing previews (no filenames); YouTube packages are collapsed rows with real thumbnails. Every clip in a styled clip job gets the edit. Details and rollback: /workspace/pipeline/CHANGELOG.md and /workspace/pipeline/app/README.md.
