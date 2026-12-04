# r/ClaudeAI post

Check the sub's rules (it usually wants a flair such as "Built with Claude" / "MCP" and no pure promotion). Lead with
the problem and the GIF.

**Title**

```
I built an MCP server so Claude stops guessing radio range: real terrain + the ITM model for LoRa/Meshtastic links
```

**Body**

```markdown
Ask an LLM "will my LoRa radio reach that hill?" and you get folklore ("LoRa does ~10 km"). So I gave Claude a tool
instead: **ridgehop**, an MCP server with Copernicus 30 m terrain and the Longley-Rice / ITM propagation model.

[GIF: docs/demo/demo.gif]

In the demo Claude calls `link_check` (unreachable, −20 dB: a ridge 157 m above the line), then `suggest_repeater`
(a hilltop at 1,314 m with +44 dB on both hops), and answers in three lines. Every number comes from the tools.

Things I learned building it for agents:
- Keep tool outputs small: coverage GeoJSON is ~25k tokens, so it goes to a file and the tool returns the path.
- Return a one-line `summary` plus structured fields; the model quotes the summary and reasons over the fields.
- Validate the deterministic part hard: the model matches SPLAT! (the Meshtastic Site Planner engine) within 0.2 dB,
  and the three documented Meshtastic range records all come out viable.

Install: `claude mcp add ridgehop -- uvx ridgehop` (MIT, local, no keys).
Repo, with 25+ scoped good first issues if you want to contribute: https://github.com/Joaquincuevas/ridgehop
```
