"""Stair test (sim/mujoco/stair_test.py, docs/sim/STAIR_TEST.md): geometry, frozen practice / held-out split, scene, rule and the
committed practice-only baseline. No MuJoCo needed (CI has none); the one run test skips without it."""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

import pytest

HERE = os.path.join(os.path.dirname(__file__), "..", "..", "sim", "mujoco")
sys.path.insert(0, HERE)
import stair_test as S  # noqa: E402

STUB = ('<mujoco model="t"><worldbody>\n    <geom name="floor" type="plane" size="2 2 0.05" contype="1" conaffinity="2" rgba="1 1 1 1" />\n'
        '    <light pos="0 0 2" />\n  </worldbody></mujoco>')
RESULTS = os.path.join(HERE, "results", "stair_baseline_practice.json")


def test_irc_source_numbers():
    assert S.IRC_RISE_MAX_MM == pytest.approx(7.75 * 25.4)
    assert S.IRC_TREAD_MIN_MM == pytest.approx(10 * 25.4)


@pytest.mark.parametrize("size,rise,tread", [("S", 50.8, 88.2), ("HD-S", 54.6, 93.4), ("M", 58.4, 98.4), ("HD-M", 62.2, 103.6),
                                             ("L", 66.1, 108.8), ("HD", 66.1, 108.8)])
def test_nominal_geometry_per_size(size, rise, tread):
    g = S.geometry(size)
    assert g["rise_mm"] == pytest.approx(rise, abs=0.05)
    assert g["tread_mm"] == pytest.approx(tread, abs=0.05)
    assert g["n_risers"] == 4
    assert g["flight_height_mm"] == pytest.approx(4 * rise, abs=0.3)


def test_scaled_irc_tread_is_shorter_than_the_sole_so_the_sole_sets_the_tread():
    for s in S.SIZES:
        g = S.geometry(s)
        assert g["tread_scaled_irc_mm"] < S.FOOT_MM[s] < g["tread_mm"]


def test_rise_to_leg_ratio_matches_a_human_staircase():
    for s in S.SIZES:
        assert S.geometry(s)["rise_over_leg"] == pytest.approx(S.human_rise_over_leg(), abs=0.03)
        assert S.full_size_geometry(s)["rise_over_leg"] > 0.68          # an unscaled 7.75 in riser is 69 to 89 % of the leg


def test_heldout_matches_its_draw_and_is_frozen():
    assert S.draw_heldout() == S.HELDOUT
    assert S.digest() == S.HELDOUT_SHA256


def test_digest_moves_when_a_heldout_variant_changes():
    h = [(n, dict(v)) for n, v in S.HELDOUT]
    h[0][1]["mu"] = 0.5
    assert S.digest(h) != S.HELDOUT_SHA256


def test_practice_and_heldout_are_disjoint_and_sized():
    assert (len(S.PRACTICE), len(S.HELDOUT)) == (12, 12)
    assert not {S.key(v) for _, v in S.PRACTICE} & {S.key(v) for _, v in S.HELDOUT}
    names = [n for n, _ in S.PRACTICE + S.HELDOUT]
    assert len(names) == len(set(names))
    for _, v in S.PRACTICE + S.HELDOUT:
        assert 0.4 <= v["rise_x"] <= 1.5 and 8 <= v["margin_mm"] <= 45 and 0.4 <= v["mu"] <= 1.0


def test_heldout_refuses_to_run_without_the_one_shot_flag(monkeypatch):
    monkeypatch.delenv("STAIR_HELDOUT_ONE_SHOT", raising=False)
    with pytest.raises(SystemExit):
        S.run_set("heldout", ["S"], ("up",), "/nonexistent")


def test_up_scene_has_a_box_per_tread_with_the_right_tops():
    g = S.geometry("M", direction="up")
    root = ET.fromstring(S.scene_xml(STUB, g, 0.30, 0.9))
    geoms = {x.get("name"): x for x in root.iter("geom")}
    assert "floor" in geoms and geoms["floor"].get("type") == "plane"
    rise = g["rise_mm"] / 1000
    for k in range(1, 5):
        b = geoms[f"stair_level{k}"]
        pos = [float(x) for x in b.get("pos").split()]
        half = [float(x) for x in b.get("size").split()]
        assert pos[2] + half[2] == pytest.approx(k * rise, abs=1e-5)       # top of tread k
        assert b.get("contype") == "1" and b.get("conaffinity") == "2"
    x0 = [float(geoms["stair_level1"].get("pos").split()[0]) - float(geoms["stair_level1"].get("size").split()[0])]
    assert x0[0] == pytest.approx(0.30, abs=1e-5)                            # riser 1 face


def test_down_scene_replaces_the_floor_with_a_platform_and_steps_down():
    g = S.geometry("L", direction="down")
    root = ET.fromstring(S.scene_xml(STUB, g, 0.25, 0.8))
    geoms = {x.get("name"): x for x in root.iter("geom")}
    assert "floor" not in geoms and "stair_level0" in geoms
    rise = g["rise_mm"] / 1000
    for k in range(0, 5):
        b = geoms[f"stair_level{k}"]
        pos = [float(x) for x in b.get("pos").split()]
        half = [float(x) for x in b.get("size").split()]
        assert pos[2] + half[2] == pytest.approx(-k * rise, abs=1e-5)


