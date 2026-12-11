"""Local stand-in for the Content Studio Worker: serves worker/redesign/index.html and fakes /api/state + /r2/* from box files.
Read-only: never touches job files. Run: python mock_server.py [port]"""
import json, sys, time, re, mimetypes, base64
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, unquote, parse_qs
APP = Path("/workspace/pipeline/app"); OUT = Path("/workspace/pipeline/out/app"); KB = Path("/workspace/knowledge/businesses/aiob/content/pipeline")
UI = APP / "worker"
STAGES = [("transcrib", "Transcribing"), ("analys", "Analysing"), ("writing the package", "Writing (Opus → Codex → Grok)"), ("picking moments", "Picking moments (Opus → Codex → Grok)"),
          ("cut plan", "Planning cuts"), ("render", "Rendering"), ("research", "Researching outliers"), ("thumbnail", "Rendering thumbnails"), ("clip_", "Rendering clips"), ("pack-edit", "Editing in the chosen style"), ("style-clips", "Editing clips in the chosen style")]
def local_outputs(jid):
    o = OUT / jid
    if not o.exists(): return None
    fs = [p for p in o.rglob("*") if p.is_file() and "work" not in p.relative_to(o).parts and not p.name.endswith(".log")]
    return [[str(p.relative_to(o)), round(p.stat().st_size / 1e6, 2)] for p in sorted(fs)]
def state(demo):
    jobs = []
    for f in sorted(APP.glob("jobs/*.json"), key=lambda p: -json.loads(p.read_text())["created"]):
        j = json.loads(f.read_text()); lo = local_outputs(j["id"]); pushed = lo if lo else (j.get("pushed") or [])
        log = Path(j.get("log", "")); lines = [l for l in (log.read_text(errors="ignore").splitlines() if log.exists() else []) if l.strip()]
        el = (j.get("ended") or time.time()) - j["started"] if j.get("started") else 0
        v = {**j, "stage": j["status"].title(), "last": lines[-1][-200:] if lines else "", "elapsed": int(el),
             "outputs": [{"name": n, "url": f"/r2/outputs/{j['id']}/{n}", "mb": mb} for n, mb in pushed]}
        for k in ("file", "log", "out", "pid", "pushed"): v.pop(k, None)
        jobs.append(v)
    pend = []
    if demo:
        now = time.time()
        jobs.insert(0, {"id": "demo-run", "kind": "clips", "title": "Clip finder", "label": "r2_51eeda51fb_identity_shifting.mp4", "options": {"n": 6, "hook": True, "style": "business-short-form-reels"},
                        "status": "running", "stage": "Rendering clips", "last": "clip04_2k-and-nobu-am-i-larping: rendering 9:16 (3/6)", "elapsed": 412, "created": now - 420, "started": now - 412, "outputs": []})
        jobs.insert(1, {"id": "demo-fail", "kind": "reel", "title": "Reel auto-edit", "label": "colosseum_take.mp4", "options": {"style": "image-cluster-reel"},
                        "status": "failed", "stage": "Failed", "last": "pack-edit: Claude Code exited 1 (spend limit)", "elapsed": 95, "created": now - 900, "outputs": []})
        pend = [{"id": "demo-pend", "kind": "reel", "file": "uploads/abc/how_many_times_hook.mp4", "options": {"style": "personal-short-form-reels"}, "created": now - 5}]
    ups = [{"key": k, "name": k.split("/")[-1], "mb": round(Path(p).stat().st_size / 1e6, 1)} for k, p in json.loads((APP / "r2_uploads.json").read_text()).items() if Path(p).exists()]
    sd = KB / "reels"
    scripts = [{"name": str(p.relative_to(sd)), "url": "/r2/state/scripts/" + str(p.relative_to(sd)), "date": time.strftime("%Y-%m-%d %H:%M", time.localtime(p.stat().st_mtime))}
               for p in sorted(sd.rglob("*.md"), key=lambda p: -p.stat().st_mtime)[:60]] if sd.exists() else []
    return {"jobs": jobs, "uploads": ups[::-1], "scripts": scripts, "seen": time.time(), "now": time.time(), "pending": pend}
