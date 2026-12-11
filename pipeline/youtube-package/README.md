# youtube-package
`youtube-package/run.sh "your idea"` or `youtube-package/run.sh ideas`

1. Research (`research.py`): the model turns the idea into search queries; public YouTube search + the approved reference creators
(listed in `/workspace/knowledge/businesses/aiob/content/youtube/thumbnail-reference-creators.md`, last 60 uploads each); each video's views are divided by the median of its
channel's last 30 long-form uploads (the outlier score). The thumbnail contact sheet shows only approved creators (Chris rule 2026-10-22);
other channels go in a separate "Topic demand" table for titles and premises only.
2. The model (Opus 4.7 via `bin/llm`, falling back to Codex, then Grok) reads `SKILL.md` (the reusable brief) plus the 7-point checklist, strategy, voice guide, story bank and the research, and writes
`package.md`: one-sentence idea, what the outliers teach, 5 titles, the scripted 30-second intro (0-7 / 7-25 / 25-30 s), A to Z,
section bullets (problem → solution), hidden vegetable, 3 thumbnail concepts, the checklist table, description lines.
3. `thumbs.json` goes to the thumbnail renderer → `thumbnails/v1-3.png` from real frames of Chris.

Output: `out/youtube/<date>_<slug>/` (`package.md`, `research.md`, `outlier_thumbnails.jpg`, `thumbnails/`).
Metadata only from YouTube; no downloads. Subscriber counts show only when the YouTube API quota allows.
