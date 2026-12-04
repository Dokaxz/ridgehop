#!/usr/bin/env bash
# Regenerates docs/demo/demo.gif. Needs: vhs (brew install vhs), uv, and Claude Code logged in (`claude`).
# The recording drives a real Claude Code session, so it uses your Claude account.
set -euo pipefail
cd "$(dirname "$0")/../.."
for bin in vhs uv claude; do
  command -v "$bin" >/dev/null || { echo "missing: $bin" >&2; exit 1; }
done
uv run python -c "from lorascope import terrain; terrain.elevation(-33.4, -70.6)"  # warm the terrain cache
vhs docs/demo/demo.tape
echo "wrote docs/demo/demo.gif"
