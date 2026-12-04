#!/usr/bin/env bash
# Regenerates docs/demo/demo.gif in two steps:
#   1. runs a real, non-interactive Claude Code session that uses ridgehop over MCP and keeps the prompt, the
#      ridgehop tool calls/results and the final answer in docs/demo/session.jsonl (uses your Claude account);
#   2. VHS records a paced replay of that session (render_session.py), so the GIF is short and readable.
# Needs: vhs (brew install vhs), uv, Claude Code logged in. Pass --replay-only to skip step 1.
set -euo pipefail
cd "$(dirname "$0")/../.."
for bin in vhs uv claude; do
  command -v "$bin" >/dev/null || { echo "missing: $bin" >&2; exit 1; }
done
PROMPT="I have a Meshtastic node in Chile (preset meshtastic/ANZ/LONG_FAST) at -33.4261,-70.6106 with the antenna at 2 m. Does it reach -33.3497,-70.5178? If not, where should I put a repeater? Answer in English, in 3 short lines."

if [[ "${1:-}" != "--replay-only" ]]; then
  uv run python -c "from ridgehop import terrain; terrain.elevation(-33.4, -70.6)"  # warm the terrain cache
  claude -p "$PROMPT" --mcp-config docs/demo/mcp.json --strict-mcp-config --allowedTools 'mcp__ridgehop__*' \
    --output-format stream-json --verbose \
  | PROMPT="$PROMPT" uv run python -c '
import json, os, sys
print(json.dumps({"type": "prompt", "prompt": os.environ["PROMPT"]}))
calls = {}
for line in sys.stdin:
    m = json.loads(line)
    if m["type"] == "assistant":
        for c in m["message"]["content"]:
            if c["type"] == "tool_use" and c["name"].startswith("mcp__ridgehop__"):
                calls[c["id"]] = c["name"]
                print(json.dumps({"type": "tool_use", "name": c["name"], "input": c["input"]}))
    elif m["type"] == "user":
        for c in m["message"]["content"]:
            if c.get("type") == "tool_result" and c["tool_use_id"] in calls:
                text = c["content"][0]["text"] if isinstance(c["content"], list) else c["content"]
                print(json.dumps({"type": "tool_result", "name": calls[c["tool_use_id"]],
                                  "summary": json.loads(text).get("summary", ""), "result": json.loads(text)}))
    elif m["type"] == "result":
        print(json.dumps({"type": "answer", "text": m["result"]}))
' > docs/demo/session.jsonl
fi
uv run python docs/demo/render_session.py docs/demo/session.jsonl --fast >/dev/null  # sanity check
vhs docs/demo/demo.tape
echo "wrote docs/demo/demo.gif ($(ffprobe -v error -show_entries format=duration -of csv=p=0 docs/demo/demo.gif) s)"
