"""Walk pass 4 gait planner (sim/mujoco/gait4.py, retired/docs/sim/WALK_MODE_PASS4.md): stride ramp and energy-aware LIPM step
timing. Pure planner checks, no MuJoCo."""
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sim", "mujoco"))
import gait4 as G4  # noqa: E402


def test_period_and_offset_are_inverse():
    w = math.sqrt(G4.G / 0.30)
    for L in (0.05, 0.1, 0.2):
        for b in (0.015, 0.03):
            T = G4.step_period(L, b, w)
            assert abs(G4.dcm_offset(L, T, w) - b) < 1e-9


def test_longer_steps_take_longer_but_go_faster():
    w = math.sqrt(G4.G / 0.30)
    T1, T2 = G4.step_period(0.08, 0.02, w), G4.step_period(0.16, 0.02, w)
    assert T2 > T1 and 0.16 / T2 > 0.08 / T1          # the period grows less than the stride: speed rises


def test_plan_ramps_and_closes():
    st, info = G4.plan(0.30, 0.05, dict(L=0.15, l0_frac=0.5, n_ramp=4, n_steps=12), 1.0)
    L = [s["dxy"][0] for s in st]
    assert len(st) == 12 and L[-1] == 0.0
    assert L[0] == 0.075 and all(a <= b + 1e-12 for a, b in zip(L[:5], L[1:5]))   # ramp up
    assert all(abs(x - 0.15) < 1e-12 for x in L[4:-1])                              # steady stride
    assert [s["side"] for s in st[:3]] == ["L", "R", "L"]
    assert all(s["dxy"][1] == (0.05 if s["side"] == "L" else -0.05) for s in st)
    assert abs(info["b_steady"] - 0.03) < 1e-6 or info["T_steady"] in (0.16 + 0.05, 0.42 + 0.05)
    a, b = G4.steady_window(12, 4)
    assert 0 <= a < b <= 10


def test_timing_clipped():
    st, _ = G4.plan(0.30, 0.05, dict(L=0.30, b_off=0.005, t_max=0.30, t_ds=0.05), 1.0)
    assert max(s["t_ss"] for s in st) <= 0.30 + 1e-9
    st, _ = G4.plan(0.30, 0.05, dict(L=0.02, b_off=0.05, t_min=0.2, t_ds=0.05), 1.0)
    assert min(s["t_ss"] for s in st) >= 0.2 - 1e-9


def test_human_features_are_walker_keys():
    import dcm_walk as DW
    for k in G4.HUMAN_ON:
        assert k in DW.DEFAULT, k
