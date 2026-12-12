"""Uphill runner (JAD-99, Jade; MuJoCo sim ESTIMATES): runs one controller config over a practice set at one or all sizes with
a process pool (at most 2 workers), appending one JSON line per run. Reproducibility note (OPEN_FLAGS E96): it needs Jade's
pass-8 walk runner files, which are NOT in the repo: walk8.py, w3.py, w4.py, stack.py, try1.py, torque5.py and picks8.json (the
frozen pass-8 A picks), plus the clrfull models. Point PASS8_SNAP_W7 / PASS8_SNAP_WC / PASS8_WORK at them (defaults are
Jade's box paths).

  python3 sim/mujoco/uphill_run.py S,HD  spec.json SET out.jsonl      SET: tune | check | flat | ft075 | ft15 | fd075
  spec.json = {"cfg_name": {"opts": {...}, "rsu": "rsu"|"rsu_nomass"|true, "heel_mm": 0}}   opts = uphill.UP_PICK for the fix

HELD-OUT SETS ARE NOT AVAILABLE HERE: tune / check are uphill.PRACTICE_UP1 / PRACTICE_UP1_CHECK, flat is ROBUST + TUNE of
eval_sets8, ft075 / ft15 are FLOOR_TUNE levels x ROBUST. HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10 and the stair
held-out set cannot be selected."""
import sys, os, json, copy, math
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('PASS8_WORK', '/workspace/jad99/work')
for p_ in (os.environ.get('PASS8_SNAP_W7', '/workspace/jad99/snap/w7'), os.environ.get('PASS8_SNAP_WC', '/workspace/jad99/snap/wc'), WORK, HERE):
    sys.path.insert(0, p_)
import walk8, w3, w4, feas8, stack, gait4 as G4, dcm_walk as DW
import numpy as np, mujoco
import eval_sets8 as E
import uphill as U
PK = json.load(open(os.path.join(WORK, 'picks8.json')))
SZ = ['S', 'HD-S', 'M', 'HD-M', 'L', 'HD']
# J6248P RSU worst-pose joint ratings, docs/mechanical/PARALLEL_ANKLE_RSU.md section 16 (paper ESTIMATE)
RSU = {'S': (40.7, 27.0, 16.0), 'HD-S': (44.7, 28.9, 14.9), 'M': (51.2, 29.3, 14.2), 'HD-M': (56.7, 31.0, 13.4), 'L': (55.5, 39.1, 12.9), 'HD': (56.5, 38.1, 12.9)}
def entry(size, v='A'):
    C = PK['walk'][size][v]; return dict(g=dict(C['g']), p=dict(C['p']), kneeT=C['kneeT'])
def steps_fn(size):
    return lambda r, e: feas8.plan(float(r.com()[2]), w4.half_width(r), e['g'], w4.SCALE[size])
def raise_ankle(r, size, e):
    """Labelled approximation of the RSU ankle: plant ankle pitch / roll stall raised to the J6248P worst-pose joint
    torque, no-load speed to the RSU joint speed; the controller's ankle CoP budget is held at its serial value."""
    pn, rn, wn = RSU[size]
    ia = r.idx['L_ankle_pitch']; s0 = float(r.stall[ia])
    for i, n in enumerate(r.names):
        if n[:2] in ('L_', 'R_') and n.endswith('ankle_pitch'):
            r.stall[i] = pn; r.w0[i] = max(r.w0[i], wn)
        elif n[:2] in ('L_', 'R_') and n.endswith('ankle_roll'):
            r.stall[i] = rn; r.w0[i] = max(r.w0[i], wn)
    e['p']['ankle_budget'] = e['p'].get('ankle_budget', DW.DEFAULT['ankle_budget']) * s0 / pn
    return s0
