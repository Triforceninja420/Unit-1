"""Uphill 1 deg fix (sim/mujoco/uphill.py, docs/sim/UPHILL_FIX.md): practice-floor sets frozen and disjoint from every
held-out set, and the controller option is off by default and below its dead band. No MuJoCo needed (CI has none)."""
import math
import os
import sys

import pytest

HERE = os.path.join(os.path.dirname(__file__), "..", "..", "sim", "mujoco")
sys.path.insert(0, HERE)
import uphill as U  # noqa: E402
import eval_sets8 as E8  # noqa: E402
import eval_sets9 as E9  # noqa: E402
import eval_sets10 as E10  # noqa: E402

DIGEST = "b7a5b09f9fcf44269dd16f062acf4fd6045fc152c2e9d1dc77d86591cdf32ce4"


def test_practice_sets_match_their_seeded_draw_and_digest():
    assert U.draw_practice() == U.PRACTICE_UP1 + U.PRACTICE_UP1_CHECK
    assert len(U.PRACTICE_UP1) == 12 and len(U.PRACTICE_UP1_CHECK) == 12
    assert U.digest() == DIGEST


def test_practice_floors_are_uphill_1_deg():
    for _, _, fl in U.PRACTICE_UP1 + U.PRACTICE_UP1_CHECK:
        assert fl == [("grav2", (1.0, 0.0))]


def test_practice_seeds_disjoint_from_every_frozen_set():
    ours = {pv["seed"] for _, pv, _ in U.PRACTICE_UP1 + U.PRACTICE_UP1_CHECK}
    assert all(700 <= s < 800 for s in ours) and len(ours) == 24
    held = {pv.get("seed", 0) for _, pv in E8.ROBUST + E8.TUNE + E8.HOLD + E8.FRESH}
    held |= {pv["seed"] for _, pv in E9.RUNS9}
    held |= {pv["seed"] for _, pv, _ in E10.FLOOR_EVAL10}
    assert not ours & held


def test_no_practice_episode_equals_a_floor_eval_episode():
    ev = {(E8.key(pv), 1.0) for _, pv in E8.ROBUST}           # FLOOR_EVAL up1 = ROBUST runs at 1.0 deg
    for _, pv, _ in U.PRACTICE_UP1 + U.PRACTICE_UP1_CHECK:
        assert (E8.key(pv), 1.0) not in ev


def test_tuning_and_check_split_disjoint():
    a = {E8.key(pv) for _, pv, _ in U.PRACTICE_UP1}
    b = {E8.key(pv) for _, pv, _ in U.PRACTICE_UP1_CHECK}
    assert not a & b


def test_option_off_by_default_and_below_dead_band():
    p, g = dict(stab=True, trunk_pitch=0.0), dict(L=0.1)
    assert U.apply(p, g, math.radians(2.0), 0.6) == (p, g)
    on = dict(up_lean=1.0, up_step=0.1, up_dead_deg=0.8)
    assert U.apply(p, g, math.radians(0.5), 0.6, on) == (p, g)


def test_lean_and_step_when_on():
    p, g = dict(stab=True), dict(L=0.1)
    p2, g2 = U.apply(p, g, math.radians(2.0), 0.6, dict(up_lean=1.0, up_step=0.1, up_dead_deg=0.8, up_ramp=0.4))
    assert p2["com_off"](0.0) == pytest.approx(0.0)
    assert p2["com_off"](1.0) == pytest.approx(0.6 * math.tan(math.radians(2.0)))
    assert g2["L"] == pytest.approx(0.1 * 0.8)
    _, g3 = U.apply(p, g, math.radians(10.0), 0.6, dict(up_step=0.1, up_dead_deg=0.8))
    assert g3["L"] == pytest.approx(0.1 * U.UP_STEP_MIN)
    assert p == dict(stab=True) and g == dict(L=0.1)          # inputs untouched


def test_pick_is_pinned_and_switches_off_on_a_level_estimate():
    assert U.UP_PICK == dict(up_lean=0.5, up_step=0.2, up_trunk=2.0, up_dead_deg=0.8)
    p, g = dict(stab=True, trunk_pitch=0.01), dict(L=0.1)
    assert U.apply(p, g, math.radians(0.6), 0.6, U.UP_PICK) == (p, g)
    p2, g2 = U.apply(p, g, math.radians(2.5), 0.6, U.UP_PICK)
    assert p2["trunk_pitch"] == pytest.approx(0.01 + 2.0 * math.radians(2.5))
    assert g2["L"] == pytest.approx(0.1 * U.UP_STEP_MIN)


def test_downhill_estimate_leaves_the_plan_untouched():
    p, g = dict(stab=True), dict(L=0.1)
    assert U.apply(p, g, math.radians(-2.5), 0.6, U.UP_PICK) == (p, g)
    assert callable(U.slope_aware_plan)


def test_per_size_pick_only_changes_the_lean():
    assert set(U.UP_PICK_BY_SIZE) == {"S", "HD-S", "M", "HD-M", "L", "HD"}
    lean = {s: o["up_lean"] for s, o in U.UP_PICK_BY_SIZE.items()}
    assert lean == {"S": 0.75, "HD-S": 0.5, "M": 0.5, "HD-M": 0.75, "L": 0.5, "HD": 0.5}
    for o in U.UP_PICK_BY_SIZE.values():
        assert {k: v for k, v in o.items() if k != "up_lean"} == {k: v for k, v in U.UP_PICK.items() if k != "up_lean"}


def test_plan_is_off_by_default_and_defaults_are_zero():
    """Craig 6:42 PM PT pick 2: opt-in, off by default."""
    assert U.UP_DEFAULT["up_lean"] == 0.0 and U.UP_DEFAULT["up_trunk"] == 0.0 and U.UP_DEFAULT["up_step"] == 0.0
    # Read the runner's source instead of importing it: uphill_run imports the pass-8 runner chain and loads picks8.json
    # from PASS8_WORK at import time, which neither CI nor a fresh clone has (OPEN_FLAGS E96).
    import ast
    src = open(os.path.join(HERE, "uphill_run.py")).read()
    fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "walk")
    names = [a.arg for a in fn.args.args + fn.args.kwonlyargs]
    pos = fn.args.args
    dmap = {a.arg: d for a, d in zip(pos[len(pos) - len(fn.args.defaults):], fn.args.defaults)}
    dmap.update({a.arg: d for a, d in zip(fn.args.kwonlyargs, fn.args.kw_defaults) if d is not None})
    assert "opts" in names and isinstance(dmap["opts"], ast.Constant) and dmap["opts"].value is None


def test_per_size_gains_are_the_default_gain_set_when_enabled():
    """Craig 6:42 PM PT pick 1."""
    import inspect
    src = inspect.getsource(U.slope_aware_plan)
    assert "UP_PICK_BY_SIZE" in src
