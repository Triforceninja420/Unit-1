"""DCM walking and balance controller for Unit-1 (sim; Jade, 2026-12-10). Model-based, scripted, no learning.

Loop: 100 Hz controller tick (firmware LOOP_PERIOD_MS 10) on measured signals (sensors.py: delayed, quantized encoders,
BNO085 gyro, kinematic tilt), commands reach the servos after the 6 ms bus delay. Per tick:

  1. State     CoM from encoders + tilt estimate (sensors.estimate_com, anchored on the stance foot), velocity by a
               filtered difference; DCM xi = c + v / w (LIPM, w = sqrt(g / z_c)).
  2. Plan      footsteps (side, x, y, yaw) with single / double support times; ZMP reference piecewise linear (single
               support: ankle point + a heel-to-toe roll; double support: linear transfer); DCM reference by the exact
               backward solution of xi' = w (xi - p) per linear segment (Englsberger 2015 style), replanned every tick
               from the current footstep list.
  3. DCM law   p_cmd = p_ref + (1 + k_xi / w) (xi_meas - xi_ref), clipped to the stance support box shrunk to the
               ankle torque budget (ANKLE_BUDGET x stall / (m g)): ankle strategy.
  4. Steps     the remaining DCM error moves the swing foot's landing: delta = e^{w tau} (xi_meas - xi_ref)
               (capture-point stepping), clipped to kinematic / collision limits, frozen in late swing; all later
               footsteps shift with it. Step timing adapts: the swing may land early when the error is large.
     Tuned mode (fb="adm", the committed dcm_walk_params.json): the DCM law runs on the commanded LIPM (kept within
               e_max of the reference), the step adjustment uses the measured DCM (step_fb="meas") and the measured
               DCM error offsets the commanded CoM (admittance-style stabilizer x_out = x_c + k_adm (xi_meas - xi_c),
               k_adm < 0, low-passed, clipped): no integrator on measured signals.
  5. CoM cmd   an internal LIPM driven by p_cmd gives the commanded CoM (dynamically consistent with a ZMP inside the
               foot); the pelvis target is that CoM plus the kinematic pelvis-CoM offset of the current IK solution
               (two IK passes per tick, so the swing leg's own mass is accounted for). Trunk upright, hip strategy:
               trunk pitch / roll rate damping on the hips.
  6. Legs      damped least-squares IK (harness.Robot.ik) for both feet; swing foot: minimum-jerk xy and yaw, lift
               profile; servo targets + static gravity feed-forward + ZMP ankle feed-forward.

Servo D-gain (Jade's call): the sim's servo D term is implicit joint damping outside the torque-speed clip, so the
default kv = 0.015 kp caps a joint at stall / (kv + stall / w0) (hip pitch ~2.2 rad/s), below what a 0.5 m/s gait
needs. The walking set lowers the leg D gain (WALK_KV, a servo register: Dynamixel Position D Gain, Feetech D
coefficient). Every number here is a sim ESTIMATE (tuned in sim, no hardware data).
"""
import math

import numpy as np

try:                       # the planner (Plan, min_jerk) imports without MuJoCo, so CI can test it
    import mujoco
    import sensors as SN
except ImportError:        # pragma: no cover
    mujoco = SN = None


def _grav_frame(gv):
    """Rotation taking the simulation world frame to a gravity-aligned frame (gravity along -z): the attitude a real
    IMU reports. Identity on a level floor; on a slope / tilt the sim rotates gravity, so the IMU sees the incline."""
    z = -np.asarray(gv, float)
    z = z / max(np.linalg.norm(z), 1e-12)
    zw = np.array([0.0, 0.0, 1.0])
    v = np.cross(z, zw)
    c = float(np.dot(z, zw))
    if np.linalg.norm(v) < 1e-12:
        return np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx * (1.0 / (1.0 + c))


def rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])

G = 9.80665


def min_jerk(s):
    s = min(max(s, 0.0), 1.0)
    return s * s * s * (10 - 15 * s + 6 * s * s)


def trap_profile(s, a):
    """Trapezoidal-velocity position profile 0 -> 1 over s in [0, 1] with acceleration fraction a (0 < a <= 0.5): the peak
    speed is 1 / (1 - a) x the mean (min-jerk: 1.875 x). Walk pass 3 (retired/docs/sim/WALK_MODE_PASS3.md): the swing hip pitch
    runs at up to 0.8 x its no-load speed with min-jerk, where the servo has little torque left; a flatter profile asks
    for a lower peak speed for the same step."""
    s = min(max(s, 0.0), 1.0)
    a = min(max(a, 1e-3), 0.5)
    v = 1.0 / (1.0 - a)
    if s < a:
        return 0.5 * v * s * s / a
    if s <= 1.0 - a:
        return v * (s - 0.5 * a)
    return 1.0 - 0.5 * v * (1.0 - s) ** 2 / a


class Plan:
    """Footstep list -> ZMP segments -> DCM reference (closed form per linear ZMP segment)."""

    def __init__(self, w):
        self.w = w

    def build(self, t0, p_start, feet, steps, t_start, t_end, roll=(0.0, 0.0), first_ds=None):
        """feet: {side: (xy, yaw)} current; steps: list of dict(side, xy, yaw, t_ss, t_ds).
        Returns nothing; fills self.seg = [(ta, tb, pa, pb)], self.swing = [(side, ta, tb, from(xy,yaw), to(xy,yaw))]."""
        self.steps = [dict(s) for s in steps]
        self.feet_initial = {s: (np.array(feet[s][0], float), float(feet[s][1])) for s in "LR"}
        self.p_start = np.array(p_start, float)
        seg, sw = [], []
        t = t0
        cur = {s: (np.array(feet[s][0], float), float(feet[s][1])) for s in "LR"}

        def zp(s, f):   # ZMP point on foot s at heel-to-toe fraction f (0 = roll[0], 1 = roll[1] ahead of the ankle)
            xy, yaw = cur[s]
            return xy + rotz(yaw)[:2, :2] @ np.array([roll[0] + (roll[1] - roll[0]) * f, 0.0])

        p = np.array(p_start, float)
        if steps:
            sup = "R" if steps[0]["side"] == "L" else "L"
            q = zp(sup, 0.0)
            # smooth (minimum-jerk) ZMP shift onto the first support foot, piecewise linear in 12 pieces, so the
            # reference DCM starts at the standing CoM (a linear ramp would start it p'/w away from it)
            n_ = 12
            for k_ in range(n_):
                a0, a1 = min_jerk(k_ / n_), min_jerk((k_ + 1) / n_)
                seg.append((t + t_start * k_ / n_, t + t_start * (k_ + 1) / n_, p + (q - p) * a0, p + (q - p) * a1))
            t += t_start
            p = q
        for k, st in enumerate(steps):
            sup = "R" if st["side"] == "L" else "L"
            q = zp(sup, 1.0)
            seg.append((t, t + st["t_ss"], p, q))
            sw.append((st["side"], t, t + st["t_ss"], cur[st["side"]], (np.array(st["xy"], float), float(st["yaw"]))))
            t += st["t_ss"]
            cur[st["side"]] = (np.array(st["xy"], float), float(st["yaw"]))
            nxt = steps[k + 1]["side"] if k + 1 < len(steps) else None
            if nxt is not None:
                nsup = "R" if nxt == "L" else "L"     # = st["side"]
                q2 = zp(nsup, 0.0)
            else:
                q2 = 0.5 * (cur["L"][0] + cur["R"][0])
            seg.append((t, t + st["t_ds"], q, q2))
            t += st["t_ds"]
            p = q2
        seg.append((t, t + t_end, p, p))
        t += t_end
        self.seg, self.swing, self.t_final = seg, sw, t
        # backward DCM at segment boundaries
        w = self.w
        xi_end = seg[-1][3].copy()
        self.xi_b = [None] * len(seg)
        x = xi_end
        for i in range(len(seg) - 1, -1, -1):
            ta, tb, pa, pb = seg[i]
            T = max(tb - ta, 1e-9)
            pd = (pb - pa) / T
            # xi(ta) = pa + pd / w + (xi(tb) - pb - pd / w) e^{-w T}
            x = pa + pd / w + (x - pb - pd / w) * math.exp(-w * T)
            self.xi_b[i] = x
        self.feet_final = cur

    def at(self, t):
        """(p_ref, xi_ref) at time t."""
        w = self.w
        for i, (ta, tb, pa, pb) in enumerate(self.seg):
            if t < tb or i == len(self.seg) - 1:
                T = max(tb - ta, 1e-9)
                tt = min(max(t - ta, 0.0), T)
                pd = (pb - pa) / T
                p = pa + pd * tt
                xa = self.xi_b[i]
                xi = p + pd / w + (xa - pa - pd / w) * math.exp(w * tt)
                return p, xi
        raise RuntimeError


