"""Six-foot L lower-shank taper, ankle linkage (rod ends, rods, cranks) and PCM need estimate, scenario C
(Jade, 2026-12-12; Craig's standing auto-pick rule, recommended / stock-first). MuJoCo sim ESTIMATES.
PRACTICE SETS ONLY (eval_sets8 ROBUST + TUNE, the 19 flat runs of six_foot_retune); held-out sets are refused.
Opt-in: nothing here changes a default of any existing size, model or controller.

Builds on sim/mujoco/six_foot_ankle_envelope.py (PR #58 pick: X15-450 inline 260 mm below the knee, AK80-64 on the outer face
230 mm below the knee, pitch rod lug 120 mm behind the ankle and 25 mm lateral, roll lug 90 mm lateral on the pitch axis).
This module (a) replaces the placeholder shank box below the tubes with the taper of TAPER (motor cradle + tapered yoke),
(b) sets the crank lengths of the linkage pick (pitch 1:1, roll 0.6:1), (c) moves the design mass changes into the model
(shank and foot inertials), (d) records per-tick ankle loads: joint torques and speeds, rod forces solved from the two lug
geometries, the shank-to-ankle reaction wrench and the tube/yoke share at the taper sections, plus per-actuator RMS torque
and mechanical power for the thermal estimate.
Pick (Dec 12, 4:35 PM PT): X15-450 moved to 245 mm below the knee and 20 mm outboard (TAPER_ZP / TAPER_YP), cradle to -335 mm
(TAPER_ZC); TAPER_NOMASS=1 builds the same geometry at the source masses (control run).
Usage: python3 six_foot_shank_taper.py build SRC_ROOT OUT_ROOT [base]   (base = PR #58 pick geometry, no taper / mass change)
       python3 six_foot_shank_taper.py battery OUT_JSONL [NAMES]        (env: SIX_FOOT_MODELS, SIX_FOOT_MASS_KG, SIX_FOOT_RHO)
       python3 six_foot_shank_taper.py selfcheck MODEL_ROOT"""
import sys, os, json, math, time
import numpy as np
import mujoco
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import six_foot_ankle_envelope as ENV

ANK = ENV.ANK                                   # knee-ankle 448.1 mm
# Linkage pick (shank frame of the left leg, mm; knee z = 0, -y medial). Motors and lugs as the PR #58 pick.
ZP = float(os.environ.get('TAPER_ZP', '-245'))           # X15-450 centre: 15 mm above the PR #58 260 mm (heel lug vs motor at full plantarflexion)
YP = float(os.environ.get('TAPER_YP', '20'))            # X15-450 centre moved 20 mm to the outer side (more room for the other foot)
MOT = [(ENV.XP, -20.0, YP, ZP), (ENV.XR, -20.0, ENV._side(ENV.XR, 1), -230.0)]
LUG = [(-120.0, 25.0, 10.0), (0.0, 90.0, 10.0)]          # foot frame, mm
CRANK = [120.0, 54.0]                                     # pitch crank = lug lever (1:1); roll crank 0.6 x 90 mm lug lever
ROD_R, LUG_R = 10.0, 16.0                                 # rod + rod-end envelope radius, lug radius (ESTIMATE, as PR #58)
# Taper (shank frame, mm): zone top z, bottom z, half depth x, half width y (box section envelope, centred on x = 0, y = 0).
def _taper(zc=-335.0, n=5, top=(38.0, 40.0), bot=(28.0, 29.0), zy=-430.0):
    """Cradle from -170 to zc (centred on the X15-450, y = YP), then n stepped slices tapering linearly from top to bot
    (larger end of each) while the centre line returns to y = 0, then the yoke. Tuples: z top, z bottom, half x, half y, centre y."""
    T = [(-170.0, zc, 44.8, 43.5, YP)]
    for i in range(n):
        z0 = zc + (zy - zc) * i / n; z1 = zc + (zy - zc) * (i + 1) / n; f = i / n
        T.append((z0, z1, top[0] + (bot[0] - top[0]) * f, top[1] + (bot[1] - top[1]) * f, YP * (1 - (i + 0.5) / n)))
    T.append((zy, -ANK, bot[0], bot[1], 0.0))
    return T
TAPER = _taper(float(os.environ.get('TAPER_ZC', '-335')), top=(38.0, 40.0))  # motor cradle (two 7075 cheek plates either side of the X15-450), taper, yoke
UPPER_Z = -170.0                                          # tubes (2 x CF 45 x 2.25) above this, unchanged placeholder box
MASS = {}                                                 # per leg design mass changes, filled by mass_changes()

