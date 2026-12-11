"""longform-edit: raw long-form in -> tightened 16:9 final out, plus an edit decision list.
Cuts dead air, retakes (last full take wins), restarts, "cut that"/"editor, cut that" notes and fillers,
with long-form pacing (pauses up to ~0.45 s kept, so it still breathes).

Outputs in out/longform/<date>_<name>/:
  final.mp4        1920x1080 (or 1080x1920 if the take is vertical), -14 LUFS (use --lufs -16 for a quieter master), no captions
  cuts.md          every cut with source time, length, kind, reason and the words removed (review this)
  edit.edl         CMX3600 EDL of the kept ranges (import into Premiere / Resolve / Final Cut to fine-tune)
  keep_ranges.csv  the same kept ranges as source seconds
  transcript.txt   full whisper transcript with timestamps

usage: longform_edit.py VIDEO [--lufs -14] [--plan-only] [--out DIR]
"""
import argparse, datetime as dt, json, shutil, sys, time
from pathlib import Path
sys.path.insert(0, "/workspace/pipeline/lib")
import engine

def tc(s, fps=30):
    f = int(round(s * fps)); return f"{f // (3600*fps):02d}:{f // (60*fps) % 60:02d}:{f // fps % 60:02d}:{f % fps:02d}"

def edl(keep, name, fps=30):
    L = [f"TITLE: {name}", "FCM: NON-DROP FRAME", ""]
    rec = 0.0
    for i, k in enumerate(keep, 1):
        d = k["end"] - k["start"]
        L.append(f"{i:03d}  AX       AA/V  C        {tc(k['start'])} {tc(k['end'])} {tc(rec)} {tc(rec + d)}")
        L.append(f"* FROM CLIP NAME: {name}")
        rec += d
    return "\n".join(L) + "\n"

def timed_transcript(words, every=20.0):
    out, line, t0 = [], [], None
    for w in words:
        if t0 is None: t0 = w["start"]
        line.append(w["text"])
        if w["end"] - t0 >= every and w["text"][-1:] in ".?!":
            out.append(f"[{tc(t0)[:8]}] " + " ".join(line)); line, t0 = [], None
    if line: out.append(f"[{tc(t0)[:8]}] " + " ".join(line))
    return "\n".join(out) + "\n"

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--plan-only", action="store_true", help="write cuts.md + EDL only, skip the render")
    ap.add_argument("--out", default=None)
    ap.add_argument("--review", action="store_true", help="after the cutter, an LLM pass removes leftover false starts / restarts / duplicate takes (fails loudly if it can't)")
    ap.add_argument("--notes", default="", help="with --review: problems a reviewer found in the last render, fed to the LLM pass")
    ap.add_argument("--rotate", default="auto", help="auto (default), 0, 90, 180 or 270")
    ap.add_argument("--aspect", default=None, choices=["9:16", "16:9", "1:1"], help="output frame; default keeps the source frame. Other ratios are centre-cropped")
    a = ap.parse_args(argv)
    src = Path(a.video).resolve(); t0 = time.time()
    out = Path(a.out or f"/workspace/pipeline/out/longform/{dt.date.today()}_{src.stem.replace(' ', '_')}").resolve()
    work = out / "work"; out.mkdir(parents=True, exist_ok=True)
    print(f"[longform-edit] {src.name}: transcribing + analysing (a few minutes for long files)", flush=True)
    upright, rot = engine.oriented(src, work, a.rotate)
    if rot: print(f"[{Path(__file__).stem}] source was stored sideways; rotated {rot} degrees", flush=True)
    p = engine.prep(upright, work, asr=not a.review)
    if a.review: p["transcript"] = {"words": engine.accurate_words(upright, work, log=lambda m: print(m, flush=True))}
    words = p["transcript"]["words"]
    edit = engine.cut_plan(p, engine.LONG_CUT)
    if a.review: edit = engine.llm_review(edit, words, log=lambda m: print(m, flush=True), notes=a.notes)
    if a.review: edit = engine.refine_boundaries(edit, words, p["audio"]["path"] if isinstance(p["audio"], dict) else p["audio"], log=lambda m: print(m, flush=True))
    audio = p["audio"]["path"] if isinstance(p["audio"], dict) else p["audio"]
    edit = engine.trim_ending(edit, words, audio, log=lambda m: print(m, flush=True))
    (out / "edit.json").write_text(json.dumps(edit, indent=1))
    (out / "cuts.md").write_text(engine.cut_report(edit, words, src.name))
    (out / "edit.edl").write_text(edl(edit["keepRanges"], src.name))
    (out / "keep_ranges.csv").write_text("start_s,end_s\n" + "".join(f"{k['start']:.3f},{k['end']:.3f}\n" for k in edit["keepRanges"]))
    (out / "transcript.txt").write_text(timed_transcript(words))
    st = edit["stats"]
    print(f"[longform-edit] {len(edit['cuts'])} cuts: {st['sourceS']/60:.1f} min -> {st['outputS']/60:.1f} min", flush=True)
    summary = {"source": str(src), "sourceMin": round(st["sourceS"] / 60, 2), "outputMin": round(st["outputS"] / 60, 2),
               "cuts": len(edit["cuts"]), "byKind": {}, "review": bool(a.review)}
    for c in edit["cuts"]:
        summary["byKind"][c.get("kind", "?")] = summary["byKind"].get(c.get("kind", "?"), 0) + 1
    if not a.plan_only:
        print(f"[longform-edit] rendering {a.aspect or 'source-frame'} final", flush=True)
        # plain ffmpeg renderer: media-py's render mixes all audio in RAM (~10 GB for 24 min), too much for long-form here
        r = engine.render_plain(upright, edit["keepRanges"], out / "final.mp4", work, vertical=engine.is_vertical(upright), lufs=a.lufs, size=engine.SIZES[a.aspect] if a.aspect else None,
                                log=lambda m: print(m, flush=True))
        summary.update({"output": str(out / "final.mp4"), "loudness": r.get("loudness")})
        shutil.rmtree(work / "render", ignore_errors=True); shutil.rmtree(work / "segments", ignore_errors=True)
    summary["elapsedMin"] = round((time.time() - t0) / 60, 1)
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))

if __name__ == "__main__":
    main()
