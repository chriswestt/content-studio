"""Box side of Content Studio. Polls the Cloudflare Worker over HTTPS (the box can't take inbound connections),
pulls uploaded videos from private R2, runs the jobs with the same tools as the CLI, and pushes progress + results back.
Start with app/run.sh. Needs ~/.secrets/content_app_box_token (shared with the Worker).
"""
import json, os, shutil, subprocess, threading, time, traceback
from urllib.parse import quote
from pathlib import Path
import requests
import server as S  # job queue, job files, progress parsing (shared with the local app)
S.start()  # workers + restart re-queue are explicit since 2026-10-22 (importing server no longer runs jobs)

BASE = os.environ.get("STUDIO_URL", "https://content-studio.YOUR_SUBDOMAIN.workers.dev")  # set STUDIO_URL to your Worker URL
H = {"Authorization": "Bearer " + (Path.home() / ".secrets/content_app_box_token").read_text().strip()}
MAP = S.APP / "r2_uploads.json"  # R2 key -> local path
CH = 64 * 1024 * 1024
http = requests.Session(); http.headers.update(H)  # control calls (main loop)
def bulk():  # transfers run in their own threads, each with its own session
    b = requests.Session(); b.headers.update(H); return b
T = (5, 10)  # control calls: short timeout + one quick retry, so one slow request can't stall the loop (was (10, 30))

def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def retry(f, tries=2):
    for t in range(tries):
        try: return f()
        except requests.RequestException:
            if t == tries - 1: raise
            time.sleep(1)
def rlist(prefix): return retry(lambda: http.get(f"{BASE}/box/list", params={"prefix": prefix}, timeout=T).json())
def rget_json(key): return retry(lambda: http.get(f"{BASE}/box/obj/{key}", timeout=T).json())
def rdel(key): retry(lambda: http.delete(f"{BASE}/box/obj/{key}", timeout=T))
def rput(key, data, ctype="application/octet-stream", s=None): (s or http).put(f"{BASE}/box/obj/{key}", data=data, headers={"content-type": ctype}, timeout=(10, 120)).raise_for_status()

def push_file(key, path):
    size = path.stat().st_size; http = bulk()
    if size < 90e6: return rput(key, path.read_bytes(), s=http)
    u = http.post(f"{BASE}/box/mp", params={"action": "init"}, json={"key": key}, timeout=30).json()
    parts = []
    with open(path, "rb") as f:
        n = 1
        while chunk := f.read(CH):
            for t in range(5):
                try:
                    r = http.put(f"{BASE}/box/mp", params={"action": "part", "key": key, "uploadId": u["uploadId"], "part": n}, data=chunk, timeout=300)
                    r.raise_for_status(); parts.append(r.json()); break
                except Exception:
                    if t == 4: raise
                    time.sleep(3 * (t + 1))
            n += 1
    http.post(f"{BASE}/box/mp", params={"action": "complete", "key": key, "uploadId": u["uploadId"]}, json={"parts": parts}, timeout=60).raise_for_status()

def pull_file(key, dest):
    http = bulk()
    total = next((o["size"] for o in rlist(key) if o["key"] == key), None)
    for t in range(8):
        have = dest.stat().st_size if dest.exists() else 0
        if total is not None and have >= total: return
        try:
            with http.get(f"{BASE}/box/obj/{key}", headers={"Range": f"bytes={have}-"} if have else {}, stream=True, timeout=120) as r:
                r.raise_for_status()
                with open(dest, "ab" if have else "wb") as f:
                    for b in r.iter_content(8 << 20): f.write(b)
        except Exception as e:
            log("pull retry", key, e); time.sleep(5 * (t + 1))
    if total is not None and dest.stat().st_size < total: raise RuntimeError("download incomplete")

def umap():
    return json.loads(MAP.read_text()) if MAP.exists() else {}

