"""Step 2 balance controller: IMU + encoder based ankle / toe / hip strategies (scripted, no learning).

Runs inside gait.execute at the 100 Hz controller tick on measured signals only (sensors.py) and returns a torque
correction added to the gravity feed-forward (on the real servos: a goal-position offset tau / kp, see README).

  Tilt        sensors.TiltEstimator: leg kinematics (loaded foot flat) + BNO085 gyro, complementary filter TAU_C 0.3 s.
              (The IMU orientation alone, 0.05 deg per-sample noise x CoM height, drove the ankle torque: 150 mm/s sway.)
  CoM / vel.  CoM from forward kinematics on that tilt; velocity = finite difference, first-order low-pass TAU_V.
              (A steady-state Kalman filter on the linear inverted pendulum is kept as kf=True: its model is wrong
              side-to-side in double support and brought the 3 Hz limit cycle back, so it is off.)
  DCM error   xi = (c - c_ref) + (v - v_ref) / w0,   w0 = sqrt(g / z_com)          (capture-point form)
  CoP target  dp = K_XI * xi, low-passed (TAU_P), clipped to the support box (heel to toe tip, minus MARGIN)
  Ankle       tau_pitch = + m g w_foot dp_x,  tau_roll = - m g w_foot dp_y  (per foot, load share w_foot), clipped
              so feed-forward + gravity stays under ANKLE_CAP x stall
  Toes        compliant (toe P gain / TOE_SOFT; the STS P gain is a register), baseline grip GRIP x stall keeps the 10
              toe pads loaded (forefoot part of the support polygon). The ankle carries the forward demand alone up to
              TOE_FROM x its cap; above that the toes curl (extra torque = remainder / 5 per toe, up to TOE_CAP x stall).
              No help for backward or sideways tipping beyond the grip: a toe can only push down ahead of the MTP line.
  Hip         trunk damping from the gyro: tau = KH (angle) + DH rate on hip pitch / roll, x (m g z) and x (m g z / w0).
  Gains       apply_gains(): per-size servo D-gain schedule SIZE_DAMPING (standing set) and the compliant toes.
All gains are ESTIMATE (tuned in sim, no hardware data)."""
import math

import numpy as np

G = 9.80665
TAU_V = 0.03          # s, CoM-velocity low-pass (finite difference; the Kalman option kf=True does not use it)
SIG_C = 0.0005        # m, CoM-estimate measurement noise (ESTIMATE from the sensors.py noise model)
SIG_A = 0.05          # m/s^2, process noise
DELAY_S = 0.012       # s, mean IMU age 6.2 ms + command path 6 ms (sensors.py)
TAU_P = (0.10, 0.06)  # s, CoP-target filter (sagittal, lateral)
K_XI = (2.0, 0.5)     # CoP target per DCM error (sagittal, lateral; dimensionless, 1 = critical capture point)
# Per-size servo damping schedule (multiplier on the default D term kv = 0.015 kp, i.e. the servo D-gain register:
# Dynamixel Position D Gain on the hip roll XM540, Feetech D coefficient on the STS3250 ankles). Tuned in the sim at
# 30 s quiet standing, mid and high mass, 3 noise seeds: ESTIMATE. Heavier sizes need more roll damping to keep the
# double-support side-to-side mode (the 3 Hz limit cycle) damped; S falls with the L / HD ankle-pitch value.
SIZE_DAMPING = {"S": dict(roll=4.0, ankle_pitch=1.0), "M": dict(roll=5.0, ankle_pitch=1.0),
                "L": dict(roll=8.0, ankle_pitch=3.5), "HD": dict(roll=8.0, ankle_pitch=3.5),
                "HD-S": dict(roll=7.0, ankle_pitch=2.0), "HD-M": dict(roll=8.0, ankle_pitch=2.0)}
