"""Genera tests/reference/reference.json: pérdidas ITM de referencia para enlaces reales de Santiago.

Para cada enlace se arma el perfil con ridgehop.terrain (Copernicus GLO-30) y se le pasa
el mismo perfil a:
  - SPLAT! point_to_point_ITM (splat/itwom3.0.cpp), el motor del Site Planner de Meshtastic, y
  - NTIA ITM ITM_P2P_TLS (https://github.com/NTIA/itm), la implementación de referencia.

Ambos se clonan y compilan en tests/reference/build/ (ignorado por git; SPLAT! es GPL y no se distribuye).
Requiere git y un compilador C++.  Uso:  uv run python tests/reference/make_reference.py
"""

import ctypes
import json
import subprocess
import sys
from pathlib import Path

from ridgehop import itm, terrain

HERE = Path(__file__).parent
BUILD = HERE / "build"
F_MHZ = 915.0
SITE_PLANNER_REF = "main"  # rama clonada de meshtastic/meshtastic-site-planner

# (nombre, A, B, altura A, altura B)
LINKS = [
    ("san_cristobal_manquehue", (-33.4253, -70.6331), (-33.35082, -70.58222), 10.0, 2.0),
    ("providencia_lo_barnechea", (-33.4261, -70.6106), (-33.3497, -70.5178), 2.0, 2.0),
    ("san_cristobal_calan", (-33.4253, -70.6331), (-33.3958, -70.5372), 10.0, 5.0),
    ("manquehue_el_plomo", (-33.35082, -70.58222), (-33.237, -70.214), 2.0, 2.0),
    ("san_cristobal_valparaiso", (-33.4253, -70.6331), (-33.0425, -71.6278), 10.0, 10.0),
]


# Documented long-range Meshtastic records (docs/about/overview/range-test.mdx in meshtastic/meshtastic, record
# map images in static/img/records/). Sites located as explained in docs/accuracy.md.
FIELD_LINKS = [
    {
        "name": "record_331km_xarc_sneznik",
        "source": "Meshtastic ground record, MartinR7 & alleg (images MartinR7-map/-path.webp)",
        "a": (44.1278, 10.7953),  # "XARC", Apennine ridge by Lago di Pratignano / Croce Arcana
        "b": (45.5883, 14.4475),  # Snežnik summit, Slovenia
        "documented_km": 331,
        "freq_mhz": 868.0,
        "sf": 12,
        "bw_khz": 62.5,  # "Very Long Slow": 868 MHz, BW 62.5, SF12, CR 4/8
        "gain_a_dbi": None,  # 55 cm collinear, gain not documented -> default 2 dBi
        "gain_b_dbi": None,  # RAKARJ17, gain not documented -> default 2 dBi
    },
    {
        "name": "record_254km_hailstone_westbutte",
        "source": "Meshtastic ground record, kboxlabs (image kboxlabs_map.webp)",
        "a": (50.1986, -114.4575),  # Hailstone Butte, Alberta
        "b": (48.9316, -111.5325),  # West Butte, Sweet Grass Hills, Montana
        "documented_km": 254,
        "freq_mhz": 915.0,
        "sf": 11,
        "bw_khz": 250,  # LongFast
        "gain_a_dbi": 5.8,  # "902-928 MHz 5.8 dBi Slinkdsco Outdoor"
        "gain_b_dbi": 2.0,  # "Standard LoRa 915 MHz 60mm 2dBi"
    },
    {
        "name": "record_166km_karioi_taranaki",
        "source": "Meshtastic ground record, PuzzledPancake (image topographical_map.webp)",
        "a": (-37.87356, 174.788),  # reconstructed: bearing 201 deg, 166 km, ~375 m start elevation
        "b": (-39.269758, 174.095919),  # printed on the heywhatsthat screenshot (944 m)
        "documented_km": 166,
        "freq_mhz": 868.0,
        "sf": 12,
        "bw_khz": 125,
        "gain_a_dbi": 5.0,  # "868 MHz 5dBi Antenna"
        "gain_b_dbi": 6.0,  # "868 MHz Vertical 6dBi"
    },
]
FIELD_HEIGHT_M = 2.0  # antenna heights are not documented; handheld/tripod assumption
FIELD_TX_DBM = 22.0  # RAK4631 / SX1262 maximum, below the EU_868, US and NZ_865 limits


