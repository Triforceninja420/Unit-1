"""Scripted walking / turning: footstep plan -> ZMP reference -> preview-control CoM -> leg IK -> servo targets."""
import math

import numpy as np

import collections

import sensors as SN
from harness import Preview, rotz

ROLL_SIGN = -1.0   # sign of ankle-roll correction per +y CoM error (checked in sim)


def plan(robot, steps, t_ss, t_ds, t_start=1.0, t_end=1.5, lift=0.02, zmp_fwd=0.02, arm_amp=0.0, dt=0.01, zmp_in=0.0):
    """steps: list of (side, x, y, yaw) absolute ankle targets for each swing foot, in order.
    Returns dict of time series at dt: t, com xy ref, pelvis yaw, foot targets {side: (pos (T,3), yaw (T,))}, support phase."""
    pel0, R0, feet0, com0 = robot.stand_kinematics()
    foot = {s: [feet0[s][0].copy(), 0.0] for s in ("L", "R")}
    seg = []          # (duration, kind, data)
    zmp_pts = []      # list of (t, zx, zy) knots

    def zpos(s):
        # zmp_in: the single-support ZMP sits this far inside the ankle (toward the other foot), so the lateral CoM
        # swing is smaller and does not overshoot past the stance foot (step 5)
        p, yaw = foot[s]
        return p[:2] + rotz(yaw)[:2, :2] @ np.array([zmp_fwd, -zmp_in if s == "L" else zmp_in])

    t = 0.0
    zmp_pts.append((0.0, com0[0], com0[1]))
    events = []
    # initial shift onto the first support foot
    sup = "R" if steps[0][0] == "L" else "L"
    t += t_start
    zmp_pts.append((t, *zpos(sup)))
    swing_tracks = []
    for side, x, y, yaw in steps:
        sup = "R" if side == "L" else "L"
        start = foot[side][0].copy(), foot[side][1]
        end = np.array([x, y, start[0][2]]), yaw
        zmp_pts.append((t + t_ss, *zpos(sup)))
        swing_tracks.append((side, t, t + t_ss, start, end))
        events.append((t, side, "lift"))
        t += t_ss
        foot[side] = [end[0], end[1]]
        events.append((t, side, "land"))
        # double support: move ZMP to the new support (the foot that just landed)
        t += t_ds
        zmp_pts.append((t, *zpos(side)))
    # final: ZMP to the middle of both feet
    mid = 0.5 * (zpos("L") + zpos("R"))
    t += t_ds
    zmp_pts.append((t, *mid))
    t += t_end
    zmp_pts.append((t, *mid))
    T = int(t / dt) + 1
    ts = np.arange(T) * dt
    kt = np.array([p[0] for p in zmp_pts])
    zx = np.interp(ts, kt, [p[1] for p in zmp_pts])
    zy = np.interp(ts, kt, [p[2] for p in zmp_pts])
    pv = Preview(com0[2], dt=dt)
    cx = pv.run(zx, com0[0])[:, 0]
    cy = pv.run(zy, com0[1])[:, 0]
    # foot tracks
    fp = {s: np.repeat(feet0[s][0][None], T, 0) for s in ("L", "R")}
    fy = {s: np.zeros(T) for s in ("L", "R")}
    last = {s: (feet0[s][0], 0.0, 0.0) for s in ("L", "R")}
    for side, t0, t1, (p0, y0), (p1, y1) in swing_tracks:
        i0, i1 = int(round(t0 / dt)), int(round(t1 / dt))
        for i in range(i0, T):
            if i <= i1:
                ph = (i - i0) / max(1, i1 - i0)
                sm = 0.5 - 0.5 * math.cos(math.pi * ph)
                fp[side][i] = p0 + (p1 - p0) * sm + np.array([0, 0, lift * math.sin(math.pi * ph)])
                fy[side][i] = y0 + (y1 - y0) * sm
            else:
                fp[side][i] = p1
                fy[side][i] = y1
    pel_yaw = 0.5 * (fy["L"] + fy["R"])
    # arm swing: opposite to the same-side leg (shoulder pitch, + = backward)
    arm = {s: np.zeros(T) for s in ("L", "R")}
    if arm_amp:
        for s in ("L", "R"):
            # foot x relative to the pelvis, normalized
            rel = fp[s][:, 0] - cx
            arm[s] = arm_amp * np.clip(rel / (np.abs(rel).max() + 1e-9), -1, 1)
    return dict(t=ts, com=np.stack([cx, cy], 1), zmp=np.stack([zx, zy], 1), yaw=pel_yaw, foot=fp, foot_yaw=fy,
                events=events, pelvis_minus_com=(pel0[:2] - com0[:2]), pel_z=pel0[2], R0=R0, arm=arm, feet0=feet0,
                swing=swing_tracks, lift=lift)