def mass_changes(taper_kg, cradle_kg):
    """Per-leg point-mass changes (kg, shank frame m) vs the light-frame model. ESTIMATES; see the results JSON."""
    rod_c2c = [rod_c2c_mm(i) for i in (0, 1)]
    rod_len = [c - 2 * 43.0 + 2 * 15.0 for c in rod_c2c]  # CW-M10: 43 mm base-to-centre, 15 mm thread engagement
    rods = 0.4959 * sum(rod_len) / 1000.0                 # M10 class 8.8 rod, 0.4959 kg/m (listing)
    sh = [(-0.400, (0.0, 0.0, -0.340), 'old linkage line (rods + rod ends, ESTIMATE) removed'),
          (-2 * 0.4699 * (ANK + UPPER_Z) / 1000.0, (0.0, 0.0, (UPPER_Z - ANK) / 2000.0), 'CF tubes below the cradle top removed'),
          (-2 * 0.18, (0.0, 0.0, -0.430), 'two lower 7075 end fittings removed (the cradle takes the tube ends)'),
          (cradle_kg, (-0.020, YP / 1000, ZP / 1000), '7075 motor cradle (cheek plates + tube sockets)'),
          (taper_kg, (0.0, 0.0, -0.395), '7075 tapered yoke (box section) + ankle bearing bosses'),
          (0.080, (-0.020, 0.075, -0.230), 'AK80-64 lateral standoff bracket'),
          (0.165, (-0.080, YP / 1000, ZP / 1000), 'pitch crank, 7075-T6, 120 mm, 12 x 32 mm arm at the hub, bolted to the X15-450 output flange'),
          (0.080, (-0.047, 0.097, -0.230), 'roll crank, 7075-T6, 54 mm, 10 x 18 mm arm at the hub'),
          (2 * 0.080, (-0.077, 0.050, -0.245), 'two CW-M10 rod ends (crank side)'),
          (rods, (-0.060, 0.050, -0.340), 'two M10 rods'),
          (4 * 0.0075 + 2 * 0.015, (-0.077, 0.050, -0.245), 'four M10 thin jam nuts + two crank shoulder screws')]
    ft = [(2 * 0.080 + 2 * 0.015, (-0.060, 0.057, 0.010), 'two CW-M10 rod ends + two lug shoulder screws (foot side)')]
    sh.append((0.06 * sum(a[0] for a in sh), (0.0, 0.0, -0.300), 'fasteners 6 % of the net shank change (budget convention)'))
    ft.append((0.06 * ft[0][0], (-0.060, 0.057, 0.010), 'fasteners 6 % of the foot-side hardware (budget convention)'))
    ft.append((0.045, (-0.120, 0.025, 0.010), 'heel post (PR #58 +0.09 kg robot, in the budget since PR #58, now in the model)'))
    return dict(shank=sh, foot=ft, rod_c2c_mm=rod_c2c, rod_len_mm=rod_len)

def rod_c2c_mm(i):
    M, x, y, z = MOT[i]; lx, ly, lz = LUG[i]
    pin = np.array([x - CRANK[i], y, z]); lug = np.array([lx, ly, -ANK + lz])
    return float(np.linalg.norm(pin - lug))

def _apply_mass(body, adds):
    """Combine explicit inertial with point masses (parallel axis; negative masses remove). Body iquat assumed identity."""
    m0 = float(body.mass); c0 = np.array(body.ipos, float); I0 = np.diag(np.array(body.inertia, float))
    mt = m0 + sum(a[0] for a in adds)
    c = (m0 * c0 + sum(a[0] * np.array(a[1]) for a in adds)) / mt
    def pa(m, p):
        r = np.array(p) - c; return m * (np.dot(r, r) * np.eye(3) - np.outer(r, r))
    r0 = c0 - c; I = I0 + m0 * (np.dot(r0, r0) * np.eye(3) - np.outer(r0, r0))
    for a in adds: I = I + pa(a[0], a[1])
    ev = np.linalg.eigvalsh(I)
    body.mass = mt; body.ipos = c; body.inertia = np.maximum(np.diag(I), 1e-6)
    return mt, ev

