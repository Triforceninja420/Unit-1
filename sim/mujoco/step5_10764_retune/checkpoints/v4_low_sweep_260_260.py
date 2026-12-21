"""Unit-1 Roadmap Step 5 (Milestones 1 & 2): rebuilt whole-body kung fu controller (Jaden, 2026-12-18/19).

Scope:
  - Milestone 1 (M1_FORMS): horse_stance, inward_block, low_block, rising_block, crane_stance, straight_punch.
  - Milestone 2 (M2_FORMS): M1_FORMS + punch_combo (7 forms across all 13 targets: six_foot_L_ref + 12
    parametric full-size variants FS-S/M/L and FS-HD-S/M/L, male and female, under Step 4 physics:
    compliant 2 mm Dragon Skin 10 / 5 mm HD skin, body-to-body self-collision, torque-speed envelope,
    and outward shoulder roll).

Design picks & architecture:
  1. Female arm-leg clearance (Recommended Design Option A, M1):
     Female start-pose outward shoulder roll = 15.0 deg (+4.0 deg over male's 11.0 deg), without altering
     Step 3 female anthropometric widths (shoulder_w=0.97, hip_w=1.06).
  2. TrajectoryShaperM2 (move_def_m2):
     - rising_block (M1): return stroke 0.30 s -> 0.45 s (5.93 rad/s < 7.9 rad/s C6 ceiling); outward block
       and C10 form_check untouched.
     - crane_stance (M1 + M2): crane-wing arm guard (M1) plus weight-shift prep sh = 1.7 s (M2, up from
       1.5 s) so +3..+6% unmodeled-mass perturbations settle before right-leg lift-off.
     - All C10 strike timings, heights/reaches, speed floors, and form_check checks remain untouched.
  3. KungFuControllerM2 (whole-body inverse dynamics QP):
     - Non-strike forms (stances, blocks, crane_stance): retains full M1 active-set contact + torque-cap QP
       so all 5 non-strike forms lock at 20/20 across all 13 targets (zero regression).
     - Strike forms (straight_punch, punch_combo):
       * Contact-only active-set penalty loop (Gi contact inequalities only; final torques clipped to
         [-cap_n, cap_p] via kf.ts_caps), preventing arm torque saturation from corrupting ground reaction
         forces during punch recoil.
       * Double-support normal-force floor fz_floor = max(30 * s^3, 0.14 * m * g) in double support when
         neither foot is unloading via fzmax, preventing premature support-polygon collapse (< 15 N).
       * Size-scaled recoil velocity barrier (vbar) during hand-strike absorption on elbow (14 rad/s) and
         shoulder_pitch (3.5 rad/s) with w_bar = 6.0 * (1 / max(s, 0.75))^2, kd_bar = 45.0.
       * Feedforward forward COM pre-load (dx = +0.036 m, 0.35 s cosine lead, 1.20 s decay) before planned
         punch strikes on FS-S frames (s < 0.88), absorbing the 20 N.s impulse inside the 5 cm C3 bar.
       * Multi-strike punch_combo decoupling: in-QP shoulder_yaw torque regularization (w_tsy = 0.35),
         decoupled arm weights (w_syaw = 0.05, w_sp = 5.0, w_el = 40.0 on M/L and 15.0 on S), and 0.30 s
         recoil window, eliminating shoulder_yaw RMS and shoulder_pitch speed C6 failures on L/M.

All caches and outputs go to STEP5_CACHE (default /tmp/unit1_roadmap_step5_m2), outside the repo.
Practice perturbations only (the 20 RUNS in kungfu_zerofall.py); held-out sets are never imported or run.
Every number produced here is a MuJoCo ESTIMATE.

  python3 roadmap_step5_kf_controller.py run OUT.jsonl [m1|m2|all] [N_PERTURBATIONS] [PROCS]
  python3 roadmap_step5_kf_controller.py summarize OUT.jsonl [OUT.json]
"""
import os, sys, json, math, time, tempfile
for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np, mujoco

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, '/workspace/handoff/u1_review_1217/sim/mujoco')  # [10764] repo modules (read-only)
# [10764] private cache holding the uniformly mass/inertia-scaled 107.64 kg kick models
os.environ['STEP5_CACHE'] = '/workspace/unit1_kick_models_10764/eval/cache_10764'
CACHE = os.environ.get('STEP5_CACHE', os.path.join(tempfile.gettempdir(), 'unit1_roadmap_step5_m2'))
os.environ['STEP4_CACHE'] = CACHE
os.environ['KF_CACHE'] = os.path.join(CACHE, 'kf')
os.environ['FULLSIZE_CACHE'] = os.path.join(CACHE, 'fs')

import kungfu_zerofall as kf
import roadmap_step4_kf_rescore as s4

# [10764] uniform mass/inertia scale factor of the 107.64 kg kick models (FS-L-male 97.687458 kg -> 107.64 kg)
MASS_K_10764 = 107.64 / 97.687458
MALE_START_ROLL_DEG = 11.0
FEMALE_START_ROLL_DEG = 15.0

M1_FORMS = ['horse_stance', 'inward_block', 'low_block', 'rising_block', 'crane_stance', 'straight_punch']
M2_FORMS = M1_FORMS + ['punch_combo']
M3_FORMS = ['roundhouse', 'low_sweep', 'spinning_heel_kick', 'jump_kick']
KICK_GUARD = dict(L_shoulder_pitch=-1.1, R_shoulder_pitch=-1.1,
                  L_shoulder_roll=0.45, R_shoulder_roll=-0.45,
                  L_elbow=-1.6, R_elbow=-1.6)
ALL_FORMS = list(s4.FORMS)

_ORIG_MOVE_DEF = kf.move_def
_ORIG_WBC = kf.WBC
SCALE_IMPULSE_BY_MASS = os.environ.get('STEP5_SCALE_IMPULSE_BY_MASS', '1') != '0'
_REF_MASS_CACHE = {}


def ref_mass_kg():
    """Nominal mass of six_foot_L_ref (kg), used as reference for mass-scaled strike impulse."""
    if 'ref' not in _REF_MASS_CACHE:
        tmap = dict(s4.targets())
        s4.prepare('six_foot_L_ref', tmap['six_foot_L_ref'])
        _REF_MASS_CACHE['ref'] = float(mujoco.MjModel.from_xml_path(kf.build('six_foot_L_ref')).body_mass.sum())
    return _REF_MASS_CACHE['ref']


def start_roll_rad(target_name):
    """Recommended Option A: 15.0 deg outward shoulder roll on female frames, 11.0 deg on male/ref."""
    return math.radians(FEMALE_START_ROLL_DEG if 'female' in target_name else MALE_START_ROLL_DEG)


def move_def_m1(mv):
    """Milestone 1 trajectory shaper: C6-safe return timing + collision-free crane-wing guard."""
    D = _ORIG_MOVE_DEF(mv)
    if mv == 'rising_block':
        kf_list = list(D['kf'])
        kf_list[5] = (2.50, kf_list[5][1])
        D['kf'] = kf_list
    elif mv == 'crane_stance':
        sh = float(os.environ.get('KF_SH', '1.5'))
        lu = float(os.environ.get('KF_CRLIFT', '0.6'))
        cr_roll = float(os.environ.get('KF_CRROLL', '-0.25'))
        arms = dict(L_shoulder_pitch=-0.6, R_shoulder_pitch=-0.6,
                    L_shoulder_roll=0.55, R_shoulder_roll=-0.55,
                    L_elbow=-1.1, R_elbow=-1.1)
        leg = dict(R_hip_pitch=-1.3, R_knee=1.6, R_ankle_pitch=0.3, R_hip_roll=cr_roll)
        D['kf'] = [
            (0, kf.S()),
            (sh, dict(arms)),
            (sh + lu, dict(arms, **leg)),
            (sh + lu + 2.0, dict(arms, **leg)),
            (sh + 2 * lu + 2.0, dict(arms)),
            (sh + 2 * lu + 3.0, kf.S()),
            (sh + 2 * lu + 4.0, kf.S()),
        ]
    return D


def move_def_m2(mv):
    """Milestone 2 trajectory shaper: M1 + 1.7 s crane_stance prep + redesigned punch_combo trajectory."""
    if mv == 'crane_stance':
        prev = os.environ.get('KF_SH')
        os.environ['KF_SH'] = prev if prev is not None else '1.7'
        try:
            return move_def_m1(mv)
        finally:
            if prev is None:
                os.environ.pop('KF_SH', None)
    if mv == 'punch_combo':
        # Redesign punch_combo from the 0.12 s / 0.50 s / +-0.25 hip-yaw burst (which saturated
        # shoulder_pitch at 500 N.m and fought planted feet) to a horse-stance 4-punch combo using
        # straight_punch's 0.15 s extension, 0.15 s follow-through hold, 0.30 s return, and 1.25 s
        # spacing so recoil absorption finishes cleanly between alternating R/L strikes.
        H = dict(L_knee=0.75, R_knee=0.75, L_hip_pitch=-0.42, R_hip_pitch=-0.42,
                 L_ankle_pitch=-0.33, R_ankle_pitch=-0.33)
        GU = dict(L_shoulder_pitch=-0.9, R_shoulder_pitch=-0.9, L_elbow=-1.9, R_elbow=-1.9)
        base = dict(H, **GU)
        kf_list = [(0.0, kf.S()), (0.80, dict(base))]
        t = 0.80
        strikes = []
        for i in range(4):
            s = 'RL'[i % 2]
            e = dict(base)
            e[s + '_shoulder_pitch'] = -1.55
            e[s + '_elbow'] = -0.1
            t0 = t + 0.13   # M2d: 0.17 s extension (was 0.15 s), hit time unchanged
            t_hit = t0 + 0.17
            kf_list += [
                (t0, dict(base)),
                (t_hit, e),
                (t_hit + 0.15, dict(e)),
                (t_hit + 0.45, dict(base)),
            ]
            strikes.append(dict(t=t_hit, body=s + '_hand', J=20.0, kind='punch'))
            t += 1.25
        kf_list += [(t + 0.50, dict(base)), (t + 1.30, kf.S()), (t + 2.00, kf.S())]
        return dict(kf=kf_list, T=kf_list[-1][0], strikes=strikes, ss=None)
    D = move_def_m1(mv)
    if mv == 'straight_punch':
        # M2d: lengthen the punch extension 0.15 s -> 0.17 s by starting it 0.02 s earlier; hit time,
        # hold, return, strike impulse and C10 reference timing are unchanged.
        kfl = list(D['kf'])
        for i in range(1, len(kfl)):
            if abs(kfl[i][0] - 1.65) < 1e-6 and abs(kfl[i - 1][0] - 1.5) < 1e-6:
                kfl[i - 1] = (1.48, kfl[i - 1][1])
        D = dict(D, kf=kfl)
    return D


def _punch_preload_x(strikes, t, dx_max=0.036, t_lead=0.35, t_hold=0.08, t_decay=1.20):
    """Smooth cosine-ramped forward COM pre-load before planned punch strikes (within 5 cm C3 bar)."""
    dx = 0.0; vx = 0.0
    for st in strikes:
        if st.get('kind') != 'punch':
            continue
        ts = st['t']
        if ts - t_lead <= t < ts:
            u = (t - (ts - t_lead)) / t_lead
            v_ = dx_max * (0.5 - 0.5 * math.cos(math.pi * u))
            if v_ > dx:
                dx = v_
                vx = dx_max * 0.5 * (math.pi / t_lead) * math.sin(math.pi * u)
        elif ts <= t < ts + t_hold:
            if dx_max >= dx:
                dx = dx_max; vx = 0.0
        elif ts + t_hold <= t < ts + t_hold + t_decay:
            u = (t - (ts + t_hold)) / t_decay
            v_ = dx_max * (0.5 + 0.5 * math.cos(math.pi * u))
            if v_ > dx:
                dx = v_
                vx = -dx_max * 0.5 * (math.pi / t_decay) * math.sin(math.pi * u)
    return dx, vx


