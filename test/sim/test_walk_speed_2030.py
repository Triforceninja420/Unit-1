"""Walk speed toward 1.2-1.4 m/s (sim/mujoco/walk_speed_2030.py, docs/sim/WALK_SPEED_1P2_1P4.md): the 2030-class actuator table
matches the sizing doc, the torque-speed line delivers the required power, the AK45-10 floor holds, the practice-only guard
refuses every held-out set, and the committed results are practice-only and labeled. No MuJoCo needed (CI has none)."""
import json
import os
import sys

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "sim", "mujoco"))
import walk_speed_2030 as W  # noqa: E402
import eval_sets8 as E  # noqa: E402

RES = os.path.join(ROOT, "sim", "mujoco", "results", "walk_speed_1p2_1p4.json")


def test_requirements_match_sizing_doc():
    doc = open(os.path.join(ROOT, "docs", "optimization", "ACTUATOR_SIZING_1P4_2026-12-11.md")).read()
    names = {"hip_pitch": "Hip pitch", "hip_roll": "Hip roll", "knee": "Knee"}
    for s in W.SIZES:
        for j, (T, w, P) in W.REQ_1P4[s].items():
            row = [l for l in doc.splitlines() if l.startswith(f"| {s} | {names[j]} |")][0]
            assert row.split("|")[5].strip() == f"{T} / {w} / {P}", (s, j, row)


def test_line_delivers_required_power():
    for s in W.SIZES:
        for j, (T, w, P) in W.REQ_1P4[s].items():
            st, w0 = W.line_for(T, w, P)
            assert st == pytest.approx(T)
            assert st * (1 - w / w0) * w >= P - 1e-6


def test_2030_set_floor_and_labels():
    ak_t, ak_w = W.AK45_FLOOR
    assert ak_t == 7.0 and ak_w == pytest.approx(14.53, abs=0.01)
    assert W.actuator_set("HD", "current") == {}
    for s in W.SIZES:
        a = W.actuator_set(s, "2030")
        for j in ("hip_pitch", "hip_roll", "knee"):
            assert a[j][0] >= ak_t and a[j][1] >= ak_w - 1e-9
        assert a["ankle_pitch"][0] == W.RSU_ANKLE[s][0]
        assert "ankle_pitch" not in W.actuator_set(s, "2030_kh")
    assert "HYPOTHETICAL" in W.LABEL_2030


def test_guard_refuses_held_out():
    for _, pv in E.selection_sets():
        assert W.assert_practice(pv)
    for _, pv in E.HOLD + E.FRESH:
        with pytest.raises(ValueError):
            W.assert_practice(pv)
    for _, fl in E.FLOOR_EVAL:
        with pytest.raises(ValueError):
            W.assert_practice(dict(seed=0), fl)
    assert W.assert_practice(dict(seed=0), E.FLOOR_TUNE[0][1])
    assert all(n not in [x for x, _ in W.SCREEN] for n, _ in E.HOLD + E.FRESH)


def test_gait_plan_sets_cadence():
    e = dict(g=dict(L=0.08, t_min=0.2, t_max=0.42, t_ds=0.02, v_cap=0.3, n_ramp=3, n_steps=14))
    g = W.gait_plan(e, dict(L=0.2, T=0.2))
    assert g["L"] == 0.2 and g["t_min"] == g["t_max"] == pytest.approx(0.18) and g["v_cap"] is None


def test_committed_results_practice_only():
    if not os.path.exists(RES):
        pytest.skip("results not generated")
    d = json.load(open(RES))
    assert d["label"].startswith("sim ESTIMATE")
    assert set(d["held_out_run"].values()) == {False}
    for s in W.SIZES:
        assert s in d["current"] and s in d["act_2030"]
        for run in d["act_2030"][s].get("robust_runs", []) + d["current"][s].get("robust_runs", []):
            assert E.key(run["pv"]) in {E.key(p) for _, p in E.selection_sets()}