def build(src, out, variant='taper', taper_kg=0.30, cradle_kg=0.37):
    os.makedirs(out + '/clrfull_L', exist_ok=True)
    spec = mujoco.MjSpec.from_file(src + '/clrfull_L/unit1_L.xml')
    meta = json.load(open(src + '/clrfull_L/unit1_L.meta.json'))
    crank = CRANK if variant == 'taper' else [ENV.CRANK, ENV.CRANK]
    mc = mass_changes(taper_kg, cradle_kg)
    for s in 'LR':
        sg = 1.0 if s == 'L' else -1.0
        sh, ft = spec.body(f'{s}_shank'), spec.body(f'{s}_foot'); i = 0
        for M, x, y, z in MOT:
            g = sh.add_geom(); g.name = f'{s}_env{i}'; i += 1; ENV._ghost(g)
            g.type = mujoco.mjtGeom.mjGEOM_CYLINDER; g.pos = [x / 1000, sg * y / 1000, z / 1000]
            g.quat = [0.70710678, 0.70710678, 0, 0]; g.size = [M['R'] / 1000, M['H'] / 1000, 0]
        for (M, x, y, z), (lx, ly, lz), cr in zip(MOT, LUG, crank):
            pin = (x - cr, y, z)
            g = sh.add_geom(); g.name = f'{s}_env{i}'; i += 1; ENV._ghost(g); ENV._cap(g, (x, sg * y, z), (pin[0], sg * y, z), ROD_R)
            g = sh.add_geom(); g.name = f'{s}_env{i}'; i += 1; ENV._ghost(g); ENV._cap(g, (pin[0], sg * y, z), (lx, sg * ly, -ANK + lz), ROD_R)
            g = ft.add_geom(); g.name = f'{s}_env{i}'; i += 1; ENV._ghost(g)
            g.type = mujoco.mjtGeom.mjGEOM_SPHERE; g.pos = [lx / 1000, sg * ly / 1000, lz / 1000]; g.size = [LUG_R / 1000, 0, 0]
        if variant == 'taper':
            hx0 = None
            for nm in (f'{s}_shank_col0', f'{s}_shank_struct'):
                g = spec.geom(nm); hx0, hy0 = g.size[0], g.size[1]
                h = -UPPER_Z / 2000.0; g.size = [hx0, hy0, h]; g.pos = [0, 0, -h]
            ref = spec.geom(f'{s}_shank_col0')
            for j, (zt, zb, hx, hy, yc) in enumerate(TAPER):
                g = sh.add_geom(); g.name = f'{s}_shank_col{j + 1}'
                g.type = mujoco.mjtGeom.mjGEOM_BOX; g.size = [hx / 1000, hy / 1000, (zt - zb) / 2000]
                g.pos = [0, sg * yc / 1000, (zt + zb) / 2000]; g.contype = ref.contype; g.conaffinity = ref.conaffinity
                g.group = ref.group; g.mass = 0.0; g.density = 0.0; g.rgba = ref.rgba
        if variant == 'taper' and not os.environ.get('TAPER_NOMASS'):
            mirror = lambda p: (p[0], sg * p[1], p[2])
            _apply_mass(sh, [(a[0], mirror(a[1])) for a in mc['shank']])
            _apply_mass(ft, [(a[0], mirror(a[1])) for a in mc['foot']])
    meta.setdefault('six_foot_L', {})['shank_taper'] = dict(variant=variant, crank_mm=crank, taper=TAPER if variant == 'taper' else None,
        mass_changes_per_leg=None if variant != 'taper' else {k: [[round(a[0], 4), a[2]] for a in v] for k, v in mc.items() if k in ('shank', 'foot')})
    m = spec.compile()
    open(out + '/clrfull_L/unit1_L.xml', 'w').write(spec.to_xml())
    json.dump(meta, open(out + '/clrfull_L/unit1_L.meta.json', 'w'), indent=1)
    return dict(out=out, total_kg=float(sum(m.body_mass)), rod_c2c_mm=mc['rod_c2c_mm'], rod_len_mm=mc['rod_len_mm'])

SECTIONS = [-160.0, -245.0, -335.0, -380.0, -430.0]       # shank frame z (mm) of the reported sections

