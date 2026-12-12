"""Walk pass 7 timing search helpers (sim/mujoco/timing7.py, retired/docs/sim/WALK_MODE_PASS7.md). No MuJoCo."""
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sim", "mujoco"))
import timing7 as T7  # noqa: E402

E = dict(g=dict(L=0.1, b_off=0.02, t_ds=0.015, t_min=0.18, n_steps=14), p=dict(land_ph=1.0, swing_shape=0.3), kneeT=0.95)


def test_genes_roundtrip_and_clip():
    x = T7.genes(E)
    assert x == dict(b_off=0.02, t_min=0.18, t_ds=0.015, land_ph=1.0, swing_shape=0.3, L=0.1)
    e = T7.with_genes(E, dict(b_off=1.0, t_ds=0.0, land_ph=0.5, L=10.0), 0.1)
    assert e["g"]["b_off"] == 0.06 and e["g"]["t_ds"] == 0.015 and e["p"]["land_ph"] == 0.8 and e["g"]["L"] == 0.16
    assert E["g"]["b_off"] == 0.02                                     # input untouched


def test_mutate_stays_in_range_and_changes_something():
    rng = random.Random(3)
    for _ in range(200):
        e = T7.mutate(rng, E, 0.1)
        x = T7.genes(e)
        for k, (lo, hi) in T7.RANGES.items():
            assert lo - 1e-9 <= x[k] <= hi + 1e-9
        assert 0.075 - 1e-9 <= x["L"] <= 0.16 + 1e-9


def test_score_robust_first():
    good = [dict(fell=False, sp=0.30, clear_mm=40.0)] * 9
    fast_bad = [dict(fell=False, sp=0.50, clear_mm=40.0)] * 8 + [dict(fell=True, sp=0.0, clear_mm=None)]
    tight = [dict(fell=False, sp=0.30, clear_mm=40.0)] * 8 + [dict(fell=False, sp=0.30, clear_mm=19.0)]
    assert T7.score(good)[2] and not T7.score(fast_bad)[2] and not T7.score(tight)[2]
    assert T7.score(good)[0] > T7.score(fast_bad)[0]
    assert T7.score(good)[3] == 0.30