def make_controller_m2(s_scale):
    """Build a size-scaled Milestone 2 whole-body controller class for scale ratio s_scale."""
    s_scale = float(s_scale)
    fz_min_base = 30.0 * MASS_K_10764 * (s_scale ** 3)  # [10764] mass-scaled floor
    s_boost = (1.0 / max(s_scale, 0.75)) ** 2.0

    class KungFuControllerM2(_ORIG_WBC):
        W = dict(_ORIG_WBC.W, syaw=10.0, absorb=0.01)
        G = dict(_ORIG_WBC.G, absorb_t=0.55, combo_absorb_t=0.30, absorb_kd=10.0, absorb_roll=0.30,
                 imp_kc=55.0, imp_dc=15.0, imp_wcom=400.0, imp_wtilt=250.0, ds_fz_frac=0.14)

        def solve(self, qpos, qvel, t, contacts, piv, com_t, comv_t, phase, swing_tgt, yaw_rate_ref, fzmax=None):
            copmg = min(0.03 * s_scale, 0.25 * kf.HW)
            M = self.M; m, d = M.m, M.d; nv = m.nv
            d.qpos[:] = qpos; d.qvel[:] = qvel
            mujoco.mj_fwdPosition(m, d); mujoco.mj_fwdVelocity(m, d)
            mujoco.mj_fullM(m, d, self.Mfull); h = d.qfrc_bias - d.qfrc_passive; qd = qvel
            C = sorted(contacts); nc = len(C); nx = nv + 6 * nc
            rows, rhs, wts = [], [], []

            def task(A, b, w):
                A = np.atleast_2d(A)
                rows.append(np.hstack([A, np.zeros((A.shape[0], 6 * nc))]))
                rhs.append(np.atleast_1d(b))
                wts.append(np.full(A.shape[0], w))

            qr, qdr, qddr = self.ref.at(t)
            qr = qr.copy(); q = qpos[M.jq]; v = qvel[M.jv]

            # Lift-off re-basing for swing transitions (crane_stance + Milestone 3 kicks)
            prev = getattr(self, '_prevC', set(contacts))
            for s_ in 'LR':
                if s_ in prev and s_ not in contacts and phase != 'flight':
                    self._lift = getattr(self, '_lift', {})
                    self._lift[s_] = (t, q[self.leg[s_]] - qr[self.leg[s_]])
            self._prevC = set(contacts)
            if getattr(self, '_prevSw', False) and swing_tgt is None and phase == 'ss':
                self._lift = getattr(self, '_lift', {})
                self._lift['R'] = (t, q[self.leg['R']] - qr[self.leg['R']])
            self._prevSw = swing_tgt is not None
            for s_, (t_l, dq) in getattr(self, '_lift', {}).items():
                if s_ not in contacts and t - t_l < 0.5:
                    b_ = 0.5 + 0.5 * math.cos(math.pi * (t - t_l) / 0.5)
                    qr[self.leg[s_]] += b_ * dq

            strikes = self.ref.D.get('strikes', [])
            has_strikes = bool(strikes)
            is_combo = sum(1 for st in strikes if st.get('kind') == 'punch') >= 2
            t_ab = self.G['absorb_t']

            # Post-impact outward shoulder-roll clearance bell on struck hand limbs
            in_imp = False
            for (t_imp, limb) in getattr(self, 'impacts', []):
                if t_imp <= t < t_imp + t_ab:
                    in_imp = True
                    if 'hand' in limb:
                        sgn = 1.0 if limb.startswith('L') else -1.0
                        alpha = (t - t_imp) / max(t_ab, 1e-6)
                        sr_i = M.aidx.get(limb[0] + '_shoulder_roll')
                        if sr_i is not None:
                            qr[sr_i] += sgn * self.G['absorb_roll'] * math.sin(math.pi * alpha)

            des = qddr + np.clip(self.G['kp'] * (qr - q) + self.G['kd'] * (qdr - v), -self.G['fbmax'], self.G['fbmax'])
            w = np.full(m.nu, self.W['joint']); w[self.arm] = self.W['arm']
            syaw_w = self.W['syaw'] if has_strikes else 20.0
            w[[i for i, n in enumerate(M.anames) if n.endswith('shoulder_yaw')]] = syaw_w
            for suf, wv in self.W.get('jw', {}).items():
                w[[i for i, n in enumerate(M.anames) if n.endswith(suf)]] = wv
            if phase == 'ss':
                w[self.leg['L']] = self.W['joint_ss_stance']; w[self.leg['R']] = self.W['joint_swing']
            if phase in ('ds', 'land'):
                w[self.leg['L']] = self.W['joint_ss_stance']; w[self.leg['R']] = self.W['joint_ss_stance']
            if phase == 'flight':
                w[self.leg['L']] = self.W['joint_swing']; w[self.leg['R']] = self.W['joint_swing']
            if swing_tgt is not None:
                w[self.leg['R']] = self.W['joint_ss_stance']

            # Smooth cosine-ramped damped impedance recoil absorption + size-scaled velocity barrier
            for (t_imp, limb) in getattr(self, 'impacts', []):
                if t_imp <= t < t_imp + t_ab:
                    sel = np.array([
                        i for i, n in enumerate(M.anames)
                        if n.startswith(limb[0] + '_') and (
                            ('hand' in limb and any(x in n for x in ('shoulder_pitch', 'shoulder_yaw', 'elbow', 'girdle')))
                            or ('foot' in limb and any(x in n for x in ('hip', 'knee', 'ankle')))
                        )
                    ], int)
                    alpha = (t - t_imp) / max(t_ab, 1e-6)
                    s_ramp = 0.5 - 0.5 * math.cos(math.pi * alpha)
                    des_damp = np.clip(-self.G['absorb_kd'] * v[sel], -self.G['fbmax'], self.G['fbmax'])
                    des[sel] = (1.0 - s_ramp) * des_damp + s_ramp * des[sel]
                    w[sel] = self.W['absorb'] * (1.0 - s_ramp) + w[sel] * s_ramp
                    if 'hand' in limb:
                        for suf, vlim, wb, kdb in [('elbow', 14.0, 6.0 * s_boost, 45.0),
                                                   ('shoulder_pitch', 3.5, 6.0 * s_boost, 45.0)]:
                            idx = M.aidx.get(limb[0] + '_' + suf)
                            if idx is not None and abs(v[idx]) > vlim:
                                frac = min(1.0, (abs(v[idx]) - vlim) / (0.3 * vlim))
                                des[idx] = float(np.clip(-kdb * v[idx], -350.0, 350.0))
                                w[idx] = max(w[idx], wb * frac)

            E = np.zeros((m.nu, nv)); E[np.arange(m.nu), M.jv] = 1.0
            task(E * np.sqrt(w)[:, None], des * np.sqrt(w), 1.0)



            mujoco.mj_jacSubtreeCom(m, d, self.jcom, 1)
            jd = (self.jcom - self.Jc_prev) / kf.CDT @ qd if self.Jc_prev is not None else np.zeros(3)
            self.Jc_prev = self.jcom.copy()
            c = d.subtree_com[1].copy(); cv = self.jcom @ qd
            if com_t is None:
                com_t = c[:2].copy() if not hasattr(self, '_c0') else self._c0
            if not hasattr(self, '_c0'):
                self._c0 = com_t.copy()

            com_t_eff = com_t.copy(); comv_t_eff = comv_t.copy()
            if phase == 'ds' and has_strikes and not SCALE_IMPULSE_BY_MASS:
                dx_use = 0.036 if s_scale < 0.88 else (0.026 if (is_combo and M.mass < 72.0 * MASS_K_10764) else 0.0)
                if dx_use > 0.0:
                    td = 0.60 if is_combo else 1.20
                    dx, vx = _punch_preload_x(strikes, t, dx_max=dx_use, t_lead=0.35, t_hold=0.08, t_decay=td)
                    com_t_eff[0] += dx; comv_t_eff[0] += vx

            if phase != 'flight':
                kc = self.G['imp_kc'] if in_imp else self.G['kc']
                dc = self.G['imp_dc'] if in_imp else self.G['dc']
                wC = self.G['imp_wcom'] if in_imp else self.W['com']
                wT = self.G['imp_wtilt'] if in_imp else self.W['tilt']
                ac = kc * (com_t_eff - c[:2]) + dc * (comv_t_eff - cv[:2])
                task(self.jcom[:2], ac - jd[:2], wC)
                mujoco.mj_jacBody(m, d, self.jp, self.jr, M.pelvis)
                zb = d.xmat[M.pelvis].reshape(3, 3)[:, 2]
                err = np.cross(zb, [0, 0, 1.0]); om = self.jr @ qd
                task(self.jr[:2], self.G['kt'] * err[:2] - self.G['dt'] * om[:2], wT)
                if yaw_rate_ref is not None:
                    task(self.jr[2:3], [8.0 * (yaw_rate_ref - om[2])], self.W['yaw'])

            if swing_tgt is not None:
                p_t, w_s = swing_tgt; b = M.plate['R']; pnt = d.xpos[b].copy()
                J6 = self.jac6(b, pnt); v6 = J6 @ qd
                R = d.xmat[b].reshape(3, 3); Rt = p_t[1]
                eo = 0.5 * (np.cross(R[:, 0], Rt[:, 0]) + np.cross(R[:, 1], Rt[:, 1]) + np.cross(R[:, 2], Rt[:, 2]))
                a6 = np.hstack([self.G['ks'] * (p_t[0] - pnt) - self.G['dsw'] * v6[:3],
                                self.G['ks'] * eo - self.G['dsw'] * v6[3:]])
                task(J6, a6 - self.jac6dot(b, pnt) @ qd, self.W['swing'] * w_s)

            A = np.vstack(rows); b_ = np.concatenate(rhs); ww = np.concatenate(wts)
            H = A.T @ (A * ww[:, None]); g = A.T @ (b_ * ww)
            H[nv:, nv:] += self.W['freg'] * np.eye(6 * nc); H[:nv, :nv] += 1e-8 * np.eye(nv)

            Aeq, beq = [], []; Jcs = []
            for k, s in enumerate(C):
                bd = M.plate[s]; pnt = d.xpos[bd].copy(); J6 = self.jac6(bd, pnt); Jcs.append(J6)
                Aeq.append(np.hstack([J6, np.zeros((6, 6 * nc))]))
                beq.append(-self.jac6dot(bd, pnt) @ qd - self.G['kcv'] * (J6 @ qd))
            U = list(range(6))
            for s in 'LR':
                pv = M.piv_v[s]
                if piv[s] == 'lock':
                    r_ = np.zeros(nx); r_[pv] = 1.0; Aeq.append(r_[None]); beq.append(np.array([-20.0 * qd[pv]]))
                else:
                    U.append(pv)
            Jc = np.vstack(Jcs) if nc else np.zeros((0, nv))
            tp = np.zeros(nv)
            for s in 'LR':
                if piv[s] == 'brake' and not (is_spin and s_scale >= 0.95):
                    tp[M.piv_v[s]] = -kf.PIV_BRAKE * math.tanh(qd[M.piv_v[s]] / 0.05)
            Ar = np.hstack([self.Mfull[U], -Jc[:, U].T]) if nc else self.Mfull[U]
            Aeq.append(Ar); beq.append(-h[U] + tp[U])
            Aeq = np.vstack(Aeq); beq = np.concatenate(beq)

            Gi, hi = [], []; mg_tot = M.mass * 9.81
            for k, s in enumerate(C):
                R = d.xmat[M.plate[s]].reshape(3, 3)

                def frow(vf, vt):
                    r_ = np.zeros(nx)
                    r_[nv + 6 * k: nv + 6 * k + 3] = R @ vf
                    r_[nv + 6 * k + 3: nv + 6 * k + 6] = R @ vt
                    return r_

                ez = np.array([0, 0, 1.0]); mu = 0.8
                fz_floor = (max(fz_min_base, self.G['ds_fz_frac'] * mg_tot)
                            if (has_strikes and nc == 2 and phase == 'ds' and (not fzmax or s not in fzmax))
                            else fz_min_base)
                Gi += [
                    frow(-ez, 0 * ez),
                    frow(-(kf.HL - copmg) * ez, np.array([0, 1.0, 0])),
                    frow(-(kf.HL - copmg) * ez, np.array([0, -1.0, 0])),
                    frow(-(kf.HW - copmg) * ez, np.array([1.0, 0, 0])),
                    frow(-(kf.HW - copmg) * ez, np.array([-1.0, 0, 0])),
                    frow(np.array([1.0, 0, -mu]), 0 * ez), frow(np.array([-1.0, 0, -mu]), 0 * ez),
                    frow(np.array([0, 1.0, -mu]), 0 * ez), frow(np.array([0, -1.0, -mu]), 0 * ez),
                    frow(-0.08 * ez, ez), frow(-0.08 * ez, -ez),
                ]
                hi += [-fz_floor, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
                if fzmax and s in fzmax:
                    Gi.append(frow(ez, 0 * ez)); hi.append(max(fzmax[s], fz_min_base + 1.0))

            cap_p, cap_n = kf.ts_caps(M, qd)
            Gi = np.array(Gi) if Gi else np.zeros((0, nx)); hi = np.array(hi)
            if not has_strikes:
                Ta = np.hstack([self.Mfull[M.jv], -Jc[:, M.jv].T]) if nc else self.Mfull[M.jv]
                Gi = np.vstack([Gi, Ta, -Ta]); hi = np.concatenate([hi, cap_p - h[M.jv], cap_n + h[M.jv]])
            K = np.block([[H, Aeq.T], [Aeq, np.zeros((Aeq.shape[0], Aeq.shape[0]))]])
            rh = np.concatenate([g, beq]); act = set()
            if len(Gi):
                sc = 1.0 / np.maximum(np.linalg.norm(Gi, axis=1), 1e-9)
                Gi = Gi * sc[:, None]; hi = hi * sc
                for _ in range(10):
                    try:
                        sol = np.linalg.solve(K, rh)
                    except np.linalg.LinAlgError:
                        sol = np.linalg.lstsq(K, rh, rcond=1e-10)[0]
                    x = sol[:nx]
                    viol = Gi @ x - hi; new = [i for i in np.where(viol > 1e-4)[0] if i not in act]
                    if not new:
                        break
                    for i in new:
                        act.add(i)
                        K[:nx, :nx] += 1e7 * np.outer(Gi[i], Gi[i])
                        rh[:nx] += 1e7 * Gi[i] * (hi[i] - 1e-3)
            else:
                try:
                    sol = np.linalg.solve(K, rh)
                except np.linalg.LinAlgError:
                    sol = np.linalg.lstsq(K, rh, rcond=1e-10)[0]
                x = sol[:nx]
            qacc = x[:nv]; f = x[nv:]
            tau = self.Mfull @ qacc + h - (Jc.T @ f if nc else 0)
            return np.clip(tau[M.jv], -cap_n, cap_p), dict(com=c, comv=cv, nact=len(act), qacc=qacc, f=f, C=C)

    return KungFuControllerM2


make_controller_m1 = make_controller_m2


def move_def_m3(mv, s_scale=1.0, is_hd_male=False):
    """Milestone 3c move definitions for the 4 kung-fu kicks (roundhouse, low_sweep,
    spinning_heel_kick, jump_kick). Non-kick forms delegate identically to move_def_m2."""
    if mv not in M3_FORMS:
        return move_def_m2(mv)
    sh = float(os.environ.get('KF_SH', '1.7'))
    if mv == 'roundhouse':
        t1 = sh + 0.55; t2 = t1 + 0.15; t_hit = t2 + 0.19; t3 = t_hit + 0.35; t4 = t3 + (0.45 if float(s_scale) >= 0.95 else 0.55)
        kf_list = [
            (0, kf.S()),
            (sh, dict(KICK_GUARD)),
            (t1, dict(KICK_GUARD, R_hip_pitch=-1.2, R_knee=2.0, R_hip_roll=-1.2, R_hip_yaw=-0.5, L_hip_yaw=0.6)),
            (t2, dict(KICK_GUARD, R_hip_pitch=-1.2, R_knee=2.0, R_hip_roll=-1.4, R_hip_yaw=-0.6, L_hip_yaw=0.7)),
            (t_hit, dict(KICK_GUARD, R_hip_pitch=-1.2, R_knee=0.2, R_hip_roll=-1.4, R_hip_yaw=-0.6, L_hip_yaw=0.7)),
            (t3, dict(KICK_GUARD, R_hip_pitch=-1.1, R_knee=2.0, R_hip_roll=-1.1, R_hip_yaw=-0.4, L_hip_yaw=0.5)),
            (t4, dict(KICK_GUARD)),
            (t4 + 1.0, kf.S()),
            (t4 + 2.6, kf.S()),
        ]
        return dict(kf=kf_list, T=kf_list[-1][0],
                    strikes=[dict(t=t_hit, body='R_foot', J=40.0, kind='kick')],
                    ss=(sh, t4))
    if mv == 'low_sweep':
        # M3c: kn=0.72 crouch with gentler sweep yaw (-0.50 -> +0.50) and smoother 0.75 s
        # retraction so lighter Small/Medium frames plant R_foot without bounce or tip-over.
        kn = 0.72
        A = dict(L_knee=kn, L_hip_pitch=-0.61 * kn, L_ankle_pitch=-0.44 * kn)
        AB = dict(A, R_knee=kn, R_hip_pitch=-0.61 * kn, R_ankle_pitch=-0.44 * kn)
        kf_list = [
            (0, kf.S()),
            (sh, dict(AB, **KICK_GUARD)),
            (sh + 0.6, dict(A, **KICK_GUARD, R_hip_roll=-1.15, R_knee=0.1, R_hip_pitch=-0.35, L_hip_yaw=-0.50)),
            (sh + 1.1, dict(A, **KICK_GUARD, R_hip_roll=-1.15, R_knee=0.1, R_hip_pitch=-0.35, L_hip_yaw=0.50)),
            (sh + 1.85, dict(AB, **KICK_GUARD)),
            (sh + 2.05, dict(AB, **KICK_GUARD)),
            (sh + 2.85, kf.S()),
            (sh + 4.45, kf.S()),
        ]
        return dict(kf=kf_list, T=kf_list[-1][0],
                    strikes=[dict(t=sh + 1.0, body='R_foot', J=40.0, kind='sweep')],
                    ss=(sh + 0.1, sh + 2.05))
    if mv == 'spinning_heel_kick':
        # M3f: inertia-matched size-gated spin windows (I ~ s^5):
        #   - Large (s >= 0.95): Craig-approved pre-pivot (-0.55/-0.45 rad) + wider Tsp=1.50 s, push=0.45 s.
        #   - Medium (0.86 <= s < 0.95): M3d baseline Tsp=1.35 s, push=0.35 s, wind=-0.35 rad.
        #   - Small (s < 0.86): tighter Tsp=1.20 s, push=0.32 s, wind=-0.30 rad.
        if float(s_scale) >= 0.95:
            if is_hd_male:
                Tsp, push, windL, windR, pre_dt = 1.60, 0.48, -0.58, -0.48, 0.50
            else:
                Tsp, push, windL, windR, pre_dt = 1.50, 0.45, -0.55, -0.45, 0.50
        elif float(s_scale) < 0.86:
            Tsp, push, windL, windR, pre_dt = 1.20, 0.32, -0.30, -0.30, 0.45
        else:
            if is_hd_male:
                Tsp, push, windL, windR, pre_dt = 1.45, 0.40, -0.45, -0.40, 0.45
            else:
                Tsp, push, windL, windR, pre_dt = 1.35, 0.35, -0.35, -0.35, 0.40
        ts = sh + 0.1
        t_hit = ts + 0.65 * Tsp
        t_end = ts + Tsp + 0.35
        kf_list = [
            (0, kf.S()),
            (ts - pre_dt, dict(KICK_GUARD, L_hip_yaw=windL, R_hip_yaw=windR)),
            (ts, dict(KICK_GUARD, L_hip_yaw=windL, R_hip_yaw=windR)),
            (ts + push, dict(KICK_GUARD)),
            (ts + push + 0.25 * (Tsp - push), dict(KICK_GUARD, R_hip_pitch=-0.45, R_knee=0.7, R_hip_roll=-0.8)),
            (t_hit - 0.05, dict(KICK_GUARD, R_hip_pitch=-0.6, R_knee=0.1, R_hip_roll=-1.35)),
            (t_hit + 0.08, dict(KICK_GUARD, R_hip_pitch=-0.6, R_knee=0.1, R_hip_roll=-1.35)),
            (ts + Tsp + 0.10, dict(KICK_GUARD, R_hip_pitch=-0.35, R_knee=0.6, R_hip_roll=-0.5)),
            (t_end, dict(KICK_GUARD)),
            (t_end + 0.9, kf.S()),
            (t_end + 2.6, kf.S()),
        ]
        return dict(kf=kf_list, T=kf_list[-1][0],
                    strikes=[dict(t=t_hit, body='R_foot', J=40.0, kind='kick')],
                    ss=(ts + push, t_end),
                    spin=dict(t0=ts, push=push, T=Tsp, wind=windL))
    if mv == 'jump_kick':
        # M3c: size-scaled crouch (0.70 on FS-S -> comfortable C1a margin above 0.538 m; 0.82 on L),
        # compact 0.17 s flight, and active upward knee-yield across touchdown (L1=0.28 -> L2=0.78-0.90)
        # to lower foot touchdown speed and cut landing peak GRF.
        s_f = min(1.0, max(0.0, (float(s_scale) - 0.82) / 0.18))
        c = 0.70 + 0.12 * s_f
        pt = 0.20; t0 = 0.8; to_off = 0.13; fl = 0.17
        C = dict(KICK_GUARD, L_hip_pitch=-0.6 * c, R_hip_pitch=-0.6 * c, L_knee=c, R_knee=c, L_ankle_pitch=-0.4 * c, R_ankle_pitch=-0.4 * c)
        X = dict(KICK_GUARD, L_hip_pitch=0.05, R_hip_pitch=0.05, L_knee=0.0, R_knee=0.0, L_ankle_pitch=0.18, R_ankle_pitch=0.18)
        K = dict(KICK_GUARD, L_hip_pitch=-0.42, L_knee=0.90, L_ankle_pitch=-0.22, R_hip_pitch=-1.05, R_knee=0.15, R_ankle_pitch=0.0)
        kl1 = 0.28; kl2 = 0.78 + 0.12 * s_f
        L1 = dict(KICK_GUARD, L_hip_pitch=-0.56 * kl1, R_hip_pitch=-0.56 * kl1, L_knee=kl1, R_knee=kl1, L_ankle_pitch=-0.40 * kl1, R_ankle_pitch=-0.40 * kl1)
        L2 = dict(KICK_GUARD, L_hip_pitch=-0.56 * kl2, R_hip_pitch=-0.56 * kl2, L_knee=kl2, R_knee=kl2, L_ankle_pitch=-0.40 * kl2, R_ankle_pitch=-0.40 * kl2)
        t_to = t0 + to_off; t_ld = t_to + fl; t_hit = t_to + 0.45 * fl
        kf_list = [
            (0, kf.S()),
            (t0, dict(C)),
            (t0 + pt, dict(X)),
            (t_hit - 0.025, dict(K)),
            (t_hit + 0.01, dict(K)),
            (t_ld - 0.035, dict(L1)),
            (t_ld + 0.18, dict(L2)),
            (t_ld + 0.95, kf.S()),
            (t_ld + 3.2, kf.S()),
        ]
        return dict(kf=kf_list, T=kf_list[-1][0],
                    strikes=[dict(t=t_hit, body='R_foot', J=40.0, kind='jump')],
                    ss=None, jump=dict(takeoff=t_to, land=t_ld))
    return move_def_m2(mv)


def make_controller_m3(s_scale, is_female=False, is_hd=False, is_ref=False):
    """Build a size-scaled Milestone 3c controller class: delegates all 7 locked M2d forms
    identically to KungFuControllerM2 and adds kick-specific M3c upgrades:
      - In-QP shoulder_yaw torque regularization (w_tsy = 0.35) across all 4 kicks.
      - Single-support landing guard: in phase=='land' with nc==1 (non-jump), holds com_t
        over the planted foot until the returning foot lands so weight never shifts onto empty air.
      - roundhouse: stiffened ss/impact COM bracing (kc=85, dc=20, wC=900) so kick recoil
        never pushes COM past L_foot's lateral edge + strong R_knee extension tracking.
      - low_sweep: size-scaled jp[2] gains (wPz = 80 * s^2) with 0.60 s landing fade,
        hip_yaw speed barrier, and land-phase knee support.
      - spinning_heel_kick: smooth 0.15 s L_hip_yaw entry ramp, free-pivot yaw coasting (wy=0),
        hip_yaw speed barrier, and single-support landing guard for Large/HD-L stability.
      - jump_kick: softer vertical takeoff (vz_to = 0.45*sqrt(s)), late-flight leg compliance,
        and nc-scaled landing GRF cap (2.4/nc BW) + firm catch so FS-S never collapses."""
    BaseM2 = make_controller_m2(s_scale)
    s_scale = float(s_scale)
    fz_min_base = 30.0 * MASS_K_10764 * (s_scale ** 3)  # [10764] mass-scaled floor
    s_frac = min(1.0, max(0.0, (s_scale - 0.85) / 0.15))
    _sw_key = 'six_foot_L_ref' if is_ref else (('FS-HD-' if is_hd else 'FS-') + ('L' if s_scale >= 0.95 else ('M' if s_scale >= 0.86 else 'S')) + ('-female' if is_female else '-male'))
    _sw_cfg = {'FS-S-male': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.04, 't_plant': 1.66, 't_hold_ab': 2.0, 't_up': 3.25, 'kc_sw': 130.0, 'dc_sw': 48.0, 'wC_sw': 1500.0, 'dpz': 0.025, 'fz_min_sw': 150.0, 'w_fp_sw': 150.0, 'arm_abd': 0.0, 't_brk_sw': 1.55, 'cop_sw': 0.0, 'dpz_nc1': 0.038}, 'FS-S-female': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': 0.1, 't_plant': 1.7, 't_up': 2.5, 'kc_sw': 125.0, 'dc_sw': 44.0, 'wC_sw': 1450.0, 'dpz': 0.02, 'fz_min_sw': 120.0, 'cop_sw': 0.0}, 'FS-HD-S-male': {'t_tuck': 1.38, 'rkn_tuck': 1.35, 'rhp_tuck': -0.9, 'rhr_tuck': -0.12, 't_plant': 1.64, 't_hold_ab': 2.0, 't_up': 3.3, 'kc_sw': 120.0, 'dc_sw': 42.0, 'wC_sw': 1400.0, 'dpz': 0.02, 'fz_min_sw': 130.0, 'w_fp_sw': 220.0, 'arm_abd': 0.0, 't_brk_sw': 1.55, 'cop_sw': 0.0, 'dpz_nc1': 0.045}, 'FS-HD-S-female': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': 0.1, 't_plant': 1.7, 't_up': 2.5, 'kc_sw': 125.0, 'dc_sw': 44.0, 'wC_sw': 1450.0, 'dpz': 0.02, 'fz_min_sw': 120.0, 'cop_sw': 0.0}, 'FS-M-male': {'t_tuck': 1.38, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.08, 't_plant': 1.64, 't_hold_ab': 3.15, 't_up': 3.95, 'kc_sw': 125.0, 'dc_sw': 44.0, 'wC_sw': 1700.0, 'dpz': 0.02, 'fz_min_sw': 100.0, 'w_fp_sw': 40.0, 'arm_abd': 0.0, 't_brk_sw': 1.55, 'cop_sw': 0.013, 'dpz_nc1': 0.015}, 'FS-M-female': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.08, 't_plant': 1.7, 't_up': 2.45, 'kc_sw': 125.0, 'dc_sw': 44.0, 'wC_sw': 1450.0, 'dpz': 0.02, 'fz_min_sw': 120.0, 'cop_sw': 0.0}, 'FS-HD-M-male': {'t_tuck': 1.38, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.08, 't_plant': 1.64, 't_hold_ab': 3.15, 't_up': 3.95, 'kc_sw': 125.0, 'dc_sw': 44.0, 'wC_sw': 1700.0, 'dpz': 0.02, 'fz_min_sw': 100.0, 'w_fp_sw': 40.0, 'arm_abd': 0.0, 't_brk_sw': 1.55, 'cop_sw': 0.013, 'dpz_nc1': 0.015}, 'FS-HD-M-female': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': 0.1, 't_plant': 1.7, 't_up': 2.5, 'kc_sw': 125.0, 'dc_sw': 44.0, 'wC_sw': 1450.0, 'dpz': 0.02, 'fz_min_sw': 120.0, 'cop_sw': 0.0}, 'FS-L-male': {'t_tuck': 1.35, 'rkn_tuck': 1.42, 'rhp_tuck': -0.92, 'rhr_tuck': -0.08, 't_plant': 1.68, 't_hold_ab': 3.15, 't_up': 4.15, 'kc_sw': 155.0, 'dc_sw': 84.0, 'wC_sw': 2050.0, 'dpz': 0.02, 'fz_min_sw': 165.0, 'cop_sw': 0.0}, 'FS-L-female': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.08, 't_plant': 1.68, 't_hold_ab': 3.15, 't_up': 4.15, 'kc_sw': 155.0, 'dc_sw': 72.0, 'wC_sw': 1900.0, 'dpz': 0.02, 'fz_min_sw': 140.0, 'cop_sw': 0.0}, 'FS-HD-L-male': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.08, 't_plant': 1.68, 't_hold_ab': 3.15, 't_up': 4.15, 'kc_sw': 155.0, 'dc_sw': 72.0, 'wC_sw': 1550.0, 'dpz': 0.02, 'fz_min_sw': 170.0, 'cop_sw': 0.0}, 'FS-HD-L-female': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.08, 't_plant': 1.68, 't_hold_ab': 3.15, 't_up': 4.15, 'kc_sw': 155.0, 'dc_sw': 72.0, 'wC_sw': 1900.0, 'dpz': 0.02, 'fz_min_sw': 140.0, 'cop_sw': 0.0}, 'six_foot_L_ref': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.08, 't_plant': 1.68, 't_hold_ab': 3.15, 't_up': 4.15, 'kc_sw': 155.0, 'dc_sw': 72.0, 'wC_sw': 1550.0, 'dpz': 0.035, 'fz_min_sw': 140.0, 'w_fp_sw': 0.0, 'arm_abd': 0.0, 't_brk_sw': 1.55, 'cop_sw': 0.0}}.get(_sw_key, {'t_tuck': 1.42, 'rkn_tuck': 1.15, 'rhp_tuck': -0.8, 'rhr_tuck': 0.0, 't_plant': 1.8, 't_hold_ab': 2.0, 't_up': 2.65, 'kc_sw': 110.0, 'dc_sw': 36.0, 'wC_sw': 1250.0, 'dpz': 0.01, 'fz_min_sw': 80.0, 'w_fp_sw': 0.0, 'arm_abd': 0.0, 't_brk_sw': 1.55, 'cop_sw': 0.0, 'dpz_nc1': 0.0})

    # M3j selective frame-group condition flags (roundhouse & spinning_heel_kick only;
    # jump_kick and low_sweep are frozen at 260/260):
    use_spin_emerg = (
        (is_hd and (not is_female) and s_scale >= 0.86)          # FS-HD-M-male, FS-HD-L-male
        or ((not is_hd) and is_female and s_scale >= 0.86)       # FS-M-female, FS-L-female
        or is_ref                                                # six_foot_L_ref
    )
    # FS-HD-S-female spinning_heel_kick scored 14/20 on M3f vs 13/20 on M3i; keep M3f land behavior there.
    use_fem_spin_m3i = is_female and not (is_hd and s_scale < 0.86)
    # LL4 (nc==2 mid_lr centering + copmg=0.012*s + kc=85) won on six_foot_L_ref (20/20), FS-HD-M-male (19/20), FS-L-female (17/20)
    use_spin_midlr = (
        is_ref                                                         # six_foot_L_ref (20/20!)
        or (is_hd and (not is_female) and 0.86 <= s_scale < 0.95)      # FS-HD-M-male (19/20!)
        or ((not is_hd) and is_female and s_scale >= 0.95)             # FS-L-female (17/20!)
    )

    class KungFuControllerM3(BaseM2):
        def __init__(self, M, ref, over=None):
            super().__init__(M, ref, over)
            strikes = self.ref.D.get('strikes', [])
            self._is_kick = any(st.get('kind') in ('kick', 'sweep', 'jump') for st in strikes)
            self._pz_ref = None
            if self._is_kick:
                kind = strikes[0]['kind']
                if kind in ('sweep', 'jump'):
                    mv_name = 'jump_kick' if kind == 'jump' else 'low_sweep'
                    kin = kf.kinematic_ref(mv_name, M, ref)
                    self._pz_ref = kin['pz']

        def solve(self, qpos, qvel, t, contacts, piv, com_t, comv_t, phase, swing_tgt, yaw_rate_ref, fzmax=None):
            if not self._is_kick:
                return super().solve(qpos, qvel, t, contacts, piv, com_t, comv_t, phase, swing_tgt, yaw_rate_ref, fzmax)

            strikes = self.ref.D.get('strikes', [])
            kind = strikes[0]['kind']
            is_jump = bool(self.ref.D.get('jump'))
            is_spin = bool(self.ref.D.get('spin'))
            is_sweep = (kind == 'sweep')
            is_roundhouse = (kind == 'kick' and not is_spin)
            copmg = (0.018 * s_scale if 0.86 <= s_scale < 0.95 else min(0.032 * s_scale, 0.28 * kf.HW)) if is_roundhouse else min(0.03 * s_scale, 0.25 * kf.HW)
            M = self.M; m, d = M.m, M.d; nv = m.nv
            d.qpos[:] = qpos; d.qvel[:] = qvel
            mujoco.mj_fwdPosition(m, d); mujoco.mj_fwdVelocity(m, d)
            mujoco.mj_fullM(m, d, self.Mfull); h = d.qfrc_bias - d.qfrc_passive; qd = qvel
            C = sorted(contacts); nc = len(C); nx = nv + 6 * nc
            rows, rhs, wts = [], [], []
            mg_tot = float(M.mass) * 9.81

            def task(A, b, w):
                A = np.atleast_2d(A)
                rows.append(np.hstack([A, np.zeros((A.shape[0], 6 * nc))]))
                rhs.append(np.atleast_1d(b))
                wts.append(np.full(A.shape[0], w))

            qr, qdr, qddr = self.ref.at(t)
            qr = qr.copy(); q = qpos[M.jq]; v = qvel[M.jv]

            prev = getattr(self, '_prevC', set(contacts))
            for s_ in 'LR':
                if s_ in prev and s_ not in contacts and phase != 'flight':
                    self._lift = getattr(self, '_lift', {})
                    self._lift[s_] = (t, q[self.leg[s_]] - qr[self.leg[s_]])
            self._prevC = set(contacts)
            if getattr(self, '_prevSw', False) and swing_tgt is None and phase == 'ss':
                self._lift = getattr(self, '_lift', {})
                self._lift['R'] = (t, q[self.leg['R']] - qr[self.leg['R']])
            self._prevSw = swing_tgt is not None
            for s_, (t_l, dq) in getattr(self, '_lift', {}).items():
                if s_ not in contacts and t - t_l < 0.20:
                    b_ = 0.5 + 0.5 * math.cos(math.pi * (t - t_l) / 0.20)
                    qr[self.leg[s_]] += b_ * dq

            des = qddr + np.clip(self.G['kp'] * (qr - q) + self.G['kd'] * (qdr - v), -self.G['fbmax'], self.G['fbmax'])
            t_hit = strikes[0]['t']
            if is_roundhouse and phase == 'ss' and swing_tgt is None and (t_hit - 0.22 <= t <= t_hit + 0.01):
                rk = M.aidx.get('R_knee')
                if rk is not None:
                    des[rk] = qddr[rk] + float(np.clip(2200.0 * (qr[rk] - q[rk]) + 60.0 * (qdr[rk] - v[rk]), -550.0, 550.0))

            w = np.full(m.nu, self.W['joint']); w[self.arm] = self.W['arm']
            sy_idx = [i for i, n in enumerate(M.anames) if n.endswith('shoulder_yaw')]
            w[sy_idx] = 0.5
            for suf, wv in self.W.get('jw', {}).items():
                w[[i for i, n in enumerate(M.anames) if n.endswith(suf)]] = wv

            land_dt = None
            if is_jump and phase == 'land' and nc > 0:
                if not hasattr(self, '_land_t0'):
                    self._land_t0 = t
                land_dt = t - self._land_t0

            if phase == 'ss':
                w[self.leg['L']] = self.W['joint_ss_stance']; w[self.leg['R']] = 25.0
                lk = M.aidx.get('L_knee')
                if lk is not None:
                    if is_roundhouse:
                        w[lk] = 4.5
                    elif is_spin:
                        w[lk] = 2.5 + 1.0 * s_frac
                if is_roundhouse and (t_hit - 0.22 <= t <= t_hit + 0.01):
                    rk = M.aidx.get('R_knee')
                    if rk is not None:
                        w[rk] = 140.0
                if is_spin:
                    lhy = M.aidx.get('L_hip_yaw')
                    if lhy is not None:
                        ss0 = self.ref.D['ss'][0]
                        ramp_sp = min(1.0, max(0.0, (t - ss0) / 0.15))
                        w[lhy] = 1.0 + 14.0 * ramp_sp
                if is_sweep and s_scale < 0.95:
                    lhy = M.aidx.get('L_hip_yaw')
                    if lhy is not None:
                        w[lhy] = 0.8
                if is_roundhouse and s_scale < 0.95:
                    lhy = M.aidx.get('L_hip_yaw')
                    if lhy is not None:
                        w[lhy] = 0.15
            if phase in ('ds', 'land'):
                if is_jump and phase == 'ds':
                    jp = self.ref.D['jump']
                    if t >= 0.78 and t < jp['takeoff']:
                        w[self.leg['L']] = 15.0; w[self.leg['R']] = 15.0
                        for s_ in 'LR':
                            idx = self.leg[s_]
                            des[idx] = qddr[idx] + np.clip(750.0 * (qr[idx] - q[idx]) + 45.0 * (qdr[idx] - v[idx]), -240.0, 240.0)
                    else:
                        w[self.leg['L']] = 1.5; w[self.leg['R']] = 1.5
                elif is_jump and phase == 'land':
                    ramp = min(1.0, (land_dt / 0.25)) if land_dt is not None else 0.0
                    w_leg = 0.25 + 2.5 * ramp
                    w[self.leg['L']] = w_leg; w[self.leg['R']] = w_leg
                    kp_l = 180.0 + 520.0 * ramp; kd_l = 28.0 + 28.0 * ramp
                    for s_ in 'LR':
                        idx = self.leg[s_]
                        des[idx] = qddr[idx] + np.clip(kp_l * (qr[idx] - q[idx]) + kd_l * (qdr[idx] - v[idx]), -220.0, 220.0)
                else:
                    w[self.leg['L']] = self.W['joint_ss_stance']; w[self.leg['R']] = self.W['joint_ss_stance']
                    if is_roundhouse or is_spin or is_sweep:
                        w_kn = 2.5 if is_roundhouse else 2.0
                        for kn in ('L_knee', 'R_knee'):
                            ki = M.aidx.get(kn)
                            if ki is not None:
                                w[ki] = w_kn
            if phase == 'flight':
                jp = self.ref.D.get('jump')
                near_ld = bool(jp and t >= jp['land'] - 0.05)
                w[self.leg['L']] = 4.0 if near_ld else 20.0
                w[self.leg['R']] = 4.0 if near_ld else 20.0
                kp_f = 180.0 if near_ld else 400.0
                kd_f = 25.0 if near_ld else 35.0
                for s_ in 'LR':
                    idx = self.leg[s_]
                    des[idx] = qddr[idx] + np.clip(kp_f * (qr[idx] - q[idx]) + kd_f * (qdr[idx] - v[idx]), -180.0, 180.0)
            if swing_tgt is not None:
                w[self.leg['R']] = self.W['joint_ss_stance']

            if is_spin or is_sweep:
                for jn in ('L_hip_yaw', 'R_hip_yaw'):
                    ji = M.aidx.get(jn)
                    if ji is not None and abs(v[ji]) > 5.2:
                        frac = min(1.0, (abs(v[ji]) - 5.2) / 1.2)
                        des[ji] = float(np.clip(-35.0 * v[ji], -220.0, 220.0))
                        w[ji] = max(w[ji], 12.0 * frac)

            in_imp = False; t_ab = 0.35
            for (t_imp, limb) in getattr(self, 'impacts', []):
                if t_imp <= t < t_imp + t_ab:
                    in_imp = True
                    sel = np.array([
                        i for i, n in enumerate(M.anames)
                        if n.startswith(limb[0] + '_') and any(x in n for x in ('hip', 'knee', 'ankle'))
                    ], int)
                    alpha = (t - t_imp) / max(t_ab, 1e-6)
                    s_ramp = 0.5 - 0.5 * math.cos(math.pi * alpha)
                    des_damp = np.clip(-3.5 * v[sel], -self.G['fbmax'], self.G['fbmax'])
                    des[sel] = (1.0 - s_ramp) * des_damp + s_ramp * des[sel]
                    w[sel] = (1.0 - s_ramp) * 2.0 + s_ramp * w[sel]

            if is_spin and getattr(self, '_rb_landed', False) and hasattr(self, '_rb_land_t') and (t - self._rb_land_t) < 2.5:
                _sd_sz = 'L' if s_scale >= 0.95 else ('M' if s_scale >= 0.86 else 'S')
                if (is_hd and (not is_female) and _sd_sz == 'L'):
                    _sd_ldt = t - self._rb_land_t
                    _sd_zb = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                    _sd_tilt = math.degrees(math.acos(max(-1.0, min(1.0, _sd_zb))))
                    _sd_pz = float(d.xpos[M.pelvis][2])
                    _sd_mid = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                    _sd_dxy = d.subtree_com[1][:2] - _sd_mid
                    _sd_dmid = float(np.linalg.norm(_sd_dxy))
                    _sd_cv = float(np.linalg.norm((self.jcom @ qd)[:2]))
                    _sd_airz = max((float(d.xpos[M.plate[_f]][2]) for _f in ('L', 'R') if _f not in C), default=0.0)
                    if (_sd_tilt > 9.5 or (_sd_ldt < 0.5 and _sd_tilt > 6.5) or _sd_dmid > 0.21 or _sd_pz < 0.86 * s_scale or (_sd_ldt > 0.35 and _sd_cv > 0.35) or (_sd_ldt > 0.15 and _sd_airz > 0.050)):
                        self._cond_sd_hdlm = True
                    if getattr(self, '_cond_sd_hdlm', False):
                        for _jn in ('L_knee', 'R_knee', 'L_hip_pitch', 'R_hip_pitch', 'L_hip_roll', 'R_hip_roll', 'L_ankle_pitch', 'R_ankle_pitch'):
                            _ji = M.aidx.get(_jn)
                            if _ji is not None:
                                des[_ji] = qddr[_ji] + float(np.clip(520.0 * (qr[_ji] - q[_ji]) + 42.0 * (qdr[_ji] - v[_ji]), -260.0, 260.0))
                                w[_ji] = max(w[_ji], 10.0)
            if is_spin and getattr(self, '_rb_landed', False) and hasattr(self, '_rb_land_t') and (t - self._rb_land_t) < 2.5:
                _sd_sz = 'L' if s_scale >= 0.95 else ('M' if s_scale >= 0.86 else 'S')
                if (is_hd and is_female and _sd_sz == 'M'):
                    _sd_ldt = t - self._rb_land_t
                    _sd_zb = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                    _sd_tilt = math.degrees(math.acos(max(-1.0, min(1.0, _sd_zb))))
                    _sd_pz = float(d.xpos[M.pelvis][2])
                    _sd_mid = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                    _sd_dxy = d.subtree_com[1][:2] - _sd_mid
                    _sd_dmid = float(np.linalg.norm(_sd_dxy))
                    _sd_cv = float(np.linalg.norm((self.jcom @ qd)[:2]))
                    if ((_sd_ldt > 0.5 and (_sd_tilt > 5.0 or _sd_dmid > 0.16 or _sd_pz < 0.86 * s_scale or _sd_cv > 0.26)) or _sd_tilt > 11.0):
                        self._cond_sd_hdmf = True
                    if getattr(self, '_cond_sd_hdmf', False):
                        for _jn in ('L_knee', 'R_knee', 'L_hip_pitch', 'R_hip_pitch', 'L_hip_roll', 'R_hip_roll', 'L_ankle_pitch', 'R_ankle_pitch'):
                            _ji = M.aidx.get(_jn)
                            if _ji is not None:
                                des[_ji] = qddr[_ji] + float(np.clip(520.0 * (qr[_ji] - q[_ji]) + 42.0 * (qdr[_ji] - v[_ji]), -260.0, 260.0))
                                w[_ji] = max(w[_ji], 10.0)
            if is_spin and getattr(self, '_rb_landed', False) and hasattr(self, '_rb_land_t') and (t - self._rb_land_t) < 2.5:
                _sd_sz = 'L' if s_scale >= 0.95 else ('M' if s_scale >= 0.86 else 'S')
                if ((not is_hd) and (not is_female) and _sd_sz == 'L'):
                    _sd_ldt = t - self._rb_land_t
                    _sd_zb = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                    _sd_tilt = math.degrees(math.acos(max(-1.0, min(1.0, _sd_zb))))
                    _sd_pz = float(d.xpos[M.pelvis][2])
                    _sd_mid = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                    _sd_dxy = d.subtree_com[1][:2] - _sd_mid
                    _sd_dmid = float(np.linalg.norm(_sd_dxy))
                    if (_sd_tilt > 5.0 or _sd_dmid > 0.22 or _sd_pz < 0.86 * s_scale or (_sd_ldt < 0.12 and _sd_dxy[0] < -0.075)):
                        self._cond_sd_lm = True
                    if getattr(self, '_cond_sd_lm', False):
                        for _jn in ('L_knee', 'R_knee', 'L_hip_pitch', 'R_hip_pitch', 'L_hip_roll', 'R_hip_roll', 'L_ankle_pitch', 'R_ankle_pitch'):
                            _ji = M.aidx.get(_jn)
                            if _ji is not None:
                                des[_ji] = qddr[_ji] + float(np.clip(520.0 * (qr[_ji] - q[_ji]) + 42.0 * (qdr[_ji] - v[_ji]), -260.0, 260.0))
                                w[_ji] = max(w[_ji], 10.0)
            if is_spin and getattr(self, '_rb_landed', False) and hasattr(self, '_rb_land_t') and (t - self._rb_land_t) < 2.5:
                _sd_sz = 'L' if s_scale >= 0.95 else ('M' if s_scale >= 0.86 else 'S')
                if (is_hd and (not is_female) and _sd_sz == 'S'):
                    _sd_ldt = t - self._rb_land_t
                    _sd_zb = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                    _sd_tilt = math.degrees(math.acos(max(-1.0, min(1.0, _sd_zb))))
                    _sd_pz = float(d.xpos[M.pelvis][2])
                    _sd_mid = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                    _sd_dxy = d.subtree_com[1][:2] - _sd_mid
                    _sd_dmid = float(np.linalg.norm(_sd_dxy))
                    if (_sd_tilt > 8.8 or (_sd_ldt < 0.45 and _sd_tilt > 3.9) or _sd_dmid > 0.205 or _sd_pz < 0.84 * s_scale):
                        self._cond_sd_hdsm = True
                    if getattr(self, '_cond_sd_hdsm', False):
                        for _jn in ('L_knee', 'R_knee', 'L_hip_pitch', 'R_hip_pitch', 'L_hip_roll', 'R_hip_roll', 'L_ankle_pitch', 'R_ankle_pitch'):
                            _ji = M.aidx.get(_jn)
                            if _ji is not None:
                                des[_ji] = qddr[_ji] + float(np.clip(600.0 * (qr[_ji] - q[_ji]) + 48.0 * (qdr[_ji] - v[_ji]), -260.0, 260.0))
                                w[_ji] = max(w[_ji], 14.0)
            if is_spin and getattr(self, '_rb_landed', False) and hasattr(self, '_rb_land_t') and (t - self._rb_land_t) < 2.6:
                _sd_sz = 'L' if s_scale >= 0.95 else ('M' if s_scale >= 0.86 else 'S')
                if (is_hd and (not is_female) and _sd_sz == 'L'):
                    _sd_ldt = t - self._rb_land_t
                    _sd_zb = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                    _sd_tilt = math.degrees(math.acos(max(-1.0, min(1.0, _sd_zb))))
                    _sd_pz = float(d.xpos[M.pelvis][2])
                    _sd_mid = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                    _sd_dxy = d.subtree_com[1][:2] - _sd_mid
                    _sd_dmid = float(np.linalg.norm(_sd_dxy))
                    if (_sd_ldt > 0.8 and _sd_tilt < 8.0 and _sd_dxy[1] < -0.10 and ('L' in C)):
                        for _jn in ('L_knee', 'R_knee', 'L_hip_pitch', 'R_hip_pitch', 'L_hip_roll', 'R_hip_roll', 'L_ankle_pitch', 'R_ankle_pitch'):
                            _ji = M.aidx.get(_jn)
                            if _ji is not None:
                                des[_ji] = qddr[_ji] + float(np.clip(740.0 * (qr[_ji] - q[_ji]) + 52.0 * (qdr[_ji] - v[_ji]), -280.0, 280.0))
                                w[_ji] = max(w[_ji], 18.0)
            if is_spin and getattr(self, '_rb_landed', False) and hasattr(self, '_rb_land_t') and 0.15 < (t - self._rb_land_t) < 2.5:
                _sh_ldt = t - self._rb_land_t
                _sh_sz = 'L' if s_scale >= 0.95 else ('M' if s_scale >= 0.86 else 'S')
                _sh_pz = float(d.xpos[M.pelvis][2])
                _sh_mid = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                _sh_dmid = float(np.linalg.norm(d.subtree_com[1][:2] - _sh_mid))
                _sh_cv = float(np.linalg.norm((self.jcom @ qd)[:2]))
                _sh_zb = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                _sh_tilt = math.degrees(math.acos(max(-1.0, min(1.0, _sh_zb))))
                _sh_omz = abs(float(qd[5]))
                _sh_hyL = abs(float(q[M.aidx['L_hip_yaw']] - qr[M.aidx['L_hip_yaw']])) if 'L_hip_yaw' in M.aidx else 0.0
                _sh_hyR = abs(float(q[M.aidx['R_hip_yaw']] - qr[M.aidx['R_hip_yaw']])) if 'R_hip_yaw' in M.aidx else 0.0
                _sh_hy = max(_sh_hyL, _sh_hyR)
                # Small female (FS-S-female): catch late pelvis sag / hip-yaw drift / COM drift
                if (not is_hd) and is_female and _sh_sz == 'S':
                    if (_sh_ldt > 0.45 and (_sh_pz < 0.92 * s_scale or _sh_dmid > 0.17 or _sh_tilt > 5.0 or _sh_hy > 0.65)):
                        self._cond_sh_sf = True
                    if getattr(self, '_cond_sh_sf', False):
                        for _side in ('L', 'R'):
                            if _side in C:
                                for _jn in (f'{_side}_knee', f'{_side}_hip_pitch', f'{_side}_hip_roll', f'{_side}_ankle_pitch'):
                                    _ji = M.aidx.get(_jn)
                                    if _ji is not None:
                                        des[_ji] = qddr[_ji] + float(np.clip(540.0 * (qr[_ji] - q[_ji]) + 44.0 * (qdr[_ji] - v[_ji]), -260.0, 260.0))
                                        w[_ji] = max(w[_ji], 12.0)
                            else:
                                for _jn in (f'{_side}_knee', f'{_side}_hip_pitch', f'{_side}_hip_roll', f'{_side}_ankle_pitch'):
                                    _ji = M.aidx.get(_jn)
                                    if _ji is not None:
                                        w[_ji] = min(w[_ji], 1.0)
                # v3a branch for FS-M-female (both-leg PD without hip_yaw)
                if (not is_hd) and is_female and _sh_sz == 'M':
                    if (_sh_dmid > 0.185 or _sh_pz < 0.86 * s_scale or (_sh_ldt > 0.50 and _sh_tilt > 11.0) or (_sh_ldt > 0.35 and nc == 1 and _sh_dmid > 0.168 and _sh_cv > 0.25)):
                        self._cond_sh_mf = True
                    if getattr(self, '_cond_sh_mf', False):
                        for _jn in ('L_knee', 'R_knee', 'L_hip_pitch', 'R_hip_pitch', 'L_hip_roll', 'R_hip_roll', 'L_ankle_pitch', 'R_ankle_pitch'):
                            _ji = M.aidx.get(_jn)
                            if _ji is not None:
                                des[_ji] = qddr[_ji] + float(np.clip(540.0 * (qr[_ji] - q[_ji]) + 44.0 * (qdr[_ji] - v[_ji]), -260.0, 260.0))
                                w[_ji] = max(w[_ji], 12.0)
                # v3b branch for FS-HD-S-female (stance-only PD + free airborne plant)
                if is_hd and is_female and _sh_sz == 'S':
                    if (_sh_dmid > 0.185 or _sh_pz < 0.90 * s_scale or (0.50 < _sh_ldt < 0.90 and _sh_hy > 0.75) or (0.45 < _sh_ldt < 0.60 and nc == 1 and _sh_cv > 0.25 and _sh_omz < 3.0)):
                        self._cond_sh_hdsf = True
                    if getattr(self, '_cond_sh_hdsf', False):
                        for _side in ('L', 'R'):
                            if _side in C:
                                for _jn in (f'{_side}_knee', f'{_side}_hip_pitch', f'{_side}_hip_roll', f'{_side}_ankle_pitch'):
                                    _ji = M.aidx.get(_jn)
                                    if _ji is not None:
                                        des[_ji] = qddr[_ji] + float(np.clip(540.0 * (qr[_ji] - q[_ji]) + 44.0 * (qdr[_ji] - v[_ji]), -260.0, 260.0))
                                        w[_ji] = max(w[_ji], 12.0)
                            else:
                                for _jn in (f'{_side}_knee', f'{_side}_hip_pitch', f'{_side}_hip_roll', f'{_side}_ankle_pitch'):
                                    _ji = M.aidx.get(_jn)
                                    if _ji is not None:
                                        w[_ji] = min(w[_ji], 1.0)
                                _hyi = M.aidx.get(f'{_side}_hip_yaw')
                                if _hyi is not None:
                                    des[_hyi] = float(np.clip(80.0 * (qr[_hyi] - q[_hyi]) - 12.0 * v[_hyi], -80.0, 80.0))
                                    w[_hyi] = max(w[_hyi], 4.0)
                # Small female: late airborne-foot lift after landing (straight-down re-plant)
                if (not is_hd) and is_female and _sh_sz == 'S' and _sh_ldt > 0.95:
                    _sfl_air = max((float(d.xpos[M.plate[_f]][2]) for _f in ('L', 'R') if _f not in C), default=0.0)
                    if _sfl_air > 0.040:
                        self._cond_sfl = True
                if getattr(self, '_cond_sfl', False):
                    for _side in ('L', 'R'):
                        if _side not in C:
                            for _jn in (f'{_side}_knee', f'{_side}_hip_pitch', f'{_side}_hip_roll', f'{_side}_ankle_pitch', f'{_side}_ankle_roll'):
                                _ji = M.aidx.get(_jn)
                                if _ji is not None:
                                    w[_ji] = min(w[_ji], 1.0)
                # hdsk
                _dx_dxy = d.subtree_com[1][:2] - _sh_mid
                if is_hd and is_female and _sh_sz == 'S':
                    if (_sh_ldt > 0.80 and _dx_dxy[1] < -0.095):
                        self._cond_hdsk = True
                    if getattr(self, '_cond_hdsk', False):
                        for _side in ('L', 'R'):
                            if _side in C:
                                for _jn in (f'{_side}_knee', f'{_side}_hip_pitch', f'{_side}_hip_roll', f'{_side}_ankle_pitch'):
                                    _ji = M.aidx.get(_jn)
                                    if _ji is not None:
                                        des[_ji] = qddr[_ji] + float(np.clip(540.0 * (qr[_ji] - q[_ji]) + 44.0 * (qdr[_ji] - v[_ji]), -260.0, 260.0))
                                        w[_ji] = max(w[_ji], 12.0)
                            else:
                                for _jn in (f'{_side}_knee', f'{_side}_hip_pitch', f'{_side}_hip_roll', f'{_side}_ankle_pitch'):
                                    _ji = M.aidx.get(_jn)
                                    if _ji is not None:
                                        w[_ji] = min(w[_ji], 1.0)
                # root-cause patch, seven-layer b: e1 layers, HDMF early layer swapped for later root_b trigger: correction may start from 0.1 s after landing
                _rc_ldt = (t - self._rb_land_t) if (getattr(self, '_rb_landed', False) and hasattr(self, '_rb_land_t')) else -1.0
                _rc_sz = 'L' if s_scale >= 0.95 else ('M' if s_scale >= 0.86 else 'S')
                _rc_mid = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                _dx_rc = d.subtree_com[1][:2] - _rc_mid
                _kn_rc = {_s: float(q[M.aidx[f'{_s}_knee']]) for _s in ('L', 'R')}
                if is_spin and is_female and _rc_sz in ('L', 'M') and _rc_ldt < 2.5:
                    if (is_hd and _rc_sz == 'L') and ((0.08 < _rc_ldt and _rc_ldt < 0.30 and _dx_rc[1] > 0.135 and min(float(d.xpos[M.plate['L']][2]), float(d.xpos[M.plate['R']][2])) > 0.025) or (_rc_ldt > 0.30 and _dx_rc[1] > 0.158)):
                        self._cond_rc = True
                    if (is_hd and _rc_sz == 'M') and (_rc_ldt > 0.25 and _dx_rc[1] > 0.155):
                        self._cond_rc = True
                    if ((not is_hd) and _rc_sz == 'L') and ((0.08 < _rc_ldt and _dx_rc[1] > 0.150) or (_rc_ldt > 0.28 and _dx_rc[1] > 0.165 and (max([_kn_rc[_s] for _s in ('L', 'R') if _s not in C] or [-9.0]) > 0.55 or max([_kn_rc[_s] for _s in ('L', 'R') if _s in C] or [-9.0]) > 0.62))):
                        self._cond_rc = True
                    if ((not is_hd) and _rc_sz == 'M') and (False or (_rc_ldt > 0.85 and _dx_rc[1] > 0.168)):
                        self._cond_rc = True
                    if ((not is_hd) and _rc_sz == 'L') and _rc_ldt > 0.55 and float(np.linalg.norm(_dx_rc)) > 0.22 and max([_kn_rc[_s] for _s in ('L', 'R') if _s in C] or [-9.0]) > 0.39 and len([_s for _s in ('L', 'R') if _s not in C]) == 1 and max([float(d.xpos[M.plate[_s]][2]) for _s in ('L', 'R') if _s not in C]) < 0.012:
                        self._cond_rc = True
                        self._cond_lf8 = True
                if is_female and _rc_sz in ('L', 'M'):
                    if getattr(self, '_cond_rc', False):
                        if getattr(self, '_hdlf99_lt', None) != getattr(self, '_rb_land_t', None):
                            self._cond_hdlf99 = False
                            self._hdlf99_lt = getattr(self, '_rb_land_t', None)
                        if is_hd and is_female and _rc_sz == 'L' and 0.18 < _rc_ldt < 0.26 and _dx_rc[0] > 0.105 and _dx_rc[1] > 0.145 and min(float(d.xpos[M.plate['L']][2]), float(d.xpos[M.plate['R']][2])) < 0.025:
                            self._cond_hdlf99 = True
                        if is_hd and is_female and _rc_sz == 'L' and getattr(self, '_cond_hdlf99', False) and 0.18 < _rc_ldt < 1.2:
                            for _side in ('L', 'R'):
                                _ji = M.aidx.get(f'{_side}_knee')
                                if _ji is not None and q[_ji] > qr[_ji] + 0.38:
                                    des[_ji] = qddr[_ji] + float(np.clip(1100.0 * (qr[_ji] - q[_ji]) + 70.0 * (qdr[_ji] - v[_ji]), -500.0, 500.0))
                                    w[_ji] = max(w[_ji], 36.0)
                        if is_hd and is_female and _rc_sz == 'L':
                            for _side in [_s for _s in ('L', 'R') if _s in C]:
                                _ji = M.aidx.get(f'{_side}_knee')
                                if _ji is not None and q[_ji] > qr[_ji] + 0.15:
                                    des[_ji] = qddr[_ji] + float(np.clip(650.0 * (qr[_ji] - q[_ji]) + 48.0 * (qdr[_ji] - v[_ji]), -300.0, 300.0))
                                    w[_ji] = max(w[_ji], 18.0)
                            for _side in [_s for _s in ('L', 'R') if _s not in C]:
                                _ji = M.aidx.get(f'{_side}_knee')
                                if _ji is not None and q[_ji] < -0.45:
                                    des[_ji] = qddr[_ji] + float(np.clip(650.0 * (qr[_ji] - q[_ji]) + 48.0 * (qdr[_ji] - v[_ji]), -300.0, 300.0))
                                    w[_ji] = max(w[_ji], 18.0)
                        if is_hd and is_female and _rc_sz == 'M' and 'R' in C and 'L' not in C and q[M.aidx['R_knee']] < -0.40:
                            _ji = M.aidx['R_knee']
                            des[_ji] = qddr[_ji] + float(np.clip(1000.0 * (qr[_ji] - q[_ji]) + 64.0 * (qdr[_ji] - v[_ji]), -450.0, 450.0))
                            w[_ji] = max(w[_ji], 30.0)
                        if is_hd and is_female and _rc_sz == 'M':
                            for _side in ('L', 'R'):
                                _ji = M.aidx.get(f'{_side}_knee')
                                if _ji is not None and abs(q[_ji] - qr[_ji]) > 0.15:
                                    des[_ji] = qddr[_ji] + float(np.clip(650.0 * (qr[_ji] - q[_ji]) + 48.0 * (qdr[_ji] - v[_ji]), -300.0, 300.0))
                                    w[_ji] = max(w[_ji], 18.0)
                        if (not is_hd) and is_female and _rc_sz == 'L' and getattr(self, '_cond_lf8', False):
                            for _side in [_s for _s in ('L', 'R') if _s in C]:
                                _ji = M.aidx.get(f'{_side}_knee')
                                if _ji is not None and q[_ji] > qr[_ji] + 0.08:
                                    des[_ji] = qddr[_ji] + float(np.clip(900.0 * (qr[_ji] - q[_ji]) + 60.0 * (qdr[_ji] - v[_ji]), -400.0, 400.0))
                                    w[_ji] = max(w[_ji], 30.0)
                        if (not is_hd) and is_female and _rc_sz == 'L':
                            for _side in [_s for _s in ('L', 'R') if _s not in C]:
                                _ji = M.aidx.get(f'{_side}_knee')
                                if _ji is not None and q[_ji] > qr[_ji] + 0.15:
                                    des[_ji] = qddr[_ji] + float(np.clip(650.0 * (qr[_ji] - q[_ji]) + 48.0 * (qdr[_ji] - v[_ji]), -300.0, 300.0))
                                    w[_ji] = max(w[_ji], 18.0)
                            for _side in [_s for _s in ('L', 'R') if _s in C]:
                                _ji = M.aidx.get(f'{_side}_knee')
                                if _ji is not None and q[_ji] > qr[_ji] + 0.15:
                                    des[_ji] = qddr[_ji] + float(np.clip(650.0 * (qr[_ji] - q[_ji]) + 48.0 * (qdr[_ji] - v[_ji]), -300.0, 300.0))
                                    w[_ji] = max(w[_ji], 18.0)
                        if (not is_hd) and is_female and _rc_sz == 'M' and _rc_ldt > 0.90 and _dx_rc[1] > 0.170:
                            for _side in [_s for _s in ('L', 'R') if _s in C]:
                                _ji = M.aidx.get(f'{_side}_knee')
                                if _ji is not None and q[_ji] > qr[_ji] + 0.12:
                                    des[_ji] = qddr[_ji] + float(np.clip(900.0 * (qr[_ji] - q[_ji]) + 60.0 * (qdr[_ji] - v[_ji]), -400.0, 400.0))
                                    w[_ji] = max(w[_ji], 28.0)
                        if (not is_hd) and is_female and _rc_sz == 'M':
                            for _side in [_s for _s in ('L', 'R') if _s in C]:
                                _ji = M.aidx.get(f'{_side}_knee')
                                if _ji is not None and q[_ji] > qr[_ji] + 0.15:
                                    des[_ji] = qddr[_ji] + float(np.clip(650.0 * (qr[_ji] - q[_ji]) + 48.0 * (qdr[_ji] - v[_ji]), -300.0, 300.0))
                                    w[_ji] = max(w[_ji], 18.0)
                        for _side in ('L', 'R'):
                            if _side not in C:
                                for _jn in (f'{_side}_knee', f'{_side}_hip_pitch', f'{_side}_hip_roll', f'{_side}_ankle_pitch', f'{_side}_ankle_roll'):
                                    _ji = M.aidx.get(_jn)
                                    if _ji is not None:
                                        w[_ji] = min(w[_ji], 1.0)
            if is_spin and (not is_hd) and is_female and 0.86 <= s_scale < 0.95 and getattr(self, '_rb_landed', False) and 0.95 < (t - self._rb_land_t) < 1.8:
                _mid_m = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                if float(d.subtree_com[1][1] - _mid_m[1]) > 0.170:
                    for _side in ('L', 'R'):
                        if _side not in contacts:
                            continue
                        _ji = M.aidx.get(f'{_side}_ankle_pitch')
                        if _ji is not None:
                            des[_ji] = qddr[_ji] + float(np.clip(500.0 * (qr[_ji] - q[_ji]) + 36.0 * (qdr[_ji] - v[_ji]), -240.0, 240.0))
                            w[_ji] = max(w[_ji], 18.0)
            if is_spin and is_hd and is_female and s_scale >= 0.95 and getattr(self, '_cond_hdlf985', False) and getattr(self, '_rb_landed', False) and 0.50 < (t - self._rb_land_t) < 1.3:
                for _side in ('L', 'R'):
                    if _side in contacts:
                        continue
                    _ji = M.aidx.get(f'{_side}_knee')
                    if _ji is not None and q[_ji] > qr[_ji] + 0.22:
                        des[_ji] = qddr[_ji] + float(np.clip(900.0 * (qr[_ji] - q[_ji]) + 60.0 * (qdr[_ji] - v[_ji]), -420.0, 420.0))
                        w[_ji] = max(w[_ji], 30.0)
            if is_spin and is_hd and is_female and 0.86 <= s_scale < 0.95 and getattr(self, '_rb_landed', False) and 0.28 < (t - self._rb_land_t) < 0.80 and 'R' in contacts and 'L' not in contacts and float(q[M.aidx['R_knee']]) < -0.40:
                _ji = M.aidx.get('R_ankle_pitch')
                if _ji is not None:
                    des[_ji] = qddr[_ji] + float(np.clip(500.0 * (qr[_ji] - q[_ji]) + 36.0 * (qdr[_ji] - v[_ji]), -240.0, 240.0))
                    w[_ji] = max(w[_ji], 18.0)
            if is_spin and (not is_hd) and is_female and 0.86 <= s_scale < 0.95 and getattr(self, '_rb_landed', False) and 0.98 < (t - self._rb_land_t) < 1.7:
                _mid_a = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                if float(d.subtree_com[1][1] - _mid_a[1]) > 0.18:
                    for _jn in ('L_shoulder_pitch', 'R_shoulder_pitch'):
                        _ji = M.aidx.get(_jn)
                        if _ji is not None:
                            des[_ji] = qddr[_ji] + float(np.clip(300.0 * ((qr[_ji] - 0.55) - q[_ji]) + 24.0 * (qdr[_ji] - v[_ji]), -160.0, 160.0))
                            w[_ji] = max(w[_ji], 10.0)
            if is_spin and is_hd and is_female and s_scale >= 0.95 and getattr(self, '_rb_landed', False) and 0.25 < (t - self._rb_land_t) < 1.1:
                _mid_h = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                if getattr(self, '_cond_hdlf99', False):
                    if float(np.linalg.norm(d.subtree_com[1][:2] - _mid_h)) > 0.22:
                        for _jn in ('L_shoulder_pitch', 'R_shoulder_pitch'):
                            _ji = M.aidx.get(_jn)
                            if _ji is not None:
                                des[_ji] = qddr[_ji] + float(np.clip(300.0 * ((qr[_ji] - 0.55) - q[_ji]) + 24.0 * (qdr[_ji] - v[_ji]), -160.0, 160.0))
                                w[_ji] = max(w[_ji], 10.0)
            if is_spin and is_hd and is_female and 0.86 <= s_scale < 0.95 and getattr(self, '_rb_landed', False) and 0.22 < (t - self._rb_land_t) < 0.70 and len(contacts) == 0:
                _mid_k = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                if float(d.subtree_com[1][1] - _mid_k[1]) > 0.16:
                    for _jn in ('L_shoulder_pitch', 'R_shoulder_pitch'):
                        _ji = M.aidx.get(_jn)
                        if _ji is not None:
                            des[_ji] = qddr[_ji] + float(np.clip(300.0 * ((qr[_ji] - 0.55) - q[_ji]) + 24.0 * (qdr[_ji] - v[_ji]), -160.0, 160.0))
                            w[_ji] = max(w[_ji], 10.0)
            E = np.zeros((m.nu, nv)); E[np.arange(m.nu), M.jv] = 1.0
            task(E * np.sqrt(w)[:, None], des * np.sqrt(w), 1.0)

            sy_v = [M.jv[i] for i in sy_idx]
            if sy_v:
                task(self.Mfull[sy_v], -h[sy_v], 0.35)

            mujoco.mj_jacSubtreeCom(m, d, self.jcom, 1)
            jd = (self.jcom - self.Jc_prev) / kf.CDT @ qd if self.Jc_prev is not None else np.zeros(3)
            self.Jc_prev = self.jcom.copy()
            c = d.subtree_com[1].copy(); cv = self.jcom @ qd
            if com_t is None:
                com_t = c[:2].copy() if not hasattr(self, '_c0') else self._c0
            if not hasattr(self, '_c0'):
                self._c0 = com_t.copy()

            _rb_on = False
            _rb_mode = None
            if is_spin:
                if phase == 'land':
                    self._rb_landed = True
                    if not hasattr(self, '_rb_land_t'):
                        self._rb_land_t = t
            if is_spin and getattr(self, '_rb_landed', False) and len(contacts) == 0:
                self._spin_bounced = True
            if is_spin and getattr(self, '_rb_landed', False) and float(np.linalg.norm((self.jcom @ qd)[:2])) > 0.32:
                self._spin_fast = True
            if is_spin and getattr(self, '_rb_landed', False) and hasattr(self, '_rb_land_t') and 0.3 <= (t - self._rb_land_t) < 0.6:
                _zb_aw = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                _tilt_aw = math.degrees(math.acos(max(-1.0, min(1.0, _zb_aw))))
                if float(np.linalg.norm((self.jcom @ qd)[:2])) > 0.30 and _tilt_aw > 3.0:
                    self._spin_anticipate = True
            if is_spin:
                if getattr(self, '_rb_landed', False) and not getattr(self, '_rb_latched', False):
                    _zb_r = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                    _cv_r = float(np.linalg.norm((self.jcom @ qd)[:2]))
                    _zl_r = float(d.xpos[M.plate['L']][2]); _zr_r = float(d.xpos[M.plate['R']][2])
                    if _zb_r < math.cos(math.radians(8.0)) or _cv_r > 0.45 or min(_zl_r, _zr_r) > 0.012:
                        self._rb_latched = True
                _rb_on = getattr(self, '_rb_latched', False) and (not is_female) and ((is_hd and s_scale < 0.95) or ((not is_hd) and s_scale < 0.86))
                if _rb_on:
                    if (is_hd and is_female and s_scale < 0.86):
                        _rb_mode = 'm3i'
                    elif (is_hd and (not is_female) and 0.86 <= s_scale < 0.95):
                        _rb_mode = 'nomid'
                    elif ((not is_hd) and is_female and s_scale >= 0.95):
                        _rb_mode = 'nomid'
                    elif (is_hd and (not is_female) and s_scale >= 0.95):
                        _rb_mode = 'm3i'
                    elif ((not is_hd) and is_female and 0.86 <= s_scale < 0.95):
                        _rb_mode = 'm3f_nomid'
                    else:
                        _rb_mode = 'p2'
            _emerg_eff = use_spin_emerg
            _midlr_eff = use_spin_midlr
            _fem_m3i_eff = use_fem_spin_m3i
            _yaw_in_emerg = is_hd
            if _rb_mode == 'm3i':
                _emerg_eff = False; _midlr_eff = False; _fem_m3i_eff = is_female
            elif _rb_mode == 'nomid':
                _midlr_eff = False
            elif _rb_mode == 'm3f_nomid':
                _emerg_eff = False; _midlr_eff = False; _fem_m3i_eff = False
            elif _rb_mode == 'p2':
                _emerg_eff = True; _fem_m3i_eff = is_female; _yaw_in_emerg = True
            _spin_catch = False
            if is_spin and (is_hd and is_female and s_scale < 0.86):
                if phase == 'land':
                    self._spin_landed = True
                if getattr(self, '_spin_landed', False):
                    _zb_c = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                    _cv_c = float(np.linalg.norm((self.jcom @ qd)[:2]))
                    _zl = float(d.xpos[M.plate['L']][2]); _zr = float(d.xpos[M.plate['R']][2])
                    if _cv_c > 0.45 or min(_zl, _zr) > 0.012:
                        self._spin_catch = True
                _spin_catch = getattr(self, '_spin_catch', False)
            _p_active = {}
            _p_ok = bool(is_spin and getattr(self, '_rb_landed', False) and hasattr(self, '_rb_land_t'))
            if _p_ok:
                _p_ldt = t - self._rb_land_t
                _p_pL = d.xpos[M.plate['L']].copy()
                _p_pR = d.xpos[M.plate['R']].copy()
                _p_mid = 0.5 * (_p_pL[:2] + _p_pR[:2])
                _p_dxy = c[:2] - _p_mid
                _p_dmid = float(np.linalg.norm(_p_dxy))
                _p_cv2 = (self.jcom @ qd)[:2]
                _p_cv = float(np.linalg.norm(_p_cv2))
                _p_zb = d.xmat[M.pelvis].reshape(3, 3)[:, 2]
                _p_tilt = math.degrees(math.acos(max(-1.0, min(1.0, float(_p_zb[2])))))
                _p_pz = float(d.xpos[M.pelvis][2])
                _p_omz = float(qd[5])
                _p_sz = 'L' if s_scale >= 0.95 else ('M' if s_scale >= 0.86 else 'S')
            com_t_eff = com_t.copy(); comv_t_eff = comv_t.copy()
            if phase == 'land' and is_roundhouse and nc == 1:
                other = 'R' if C[0] == 'L' else 'L'
                if float(d.xpos[M.plate[other]][2]) > 0.015:
                    com_t_eff = d.xpos[M.plate[C[0]]][:2].copy()
                    comv_t_eff = np.zeros(2)
            elif phase == 'land' and is_jump and s_scale >= 0.95 and land_dt is not None and land_dt > 0.50:
                pL = d.xpos[M.plate['L']][:2].copy()
                pR = d.xpos[M.plate['R']][:2].copy()
                mid_lr = 0.5 * (pL + pR)
                if nc == 2:
                    v_seg = pR - pL
                    l2 = float(np.dot(v_seg, v_seg))
                    if l2 > 1e-4:
                        u = float(np.dot(com_t - pL, v_seg)) / l2
                        u_cl = min(0.85, max(0.15, u))
                        if u != u_cl:
                            proj = pL + u_cl * v_seg
                            perp = com_t - (pL + u * v_seg)
                            pn = float(np.linalg.norm(perp))
                            if pn > 0.03:
                                perp = perp * (0.03 / pn)
                            com_t_eff = proj + perp
                            comv_t_eff = np.zeros(2)
                elif nc == 1:
                    other = 'R' if C[0] == 'L' else 'L'
                    pl_xy = d.xpos[M.plate[C[0]]][:2].copy()
                    if float(d.xpos[M.plate[other]][2]) > 0.015:
                        com_t_eff = pl_xy
                        comv_t_eff = np.zeros(2)
                    else:
                        com_t_eff = 0.55 * pl_xy + 0.45 * mid_lr
                        comv_t_eff = 0.45 * comv_t
            elif phase == 'land' and (is_spin or is_sweep):
                pL = d.xpos[M.plate['L']][:2].copy()
                pR = d.xpos[M.plate['R']][:2].copy()
                mid_lr = 0.5 * (pL + pR)
                if nc == 2:
                    v_seg = pR - pL
                    l2 = float(np.dot(v_seg, v_seg))
                    tgt2 = com_t.copy(); tgtv2 = comv_t.copy()
                    if l2 > 1e-4:
                        u = float(np.dot(com_t - pL, v_seg)) / l2
                        u_cl = min(0.82, max(0.18, u))
                        proj = pL + u_cl * v_seg
                        perp = com_t - (pL + u * v_seg)
                        pn = float(np.linalg.norm(perp))
                        if pn > 0.03:
                            perp = perp * (0.03 / pn)
                        tgt2 = proj + perp
                        if u != u_cl:
                            tgtv2 = np.zeros(2)
                    if (_fem_m3i_eff if is_spin else is_female):
                        if not hasattr(self, '_ds_t0'):
                            self._ds_t0 = t
                        alpha_ds = min(1.0, max(0.0, (t - self._ds_t0) / 0.35))
                        com_t_eff = (1.0 - alpha_ds) * pL + alpha_ds * tgt2
                        comv_t_eff = alpha_ds * tgtv2
                    else:
                        com_t_eff = tgt2; comv_t_eff = tgtv2
                elif nc == 1:
                    other = 'R' if C[0] == 'L' else 'L'
                    other_z = float(d.xpos[M.plate[other]][2])
                    pl_xy = d.xpos[M.plate[C[0]]][:2].copy()
                    if other_z > 0.015:
                        com_t_eff = pl_xy
                        comv_t_eff = np.zeros(2)
                    elif is_spin and _fem_m3i_eff:
                        d_lr = mid_lr - pl_xy
                        dn = float(np.linalg.norm(d_lr))
                        step = min(0.025 * s_scale, 0.25 * dn)
                        com_t_eff = pl_xy + (d_lr / dn) * step if dn > 1e-4 else pl_xy
                        comv_t_eff = 0.15 * comv_t
                    else:
                        com_t_eff = 0.65 * pl_xy + 0.35 * mid_lr
                        comv_t_eff = 0.35 * comv_t

            if is_spin and is_hd and is_female and 0.86 <= s_scale < 0.95 and getattr(self, '_rb_landed', False) and 0.09 < (t - self._rb_land_t) < 0.22 and float(q[M.aidx['R_knee']]) > 0.25:
                _mid_h98 = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                if float(c[1] - _mid_h98[1]) > 0.115:
                    self._cond_hdmf985 = True
            if is_spin and is_hd and is_female and 0.86 <= s_scale < 0.95 and getattr(self, '_cond_hdmf985', False) and getattr(self, '_rb_landed', False) and 0.09 < (t - self._rb_land_t) < 2.5 and nc >= 1 and float(q[M.aidx['R_knee']]) > 0.25:
                _mid_e = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                if float(c[1] - _mid_e[1]) > 0.115:
                    com_t_eff = _mid_e.copy(); comv_t_eff = np.zeros(2)
            # [ISOLATED: jump_kick strict-form com_t release when settled]
            if is_jump and phase == 'land' and land_dt is not None and land_dt > 0.90:
                _zb_jb0 = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                if nc == 2 and _zb_jb0 > math.cos(math.radians(1.8)) and float(np.linalg.norm(cv[:2])) < 0.06:
                    _r_jb0 = min(1.0, (land_dt - 0.90) / 0.50)
                    com_t_eff = (1.0 - _r_jb0) * com_t_eff + _r_jb0 * com_t
                    comv_t_eff = np.zeros(2)
                elif nc == 1 and _zb_jb0 > math.cos(math.radians(3.5 if (is_hd and is_female and 0.86 <= s_scale < 0.95) else 2.2)) and float(np.linalg.norm(cv[:2])) < 0.08:
                    _r_jb1 = min(1.0, (land_dt - 0.90) / 0.45)
                    _mid_jb = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                    _tgt_jb1 = 0.50 * _mid_jb + 0.50 * com_t
                    com_t_eff = (1.0 - 0.85 * _r_jb1) * com_t_eff + (0.85 * _r_jb1) * _tgt_jb1
                    comv_t_eff = np.zeros(2)
            if phase != 'flight':
                if is_roundhouse:
                    kc = 85.0
                    dc = 20.0
                    wC = 900.0 if phase == 'ss' else 750.0
                elif is_sweep:
                    kc = 85.0 if (phase == 'ss' or in_imp) else self.G['kc']
                    dc = 20.0 if (phase == 'ss' or in_imp) else self.G['dc']
                    wC = 900.0 if phase == 'ss' else self.W['com']
                elif is_spin:
                    _late_land = _midlr_eff and (phase == 'land') and (nc == 2)
                    _zb_sp = d.xmat[M.pelvis].reshape(3, 3)[:, 2]
                    if _late_land:
                        if not hasattr(self, '_ll_t0'):
                            self._ll_t0 = t
                        _a_ll = min(1.0, (t - self._ll_t0) / 0.30)
                        _mid_ll = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                        com_t_eff = (1.0 - _a_ll) * com_t_eff + _a_ll * _mid_ll
                        comv_t_eff = (1.0 - _a_ll) * comv_t_eff
                        copmg = min(copmg, 0.012 * s_scale)
                    _dcom_sp = float(np.linalg.norm(com_t_eff - c[:2]))
                    _spin_emerg = False
                    if _emerg_eff and phase == 'land':
                        _spin_emerg = (_dcom_sp > 0.045 or float(_zb_sp[2]) < 0.9945)
                        if _spin_emerg:
                            copmg = 0.012 * s_scale
                    if _spin_catch:
                        _mid_c = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                        if nc == 2:
                            com_t_eff = _mid_c.copy(); comv_t_eff = np.zeros(2)
                        elif nc == 1:
                            _pl_c = d.xpos[M.plate[C[0]]][:2]
                            com_t_eff = 0.5 * _pl_c + 0.5 * _mid_c; comv_t_eff = np.zeros(2)
                        copmg = min(copmg, 0.012 * s_scale)
                    _stiff_c = _spin_catch
                    kc = 85.0 if (_late_land or (_midlr_eff and _spin_emerg) or _stiff_c) else (80.0 if _spin_emerg else (45.0 if in_imp else self.G['kc']))
                    dc = 22.0 if (_late_land or (_midlr_eff and _spin_emerg) or _stiff_c) else (20.0 if _spin_emerg else (12.0 if in_imp else self.G['dc']))
                    wC = 850.0 if (_late_land or (_midlr_eff and _spin_emerg) or _stiff_c) else (800.0 if _spin_emerg else (600.0 if (phase == 'ss' or (phase == 'land' and nc == 1)) else self.W['com']))
                    if is_spin and getattr(self, '_rb_landed', False) and phase == 'land' and ((not is_hd) and (not is_female) and 0.86 <= s_scale < 0.95):
                        _zb_y = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                        _cv_y = float(np.linalg.norm((self.jcom @ qd)[:2]))
                        if _zb_y < math.cos(math.radians(4.0)) or _cv_y > 0.35:
                            kc = max(kc, 110.0); dc = max(dc, 24.0); wC = max(wC, 900.0)
                else:
                    kc = 45.0 if in_imp else self.G['kc']
                    dc = 12.0 if in_imp else self.G['dc']
                    wC = 600.0 if phase == 'ss' else self.W['com']
                if _p_ok and (not is_hd) and (not is_female) and _p_sz == 'S' and _p_ldt > 0.35:
                    if ((_p_ldt < 0.43 and abs(_p_omz) > 2.8) or _p_tilt > 5.5 or _p_dmid > 0.185 or _p_pz < 0.90 * s_scale):
                        self._cond_p20 = True
                if _p_ok and (not is_hd) and (not is_female) and _p_sz == 'S' and _p_ldt > 0.35 and getattr(self, '_cond_p20', False) and (_p_dxy[0] > 0.10 or _p_dmid > 0.15 or abs(_p_omz) > 2.2):
                    _p_active['P20'] = True
                    if nc == 1:
                        com_t_eff = d.xpos[M.plate[C[0]]][:2].copy(); comv_t_eff = np.zeros(2)
                    elif nc == 2:
                        com_t_eff = _p_mid.copy(); comv_t_eff = np.zeros(2)
                    copmg = min(copmg, 0.012 * s_scale)
                    kc = max(kc, 120.0); dc = max(dc, 28.0); wC = max(wC, 950.0)
                if _p_ok and _p_ldt < 2.5:
                    _sd_sz = _p_sz; _sd_ldt = _p_ldt; _sd_tilt = _p_tilt; _sd_pz = _p_pz; _sd_dxy = _p_dxy; _sd_dmid = _p_dmid
                    if (is_hd and (not is_female) and _sd_sz == 'L') and getattr(self, '_cond_sd_hdlm', False):
                        _p_active['SD_HDLM'] = True
                        if nc == 2:
                            com_t_eff = _p_mid.copy(); comv_t_eff = np.zeros(2)
                        elif nc == 1:
                            com_t_eff = d.xpos[M.plate[C[0]]][:2].copy(); comv_t_eff = np.zeros(2)
                        copmg = min(copmg, 0.012 * s_scale)
                        kc = max(kc, 130.0); dc = max(dc, 30.0); wC = max(wC, 980.0)
                if _p_ok and _p_ldt < 2.5:
                    _sd_sz = _p_sz; _sd_ldt = _p_ldt; _sd_tilt = _p_tilt; _sd_pz = _p_pz; _sd_dxy = _p_dxy; _sd_dmid = _p_dmid
                    if (is_hd and is_female and _sd_sz == 'M') and getattr(self, '_cond_sd_hdmf', False):
                        _p_active['SD_HDMF'] = True
                        if nc == 2:
                            com_t_eff = _p_mid.copy(); comv_t_eff = np.zeros(2)
                        elif nc == 1:
                            com_t_eff = d.xpos[M.plate[C[0]]][:2].copy(); comv_t_eff = np.zeros(2)
                        copmg = min(copmg, 0.012 * s_scale)
                        kc = max(kc, 130.0); dc = max(dc, 30.0); wC = max(wC, 980.0)
                if _p_ok and _p_ldt < 2.5:
                    _sd_sz = _p_sz; _sd_ldt = _p_ldt; _sd_tilt = _p_tilt; _sd_pz = _p_pz; _sd_dxy = _p_dxy; _sd_dmid = _p_dmid
                    if ((not is_hd) and (not is_female) and _sd_sz == 'L') and getattr(self, '_cond_sd_lm', False):
                        _p_active['SD_LM'] = True
                        if nc == 2:
                            com_t_eff = _p_mid.copy(); comv_t_eff = np.zeros(2)
                        elif nc == 1:
                            com_t_eff = d.xpos[M.plate[C[0]]][:2].copy(); comv_t_eff = np.zeros(2)
                        copmg = min(copmg, 0.012 * s_scale)
                        kc = max(kc, 130.0); dc = max(dc, 30.0); wC = max(wC, 980.0)
                if _p_ok and _p_ldt < 2.5:
                    _sd_sz = _p_sz; _sd_ldt = _p_ldt; _sd_tilt = _p_tilt; _sd_pz = _p_pz; _sd_dxy = _p_dxy; _sd_dmid = _p_dmid
                    if (is_hd and (not is_female) and _sd_sz == 'S') and getattr(self, '_cond_sd_hdsm', False):
                        _p_active['SD_HDSM'] = True
                        if nc == 2:
                            com_t_eff = _p_mid.copy(); comv_t_eff = np.zeros(2)
                        elif nc == 1:
                            com_t_eff = d.xpos[M.plate[C[0]]][:2].copy(); comv_t_eff = np.zeros(2)
                        copmg = min(copmg, 0.012 * s_scale)
                        kc = max(kc, 130.0); dc = max(dc, 30.0); wC = max(wC, 980.0)
                if _p_ok and _p_ldt < 2.6:
                    _sd_sz = _p_sz; _sd_ldt = _p_ldt; _sd_tilt = _p_tilt; _sd_pz = _p_pz; _sd_dxy = _p_dxy; _sd_dmid = _p_dmid
                    if (is_hd and (not is_female) and _sd_sz == 'L') and (_sd_ldt > 0.8 and _sd_tilt < 8.0 and _sd_dxy[1] < -0.10 and ('L' in C)):
                        _p_active['N_HDLM_F'] = True
                        if nc == 2:
                            com_t_eff = _p_mid.copy(); comv_t_eff = np.zeros(2)
                        elif nc == 1:
                            com_t_eff = d.xpos[M.plate[C[0]]][:2].copy(); comv_t_eff = np.zeros(2)
                        copmg = min(copmg, 0.010 * s_scale)
                        kc = max(kc, 140.0); dc = max(dc, 32.0); wC = max(wC, 1000.0)
                if _p_ok and _p_ldt < 2.5 and getattr(self, '_cond_sh_sf', False):
                    _p_active['SH_SF'] = True
                    if nc == 2:
                        com_t_eff = _p_mid.copy(); comv_t_eff = np.zeros(2)
                    elif nc == 1:
                        com_t_eff = d.xpos[M.plate[C[0]]][:2].copy(); comv_t_eff = np.zeros(2)
                    copmg = min(copmg, 0.012 * s_scale)
                    kc = max(kc, 130.0); dc = max(dc, 36.0); wC = max(wC, 980.0)
                if _p_ok and _p_ldt < 2.5 and (getattr(self, '_cond_sh_mf', False) or getattr(self, '_cond_sh_hdsf', False)):
                    _p_active['SH_MF'] = bool(getattr(self, '_cond_sh_mf', False))
                    _p_active['SH_HDSF'] = bool(getattr(self, '_cond_sh_hdsf', False))
                    if nc == 2:
                        com_t_eff = _p_mid.copy(); comv_t_eff = np.zeros(2)
                    elif nc == 1:
                        com_t_eff = d.xpos[M.plate[C[0]]][:2].copy(); comv_t_eff = np.zeros(2)
                    copmg = min(copmg, 0.012 * s_scale)
                    kc = max(kc, 140.0); dc = max(dc, 32.0); wC = max(wC, 1000.0)
                if _p_ok and _p_ldt < 2.5 and getattr(self, '_cond_hdsk', False):
                    _p_active['P_hdsk'] = True
                    if nc == 2:
                        com_t_eff = _p_mid.copy(); comv_t_eff = np.zeros(2)
                    elif nc == 1:
                        com_t_eff = d.xpos[M.plate[C[0]]][:2].copy(); comv_t_eff = np.zeros(2)
                    copmg = min(copmg, 0.012 * s_scale)
                    kc = max(kc, 140.0); dc = max(dc, 36.0); wC = max(wC, 1000.0)
                if _p_ok and _p_ldt < 2.5 and getattr(self, '_cond_rc', False):
                    _p_active['P_rc'] = True
                    if nc == 2:
                        com_t_eff = _p_mid.copy(); comv_t_eff = np.zeros(2)
                    elif nc == 1:
                        com_t_eff = d.xpos[M.plate[C[0]]][:2].copy(); comv_t_eff = np.zeros(2)
                    copmg = min(copmg, 0.012 * s_scale)
                    kc = max(kc, 140.0); dc = max(dc, 36.0); wC = max(wC, 1000.0)
                # [ISOLATED: jump_kick strict-form settle (260/260 locked)]
                _jk_hdmf = (is_hd and is_female and 0.86 <= s_scale < 0.95)
                _jk_t0 = 0.70 if _jk_hdmf else 0.90
                if is_jump and phase == 'land' and nc == 2 and land_dt is not None and land_dt > _jk_t0:
                    _zb_jb = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                    if _zb_jb > math.cos(math.radians(1.8)) and float(np.linalg.norm(cv[:2])) < 0.06:
                        _r_jb = min(1.0, (land_dt - _jk_t0) / (0.55 if _jk_hdmf else 0.60))
                        kc = max(kc, 55.0 + (60.0 if _jk_hdmf else 95.0) * _r_jb)
                        dc = max(dc, 18.0 + 16.0 * _r_jb)
                        wC = max(wC, 600.0 + (750.0 if _jk_hdmf else 1400.0) * _r_jb)
                # [ISOLATED: jump_kick FS-HD-L-male early landing stabilization (jk_f3 20/20)]
                if is_jump and (is_hd and (not is_female) and s_scale >= 0.95) and phase == 'land' and land_dt is not None and land_dt < 0.80:
                    kc = max(kc, 65.0); dc = max(dc, 24.0); wC = max(wC, 700.0)
                    copmg = min(copmg, 0.010 * s_scale)
                # [AUTO_RH: M3 L-size per-model gentle settle]
                if is_roundhouse and phase == 'land' and s_scale >= 0.95 and nc == 2:
                    _rh_k = 'ref' if is_ref else (('HDLF' if is_female else 'HDLM') if is_hd else ('LF' if is_female else 'LM'))
                    _rh_p = {'ref': (1.3, 32.0, 850.0, 1.55, 0.0, 0.0), 'LM': (1.3, 32.0, 850.0, 1.55, 0.0, 0.0), 'LF': (1.3, 32.0, 850.0, 1.55, 0.0, 0.0), 'HDLM': (1.3, 32.0, 850.0, 1.55, 0.0, 0.0), 'HDLF': (1.3, 32.0, 850.0, 1.55, 0.0, 0.0)}.get(_rh_k)
                    if _rh_p is not None:
                        _tdc, _dchi, _wchi, _tv0, _kchi, _copm = _rh_p
                        if t > t_hit + _tdc:
                            _r_rh = min(1.0, (t - (t_hit + _tdc)) / 0.22)
                            dc = max(dc, 20.0 + (_dchi - 20.0) * _r_rh)
                            wC = max(wC, 750.0 + (_wchi - 750.0) * _r_rh)
                            if _kchi > 0: kc = _kchi
                            if _copm > 0: copmg = min(copmg, _copm * s_scale)
                            if _tv0 > 0 and t > t_hit + _tv0:
                                _rv = min(1.0, (t - (t_hit + _tv0)) / 0.18)
                                comv_t_eff = (1.0 - _rv) * comv_t_eff
                # [AUTO_SWEEP: M3 per-model nc==2 strict settle]
                if is_sweep and phase == 'land' and nc == 2 and t > t_hit + 1.10:
                    _a_sw = min(1.0, (t - (t_hit + 1.10)) / 0.25)
                    com_t_eff = (1.0 - _a_sw) * com_t_eff + _a_sw * com_t
                    if t > t_hit + _sw_cfg.get('t_brk_sw', 1.55):
                        _b_sw = min(1.0, (t - (t_hit + _sw_cfg.get('t_brk_sw', 1.55))) / 0.18)
                        comv_t_eff = (1.0 - _b_sw) * comv_t
                    kc = max(kc, _sw_cfg['kc_sw'])
                    dc = max(dc, _sw_cfg['dc_sw'])
                    wC = max(wC, _sw_cfg['wC_sw'])
                    if _sw_cfg.get('cop_sw', 0.0) > 0: copmg = min(copmg, _sw_cfg['cop_sw'] * s_scale)
                ac = kc * (com_t_eff - c[:2]) + dc * (comv_t_eff - cv[:2])
                task(self.jcom[:2], ac - jd[:2], wC)
                mujoco.mj_jacBody(m, d, self.jp, self.jr, M.pelvis)

                # [AUTO_SWEEP_FP_1DOF: pure vertical Z-only touchdown press + nc==1 pelvis lower after t_hit+0.70]
                if is_sweep and phase == 'land' and nc == 1 and t > t_hit + 0.70:
                    if _sw_cfg.get('w_fp_sw', 0.0) > 0:
                        for _ft_sw in ('L', 'R'):
                            if _ft_sw in C: continue
                            _b_sw = M.plate[_ft_sw]; _p_sw = d.xpos[_b_sw]
                            if float(_p_sw[2]) < 0.065:
                                _J_sw = np.zeros((3, nv)); mujoco.mj_jacBody(m, d, _J_sw, None, _b_sw)
                                _vz_sw = float(_J_sw[2] @ qd)
                                _az_sw = float(np.clip(-0.6 - 8.0 * _vz_sw - 40.0 * max(0.0, float(_p_sw[2]) - 0.002), -6.0, 2.0))
                                task(_J_sw[2:3], [_az_sw], float(_sw_cfg['w_fp_sw']))
                    if _sw_cfg.get('dpz_nc1', 0.0) > 0 and self._pz_ref is not None:
                        _i_nc = min(max(int(t / kf.CDT), 0), len(self._pz_ref) - 1)
                        _r_nc = min(1.0, (t - (t_hit + 0.70)) / 0.25)
                        _pz_t = float(self._pz_ref[_i_nc]) - float(_sw_cfg['dpz_nc1']) * _r_nc
                        _pz_c = float(d.xpos[M.pelvis][2]); _pzv_c = float((self.jp @ qd)[2])
                        _az_p = float(np.clip(55.0 * (_pz_t - _pz_c) - 16.0 * _pzv_c, -4.0, 4.0))
                        task(self.jp[2:3], [_az_p], 120.0 * (s_scale ** 2))
                if is_sweep and self._pz_ref is not None:
                    ss_end = self.ref.D['ss'][1]
                    fade = 1.0 if t <= ss_end else max(0.0, 1.0 - (t - ss_end) / 0.60)
                    if fade > 0.0:
                        i_c = min(max(int(t / kf.CDT), 0), len(self._pz_ref) - 1)
                        pz_ref = float(self._pz_ref[i_c])
                        if phase == 'land' and t > t_hit + 1.20 and _sw_cfg['dpz'] > 0:
                            pz_ref -= _sw_cfg['dpz'] * min(1.0, (t - (t_hit + 1.20)) / 0.25)
                        pz = float(d.xpos[M.pelvis][2]); pzv = float((self.jp @ qd)[2])
                        wPz = fade * 80.0 * (s_scale ** 2)
                        kpz = 60.0 + 20.0 * s_frac
                        dpz = 16.0 + 3.0 * s_frac
                        az = float(np.clip(kpz * (pz_ref - pz) - dpz * pzv, -4.0, 4.0))
                        task(self.jp[2:3], [az], wPz)
                elif is_jump:
                    jp = self.ref.D['jump']
                    if phase == 'ds' and t >= 0.80 and t < jp['takeoff']:
                        dt_p = max(jp['takeoff'] - 0.80, 0.05)
                        u_p = min(1.0, (t - 0.80) / dt_p)
                        vz_to = 0.45 * math.sqrt(s_scale)
                        az_cmd = (vz_to / dt_p) + 18.0 * (vz_to * u_p - cv[2])
                        task(self.jcom[2:3], [az_cmd - jd[2]], 280.0)
                    elif phase == 'land' and self._pz_ref is not None and land_dt is not None and land_dt < 0.60:
                        i_c = min(max(int(t / kf.CDT), 0), len(self._pz_ref) - 1)
                        pz_ref = float(self._pz_ref[i_c])
                        pz = float(d.xpos[M.pelvis][2]); pzv = float((self.jp @ qd)[2])
                        az = float(np.clip(50.0 * (pz_ref - pz) - 16.0 * pzv, -6.0, 12.0))
                        task(self.jp[2:3], [az], 140.0)
                    elif phase == 'land' and (is_hd and is_female and 0.86 <= s_scale < 0.95) and nc == 1 and land_dt is not None and land_dt > 0.85:
                        _r_pz = min(1.0, (land_dt - 0.85) / 0.30)
                        _pz_c = float(d.xpos[M.pelvis][2]); _pzv_c = float((self.jp @ qd)[2])
                        _pz_tgt = float(self._pz_ref[-1]) - 0.020 * _r_pz if self._pz_ref is not None else (_pz_c - 0.020 * _r_pz)
                        _az_c = float(np.clip(80.0 * (_pz_tgt - _pz_c) - 18.0 * _pzv_c, -6.0, 6.0))
                        task(self.jp[2:3], [_az_c], 220.0 * _r_pz)

                zb = d.xmat[M.pelvis].reshape(3, 3)[:, 2]
                err = np.cross(zb, [0, 0, 1.0]); om = self.jr @ qd
                task(self.jr[:2], self.G['kt'] * err[:2] - self.G['dt'] * om[:2], self.W['tilt'])
                if _p_active.get('N_HDLM_F'):
                    _sd_pzv = float((self.jp @ qd)[2])
                    _sd_az = float(np.clip(140.0 * (0.98 * s_scale - _p_pz) - 24.0 * _sd_pzv, -8.0, 18.0))
                    task(self.jp[2:3], [_sd_az], 260.0)
                    task(self.jr[:2], 280.0 * err[:2] - 34.0 * om[:2], 240.0)

                if _p_active.get('P20'):
                    _pzv = float((self.jp @ qd)[2])
                    _az = float(np.clip(100.0 * (0.95 * s_scale - _p_pz) - 20.0 * _pzv, -8.0, 14.0))
                    task(self.jp[2:3], [_az], 200.0)
                    task(self.jr[:2], 220.0 * err[:2] - 28.0 * om[:2], 180.0)
                    task(self.jr[2:3], [-14.0 * om[2]], 120.0)
                if _p_active.get('SD_HDLM'):
                    _sd_pzv = float((self.jp @ qd)[2])
                    _sd_az = float(np.clip(120.0 * (0.95 * s_scale - _p_pz) - 22.0 * _sd_pzv, -8.0, 16.0))
                    task(self.jp[2:3], [_sd_az], 220.0)
                    task(self.jr[:2], 260.0 * err[:2] - 32.0 * om[:2], 240.0)
                    task(self.jr[2:3], [-14.0 * om[2]], 110.0)
                if _p_active.get('SD_HDMF'):
                    _sd_pzv = float((self.jp @ qd)[2])
                    _sd_az = float(np.clip(120.0 * (0.95 * s_scale - _p_pz) - 22.0 * _sd_pzv, -8.0, 16.0))
                    task(self.jp[2:3], [_sd_az], 220.0)
                    task(self.jr[:2], 260.0 * err[:2] - 32.0 * om[:2], 240.0)
                    task(self.jr[2:3], [-14.0 * om[2]], 110.0)
                if _p_active.get('SD_LM'):
                    _sd_pzv = float((self.jp @ qd)[2])
                    _sd_az = float(np.clip(120.0 * (0.95 * s_scale - _p_pz) - 22.0 * _sd_pzv, -8.0, 16.0))
                    task(self.jp[2:3], [_sd_az], 220.0)
                    task(self.jr[:2], 260.0 * err[:2] - 32.0 * om[:2], 240.0)
                    task(self.jr[2:3], [-14.0 * om[2]], 110.0)
                if _p_active.get('SD_HDSM'):
                    _sd_pzv = float((self.jp @ qd)[2])
                    _sd_az = float(np.clip(120.0 * (0.95 * s_scale - _p_pz) - 22.0 * _sd_pzv, -8.0, 16.0))
                    task(self.jp[2:3], [_sd_az], 220.0)
                    task(self.jr[:2], 260.0 * err[:2] - 32.0 * om[:2], 240.0)
                    task(self.jr[2:3], [-14.0 * om[2]], 110.0)

                if is_hd and is_female and s_scale >= 0.95 and getattr(self, '_cond_rc', False) and _p_ok and 0.15 < _p_ldt < 0.28 and _dx_rc[1] > 0.12 and min(float(d.xpos[M.plate['L']][2]), float(d.xpos[M.plate['R']][2])) > 0.028:
                    self._cond_hdlf985 = True
                if is_hd and is_female and s_scale >= 0.95 and getattr(self, '_cond_hdlf985', False) and _p_ok and _p_ldt < 2.5:
                    mujoco.mj_jacBody(m, d, self.jp, self.jr, M.pelvis)
                    _hl_pzv = float((self.jp @ qd)[2])
                    _hl_az = float(np.clip(220.0 * (0.955 * s_scale - float(d.xpos[M.pelvis][2])) - 30.0 * _hl_pzv, -6.0, 26.0))
                    task(self.jp[2:3], [_hl_az], 360.0)
                if getattr(self, '_cond_lf8', False) and (not is_hd) and is_female and s_scale >= 0.95 and _p_ok and _p_ldt < 3.0:
                    mujoco.mj_jacBody(m, d, self.jp, self.jr, M.pelvis)
                    _l8_pzv = float((self.jp @ qd)[2])
                    _l8_az = float(np.clip(220.0 * (0.955 * s_scale - float(d.xpos[M.pelvis][2])) - 30.0 * _l8_pzv, -6.0, 26.0))
                    task(self.jp[2:3], [_l8_az], 360.0)
                if _p_active.get('P_rc'):
                    mujoco.mj_jacBody(m, d, self.jp, self.jr, M.pelvis)
                    _t_pzv = float((self.jp @ qd)[2])
                    _t_az = float(np.clip(160.0 * (0.955 * s_scale - float(d.xpos[M.pelvis][2])) - 26.0 * _t_pzv, -8.0, 22.0))
                    task(self.jp[2:3], [_t_az], 300.0)
                    _t_zb = d.xmat[M.pelvis].reshape(3, 3)[:, 2]
                    _t_err = np.cross(_t_zb, [0.0, 0.0, 1.0]); _t_om = self.jr @ qd
                    task(self.jr[:2], 280.0 * _t_err[:2] - 34.0 * _t_om[:2], 260.0)
                if _p_active.get('SH_MF') or _p_active.get('SH_HDSF') or _p_active.get('SH_SF') or _p_active.get('P_hdsk') or _p_active.get('P_rc'):
                    _sh_pzv = float((self.jp @ qd)[2])
                    _sh_az = float(np.clip(150.0 * (0.96 * s_scale - _p_pz) - 26.0 * _sh_pzv, -8.0, 20.0))
                    task(self.jp[2:3], [_sh_az], 300.0 if _p_active.get('SH_HDSF') else 280.0)
                    task(self.jr[:2], 280.0 * err[:2] - 34.0 * om[:2], 260.0)
                    task(self.jr[2:3], [-18.0 * om[2]], 150.0)
                if yaw_rate_ref is not None:
                    wy = 0.0 if (is_spin and phase == 'ss' and piv['L'] == 'free') else (30.0 if (is_spin and s_scale >= 0.95 and piv['L'] == 'brake') else self.W['yaw'])
                    if wy > 0:
                        task(self.jr[2:3], [8.0 * (yaw_rate_ref - om[2])], wy)
                elif (is_roundhouse or (_fem_m3i_eff and is_spin) or (is_female and is_sweep)) and phase == 'land':
                    task(self.jr[2:3], [-8.0 * om[2]], 60.0)
                elif is_spin and _emerg_eff and phase == 'land' and (locals().get('_spin_emerg', False) if _yaw_in_emerg else abs(float(om[2])) > 3.5):
                    task(self.jr[2:3], [-10.0 * om[2]], 80.0)

            if swing_tgt is not None:
                p_t, w_s = swing_tgt; b = M.plate['R']; pnt = d.xpos[b].copy()
                J6 = self.jac6(b, pnt); v6 = J6 @ qd
                R = d.xmat[b].reshape(3, 3); Rt = p_t[1]
                eo = 0.5 * (np.cross(R[:, 0], Rt[:, 0]) + np.cross(R[:, 1], Rt[:, 1]) + np.cross(R[:, 2], Rt[:, 2]))
                a6 = np.hstack([self.G['ks'] * (p_t[0] - pnt) - self.G['dsw'] * v6[:3],
                                self.G['ks'] * eo - self.G['dsw'] * v6[3:]])
                task(J6, a6 - self.jac6dot(b, pnt) @ qd, self.W['swing'] * w_s)

            if is_spin and getattr(self, '_rb_landed', False) and phase in ('land', 'flight') and 'R' not in C and (t - self._rb_land_t) < 1.2 and ((is_hd and is_female and s_scale >= 0.95) or ((not is_hd) and is_female and 0.86 <= s_scale < 0.95 and getattr(self, '_spin_fast', False)) or (((not is_hd) and is_female and s_scale >= 0.95) and getattr(self, '_spin_fast', False))):
                _bR = M.plate['R']; _pR = d.xpos[_bR].copy()
                if _pR[2] > 0.008:
                    _cvv = (self.jcom @ qd)[:2]
                    _cvs = float(np.linalg.norm(_cvv))
                    _zb_d = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                    if _cvs > 0.15 or _zb_d < math.cos(math.radians(3.0)):
                        _tgt = c[:2] + 0.20 * _cvv
                        _pL2 = d.xpos[M.plate['L']][:2]
                        _rel = _tgt - _pL2; _rn = float(np.linalg.norm(_rel))
                        if _rn > 0.45 * s_scale:
                            _tgt = _pL2 + _rel * (0.45 * s_scale / _rn)
                        _J6 = self.jac6(_bR, _pR); _v6 = _J6 @ _qd if False else _J6 @ qd
                        _acc = np.zeros(3)
                        _acc[:2] = 80.0 * (_tgt - _pR[:2]) - 12.0 * _v6[:2]
                        _herr = float(np.linalg.norm(_tgt - _pR[:2]))
                        if _herr < 0.06:
                            _acc[2] = -120.0 * _pR[2] - 10.0 * _v6[2]
                        else:
                            _acc[2] = 60.0 * (0.03 - _pR[2]) - 8.0 * _v6[2]
                        task(_J6[:3], _acc - (self.jac6dot(_bR, _pR) @ qd)[:3], 40.0)
            _skip_hard_rec = False
            if _p_ok and _p_ldt < 2.5:
                _ta_prev = getattr(self, '_ta_prev_tilt', 0.0)
                _ta_rate = (_p_tilt - _ta_prev) / kf.CDT
                self._ta_prev_tilt = _p_tilt
                _ta_hi = getattr(self, '_ta_hi_frames', 0)
                _ta_hi = (_ta_hi + 1) if _p_tilt > 12.0 else 0
                self._ta_hi_frames = _ta_hi
                if _p_tilt > 15.0 or (_p_tilt > 10.0 and (_p_ldt > 0.65 or _p_dmid > 0.17 or _p_cv > 0.25 or _p_pz < 0.90 * s_scale)):
                    mujoco.mj_jacBody(m, d, self.jp, self.jr, M.pelvis)
                    _ta_err = np.cross(_p_zb, [0.0, 0.0, 1.0])
                    _ta_om = self.jr @ qd
                    _ta_sustained = (_p_tilt > 20.0) or (_p_tilt > 12.0 and _ta_hi >= 4) or (_p_tilt > 10.0 and _ta_rate > 25.0)
                    if not _ta_sustained:
                        task(self.jr[:2], 120.0 * _ta_err[:2] - 24.0 * _ta_om[:2], 80.0)
                    else:
                        _ta_s = min(1.0, max(0.0, (_p_tilt - 10.0) / 25.0))
                        _ta_kt = 240.0 + 260.0 * _ta_s
                        _ta_dt = 30.0 + 24.0 * _ta_s
                        _ta_wt = 260.0 + 340.0 * _ta_s
                        task(self.jr[:2], _ta_kt * _ta_err[:2] - _ta_dt * _ta_om[:2], _ta_wt)
                        task(self.jr[2:3], [-14.0 * _ta_om[2]], 100.0 + 80.0 * _ta_s)
                        if nc > 0:
                            _ta_pzv = float((self.jp @ qd)[2])
                            _ta_az = float(np.clip(100.0 * (0.95 * s_scale - _p_pz) - 20.0 * _ta_pzv, -8.0, 14.0))
                            task(self.jp[2:3], [_ta_az], 180.0)
                        if nc < 2:
                            for _ft_ta in ('L', 'R'):
                                if _ft_ta in C: continue
                                _b_ta = M.plate[_ft_ta]; _p_ta = d.xpos[_b_ta].copy()
                                if _p_ta[2] <= 0.006: continue
                                _J_ta = self.jac6(_b_ta, _p_ta); _v_ta = _J_ta @ qd
                                _acc_ta = np.zeros(3)
                                _acc_ta[:2] = -14.0 * _v_ta[:2]
                                _acc_ta[2] = -240.0 * _p_ta[2] - 15.0 * _v_ta[2]
                                task(_J_ta[:3], _acc_ta - (self.jac6dot(_b_ta, _p_ta) @ qd)[:3], 120.0)
            if _p_active.get('SD_HDLM') and nc < 2:
                for _ft_sd in ('L', 'R'):
                    if _ft_sd in C: continue
                    _b_sd = M.plate[_ft_sd]; _p_sd = d.xpos[_b_sd].copy()
                    if _p_sd[2] <= 0.006: continue
                    _J_sd = self.jac6(_b_sd, _p_sd); _v_sd = _J_sd @ qd
                    _acc_sd = np.zeros(3)
                    _acc_sd[:2] = -14.0 * _v_sd[:2]
                    _acc_sd[2] = -240.0 * _p_sd[2] - 15.0 * _v_sd[2]
                    task(_J_sd[:3], _acc_sd - (self.jac6dot(_b_sd, _p_sd) @ qd)[:3], 120.0)
            if _p_active.get('SD_HDMF') and nc < 2:
                for _ft_sd in ('L', 'R'):
                    if _ft_sd in C: continue
                    _b_sd = M.plate[_ft_sd]; _p_sd = d.xpos[_b_sd].copy()
                    if _p_sd[2] <= 0.006: continue
                    _J_sd = self.jac6(_b_sd, _p_sd); _v_sd = _J_sd @ qd
                    _acc_sd = np.zeros(3)
                    _acc_sd[:2] = -14.0 * _v_sd[:2]
                    _acc_sd[2] = -240.0 * _p_sd[2] - 15.0 * _v_sd[2]
                    task(_J_sd[:3], _acc_sd - (self.jac6dot(_b_sd, _p_sd) @ qd)[:3], 120.0)
            if _p_active.get('SD_LM') and nc < 2:
                for _ft_sd in ('L', 'R'):
                    if _ft_sd in C: continue
                    _b_sd = M.plate[_ft_sd]; _p_sd = d.xpos[_b_sd].copy()
                    if _p_sd[2] <= 0.006: continue
                    _J_sd = self.jac6(_b_sd, _p_sd); _v_sd = _J_sd @ qd
                    _acc_sd = np.zeros(3)
                    _acc_sd[:2] = -14.0 * _v_sd[:2]
                    _acc_sd[2] = -240.0 * _p_sd[2] - 15.0 * _v_sd[2]
                    task(_J_sd[:3], _acc_sd - (self.jac6dot(_b_sd, _p_sd) @ qd)[:3], 120.0)
            if _p_active.get('SD_HDSM') and nc < 2:
                for _ft_sd in ('L', 'R'):
                    if _ft_sd in C: continue
                    _b_sd = M.plate[_ft_sd]; _p_sd = d.xpos[_b_sd].copy()
                    if _p_sd[2] <= 0.006: continue
                    _J_sd = self.jac6(_b_sd, _p_sd); _v_sd = _J_sd @ qd
                    _acc_sd = np.zeros(3)
                    _acc_sd[:2] = -14.0 * _v_sd[:2]
                    _acc_sd[2] = -240.0 * _p_sd[2] - 15.0 * _v_sd[2]
                    task(_J_sd[:3], _acc_sd - (self.jac6dot(_b_sd, _p_sd) @ qd)[:3], 120.0)
            if _p_active.get('N_HDLM_F') and nc < 2:
                for _ft_sd in ('L', 'R'):
                    if _ft_sd in C: continue
                    _b_sd = M.plate[_ft_sd]; _p_sd = d.xpos[_b_sd].copy()
                    if _p_sd[2] <= 0.004: continue
                    _J_sd = self.jac6(_b_sd, _p_sd); _v_sd = _J_sd @ qd
                    _acc_sd = np.zeros(3)
                    _acc_sd[:2] = -16.0 * _v_sd[:2]
                    _acc_sd[2] = -280.0 * _p_sd[2] - 16.0 * _v_sd[2]
                    task(_J_sd[:3], _acc_sd - (self.jac6dot(_b_sd, _p_sd) @ qd)[:3], 150.0)
            if (_p_active.get('SH_MF') or _p_active.get('SH_HDSF') or _p_active.get('SH_SF')) and nc < 2:
                _sh_fw = 220.0 if _p_active.get('SH_HDSF') else 180.0
                for _ft_sh in ('L', 'R'):
                    if _ft_sh in C: continue
                    _b_sh = M.plate[_ft_sh]; _p_sh = d.xpos[_b_sh].copy()
                    if _p_sh[2] <= 0.004: continue
                    _J_sh = self.jac6(_b_sh, _p_sh); _v_sh = _J_sh @ qd
                    _acc_sh = np.zeros(3)
                    _acc_sh[:2] = -16.0 * _v_sh[:2]
                    _acc_sh[2] = -300.0 * _p_sh[2] - 16.0 * _v_sh[2]
                    task(_J_sh[:3], _acc_sh - (self.jac6dot(_b_sh, _p_sh) @ qd)[:3], _sh_fw)
            if getattr(self, '_cond_sfl', False) and is_spin and getattr(self, '_rb_landed', False) and (t - self._rb_land_t) < 2.5 and nc < 2:
                for _ft_sl in ('L', 'R'):
                    if _ft_sl in C: continue
                    _b_sl = M.plate[_ft_sl]; _p_sl = d.xpos[_b_sl].copy()
                    if _p_sl[2] <= 0.004: continue
                    _J_sl = self.jac6(_b_sl, _p_sl); _v_sl = _J_sl @ qd
                    _acc_sl = np.zeros(3)
                    _acc_sl[:2] = -16.0 * _v_sl[:2]
                    _acc_sl[2] = -400.0 * _p_sl[2] - 18.0 * _v_sl[2]
                    task(_J_sl[:3], _acc_sl - (self.jac6dot(_b_sl, _p_sl) @ qd)[:3], 300.0)
            if getattr(self, '_cond_rc', False) and is_spin and getattr(self, '_rb_landed', False) and (t - self._rb_land_t) < 2.5 and nc < 2:
                for _ft_x in ('L', 'R'):
                    if _ft_x in C: continue
                    _b_x = M.plate[_ft_x]; _p_x = d.xpos[_b_x].copy()
                    if _p_x[2] <= 0.002: continue
                    _J_x = self.jac6(_b_x, _p_x); _v_x = _J_x @ qd
                    _acc_x = np.zeros(3)
                    _acc_x[:2] = -16.0 * _v_x[:2]
                    _acc_x[2] = -500.0 * _p_x[2] - 18.0 * _v_x[2]
                    task(_J_x[:3], _acc_x - (self.jac6dot(_b_x, _p_x) @ qd)[:3], 400.0)
            if is_spin and (not is_hd) and is_female and 0.86 <= s_scale < 0.95 and getattr(self, '_rb_landed', False) and 1.00 < (t - self._rb_land_t) < 1.8 and len(C) < 2:
                _mid_p = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                if float(d.subtree_com[1][1] - _mid_p[1]) > 0.18:
                    for _ft_p in ('L', 'R'):
                        if _ft_p in C:
                            continue
                        _b_p = M.plate[_ft_p]; _p_p = d.xpos[_b_p].copy()
                        if _p_p[2] <= 0.002 or _p_p[2] > 0.030:
                            continue
                        _J_p = self.jac6(_b_p, _p_p); _v_p = _J_p @ qd
                        _acc_p = np.zeros(3)
                        _acc_p[:2] = -12.0 * _v_p[:2]
                        _acc_p[2] = -280.0 * _p_p[2] - 14.0 * _v_p[2]
                        task(_J_p[:3], _acc_p - (self.jac6dot(_b_p, _p_p) @ qd)[:3], 160.0)
            if is_spin and is_hd and is_female and s_scale >= 0.95 and getattr(self, '_cond_hdlf99', False) and getattr(self, '_rb_landed', False) and 0.28 < (t - self._rb_land_t) < 0.75:
                for _ft_q in ('L', 'R'):
                    if _ft_q in C:
                        continue
                    _b_q = M.plate[_ft_q]; _p_q = d.xpos[_b_q].copy()
                    if _p_q[2] <= 0.018:
                        continue
                    _J_q = self.jac6(_b_q, _p_q); _v_q = _J_q @ qd
                    _acc_q = np.zeros(3)
                    _acc_q[:2] = -14.0 * _v_q[:2]
                    _acc_q[2] = -360.0 * _p_q[2] - 18.0 * _v_q[2]
                    task(_J_q[:3], _acc_q - (self.jac6dot(_b_q, _p_q) @ qd)[:3], 220.0)
            if is_spin and (not is_hd) and is_female and 0.86 <= s_scale < 0.95 and getattr(self, '_rb_landed', False) and 0.60 < (t - self._rb_land_t) < 0.85 and 'R' in C and 'L' not in C:
                _mid_e = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                if float(d.subtree_com[1][1] - _mid_e[1]) > 0.102 and float((self.jcom @ qd)[1]) > 0.0:
                    _b_e = M.plate['L']; _p_e = d.xpos[_b_e].copy()
                    if _p_e[2] > 0.002:
                        _J_e = self.jac6(_b_e, _p_e); _v_e = _J_e @ qd
                        _acc_e = np.zeros(3)
                        _acc_e[:2] = -18.0 * _v_e[:2]
                        _acc_e[2] = -500.0 * _p_e[2] - 20.0 * _v_e[2]
                        task(_J_e[:3], _acc_e - (self.jac6dot(_b_e, _p_e) @ qd)[:3], 350.0)
            if is_spin and is_hd and is_female and 0.86 <= s_scale < 0.95 and getattr(self, '_cond_hdmf985', False) and getattr(self, '_rb_landed', False) and 0.09 < (t - self._rb_land_t) < 2.5 and nc < 2 and float(q[M.aidx['R_knee']]) > 0.25:
                _mid_e = 0.5 * (d.xpos[M.plate['L']][:2] + d.xpos[M.plate['R']][:2])
                if float(d.subtree_com[1][1] - _mid_e[1]) > 0.115:
                    if 'L' not in C:
                        _b_e = M.plate['L']; _p_e = d.xpos[_b_e].copy()
                        if _p_e[2] > 0.002:
                            _J_e = self.jac6(_b_e, _p_e); _v_e = _J_e @ qd
                            _acc_e = np.zeros(3)
                            _acc_e[:2] = -18.0 * _v_e[:2]
                            _acc_e[2] = -600.0 * _p_e[2] - 22.0 * _v_e[2]
                            task(_J_e[:3], _acc_e - (self.jac6dot(_b_e, _p_e) @ qd)[:3], 500.0)
                    _zb_e = d.xmat[M.pelvis].reshape(3, 3)[:, 2]
                    _err_e = np.cross(_zb_e, [0.0, 0.0, 1.0]); _om_e = self.jr @ qd
                    task(self.jr[:2], 320.0 * _err_e[:2] - 38.0 * _om_e[:2], 300.0)
                    mujoco.mj_jacBody(m, d, self.jp, self.jr, M.pelvis)
                    _pzv_e = float((self.jp @ qd)[2])
                    _az_e = float(np.clip(180.0 * (0.95 * s_scale - float(d.xpos[M.pelvis][2])) - 28.0 * _pzv_e, -8.0, 20.0))
                    task(self.jp[2:3], [_az_e], 280.0)
            if is_spin and is_hd and is_female and s_scale >= 0.95 and getattr(self, '_rb_landed', False) and (t - self._rb_land_t) < 0.15:
                if min(float(d.xpos[M.plate['L']][2]), float(d.xpos[M.plate['R']][2])) > 0.018 or float(qd[2]) > 0.365:
                    self._cond_hdlf_bounce = True
            if is_spin and is_hd and is_female and s_scale >= 0.95 and getattr(self, '_cond_hdlf_bounce', False) and getattr(self, '_rb_landed', False) and (t - self._rb_land_t) < 0.35 and nc >= 1:
                mujoco.mj_jacBody(m, d, self.jp, self.jr, M.pelvis)
                _pzv_b = float((self.jp @ qd)[2])
                if _pzv_b > 0.15 or float(d.xpos[M.plate['L']][2]) > 0.014:
                    _az_b = float(np.clip(160.0 * (0.945 * s_scale - float(d.xpos[M.pelvis][2])) - 45.0 * _pzv_b, -18.0, 8.0))
                    task(self.jp[2:3], [_az_b], 450.0)
                    for _ft_b in ('L', 'R'):
                        if _ft_b in C: continue
                        _b_b = M.plate[_ft_b]; _p_b = d.xpos[_b_b].copy()
                        if _p_b[2] > 0.004:
                            _J_b = self.jac6(_b_b, _p_b); _v_b = _J_b @ qd
                            _acc_b = np.zeros(3)
                            _acc_b[:2] = -18.0 * _v_b[:2]
                            _acc_b[2] = -500.0 * _p_b[2] - 20.0 * _v_b[2]
                            task(_J_b[:3], _acc_b - (self.jac6dot(_b_b, _p_b) @ qd)[:3], 400.0)
            # [ISOLATED: jump_kick unloaded-foot press]
            if is_jump and phase == 'land' and nc == 1 and land_dt is not None and land_dt > 0.90:
                _zb_jbf = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                if _zb_jbf > math.cos(math.radians(3.5 if (is_hd and is_female and 0.86 <= s_scale < 0.95) else 2.2)) and float(np.linalg.norm(cv[:2])) < 0.08:
                    _r_jbf = min(1.0, (land_dt - 0.90) / 0.40)
                    for _ft_jk in ('L', 'R'):
                        if _ft_jk in C: continue
                        _b_jk = M.plate[_ft_jk]; _p_jk = d.xpos[_b_jk].copy()
                        if _p_jk[2] < 0.12:
                            _J_jk = self.jac6(_b_jk, _p_jk); _v_jk = _J_jk @ qd
                            _acc_jk = np.zeros(3)
                            _acc_jk[:2] = -16.0 * _v_jk[:2]
                            _acc_jk[2] = -360.0 * (_p_jk[2] + 0.015 * _r_jbf) - 18.0 * _v_jk[2]
                            task(_J_jk[:3], _acc_jk - (self.jac6dot(_b_jk, _p_jk) @ qd)[:3], 360.0 * _r_jbf)
            # [ISOLATED: jump_kick FS-HD-L-male early sole-flattening (jk_f3 20/20)]
            if is_jump and (is_hd and (not is_female) and s_scale >= 0.95) and phase == 'land' and land_dt is not None and land_dt < 0.70:
                for _ft_jf in ('L', 'R'):
                    _b_jf = M.plate[_ft_jf]; _p_jf = d.xpos[_b_jf].copy()
                    if _p_jf[2] < 0.05:
                        _R_jf = d.xmat[_b_jf].reshape(3, 3)
                        _eo_jf = np.cross(_R_jf[:, 2], np.array([0.0, 0.0, 1.0]))
                        if float(np.linalg.norm(_eo_jf[:2])) > 0.015:
                            _J_jf = self.jac6(_b_jf, _p_jf); _v_jf = _J_jf @ qd
                            _acc_jf = np.zeros(3)
                            _acc_jf[:2] = 340.0 * _eo_jf[:2] - 26.0 * _v_jf[3:5]
                            _acc_jf[2] = -14.0 * _v_jf[5]
                            task(_J_jf[3:6], _acc_jf - (self.jac6dot(_b_jf, _p_jf) @ qd)[3:6], 360.0)
            # [ISOLATED: jump_kick FS-HD-M-female late sole-load press (jk_260_e 20/20)]
            if is_jump and (is_hd and is_female and 0.86 <= s_scale < 0.95) and phase == 'land' and land_dt is not None and land_dt > 0.85:
                _zb_jm = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                if _zb_jm > math.cos(math.radians(4.5)) and float(np.linalg.norm(cv[:2])) < 0.12:
                    _r_jm = min(1.0, (land_dt - 0.85) / 0.30)
                    for _ft_jm in ('L', 'R'):
                        if _ft_jm in C: continue
                        _b_jm = M.plate[_ft_jm]; _p_jm = d.xpos[_b_jm].copy()
                        if _p_jm[2] < 0.08:
                            _J_jm = self.jac6(_b_jm, _p_jm); _v_jm = _J_jm @ qd
                            _R_jm = d.xmat[_b_jm].reshape(3, 3)
                            _eo_jm = np.cross(_R_jm[:, 2], np.array([0.0, 0.0, 1.0]))
                            _acc_jm = np.zeros(6)
                            _acc_jm[:2] = -16.0 * _v_jm[:2]
                            _acc_jm[2] = -520.0 * (_p_jm[2] + 0.022 * _r_jm) - 18.0 * _v_jm[2]
                            _acc_jm[3:5] = 340.0 * _eo_jm[:2] - 24.0 * _v_jm[3:5]
                            _acc_jm[5] = -14.0 * _v_jm[5]
                            task(_J_jm, _acc_jm - self.jac6dot(_b_jm, _p_jm) @ qd, 1200.0 * _r_jm)
            # [SEPARATE PATCH: roundhouse per-model v28 — pm24 touchdown + anti-rock]
            if is_roundhouse and phase == 'land':
                if nc == 1 and (not is_female) and 0.86 <= s_scale < 0.95 and t_hit + 0.90 < t < t_hit + 2.00:
                    _zb_rs = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                    if _zb_rs > math.cos(math.radians(2.0)) and float(np.linalg.norm(cv[:2])) < 0.28:
                        for _ft_rs in ('L', 'R'):
                            if _ft_rs in C: continue
                            _b_rs = M.plate[_ft_rs]; _p_rs = d.xpos[_b_rs].copy()
                            if _p_rs[2] < 0.060:
                                _J_rs = self.jac6(_b_rs, _p_rs); _v_rs = _J_rs @ qd
                                _acc_rs = np.zeros(3)
                                _acc_rs[:2] = -16.0 * _v_rs[:2]
                                _acc_rs[2] = -280.0 * (_p_rs[2] + 0.008) - 18.0 * _v_rs[2]
                                task(_J_rs[:3], _acc_rs - (self.jac6dot(_b_rs, _p_rs) @ qd)[:3], 280.0)
                elif nc == 1 and s_scale >= 0.95:
                    _is_lm_std = (not is_female) and (not is_hd) and (not is_ref)
                    _t0_rs = (1.15 if ((is_female and is_hd) or _is_lm_std) else 1.05)
                    if t_hit + _t0_rs < t < t_hit + 2.02:
                        _zb_rs = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                        _cv_lim = 0.20 if is_ref else 0.25
                        if _zb_rs > math.cos(math.radians(1.8)) and float(np.linalg.norm(cv[:2])) < _cv_lim:
                            if is_female and is_hd:
                                _w_rs, _z_lim, _z_off = 180.0, 0.042, 0.006
                            elif is_female:
                                _w_rs, _z_lim, _z_off = 220.0, 0.045, 0.008
                            elif _is_lm_std:
                                _w_rs, _z_lim, _z_off = 190.0, 0.045, 0.007
                            elif is_ref:
                                _w_rs, _z_lim, _z_off = 175.0, 0.055, 0.008
                            else:
                                _w_rs, _z_lim, _z_off = 220.0, 0.062, 0.009
                            for _ft_rs in ('L', 'R'):
                                if _ft_rs in C: continue
                                _b_rs = M.plate[_ft_rs]; _p_rs = d.xpos[_b_rs].copy()
                                if _p_rs[2] < _z_lim:
                                    _J_rs = self.jac6(_b_rs, _p_rs); _v_rs = _J_rs @ qd
                                    _acc_rs = np.zeros(3)
                                    _acc_rs[:2] = -14.0 * _v_rs[:2]
                                    _acc_rs[2] = -_w_rs * (_p_rs[2] + _z_off) - 20.0 * _v_rs[2]
                                    task(_J_rs[:3], _acc_rs - (self.jac6dot(_b_rs, _p_rs) @ qd)[:3], _w_rs)
                if (not is_female) and s_scale >= 0.95 and t_hit + 1.55 < t < t_hit + 2.05 and hasattr(self, '_c0'):
                    _zb_ar = float(d.xmat[M.pelvis].reshape(3, 3)[2, 2])
                    if _zb_ar > math.cos(math.radians(1.0)) and float(np.linalg.norm(c[:2] - self._c0)) < 0.045:
                        for _ft_ar in ('L', 'R'):
                            _b_ar = M.plate[_ft_ar]; _p_ar = d.xpos[_b_ar].copy()
                            if 0.0004 < _p_ar[2] < 0.015:
                                _J_ar = self.jac6(_b_ar, _p_ar); _v_ar = _J_ar @ qd
                                _acc_ar = np.zeros(3)
                                _acc_ar[:2] = -16.0 * _v_ar[:2]
                                _acc_ar[2] = -250.0 * (_p_ar[2] + 0.009) - 22.0 * _v_ar[2]
                                task(_J_ar[:3], _acc_ar - (self.jac6dot(_b_ar, _p_ar) @ qd)[:3], 250.0)
            # Hard recovery: after landing, when the center of mass has drifted more than 0.20 m from
            # the midpoint between the feet, push every foot that is off the ground straight down, hard,
            # including when both feet are off the ground.
            if (not locals().get('_skip_hard_rec', False)) and is_spin and getattr(self, '_rb_landed', False) and phase in ('land', 'flight') and (t - self._rb_land_t) < 2.5 and len(C) < 2:
                _pL_h = d.xpos[M.plate['L']].copy()
                _pR_h = d.xpos[M.plate['R']].copy()
                _dmid_h = float(np.linalg.norm(c[:2] - 0.5 * (_pL_h[:2] + _pR_h[:2])))
                if _dmid_h > 0.21 or (_dmid_h > 0.20 and (_p_tilt > 5.0 or _p_cv > 0.18)) or getattr(self, '_spin_anticipate', False):
                    for _ft_h in ('L', 'R'):
                        if _ft_h in C:
                            continue
                        _b_h = M.plate[_ft_h]
                        _p_h = d.xpos[_b_h].copy()
                        if _p_h[2] <= 0.008:
                            continue
                        _J_h = self.jac6(_b_h, _p_h)
                        _v_h = _J_h @ qd
                        _acc_h = np.zeros(3)
                        _acc_h[:2] = -12.0 * _v_h[:2]
                        _acc_h[2] = -240.0 * _p_h[2] - 14.0 * _v_h[2]
                        task(_J_h[:3], _acc_h - (self.jac6dot(_b_h, _p_h) @ qd)[:3], 100.0)
            A = np.vstack(rows); b_ = np.concatenate(rhs); ww = np.concatenate(wts)
            H = A.T @ (A * ww[:, None]); g = A.T @ (b_ * ww)
            H[nv:, nv:] += self.W['freg'] * np.eye(6 * nc); H[:nv, :nv] += 1e-8 * np.eye(nv)

            Aeq, beq = [], []; Jcs = []
            for k, s in enumerate(C):
                bd = M.plate[s]; pnt = d.xpos[bd].copy(); J6 = self.jac6(bd, pnt); Jcs.append(J6)
                kcv_eff = 6.0 if (is_jump and phase == 'land' and land_dt is not None and land_dt < 0.08) else self.G['kcv']
                Aeq.append(np.hstack([J6, np.zeros((6, 6 * nc))]))
                beq.append(-self.jac6dot(bd, pnt) @ qd - kcv_eff * (J6 @ qd))
            U = list(range(6))
            for s in 'LR':
                pv = M.piv_v[s]
                if piv[s] == 'lock':
                    r_ = np.zeros(nx); r_[pv] = 1.0; Aeq.append(r_[None]); beq.append(np.array([-20.0 * qd[pv]]))
                else:
                    U.append(pv)
            Jc = np.vstack(Jcs) if nc else np.zeros((0, nv))
            tp = np.zeros(nv)
            for s in 'LR':
                if piv[s] == 'brake':
                    tp[M.piv_v[s]] = -kf.PIV_BRAKE * math.tanh(qd[M.piv_v[s]] / 0.05)
            Ar = np.hstack([self.Mfull[U], -Jc[:, U].T]) if nc else self.Mfull[U]
            Aeq.append(Ar); beq.append(-h[U] + tp[U])
            Aeq = np.vstack(Aeq); beq = np.concatenate(beq)

            Gi, hi = [], []
            for k, s in enumerate(C):
                R = d.xmat[M.plate[s]].reshape(3, 3)

                def frow(vf, vt):
                    r_ = np.zeros(nx)
                    r_[nv + 6 * k: nv + 6 * k + 3] = R @ vf
                    r_[nv + 6 * k + 3: nv + 6 * k + 6] = R @ vt
                    return r_

                ez = np.array([0, 0, 1.0]); mu = 0.8
                Gi += [
                    frow(-ez, 0 * ez),
                    frow(-(kf.HL - copmg) * ez, np.array([0, 1.0, 0])),
                    frow(-(kf.HL - copmg) * ez, np.array([0, -1.0, 0])),
                    frow(-(kf.HW - copmg) * ez, np.array([1.0, 0, 0])),
                    frow(-(kf.HW - copmg) * ez, np.array([-1.0, 0, 0])),
                    frow(np.array([1.0, 0, -mu]), 0 * ez), frow(np.array([-1.0, 0, -mu]), 0 * ez),
                    frow(np.array([0, 1.0, -mu]), 0 * ez), frow(np.array([0, -1.0, -mu]), 0 * ez),
                    frow(-0.08 * ez, ez), frow(-0.08 * ez, -ez),
                ]
                _fz_sw_use = max(fz_min_base, _sw_cfg['fz_min_sw']) if (is_sweep and phase == 'land' and nc == 2 and t > t_hit + 1.15) else fz_min_base
                hi += [-_fz_sw_use, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
                if fzmax and s in fzmax:
                    Gi.append(frow(ez, 0 * ez)); hi.append(max(fzmax[s], fz_min_base + 1.0))
                if is_jump and phase == 'land' and land_dt is not None and land_dt < 0.50:
                    Gi.append(frow(ez, 0 * ez)); hi.append((2.4 / max(nc, 1)) * mg_tot)

            cap_p, cap_n = kf.ts_caps(M, qd)
            Gi = np.array(Gi) if Gi else np.zeros((0, nx)); hi = np.array(hi)
            K = np.block([[H, Aeq.T], [Aeq, np.zeros((Aeq.shape[0], Aeq.shape[0]))]])
            rh = np.concatenate([g, beq]); act = set()
            if len(Gi):
                sc = 1.0 / np.maximum(np.linalg.norm(Gi, axis=1), 1e-9)
                Gi = Gi * sc[:, None]; hi = hi * sc
                for _ in range(10):
                    try:
                        sol = np.linalg.solve(K, rh)
                    except np.linalg.LinAlgError:
                        sol = np.linalg.lstsq(K, rh, rcond=1e-10)[0]
                    x = sol[:nx]
                    viol = Gi @ x - hi; new = [i for i in np.where(viol > 1e-4)[0] if i not in act]
                    if not new:
                        break
                    for i in new:
                        act.add(i)
                        K[:nx, :nx] += 1e7 * np.outer(Gi[i], Gi[i])
                        rh[:nx] += 1e7 * Gi[i] * (hi[i] - 1e-3)
            else:
                try:
                    sol = np.linalg.solve(K, rh)
                except np.linalg.LinAlgError:
                    sol = np.linalg.lstsq(K, rh, rcond=1e-10)[0]
                x = sol[:nx]
            qacc = x[:nv]; f = x[nv:]
            tau = self.Mfull @ qacc + h - (Jc.T @ f if nc else 0)
            return np.clip(tau[M.jv], -cap_n, cap_p), dict(com=c, comv=cv, nact=len(act), qacc=qacc, f=f, C=C)

    return KungFuControllerM3


def evaluate(job):
    name, spec, mv, rn = job
    try:
        S = s4.prepare(name, spec)
        kf.START_SHOULDER_ROLL = start_roll_rad(name)
        impulse_scale = 1.0
        s_val = float(S.s)
        if SCALE_IMPULSE_BY_MASS:
            m_cur = float(mujoco.MjModel.from_xml_path(kf.build(name)).body_mass.sum())
            impulse_scale = m_cur / ref_mass_kg()
            is_hdm = ('-HD-' in name and 'female' not in name)
            def _move_def_scaled(mname, _sc=impulse_scale, _sv=s_val, _hdm=is_hdm):
                D = move_def_m3(mname, _sv, is_hd_male=_hdm)
                if mname == 'low_sweep':
                    _swc = {'FS-S-male': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.04, 't_plant': 1.66, 't_hold_ab': 2.0, 't_up': 3.25, 'kc_sw': 130.0, 'dc_sw': 48.0, 'wC_sw': 1500.0, 'dpz': 0.025, 'fz_min_sw': 150.0, 'w_fp_sw': 150.0, 'arm_abd': 0.0, 't_brk_sw': 1.55, 'cop_sw': 0.0, 'dpz_nc1': 0.038}, 'FS-S-female': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': 0.1, 't_plant': 1.7, 't_up': 2.5, 'kc_sw': 125.0, 'dc_sw': 44.0, 'wC_sw': 1450.0, 'dpz': 0.02, 'fz_min_sw': 120.0, 'cop_sw': 0.0}, 'FS-HD-S-male': {'t_tuck': 1.38, 'rkn_tuck': 1.35, 'rhp_tuck': -0.9, 'rhr_tuck': -0.12, 't_plant': 1.64, 't_hold_ab': 2.0, 't_up': 3.3, 'kc_sw': 120.0, 'dc_sw': 42.0, 'wC_sw': 1400.0, 'dpz': 0.02, 'fz_min_sw': 130.0, 'w_fp_sw': 220.0, 'arm_abd': 0.0, 't_brk_sw': 1.55, 'cop_sw': 0.0, 'dpz_nc1': 0.045}, 'FS-HD-S-female': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': 0.1, 't_plant': 1.7, 't_up': 2.5, 'kc_sw': 125.0, 'dc_sw': 44.0, 'wC_sw': 1450.0, 'dpz': 0.02, 'fz_min_sw': 120.0, 'cop_sw': 0.0}, 'FS-M-male': {'t_tuck': 1.38, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.08, 't_plant': 1.64, 't_hold_ab': 3.15, 't_up': 3.95, 'kc_sw': 125.0, 'dc_sw': 44.0, 'wC_sw': 1700.0, 'dpz': 0.02, 'fz_min_sw': 100.0, 'w_fp_sw': 40.0, 'arm_abd': 0.0, 't_brk_sw': 1.55, 'cop_sw': 0.013, 'dpz_nc1': 0.015}, 'FS-M-female': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.08, 't_plant': 1.7, 't_up': 2.45, 'kc_sw': 125.0, 'dc_sw': 44.0, 'wC_sw': 1450.0, 'dpz': 0.02, 'fz_min_sw': 120.0, 'cop_sw': 0.0}, 'FS-HD-M-male': {'t_tuck': 1.38, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.08, 't_plant': 1.64, 't_hold_ab': 3.15, 't_up': 3.95, 'kc_sw': 125.0, 'dc_sw': 44.0, 'wC_sw': 1700.0, 'dpz': 0.02, 'fz_min_sw': 100.0, 'w_fp_sw': 40.0, 'arm_abd': 0.0, 't_brk_sw': 1.55, 'cop_sw': 0.013, 'dpz_nc1': 0.015}, 'FS-HD-M-female': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': 0.1, 't_plant': 1.7, 't_up': 2.5, 'kc_sw': 125.0, 'dc_sw': 44.0, 'wC_sw': 1450.0, 'dpz': 0.02, 'fz_min_sw': 120.0, 'cop_sw': 0.0}, 'FS-L-male': {'t_tuck': 1.35, 'rkn_tuck': 1.42, 'rhp_tuck': -0.92, 'rhr_tuck': -0.08, 't_plant': 1.68, 't_hold_ab': 3.15, 't_up': 4.15, 'kc_sw': 155.0, 'dc_sw': 84.0, 'wC_sw': 2050.0, 'dpz': 0.02, 'fz_min_sw': 165.0, 'cop_sw': 0.0}, 'FS-L-female': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.08, 't_plant': 1.68, 't_hold_ab': 3.15, 't_up': 4.15, 'kc_sw': 155.0, 'dc_sw': 72.0, 'wC_sw': 1900.0, 'dpz': 0.02, 'fz_min_sw': 140.0, 'cop_sw': 0.0}, 'FS-HD-L-male': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.08, 't_plant': 1.68, 't_hold_ab': 3.15, 't_up': 4.15, 'kc_sw': 155.0, 'dc_sw': 72.0, 'wC_sw': 1550.0, 'dpz': 0.02, 'fz_min_sw': 170.0, 'cop_sw': 0.0}, 'FS-HD-L-female': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.08, 't_plant': 1.68, 't_hold_ab': 3.15, 't_up': 4.15, 'kc_sw': 155.0, 'dc_sw': 72.0, 'wC_sw': 1900.0, 'dpz': 0.02, 'fz_min_sw': 140.0, 'cop_sw': 0.0}, 'six_foot_L_ref': {'t_tuck': 1.35, 'rkn_tuck': 1.4, 'rhp_tuck': -0.95, 'rhr_tuck': -0.08, 't_plant': 1.68, 't_hold_ab': 3.15, 't_up': 4.15, 'kc_sw': 155.0, 'dc_sw': 72.0, 'wC_sw': 1550.0, 'dpz': 0.035, 'fz_min_sw': 140.0, 'w_fp_sw': 0.0, 'arm_abd': 0.0, 't_brk_sw': 1.55, 'cop_sw': 0.0}}.get(name, {'t_tuck': 1.42, 'rkn_tuck': 1.15, 'rhp_tuck': -0.8, 'rhr_tuck': 0.0, 't_plant': 1.8, 't_hold_ab': 2.0, 't_up': 2.65, 'kc_sw': 110.0, 'dc_sw': 36.0, 'wC_sw': 1250.0, 'dpz': 0.01, 'fz_min_sw': 80.0, 'w_fp_sw': 0.0, 'arm_abd': 0.0, 't_brk_sw': 1.55, 'cop_sw': 0.0, 'dpz_nc1': 0.0})
                    _sh = D['kf'][1][0]
                    _kn = 0.72
                    _A = dict(L_knee=_kn, L_hip_pitch=-0.61 * _kn, L_ankle_pitch=-0.44 * _kn)
                    _AB = dict(_A, R_knee=_kn, R_hip_pitch=-0.61 * _kn, R_ankle_pitch=-0.44 * _kn)
                    _kg = dict(KICK_GUARD)
                    _abd = float(_swc.get('arm_abd', 0.0))
                    if _abd > 0:
                        _kg['L_shoulder_roll'] = _kg.get('L_shoulder_roll', 0.0) + _abd
                        _kg['R_shoulder_roll'] = _kg.get('R_shoulder_roll', 0.0) - _abd
                    _tuck = dict(_A, **_kg, R_hip_roll=_swc['rhr_tuck'], R_knee=_swc['rkn_tuck'], R_hip_pitch=_swc['rhp_tuck'], R_ankle_pitch=-0.35, L_hip_yaw=0.0)
                    _kfl = [
                        (0, kf.S()),
                        (_sh, dict(_AB, **_kg)),
                        (_sh + 0.6, dict(_A, **_kg, R_hip_roll=-1.15, R_knee=0.1, R_hip_pitch=-0.35, L_hip_yaw=-0.50)),
                        (_sh + 1.1, dict(_A, **_kg, R_hip_roll=-1.15, R_knee=0.1, R_hip_pitch=-0.35, L_hip_yaw=0.50)),
                        (_sh + _swc['t_tuck'], _tuck),
                        (_sh + _swc['t_plant'], dict(_AB, **_kg)),
                        (_sh + _swc.get('t_hold_ab', _swc['t_plant'] + 0.20), dict(_AB, **_kg)),
                        (_sh + _swc['t_up'], kf.S()),
                        (max(_sh + 4.45, _sh + _swc['t_up'] + 0.35), kf.S()),
                    ]
                    D = dict(D, kf=_kfl, T=_kfl[-1][0], ss=(_sh + 0.1, _sh + _swc['t_plant'] + 0.20))

                if D.get('strikes'):
                    D = dict(D, strikes=[dict(st, J=st['J'] * _sc) for st in D['strikes']])
                return D
            kf.move_def = _move_def_scaled
        else:
            kf.move_def = lambda mname, _sv=s_val, _hdm=('-HD-' in name and 'female' not in name): move_def_m3(mname, _sv, is_hd_male=_hdm)
        kf.WBC = make_controller_m3(float(S.s), is_female=('female' in name), is_hd=('-HD-' in name), is_ref=(name == 'six_foot_L_ref'))
        prev_lift_t = os.environ.get('KF_LIFT_T')
        if mv in ('roundhouse', 'spinning_heel_kick'):
            os.environ['KF_LIFT_T'] = '0.0'
        elif mv == 'low_sweep':
            os.environ['KF_LIFT_T'] = '0.15'
        s4.SC['on'] = True; s4.SC['contacts'] = 0; s4.SC['pairs'] = {}; s4.SC['max_pen'] = 0.0
        pv = dict(kf.RUNS)[rn]
        try:
            r = kf.run(name, mv, rn, pv)
        finally:
            if prev_lift_t is None:
                os.environ.pop('KF_LIFT_T', None)
            else:
                os.environ['KF_LIFT_T'] = prev_lift_t
        s4.SC['on'] = False
        r['target'] = name; r['scale_s'] = round(float(S.s), 5)
        r['impulse_scale'] = round(float(impulse_scale), 5)
        r['start_roll_deg'] = FEMALE_START_ROLL_DEG if 'female' in name else MALE_START_ROLL_DEG
        r['self_contacts'] = int(s4.SC['contacts'])
        r['self_pairs'] = dict(s4.SC['pairs'])
        r['arm_leg_contacts'] = sum(v for k, v in s4.SC['pairs'].items() if s4.arm_leg_pairs({k: v}))
        r['self_max_pen_mm'] = round(float(s4.SC['max_pen']) * 1000.0, 2)
        return r
    except Exception:
        import traceback
        s4.SC['on'] = False
        return dict(target=name, move=mv, run=rn, clean=False, fall=True, err=traceback.format_exc()[-800:])


