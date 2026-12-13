"""Six-foot L heel extension study (Jade, 2026-12-12; Craig approved at 6:54 PM PT: lengthen the six-foot L heel 30-50 mm so it can walk uphill).
MuJoCo sim ESTIMATES. PRACTICE SETS ONLY (eval_sets8 ROBUST + TUNE, the 19 flat runs of six_foot_retune); held-out sets are refused (asserted).
Opt-in: nothing here changes a default of any existing size, model or controller.

Why: the surface pass found uphill 2 / 3 / 5 deg walking 0/5 (backward fall about 1 s in; standing holds), the heel plate reaches only
55.6 mm behind the ankle (about 3 deg of lean at about 1 m CoM height). This module builds the PR #65 98.37 kg model with the heel of both feet
longer by d mm (rear edge only: toe, ankle position, everything else unchanged) and runs the same practice batteries.

Geometry (foot frame, x forward, ankle origin): rear edge of the foot plate (foot_col0, foot_struct), the heel pad (heelpad_m0), the heel_bottom
and heelmid sole boxes move back by d with their front edges kept (as sim/mujoco/heel_study.py did for the small L); the rolling heel cylinder and the
lug / envelope ghosts are unchanged (the heel lug is at x = -120 mm, 64 mm behind the old plate edge, so the plate stays in front of it up to d = 64 mm).
Mass (ESTIMATE, same basis as docs/overview/FULLSIZE_MASS_BUDGET.md): foot frame (7075 plate + CF sole + cross block) 1.100 kg over the 221.1 x 195.6 mm plan
= 25.43 kg/m2 on the added plan area; covers on the added surface (top, bottom, both sides): shell 1.25 mm x 1.27 g/cc + skin 2 mm x 1.07 g/cc = 3.73 kg/m2;
+6 % fasteners. Both feet. Added as point masses with the full inertia tensor (parallel axis) as six_foot_mass92.apply_mass.
Usage: python3 six_foot_heel_ext.py build SRC_ROOT OUT_ROOT D_MM
       python3 six_foot_heel_ext.py geom MODEL_ROOT                       (stance contact reach + own-leg sweep of the heel plate)
       python3 six_foot_heel_ext.py run OUT_JSONL CONDS_JSON [NAMES]      (env: SIX_FOOT_MODELS, MASS, RHO, VAROVR; conds as the surface pass: tag, floor, ramp, stand)"""
import sys, os, json, math, time, copy, traceback
import numpy as np
import mujoco
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

FAST = 1.06
FRAME_KG, PLAN_X, PLAN_Y = 1.100, 0.2211, 0.1956            # budget foot frame line; plate envelope 221.1 (x -55.6..165.5) x 195.6 mm
AREAL_FRAME = FRAME_KG / (PLAN_X * PLAN_Y)                   # 25.43 kg/m2
COVER_AREAL = 1.25e-3 * 1270.0 + 2.0e-3 * 1070.0             # shell 1.25 mm PETG-class + skin 2 mm Dragon Skin 10, kg/m2
FOOT_H = 0.0867                                              # plate depth (CAD bbox z)
REAR_X = -0.0556                                             # plate rear edge, foot frame
GROW = ('foot_col0', 'foot_struct', 'heelpad_m0', 'sole_heel_bottom', 'sole_heelmid')

def mass_per_foot(d_mm):
    d = d_mm / 1000.0
    frame = AREAL_FRAME * PLAN_Y * d
    cover = COVER_AREAL * (2 * PLAN_Y + 2 * FOOT_H) * d
    return dict(frame_kg=frame * FAST, cover_kg=cover * FAST, total_kg=(frame + cover) * FAST)

