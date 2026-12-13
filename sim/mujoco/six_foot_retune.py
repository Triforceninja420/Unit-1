"""Six-foot L (1830 mm, k = 1830/584) walking-controller re-tune, proportional motors (Jade, 2026-12-12; Craig 5:22-5:23 AM PT).
MuJoCo sim ESTIMATES. PRACTICE SETS ONLY (eval_sets8 ROBUST + TUNE); held-out sets are refused. Opt-in: nothing here changes
a default of any existing size, model or controller; every change is a wrapper installed by setup() in this process only.

Model ('build'): the small-L clrfull model scaled by dynamic similarity (lengths x k, mass x k^3, inertia x k^5, hinge
stiffness x k^4, damping x k^4.5, armature x k^5, frictionloss x k^4, contact / limit solref time x sqrt(k)); proportional
motors: every drawn small-L motor x k^4 torque, / sqrt(k) speed; servo kp x k^4, kv x k^4.5. Plus a massless, contact-free
copy of the RSU ankle envelope (rsu_ankle.clearance_shapes, x k), used only to measure the RSU leg-to-leg gap.
Mass 628.5 kg is the k^3 artifact (Craig 5:52 AM PT: target 80-100 kg). Mass-parameterized: SIX_FOOT_MASS_KG (push / gait mass)
and SIX_FOOT_RHO (= M_new / 628.5 kg; thigh spring x rho) retarget it to a light-frame model root (servo kp / kv and passive
joint terms already x rho in that model; B-lite 97.15 kg from the mass-budget job, PR #48, torque cap at ref stall x rho).

Controller re-tune tokens (VAR joined by '+'):
  sim1     the gain mismatch: rad/m gains (stab_k_ank, stab_k_hip, k_ank_roll) / k, 1/s gain k_xi / sqrt(k), default
           filter times (tau_v, stab_tau) x sqrt(k); the base entry scales lengths x k and times x sqrt(k)
  settle   settle time x sqrt(k)
  cal      standstill IMU calibration: gyro zero-rate and IMU-tilt-vs-encoder-kinematic offsets estimated in a stand before
           the walk and subtracted (the 1.5 deg tilt bias and 0.01 rad/s gyro bias drove the slow post-stop tip)
  P:key=v  a walk parameter in small-L units (scaled by the same rules); the pick is RETUNE6
  kpleg=F / kvleg=F / kpar=F  leg servo kp / kv (and ankle-roll kp) multipliers over the rho-scaled gains
  kpg_<group>=F / kvr=R  per-joint-group kp x F, kv x F x R (default R 1.5), on top of kpleg: per-joint sizing to the
           B-lite load (torso 35-38 % of mass vs 48 %, heavier legs). B-lite RETUNE_BLITE, net over rho scaling: kp x4 and
           kv x6 on hip yaw / knee / ankles, hip roll kp x2.6 / kv x3.9, hip pitch kp x2 / kv x3; swing-leg inverse
           dynamics feed-forward 0.5 (model-based, so it follows the real leg masses); trunk-roll posture 0.8
  wfloor=F lateral step-width floor (F x stance width) for the RSU ankle clip; bulge=B swing-foot lateral path (exploratory)
Usage: python3 six_foot_retune.py build OUTDIR [K] | battery TAG K VAR OUTJSONL
Env: PASS8_MODELS (small clrfull models; default the repo copy sim/mujoco/models/small_L_pass8), SIX_FOOT_MODELS / SMALL_L_MODELS (built or light-frame model roots),
SIX_FOOT_MASS_KG, SIX_FOOT_RHO (light frame; unset = the 628.5 kg similar model)."""
import sys, os, json, time, copy, math
import numpy as np
import mujoco
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SMALL_L_ROOT = os.path.join(HERE, 'models', 'small_L_pass8')   # repo copy of the small-L pass-8 clrfull model root (was /workspace/walkctl/models8; decoupling D3)

