"""Trajectory-controller harness for the Unit-1 MuJoCo model.

Servo model (per actuator, applied every physics step):
    tau = kp e + ki integral(e) (anti-windup at 50 % stall) + kv qd_ref, plus joint damping -kv qd (implicit, in the MJCF)   PD, gains ESTIMATE
    if tau and qd have the same sign (motoring):  |tau| <= stall * max(0, 1 - |qd| / w0)
    else (braking):                               |tau| <= stall
  i.e. the linear DC-motor torque-speed line from the manufacturer stall torque to the no-load speed (servos.py).
  The braking cap and the straight-line shape are ESTIMATES (ROBOTIS publishes N-T curves that sit below this line).

Kinematics: damped-least-squares IK on a second MjData (pelvis pose given, legs solved for foot poses, arms for hand
positions). Walking: Kajita cart-table ZMP preview control on the CoM, footstep plan, cosine swing-foot profile.
"""
import json
import math
import os

import mujoco
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
G = 9.80665


def rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def quat_from_mat(R):
    q = np.zeros(4)
    mujoco.mju_mat2Quat(q, np.asarray(R, float).reshape(9))
    return q


class Robot:
    def __init__(self, size="M", mass_case="mid", xml=None):
        suffix = "" if mass_case == "mid" else f"_{mass_case}"
        self.xml = xml or os.path.join(HERE, f"unit1_{size}{suffix}.xml")
        self.meta = json.load(open(self.xml.replace(".xml", ".meta.json")))
        self.m = mujoco.MjModel.from_xml_path(self.xml)
        self.d = mujoco.MjData(self.m)
        self.k = mujoco.MjData(self.m)           # kinematics scratch
        m = self.m
        self.acts = self.meta["actuators"]
        self.names = [a["joint"] for a in self.acts]
        self.jid = {n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n) for n in self.names}
        self.qadr = np.array([m.jnt_qposadr[self.jid[n]] for n in self.names])
        self.vadr = np.array([m.jnt_dofadr[self.jid[n]] for n in self.names])
        self.kp = np.array([a["kp"] for a in self.acts])
        self.kv = np.array([a["kv"] for a in self.acts])
        self.stall = np.array([a["stall_nm"] for a in self.acts])
        self.w0 = np.array([a["noload_rad_s"] for a in self.acts])
        self.lo = np.array([m.jnt_range[self.jid[n]][0] for n in self.names])
        self.hi = np.array([m.jnt_range[self.jid[n]][1] for n in self.names])
        self.idx = {n: i for i, n in enumerate(self.names)}
        self.body = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, n)
        st = self.meta["stance"]
        self.q_stand = np.zeros(len(self.names))
        for s in ("L", "R"):
            self.q_stand[self.idx[f"{s}_hip_pitch"]] = st["q_hip"]
            self.q_stand[self.idx[f"{s}_knee"]] = st["q_knee"]
            self.q_stand[self.idx[f"{s}_ankle_pitch"]] = st["q_ankle"]
        toes = [f"toe{i}" for i in range(1, 6)]
        self.foot_col = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, f"{s}_{p}_col0") for s in ("L", "R") for p in ["foot"] + toes]
        self.foot_bodies = {s: {self.body(f"{s}_foot")} | {self.body(f"{s}_{t}") for t in toes} for s in ("L", "R")}
        self.sat_time = np.zeros(len(self.names))
        self.sat_run = np.zeros(len(self.names))
        # ki = kp x this (1/s). 0 = the factory default: Position I Gain (82) defaults to 0 on the Dynamixel X series and
        # MX(2.0) (ROBOTIS e-Manual control tables), and the Feetech STS default I coefficient is 0. The earlier 3.0 was my
        # own ESTIMATE and was the source of the 1.8 / 3.1 Hz standing limit cycle (446 mm/s CoP sway).
        self.ki_ratio = 0.0
        # gear backlash (step 3, ankles only, build_model --ankle stock / geared): dead band of the full play on the
        # position error (no torque while the output floats inside the play); the encoder sits on the servo output, so
        # it reads the stage input: true angle + the part of the play inside the stage (enc_backlash)
        self.backlash = np.array([a.get("backlash_rad", 0.0) for a in self.acts])
        self.enc_backlash = np.array([a.get("enc_backlash_rad", 0.0) for a in self.acts])
        self.enc_ratio = np.array([a.get("enc_ratio", 1.0) for a in self.acts])
        self.q_ref_last = None
        self.qd_peak = np.zeros(len(self.names))      # peak |joint speed| since reset (rad/s), per physics step
        self.integ = np.zeros(len(self.names))
        self.tau_ff = np.zeros(len(self.names))
        self.tau_net = np.zeros(len(self.names))      # torque the servos deliver (after the clip, damping included)
        # toe tendon coupling (build_model meta toe_drive): ankle pitch / roll bend the sheaths and shift each toe
        td = self.meta.get("toe_drive") or {}
        self.toe_c = float(td.get("coupling_rad_per_rad", 0.0))
        self.toe_comp = True      # controller adds the same term from the measured ankle angles (firmware/NOTES.md method)
        self.toe_ix = np.array([i for i, n in enumerate(self.names) if "_toe" in n], int)
        self.toe_ankle = np.array([[self.idx[f"{self.names[i][0]}_ankle_pitch"], self.idx[f"{self.names[i][0]}_ankle_roll"]] for i in self.toe_ix], int).reshape(-1, 2)
        # toe tendon routing (build_model TOE_TENDON): a shin-anchored line crossing the ankle adds T x r_ankle of
        # plantarflexion at the ankle (applied as a joint force, not ankle-servo torque); optional series spring
        tt = td.get("tendon") or {}
        self.toe_shin = tt.get("anchor") == "shin" and float(tt.get("r_ankle_mm") or 0.0) > 0
        self.toe_r_ankle = float(tt.get("r_ankle_mm") or 0.0) / 1000.0
        self.toe_r_mtp = float(td.get("channel_mm", 2.7)) / 1000.0
        self.toe_share = float(tt.get("share") or 0.0)
        ks = float(tt.get("series_k_n_per_mm") or 0.0)
        if ks > 0 and len(self.toe_ix):     # series spring: rotational stiffness k r^2 in series with the servo P gain
            kr = ks * 1000.0 * self.toe_r_mtp ** 2
            self.kp[self.toe_ix] = self.kp[self.toe_ix] * kr / (self.kp[self.toe_ix] + kr)
        self.toe_side_ankle = {s: (np.array([i for i in self.toe_ix if self.names[i][0] == s], int),
                                   self.vadr[self.idx[f"{s}_ankle_pitch"]]) for s in "LR"} if len(self.toe_ix) else {}
        # passive plantar spring line on the shank (docs/mechanical/TOE_TENDON_REDESIGN.md section 6, sim/toe_tendon_params.json): off unless
        # UNIT1_SPRING_LINE=1 (a study switch, so ankle_margin / standing_check can run both ways). T = ks max(0, x0 - ra (q - q0)),
        # q0 = the settled stance ankle pitch (set on the first step after reset), force T ra on the ankle pitch dof (plantarflexion +),
        # preload x0 = 0.040 N.m/kg x this robot's mass / (ra ks); the ankle feed-forward drops by the same T ra. No toe force
        # (forefoot insertion); the sheath lost motion term is dropped as in the redesign study's reference implementation.
        self.spring_line = os.environ.get("UNIT1_SPRING_LINE") == "1"
        self.sl_m = {"L": 0.0, "R": 0.0}
        self.sl_q0 = None
        if self.spring_line:
            pj = json.load(open(os.path.join(HERE, "..", "toe_tendon_params.json")))
            self.sl_ra, self.sl_ks = float(pj["ra_m"]), float(pj["ks_N_per_mm"]) * 1000.0
            self.sl_T0 = float(pj["preload_moment_per_kg_Nm"]) * float(self.m.body_subtreemass[1]) / self.sl_ra
            self.sl_x0 = self.sl_T0 / self.sl_ks
            self.toe_c = 0.0
        self.leg_joint_set = {n for n in self.names if n[:2] in ("L_", "R_") and any(x in n for x in ("hip", "knee", "ankle"))}

    # ------------------------------------------------------------------ reset
    def reset_stand(self, q=None):
        m, d = self.m, self.d
        mujoco.mj_resetData(m, d)
        self.sl_q0 = None
        self.sl_m = {"L": 0.0, "R": 0.0}
        q = self.q_stand if q is None else q
        d.qpos[self.qadr] = q
        d.qpos[3] = 1.0
        mujoco.mj_forward(m, d)
        zmin = min(float(d.geom_xpos[g][2] - (np.abs(d.geom_xmat[g].reshape(3, 3)) @ m.geom_size[g])[2]) for g in self.foot_col)
        d.qpos[2] = -zmin + 0.0002
        mujoco.mj_forward(m, d)
        self.sat_time[:] = 0
        self.sat_run[:] = 0
        self.integ[:] = 0
        self.tau_ff = np.zeros(len(self.names))
        self.q_ref_last = None
        self.qd_peak[:] = 0
        return d

    # ------------------------------------------------------------------ servo model
    def servo_tau(self, q_ref, qd_ref=None):
        d = self.d
        q = d.qpos[self.qadr]
        qd = d.qvel[self.vadr]
        if qd_ref is None:
            qd_ref = np.zeros_like(q)
        # kv * (-qd) acts through the implicit joint damping in the MJCF; kv * qd_ref is the feed-forward term
        e = q_ref - q
        if self.backlash.any():
            hb = 0.5 * self.backlash
            e = e - np.clip(e, -hb, hb)
        ki = self.kp * self.ki_ratio
        self.integ = np.clip(self.integ + e * self.m.opt.timestep, -0.5 * self.stall / np.maximum(ki, 1e-9), 0.5 * self.stall / np.maximum(ki, 1e-9))
        tau = self.kp * e + ki * self.integ + self.kv * qd_ref + self.tau_ff
        motoring = tau * qd > 0
        lim = np.where(motoring, self.stall * np.clip(1 - np.abs(qd) / self.w0, 0, 1), self.stall)
        out = np.clip(tau, -lim, lim)
        # delivered torque (step 5 reporting fix, Jade's call; dynamics unchanged): the D term -kv qd is applied by
        # MuJoCo's implicit joint damping outside this clip, so the joint receives out - kv qd. Reports used `out`
        # alone, which read kv qd too high on a moving joint (the step 3 weight-shift "roll fight").
        self.tau_net = out - self.kv * qd
        sat = np.abs(out) >= 0.99 * self.stall
        self.sat_run = np.where(sat, self.sat_run + self.m.opt.timestep, 0)
        self.sat_time = np.maximum(self.sat_time, self.sat_run)
        return out

    def step(self, q_ref, qd_ref=None, tau_ff=None):
        if tau_ff is not None:
            if self.spring_line:
                tau_ff = np.array(tau_ff, float)
                for s_ in "LR":
                    tau_ff[self.idx[f"{s_}_ankle_pitch"]] -= self.sl_m[s_]
            self.tau_ff = tau_ff
        q_ref = np.clip(q_ref, self.lo, self.hi)
        if self.toe_c and len(self.toe_ix):
            # sheath lost motion: the spool holds, the toe moves toward extension by c x (|ankle pitch| + |ankle roll|)
            q = self.d.qpos[self.qadr]
            q_ref = q_ref.copy()
            q_ref[self.toe_ix] -= self.toe_c * np.abs(q[self.toe_ankle]).sum(1)
        self.q_ref_last = q_ref
        self.d.ctrl[:] = self.servo_tau(q_ref, qd_ref)
        if self.toe_shin:
            for s, (ti, dof) in self.toe_side_ankle.items():
                T = np.clip(self.tau_net[ti], 0.0, None).sum() / self.toe_r_mtp     # tendon tension (pull only), N
                self.d.qfrc_applied[dof] = T * self.toe_r_ankle
        if self.spring_line:
            qa = self.d.qpos[self.qadr]
            if self.sl_q0 is None:
                self.sl_q0 = {s_: float(qa[self.idx[f"{s_}_ankle_pitch"]]) for s_ in "LR"}
            for s_ in "LR":
                i = self.idx[f"{s_}_ankle_pitch"]
                T = max(0.0, self.sl_ks * (self.sl_x0 - self.sl_ra * (qa[i] - self.sl_q0[s_])))
                self.sl_m[s_] = T * self.sl_ra
                self.d.qfrc_applied[self.vadr[i]] = T * self.sl_ra
        mujoco.mj_step(self.m, self.d)
        np.maximum(self.qd_peak, np.abs(self.d.qvel[self.vadr]), out=self.qd_peak)

    def encoder_pos(self):
        """What the servo encoders read (no delay / quantization): the joint angle, plus the stage play when the
        encoder is on the stage input (geared ankle)."""
        q = self.d.qpos[self.qadr].copy()
        if self.q_ref_last is not None and self.enc_backlash.any():
            hb = 0.5 * self.enc_backlash
            q += np.clip(self.q_ref_last - q, -hb, hb)
        return q

    def toe_compensation(self, q_meas):
        """Spool-command correction for the sheath coupling, from measured ankle angles (0 if toe_comp is off)."""
        out = np.zeros(len(self.names))
        if self.toe_comp and self.toe_c and len(self.toe_ix):
            out[self.toe_ix] = self.toe_c * np.abs(q_meas[self.toe_ankle]).sum(1)
        return out

    def gravity_ff(self, frac, data=None):
        """Static feed-forward torque per actuated joint (the servo 'current feed-forward'; model ESTIMATE).
        frac = {"L": wL, "R": wR}: share of body weight on each foot (measured contact-force fraction).
        A joint holds its distal subtree against gravity ('hang'). A stance-leg joint instead holds the rest of the
        robot above it ('support'); pitch joints blend support/hang by the foot's share w, roll/yaw joints by
        max(0, 2w - 1), because in double support the lateral load is carried by the closed chain (feet push
        sideways), not by the hip/ankle roll servos (checked: double-support standing needs ~0 roll torque)."""
        m, d = self.m, (self.d if data is None else data)
        M = m.body_subtreemass[1]
        com = d.subtree_com[1]
        gz = np.array([0.0, 0.0, -9.81])
        out = np.zeros(len(self.names))
        for k, jn in enumerate(self.names):
            j = self.jid[jn]
            b = m.jnt_bodyid[j]
            ax = d.xaxis[j]
            pj = d.xanchor[j]
            ms = m.body_subtreemass[b]
            hang = -np.dot(np.cross(d.subtree_com[b] - pj, ms * gz), ax)
            out[k] = hang
            if jn in self.leg_joint_set and M - ms > 1e-6:
                w = frac[jn[0]]
                if "roll" in jn or "yaw" in jn:
                    w = max(0.0, 2 * w - 1)
                rr = (M * com - ms * d.subtree_com[b]) / (M - ms) - pj
                sup = np.dot(np.cross(rr, (M - ms) * gz), ax)
                out[k] = w * sup + (1 - w) * hang
            # passive joint spring (knee assist) already supplies -stiffness (q - springref): the servo adds the rest
            if m.jnt_stiffness[j] > 0:
                out[k] -= -m.jnt_stiffness[j] * (d.qpos[m.jnt_qposadr[j]] - m.qpos_spring[m.jnt_qposadr[j]])
        return out

    # ------------------------------------------------------------------ sensing helpers
    def com(self):
        return self.d.subtree_com[1].copy()

    def foot_forces(self):
        """Vertical contact force (N) and CoP contributions per foot."""
        f = {"L": 0.0, "R": 0.0}
        cop = np.zeros(2)
        tot = 0.0
        f6 = np.zeros(6)
        for i in range(self.d.ncon):
            c = self.d.contact[i]
            b = {self.m.geom_bodyid[c.geom1], self.m.geom_bodyid[c.geom2]}
            mujoco.mj_contactForce(self.m, self.d, i, f6)
            fn = f6[0]
            for s in ("L", "R"):
                if b & self.foot_bodies[s]:
                    f[s] += fn
                    cop += fn * c.pos[:2]
                    tot += fn
        return f, (cop / tot if tot > 1e-6 else None), tot

    def tilt_deg(self):
        return math.degrees(math.acos(np.clip(self.d.xmat[1].reshape(3, 3)[2, 2], -1, 1)))

    def fallen(self, z0):
        return self.d.qpos[2] < 0.7 * z0 or self.tilt_deg() > 45

    # ------------------------------------------------------------------ IK
    def _set_kin(self, pelvis_pos, pelvis_R, q):
        k = self.k
        k.qpos[:3] = pelvis_pos
        k.qpos[3:7] = quat_from_mat(pelvis_R)
        k.qpos[self.qadr] = q
        mujoco.mj_kinematics(self.m, k)
        mujoco.mj_comPos(self.m, k)

    def ik(self, pelvis_pos, pelvis_R, q0, targets, iters=40, damp=1e-4):
        """targets: list of (body name, joint names, target pos (3,), target R (3x3) or None, point offset in body (3,))."""
        q = q0.copy()
        m = self.m
        jacp = np.zeros((3, m.nv))
        jacr = np.zeros((3, m.nv))
        for _ in range(iters):
            self._set_kin(pelvis_pos, pelvis_R, q)
            done = True
            for bname, joints, tp, tR, off in targets:
                b = self.body(bname)
                Rb = self.k.xmat[b].reshape(3, 3)
                p = self.k.xpos[b] + Rb @ off
                ep = tp - p
                mujoco.mj_jac(m, self.k, jacp, jacr, p, b)
                cols = [self.vadr[self.idx[j]] for j in joints]
                if tR is not None:
                    qe = np.zeros(4)
                    qc = quat_from_mat(Rb)
                    qt = quat_from_mat(tR)
                    er = np.zeros(3)
                    mujoco.mju_subQuat(er, qt, qc)
                    er = Rb @ er
                    e = np.concatenate([ep, er])
                    Jm = np.vstack([jacp[:, cols], jacr[:, cols]])
                else:
                    e, Jm = ep, jacp[:, cols]
                if np.linalg.norm(e) > 1e-6:
                    done = False
                dq = Jm.T @ np.linalg.solve(Jm @ Jm.T + damp * np.eye(len(e)), e)
                for j, v in zip(joints, dq):
                    i = self.idx[j]
                    q[i] = np.clip(q[i] + v, self.lo[i], self.hi[i])
            if done:
                break
        return q

    def leg_joints(self, s):
        return [f"{s}_hip_yaw", f"{s}_hip_roll", f"{s}_hip_pitch", f"{s}_knee", f"{s}_ankle_pitch", f"{s}_ankle_roll"]

    def arm_joints(self, s):
        return [f"{s}_shoulder_pitch", f"{s}_shoulder_roll", f"{s}_shoulder_yaw", f"{s}_elbow"]

    def stand_kinematics(self):
        """Pelvis pose, foot poses (world) and CoM of the stance pose as placed by reset_stand."""
        d = self.d
        feet = {s: (d.xpos[self.body(f"{s}_foot")].copy(), d.xmat[self.body(f"{s}_foot")].reshape(3, 3).copy()) for s in ("L", "R")}
        return d.qpos[:3].copy(), d.xmat[1].reshape(3, 3).copy(), feet, self.com()


