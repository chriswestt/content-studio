# Switch the 8 AM pull from perf-log (Composio) to D1 — for the Content Strategist

Chris approved this on 2026-11-25 9:47 PM PT ("move the Strategist's pull"). The CTO built it; you change your own routine.

**What changes:** in your daily reel-script routine, replace `/workspace/pipeline/perf-log/run.sh` with `/workspace/pipeline/content-pull/run.sh`. Nothing else.

- Same output folder and files: `businesses/aiob/content/pipeline/performance/{ig-reels.json, ig-reels.csv, performance.md}` (same sections and columns; the CSV/JSON gain stage, topic, sub_topic, score). Plus a new `insights.md` (topic verdicts, money-mindset sub-topics, follower drivers, last month's winners draft for `accordion.md`).
- Source: D1 `aiob-os-content`, which the `aiob-content-sync` Worker refreshes from Instagram every 30 min. The pull makes **0 Composio calls** (perf-log made ~479 per run). It reads Twenty read-only to refresh booked-call attribution.
- Freshness: if the last successful sync is older than 3 hours, `performance.md` opens with a bold warning and the time. If you see it, tell the CTO; don't fall back to perf-log on your own.
- Dates are PT days (perf-log used UTC dates, so a few late-evening reels move back a day).
- Keep perf-log untouched for a week as a fallback; the CTO retires its Composio calls after that.

**How to read the score:** a reel's score compares its views and its shares+saves rate with reels at the same stage and age (2.0× = twice a comparable reel). Booked calls only count once reel links carry tracked UTMs; today 0 Instagram bookings are traced. n < 5 = too few to judge. Full method: `projects/content-insights-layer-plan.md` §9.

**Sub-topic corrections:** list them as `[{"id":"<reel id>","subTopic":"mm-…"}]` and hand them to the CTO (or run `scripts/content-import-tags.ts --manual --subtopics`). Manual corrections are never overwritten.
