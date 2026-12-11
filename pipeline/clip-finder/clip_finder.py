"""clip-finder: finished long-form in -> a batch of ready 9:16 captioned Reels.
1. transcribe (whisper.cpp, word level) 2. Opus picks the moments (content-principles, voice guide, real IG
performance, past clip learnings) and may pull a stronger hook line from elsewhere to the front
3. each clip is a straight cut of its range(s) (hook first; no pause/silence/retake trimming, the source is already edited)
   rendered at the chosen aspect (face-tracked framing, bold captions, -14 LUFS); --tighten re-enables in-clip cutting
4. every pick is logged to the clip ledger so learn.py can match posted clips to real performance.

usage: clip_finder.py VIDEO [--n 6] [--no-hook-moves] [--captions bold-pop] [--picks picks.json] [--out DIR]
"""
import argparse, datetime as dt, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, "/workspace/pipeline/lib")
import engine

HERE = Path(__file__).parent
LEDGER = Path("/workspace/knowledge/businesses/aiob/content/pipeline/clips/clip-ledger.jsonl")

def transcribe(src, work):
    cache = work / "words.json"
    if cache.exists(): return json.loads(cache.read_text())
    r = engine.media("asr", {"path": str(src), "engine": "whispercpp", "model": engine.ASR_MODEL, "language": "en"}, work / "asr.log")
    cache.write_text(json.dumps(r["words"])); return r["words"]

def lines(words, max_s=12.0):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if (w["text"][-1:] in ".?!" and cur[-1]["end"] - cur[0]["start"] > 2.5) or cur[-1]["end"] - cur[0]["start"] > max_s:
            out.append(cur); cur = []
    if cur: out.append(cur)
    return [{"start": round(l[0]["start"], 2), "end": round(l[-1]["end"], 2), "text": " ".join(x["text"] for x in l)} for l in out]

def ask_opus(transcript_path, n, hook_moves):
    prompt = (HERE / "prompt.md").read_text().replace("{TRANSCRIPT}", str(transcript_path)).replace("{N}", str(n))
    if not hook_moves: prompt += "\nDo not move hooks: set every \"hook\" to null.\n"
    # model fallback Claude Opus 4.7 -> Codex -> Grok (bin/llm); the model used is logged to stderr
    r = subprocess.run(["/workspace/pipeline/bin/llm", "--tools", "read", "--cwd", "/workspace", "-"], input=prompt,
                       capture_output=True, text=True, timeout=3600)
    used = re.findall(r"model used: (\w+)", r.stderr)
    print(f"[clip-finder] picks written by {used[-1] if used else 'no model'}", flush=True)
    if r.returncode: raise RuntimeError("No model available (Claude, Codex, Grok all failed):\n" + r.stderr[-1500:])
    if re.search(r"^\s*\[\s*\]\s*$", r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "x"): return []
    m = re.search(r"\[\s*\{.*\}\s*\]", r.stdout, re.S)
    if not m: raise RuntimeError("The model returned no JSON:\n" + r.stdout[-2000:] + r.stderr[-1000:])
    return json.loads(m.group(0))

# ---- snap ranges to whole sentences (2026-10-22, Chris: a clip never stops mid-thought or starts needing context) ----
END_P = (".", "?", "!")
def _last(w): return w["text"].rstrip("\"')”’»")[-1:]
def _ends(w): return _last(w) in END_P
def _tiers(words, k, nxt_start, pause):
    """how good a boundary sits after word k: 0 = sentence end (. ? !), 1 = a clear pause, 2 = a clause break (, ; :)"""
    w = words[k]; gap = (nxt_start - w["end"]) if nxt_start is not None else 9.0
    return 0 if _ends(w) or nxt_start is None else 1 if gap >= pause else 2 if _last(w) in ",;:" else None
