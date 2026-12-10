"""DCM walking controller (docs/sim/WALKING_CONTROLLER.md): saved results and the planner math.

CI has no MuJoCo: the sim results are checked from sim/mujoco/results/walking_controller_results.json and
sim/mujoco/results/reach_bound.json (written by sim/mujoco/dcm_basic.py and sim/mujoco/reach_bound.py), and the planner
(dcm_walk.Plan, the DCM reference) is tested in pure numpy."""
import json
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SIM = os.path.join(ROOT, "sim", "mujoco")
sys.path.insert(0, SIM)
SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]
H_MM = {"S": 449, "HD-S": 483, "M": 516, "HD-M": 550, "L": 584, "HD": 584}


def _res():
    return json.load(open(os.path.join(SIM, "results", "walking_controller_results.json")))


def _doc():
    return open(os.path.join(ROOT, "docs", "sim", "WALKING_CONTROLLER.md"), encoding="utf-8").read()


def test_plan_dcm_reference_is_consistent():
    """The backward DCM solution satisfies xi' = w (xi - p) and ends on the final ZMP (no sim needed)."""
    import dcm_walk as DW
    w = math.sqrt(9.80665 / 0.24)
    P = DW.Plan(w)
    feet = {"L": (np.array([0.0, 0.043]), 0.0), "R": (np.array([0.0, -0.043]), 0.0)}
    steps = [dict(side=s, xy=np.array([0.05 * (k + 1), 0.043 if s == "L" else -0.043]), yaw=0.0, t_ss=0.3, t_ds=0.05)
             for k, s in enumerate("LRLR")]
    steps[-1]["xy"] = np.array([0.15, -0.043])
    P.build(0.0, np.array([0.0, 0.0]), feet, steps, 0.6, 1.5, (0.0, 0.01))
    dt = 1e-4
    for t in np.arange(0.01, P.t_final - 0.01, 0.037):
        p, xi = P.at(t)
        _, xi2 = P.at(t + dt)
        assert np.allclose((xi2 - xi) / dt, w * (xi - p), atol=2e-3), t
    p_end, xi_end = P.at(P.t_final)
    assert np.allclose(p_end, xi_end, atol=1e-6)
    # the reference DCM starts near the standing CoM: the backward solution leaves a residual that decays as
    # exp(-w t_start) (8 mm here with t_start 0.6 s), which the minimum-jerk start absorbs
    _, xi0 = P.at(0.0)
    assert np.linalg.norm(xi0) < 1e-2


def test_results_cover_every_size_and_ankle():
    r = _res()
    for s in SIZES:
        assert s in r["results"], s
        for a in ("stock", "geared_eta100", "geared_eta95"):
            assert a in r["results"][s], (s, a)
            for m in ("slow_walk", "turn_in_place_90", "forward_reach", "arm_swing", "quiet_standing"):
                assert m in r["results"][s][a]["verdicts"], (s, a, m)


def test_verdicts_follow_the_size_scaled_bars():
    """Recompute every verdict from the saved numbers and the basic_report.py bars."""
    import dcm_basic as B
    r = _res()
    for s in SIZES:
        k = H_MM[s] / 1740.0
        for a, rec in r["results"][s].items():
            v = B.verdicts(rec["raw"], H_MM[s])
            for m, (ok, val, bar, unit) in v.items():
                assert rec["verdicts"][m]["pass"] == ok, (s, a, m)
                assert abs(rec["verdicts"][m]["bar"] - bar) < 1e-9
            assert abs(v["slow_walk"][2] - 0.95 * math.sqrt(k)) < 1e-9
            assert rec["basic_pass"] == all(v[m][0] for m in B.MOVE_NAMES)


def test_ankle_pick_follows_craigs_rule():
    """Craig 2:36 AM: more Basic moves passed, then better margins against limits, then the lighter ankle."""
    r = _res()
    for s in SIZES:
        pick = r["pick"][s]
        st, g = r["results"][s]["stock"], r["results"][s]["geared_eta100"]
        if pick["stage_gap_mm"] < 0:
            assert pick["ankle"] == "stock", s       # the stage envelopes overlap at the stance width
        elif st["n_pass"] != g["n_pass"]:
            assert pick["ankle"] == ("stock" if st["n_pass"] > g["n_pass"] else "geared"), s
        else:
            assert pick["ankle"] in ("stock", "geared")
            assert pick["rule"] in ("margins", "margins (slow-walk speed)", "lighter"), s
            if pick["rule"] == "margins (slow-walk speed)":
                sp = {k: r["results"][s][x]["verdicts"]["slow_walk"]["value"] for k, x in (("stock", "stock"), ("geared", "geared_eta100"))}
                assert pick["ankle"] == max(sp, key=sp.get), s
    import dcm_basic as B
    assert B.stage_gap("S") < 0 < B.stage_gap("L")