def take_request(req):
    jid, kind = req["id"], req["kind"]
    if req.get("cancelled"):  # cancelled in the page before the box picked it up (2026-10-22)
        if S.jpath(jid).exists(): S.cancel(jid); return
        label = (req.get("file") or "").split("/")[-1] or S.KINDS.get(kind, kind)
        S.jsave({"id": jid, "kind": kind, "title": S.KINDS.get(kind, kind), "label": label, "file": None, "options": req.get("options") or {},
                 "out": str(S.OUT / "app" / jid), "log": str(S.JOBS / f"{jid}.log"), "status": "cancelled", "created": req.get("created", time.time()),
                 "ended": time.time(), "via": "web", "pushed": []})
        Path(S.JOBS / f"{jid}.log").write_text("Cancelled before it started\n"); return
    if S.jpath(jid).exists(): return  # already taken (a cancelled-flag rewrite can re-create a request)
    label = (req.get("file") or "").split("/")[-1] or (req.get("options") or {}).get("idea", "") or S.KINDS.get(kind, kind)
    j = {"id": jid, "kind": kind, "title": S.KINDS.get(kind, kind), "label": label, "file": None, "options": req.get("options") or {},
         "out": str(S.OUT / "app" / jid), "log": str(S.JOBS / f"{jid}.log"), "status": "fetching", "created": req.get("created", time.time()), "via": "web"}
    if kind == "perf": j["out"] = str(S.KB / "performance")
    S.jsave(j)
    def go():
        try:
            if req.get("file"):
                key = req["file"]; m = umap(); dest = Path(m.get(key) or (S.UP / ("r2_" + key.split("/")[1] + "_" + key.split("/")[-1])))
                Path(j["log"]).write_text(f"Downloading {key.split('/')[-1]} to the box\n")
                pull_file(key, dest); m[key] = str(dest); _t = MAP.with_name(f".{MAP.name}.{os.getpid()}.tmp"); _t.write_text(json.dumps(m, indent=1)); os.replace(_t, MAP)
                j["file"] = str(dest)
            if S.jload(jid)["status"] == "cancelled": return  # cancelled while downloading
            j["status"] = "queued"; S.jsave(j)
            S.QS["media" if kind in ("reel", "longform", "clips", "styleclips") else "ai"].put(jid)
        except Exception as e:
            j.update(status="failed", error=str(e)); S.jsave(j); Path(j["log"]).write_text(f"Could not fetch the video: {e}\n")
    threading.Thread(target=go, daemon=True).start()

def is_test(j): return bool((j.get("options") or {}).get("test")) or j.get("via") == "test"  # our test jobs: never shown, never pushed