MARGIN = 0.25         # fraction of the sole half-length / half-width kept as margin
ANKLE_CAP = 0.85      # x stall
GRIP = 0.25           # toe baseline flexion torque x stall
TOE_CAP = 0.85        # toe peak x stall
TOE_SOFT = 10.0       # toe position gain divisor (compliant toes)
TOE_FROM = 0.25       # ankle carries the forward demand alone up to this fraction of its cap; the toes curl above it
TOE_REF_STALL = 4.903325   # N.m: the toe threshold is TOE_FROM x ANKLE_CAP x the stock STS3250 stall (1.04 N.m), the same
                           # torque for the stock and the geared ankle (a cap-relative threshold delayed the toes 2.5x with the gear)
KH, DH = 0.0, 0.10    # hip pitch / roll: x m g z per rad, x m g z / w0 per rad/s


def apply_gains(robot, damping=None, toe_soft=TOE_SOFT):
    """Standing gain set, idempotent (always from the built-model gains): per-size servo D-gain schedule on hip roll,
    ankle roll and ankle pitch (SIZE_DAMPING; the implicit damping caps those joint speeds at about
    0.05 / (0.015 x multiplier) rad/s in the sim, so a walking set may differ) and compliant toes (P gain / toe_soft).
    Call before settle so the robot settles on the gains it will stand with; Balance() calls it again (no-op)."""
    m = robot.m
    dmp = dict(damping if damping is not None else SIZE_DAMPING.get(robot.meta["size"], SIZE_DAMPING["M"]))
    if not hasattr(robot, "_base_gains"):
        robot._base_gains = (m.dof_damping.copy(), robot.kv.copy(), robot.kp.copy())
    m.dof_damping[:], robot.kv[:], robot.kp[:] = (x.copy() for x in robot._base_gains)
    for i, n in enumerate(robot.names):
        f = dmp["roll"] if ("hip_roll" in n or "ankle_roll" in n) else dmp["ankle_pitch"] if "ankle_pitch" in n else 1.0
        if f != 1.0:
            m.dof_damping[robot.vadr[i]] *= f
            robot.kv[i] *= f
        if toe_soft and toe_soft != 1 and "_toe" in n:
            robot.kp[i] /= toe_soft
    return dmp