def execute(robot, pl, extra=None, feedback=0.0, posture=0.0, ank=(6.0, 0.6), ank_roll=None, gff=1.0, z0=None, log_every=10, sens=None, bal=None,
            step_fb=0.0, step_lim=(0.04, 0.02)):
    """Track a plan. extra(i, q) may modify the reference.
    feedback: CoM error gain on the pelvis target (m/m).  posture: pelvis-tilt gain on the hips (rad/rad).
    ank = (kp rad/m, kd rad s/m): ankle-strategy stabilizer, adds kp*e + kd*e_dot of the measured-vs-planned CoM
    (expressed in the pelvis-yaw frame) to both ankle pitch references (x error) and ankle roll references (y error).
    All gains are ESTIMATE (tuned in sim, no hardware data).
    step_fb: foot-placement feedback (step 5): the swing foot lands shifted by step_fb x the measured DCM error
    (CoM error + CoM velocity error / w0, from the estimated CoM), ramped in over the swing and clipped to step_lim
    (x, y) m; the stance re-anchoring then keeps the foot where it landed. 0 = off (the plan's footholds).
    sens: a sensors.Sensors object. When given, the controller sees only what the robot can measure (delayed, quantized
    encoders and the delayed, noisy BNO085 orientation; CoM estimated from those by kinematics, anchored on the planned
    stance feet) and its commands reach the servos after the bus delay (sensors.py). When None, the old ideal sensing."""
    m, d = robot.m, robot.d
    dt_c = pl["t"][1] - pl["t"][0]
    n_sub = int(round(dt_c / m.opt.timestep))
    q = robot.q_stand.copy()
    z0 = z0 or d.qpos[2]
    log = dict(t=[], com=[], pel=[], ff=[], cop=[], q=[], tilt=[], yaw=[], qref=[], tau=[], qd=[])
    prev = q.copy()
    fell = False
    ank_roll = ank if ank_roll is None else ank_roll
    foff = {s: np.zeros(3) for s in ("L", "R")}
    anchored = {s: True for s in ("L", "R")}
    e_prev = None
    pend = collections.deque()
    soff = {s_: np.zeros(3) for s_ in ("L", "R")}
    xi_e = np.zeros(2)
    ce_prev, ve = None, np.zeros(2)
    w0 = math.sqrt(9.81 / max(robot.com()[2], 0.05))
    swin = {}
    for side_, t0_, t1_, _, _ in pl.get("swing", []):
        swin.setdefault(side_, []).append((int(round(t0_ / dt_c)), int(round(t1_ / dt_c))))
    if sens is not None:
        sens.hist.clear()
        sens.record()
        for _ in range(sens.cmd_lag):
            pend.append((q.copy(), np.zeros_like(q), None))
    for i in range(len(pl["t"])):
        yaw = pl["yaw"][i]
        Rp = rotz(yaw) @ pl["R0"]
        com_ref = pl["com"][i]
        wl = _load_share(pl, i)
        if sens is None:
            com_meas = robot.com()[:2]
            R_meas = d.xmat[1].reshape(3, 3)
            _gyro = d.qvel[3:6].copy()
            kin_feet = None
        else:
            q_meas = sens.joints()
            R_meas, _gyro = sens.imu()
            if bal is not None and getattr(bal, "tilt", None) is not None:
                st = "L" if wl >= 0.5 else "R"
                R_meas = bal.tilt.update(q_meas, _gyro, st, pl["foot_yaw"][st][i], yaw, dt_c)
            sup = {s_: pl["foot"][s_][i] + foff[s_] for s_ in ("L", "R")}
            c3, kin_feet = SN.estimate_com(robot, q_meas, R_meas, sup, wl)
            com_meas = c3[:2]
        if step_fb:
            ce = com_meas - com_ref
            if ce_prev is not None:
                a_ = dt_c / (0.03 + dt_c)
                ve = (1 - a_) * ve + a_ * (ce - ce_prev) / dt_c
            ce_prev = ce.copy()
            xi_e = ce + ve / w0
        off = rotz(yaw)[:2, :2] @ pl["pelvis_minus_com"]
        pxy = com_ref + off - feedback * (com_meas - com_ref)
        pz = pl["pel_z"][i] if np.ndim(pl["pel_z"]) else pl["pel_z"]     # a plan may lower the pelvis (array)
        ppos = np.array([pxy[0], pxy[1], pz])
        tg = []
        for s in ("L", "R"):
            # stance-foot re-anchoring: while the plan holds a foot still, target where it actually is (xy), so the
            # closed chain does not fight itself after small slips; the offset bleeds off during the next swing
            moving = i > 0 and np.linalg.norm(pl["foot"][s][i] - pl["foot"][s][i - 1]) > 1e-9
            if step_fb and s in swin:
                for i0_, i1_ in swin[s]:
                    if i0_ <= i <= i1_:
                        ph = (i - i0_) / max(1, i1_ - i0_)
                        tgt = np.clip(step_fb * xi_e, -np.asarray(step_lim), np.asarray(step_lim))
                        if ph < 0.75:      # track the DCM error until late swing, then hold for the landing
                            soff[s] = np.array([tgt[0], tgt[1], 0.0]) * min(1.0, ph / 0.5)
                        break
                else:
                    soff[s] = np.zeros(3)
            if not moving:
                if not anchored[s]:
                    if kin_feet is None:
                        meas = d.xpos[robot.body(f"{s}_foot")]
                    else:   # landed foot seen through the kinematics from the other (stance) foot
                        o = "R" if s == "L" else "L"
                        meas = pl["foot"][o][i] + foff[o] + kin_feet[s] - kin_feet[o]
                    foff[s] = np.array([meas[0] - pl["foot"][s][i][0], meas[1] - pl["foot"][s][i][1], 0.0])
                    anchored[s] = True
            else:
                anchored[s] = False
                foff[s] = foff[s] * 0.97
            tg.append((f"{s}_foot", robot.leg_joints(s), pl["foot"][s][i] + foff[s] + (soff[s] if moving else 0.0), rotz(pl["foot_yaw"][s][i]) @ pl["feet0"][s][1], np.zeros(3)))
        q = robot.ik(ppos, Rp, q, tg, iters=8)
        for s in ("L", "R"):
            q[robot.idx[f"{s}_shoulder_pitch"]] = pl["arm"][s][i]
        # posture feedback (IMU-style): rotate both hips against the measured pelvis pitch / roll (gain ESTIMATE)
        Rrel = (rotz(yaw)).T @ R_meas
        pitch = math.atan2(Rrel[0, 2], Rrel[2, 2])
        roll = math.atan2(-Rrel[1, 2], Rrel[2, 2])
        if posture:
            for s in ("L", "R"):
                q[robot.idx[f"{s}_hip_pitch"]] += posture * pitch
                q[robot.idx[f"{s}_hip_roll"]] += posture * roll
        if ank and (ank[0] or ank[1]):
            e = rotz(yaw)[:2, :2].T @ (com_meas - com_ref)
            ed = np.zeros(2) if e_prev is None else (e - e_prev) / dt_c
            e_prev = e
            for s in ("L", "R"):
                q[robot.idx[f"{s}_ankle_pitch"]] += ank[0] * e[0] + ank[1] * ed[0]
                q[robot.idx[f"{s}_ankle_roll"]] += ROLL_SIGN * (ank_roll[0] * e[1] + ank_roll[1] * ed[1])
        if extra:
            q = extra(i, q)
        qc = q + robot.toe_compensation(robot.d.qpos[robot.qadr] if sens is None else q_meas)   # command incl. toe sheath compensation
        tff = None
        if gff:
            # planned load share from the ZMP reference between the two planned feet (a measured share was tried
            # and gave positive feedback: unloading a foot raised the other leg's roll torque and threw the body out)
            frac = {"L": wl, "R": 1 - wl}
            # from the measured state when sensing is modelled (robot.k was posed by estimate_com)
            tff = gff * robot.gravity_ff(frac, data=None if sens is None else robot.k)
        if bal is not None:
            v_ref = (pl["com"][i] - pl["com"][i - 1]) / dt_c if i > 0 else np.zeros(2)
            tb = bal.torques(com_meas, com_ref, v_ref, R_meas, _gyro, yaw, wl, dt_c,
                             {s_: (pl["foot"][s_][i] + foff[s_])[:2] for s_ in ("L", "R")})
            tff = tb if tff is None else tff + tb
        qd = (qc - prev) / dt_c
        for k in range(n_sub):
            a = (k + 1) / n_sub
            if sens is None:
                robot.step(prev + a * (qc - prev), qd, tff)
            else:
                pend.append((prev + a * (qc - prev), qd, tff))
                qr, qdr, tf = pend.popleft()
                robot.step(qr, qdr, tf)
                sens.record()
        prev = qc.copy()
        if i % (log_every // 10 or 1) == 0:
            ff, cop, _ = robot.foot_forces()
            log["t"].append(d.time)
            log["com"].append(robot.com())
            log["pel"].append(d.qpos[:3].copy())
            log["ff"].append([ff["L"], ff["R"]])
            log["cop"].append(cop if cop is not None else np.full(2, np.nan))
            log["q"].append(d.qpos[robot.qadr].copy())
            log["qref"].append(q.copy())
            log["tau"].append(robot.tau_net.copy())     # delivered servo torque (damping included; step 5)
            log["qd"].append(d.qvel[robot.vadr].copy())
            log["tilt"].append(robot.tilt_deg())
            R = d.xmat[1].reshape(3, 3)
            log["yaw"].append(math.atan2(R[1, 0], R[0, 0]))
        if robot.fallen(z0):
            fell = True
            break
    return {k: np.array(v) for k, v in log.items()}, fell


def _load_share(pl, i):
    """Planned share of weight on the left foot, from the ZMP reference between the two planned feet."""
    pLf, pRf = pl["foot"]["L"][i], pl["foot"]["R"][i]
    if pLf[2] > pl["feet0"]["L"][0][2] + 1e-4:
        return 0.0
    if pRf[2] > pl["feet0"]["R"][0][2] + 1e-4:
        return 1.0
    dv = pLf[:2] - pRf[:2]
    return float(np.clip(np.dot(pl["zmp"][i] - pRf[:2], dv) / max(np.dot(dv, dv), 1e-9), 0, 1))


def hold_plan(robot, T, com_fn=None, arm_fn=None, dt=0.01):
    """A no-stepping plan for the pose tests: feet stay at the stance pose; com_fn(t) -> CoM xy target (default: the
    stance CoM); arm_fn(t) -> {side: shoulder pitch} (default 0). The ZMP reference is set equal to the CoM target
    (quasi-static) and is only used for the feed-forward load share."""
    pel0, R0, feet0, com0 = robot.stand_kinematics()
    ts = np.arange(int(T / dt) + 1) * dt
    com = np.array([com_fn(t) if com_fn else com0[:2] for t in ts])
    arm = {s: np.array([arm_fn(t)[s] if arm_fn else 0.0 for t in ts]) for s in ("L", "R")}
    foot = {s: np.repeat(feet0[s][0][None], len(ts), 0) for s in ("L", "R")}
    return dict(t=ts, com=com, zmp=com.copy(), yaw=np.zeros(len(ts)), foot=foot,
                foot_yaw={s: np.zeros(len(ts)) for s in ("L", "R")}, events=[],
                pelvis_minus_com=(pel0[:2] - com0[:2]), pel_z=pel0[2], R0=R0, arm=arm, feet0=feet0)
