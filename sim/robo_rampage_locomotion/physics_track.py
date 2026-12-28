"""MuJoCo physics layer for the mocap showcase arc.

The approved mocap poses are the reference. MuJoCo integrates the T-800 with
gravity and foot-ground contact:
  - the 38 joints are driven by finite-torque PD actuators toward the mocap pose
  - pelvis orientation is held near the mocap root orientation by a balance torque
  - pelvis XY follows the mocap travel with a horizontal assist spring
  - pelvis height is NOT driven: it comes from gravity, leg support and contact

So gravity and foot contact are real; joint form, facing and forward travel are
assisted toward the mocap.
"""
from __future__ import annotations

import numpy as np
import mujoco

from physics_running import _build_t800_sim_xml, _build_loco_pd_gains, _rot_err_local


def track(Q, fps=60.0, kz=0.0, dz=0.0):
    model = mujoco.MjModel.from_xml_string(_build_t800_sim_xml(hitboxes=[]))
    model.opt.timestep = 1.0 / 480.0
    data = mujoco.MjData(model)
    kp, kd, tmax = _build_loco_pd_gains()
    kp = kp * 2.0
    kd = kd * 1.5
    tmax = tmax * 2.0

    data.qpos[:] = Q[0]
    data.qvel[:] = 0.0
    mujoco.mj_forward(model, data)

    n_sub = 8
    sub_dt = (1.0 / fps) / n_sub
    model.opt.timestep = sub_dt
    out = np.zeros_like(Q)
    contacts = np.zeros(len(Q), dtype=int)
    dt_frame = 1.0 / fps
    qd_ref = np.zeros(38)
    for i in range(len(Q)):
        ref = Q[i]
        nxt = Q[min(i + 1, len(Q) - 1)]
        prv = Q[max(i - 1, 0)]
        span = dt_frame * (2 if 0 < i < len(Q) - 1 else 1)
        qd_ref = np.clip((nxt[7:] - prv[7:]) / span, -25.0, 25.0)
        vx_ref = (nxt[0] - prv[0]) / span
        for _ in range(n_sub):
            data.qfrc_applied[:] = 0.0
            q_err = ref[7:] - data.qpos[7:]
            qd_err = qd_ref - data.qvel[6:]
            data.qfrc_applied[6:] = np.clip(kp * q_err + kd * qd_err, -tmax, tmax)
            # assisted forward travel and lateral centering
            data.qfrc_applied[0] = 4000.0 * (ref[0] - data.qpos[0]) + 300.0 * (vx_ref - data.qvel[0])
            data.qfrc_applied[1] = -3000.0 * data.qpos[1] - 250.0 * data.qvel[1]
            # vertical support: 0 keeps height purely gravity + contact; >0 adds a compliant spring toward the mocap height
            if kz > 0.0:
                data.qfrc_applied[2] = kz * (ref[2] - data.qpos[2]) - dz * data.qvel[2]
            rot_err = _rot_err_local(data.qpos[3:7], ref[3:7])
            data.qfrc_applied[3:6] = np.clip(2500.0 * rot_err - 200.0 * data.qvel[3:6], -1800.0, 1800.0)
            mujoco.mj_step(model, data)
        out[i] = data.qpos
        contacts[i] = data.ncon
        if not np.all(np.isfinite(data.qpos)) or data.qpos[2] < 0.3:
            # fell: report by leaving the rest as-is marker
            out[i:] = data.qpos
            break
    return out, contacts, model