# ----------------------------------------------------------------------------------------------- robot additions
SPRING_PARAMS = None


def thigh_spring(size):
    """Thigh-mounted toe spring line (docs/mechanical/TOE_TENDON_REDESIGN.md section 12, sim/toe_tendon_params.json, main 618e86b):
    forefoot insertion, toes off, line through the knee axis (rk = 0). Returns (ks N/m, x0 m, ra m)."""
    import json
    import os
    global SPRING_PARAMS
    if SPRING_PARAMS is None:
        SPRING_PARAMS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "toe_tendon_params.json")))
    p = SPRING_PARAMS
    s = p["sizes"][size]
    return float(s["ks_N_per_mm"]) * 1000.0, float(s["x0_mm"]) / 1000.0, float(p["ra_m"])


def add_thigh_spring(r):
    """Attach the passive spring line to a harness.Robot instance (applied every physics step, like harness's
    UNIT1_SPRING_LINE path but with the per-size rate S 2.5, others 3.0 N/mm). q0 = the settled stance ankle angle."""
    ks, x0, ra = thigh_spring(r.meta["size"])
    r.ts = dict(ks=ks, x0=x0, ra=ra, q0=None, m={"L": 0.0, "R": 0.0})
    base_step = r.step
    ap = {s: r.idx[f"{s}_ankle_pitch"] for s in "LR"}

    def step(q_ref, qd_ref=None, tau_ff=None):
        ts = r.ts
        if tau_ff is not None:      # firmware feed-forward on ankle pitch subtracts the spring moment
            tau_ff = np.array(tau_ff, float)
            for s in "LR":
                tau_ff[ap[s]] -= ts["m"][s]
        q = r.d.qpos[r.qadr]
        if ts["q0"] is None:
            ts["q0"] = {s: float(q[ap[s]]) for s in "LR"}
        for s in "LR":
            T = max(0.0, ts["ks"] * (ts["x0"] - ts["ra"] * (q[ap[s]] - ts["q0"][s])))
            ts["m"][s] = T * ts["ra"]
            r.d.qfrc_applied[r.vadr[ap[s]]] = T * ts["ra"]
        base_step(q_ref, qd_ref, tau_ff)
    r.step = step
    base_reset = r.reset_stand

    def reset_stand(q=None):
        r.ts["q0"] = None
        r.ts["m"] = {"L": 0.0, "R": 0.0}
        r.d.qfrc_applied[:] = 0
        return base_reset(q)
    r.reset_stand = reset_stand
    return r


def set_leg_damping(r, mult):
    """Servo D-gain multiplier per joint group {group: x}; groups: hip_yaw, hip_roll, hip_pitch, knee, ankle_pitch,
    ankle_roll. Changes both the implicit joint damping and kv (they are the same D term in harness)."""
    m = r.m
    if not hasattr(r, "_base_gains"):
        r._base_gains = (m.dof_damping.copy(), r.kv.copy(), r.kp.copy())
    m.dof_damping[:], r.kv[:], r.kp[:] = (x.copy() for x in r._base_gains)
    extra = np.zeros(len(r.names))
    for i, n in enumerate(r.names):
        for g, f in mult.items():
            if n.endswith(g) and n[:2] in ("L_", "R_"):
                # a lower D stays the implicit damping; D above the stock value is applied inside the servo's torque
                # clip (the real servo cannot brake harder than its rating; the implicit damping would)
                base = r.kv[i]
                m.dof_damping[r.vadr[i]] *= min(f, 1.0)
                r.kv[i] *= min(f, 1.0)
                extra[i] = base * max(f - 1.0, 0.0)
        if "_toe" in n:
            r.kp[i] /= 10.0          # compliant toes (balance.TOE_SOFT)
    r.kv_extra = extra
    if extra.any() and not getattr(r, "_kv_extra_wrapped", False):
        base_step = r.step

        def step(q_ref, qd_ref=None, tau_ff=None):
            if r.kv_extra.any():
                qd = r.d.qvel[r.vadr]
                tau_ff = (np.zeros(len(r.names)) if tau_ff is None else np.array(tau_ff, float)) - r.kv_extra * qd
            base_step(q_ref, qd_ref, tau_ff)
        r.step = step
        r._kv_extra_wrapped = True


