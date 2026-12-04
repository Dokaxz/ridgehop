"""Repeater site search: high points around the A→B path, ranked by the weaker of the two hops."""

import math

import numpy as np

from lorascope import link, radio, terrain

GRID_POINTS = 70  # per side of the search box
MAX_CANDIDATES = 60
MIN_HOP_M = 200.0


def _to_xy(lat, lon, lat0, lon0):
    """Local equirectangular projection (m) around (lat0, lon0); fine at the scale of a repeater search."""
    k = math.radians(1) * terrain.EARTH_RADIUS_M
    return (np.asarray(lon) - lon0) * k * math.cos(math.radians(lat0)), (np.asarray(lat) - lat0) * k


def _to_latlon(x, y, lat0, lon0):
    k = math.radians(1) * terrain.EARTH_RADIUS_M
    return lat0 + np.asarray(y) / k, lon0 + np.asarray(x) / (k * math.cos(math.radians(lat0)))


def _distance_to_segment(px, py, bx, by):
    """Distance from points to the segment (0,0)→(bx,by)."""
    t = np.clip((px * bx + py * by) / (bx * bx + by * by), 0, 1)
    return np.hypot(px - t * bx, py - t * by)


def _high_points(a, b, radius_m: float) -> list[tuple[float, float, float]]:
    """Well-separated high points within radius_m of the A→B segment, each nudged to its local summit."""
    lat0, lon0 = a
    bx, by = _to_xy(b[0], b[1], lat0, lon0)
    xs = np.linspace(min(0, bx) - radius_m, max(0, bx) + radius_m, GRID_POINTS)
    ys = np.linspace(min(0, by) - radius_m, max(0, by) + radius_m, GRID_POINTS)
    gx, gy = np.meshgrid(xs, ys)
    inside = _distance_to_segment(gx, gy, bx, by) <= radius_m
    gx, gy = gx[inside], gy[inside]
    lats, lons = _to_latlon(gx, gy, lat0, lon0)
    z = terrain.elevation(lats, lons)

    spacing = max(xs[1] - xs[0], ys[1] - ys[0])
    min_sep = max(3 * spacing, 300.0)
    picked: list[int] = []
    for i in np.argsort(-z):  # ponytail: O(n·k) non-max suppression; fine for ~5k grid points
        if np.hypot(gx[i], gy[i]) < MIN_HOP_M or np.hypot(gx[i] - bx, gy[i] - by) < MIN_HOP_M:
            continue
        if all(np.hypot(gx[i] - gx[j], gy[i] - gy[j]) >= min_sep for j in picked):
            picked.append(int(i))
            if len(picked) == MAX_CANDIDATES:
                break

    # Refine each pick to the highest DEM point within one grid cell.
    off = np.linspace(-spacing, spacing, 9)
    ox, oy = (v.ravel() for v in np.meshgrid(off, off))
    out = []
    for i in picked:
        la, lo = _to_latlon(gx[i] + ox, gy[i] + oy, lat0, lon0)
        zz = terrain.elevation(la, lo)
        j = int(np.argmax(zz))
        out.append((float(la[j]), float(lo[j]), float(zz[j])))
    return out


def _hop(p, q, r, h_p, h_q) -> dict:
    e = link.evaluate(terrain.profile(p, q), r, h_p, h_q)
    return {
        "distance_km": terrain.great_circle(p, q, 2)[2] / 1000,
        "margin_db": e["margin_db"],
        "verdict": e["verdict"],
        "line_of_sight": e["line_of_sight"],
    }


def suggest_repeater(
    a,
    b,
    preset: str | None = None,
    *,
    search_radius_km: float | None = None,
    height_a_m: float = 2.0,
    height_b_m: float = 2.0,
    repeater_height_m: float = 5.0,
    max_results: int = 5,
) -> dict:
    for h, name in ((height_a_m, "height_a_m"), (height_b_m, "height_b_m"), (repeater_height_m, "repeater_height_m")):
        link._check_height(h, name)
    r = radio.resolve(preset)
    dist_m = terrain.great_circle(a, b, 2)[2]
    if search_radius_km is None:
        search_radius_km = min(max(dist_m / 2000, 2.0), 20.0)
    if not 0.5 <= search_radius_km <= 50:
        raise ValueError("search_radius_km must be between 0.5 and 50")
    if not 1 <= max_results <= 20:
        raise ValueError("max_results must be between 1 and 20")

    direct = link.evaluate(terrain.profile(a, b), r, height_a_m, height_b_m)
    sites = []
    for lat, lon, elev in _high_points(a, b, search_radius_km * 1000):
        h1 = _hop(a, (lat, lon), r, height_a_m, repeater_height_m)
        h2 = _hop((lat, lon), b, r, repeater_height_m, height_b_m)
        worst = min(h1["margin_db"], h2["margin_db"])
        sites.append(
            {
                "lat": lat,
                "lon": lon,
                "elevation_m": elev,
                "min_margin_db": worst,
                "verdict": link.verdict(worst),
                "hop_a_to_repeater": h1,
                "hop_repeater_to_b": h2,
            }
        )
    sites.sort(key=lambda s: -s["min_margin_db"])
    best = sites[:max_results]
    viable = [s for s in best if s["verdict"] != "unreachable"]
    if viable:
        s = viable[0]
        summary = (
            f"Best repeater at ({s['lat']:.5f}, {s['lon']:.5f}), {s['elevation_m']:.0f} m: {s['verdict']}, "
            f"weakest hop margin {s['min_margin_db']:+.1f} dB (direct link: {direct['margin_db']:+.1f} dB)."
        )
    else:
        summary = (
            f"No single repeater within {search_radius_km:g} km of the path closes the link; "
            "try a larger search radius, a taller mast or a multi-hop chain."
        )
    return {
        "summary": summary,
        "direct_link": {
            "margin_db": direct["margin_db"],
            "verdict": direct["verdict"],
            "line_of_sight": direct["line_of_sight"],
        },
        "candidates": best,
        "candidates_evaluated": len(sites),
        "radio": {k: v for k, v in r.items() if k != "warnings"},
        "assumptions": {
            "search_radius_km": search_radius_km,
            "heights_m": {"a": height_a_m, "b": height_b_m, "repeater": repeater_height_m},
        },
        "attribution": terrain.ATTRIBUTION,
    }