class LoadProbe:
    """Every 4th tick while upright: ankle joint torques / speeds, rod forces, reaction wrench and section loads (shank frame)."""
    def __init__(self, r):
        m = r.m; self.r = r; self.n = 0; self.up = True; self.z0 = float(r.d.qpos[2]); self.ns = 0
        jid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)
        bid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, n)
        gid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, n)
        self.S = {}
        for s in 'LR':
            jp, jr = jid(s + '_ankle_pitch'), jid(s + '_ankle_roll')
            self.S[s] = dict(jp=jp, jr=jr, dp=m.jnt_dofadr[jp], dr=m.jnt_dofadr[jr], sh=bid(s + '_shank'), ab=bid(s + '_ankle'),
                             foot=bid(s + '_foot'), lugs=[gid(s + '_env4'), gid(s + '_env7')], sg=1.0 if s == 'L' else -1.0)
        self.crank = CRANK
        self.pk = {k: 0.0 for k in ('tau_p', 'tau_r', 'w_p', 'w_r', 'F_p', 'F_r', 'F_p_t', 'F_p_c', 'F_r_t', 'F_r_c', 'grf')}
        self.sec = {z: {k: 0.0 for k in ('Mx', 'My', 'T', 'N', 'V', 'sig_ref')} for z in SECTIONS}
        self.act = np.zeros((m.nu, 4))   # sum tau^2, sum max(P, 0), sum |P|, peak |tau|
        self.actw = np.zeros(m.nu)       # peak |w|
        self.anames = [mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_ACTUATOR, a) for a in range(m.nu)]
        self.dt = float(m.opt.timestep) * 4
    def tick(self, t):
        self.n += 1
        if self.n % 4 or not self.up: return
        m, d = self.r.m, self.r.d
        if d.qpos[2] < 0.85 * self.z0 or d.xmat[1].reshape(3, 3)[2, 2] < math.cos(math.radians(30)):
            self.up = False; return
        self.ns += 1
        tau = d.actuator_force; w = d.actuator_velocity
        P = tau * w
        self.act[:, 0] += tau ** 2; self.act[:, 1] += np.maximum(P, 0); self.act[:, 2] += np.abs(P)
        self.act[:, 3] = np.maximum(self.act[:, 3], np.abs(tau)); self.actw = np.maximum(self.actw, np.abs(w))
        mujoco.mj_rnePostConstraint(m, d)
        for s, S in self.S.items():
            tp, tr = d.qfrc_actuator[S['dp']], d.qfrc_actuator[S['dr']]
            a = d.xanchor[S['jp']].copy(); ax = [d.xaxis[S['jp']].copy(), d.xaxis[S['jr']].copy()]
            R = d.xmat[S['sh']].reshape(3, 3); o = d.xpos[S['sh']]
            lug = [d.geom_xpos[g].copy() for g in S['lugs']]
            pins = []
            for (Mo, x, y, z), cr in zip(MOT, self.crank):
                pins.append(o + R @ (np.array([x - cr, S['sg'] * y, z]) / 1000.0))
            u = [(pins[i] - lug[i]) / np.linalg.norm(pins[i] - lug[i]) for i in (0, 1)]
            A = np.array([[np.dot(np.cross(lug[i] - a, u[i]), ax[j]) for i in (0, 1)] for j in (0, 1)])
            try: F = np.linalg.solve(A, np.array([tp, tr]))
            except np.linalg.LinAlgError: continue
            c = d.subtree_com[m.body_rootid[S['ab']]]
            wr = d.cfrc_int[S['ab']]; tq, f = wr[:3], wr[3:]
            tq_a = tq + np.cross(c - a, f)
            pk = self.pk
            pk['tau_p'] = max(pk['tau_p'], abs(tp)); pk['tau_r'] = max(pk['tau_r'], abs(tr))
            pk['w_p'] = max(pk['w_p'], abs(d.qvel[S['dp']])); pk['w_r'] = max(pk['w_r'], abs(d.qvel[S['dr']]))
            pk['F_p'] = max(pk['F_p'], abs(F[0])); pk['F_r'] = max(pk['F_r'], abs(F[1]))
            pk['F_p_t'] = max(pk['F_p_t'], F[0]); pk['F_p_c'] = max(pk['F_p_c'], -F[0])
            pk['F_r_t'] = max(pk['F_r_t'], F[1]); pk['F_r_c'] = max(pk['F_r_c'], -F[1])
            pk['grf'] = max(pk['grf'], float(np.linalg.norm(f)))
            for z in SECTIONS:
                q = o + R @ np.array([0.0, 0.0, z / 1000.0])
                ft_, mt_ = f.copy(), tq_a + np.cross(a - q, f)
                for i in (0, 1):
                    zl, zp = -ANK + LUG[i][2], MOT[i][3]
                    if zl < z < zp:                       # rod i crosses this cut: its force is outside the tube / yoke
                        fr = F[i] * u[i]; ft_ = ft_ - fr; mt_ = mt_ - np.cross(lug[i] - q, fr)
                fl, ml = R.T @ ft_, R.T @ mt_
                sc = self.sec[z]
                sc['Mx'] = max(sc['Mx'], abs(ml[0])); sc['My'] = max(sc['My'], abs(ml[1])); sc['T'] = max(sc['T'], abs(ml[2]))
                sc['N'] = max(sc['N'], abs(fl[2])); sc['V'] = max(sc['V'], float(np.hypot(fl[0], fl[1])))
                # simultaneous combination for the reference section of that height (box of TAPER / tubes): stress in MPa
                sx, sy, A_, J_ = section_props(z)
                sg_ = abs(ml[0]) / sx + abs(ml[1]) / sy + abs(fl[2]) / A_
                tau_ = abs(ml[2]) / J_
                sc['sig_ref'] = max(sc['sig_ref'], float(math.sqrt(sg_ ** 2 + 3 * tau_ ** 2)) / 1e6)
    def summary(self):
        n = max(self.ns, 1)
        acts = {self.anames[a]: dict(rms_tau=round(float(math.sqrt(self.act[a, 0] / n)), 2), mean_pos_power_w=round(float(self.act[a, 1] / n), 2),
                                     mean_abs_power_w=round(float(self.act[a, 2] / n), 2), peak_tau=round(float(self.act[a, 3]), 1),
                                     peak_w=round(float(self.actw[a]), 2)) for a in range(len(self.anames))}
        return dict(samples=self.ns, t_s=round(self.ns * self.dt, 3), peaks={k: round(float(v), 2) for k, v in self.pk.items()},
                    sections={str(int(z)): {k: round(float(v), 2) for k, v in sc.items()} for z, sc in self.sec.items()}, actuators=acts)

