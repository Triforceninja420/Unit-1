import os
"""Pass 3 walk runner (Jade). One straight walk (or a turn) on the walk-mode default model of a size with the stage
clearance envelope (models8/clr_<size>), optional torque-honest servo (all servo torque, including the D term, inside the
speed-reduced rating) and a perturbation. Returns fall, speed, stage clearance and torque use per joint group."""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)   # repo copy: was sys.path.insert(0, '/workspace/walkctl/work'); sys.path.insert(0, '/workspace/jad74p7/repo/sim/mujoco')
os.environ.setdefault('MROOT', 'models8')
import numpy as np, mujoco
import harness, dcm_walk as DW
import try1, stack
assert os.path.dirname(os.path.abspath(stack.DW.__file__)) == HERE, stack.DW.__file__   # repo copy: was startswith('/workspace/jad74p7/')
SZ = ['S', 'HD-S', 'M', 'HD-M', 'L', 'HD']
BAR = dict(zip(SZ, [0.483, 0.501, 0.517, 0.534, 0.55, 0.55]))
TBAR = dict(zip(SZ, [0.777, 0.806, 0.833, 0.860, 0.886, 0.886]))
GROUPS = ('hip_yaw', 'hip_roll', 'hip_pitch', 'knee', 'ankle_pitch', 'ankle_roll')
PERT8 = [('seed1', dict(seed=1)), ('seed2', dict(seed=2)), ('seed3', dict(seed=3)), ('seed4', dict(seed=4)),
         ('knee_x0.99', dict(k=0.99)), ('knee_x1.01', dict(k=1.01)), ('friction_x0.7', dict(mu=0.7)), ('mass_+3pct', dict(dm=0.03))]
# held out (never used in a search): new seeds, a larger spring / friction / mass change
HOLD = [('seed5', dict(seed=5)), ('seed6', dict(seed=6)), ('knee_x0.98', dict(k=0.98)), ('knee_x1.02', dict(k=1.02)),
        ('friction_x0.6', dict(mu=0.6)), ('mass_+5pct', dict(dm=0.05))]
CLEAR_MM = 20.0
ANK = os.environ.get('W3_ANK', 'clr')   # 'clr' = walk-mode default skin; 'clrfull' = full silicone body (Craig 3:29 PM PT)
MODELS = os.environ.get('UNIT1_MODELS8') or os.environ.get('PASS8_MODELS') or '/workspace/walkctl/models8'   # repo copy: clrfull_<size> models, not in the repo yet

def mk(size, honest=False, smul=None, ank=None):
    ank = ank or ANK
    d = f'{MODELS}/clr_{size}' if ank == 'clr' else (f'{MODELS}/clrfull_{size}' if ank == 'clrfull' else f'{MODELS}/{ank}')
    from harness import Robot
    r = Robot(size, 'mid', xml=f'{d}/unit1_{size}.xml')
    DW.add_thigh_spring(r)
    r._honest = honest
    honest_ix(r)
    r.tau_cmd = np.zeros(len(r.names))
    if smul:   # virtual servos (headroom study only): stall x k on the named groups, same no-load speed
        for i, n in enumerate(r.names):
            for g, k in smul.items():
                key, gg = (g.split(':', 1) if ':' in g else ('stall', g))
                if n[:2] in ('L_', 'R_') and n.endswith(gg):
                    if key == 'w0':
                        r.w0[i] *= k      # virtual no-load speed (headroom study only)
                    else:
                        r.stall[i] *= k
    install_servo(r)
    return r

def honest_ix(r):
    ix = [i for i, n in enumerate(r.names) if n[:2] in ('L_', 'R_') and any(n.endswith(g) for g in GROUPS)]
    r._hmask = np.zeros(len(r.names)); r._hmask[ix] = 1.0
    return ix

