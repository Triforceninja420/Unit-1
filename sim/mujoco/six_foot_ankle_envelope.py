"""Six-foot L (1830 mm) ankle clearance, scenario C ankle actuators (Jade, 2026-12-12; Craig's standing auto-pick rule, 5:58 AM PT).
MuJoCo sim ESTIMATES. PRACTICE SETS ONLY (eval_sets8 ROBUST + TUNE, the 19 flat runs of six_foot_retune); held-out sets are refused.
Opt-in: nothing here changes a default of any existing size, model or controller.

Why: the 133.7 mm walking overlap was measured on the 628.5 kg similarity model with the RSU envelope (the small-L J6248P cradles
x k). The B-lite / scenario C models carry no ankle envelope. This module adds one at real part sizes (not scaled):
  ankle pitch MyActuator RMD-X15-450, 166 x 69 mm (reseller datasheet, 3.5 kg); ankle roll CubeMars AK80-64, 98 x 61.9 mm
  (CubeMars spec table, 0.85 kg); +3 mm margin on each, as rsu_ankle; two cranks (60 mm), two rods and two heel/ankle lugs
  (rod + rod-end envelope radius 10 mm, lug radius 16 mm: ESTIMATES). All shapes are massless and contact-free (group 4),
  so the walking dynamics are the light-frame model's: its shank body already carries the proximal actuators (shank COM
  229 mm below the knee) and the 0.400 kg linkage line of docs/overview/FULLSIZE_MASS_BUDGET.md.
Clearance rule: 20 mm x k = 62.67 mm between any ankle-envelope shape and the other leg (its struct / col / sole / stage
geoms, as w3.leg_geoms, plus the other leg's envelope), minimum over every 4th tick while upright.

Layouts (shank frame of the left leg, mm, knee at z = 0, ankle at z = -448.1, -y = medial; the right leg is the mirror):
  base_lo_med  motors bolted to the inner (medial) face of the lower shank, symmetric heel lugs +-45 mm (the ankle-adjacent default)
  inline_sym   X15-450 inline in the shank 260 mm below the knee, AK80-64 on the outer (lateral) face 230 mm below the knee,
               symmetric heel lugs +-45 mm
  hi_in_l25    both motors inline high in the shank, heel lugs +-25 mm (used with the stance-widening runs, dhw)
  pick         inline_sym motors; pitch rod lug 120 mm behind the ankle, 25 mm lateral of centre; roll rod lug on the outer
               side of the ankle (x 0, 90 mm lateral): nothing of the envelope sits medial of the foot centre line by more
               than the inline X15-450 half width (37.5 mm with margin)
Usage: python3 six_foot_ankle_envelope.py build SRC_ROOT OUT_ROOT LAYOUT [DHW_MM]   (SRC_ROOT '-' = sim/mujoco/models/six_foot_L_scenarioC)
       python3 six_foot_ankle_envelope.py battery OUT_JSONL          (env: SIX_FOOT_MODELS, SIX_FOOT_MASS_KG, SIX_FOOT_RHO)
       python3 six_foot_ankle_envelope.py selfcheck MODEL_ROOT
DHW_MM widens the hip joint spacing by DHW_MM per side (design stance widening)."""
import sys, os, json, math, time
import numpy as np
import mujoco
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCENARIO_C_ROOT = os.path.join(HERE, 'models', 'six_foot_L_scenarioC')   # repo copy of the scenario C 98.74 kg light-frame root (was a workspace folder; decoupling D4)

XP = dict(R=166 / 2 + 3, H=69 / 2 + 3)       # RMD-X15-450 envelope, mm
XR = dict(R=98 / 2 + 3, H=61.9 / 2 + 3)      # AK80-64 envelope, mm
ROD_R, LUG_R, CRANK = 10.0, 16.0, 60.0       # ESTIMATES, mm
SH_HW, ANK = 63.1, 448.1                     # model shank half width, knee-ankle, mm
K_BAT = 3.1335616438                         # k as written by the six-foot battery runs (PR #54 / #56 / #57)
CLR_MM = 20.0 * 1830.0 / 584.0               # 62.67 mm

