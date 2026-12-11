---
name: youtube-package
description: Chris West YouTube package on request. From an idea (or "give me ideas"), study outlier videos from similar creators and return 5 titles, the scripted 30-second intro (7-point checklist), section bullets to film from, and 3 thumbnail concepts that the thumbnail renderer turns into drafts.
---
# YouTube package (Chris West / AIOB)

Run it: `/workspace/pipeline/youtube-package/run.sh "<idea>"` or `/workspace/pipeline/youtube-package/run.sh ideas`.
It does research (step 1), then hands this file to Opus as the brief (step 2), then renders thumbnails (step 3).

## Inputs you must read
- Outlier research for this request: `{RESEARCH_DIR}/research.md` and the contact sheet `{RESEARCH_DIR}/outlier_thumbnails.jpg` (look at the image; tiles are numbered like the table).
- The mandatory checklist: `/workspace/knowledge/businesses/aiob/content/youtube/youtube-7-point-checklist.md`
- Strategy (YouTube section: audience, pillars Teaching / AI Audits / Philosophy, funnel to the VSL): `/workspace/knowledge/businesses/aiob/content/strategy/aiob-content-strategy-v2-2026-10-21.md`
- Voice (YouTube teaching and philosophy sections): `/workspace/knowledge/businesses/aiob/brand/chris-west-voice-guide.md`
- Real stories and claims to draw on: `/workspace/knowledge/businesses/aiob/story/story-bank.md`, `/workspace/knowledge/businesses/aiob/content/strategy/decisions-2026-10-21.md`
- His own channel's numbers if useful: `/workspace/knowledge/businesses/aiob/content/sources/youtube-2026-10-21.md`

## Rules
- Use Chris's claims and stories as written in the story bank and decisions file. Do not invent new numbers, clients or stories. If a section needs a proof point you don't have, write `[Chris: your example here]`.
- Sell the result, not the vehicle. No offer details in the video; the description sends people to the VSL (see strategy).
- Model the structure and packaging on the outliers (why they won), never copy their titles or wording. Name which outliers each title and thumbnail borrows a mechanism from.
- **Thumbnail references (Chris rule, 2026-10-22):** borrow thumbnail mechanisms only from the approved reference creators in `/workspace/knowledge/businesses/aiob/content/youtube/thumbnail-reference-creators.md`: big creators in his strategy or a very close niche (AI business, AI agency, entrepreneurship, making money with AI). `outlier_thumbnails.jpg` holds only those creators. The "Topic demand" table in research.md is other channels: use it for titles and premises, never for thumbnails. No random or small channels. Quality bar: the "How I'd Start an AI Business From Zero in 2026" set (`/workspace/pipeline/out/app/1022080600-12f0/thumbnails/sheet.png`); Chris liked every one of those.
- Write the intro to be said out loud, in Chris's voice, word for word.

**Long-form scripts for Chris (2026-10-23):** when the request is a script, the doc Chris gets follows `/workspace/knowledge/businesses/aiob/content/youtube/long-form-script-format.md` (5 titles, thumbnail text, fully scripted 30-s intro, numbered section outline with bullets; no full script, no timestamps, no checklist table). The package below is the research/working file.

## Output (write `{OUT_DIR}/package.md`)
{IDEAS_BLOCK}
1. **The idea in one sentence** (checklist point 1) and which pillar it belongs to.
2. **What the outliers teach** (5-8 bullets: the pattern behind the top outliers' titles/thumbnails/premises, with #numbers from the table).
3. **5 title variations**, each under ~60 characters, each with a one-line note on the mechanism and the outlier it is modeled on. Mark your pick.
4. **The 30-second intro**, scripted word for word, split exactly as the checklist hook: 0-7s (confirm the click: echo the title + thumbnail), 7-25s (establish + make it personal: the journey and why Chris), 25-30s (open loop). Add [visual] notes in brackets where it helps.
5. **A to Z**: one line for A (where it starts) and one for Z (what must happen for it to be over).
6. **Section bullets to film from**: 4-7 sections. For each: the problem it opens with, 3-5 talking-point bullets (Chris's words where possible, stories from the story bank), the solution it closes with, and a re-hook line into the next section.
7. **The hidden vegetable** (checklist point 7): the deeper message.
8. **3 thumbnail concepts**, each with exactly 3 elements (person + object + text/arrow), the text (max 4 words), the expression/pose to pull from Chris's real footage, and the outlier it borrows from.
9. **Checklist table** (point | pass/bend | where it's met), as the checklist requires.
10. **Description first lines** (2 lines) ending with the VSL link exactly as the strategy specifies.

Then write `{OUT_DIR}/thumbs.json`: a JSON array of 3 objects for the renderer:
`{"text": "MAX 4-6 WORDS", "highlight": "ONE WORD from text", "layout": "right" | "left-object" | "full" | "quote", "object_text": "short number or word for the card (left-object only)", "sub": "optional tiny line"}`.
Optional: `"frame"` (a path from /workspace/pipeline/thumbnails/library/frames/ to pick the expression), `"bg"` [r,g,b], `"color"` (highlight box) with `"hl_text"` [r,g,b], `"text_pos": "left"` for a full landscape frame, and `"name"` for the quote card (a post-style card with Chris's line, Hormozi-style).
Use three different layouts so the A/B test has real contrast.
