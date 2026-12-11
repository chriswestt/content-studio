#!/bin/bash
# usage: longform-edit/run.sh VIDEO [--lufs -14] [--plan-only]
exec /workspace/pipeline/.venv/bin/python /workspace/pipeline/longform-edit/longform_edit.py "$@"
