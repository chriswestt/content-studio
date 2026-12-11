"""Pull Chris's real Instagram reel performance (read-only) and write the performance log
used by the daily reel-script routine and the hub.

Outputs (knowledge base, so the routine can read them):
  businesses/aiob/content/pipeline/performance/ig-reels.json   every reel + insights
  businesses/aiob/content/pipeline/performance/ig-reels.csv
  businesses/aiob/content/pipeline/performance/performance.md  top reels, outliers, recent trend
"""
import re, csv, json, statistics, sys, datetime as dt
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import cx

KB = Path("/workspace/knowledge/businesses/aiob/content/pipeline/performance")
KB.mkdir(parents=True, exist_ok=True)
METRICS = ["views", "reach", "saved", "shares", "total_interactions", "ig_reels_avg_watch_time"]

def all_media():
    out, after = [], None
    while True:
        a = {"ig_user_id": "me", "limit": 100}
        if after: a["after"] = after
        d = cx.run("INSTAGRAM_GET_USER_MEDIA", a)["data"]
        out += d.get("data", [])
        after = (d.get("paging") or {}).get("cursors", {}).get("after")
        if not after or not (d.get("paging") or {}).get("next"): break
    return out

def _parse(r, res):
    for it in (r.get("data") or {}).get("data", []):
        vals = it.get("values") or []
        res[it["name"]] = vals[0].get("value") if vals else (it.get("total_value") or {}).get("value")

def insights(mid):
    res = {}
    try:  # one call for all metrics; fall back to one call per metric if any metric is rejected
        _parse(cx.run("INSTAGRAM_GET_POST_INSIGHTS", {"ig_post_id": mid, "metric": METRICS}), res)
        if res: return res
    except Exception:
        pass
    for m in METRICS:
        try: _parse(cx.run("INSTAGRAM_GET_POST_INSIGHTS", {"ig_post_id": mid, "metric": [m]}), res)
        except Exception: pass
    return res

