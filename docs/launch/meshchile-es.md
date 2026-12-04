# MeshChile (español), lo primero que se publica

**Dónde:** el canal de proyectos, herramientas o anuncios que liste https://links.meshchile.cl. No pude abrirlo
(error de certificado desde aquí), así que elige el canal tú y revisa sus reglas antes de publicar.

**Por qué primero:** es la comunidad local (según meshchile.cl: ~600 nodos Meshtastic y ~30 MeshCore, y simulacros
de emergencia sin MQTT desde abril de 2026; verifícalo antes de citar las cifras). Los ejemplos del proyecto son de
Santiago, y ellos tienen justo los datos que faltan para calibrar: pares de nodos conocidos con su SNR.

## Mensaje (Telegram / WhatsApp / Discord)

```
Hola MeshChile 👋 Soy Joaquín (Ingeniería UAndes). Hice ridgehop, una herramienta open source (MIT) para planificar enlaces Meshtastic/MeshCore sobre terreno real, pensada para usarse desde Claude u otros agentes de IA (es un servidor MCP).

Le preguntas "¿mi nodo en Providencia llega a Lo Barnechea? Si no, ¿dónde pongo un repetidor?" y te responde con números:
• link_check: no llega, margen −20 dB; un cerro tapa la línea por 157 m a 8,95 km.
• suggest_repeater: el mejor sitio está a 1.314 m, con +44 dB en ambos saltos.
• coverage: mapa de cobertura de un nodo (GeoJSON + PNG), 10 km en ~1 s.

Por dentro usa el terreno Copernicus de 30 m y el modelo Longley-Rice/ITM, el mismo del Site Planner de Meshtastic (coincide con SPLAT! dentro de 0,2 dB). Trae todos los presets del firmware; para Chile es meshtastic/ANZ/LONG_FAST. También lo probé con los tres récords oficiales de alcance de Meshtastic (331, 254 y 166 km): los tres salen viables, igual que en la realidad.

🎥 Demo: https://github.com/Joaquincuevas/ridgehop#readme
💻 Repo: https://github.com/Joaquincuevas/ridgehop

Les pido una mano: si tienen pares de nodos con ubicación, altura de antena y SNR/RSSI medidos (los logs de "neighbor info" sirven), me ayudarían mucho a calibrarlo con datos chilenos. Y si alguien está planificando repetidores para los simulacros de emergencia, feliz de correrle los análisis.
```

## Versión corta (si el canal pide mensajes breves)

```
Hice ridgehop (open source, MIT): un servidor MCP para que Claude/agentes de IA digan si un enlace Meshtastic llega, usando terreno real (Copernicus 30 m) + ITM, el mismo modelo del Site Planner. También sugiere dónde poner repetidores. Ejemplos en Santiago y presets ANZ incluidos → https://github.com/Joaquincuevas/ridgehop
Busco mediciones reales de SNR entre nodos para calibrarlo 🙏
```
