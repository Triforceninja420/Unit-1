"""Walk pass 5 torque-aware joint layer (sim/mujoco/torque5.py, retired/docs/sim/WALK_MODE_PASS5.md): reference rate limit,
error clamp and speed governor on a stub robot. No MuJoCo."""
import os
import sys
from types import SimpleNamespace as NS

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sim", "mujoco"))
import torque5 as T5  # noqa: E402


def stub():
    names = [f"{s}_{g}" for s in "LR" for g in T5.GROUPS] + ["torso_yaw"]
    n = len(names)
    r = NS(names=names, idx={k: i for i, k in enumerate(names)}, qadr=np.arange(n), vadr=np.arange(n),
           m=NS(opt=NS(timestep=0.001)), d=NS(qpos=np.zeros(n), qvel=np.zeros(n)),
           w0=np.full(n, 10.0), stall=np.full(n, 5.0), kp=np.full(n, 100.0), calls=[])
    r.step = lambda q, qd=None, ff=None: r.calls.append((np.array(q), qd, None if ff is None else np.array(ff)))
    r.reset_stand = lambda *a, **k: None
    return r


def test_rate_limit_and_clamp():
    r = stub()
    T5.install(r, dict(vf=0.5, ef=1.0, vs=0.8, kg=0.0))
    q_ref = np.full(len(r.names), 1.0)
    r.step(q_ref)
    q, _, ff = r.calls[-1]
    k = r.idx["L_knee"]
    assert abs(q[k] - 0.5 * 10.0 * 0.001) < 1e-12        # rate-limited to vf * w0 * dt from the measured pose
    assert q[r.idx["torso_yaw"]] == 1.0                    # non-leg joints untouched
    r.d.qpos[:] = 0.0
    r.calls.clear()
    T5.install(stub_r := stub(), dict(vf=100.0, ef=0.4, vs=0.8, kg=0.0))
    stub_r.step(q_ref)
    q, _, _ = stub_r.calls[-1]
    assert abs(q[k] - 0.4 * 5.0 / 100.0) < 1e-12           # error clamped to ef * stall / kp
    assert np.all(stub_r.calls[-1][2] == 0.0)


def test_governor_brakes_only_above_threshold():
    r = stub()
    T5.install(r, dict(vf=100.0, ef=10.0, vs=0.8, kg=4.0))
    k = r.idx["R_ankle_pitch"]
    r.d.qvel[k] = 7.0                                      # below 0.8 w0: no brake
    r.step(np.zeros(len(r.names)))
    assert r.calls[-1][2][k] == 0.0
    r.d.qvel[k] = 9.0                                      # 0.9 w0: brake 4 * 5 * 0.1 = 2 N m against the motion
    r.step(np.zeros(len(r.names)))
    assert abs(r.calls[-1][2][k] + 2.0) < 1e-9


def test_per_group_override():
    r = stub()
    T5.install(r, dict(vf=100.0, ef=1.0, knee=dict(ef=0.2)))
    r.step(np.full(len(r.names), 1.0))
    q = r.calls[-1][0]
    assert abs(q[r.idx["L_knee"]] - 0.2 * 5.0 / 100.0) < 1e-12
    assert abs(q[r.idx["L_hip_pitch"]] - 1.0 * 5.0 / 100.0) < 1e-12


def test_activation_counts():
    r = stub()
    T5.install(r, dict(vf=100.0, ef=0.4, vs=0.8, kg=4.0))
    assert T5.activation(r) is None
    r.step(np.zeros(len(r.names)))                         # nothing clipped
    r.step(np.full(len(r.names), 1.0))                     # error clamp clips
    r.d.qvel[r.idx["L_knee"]] = 9.0
    r.step(r.d.qpos.copy())                                # governor brakes
    a = T5.activation(r)
    assert r.tac_stats["ticks"] == 3
    assert abs(a["clamp"] - 1 / 3) < 1e-12 and abs(a["gov"] - 1 / 3) < 1e-12 and abs(a["any"] - 2 / 3) < 1e-12
