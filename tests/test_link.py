import numpy as np
import pytest

from lorascope import link

SAN_CRISTOBAL = (-33.4253, -70.6331)  # cumbre, Virgen
MANQUEHUE = (-33.35082, -70.58222)  # cumbre en GLO-30
PROVIDENCIA = (-33.4261, -70.6106)  # Pedro de Valdivia con Providencia
LO_BARNECHEA = (-33.3497, -70.5178)  # pueblo de Lo Barnechea


@pytest.mark.network
def test_clear_line_of_sight_san_cristobal_manquehue():
    r = link.link_budget(SAN_CRISTOBAL, MANQUEHUE, "meshtastic_longfast", 10, 2)
    assert r["verdict"] == "reachable"
    assert r["line_of_sight"] and r["fresnel_clear"]
    assert r["propagation_mode"] == "línea de vista"
    assert 9 < r["distance_km"] < 10
    assert r["itm_loss_db"] == pytest.approx(r["free_space_loss_db"], abs=3)


@pytest.mark.network
def test_blocked_providencia_lo_barnechea():
    r = link.link_budget(PROVIDENCIA, LO_BARNECHEA, "meshtastic_longfast", 2, 2)
    assert r["verdict"] == "unreachable"
    assert not r["line_of_sight"]
    obs = r["main_obstruction"]
    assert obs["above_line_m"] > 100  # un cerro, no una casa
    assert 0 < obs["distance_km"] < r["distance_km"]
    assert r["itm_loss_db"] > r["free_space_loss_db"] + 30
    assert "bloquea" in r["summary"]


@pytest.mark.network
def test_budget_arithmetic():
    r = link.link_budget(SAN_CRISTOBAL, MANQUEHUE, "meshtastic_longfast", 10, 2)
    p = link.presets()["meshtastic_longfast"]
    expected = (p["tx_power_dbm"] + p["antenna_gain_tx_dbi"] + p["antenna_gain_rx_dbi"] - p["cable_loss_db"]
                - r["itm_loss_db"])
    assert r["received_power_dbm"] == pytest.approx(expected)
    assert r["margin_db"] == pytest.approx(expected - p["sensitivity_dbm"])


def test_geometry_flat_earth_curvature_blocks_long_low_link():
    # 60 km sobre terreno plano con antenas a 2 m: la curvatura de la Tierra tapa la línea.
    g = link.geometry(np.zeros(601), 100.0, 2, 2, 915)
    assert not g["line_of_sight"]
    assert g["main_obstruction"]["distance_km"] == pytest.approx(30, abs=1)


def test_geometry_fresnel_partially_blocked():
    # Línea libre pero rozando un obstáculo: hay línea de vista, Fresnel no despejado.
    z = np.zeros(201)
    z[100] = 18.0  # obstáculo a 1 km; línea a 20 m; radio de Fresnel a 915 MHz ~9 m
    g = link.geometry(z, 10.0, 20, 20, 915)
    assert g["line_of_sight"]
    assert not g["fresnel_clear"]
    assert g["main_obstruction"]["distance_km"] == pytest.approx(1.0)


@pytest.mark.parametrize("margin,expected", [(25, "reachable"), (10, "reachable"), (5, "marginal"), (0, "marginal"),
                                             (-0.1, "unreachable")])
def test_verdict_thresholds(margin, expected):
    assert link.verdict(margin) == expected


def test_unknown_preset():
    with pytest.raises(ValueError, match="preset desconocido"):
        link.link_budget(SAN_CRISTOBAL, MANQUEHUE, "no_existe", 2, 2)


def test_negative_height_rejected():
    with pytest.raises(ValueError):
        link.link_budget(SAN_CRISTOBAL, MANQUEHUE, "meshtastic_longfast", -1, 2)


@pytest.mark.parametrize("name", ["meshtastic_longfast", "meshtastic_mediumfast", "meshcore_default",
                                  "lorawan_au915_sf10"])
def test_presets_complete(name):
    p = link.presets()[name]
    for key in ("frequency_mhz", "tx_power_dbm", "antenna_gain_tx_dbi", "antenna_gain_rx_dbi", "cable_loss_db",
                "sensitivity_dbm"):
        assert isinstance(p[key], (int, float)), key
    assert 902 <= p["frequency_mhz"] <= 928
    assert -150 < p["sensitivity_dbm"] < -110
