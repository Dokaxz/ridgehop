# Post de LinkedIn (español)

```
Les pregunté a varios modelos de IA si mi radio LoRa en Providencia llegaba a Lo Barnechea. Todos me dijeron algo como "LoRa alcanza unos 10 km". La respuesta real es que no: hay un cerro 157 m por encima de la línea.

Así que construí lorascope, un servidor MCP open source que le da a Claude (y a cualquier agente) física de radio de verdad:

📡 Terreno real: Copernicus GLO-30 (30 m, todo el planeta), descargado y cacheado en local.
📐 Modelo Longley-Rice / ITM, el mismo que usa el Site Planner de Meshtastic. Lo validé contra SPLAT! y contra la implementación de referencia de NTIA: diferencias de 0.01 dB en perfiles reales de Santiago.
📻 Presets de todas las regiones y modos de Meshtastic, sacados del firmware (Chile usa la región ANZ).

Qué puede hacer el agente:
• link_check: ¿llega? margen en dB, zona de Fresnel y dónde está la obstrucción.
• suggest_repeater: si no llega, busca cerros alrededor del trayecto y los ordena por el salto más débil. En el caso de Providencia → Lo Barnechea encuentra un sitio a 1.314 m con +44 dB en ambos saltos.
• coverage: mapa de cobertura en GeoJSON y PNG (10 km en ~1 segundo).

Lo más interesante de construirlo fue validar: compilé SPLAT! y el código de NTIA solo para comparar, y escribí un test que verifica que mi fórmula de sensibilidad reproduce la tabla oficial de link budget de Meshtastic.

Es MIT, corre en tu computador y no necesita API keys. Si tienes nodos Meshtastic o LoRaWAN y mediciones de SNR entre ellos, me ayudarías mucho a calibrarlo.

👉 https://github.com/Joaquincuevas/lorascope

#Meshtastic #LoRa #IoT #IA #OpenSource #Chile #UAndes
```