PV = S.OUT / "previews"  # local poster + preview copies (outside job folders so they never count as job outputs)
def make_preview(src, jid, name):
    """Poster JPG (frame at ~1 s) and a ~540p low-bitrate preview MP4 (faststart) for the Finished grid. Full-quality file untouched."""
    d = PV / jid; jpg, mp4 = d / (name + ".jpg"), d / (name + ".mp4"); jpg.parent.mkdir(parents=True, exist_ok=True)
    sc = "scale='if(gt(iw,ih),-2,540)':'if(gt(iw,ih),540,-2)'"
    if not jpg.exists():
        subprocess.run(["nice", "-n", "10", "ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", str(src), "-frames:v", "1", "-vf", sc, "-q:v", "4", str(jpg)], check=False)
        if not jpg.exists(): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-frames:v", "1", "-vf", sc, "-q:v", "4", str(jpg)], check=True)
    if not mp4.exists():
        tmp = mp4.with_name(mp4.name + ".tmp.mp4")
        subprocess.run(["nice", "-n", "10", "ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", sc + ",fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "30", "-maxrate", "1200k", "-bufsize", "2400k", "-threads", "3", "-c:a", "aac", "-b:a", "96k", "-ac", "2", "-movflags", "+faststart", str(tmp)], check=True)
        os.replace(tmp, mp4)
    return jpg, mp4

def push_previews(j, have=None):
    """Make + upload poster/preview for every pushed .mp4 of a job; records the names in j["pv"]."""
    o = Path(j["out"]); done = []
    have = have if have is not None else {x["key"]: x["size"] for x in rlist(f"outputs/{j['id']}/_pv/")}
    for name, _mb in (j.get("pushed") or []):
        if not name.lower().endswith(".mp4"): continue
        src = (o / name) if j["kind"] != "perf" else None
        if not src or not src.exists(): continue
        try:
            jpg, mp4 = make_preview(src, j["id"], name)
            for f, ext in ((jpg, ".jpg"), (mp4, ".mp4")):
                key = f"outputs/{j['id']}/_pv/{name}{ext}"
                if have.get(key) != f.stat().st_size: push_file(key, f)
            done.append(name)
        except Exception as e: log("preview failed", j["id"], name, repr(e)[:160])
    k = S.jload(j["id"]); k["pv"] = done; S.jsave(k); return done

def backfill_previews():
    """Once at startup: posters + previews for finished jobs that were pushed before previews existed."""
    time.sleep(20)
    for j in sorted(S.jread_all(), key=lambda j: -j.get("created", 0)):
        if j.get("status") != "done" or not j.get("pushed") or "pv" in j or is_test(j) or j.get("via") != "web": continue
        try: n = push_previews(j); log("previews", j["id"], len(n))
        except Exception as e: log("preview backfill failed", j["id"], repr(e)[:160])

def u(jid, name): return f"/r2/outputs/{jid}/" + quote(name, safe="/")  # %-encode (2026-10-22: "99% are NPCs" broke the URL)
def outputs_for(j):
    pushed = j.get("pushed") or []  # list stays empty while uploading
    pv = set(j.get("pv") or [])
    return [{"name": n, "url": u(j["id"], n), "mb": mb, **({"poster": u(j["id"], f"_pv/{n}.jpg"), "preview": u(j["id"], f"_pv/{n}.mp4")} if n in pv else {})}
            for n, mb in pushed]

def push_results(j):
    """Upload a finished job's files to R2. Skips files already there; retries each file; on failure the next tick tries again."""
    o = Path(j["out"]); pushed = []
    try:
        have = {x["key"]: x["size"] for x in rlist(f"outputs/{j['id']}/")}
        for f in S.outputs(j):
            p = Path(f["url"][len("/files"):]); name = p.name if j["kind"] == "perf" else str(p.relative_to(o)); key = f"outputs/{j['id']}/{name}"
            if have.get(key) != p.stat().st_size:
                for t in range(4):
                    try: push_file(key, p); break
                    except Exception as e:
                        if t == 3: raise
                        log("push retry", key, repr(e)[:120]); time.sleep(5 * (t + 1))
            pushed.append([name, f["mb"]])
        j = S.jload(j["id"]); j["pushed"] = pushed; j.pop("pushing", None); S.jsave(j); log("pushed", j["id"])
        try: log("previews", j["id"], len(push_previews(j)))
        except Exception as e: log("previews failed", j["id"], repr(e)[:160])
    except Exception as e:
        log("push failed, will retry", j["id"], repr(e)[:200])
        j = S.jload(j["id"]); j.pop("pushed", None); j.pop("pushing", None); j["push_after"] = time.time() + 60; S.jsave(j)

SYNC = {}
def sync_side_files(state):
    reels = S.KB / "performance/ig-reels.json"
    if reels.exists() and SYNC.get("reels") != reels.stat().st_mtime:
        d = json.loads(reels.read_text()); rows = []
        for r in d["reels"]:
            ins = r.get("insights") or {}
            rows.append({"shortcode": r["shortcode"], "url": r["permalink"], "date": r["date"], "caption": (r.get("caption") or "")[:220],
                         "keyword_cta": bool(S.KEYWORD.search(r.get("caption") or "")) or (r.get("comments", 0) > 50 and r.get("comments", 0) >= 0.6 * max(r.get("likes", 0), 1)), "views": ins.get("views", 0), "likes": r.get("likes", 0),
                         "comments": r.get("comments", 0), "shares": ins.get("shares", 0), "saves": ins.get("saved", 0),
                         "watch_s": round((ins.get("ig_reels_avg_watch_time") or 0) / 1000, 1), "thumb": r.get("thumbnail_url")})
        rput("state/reels.json", json.dumps({"pulled": d.get("pulled"), "count": len(rows), "reels": rows}), "application/json")
        SYNC["reels"] = reels.stat().st_mtime
    sd = S.KB / "reels"; scripts = []
    for p in sorted(sd.rglob("*.md"), key=lambda p: -p.stat().st_mtime)[:60] if sd.exists() else []:
        rel = str(p.relative_to(sd)); k = f"state/scripts/{rel}"
        if SYNC.get(k) != p.stat().st_mtime: rput(k, p.read_bytes(), "text/plain; charset=utf-8"); SYNC[k] = p.stat().st_mtime
        scripts.append({"name": rel, "url": "/r2/" + k, "date": time.strftime("%Y-%m-%d %H:%M", time.localtime(p.stat().st_mtime))})
    state["scripts"] = scripts

def job_views():
    js = sorted(S.jread_all(), key=lambda j: -j.get("created", 0))[:40]  # unreadable job files are skipped, not fatal
    jobs = []
    for j in js:
        if is_test(j): continue
        if j["status"] == "fetching":
            v = {**j, "stage": "Downloading to the box", "last": "", "elapsed": 0, "outputs": []}
        else:
            v = S.view(j); v["outputs"] = outputs_for(j); v.pop("logtail", None)
        for k in ("file", "log", "out", "pid", "pgid", "pushed", "pv", "pushing"): v.pop(k, None)
        jobs.append(v)
    return js, jobs

SCRIPTS = []  # latest scripts list from the main loop (the heartbeat thread only reads it)
def tick():
    """Main loop: take requests and cancels, start result pushes, sync side files. Slow here never delays the heartbeat."""
    global SCRIPTS
    for o in rlist("requests/"):
        req = rget_json(o["key"]); rdel(o["key"]); log("job", req.get("kind"), req.get("id")); take_request(req)
    for o in rlist("cancel/"):
        jid = o["key"].split("/", 1)[1]; rdel(o["key"])
        if S.jpath(jid).exists(): S.cancel(jid)
    for j in job_views()[0]:
        if j["status"] in ("done", "failed") and "pushed" not in j and j.get("via") == "web" and not is_test(j) and time.time() > j.get("push_after", 0):
            j["pushed"] = []; j["pushing"] = True; S.jsave(j)  # mark first so a slow push isn't started twice
            threading.Thread(target=push_results, args=(j,), daemon=True).start()
    st = {}; sync_side_files(st); SCRIPTS = st["scripts"]

def heartbeat():
    """Own thread + own session (2026-10-22): publish status every ~3 s with a 10 s timeout and one quick retry,
    so a slow main-loop call (or one timed-out request) never leaves the page without a heartbeat."""
    hb = bulk(); fails = 0
    while True:
        try:
            m = umap(); ups = []
            for key, path in m.items():
                p = Path(path)
                if p.exists(): ups.append({"key": key, "name": key.split("/")[-1], "mb": round(p.stat().st_size / 1e6, 1)})
            state = {"jobs": job_views()[1], "uploads": ups[::-1], "scripts": SCRIPTS, "seen": time.time()}
            body = json.dumps(state)
            retry(lambda: hb.put(f"{BASE}/box/obj/state/state.json", data=body, headers={"content-type": "application/json"}, timeout=T).raise_for_status())
            if fails: log(f"heartbeat back after {fails} failed attempt(s)")
            fails = 0
        except Exception as e:
            fails += 1
            if fails in (1, 10) or fails % 100 == 0: log("heartbeat failed", fails, repr(e)[:160])
        time.sleep(3)

if __name__ == "__main__":
    log("Content Studio box agent ->", BASE)
    for j in S.jread_all():  # a push cut off by a restart leaves pushed=[] ("uploading"); no push thread survives a restart, so retry it
        if j.get("pushing"): j.pop("pushed", None); j.pop("pushing"); S.jsave(j); log("re-pushing", j["id"], "(push was interrupted)")
    try: st = {}; sync_side_files(st); SCRIPTS = st["scripts"]
    except Exception: log(traceback.format_exc()[-400:])
    threading.Thread(target=heartbeat, daemon=True).start()
    threading.Thread(target=backfill_previews, daemon=True).start()
    while True:
        try: tick()
        except Exception: log(traceback.format_exc()[-800:])
        time.sleep(3)
