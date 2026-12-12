"""Pass 4 walk runner (Jade): w3 models / perturbations / probe, footsteps from sim/mujoco/gait4.py (stride ramp +
energy-aware LIPM step timing). Speed: steady-state CoM speed between the touchdowns after the ramp (gait4.steady_window),
and the whole-walk average (same as pass 3) for comparison."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)   # repo copy: was sys.path.insert(0, '/workspace/jad74p7/work')
import numpy as np
import w3, stack
import gait4 as G4, dcm_walk as DW
SCALE = {'S': 1.0, 'HD-S': 1.075, 'M': 1.15, 'HD-M': 1.225, 'L': 1.3, 'HD': 1.3}

def half_width(r):
    _, _, feet, _ = r.stand_kinematics()
    return abs(feet['L'][0][1] - feet['R'][0][1])

def steps_for(r, e):
    zc = float(r.com()[2])
    st, info = G4.plan(zc, half_width(r), e['g'], SCALE[r.meta['size']] if hasattr(r, 'meta') and 'size' in r.meta else 1.0)
    return st, info

def walk(size, e, pv=None, honest=False, smul=None, ank=None):
    pv = pv or {}
    r = w3.mk(size, honest, smul, ank); w3.apply_pert(r, e, pv)
    W = DW.Walker(r, e['p'], seed=pv.get('seed', 0)); W.settle()
    st, info = steps_for(r, e)
    pr = w3.Probe(r)
    log, fell = W.run(st, t_start=e['p'].get('tstart', 0.4), on_tick=pr.tick)
    fell = bool(fell) or stack.lost_support(r, log)
    sp_all = stack.speed(W, log, fell, e['p'])
    sp_ss = 0.0
    ev = [x[0] for x in W.events if x[2] == 'land']
    a, b = G4.steady_window(len(st), info['n_ramp'])
    if not fell and len(ev) > b:
        t = np.array(log['t']); com = np.asarray(log['com'])
        i0, i1 = np.searchsorted(t, ev[a]), min(len(t) - 1, np.searchsorted(t, ev[b]))
        sp_ss = float((com[i1, 0] - com[i0, 0]) / max(t[i1] - t[i0], 1e-3))
    clr = round(1000 * pr.mn, 1) if pr.mn < 1e8 else None
    return dict(fell=fell, sp=round(sp_ss, 4), sp_all=round(sp_all, 4), v_plan=round(info['v_plan'], 4),
                L_ss=round(info['L_steady'], 4), T_ss=round(info['T_steady'], 4), clear_mm=clr, torque=pr.torque(fell),
                events=len(W.events))
