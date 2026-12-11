#!/usr/bin/env python3
"""Linux stand-ins for the Creator Skill Pack's Apple Vision helpers (Content Editor agent, 2026-10-22).
Same command line and same output format as the Swift originals, so the pack's scripts don't change:
  vision_faces.py face_boxes IMG...  -> "<file> x y w h" (px, top-left) for the largest face, or "<file> none"   (face_boxes.swift)
  vision_faces.py faces IMG...       -> JSON {path: {"w","h","faces": [[x,y,w,h] normalised, top-left]}}          (faces.swift)
  vision_faces.py gaze VIDEO         -> per frame "t midX midY height pitch yaw roll eyeOpen pupY" or "t none"    (gaze.swift)
Detection: OpenCV YuNet for boxes; MediaPipe FaceLandmarker (iris + head pose) for gaze. Approximates Vision; check the
first result on a new camera set-up and nudge --pupil / --eye-open in 01_split.py if needed."""
import json, math, os, sys
os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR"); os.environ.setdefault("GLOG_minloglevel", "2")
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
YUNET = os.path.join(HERE, "face_detection_yunet_2023mar.onnx")
LMK = os.path.join(HERE, "face_landmarker.task")

def detect(img):
    h, w = img.shape[:2]; s = min(1.0, 1280 / max(w, h))
    small = cv2.resize(img, (int(w * s), int(h * s))) if s < 1 else img
    d = cv2.FaceDetectorYN.create(YUNET, "", (small.shape[1], small.shape[0]), 0.6, 0.3, 5000)
    _, f = d.detect(small)
    return [] if f is None else [[v / s for v in r[:4]] for r in f]

def face_boxes(paths):
    for p in paths:
        img = cv2.imread(p)
        fs = detect(img) if img is not None else []
        if not fs: print(f"{p} none"); continue
        x, y, w, h = max(fs, key=lambda b: b[2] * b[3]); print(f"{p} {x:.0f} {y:.0f} {w:.0f} {h:.0f}")

def faces(paths):
    out = {}
    for p in paths:
        img = cv2.imread(p)
        if img is None: continue
        H, W = img.shape[:2]
        out[p] = {"w": W, "h": H, "faces": [[float(x / W), float(y / H), float(w / W), float(h / H)] for x, y, w, h in detect(img)]}
    print(json.dumps(out))

def gaze(video):
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    opt = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=LMK), running_mode=vision.RunningMode.VIDEO,
                                       num_faces=1, output_facial_transformation_matrixes=True)
    lm = vision.FaceLandmarker.create_from_options(opt)
    cap = cv2.VideoCapture(video); fps = cap.get(cv2.CAP_PROP_FPS) or 30; i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        t = i / fps; i += 1
        r = lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)), int(t * 1000))
        if not r.face_landmarks: print(f"{t:.2f} none"); continue
        P = np.array([[q.x, q.y] for q in r.face_landmarks[0]])
        xs, ys = P[:468, 0], P[:468, 1]
        def eye(c1, c2, top, bot, iris):
            ew = abs(P[c2, 0] - P[c1, 0]) or 1e-6; cy = (P[c1, 1] + P[c2, 1]) / 2
            return abs(P[bot, 1] - P[top, 1]) / ew, (cy - P[iris, 1]) / ew
        lo, lp = eye(33, 133, 159, 145, 468); ro, rp = eye(362, 263, 386, 374, 473)
        pitch = yaw = roll = 9.0
        if r.facial_transformation_matrixes:
            R = np.array(r.facial_transformation_matrixes[0])[:3, :3]
            pitch = math.atan2(R[2, 1], R[2, 2]); yaw = math.asin(max(-1, min(1, -R[2, 0]))); roll = math.atan2(R[1, 0], R[0, 0])
        print(f"{t:.2f} {(xs.min()+xs.max())/2:.3f} {(ys.min()+ys.max())/2:.3f} {ys.max()-ys.min():.3f} {pitch:.3f} {yaw:.3f} {roll:.3f} {(lo+ro)/2:.3f} {(lp+rp)/2:.3f}", flush=True)

if __name__ == "__main__":
    mode, args = sys.argv[1], sys.argv[2:]
    {"face_boxes": face_boxes, "faces": faces, "gaze": lambda a: gaze(a[0])}[mode](args)
