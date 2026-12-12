"""Standing-stability pass: fresh one-shot evaluation sets (sim/mujoco/eval_sets9.py), frozen before tuning."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "sim", "mujoco"))
import eval_sets8 as E8  # noqa: E402
import eval_sets9 as E9  # noqa: E402


def test_constants_match_draws():
    assert E9.draw_runs9() == E9.RUNS9
    assert E9.draw_pushes9() == E9.PUSHES9


def test_runs_new_and_disjoint_from_all_pass8_sets():
    used = E8.ROBUST + E8.TUNE + E8.HOLD + E8.FRESH
    old_keys = {E8.key(pv) for _, pv in used}
    old_seeds = {pv.get("seed", 0) for _, pv in used}
    assert not old_keys & {E8.key(pv) for _, pv in E9.RUNS9}
    seeds = [pv["seed"] for _, pv in E9.RUNS9]
    assert len(seeds) == len(set(seeds)) and not old_seeds & set(seeds)


def test_floor_eval9_same_levels_new_runs():
    assert len(E9.FLOOR_EVAL9) == 81
    assert {fl for _, _, fl in E9.FLOOR_EVAL9} == {fl for _, fl in E8.FLOOR_EVAL}
    assert not {fl for _, fl in E8.FLOOR_TUNE} & {fl for _, _, fl in E9.FLOOR_EVAL9}


def test_stand_eval9_pushes_in_range():
    S = E9.stand_eval9()
    assert len(S) == 18
    for _, _, p in S:
        assert 0.08 <= p["dv"] <= 0.25 and 0.6 <= p["delay"] <= 1.4 and -180 <= p["ang_deg"] <= 180
    fx, fy = E9.push_force(dict(dv=0.1, ang_deg=90.0, dur=0.1, delay=1.0), 20.0)
    assert abs(fx) < 1e-9 and abs(fy - 20.0) < 1e-9


def test_digest_stable():
    assert E9.digest9() == E9.digest9() and len(E9.digest9()) == 64
