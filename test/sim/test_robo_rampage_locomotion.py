"""Robo Rampage locomotion sims (sim/robo_rampage_locomotion): 18 MPH run and 6 ft jump.

The jump plan checks need only numpy, so they run in CI (pytest and numpy only).
The MuJoCo runs are checked when the real MuJoCo package is installed and skipped otherwise.
"""
import importlib.util
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SIM = os.path.join(ROOT, "sim", "robo_rampage_locomotion")


def _load(name):
    if SIM not in sys.path:
        sys.path.insert(0, SIM)
    return importlib.import_module(name)


def _real_mujoco():
    """Skip unless the real MuJoCo package is installed (sim/mujoco can shadow it as a namespace package)."""
    mj = pytest.importorskip("mujoco")
    if not hasattr(mj, "MjModel"):
        pytest.skip("real MuJoCo not installed")
    return mj


def _plan():
    """compute_jump_plan without importing mujoco: execute only the planner part of physics_jump.py."""
    import ast
    import numpy as np

    src = open(os.path.join(SIM, "physics_jump.py"), encoding="utf-8").read()
    tree = ast.parse(src)
    keep = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ("_smoothstep", "compute_jump_plan")]
    assert len(keep) == 2
    ns = {"np": np}
    exec(compile(ast.Module(body=keep, type_ignores=[]), "physics_jump.py", "exec"), ns)
    return ns["compute_jump_plan"]


def test_jump_plan_speed_gates_and_heights():
    plan = _plan()
    walk_tap = plan(2.65, False)
    walk_hold = plan(2.65, True)
    jog_tap = plan(5.36, False)
    jog_hold = plan(5.36, True)
    sprint_tap = plan(8.05, False)
    sprint_hold = plan(8.05, True)
    assert walk_tap["tier"] == "hop" and jog_hold["tier"] == "jog_leap" and sprint_hold["tier"] == "super_leap"
    assert walk_tap["target_h"] == pytest.approx(0.35, abs=1e-6)
    assert walk_hold["target_h"] == pytest.approx(0.62, abs=1e-6)
    assert sprint_tap["target_h"] == pytest.approx(0.91, abs=1e-6)
    assert sprint_hold["target_h"] == pytest.approx(1.83, abs=1e-6)
    assert jog_tap["target_h"] < jog_hold["target_h"]
    assert sprint_tap["target_h"] < sprint_hold["target_h"]


def test_jump_plan_never_exceeds_six_feet():
    plan = _plan()
    for i in range(0, 121):
        s = i * 0.1
        for held in (False, True):
            assert plan(s, held)["target_h"] <= 1.83 + 1e-9
    assert plan(8.05, True, live_sprint_hold_h=3.0)["target_h"] <= 1.83 + 1e-9


def test_gait_reference_has_sprint_clip():
    np = pytest.importorskip("numpy")
    import base64, io
    with open(os.path.join(SIM, "assets", "mocap", "unit1_game_char_v4_ref.npz.b64"), encoding="ascii") as f:
        z = np.load(io.BytesIO(base64.b64decode(f.read())))
    for mode in ("idle", "walk", "power_walk", "jog", "sprint"):
        assert z[mode + "_qpos"].shape == (64, 45)
    assert float(z["sprint_dur"][0]) == pytest.approx(0.6573, abs=1e-3)


def test_sprint_run_stays_upright():
    _real_mujoco()
    rs = _load("run_sprint")
    res = rs.simulate_run(8.05, seconds=8.0)
    assert res["gait_mode"] == "sprint"
    assert res["cadence_hz"] == pytest.approx(2.18, abs=1e-6)
    assert res["trips_triggered"] == 0
    assert res["steady_tilt_max_deg"] < 45.0
    assert "sprint" in res["clips_loaded"]


def test_held_sprint_jump_lands_upright():
    _real_mujoco()
    rj = _load("run_jump")
    res = rj.simulate_jump(8.05, True)
    assert res["tier"] == "super_leap"
    assert res["target_h_m"] == pytest.approx(1.83)
    assert res["phases"][:4] == ["load", "push", "flight", "land"]
    assert res["upright_landing"]
    assert 1.2 < res["peak_pelvis_rise_m"] <= 1.83 + 0.05


def test_button_hold_selects_held_jump():
    _real_mujoco()
    rj = _load("run_jump")
    assert rj.held_from_button(0.20) == "super"
    assert rj.held_from_button(0.03) == "normal"
