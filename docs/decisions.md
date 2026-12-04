# Decisiones

## D1. Motor ITM: itmlogic (Python puro), validado contra NTIA y SPLAT! — 2026-11-28

**Contexto.** lorascope necesita Longley-Rice/ITM en modo punto a punto, instalable con `uvx` sin compilador.

**Opciones evaluadas**

| Opción | Licencia | Instalación | Resultado |
|---|---|---|---|
| [itmlogic](https://github.com/edwardoughton/itmlogic) 1.2 (PyPI, 2025-03-17) | MIT | wheel puro, solo depende de numpy | ✅ coincide con las dos referencias (abajo) |
| [NTIA/itm](https://github.com/NTIA/itm) C++ vía ctypes | Dominio público (EE.UU.) + licencia mundial libre de regalías | exige compilar: wheels por SO o compilador en la máquina del usuario | ✅ referencia oficial; compila con un parche de 1 línea (`#include "..\include\itm.h"` usa backslash) |
| SPLAT! `itwom3.0.cpp` (lo que usa el Site Planner de Meshtastic) | GPL-2 | compilar | ✅ como oráculo de pruebas; ❌ para distribuir (GPL) |

**Validación (scripts en `tests/reference/`)**

1. Ejemplo oficial de NTIA (`cmd_examples/i_p2ptls.txt` + `pfl.txt`, 3.5 GHz): NTIA da 114.54 dB (su salida publicada dice 114.5); itmlogic da **114.54 dB**.
2. 40 perfiles sintéticos a 915 MHz (2–60 km, cerros de 0–900 m): |itmlogic − NTIA| ≤ **0.52 dB**.
3. 60 perfiles sintéticos, con `lorascope.itm` replicando las convenciones de SPLAT! (`zsys` = elevación media, `mdvar=12`, `avar(tiempo, 0, situación)`): |lorascope − SPLAT!| ≤ **0.42 dB**, cubriendo línea de vista, uno y dos horizontes, difracción y troposcatter.
4. Perfiles reales de Santiago (Copernicus GLO-30): ver `tests/README.md`.

itmlogic no escribe a stdout (verificado con grep), lo que importa porque el MCP habla por stdio.

**Decisión.** Usar itmlogic en `src/lorascope/itm.py`, con las convenciones de SPLAT! para que los resultados se puedan comparar directamente con el Site Planner. NTIA y SPLAT! solo se compilan en el script de referencia de los tests; no se distribuyen.

**Riesgos.** itmlogic tiene poca actividad (clasificador "Planning"). Si se rompe, el plan B es NTIA vía ctypes con wheels de cibuildwheel; la interfaz `path_loss()` no cambia.

## D2. Terreno: Copernicus GLO-30 desde AWS Open Data, tile completo en caché + rasterio

- El bucket público `copernicus-dem-30m` sirve COG Float32 de 1°×1° (≈40 MB por tile; 3600×3600 bajo 50° de latitud). Comprimen con DEFLATE + predictor de punto flotante, que `tifffile` solo lee si se instala `imagecodecs`; rasterio lo lee directamente.
- Se descarga el tile completo una vez a `~/.cache/lorascope` (o `$LORASCOPE_CACHE`) y se reutiliza. Las lecturas por rango (`/vsicurl/`) ahorrarían descarga, pero complican la caché offline; se puede revisar cuando existan los mapas de cobertura.
- Los tiles que no existen (océano) devuelven 404 y se tratan como 0 m.
- GLO-30 es un DSM: incluye techos y árboles, así que no hace falta sumar "clutter" aparte.

## D3. Veredicto

Margen = potencia recibida − sensibilidad.
- **reachable:** margen ≥ 10 dB.
- **marginal:** 0 ≤ margen < 10 dB.
- **unreachable:** margen < 0 dB.

Los 10 dB son una regla práctica de margen de desvanecimiento, no un valor medido. TODO: calibrar con enlaces reales (Semana 4 del plan).
