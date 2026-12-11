"""Evaluation sets of the HD turn fix and walk pass 8 (sim/mujoco/eval_sets8.py): tuning and validation never overlap."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "sim", "mujoco"))
import eval_sets8 as E  # noqa: E402


def test_sets_disjoint():
    sel = {E.key(pv) for _, pv in E.selection_sets()}
    for name, s in E.validation_sets().items():
        assert not sel & {E.key(pv) for _, pv in s}, name
    assert not {E.key(pv) for _, pv in E.HOLD} & {E.key(pv) for _, pv in E.FRESH}


def test_seeds_disjoint():
    sel = {pv.get("seed", 0) for _, pv in E.selection_sets()}
    for s in E.validation_sets().values():
        assert not sel & {pv.get("seed", 0) for _, pv in s if "seed" in pv}


def test_fresh_matches_its_draw():
    assert E.draw_fresh() == E.FRESH


def test_sizes_and_names_unique():
    assert (len(E.ROBUST), len(E.TUNE), len(E.HOLD), len(E.FRESH)) == (9, 10, 6, 8)
    names = [n for s in (E.ROBUST, E.TUNE, E.HOLD, E.FRESH) for n, _ in s]
    assert len(names) == len(set(names))


def test_digest_stable():
    assert E.digest() == E.digest() and len(E.digest()) == 64


def test_floor_sets_disjoint_and_match_floor_test():
    import floor_generalization8 as F8
    tune = {f for _, f in E.FLOOR_TUNE}
    ev = {f for _, f in E.FLOOR_EVAL}
    assert not tune & ev
    fam = {(k, lv) for k, levels in F8.FAMILIES.items() for _, lv in levels}
    assert ev <= fam
    assert not tune & fam


def test_slope_episodes_reproducible_and_in_range():
    import floor_generalization8 as F8
    for r in E.SLOPE_RANGES:
        a, b = E.slope_episodes(r), E.slope_episodes(r)
        assert a == b and len(a) == len(E.selection_sets())
        for name, pv, fl in a:
            (k, (p, t)), (k2, mu) = fl
            assert k == "grav2" and abs(p) <= r and abs(t) <= r and k2 == "mu_abs" and E.SLOPE_MU[0] <= mu <= E.SLOPE_MU[1]
    for fam, sgn in (("slope_up", 1), ("slope_down", -1)):
        assert all(abs(x - y) < 1e-9 for x, y in zip(E.gravity_slope(sgn * 1.0, 0.0), F8.gravity_for(fam, 1.0)))
    assert all(abs(x - y) < 1e-9 for x, y in zip(E.gravity_slope(0.0, 1.0), F8.gravity_for("tilt", 1.0)))
