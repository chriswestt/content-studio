"""YouTube outlier research (read-only). Public YouTube search and channel listings via yt-dlp (no quota),
channel subscriber counts via the YouTube Data API on Composio when available.
Outlier score = video views / the median views of the channel's last 30 long-form uploads.
Long-form only (> 4 min). Saves thumbnails and a contact sheet so they can be studied.

usage: research.py --queries "q1" "q2" ... [--watchlist] [--out DIR] [--max 25]
  --watchlist   also scan the approved reference creators (their last 60 uploads)

Thumbnail rule (Chris, 2026-10-22): outlier_thumbnails.jpg only shows videos from the approved reference creators in
/workspace/knowledge/businesses/aiob/content/youtube/thumbnail-reference-creators.md (big creators in his strategy or a very
close niche). Topic-search results from other channels are listed separately, for titles and premises only.
"""
import argparse, io, json, re, statistics, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "/workspace/pipeline/lib")
import cx

CREATORS = Path("/workspace/knowledge/businesses/aiob/content/youtube/thumbnail-reference-creators.md")
WATCHLIST = re.findall(r"^- (https://www\.youtube\.com/\S+)", CREATORS.read_text(), re.M) if CREATORS.exists() else \
    ["https://www.youtube.com/@hudsoncosper", "https://www.youtube.com/@RaviAbuvala", "https://www.youtube.com/@DanielIlesbiz",
     "https://www.youtube.com/@sooweigoh", "https://www.youtube.com/@JeremyHaynesTraining"]

def secs(iso):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return d * 86400 + h * 3600 + mi * 60 + s

def data(r):
    return r.get("data", {}).get("response_data") or r.get("data") or {}

YTDLP = "/workspace/pipeline/.venv/bin/yt-dlp"

def flat(url, n):
    r = subprocess.run([YTDLP, "--flat-playlist", "-I", f"1:{n}", "-J", url], capture_output=True, text=True, timeout=300)
    try: return json.loads(r.stdout).get("entries") or []
    except Exception: return []

def search(q, n=25):
    return flat(f"ytsearch{n}:{q}", n)

def channel_videos(url_or_handle, n=30):
    u = url_or_handle if url_or_handle.startswith("http") else f"https://www.youtube.com/{url_or_handle}"
    return flat(u.rstrip("/") + "/videos", n)