def walk(size, e, pv=None, floor=None, rsu=False, t_end=3.0, diag=True, opts=None, oracle=None, mu_x=1.0, model=None, heel_mm=0.0):
    pv = dict(pv or {}); e = copy.deepcopy(e)
    if mu_x != 1.0: pv['mu'] = pv.get('mu', 1.0) * mu_x
    if not hasattr(w3, '_up_orig'): w3._up_orig = (w3.MODELS, w3.install_servo)
    w3.MODELS, w3.install_servo = w3._up_orig
    if model:
        import rsu_ankle
        w3.MODELS = os.path.join('' + os.environ.get('RSU_MODELS', '/workspace/parallel-ankle-sim/models_rsu') + '', model)
        def inst(r, _o=w3._up_orig[1]):
            _o(r); rsu_ankle.install(r, size)
        w3.install_servo = inst
    def build(e_):
        r = w3.mk(size, True, None, 'clrfull'); w3.apply_pert(r, e_, pv)
        if floor:
            for fam, lv in floor:
                if fam == 'grav2': r.m.opt.gravity[:] = E.gravity_slope(lv[0], lv[1])
                elif fam == 'mu_abs':
                    import floor_generalization8 as F8; F8.apply_floor(r.m, ('friction', lv))
            mujoco.mj_forward(r.m, r.d)
        s_ser = raise_ankle(r, size, e_) if rsu else None
        if heel_mm:
            for g_ in r.foot_col_all if hasattr(r, 'foot_col_all') else r.foot_col:
                r.m.geom_size[g_][0] += 0.0005 * heel_mm; r.m.geom_pos[g_][0] -= 0.0005 * heel_mm
            mujoco.mj_forward(r.m, r.d)
        W = DW.Walker(r, e_['p'], seed=pv.get('seed', 0)); W.settle()
        return r, W
    r, W = build(e)
    est = None
    if opts is not None:
        # the slope estimate is taken on a CLONE of the robot (same model, perturbation, floor and settle), so the walk robot
        # itself is untouched and a level-floor run is bit-identical with the option off
        r2, W2 = build(copy.deepcopy(e))
        q_hold = r2.q_stand + r2.toe_compensation(r2.q_stand)
        if oracle is None:
            p2, g2, est = U.slope_aware_plan(r2, q_hold, e['p'], e['g'], opts, seed=pv.get('seed', 0))
        else:       # ablation only: true slope instead of the estimate
            est = U.estimate_slope(r2, q_hold, seed=pv.get('seed', 0))
            p2, g2 = U.apply(e['p'], e['g'], math.radians(oracle), float(r2.com()[2]), opts)
        del r2, W2
        e['p'], e['g'] = p2, g2
        W.P = dict(DW.DEFAULT, **p2)
    st, info = steps_fn(size)(r, e)
    pr = w3.Probe(r); tilts = []
    m, d = r.m, r.d
    names = r.names
    iap = [r.idx['L_ankle_pitch'], r.idx['R_ankle_pitch']]
    acc = dict(sat_ap=0, ticks=0, slip=0.0, stub=0, pitch=[], tcmd_ap=0.0)
    fb = {s: r.body(f'{s}_foot') for s in 'LR'}
    def tick(t):
        pr.tick(t); tilts.append(float(r.tilt_deg()))
        if not diag: return
        acc['ticks'] += 1
        ff, cop, _ = r.foot_forces()
        for k, s in enumerate('LR'):
            i = iap[k]
            if ff[s] > 20:
                if abs(r.tau_cmd[i]) >= 0.99 * r.stall[i]: acc['sat_ap'] += 1
                acc['tcmd_ap'] = max(acc['tcmd_ap'], abs(float(r.tau_cmd[i])))
                v = np.zeros(6); mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_BODY, fb[s], v, 0)
                acc['slip'] = max(acc['slip'], float(np.hypot(v[3], v[4])) if ff[s] > 0.5 * float(m.body_subtreemass[1]) * 9.8 else 0.0)
        R = d.xmat[1].reshape(3, 3); acc['pitch'].append(math.degrees(math.atan2(-R[2, 0], R[2, 2])))
    if hasattr(r, 'tac_stats'):
        for k in r.tac_stats: r.tac_stats[k] = 0
    log, fell = W.run(st, t_start=e['p'].get('tstart', 0.4), t_end=t_end, on_tick=tick)
    fell = bool(fell) or stack.lost_support(r, log)
    ev = [x[0] for x in W.events if x[2] == 'land']
    t = np.array(log['t']); com = np.asarray(log['com'])
    a, b = G4.steady_window(len(st), info['n_ramp'])
    sp = 0.0
    if not fell and len(ev) > b:
        i0, i1 = np.searchsorted(t, ev[a]), min(len(t) - 1, np.searchsorted(t, ev[b]))
        sp = float((com[i1, 0] - com[i0, 0]) / max(t[i1] - t[i0], 1e-3))
    clr = round(1000 * pr.mn, 1) if pr.mn < 1e8 else None
    et = round(float(np.mean(tilts[-20:])) if tilts else 99.0, 1)
    out = dict(fell=fell, sp=round(sp, 4), clear_mm=clr, end_tilt_deg=et, n_land=len(ev), n_steps=len(st), t_fall=round(float(t[-1]), 2) if len(t) else 0)
    if diag:
        xi = np.asarray(log['xi']); xr = np.asarray(log['xi_ref']); cop = np.asarray(log['cop']); pc = np.asarray(log['p_cmd'])
        ex = xi[:, 0] - xr[:, 0]
        t_sw0 = ev[0] if ev else 1e9
        g = t > e['p'].get('tstart', 0.4)
        out.update(xi_err_mean_mm=round(1000 * float(np.mean(ex[g])), 1) if g.any() else None,
                   xi_err_min_mm=round(1000 * float(np.min(ex)), 1), xi_err_max_mm=round(1000 * float(np.max(ex)), 1),
                   pitch_end=round(acc['pitch'][-1], 1) if acc['pitch'] else None, pitch_min=round(min(acc['pitch']), 1) if acc['pitch'] else None,
                   pitch_max=round(max(acc['pitch']), 1) if acc['pitch'] else None,
                   sat_ap_frac=round(acc['sat_ap'] / max(acc['ticks'], 1), 3), tau_ap_max=round(acc['tcmd_ap'], 2), stall_ap=round(float(r.stall[iap[0]]), 2),
                   slip_max=round(acc['slip'], 3), fell_before_first_land=bool(fell and not ev), lands_before_fall=len(ev))
    if est is not None: out['pitch_hat_deg'] = round(math.degrees(est[0]), 3)
    if diag:
        qa = np.asarray(log['q']); il, ir_ = r.idx['L_ankle_pitch'], r.idx['R_ankle_pitch']
        out['ank_q_min_deg'] = round(float(np.degrees(qa[:, [il, ir_]].min())), 1); out['ank_q_max_deg'] = round(float(np.degrees(qa[:, [il, ir_]].max())), 1)
        net = np.asarray(pr.net); out['ank_tau_net_max'] = round(float(np.abs(net[:, [il, ir_]]).max()), 2) if len(net) else None
        out['rsu_motor_peak'] = round(float(getattr(r, 'rsu_motor_peak', 0.0)), 1)
        g0 = r.foot_col[0]; heel = float(r.m.geom_pos[g0][0] - r.m.geom_size[g0][0]); toe = float(r.m.geom_pos[g0][0] + r.m.geom_size[g0][0])
        out['heel_mm'] = round(1000 * heel, 1); out['toe_mm'] = round(1000 * toe, 1)
        cop = np.asarray(log['cop']); fa = np.asarray(log['fact']); ffv = np.asarray(log['ff'])
        nh = nt = n1 = 0
        for k in range(len(cop)):
            if np.isnan(cop[k][0]): continue
            fl_, fr_ = ffv[k]
            if fl_ > 0.9 * (fl_ + fr_ + 1e-9): ax = fa[k][0]
            elif fr_ > 0.9 * (fl_ + fr_ + 1e-9): ax = fa[k][3]
            else: continue
            n1 += 1; dx = cop[k][0] - ax
            if dx < heel + 0.004: nh += 1
            if dx > toe - 0.004: nt += 1
        out['ss_ticks'] = n1; out['cop_at_heel_pct'] = round(100 * nh / max(n1, 1), 1); out['cop_at_toe_pct'] = round(100 * nt / max(n1, 1), 1)
    out['strict'] = bool((not fell) and clr is not None and clr >= 20.0 and et <= 10.0)
    return out