def snap_end(words, t, max_ext=15.0, pause=0.7):
    """Move t forward to the end of the thought it is in, within max_ext s: the nearest sentence end (. ? !), else a clear
    pause, else a clause break, else at least the end of the current word. Never moves it earlier."""
    i = next((k for k, w in enumerate(words) if w["end"] >= t - 0.25), None)
    if i is None: return t
    best = {}
    for k in range(i, len(words)):
        if words[k]["end"] - t > max_ext: break
        nxt = words[k + 1]["start"] if k + 1 < len(words) else None
        tier = _tiers(words, k, nxt, pause)
        if tier is not None and tier not in best: best[tier] = (k, nxt)
        if 0 in best: break
    k, nxt = best[min(best)] if best else (i, words[i + 1]["start"] if i + 1 < len(words) else None)
    # Thought is already complete here: end shortly after the last word of that thought.
    # Do not keep a later t (that left trailing silence when the model ended in the pause after the line).
    w = words[k]; tail = min(w["end"] + engine.END_PAD, nxt - 0.05) if nxt else w["end"] + engine.END_PAD
    return round(max(tail, w["end"] + 0.15), 2)
def snap_start(words, t, max_back=10.0, pause=0.7):
    """Move t back to the start of the thought it is in, within max_back s: after a sentence end, else after a clear pause,
    else after a clause break, else the start of the current word. Never moves it later."""
    i = next((k for k, w in enumerate(words) if w["start"] >= t - 0.25), None)
    if i is None: return t
    best = {}
    for k in range(i, -1, -1):
        if t - words[k]["start"] > max_back: break
        tier = 0 if k == 0 else _tiers(words, k - 1, words[k]["start"], pause)
        if tier is not None and tier not in best: best[tier] = k
        if 0 in best: break
    k = best[min(best)] if best else i
    w, prev = words[k], (words[k - 1] if k else None)
    lead = max(w["start"] - 0.1, prev["end"] + 0.02) if prev else max(0.0, w["start"] - 0.1)
    return min(t, round(min(lead, w["start"] - 0.02), 2))                              # never after the first word starts
def snap_pick(c, words):
    """Snap the main range and the hook range to whole sentences; keeps the model's values as *_picked."""
    c.setdefault("start_picked", c["start"]); c.setdefault("end_picked", c["end"])
    c["start"], c["end"] = snap_start(words, float(c["start"])), snap_end(words, float(c["end"]))
    h = c.get("hook")
    if h:
        h.setdefault("start_picked", h["start"]); h.setdefault("end_picked", h["end"])
        h["start"], h["end"] = snap_start(words, float(h["start"]), 5.0), snap_end(words, float(h["end"]), 8.0)
        if h["start"] < c["end"] and h["end"] > c["start"]: c["hook"] = None  # snapping made it overlap the clip: it's already inside
    return c

