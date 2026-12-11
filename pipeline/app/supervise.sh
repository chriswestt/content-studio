#!/bin/bash
# Keeps the Content Studio box agent running: restarts it within 5 s if it exits or crashes.
# (No cron/systemd on the box. A box restore/reboot kills this too: run app/run.sh again, or let a routine call app/ensure.sh.)
cd /workspace/pipeline/app
/workspace/pipeline/bin/check-deps.sh >> agent.log 2>&1   # repair missing Python modules before any job runs
while true; do
  /workspace/pipeline/.venv/bin/python /workspace/pipeline/app/box_agent.py >> agent.log 2>&1
  echo "$(date +%T) box agent exited ($?); restarting in 5 s" >> agent.log; sleep 5
done
