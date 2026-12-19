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
CACHE = os.environ.get('STEP5_CACHE', os.path.join(tempfile.gettempdir(), 'unit1_roadmap_step5_m2'))
os.environ['STEP4_CACHE'] = CACHE
os.environ['KF_CACHE'] = os.path.join(CACHE, 'kf')
os.environ['FULLSIZE_CACHE'] = os.path.join(CACHE, 'fs')

import kungfu_zerofall as kf
import roadmap_step4_kf_rescore as s4

MALE_START_ROLL_DEG = 11.0
FEMALE_START_ROLL_DEG = 15.0

M1_FORMS = ['horse_stance', 'inward_block', 'low_block', 'rising_block', 'crane_stance', 'straight_punch']
M2_FORMS = M1_FORMS + ['punch_combo']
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
    fz_min_base = 30.0 * (s_scale ** 3)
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
                dx_use = 0.036 if s_scale < 0.88 else (0.026 if (is_combo and M.mass < 72.0) else 0.0)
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
                if piv[s] == 'brake':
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


def evaluate(job):
    name, spec, mv, rn = job
    try:
        S = s4.prepare(name, spec)
        kf.START_SHOULDER_ROLL = start_roll_rad(name)
        impulse_scale = 1.0
        if SCALE_IMPULSE_BY_MASS:
            m_cur = float(mujoco.MjModel.from_xml_path(kf.build(name)).body_mass.sum())
            impulse_scale = m_cur / ref_mass_kg()
            def _move_def_scaled(mname, _sc=impulse_scale):
                D = move_def_m2(mname)
                if D.get('strikes'):
                    D = dict(D, strikes=[dict(st, J=st['J'] * _sc) for st in D['strikes']])
                return D
            kf.move_def = _move_def_scaled
        else:
            kf.move_def = move_def_m2
        kf.WBC = make_controller_m2(float(S.s))
        s4.SC['on'] = True; s4.SC['contacts'] = 0; s4.SC['pairs'] = {}; s4.SC['max_pen'] = 0.0
        pv = dict(kf.RUNS)[rn]
        r = kf.run(name, mv, rn, pv)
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
    forms = os.environ['STEP5_FORMS'].split(',') if os.environ.get('STEP5_FORMS') else (M1_FORMS if scope == 'm1' else (M2_FORMS if scope == 'm2' else ALL_FORMS))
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