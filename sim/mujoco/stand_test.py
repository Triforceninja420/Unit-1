"""Headless standing test for the Unit-1 MuJoCo model (milestone 1).

    python sim/mujoco/stand_test.py [--size M] [--mass-case mid] [--seconds 10] [--png PATH] [--json PATH]

Loads unit1_<size>.xml, puts the robot in the repo's stance pose on a floor plane, holds it with the
position actuators (PD, forcerange = servo stall torque) and reports:
  mass vs the repo budget, pelvis height drift, max actuator torque as % of stall per joint group,
  longest continuous saturation, CoM vs support polygon, peak joint speed vs servo no-load speed.
PASS = loads, pelvis height stays within 10 % of the start, and no actuator is at >= 99 % of its
stall limit for more than 0.5 s continuously. Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "sim"))


def hull2d(pts):
    pts = sorted(set(map(tuple, pts)))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def poly_margin(poly, p):
    """Signed distance (m) from point p to the convex CCW polygon: positive inside (smallest edge distance)."""
    m = 1e9
    for i in range(len(poly)):
        a, b = np.array(poly[i]), np.array(poly[(i + 1) % len(poly)])
        e = b - a
        n = np.array([-e[1], e[0]]) / np.linalg.norm(e)
        m = min(m, float(np.dot(np.array(p) - a, n)))
    return m


def load(size, mass_case):
    import mujoco
    suffix = "" if mass_case == "mid" else f"_{mass_case}"
    xml = os.path.join(HERE, f"unit1_{size}{suffix}.xml")
    meta = json.load(open(xml.replace(".xml", ".meta.json")))
    return mujoco, mujoco.MjModel.from_xml_path(xml), meta, xml


def stand_pose(mujoco, m, meta):
    d = mujoco.MjData(m)
    st = meta["stance"]
    q = {}
    for side in ("L", "R"):
        q[f"{side}_hip_pitch"] = st["q_hip"]
        q[f"{side}_knee"] = st["q_knee"]
        q[f"{side}_ankle_pitch"] = st["q_ankle"]
    ctrl = np.zeros(m.nu)
    for i in range(m.nu):
        jn = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_ACTUATOR, i)[:-4]
        ctrl[i] = q.get(jn, 0.0)
        jid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, jn)
        d.qpos[m.jnt_qposadr[jid]] = ctrl[i]
    d.qpos[3] = 1.0                                   # root quaternion w
    mujoco.mj_forward(m, d)
    # drop the root so the lowest foot-box corner just touches the floor (+0.2 mm)
    zmin = min(float(d.geom_xpos[g][2] - (np.abs(d.geom_xmat[g].reshape(3, 3)) @ m.geom_size[g])[2]) for g in foot_geoms(mujoco, m))
    d.qpos[2] = -zmin + 0.0002
    mujoco.mj_forward(m, d)
    return d, ctrl


def foot_geoms(mujoco, m):
    return [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, f"{s}_{p}_col0") for s in ("L", "R") for p in ["foot"] + [f"toe{i}" for i in range(1, 6)]]


def support_polygon(mujoco, m, d):
    pts = []
    for g in foot_geoms(mujoco, m):
        R = d.geom_xmat[g].reshape(3, 3)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    c = d.geom_xpos[g] + R @ (m.geom_size[g] * np.array([sx, sy, sz]))
                    if c[2] < 0.002:
                        pts.append((c[0], c[1]))
    return hull2d(pts)


def run(size="M", mass_case="mid", seconds=10.0, png=None, quiet=False, kp_scale=None, xml=None):
    """Servo-only standing hold: every actuator runs the harness servo model (PD + torque-speed limit) on the stance
    pose, with the static gravity feed-forward (50/50 load share) refreshed every 10 ms. No balance controller."""
    from harness import Robot
    r = Robot(size, mass_case, xml=xml)
    for grp, f in (kp_scale or {}).items():         # e.g. {"knee": 0.5}: scale kp of one servo group (gain studies)
        for i, a_ in enumerate(r.meta["actuators"]):
            if a_["group"] == grp:
                r.kp[i] *= f
    mujoco, m, meta = __import__("mujoco"), r.m, r.meta
    d = r.reset_stand()
    acts = meta["actuators"]
    n = m.nu
    poly0 = support_polygon(mujoco, m, d)
    com0 = d.subtree_com[1].copy()
    z0 = float(d.qpos[2])
    steps = int(seconds / m.opt.timestep)
    zs = np.zeros(steps)
    tau = np.zeros((steps, n))
    qd = np.zeros((steps, n))
    comx = np.zeros((steps, 2))
    ff = None
    for k in range(steps):
        if k % 10 == 0:
            ff = r.gravity_ff({"L": 0.5, "R": 0.5})
        r.step(r.q_stand, None, ff)
        zs[k] = d.qpos[2]
        tau[k] = r.tau_net
        qd[k] = d.qvel[r.vadr]
        comx[k] = d.subtree_com[1][:2]
    stall = np.array([a["stall_nm"] for a in acts])
    frac = np.abs(tau) / stall
    # longest continuous run at >= 99 % of stall (s)
    dt = m.opt.timestep
    longest = []
    for i in range(n):
        run_ = best = 0
        for x in frac[:, i] >= 0.99:
            run_ = run_ + 1 if x else 0
            best = max(best, run_)
        longest.append(best * dt)
    groups = {}
    for i, a in enumerate(acts):
        groups.setdefault(a["group"], []).append(i)
    sv = meta["servos"]
    grp_rows = []
    for g, idx in groups.items():
        peak = float(frac[:, idx].max())
        rms_last = np.sqrt((tau[steps // 2:, idx] ** 2).mean(axis=0))
        cont = np.array([sv[acts[i]["servo"]]["cont_nm"] for i in idx])
        speed = np.array([sv[acts[i]["servo"]]["noload_rpm"] * 2 * math.pi / 60 for i in idx])
        grp_rows.append(dict(group=g, servo=acts[idx[0]]["servo"], stall_nm=float(stall[idx[0]]), max_tau_nm=float(np.abs(tau[:, idx]).max()),
                             max_pct_stall=100 * peak, rms_over_cont=float((rms_last / cont).max()),
                             peak_speed_pct_noload=float(100 * (np.abs(qd[:, idx]) / speed).max())))
    mass = float(m.body_subtreemass[1])
    fz = 0.0
    f6 = np.zeros(6)
    for ci in range(d.ncon):
        mujoco.mj_contactForce(m, d, ci, f6)
        fz += f6[0]                                   # normal force (contact frame x)
    qvel_end = float(np.linalg.norm(d.qvel[:6]))
    # final pose CoM vs polygon (average of last second)
    com_end = d.subtree_com[1]
    poly = support_polygon(mujoco, m, d) or poly0
    cx = comx[-int(1 / dt):].mean(axis=0)
    margin0 = poly_margin(hull2d(poly0), com0[:2])
    margin_end = poly_margin(hull2d(poly), cx)
    xs = [p[0] for p in poly0]
    ys = [p[1] for p in poly0]
    res = dict(size=size, mass_case=mass_case, mujoco=mujoco.__version__, python=sys.version.split()[0],
               model_mass_kg=mass, pelvis_z0_m=z0, pelvis_z_min_m=float(zs.min()), pelvis_z_max_m=float(zs.max()),
               pelvis_z_end_m=float(zs[-1]), drift_max_pct=float(100 * np.abs(zs - z0).max() / z0),
               drift_end_pct=float(100 * (zs[-1] - z0) / z0),
               com_start_m=[float(x) for x in com0], com_end_xy_m=[float(x) for x in cx],
               support_x_m=[min(xs), max(xs)], support_y_m=[min(ys), max(ys)],
               com_margin_start_mm=1000 * margin0, com_margin_end_mm=1000 * margin_end,
               com_offset_from_ankle_axis_x_mm=1000 * float(cx[0] - np.mean([d.xpos[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, f"{s}_ankle")][0] for s in ("L", "R")])),
               longest_saturation_s=float(max(longest)), saturated_actuators=[acts[i]["joint"] for i in range(n) if longest[i] > 0.5],
               groups=grp_rows, floor_normal_force_n=fz, weight_n=mass * 9.80665, root_speed_end=qvel_end, seconds=seconds, timestep=dt, upright_tilt_deg_end=float(math.degrees(math.acos(np.clip(d.xmat[1].reshape(3, 3)[2, 2], -1, 1)))))
    res["pass"] = bool(res["drift_max_pct"] <= 10.0 and not res["saturated_actuators"] and np.isfinite(zs).all())
    if png:
        render(mujoco, m, d, png)
    return res


def render(mujoco, m, d, path):
    os.environ.setdefault("MUJOCO_GL", "egl")
    import imageio.v2 as imageio
    r = mujoco.Renderer(m, height=960, width=1280)
    cam = mujoco.MjvCamera()
    cam.lookat[:] = [0.0, 0.0, 0.25]
    cam.distance, cam.azimuth, cam.elevation = 0.95, 60, -8
    opt = mujoco.MjvOption()
    opt.geomgroup[:] = [1, 1, 1, 0, 0, 0]        # collision geoms (group 0) + servo boxes off group 3
    r.update_scene(d, camera=cam, scene_option=opt)
    imageio.imwrite(path, r.render())


def print_report(r, meta):
    p = print
    p(f"MuJoCo {r['mujoco']}  Python {r['python']}  model unit1_{r['size']} ({r['mass_case']} mass case)  {r['seconds']} s @ dt {r['timestep']}")
    p(f"total mass {r['model_mass_kg']:.3f} kg")
    p(f"pelvis z start {r['pelvis_z0_m']*1000:.1f} mm  min {r['pelvis_z_min_m']*1000:.1f}  max {r['pelvis_z_max_m']*1000:.1f}  end {r['pelvis_z_end_m']*1000:.1f}  "
      f"max drift {r['drift_max_pct']:.2f} %  end drift {r['drift_end_pct']:+.2f} %  tilt at end {r['upright_tilt_deg_end']:.2f} deg")
    p(f"CoM start {np.round(np.array(r['com_start_m'])*1000,1)} mm; CoM xy last 1 s {np.round(np.array(r['com_end_xy_m'])*1000,1)} mm; "
      f"CoM x vs ankle axes {r['com_offset_from_ankle_axis_x_mm']:+.1f} mm")
    p(f"support polygon x {r['support_x_m'][0]*1000:.1f}..{r['support_x_m'][1]*1000:.1f} mm, y {r['support_y_m'][0]*1000:.1f}..{r['support_y_m'][1]*1000:.1f} mm; "
      f"CoM margin to nearest edge: start {r['com_margin_start_mm']:.1f} mm, end {r['com_margin_end_mm']:.1f} mm")
    p(f"floor normal force {r['floor_normal_force_n']:.1f} N vs weight {r['weight_n']:.1f} N; root speed at end {r['root_speed_end']:.2e} (settled if ~0)")
    p(f"longest saturation (>=99 % stall) {r['longest_saturation_s']:.3f} s; saturated: {r['saturated_actuators'] or 'none'}")
    p(f"{'group':16s}{'servo':14s}{'stall N.m':>10s}{'max N.m':>9s}{'% stall':>9s}{'rms/cont':>10s}{'%no-load':>10s}")
    for g in r["groups"]:
        p(f"{g['group']:16s}{g['servo']:14s}{g['stall_nm']:10.3f}{g['max_tau_nm']:9.3f}{g['max_pct_stall']:9.2f}{g['rms_over_cont']:10.2f}{g['peak_speed_pct_noload']:10.2f}")
    p("RESULT:", "PASS" if r["pass"] else "FAIL")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="M")
    ap.add_argument("--mass-case", default="mid")
    ap.add_argument("--seconds", type=float, default=10.0)
    ap.add_argument("--png")
    ap.add_argument("--json")
    a = ap.parse_args()
    res = run(a.size, a.mass_case, a.seconds, a.png)
    _, _, meta, _ = load(a.size, a.mass_case)
    print_report(res, meta)
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
    sys.exit(0 if res["pass"] else 1)