def install_servo(r):
    """Replace Robot.servo_tau with the same law that also records the unclipped command; honest: the D term -kv qd is
    inside the clip (implicit joint damping zeroed on those joints), so the delivered torque never exceeds the rating."""
    m = r.m
    if r._honest:
        if not hasattr(r, '_damp0'):
            r._damp0 = m.dof_damping.copy()
        for i in honest_ix(r):
            m.dof_damping[r.vadr[i]] = 0.0
    def servo_tau(q_ref, qd_ref=None):
        d = r.d
        q = d.qpos[r.qadr]; qd = d.qvel[r.vadr]
        if qd_ref is None:
            qd_ref = np.zeros_like(q)
        e = q_ref - q
        if r.backlash.any():
            hb = 0.5 * r.backlash; e = e - np.clip(e, -hb, hb)
        ki = r.kp * r.ki_ratio
        r.integ = np.clip(r.integ + e * m.opt.timestep, -0.5 * r.stall / np.maximum(ki, 1e-9), 0.5 * r.stall / np.maximum(ki, 1e-9))
        tau = r.kp * e + ki * r.integ + r.kv * qd_ref + r.tau_ff
        if r._honest:
            tau = tau - r._hmask * r.kv * qd
        r.tau_cmd = tau.copy()
        motoring = tau * qd > 0
        lim = np.where(motoring, r.stall * np.clip(1 - np.abs(qd) / r.w0, 0, 1), r.stall)
        out = np.clip(tau, -lim, lim)
        r.tau_net = out - (1.0 - r._hmask) * r.kv * qd if r._honest else out - r.kv * qd
        sat = np.abs(out) >= 0.99 * r.stall
        r.sat_run = np.where(sat, r.sat_run + m.opt.timestep, 0)
        r.sat_time = np.maximum(r.sat_time, r.sat_run)
        return out
    r.servo_tau = servo_tau

def set_knee(r, T):
    stack.set_knee(r, T)

def apply_pert(r, e, pv):
    set_knee(r, e['kneeT'] * pv.get('k', 1.0))
    DW.set_leg_damping(r, e['p'].get('kv', {}))
    kpm = e['p'].get('kp_mult') or {}      # pass 5: servo P-gain multipliers per leg joint group (a servo register)
    if kpm:
        for i, n in enumerate(r.names):
            for g, f in kpm.items():
                if n[:2] in ('L_', 'R_') and n.endswith(g):
                    r.kp[i] *= f
    if e['p'].get('tac') is not None and not getattr(r, '_tac', False):   # pass 5 torque-aware layer
        import torque5; torque5.install(r, e['p']['tac']); r._tac = True
    if r._honest:   # set_leg_damping restores the implicit damping; move it back inside the clip
        for i in honest_ix(r):
            r.m.dof_damping[r.vadr[i]] = 0.0
    if 'mu' in pv:
        r.m.geom_friction[:, 0] *= pv['mu']
    if 'dm' in pv:
        pid = mujoco.mj_name2id(r.m, mujoco.mjtObj.mjOBJ_BODY, 'pelvis')
        r.m.body_mass[pid] += pv['dm'] * float(r.m.body_subtreemass[1])
        mujoco.mj_setConst(r.m, r.d)

def leg_geoms(m, s):
    o = []
    for g in range(m.ngeom):
        nm = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, m.geom_bodyid[g]) or ''
        gn = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g) or ''
        if nm.startswith(s + '_') and any(k in nm for k in ('foot', 'toe', 'shank', 'ankle')) and not (
                m.geom_type[g] == mujoco.mjtGeom.mjGEOM_CYLINDER and m.geom_size[g][0] > 0.06):
            if gn.endswith('_struct') or '_col' in gn or '_sole_' in gn or '_stage_' in gn:
                o.append(g)
    return o

class Probe:
    """Per-tick stage clearance (every 4th tick, while upright) and torque use."""
    def __init__(self, r):
        self.r = r; m = r.m
        gid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, n)
        self.st = {s: [g for g in (gid(f'{s}_stage_gear'), gid(f'{s}_stage_plates')) if g >= 0] for s in 'LR'}
        self.oth = {'L': leg_geoms(m, 'R'), 'R': leg_geoms(m, 'L')}
        self.mn = 1e9; self.n = 0; self.up = True; self.z0 = float(r.d.qpos[2]); self.ft = np.zeros(6)
        self.cmd = []; self.net = []; self.qd = []
    def tick(self, t):
        r = self.r; m, d = r.m, r.d
        self.cmd.append(r.tau_cmd.copy()); self.net.append(r.tau_net.copy()); self.qd.append(d.qvel[r.vadr].copy())
        self.n += 1
        if self.n % 4 or not self.up:
            return
        if d.qpos[2] < 0.85 * self.z0 or d.xmat[1].reshape(3, 3)[2, 2] < math.cos(math.radians(30)):
            self.up = False; return
        for s in 'LR':
            for g1 in self.st[s]:
                for g2 in self.oth[s]:
                    self.mn = min(self.mn, mujoco.mj_geomDistance(m, d, g1, g2, 0.2, self.ft))
    def torque(self, fell):
        r = self.r
        cmd = np.array(self.cmd); net = np.array(self.net); qd = np.array(self.qd); n = len(cmd)
        sl = slice(max(0, n - 250), n) if fell else slice(0, n)
        o = {}
        for g in GROUPS:
            ii = [r.idx[f'{s}_{g}'] for s in 'LR']; st = r.stall[ii[0]]; w0 = r.w0[ii[0]]
            c, t, v = cmd[sl][:, ii], net[sl][:, ii], qd[sl][:, ii]
            mot = (t * v) > 0
            av = st * np.clip(1 - np.abs(v) / w0, 0, 1)
            u = np.where(mot, np.abs(t) / np.maximum(av, 1e-6), np.abs(t) / st)
            o[g] = dict(peak_delivered_over_stall=round(float(np.abs(t).max() / st), 3),
                        peak_demand_over_stall=round(float(np.abs(c).max() / st), 3),
                        p99_demand_over_stall=round(float(np.percentile(np.abs(c), 99) / st), 3),
                        time_at_limit=round(float((u > 0.97).mean()), 3), stall_nm=round(float(st), 3))
        return o

