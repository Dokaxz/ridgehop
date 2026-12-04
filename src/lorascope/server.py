"""Servidor MCP de lorascope (stdio)."""

import logging
import sys
from typing import Annotated, Any

import numpy as np
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel, Field

from lorascope import link, terrain

mcp = MCPServer(
    "lorascope",
    instructions=(
        "Planificación de enlaces LoRa sobre terreno real (Copernicus GLO-30) con el modelo ITM/Longley-Rice. "
        "Usa link_budget para saber si una radio alcanza de A a B; no estimes alcances de memoria."
    ),
)


class Point(BaseModel):
    lat: float = Field(ge=-90, le=90, description="Latitud en grados decimales (WGS84)")
    lon: float = Field(ge=-180, le=180, description="Longitud en grados decimales (WGS84)")


@mcp.tool()
def elevation_profile(
    a: Point,
    b: Point,
    samples: Annotated[int, Field(ge=3, le=1000, description="Puntos del perfil")] = 100,
) -> dict[str, Any]:
    """Perfil de elevación del terreno entre A y B: distancia, elevaciones y punto más alto."""
    try:
        p = terrain.profile((a.lat, a.lon), (b.lat, b.lon), samples)
    except ValueError as e:
        raise ToolError(str(e)) from e
    z = p["elevation_m"]
    i = int(np.argmax(z))
    return {
        "distance_km": p["distance_m"] / 1000,
        "step_m": p["step_m"],
        "elevations_m": [round(float(v), 1) for v in z],
        "highest_point": {
            "distance_km": i * p["step_m"] / 1000,
            "elevation_m": float(z[i]),
            "lat": float(p["lats"][i]),
            "lon": float(p["lons"][i]),
        },
        "attribution": terrain.ATTRIBUTION,
    }


@mcp.tool()
def link_budget(
    a: Point,
    b: Point,
    preset: Annotated[str, Field(description="Preset de radio, p. ej. meshtastic_longfast")] = "meshtastic_longfast",
    height_a_m: Annotated[float, Field(ge=0, le=3000, description="Altura de la antena A sobre el suelo (m)")] = 2.0,
    height_b_m: Annotated[float, Field(ge=0, le=3000, description="Altura de la antena B sobre el suelo (m)")] = 2.0,
) -> dict[str, Any]:
    """¿Alcanza la radio de A a B? Pérdida ITM, potencia recibida, margen, despeje de Fresnel,
    obstrucción principal y veredicto (reachable / marginal / unreachable).

    Presets: meshtastic_longfast, meshtastic_mediumfast, meshcore_default, lorawan_au915_sf10."""
    try:
        return link.link_budget((a.lat, a.lon), (b.lat, b.lon), preset, height_a_m, height_b_m)
    except ValueError as e:
        raise ToolError(str(e)) from e


def main() -> None:
    logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="lorascope: %(message)s")
    mcp.run("stdio")


if __name__ == "__main__":
    main()
