"""Build Chris's hero-frame library from his REAL videos (no generated faces, ever).
Samples frames, keeps sharp, well-lit, front-facing, big-face frames, and saves the best per video.

usage: build_library.py [VIDEO_OR_DIR ...]   (default: /workspace/media-scratch/ig + /workspace/pipeline/testdata)
Output: thumbnails/library/frames/*.jpg and thumbnails/library/index.json (score, face box, source, time)
"""
import json, subprocess, sys
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, "/workspace/pipeline/lib")
import engine

LIB = Path("/workspace/pipeline/thumbnails/library"); FR = LIB / "frames"; FR.mkdir(parents=True, exist_ok=True)
MODEL = str(Path.home() / ".cache/attentionos/face/face_detection_yunet_2023mar.onnx")
PER_VIDEO = 4

def frames(path, n=20, rot=0):
    """Sample frames with ffmpeg (respects phone rotation metadata, unlike raw OpenCV seeking)."""
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                               capture_output=True, text=True).stdout or 0)
    for i in range(n if dur > 0 else 0):
        t = dur * (i + 0.5) / n
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(path), "-frames:v", "1",
                            "-vf", "scale='min(1920,iw)':-2" + ("," + engine.ROT[rot] if rot else ""), "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        img = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR) if b else None
        if img is not None: yield t, img

def score(img, det):
    h, w = img.shape[:2]
    s = 640 / max(h, w); small = cv2.resize(img, (int(w * s), int(h * s)))
    det.setInputSize((small.shape[1], small.shape[0]))
    _, faces = det.detect(small)
    if faces is None or len(faces) != 1: return None
    f = faces[0]; x, y, fw, fh, conf = f[0] / s, f[1] / s, f[2] / s, f[3] / s, f[-1]
    if conf < 0.85: return None
    # landmarks: eyes (4..7), nose (8,9); frontal if nose sits between the eyes
    re_, le_, nose = f[4:6], f[6:8], f[8:10]
    frontal = 1 - min(1, abs((nose[0] - (re_[0] + le_[0]) / 2) / max(1, abs(le_[0] - re_[0]))) * 2)
    x0, y0 = max(0, int(x)), max(0, int(y))
    crop = cv2.cvtColor(img[y0:int(y + fh), x0:int(x + fw)], cv2.COLOR_BGR2GRAY)
    if crop.size == 0: return None
    sharp = min(1.0, cv2.Laplacian(crop, cv2.CV_64F).var() / 300)
    bright = 1 - abs(crop.mean() - 135) / 135
    size = min(1.0, (fw * fh) / (w * h) / 0.08)
    return {"score": round(0.35 * sharp + 0.25 * frontal + 0.2 * bright + 0.2 * size, 3),
            "face": [round(v) for v in (x, y, fw, fh)], "w": w, "h": h}

def main(args):
    srcs = []
    for a in (args or ["/workspace/media-scratch/ig", "/workspace/pipeline/testdata", "/workspace/pipeline/testdata/raw_hooks"]):
        p = Path(a); srcs += sorted(p.glob("*.mp4")) if p.is_dir() else [p]
    det = cv2.FaceDetectorYN.create(MODEL, "", (320, 320), 0.8)
    idx_p = LIB / "index.json"; idx = json.loads(idx_p.read_text()) if idx_p.exists() else []
    done = {e["source"] for e in idx}
    for v in srcs:
        if str(v) in done or "raw_reel_test" in v.name: continue
        cands = []
        rot = engine.detect_rotation(v)
        for t, img in frames(v, rot=rot):
            sc = score(img, det)
            if sc: cands.append((sc["score"], t, img, sc))
        cands.sort(key=lambda c: -c[0]); picked = []
        for sc, t, img, meta in cands:
            if all(abs(t - p) > 3 for p in picked):
                picked.append(t)
                name = f"{v.stem[:40].replace(' ', '_')}_{t:07.2f}.jpg"
                cv2.imwrite(str(FR / name), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
                idx.append({"file": str(FR / name), "source": str(v), "t": round(t, 2), **meta,
                            "orientation": "vertical" if meta["h"] > meta["w"] else "horizontal",
                            "clean": "/media-scratch/ig/" not in str(v)})  # posted reels carry burned-in captions
            if len(picked) >= PER_VIDEO: break
        print(v.name, len(picked), flush=True)
        idx_p.write_text(json.dumps(sorted(idx, key=lambda e: -e["score"]), indent=1))
    print("library:", len(idx), "frames")

if __name__ == "__main__":
    main(sys.argv[1:])