def subs(cid):
    try:
        items = data(cx.run("YOUTUBE_GET_CHANNEL_STATISTICS", {"id": cid, "part": "statistics"})).get("items", [])
        return int(items[0]["statistics"].get("subscriberCount", 0)) if items else 0
    except Exception: return 0

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--queries", nargs="*", default=[]); ap.add_argument("--watchlist", action="store_true")
    ap.add_argument("--out", required=True); ap.add_argument("--max", type=int, default=25)
    a = ap.parse_args(argv)
    out = Path(a.out); (out / "thumbs").mkdir(parents=True, exist_ok=True)
    cands = []
    for q in a.queries:
        cands += search(q)
    if a.watchlist:
        for h in WATCHLIST:
            cands += [dict(e, channel_url=h, channel=e.get("channel") or h.rsplit("/", 1)[-1], approved=True) for e in channel_videos(h, 60)]
    approved_ids = {e.get("channel_id") for e in cands if e.get("approved") and e.get("channel_id")}
    seen, vids = set(), []
    for e in sorted(cands, key=lambda e: not e.get("approved")):
        if e.get("id") in seen or (e.get("duration") or 0) <= 240 or not e.get("view_count"): continue
        seen.add(e["id"]); vids.append(e)
    chans = {}
    for e in vids:
        chans.setdefault(e.get("channel_id") or e.get("channel_url"), e.get("channel_url") or f"https://www.youtube.com/channel/{e.get('channel_id')}")
    def baseline(url):
        v = [x["view_count"] for x in channel_videos(url, 30) if x.get("view_count") and (x.get("duration") or 0) > 240]
        return statistics.median(v) if len(v) >= 5 else None
    with ThreadPoolExecutor(4) as ex:
        base = dict(zip(chans, ex.map(baseline, chans.values())))
    with ThreadPoolExecutor(6) as ex:
        subc = dict(zip(chans, ex.map(lambda k: subs(k) if k and k.startswith("UC") else 0, chans)))
    rows = []
    for e in vids:
        k = e.get("channel_id") or e.get("channel_url"); b = base.get(k)
        rows.append({"id": e["id"], "url": f"https://www.youtube.com/watch?v={e['id']}", "title": e.get("title"),
                     "channel": e.get("channel") or e.get("uploader") or "", "subs": subc.get(k, 0), "views": int(e["view_count"]),
                     "baseline": int(b or 0), "baseline_kind": "median of last 30 long-form uploads" if b else "n/a",
                     "outlier_x": round(e["view_count"] / b, 2) if b else None, "minutes": round((e.get("duration") or 0) / 60, 1),
                     "published": e.get("upload_date") or "", "approved": bool(e.get("approved") or e.get("channel_id") in approved_ids), "thumb": f"https://i.ytimg.com/vi/{e['id']}/hqdefault.jpg"})
    rows = sorted([r for r in rows if r["outlier_x"]], key=lambda r: -r["outlier_x"])
    rows = [r for r in rows if r["approved"]][:20] + [r for r in rows if not r["approved"]][: a.max]  # approved first: they feed the thumbnail sheet
    from PIL import Image, ImageDraw
    def grab(r):
        try:
            b = urllib.request.urlopen(r["thumb"], timeout=30).read(); p = out / "thumbs" / f"{r['id']}.jpg"
            p.write_bytes(b); r["thumb_file"] = str(p)
        except Exception: r["thumb_file"] = None
    with ThreadPoolExecutor(8) as ex: list(ex.map(grab, rows))
    tiles = [r for r in rows if r.get("thumb_file") and r["approved"]][:20]  # thumbnail references: approved creators only
    if tiles:  # contact sheet: 4 across, rank + outlier x on each
        sheet = Image.new("RGB", (4 * 480, ((len(tiles) + 3) // 4) * 300), "white"); d = ImageDraw.Draw(sheet)
        for i, r in enumerate(tiles):
            im = Image.open(r["thumb_file"]).convert("RGB").resize((480, 270)); x, y = (i % 4) * 480, (i // 4) * 300
            sheet.paste(im, (x, y)); d.text((x + 6, y + 274), f"#{i + 1} {r['outlier_x']}x  {r['views']:,} views  {r['channel'][:28]}", fill="black")
        sheet.save(out / "outlier_thumbnails.jpg", quality=88)
    (out / "research.json").write_text(json.dumps(rows, indent=1))
    L = ["## Thumbnail references (approved creators only; tiles #1-20 in outlier_thumbnails.jpg)", "",
         "| # | Outlier | Views | Channel baseline | Title | Channel | Length |", "|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        if i == len([x for x in rows if x["approved"]]) + 1:
            L += ["", "## Topic demand (other channels: use for titles and premises only, never as thumbnail references)", "",
                  "| # | Outlier | Views | Channel baseline | Title | Channel | Length |", "|---|---|---|---|---|---|---|"]
        L.append(f"| {i} | {r['outlier_x']}x | {r['views']:,} | {r['baseline']:,} ({r['baseline_kind']}) | [{r['title']}]({r['url']}) | "
                 f"{r['channel']}" + (f" ({r['subs']:,})" if r['subs'] else "") + f" | {r['minutes']} min |")
    (out / "research.md").write_text("# Outlier research\n\nQueries: " + "; ".join(a.queries) + (" + watchlist" if a.watchlist else "") +
                                     "\n\nThumbnails: outlier_thumbnails.jpg (numbered like the table).\n\n" + "\n".join(L) + "\n")
    print(f"{len(rows)} outliers -> {out / 'research.md'}")

if __name__ == "__main__":
    main()