class Balance:
    def __init__(self, robot, pl, k_xi=K_XI, tau_v=TAU_V, tau_p=TAU_P, kh=KH, dh=DH, grip=GRIP, toe_cap=TOE_CAP,
                 toe_soft=TOE_SOFT, ankle_cap=ANKLE_CAP, use_toes=True, lateral=True, kf=False, sig_c=SIG_C, sig_a=SIG_A,
                 delay=DELAY_S, tilt=True, tau_c=None, damping=None, toe_from=TOE_FROM, relax_m=0.0):
        self.r = robot
        m = robot.m
        self.M = float(m.body_subtreemass[1])
        self.z = float(robot.com()[2])
        self.w0 = math.sqrt(G / self.z)
        self.k_xi = np.broadcast_to(np.asarray(k_xi, float), (2,)).copy()
        self.tau_v = np.broadcast_to(np.asarray(tau_v, float), (2,)).copy()   # per axis (x sagittal, y lateral)
        self.tau_p = np.broadcast_to(np.asarray(tau_p, float), (2,)).copy()
        self.kh, self.dh = kh, dh
        self.grip, self.toe_cap, self.ankle_cap = grip, toe_cap, ankle_cap
        self.use_toes, self.lateral = use_toes, lateral
        self.toe_from, self.relax_m = toe_from, relax_m
        # servo D-gain schedule (standing set; a walking set may differ: the implicit damping caps joint speed at
        # about 0.05 / (0.015 x multiplier) rad/s in the sim)
        self.damping = apply_gains(robot, damping, toe_soft if use_toes else 1.0)
        import sensors as SN
        self.tilt = SN.TiltEstimator(robot, tau_c) if tilt else None
        self.c_prev = None
        self.kf, self.delay = kf, delay
        self.x = np.zeros((2, 2))          # [axis][e, v]
        self.dp_applied = np.zeros(2)
        self.Kk = None
        self._kf_setup(0.01, sig_c, sig_a)
        self.v = np.zeros(2)
        self.dp = np.zeros(2)
        self.rate = np.zeros(2)
        I = robot.idx
        self.ia = {s: (I[f"{s}_ankle_pitch"], I[f"{s}_ankle_roll"]) for s in "LR"}
        self.ih = {s: (I[f"{s}_hip_pitch"], I[f"{s}_hip_roll"]) for s in "LR"}
        self.it = {s: [I[f"{s}_toe{k}"] for k in range(1, 6)] for s in "LR"}
        # sole geometry in the foot frame (from the collision boxes): heel, MTP, toe tip x; half width
        g0 = robot.foot_col[0]
        hx = m.geom_size[g0][0]
        cx = m.geom_pos[g0][0]
        self.heel_x, self.mtp_x = cx - hx, cx + hx
        tg = robot.foot_col[1]
        self.tip_x = self.mtp_x + 2 * m.geom_size[tg][0]
        self.half_w = m.geom_size[g0][1]
        self.ank_x = 0.0       # ankle axis is the foot-body origin
        self.log = dict(dp=[], toe=[])

    def _kf_setup(self, dt, sig_c, sig_a):
        w2 = self.w0 ** 2
        self.A = np.array([[1.0, dt], [w2 * dt, 1.0]])
        self.Bu = np.array([0.0, -w2 * dt])
        Q = sig_a ** 2 * np.array([[dt ** 4 / 4, dt ** 3 / 2], [dt ** 3 / 2, dt ** 2]])
        R = sig_c ** 2
        P = np.eye(2) * 1e-4
        for _ in range(2000):
            Pp = self.A @ P @ self.A.T + Q
            K = Pp[:, 0] / (Pp[0, 0] + R)
            P = Pp - np.outer(K, Pp[0, :])
        self.Kk = K

    def torques(self, com_meas, com_ref, v_ref, R_meas, gyro, yaw, wl, dt, feet_xy):
        """Torque correction (n_act,) for this tick. com_* are world xy; v_ref planned CoM velocity xy;
        feet_xy = {side: planned ankle (foot-origin) position xy}."""
        r = self.r
        out = np.zeros(len(r.names))
        Ryaw = np.array([[math.cos(yaw), -math.sin(yaw)], [math.sin(yaw), math.cos(yaw)]])
        c = Ryaw.T @ com_meas
        if self.c_prev is None:
            self.c_prev = c.copy()
        e_meas = c - Ryaw.T @ com_ref
        if self.kf:
            for ax in range(2):
                xp = self.A @ self.x[ax] + self.Bu * self.dp_applied[ax]
                self.x[ax] = xp + self.Kk * (e_meas[ax] - xp[0])
            # predict forward over the delay with the pendulum model (dp held)
            e = np.zeros(2)
            vv = np.zeros(2)
            for ax in range(2):
                x = self.x[ax].copy()
                n = max(1, int(round(self.delay / 0.001)))
                for _ in range(n):
                    x = x + 0.001 * np.array([x[1], self.w0 ** 2 * (x[0] - self.dp_applied[ax])])
                e[ax], vv[ax] = x
            self.v = vv
            xi = e + self.v / self.w0 - 0 * v_ref
        else:
            a = dt / (self.tau_v + dt)
            self.v = (1 - a) * self.v + a * (c - self.c_prev) / dt
            self.c_prev = c.copy()
            e = e_meas
            xi = e + (self.v - Ryaw.T @ v_ref) / self.w0
        dp_t = self.k_xi * xi
        if not self.lateral:
            dp_t[1] = 0.0
        ap = dt / (self.tau_p + dt)
        self.dp = (1 - ap) * self.dp + ap * dp_t
        # support box relative to the static CoP (= the CoM ground point at the reference): forward edge reaches the
        # toe tips only through the toes; backward edge the heel
        fwd = (self.tip_x if self.use_toes else self.mtp_x)
        span = fwd - self.heel_x
        lo_x = self.heel_x + MARGIN * span * 0.5
        hi_x = fwd - MARGIN * span * 0.5
        # reference CoP (CoM ground point) relative to the load-weighted ankle, in the yaw frame
        anc = wl * np.asarray(feet_xy["L"]) + (1 - wl) * np.asarray(feet_xy["R"])
        p0 = Ryaw.T @ (np.asarray(com_ref) - anc)
        dp = self.dp.copy()
        dp[0] = float(np.clip(dp[0], lo_x - p0[0], hi_x - p0[0]))
        hw = (1 - MARGIN) * self.half_w
        dp[1] = float(np.clip(dp[1], -hw, hw))
        out_dp = dp.copy()
        w = {"L": wl, "R": 1 - wl}
        mg = self.M * G
        # gyro: body-frame rates -> pitch / roll rate of the pelvis (small-angle)
        a2 = dt / (0.01 + dt)
        self.rate = (1 - a2) * self.rate + a2 * np.array([gyro[1], gyro[0]])
        Rrel = np.array([[math.cos(yaw), math.sin(yaw), 0], [-math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]]) @ R_meas
        pitch = math.atan2(Rrel[0, 2], Rrel[2, 2])
        roll = math.atan2(-Rrel[1, 2], Rrel[2, 2])
        toe_t = {}
        for s in "LR":
            ip, ir = self.ia[s]
            tx = mg * w[s] * dp[0]
            ty = -mg * w[s] * dp[1]
            # toes: share of the forward CoP shift beyond the MTP band goes through the toes (curl / push)
            ts = 0.0
            if self.use_toes and w[s] > 0.05:        # toes relax on an unloaded (swing) foot
                stall_t = r.stall[self.it[s][0]]
                need = max(0.0, tx - self.ankle_cap * min(r.stall[ip], TOE_REF_STALL) * self.toe_from)   # ankle alone up to 1.04 N.m
                # relax_m (option, off): grip fades as the CoP target moves back; tested 0.005 and 0.02 m, it adds
                # a CoP-dependent toe torque that raised sway to 4.5-760 mm/s, so it is not used
                g = self.grip * float(np.clip(1.0 + dp[0] / self.relax_m, 0.0, 1.0)) if self.relax_m else self.grip
                ts = g * stall_t + need / 5.0
                if getattr(r, "toe_shin", False) and r.toe_share > 0:
                    # shin-anchored tendons: route a share of the ankle's sagittal moment (static + feedback) through the
                    # toe lines; the ankle feed-forward drops by the tendon moment T x r_ankle
                    tot = mg * w[s] * (p0[0] + dp[0])
                    T = float(np.clip(r.toe_share * tot / r.toe_r_ankle, 0.0, 5 * (self.toe_cap * stall_t - ts) / r.toe_r_mtp))
                    ts += T * r.toe_r_mtp / 5.0
                    out[ip] -= T * r.toe_r_ankle
                ts = min(ts, self.toe_cap * stall_t)
                for i in self.it[s]:
                    out[i] += ts * r.stall[i] / stall_t     # equal fraction of stall per toe (big toe has the same servo)
            cap_p = self.ankle_cap * r.stall[ip]
            out[ip] += float(np.clip(tx, -cap_p, cap_p))
            cap_r = self.ankle_cap * r.stall[ir]
            out[ir] += float(np.clip(ty, -cap_r, cap_r))
            hp, hr = self.ih[s]
            mgz = mg * self.z
            out[hp] += 0.5 * (self.kh * mgz * pitch + self.dh * mgz / self.w0 * self.rate[0])
            out[hr] += -0.5 * (self.kh * mgz * roll + self.dh * mgz / self.w0 * self.rate[1])
            toe_t[s] = ts
        self.dp_applied = dp.copy()
        self.log["dp"].append(out_dp)
        self.log["toe"].append([toe_t["L"], toe_t["R"]])
        return out
