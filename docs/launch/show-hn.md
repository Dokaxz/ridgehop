# Show HN

**Title** (≤ 80 chars):

```
Show HN: Lorascope – ask your AI agent if your LoRa radio link will reach
```

**URL:** https://github.com/Joaquincuevas/lorascope

**First comment** (post it right after submitting):

```
Hi HN, I'm Joaquín, a CS student in Santiago, Chile who builds ESP32/LoRa gear.

The problem: mesh radio users (Meshtastic, MeshCore, LoRaWAN) constantly ask "will node A reach B?", and LLMs
answer with folklore ("LoRa does 10 km"). The real answer depends on terrain, so I wrote an MCP server that gives the
agent a deterministic answer instead:

- Terrain: Copernicus GLO-30 (30 m DSM), fetched from the AWS Open Data bucket and cached.
- Propagation: Longley-Rice / ITM. I use the pure-Python itmlogic port, run with SPLAT!'s conventions; to check it,
  I compiled SPLAT!'s point_to_point_ITM (what the Meshtastic Site Planner runs) and NTIA's reference C++ and fed all
  three the same profiles: they agree within 0.01 dB on real Santiago links and within 0.42 dB on 60 synthetic ones.
- Radio presets: every Meshtastic region and modem preset, read from the firmware source. Sensitivity comes from
  Semtech's formula with a 6.5 dB noise figure, which reproduces Meshtastic's published link-budget table row for row.

Tools: link_check (verdict, margin, Fresnel clearance, obstructions), suggest_repeater (grid of hilltops around the
path, ranked by the weaker hop) and coverage (radial ITM sweep → GeoJSON + PNG; 10 km in about a second because ITM
calls take ~0.1 ms).

Example: Providencia → Lo Barnechea in Santiago is unreachable at −20 dB because a ridge sits 157 m above the line;
the suggested repeater at 1,314 m gives +44 dB on both hops.

Limitations: 30 m surface model (no per-building or foliage loss), one repeater at a time, and the 10 dB "reachable"
threshold isn't calibrated against field data yet. That's the thing I'd most like help with: if you have range tests
with positions, heights and SNR, I'd love to compare.

MIT, runs locally, no API keys.
```

Notes: post on a weekday morning US Eastern; answer every technical question; don't ask for upvotes anywhere.