def build(src, out, d_mm):
    from six_foot_mass92 import apply_mass
    os.makedirs(out + '/clrfull_L', exist_ok=True)
    spec = mujoco.MjSpec.from_file(src + '/clrfull_L/unit1_L.xml')
    meta = json.load(open(src + '/clrfull_L/unit1_L.meta.json'))
    m_before = float(sum(spec.compile().body_mass)); d = d_mm / 1000.0
    ms = mass_per_foot(d_mm); info = {}
    for s in 'LR':
        for nm in GROW:
            g = spec.geom('%s_%s' % (s, nm))
            if d:
                g.size[0] += d / 2.0; g.pos[0] -= d / 2.0
        x0, x1 = REAR_X - d, -0.030                     # heel zone ghost (behind the 56 mm yoke back face): probe geometry only, no contact, no mass
        b = spec.body(s + '_foot'); hz = b.add_geom(name=s + '_heel_zone', type=mujoco.mjtGeom.mjGEOM_BOX, size=[(x1 - x0) / 2, PLAN_Y / 2, 0.0483], pos=[(x0 + x1) / 2, 0.0, -0.0443])
        hz.contype = 0; hz.conaffinity = 0; hz.group = 4; hz.mass = 0.0; hz.density = 0.0
        if d:
            xc = REAR_X - d / 2.0
            apply_mass(spec.body(s + '_foot'), [(ms['frame_kg'], (xc, 0.0, -0.075)), (ms['cover_kg'], (xc, 0.0, -0.045))])
    m = spec.compile(); mt = float(sum(m.body_mass))
    meta.setdefault('six_foot_L', {})['heel_ext'] = dict(d_mm=d_mm, per_foot=ms, both_feet_kg=round(2 * ms['total_kg'], 4), total_kg=mt, basis=__doc__.split('Mass (ESTIMATE')[1].split('Usage')[0])
    meta['total_mass_kg_input'] = mt
    open(out + '/clrfull_L/unit1_L.xml', 'w').write(spec.to_xml())
    json.dump(meta, open(out + '/clrfull_L/unit1_L.meta.json', 'w'), indent=1)
    return dict(out=out, d_mm=d_mm, before_kg=round(m_before, 4), total_kg=round(mt, 4), delta_kg=round(mt - m_before, 4), per_foot_kg={k: round(v, 4) for k, v in ms.items()})

def geom(root):
    """Stance contact reach of the left foot and an own-leg sweep (ankle pitch x roll over its range): heel zone (rear of the plate, behind the yoke) vs shank col geoms, motor / rod / lug envelopes."""
    m = mujoco.MjModel.from_xml_path(root + '/clrfull_L/unit1_L.xml'); d = mujoco.MjData(m)
    gid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, n)
    jid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)
    nm = lambda g: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g) or ''
    plate = [gid('L_heel_zone')]
    sh = [g for g in range(m.ngeom) if nm(g).startswith('L_shank_col')]
    env = {k: gid('L_env%d' % i) for k, i in (('pitch_motor', 0), ('roll_motor', 1), ('pitch_rod', 3), ('pitch_lug', 4), ('roll_rod', 6), ('roll_lug', 7))}
    qp, qr = m.jnt_qposadr[jid('L_ankle_pitch')], m.jnt_qposadr[jid('L_ankle_roll')]
    ft = np.zeros(6); dist = lambda A, B: min(mujoco.mj_geomDistance(m, d, a, b, 0.5, ft) for a in A for b in B)
    out = dict(plate_rear_mm=round(-1000 * (m.geom_pos[plate[0]][0] - m.geom_size[plate[0]][0]), 1),
               ankle_pitch_range_deg=[round(math.degrees(x), 1) for x in m.jnt_range[jid('L_ankle_pitch')]],
               ankle_roll_range_deg=[round(math.degrees(x), 1) for x in m.jnt_range[jid('L_ankle_roll')]])
    for tag, pr, rr in (('full', np.linspace(*m.jnt_range[jid('L_ankle_pitch')], 17), np.linspace(*m.jnt_range[jid('L_ankle_roll')], 9)),
                        ('walk', np.linspace(math.radians(-25), math.radians(25), 11), np.linspace(math.radians(-15), math.radians(15), 7))):
        best = {'shank': 1e9, **{k: 1e9 for k in env}}
        for p in pr:
            for r_ in rr:
                d.qpos[:] = m.qpos0; d.qpos[qp] = p; d.qpos[qr] = r_; mujoco.mj_kinematics(m, d)
                best['shank'] = min(best['shank'], dist(plate, sh))
                for k, g in env.items(): best[k] = min(best[k], dist(plate, [g]))
        out[tag] = {'plate_vs_' + k + '_mm': round(1000 * v, 1) for k, v in best.items()}
    return out