def safe(*a, **k):
    try: return walk(*a, **k)
    except Exception as ex:
        import traceback; return dict(fell=True, strict=False, err=traceback.format_exc()[-400:])

from multiprocessing import Pool

HEEL = {}
def job(a):
    size, cname, opts, rsu, n, pv, fl = a
    r = safe(size, entry(size), pv, floor=fl, opts=opts, rsu=(rsu is True), model=(rsu if isinstance(rsu, str) else None), diag=bool(int(os.environ.get('DIAG', '0'))), heel_mm=HEEL.get(cname, 0.0))
    return a, r
if __name__ == '__main__':
    HEEL.clear()
    sizes = sys.argv[1].split(','); spec = json.load(open(sys.argv[2])); setname = sys.argv[3]
    HEEL.update({k: v.get('heel_mm', 0.0) for k, v in spec.items()})
    S = dict(tune=U.PRACTICE_UP1, check=U.PRACTICE_UP1_CHECK,
             flat=[(n, pv, None) for n, pv in E.ROBUST + E.TUNE],
             ft075=[(n, pv, [('grav2', (0.75, 0.0))]) for n, pv in E.ROBUST],
             ft15=[(n, pv, [('grav2', (1.5, 0.0))]) for n, pv in E.ROBUST],
             fd075=[(n, pv, [('grav2', (-0.75, 0.0))]) for n, pv in E.ROBUST])[setname]
    J = []
    for s in sizes:
        for cname, c in spec.items():
            if 'sizes' in c and s not in c['sizes']: continue
            J += [(s, cname, c.get('opts'), c.get('rsu', False), n, pv, fl) for n, pv, fl in S]
    print('jobs', len(J), flush=True)
    out = open(sys.argv[4], 'a')
    with Pool(min(2, int(os.environ.get('NP', '2')))) as P:
        for a, r in P.imap_unordered(job, J):
            out.write(json.dumps(dict(size=a[0], cfg=a[1], run=a[4], set=setname, **r)) + '\n'); out.flush()
    print('DONE', flush=True)
