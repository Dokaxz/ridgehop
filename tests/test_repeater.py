import numpy as np
import pytest

from lorascope import link, repeater, terrain

PROVIDENCIA = (-33.4261, -70.6106)
LO_BARNECHEA = (-33.3497, -70.5178)
ANZ = "meshtastic/ANZ/LONG_FAST"


def test_projection_round_trip():
    lat, lon = repeater._to_latlon(*repeater._to_xy(-33.40, -70.55, -33.43, -70.61), -33.43, -70.61)
    assert (float(lat), float(lon)) == pytest.approx((-33.40, -70.55), abs=1e-9)


def test_distance_to_segment():
    d = repeater._distance_to_segment(np.array([5.0, -3.0, 14.0]), np.array([2.0, 0.0, 0.0]), 10.0, 0.0)
    assert d == pytest.approx([2.0, 3.0, 4.0])


@pytest.mark.network
def test_finds_viable_repeater_providencia_lo_barnechea():
    r = repeater.suggest_repeater(PROVIDENCIA, LO_BARNECHEA, ANZ)
    assert r["direct_link"]["verdict"] == "unreachable"
    best = r["candidates"][0]
    assert best["verdict"] == "reachable"
    assert best["hop_a_to_repeater"]["line_of_sight"] and best["hop_repeater_to_b"]["line_of_sight"]
    assert best["min_margin_db"] == pytest.approx(
        min(best["hop_a_to_repeater"]["margin_db"], best["hop_repeater_to_b"]["margin_db"])
    )
    margins = [c["min_margin_db"] for c in r["candidates"]]
    assert margins == sorted(margins, reverse=True)
    assert "Best repeater" in r["summary"]


@pytest.mark.network
def test_candidates_stay_within_search_radius():
    r = repeater.suggest_repeater(PROVIDENCIA, LO_BARNECHEA, ANZ, search_radius_km=1.0, max_results=20)
    bx, by = repeater._to_xy(*LO_BARNECHEA, *PROVIDENCIA)
    for c in r["candidates"]:
        x, y = repeater._to_xy(c["lat"], c["lon"], *PROVIDENCIA)
        # +1 grid cell of slack for the summit refinement step
        assert repeater._distance_to_segment(x, y, bx, by) <= 1000 + 2 * 1000 * 2 / repeater.GRID_POINTS + 200


@pytest.mark.network
def test_best_site_matches_link_check():
    r = repeater.suggest_repeater(PROVIDENCIA, LO_BARNECHEA, ANZ, max_results=1)
    s = r["candidates"][0]
    hop = link.link_check(PROVIDENCIA, (s["lat"], s["lon"]), ANZ, height_a_m=2, height_b_m=5)
    assert hop["margin_db"] == pytest.approx(s["hop_a_to_repeater"]["margin_db"], abs=0.01)
    assert terrain.elevation(s["lat"], s["lon"])[0] == pytest.approx(s["elevation_m"])


def test_rejects_bad_radius():
    with pytest.raises(ValueError):
        repeater.suggest_repeater(PROVIDENCIA, LO_BARNECHEA, ANZ, search_radius_km=0.1)