# ---- snapshot of the walk pass-9 harness (sim/mujoco/walk_pass9.py, Jade 03:12 PT Dec 12, not on main): loaded as a module ----
_P9_SRC = r'''"""Walk pass 9 harness (Jade, Dec 12 2026; MuJoCo sim ESTIMATES). PRACTICE / TUNING SETS ONLY.

Runs the pass-8 A walk picks (L: the round-5 L re-tune), the pass-8 HD turn and the stair practice split, with the
opt-in pass-9 options of this module. No held-out set can be selected: only eval_sets8 ROBUST + TUNE, FLOOR_TUNE,
slope_episodes(2.0) / (1.0, seed=909), practice pushes, and stair_test.PRACTICE are reachable from here.
"""
import sys, os, json, copy, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('HONEST', '1')
import numpy as np
import walk8  # noqa: blind inverse dynamics on slopes, as pass 8
import w3, w4, feas8, stack, gait4 as G4, dcm_walk as DW
import eval_sets8 as E

SZ = ['S', 'HD-S', 'M', 'HD-M', 'L', 'HD']
MASS = {"S": 15.52, "HD-S": 17.57, "M": 17.64, "HD-M": 20.45, "L": 20.43, "HD": 21.84}
PK = json.load(open(os.path.join(HERE, 'results', 'walk_mode_pass8_results.json')))['picks']
LRET = json.load(open(os.path.join(HERE, 'results', 'l_retune_picks.json')))

def base_entry(size, l_round5=True):
    C = PK['walk'][size]['A']
    e = dict(g=dict(C['g']), p=dict(C['p']), kneeT=C['kneeT'])
    if size == 'L' and l_round5:
        R = LRET['L']
        e['g'].update({k: v for k, v in R['g'].items()})
        e['p'].update(copy.deepcopy(R['p']))
        e['kneeT'] = R.get('kneeT', e['kneeT'])
    return e

def strict(res):
    clr = res.get('clear_mm')
    return bool((not res['fell']) and clr is not None and clr >= 20.0 and res['end_tilt_deg'] <= 10.0)

def flat_set():
    return [(n, pv) for n, pv in E.ROBUST + E.TUNE]

def slope2_set():
    return E.slope_episodes(2.0)

def apply_floor(r, floor):
    import mujoco, floor_generalization8 as F8
    if not floor: return
    for fam, lv in (floor if isinstance(floor, list) else [floor]):
        if fam == "grav2":
            r.m.opt.gravity[:] = E.gravity_slope(lv[0], lv[1])
        elif fam == "mu_abs":
            F8.apply_floor(r.m, ("friction", lv))
        else:
            F8.apply_floor(r.m, (fam, lv))
    mujoco.mj_forward(r.m, r.d)

def build(size, e, pv=None, floor=None):
    r = w3.mk(size, True, None, 'clrfull'); w3.apply_pert(r, e, pv or {})
    apply_floor(r, floor)
    W = DW.Walker(r, e['p'], seed=(pv or {}).get('seed', 0)); W.settle()
    return r, W

def walk(size, e, pv=None, floor=None, push=None, t_end=3.0, pre=None, steps=None):
    """Pass-8 strict walk (3 s stand). pre(r, W, e) may modify e (and returns it) before the plan, e.g. slope plan."""
    pv = dict(pv or {}); e = copy.deepcopy(e)
    r, W = build(size, e, pv, floor)
    if pre is not None:
        e2 = pre(size, r, W, e, pv, floor)
        if e2 is not None: e = e2
        W.P = dict(DW.DEFAULT, **e['p'])
    if steps is None:
        st, info = feas8.plan(float(r.com()[2]), w4.half_width(r), e['g'], w4.SCALE[size])
    else:
        st, info = steps
    pr = w3.Probe(r); tilts = []
    pid = None; state = dict(on=None)
    if push:
        import mujoco
        pid = mujoco.mj_name2id(r.m, mujoco.mjtObj.mjOBJ_BODY, 'pelvis')
    sat = {g_: [0, 0] for g_ in ('hip_roll', 'hip_pitch', 'knee', 'ankle_pitch', 'ankle_roll')}
    spd = {g_: 0 for g_ in sat}
    def tick(t):
        pr.tick(t); tilts.append(float(r.tilt_deg()))
        qdv = r.d.qvel[r.vadr]
        for g_ in sat:
            for s_ in 'LR':
                j = r.idx.get(f'{s_}_{g_}')
                if j is None: continue
                lim = r.stall[j] * np.clip(1 - abs(qdv[j]) / r.w0[j], 0, 1) if r.tau_cmd[j] * qdv[j] > 0 else r.stall[j]
                sat[g_][1] += 1
                if abs(r.tau_net[j]) >= 0.99 * max(lim, 1e-9): sat[g_][0] += 1
                if abs(qdv[j]) >= 0.95 * r.w0[j]: spd[g_] += 1
        if push:
            ev = [x[0] for x in W.events if x[2] == 'land']
            if state['on'] is None and len(ev) >= len(st): state['on'] = ev[-1] + 0.8
            if state['on'] is not None and state['on'] <= t < state['on'] + 0.1:
                r.d.xfrc_applied[pid, :2] = push
            else:
                r.d.xfrc_applied[pid, :2] = 0
    log, fell = W.run(st, t_start=e['p'].get('tstart', 0.4), t_end=t_end, on_tick=tick)
    fell = bool(fell) or stack.lost_support(r, log)
    ev = [x[0] for x in W.events if x[2] == 'land']
    a, b = G4.steady_window(len(st), info['n_ramp'])
    sp = 0.0
    if not fell and len(ev) > b:
        t = np.array(log['t']); com = np.asarray(log['com'])
        i0, i1 = np.searchsorted(t, ev[a]), min(len(t) - 1, np.searchsorted(t, ev[b]))
        sp = float((com[i1, 0] - com[i0, 0]) / max(t[i1] - t[i0], 1e-3))
    clr = round(1000 * pr.mn, 1) if pr.mn < 1e8 else None
    out = dict(fell=bool(fell), sp=round(sp, 4), v_plan=round(float(info['v_plan']), 4), clear_mm=clr,
               end_tilt_deg=round(float(np.mean(tilts[-20:])) if tilts else 99.0, 1))
    out['strict'] = strict(out)
    out['sat_pct'] = {g_: round(100 * a / max(b_, 1), 1) for g_, (a, b_) in sat.items()}
    out['spd_pct'] = {g_: round(100 * spd[g_] / max(sat[g_][1], 1), 1) for g_ in sat}
    if push:   # L standing analysis rule for pushes: no fall and end tilt <= 10 deg
        out['strict'] = bool((not fell) and out['end_tilt_deg'] <= 10.0)
    return out

def safe_walk(*a, **k):
    try: return walk(*a, **k)
    except Exception as ex:
        import traceback; return dict(fell=True, strict=False, sp=0.0, v_plan=0.0, clear_mm=None, end_tilt_deg=99.0, err=traceback.format_exc()[-300:])
'''

