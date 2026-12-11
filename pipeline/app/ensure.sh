#!/bin/bash
# Idempotent health check for routines: rebuild the venv if a box restore dropped it, start the agent if it isn't running.
{ [ -x /workspace/pipeline/.venv/bin/python ] && [ -f ~/.cache/attentionos/face/face_detection_yunet_2023mar.onnx ]; } || /workspace/pipeline/setup.sh
/workspace/pipeline/bin/check-deps.sh   # import check (cv2, numpy, mediapipe, ...): repairs a venv before a job can hit it
pgrep -f "app/supervise.sh" >/dev/null && echo "Content Studio agent: running" || /workspace/pipeline/app/run.sh
