"""Prueba de humo: levanta `uvx --from <repo> lorascope` y llama las 2 tools por stdio.

Uso:  uv run python scripts/smoke_stdio.py
Sale con código 0 si todo responde como se espera.
"""

import asyncio
import sys
from pathlib import Path

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

REPO = Path(__file__).resolve().parents[1]
SAN_CRISTOBAL = {"lat": -33.4253, "lon": -70.6331}
MANQUEHUE = {"lat": -33.35082, "lon": -70.58222}


async def main() -> int:
    server = StdioServerParameters(command="uvx", args=["--from", str(REPO), "lorascope"])
    async with stdio_client(server) as (read, write), ClientSession(read, write) as session:
        await session.initialize()
        names = sorted(t.name for t in (await session.list_tools()).tools)
        assert names == ["elevation_profile", "link_budget"], names

        prof = await session.call_tool("elevation_profile", {"a": SAN_CRISTOBAL, "b": MANQUEHUE, "samples": 50})
        assert not prof.is_error, prof.content
        p = prof.structured_content
        assert len(p["elevations_m"]) == 50 and 9 < p["distance_km"] < 10, p
        print(f"elevation_profile: {p['distance_km']:.2f} km, punto más alto {p['highest_point']['elevation_m']:.0f} m")

        res = await session.call_tool(
            "link_budget",
            {"a": SAN_CRISTOBAL, "b": MANQUEHUE, "preset": "meshtastic_longfast", "height_a_m": 10, "height_b_m": 2},
        )
        assert not res.is_error, res.content
        r = res.structured_content
        assert r["verdict"] == "reachable", r
        print(f"link_budget: {r['summary']}")

        bad = await session.call_tool("link_budget", {"a": SAN_CRISTOBAL, "b": MANQUEHUE, "preset": "no_existe"})
        assert bad.is_error and "preset desconocido" in bad.content[0].text, bad.content
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
