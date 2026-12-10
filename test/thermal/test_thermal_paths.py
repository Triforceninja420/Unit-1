"""Thermal paths: skin outside-temperature model (backlog item 134) and torso vents and fan (item 132): the pages are the generated ones, the geometry is the current one, the CAD tables equal the numbers, and the headline findings hold."""
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
import skin_outside_model as M  # noqa: E402


def test_page_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "skin_outside_model.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_geometry_is_the_current_one():
    td = {n: round(M.torso_geom(n)["d"] * 1000, 2) for n in M.SIZES}
    assert td["S"] == 116.0 and td["HD-S"] == 87.5 and td["M"] == 93.3                  # docs/mechanical/TORSO_SHELL.md section 1
    assert [M.skin_mm(n) for n in M.SIZES] == [3.0, 5.0, 3.0, 5.0, 3.0, 5.0]
    assert abs(M.pod_geom("S")["d"] * 1000 - 115.98) < 0.01                            # the pod with the second contactor


def test_torso_pcm_hold_is_over_the_session_limit_in_every_room_tried():
    for n in M.SIZES:
        for t in M.AMBIENTS:
            r = M.torso_rows(n, 43.9, t)
            assert r["t_sat"] > M.SESSION_MIN
            assert r["t_out_melt"] < M.CAP
            assert r["extra"] > 25.0                       # after the brick: no path through the skin
        assert M.torso_rows(n, 43.9, 35.0)["t_sat"] < M.torso_rows(n, 43.9, 20.0)["t_sat"]   # a warmer room shortens the hold


def test_skin_conductivity_cannot_by_itself_break_the_cap():
    for n in M.SIZES:
        for k in M.K_SKIN_SET:
            assert M.torso_rows(n, 43.9, 25.0, k_skin=k)["t_out_melt"] < M.CAP - 5


def test_knees_standing_room_limit_and_walking_time_limit():
    for n in M.SIZES:
        assert M.knee_standing(n, 25.0)[0] < M.CAP
        assert M.knee_standing(n, 35.0)[0] > M.CAP
        assert 3.0 < M.knee_walk_minutes(n, 25.0) < 10.0
        assert M.knee_walk_minutes(n, 30.0) < M.knee_walk_minutes(n, 25.0) < M.knee_walk_minutes(n, 20.0)


def test_pod_2p7_w_holds_and_7p7_w_does_not_at_25c_back_face_only():
    for n in M.SIZES:
        b = M.pod_geom(n)["back"]
        assert 25.0 + 2.7 / (M.H_C * b) < M.CAP < 25.0 + 7.7 / (M.H_C * b)


# ---------------------------------------------------------------- torso vents and fan (item 132)
import re  # noqa: E402
import torso_vents as TV  # noqa: E402


def test_vents_page_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "torso_vents.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_fan_numbers_are_the_makers():
    assert TV.FAN_V_MAX_M3H == 8.2 and TV.FAN_P_MAX_MMH2O == 1.78 and TV.FAN_MASS_G == 15.0 and TV.FAN_HOLES == 32.0


def test_one_fan_cannot_hold_the_torso_in_steady_state_but_extends_the_hold():
    for n in TV.SIZES:
        a, flow, best = TV.design(n)
        assert flow >= 0.9 * best and flow < TV.FAN_V_MAX_M3H            # the operating point is under the free-air maximum
        for t in M.AMBIENTS:
            need = 35.0 / (TV.RHO * TV.CP * (TV.T_EXIT_MAX - t)) * 3600.0
            if t >= 30.0:
                assert need > TV.FAN_V_MAX_M3H                            # not even the maximum covers 35 W at 30 C and above
            q = TV.air_heat_w(flow, t)
            assert TV.pcm_hold_min(n, 43.9, t, q) > TV.pcm_hold_min(n, 43.9, t, 0.0)     # the fan only ever lengthens the hold
        assert TV.pcm_hold_min(n, 43.9, 25.0, TV.air_heat_w(flow, 25.0)) > M.SESSION_MIN


def test_intake_windows_fit_their_band_and_the_fan_clears_the_shoulder_slot():
    for n in TV.SIZES:
        p = TV.intake_plan(n, TV.design(n)[0])
        assert p["fits"] and p["length"] <= TV.torso(n)["TD"] - 30
        ht = TV.torso(n)["Ht"]
        z_in = TV.INTAKE_Z[0] * ht
        assert TV.FAN_Z * ht - 20 >= z_in + p["height"] + 5
        assert TV.FAN_Z * ht + 20 <= 0.8 * ht - 9


def test_cad_table_equals_the_numbers_and_renders():
    src = open(os.path.join(ROOT, "cad", "torso_vents.scad"), encoding="utf-8").read()
    rows = re.findall(r'\["([A-Z\-]+)", ([\d.]+), ([\d.]+), ([\d.]+), (\d+), ([\d.]+), ([\d.]+), ([\d.]+), ([\d.]+), ([\d.]+)\]', src)
    assert [r[0] for r in rows] == list(TV.SIZES)
    for r in rows:
        n = r[0]
        p = TV.intake_plan(n, TV.design(n)[0])
        t = TV.torso(n)
        got = [float(x) for x in r[1:]]
        want = [t["Ht"], t["TD"], TV.TS.geo(n)["k"], p["n"], p["slot_len"], p["length"], p["height"], TV.INTAKE_Z[0] * t["Ht"], TV.FAN_Z * t["Ht"]]
        assert all(abs(a - b) < 0.006 for a, b in zip(got, want)), (n, got, want)
