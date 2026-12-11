#!/bin/bash
# Pull real IG reel performance (read-only) into the knowledge base. usage: run.sh [max_reels_to_refresh_insights]
exec python3 "$(dirname "$0")/perf_log.py" "$@"
