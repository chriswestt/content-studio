# Playbook: competitor-outlier ideation (AIOB)

**Owner:** Content Strategist · **Status:** internal working method, built 2026-10-25 (CEO, via executor) at Chris's request (t35u: "the infinite content strategy"). Ideas it produces are proposals; nothing is filmed or posted without Chris.
**Source and IP:** adapted from "1-Prompt: Infinite Content Ideation" in Dustin Varano's "the-keys" library ([verbatim copy](../../../businesses/aiob/sources/the-keys-notion-2026-10-25.md), Copyright Varano LLC 2026; our analysis in [takeaways §E5](../../../businesses/aiob/sources/the-keys-takeaways-2026-10-25.md)). Our own words and our own prompt; internal only. Never reuse the source's prompt text or name its software in public.
**Canon (wins on conflict):** [strategy v2](../../../businesses/aiob/content/strategy/aiob-content-strategy-v2-2026-10-21.md) (§12 creator lists are Chris's, verbatim, and are the competitor set), [decisions](../../../businesses/aiob/content/strategy/decisions-2026-10-21.md), [accordion method](../../../businesses/aiob/content/pipeline/accordion.md), [reel style](../../../businesses/aiob/content/pipeline/reel-style.md), [learnings](../../../businesses/aiob/content/pipeline/learnings.md), [voice guide](../../../businesses/aiob/brand/chris-west-voice-guide.md), [story bank](../../../businesses/aiob/story/story-bank.md), [offer and approved claims](../../../businesses/aiob/offer-and-messaging.md), [ICP](../../../businesses/aiob/icp-and-targeting.md), content-principles skill.

**What's new vs what we already do:** we already study Chris's creator list and score YouTube outliers against each channel's median (`/workspace/pipeline/youtube-package/`). This playbook adds three rules: (1) score **every** platform's outliers against **that creator's own** average, never raw views; (2) **always** feed our offer, ICP, proof, and voice files alongside the outliers; (3) pick winning formats by **booked calls and cash**, not views.

---

## 1. The method

### Step 1: Competitor set
- Start from Chris's lists in strategy v2 §12 (Instagram: Hudson Cosper, lukealexxander, colethomasgordon, sooweigoh, niksetting, lukaspakter, iamcameronengland; YouTube: Hudson Cosper, Ravi Abuvala, Daniel Iles, SooWei Goh, Jeremy Haynes) and his notes on each (what he likes, what he doesn't). Respect the notes: e.g. skip lukaspakter's software breakdowns, take his sales-call and internal-ops formats.
- Optionally add 2–3 accounts per run that show up when you search the way our viewer searches ("how to start an AI business", "AI agency first client", "quit 9 to 5 AI"). Adjacent niches are fine if a format is clearly working. **Additions are proposals**; Chris's list itself is never edited.
- A handful of strong accounts is enough. Don't chase every competitor.

### Step 2: Pull only each creator's outliers
- **Outlier score = a post's views ÷ that creator's median views** over their recent posts (last ~120 days or last 30–50 posts; exclude pinned posts and anything under 48 hours old). Same formula as the pipeline plan. For IG, also look at comments/shares/saves relative to the creator's own median.
- Take each creator's **top 5–10 by outlier score**, not their highest raw views and not their whole feed. Average posts bury the pattern.
- Get transcripts for those pieces only. Routes on our box: Composio YouTube captions, Apify actors for IG/TikTok, faster-whisper on files we already have. The box can't download from YouTube directly (bot check, no cookies by policy); yt-dlp is metadata only. Read-only throughout.
- Save the pull: `businesses/aiob/content/research/outliers-<YYYY-MM-DD>.md` (creator, link, views, median, score, transcript or summary). Create the folder on first run.

### Step 3: Load our context, then run the prompt
The ideas are only as good as the model's grasp of what we sell and to whom. Every run gets the **context pack** below plus the outlier file, then the prompt in §2.