def sh(*cmd, cwd=None):
    subprocess.run(cmd, cwd=cwd, check=True)


def build() -> tuple[ctypes.CDLL, ctypes.CDLL]:
    BUILD.mkdir(exist_ok=True)
    ntia, sp = BUILD / "itm", BUILD / "site-planner"
    if not ntia.exists():
        sh("git", "clone", "-q", "--depth", "1", "https://github.com/NTIA/itm.git", str(ntia))
    if not sp.exists():
        sh(
            "git",
            "clone",
            "-q",
            "--depth",
            "1",
            "-b",
            SITE_PLANNER_REF,
            "--recurse-submodules",
            "--shallow-submodules",
            "https://github.com/meshtastic/meshtastic-site-planner.git",
            str(sp),
        )
    ext = ".dylib" if sys.platform == "darwin" else ".so"
    lib_ntia, lib_splat = BUILD / f"libntia{ext}", BUILD / f"libsplat{ext}"
    if not lib_ntia.exists():
        # Los .cpp de NTIA incluyen "..\include\itm.h" (estilo Windows).
        for cpp in (ntia / "src").glob("*.cpp"):
            cpp.write_text(cpp.read_text().replace("..\\include\\", "../include/"))
        sh(
            "c++",
            "-O2",
            "-std=c++11",
            "-shared",
            "-fPIC",
            "-D__declspec(x)=",
            f"-I{ntia / 'include'}",
            *map(str, (ntia / "src").glob("*.cpp")),
            "-o",
            str(lib_ntia),
        )
    if not lib_splat.exists():
        wrap = BUILD / "splat_wrap.cpp"
        wrap.write_text(
            "void point_to_point_ITM(double elev[], double tht_m, double rht_m, double eps, double sgm, double ns,"
            " double f, int clim, int pol, double conf, double rel, double &loss, char *mode, int &err);\n"
            'extern "C" double splat_p2p(double *elev, double h1, double h2, double eps, double sgm, double ns,'
            " double f, int clim, int pol, double conf, double rel, int *err)"
            "{ double l = 0; char m[100]; int e = 0;"
            " point_to_point_ITM(elev, h1, h2, eps, sgm, ns, f, clim, pol, conf, rel, l, m, e); *err = e; return l; }\n"
        )
        sh(
            "c++",
            "-O2",
            "-std=c++11",
            "-shared",
            "-fPIC",
            str(wrap),
            str(sp / "splat" / "itwom3.0.cpp"),
            "-o",
            str(lib_splat),
        )
    return ctypes.CDLL(str(lib_ntia)), ctypes.CDLL(str(lib_splat))


