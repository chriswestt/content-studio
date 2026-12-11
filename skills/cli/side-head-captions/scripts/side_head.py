#!/usr/bin/env python3
"""Side head captions: one small white word at a time (seamless swaps, no animation), in the blank space beside the speaker's head.
Chris West / AIOB custom style (Content Editor agent, 2026-10-22). Run with `source /workspace/pipeline/bin/hf-env` first.

  side_head.py CUT.mp4 OUT.mp4 [--aspect keep|9:16|1:1|16:9] [--words words.json] [--case lower|as-is] [--debug DIR]

CUT.mp4 is an already-cut video (reel-edit --captions none, or longform-edit). Steps:
 1. optional reframe to the aspect (crop around the face, never letterbox)
 2. word-timed transcript (stt.py: local Parakeet through HyperFrames, or ElevenLabs if the profile says so)
 3. face track (OpenCV YuNet, the Linux face shim) at ~10 fps + shot cuts (frame difference)
 4. segments = shots, split again when the head moves a lot; per segment: head box = union of faces, expanded for
    hat/hair and shoulders; pick the side with the most room; spot = eye level, nudged to the plainest patch nearby
 5. one ASS event per word (appears instantly with the word, off at the next; no animation), one size per clip, centred
    on a held anchor that only glides when the head really moves; burned with libass; yuv420p, audio copied
Working files (words.json, side_head.ass, placements.json = segment boxes + chosen spots) go in --work, never beside OUT."""
import argparse, json, os, re, shutil, subprocess, sys
from pathlib import Path
os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, "/workspace/pipeline/bin/linux-shims")
sys.path.insert(0, "/workspace/pipeline/lib")
# Chris's brand font (2026-10-22, Side head only: an exception to the pack-fonts rule). Bold (75) matches the stroke of his
# reference (side-head-ref.png); --weight Medium is the lighter option. Fallback: the pack default sans.
BRAND_FONTS = Path("/workspace/knowledge/businesses/aiob/brand/fonts")
WEIGHTS = {"Medium": ("NeueHaasDisplay-Medium.ttf", 0), "Bold": ("NeueHaasDisplay-Bold.ttf", -1)}
FONT_NAME = "Neue Haas Grotesk Display Pro"
FALLBACK = ("/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf", "Nimbus Sans", -1)

def run(cmd): subprocess.run(cmd, check=True)

def probe(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                        "-of", "json", str(f)], capture_output=True, text=True).stdout
    j = json.loads(o); s = j["streams"][0]; n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d), float(j["format"]["duration"])

# ---------- face track ----------
YUNET = "/workspace/pipeline/bin/linux-shims/face_detection_yunet_2023mar.onnx"
_det = {}
def detect_scored(img):
    """YuNet (same model as the Linux face shim) with scores: [(x, y, w, h, score)] in frame px"""
    h, w = img.shape[:2]; s = min(1.0, 960 / max(w, h)); size = (int(w * s), int(h * s))
    if size not in _det: _det[size] = cv2.FaceDetectorYN.create(YUNET, "", size, 0.6, 0.3, 5000)
    _, f = _det[size].detect(cv2.resize(img, size) if s < 1 else img)
    return [] if f is None else [(r[0] / s, r[1] / s, r[2] / s, r[3] / s, float(r[14])) for r in f]

def pick(fs, prev):
    """the speaker's face: best score, kept near the last one (hands and logos can score as faces)"""
    if not fs: return None
    def cost(f):
        c = -f[4] - 0.002 * f[2]  # confident and big
        if prev: c += abs((f[0] + f[2] / 2) - (prev[0] + prev[2] / 2)) / max(prev[2], 1) + abs(f[1] - prev[1]) / max(prev[3], 1)
        return c
    b = min(fs, key=cost); return b[:4]

