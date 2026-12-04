# Contributing to lorascope

Thanks for helping! lorascope is small on purpose: an MCP server that answers "will this LoRa link reach?" with real
terrain and a real propagation model. Contributions that make those answers more correct, better sourced or easier
to use are the most welcome.

## Good places to start

- Issues labeled [`good first issue`](https://github.com/Joaquincuevas/lorascope/labels/good%20first%20issue): each
  one says where in the code to start.
- [`help wanted`](https://github.com/Joaquincuevas/lorascope/labels/help%20wanted): bigger pieces (multi-hop,
  clutter, calibration with real measurements).
- **Real-world measurements.** If you have two nodes with known positions and heights and their SNR/RSSI, open an
  issue with the numbers. Calibration data is the most valuable thing you can give this project.

## Setup

```bash
git clone https://github.com/Joaquincuevas/lorascope && cd lorascope
uv sync
uv run pytest                     # first run downloads ~80 MB of Copernicus terrain to ~/.cache/lorascope
uv run pytest -m "not network"    # offline subset
uv run ruff check . && uv run ruff format --check .
uv run python scripts/smoke_stdio.py   # starts the server with uvx and calls every tool over stdio
```

## Ground rules

- **Cite your sources.** Every radio value in `src/lorascope/presets.yaml` names where it comes from (firmware file,
  official docs, regional parameters). If you can't find a source, mark it `TODO` instead of guessing.
- **Don't break the model validation.** `tests/test_itm.py` compares lorascope against SPLAT! (the Meshtastic Site
  Planner engine) and the NTIA reference. If you touch `itm.py`, regenerate the reference with
  `uv run python tests/reference/make_reference.py` (needs git and a C++ compiler) and explain any change.
- **Tests that download terrain** must be marked `@pytest.mark.network`.
- **Never write to stdout** from library code: the MCP server talks JSON-RPC over stdio. Log to stderr.
- **No GPL code in the package.** SPLAT! is only compiled locally by the reference script.
- Keep tool outputs compact: an agent reads them, and big payloads cost tokens (large data goes to files).

## Pull requests

1. Open (or comment on) an issue first for anything non-trivial.
2. Use a branch, keep commits focused, and use [Conventional Commits](https://www.conventionalcommits.org/)
   (`feat:`, `fix:`, `docs:`, `test:`, `ci:`). Reference the issue with `Closes #N`.
3. CI must be green: ruff, pytest on Python 3.10–3.13 and the stdio smoke test.

## Reporting bugs

Use the bug template and include the tool call (points, preset, heights) and the output. For a wrong prediction,
include what you measured in the field: it is the most useful bug report there is.

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
