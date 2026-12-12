"""L standing diagnosis (Jade, sim ESTIMATES; docs/sim/L_STANDING_ANALYSIS.md). Practice conditions only: ROBUST+TUNE, FLOOR_TUNE, slope_episodes, pushes.
Replicates walk8.walk (pass 8 A pick, feas8.plan steps, 3 s stand) and logs per-tick standing diagnostics."""
import sys, os, json, copy, math
_HERE = os.path.dirname(os.path.abspath(__file__))
# pass-7/8 walk runners (w3, w4, stack, walk8, feas8 glue) are not in the repo yet (OPEN item, as rsu_ankle.py): point at them
PASS8_WORK = os.environ.get("PASS8_WORK", "/workspace/jad74p8/work")
sys.path.insert(0, PASS8_WORK); sys.path.insert(0, _HERE)
import numpy as np, mujoco
import walk8, w3, w4, feas8, stack, eval_sets8 as E, dcm_walk as DW
import floor_generalization8 as F8
PK = json.load(open(os.path.join(_HERE, 'results', 'walk_mode_pass8_results.json')))['picks']
def pick(size, over=None, gover=None):
    C = PK['walk'][size]['A']; e = dict(g=dict(C['g']), p=dict(C['p']), kneeT=C['kneeT'])
    if over: e['p'].update(over)
    if gover: e['g'].update(gover)
    return e