def track(video, step_s=0.1):
    cap = cv2.VideoCapture(str(video)); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    every = max(1, round(fps * step_s)); i = 0; faces = []; diffs = []; prev = None; cands = []
    while True:
        ok, fr = cap.read()
        if not ok: break
        t = i / fps
        g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (64, 112)).astype(np.float32)
        if prev is not None: diffs.append((t, float(np.mean(np.abs(g - prev)))))
        prev = g
        if i % every == 0:
            cands.append((t, detect_scored(fr)))
        i += 1
    # Two passes (2026-12-03): a plant leaf scored 0.76-0.81 as a "face" and, being bigger than the real face (0.93), the tracker
    # locked onto it in 1202215155-0987, putting the captions top-centre. Only accept candidates close to the clip's usual best score.
    bests = sorted(max((f[4] for f in fs), default=0.0) for _, fs in cands if fs)
    thr = 0.92 * bests[len(bests) // 2] if bests else 0.0
    for t, fs in cands:
        last = next((f for _, f in reversed(faces) if f), None)
        faces.append((t, pick([f for f in fs if f[4] >= thr], last)))
    return faces, diffs, fps

def cuts_from(diffs):
    if not diffs: return []
    v = np.array([d for _, d in diffs]); out = []
    for i, (t, d) in enumerate(diffs):  # a cut = a spike well above the local motion level
        loc = float(np.median(v[max(0, i - 15):i + 16]))
        if d > max(7.0, 3.5 * loc) and d >= v[max(0, i - 2):i + 3].max() and (not out or t - out[-1] > 0.4): out.append(t)
    return out

def expand(b, W, H):
    """face box -> head box (hat/hair/ears) and shoulder box"""
    x, y, w, h = b
    head = (x - 0.2 * w, y - 0.7 * h, x + 1.2 * w, y + 1.2 * h)  # hair/hat above, ears + hair at the sides
    body = (x - 1.3 * w, y + 1.1 * h, x + 2.3 * w, H)
    return head, body

def segments(faces, cut_ts, dur, W, H):
    bounds = sorted(set([0.0] + [c for c in cut_ts if 0.2 < c < dur - 0.2] + [dur]))
    segs = []
    for a, b in zip(bounds, bounds[1:]):
        fs = [(t, f) for t, f in faces if a <= t < b and f is not None]
        cur = [a, []]
        for t, f in fs:  # split when the head moves a lot inside a shot
            if cur[1]:
                g0 = cur[1][0][1]; ax = g0[0] + g0[2] / 2; aw = g0[2]  # compare with where the head was when this spot was set
                if abs(f[0] + f[2] / 2 - ax) > 0.06 * W or abs(f[2] - aw) > 0.2 * aw:
                    if t - cur[0] > 0.6: segs.append((cur[0], t, cur[1])); cur = [t, []]
            cur[1].append((t, f))
        segs.append((cur[0], b, cur[1]))
    return segs

def lock_side(faces, W, H, size, safe):
    """ONE side for the whole clip (2026-10-22, Chris): the side with the most blank room beside the head across every
    sampled frame. Score = 25th-percentile room (so a side that gets squeezed often loses), ties -> the median."""
    L, T, R, B, R_hi, y_ui = safe; gap = 0.35 * size; rooms = {"left": [], "right": []}
    for _, f in faces:
        if not f: continue
        head, _ = expand(f, W, H); eye = f[1] + 0.42 * f[3]; r_edge = R_hi if eye < y_ui - size else R
        rooms["left"].append(head[0] - gap - L); rooms["right"].append(r_edge - (head[2] + gap))
    if not rooms["left"]: return "left", {}
    sc = {k: (float(np.percentile(v, 25)), float(np.median(v))) for k, v in rooms.items()}
    return max(sc, key=sc.get), {k: [round(x) for x in v] for k, v in sc.items()}

def busy_map(frame):
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    e = cv2.Canny(g, 60, 160).astype(np.float32) / 255
    return cv2.blur(e, (41, 41)), g

def place(seg_faces, frame, W, H, size, safe, last_box, prev_spot, side):
    """returns (cx, cy, side, maxw, headbox, bodybox)"""
    fs = [f for _, f in seg_faces]
    if fs:
        boxes = [expand(f, W, H) for f in fs]
        head = (min(b[0][0] for b in boxes), min(b[0][1] for b in boxes), max(b[0][2] for b in boxes), max(b[0][3] for b in boxes))
        body = (min(b[1][0] for b in boxes), min(b[1][1] for b in boxes), max(b[1][2] for b in boxes), H)
        eye = float(np.median([f[1] + 0.42 * f[3] for f in fs]))
    elif last_box:
        head, body, eye = last_box
    else:
        head, body, eye = (W * 0.35, H * 0.25, W * 0.65, H * 0.55), (W * 0.2, H * 0.55, W * 0.8, H), H * 0.42
    L, T, R, B, R_hi, y_ui = safe; gap = 0.35 * size
    if eye < y_ui - size: R = R_hi  # the IG like/comment column only covers the lower half: more room at eye level
    # side is locked for the whole clip (lock_side); only the spot inside that side moves with the head
    x0, x1 = (L, head[0] - gap) if side == "left" else (head[2] + gap, R)
    # vertical: eye level, kept above the shoulders and inside the safe area; then the plainest patch near it
    ymax = min(B, body[1] - gap) - size * 0.6; ymin = T + size * 0.6
    if R == R_hi and R_hi != safe[2]: ymax = min(ymax, y_ui - size)
    cy0 = min(max(eye, ymin), ymax) if ymax > ymin else (T + B) / 2
    cx = (x0 + x1) / 2; best = (cx, cy0)
    if frame is not None and x1 - x0 > size:
        bm, g = busy_map(frame); bs = 1e9
        for dy in np.linspace(-0.07 * H, 0.07 * H, 9):
            cy = cy0 + dy
            if not (ymin <= cy <= ymax): continue
            for fx in (0.35, 0.5, 0.65):
                c = x0 + (x1 - x0) * fx
                ya, yb = int(max(0, cy - size)), int(min(H, cy + size)); xa, xb = int(max(0, c - 1.5 * size)), int(min(W, c + 1.5 * size))
                lum = float(g[ya:yb, xa:xb].mean()) / 255  # white text: prefer plain AND not-too-bright patches (sky, white walls)
                s = float(bm[ya:yb, xa:xb].mean()) + 0.6 * abs(dy) / H + 0.15 * abs(fx - 0.5) + 0.5 * max(0.0, lum - 0.7)
                if s < bs: bs, best = s, (c, cy)
    if prev_spot and prev_spot[2] == side and abs(prev_spot[0] - best[0]) < 0.05 * W and abs(prev_spot[1] - best[1]) < 0.04 * H:
        best = prev_spot[:2]  # no jitter for small changes
    other = (head[2] + gap, R) if side == "left" else (L, head[0] - gap)
    return best[0], best[1], side, (x0, x1), other, head, body, eye

# ---------- words ----------
def words_of(video, words_json, case):
    if words_json and Path(words_json).exists(): J = json.load(open(words_json))
    else:
        from stt import transcribe
        J = transcribe(str(video))
        if words_json: json.dump(J, open(words_json, "w"), indent=1)
    out = []
    for w in J["words"]:
        if w.get("type", "word") != "word": continue
        t = re.sub(r"[^\w'’$%&+-]", "", w["text"]).strip("-")
        if not t: continue
        # Keep proper casing for acronyms and product names even when --case lower (2026-12-03).
        canon = {"ai": "AI", "chatgpt": "ChatGPT", "grokbot": "GrokBot", "n8n": "n8n", "dm": "DM",
                 "aiob": "AIOB", "claude": "Claude", "gpt": "GPT", "youtube": "YouTube", "instagram": "Instagram"}
        key = re.sub(r"[^a-z0-9]", "", t.lower())
        if key in canon:
            t = canon[key]
        elif case == "lower" and not (t.isupper() and len(t) > 1) and not re.fullmatch(r"I('[a-z]+)?", t):
            t = t.lower()
        out.append({"text": t, "start": float(w["start"]), "end": float(w["end"])})
    return out

def ass_time(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--aspect", default="keep", choices=["keep", "9:16", "1:1", "16:9"])
    ap.add_argument("--words"); ap.add_argument("--case", default="lower", choices=["lower", "as-is"])
    ap.add_argument("--lead", type=float, default=0.03, help="seconds the word pops on before it is spoken")
    ap.add_argument("--size", type=float, default=0.058, help="font px as a fraction of the frame's short side (ref: ~4%% cap height)")
    ap.add_argument("--debug", help="folder for check frames with boxes drawn")
    ap.add_argument("--weight", default="Bold", choices=list(WEIGHTS), help="Neue Haas Grotesk Display Pro weight")
    ap.add_argument("--work", help="working folder (default /workspace/edit-work/side-head/<out stem>)")
    a = ap.parse_args(); src = Path(a.video).resolve(); out = Path(a.out).resolve(); out.parent.mkdir(parents=True, exist_ok=True)
    work = Path(a.work or f"/workspace/edit-work/side-head/{re.sub(r'[^A-Za-z0-9]+', '-', out.stem).strip('-').lower()}"); work.mkdir(parents=True, exist_ok=True)
    W, H, fps, dur = probe(src)
    ff, bold = WEIGHTS[a.weight]; FONT = str(BRAND_FONTS / ff); fname = FONT_NAME
    if not os.path.exists(FONT): FONT, fname, bold = FALLBACK; print(f"[side-head] brand font missing, using {fname}", flush=True)
    fdir = work / "fonts"; shutil.rmtree(fdir, ignore_errors=True); fdir.mkdir(parents=True)  # only the chosen weight, so libass can't pick another
    os.symlink(FONT, fdir / Path(FONT).name)

    # 1. reframe (crop around the face) when another aspect is asked for
    if a.aspect != "keep":
        tw, th = {"9:16": (1080, 1920), "1:1": (1080, 1080), "16:9": (1920, 1080)}[a.aspect]
        if abs(W / H - tw / th) > 0.01:
            faces, _, _ = track(src, 0.5); fx = [f[0] + f[2] / 2 for _, f in faces if f]; fy = [f[1] + f[3] / 2 for _, f in faces if f]
            cx = float(np.median(fx)) if fx else W / 2; cy = float(np.median(fy)) if fy else H * 0.4
            s = max(tw / W, th / H); cw, ch = tw / s, th / s
            x = int(min(max(cx - cw / 2, 0), W - cw)); y = int(min(max(cy - ch * 0.42, 0), H - ch))
            rf = work / "reframed.mp4"
            run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", f"crop={int(cw)}:{int(ch)}:{x}:{y},scale={tw}:{th}:flags=lanczos,format=yuv420p",
                 "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-c:a", "copy", str(rf)])
            src = rf; W, H, fps, dur = probe(src)

    # 2. words
    words = words_of(src, a.words or str(work / "words.json"), a.case)
    if not words: sys.exit("no words in the transcript")
    import engine as _eng
    words = _eng.clamp_caption_words(words, src, dur=dur, log=lambda m: print(m, flush=True))
    # 3. faces + cuts
    faces, diffs, _ = track(src)
    cut_ts = cuts_from(diffs)
    size = round(a.size * min(W, H))
    vert = H > W
    # safe area: IG UI on vertical (right column of buttons, bottom caption/username, top bar); light margins otherwise
    # (left, top, right, bottom, right edge above y_ui, y_ui)
    safe = (0.06 * W, 0.12 * H, 0.84 * W, 0.70 * H, 0.93 * W, 0.50 * H) if vert else (0.05 * W, 0.08 * H, 0.95 * W, 0.85 * H, 0.95 * W, H)
    side, side_scores = lock_side(faces, W, H, size, safe)
    print(f"[side-head] side locked for the whole clip: {side} (room p25/median px: {side_scores})", flush=True)
    segs = segments(faces, cut_ts, dur, W, H)
    cap = cv2.VideoCapture(str(src)); spots = []; last = None; prev = None
    for s0, s1, sf in segs:
        cap.set(cv2.CAP_PROP_POS_MSEC, (s0 + s1) / 2 * 1000); ok, fr = cap.read()
        cx, cy, side, (x0, x1), other, head, body, eye = place(sf, fr if ok else None, W, H, size, safe, last, prev, side)
        last = (head, body, eye); prev = (cx, cy, side)
        spots.append({"start": s0, "end": s1, "faces": len(sf), "side": side, "x": round(cx), "y": round(cy), "room": [round(x0), round(x1)], "other": [round(v) for v in other],
                      "head": [round(v) for v in head], "body": [round(v) for v in body]})

    # 4. ASS
    try:
        from PIL import ImageFont
        pf = ImageFont.truetype(FONT, size)
        tw_of = lambda t: pf.getlength(t)
    except Exception:
        tw_of = lambda t: 0.6 * size * len(t)
    # Seamless (Chris, 2026-10-22 v3): no pop/scale/slide; each word appears instantly in the SAME spot. One size per clip,
    # every word centred on a fixed anchor (\an5, so word width can't shift it), and the anchor is held: it only moves
    # when the head really moves (the old anchor no longer fits the gap or is far off), and then glides over 0.4 s.
    widths = sorted(tw_of(w["text"]) for w in words)
    wide = widths[min(len(widths) - 1, int(0.95 * len(widths)))]  # size for the 95th-percentile word; rarer longer words shrink alone
    gap_min = min(sp["room"][1] - sp["room"][0] for sp in spots)
    fs_clip = int(max(size * 0.6, min(size, size * gap_min / max(wide, 1))))
    half_clip = wide * fs_clip / size / 2
    anchors, cur = [], None
    for sp in spots:
        rm = sp["room"]; lo, hi = rm[0] + half_clip, rm[1] - half_clip
        want = (min(max(sp["x"], lo), hi) if lo <= hi else (rm[0] + rm[1]) / 2, sp["y"])
        if cur is None: cur = want
        elif not (lo <= cur[0] <= hi) or abs(cur[0] - want[0]) > 0.12 * W or abs(cur[1] - want[1]) > 0.08 * H:
            cur = want  # the head really moved: take the new spot (glides, see below)
        anchors.append(cur)
    ev = []; last_pos = None
    for i, w in enumerate(words):
        t0 = max(0, w["start"] - a.lead)
        if i + 1 < len(words):
            nxt = words[i + 1]["start"] - a.lead
            t1 = min(nxt, w["end"] + 0.5) if nxt - w["end"] > 0.5 else nxt
        else:
            # Last word already clamped to speech + END_PAD; do not hold it to the video duration.
            t1 = min(dur, w["end"])
        t1 = max(t1, t0 + 0.12)
        for k, sp in enumerate(spots):  # a word that crosses a cut gets split at the cut
            a0, a1 = max(t0, sp["start"]), min(t1, sp["end"])
            if a1 - a0 < 0.02: continue
            x, y = anchors[k]; rm = sp["room"]; tw = tw_of(w["text"])
            fit = 2 * min(x - rm[0], rm[1] - x)  # width available centred on the anchor, so the word never moves
            fs = fs_clip if tw * fs_clip / size <= fit else max(int(size * fit / tw), int(size * 0.45))  # only an outlier shrinks
            half = tw * fs / size / 2
            if x - half < rm[0] or x + half > rm[1]: x = min(max(x, rm[0] + half), rm[1] - half)  # outlier only: keep it inside the gap
            if last_pos and (abs(last_pos[0] - x) > 1 or abs(last_pos[1] - y) > 1) and (x, y) == tuple(anchors[k]):
                mv = lambda dx, dy: f"\\move({last_pos[0] + dx:.0f},{last_pos[1] + dy:.0f},{x + dx:.0f},{y + dy:.0f},0,400)"  # gentle glide to a new anchor
            else:
                mv = lambda dx, dy: f"\\pos({x + dx:.0f},{y + dy:.0f})"
            ev.append(f"Dialogue: 0,{ass_time(a0)},{ass_time(a1)},Shadow,,0,0,0,,{{\\an5{mv(size*0.04, size*0.06)}\\fs{fs}}}{w['text']}")
            ev.append(f"Dialogue: 1,{ass_time(a0)},{ass_time(a1)},Word,,0,0,0,,{{\\an5{mv(0, 0)}\\fs{fs}}}{w['text']}")
            if (x, y) == tuple(anchors[k]): last_pos = (x, y)
            sp.setdefault("words", []).append({"t": round(a0, 2), "text": w["text"], "x": round(x), "y": round(y), "w": round(2 * half), "fs": fs})
    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Word,{fname},{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,{bold},0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Shadow,{fname},{size},&H9A000000,&H9A000000,&H00000000,&H00000000,{bold},0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(e.replace(",Shadow,,0,0,0,,{", ",Shadow,,0,0,0,,{\\blur6") for e in ev) + "\n"
    assf = work / "side_head.ass"; assf.write_text(ass)
    json.dump({"video": str(src), "W": W, "H": H, "size": size, "safe": safe, "side": side, "side_room": side_scores, "font": FONT, "cuts": cut_ts, "segments": spots}, open(work / "placements.json", "w"), indent=1)

    # 5. burn
    esc = lambda p: str(p).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", f"subtitles='{esc(assf)}':fontsdir='{esc(fdir)}',format=yuv420p",
         "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-color_range", "tv", "-r", f"{fps:.3f}",
         "-c:a", "copy", "-movflags", "+faststart", str(out)])

    # 6. check frames: one per segment at its first word, boxes drawn (for eyes, not a gate)
    if a.debug:
        d = Path(a.debug); d.mkdir(parents=True, exist_ok=True)
        c2 = cv2.VideoCapture(str(out)); bad = 0
        for k, sp in enumerate(spots):
            for j, wd in enumerate(sp.get("words", [])):
                c2.set(cv2.CAP_PROP_POS_MSEC, (wd["t"] + 0.12) * 1000); ok, fr = c2.read()
                if not ok: continue
                tb = (wd["x"] - wd["w"] / 2, wd["y"] - wd["fs"] * 0.5, wd["x"] + wd["w"] / 2, wd["y"] + wd["fs"] * 0.5)
                f = pick(detect_scored(fr), None); hb = expand(f, W, H)[0] if f else None  # live head box (face + hair/hat)
                over = hb is not None and not (tb[2] < hb[0] or tb[0] > hb[2] or tb[3] < hb[1] or tb[1] > hb[3])
                clip = tb[0] < 0 or tb[2] > W or tb[1] < 0 or tb[3] > H
                if over or clip: bad += 1; print(f"[side-head] check: '{wd['text']}' at {wd['t']}s {'overlaps the head' if over else 'clips the frame'}")
                if f: cv2.rectangle(fr, (int(f[0]), int(f[1])), (int(f[0] + f[2]), int(f[1] + f[3])), (0, 0, 255), 3)
                if hb: cv2.rectangle(fr, (int(hb[0]), int(hb[1])), (int(hb[2]), int(hb[3])), (0, 200, 255), 2)
                cv2.rectangle(fr, tuple(int(v) for v in tb[:2]), tuple(int(v) for v in tb[2:]), (0, 255, 0) if not (over or clip) else (255, 0, 255), 2)
                if j == 0 or over or clip: cv2.imwrite(str(d / f"seg{k:02d}_{wd['t']:06.2f}.jpg"), cv2.resize(fr, (W // 3, H // 3)))
        print(f"[side-head] check frames in {d}: {bad} overlap/clip flags")
    print(f"[side-head] {len(words)} words, {len(spots)} placements, {len(cut_ts)} cuts -> {out}")

if __name__ == "__main__":
    main()