def _side(M, s): return s * (SH_HW + M['H'])
_ZP_LO = -ANK + XP['R'] + 30; _ZR_LO = _ZP_LO + XP['R'] + XR['R'] + 10
_ZP_HI = -40 - XP['R']; _ZR_HI = _ZP_HI - XP['R'] - XR['R'] - 10
SYM = [(-70.0, -45.0, 10.0), (-70.0, 45.0, 10.0)]
LAYOUTS = {
    'base_lo_med': dict(motors=[(XP, 0, _side(XP, -1), _ZP_LO), (XR, 0, _side(XR, -1), _ZR_LO)], lugs=SYM),
    'inline_sym': dict(motors=[(XP, -20, 0, -260), (XR, -20, _side(XR, 1), -230)], lugs=SYM),
    'hi_in_l25': dict(motors=[(XP, -20, 0, _ZP_HI), (XR, -20, 0, _ZR_HI)], lugs=[(-70.0, -25.0, 10.0), (-70.0, 25.0, 10.0)]),
    'pick': dict(motors=[(XP, -20, 0, -260), (XR, -20, _side(XR, 1), -230)], lugs=[(-120.0, 25.0, 10.0), (0.0, 90.0, 10.0)]),
}

def _cap(g, a, b, r):
    a, b = np.array(a, float) / 1000, np.array(b, float) / 1000; v = b - a; L = float(np.linalg.norm(v))
    q = np.zeros(4); mujoco.mju_quatZ2Vec(q, v / L)
    g.type = mujoco.mjtGeom.mjGEOM_CAPSULE; g.pos = 0.5 * (a + b); g.quat = q; g.size = [r / 1000, 0.5 * L, 0]
def _ghost(g):
    g.contype = 0; g.conaffinity = 0; g.mass = 0.0; g.density = 0.0; g.group = 4

def build(src, out, layout, dhw_mm=0.0):
    """Copy SRC/clrfull_L (a light-frame root; None or '-' = SCENARIO_C_ROOT) to OUT/clrfull_L with the ankle envelope of LAYOUT (geoms <side>_env0..7)."""
    if src in (None, '-'): src = SCENARIO_C_ROOT
    L = LAYOUTS[layout]
    os.makedirs(out + '/clrfull_L', exist_ok=True)
    spec = mujoco.MjSpec.from_file(src + '/clrfull_L/unit1_L.xml')
    meta = json.load(open(src + '/clrfull_L/unit1_L.meta.json'))
    for s in 'LR':
        sg = 1.0 if s == 'L' else -1.0
        if dhw_mm:
            hb = spec.body(f'{s}_hip_yaw'); p = np.array(hb.pos, float); p[1] += sg * dhw_mm / 1000; hb.pos = p
        sh, ft = spec.body(f'{s}_shank'), spec.body(f'{s}_foot'); i = 0
        for M, x, y, z in L['motors']:
            g = sh.add_geom(); g.name = f'{s}_env{i}'; i += 1; _ghost(g)
            g.type = mujoco.mjtGeom.mjGEOM_CYLINDER; g.pos = [x / 1000, sg * y / 1000, z / 1000]
            g.quat = [0.70710678, 0.70710678, 0, 0]; g.size = [M['R'] / 1000, M['H'] / 1000, 0]
        for (M, x, y, z), (lx, ly, lz) in zip(L['motors'], L['lugs']):
            pin = (x - CRANK, y, z)
            g = sh.add_geom(); g.name = f'{s}_env{i}'; i += 1; _ghost(g); _cap(g, (x, sg * y, z), (pin[0], sg * y, z), ROD_R)
            g = sh.add_geom(); g.name = f'{s}_env{i}'; i += 1; _ghost(g); _cap(g, (pin[0], sg * y, z), (lx, sg * ly, -ANK + lz), ROD_R)
            g = ft.add_geom(); g.name = f'{s}_env{i}'; i += 1; _ghost(g)
            g.type = mujoco.mjtGeom.mjGEOM_SPHERE; g.pos = [lx / 1000, sg * ly / 1000, lz / 1000]; g.size = [LUG_R / 1000, 0, 0]
    if dhw_mm:
        meta['hip_width_mm'] = meta['hip_width_mm'] + 2 * dhw_mm
    meta.setdefault('six_foot_L', {})['ankle_envelope'] = dict(layout=layout, stance_widen_mm_per_side=dhw_mm,
        parts='X15-450 166x69 mm, AK80-64 98x61.9 mm (+3 mm); cranks, rods, lugs ESTIMATE; massless, contact-free')
    spec.compile()
    open(out + '/clrfull_L/unit1_L.xml', 'w').write(spec.to_xml())
    json.dump(meta, open(out + '/clrfull_L/unit1_L.meta.json', 'w'), indent=1)
    return out