# ----------------------------------------------------------------------------------------------- controller
DEFAULT = dict(
    k_xi=3.0,            # 1/s DCM convergence (p_cmd gain 1 + k_xi / w)
    ankle_budget=0.6,    # x stall: ZMP offset the ankle may be asked for (static), the rest goes to stepping
    roll=(0.0, 0.0),     # single-support ZMP heel-to-toe roll, m ahead of the ankle (start, end), x size scale
    step_gain=1.0,       # capture-point step adjustment gain
    freeze=0.7,          # swing phase after which the landing is frozen
    lift=0.025,          # swing lift, m (x size scale)
    pel_drop=0.0,        # pelvis lowered from the stance height, m (used when knee_nom is None)
    knee_nom=None,       # deg: walking stance knee flexion (pelvis height from it); None = the design stance
    knee_min=6.0,        # deg: the pelvis drops so that no loaded leg straightens past this knee flexion
    ankle_margin=1.0,    # deg kept from the ankle dorsiflexion stop on the swing foot (it pitches toe-down instead)
    track=0.0,           # commanded-LIPM state pulled toward the measured state per tick (0..1)
    hip_d=0.08,          # trunk rate damping on the hips (x m g z / w per rad/s)
    trunk_pitch=0.0,     # trunk forward lean, rad
    kv=None,             # leg D-gain multipliers
    ideal=False,         # ideal sensing (development only)
    tau_v=0.02,          # CoM-velocity filter, s
    step_lim=(0.06, 0.03),
    land_ph=0.85,        # swing phase at which the foot reaches the landing point
    press=0.002,         # m (x scale) the swing target goes below the floor at touchdown (makes sure it lands)
    posture=(1.0, 1.0),  # trunk pitch / roll error fed back on the stance hip(s), rad / rad
    reanchor=1.0,        # landed foot position taken from the encoders (fraction of the landing error accepted)
    swing_world=1.0,     # swing leg solved from the measured pelvis pose (1) or the commanded one (0)
    swing_id=1.0,        # swing-leg inverse-dynamics feed-forward weight
    ik_iters=6,
    e_max=0.03,          # x size scale: bound on the commanded-vs-reference DCM gap (cmd / adm modes)
    com_off=None,        # callable t -> forward CoM offset, m (stand mode: the forward reach shifts the CoM toward the toes)
    step_fb="cmd",       # DCM used for the step adjustment: "cmd" (commanded LIPM) or "meas"
    z_ramp=0.4,          # s: pelvis height ramp from the stance to the walking height
    k_adm=0.0,           # CoM offset per metre of DCM error (scalar or [x, y]); sign tested in the sweep
    adm_tau=0.02,
    adm_lim=0.02,
    fb="meas",           # DCM feedback source: "meas", "cmd" (open loop) or a blend weight on the measured DCM
    heel_deg=0.0,        # trailing-heel rise (toe-off): foot pitch about the toe (MTP) axis at lift-off, deg; 0 = feet flat
    heel_t=0.15,         # s: the heel rises over this time (from heel_pre before the other foot's touchdown)
    heel_pre=0.0,        # s: rise starts this long before the other foot lands (0 = double support only)
    heel_dx=0.03,        # m (x size scale): rise starts when the other foot is this far ahead, full at twice it
    heel_ret=0.3,        # swing phase over which the lifted foot returns flat
    # human-style foot roll (Craig, 5:32 AM PT); all 0 = off. Heel strike -> lowering to flat -> mid-stance rollover
    # (the ZMP heel-to-toe "roll" above) -> heel rise (heel_*) -> toe-off push -> toe clearance in swing
    strike_deg=0.0,      # foot pitch toe-up at touchdown (lands on the heel edge), deg; the ankle stop clamp still applies
    strike_ph=0.6,       # swing phase where the toe-up for the strike starts
    flat_t=0.08,         # s after touchdown over which the foot lowers to flat (rotating about the heel edge)
    clear_deg=0.0,       # extra toe-up in mid swing for toe clearance, deg (sin^2 profile over the swing)
    push_deg=0.0,        # toe-off push: extra ankle plantarflexion target on the rising trailing foot, deg (x heel-rise fraction)
    k_ank_roll=0.0,      # lateral balance on the ankle roll (inversion/eversion): stance ankle-roll offset per m of lateral
                         # DCM error, rad/m (clipped to +-ank_roll_lim deg); 0 = off (Craig, 5:35 AM PT)
    ank_roll_lim=5.0,
    # human-style knee / hip / pelvis / arms (Craig, 5:36-5:37 AM PT); all 0 = off
    swing_knee_deg=0.0,  # extra swing-knee flexion at mid swing, deg (sin^2), hip flexes half of it and the ankle dorsiflexes
                         # half of it so the foot stays about where planned and level (ankle stop clamp still applies)
    pelvis_yaw_deg=0.0,  # pelvic rotation: swing-side hip forward, +-deg, reached at touchdown (lengthens the step)
    pelvis_drop_deg=0.0, # pelvic drop on the swing side at mid swing, deg
    arm_amp_deg=0.0,     # arm swing opposite the legs, +-deg shoulder pitch (left arm forward as the right leg steps)
    elbow_deg=0.0,       # constant elbow flexion while walking, deg
    lean_per_mps=0.0,    # extra forward trunk lean per m/s of planned speed, deg
    z_drop=None,         # squat mode: callable t -> pelvis lowered from the walking / standing height, m
    heel_both=None,      # heels-up squat mode: callable t -> both feet pitched heel-up about the toe line, rad (no steps)
    swing_shape=0.0,     # walk pass 3: 0 = min-jerk swing foot path in x/y; a in (0, 0.5] = trapezoidal velocity with
                         # acceleration fraction a (peak swing speed 1 / (1 - a) x the mean, against 1.875 x for min-jerk)
    torso_yaw_deg=0.0,   # walk-mode model only (waist_yaw joint): chest counter-rotation against the pelvis, +-deg; the
                         # waist also cancels the pelvic rotation so the chest faces the walking direction
    # Walk pass 8 continuous stabilizer (docs/sim/WALK_MODE_PASS8.md; Craig 1:32 PM PT). Off unless stab=True. One
    # loop that runs every tick in every phase (single and double support, swing, stop and stand) on MEASURED state only
    # (encoder CoM estimate + IMU-style tilt estimator; no floor slope or friction is given to it):
    #   e = measured DCM - commanded DCM (low-passed, stab_tau)
    #   ankle strategy  loaded ankles pitch / roll offset = k_ank * e (foot frame), clipped at stab_ank_lim deg
    #   hip strategy    the part of e the clipped ankles cannot take goes to the loaded hips (k_hip), clipped
    #   CoM projection  a slow integral of e shifts the commanded CoM (adapts to a slope / bias), clipped at stab_i_lim
    # Step adjustment during the gait stays the capture-point law above (step_gain, step_fb).
    stab=False,
    stab_tau=0.02,       # s, DCM-error low-pass
    stab_k_ank=(0.0, 0.0),   # rad per m of DCM error: ankle pitch (x) / roll (y), foot frame
    stab_ank_lim=(4.0, 4.0), # deg
    stab_k_hip=(0.0, 0.0),   # rad per m of the DCM error left after the ankle clip: hip pitch / roll
    stab_hip_lim=(6.0, 6.0), # deg
    stab_ki=0.0,         # 1/s, integral of the DCM error onto the commanded CoM
    stab_i_lim=0.02,     # m (x size scale)
    stab_imu=0.0,        # 0..1: weight of the gravity-referenced IMU attitude in the stabilizer's tilt estimate
    stab_att_tau=0.3,    # s, complementary-filter time constant of that estimate
    stab_gait=1.0,       # gain schedule: ankle / hip / integral gains are x1 standing, x stab_gait from the first swing to
                         # the last one (ramped over stab_ramp s each way); the loop itself never switches off
    stab_ramp=0.3,       # s
    stab_est=False,      # True: the gait's CoM / DCM estimator also uses the stabilizer's IMU-fused attitude
    # Walk pass 8 stop fixes (Craig 2:06 PM PT), each opt-in. The stop phase runs from the start of the last stop_n swings
    # to the end of the last swing; s_stop ramps 0 -> 1 over it (min-jerk), is held in the stand and eases back over
    # stop_ease s (0 = hold).
    stop_n=2,
    stop_ease=0.0,
    rec_step=False,      # 1. recovery step: the final (closing) step is a capture step sized from the measured DCM
    rec_gain=1.0,        #    gain on (predicted touchdown DCM - reference), measured state
    rec_lim=(0.06, 0.03),  # m (x size scale): forward / lateral limit of the capture-step shift
    rec_freeze=0.7,      #    swing phase after which the capture step is frozen
    crouch_dz=0.0,       # 2. active CoM drop: pelvis lowered by crouch_dz m (x size scale) x s_stop
    pre_ank_deg=0.0,     # 3. ankle pre-load: loaded ankle pitch offset x s_stop, deg; negative = dorsiflexion = shin and
                         #    body lean forward, i.e. against the backward post-stop tip
    pre_hip_deg=0.0,     #    hip pitch offset x s_stop, deg (the sign is searched)
)


def adopt_foot_pads(r):
    """Hybrid foot (walk_mode_model.py --foot hybrid): the silicone heel and forefoot pads are child bodies of the foot on
    spring slides; count their contacts as foot contacts. No-op on the flat plate."""
    m = r.m
    for s in "LR":
        fb = r.body(f"{s}_foot")
        for b in range(m.nbody):
            if m.body_parentid[b] == fb and (mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, b) or "").endswith("pad"):
                r.foot_bodies[s].add(b)
    # proposed ankle (walk_mode_model.py): the controller's dorsiflexion soft limit inside the hard stop
    soft = getattr(r, "meta", {}).get("ankle_soft_lo_deg")
    if soft is not None and not getattr(r, "_soft_lo_set", False):
        for s in "LR":
            i = r.idx[f"{s}_ankle_pitch"]
            r.lo[i] = max(r.lo[i], math.radians(soft))
        r._soft_lo_set = True


