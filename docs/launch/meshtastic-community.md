# Meshtastic forum / Discord

Post in the community's projects / show-and-tell space (check the current channel or category name and its rules).
Keep it short; link the repo.

## Forum post

**Title:** `lorascope: ask your AI agent whether a link will reach (real terrain + ITM, all Meshtastic presets)`

```markdown
Hi all! I've built lorascope, an open-source MCP server (MIT) that lets Claude and other AI agents answer link
questions with terrain and the ITM model instead of guessing ranges.

- Same ITM model as the Site Planner (SPLAT!); I validated it against SPLAT! and NTIA's reference code, within
  0.01 dB on real profiles.
- Copernicus GLO-30 terrain (30 m), cached locally, no API keys.
- Presets for every region and modem preset, taken from `RadioInterface.cpp` / `MeshRadio.h`; TX power defaults to
  `min(region limit, 22 dBm)`, like the firmware does on SX126x radios.
- Tools: `link_check`, `suggest_repeater` (ranks hilltops by the weaker hop) and `coverage` (GeoJSON + PNG).

It's not meant to replace the Site Planner: it's for asking mid-conversation, e.g. "which of these three rooftops
should host the router?".

Repo: https://github.com/Joaquincuevas/lorascope

I'm looking for range-test data (positions, heights, SNR) to calibrate it, and for corrections to the region and
preset values if I missed something. I've contributed to the firmware before, and I'm happy to upstream anything
useful (e.g. a Site Planner permalink export, issue #20).
```

## Discord (short)

```
Built an open-source MCP server so Claude/agents can check Meshtastic links over real terrain (ITM, same model as the Site Planner, validated vs SPLAT! within 0.01 dB). link_check · suggest_repeater · coverage, every region/modem preset from the firmware. MIT, local, no keys → https://github.com/Joaquincuevas/lorascope
Looking for range-test data (positions + heights + SNR) to calibrate it 🙏
```
