#!/bin/bash
# usage: clip-finder/run.sh VIDEO [--n 6] [--no-hook-moves]      |  clip-finder/run.sh learn
if [ "$1" = "learn" ]; then shift; exec /workspace/pipeline/.venv/bin/python /workspace/pipeline/clip-finder/learn.py "$@"; fi
exec /workspace/pipeline/.venv/bin/python /workspace/pipeline/clip-finder/clip_finder.py "$@"