def _p9():
    import types
    if 'walk_pass9' in sys.modules: return sys.modules['walk_pass9']
    try:
        import walk_pass9 as m
        return m
    except ImportError:
        pass
    m = types.ModuleType('walk_pass9'); m.__file__ = os.path.join(HERE, 'walk_pass9.py')
    sys.modules['walk_pass9'] = m
    exec(compile(_P9_SRC, 'walk_pass9_snapshot', 'exec'), m.__dict__)
    return m

# ---- setup: scaled base entry (as the six-foot battery) ----
K6 = 1830.0 / 584.0
def env(k):
    os.environ['HONEST'] = '1'; os.environ['W3_TURN_HONEST'] = '1'; os.environ['W3_ANK'] = 'clrfull'; os.environ['PASS8_WORK'] = HERE
    os.environ['UNIT1_MODELS8'] = os.environ.get('SIX_FOOT_MODELS', '') if k != 1.0 else os.environ.get('SMALL_L_MODELS', SMALL_L_ROOT)   # roots made by build, or a light-frame root; k = 1 defaults to the repo copy
def _has_rsu(r):
    return mujoco.mj_name2id(r.m, mujoco.mjtObj.mjOBJ_GEOM, 'L_xclr0') >= 0
TK = ('adm_tau', 'flat_t', 'heel_t', 'heel_pre', 'stab_att_tau', 'stab_ramp', 'tau_v', 'stab_tau', 'z_ramp', 'tstart')
def setup(k, offset_m=0.0, extra=None):
    env(k)
    import w3, w4, dcm_walk as DW, eval_sets8 as E
    P = _p9()
    sq = math.sqrt(k)
    G = dict(w3=w3, w4=w4, DW=DW, E=E, P=P, k=k, sq=sq)
    CLR = 20.0 * k
    if k != 1.0:
        w4.SCALE['L'] = 1.3 * k
        P.MASS['L'] = float(os.environ['SIX_FOOT_MASS_KG']) if os.environ.get('SIX_FOOT_MASS_KG') else P.MASS['L'] * k**3
        RHO = float(os.environ.get('SIX_FOOT_RHO', '1'))
        w3.CLEAR_MM = CLR; E.CLEAR_MM = CLR
        ts0 = DW.thigh_spring
        def ts(size):
            ks, x0, ra = ts0(size); return ks * k**2 * RHO, x0 * k, ra * k
        DW.thigh_spring = ts
        def strict(res):
            c = res.get('clear_mm')
            return bool((not res['fell']) and c is not None and c >= CLR and res['end_tilt_deg'] <= 10.0)
        P.strict = strict
        be0 = P.base_entry
        def base_entry(size, l_round5=True):
            e = be0(size, l_round5); g, p = e['g'], e['p']
            g['L'] = g['L'] * k
            for kk in ('t_ds', 't_min', 't_max'): g[kk] = g[kk] * sq
            if g.get('v_cap'): g['v_cap'] = g['v_cap'] * sq
            for kk in TK:
                if kk in p and isinstance(p[kk], (int, float)): p[kk] = p[kk] * sq
            if p.get('stab_ki'): p['stab_ki'] = p['stab_ki'] / sq
            if p.get('lean_per_mps'): p['lean_per_mps'] = p['lean_per_mps'] / sq
            if extra: extra(e, k, sq)
            return e
        P.base_entry = base_entry
    i0, t0 = w3.Probe.__init__, w3.Probe.tick
    def ni(self, r):
        i0(self, r); self._rsu = RsuProbe(r, k) if _has_rsu(r) else None; G['last_rsu'] = self._rsu
    def nt(self, t):
        (self._rsu.tick(t) if self._rsu else None); t0(self, t)
    w3.Probe.__init__ = ni; w3.Probe.tick = nt
    if offset_m:
        hw0 = w4.half_width
        w4.half_width = lambda r: hw0(r) + offset_m
    return G

