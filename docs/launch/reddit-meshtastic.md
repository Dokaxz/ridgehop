# r/meshtastic post

Check the subreddit rules on self-promotion before posting; post as yourself and stay in the comments.

**Title**

```
I made an open-source tool so Claude (or any AI agent) can tell you if your Meshtastic link will reach, using real terrain instead of guessing
```

**Flair:** Software / Project (whatever the sub uses).

**Body**

```markdown
Every time I asked an AI "will my node reach that hill?" it answered with something like "LoRa reaches 10 km".
That's not an answer; it depends on terrain. So I built **ridgehop**, an MCP server (the plug-in system Claude,
Cursor and others use) that gives the agent actual radio physics:

- **Terrain:** Copernicus GLO-30 (30 m, global), downloaded and cached locally.
- **Model:** ITM / Longley-Rice, the same model the Meshtastic Site Planner runs (through SPLAT!).
  I compiled SPLAT!'s ITM and NTIA's reference implementation and ridgehop matches both within 0.01 dB on real
  profiles.
- **Presets:** every Meshtastic region and modem preset, taken from the firmware (`meshtastic/ANZ/LONG_FAST`,
  `meshtastic/EU_868/MEDIUM_FAST`, …).

What the agent can do:
- `link_check`: reachable / marginal / unreachable, margin in dB, Fresnel clearance and where the hill is.
- `suggest_repeater`: when the link fails, search hilltops around the path and rank them by the weaker hop.
- `coverage`: radial sweep around a node → area per margin band as GeoJSON + PNG overlay (10 km in ~1 s).

Demo (real Claude Code session): https://github.com/Joaquincuevas/ridgehop#readme

Real example from Santiago, Chile: a node in Providencia to Lo Barnechea at 2 m is **unreachable, −20 dB** (a ridge
sticks out 157 m above the line at 8.95 km). `suggest_repeater` finds a site at 1,314 m where **both hops have
+44 dB**.

I also checked it against the three ground-to-ground records on Meshtastic's official Range Tests page (331, 254 and
166 km): it matches SPLAT! within 0.21 dB on each, and all three come out viable, as they were in the field.

It's free, MIT, runs on your machine and needs no API keys:
https://github.com/Joaquincuevas/ridgehop

What I'd love from this sub:
1. **Field data.** If you have two nodes with known positions and antenna heights and their SNR/RSSI, I want to
   compare predictions against reality and calibrate the thresholds.
2. **Presets.** Did I get your region right? Everything is cited in `presets.yaml`.

Limitations, honestly: GLO-30 is a 30 m surface model (no individual buildings or foliage loss), one repeater at a
time for now, and the 10 dB "reachable" threshold is a rule of thumb until it's calibrated.
```
