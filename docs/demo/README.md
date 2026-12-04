# Demo

The README GIF is a real Claude Code session that uses lorascope over MCP. Everything needed to re-record it lives
here.

## Regenerate

```bash
brew install vhs          # or see https://github.com/charmbracelet/vhs
claude                    # log in once, then exit
docs/demo/make_demo.sh    # from the repo root; writes docs/demo/demo.gif
```

`demo.tape` starts `claude` with [`mcp.json`](mcp.json) (lorascope from this checkout) and only the lorascope tools
pre-approved, types the prompt and records ~50 s. It runs a real session on your Claude account.

## Script (10 s cut)

1. **0–2 s:** the prompt: *"I have a Meshtastic node (Chile, ANZ, LONG_FAST) at -33.4261,-70.6106 with the antenna
   at 2 m. Does it reach -33.3497,-70.5178? If not, where should I put a repeater?"*
2. **2–5 s:** the `link_check` call → `unreachable: margin -20.1 dB (terrain blocks the line by 157 m at 8.95 km)`.
3. **5–8 s:** the `suggest_repeater` call → best site at 1314 m, weakest hop +44.3 dB.
4. **8–10 s:** Claude's one-line answer with the coordinates.

Speed up the waiting parts in post (e.g. `ffmpeg -i demo.gif -filter:v "setpts=0.3*PTS" demo-fast.gif`).

## Until the GIF exists

[`placeholder.svg`](placeholder.svg) and [`coverage-san-cristobal-10km.png`](coverage-san-cristobal-10km.png) are
real lorascope outputs (same numbers as `scripts/smoke_stdio.py`), not a mock-up of a Claude session.