# Section properties (m): 7075-T6 box of the taper at that height (outer 2hx x 2hy, wall WALL_MM), or the two CF tubes above.
WALL_MM = dict(cradle=5.0, taper=3.0)                     # cradle: two cheek plates 5 mm; taper / yoke: closed box wall 3 mm
def section_props(z):
    if z > UPPER_Z:                                          # two CF tubes 45 x 2.25 at y = +-40.6 mm (bending about x uses Steiner)
        D, t, yc = 0.045, 0.00225, 0.0406
        A1 = math.pi / 4 * (D ** 2 - (D - 2 * t) ** 2); I1 = math.pi / 64 * (D ** 4 - (D - 2 * t) ** 4)
        Ix = 2 * (I1 + A1 * yc ** 2); Iy = 2 * I1
        return Ix / (yc + D / 2), Iy / (D / 2), 2 * A1, 2 * (2 * I1) / (D / 2)
    for zt, zb, hx, hy, yc in TAPER:
        if zb <= z <= zt:
            bx, by = 2 * hx / 1000, 2 * hy / 1000
            if zt == TAPER[0][0]:                            # cradle: two cheek plates (thickness tc, depth bx) at y = +-(hy - tc/2)
                tc = WALL_MM['cradle'] / 1000; yc = by / 2 - tc / 2
                Ix = 2 * (bx * tc ** 3 / 12 + bx * tc * yc ** 2); Iy = 2 * (tc * bx ** 3 / 12)
                J = 2 * (bx * tc ** 3 / 3)
                return Ix / (by / 2), Iy / (bx / 2), 2 * bx * tc, J / tc
            t = WALL_MM['taper'] / 1000
            Ix = (bx * by ** 3 - (bx - 2 * t) * (by - 2 * t) ** 3) / 12; Iy = (by * bx ** 3 - (by - 2 * t) * (bx - 2 * t) ** 3) / 12
            Am = (bx - t) * (by - t)
            return Ix / (by / 2), Iy / (bx / 2), bx * by - (bx - 2 * t) * (by - 2 * t), 2 * Am * t   # torsion: Bredt, tau = T / (2 Am t)
    raise ValueError(z)

def battery(out_jsonl, names=None, k=ENV.K_BAT):
    """Six-foot flat strict battery (PR #54 RETUNE_BLITE, practice ROBUST + TUNE, 19) with the envelope and load probes."""
    import six_foot_retune as S
    VAR = S.RETUNE_BLITE
    G = S.setup(k, 0.0, extra=S.EXTRA.get(VAR)); S.install(VAR, G)
    import w3
    P, E = G['P'], G['E']
    i0, t0 = w3.Probe.__init__, w3.Probe.tick
    def ni(self, r):
        i0(self, r); self._env = ENV.EnvProbe(r); self._ld = LoadProbe(r); G['env'] = self._env; G['ld'] = self._ld
        fb = {s: mujoco.mj_name2id(r.m, mujoco.mjtObj.mjOBJ_BODY, s + '_foot') for s in 'LR'}; G['fb'] = fb; G['fy'] = [1e9]
    def nt(self, t):
        self._env.tick(t); self._ld.tick(t); t0(self, t)
    w3.Probe.__init__ = ni; w3.Probe.tick = nt
    HELD = {E.key(p) for _, p in E.HOLD + E.FRESH}
    flat = P.flat_set()
    for _, pv in flat: assert E.key(pv) not in HELD, 'held-out refused'
    e = P.base_entry('L'); S.entry(VAR, e, G)
    rows = []
    for n, pv in flat:
        if names and n not in names: continue
        t1 = time.time()
        res = P.safe_walk('L', e, pv, t_end=3.0 * G['sq'])
        pr = G['env']; m = pr.r.m
        gn = lambda g: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g)
        row = dict(run=n, fell=res['fell'], strict=res['strict'], sp=res['sp'], end_tilt_deg=res['end_tilt_deg'],
                   env_gap_mm=round(1000 * pr.mn, 1) if pr.mn < 1e8 else None,
                   env_pair=[gn(pr.pair[0]), gn(pr.pair[1]), pr.pair[2]] if pr.pair else None,
                   leg_gap_mm=round(1000 * pr.leg_mn, 1) if pr.leg_mn < 1e8 else None, loads=G['ld'].summary(), dt=round(time.time() - t1, 1))
        rows.append(row)
        with open(out_jsonl, 'a') as fh: fh.write(json.dumps(row) + '\n')
    return rows