def hull(P):
    P = sorted(map(tuple, P))
    if len(P) < 3: return np.array(P)
    def cr(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return np.array(lo[:-1] + up[:-1])
def margin(H, x):
    """signed distance (m) of x inside convex polygon H (ccw); negative = outside; also the nearest-edge outward normal"""
    if len(H) < 3: return -1.0, np.zeros(2)
    best, nb = 1e9, None
    for i in range(len(H)):
        a, b = H[i], H[(i+1) % len(H)]; t = b - a; n = np.array([t[1], -t[0]]) / (np.linalg.norm(t) + 1e-12)
        dd = -np.dot(x - a, n)
        if dd < best: best, nb = dd, n
    return best, nb
def run(size, pv=None, floor=None, push=None, over=None, gover=None, t_end=3.0, model_over=None, smul=None, src=None, trace=False):
    pv = pv or {}; e = pick(src or size, over, gover)
    r = w3.mk(size, True, smul, 'clrfull'); w3.apply_pert(r, e, pv)
    if model_over: model_over(r)
    if floor:
        for fl in (floor if isinstance(floor, list) else [floor]):
            fam, lv = fl
            if fam == 'grav2': r.m.opt.gravity[:] = E.gravity_slope(lv[0], lv[1])
            elif fam == 'mu_abs': F8.apply_floor(r.m, ('friction', lv))
            else: F8.apply_floor(r.m, fl)
        mujoco.mj_forward(r.m, r.d)
    m, d = r.m, r.d
    W = DW.Walker(r, e['p'], seed=pv.get('seed', 0)); W.settle()
    st, info = feas8.plan(float(r.com()[2]), w4.half_width(r), e['g'], w4.SCALE[size])
    pid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, 'pelvis')
    fb = {s: r.body(f'{s}_foot') for s in 'LR'}
    footbodies = set()
    for b in range(m.nbody):
        nm = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, b) or ''
        if nm[:2] in ('L_', 'R_') and any(k in nm for k in ('foot', 'toe', 'heel', 'sole')): footbodies.add(b)
    ix = {k: [r.names.index(f'{s}_{k}') for s in 'LR' if f'{s}_{k}' in r.names] for k in ('ankle_pitch', 'ankle_roll', 'hip_pitch', 'hip_roll', 'knee')}
    gdir = m.opt.gravity / np.linalg.norm(m.opt.gravity)
    T = []; state = dict(push_on=None)
    def tick(t):
        mujoco.mj_subtreeVel(m, d)
        com = d.subtree_com[1].copy(); v = d.subtree_linvel[1].copy()
        # CoM projected along gravity onto z=0 (slopes are gravity-rotated, floor stays world-flat)
        s_ = -com[2] / gdir[2]; cp = (com + s_ * gdir)[:2]
        pts = []; slip = 0.0; nf = 0.0; ftw = np.zeros(3)
        for i in range(d.ncon):
            c = d.contact[i]; b1, b2 = m.geom_bodyid[c.geom1], m.geom_bodyid[c.geom2]
            if b1 == 0 or b2 == 0:
                ob = b2 if b1 == 0 else b1
                f6 = np.zeros(6); mujoco.mj_contactForce(m, d, i, f6)
                if f6[0] <= 0: continue
                pts.append(c.pos[:2].copy()); nf += f6[0]
                fr = c.frame.reshape(3, 3); ftw += f6[1] * fr[1] + f6[2] * fr[2]
        slip = float(np.linalg.norm(ftw[:2]) / max(nf, 1e-6))
        H = hull(np.array(pts)) if len(pts) >= 3 else np.array(pts)
        w = math.sqrt(9.80665 / max(com[2], 0.1)); xi = cp + v[:2] / w
        mc, nc = margin(H, cp); mx, nx = margin(H, xi)
        tc = np.abs(r.tau_cmd); st_ = r.stall
        q = d.qpos[r.qadr]; qd = d.qvel[r.vadr]
        lim = np.where(r.tau_cmd * qd > 0, st_ * np.clip(1 - np.abs(qd) / r.w0, 0, 1), st_)
        sat = {k: float(max(tc[j] / max(lim[j], 1e-6) for j in J)) for k, J in ix.items() if J}
        tq = {k: float(max(tc[j] / st_[j] for j in J)) for k, J in ix.items() if J}
        sp = {k: float(max(abs(qd[j]) / r.w0[j] for j in J)) for k, J in ix.items() if J}
        Rw = d.xmat[pid].reshape(3, 3); roll = math.degrees(math.atan2(Rw[2, 1], Rw[2, 2])); pitch = math.degrees(-math.asin(max(-1, min(1, Rw[2, 0]))))
        fv = max(np.linalg.norm(d.cvel[fb[s]][3:5]) for s in 'LR')
        T.append((t, mc, mx, *(nx if mx < 0 else nc), sat['ankle_pitch'], sat['ankle_roll'], sat['hip_pitch'], sat['hip_roll'], sat['knee'],
                  tq['ankle_pitch'], tq['ankle_roll'], sp['ankle_pitch'], roll, pitch, slip, len(pts), float(com[2]), fv, float(r.tilt_deg())))
        if push and state['push_on'] is not None and state['push_on'] <= t < state['push_on'] + push['dur']:
            d.xfrc_applied[pid, :2] = push['F']
        else:
            d.xfrc_applied[pid, :2] = 0
    if hasattr(r, 'tac_stats'):
        for k in r.tac_stats: r.tac_stats[k] = 0
    # push timing: after the last planned landing + delay (stand phase)
    def tk(t):
        ev = [x[0] for x in W.events if x[2] == 'land']
        if push and state['push_on'] is None and len(ev) >= len(st): state['push_on'] = ev[-1] + push.get('delay', 0.8)
        tick(t)
    try:
        log, fell = W.run(st, t_start=e['p'].get('tstart', 0.4), t_end=t_end, on_tick=tk)
        fell = bool(fell) or stack.lost_support(r, log)
    except Exception as ex:
        return dict(err=str(ex)[:120], fell=True)
    T = np.array(T); ev = [x[0] for x in W.events if x[2] == 'land']
    t_last = ev[-1] if ev else 0.0
    tilt = T[:, -1]; end_tilt = float(np.mean(tilt[-20:]))
    passed = (not fell) and end_tilt <= E.END_TILT_DEG
    out = dict(fell=bool(fell), passed=bool(passed), end_tilt=round(end_tilt, 1), n_land=len(ev), n_plan=len(st), t_last=round(t_last, 3), t_end=round(float(T[-1, 0]), 3))
    # failure time: first tick tilt > 15 deg or com z drop, else end
    bad = np.where((tilt > 15) | (T[:, 17] < 0.8 * T[0, 17]))[0]
    tf = float(T[bad[0], 0]) if len(bad) else None
    out['t_fail'] = None if tf is None else round(tf, 3)
    if tf is not None:
        out['phase'] = 'gait' if (len(ev) < len(st) and tf < t_last + 0.05) or tf < t_last else ('stop' if tf < t_last + 0.6 else 'stand')
        k = bad[0]; k0 = max(0, k - 150)
        out['dir'] = ('back' if T[k, 14] < -3 else 'fwd' if T[k, 14] > 3 else '') + ('left' if T[k, 13] > 3 else 'right' if T[k, 13] < -3 else '')
        # mode: slip if friction usage near mu; tip if com proj left polygon with >=1 contact; else trip/other
        w = T[k0:k + 1]
        out['slip_max'] = round(float(w[:, 15].max()), 2)
        out['mc_min'] = round(1000 * float(w[:, 1].min()), 1); out['mx_min'] = round(1000 * float(w[:, 2].min()), 1)
    # stop window: last land -> +0.6 s; stand: +0.6 -> end
    for nm, a, b in (('stop', t_last, t_last + 0.6), ('stand', t_last + 0.6, T[-1, 0])):
        sel = (T[:, 0] >= a) & (T[:, 0] < b) & ((T[:, 0] < tf) if tf else True)
        if sel.sum() < 3: continue
        w = T[sel]
        out[nm] = dict(mc_min=round(1000 * float(w[:, 1].min()), 1), mx_min=round(1000 * float(w[:, 2].min()), 1), mc_med=round(1000*float(np.median(w[:, 1])), 1),
                       ap_sat=round(float(w[:, 5].max()), 2), ar_sat=round(float(w[:, 6].max()), 2), hp_sat=round(float(w[:, 7].max()), 2), hr_sat=round(float(w[:, 8].max()), 2), kn_sat=round(float(w[:, 9].max()), 2),
                       ap_stall=round(float(w[:, 10].max()), 2), ap_stall_p90=round(float(np.percentile(w[:, 10], 90)), 2), ap_spd=round(float(w[:, 12].max()), 2),
                       ap_satfrac=round(float((w[:, 5] >= 0.99).mean()), 3), slip=round(float(w[:, 15].max()), 2), ncon_min=int(w[:, 16].min()), tilt_max=round(float(w[:, -1].max()), 1))
    if trace: out['_T'] = T
    out['lim_pct'] = round(100 * ((r.tac_stats['any'] / r.tac_stats['ticks']) if getattr(r, 'tac_stats', None) and r.tac_stats.get('ticks') else 0), 1)
    return out
def safe(*a, **k):
    try: return run(*a, **k)
    except Exception as ex: return dict(err=str(ex)[:160], fell=True, passed=False)
if __name__ == '__main__':
    import time; t0 = time.time()
    print(json.dumps(run(sys.argv[1], dict(seed=0))), round(time.time() - t0, 1), 's')
