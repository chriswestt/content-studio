#!/bin/bash
# (Re)start Content Studio's box agent under the supervisor loop. Web app: https://content-studio.YOUR_SUBDOMAIN.workers.dev
# Login password: ~/.secrets/content_app_password (the Worker stores only its SHA-256).
cd /workspace/pipeline/app
[ -x /workspace/pipeline/.venv/bin/python ] || { echo "venv missing: run /workspace/pipeline/setup.sh first"; exit 1; }
pkill -f "app/supervise.sh" 2>/dev/null; pkill -f "app/box_agent.py" 2>/dev/null; sleep 1
setsid nohup /workspace/pipeline/app/supervise.sh >/dev/null 2>&1 < /dev/null &
echo "Content Studio: https://content-studio.YOUR_SUBDOMAIN.workers.dev  (supervisor pid $!)"
