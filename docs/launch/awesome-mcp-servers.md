# PR to punkpeye/awesome-mcp-servers

**Requirement (their CONTRIBUTING.md):** the PR must include a backlink to the Glama listing. ridgehop's README
already has a "Try it on Glama" section with the badge; claim the server on Glama first so the badge resolves.

**Section:** `### 🗺️ Location Services` (no LoRa/Meshtastic server is listed yet; keep the section's order).

## Line to add

```markdown
- [Joaquincuevas/ridgehop](https://github.com/Joaquincuevas/ridgehop) [![Joaquincuevas/ridgehop MCP server](https://glama.ai/mcp/servers/Joaquincuevas/ridgehop/badges/score.svg)](https://glama.ai/mcp/servers/Joaquincuevas/ridgehop) 🐍 🏠 🍎 🪟 🐧 - Will your LoRa/Meshtastic link reach? Link checks, repeater site search and coverage maps over real terrain (Copernicus GLO-30) with the ITM/Longley-Rice model; presets for every Meshtastic region and modem preset.
```

## PR title

```
Add ridgehop (LoRa / Meshtastic link planning over real terrain)
```

## PR body

```markdown
Adds [ridgehop](https://github.com/Joaquincuevas/ridgehop) to **Location Services**.

ridgehop is a local (stdio) Python MCP server that answers "will this LoRa / Meshtastic radio reach from A to B?"
with real terrain (Copernicus GLO-30) and the ITM / Longley-Rice propagation model. Tools: `link_check`,
`suggest_repeater`, `coverage` (GeoJSON + PNG) and `elevation_profile`. No API keys.

Validated against Meshtastic's documented range records (docs/accuracy.md); demo GIF in the README.

Glama listing backlink: https://glama.ai/mcp/servers/Joaquincuevas/ridgehop (linked from the README, section
"Try it on Glama").
```

## Commands

```bash
gh repo fork punkpeye/awesome-mcp-servers --clone && cd awesome-mcp-servers
git switch -c add-ridgehop
# paste the line in the Location Services section, then:
git commit -am "Add ridgehop (LoRa / Meshtastic link planning)"
git push -u origin add-ridgehop
gh pr create --repo punkpeye/awesome-mcp-servers --title "Add ridgehop (LoRa / Meshtastic link planning over real terrain)" --body-file ../pr-body.md
```