def main() -> None:
    ntia, splat = build()
    splat.splat_p2p.restype = ctypes.c_double
    d = itm.DEFAULTS
    c = ctypes.c_double
    out = []
    for name, a, b, ha, hb in LINKS:
        prof = terrain.profile(a, b)
        z = [float(v) for v in prof["elevation_m"]]
        n = len(z) - 1
        pfl = (c * (n + 3))(*([n, prof["step_m"]] + z))
        err = ctypes.c_int()
        splat_db = splat.splat_p2p(
            pfl,
            c(ha),
            c(hb),
            c(d["eps"]),
            c(d["sgm"]),
            c(d["n0"]),
            c(F_MHZ),
            d["climate"],
            1,
            c(d["situation"]),
            c(d["time"]),
            ctypes.byref(err),
        )
        loss, warn = c(), ctypes.c_long()
        # mdvar=12 igual que SPLAT!; tiempo/ubicación/situación en %.
        rc = ntia.ITM_P2P_TLS(
            c(ha),
            c(hb),
            pfl,
            d["climate"],
            c(d["n0"]),
            c(F_MHZ),
            1,
            c(d["eps"]),
            c(d["sgm"]),
            12,
            c(d["time"] * 100),
            c(50.0),
            c(d["situation"] * 100),
            ctypes.byref(loss),
            ctypes.byref(warn),
        )
        ridgehop_db = itm.path_loss(z, prof["step_m"], ha, hb, F_MHZ)["loss_db"]
        out.append(
            {
                "name": name,
                "a": a,
                "b": b,
                "height_a_m": ha,
                "height_b_m": hb,
                "frequency_mhz": F_MHZ,
                "distance_km": prof["distance_m"] / 1000,
                "step_m": prof["step_m"],
                "elevation_m": [round(v, 2) for v in z],
                "splat_loss_db": splat_db,
                "splat_err": err.value,
                "ntia_loss_db": loss.value if rc in (0, 1) else None,
                "ntia_rc": rc,
            }
        )
        print(
            f"| {name} | {prof['distance_m'] / 1000:.1f} | {ridgehop_db:.1f} | {splat_db:.1f} | "
            f"{loss.value:.1f} | {ridgehop_db - splat_db:+.2f} | {ridgehop_db - loss.value:+.2f} |"
        )
    (HERE / "reference.json").write_text(
        json.dumps(
            {
                "generated_with": {
                    "splat": f"meshtastic/meshtastic-site-planner@{SITE_PLANNER_REF} "
                    "splat/itwom3.0.cpp point_to_point_ITM",
                    "ntia": "NTIA/itm ITM_P2P_TLS, mdvar=12",
                    "terrain": "Copernicus DEM GLO-30 vía ridgehop.terrain",
                    "params": {**d, "frequency_mhz": F_MHZ, "polarization": "vertical"},
                },
                "links": out,
            },
            indent=1,
        )
    )


def field(splat) -> None:
    """tests/reference/field_links.json: documented record links, ridgehop vs SPLAT! on the same profile."""
    from ridgehop import link, radio

    d, c = itm.DEFAULTS, ctypes.c_double
    out = []
    for f in FIELD_LINKS:
        prof = terrain.profile(f["a"], f["b"])
        z = [float(v) for v in prof["elevation_m"]]
        n = len(z) - 1
        pfl = (c * (n + 3))(*([n, prof["step_m"]] + z))
        err = ctypes.c_int()
        h = FIELD_HEIGHT_M
        splat_db = splat.splat_p2p(
            pfl, c(h), c(h), c(d["eps"]), c(d["sgm"]), c(d["n0"]), c(f["freq_mhz"]), d["climate"], 1,
            c(d["situation"]), c(d["time"]), ctypes.byref(err),
        )  # fmt: skip
        r = radio.resolve(
            freq_mhz=f["freq_mhz"], tx_power_dbm=FIELD_TX_DBM, antenna_gain_a_dbi=f["gain_a_dbi"],
            antenna_gain_b_dbi=f["gain_b_dbi"], sensitivity_dbm_override=radio.sensitivity_dbm(f["sf"], f["bw_khz"]),
        )  # fmt: skip
        e = link.evaluate(prof, r, h, h)
        out.append({
            **f, "height_m": h, "tx_power_dbm": FIELD_TX_DBM, "radio": {k: v for k, v in r.items() if k != "warnings"},
            "distance_km": prof["distance_m"] / 1000, "step_m": prof["step_m"], "elevation_m": [round(v, 2) for v in z],
            "splat_loss_db": splat_db, "splat_margin_db": link.margin_db(splat_db, r),
        })  # fmt: skip
        print(
            f"| {f['name']} | {f['documented_km']} | {prof['distance_m'] / 1000:.1f} | {e['loss']['loss_db']:.1f} | "
            f"{splat_db:.1f} | {e['loss']['loss_db'] - splat_db:+.2f} | {e['margin_db']:+.1f} | {e['verdict']} |"
        )
    (HERE / "field_links.json").write_text(json.dumps({"links": out}, indent=1))


if __name__ == "__main__":
    if sys.argv[1:] == ["field"]:
        _, lib = build()
        lib.splat_p2p.restype = ctypes.c_double
        field(lib)
    else:
        main()
