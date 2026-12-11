#!/usr/bin/env python3
"""Ruthless ad cut: keep only the chosen takes, then remove every pause, breath and filler inside them.

    ads_cut.py RAW_OR_ORIENTED.mp4 WORDS.json KEEP.json OUT_DIR [--pad 0.04] [--gap 0.12] [--db -36]

WORDS.json : raw word timings ([{text,start,end}] / {"words": [...]} / [[s,e,w]]) e.g. reel-edit work/transcript.json
             or the pack's el_words.json.
KEEP.json  : {"keep": [[first_word_index, last_word_index], ...], "drop_words": [indices of fillers to cut]}
             Ranges are word indices into WORDS (inclusive). Pick the LAST complete take of every line.
Inside every kept range, silencedetect (DB, GAP) finds real pauses/breaths (word edges from local transcription are
loose) and cuts them down to PAD each side. Fillers (um, uh, erm, like-as-filler) listed in drop_words are cut too.
Writes OUT_DIR/cut.mp4 (1080x1920 30 fps, yuv420p, AAC 48k) and OUT_DIR/segments.json (kept source ranges).
Vertical sources are scaled; 16:9 sources are centre-cropped to 9:16 (pass a different crop with --crop W:H:X:Y)."""
import argparse, json, re, subprocess, sys
from pathlib import Path

def words(p):
    J = json.load(open(p)); J = J.get("words", J) if isinstance(J, dict) else J
    out = []
    for w in J:
        if isinstance(w, dict):
            if w.get("type") in ("spacing", "audio_event"): continue
            out.append((float(w.get("start", w.get("s"))), float(w.get("end", w.get("e"))), str(w.get("text", w.get("w", "")))))
        elif isinstance(w[0], str): out.append((float(w[1]), float(w[2]), w[0]))
        else: out.append((float(w[0]), float(w[1]), str(w[2])))
    return out

def silences(src, db, gap):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-vn", "-af", f"silencedetect=noise={db}dB:d={gap}", "-f", "null", "-"], capture_output=True, text=True).stderr
    S = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]; E = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    return list(zip(S, E + [1e9] * (len(S) - len(E))))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("words"); ap.add_argument("keep"); ap.add_argument("out")
    ap.add_argument("--pad", type=float, default=0.04); ap.add_argument("--gap", type=float, default=0.12); ap.add_argument("--db", type=float, default=-36)
    ap.add_argument("--crop", default=""); a = ap.parse_args()
    W = words(a.words); K = json.load(open(a.keep)); drop = set(K.get("drop_words", []))
    sil = silences(a.src, a.db, a.gap)
    segs = []
    for i0, i1 in K["keep"]:
        idx = [i for i in range(i0, i1 + 1) if i not in drop]
        # contiguous runs (a dropped filler splits the range)
        runs, cur = [], [idx[0]]
        for i in idx[1:]:
            if i == cur[-1] + 1: cur.append(i)
            else: runs.append(cur); cur = [i]
        runs.append(cur)
        for r in runs:
            s, e = W[r[0]][0], W[r[-1]][1]
            # trim leading/trailing silence of the run, then punch out inner silences
            for ss, se in sil:
                if ss <= s + 0.02 < se: s = max(s, se - a.pad)
                if ss < e - 0.02 <= se: e = min(e, ss + a.pad)
            pieces, t = [], s
            for ss, se in sil:
                if ss > t and se < e: pieces.append([t, ss + a.pad]); t = se - a.pad
            pieces.append([t, e])
            segs += [p for p in pieces if p[1] - p[0] > 0.08]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", a.src], capture_output=True, text=True).stdout)["streams"][0]
    w, h = pr["width"], pr["height"]
    if a.crop: vf = f"crop={a.crop},scale=1080:1920"
    elif h >= w: vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
    else: cw = int(h * 9 / 16) // 2 * 2; vf = f"crop={cw}:{h}:{(w - cw) // 2}:0,scale=1080:1920"
    fc = "".join(f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0, e - s - 0.008):.3f}:d=0.008[a{i}];" for i, (s, e) in enumerate(segs))
    fc += "".join(f"[v{i}][a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[vc][ac];[vc]{vf},fps=30,format=yuv420p[vo]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-filter_complex", fc, "-map", "[vo]", "-map", "[ac]", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-color_range", "tv", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", str(out / "cut.mp4")], check=True)
    json.dump({"source": a.src, "segments": [[round(s, 3), round(e, 3)] for s, e in segs]}, open(out / "segments.json", "w"), indent=0)
    tot = sum(e - s for s, e in segs)
    print(f"cut.mp4: {len(segs)} pieces, {tot:.2f}s kept of {sum(W[j][1] - W[i][0] for i, j in K['keep']):.2f}s in the chosen takes")

if __name__ == "__main__":
    main()