# ---- RSU envelope probe (measurement only) ----
CRANK_W = 18.0      # mm, rsu_ankle.CRANK_W
def _RA():
    import rsu_ankle
    return rsu_ankle
def shapes(k, th, ph, mirror):
    return [(lab, kind, tuple(k * x for x in p0), tuple(k * x for x in p1), k * rad) for lab, kind, p0, p1, rad in
            _RA().clearance_shapes('L', th, ph, mirror=mirror)]
def pose(kind, p0, p1, rad, u, k):
    a, b = np.array(p0) / 1000.0, np.array(p1) / 1000.0
    if kind == 'cylinder':
        return 0.5 * (a + b) + u, np.array([0.70710678, 0.70710678, 0, 0]), np.array([rad / 1000.0, 0.5 * np.linalg.norm(b - a), 0])
    v = b - a; L = float(np.linalg.norm(v))
    if kind == 'box':
        beta = math.atan2(-v[2], v[0])
        return 0.5 * (a + b) + u, np.array([math.cos(beta / 2), 0, math.sin(beta / 2), 0]), np.array([0.5 * L + k * CRANK_W / 2000.0, rad / 1000.0, k * CRANK_W / 2000.0])
    q = np.zeros(4); mujoco.mju_quatZ2Vec(q, v / max(L, 1e-9))
    return 0.5 * (a + b) + u, q, np.array([rad / 1000.0, 0.5 * L, 0])
TYPES = dict(cylinder=mujoco.mjtGeom.mjGEOM_CYLINDER, box=mujoco.mjtGeom.mjGEOM_BOX, capsule=mujoco.mjtGeom.mjGEOM_CAPSULE)
def add_to_spec(spec, k):
    for s in 'LR':
        sh = spec.body(f'{s}_shank'); ab = spec.body(f'{s}_ankle')
        u = np.array(ab.pos, float)
        for i, (lab, kind, p0, p1, rad) in enumerate(shapes(k, 0.0, 0.0, s == 'R')):
            pos, quat, sz = pose(kind, p0, p1, rad, u, k)
            g = sh.add_geom(); g.name = f'{s}_xclr{i}'; g.type = TYPES[kind]; g.pos = pos; g.quat = quat
            g.size = sz; g.contype = 0; g.conaffinity = 0; g.mass = 0.0; g.group = 4; g.density = 0.0
class RsuProbe:
    def __init__(self, r, k):
        self.r, self.k = r, k; m = r.m
        gn = lambda g: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g) or ''
        self.mine = {s: [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, f'{s}_xclr{i}') for i in range(6)] for s in 'LR'}
        import w3
        self.oth = {s: w3.leg_geoms(m, 'R' if s == 'L' else 'L') + self.mine['R' if s == 'L' else 'L'] for s in 'LR'}
        self.u = {s: np.array(m.body_pos[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, f'{s}_ankle')], float) for s in 'LR'}
        self.qa = {s: (int(m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, f'{s}_ankle_pitch')]),
                       int(m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, f'{s}_ankle_roll')])) for s in 'LR'}
        self.mn = 1e9; self.n = 0; self.up = True; self.z0 = float(r.d.qpos[2]); self.ft = np.zeros(6); self.t_mn = None
    def update(self):
        m, d = self.r.m, self.r.d
        for s in 'LR':
            th, ph = float(d.qpos[self.qa[s][0]]), float(d.qpos[self.qa[s][1]])
            for g, (lab, kind, p0, p1, rad) in zip(self.mine[s], shapes(self.k, th, ph, s == 'R')):
                if kind == 'cylinder': continue
                pos, quat, sz = pose(kind, p0, p1, rad, self.u[s], self.k)
                m.geom_pos[g], m.geom_quat[g] = pos, quat
                n_ = 3 if kind == 'box' else 2
                m.geom_size[g][:n_] = sz[:n_]; m.geom_rbound[g] = float(np.linalg.norm(sz[:n_]))
        mujoco.mj_kinematics(m, d)
    def tick(self, t):
        self.n += 1
        if self.n % 4 or not self.up: return
        m, d = self.r.m, self.r.d
        if d.qpos[2] < 0.85 * self.z0 or d.xmat[1].reshape(3, 3)[2, 2] < math.cos(math.radians(30)):
            self.up = False; return
        self.update()
        for s in 'LR':
            for g1 in self.mine[s]:
                for g2 in self.oth[s]:
                    dd = mujoco.mj_geomDistance(m, d, g1, g2, 0.3 * self.k, self.ft)
                    if dd < self.mn: self.mn = dd; self.t_mn = t
    def standing_gap(self):
        self.update(); m, d = self.r.m, self.r.d; mn = 1e9
        for s in 'LR':
            for g1 in self.mine[s]:
                for g2 in self.oth[s]: mn = min(mn, mujoco.mj_geomDistance(m, d, g1, g2, 0.3 * self.k, self.ft))
        return mn

