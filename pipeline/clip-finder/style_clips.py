#!/usr/bin/env python3
"""style_clips: give clip-finder's clips a real edit in a Creator Skill Pack style (Content Editor, 2026-10-22).
Each clip's hook + content stay as clip-finder chose them; pack-edit (Claude Code headless, HyperFrames) adds the edit
(captions, motion graphics, layout modes) and normalises to -14 LUFS.

usage: style_clips.py JOB_OUT_DIR [--style business-short-form-reels] [--n 0] [--only clip04] [--dest DIR]
Input per clip: JOB_OUT_DIR/work/<clip>_raw.mp4 (the hook-first cut before captions). Output: JOB_OUT_DIR/styled/<clip>/."""
import argparse, json, subprocess, sys
from pathlib import Path

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("job"); ap.add_argument("--style", default="side-head-captions")  # public copy default: one of our own styles
    ap.add_argument("--n", type=int, default=0, help="edit the N best-scored clips (0 = all, default)"); ap.add_argument("--only", default="")
    ap.add_argument("--aspect", default="9:16", help="output aspect ratio, passed to pack-edit")
    ap.add_argument("--dest", default="", help="output root (default JOB_OUT_DIR/styled)")
    a = ap.parse_args(); job = Path(a.job).resolve()
    raws = sorted((job / "work").glob("clip*_raw.mp4"))
    picks = json.loads((job / "picks.json").read_text()) if (job / "picks.json").exists() else []
    meta = {i + 1: c for i, c in enumerate(picks if isinstance(picks, list) else [])}   # clipNN = NN-th pick
    items = []
    for r in raws:
        name = r.name[:-len("_raw.mp4")]; k = int(name[4:6]) if name[4:6].isdigit() else 0; c = meta.get(k, {})
        items.append((-(c.get("score") or 0), k, name, r, c))
    items.sort()
    if a.only: items = [x for x in items if x[2].startswith(a.only)]
    elif a.n: items = items[: a.n]
    if not items: sys.exit("no clips to style (expected work/clip*_raw.mp4 from clip-finder)")
    fails = 0
    for _, k, name, raw, c in items:
        out = (Path(a.dest) if a.dest else job / "styled") / name
        hook = c.get("hook_line")
        notes = "; ".join(x for x in [f'hook line: "{hook}"' if hook else "", f'post caption idea: "{c.get("caption")}"' if c.get("caption") else ""] if x)
        print(f"[style-clips] {name} -> {a.style}", flush=True)
        cmd = ["/workspace/pipeline/pack-edit/run.sh", str(raw), "--style", a.style, "--aspect", a.aspect, "--clip", "--out", str(out),
               "--title", (c.get("title") or name[7:].replace("-", " ")).strip()[:60]] + (["--notes", notes] if notes else [])
        fails += subprocess.run(cmd).returncode != 0
    print(f"[style-clips] done: {len(items) - fails} edited, {fails} failed", flush=True)
    sys.exit(1 if fails == len(items) else 0)

if __name__ == "__main__":
    main()
