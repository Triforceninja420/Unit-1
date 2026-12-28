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


class Playback:
    """Records poses during a run and replays them in real time in the MuJoCo viewer."""

    def __init__(self):
        self.model = None
        self.clips = []

    def begin(self, model, label, speed_mps=0.0, dt=1.0 / 60.0, height_marker_m=None, follow=False, labels=None):
        if self.model is None:
            self.model = model
        self.clips.append({"label": label, "speed": float(speed_mps), "dt": float(dt), "marker": height_marker_m,
                           "frames": [], "follow": bool(follow), "labels": labels if labels is not None else []})

    def add(self, data):
        self.clips[-1]["frames"].append(data.qpos.copy())

    def _box(self, scn, pos, size, rgba):
        if scn.ngeom >= scn.maxgeom:
            return
        mujoco.mjv_initGeom(scn.geoms[scn.ngeom], mujoco.mjtGeom.mjGEOM_BOX, np.asarray(size, dtype=np.float64),
                            np.asarray(pos, dtype=np.float64), np.eye(3).ravel(), np.asarray(rgba, dtype=np.float32))
        scn.ngeom += 1

    def _decorate(self, scn, clip, t, x=0.0):
        scn.ngeom = 0
        if clip.get("follow"):
            # treadmill: robot stays at the origin and the 1 m floor markers scroll past
            off = x % 1.0
            for k in range(-8, 9):
                self._box(scn, (k - off, 0.0, 0.002), (0.015, 1.4, 0.002), (0.75, 0.75, 0.8, 1.0))
            jm = clip.get("jump")
            if jm:
                h = jm["height"]
                self._box(scn, (-1.2, 0.6, h / 2.0), (0.02, 0.02, h / 2.0), (0.2, 0.8, 1.0, 1.0))
                self._box(scn, (-1.2, 0.6, h), (0.25, 0.02, 0.02), (0.2, 0.8, 1.0, 1.0))
                if jm["dist"] > 0.1:
                    for wx, col in ((jm["x0"], (0.2, 1.0, 0.3, 1.0)), (jm["x0"] + jm["dist"], (1.0, 0.3, 0.2, 1.0))):
                        if abs(wx - x) < 12:
                            self._box(scn, (wx - x, 0.0, 0.004), (0.05, 1.6, 0.004), col)
            return
        if clip["speed"] > 0.0:
            offset = (clip["speed"] * t) % 2.0
            for k in range(-6, 7):
                x = k * 2.0 - offset
                self._box(scn, (x, 0.0, 0.002), (0.02, 1.2, 0.002), (0.6, 0.6, 0.65, 1.0))
        if clip["marker"] is not None:
            h = float(clip["marker"])
            self._box(scn, (-0.8, 0.0, h / 2.0), (0.02, 0.02, h / 2.0), (0.2, 0.8, 1.0, 1.0))
            self._box(scn, (-0.8, 0.0, h), (0.03, 0.6, 0.02), (0.2, 0.8, 1.0, 1.0))

    def play(self):
        import time
        clips = [c for c in self.clips if c["frames"]]
        if not clips:
            return
        xml = os.path.join(HERE, "assets", "t800", "human_t800.xml")
        if not os.path.isfile(xml):
            print(f"T-800 model not found at {xml}")
            return
        from showcase import load_t800_model
        model = load_t800_model(xml)
        model.vis.headlight.ambient[:] = 0.30
        model.vis.headlight.diffuse[:] = 0.45
        data = mujoco.MjData(model)
        data.qpos[:] = clips[0]["frames"][0]
        mujoco.mj_kinematics(model, data)
        mujoco.mj_camlight(model, data)
        try:
            view = mujoco.viewer.launch_passive(model, data, show_left_ui=False, show_right_ui=False)
        except Exception as exc:  # no display available
            print(f"Viewer unavailable: {exc}")
            return
        with view.lock():
            view.cam.lookat[:] = (0.0, 0.0, 1.4 if clips[0]["marker"] is not None else 1.0)
            view.cam.distance = 6.5 if clips[0]["marker"] is not None else 4.0
            view.cam.azimuth = 120.0
            view.cam.elevation = -10.0
        print("Replaying in the viewer. Close the window to exit.", flush=True)
        while view.is_running():
            for clip in clips:
                jump = clip["marker"] is not None
                with view.lock():
                    view.cam.lookat[:] = (0.0, 0.0, 1.4 if jump else 1.0)
                    view.cam.distance = 6.5 if jump else 4.0
                start = time.perf_counter()
                for i, q in enumerate(clip["frames"]):
                    if not view.is_running():
                        break
                    text = clip["label"]
                    if clip.get("labels") and i < len(clip["labels"]):
                        text = clip["labels"][i]
                    if hasattr(view, "set_texts"):
                        view.set_texts((mujoco.mjtFontScale.mjFONTSCALE_150, mujoco.mjtGridPos.mjGRID_TOPLEFT, text, ""))
                    with view.lock():
                        data.qpos[:] = q
                        if clip.get("follow"):
                            data.qpos[0] = 0.0
                            jm = clip.get("jump")
                            lift = jm["height"] if jm else 0.0
                            view.cam.lookat[:] = (0.0, 0.0, 1.0 + 0.5 * lift)
                            view.cam.distance = 5.0 + 1.6 * lift
                            view.cam.azimuth = 90.0
                            view.cam.elevation = -6.0
                        mujoco.mj_kinematics(model, data)
                        mujoco.mj_camlight(model, data)
                        self._decorate(view.user_scn, clip, i * clip["dt"], float(q[0]))
                    view.sync()
                    wait = start + (i + 1) * clip["dt"] - time.perf_counter()
                    if wait > 0:
                        time.sleep(wait)
                if clip["marker"] is not None:
                    time.sleep(0.6)
        view.close()


def simulate_run(speed_mps: float = SPRINT_MPS, seconds: float = 12.0, settle_s: float = 3.0, dt: float = 1.0 / 60.0, viewer=False) -> dict:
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
        view = viewer if isinstance(viewer, Playback) else Playback()
        view.begin(runner.model, f"{mode}  {speed_mps * MPH_PER_MPS:.1f} MPH", speed_mps, dt)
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
            view.add(runner.data)
    if view is not None and not isinstance(viewer, Playback):
        view.play()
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
    p.add_argument("--viewer", action="store_true", help="replay the run in the MuJoCo viewer (default in a terminal)")
    p.add_argument("--headless", action="store_true", help="print results without opening the viewer")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    show = args.viewer or (not args.headless and not args.json and sys.stdout.isatty())
    pb = Playback() if show else False
    res = simulate_run(args.speed_mps, args.seconds, viewer=pb)
    if args.json:
        print(json.dumps(res, indent=2))
        if pb:
            pb.play()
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
    if pb:
        pb.play()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