class Walker:
    def __init__(self, r, params=None, seed=0):
        self.r = r
        self.P = dict(DEFAULT, **(params or {}))
        adopt_foot_pads(r)
        self.seed = seed

    # ------------------------------------------------------------------ setup
    def settle(self, n=300):
        r = self.r
        r.reset_stand()
        q = r.q_stand + r.toe_compensation(r.q_stand)
        for k in range(n):
            if k % 10 == 0:
                ff = r.gravity_ff({"L": 0.5, "R": 0.5})
            r.step(q, None, ff)

    def run(self, steps, t_start=0.4, t_end=1.5, arm_fn=None, on_tick=None, z0=None):
        """steps: list of dict(side, dxy (relative to the other foot, in its yaw frame) or xy, yaw, t_ss, t_ds)."""
        r, P = self.r, self.P
        m, d = r.m, r.d
        sens = SN.Sensors(r, seed=self.seed, realistic=not P["ideal"])
        tilt = SN.TiltEstimator(r)
        pel0, R0, feet0, com0 = r.stand_kinematics()
        z0 = z0 or d.qpos[2]
        leg = 2.0 * r.meta["link_mm"] / 1000.0
        hip_off = {s: R0.T @ (d.xanchor[r.jid[f"{s}_hip_pitch"]] - pel0) for s in "LR"}
        if P["knee_nom"] is not None:
            z_nom = feet0["L"][0][2] - hip_off["L"][2] + leg * math.cos(math.radians(P["knee_nom"]) / 2)
        else:
            z_nom = pel0[2] - P["pel_drop"]
        r_max = leg * math.cos(math.radians(P["knee_min"]) / 2)
        self.z_nom = z_nom
        zc = com0[2] + (z_nom - pel0[2])
        w = math.sqrt(G / zc)
        self.w = w
        M = float(m.body_subtreemass[1])
        mg = M * G
        # foot frames: the ankle axis is the foot-body origin; sole box from the collision geoms
        g0 = r.foot_col[0]
        heel = m.geom_pos[g0][0] - m.geom_size[g0][0]
        mtp = m.geom_pos[g0][0] + m.geom_size[g0][0]
        halfw = m.geom_size[g0][1]
        stall_a = r.stall[r.idx["L_ankle_pitch"]]
        reach_a = P["ankle_budget"] * stall_a / mg       # m of CoP offset the ankle budget buys under the full weight
        box = (max(heel * 0.8, -reach_a), min(mtp * 0.9, reach_a), min(halfw * 0.7, reach_a))
        self.box = box
        sc = r.meta["s"]
        feet = {s: (feet0[s][0][:2].copy(), 0.0) for s in "LR"}
        Rf0 = {s: feet0[s][1] for s in "LR"}
        # toe-off pivot: the toe (MTP) axis in the foot frame (toe-1 body origin, on the foot centre line)
        mtp_b = {s: r.m.body_pos[r.body(f"{s}_toe1")].copy() * np.array([1.0, 0.0, 1.0]) for s in "LR"}
        toe_q = {s: [r.idx[n] for n in r.names if n.startswith(f"{s}_toe")] for s in "LR"}
        heel = {"L": 0.0, "R": 0.0}          # current heel-rise pitch per foot, rad
        # heel-strike pivot: the back-bottom edge of the sole box (foot frame)
        heel_b = {s: np.array([m.geom_pos[r.foot_col[0]][0] - m.geom_size[r.foot_col[0]][0], 0.0,
                               m.geom_pos[r.foot_col[0]][2] - m.geom_size[r.foot_col[0]][2]]) for s in "LR"}
        land_t = {"L": -1.0, "R": -1.0}       # last touchdown time per foot (planned)
        roll_on = bool(P["strike_deg"] or P["clear_deg"] or P["push_deg"])
        push_f = {"L": 0.0, "R": 0.0}
        last_g = 0.0
        heel_off = {"L": np.zeros(3), "R": np.zeros(3)}   # foot-origin offset it causes (world)
        fz = {s: feet0[s][0][2] for s in "LR"}
        plan = Plan(w)
        roll = (P["roll"][0] * sc, P["roll"][1] * sc)
        # absolute footsteps
        st_abs = []
        cur = {s: (feet[s][0].copy(), 0.0) for s in "LR"}
        for st in steps:
            o = "R" if st["side"] == "L" else "L"
            if "xy" in st:
                xy = np.array(st["xy"], float)
            else:
                oxy, oyaw = cur[o]
                xy = oxy + rotz(st["yaw"])[:2, :2] @ np.array(st["dxy"], float)
            st_abs.append(dict(st, xy=xy))
            cur[st["side"]] = (xy, st["yaw"])
        plan.build(0.0, com0[:2], feet, st_abs, t_start, t_end, roll)
        self.plan = plan
        dt = 0.01
        n_sub = int(round(dt / m.opt.timestep))
        T = plan.t_final
        q = r.q_stand.copy()
        prev = q.copy()
        # commanded LIPM state
        xc, vc = com0[:2].copy(), np.zeros(2)
        c_prev, v_f = None, np.zeros(2)
        pend = __import__("collections").deque()
        sens.hist.clear()
        sens.record()
        for _ in range(sens.cmd_lag):
            pend.append((q.copy(), np.zeros_like(q), None))
        log = dict(xc=[], t=[], com=[], xi=[], xi_ref=[], p_cmd=[], p_ref=[], cop=[], q=[], tau=[], qd=[], tilt=[], yaw=[], ff=[], pel=[], land=[])
        fell = False
        swing_off = np.zeros(2)       # accumulated step adjustment applied to all not-yet-landed footsteps
        cur_feet = {s: (feet[s][0].copy(), 0.0) for s in "LR"}   # where each foot is (landed)
        swing_state = None
        plan_dirty = False
        n_ticks = int(T / dt)
        t_now = 0.0
        rate_f = np.zeros(2)
        adm_f = np.zeros(2)
        stab_f = np.zeros(2)
        stab_i = np.zeros(2)
        stab_ang = None
        cs_prev, vs_f, cs = None, np.zeros(2), None
        t_sw_end = max([x[2] for x in plan.swing], default=t_start)
        t_sw_0 = min([x[1] for x in plan.swing], default=t_start)
        _sws = sorted(plan.swing, key=lambda x: x[1])
        t_dec0 = _sws[-min(int(P["stop_n"]), len(_sws))][1] if _sws else t_start
        stop_on = bool(P["rec_step"] or P["crouch_dz"] or P["pre_ank_deg"] or P["pre_hip_deg"])
        self.events = []
        hist = []
        for i in range(n_ticks):
            t_now = i * dt
            if stop_on:
                s_stop = min_jerk(float(np.clip((t_now - t_dec0) / max(t_sw_end - t_dec0, 1e-6), 0.0, 1.0)))
                if P["stop_ease"] and t_now > t_sw_end:
                    s_stop *= float(np.clip(1.0 - (t_now - t_sw_end) / P["stop_ease"], 0.0, 1.0))
            else:
                s_stop = 0.0
            # ---------------- phase
            sw = None
            for (side, ta, tb, fr, to) in plan.swing:
                if ta <= t_now < tb:
                    sw = (side, ta, tb, fr, to)
                    break
            if sw is not None:
                stance = "R" if sw[0] == "L" else "L"
                wl = 0.0 if sw[0] == "L" else 1.0
            else:
                pr, _ = plan.at(t_now)
                dv = cur_feet["L"][0] - cur_feet["R"][0]
                wl = float(np.clip(np.dot(pr - cur_feet["R"][0], dv) / max(np.dot(dv, dv), 1e-9), 0, 1))
                stance = "L" if wl >= 0.5 else "R"
            # ---------------- sensing
            q_meas = sens.joints()
            gyro = sens.imu()[1]
            yaw_ref = 0.5 * (cur_feet["L"][1] + cur_feet["R"][1]) if sw is None else cur_feet[stance][1]
            if P["ideal"]:
                R_meas = d.xmat[1].reshape(3, 3).copy()
            else:
                R_meas = tilt.update(q_meas, gyro, stance, cur_feet[stance][1], yaw_ref, dt)
            R_stab = None
            if P["stab"] and P["stab_imu"] > 0.0:
                # stabilizer-only attitude (the gait estimator above is left unchanged): complementary filter whose
                # low-frequency source blends the flat-foot encoder tilt with the IMU attitude, which (like a real IMU)
                # is referenced to gravity, so it sees a foot rolling onto its heel or edge, and a slope
                R_i = sens.imu()[0]
                gv = m.opt.gravity / max(np.linalg.norm(m.opt.gravity), 1e-9)
                R_i = _grav_frame(gv) @ R_i
                c_, s_ = math.cos(yaw_ref), math.sin(yaw_ref)
                Rl = np.array([[c_, s_, 0], [-s_, c_, 0], [0, 0, 1.0]]) @ R_i
                a_imu = np.array([math.atan2(Rl[2, 1], Rl[2, 2]), math.atan2(-Rl[2, 0], math.hypot(Rl[2, 1], Rl[2, 2]))])
                a_kin = tilt.kin_tilt(q_meas, stance, cur_feet[stance][1])
                a_src = (1.0 - P["stab_imu"]) * a_kin + P["stab_imu"] * a_imu
                if stab_ang is None:
                    stab_ang = a_src.copy()
                stab_ang = stab_ang + np.array([gyro[0], gyro[1]]) * dt
                stab_ang = stab_ang + (dt / (P["stab_att_tau"] + dt)) * (a_src - stab_ang)
                # heading from the gait estimator (gyro-tracked pelvis yaw), so stab_est does not change the yaw it sees
                R_stab = rotz(math.atan2(R_meas[1, 0], R_meas[0, 0])) @ SN._ry(stab_ang[1]) @ SN._rx(stab_ang[0])
                if P["stab_est"]:
                    R_meas = R_stab
            sup = {s: np.array([cur_feet[s][0][0], cur_feet[s][0][1], fz[s]]) + heel_off[s] for s in "LR"}
            c3, kin_feet = SN.estimate_com(r, q_meas, R_meas, sup, (1.0 if stance == "L" else 0.0) if sw is not None else wl)
            if R_stab is not None:
                cs3, _ = SN.estimate_com(r, q_meas, R_stab, sup, (1.0 if stance == "L" else 0.0) if sw is not None else wl)
                cs = cs3[:2]
                if cs_prev is None:
                    cs_prev = cs.copy()
                a_s = dt / (P["tau_v"] + dt)
                vs_f = (1 - a_s) * vs_f + a_s * (cs - cs_prev) / dt
                cs_prev = cs.copy()
            c = c3[:2]
            if c_prev is None:
                c_prev = c.copy()
            a_ = dt / (P["tau_v"] + dt)
            v_f = (1 - a_) * v_f + a_ * (c - c_prev) / dt
            c_prev = c.copy()
            xi = c + v_f / w
            # ---------------- reference and DCM law
            p_ref, xi_ref = plan.at(t_now)
            xi_c = xc + vc / w
            xi_fb = xi if P["fb"] == "meas" else xi_c if P["fb"] in ("cmd", "adm") else P["fb"] * xi + (1 - P["fb"]) * xi_c
            e = xi_fb - xi_ref
            if P["fb"] in ("cmd", "adm") and P["e_max"]:
                # the commanded LIPM stays within e_max of the reference DCM (the reference moves when footsteps are
                # adjusted; without this the commanded CoM can run away behind a clipped ZMP)
                ec = np.clip(e, -P["e_max"] * sc, P["e_max"] * sc)
                xc = xc - (e - ec)
                xi_c = xc + vc / w
                xi_fb, e = xi_c, ec
            p_cmd = p_ref + (1.0 + P["k_xi"] / w) * e
            # clip to the stance support box (in the stance foot frame); double support: the hull of both boxes
            if sw is not None:
                fxy, fyaw = cur_feet[stance]
                Rz = rotz(fyaw)[:2, :2]
                loc = Rz.T @ (p_cmd - fxy)
                loc = np.array([np.clip(loc[0], box[0], box[1]), np.clip(loc[1], -box[2], box[2])])
                p_cl = fxy + Rz @ loc
            else:
                lo = np.minimum(cur_feet["L"][0], cur_feet["R"][0]) + np.array([box[0], -box[2]])
                hi = np.maximum(cur_feet["L"][0], cur_feet["R"][0]) + np.array([box[1], box[2]])
                p_cl = np.clip(p_cmd, lo, hi)
            # ---------------- step adjustment (capture point): residual DCM error moves the swing landing
            is_rec = bool(P["rec_step"] and sw is not None and abs(sw[2] - t_sw_end) < 1e-9)
            if sw is not None and (P["step_gain"] or is_rec):
                side, ta, tb, fr, to = sw
                ph = (t_now - ta) / (tb - ta)
                if ph < (P["rec_freeze"] if is_rec else P["freeze"]):
                    tau_rem = tb - t_now
                    # predicted DCM at touchdown with the clipped ZMP, minus the reference DCM at touchdown
                    xi_s = xi if (P["step_fb"] == "meas" or is_rec) else xi_fb
                    xi_td = p_cl + (xi_s - p_cl) * math.exp(w * tau_rem)
                    _, xi_td_ref = plan.at(tb - 1e-6)
                    # stop fix 1: the closing step becomes a capture step on the measured DCM
                    delta = (P["rec_gain"] if is_rec else P["step_gain"]) * (xi_td - xi_td_ref)
                    Rz = rotz(to[1])[:2, :2]
                    dl = Rz.T @ delta
                    lim = np.array(P["rec_lim"] if is_rec else P["step_lim"]) * sc
                    dl = np.clip(dl, -lim, lim)
                    # no crossing: keep the lateral distance to the stance foot >= 0.6 x the stance width
                    delta = Rz @ dl
                    if np.linalg.norm(delta - swing_off) > 1e-4:
                        dshift = delta - swing_off
                        swing_off = delta
                        # shift this and all later footsteps
                        self._shift_plan(plan, t_now, side, dshift, cur_feet, t_start, t_end, roll, com0)
                        p_ref, xi_ref = plan.at(t_now)
            # ---------------- commanded LIPM (dynamically consistent CoM reference)
            if P["track"]:
                xc += P["track"] * (c - xc)
                vc += P["track"] * (v_f - vc)
            acc = w * w * (xc - p_cl)
            xc = xc + vc * dt + 0.5 * acc * dt * dt
            vc = vc + acc * dt
            # ---------------- admittance-style stabilizer: offset the commanded CoM by the DCM error (no integrator)
            x_out = xc.copy()
            if P["k_adm"]:
                e_m = xi - (xc + vc / w)
                a2 = dt / (P["adm_tau"] + dt)
                adm_f = (1 - a2) * adm_f + a2 * e_m
                x_out = xc + np.clip(np.array(P["k_adm"]) * adm_f, -P["adm_lim"] * sc, P["adm_lim"] * sc)
            if P["stab"]:
                # x1 while standing before the first swing, ramps to x stab_gait into the gait and back to x1 after it
                rr = max(P["stab_ramp"], 1e-6)
                g_in = float(np.clip((t_sw_0 - t_now) / rr, 0.0, 1.0))
                g_out = float(np.clip((t_now - t_sw_end) / rr, 0.0, 1.0))
                g_s = P["stab_gait"] + (1.0 - P["stab_gait"]) * max(g_in, g_out)
                e_s = (xi if cs is None else cs + vs_f / w) - (xc + vc / w)
                a3 = dt / (P["stab_tau"] + dt)
                stab_f = (1 - a3) * stab_f + a3 * e_s
                if P["stab_ki"]:
                    stab_i = np.clip(stab_i - g_s * P["stab_ki"] * stab_f * dt, -P["stab_i_lim"] * sc, P["stab_i_lim"] * sc)
                    x_out = x_out + stab_i
            if P["com_off"] is not None:
                x_out = x_out + np.array([P["com_off"](t_now), 0.0])
            # ---------------- legs: swing foot target
            tg = []
            fyaw_now = {}
            th_now = {"L": 0.0, "R": 0.0}
            for s in "LR":
                if sw is not None and sw[0] == s:
                    side, ta, tb, fr, to = plan_swing = sw
                    ph = (t_now + dt - ta) / (tb - ta)
                    pe = P["land_ph"]
                    sm = (trap_profile(min(1.0, ph / pe), P["swing_shape"]) if P["swing_shape"] else min_jerk(min(1.0, ph / pe)))
                    xy = fr[0] + (to[0] - fr[0]) * sm
                    yw = fr[1] + (to[1] - fr[1]) * sm
                    u = min(1.0, ph / pe)
                    lift = P["lift"] * sc * (math.sin(math.pi * u) ** 2) - P["press"] * sc * min_jerk((ph - 0.5 * pe) / (0.5 * pe))
                    pos = np.array([xy[0], xy[1], fz[s] + lift])
                    th = heel[s] * (1.0 - min_jerk(min(1.0, ph / max(P["heel_ret"], 1e-3)))) if P["heel_deg"] else 0.0
                    push_f[s] = 0.0
                    if roll_on:
                        # toe clearance (mid swing) and the toe-up for the heel strike (late swing); negative = toe up
                        th -= math.radians(P["clear_deg"]) * math.sin(math.pi * u) ** 2
                        th -= math.radians(P["strike_deg"]) * min_jerk(float(np.clip((ph - P["strike_ph"]) / max(pe - P["strike_ph"], 1e-3), 0.0, 1.0)))
                        land_t[s] = tb
                else:
                    xy, yw = cur_feet[s]
                    pos = np.array([xy[0], xy[1], fz[s]])
                    th = 0.0
                    th_low = 0.0
                    push_f[s] = 0.0
                    if roll_on and P["strike_deg"] and land_t[s] >= 0:
                        # lowering from the heel strike to foot-flat, about the heel edge
                        th_low = -math.radians(P["strike_deg"]) * (1.0 - min_jerk(float(np.clip((t_now - land_t[s]) / max(P["flat_t"], 1e-3), 0.0, 1.0))))
                    if P["heel_deg"]:
                        # trailing-heel rise: the other foot (or its landing target) ahead along this foot's heading
                        o = "R" if s == "L" else "L"
                        oxy = sw[4][0] if (sw is not None and sw[0] == o) else cur_feet[o][0]
                        ahead = float(np.dot(np.asarray(oxy) - xy, [math.cos(yw), math.sin(yw)]))
                        amp = math.radians(P["heel_deg"]) * float(np.clip((ahead - P["heel_dx"] * sc) / (P["heel_dx"] * sc), 0.0, 1.0))
                        nxt = [ta for (sd, ta, tb, fr, to) in plan.swing if sd == s and ta > t_now]
                        if nxt and amp > 0:
                            # the rise starts heel_pre before the other foot lands (0: at its touchdown, i.e. in double
                            # support, when the other foot carries weight) and runs over heel_t
                            ds0 = max([tb for (sd, ta, tb, fr, to) in plan.swing if sd != s and tb <= nxt[0]] or [nxt[0]])
                            t0_ = ds0 - P["heel_pre"]
                            th = amp * min_jerk(float(np.clip((t_now - t0_) / P["heel_t"], 0.0, 1.0)))
                            push_f[s] = th / amp
                        heel[s] = th
                    if th <= 0.0:
                        th = th_low
                    if P["heel_both"] is not None and sw is None:
                        th = float(P["heel_both"](t_now))
                fyaw_now[s] = yw
                th_now[s] = th
                Rf = rotz(yw) @ Rf0[s]
                if th > 0:
                    # pitch the foot heel-up about the toe axis (Ry(+th) raises the heel); the toes stay flat
                    c_, s_ = math.cos(th), math.sin(th)
                    Rth = Rf @ np.array([[c_, 0, s_], [0, 1, 0], [-s_, 0, c_]])
                    piv = pos + Rf @ mtp_b[s]
                    heel_off[s] = (piv - Rth @ mtp_b[s]) - pos
                    pos, Rf = pos + heel_off[s], Rth
                elif th < 0:
                    # toe up about the heel edge (heel strike / lowering / toe clearance)
                    c_, s_ = math.cos(th), math.sin(th)
                    Rth = Rf @ np.array([[c_, 0, s_], [0, 1, 0], [-s_, 0, c_]])
                    piv = pos + Rf @ heel_b[s]
                    heel_off[s] = (piv - Rth @ heel_b[s]) - pos
                    pos, Rf = pos + heel_off[s], Rth
                else:
                    heel_off[s] = np.zeros(3)
                fyaw_now[s] = yw
                tg.append((f"{s}_foot", r.leg_joints(s), pos, Rf, np.zeros(3)))
            yaw_p = 0.5 * (fyaw_now["L"] + fyaw_now["R"])
            Rp = rotz(yaw_p) @ R0
            g_ph = 0.0     # gait phase of the swing (signed: + while R swings, - while L swings), min-jerk 0..1 -> -1..1
            if sw is not None:
                u_g = float(np.clip((t_now + dt - sw[1]) / max((sw[2] - sw[1]) * P["land_ph"], 1e-3), 0.0, 1.0))
                g_ph = (1.0 if sw[0] == "R" else -1.0) * (2.0 * min_jerk(u_g) - 1.0)
                g_mid = math.sin(math.pi * u_g) ** 2
                last_g = g_ph
            else:
                g_ph = last_g
                g_mid = 0.0
            if P["pelvis_yaw_deg"] or P["pelvis_drop_deg"]:
                # yaw +: right hip forward (R swing ends at +); drop: swing-side hip lowered at mid swing
                dyaw = math.radians(P["pelvis_yaw_deg"]) * g_ph
                drl = 0.0
                if sw is not None:
                    drl = (-1.0 if sw[0] == "L" else 1.0) * math.radians(P["pelvis_drop_deg"]) * g_mid
                Rp = Rp @ rotz(dyaw) @ np.array([[1, 0, 0], [0, math.cos(drl), -math.sin(drl)], [0, math.sin(drl), math.cos(drl)]])
            tp = P["trunk_pitch"](t_now) if callable(P["trunk_pitch"]) else P["trunk_pitch"]
            if P["lean_per_mps"] and sw is not None:
                tp = tp + math.radians(P["lean_per_mps"]) * float(np.linalg.norm(np.asarray(sw[4][0]) - np.asarray(sw[3][0]))) / max(2.0 * (sw[2] - sw[1]), 1e-3)
            if tp:
                Rp = Rp @ np.array([[math.cos(tp), 0, math.sin(tp)], [0, 1, 0], [-math.sin(tp), 0, math.cos(tp)]])
            # CoM -> pelvis (two passes on the kinematic CoM of the IK solution)
            off = pel0[:2] - com0[:2]
            loaded = [s for s in "LR" if not (sw is not None and sw[0] == s)]
            for _ in range(2):
                pz = pel0[2] + (z_nom - pel0[2]) * min_jerk(min(1.0, t_now / max(P["z_ramp"], 1e-3)))
                if P["z_drop"] is not None:
                    pz -= float(P["z_drop"](t_now))
                if P["crouch_dz"]:
                    pz -= P["crouch_dz"] * sc * s_stop        # stop fix 2: active CoM drop over the deceleration
                for s in loaded + ([sw[0]] if sw is not None and (t_now - sw[1]) / (sw[2] - sw[1]) > 0.6 else []):
                    hip = np.array([x_out[0] + off[0], x_out[1] + off[1], 0.0]) + Rp @ hip_off[s]
                    fp = tg[0 if s == "L" else 1][2]
                    dxy2 = (hip[0] - fp[0]) ** 2 + (hip[1] - fp[1]) ** 2
                    pz = min(pz, fz[s] + math.sqrt(max(r_max ** 2 - dxy2, 1e-6)) - hip_off[s][2])
                ppos = np.array([x_out[0] + off[0], x_out[1] + off[1], pz])
                q = r.ik(ppos, Rp, q, tg, iters=P["ik_iters"])
                r._set_kin(ppos, Rp, q)
                off = off + (x_out - r.k.subtree_com[1][:2])
            # swing leg in the world frame: re-solve it from the measured pelvis pose (stance-foot kinematics + tilt),
            # so the swing foot lands flat and where planned even when the stance leg and trunk sag
            if sw is not None and P["swing_world"]:
                sws = sw[0]
                pel_est = np.array([cur_feet[stance][0][0], cur_feet[stance][0][1], fz[stance]]) + heel_off[stance] - kin_feet[stance]
                Rm = rotz(yaw_p) @ (rotz(yaw_p).T @ R_meas)
                tgs = [tt for tt in tg if tt[0] == f"{sws}_foot"]
                tgs = [(tgs[0][0], tgs[0][1], tgs[0][2] + P["swing_world"] * 0.0, tgs[0][3], tgs[0][4])]
                qs = r.ik(pel_est, Rm, q_meas.copy() * 0 + q, tgs, iters=6)
                for j in r.leg_joints(sws):
                    q[r.idx[j]] = q[r.idx[j]] + P["swing_world"] * (qs[r.idx[j]] - q[r.idx[j]])
            if P["swing_knee_deg"] and sw is not None:
                dk = math.radians(P["swing_knee_deg"]) * g_mid
                q[r.idx[f"{sw[0]}_knee"]] += dk
                q[r.idx[f"{sw[0]}_hip_pitch"]] -= 0.5 * dk
                q[r.idx[f"{sw[0]}_ankle_pitch"]] -= 0.5 * dk
            # swing foot: keep the ankle off its dorsiflexion stop (the foot pitches toe-down instead)
            if sw is not None:
                ia = r.idx[f"{sw[0]}_ankle_pitch"]
                q[ia] = max(q[ia], r.lo[ia] + math.radians(P["ankle_margin"]))
            if P["heel_deg"] or roll_on or P["heel_both"] is not None:
                for s in "LR":       # toes extend by the foot's heel pitch so they stay flat on the floor
                    for ti in toe_q[s]:
                        q[ti] = r.q_stand[ti] - max(th_now[s], 0.0)
            if P["k_ank_roll"]:
                e_y = float((xi - (xc + vc / w))[1])
                d_r = float(np.clip(P["k_ank_roll"] * e_y, -math.radians(P["ank_roll_lim"]), math.radians(P["ank_roll_lim"])))
                for s in "LR":
                    if not (sw is not None and sw[0] == s):
                        ir = r.idx[f"{s}_ankle_roll"]
                        q[ir] = float(np.clip(q[ir] + d_r, r.lo[ir], r.hi[ir]))
            if P["stab"]:
                yf = 0.5 * (cur_feet["L"][1] + cur_feet["R"][1]) if sw is None else cur_feet[stance][1]
                el = rotz(yf)[:2, :2].T @ stab_f
                ka, kh = g_s * np.array(P["stab_k_ank"], float), g_s * np.array(P["stab_k_hip"], float)
                la, lh = np.radians(P["stab_ank_lim"]), np.radians(P["stab_hip_lim"])
                d_a = np.clip(ka * el, -la, la)
                ex = el - np.where(np.abs(ka) > 1e-9, d_a / np.where(np.abs(ka) > 1e-9, ka, 1.0), 0.0)
                d_h = np.clip(kh * ex, -lh, lh)
                for s in "LR":
                    if sw is not None and sw[0] == s:
                        continue
                    wgt = 1.0 if sw is not None else (wl if s == "L" else 1 - wl)
                    for j, v in ((f"{s}_ankle_pitch", d_a[0]), (f"{s}_ankle_roll", d_a[1]), (f"{s}_hip_pitch", wgt * d_h[0]), (f"{s}_hip_roll", wgt * d_h[1])):
                        ij = r.idx[j]
                        q[ij] = float(np.clip(q[ij] + v, r.lo[ij], r.hi[ij]))
            if P["pre_ank_deg"] or P["pre_hip_deg"]:
                for s in "LR":       # stop fix 3: ankle / hip pitch pre-load against the backward post-stop tip
                    if sw is not None and sw[0] == s:
                        continue
                    for j, v in ((f"{s}_ankle_pitch", P["pre_ank_deg"]), (f"{s}_hip_pitch", P["pre_hip_deg"])):
                        if v:
                            ij = r.idx[j]
                            q[ij] = float(np.clip(q[ij] + math.radians(v) * s_stop, r.lo[ij], r.hi[ij]))
            if P["push_deg"]:
                for s in "LR":       # toe-off push: extra plantarflexion on the rising trailing foot
                    if push_f[s] > 0 and not (sw is not None and sw[0] == s):
                        ia = r.idx[f"{s}_ankle_pitch"]
                        q[ia] = min(q[ia] + math.radians(P["push_deg"]) * push_f[s], r.hi[ia])
            if "waist_yaw" in r.idx and (P["torso_yaw_deg"] or P["pelvis_yaw_deg"]):
                q[r.idx["waist_yaw"]] = -(math.radians(P["pelvis_yaw_deg"]) + math.radians(P["torso_yaw_deg"])) * g_ph
            if P["arm_amp_deg"] or P["elbow_deg"]:
                # left arm forward as the right leg steps: g_ph -> +1 at R touchdown; forward = negative shoulder pitch
                for s_, sg in (("L", -1.0), ("R", 1.0)):
                    q[r.idx[f"{s_}_shoulder_pitch"]] = r.q_stand[r.idx[f"{s_}_shoulder_pitch"]] + sg * math.radians(P["arm_amp_deg"]) * g_ph
                    q[r.idx[f"{s_}_elbow"]] = r.q_stand[r.idx[f"{s_}_elbow"]] - math.radians(P["elbow_deg"])
            if arm_fn is not None:
                for s_, v_ in arm_fn(t_now).items():
                    q[r.idx[s_]] = v_
            # ---------------- hip strategy: trunk rate damping
            if P["hip_d"]:
                rate_f = 0.7 * rate_f + 0.3 * gyro[:2]
            # trunk posture feedback (pelvis pitch / roll measured vs commanded, on the loaded hip(s))
            Rrel = Rp.T @ R_meas
            e_pitch = math.atan2(Rrel[0, 2], Rrel[2, 2])
            e_roll = math.atan2(-Rrel[1, 2], Rrel[2, 2])
            for s in "LR":
                wgt = (wl if s == "L" else 1 - wl)
                q[r.idx[f"{s}_hip_pitch"]] += P["posture"][0] * wgt * e_pitch
                q[r.idx[f"{s}_hip_roll"]] += P["posture"][1] * wgt * e_roll
            qc = q + r.toe_compensation(q_meas)
            frac = {"L": wl, "R": 1 - wl}
            r._set_kin(ppos, Rp, q)
            tff = r.gravity_ff(frac, data=r.k)
            # swing leg inverse-dynamics feed-forward (gravity + inertia of the commanded motion, base acceleration from
            # the commanded pelvis path): the swing leg is a free chain, so these joint torques do not depend on contact
            hist.append((ppos.copy(), Rp.copy(), q.copy()))
            if len(hist) > 3:
                hist.pop(0)
            if sw is not None and P["swing_id"] and len(hist) == 3:
                tff = self._swing_id(tff, hist, sw[0], dt)
            if P["hip_d"]:
                k_ = P["hip_d"] * mg * zc / w
                for s in "LR":
                    tff[r.idx[f"{s}_hip_pitch"]] += 0.5 * k_ * rate_f[1]
                    tff[r.idx[f"{s}_hip_roll"]] += -0.5 * k_ * rate_f[0]
            qd = (qc - prev) / dt
            for k in range(n_sub):
                a = (k + 1) / n_sub
                if P["ideal"]:
                    r.step(prev + a * (qc - prev), qd, tff)
                else:
                    pend.append((prev + a * (qc - prev), qd, tff))
                    qr, qdr, tf = pend.popleft()
                    r.step(qr, qdr, tf)
                    sens.record()
            prev = qc.copy()
            # landing bookkeeping
            if sw is not None and t_now + dt >= sw[2] - 1e-9:
                side = sw[0]
                if P["reanchor"]:
                    st_ = "R" if side == "L" else "L"
                    dk = kin_feet[side] - kin_feet[st_]
                    meas = cur_feet[st_][0] + dk[:2]
                    land = sw[4][0] + P["reanchor"] * (meas - sw[4][0])
                    self._move_future(plan, t_now, side, land - sw[4][0], t_start, t_end, roll)
                    cur_feet[side] = (land, sw[4][1])
                else:
                    cur_feet[side] = (sw[4][0].copy(), sw[4][1])
                swing_off = np.zeros(2)
                self.events.append((t_now + dt, side, "land"))
            if on_tick is not None:
                on_tick(t_now + dt)
            ff, cop, _ = r.foot_forces()
            log["t"].append(d.time)
            log["xc"].append(xc.copy())
            log.setdefault("qref", []).append(qc.copy())
            log.setdefault("ftgt", []).append(np.concatenate([tg[0][2], tg[1][2]]))
            log.setdefault("fact", []).append(np.concatenate([d.xpos[r.body("L_foot")], d.xpos[r.body("R_foot")]]))
            log.setdefault("pz", []).append(ppos.copy())
            r._set_kin(ppos, Rp, q)
            log.setdefault("ikres", []).append(max(np.linalg.norm(r.k.xpos[r.body(f"{s}_foot")] - tg[j][2]) for j, s in enumerate("LR")))
            log.setdefault("kcom", []).append(r.k.subtree_com[1].copy())
            log["com"].append(r.com())
            log["xi"].append(xi)
            log["xi_ref"].append(xi_ref)
            log["p_cmd"].append(p_cl)
            log["p_ref"].append(p_ref)
            log["cop"].append(cop if cop is not None else np.full(2, np.nan))
            log["q"].append(d.qpos[r.qadr].copy())
            log["tau"].append(r.tau_net.copy())
            log["qd"].append(d.qvel[r.vadr].copy())
            log["tilt"].append(r.tilt_deg())
            Rw = d.xmat[1].reshape(3, 3)
            log["yaw"].append(math.atan2(Rw[1, 0], Rw[0, 0]))
            log["ff"].append([ff["L"], ff["R"]])
            log["pel"].append(d.qpos[:3].copy())
            if r.fallen(z0):
                fell = True
                break
        self.cur_feet = cur_feet
        return {k: np.array(v) for k, v in log.items()}, fell

    def _shift_plan(self, plan, t_now, side, dshift, cur_feet, t_start, t_end, roll, com0):
        """Shift the swing in progress and all later footsteps by dshift and rebuild the reference with the same
        timing (the past is unchanged: it only depends on earlier footsteps)."""
        k0 = next(k for k, s in enumerate(plan.swing) if s[1] <= t_now < s[2])
        steps = [dict(st) for st in plan.steps]
        for k in range(k0, len(steps)):
            steps[k]["xy"] = steps[k]["xy"] + dshift
        plan.build(0.0, plan.p_start, plan.feet_initial, steps, t_start, t_end, roll)

    def _move_future(self, plan, t_now, side, dshift, t_start, t_end, roll):
        """After a landing off the plan: this footstep moves to where it landed; later footsteps keep their plan."""
        k0 = max(k for k, s in enumerate(plan.swing) if s[1] <= t_now + 1e-9)
        steps = [dict(st) for st in plan.steps]
        steps[k0]["xy"] = steps[k0]["xy"] + dshift
        plan.build(0.0, plan.p_start, plan.feet_initial, steps, t_start, t_end, roll)

    def _swing_id(self, tff, hist, side, dt):
        """Inverse dynamics (mj_rne) of the commanded motion on the kinematic copy; the swing leg's joint torques
        replace its static gravity feed-forward. Velocities and accelerations by finite differences of the last three
        commanded poses (100 Hz)."""
        r = self.r
        m, k = r.m, r.k
        (p0, R0_, q0), (p1, R1, q1), (p2, R2, q2) = hist
        k.qpos[:3] = p2
        k.qpos[3:7] = __import__("harness").quat_from_mat(R2)
        k.qpos[r.qadr] = q2
        qv = np.zeros(m.nv)
        qa = np.zeros(m.nv)
        v1, v2 = (p1 - p0) / dt, (p2 - p1) / dt
        # base linear velocity in the free joint (world frame for MuJoCo's free joint linear part), angular ~ 0
        qv[:3] = v2
        qa[:3] = (v2 - v1) / dt
        qd1, qd2 = (q1 - q0) / dt, (q2 - q1) / dt
        qv[r.vadr] = qd2
        qa[r.vadr] = (qd2 - qd1) / dt
        k.qvel[:] = qv
        k.qacc[:] = qa
        mujoco.mj_forward(m, k)
        k.qacc[:] = qa
        res = np.zeros(m.nv)
        mujoco.mj_rne(m, k, 1, res)
        w_ = self.P["swing_id"]
        for j in r.leg_joints(side):
            i = r.idx[j]
            jid = r.jid[j]
            spring = 0.0
            if m.jnt_stiffness[jid] > 0:
                spring = m.jnt_stiffness[jid] * (q2[i] - m.qpos_spring[m.jnt_qposadr[jid]])
            tff[i] = (1 - w_) * tff[i] + w_ * (res[r.vadr[i]] + spring)
        return tff