# ---- controller re-tune tokens ----
TKS = ('adm_tau', 'flat_t', 'heel_t', 'heel_pre', 'stab_att_tau', 'stab_ramp', 'tau_v', 'stab_tau', 'z_ramp', 'tstart', 'stop_ease')
PSET = set()
def toks(var): return [t for t in var.split('+') if t]
def _sim1(e, k, sq, skip=()):
    p = e['p']
    for kk in ('stab_k_ank', 'stab_k_hip'):
        if p.get(kk) is not None and kk not in skip: p[kk] = [float(x) / k for x in p[kk]]
    if p.get('k_ank_roll') and 'k_ank_roll' not in skip: p['k_ank_roll'] = p['k_ank_roll'] / k
    if p.get('k_xi') is not None and 'k_xi' not in skip: p['k_xi'] = p['k_xi'] / sq
    for kk, dv in (('tau_v', 0.02), ('stab_tau', 0.02)):
        if kk not in p: p[kk] = dv * sq   # (an explicit P: value was already scaled)
class _Extra(dict):
    def get(self, var, d=None):
        def f(e, k, sq):
            for t in toks(var):
                if t.startswith('P:'):
                    kk, v = t[2:].split('='); import dcm_walk as _DW; cur = e['p'].get(kk, _DW.DEFAULT.get(kk, 0.0))
                    val = [float(x) for x in v.split(',')] if isinstance(cur, (list, tuple)) else (bool(float(v)) if isinstance(cur, bool) else float(v))
                    if k != 1.0 and not isinstance(val, bool):     # small-L units -> six-foot (same rules as the base entry + sim1)
                        f_ = sq if kk in TKS else (1.0 / sq if kk in ('stab_ki', 'lean_per_mps', 'k_xi') else (1.0 / k if kk in ('stab_k_ank', 'stab_k_hip', 'k_ank_roll') else 1.0))
                        val = [x * f_ for x in val] if isinstance(val, list) else val * f_
                    e['p'][kk] = val
                    PSET.add(kk)
            if 'sim1' in toks(var): _sim1(e, k, sq, skip=PSET)
            PSET.clear()
        return f
