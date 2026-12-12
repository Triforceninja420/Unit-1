"""Walk pass 6 variation definitions (sim/mujoco/walk_variation6.py, retired/docs/sim/WALK_MODE_PASS6.md). No MuJoCo."""
import os
import sys
from types import SimpleNamespace as NS

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sim", "mujoco"))
import walk_variation6 as V6  # noqa: E402

E = dict(g=dict(L=0.1, b_off=0.02, t_ds=0.015, t_min=0.18), p=dict(tac=dict(vf=5.0, ef=0.8, vs=0.6, kg=4.0), arm_amp_deg=10.0,
                                                                  kp_mult={"hip_pitch": 1.0, "knee": 1.0}), kneeT=0.95)


def test_families_and_baseline_identity():
    assert set(V6.family(n) for n in V6.VARS) == {"baseline", *V6.FAMILIES}
    b = V6.apply_var(E, V6.VARS["baseline"])
    assert b["g"] == E["g"] and b["p"] == E["p"] and b["arm_lag"] == 0


def test_split_preserves_product_and_input():
    e = V6.apply_var(E, dict(split=1.25))
    assert abs(e["p"]["kp_mult"]["hip_pitch"] * e["p"]["kp_mult"]["knee"] - 1.0) < 1e-12
    assert abs(e["p"]["tac"]["hip_pitch"]["ef"] * e["p"]["tac"]["knee"]["ef"] - 0.8 ** 2) < 1e-12
    assert E["p"]["kp_mult"]["hip_pitch"] == 1.0 and "hip_pitch" not in E["p"]["tac"]      # input untouched
    e = V6.apply_var(E, dict(split_budget=1.4))
    assert e["p"]["kp_mult"] == E["p"]["kp_mult"] and abs(e["p"]["tac"]["hip_pitch"]["ef"] - 1.12) < 1e-12


def test_timing_and_arm():
    e = V6.apply_var(E, V6.VARS["timing:period_x0.77"])
    assert e["g"]["b_off"] == 0.026
    assert V6.apply_var(E, dict(t_min=-0.2))["g"]["t_min"] == 0.10
    assert V6.apply_var(E, dict(arm_gain=0.5))["p"]["arm_amp_deg"] == 5.0
    assert abs(V6.lag_seconds(90, 0.25) - 0.125) < 1e-12


def test_arm_lag_delays_position_and_velocity():
    names = ["L_shoulder_pitch", "R_shoulder_pitch", "L_knee"]
    calls = []
    r = NS(idx={n: i for i, n in enumerate(names)}, q_stand=np.zeros(3), m=NS(opt=NS(timestep=0.001)),
           step=lambda q, qd=None, ff=None: calls.append((np.array(q), None if qd is None else np.array(qd))))
    V6.install_arm_lag(r, 0.002)                                   # 2 ticks
    for k in range(4):
        r.step(np.array([k + 1.0, -(k + 1.0), 5.0]), np.array([10.0 * (k + 1), 0.0, 1.0]))
    assert [c[0][0] for c in calls] == [0.0, 0.0, 1.0, 2.0]
    assert [c[1][0] for c in calls] == [0.0, 0.0, 10.0, 20.0]
    assert all(c[0][2] == 5.0 and c[1][2] == 1.0 for c in calls)    # other joints pass through
