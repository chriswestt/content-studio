#!/bin/bash
# Restart the box agent (to load a new server.py) only once no Content Studio job is running. Gives up after 8 h.
cd /workspace/pipeline/app
for i in $(seq 1 480); do
  busy=$(/workspace/pipeline/.venv/bin/python - <<'P'
import json,glob
n=0
for f in glob.glob('jobs/*.json'):
    try: j=json.load(open(f))
    except Exception: n+=1; continue
    if j.get('status') in ('running','queued','pending','fetching'): n+=1
    elif j.get('pushing'): n+=1  # results still uploading (box_agent sets 'pushing' from 2026-10-22; older agents don't)
print(n)
P
)
  procs=$(pgrep -f "pack_edit|reel_edit|clip_finder|style_clips|side_head|longform_edit|bin/llm" | wc -l)
  if [ "$busy" = "0" ] && [ "$procs" = "0" ]; then echo "$(date +%H:%M) idle -> restarting box agent"; ./run.sh; exit 0; fi
  sleep 60
done
echo "$(date +%H:%M) gave up (still busy after 8 h)"