class EnvProbe:
    """Minimum distance, every 4th tick while upright: ankle envelope vs the other leg (+ its envelope); bare leg-to-leg too."""
    def __init__(self, r):
        import w3
        m = r.m; self.r = r
        nm = lambda g: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g) or ''
        self.leg = {s: w3.leg_geoms(m, s) for s in 'LR'}
        self.env = {s: [g for g in range(m.ngeom) if nm(g).startswith(s + '_env')] for s in 'LR'}
        self.mn = 1e9; self.pair = None; self.leg_mn = 1e9; self.n = 0; self.up = True
        self.z0 = float(r.d.qpos[2]); self.ft = np.zeros(6)
    def tick(self, t):
        self.n += 1
        if self.n % 4 or not self.up: return
        m, d = self.r.m, self.r.d
        if d.qpos[2] < 0.85 * self.z0 or d.xmat[1].reshape(3, 3)[2, 2] < math.cos(math.radians(30)):
            self.up = False; return
        for g1 in self.leg['L']:
            for g2 in self.leg['R']:
                self.leg_mn = min(self.leg_mn, mujoco.mj_geomDistance(m, d, g1, g2, 0.5, self.ft))
        for s, o in (('L', 'R'), ('R', 'L')):
            for g1 in self.env[s]:
                for g2 in self.env[o] + self.leg[o]:
                    dd = mujoco.mj_geomDistance(m, d, g1, g2, 0.5, self.ft)
                    if dd < self.mn: self.mn = dd; self.pair = (g1, g2, round(float(t), 2))

def battery(out_jsonl, names=None, k=K_BAT):
    """The six-foot flat strict battery (PR #54 RETUNE_BLITE gains, practice ROBUST + TUNE, 19) plus the envelope probe."""
    import six_foot_retune as S
    VAR = S.RETUNE_BLITE
    G = S.setup(k, 0.0, extra=S.EXTRA.get(VAR)); S.install(VAR, G)
    import w3
    P, E = G['P'], G['E']
    i0, t0 = w3.Probe.__init__, w3.Probe.tick
    def ni(self, r): i0(self, r); self._env = EnvProbe(r); G['env'] = self._env
    def nt(self, t): self._env.tick(t); t0(self, t)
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
                   leg_gap_mm=round(1000 * pr.leg_mn, 1) if pr.leg_mn < 1e8 else None, dt=round(time.time() - t1, 1))
        rows.append(row)
        with open(out_jsonl, 'a') as fh: fh.write(json.dumps(row) + '\n')
    return rows

def selfcheck(root):
    """Own-leg interference of the envelope (mm): vs the thigh structure over knee 0-135 deg (walking 0-70), heel lugs vs the
    shank tube and motors and motors vs the foot over the model ankle range (walking: pitch +-25, roll +-15 deg)."""
    m = mujoco.MjModel.from_xml_path(root + '/clrfull_L/unit1_L.xml'); d = mujoco.MjData(m)
    gid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, n)
    jid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)
    env = [gid('L_env%d' % i) for i in range(8)]; th = [gid('L_thigh_col0'), gid('L_thigh_struct')]
    lugs, mot, sh, footg = [env[4], env[7]], env[:2], [gid('L_shank_col0')], [gid('L_foot_col0')]
    qk = m.jnt_qposadr[jid('L_knee')]; qp, qr = m.jnt_qposadr[jid('L_ankle_pitch')], m.jnt_qposadr[jid('L_ankle_roll')]
    ft = np.zeros(6); dist = lambda A, B: min(mujoco.mj_geomDistance(m, d, a, b, 0.5, ft) for a in A for b in B)
    out = {}
    for tag, kn, pr, rr in (('full', np.linspace(0, m.jnt_range[jid('L_knee')][1], 28), np.linspace(*m.jnt_range[jid('L_ankle_pitch')], 17), np.linspace(*m.jnt_range[jid('L_ankle_roll')], 9)),
                            ('walk', np.linspace(0, math.radians(70), 15), np.linspace(math.radians(-25), math.radians(25), 11), np.linspace(math.radians(-15), math.radians(15), 7))):
        a = b = c = 1e9
        for q in kn:
            d.qpos[:] = m.qpos0; d.qpos[qk] = q; mujoco.mj_kinematics(m, d); a = min(a, dist(env, th))
        for p in pr:
            for r_ in rr:
                d.qpos[:] = m.qpos0; d.qpos[qp] = p; d.qpos[qr] = r_; mujoco.mj_kinematics(m, d)
                b = min(b, dist(lugs, sh + mot)); c = min(c, dist(mot, footg))
        out[tag] = dict(env_vs_thigh_mm=round(1000 * a, 1), lugs_vs_shank_motors_mm=round(1000 * b, 1), motors_vs_foot_mm=round(1000 * c, 1))
    return out

if __name__ == '__main__':
    if sys.argv[1] == 'build':
        print(build(sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]) if len(sys.argv) > 5 else 0.0))
    elif sys.argv[1] == 'battery':
        battery(sys.argv[2], sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] else None)
    elif sys.argv[1] == 'selfcheck':
        print(json.dumps(selfcheck(sys.argv[2])))