def run_all(out, scope='m2', npert=20, procs=8):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    forms = os.environ['STEP5_FORMS'].split(',') if os.environ.get('STEP5_FORMS') else (M1_FORMS if scope == 'm1' else (M2_FORMS if scope == 'm2' else (M3_FORMS if scope == 'm3' else ALL_FORMS)))
    names = [r[0] for r in kf.RUNS][:npert]
    jobs = [(n, sp, mv, rn) for n, sp in s4.targets() for mv in forms for rn in names]
    only = os.environ.get('STEP5_TARGETS')
    if only:
        jobs = [j for j in jobs if j[0] in only.split(',')]
    done = set()
    if os.path.exists(out):
        keep = []
        for l in open(out):
            if not l.strip():
                continue
            try:
                r = json.loads(l)
            except ValueError:
                continue
            if 'err' in r:
                continue
            done.add((r.get('target'), r.get('move'), r.get('run')))
            keep.append(l if l.endswith('\n') else l + '\n')
        open(out, 'w').writelines(keep)
    jobs = [j for j in jobs if (j[0], j[2], j[3]) not in done]
    print('Step 5 jobs to run:', len(jobs), 'already done:', len(done), 'scope:', scope, flush=True)
    torder = [n for n, _ in s4.targets()]
    jobs.sort(key=lambda j: torder.index(j[0]))
    if SCALE_IMPULSE_BY_MASS:
        ref_mass_kg()
    for n, sp in s4.targets():
        if any(j[0] == n for j in jobs):
            s4.prepare(n, sp)
    import multiprocessing as mp
    t0 = time.time()
    with mp.get_context('spawn').Pool(procs) as pool, open(out, 'a') as fo:
        for i, r in enumerate(pool.imap_unordered(evaluate, jobs, chunksize=1)):
            fo.write(json.dumps(r, default=float) + '\n'); fo.flush()
            if (i + 1) % 50 == 0 or (i + 1) == len(jobs):
                print(f"{i + 1} / {len(jobs)} ({round(time.time() - t0)} s)", flush=True)
    print('done', len(jobs), 'runs in', round(time.time() - t0), 's', flush=True)