def test_reach_bound_below_bar_is_a_proof():
    """The forward-reach bound is a static, generous upper bound; where it is under the bar no controller passes."""
    b = json.load(open(os.path.join(SIM, "results", "reach_bound.json")))
    for s in SIZES:
        t = b[s]["tilt_limit_45"]
        assert abs(t["bar_m"] - 0.424 * H_MM[s] / 1740.0) < 1e-9
        assert t["passes_bar"] == (t["reach_m"] >= t["bar_m"])
        # the controller cannot beat the static bound (0.5 mm slack: dynamics, sampling)
        for a, rec in _res()["results"][s].items():
            assert rec["raw"]["forward_reach"]["reach_m"] <= b[s]["no_tilt_limit"]["reach_m"] + 5e-4, (s, a)


def test_doc_table_matches_results():
    d = _doc()
    r = _res()
    assert d.startswith("# WALKING_CONTROLLER.md \u2014 ")
    for s in SIZES:
        sw = r["results"][s][r["pick"][s]["key"]]["verdicts"]["slow_walk"]["value"]
        assert f"{sw:.3f}" in d, (s, sw)
    for word in ("For the fabricator", "Firmware port", "Jade's call", "ESTIMATE"):
        assert word in d, word
    assert "WALKING_CONTROLLER.md" in open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()


def test_limits_reported_against_the_ratings():
    r = _res()
    lim = r["limits"]
    assert lim["ankle_pitch_stall_nm"] == 4.90 and lim["ankle_rms_bar_nm"] == 1.05
    assert lim["knee_peak_nm"] == 7.0 and lim["knee_rated_nm"] == 2.5
    for s in SIZES:
        for a, rec in r["results"][s].items():
            for m in ("slow_walk", "turn_in_place_90"):
                ld = rec["raw"][m]["load"]
                assert ld["peak_nm"]["knee"] >= 0 and ld["rms_nm"]["ankle_pitch"] >= 0


def test_step_length_dial():
    import dcm_walk as DW
    p = json.load(open(os.path.join(SIM, "dcm_walk_params.json")))["sizes"]["S"]["step_dial"]
    d = DW.StepLengthDial(p["points"], rate=p["rate_m_per_step"])
    lo, hi = d.at(d.L_min), d.at(d.L_max)
    assert lo["t_ss"] == p["points"][0]["t_ss"] and hi["L"] == d.L_max
    mid = d.at(0.5 * (p["points"][0]["L"] + p["points"][1]["L"]))
    a, b = p["points"][0]["ctrl"]["k_xi"], p["points"][1]["ctrl"]["k_xi"]
    assert abs(mid["gains"]["k_xi"] - 0.5 * (a + b)) < 1e-9
    assert d.at(1.0)["L"] == d.L_max and d.at(0.0)["L"] == d.L_min          # clamped to the tuned range

    class _R:                                                                # footstep builder without MuJoCo
        def stand_kinematics(self):
            return None, None, {"L": ([0, 0.05, 0],), "R": ([0, -0.05, 0],)}, None
    st, g = d.steps(_R(), 10, lambda k: 0.06 if k < 3 else 0.13)
    dx = [s["dxy"][0] for s in st[:-1]]
    assert max(abs(x - y) for x, y in zip(dx, dx[1:])) <= p["rate_m_per_step"] + 1e-9   # rate limit holds
    r = json.load(open(os.path.join(SIM, "results", "step_dial_S.json")))["results"]
    for k in ("0.060", "0.075"):
        assert not r[k]["fell"], k
    assert r["0.130"]["fell"]                                               # the long end does not hold yet


def test_tightening_results_match_the_basic_run():
    """Tightening pass (Craig 4:16 AM PT): the 'after' timings are the ones in the Basic results, every turn is under
    its bar, and the high-mass table covers HD-M, L and HD at both masses."""
    t = json.load(open(os.path.join(SIM, "results", "tightening_results.json")))
    r = _res()
    for s in SIZES:
        a = t["timing"][s]["after"]
        v = r["results"][s][r["pick"][s]["key"]]["verdicts"]
        assert abs(a["turn_s"] - v["turn_in_place_90"]["value"]) < 1e-9 and a["turn_s"] <= a["turn_bar"], s
        assert abs(a["walk_speed"] - v["slow_walk"]["value"]) < 1e-9, s
        assert a["turn_s"] <= t["timing"][s]["before"]["turn_s"] + 1e-9, s
    for case in ("before", "after"):
        for s in ("HD-M", "L", "HD"):
            for mass in ("mid", "high"):
                d = t["margins"][case][s][mass]
                assert set(d) == {"walk", "turn", "push_fwd", "push_back"}
                assert d["walk"]["fell"] or d["walk"]["speed"] > 0