**Context pack (always):**
1. `businesses/aiob/offer-and-messaging.md` (incl. Approved claims and the 2026-10-25 no-income-promise rule)
2. `businesses/aiob/icp-and-targeting.md`
3. `businesses/aiob/content/strategy/aiob-content-strategy-v2-2026-10-21.md` + `decisions-2026-10-21.md`
4. `businesses/aiob/brand/chris-west-voice-guide.md` + `content/pipeline/reel-style.md` (short-form) or `content/youtube/long-form-script-format.md` + the 7-point checklist (YouTube)
5. `businesses/aiob/story/story-bank.md`
6. Proof: approved case studies (installs from Chris's agency work, e.g. the $8M company video) and Chris's own numbers from decisions #9
7. Our own performance: `content/pipeline/learnings.md` and `content/pipeline/performance/performance.md`, plus the attribution notes from §3 below

### Step 4: Test several formats for 1–2 weeks
- Don't lock onto the first format. Pick 3–5 distinct formats from the ideas and run each for 1–2 weeks inside the normal cadence. This fits the accordion: broad months test, double-down months commit.
- The long-term format is the one that is **both** easy for Chris to produce consistently **and** brings booked calls. A format with big views and no calls loses to a slightly harder one that books calls.
- Feed the pieces that drove calls back into the next run (our own winners become outliers too).

### Step 5: Judge by booked calls and cash, not views
Views are reach, not results. The question per piece is: did it produce applications, booked calls, and closed deals?
- **YouTube:** every video's description link is its own LinkTwin link → `chriswestofficial.com` with `utm_source=youtube&utm_medium=organic&utm_campaign=<video>` (strategy v2 §4). Since 2026-10-25 the Typeform captures UTMs as hidden fields and the funnel automation writes `utmSource/Medium/Campaign/Content/Term` onto each lead in Twenty. So: count applications, booked calls, and Closed deals per `utm_campaign` in Twenty.
- **Instagram/TikTok:** bio link with `utm_source=instagram|tiktok&utm_medium=organic`; story link stickers get `utm_campaign=story_<slug>`. Per-reel attribution is weak, so judge short-form mostly by profile→YouTube clicks plus the downstream YouTube numbers.
- **Known gaps (2026-10-25):** click IDs aren't saved to the CRM yet and tracking isn't passed into Calendly (CTO/Chris). Until fixed, call/close attribution may undercount.
- Check on the Friday review (strategy v2 §8) and let the data, not the feel, decide.

## 2. Our prompt (ready to run)
Run through the pipeline's model chain: `/workspace/pipeline/bin/llm --tools read "<prompt>"` (Opus 4.7 → Codex → Grok), with the context pack and outlier file paths in the prompt so the model reads them.

```
You are the Content Strategist for Chris West (AIOB, chriswestofficial.com).

READ FIRST (all of them, fully):
- Offer + approved claims: /workspace/knowledge/businesses/aiob/offer-and-messaging.md
- ICP: /workspace/knowledge/businesses/aiob/icp-and-targeting.md
- Strategy + decisions: /workspace/knowledge/businesses/aiob/content/strategy/aiob-content-strategy-v2-2026-10-21.md and decisions-2026-10-21.md
- Voice: /workspace/knowledge/businesses/aiob/brand/chris-west-voice-guide.md and /workspace/knowledge/businesses/aiob/content/pipeline/reel-style.md
- Real stories and numbers: /workspace/knowledge/businesses/aiob/story/story-bank.md
- What has worked for us: /workspace/knowledge/businesses/aiob/content/pipeline/learnings.md
- Competitor outliers for this run: <OUTLIER_FILE>
- [YouTube runs] /workspace/knowledge/businesses/aiob/content/youtube/long-form-script-format.md and youtube-7-point-checklist.md

TASK: Platform = <instagram|tiktok|youtube>. Pillar(s) = <e.g. Teaching / AI Audits / Philosophy, or short-form series>. Accordion phase = <broad|double-down>.
1. Study the outliers: for each, say in one line WHY it beat that creator's own average (the hook mechanism, angle, format, structure, the belief it attacks). Then list the 5-8 patterns that repeat across creators.
2. Generate <N> ideas for Chris that use those proven patterns but are genuinely his: built from his stories, his numbers, his opinions and his proof in the files above. Never copy a competitor's wording, title or story.
3. For each idea give:
   - Hook (the first line or title, in Chris's voice; a concrete object, number or accusation in line 1)
   - Format (how it's shot: raw talking head, screen/system walk-through, board, story sequence, etc.)
   - Core point (the one idea it must land, in one sentence)
   - Modeled on (outlier # and the mechanism borrowed)
   - Proof/story used (story bank beat ID or approved claim; write "[Chris: example needed]" if none exists)
   - Funnel job (top-of-funnel reach, or drives YouTube → VSL)
4. Rank the ideas by likely booked calls, not likely views, and say why for the top 3.

RULES:
- No invented facts, numbers, clients or results. Use only what the files contain; Chris's own claims are used as he states them.
- Sell the result, never the vehicle: no AIOB price, guarantee, Listkit/Gadzhi, or offer terms in content. No agency CTAs.
- No income promises. No Lamborghini flexes. No hype words. Never "bro".
- Contrarian, unhedged first line (strategy v2 §2). Avoid the AI tells in reel-style.md §2.
- Skip anything on the story bank's DON'T USE list.
OUTPUT: markdown, ideas numbered, ready to paste into the working file.
```

## 3. How it plugs into the existing routines
| Routine | Change |
|---|---|
| **Daily reel scripts** (8 AM, fed by `perf-log`) | Once a week, refresh an IG/TikTok outlier file with Step 2 and let the business/AI and X-spin-off slots draw from it. The daily routine itself doesn't change; it gets a fresher input. |
| **YouTube package** (`youtube-package/run.sh ideas`) | Already scores outliers against each channel's median. Add the §1 Step 3 context pack (offer, ICP, proof) when generating ideas, and add "funnel job" + "ranked by booked calls" to the idea output. |
| **Friday KPI review** (strategy v2 §8) | Add the Step 5 numbers per piece: applications, booked calls, closes by `utm_campaign` from Twenty. Next week's topics come from what drove calls. |
| **Accordion** | Broad month: run this wide, test 3–5 formats. Double-down month: feed our own call-driving winners in as the outliers. Record winners in `accordion.md`. |

**Run log:** note each run (date, platform, outlier file, ideas file, which formats went into testing) in the working file or the outliers file header, and log durable lessons in `learnings.md`.
