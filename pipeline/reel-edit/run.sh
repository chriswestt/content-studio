#!/bin/bash
# usage: reel-edit/run.sh VIDEO [--captions bold-pop|clean|boxed|none] [--lufs -14] [--no-cuts]
exec /workspace/pipeline/.venv/bin/python /workspace/pipeline/reel-edit/reel_edit.py "$@"