def run(out, conds, names=None):
    """Surface-pass method (sim/mujoco ESTIMATES): per practice run a 3 s x sqrt(k) stand and a walk; slope conds tilt gravity over 'ramp' s while standing
    (floor [['grav2',[deg,0]]], deg > 0 uphill). Extra probes: ankle envelope / leg gaps (EnvProbe) and the heel plate vs the other leg and vs its own shank."""
    os.environ['SIX_FOOT_MASS_KG'] = os.environ.get('MASS', '98.3743'); os.environ['SIX_FOOT_RHO'] = os.environ.get('RHO', '0.1565224')
    import six_foot_ankle_envelope as ENV
    import six_foot_retune as S
    VAR = os.environ.get('VAROVR', S.RETUNE_C100)
    G = S.setup(ENV.K_BAT, 0.0, extra=S.EXTRA.get(VAR)); S.install(VAR, G)
    P, E = G['P'], G['E']
    HELD = {E.key(p) for _, p in E.HOLD + E.FRESH}
    flat = P.flat_set()
    for _, pv in flat: assert E.key(pv) not in HELD, 'held-out refused'
    RAMP = [0.0]
    _af = P.apply_floor
    def af(r, floor):
        _af(r, floor)
        if RAMP[0] > 0:
            r._g1 = r.m.opt.gravity.copy(); r.m.opt.gravity[:] = [0, 0, -9.80665]; mujoco.mj_forward(r.m, r.d)
    P.apply_floor = af
    import dcm_walk as DW
    _run = DW.Walker.run
    def run2(self, steps, *a, **kw):
        r = self.r
        if RAMP[0] > 0 and hasattr(r, '_g1'):
            g0 = np.array([0, 0, -9.80665]); g1 = r._g1; T = RAMP[0]; ot = kw.get('on_tick')
            def tk(t):
                f = min(1.0, max(0.0, t / T)); r.m.opt.gravity[:] = g0 + (g1 - g0) * f
                if ot: ot(t)
            kw['on_tick'] = tk
        return _run(self, steps, *a, **kw)
    DW.Walker.run = run2
    import stack, w3
    INST = []
    class HeelProbe:
        def __init__(self, r):
            m = r.m; self.r = r; self.ft = np.zeros(6); self.n = 0; self.up = True; self.z0 = float(r.d.qpos[2])
            nm = lambda g: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g) or ''
            bn = lambda g: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, m.geom_bodyid[g]) or ''
            self.plate = {s: [g for g in range(m.ngeom) if nm(g) == s + '_heel_zone'] for s in 'LR'}
            self.other = {s: [g for g in range(m.ngeom) if bn(g).startswith(o + '_') and any(k in bn(g) for k in ('thigh', 'shank', 'ankle', 'foot', 'toe'))] for s, o in (('L', 'R'), ('R', 'L'))}
            self.own = {s: [g for g in range(m.ngeom) if nm(g).startswith(s + '_shank_col') or nm(g) in (s + '_env0', s + '_env1', s + '_env3', s + '_env6')] for s in 'LR'}
            self.mn_other = 1e9; self.mn_own = 1e9; self.slip = 0.0; self.slip_t = None; self.lean = []; self.t = []
        def tick(self, t):
            self.n += 1; r = self.r; m, d = r.m, r.d
            z = d.xmat[1].reshape(3, 3)[:, 2]; self.t.append(t); self.lean.append((float(z[0]), float(z[1])))
            if self.n % 4 or not self.up: return
            if d.qpos[2] < 0.85 * self.z0 or z[2] < math.cos(math.radians(30)): self.up = False; return
            for s in 'LR':
                for a in self.plate[s]:
                    for b in self.other[s]: self.mn_other = min(self.mn_other, mujoco.mj_geomDistance(m, d, a, b, 0.5, self.ft))
                    for b in self.own[s]: self.mn_own = min(self.mn_own, mujoco.mj_geomDistance(m, d, a, b, 0.5, self.ft))
    _oi, _ot = w3.Probe.__init__, w3.Probe.tick
    def ni(self, r):
        _oi(self, r); INST.append(self); self._env = ENV.EnvProbe(r); self._hp = HeelProbe(r)
    def nt(self, t):
        _ot(self, t); self._env.tick(t); self._hp.tick(t)
    w3.Probe.__init__ = ni; w3.Probe.tick = nt
    def diag(pr):
        hp = pr._hp; L = np.array(hp.lean); t = np.array(hp.t)
        o = dict(heel_vs_other_leg_mm=round(1000 * hp.mn_other, 1) if hp.mn_other < 1e8 else None, heel_vs_own_shank_mm=round(1000 * hp.mn_own, 1) if hp.mn_own < 1e8 else None,
                 env_gap_mm=round(1000 * pr._env.mn, 1) if pr._env.mn < 1e8 else None, leg_gap_mm=round(1000 * pr._env.leg_mn, 1) if pr._env.leg_mn < 1e8 else None)
        if len(L):
            tilt = np.degrees(np.arcsin(np.clip(np.hypot(L[:, 0], L[:, 1]), 0, 1)))
            if (tilt > 15).any():
                i = int(np.argmax(tilt > 15)); o['t15'] = round(float(t[i]), 2)
                o['lean_dir'] = 'forward' if abs(L[i, 0]) > abs(L[i, 1]) and L[i, 0] > 0 else 'backward' if abs(L[i, 0]) > abs(L[i, 1]) else 'left' if L[i, 1] > 0 else 'right'
        return o
    def stand(e, pv, floor, t_end):
        e = copy.deepcopy(e); r, W = P.build('L', e, pv, floor); tilts = []
        log, fell = W.run([], t_start=e['p'].get('tstart', 0.4), t_end=t_end, on_tick=lambda t: tilts.append(float(r.tilt_deg())))
        fell = bool(fell) or stack.lost_support(r, log)
        et = round(float(np.mean(tilts[-20:])) if tilts else 99.0, 1)
        return dict(fell=fell, end_tilt_deg=et, max_tilt=round(max(tilts) if tilts else 99.0, 1), strict=bool((not fell) and et <= 10.0))
    base = P.base_entry('L'); S.entry(VAR, base, G)
    for c in conds:
        RAMP[0] = c.get('ramp', 0.0); e = copy.deepcopy(base)
        for k, x in c.get('P', {}).items(): e['p'][k] = tuple(x) if isinstance(x, list) else x
        fl = c.get('floor') or None
        if fl: fl = [(a, tuple(b) if isinstance(b, list) else b) for a, b in fl]
        for n, pv in flat:
            if names and n not in names: continue
            row = dict(tag=c['tag'], run=n, models=os.environ.get('SIX_FOOT_MODELS'))
            if c.get('stand', True):
                t1 = time.time()
                try: row['stand'] = stand(e, pv, fl, 3.0 * G['sq'])
                except Exception: row['stand'] = dict(fell=True, strict=False, err=traceback.format_exc()[-400:])
                row['stand']['dt'] = round(time.time() - t1, 1)
            INST.clear(); t1 = time.time()
            res = P.safe_walk('L', e, pv, floor=fl, t_end=3.0 * G['sq'])
            row['walk'] = {k: res.get(k) for k in ('fell', 'strict', 'sp', 'v_plan', 'clear_mm', 'end_tilt_deg', 'sat_pct', 'err')}
            row['walk']['dt'] = round(time.time() - t1, 1)
            if INST: row['walk']['diag'] = diag(INST[-1])
            INST.clear()
            print(json.dumps(row), flush=True)
            with open(out, 'a') as fh: fh.write(json.dumps(row) + '\n')

if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'build': print(json.dumps(build(sys.argv[2], sys.argv[3], float(sys.argv[4])), indent=1))
    elif c == 'geom': print(json.dumps(geom(sys.argv[2]), indent=1))
    elif c == 'run': run(sys.argv[2], json.loads(sys.argv[3]), set(sys.argv[4].split(',')) if len(sys.argv) > 4 and sys.argv[4] != 'all' else None)