# ---------------------------------------------------------------------------- step-length dial
def set_knee_spring(r, t_stance_nm, t_model_nm=None):
    """Scale the knee assist spring (a joint stiffness about springref) so it gives t_stance_nm at the model's
    standing knee angle. t_model_nm: the model's stance torque (measured here when None)."""
    m = r.m
    for s in "LR":
        j = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, f"{s}_knee")
        if m.jnt_stiffness[j] <= 0:
            continue
        if t_model_nm is None:
            a = m.jnt_qposadr[j]
            t_model = m.jnt_stiffness[j] * (r.q_stand[r.idx[f"{s}_knee"]] - m.qpos_spring[a])
        else:
            t_model = t_model_nm
        m.jnt_stiffness[j] *= t_stance_nm / t_model


# gains that may change from step to step (read every tick from Walker.P); everything else is fixed per walk
DIAL_KEYS = ("k_adm", "adm_tau", "adm_lim", "step_gain", "freeze", "lift", "land_ph", "posture", "roll",
             "hip_d", "k_xi", "swing_world", "press", "e_max")


class StepLengthDial:
    """Continuous step length L (m) between tuned points: points = [dict(L, t_ss, t_ds, ctrl), ...] sorted by L.
    at(L) gives the timing and the DIAL_KEYS gains linearly interpolated between the two neighbouring points
    (clamped at the ends); the fixed settings (kv, knee_nom, knee_min, fb, step_fb, swing_id, z_ramp) come from
    the first point. rate: largest change in L per step (m/step)."""

    def __init__(self, points, rate=0.02):
        self.pts = sorted(points, key=lambda p: p["L"])
        self.rate = rate
        self.L_min, self.L_max = self.pts[0]["L"], self.pts[-1]["L"]

    def fixed(self):
        return {k: v for k, v in self.pts[0]["ctrl"].items() if k not in DIAL_KEYS}

    def at(self, L):
        L = min(max(L, self.L_min), self.L_max)
        for a, b in zip(self.pts, self.pts[1:] + self.pts[-1:]):
            if L <= b["L"]:
                break
        u = 0.0 if b["L"] == a["L"] else (L - a["L"]) / (b["L"] - a["L"])

        def mix(x, y):
            if isinstance(x, (list, tuple)):
                return [mix(i, j) for i, j in zip(x, y)]
            if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool):
                return (1 - u) * x + u * y
            return x if u < 0.5 else y
        g = {k: mix(a["ctrl"].get(k, DEFAULT[k]), b["ctrl"].get(k, DEFAULT[k])) for k in DIAL_KEYS}
        return dict(L=L, t_ss=mix(a["t_ss"], b["t_ss"]), t_ds=mix(a["t_ds"], b["t_ds"]), gains=g)

    def steps(self, r, n, L_cmd, hw=None):
        """Footsteps for n steps; L_cmd(k) is the operator's dial at step k (sampled when the step is planned).
        The dial is rate-limited to self.rate per step. Returns (steps, per-step gains)."""
        _, _, feet, _ = r.stand_kinematics()
        hw = hw or abs(feet["L"][0][1] - feet["R"][0][1])
        st, gains, side, L = [], [], "L", None
        for k in range(n):
            want = min(max(L_cmd(k), self.L_min), self.L_max)
            L = want if L is None else L + max(-self.rate, min(self.rate, want - L))
            s = self.at(L)
            dx = 0.0 if k == n - 1 else s["L"]
            st.append(dict(side=side, dxy=(dx, hw if side == "L" else -hw), yaw=0.0, t_ss=s["t_ss"], t_ds=s["t_ds"]))
            gains.append(s["gains"])
            side = "R" if side == "L" else "L"
        return st, gains


def walk_dial(r, dial, n, L_cmd, t_start=0.4, seed=0, damping=True):
    """Walk n steps with the step-length dial; the gains switch at each step boundary. Returns (walker, log, fell).
    damping=False when r already has the dial's leg damping (set_leg_damping must be applied once per robot)."""
    W = Walker(r, dict(dial.fixed(), **dial.at(L_cmd(0))["gains"]), seed=seed)
    if damping:
        set_leg_damping(r, W.P.get("kv", {}))
    W.settle()
    st, gains = dial.steps(r, n, L_cmd)
    ends = np.cumsum([s["t_ss"] + s["t_ds"] for s in st]) + t_start

    def tick(t):
        k = min(int(np.searchsorted(ends, t)), len(st) - 1)
        W.P.update(gains[k])
    log, fell = W.run(st, t_start=t_start, on_tick=tick)
    return W, log, fell