def selfcheck(root):
    """Own-leg interference (mm) as six_foot_ankle_envelope.selfcheck, with every shank col geom (taper included); lugs vs
    shank structure and lugs vs motors are reported separately."""
    m = mujoco.MjModel.from_xml_path(root + '/clrfull_L/unit1_L.xml'); d = mujoco.MjData(m)
    gid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, n)
    jid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)
    nm = lambda g: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g) or ''
    env = [gid('L_env%d' % i) for i in range(8)]; th = [gid('L_thigh_col0'), gid('L_thigh_struct')]
    lugs, mot, footg = [env[4], env[7]], env[:2], [gid('L_foot_col0')]
    rods = [env[3], env[6]]
    sh = [g for g in range(m.ngeom) if nm(g).startswith('L_shank_col')]
    qk = m.jnt_qposadr[jid('L_knee')]; qp, qr = m.jnt_qposadr[jid('L_ankle_pitch')], m.jnt_qposadr[jid('L_ankle_roll')]
    ft = np.zeros(6); dist = lambda A, B: min(mujoco.mj_geomDistance(m, d, a, b, 0.5, ft) for a in A for b in B)
    out = {}
    for tag, kn, pr, rr in (('full', np.linspace(0, m.jnt_range[jid('L_knee')][1], 28), np.linspace(*m.jnt_range[jid('L_ankle_pitch')], 17), np.linspace(*m.jnt_range[jid('L_ankle_roll')], 9)),
                            ('walk', np.linspace(0, math.radians(70), 15), np.linspace(math.radians(-25), math.radians(25), 11), np.linspace(math.radians(-15), math.radians(15), 7))):
        a = b = b2 = c = e = 1e9
        for q in kn:
            d.qpos[:] = m.qpos0; d.qpos[qk] = q; mujoco.mj_kinematics(m, d); a = min(a, dist(env, th))
        for p in pr:
            for r_ in rr:
                d.qpos[:] = m.qpos0; d.qpos[qp] = p; d.qpos[qr] = r_; mujoco.mj_kinematics(m, d)
                b = min(b, dist(lugs, sh)); b2 = min(b2, dist(lugs, mot)); c = min(c, dist(mot, footg)); e = min(e, dist(rods, sh))
        out[tag] = dict(env_vs_thigh_mm=round(1000 * a, 1), lugs_vs_shank_mm=round(1000 * b, 1), lugs_vs_motors_mm=round(1000 * b2, 1),
                        motors_vs_foot_mm=round(1000 * c, 1), rods_vs_shank_mm=round(1000 * e, 1))
    return out


# ---------------------------------------------------------------- sizing (ESTIMATES; sim peaks are the PR #54 flat practice battery)
SY_7075, SA_CF, E_CF, E_AL = 503e6, 250e6, 70e9, 71.7e9     # 7075-T6 yield (handbook); CF allowable and moduli as the mass budget (ESTIMATE)
ROD_END = dict(pn='Aurora Bearing CW-M10 (female, right-hand M10 x 1.5, 10 mm bore, steel/steel)', ultimate_radial_static_N=22750.0,
               mass_kg=0.080, price_usd=24.39, src='motion.com/products/sku/00148520 (price); roladex.co.uk CW-M10 page (22.75 kN, 80 g)')
ROD = dict(pn='M10 x 1.5 threaded rod, steel class 8.8, 1 m (Grainger 25DL87, approved-vendor M20220.100.1000)', minor_d_mm=8.160,
           stress_area_mm2=58.0, proof_MPa=580.0, kg_per_m=0.4959, price_usd=15.20, src='raptorsupplies.com/pd/approved-vendor/m20220-100-1000')
PIN = dict(pn='shoulder screw 10 mm shoulder x 12 mm, M8 x 1.25, alloy steel (Value Collection 68062249)', price_usd=3.10,
           src='motion.com/products/sku/11757242')

def linkage_sizing(pk, c2c_mm):
    """Rod end, rod and crank checks at the sim peak rod forces (N). Target SF >= 3 (rod end static, rod buckling), >= 2 on yield."""
    out = {}
    for i, nm in enumerate(('pitch', 'roll')):
        Ft, Fc = pk['F_%s_t' % nm[0]], pk['F_%s_c' % nm[0]]; F = max(Ft, Fc)
        L = c2c_mm[i] / 1000.0
        I = math.pi * (ROD['minor_d_mm'] / 1000) ** 4 / 64
        Pcr = math.pi ** 2 * 200e9 * I / L ** 2                  # pinned-pinned over the full centre-to-centre length (conservative)
        out[nm] = dict(peak_tension_N=round(Ft), peak_compression_N=round(Fc), c2c_mm=round(c2c_mm[i], 1),
                       rod_end_SF=round(ROD_END['ultimate_radial_static_N'] / F, 2), rod_tension_SF_proof=round(ROD['stress_area_mm2'] * ROD['proof_MPa'] / Ft, 2),
                       rod_buckling_N=round(Pcr), rod_buckling_SF=round(Pcr / Fc, 2), pin_shear_MPa=round(F / (math.pi * 0.005 ** 2) / 1e6, 1))
    cr = {}
    for i, (nm, b, h) in enumerate((('pitch', 0.012, 0.032), ('roll', 0.010, 0.018))):
        F = max(pk['F_%s_t' % nm[0]], pk['F_%s_c' % nm[0]]); Mh = F * CRANK[i] / 1000.0
        s = Mh / (b * h * h / 6)
        cr[nm] = dict(crank_mm=CRANK[i], arm_at_hub_mm=[b * 1000, h * 1000], hub_moment_Nm=round(Mh, 1), stress_MPa=round(s / 1e6, 1), SF_yield=round(SY_7075 / s, 2))
    out['cranks'] = cr
    return out

