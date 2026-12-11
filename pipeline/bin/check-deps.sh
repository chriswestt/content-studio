#!/bin/bash
# Import check for every Python env the jobs use; repairs a broken env before a job runs (2026-10-24).
# Called by app/ensure.sh and once by app/supervise.sh at startup. Quiet when everything imports.
#   .venv        (3.13): clip-finder, reel-edit, longform-edit, box agent  -> rebuilt by setup.sh
#   .venv-vision (3.12): side_head.py, linux shims (swiftc face/gaze), pack python3 -> rebuilt here
P=/workspace/pipeline; V=$P/bin/linux-shims/.venv-vision; ok=1
MAIN="import cv2, numpy, PIL, rapidfuzz, fastapi, uvicorn, requests, rembg, attentionos_media"
VIS="import cv2, numpy, mediapipe, PIL, fontTools, soundfile, requests, scipy, playwright"
VIS_PKGS="opencv-python-headless numpy mediapipe pillow fonttools soundfile requests scipy playwright"
if ! $P/.venv/bin/python -c "$MAIN" 2>/dev/null; then
  echo "$(date '+%F %T') deps: pipeline .venv broken, running setup.sh"; $P/setup.sh || ok=0
fi
if ! $V/bin/python -c "$VIS" 2>/dev/null; then
  echo "$(date '+%F %T') deps: .venv-vision broken, reinstalling ($VIS_PKGS)"
  { [ -x $V/bin/python ] || uv venv -q --python 3.12 $V; } && uv pip install -q --python $V/bin/python $VIS_PKGS || ok=0
fi
$P/.venv/bin/python -c "$MAIN" 2>/dev/null && $V/bin/python -c "$VIS" 2>/dev/null || ok=0
[ -x "$HOME/.local/opt/node22/bin/node" ] || { echo "deps: Node 22 missing (~/.local/opt/node22), HyperFrames styles will fail"; ok=0; }
PARAKEET="$HOME/.cache/hyperframes/parakeet/parakeet-tdt-0.6b-v3-int8/encoder.int8.onnx"
if [ ! -s "$PARAKEET" ]; then
  echo "deps: Parakeet model missing (~/.cache/hyperframes/parakeet/). Installing (wiped by a box restore)."
  if [ -f /workspace/pipeline/bin/hf-env ]; then
    # hf-env pins HyperFrames 0.8.186 (NO_AUTO_INSTALL). Do not run a bare npx hyperframes here.
    ( set +u; source /workspace/pipeline/bin/hf-env && hyperframes models install parakeet ) || true
  fi
  if [ ! -s "$PARAKEET" ]; then
    echo "deps: Parakeet install failed. Side head / pack STT will fail with whisper_unavailable (stt.py falls back to ElevenLabs if a key is present)."
    echo "deps: fix: source /workspace/pipeline/bin/hf-env && hyperframes models install parakeet"
    ok=0
  fi
fi
[ $ok = 1 ] && echo "deps: ok" || { echo "deps: STILL BROKEN, see above"; exit 1; }
