#!/bin/bash
# usage: youtube-package/run.sh "your idea"      |   youtube-package/run.sh ideas
# Output: /workspace/pipeline/out/youtube/<date>_<slug>/{package.md, research.md, outlier_thumbnails.jpg, thumbnails/}
set -euo pipefail
export PATH=/home/box/.local/bin:$PATH
LLM=/workspace/pipeline/bin/llm   # model fallback Claude Opus 4.7 -> Codex -> Grok; model used is logged to stderr
HERE=/workspace/pipeline/youtube-package; PY=/workspace/pipeline/.venv/bin/python
IDEA="${1:-ideas}"
SLUG=$(echo "$IDEA" | tr 'A-Z' 'a-z' | sed 's/[^a-z0-9]\+/-/g; s/^-//; s/-$//' | cut -c1-40)
OUT=${YTP_OUT:-/workspace/pipeline/out/youtube/$(date +%F)_$SLUG}; mkdir -p "$OUT"
if [ "$IDEA" = "ideas" ]; then
  Q=("how to start an AI business" "AI agency offer" "AI audit business breakdown" "quit 9 to 5 start business 2026")
  IDEAS="0. **5 video ideas first**: from the outliers and the three pillars, propose 5 ideas (title + one-line premise + which outliers prove demand). Pick the strongest and build the full package below for it."
else
  echo "[youtube-package] picking search queries for: $IDEA"
  QJ=$($LLM "Give 4 YouTube search queries (what a viewer would type) to find videos similar to this video idea for an AI-business / entrepreneurship audience: \"$IDEA\". Reply with ONLY a JSON array of 4 strings." 2>>"$OUT/llm.log" </dev/null | tr '\n' ' ' | grep -o '\[.*\]' | head -1)
  mapfile -t Q < <(echo "$QJ" | $PY -c 'import json,sys; [print(q) for q in json.load(sys.stdin)]')
  Q+=("$IDEA")
  IDEAS="The idea Chris brought: \"$IDEA\". Sharpen it if the outliers point to a stronger angle, but keep his idea."
fi
echo "[youtube-package] researching outliers: ${Q[*]}"
$PY $HERE/research.py --queries "${Q[@]}" --watchlist --out "$OUT"
BRIEF=$(sed -e "s#{RESEARCH_DIR}#$OUT#g" -e "s#{OUT_DIR}#$OUT#g" $HERE/SKILL.md | $PY -c "import sys; print(sys.stdin.read().replace('{IDEAS_BLOCK}', sys.argv[1]))" "$IDEAS")
echo "[youtube-package] writing the package (Opus 4.7, falls back to Codex, then Grok)"
printf "%s" "$BRIEF" | $LLM --tools write --cwd /workspace - > "$OUT/model.log" 2>>"$OUT/llm.log" || true
echo "[youtube-package] package written by $(grep -o 'model used: [a-z]*' "$OUT/llm.log" | tail -1 | cut -d' ' -f3)"
[ -s "$OUT/package.md" ] || { echo "[youtube-package] no model wrote package.md: $(tail -c 400 "$OUT/llm.log")"; exit 1; }
if [ -f "$OUT/thumbs.json" ]; then
  echo "[youtube-package] rendering thumbnail drafts"
  $PY /workspace/pipeline/thumbnails/render_thumbs.py --spec "$OUT/thumbs.json" --name "yt-$SLUG"
  rm -rf "$OUT/thumbnails"; cp -r "/workspace/pipeline/out/thumbnails/yt-$SLUG" "$OUT/thumbnails"
fi
echo "[youtube-package] done: $OUT/package.md"