def test_heel_lift_results():
    """Heel lift (Craig, 5:06 AM PT): flat feet stay the default, the before/after tables match the saved runs,
    nothing is claimed above the bar, and the S knee spring verdict matches the Basic runs (no sim needed)."""
    src = open(os.path.join(SIM, "dcm_walk.py"), encoding="utf-8").read()
    assert '"heel_deg": 0.0' in src or "heel_deg=0.0" in src
    h = json.load(open(os.path.join(SIM, "results", "heel_lift_results.json")))
    pts = ["L=0.06", "L=0.075", "L=0.08", "L=0.1", "L=0.12", "L=0.13", "switch 0.06->0.13 at step 3"]
    runs = [h["dial_before_flat"]] + list(h["dial_after"].values()) + list(h["cadence_with_heel"].values())
    for r in runs:
        for p in pts:
            v = r[p]
            assert v["speed_m_s"] < h["bar_m_s"]
            assert v["fell"] == (v["speed_m_s"] == 0.0)
            assert 0.0 <= v["diag"]["dorsi_stop"] <= 1.0
    # heel 0 at the short keys reproduces the flat dial exactly
    flat = h["dial_after"]["flat_short_points_heel_long_points"]
    for p in ("L=0.06", "L=0.075"):
        assert flat[p] == h["dial_before_flat"][p]
    best_after = max(v["speed_m_s"] for r in h["dial_after"].values() for v in r.values())
    assert best_after <= max(v["speed_m_s"] for v in h["dial_before_flat"].values())
    ks = h["knee_spring_basic_S"]["results"]
    assert not ks["0.95"]["slow_walk"]["fell"] and ks["1.5"]["slow_walk"]["fell"]
    assert "stays 0.95 N·m" in _doc()


def test_hip_lean_reach():
    """Hip-lean reach (Craig, 5:06 AM PT): within the hip pitch soft limits, the tilt rule result never beats the
    no-cap result, the pass flags follow the bars, and the doc table matches the JSON."""
    d = json.load(open(os.path.join(SIM, "results", "hip_lean_reach.json")))["sizes"]
    soft = {"S": 103, "HD-S": 96, "M": 101, "HD-M": 92.5, "L": 98, "HD": 91}
    doc = _doc()
    assert set(d) == set(SIZES)
    for s, v in d.items():
        a, b = v["tilt_le_45"], v["no_tilt_cap"]
        assert a["lean_deg"] <= 45.0 + 1e-6
        assert a["reach_m"] <= b["reach_m"] + 1e-9
        for c in (a, b):
            assert c["hip_flex_deg"] <= soft[s] + 0.01
            assert c["passes_bar"] == (c["reach_m"] >= c["bar_m"])
            assert c["static_nm"]["hip_pitch"] <= 5.72 + 1e-6
        assert v["sim_no_tilt_cap"]["passes_bar"] == (v["sim_no_tilt_cap"]["reach_m"] >= b["bar_m"])
        assert f"| {s} | {b['bar_m']:.3f} | {a['reach_m']:.3f} | {b['reach_m']:.3f}" in doc


def test_walk_mode_foot_skin_and_proposed_ankle():
    """Walk mode round 2 (Jade): hybrid foot, foot-skin sweep, ball / oblique, skin cases, proposed ankle."""
    d = json.load(open(os.path.join(SIM, "results", "foot_skin_results.json")))
    pts = d["foot_skin_sweep_S"]["points"]
    assert set(pts) == {"0", "0.5", "1", "1.5", "2"}
    # 1x baseline is the per-size human-scaled skin from b873720/10a0722 (S 4.6 / 2.6 / 1.0 mm)
    fp = pts["1"]["foot_pads"]
    assert (fp["heel_mm"], fp["fore_mm"], fp["top_mm"]) == (4.6, 2.6, 1.0)
    assert abs(pts["2"]["foot_pads"]["heel_mm"] - 9.2) < 1e-6
    for k in ("flat_forefoot_square", "ball_square", "flat_forefoot_oblique", "ball_oblique"):
        assert d["ball_oblique_S"][k]["search"]["speed_m_s"] > 0
    cases = d["skin_and_ankle_cases"]
    for s in ("S", "HD-S", "M", "HD-M", "L", "HD"):
        for v in ("bare_prop", "current_prop", "full_prop", "current_stock"):
            c = cases[s][v]
            # every skin and ankle case stays under the 27.2 kg cap (final() high end plus the case's added mass)
            assert 0 < c["margin_to_27_2_kg"] and c["final_high_kg"] < 27.2
            assert abs(c["margin_to_27_2_kg"] - (27.2 - c["final_high_kg"])) < 0.02
    # the proposed ankle is the walk-mode default: 28 deg controller soft limit, 30 deg hard stop
    pe = d["flat_vs_hybrid_S"]["hybrid_keel_proposed_ankle"]["eval"]
    assert pe["dorsiflexion"]["stop_deg"] == 28.0
    assert pe["dorsiflexion"]["peak_dorsi_deg"] > 20.0
    doc = open(os.path.join(SIM, "..", "..", "docs", "sim", "WALK_MODE_FOOT_SKIN.md"), encoding="utf-8").read()
    assert "No case reaches its bar" in doc and "Needs Craig" in doc