EXTRA = _Extra()
ST = dict(bulge=0.0, yaw=0.0, hmax=None, fz=None)
def install(var, G):
    DW = G['DW']; sq = G['sq']; k = G['k']
    T = toks(var)
    if 'snscale' in T:     # diagnostic only: sensor timing x sqrt(k), rate noise / sqrt(k) (dynamic similarity of the sensors)
        import sensors as SN
        for nm in ('IMU_PERIOD_S', 'IMU_LAT_S', 'CMD_DELAY_S'): setattr(SN, nm, getattr(SN, nm) * sq)
        SN.ENC_AGE_S = {a: b * sq for a, b in SN.ENC_AGE_S.items()}
        SN.GYRO_NOISE = SN.GYRO_NOISE / sq; SN.GYRO_BIAS = SN.GYRO_BIAS / sq
    for t in T:
        if t.startswith('kpleg=') or t.startswith('kvleg=') or t.startswith('kpar='):
            import harness, numpy as _np
            if not getattr(harness.Robot, '_kpleg', False):
                i0 = harness.Robot.__init__
                def ni(self, *a, **kw):
                    i0(self, *a, **kw)
                    leg = _np.array([any(j in a_['joint'] for j in ('hip', 'knee', 'ankle')) for a_ in self.acts])
                    self.kp = _np.where(leg, self.kp * ST.get('kpleg', 1.0), self.kp)
                    self.kv = _np.where(leg, self.kv * ST.get('kvleg', ST.get('kpleg', 1.0)), self.kv)
                    if 'kpar' in ST:
                        ar = _np.array(['ankle_roll' in a_['joint'] for a_ in self.acts]); f = ST['kpar'] / ST.get('kpleg', 1.0)
                        self.kp = _np.where(ar, self.kp * f, self.kp); self.kv = _np.where(ar, self.kv * f, self.kv)
                harness.Robot.__init__ = ni; harness.Robot._kpleg = True
            ST[t.split('=')[0]] = float(t.split('=')[1])
    for t in T:
        if t.startswith('kpg_'):
            g_, f_ = t[4:].split('='); ST.setdefault('kpg', {})[g_] = float(f_)
            import harness, numpy as _np
            if not getattr(harness.Robot, '_kpg', False):
                i2 = harness.Robot.__init__
                def ni3(self, *a, **kw):
                    i2(self, *a, **kw)
                    kvr = ST.get('kvr', 1.5)
                    for g2, f2 in ST['kpg'].items():
                        msk = _np.array([g2 in a_['joint'] and any(x in a_['joint'] for x in ('hip', 'knee', 'ankle')) for a_ in self.acts])
                        self.kp = _np.where(msk, self.kp * f2, self.kp); self.kv = _np.where(msk, self.kv * f2 * kvr, self.kv)
                harness.Robot.__init__ = ni3; harness.Robot._kpg = True
        if t.startswith('kvr='): ST['kvr'] = float(t[4:])
    if 'cal' in T:
        _install_cal(G, 0.4 * sq)
    if 'settle' in T:
        s0 = DW.Walker.settle
        def settle(self, n=300): return s0(self, int(round(n * sq)))
        DW.Walker.settle = settle
    for t in T:
        if t.startswith('bulge='): ST['bulge'] = float(t[6:])
        if t.startswith('yaw='): ST['yaw'] = math.radians(float(t[4:]))
    if k == 1.0:   # k = 1: apply the P: overrides on the small L too
        P = G['P']; be0 = P.base_entry
        def be(size, l_round5=True):
            e = be0(size, l_round5); EXTRA.get(var)(e, 1.0, 1.0); return e
        P.base_entry = be
    for t in T:
        if t.startswith('wfloor='): ST['wfloor'] = float(t[7:])
    if ST.get('wfloor'):
        _install_wfloor(DW)
    if ST['bulge'] or ST['yaw']:
        import harness
        ik0 = harness.Robot.ik
        def ik(self, ppos, Rp, q, tg, iters=40, *a, **kw):
            sc = self.meta['s']; hmax = ST['hmax'] * sc
            zs = [t[2][2] for t in tg]
            if len(tg) >= 2: ST['fz'] = min(zs)
            fz = ST['fz'] if ST['fz'] is not None else min(zs)
            tg2 = []
            for t in tg:
                name, joints, pos, R = t[0], t[1], t[2], t[3]
                h = float(np.clip((pos[2] - fz) / max(hmax, 1e-6), 0.0, 1.0))
                if h > 0 and name.endswith('_foot'):
                    sgn = 1.0 if name.startswith('L') else -1.0
                    yaw = math.atan2(R[1, 0], R[0, 0]) if R is not None else 0.0
                    pos = np.array(pos, float).copy()
                    off = ST['bulge'] * sc * h * sgn
                    pos[0] += -math.sin(yaw) * off; pos[1] += math.cos(yaw) * off
                    if ST['yaw'] and R is not None:
                        a_ = ST['yaw'] * h * sgn; c, s = math.cos(a_), math.sin(a_)
                        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ R
                    t = (name, joints, pos, R) + tuple(t[4:])
                tg2.append(t)
            return ik0(self, ppos, Rp, q, tg2, iters, *a, **kw)
        harness.Robot.ik = ik
def _install_cal(G, t_cal):
    # standstill IMU calibration (controller side, opt-in): after the settle the robot stands t_cal s more at the stance
    # pose while the controller reads the IMU and the encoders (realistic sensors); it averages the gyro (zero-rate offset)
    # and the IMU tilt minus the encoder-kinematic tilt (static alignment offset), and subtracts both from every IMU
    # sample in the walk. Same stance hold as Walker.settle; the estimates come only from sensor readings.
    import sensors as SN, dcm_walk as DW
    if getattr(SN.Sensors, '_cal', False): return
    SN.Sensors._cal = True
    s0 = DW.Walker.settle
    def settle(self, *a, **k):
        out = s0(self, *a, **k)
        r = self.r
        sens = SN.Sensors(r, seed=self.seed + 7919, realistic=not self.P.get('ideal', False))
        te = SN.TiltEstimator(r)
        q = r.q_stand + r.toe_compensation(r.q_stand)
        n = int(round(t_cal / r.m.opt.timestep)); g, b = [], []
        for i in range(n):
            if i % 10 == 0: ff = r.gravity_ff({"L": 0.5, "R": 0.5})
            r.step(q, None, ff); sens.record()
            if i > n // 3 and i % 5 == 0:
                Rn, wn = sens.imu(); qm = sens.joints()
                a_k = te.kin_tilt(qm, 'L', 0.0)
                roll = math.atan2(Rn[2, 1], Rn[2, 2]); pitch = math.atan2(-Rn[2, 0], math.hypot(Rn[2, 1], Rn[2, 2]))
                g.append(np.array(wn[:2], float)); b.append(np.array([roll, pitch]) - a_k)
        r._cal = (np.mean(g, axis=0), np.mean(b, axis=0))
        return out
    DW.Walker.settle = settle
    imu0 = SN.Sensors.imu
    def imu(self):
        Rn, wn = imu0(self)
        cal = getattr(self.r, '_cal', None)
        if cal is None or not self.realistic: return Rn, wn
        wc = np.array(wn, float).copy(); wc[:2] -= cal[0]
        return Rn @ SN._ry(-cal[1][1]) @ SN._rx(-cal[1][0]), wc
    SN.Sensors.imu = imu