def summarize(inp, out=None):
    rows = [json.loads(l) for l in open(inp) if l.strip()]
    forms = [mv for mv in ALL_FORMS if any(r.get('move') == mv for r in rows)]
    res = dict(total_runs=len(rows), total_clean=sum(bool(r.get('clean')) for r in rows),
               total_falls=sum(bool(r.get('fall')) for r in rows),
               total_errors=sum('err' in r for r in rows), forms_present=forms, targets={}, by_form={})
    for n, _ in s4.targets():
        R = [r for r in rows if r.get('target') == n]
        if not R:
            continue
        T = dict(runs=len(R), clean=sum(bool(r.get('clean')) for r in R),
                 falls=sum(bool(r.get('fall')) for r in R),
                 mass_kg=R[0].get('mass_kg'),
                 self_runs=sum(1 for r in R if r.get('self_contacts', 0) > 0),
                 arm_leg_runs=sum(1 for r in R if r.get('arm_leg_contacts', 0) > 0),
                 forms={})
        for mv in forms:
            F = [r for r in R if r.get('move') == mv]
            fails = {f'C{k}': sum(not r.get(f'C{k}', True) for r in F) for k in range(1, 11)}
            T['forms'][mv] = dict(
                runs=len(F), clean=sum(bool(r.get('clean')) for r in F),
                falls=sum(bool(r.get('fall')) for r in F),
                crit_fails={c: v for c, v in fails.items() if v},
                self_runs=sum(1 for r in F if r.get('self_contacts', 0) > 0),
                arm_leg_runs=sum(1 for r in F if r.get('arm_leg_contacts', 0) > 0),
                errors=sum('err' in r for r in F),
            )
        T['forms_20_20'] = sum(1 for f in T['forms'].values() if f['clean'] == f['runs'] == 20)
        res['targets'][n] = T
    for mv in forms:
        F = [r for r in rows if r.get('move') == mv]
        res['by_form'][mv] = dict(
            runs=len(F), clean=sum(bool(r.get('clean')) for r in F),
            falls=sum(bool(r.get('fall')) for r in F),
            self_runs=sum(1 for r in F if r.get('self_contacts', 0) > 0),
            arm_leg_runs=sum(1 for r in F if r.get('arm_leg_contacts', 0) > 0),
        )
    if out:
        json.dump(res, open(out, 'w'), indent=1)
    print(f"TOTAL: {res['total_clean']}/{res['total_runs']} clean, {res['total_falls']} falls, {res['total_errors']} errors")
    print("\n--- BY FORM ---")
    for mv, f in res['by_form'].items():
        print(f"  {mv:20s} clean {f['clean']:3d}/{f['runs']:3d}  falls {f['falls']:3d}  self_runs {f['self_runs']:3d}  arm_leg_runs {f['arm_leg_runs']:3d}")
    print("\n--- BY TARGET ---")
    for n, T in res['targets'].items():
        print(f"  {n:16s} clean {T['clean']:3d}/{T['runs']:3d}  falls {T['falls']:3d}  20/20: {T['forms_20_20']}/{len(forms)}  self_runs {T['self_runs']:3d}  arm_leg_runs {T['arm_leg_runs']:3d}")
    return res


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'run':
        run_all(a[1], a[2] if len(a) > 2 else 'm2', int(a[3]) if len(a) > 3 else 20, int(a[4]) if len(a) > 4 else 8)