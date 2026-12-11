#!/bin/bash
# Scaffold an ads-reel HyperFrames project.   new_project.sh <slug> <cut.mp4> <words.json>
# Creates /workspace/edit-projects/<slug>-ads with assets/cam.mp4 (symlink), words.json, plan.json (starter), the engine and mix.
set -e; CUT=$(realpath "$2"); WJ=$(realpath "$3"); SK=$(cd "$(dirname "$0")/.." && pwd); P=/workspace/edit-projects/$1-ads
[ -e "$P" ] && { echo "$P already exists"; exit 1; }
source /workspace/pipeline/bin/hf-env 2>/dev/null || true
mkdir -p /workspace/edit-projects && cd /workspace/edit-projects && npx -y hyperframes@latest init "$1-ads" --non-interactive --example=blank --skill=general-video >/dev/null
mkdir -p "$P/assets/broll" && cd "$P"
ln -sf "$CUT" assets/cam.mp4; cp "$WJ" words.json
cp "$SK/engine/ads_engine.py" "$SK/scripts/mix.py" .; cp "$SK/templates/plan.json" plan.json
printf -- '---\nworkflow: general-video\naspect: "9:16"\n---\nAds reel (skill: ads-reel) for Chris West.\n' > BRIEF.md
echo "created $P. Edit plan.json, then: python3 ads_engine.py . && npx hyperframes lint && npx hyperframes snapshot --at 0.2,..."