def test_levels_are_contiguous_and_the_landing_is_long():
    g = S.geometry("HD", direction="up")
    lv = S.levels(g, 0.2)
    for a, b in zip(lv[:-1], lv[1:]):
        assert a["x1"] == pytest.approx(b["x0"])
    assert lv[-1]["x1"] - lv[-1]["x0"] >= g["tread_mm"] / 1000 + S.LANDING_FEET * g["foot_mm"] / 1000 - 1e-9


def test_flat_control_adds_no_geometry():
    g = S.geometry("S", direction="flat")
    assert S.scene_xml(STUB, g, 0.3) == STUB


GOOD = dict(fell=False, levels_visited=4, top_both=True, n_risers=4, overhang_mm=0.5, straddle_ticks=0, stood=True, stand_s=3.0,
            end_tilt_deg=3.0, clear_mm=40.0)


def test_rule_passes_a_clean_run_and_each_part_can_fail_it():
    assert S.stair_pass(GOOD)["strict"]
    for change in (dict(fell=True), dict(levels_visited=3), dict(top_both=False), dict(overhang_mm=1.5), dict(straddle_ticks=1),
                   dict(stood=False), dict(stand_s=2.9), dict(end_tilt_deg=10.5), dict(clear_mm=19.9), dict(clear_mm=None)):
        assert not S.stair_pass(dict(GOOD, **change))["strict"], change
    assert S.stair_pass(dict(GOOD, end_tilt_deg=10.0, clear_mm=20.0, overhang_mm=1.0))["strict"]


def test_failure_modes_are_labelled():
    r = dict(GOOD, strict=False)
    assert S.failure_mode(dict(r, fell=True, levels_visited=0)) == "fell at the first riser"
    assert S.failure_mode(dict(r, fell=True)) == "fell on the flight"
    assert S.failure_mode(dict(r, levels_visited=2)).startswith("did not reach")
    assert S.failure_mode(dict(r, overhang_mm=9.0)) == "foot overhangs a tread"
    assert S.failure_mode(dict(r, strict=True)) == "pass"


def test_plan_steps_land_on_the_treads_from_the_pass8_picks():
    entry = json.load(open(os.path.join(HERE, "results", "walk_mode_pass8_results.json")))["picks"]["walk"]["M"]["A"]
    g = S.geometry("M")
    steps, info, x_face1, cs = S.plan_steps(g, entry, 0.20, 0.08, 0.0)
    nr = int(entry["g"]["n_ramp"])
    assert len(steps) == nr + 4 + 1 and steps[-1]["dxy"][0] == 0.0
    assert x_face1 == pytest.approx(cs[nr] - g["tread_mm"] / 2000)
    assert all(b >= a for a, b in zip(cs[:-1], cs[1:]))


@pytest.mark.skipif(not os.path.exists(RESULTS), reason="baseline results not present")
def test_committed_baseline_is_practice_only_and_consistent():
    d = json.load(open(RESULTS))
    assert d["set"] == "practice" and d["sets_digest"] == S.digest()
    held = {n for n, _ in S.HELDOUT}
    names = {r["variant"] for r in d["runs"]}
    assert not names & held and names <= {n for n, _ in S.PRACTICE}
    stair = [r for r in d["runs"] if r["dir"] in ("up", "down")]
    assert len(stair) == 6 * 2 * 12 and {r["size"] for r in stair} == set(S.SIZES)
    for key_, v in d["summary"].items():
        size, dr = key_.split("|")
        rs = [r for r in d["runs"] if r["size"] == size and r["dir"] == dr]
        assert v["n"] == len(rs) and v["strict"] == sum(bool(r["strict"]) for r in rs)
    for r in stair:                                                         # strict = the five parts together
        assert bool(r["strict"]) == all(r[k] for k in ("no_fall", "on_treads", "stand_3s", "end_tilt", "clearance"))


@pytest.mark.skipif(not os.path.isfile("/workspace/walkctl/models8/clrfull_S/unit1_S.meta.json"),
                   reason="walk-mode models not on this machine")
def test_one_flight_runs_end_to_end():
    # Without real MuJoCo, "import mujoco" can resolve to the sim/mujoco folder itself (a namespace package once sim/ is on sys.path),
    # so importorskip alone passes and harness.Robot then fails on mujoco.MjModel (same guard as test_walk8_runner.py).
    mj = pytest.importorskip("mujoco")
    if not hasattr(mj, "mj_rne") or not hasattr(mj, "MjModel"):
        pytest.skip("real MuJoCo not installed (sim/mujoco folder shadowing the package)")
    r = S.run_one("S", "up", dict(rise_x=1.0, margin_mm=20.0, mu=1.0), "/workspace/walkctl/models8")
    assert r["size"] == "S" and "strict" in r and r["rise_mm"] == pytest.approx(50.8, abs=0.05)
