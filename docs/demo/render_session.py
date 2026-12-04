"""Replays a recorded Claude Code session (stream-json, see make_demo.sh) as a compact terminal transcript.

Only the prompt, the ridgehop tool calls, their summaries and the final answer are shown. Usage:
    python docs/demo/render_session.py docs/demo/session.jsonl [--fast]
"""

import json
import re
import sys
import textwrap
import time

DIM, BOLD, BLUE, GREEN, RED, YELLOW, RESET = (f"\033[{c}m" for c in ("2", "1", "94", "92", "91", "93", "0"))
WIDTH = 104


def pause(s: float) -> None:
    if "--fast" not in sys.argv:
        time.sleep(s)


def typed(text: str, delay: float = 0.012) -> None:
    for ch in text:
        sys.stdout.write(ch)
        sys.stdout.flush()
        pause(delay)
    print()


def args(inp: dict) -> str:
    a, b = inp.get("a"), inp.get("b")
    parts = []
    if a and b:
        parts.append(f"{a['lat']},{a['lon']} → {b['lat']},{b['lon']}")
    if inp.get("preset"):
        parts.append(inp["preset"])
    return ", ".join(parts)


def main(path: str) -> None:
    events = [json.loads(line) for line in open(path)]
    prompt = next(e["prompt"] for e in events if e["type"] == "prompt")
    print(f"{DIM}Claude Code + ridgehop MCP · real session, replayed from docs/demo/session.jsonl{RESET}\n")
    sys.stdout.write(f"{BLUE}> {RESET}")
    typed(textwrap.fill(prompt, WIDTH, subsequent_indent="  "))
    print()
    pause(0.8)
    for e in events:
        if e["type"] == "tool_use":
            name = e["name"].removeprefix("mcp__ridgehop__")
            print(f"{GREEN}●{RESET} {BOLD}ridgehop · {name}{RESET}{DIM}({args(e['input'])}){RESET}")
            pause(1.2)
        elif e["type"] == "tool_result":
            summary = e["summary"]
            color = RED if summary.startswith("unreachable") else GREEN
            for i, line in enumerate(textwrap.wrap(summary, WIDTH - 4)):
                print(f"  {DIM}⎿{RESET}  {color}{line}{RESET}" if i == 0 else f"     {color}{line}{RESET}")
            print()
            pause(1.2)
        elif e["type"] == "answer":
            for para in e["text"].split("\n"):
                para = re.sub(r"\*\*(.+?)\*\*", rf"{BOLD}{YELLOW}\1{RESET}", para.strip())
                if para:
                    print(textwrap.fill(para, WIDTH))
                    pause(0.6)


if __name__ == "__main__":
    main(sys.argv[1])