def _w0(plan):
    fi = plan.feet_initial
    return abs(float(fi['L'][0][1]) - float(fi['R'][0][1]))
def _floor_steps(steps, k0, ystance, wmin):
    # lateral step-width floor: every footstep from k0 on keeps |y - y(previous foot)| >= wmin, moving it outward only
    prev = ystance
    for k in range(k0, len(steps)):
        xy = np.array(steps[k]['xy'], float).copy()
        sgn = 1.0 if steps[k]['side'] == 'L' else -1.0
        if sgn * (xy[1] - prev) < wmin:
            xy[1] = prev + sgn * wmin
        steps[k]['xy'] = xy
        prev = xy[1]
    return steps
def _install_wfloor(DW):
    W = DW.Walker
    if getattr(W, '_wfloor', False): return
    W._wfloor = True
    def shift(self, plan, t_now, side, dshift, cur_feet, t_start, t_end, roll, com0):
        k0 = next(k for k, s_ in enumerate(plan.swing) if s_[1] <= t_now < s_[2])
        steps = [dict(st) for st in plan.steps]
        for k in range(k0, len(steps)): steps[k]['xy'] = steps[k]['xy'] + dshift
        oth = 'R' if steps[k0]['side'] == 'L' else 'L'
        steps = _floor_steps(steps, k0, float(cur_feet[oth][0][1]), ST['wfloor'] * _w0(plan))
        plan.build(0.0, plan.p_start, plan.feet_initial, steps, t_start, t_end, roll)
    def move(self, plan, t_now, side, dshift, t_start, t_end, roll):
        k0 = max(k for k, s_ in enumerate(plan.swing) if s_[1] <= t_now + 1e-9)
        steps = [dict(st) for st in plan.steps]
        steps[k0]['xy'] = steps[k0]['xy'] + dshift
        if k0 + 1 < len(steps):
            steps = _floor_steps(steps, k0 + 1, float(steps[k0]['xy'][1]), ST['wfloor'] * _w0(plan))
        plan.build(0.0, plan.p_start, plan.feet_initial, steps, t_start, t_end, roll)
    W._shift_plan = shift; W._move_future = move
def entry(var, e, G):
    ST['hmax'] = float(e['p'].get('lift', 0.025))   # lift is x size scale (code: lift * meta s)
    ST['fz'] = None
def extra_metrics(G):
    p = G.get('last_rsu')
    if p is None or p.mn > 1e8: return {}
    return dict(rsu_gap_mm=round(1000 * p.mn, 1), rsu_gap_small_mm=round(1000 * p.mn / G['k'], 1))


# ---- the pick (six-foot L, proportional motors; practice ROBUST + TUNE) ----
RETUNE6 = 'sim1+settle+cal+P:hip_d=0.2+P:knee_nom=32+P:lift=0.034'   # 628.5 kg similar model: 19/19

RETUNE_BLITE = ('sim1+settle+cal+P:hip_d=0.2+P:knee_nom=30+P:lift=0.034+P:swing_id=0.5+P:posture=3,0.8'
                '+kpleg=4+kvleg=6+kvr=1+kpg_hip_pitch=0.5+kpg_hip_roll=0.65')   # B-lite 97.15 kg (capped light root): 19/19
# Scenario C 99.96 kg (PR #59 taper model): one parameter on top of RETUNE_BLITE, the capture-point step-adjust gain
# step_gain 0.801349 -> 0.721214 (x0.90; Jade, Dec 12 ~6 PM PT, Craig: minimal change for the flat seed4 fall). Flat 19/19 (was 18/19,
# seed4), stand 19/19, verify 5/5, mean speed 0.7311 vs 0.7342 m/s; practice sets only; results/six_foot_seed4_fix.json. Opt-in.
RETUNE_C100 = RETUNE_BLITE + '+P:step_gain=0.7212140482418613'


