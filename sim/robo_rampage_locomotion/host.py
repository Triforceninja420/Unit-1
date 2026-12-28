"""Minimal stand-in for the game character that PhysicsRunner reads and writes.

PhysicsRunner was written against the live game character. It only needs a few
attributes from it: the neutral pose qpos0, a gait phase, a sim clock, the lead-leg
side, and a MuJoCo model/data pair that it copies its result into. This host
supplies exactly those, so the runner can run outside the game.
"""
from __future__ import annotations

import mujoco

from physics_running import _build_t800_sim_xml


class StandaloneHost:
    def __init__(self):
        self.model = mujoco.MjModel.from_xml_string(_build_t800_sim_xml(hitboxes=[]))
        self.data = mujoco.MjData(self.model)
        mujoco.mj_resetData(self.model, self.data)
        mujoco.mj_forward(self.model, self.data)
        self.qpos0 = self.data.qpos.copy()
        self.gait_phase = 0.0
        self.sim_time = 0.0
        self.bat_carry = False
        self.guard = False
        self.root_pitch = 0.0

    def get_lead_leg_side(self) -> int:
        # Same convention as the game: the more negative hip pitch is the forward leg.
        return 1 if float(self.data.qpos[9]) <= float(self.data.qpos[27]) else -1
