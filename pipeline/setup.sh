#!/bin/bash
# Rebuild the pipeline's Python env (box restores drop /workspace/pipeline/.venv and ~/.cache/attentionos). ~2 min.
set -e; cd /workspace/pipeline
uv venv -q --python 3.13 .venv
uv pip install -q --python .venv/bin/python -e "/workspace/AttentionOS/media-py[asr,vision]" "rembg[cpu]" pillow yt-dlp \
  opencv-python-headless rapidfuzz fastapi uvicorn python-multipart requests numpy
echo '{"names":["face-yunet","whisper-base.en","font-montserrat"]}' | .venv/bin/attentionos-media models download >/dev/null
echo "pipeline venv + models ready"
