# lorascope

**¿Alcanza? Pregúntale a tu agente si tu radio alcanza.**
*Will it reach? Terrain-aware LoRa link planning for AI agents.*

Un servidor [MCP](https://modelcontextprotocol.io) que le da a Claude (o a cualquier agente) física de radio de verdad: terreno real de **Copernicus GLO-30** (30 m) y el modelo de propagación **Longley-Rice / ITM**, con presets de Meshtastic, MeshCore y LoRaWAN. Responde "¿mi radio alcanza de A a B?" con un número, no con un "LoRa llega 10 km" de memoria.

Todo corre local: no hay backend ni API keys. Los tiles de terreno se descargan del bucket público de AWS y quedan en caché.

> *"Tengo un Heltec en la cumbre del San Cristóbal a 10 m. ¿Llega a la cumbre del Manquehue?"*
> → `link_budget` → **reachable: margen +43.7 dB (línea de vista libre; Fresnel despejado al 308 %).**
>
> *"¿Y desde Providencia al pueblo de Lo Barnechea, con antenas a 2 m?"*
> → **unreachable: margen −20.0 dB (el terreno bloquea 157 m sobre la línea a 8.95 km de A).**

## Tools

| Tool | Qué hace |
|---|---|
| `elevation_profile(a, b, samples=100)` | Perfil de terreno A→B: distancia, elevaciones y punto más alto |
| `link_budget(a, b, preset, height_a_m, height_b_m)` | Pérdida ITM, potencia recibida, margen sobre la sensibilidad, despeje de la 1.ª zona de Fresnel, obstrucción principal (km y altura) y veredicto `reachable` / `marginal` / `unreachable` |

`a` y `b` son `{"lat": ..., "lon": ...}` en WGS84.

**Presets** (`src/lorascope/presets.yaml`; cada valor lleva su fuente y lo que no la tiene está marcado `TODO`):
- `meshtastic_longfast`
- `meshtastic_mediumfast`
- `meshcore_default`
- `lorawan_au915_sf10`

**Veredicto:**
- `reachable`: margen ≥ 10 dB.
- `marginal`: entre 0 y 10 dB.
- `unreachable`: margen < 0 dB.

Los supuestos se devuelven en cada respuesta (`assumptions`).

## Instalación

Requiere [uv](https://docs.astral.sh/uv/). Desde un clon del repo:

```bash
uvx --from /ruta/a/lorascope lorascope      # levanta el servidor por stdio
```

**Claude Desktop** (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "lorascope": {
      "command": "uvx",
      "args": ["--from", "/ruta/a/lorascope", "lorascope"]
    }
  }
}
```

**Claude Code:**

```bash
claude mcp add lorascope -- uvx --from /ruta/a/lorascope lorascope
```

La primera consulta en una zona nueva descarga un tile de ~40 MB (1°×1°) a `~/.cache/lorascope` (se puede cambiar con `LORASCOPE_CACHE`).

## Precisión

El motor ITM coincide con el del [Site Planner de Meshtastic](https://github.com/meshtastic/meshtastic-site-planner) (SPLAT!) y con la implementación de referencia de NTIA, con diferencias de ±0.01 dB sobre perfiles reales de Santiago. El método y los límites están en [`tests/README.md`](tests/README.md) y la decisión técnica en [`docs/decisions.md`](docs/decisions.md).

Es una predicción, no una garantía. GLO-30 es un modelo de superficie (incluye techos y árboles con resolución de 30 m) y no modela interferencia. Usa el margen como guía y verifica en terreno.

## Desarrollo

```bash
uv sync
uv run pytest
uv run python scripts/smoke_stdio.py
```

## Atribución y licencias

- **Código de lorascope:** MIT ([`LICENSE`](LICENSE)).
- **Terreno:** Copernicus DEM GLO-30. *© DLR e.V. 2010-2014 y © Airbus Defence and Space GmbH 2014-2018, provisto bajo COPERNICUS por la Unión Europea y la ESA; todos los derechos reservados.* Se lee desde [AWS Open Data](https://registry.opendata.aws/copernicus-dem/); lorascope no redistribuye datos de terreno.
- **Modelo:** Irregular Terrain Model (Longley-Rice) de NTIA/ITS. La [implementación de referencia de NTIA](https://github.com/NTIA/itm) es obra del Gobierno de EE.UU. (sin copyright en EE.UU., con licencia mundial libre de regalías); lorascope la usa solo para validar en los tests. En tiempo de ejecución usa el port en Python [itmlogic](https://github.com/edwardoughton/itmlogic) (MIT).
- **SPLAT!** (GPL) se compila solo localmente en `tests/reference/` para comparar; no se distribuye.

Detalle completo en [`NOTICE`](NOTICE).