def section_table(sec):
    rows = []
    for z in SECTIONS:
        sc = sec[str(int(z))]; sx, sy, A_, J_ = section_props(z)
        lim = SA_CF if z > UPPER_Z else SY_7075
        rows.append(dict(z_mm=z, what='2 CF tubes 45 x 2.25' if z > UPPER_Z else ('7075 cradle, 2 cheeks %.0f mm' % WALL_MM['cradle'] if z >= TAPER[0][1] else '7075 box, wall %.0f mm' % WALL_MM['taper']),
                         peak_Mx_Nm=sc['Mx'], peak_My_Nm=sc['My'], peak_T_Nm=sc['T'], peak_N_N=sc['N'], peak_vm_MPa=sc['sig_ref'],
                         limit_MPa=lim / 1e6, SF=round(lim / 1e6 / sc['sig_ref'], 2)))
    return rows

def deflection_mm(sec):
    """Ankle deflection (mm) of the shank as a cantilever from the knee under the peak section moments (linear between
    sections, upper zone constant at the -160 mm value), sagittal (My) and frontal (Mx), as the budget's 1 % L rule."""
    zs = np.linspace(0, -ANK, 400); out = {}
    for comp in ('My', 'Mx'):
        zz = [0.0] + SECTIONS + [-ANK]; mm_ = [sec['-160'][comp]] + [sec[str(int(z))][comp] for z in SECTIONS] + [sec['-430'][comp]]
        M = np.interp(-zs, [-z for z in zz], mm_)
        EI = []
        for z in zs:
            if z > UPPER_Z:
                D, t, yc = 0.045, 0.00225, 0.0406; I1 = math.pi / 64 * (D ** 4 - (D - 2 * t) ** 4); A1 = math.pi / 4 * (D ** 2 - (D - 2 * t) ** 2)
                EI.append(E_CF * (2 * (I1 + A1 * yc ** 2) if comp == 'Mx' else 2 * I1))
            else:
                sx, sy, A_, J_ = section_props(max(min(z, -170.0), -448.0))
                for zt, zb, hx, hy, yc in TAPER:
                    if zb <= z <= zt: c = (hy if comp == 'Mx' else hx) / 1000
                EI.append(E_AL * (sx if comp == 'Mx' else sy) * c)
        kap = M / np.array(EI)
        out[comp] = round(float(np.trapezoid(kap * (zs + ANK) / 1000, -zs / 1000)) * 1000, 2)
    return out

