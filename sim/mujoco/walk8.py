"""Walk runner for pass 8 (Jade; sim ESTIMATES): w4.walk with a configurable post-walk stand (t_end) and end tilt,
so a slow fall after the last step is not counted as a hold."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)   # repo copy: was sys.path.insert(0, '/workspace/jad74p7/work'); sys.path.insert(0, '/workspace/jad74p7/repo/sim/mujoco')
os.environ['HONEST'] = '1'
import numpy as np
import mujoco
G0 = np.array([0.0, 0.0, -9.80665])
_rne = mujoco.mj_rne
def _rne_blind(m, d, flg, res):     # as the floor-generalization runner: controller inverse dynamics stay blind to the slope
    g = m.opt.gravity.copy(); m.opt.gravity[:] = G0
    try: _rne(m, d, flg, res)
    finally: m.opt.gravity[:] = g
mujoco.mj_rne = _rne_blind
import w3, w4, stack, gait4 as G4, dcm_walk as DW
import floor_generalization8 as F8
import eval_sets8 as E
def walk(size, e, pv=None, t_end=1.5, steps_fn=None, ank='clrfull', pre=None, floor=None):
    pv = pv or {}
    r = w3.mk(size, True, None, ank); w3.apply_pert(r, e, pv)
    if floor:
        floors = floor if isinstance(floor, list) else [floor]
        for fl in floors:
            fam, lv = fl
            if fam == "grav2":
                r.m.opt.gravity[:] = E.gravity_slope(lv[0], lv[1])
            elif fam == "mu_abs":
                F8.apply_floor(r.m, ("friction", lv))
            else:
                F8.apply_floor(r.m, fl)
        mujoco.mj_forward(r.m, r.d)
    if pre: pre(r, e)
    W = DW.Walker(r, e['p'], seed=pv.get('seed', 0)); W.settle()
    st, info = (steps_fn or w4.steps_for)(r, e)
    pr = w3.Probe(r); tilts = []
    def tick(t):
        pr.tick(t); tilts.append(float(r.tilt_deg()))
    if hasattr(r, 'tac_stats'):
        for k in r.tac_stats: r.tac_stats[k] = 0
    log, fell = W.run(st, t_start=e['p'].get('tstart', 0.4), t_end=t_end, on_tick=tick)
    fell = bool(fell) or stack.lost_support(r, log)
    ev = [x[0] for x in W.events if x[2] == 'land']
    a, b = G4.steady_window(len(st), info['n_ramp'])
    sp = 0.0
    if not fell and len(ev) > b:
        t = np.array(log['t']); com = np.asarray(log['com'])
        i0, i1 = np.searchsorted(t, ev[a]), min(len(t) - 1, np.searchsorted(t, ev[b]))
        sp = float((com[i1, 0] - com[i0, 0]) / max(t[i1] - t[i0], 1e-3))
    import torque5 as T5
    act = T5.activation(r) if hasattr(r, 'tac_stats') else {}
    clr = round(1000 * pr.mn, 1) if pr.mn < 1e8 else None
    return dict(fell=fell, sp=round(sp, 4), v_plan=round(info['v_plan'], 4), L_ss=round(info['L_steady'], 4), T_ss=round(info['T_steady'], 4),
                clear_mm=clr, end_tilt_deg=round(float(np.mean(tilts[-20:])) if tilts else 99.0, 1), lim_pct=round(100 * act.get('any', 0.0), 1))
def safe(*a, **k):
    try:
        return walk(*a, **k)
    except Exception as ex:
        return dict(fell=True, sp=0.0, clear_mm=None, end_tilt_deg=99.0, err=str(ex)[:160])
