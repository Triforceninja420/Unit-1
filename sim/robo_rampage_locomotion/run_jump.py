"""Headless Robo Rampage jump sim: speed-gated tap and held jumps, including the 6 ft sprint hold.

  python sim/robo_rampage_locomotion/run_jump.py
  python sim/robo_rampage_locomotion/run_jump.py --speed-mps 8.05 --held
  python sim/robo_rampage_locomotion/run_jump.py --all
  python sim/robo_rampage_locomotion/run_jump.py --speed-mps 8.05 --button-hold-s 0.20
  python sim/robo_rampage_locomotion/run_jump.py --viewer --speed-mps 8.05 --held

Vertical motion is MuJoCo physics: no vertical force is applied to the root.
The legs crouch and push off the floor, gravity governs flight, and the legs
absorb the landing. Airborne joint poses are reference targets for the joint PD
actuators. Horizontal pelvis XY is held near the origin by a soft spring, so this
sim does not produce forward travel during the jump.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import mujoco
import mujoco.viewer

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from host import StandaloneHost  # noqa: E402
from jump_input import JumpButton, plan_for_launch  # noqa: E402
from physics_jump import PhysicsJumper, compute_jump_plan  # noqa: E402
from physics_running import PhysicsRunner  # noqa: E402
from run_sprint import MPH_PER_MPS, Playback, gait_mode_for, pelvis_tilt_deg  # noqa: E402

CASES = (
    (0.00, False),
    (2.65, False),
    (2.65, True),
    (5.36, False),
    (5.36, True),
    (8.05, False),
    (8.05, True),
)


def takeoff_pose(speed_mps: float):
    host = StandaloneHost()
    runner = PhysicsRunner(host)
    mode = gait_mode_for(speed_mps)
    runner.reset_for_qa("idle" if mode == "idle" else mode)
    pos = [0.0, 0.0, 0.0]
    dt = 1.0 / 60.0
    for _ in range(90):
        pos[0] += speed_mps * dt
        host.sim_time += dt
        runner.step(dt, speed_mps, mode, pos, 0.0)
    return runner.data.qpos.copy()


def held_from_button(button_hold_s: float, dt: float = 1.0 / 60.0) -> str | None:
    """Run the ported button logic for a press held button_hold_s seconds."""
    btn = JumpButton()
    t = 0.0
    launch = None
    pressed = True
    # press edge on the first frame, then hold or release
    edge = True
    for _ in range(int(round(1.0 / dt))):
        held = pressed and t < button_hold_s
        launch = btn.update(dt, edge and held, held, grounded=True, airborne=False)
        edge = False
        t += dt
        if launch is not None:
            return launch
        if not held:
            pressed = False
    return launch


def simulate_jump(speed_mps: float, held: bool, dt: float = 1.0 / 60.0, viewer=False, max_s: float = 6.0) -> dict:
    plan = compute_jump_plan(speed_mps, held)
    jumper = PhysicsJumper()
    jumper.start_jump(takeoff_pose(speed_mps), speed_mps=speed_mps, held=held)
    view = None
    if viewer:
        view = viewer if isinstance(viewer, Playback) else Playback()
        label = f"{plan['tier']}  {speed_mps * MPH_PER_MPS:.1f} MPH  {'hold' if held else 'tap'}  target {plan['target_h'] / 0.3048:.1f} ft"
        view.begin(jumper.model, label, 0.0, dt, height_marker_m=float(plan["target_h"]))
    phases = []
    peak_foot = 0.0
    peak_pelvis = 0.0
    peak_com = 0.0
    landed = False
    t = 0.0
    end_tilt = None
    max_air_tilt = 0.0
    for _ in range(int(round(max_s / dt))):
        res = jumper.step(dt)
        t += dt
        peak_foot = max(peak_foot, float(res["foot_z"]), float(jumper.apex_foot_m))
        peak_pelvis = max(peak_pelvis, float(res["pelvis_lift"]), float(jumper.apex_pelvis_m))
        peak_com = max(peak_com, float(jumper.apex_com_m))
        if not phases or phases[-1] != res["phase"]:
            phases.append(res["phase"])
        if res["phase"] == "flight":
            max_air_tilt = max(max_air_tilt, pelvis_tilt_deg(jumper.data.qpos))
        if res["landed_now"]:
            landed = True
        if view is not None:
            view.add(jumper.data)
        if not res["active"]:
            end_tilt = pelvis_tilt_deg(jumper.data.qpos)
            break
    if view is not None and not isinstance(viewer, Playback):
        view.play()
    if end_tilt is None:
        end_tilt = pelvis_tilt_deg(jumper.data.qpos)
    return {
        "speed_mps": float(speed_mps),
        "speed_mph": float(speed_mps) * MPH_PER_MPS,
        "held": bool(held),
        "tier": plan["tier"],
        "target_h_m": float(plan["target_h"]),
        "peak_foot_rise_m": float(peak_foot),
        "peak_pelvis_rise_m": float(peak_pelvis),
        "peak_com_rise_m": float(peak_com),
        "takeoff_vz_mps": float(jumper.takeoff_vz),
        "peak_grf_n": float(jumper.peak_grf_n),
        "phases": phases,
        "landed": bool(landed),
        "finished": not bool(jumper.active),
        "duration_s": float(t),
        "landing_tilt_deg": float(end_tilt),
        "max_flight_tilt_deg": float(max_air_tilt),
        "upright_landing": bool(landed and end_tilt < 35.0 and not jumper.active),
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--speed-mps", type=float, default=8.05)
    p.add_argument("--held", action="store_true")
    p.add_argument("--button-hold-s", type=float, default=None, help="simulate the jump button held this long; >= 0.085 s during the wind-up is a held jump")
    p.add_argument("--all", action="store_true", help="run the standing, walk, jog and sprint tap/hold cases")
    p.add_argument("--viewer", action="store_true", help="replay the jumps in the MuJoCo viewer (default in a terminal)")
    p.add_argument("--headless", action="store_true", help="print results without opening the viewer")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    cli = list(argv) if argv is not None else sys.argv[1:]
    show = args.viewer or (not args.headless and not args.json and sys.stdout.isatty())
    pb = Playback() if show else False
    if args.all or not [a for a in cli if a not in ("--viewer", "--headless")]:
        results = [simulate_jump(s, h, viewer=pb) for s, h in CASES]
    else:
        held = bool(args.held)
        launch = None
        if args.button_hold_s is not None:
            launch = held_from_button(args.button_hold_s)
            plan = plan_for_launch(args.speed_mps, launch or "normal", button_still_held=False)
            held = bool(plan["held"])
        results = [simulate_jump(args.speed_mps, held, viewer=pb)]
        if launch is not None:
            results[0]["button_launch"] = launch
            results[0]["button_hold_s"] = args.button_hold_s

    if args.json:
        print(json.dumps(results if args.all else results[0], indent=2))
        if pb:
            pb.play()
        return 0
    print("Robo Rampage jump sim")
    print("  measured jump height = peak rise from the standing pose (foot, pelvis, centre of mass)")
    for r in results:
        extra = f", button {r['button_launch']}" if "button_launch" in r else ""
        print(
            f"  {r['speed_mph']:5.2f} MPH  {'hold' if r['held'] else 'tap ':4s}  {r['tier']:10s}  "
            f"target {r['target_h_m']:.3f} m  measured jump height: foot {r['peak_foot_rise_m']:.3f} m ({r['peak_foot_rise_m'] / 0.3048:.2f} ft)  "
            f"pelvis rise {r['peak_pelvis_rise_m']:.3f} m  CoM rise {r['peak_com_rise_m']:.3f} m  "
            f"takeoff vz {r['takeoff_vz_mps']:.2f} m/s  landing tilt {r['landing_tilt_deg']:.1f} deg  "
            f"upright {r['upright_landing']}  phases {'>'.join(r['phases'])}{extra}"
        )
    if pb:
        pb.play()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
