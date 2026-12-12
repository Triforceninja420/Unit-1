"""Quick fix screen on PRACTICE conditions only (Jade, sim ESTIMATES): flat ROBUST+TUNE, FLOOR_TUNE x ROBUST,
slope_episodes(2.0), practice pushes on ROBUST. No HOLD / FRESH / FLOOR_EVAL / eval_sets9."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, mujoco, l_standing_diag as D, eval_sets8 as E
from multiprocessing import Pool
MASS = {"S": 15.52, "HD-S": 17.57, "M": 17.64, "HD-M": 20.45, "L": 20.43, "HD": 21.84}   # kg, pass-8 models (geo run, Dec 11)
def ballast(kg, where):
    def f(r):
        m = r.m
        ids = [b for b in range(m.nbody) if (mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, b) or '')[:2] in ('L_', 'R_') and any(k in (mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, b) or '') for k in where)]
        for b in ids: m.body_mass[b] += kg / len(ids)
        mujoco.mj_setConst(m, r.d)
    return f
def comfwd(dx):
    def f(r):
        pid = mujoco.mj_name2id(r.m, mujoco.mjtObj.mjOBJ_BODY, 'pelvis'); r.m.body_ipos[pid][0] += dx
        mujoco.mj_setConst(r.m, r.d)
    return f
def shift(kg):   # move kg from the pelvis/torso into the shanks (same total mass, lower CoM)
    def f(r):
        m = r.m; pid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, 'pelvis'); m.body_mass[pid] -= kg
        ballast(kg, ('shank',))(r)
    return f
HDp = D.PK['walk']['HD']['A']['p']
C = {
 'base': {},
 'HDpick_on_L': dict(src='HD'),
 'vcap0.345': dict(gover=dict(v_cap=0.345)),
 'vcap0.30': dict(gover=dict(v_cap=0.30)),
 'width1.1': dict(gover=dict(w_s=1.1)),
 'tmin_HD': dict(gover=dict(t_min=0.2136, t_ds=0.0205)),
 'imu1': dict(over=dict(stab_imu=1.0)),
 'hip_strat': dict(over=dict(stab_k_hip=[-0.3, 0.0], stab_hip_lim=[4.0, 5.85])),
 'roll_gain': dict(over=dict(stab_k_ank=[6.46, -1.5], stab_ank_lim=[10.0, 10.0])),
 'ank_x8': dict(over=dict(stab_k_ank=[8.0, -0.148], stab_ank_lim=[12.0, 6.0])),
 'stop_timing': dict(over=dict(stop_n=3, rec_gain=0.83, rec_freeze=0.70, stop_ease=0.4)),
 'lean_HD': dict(over=dict(lean_per_mps=5.77)),
 'pre_load': dict(over=dict(pre_ank_deg=-0.9, pre_hip_deg=-0.8)),
 'ballast_shank0.8': dict(model_over=('ballast', 0.8, ('shank',))),
 'shift_torso2shank0.8': dict(model_over=('shift', 0.8)),
 'ankle_stall1.5x': dict(smul={'ankle_pitch': 1.5, 'ankle_roll': 1.5}),
 'lean+vcap': dict(over=dict(lean_per_mps=5.77), gover=dict(v_cap=0.345)),
 'lean+stall1.5': dict(over=dict(lean_per_mps=5.77), smul={'ankle_pitch': 1.5, 'ankle_roll': 1.5}),
 'vcap+stall1.5': dict(gover=dict(v_cap=0.345), smul={'ankle_pitch': 1.5, 'ankle_roll': 1.5}),
 'lean2.9': dict(over=dict(lean_per_mps=2.9)),
 'torso_fwd10': dict(model_over=('comfwd', 0.010)),
 'torso_fwd20': dict(model_over=('comfwd', 0.020)),
 'torso_fwd20+lean': dict(model_over=('comfwd', 0.020), over=dict(lean_per_mps=5.77)),
 'torso_fwd20+vcap': dict(model_over=('comfwd', 0.020), gover=dict(v_cap=0.345)),
 'ankle_w0_2x': dict(smul={'w0:ankle_pitch': 2.0, 'w0:ankle_roll': 2.0}),
}
def conds(size):
    J = [('flat', n, pv, None, None) for n, pv in E.ROBUST + E.TUNE]
    J += [('ftune:' + f, n, pv, fl, None) for f, fl in E.FLOOR_TUNE for n, pv in E.ROBUST]
    J += [('slope2', n, pv, fl, None) for n, pv, fl in E.slope_episodes(2.0)]
    for dv in (0.1, 0.2):
        for dn, u in (('fwd', (1, 0)), ('back', (-1, 0)), ('left', (0, 1)), ('right', (0, -1))):
            J += [(f'push{dv}{dn}', n, pv, None, (dv, u)) for n, pv in E.ROBUST]
    return J
def job(a):
    size, cn, g, n, pv, fl, pu = a
    kw = dict(C[cn]); mo = kw.pop('model_over', None)
    if mo: kw['model_over'] = ballast(mo[1], mo[2]) if mo[0] == 'ballast' else (comfwd(mo[1]) if mo[0] == 'comfwd' else shift(mo[1]))
    push = None
    if pu: M = MASS[size]; push = dict(F=[pu[0] * M * pu[1][0] / 0.1, pu[0] * M * pu[1][1] / 0.1], dur=0.1, delay=0.8)
    res = D.safe(size, pv, floor=fl, push=push, **kw)
    return dict(size=size, cand=cn, group=g, run=n, **{k: res.get(k) for k in ('fell', 'passed', 'end_tilt', 'phase', 'dir', 't_fail', 'mx_min', 'mc_min', 'stop', 'err', 'lim_pct')})
if __name__ == '__main__':
    size = sys.argv[1]; names = sys.argv[2].split(','); out = sys.argv[3]
    J = [(size, cn, *c) for cn in names for c in conds(size)]
    print('jobs', len(J), flush=True)
    with Pool(int(os.environ.get('NP', '6'))) as P:
        R = P.map(job, J, chunksize=3)
    json.dump(R, open(out, 'w'), default=float); print('DONE', flush=True)
