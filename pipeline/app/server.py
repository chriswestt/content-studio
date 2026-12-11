"""Content Studio: Chris's private web app for the pipeline. Runs on the box; the tools stay runnable from CLI.
Start:  /workspace/pipeline/app/run.sh   (server on 127.0.0.1:8787 + Cloudflare quick tunnel; URL in app/url.txt)
Login:  password in ~/.secrets/content_app_password
"""
import hashlib, hmac, json, os, queue, re, secrets, shlex, shutil, subprocess, threading, time
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException, Form
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse

P = Path("/workspace/pipeline"); APP = P / "app"; JOBS = APP / "jobs"; UP = P / "inbox/uploads"; OUT = P / "out"
KB = Path("/workspace/knowledge/businesses/aiob/content/pipeline")
PW = (Path.home() / ".secrets/content_app_password").read_text().strip()
KEY = (Path.home() / ".secrets/content_app_session_key").read_text().strip().encode()
for d in (JOBS, UP, OUT / "app"): d.mkdir(parents=True, exist_ok=True)
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

# ---------- auth: one password, signed cookie (30 days) ----------
def sign(exp): return f"{exp}.{hmac.new(KEY, str(exp).encode(), hashlib.sha256).hexdigest()}"
def authed(req):
    c = req.cookies.get("cs", "")
    try:
        exp, _ = c.split("."); return int(exp) > time.time() and hmac.compare_digest(c, sign(int(exp)))
    except Exception: return False

@app.middleware("http")
async def guard(req: Request, call_next):
    if req.url.path in ("/login",) or authed(req): return await call_next(req)
    if req.url.path.startswith("/api") or req.url.path.startswith("/files"): return JSONResponse({"error": "login"}, 401)
    return RedirectResponse("/login")

@app.get("/login")
def login_page(bad: int = 0): return HTMLResponse((APP / "static/login.html").read_text().replace("{{BAD}}", "Wrong password." if bad else ""))

@app.post("/login")
def login(password: str = Form(...)):
    if not hmac.compare_digest(password.strip(), PW): time.sleep(1); return RedirectResponse("/login?bad=1", 303)
    r = RedirectResponse("/", 303); exp = int(time.time()) + 30 * 86400
    r.set_cookie("cs", sign(exp), max_age=30 * 86400, httponly=True, secure=True, samesite="lax"); return r

@app.get("/logout")
def logout(): r = RedirectResponse("/login", 303); r.delete_cookie("cs"); return r

@app.get("/")
def index(): return FileResponse(APP / "static/index.html")

# ---------- chunked upload (Cloudflare caps a request at 100 MB, so the browser sends ~50 MB pieces) ----------
def safe(name): return re.sub(r"[^A-Za-z0-9._-]+", "_", name)[:120] or "video.mp4"

@app.post("/api/upload/init")
async def up_init(req: Request):
    b = await req.json(); uid = secrets.token_hex(6); path = UP / f"{uid}_{safe(b['name'])}"
    path.write_bytes(b""); (UP / f"{uid}.meta").write_text(json.dumps({"path": str(path), "size": b.get("size", 0), "name": b["name"]}))
    return {"id": uid}

@app.put("/api/upload/{uid}")
async def up_chunk(uid: str, req: Request, offset: int = 0):
    m = json.loads((UP / f"{safe(uid)}.meta").read_text()); path = Path(m["path"])
    if path.stat().st_size != offset: return JSONResponse({"error": "offset", "have": path.stat().st_size}, 409)
    with open(path, "ab") as f:
        async for chunk in req.stream(): f.write(chunk)
    return {"have": path.stat().st_size}

@app.get("/api/upload/{uid}")
def up_status(uid: str):
    m = json.loads((UP / f"{safe(uid)}.meta").read_text()); return {"have": Path(m["path"]).stat().st_size, **m}

@app.get("/api/uploads")
def uploads():
    out = []
    for m in sorted(UP.glob("*.meta"), key=lambda p: -p.stat().st_mtime):
        d = json.loads(m.read_text()); p = Path(d["path"])
        if p.exists() and p.stat().st_size >= d.get("size", 0): out.append({"id": m.stem, "name": d["name"], "path": d["path"], "mb": round(p.stat().st_size / 1e6, 1)})
    return out

# ---------- jobs: one queue for video work (RAM), one for writing work ----------
KINDS = {"reel": "Reel auto-edit", "longform": "Long-form edit", "clips": "Clip finder", "youtube": "YouTube package", "perf": "Refresh IG performance", "styleclips": "Edit clips in a style"}
QS = {"media": queue.Queue(), "ai": queue.Queue()}

