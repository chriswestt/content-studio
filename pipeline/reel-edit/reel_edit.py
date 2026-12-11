"""reel-edit: filmed reel in -> edited 9:16 reel out.
Cuts silences, retakes (last full take wins), "cut that" notes, restarts and fillers from the whisper
transcript, then renders 1080x1920 with face-tracked framing, bold burned-in captions, voice clean-up
and -14 LUFS loudness.

usage: reel_edit.py VIDEO [--captions bold-pop|clean|boxed|subtitle|none] [--lufs -14] [--no-cuts] [--out DIR]
"""
import argparse, datetime as dt, json, shutil, sys, time
from pathlib import Path
sys.path.insert(0, "/workspace/pipeline/lib")
import engine

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--captions", default="bold-pop")
    ap.add_argument("--lufs", type=float, default=-14.0); ap.add_argument("--no-cuts", action="store_true")
    ap.add_argument("--out", default=None)
    ap.add_argument("--aspect", default="9:16", choices=["9:16", "16:9", "1:1"], help="output frame (Content Studio choice)")
    ap.add_argument("--review", action="store_true", help="after the cutter, an LLM pass removes leftover false starts / restarts / duplicate takes (fails loudly if it can't)")
    ap.add_argument("--notes", default="", help="with --review: problems a reviewer found in the last render, fed to the LLM pass")
    ap.add_argument("--rotate", default="auto", help="auto (default), 0, 90, 180 or 270")
    a = ap.parse_args(argv)
    src = Path(a.video).resolve(); t0 = time.time()
    out = Path(a.out or f"/workspace/pipeline/out/reels/{dt.date.today()}_{src.stem}").resolve()
    work = out / "work"; out.mkdir(parents=True, exist_ok=True)
    print(f"[reel-edit] {src.name}: transcribing + analysing", flush=True)
    upright, rot = engine.oriented(src, work, a.rotate)
    if rot: print(f"[{Path(__file__).stem}] source was stored sideways; rotated {rot} degrees", flush=True)
    p = engine.prep(upright, work, asr=not (a.review and not a.no_cuts))
    if a.review and not a.no_cuts: p["transcript"] = {"words": engine.accurate_words(upright, work, log=lambda m: print(m, flush=True))}
    edit = engine.no_cuts(p) if a.no_cuts else engine.cut_plan(p, engine.REEL_CUT)
    if a.review and not a.no_cuts: edit = engine.llm_review(edit, p["transcript"]["words"], log=lambda m: print(m, flush=True), notes=a.notes)
    if a.review and not a.no_cuts: edit = engine.refine_boundaries(edit, p["transcript"]["words"], p["audio"]["path"] if isinstance(p["audio"], dict) else p["audio"], log=lambda m: print(m, flush=True))
    audio = p["audio"]["path"] if isinstance(p["audio"], dict) else p["audio"]
    edit = engine.trim_ending(edit, p["transcript"]["words"], audio, log=lambda m: print(m, flush=True))
    (out / "edit.json").write_text(json.dumps(edit, indent=1))
    (out / "cuts.md").write_text(engine.cut_report(edit, p["transcript"]["words"], src.name))
    (out / "transcript.txt").write_text(" ".join(w["text"] for w in p["transcript"]["words"]) + "\n")
    print(f"[reel-edit] {len(edit['cuts'])} cuts, {edit['stats']['removedS']:.1f}s removed; rendering", flush=True)
    r = engine.render(p, edit, out / "edited.mp4", work, vertical=True, captions=a.captions, loudness=a.lufs, size=engine.SIZES[a.aspect])
    summary = {"source": str(src), "output": str(out / "edited.mp4"), "sourceS": edit["stats"]["sourceS"],
               "outputS": r["durationS"], "cuts": len(edit["cuts"]), "review": bool(a.review), "loudness": r.get("loudness"),
               "captions": a.captions, "elapsedS": round(time.time() - t0, 1)}
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    shutil.rmtree(work / "render", ignore_errors=True)
    print(json.dumps(summary, indent=1))
    return out

if __name__ == "__main__":
    main()
