"""Headless 18 MPH sprint sim for the Robo Rampage PhysicsRunner.

  python sim/robo_rampage_locomotion/run_sprint.py
  python sim/robo_rampage_locomotion/run_sprint.py --speed-mps 5.36 --seconds 10
  python sim/robo_rampage_locomotion/run_sprint.py --viewer

Forward travel is imposed by this caller. PhysicsRunner keeps the pelvis near the
local origin with a horizontal spring (a treadmill frame) and takes the commanded
speed as move_speed. The distance printed as "imposed_travel_m" is the integral of
that commanded speed, not a distance the physics produced by pushing off the floor.
Joint motion, vertical pelvis motion, contacts and balance are MuJoCo physics
tracking the speed-blended mocap reference.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np
import mujoco
import mujoco.viewer

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from host import StandaloneHost  # noqa: E402
from physics_running import PhysicsRunner  # noqa: E402

MPH_PER_MPS = 2.2369362920544
SPRINT_MPS = 8.05  # 18.01 MPH



def _body_point_velocity(model, data, bid):
    jacp = np.zeros((3, model.nv))
    jacr = np.zeros((3, model.nv))
    mujoco.mj_jac(model, data, jacp, jacr, np.asarray(data.xpos[bid], dtype=np.float64), bid)
    return jacp @ data.qvel


def pelvis_tilt_deg(qpos) -> float:
    w, x, y, z = (float(v) for v in qpos[3:7])
    up_z = 1.0 - 2.0 * (x * x + y * y)
    return math.degrees(math.acos(max(-1.0, min(1.0, up_z))))


def gait_mode_for(speed: float) -> str:
    if speed < 0.18:
        return "idle"
    if speed < 4.0:
        return "walk"
    if speed < 6.7:
        return "jog"
    return "sprint"


def simulate_run(speed_mps: float = SPRINT_MPS, seconds: float = 12.0, settle_s: float = 3.0, dt: float = 1.0 / 60.0, viewer: bool = False) -> dict:
    host = StandaloneHost()
    runner = PhysicsRunner(host)
    mode = gait_mode_for(speed_mps)
    runner.reset_for_qa(mode if mode != "idle" else "idle")
    pos = [0.0, 0.0, 0.0]
    imposed = 0.0
    rows = []
    foot_back = []
    foot_ids = [int(runner.l_foot_bid), int(runner.r_foot_bid)]
    view = None
    if viewer:
        view = mujoco.viewer.launch_passive(runner.model, runner.data)
    n = int(round(seconds / dt))
    for i in range(n):
        pos[0] += speed_mps * dt
        imposed += speed_mps * dt
        host.sim_time += dt
        runner.step(dt, speed_mps, mode, pos, 0.0)
        q = runner.data.qpos
        if (i + 1) * dt >= settle_s:
            zs = [float(runner.data.xpos[b, 2]) for b in foot_ids]
            lower = foot_ids[int(np.argmin(zs))]
            v = _body_point_velocity(runner.model, runner.data, lower)
            foot_back.append(-(float(v[0]) - float(runner.data.qvel[0])))
        rows.append((
            (i + 1) * dt,
            float(q[2]),
            pelvis_tilt_deg(q),
            math.hypot(float(q[0]), float(q[1])),
            float(runner.flight_lift_z),
            float(runner._sim_foot_min_z()),
        ))
        if view is not None:
            view.sync()
    if view is not None:
        view.close()
    a = np.asarray(rows, dtype=np.float64)
    steady = a[a[:, 0] >= settle_s]
    if len(steady) == 0:
        steady = a
    fb = np.asarray(foot_back, dtype=np.float64)
    stance = fb[fb > 0.3 * float(speed_mps)] if speed_mps > 0.18 else fb[:0]
    measured = float(np.median(stance)) if len(stance) else float("nan")
    return {
        "measured_speed_mps": measured,
        "measured_speed_mph": measured * MPH_PER_MPS,
        "measured_speed_method": "median backward speed of the lower (stance) foot relative to the pelvis, steady phase, samples above 30% of commanded speed",
        "measured_speed_samples": int(len(stance)),
        "commanded_speed_mps": float(speed_mps),
        "commanded_speed_mph": float(speed_mps) * MPH_PER_MPS,
        "gait_mode": mode,
        "seconds": float(seconds),
        "settle_s": float(settle_s),
        "cadence_hz": float(runner.cadence_hz(speed_mps)),
        "imposed_travel_m": float(imposed),
        "forward_travel_source": "imposed by the caller through move_speed; the runner anchors pelvis XY near the origin",
        "steady_pelvis_z_min_m": float(steady[:, 1].min()),
        "steady_pelvis_z_max_m": float(steady[:, 1].max()),
        "steady_pelvis_z_mean_m": float(steady[:, 1].mean()),
        "steady_tilt_max_deg": float(steady[:, 2].max()),
        "steady_tilt_mean_deg": float(steady[:, 2].mean()),
        "steady_xy_drift_max_m": float(steady[:, 3].max()),
        "steady_flight_lift_max_m": float(steady[:, 4].max()),
        "steady_foot_clearance_max_m": float(steady[:, 5].max()),
        "trips_triggered": int(runner.trips_triggered),
        "pending_trip": runner.pending_trip_reason,
        "clips_loaded": sorted(runner.clips),
        "body_mass_kg": float(runner.body_mass),
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--speed-mps", type=float, default=SPRINT_MPS)
    p.add_argument("--seconds", type=float, default=12.0)
    p.add_argument("--viewer", action="store_true", help="open the MuJoCo viewer while simulating")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    res = simulate_run(args.speed_mps, args.seconds, viewer=args.viewer)
    if args.json:
        print(json.dumps(res, indent=2))
        return 0
    print("Robo Rampage run sim")
    print(f"  commanded speed: {res['commanded_speed_mps']:.3f} m/s ({res['commanded_speed_mph']:.2f} MPH), gait {res['gait_mode']}")
    print(f"  measured speed: {res['measured_speed_mps']:.3f} m/s ({res['measured_speed_mph']:.2f} MPH)  [stance-foot backward speed relative to the pelvis; forward travel itself is caller-imposed]")
    print(f"  cadence: {res['cadence_hz']:.3f} Hz")
    print(f"  imposed travel: {res['imposed_travel_m']:.2f} m over {res['seconds']:.1f} s (caller-imposed, treadmill frame)")
    print(f"  steady pelvis height: {res['steady_pelvis_z_min_m']:.3f} to {res['steady_pelvis_z_max_m']:.3f} m (mean {res['steady_pelvis_z_mean_m']:.3f})")
    print(f"  steady pelvis tilt: max {res['steady_tilt_max_deg']:.1f} deg, mean {res['steady_tilt_mean_deg']:.1f} deg")
    print(f"  steady XY drift from origin: {res['steady_xy_drift_max_m']:.3f} m")
    print(f"  max flight lift: {res['steady_flight_lift_max_m']:.3f} m, max foot clearance {res['steady_foot_clearance_max_m']:.3f} m")
    print(f"  trips: {res['trips_triggered']}, pending trip: {res['pending_trip']}")
    print(f"  mocap clips loaded: {', '.join(res['clips_loaded'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