def reels():
    d = json.loads((KB / "performance/ig-reels.json").read_text()); rows = []
    for r in d["reels"]:
        ins = r.get("insights") or {}
        rows.append({"shortcode": r["shortcode"], "url": r["permalink"], "date": r["date"], "caption": (r.get("caption") or "")[:220], "keyword_cta": False,
                     "views": ins.get("views", 0), "likes": r.get("likes", 0), "comments": r.get("comments", 0), "shares": ins.get("shares", 0), "saves": ins.get("saved", 0),
                     "watch_s": round((ins.get("ig_reels_avg_watch_time") or 0) / 1000, 1), "thumb": r.get("thumbnail_url")})
    return {"pulled": d.get("pulled"), "count": len(rows), "reels": rows}
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, body, ctype="application/json", code=200, extra=None):
        if isinstance(body, (dict, list)): body = json.dumps(body).encode()
        if isinstance(body, str): body = body.encode()
        self.send_response(code); self.send_header("content-type", ctype); self.send_header("content-length", len(body))
        for k, v in (extra or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
    def file(self, p):
        if not p.is_file(): return self.send({"error": "nf"}, code=404)
        size = p.stat().st_size; rng = self.headers.get("range"); ct = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        if p.suffix in (".md", ".txt"): ct = "text/plain; charset=utf-8"
        if rng:
            m = re.match(r"bytes=(\d*)-(\d*)", rng); s = int(m[1] or 0); e = int(m[2]) if m[2] else min(size - 1, s + 4_000_000)
            with open(p, "rb") as f: f.seek(s); data = f.read(e - s + 1)
            self.send_response(206); self.send_header("content-type", ct); self.send_header("content-range", f"bytes {s}-{s+len(data)-1}/{size}")
            self.send_header("accept-ranges", "bytes"); self.send_header("content-length", len(data)); self.end_headers(); self.wfile.write(data); return
        self.send(p.read_bytes(), ct, extra={"accept-ranges": "bytes"})
    def do_GET(self):
        u = urlparse(self.path); p = unquote(u.path); q = parse_qs(u.query)
        try:
            if p == "/": return self.send((UI / "index.html").read_text(), "text/html; charset=utf-8")
            if p == "/login": return self.send((UI / "login.html").read_text().replace("{{BAD}}", ""), "text/html")
            if p.startswith("/assets/"): return self.file(UI / "assets" / p[8:])
            if p == "/api/state": return self.send(state("demo" in (self.headers.get("referer") or "") or q.get("demo")))
            if p == "/r2/state/reels.json": return self.send(reels())
            if p.startswith("/r2/state/scripts/"): return self.file(KB / "reels" / p[len("/r2/state/scripts/"):])
            m = re.match(r"/r2/outputs/([\w-]+)/(.+)", p)
            if m: return self.file(OUT / m[1] / m[2])
            self.send({"error": "nf"}, code=404)
        except (BrokenPipeError, ConnectionResetError): pass
    def do_POST(self):
        n = int(self.headers.get("content-length") or 0); b = self.rfile.read(n)
        if self.path.startswith("/api/upload"): return self.send({"key": "uploads/test/x.mp4", "uploadId": "u"} if "init" in self.path else {"ok": True, "partNumber": 1, "etag": "e"})
        if self.path.startswith("/api/jobs"): print("JOB", b.decode()[:300], flush=True); return self.send({"id": "mock-" + str(int(time.time()))})
        self.send({"ok": True})
    def do_PUT(self):
        n = int(self.headers.get("content-length") or 0); self.rfile.read(n); time.sleep(0.4); self.send({"partNumber": 1, "etag": "e"})
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8799), H).serve_forever()
