"""Jump button handling and takeoff-speed gating, ported from the Robo Rampage game loop.

Source of the logic (game files, not committed here):
  - play_pbr_street.py: grounded-only, edge-triggered jump with a 0.12 s crouch wind-up.
    Holding the jump button (Space / gamepad X) for at least 0.085 s during that wind-up
    turns the jump into a held ("super") jump; releasing earlier leaves a tap jump.
    After landing there is a 0.18 s cooldown before another jump can start.
  - mujoco_t800.py begin_physics_jump: passes takeoff speed and held flag to
    PhysicsJumper.start_jump, which calls compute_jump_plan.

Speed gates (compute_jump_plan), blended smoothly:
  - standing / walking (<= 6 MPH, 2.65 m/s): small hop
  - jogging (~12 MPH, 5.36 m/s): running leap
  - sprint (~18 MPH, 8.05 m/s): super leap, 1.83 m (6 ft) when held

Tap / hold target heights from compute_jump_plan:
  - walk:  tap 0.35 m, hold 0.62 m
  - jog:   tap 0.65 m, hold 1.15 m
  - sprint: tap 0.91 m, hold 1.83 m
"""
from __future__ import annotations

from physics_jump import compute_jump_plan

WINDUP_S = 0.12
HOLD_THRESHOLD_S = 0.085
LAND_COOLDOWN_S = 0.18
MPH_PER_MPS = 2.2369362920544


class JumpButton:
    """Edge-triggered jump button with the game's wind-up, hold threshold and landing cooldown."""

    def __init__(self):
        self.pending = None          # None | "normal" | "super"
        self.windup = 0.0
        self.hold_t = 0.0
        self.land_cool = 0.0
        self.was_airborne = False
        self.jump_was_held = False

    def update(self, dt: float, jump_pressed_edge: bool, jump_held: bool, grounded: bool, airborne: bool):
        """Advance one frame. Returns "normal", "super" or None when a jump should launch."""
        if self.was_airborne and not airborne:
            self.land_cool = LAND_COOLDOWN_S
        self.was_airborne = bool(airborne)
        self.land_cool = max(0.0, self.land_cool - dt)
        launch = None
        if jump_pressed_edge and grounded and self.land_cool <= 0.0 and self.windup <= 0.0 and self.pending is None:
            self.windup = WINDUP_S
            self.hold_t = 0.0
            self.pending = "normal"
        if self.pending is not None:
            if jump_held:
                self.hold_t += dt
                if self.hold_t >= HOLD_THRESHOLD_S:
                    self.pending = "super"
            if (not grounded) and self.windup > 0.0:
                self.pending = None
                self.windup = 0.0
            else:
                self.windup -= dt
                if self.windup <= 0.0 and grounded:
                    launch = self.pending
                    self.pending = None
                elif self.windup <= 0.0:
                    self.pending = None
        return launch


def plan_for_launch(speed_mps: float, launch: str, button_still_held: bool = False, live_sprint_hold_h: float = 1.83) -> dict:
    """Map a launch kind from JumpButton onto compute_jump_plan, as play_pbr_street.py does."""
    held = (launch == "super") or bool(button_still_held)
    plan = compute_jump_plan(speed_mps, held, live_sprint_hold_h)
    plan["launch"] = launch
    plan["speed_mph"] = float(speed_mps) * MPH_PER_MPS
    return plan
