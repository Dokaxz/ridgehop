# Demo

`demo.gif` (README) shows a **real** Claude Code session that uses ridgehop over MCP, replayed at reading speed.

## How it's made

```bash
brew install vhs                  # https://github.com/charmbracelet/vhs
docs/demo/make_demo.sh            # from the repo root
docs/demo/make_demo.sh --replay-only   # re-record the GIF from the existing session.jsonl
```

1. `make_demo.sh` runs `claude -p` (non-interactive, so there's no folder-trust prompt) with
   [`mcp.json`](mcp.json): ridgehop from this checkout, only ridgehop's tools pre-approved. It keeps the prompt, the
   ridgehop tool calls and results, and Claude's final answer in [`session.jsonl`](session.jsonl). No paths or
   account data are kept. This step uses your Claude account.
2. [`render_session.py`](render_session.py) replays that log with short pauses, and [`demo.tape`](demo.tape) records
   it with VHS. The GIF is ~20 s, while the live session takes ~25 s, mostly model latency.

Every number in the GIF is in `session.jsonl`, exactly as the tools returned it.

## The prompt

> I have a Meshtastic node in Chile (preset meshtastic/ANZ/LONG_FAST) at -33.4261,-70.6106 with the antenna at 2 m.
> Does it reach -33.3497,-70.5178? If not, where should I put a repeater? Answer in English, in 3 short lines.

Claude calls `link_check` (unreachable, −20.1 dB: a ridge 157 m above the line) and then `suggest_repeater` (a site at
1,314 m with +44.3 dB on the weaker hop).

[`coverage-san-cristobal-10km.png`](coverage-san-cristobal-10km.png) is a `coverage` PNG overlay (San Cristóbal
summit, 10 m mast, 10 km).