def main(limit_insights=None):
    media = [m for m in all_media() if m.get("media_type") == "VIDEO" or m.get("media_product_type") == "REELS"]
    old = {}
    p = KB / "ig-reels.json"
    if p.exists():
        old = {r["id"]: r for r in json.loads(p.read_text()).get("reels", [])}
    todo = media if limit_insights is None else media[:limit_insights]
    with ThreadPoolExecutor(6) as ex:
        ins = dict(zip([m["id"] for m in todo], ex.map(lambda m: insights(m["id"]), todo)))
    rows = []
    for m in media:
        i = ins.get(m["id"]) or (old.get(m["id"], {}).get("insights") or {})
        sc = m.get("permalink", "").rstrip("/").split("/")[-1]
        rows.append({"id": m["id"], "shortcode": sc, "permalink": m.get("permalink"), "date": (m.get("timestamp") or "")[:10],
                     "caption": (m.get("caption") or "").replace("\n", " ")[:160], "likes": m.get("like_count", 0),
                     "comments": m.get("comments_count", 0), "insights": i, "thumbnail_url": m.get("thumbnail_url")})
    rows.sort(key=lambda r: r["date"], reverse=True)
    # outlier score: views (or likes if no views) vs the median of the 30 reels around it in time
    key = lambda r: r["insights"].get("views") or r["likes"] or 0
    for idx, r in enumerate(rows):
        window = [key(x) for x in rows[max(0, idx - 15): idx + 15] if key(x)]
        med = statistics.median(window) if window else 0
        r["outlier_x"] = round(key(r) / med, 2) if med else None
    stamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M PT")
    p.write_text(json.dumps({"pulled": stamp, "count": len(rows), "reels": rows}, indent=1))
    with open(KB / "ig-reels.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["date", "shortcode", "likes", "comments"] + METRICS + ["outlier_x", "caption", "permalink"])
        for r in rows:
            w.writerow([r["date"], r["shortcode"], r["likes"], r["comments"]] + [r["insights"].get(m) for m in METRICS] + [r["outlier_x"], r["caption"], r["permalink"]])
    write_md(rows, stamp)
    print(f"{len(rows)} reels, insights for {sum(1 for r in rows if r['insights'])}; wrote {KB}")

KEYWORD = re.compile(r"\b(comment|dm me|type)\b[^.\n]{0,40}\b[A-Z]{3,}\b|comment\s+[\"“']?[A-Za-z]+[\"”']?\s+(below|and|for)", re.I)
def is_kw(r):  # keyword CTA in the caption, or said on screen (comments >= 60% of likes is the tell)
    return bool(KEYWORD.search(r.get("caption") or "")) or (r.get("comments", 0) > 50 and r.get("comments", 0) >= 0.6 * max(r.get("likes", 0), 1))

def fmt(r):
    i = r["insights"]
    bits = [f"{r['likes']} likes", f"{r['comments']} comments"]
    for k, lab in (("views", "views"), ("shares", "shares"), ("saved", "saves")):
        if i.get(k) is not None: bits.append(f"{i[k]} {lab}")
    if i.get("ig_reels_avg_watch_time"): bits.append(f"{round(i['ig_reels_avg_watch_time']/1000,1)}s avg watch")
    if r.get("outlier_x"): bits.append(f"{r['outlier_x']}x local median")
    return f"- {r['date']} [{r['shortcode']}]({r['permalink']}): \"{r['caption'][:90]}\" ({', '.join(bits)})"

def write_md(rows, stamp):
    has_views = [r for r in rows if r["insights"].get("views")]
    L = [f"# Instagram reel performance (pulled {stamp})", "",
         f"{len(rows)} reels on @chriswesst. Insights (views, reach, shares, saves, avg watch time) for {len(has_views)}. "
         "Source: Instagram Graph API via Composio, read-only. Regenerate: `/workspace/pipeline/perf-log/run.sh`.", "",
         "**Read this first:** most of the all-time top reels are from the March 2026 \"Comment GROW\" ManyChat-keyword run. Keyword CTAs inflate "
         "comments (and push reach), and Chris called that viral run \"completely useless\" for the business. Treat them as reach data, not as "
         "proof of what works. The \"Top non-keyword reels\" section below is the better guide to topics and hooks.", ""]
    def sect(title, key, n=10, pool=rows):
        L.append(f"## {title}")
        L.extend(fmt(r) for r in sorted(pool, key=key, reverse=True)[:n]); L.append("")
    if has_views: sect("Top 10 by views", lambda r: r["insights"]["views"], pool=has_views)
    sect("Top 10 by likes", lambda r: r["likes"])
    sect("Top 10 by comments", lambda r: r["comments"])
    if has_views:
        sect("Top 10 by shares", lambda r: r["insights"].get("shares") or 0, pool=has_views)
        sect("Top 10 by saves", lambda r: r["insights"].get("saved") or 0, pool=has_views)
    nk = [r for r in has_views if not is_kw(r)]
    if nk: sect("Top non-keyword reels by views (no 'comment WORD' CTA in caption or on screen)", lambda r: r["insights"]["views"], pool=nk)
    if nk: sect("Top non-keyword reels by shares", lambda r: r["insights"].get("shares") or 0, pool=nk)
    sect("Biggest outliers vs nearby reels", lambda r: r["outlier_x"] or 0)
    recent = [r for r in rows if r["date"] >= (dt.date.today() - dt.timedelta(days=30)).isoformat()]
    L.append("## Last 30 days")
    if recent:
        L.append(f"{len(recent)} reels. Median likes {statistics.median([r['likes'] for r in recent])}, median comments {statistics.median([r['comments'] for r in recent])}"
                 + (f", median views {statistics.median([r['insights']['views'] for r in recent if r['insights'].get('views')])}" if any(r['insights'].get('views') for r in recent) else "") + ".")
        L.extend(fmt(r) for r in recent[:15])
    else:
        L.append("No reels in the last 30 days.")
    (KB / "performance.md").write_text("\n".join(L) + "\n")

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
