# Read-only inspiration pull — working public route

Verified 2026-11-06 PT by Content Strategist (Grok Bot). This is a public YouTube-equivalent fallback, **not a working Instagram feed pull**. No login, cookies, API key, paid scraper, posting, comments, or DMs were used.

## Working commands

1. Inventory the official channels with the installed `yt-dlp`:

```bash
mkdir -p /workspace/creator-research-YYYY-MM-DD/media
yt-dlp --flat-playlist --dump-single-json --playlist-end 150 \
  https://www.youtube.com/@andrescontrerasofficial/shorts > andres-shorts.json
yt-dlp --flat-playlist --dump-single-json --playlist-end 150 \
  https://www.youtube.com/@thetimchao/shorts > tim-shorts.json
```

The successful run found 150 Andres Shorts in the capped comparison sample and only 9 Tim Shorts in the entire returned playlist. Do not silently fill the missing six with someone else's clips or pretend long videos are reels. On repeat runs inspect the actual playlist and dates again. Pull the 10–15 newest items per creator where available, plus top items within that same account's sample. Retain the whole comparison sample so the denominator is not the hand-picked winners. A view count in the flat playlist can be rounded; detailed item metadata was more precise.

2. Put selected public Shorts URLs into `urls.txt`, one per line, then:

```bash
yt-dlp --ignore-errors --write-info-json --write-thumbnail -f bestaudio \
  -a urls.txt -o '/workspace/creator-research-YYYY-MM-DD/media/%(id)s.%(ext)s'
```

This worked for all 32 selected items on Nov 6. Audio files were WebM. Stock yt-dlp warned about the missing JS runtime but still downloaded metadata and public audio; no special client impersonation, cookies, or custom extractor options were needed. English auto-caption download returned HTTP 429, so captions are **not** the reliable path; audio plus local ASR worked. Do not hammer the subtitle endpoint.

3. Transcribe locally, using the existing virtualenv and cached model:
- Python: `/workspace/pipeline/.venv/bin/python`
- Library: `pywhispercpp.model.Model`
- Model: `/home/box/.cache/attentionos/asr-whisper/ggml-base.en.bin`
- Working batch example: `/workspace/creator-research-2026-11-06/transcribe-fast.py`
- It converts audio with ffmpeg to mono 16 kHz WAV, initializes the model once with `n_threads=2`, `language="en"`, `token_timestamps=False`, and saves segment ASR to JSON/text. Prefer this over word-by-word ASR for research: the existing media engine's word timing worked but was unnecessarily slow on long clips.
- Run the example against the new run directory/selection JSON after updating its paths; do not overwrite the Nov 6 corpus. Check exit status and one transcript before trusting the batch.

4. Inspect actual visuals, not inferred format from a title:

```bash
yt-dlp -f 'worstvideo[ext=mp4]' \
  -o '/workspace/creator-research-YYYY-MM-DD/video/%(id)s.%(ext)s' \
  'https://www.youtube.com/shorts/ACTUAL_ID_FROM_INVENTORY'
```

Use ffprobe duration and ffmpeg frames at roughly 2/30/60/90 percent, plus the public thumbnail. This run inspected 10 four-frame contact sheets. Frames support scene/layout observations, not an exact edit-frequency claim or a claim that the whole video was watched in real time. The Nov 6 reference sheets live at `/workspace/creator-research-2026-11-06/sheets/`.

## Normalize and label evidence

Canonical example records: `../sources/inspiration-creators-2026-11-06.json` and `.md`. Store creator/channel, URL, provider upload date, capture date, title, description (even if empty), duration, views, likes, ASR text, and whether audio is creator teaching, acting, third-party soundtrack, or noise. Do not copy temporary signed media URLs into the knowledge base. Public upload dates are day-level provider dates, not invented PT timestamps. Label capture times PT when present.

Compute each creator against its own sample. Nov 6: Andres 150-Short flat sample median 1500 views; Tim 9 detailed records median 1381 views. Do not use the selected Andres winners' median as the baseline. Top older clips have more exposure time; ratios are descriptive candidates, not causal proof or a matched-age test. Tim's best Short at 2740 views is a modest approximately 2x sample outlier, not evidence of an Instagram viral hit.

Music can produce nonsense ASR. On Nov 6 four outputs were flagged as music/soundtrack-heavy rather than substantive spoken lessons (ubFSe1cDbJc, HqktiUy4j6Y, D2Ta66MdUso, CQmc-Hl4Etg). The two-calendar clips are useful **visual** references even without teaching speech. Do not invent a spoken hook for them. Uncertain tool names in Tim's ASR are not factual tool recommendations.

## Current unavailable routes

- Composio MCP discovery returned **no active connection** for Instagram, ScrapeCreators, or Apify. No app tool was executed. A stored project key was not read as a substitute for connector authorization. This does not establish that another project's old grant is healthy.
- Instagram WebFetch timed out; prior daily run had a logged-out login wall. No IG per-reel sample, IG captions, or IG outlier ranking was obtained here.
- Viralist's public Andres profile had no reels populated; no useful sample.
- Public `prepublish.ai/youtube-channel/thetimchao` exposed a 37-upload summary through WebFetch (9 Shorts, 28 long-form). It corroborates the channel, but use detailed yt-dlp captures for the fresh counts. Its Andres page reported a spent new-channel read budget; curl to Prepublish returned a Cloudflare challenge. Do not bypass it.
- `auditmysocials.com/instagram-audit/{handle}` exposed aggregate snapshots, not item-level reel data. Tim's view median there used only 2 items; it is not a sound outlier denominator. Do not mix it with YouTube views.

## Daily writing gate

Start with a real source packet. Distinguish observed speech/layout from an inferred mechanism. Borrow the causal mechanism or the viewer situation, never copy a creator's sentences, persona, income, or claims. Preserve Chris's voice, stable one/two-line title, script structure, real-life fact limits, and CTA rules. Every new reel gets an **internal-only** source mapping; nothing about the models appears in Chris's script file. If refresh fails, say the source is cached and give its date. Do not claim today's creators were studied from a generic topic list.
