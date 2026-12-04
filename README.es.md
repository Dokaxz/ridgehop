# lorascope

[![CI](https://github.com/Joaquincuevas/lorascope/actions/workflows/ci.yml/badge.svg)](https://github.com/Joaquincuevas/lorascope/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/lorascope)](https://pypi.org/project/lorascope/)
[![Licencia: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10–3.13](https://img.shields.io/badge/python-3.10%E2%80%933.13-blue.svg)](pyproject.toml)

**Pregúntale a tu agente de IA si tu enlace LoRa / Meshtastic alcanza, y dónde poner el repetidor si no. Terreno real y modelo de propagación real, sin adivinar.**

lorascope es un servidor [MCP](https://modelcontextprotocol.io). Le da a Claude (o a cualquier cliente MCP) el terreno
de Copernicus GLO-30 (30 m) y el modelo de propagación Longley-Rice / ITM, con presets para todas las regiones y modem
presets de Meshtastic. Corre en tu computador: no hay backend ni API keys.

![lorascope respondiendo una pregunta de enlace](docs/demo/placeholder.svg)

<sub>Placeholder con salida real de las tools; el GIF de una sesión completa de Claude Code lo genera
[`docs/demo/make_demo.sh`](docs/demo/).</sub>

## Inicio rápido

```bash
git clone https://github.com/Joaquincuevas/lorascope && cd lorascope
claude mcp add lorascope -- uvx --from "$PWD" lorascope
claude "¿Un nodo Meshtastic en -33.4261,-70.6106 llega a -33.3497,-70.5178? Si no, ¿dónde pongo un repetidor?"
```

Requiere [uv](https://docs.astral.sh/uv/). Cuando lorascope esté en PyPI bastará con `uvx lorascope`, sin clonar.

## Tools

| Tool | Qué responde |
|---|---|
| `link_check(a, b, preset \| freq_mhz, tx_power_dbm, antenna_gain_a_dbi, antenna_gain_b_dbi, height_a_m, height_b_m)` | ¿A llega a B? Veredicto (`reachable` con margen ≥ 10 dB, `marginal` entre 0 y 10 dB, `unreachable`), margen, pérdida ITM, potencia recibida, despeje de la 1.ª zona de Fresnel y cada obstrucción. El preset da los valores por defecto y los parámetros explícitos lo sobrescriben. |
| `suggest_repeater(a, b, preset, search_radius_km?)` | Busca puntos altos alrededor del trayecto y ordena los sitios para repetidor por el salto más débil (A→R, R→B). |
| `coverage(point, radius_km, preset, height_m)` | Barrido radial con ITM: área por banda de margen, punto alcanzable más lejano, GeoJSON (un MultiPolygon por banda) y PNG transparente opcional. 10 km en ~1 s. |
| `elevation_profile(a, b, samples)` | Perfil de terreno entre dos puntos. |

**Presets:**
- `meshtastic/<REGIÓN>/<MODEM_PRESET>`: todas las regiones del firmware y todos los modem presets. **Chile usa la región `ANZ`**, por ejemplo `meshtastic/ANZ/LONG_FAST`.
- `lorawan/AU915/DR0`–`DR6` (TTN Chile usa AU915 FSB2).
- `meshcore/firmware_default`.

Cada valor cita su fuente en [`src/lorascope/presets.yaml`](src/lorascope/presets.yaml).

## Configuración

**Claude Code:** `claude mcp add lorascope -- uvx --from /ruta/a/lorascope lorascope` (o `uvx lorascope` cuando esté en PyPI).

**Claude Desktop** (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "lorascope": { "command": "uvx", "args": ["--from", "/ruta/a/lorascope", "lorascope"] }
  }
}
```

La primera consulta en una zona nueva descarga un tile de terreno de ~40 MB a `~/.cache/lorascope`.

## En qué se diferencia

- **[CORIOTLAB/LoRaScope](https://github.com/CORIOTLAB/LoRaScope)**: otro proyecto con un nombre parecido. Es hardware abierto para mapear cobertura LoRaWAN y medir calidad GNSS. lorascope es solo software: un servidor MCP que predice enlaces sobre terreno.
- **[LoRascope · Meshsight](https://github.com/fsaritome/LoRascope-Meshsight)**: también tiene un nombre parecido. Es una app web para planificar enlaces MeshCore/Meshtastic sobre un mapa. lorascope no tiene interfaz; lo usa un agente.
- **Frente al Site Planner de Meshtastic, CloudRF, SPLAT! y Radio Mobile:** lorascope usa el mismo modelo ITM que el Site Planner y SPLAT!, pero expuesto como tools para agentes, con búsqueda automática de repetidores y presets completos de Meshtastic. No reemplaza esas herramientas: sirve para obtener una respuesta verificada en medio de una conversación. La tabla comparativa completa está en el [README en inglés](README.md#how-it-differs).

## Precisión y limitaciones

- El motor ITM coincide con el de SPLAT! (el del Site Planner) y con la implementación de referencia de NTIA, con diferencias de hasta 0.01 dB en perfiles reales de Santiago ([método](tests/README.md)).
- Eso valida el modelo, no el terreno. GLO-30 es un modelo de superficie de 30 m y no modela edificios individuales, follaje ni interferencia.
- El umbral de 10 dB para `reachable` es una regla práctica, no una calibración ([#25](https://github.com/Joaquincuevas/lorascope/issues/25)).

Es una predicción: confírmala con una prueba de alcance.

## Atribución y licencias

- **Código de lorascope:** MIT.
- **Terreno:** Copernicus DEM GLO-30, *© DLR e.V. 2010-2014 y © Airbus Defence and Space GmbH 2014-2018, provisto bajo COPERNICUS por la Unión Europea y la ESA*.
- **Modelo:** ITM de NTIA/ITS, vía [itmlogic](https://github.com/edwardoughton/itmlogic) (MIT).

Detalle en [NOTICE](NOTICE).