# ---------------------------------------------------------------------- ZMP preview control (Kajita 2003)
class Preview:
    def __init__(self, zc, dt=0.01, horizon=1.6, qe=1.0, r=1e-6):
        self.dt, self.N = dt, int(horizon / dt)
        A = np.array([[1, dt, dt * dt / 2], [0, 1, dt], [0, 0, 1]])
        B = np.array([[dt ** 3 / 6], [dt * dt / 2], [dt]])
        C = np.array([[1, 0, -zc / G]])
        At = np.block([[np.eye(1), C @ A], [np.zeros((3, 1)), A]])
        Bt = np.vstack([C @ B, B])
        Q = np.zeros((4, 4))
        Q[0, 0] = qe
        P = Q.copy()
        for _ in range(5000):
            Pn = At.T @ P @ At - At.T @ P @ Bt @ np.linalg.solve(r + Bt.T @ P @ Bt, Bt.T @ P @ At) + Q
            if np.abs(Pn - P).max() < 1e-12:
                P = Pn
                break
            P = Pn
        K = np.linalg.solve(r + Bt.T @ P @ Bt, Bt.T @ P @ At)
        self.Gi, self.Gx = K[0, 0], K[0, 1:]
        Ac = At - Bt @ K
        It = np.array([[1.0], [0], [0], [0]])
        X = -Ac.T @ P @ It
        gd = [-self.Gi]
        for _ in range(1, self.N):
            gd.append((np.linalg.solve(r + Bt.T @ P @ Bt, Bt.T @ X))[0, 0])
            X = Ac.T @ X
        self.Gd = np.array(gd)
        self.A, self.B, self.C = A, B, C

    def run(self, zmp_ref, x0):
        """zmp_ref: (T,) reference; returns CoM position, velocity, acceleration arrays (T,)."""
        T = len(zmp_ref)
        pad = np.concatenate([zmp_ref, np.full(self.N, zmp_ref[-1])])
        x = np.array([x0, 0.0, 0.0])
        e = 0.0
        out = np.zeros((T, 3))
        for k in range(T):
            p = (self.C @ x)[0]
            e += p - zmp_ref[k]
            u = -self.Gi * e - self.Gx @ x - self.Gd @ pad[k + 1:k + 1 + self.N]
            x = self.A @ x + self.B[:, 0] * u
            out[k] = x
        return out