def jpath(jid): return JOBS / f"{jid}.json"
def jload(jid): return json.loads(jpath(jid).read_text())
def jsave(j):
    """Atomic: write a temp file next to it, then os.replace, so a reader never sees a half-written (or 0-byte) job file
    even if the writer is killed mid-write. (2026-10-22: a test process importing this module was killed during write_text.)"""
    p = jpath(j["id"]); tmp = p.with_name(f".{p.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(j, indent=1)); os.replace(tmp, p)
def jread_all():
    """Every readable job file; unreadable ones are skipped (logged once) instead of breaking the caller."""
    out = []
    for f in JOBS.glob("*.json"):
        try: out.append(json.loads(f.read_text()))
        except Exception as e:
            if f.name not in _BAD: _BAD.add(f.name); print(f"skipping unreadable job file {f.name}: {e}", flush=True)
    return out
_BAD = set()
def pid_alive(pid):
    try: os.kill(int(pid), 0); return True
    except Exception: return False

def command(j):
    o = j["out"]; f = j.get("file"); opt = j.get("options") or {}
    if j["kind"] in ("reel", "clips") and opt.get("style") == "youtube-clips":  # YouTube Clips sits in the short-form group but finds its own clips in the whole long video (2026-10-22)
        return [str(P / "pack-edit/run.sh"), f, "--style", "youtube-clips", "--aspect", opt.get("aspect") or "9:16", "--out", o] + (["--notes", opt["notes"]] if opt.get("notes") else [])
    if j["kind"] == "reel" and opt.get("style"):  # Creator Skill Pack style (pack-edit/), added 2026-10-22 by Content Editor
        return [str(P / "pack-edit/run.sh"), f, "--style", opt["style"], "--aspect", opt.get("aspect") or "9:16", "--out", o] + (["--notes", opt["notes"]] if opt.get("notes") else [])
    ar = ["--aspect", opt["aspect"]] if opt.get("aspect") in ("9:16", "16:9", "1:1") else []  # plain paths honour the chosen frame (2026-10-22)
    if j["kind"] == "reel": return [str(P / "reel-edit/run.sh"), f, "--out", o, "--captions", opt.get("captions", "bold-pop")] + ([] if opt.get("cuts", True) else ["--no-cuts"]) + ar
    if j["kind"] == "longform" and opt.get("style"):  # long-form pack style (teaching edit, YouTube clips, coaching-call clips), redesign 2026-10-22
        return [str(P / "pack-edit/run.sh"), f, "--style", opt["style"], "--aspect", opt.get("aspect") or "16:9", "--out", o] + (["--notes", opt["notes"]] if opt.get("notes") else [])
    if j["kind"] == "longform": return [str(P / "longform-edit/run.sh"), f, "--out", o] + ar
    if j["kind"] == "clips" and opt.get("style"):  # find clips, then edit the best N in a pack style (2026-10-22)
        find = [str(P / "clip-finder/run.sh"), f, "--out", o, "--n", str(opt.get("n", 6))] + ([] if opt.get("hook", True) else ["--no-hook-moves"]) + ar
        style = [str(P / "clip-finder/style_clips.py"), o, "--style", opt["style"], "--n", str(opt.get("style_n", 0)), "--aspect", opt.get("aspect") or "9:16"]
        return ["bash", "-c", " ".join(map(shlex.quote, find)) + " && " + " ".join(map(shlex.quote, style))]
    if j["kind"] == "styleclips":  # edit an earlier clip-finder job's clips in a pack style
        return [str(P / "clip-finder/style_clips.py"), str(OUT / "app" / safe(opt["job"])), "--style", opt.get("style") or "side-head-captions",
                "--n", str(opt.get("style_n", 0)), "--aspect", opt.get("aspect") or "9:16", "--dest", o]
    if j["kind"] == "clips": return [str(P / "clip-finder/run.sh"), f, "--out", o, "--n", str(opt.get("n", 6))] + ([] if opt.get("hook", True) else ["--no-hook-moves"]) + ar
    if j["kind"] == "youtube": return [str(P / "youtube-package/run.sh"), opt.get("idea") or "ideas"]
    if j["kind"] == "perf": return [str(P / "perf-log/run.sh")]

def worker(q):
    while True:
        jid = q.get()
        try:
            j = jload(jid)
            if j["status"] == "cancelled": continue
            j.update(status="running", started=time.time()); jsave(j)
            env = dict(os.environ, YTP_OUT=j["out"], PATH="/home/box/.local/bin:" + os.environ.get("PATH", ""))
            with open(j["log"], "w") as lf:
                # own session (2026-10-22): pid == process-group id, so Cancel can killpg the whole tree (bash -c chains, ffmpeg, llm agents)
                pr = subprocess.Popen(command(j), stdout=lf, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env, cwd=str(P), start_new_session=True)
                j = jload(jid); j["pid"] = pr.pid; j["pgid"] = pr.pid; jsave(j)
                if j["status"] == "cancelled": kill_tree(j)  # cancelled in the moment between the check above and the start
                rc = pr.wait()
            j = jload(jid); j.update(status="done" if rc == 0 else ("cancelled" if j["status"] == "cancelled" else "failed"), ended=time.time(), rc=rc); jsave(j)
        except Exception as e:
            try: j = jload(jid); j.update(status="failed", error=str(e), ended=time.time()); jsave(j)
            except Exception as e2: print(f"job {jid}: could not record failure ({e}; {e2})", flush=True)

def adopt(j):
    """A job whose process survived an agent restart: don't run it again; wait for it, then close the job file."""
    def w():
        while pid_alive(j["pid"]): time.sleep(10)
        k = jload(j["id"]); vids = list(Path(k["out"]).rglob("*.mp4")) if Path(k["out"]).exists() else []
        if k["status"] == "running": k.update(status="done" if vids else "failed", ended=time.time(), rc=None, note=(k.get("note", "") + " adopted after restart").strip()); jsave(k)
    threading.Thread(target=w, daemon=True).start()

_STARTED = False
def start():
    """Start the job workers and re-queue jobs interrupted by a restart. NOT run at import (2026-10-22): importing this
    module from a test used to start workers and re-run jobs. box_agent.py calls S.start()."""
    global _STARTED
    if _STARTED: return
    _STARTED = True
    for name, q in QS.items(): threading.Thread(target=worker, args=(q,), daemon=True).start()
    for j in jread_all():
        if j["status"] not in ("queued", "running"): continue
        if j["status"] == "running" and j.get("pid") and pid_alive(j["pid"]): print(f"job {j['id']} still running (pid {j['pid']}); adopting, not re-running", flush=True); adopt(j); continue
        j["status"] = "queued"; jsave(j); QS["media" if j["kind"] in ("reel", "longform", "clips", "styleclips") else "ai"].put(j["id"])

@app.post("/api/jobs")
async def new_job(req: Request):
    b = await req.json(); kind = b["kind"]
    if kind not in KINDS: raise HTTPException(400, "unknown job")
    jid = time.strftime("%m%d-%H%M%S-") + secrets.token_hex(2)
    label = Path(b.get("file", "")).name.split("_", 1)[-1] if b.get("file") else (b.get("options") or {}).get("idea", "") or KINDS[kind]
    j = {"id": jid, "kind": kind, "title": KINDS[kind], "label": label, "file": b.get("file"), "options": b.get("options") or {},
         "out": str(OUT / "app" / jid), "log": str(JOBS / f"{jid}.log"), "status": "queued", "created": time.time()}
    if kind == "perf": j["out"] = str(KB / "performance")
    jsave(j); QS["media" if kind in ("reel", "longform", "clips", "styleclips") else "ai"].put(jid); return j

STAGES = [("transcrib", "Transcribing"), ("analys", "Analysing"), ("writing the package", "Writing (Opus → Codex → Grok)"), ("picking moments", "Picking moments (Opus → Codex → Grok)"),
          ("cut plan", "Planning cuts"), ("render", "Rendering"), ("research", "Researching outliers"), ("thumbnail", "Rendering thumbnails"), ("clip_", "Rendering clips"), ("pack-edit", "Editing in the chosen style"), ("style-clips", "Editing clips in the chosen style")]

def outputs(j):
    o = Path(j["out"])
    if not o.exists(): return []
    fs = [p for p in o.rglob("*") if p.is_file() and "work" not in p.relative_to(o).parts and not p.name.endswith((".log",))]
    if j["kind"] == "perf": fs = [p for p in fs if p.name == "performance.md"]
    order = {".mp4": 0, ".md": 1, ".png": 2, ".jpg": 3}
    return [{"name": str(p.relative_to(o)), "url": "/files" + str(p), "mb": round(p.stat().st_size / 1e6, 2)} for p in sorted(fs, key=lambda p: (order.get(p.suffix, 9), str(p)))]

def view(j):
    log = Path(j["log"]).read_text(errors="ignore")[-4000:] if Path(j["log"]).exists() else ""
    lines = [l for l in log.splitlines() if l.strip() and "WARN" not in l]
    stage = next((lab for l in reversed(lines) for k, lab in STAGES if k.lower() in l.lower()), "Starting") if j["status"] == "running" else j["status"].title()
    el = (j.get("ended") or time.time()) - j["started"] if j.get("started") else 0
    return {**j, "stage": stage, "last": lines[-1][-200:] if lines else "", "elapsed": int(el), "outputs": outputs(j) if j["status"] in ("done", "running", "failed") else [], "logtail": "\n".join(lines[-25:])}

@app.get("/api/jobs")
def jobs():
    js = sorted(jread_all(), key=lambda j: -j.get("created", 0))[:40]
    return [view(j) for j in js]

@app.post("/api/jobs/{jid}/cancel")
def kill_tree(j):
    """Stop a job's whole process tree: SIGTERM to its process group (jobs run in their own session), SIGKILL after 8 s.
    Jobs started before 2026-10-22 have no pgid: walk the children with pgrep instead."""
    import signal
    pid = j.get("pid")
    if not pid: return
    def kids(p):
        out = subprocess.run(["pgrep", "-P", str(p)], capture_output=True, text=True).stdout.split()
        return [int(x) for x in out] + [g for x in out for g in kids(int(x))]
    def hit(sig):
        if j.get("pgid"):
            try: os.killpg(int(j["pgid"]), sig)
            except ProcessLookupError: pass
        else:
            for p in kids(pid) + [int(pid)]:
                try: os.kill(p, sig)
                except ProcessLookupError: pass
    hit(signal.SIGTERM)
    def later():
        time.sleep(8); hit(signal.SIGKILL)
    threading.Thread(target=later, daemon=True).start()

def cancel(jid: str):
    j = jload(jid); st = j["status"]
    if st not in ("fetching", "queued", "running", "waiting"): return {"ok": False, "status": st}  # finished jobs keep their result
    j.update(status="cancelled", ended=time.time()); jsave(j)
    if st == "running": kill_tree(j)
    return {"ok": True}

# ---------- files (only pipeline outputs, uploads, and the content knowledge folder) ----------
ALLOWED = [OUT, UP, KB]
@app.get("/files/{path:path}")
def files(path: str, dl: int = 0):
    p = Path("/" + path).resolve()
    if not any(str(p).startswith(str(a)) for a in ALLOWED) or not p.is_file(): raise HTTPException(404)
    if p.suffix == ".md" and not dl: return HTMLResponse(p.read_text())  # raw text, rendered client-side
    return FileResponse(p, filename=p.name if dl else None)

# ---------- reel scripts + IG performance ----------
@app.get("/api/scripts")
def scripts():
    d = KB / "reels"; fs = sorted([p for p in d.rglob("*.md")], key=lambda p: -p.stat().st_mtime) if d.exists() else []
    return [{"name": str(p.relative_to(d)), "url": "/files" + str(p), "date": time.strftime("%Y-%m-%d %H:%M", time.localtime(p.stat().st_mtime))} for p in fs[:60]]

KEYWORD = re.compile(r"\b(comment|dm me|type)\b[^.\n]{0,40}\b[A-Z]{3,}\b|comment\s+[\"“']?[A-Za-z]+[\"”']?\s+(below|and|for)", re.I)
@app.get("/api/reels")
def reels(sort: str = "views", days: int = 0, nokw: int = 0):
    d = json.loads((KB / "performance/ig-reels.json").read_text()); rs = []
    cutoff = time.strftime("%Y-%m-%d", time.localtime(time.time() - days * 86400)) if days else ""
    for r in d["reels"]:
        ins = r.get("insights") or {}
        if cutoff and r["date"] < cutoff: continue
        kw = bool(KEYWORD.search(r.get("caption") or ""))
        if nokw and kw: continue
        rs.append({"shortcode": r["shortcode"], "url": r["permalink"], "date": r["date"], "caption": (r.get("caption") or "")[:220], "keyword_cta": kw,
                   "views": ins.get("views", 0), "likes": r.get("likes", 0), "comments": r.get("comments", 0), "shares": ins.get("shares", 0),
                   "saves": ins.get("saved", 0), "watch_s": round((ins.get("ig_reels_avg_watch_time") or 0) / 1000, 1), "thumb": r.get("thumbnail_url")})
    rs.sort(key=lambda r: -(r.get(sort) or 0))
    return {"pulled": d.get("pulled"), "count": len(d["reels"]), "reels": rs[:30]}