# ---- model build: dynamic-similarity scaling + proportional motors + RSU envelope ----
def build(out_root, k=1830.0 / 584.0, src_root=None):
    """Write OUT_ROOT/clrfull_L/unit1_L.xml + .meta.json. k = 1: the small L plus the envelope only (same dynamics)."""
    src_root = src_root or os.environ.get('PASS8_MODELS', SMALL_L_ROOT)
    SRC = f'{src_root}/clrfull_L/unit1_L.xml'
    OUT = f'{out_root}/clrfull_L'
    os.makedirs(OUT, exist_ok=True)
    spec = mujoco.MjSpec.from_file(SRC)
    sq = math.sqrt(k)
    def sref(x):
        x = np.array(x, float)
        if x[0] > 0: x[0] *= sq
        return x
    if k != 1.0:
        for b in spec.bodies:
            b.pos = np.array(b.pos) * k; b.ipos = np.array(b.ipos) * k
            b.mass = b.mass * k**3; b.inertia = np.array(b.inertia) * k**5
        for g in spec.geoms:
            g.size = np.array(g.size) * k; g.pos = np.array(g.pos) * k
            try: g.fromto = np.array(g.fromto) * k
            except Exception: pass
            if g.mass is not None and not math.isnan(g.mass) and g.mass > 0: g.mass = g.mass * k**3
            g.margin = g.margin * k; g.gap = g.gap * k; g.solref = sref(g.solref)
        for j in spec.joints:
            j.pos = np.array(j.pos) * k
            if j.type == mujoco.mjtJoint.mjJNT_SLIDE:
                j.stiffness *= k**2; j.damping *= k**2.5; j.armature *= k**3
                j.range = np.array(j.range) * k; j.springref *= k
            else:
                j.stiffness *= k**4; j.damping *= k**4.5; j.armature *= k**5
            j.frictionloss *= k**4; j.solref_limit = sref(j.solref_limit)
        for s in spec.sites:
            s.pos = np.array(s.pos) * k; s.size = np.array(s.size) * k
        for t in spec.tendons:
            t.stiffness *= k**4; t.damping *= k**4.5
    meta = json.load(open(SRC.replace('.xml', '.meta.json')))
    if k != 1.0:
        amap = {}
        for a in meta['actuators']:      # proportional motors: drawn small-L motor x k^4 torque, / sqrt(k) speed
            a['kp'] *= k**4; a['kv'] *= k**4.5
            a['stall_nm'] *= k**4; a['noload_rad_s'] /= sq
            a['label'] = 'proportional: drawn small-L motor x k^4 torque, / sqrt(k) speed'
            amap[a['joint']] = a['stall_nm']
        for act in spec.actuators:
            if act.target in amap:
                T = amap[act.target]; act.ctrlrange = np.array([-T, T]); act.forcerange = np.array([-T, T])
        for kk in ('hip_width_mm', 'shoulder_width_mm', 'torso_height_mm', 'ankle_height_mm', 'foot_length_mm', 'foot_width_mm', 'link_mm'):
            if kk in meta: meta[kk] *= k
        meta['s'] *= k; meta['H_mm'] = round(584 * k)
        meta['stance']['x_mm'] *= k; meta['stance']['y_mm'] *= k
        td = meta.get('toe_drive') or {}
        for kk in ('spool_r_mm', 'channel_mm', 'sheath_gap_mm'):
            if kk in td: td[kk] *= k
        meta['six_foot_L'] = dict(k=k, source=SRC, motors='proportional')
    add_to_spec(spec, k)
    spec.compile()
    open(f'{OUT}/unit1_L.xml', 'w').write(spec.to_xml())
    json.dump(meta, open(f'{OUT}/unit1_L.meta.json', 'w'), indent=1)
    return OUT


def battery(tag, K, VAR, out_jsonl, names=None):
    """Flat strict battery on the practice runs (ROBUST + TUNE, 19). Strict: no fall, stage clearance >= 20 mm x k, end tilt
    <= 10 deg; the stand after the walk is 3 s x sqrt(k). Also records the RSU envelope gap."""
    G = setup(K, 0.0, extra=EXTRA.get(VAR)); install(VAR, G)
    P, E = G['P'], G['E']
    HELD = {E.key(p) for _, p in E.HOLD + E.FRESH}
    flat = P.flat_set()
    for _, pv in flat: assert E.key(pv) not in HELD, 'held-out refused'
    e = P.base_entry('L'); entry(VAR, e, G)
    rows = []
    for n, pv in flat:
        if names and n not in names: continue
        t0 = time.time()
        res = P.safe_walk('L', e, pv, t_end=3.0 * G['sq'])
        res = {kk: res.get(kk) for kk in ('fell', 'strict', 'sp', 'v_plan', 'clear_mm', 'end_tilt_deg', 'sat_pct', 'err')}
        res.update(extra_metrics(G))
        row = dict(key=[VAR, K, 0.0, n], t=time.strftime('%H:%M:%S'), dt=round(time.time() - t0, 1), res=res)
        rows.append(row)
        with open(out_jsonl, 'a') as fh: fh.write(json.dumps(row, default=str) + '\n')
    return rows


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        print(build(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1830.0 / 584.0))
    elif sys.argv[1] == 'battery':
        battery(sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5])