def cut_segments(src, segs, out):
    """Concatenate source ranges (hook first, then the clip) into one upright mp4.
    One input per range (input-side -ss/-t), so out-of-order ranges (hook moved to the front) never make ffmpeg buffer
    the whole span of decoded 4K frames. (2026-10-22: the single-input trim version was OOM-killed at 14 GB on a hook move.)"""
    ins, parts = [], ""
    for i, (s, e) in enumerate(segs):
        ins += ["-ss", f"{s:.3f}", "-t", f"{e - s:.3f}", "-i", str(src)]
        parts += f"[{i}:v]setpts=PTS-STARTPTS[v{i}];[{i}:a]asetpts=PTS-STARTPTS[a{i}];"
    cat = "".join(f"[v{i}][a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins,
                    "-filter_complex", parts + cat, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "17", "-c:a", "aac", "-b:a", "192k", str(out)], check=True)

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--no-hook-moves", action="store_true"); ap.add_argument("--captions", default="bold-pop")
    ap.add_argument("--picks", help="reuse a picks.json instead of asking Opus"); ap.add_argument("--out")
    ap.add_argument("--rotate", default="auto")
    ap.add_argument("--tighten", action="store_true", help="also cut pauses/retakes inside each clip (off: clips are straight cuts)")
    ap.add_argument("--aspect", default="9:16", choices=["9:16", "16:9", "1:1"], help="output frame (Content Studio choice)")
    a = ap.parse_args(argv); t0 = time.time()
    src = Path(a.video).resolve()
    out = Path(a.out or f"/workspace/pipeline/out/clips/{dt.date.today()}_{src.stem.replace(' ', '_')}").resolve()
    work = out / "work"; work.mkdir(parents=True, exist_ok=True)
    upright, rot = engine.oriented(src, work, a.rotate)
    print(f"[clip-finder] transcribing {src.name}", flush=True)
    words = transcribe(upright, work)
    tl = lines(words)
    tpath = out / "transcript_timed.txt"
    tpath.write_text("\n".join(f"[{l['start']:.2f}-{l['end']:.2f}] {l['text']}" for l in tl) + "\n")
    if a.picks: picks = json.loads(Path(a.picks).read_text())
    else:
        print("[clip-finder] picking moments (Opus 4.7, falls back to Codex, then Grok)", flush=True)
        picks = ask_opus(tpath, a.n, not a.no_hook_moves)
    for c in picks:
        snap_pick(c, words)
        print(f"[clip-finder] snapped {c.get('title', '')[:40]}: {c['start_picked']}-{c['end_picked']} -> {c['start']}-{c['end']}"
              + (f", hook {c['hook']['start_picked']}-{c['hook']['end_picked']} -> {c['hook']['start']}-{c['hook']['end']}" if c.get("hook") else ""), flush=True)
    (out / "picks.json").write_text(json.dumps(picks, indent=1))
    if not picks:
        (out / "clips.md").write_text(f"# Clips: {src.name}\n\nThe model found no moment strong enough to stand alone as a clip in this video. "
                                      "That is common for VSL or offer sections. Try a talking-head or story video.\n")
        print("[clip-finder] the model found no clip-worthy moments in this video (offer-only or sales copy is skipped by design); nothing rendered."); return
    vid = hashlib.sha1(str(src).encode()).hexdigest()[:8]
    results = []
    for i, c in enumerate(picks[: a.n], 1):
        name = f"clip{i:02d}_{re.sub(r'[^a-z0-9]+', '-', c.get('title', '').lower()).strip('-')[:40]}"
        segs = [(float(c["start"]), float(c["end"]))]
        h = c.get("hook")
        if h and not (h["start"] < c["end"] and h["end"] > c["start"]):
            segs.insert(0, (float(h["start"]), float(h["end"])))
        raw = work / f"{name}_raw.mp4"
        print(f"[clip-finder] {name}: {segs}", flush=True)
        cut_segments(upright, segs, raw)
        cw = work / name
        p = engine.prep(raw, cw)
        # 2026-10-22 (Chris): sources are finished, edited videos. A clip is a straight cut of its range(s): no silence,
        # pause or retake trimming inside it (that made clips stuttery). --tighten brings the old behaviour back.
        edit = engine.cut_plan(p, engine.REEL_CUT) if a.tighten else engine.no_cuts(p)
        # Straight cut of finished footage: still trim silence after the last word, never cut mid-thought.
        audio = p["audio"]["path"] if isinstance(p["audio"], dict) else p["audio"]
        edit = engine.trim_ending(edit, p["transcript"]["words"], audio, log=lambda m: print(m, flush=True))
        r = engine.render(p, edit, out / f"{name}.mp4", cw, vertical=True, captions=a.captions, size=engine.SIZES[a.aspect])
        rec = {"clip_id": f"{vid}-{i:02d}", "created": dt.datetime.now().isoformat(timespec="seconds"), "source": str(src),
               "file": str(out / f"{name}.mp4"), "segments": segs, "hook_moved": len(segs) > 1, "durationS": r["durationS"],
               **{k: c.get(k) for k in ("title", "hook_line", "caption", "why", "type", "score")}, "posted": None, "performance": None}
        results.append(rec)
        with open(LEDGER, "a") as f: f.write(json.dumps(rec) + "\n")
    md = [f"# Clips from {src.name} ({dt.date.today()})", ""]
    for r_ in results:
        md += [f"## {Path(r_['file']).name} ({r_['durationS']:.0f}s, score {r_['score']}, {r_['type']})",
               f"- Hook: \"{r_['hook_line']}\"" + (" (moved to the front from later in the video)" if r_["hook_moved"] else ""),
               f"- Caption: {r_['caption']}", f"- Why: {r_['why']}", f"- Source: {', '.join(f'{s:.1f}-{e:.1f}s' for s, e in r_['segments'])}", ""]
    (out / "clips.md").write_text("\n".join(md))
    print(f"[clip-finder] {len(results)} clips in {out} ({(time.time() - t0) / 60:.1f} min)")

if __name__ == "__main__":
    main()