def steps_for(r, e):
    return stack.walk_steps(r, int(e.get('nsteps', 10)), e['L'], e['tss'], e['tds'])

def walk(size, e, pv=None, honest=False, smul=None, ank=None):
    pv = pv or {}
    r = mk(size, honest, smul, ank); apply_pert(r, e, pv)
    W = DW.Walker(r, e['p'], seed=pv.get('seed', 0)); W.settle()
    pr = Probe(r)
    log, fell = W.run(steps_for(r, e), t_start=e['p'].get('tstart', 0.4), on_tick=pr.tick)
    fell = bool(fell) or stack.lost_support(r, log)
    sp = stack.speed(W, log, fell, e['p'])
    clr = round(1000 * pr.mn, 1) if pr.mn < 1e8 else None
    return dict(fell=fell, sp=round(sp, 4), clear_mm=clr, torque=pr.torque(fell), events=len(W.events))

def safe(f, *a, **k):
    try:
        return f(*a, **k)
    except Exception as ex:
        return dict(fell=True, sp=0.0, clear_mm=None, torque={}, err=str(ex)[:120])

def turn(size, t, pv=None):
    """Basic 90 deg turn (dcm_basic.turn_steps) with a turn entry t = dict(n, t_ss, t_ds, ctrl) from the walk-mode turn
    search; same controller assembly as work/turn8.py. Pass: holds, |yaw| >= 85 deg, stage clearance >= CLEAR_MM."""
    import dcm_basic as B
    pv = pv or {}
    P = json.load(open(os.path.join(HERE, 'dcm_walk_params.json')))['sizes'][size]
    ctrl = t['ctrl']
    c = B.ctrl_for({'walk': P['walk'], 'turn': {'n': t['n'], 't_ss': t['t_ss'], 't_ds': t['t_ds'], 'ctrl': ctrl}}, 'turn')
    hon = t.get('honest', os.environ.get('W3_TURN_HONEST', '0') == '1')     # pass 5: rated-torque turn re-check
    tac = t.get('tac', ctrl.get('tac', json.loads(os.environ['W3_TURN_TAC']) if os.environ.get('W3_TURN_TAC') else None))
    r = mk(size, hon, json.loads(os.environ['W3_SMUL']) if os.environ.get('W3_SMUL') else None)   # W3_SMUL: virtual servos (headroom study only)
    apply_pert(r, dict(kneeT=0.95, p=dict(kv=c.get('kv') or {}, tac=tac)), pv)
    W = DW.Walker(r, c, seed=pv.get('seed', 0)); W.settle()
    st = B.turn_steps(r, t['n'], float(ctrl.get('yaw_cmd') or 90.0), t['t_ss'], t['t_ds'])
    _, _, feet, _ = r.stand_kinematics(); c_ = 0.5 * (feet['L'][0][:2] + feet['R'][0][:2])
    for s_ in st:
        s_['xy'] = c_ + float(ctrl.get('turn_w') or 1.0) * (s_['xy'] - c_)
    pr = Probe(r)
    log, fell = W.run(st, t_start=c.get('tstart', 0.6), on_tick=pr.tick)
    fell = bool(fell) or B.lost_support(r, log)
    yaw = np.degrees(np.unwrap(np.asarray(log['yaw']))); y = float(yaw[-1] - yaw[0])
    clr = round(1000 * pr.mn, 1) if pr.mn < 1e8 else None
    dur = t['n'] * (t['t_ss'] + t['t_ds'])
    ok = (not fell) and abs(y) >= 85.0 and clr is not None and clr >= CLEAR_MM
    return dict(fell=fell, yaw_deg=round(y, 1), clear_mm=clr, dur_s=round(dur, 3), passes=bool(ok and dur <= TBAR[size]),
                torque=pr.torque(fell))
