#!/bin/bash
# usage: thumbnails/run.sh --text "BIG TEXT" --highlight "WORD" [--object-text "\$20K"] [--variants 3]
#        thumbnails/run.sh --spec concepts.json
#        thumbnails/run.sh library [VIDEO_OR_DIR ...]    (rebuild the hero-frame library)
if [ "$1" = "library" ]; then shift; exec /workspace/pipeline/.venv/bin/python /workspace/pipeline/thumbnails/build_library.py "$@"; fi
exec /workspace/pipeline/.venv/bin/python /workspace/pipeline/thumbnails/render_thumbs.py "$@"
