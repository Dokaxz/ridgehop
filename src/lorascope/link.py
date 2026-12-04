"""Presupuesto de enlace A→B: ITM sobre terreno real, primera zona de Fresnel y veredicto."""

import functools
import math
from importlib.resources import files

import numpy as np
import yaml

from lorascope import itm, terrain

K_FACTOR = 4 / 3  # radio terrestre efectivo estándar para refracción
C_M_S = 299_792_458.0
FRESNEL_OK = 0.6  # despeje mínimo usual de la 1.ª zona de Fresnel
MARGIN_OK_DB = 10.0  # ver docs/decisions.md D3


@functools.cache
def presets() -> dict:
    return yaml.safe_load(files("lorascope").joinpath("presets.yaml").read_text(encoding="utf-8"))


def geometry(elev_m, step_m: float, h_a_m: float, h_b_m: float, f_mhz: float) -> dict:
    """Despeje de la línea A→B sobre el terreno (con curvatura k=4/3) y de la 1.ª zona de Fresnel."""
    z = np.asarray(elev_m, dtype=float)
    d = np.arange(len(z)) * step_m
    total = d[-1]
    line = (z[0] + h_a_m) + ((z[-1] + h_b_m) - (z[0] + h_a_m)) * d / total
    bulge = d * (total - d) / (2 * K_FACTOR * terrain.EARTH_RADIUS_M)
    clearance = (line - (z + bulge))[1:-1]
    wavelength = C_M_S / (f_mhz * 1e6)
    r1 = np.sqrt(wavelength * d[1:-1] * (total - d[1:-1]) / total)
    ratio = clearance / r1
    blocked = clearance.min() <= 0
    # Bloqueado: el punto que más sobresale. Libre: el que más invade la zona de Fresnel.
    i = int(np.argmin(clearance if blocked else ratio))
    return {
        "line_of_sight": bool(not blocked),
        "fresnel_min_clearance_ratio": float(ratio.min()),
        "fresnel_clear": bool(ratio.min() >= FRESNEL_OK),
        "main_obstruction": {
            "distance_km": float(d[i + 1] / 1000),
            "terrain_m": float(z[i + 1]),
            # positivo = cuánto sobresale el terreno (con curvatura) por encima de la línea A→B
            "above_line_m": float(-clearance[i]),
            "fresnel_radius_m": float(r1[i]),
        },
    }


def verdict(margin_db: float) -> str:
    if margin_db >= MARGIN_OK_DB:
        return "reachable"
    return "marginal" if margin_db >= 0 else "unreachable"


def link_budget(a, b, preset: str, height_a_m: float, height_b_m: float, samples: int | None = None) -> dict:
    p = presets().get(preset)
    if p is None:
        raise ValueError(f"preset desconocido '{preset}'; opciones: {', '.join(presets())}")
    if not (0 <= height_a_m <= 3000 and 0 <= height_b_m <= 3000):
        raise ValueError("las alturas de antena deben estar entre 0 y 3000 m sobre el suelo")
    prof = terrain.profile(a, b, samples)
    z, step, f = prof["elevation_m"], prof["step_m"], p["frequency_mhz"]
    loss = itm.path_loss(z, step, height_a_m, height_b_m, f)
    geo = geometry(z, step, height_a_m, height_b_m, f)
    rx_dbm = (
        p["tx_power_dbm"] + p["antenna_gain_tx_dbi"] + p["antenna_gain_rx_dbi"] - p["cable_loss_db"] - loss["loss_db"]
    )
    margin = rx_dbm - p["sensitivity_dbm"]
    v = verdict(margin)
    w = geo["main_obstruction"]
    if geo["line_of_sight"]:
        why = f"línea de vista libre; Fresnel despejado al {geo['fresnel_min_clearance_ratio']:.0%}"
    else:
        why = f"terreno bloquea {w['above_line_m']:.0f} m sobre la línea a {w['distance_km']:.2f} km de A"
    return {
        "verdict": v,
        "summary": f"{v.replace('_', ' ')}: margen {margin:+.1f} dB ({why}).",
        "preset": preset,
        "distance_km": prof["distance_m"] / 1000,
        "elevation_a_m": float(z[0]),
        "elevation_b_m": float(z[-1]),
        "itm_loss_db": loss["loss_db"],
        "free_space_loss_db": loss["free_space_db"],
        "propagation_mode": loss["mode"],
        "itm_warning": loss["warning"],
        "received_power_dbm": rx_dbm,
        "sensitivity_dbm": p["sensitivity_dbm"],
        "margin_db": margin,
        **geo,
        "assumptions": {
            "itm": {**itm.DEFAULTS, "frequency_mhz": f},
            "k_factor": K_FACTOR,
            "verdict_thresholds_db": {"reachable": MARGIN_OK_DB, "marginal": 0.0},
            "profile_points": len(z),
        },
        "attribution": terrain.ATTRIBUTION,
    }
