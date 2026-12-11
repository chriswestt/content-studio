#!/usr/bin/env bash
set -euo pipefail
set +x
export CLOUDFLARE_API_TOKEN="$(cat "$HOME/.secrets/cloudflare_api_token")"
if [[ -f "$HOME/.secrets/twenty_api_key" ]]; then
  export TWENTY_API_KEY="$(cat "$HOME/.secrets/twenty_api_key")"
fi
cd /workspace/projects/aiob-os-content
exec node --import tsx scripts/content-strategist-pull.ts "$@"
