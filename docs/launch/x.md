# X (Twitter)

Post the GIF (docs/demo/demo.gif) with tweet 1. Thread of 4.

```
1/ Asked an AI if my Meshtastic node in Santiago reaches a friend 12 km away. It said "LoRa does 10 km, should be fine".
It doesn't: a ridge sits 157 m above the line.

So I built ridgehop: an MCP server that gives Claude real terrain + the ITM radio model. 🧵
```

```
2/ It answers with numbers:
• link_check → unreachable, −20 dB, ridge at 8.95 km
• suggest_repeater → hilltop at 1,314 m, +44 dB on both hops
• coverage → GeoJSON + PNG map of what a node covers, 10 km in ~1 s
```

```
3/ Same model as the Meshtastic Site Planner (matches SPLAT! within 0.2 dB), Copernicus 30 m terrain, every
Meshtastic region and preset from the firmware. Checked against the 331/254/166 km Meshtastic range records: all
three come out viable, as in reality.
```

```
4/ MIT, local, no API keys. 25+ good first issues (no RF needed) if you want to help:
https://github.com/Joaquincuevas/ridgehop
#Meshtastic #LoRa #MCP #opensource
```