# ---------------------------------------------------------------- PCM need (ESTIMATE): torso heat vs skin shedding + thermal mass
TORSO = dict(W=0.4741, H=0.5271, D=0.2852)        # small-L L torso 151.3 x 168.2 x 91.0 mm x k (docs/thermal/SKIN_OUTSIDE_MODEL.md)
H_OUT, K_SKIN, T_SKIN, K_SHELL, T_SHELL = 9.0, 0.2, 0.002, 0.2, 0.001   # film (repo central), 2 mm skin k UNSOURCED, 1.0 mm shell
PCM_LH, PCM_MELT, TRIP_C, SESSION_S = 210e3, 36.5, 39.0, 1800.0            # PureTemp 37; SAFETY 6.6 trip and 30 min session
LOSS_W_PER_NM2 = {'RS03': 3 * 0.195 / 2.36 ** 2, 'RS06': 3 * 0.195 / 1.09 ** 2, 'X12-320': 3 * 0.12 / 3.3 ** 2, 'AK80-64': 3 * 0.11 / (48 / 7.0) ** 2}
# RS03: line R 0.39 ohm, Kt 2.36 N.m/A rms; RS06: Kt 1.09, R not published, RS03's 0.39 ohm assumed (ESTIMATE); X12-320: 0.12 ohm, 3.3 N.m/A;
# AK80-64: 0.220 ohm line-to-line (delta), 48 N.m at 7 A rated
def torso_heat(walk_rms, walking=True):
    """W into the torso enclosure. walk_rms: sim RMS torque (N.m) of the torso-mounted actuators (hip yaw, shoulder pitch / roll, neck)."""
    items = [('Jetson Orin Nano Super, capped at the 25 W reference power mode (nvpmodel 25W; firmware/NOTES.md, scan item 3)', 25.0), ('compute supply loss (90 % ESTIMATE)', 2.8),
             ('2x Orion-Tr 48/12-30 no-load (80 mA at 54.6 V each)', 2 * 0.080 * 54.6), ('finger servos idle, 32x STS3215 x 12 V x 0.030 A (Feetech STS3215 datasheet idle current; was 0.05 A ESTIMATE)', 32 * 12 * 0.030),
             ('12 V rail conversion loss at that load (87 %)', 32 * 12 * 0.030 / 0.87 - 32 * 12 * 0.030), ('CAN, IMU, ESP32, safety board, sensors (ESTIMATE)', 5.0),
             ('torso fan NF-A12x25 + audio idle (ESTIMATE)', 2.7), ('actuator driver idle, 8 torso units x 1 W (ESTIMATE)', 8.0)]
    i_pack = (1051.0 if walking else 400.0) / 46.8; r_pack = 13 * 0.016 / 8 + 0.010
    items.append(('pack I2R, %s, %.1f A x %.0f mOhm (P42A DC 16 mOhm, +10 mOhm BMS / bus ESTIMATE)' % ('walking 1,051 W' if walking else 'standing 400 W', i_pack, r_pack * 1000), i_pack ** 2 * r_pack))
    wt = (15.0, 10.0, 5.0) if walking else (8.0, 3.0, 1.0)  # waist pitch / roll / yaw RMS N.m (not in the sim; ESTIMATE)
    items.append(('waist X12-320 / AK80-64 / RS03 copper at %s N.m RMS (ESTIMATE)' % '/'.join('%.0f' % x for x in wt),
                  LOSS_W_PER_NM2['X12-320'] * wt[0] ** 2 + LOSS_W_PER_NM2['AK80-64'] * wt[1] ** 2 + LOSS_W_PER_NM2['RS03'] * wt[2] ** 2))
    base = sum(v for _, v in items)
    arm = {k: LOSS_W_PER_NM2['RS06' if ('shoulder_roll' in k or 'neck' in k) else 'RS03'] * v ** 2 for k, v in walk_rms.items()}
    return dict(items=[(n, round(v, 2)) for n, v in items], base_W=round(base, 1), torso_actuator_copper_W=round(sum(arm.values()), 1),
                torso_actuator_detail={k: round(v, 1) for k, v in arm.items()})

def pcm_need(q, tamb, c_eff=12.5e3):
    """One lump: interior T with heat q (W), UA through the four air faces, effective heat capacity c_eff (J/K, ESTIMATE),
    from a cold start at the room temperature. Trip when the skin's inner face reaches 39 C. PCM (melting at 36.5 C) holds
    the interior at 36.5 C; kg needed to finish the 30 min session without a trip."""
    a = TORSO['W'] * TORSO['H'] + 2 * TORSO['H'] * TORSO['D'] + TORSO['W'] * TORSO['D']
    r_out = 1 / H_OUT + T_SKIN / K_SKIN; r_tot = r_out + T_SHELL / K_SHELL; ua = a / r_tot; f = r_out / r_tot
    t_int_trip = tamb + (TRIP_C - tamb) / f
    t, T, dt, melt_J, trip = 0.0, tamb, 1.0, 0.0, None
    while t < SESSION_S:
        if T >= PCM_MELT and t_int_trip > PCM_MELT:
            melt_J += max(q - ua * (PCM_MELT - tamb), 0.0) * dt; T = PCM_MELT if q > ua * (PCM_MELT - tamb) else T + (q - ua * (T - tamb)) / c_eff * dt
        else:
            T += (q - ua * (T - tamb)) / c_eff * dt
        if trip is None and T >= t_int_trip: trip = t
        t += dt
    # without PCM:
    t, T, trip0 = 0.0, tamb, None
    while t < 4 * 3600:
        T += (q - ua * (T - tamb)) / c_eff * dt; t += dt
        if T >= t_int_trip: trip0 = t; break
    return dict(room_C=tamb, q_W=round(q, 1), area_m2=round(a, 3), UA_W_per_K=round(ua, 2), steady_interior_C=round(tamb + q / ua, 1),
                minutes_to_trip_no_pcm=None if trip0 is None else round(trip0 / 60, 1),
                pcm_kg_for_30_min=0.0 if (trip0 is None or trip0 >= SESSION_S) else (round(melt_J / PCM_LH, 2) if t_int_trip > PCM_MELT else None))

if __name__ == '__main__':
    if sys.argv[1] == 'build':
        print(json.dumps(build(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else 'taper')))
    elif sys.argv[1] == 'battery':
        battery(sys.argv[2], sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] else None)
    elif sys.argv[1] == 'selfcheck':
        print(json.dumps(selfcheck(sys.argv[2])))
