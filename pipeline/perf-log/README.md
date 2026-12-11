# perf-log
`perf-log/run.sh`

Read-only pull of every @chriswesst reel and its real insights (views, reach, likes, comments, shares, saves, avg watch time) via Composio.
Writes `knowledge/businesses/aiob/content/pipeline/performance/`: `ig-reels.json`, `ig-reels.csv`, `performance.md` (top 10 by each metric,
outliers vs the local median, last 30 days, top non-keyword reels). The 8am reel-script routine should run this first and read `performance.md`.
Also refreshable from Content Studio (Top reels → Refresh from Instagram).
