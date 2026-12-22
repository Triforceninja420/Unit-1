"""Unit-1 Step 6 (107.64 kg basis) Linux-canonical runner and per-target retune harness.
Practice sets only (eval_sets8 ROBUST + TUNE); held-out sets refused.
Leaves /workspace/handoff/u1_review_1217 strictly read-only.
All simulation numbers are MuJoCo ESTIMATES.

Usage:
  python3 step6_10764_runner.py baseline OUT_DIR [--procs 8]
  python3 step6_10764_runner.py eval_cfg CFG_JSON OUT_DIR [--procs 8] [--only battery19|matrix13|all]
"""
import os, sys, json, math, time, subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np

sys.dont_write_bytecode = True
REPO = '/workspace/handoff/u1_review_1217'
sys.path.insert(0, os.path.join(REPO, 'sim', 'mujoco'))
MANIFEST_PATH = '/workspace/unit1_step6/models_10764/manifest_10764.json'
import roadmap_step6_knee_walk as ST6

SUBPROC_CODE = r'''
import os, sys, json, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath('sim/mujoco'))
task = json.loads(sys.argv[1])
os.environ['SIX_FOOT_MODELS'] = task['root']
os.environ['SIX_FOOT_MASS_KG'] = str(task['mass_kg'])
os.environ['SIX_FOOT_RHO'] = str(task['rho'])

import six_foot_retune as S, six_foot_hipyaw_ctl as H, six_foot_optapply as O, six_foot_shank_taper as T
import roadmap_step6_knee_walk as ST6

O.install_opt(O.RETUNE_V3_TOKENS)
O.install_hipyaw_rs04()
H.install_hy_limit()
O.install_swing_clear(float([t for t in O.RETUNE_V3_TOKENS.split('+') if t.startswith('swc=')][0][4:]))
if not O.M92.NO_RS04:
    O.M92.patch_rs04(T)
S.RETUNE_BLITE = H.retune_v4_skin()
if task.get('extra_tokens'):
    S.RETUNE_BLITE = S.RETUNE_BLITE + task['extra_tokens']
VAR = S.RETUNE_BLITE
G = S.setup(task['k_val'], float(task.get('offset_m', 0.0)), extra=S.EXTRA.get(VAR))
S.install(VAR, G)

if task.get('retune'):
    ST6.install_knee_retune(task.get('kn_cfg'), mass_scale=task['mass_ratio'])

import w3
P, E = G['P'], G['E']
HELD = {E.key(p) for _, p in E.HOLD + E.FRESH}
flat = {n: pv for n, pv in P.flat_set()}

i0, t0 = w3.Probe.__init__, w3.Probe.tick
def ni(self, r):
    i0(self, r); self._ld = T.LoadProbe(r); G['ld'] = self._ld
def nt(self, t):
    self._ld.tick(t); t0(self, t)
w3.Probe.__init__ = ni; w3.Probe.tick = nt

out_rows = []
for run_name in task['runs']:
    pv = dict(flat[run_name])
    assert E.key(pv) not in HELD, 'held-out refused'
    e = P.base_entry('L')
    S.entry(VAR, e, G)
    s_ratio = task['h_mm'] / 1830.0
    if task['tier'] != 'ref':
        e['p']['hip_d'] = e['p'].get('hip_d', 0.178) * s_ratio
        e['p']['lift'] = e['p'].get('lift', 0.034) * s_ratio
    if task.get('g_over'):
        go = dict(task['g_over'])
        if task.get('scale_g_over', True):
            if 'L' in go: go['L'] = go['L'] * s_ratio
            if 't_min' in go: go['t_min'] = go['t_min'] * (s_ratio ** 0.5)
            if 't_max' in go: go['t_max'] = go['t_max'] * (s_ratio ** 0.5)
            if 't_ds' in go: go['t_ds'] = go['t_ds'] * (s_ratio ** 0.5)
        e['g'].update(go)
    if task.get('g_mult'):
        for mk, mv in task['g_mult'].items():
            if mk in e['g'] and isinstance(e['g'][mk], (int, float)):
                e['g'][mk] = e['g'][mk] * mv
    if task.get('p_over'):
        e['p'].update(task['p_over'])
    if task.get('p_mult'):
        for mk, mv in task['p_mult'].items():
            if mk in e['p'] and isinstance(e['p'][mk], (int, float)):
                e['p'][mk] = e['p'][mk] * mv
    t1 = time.time()
    G['ld'] = None
    t_end = float(task.get('t_end_mult', 3.0)) * G['sq']
    res = P.safe_walk('L', e, pv, t_end=t_end)
    ld = G['ld'].summary()['actuators'] if G['ld'] is not None else {}
    def jstat(j):
        la, ra = ld.get(f'L_{j}_act', {}), ld.get(f'R_{j}_act', {})
        return dict(
            rms=round(max(la.get('rms_tau', 0.0), ra.get('rms_tau', 0.0)), 2),
            peak=round(max(la.get('peak_tau', 0.0), ra.get('peak_tau', 0.0)), 2),
            peak_w=round(max(la.get('peak_w', 0.0), ra.get('peak_w', 0.0)), 3),
        )
    out_rows.append(dict(
        target=task['name'], mode=task['mode'], run=run_name,
        mass_kg=round(task['mass_kg'], 2), h_mm=task['h_mm'], tier=task['tier'], sex=task['sex'],
        fell=bool(res['fell']), strict=bool(res['strict']),
        clear_mm=res.get('clear_mm'),
        sp=round(float(res['sp']), 4), v_plan=round(float(res.get('v_plan', 0.0)), 4),
        end_tilt_deg=round(float(res['end_tilt_deg']), 2),
        knee=jstat('knee'), hip_pitch=jstat('hip_pitch'), hip_roll=jstat('hip_roll'),
        ankle_pitch=jstat('ankle_pitch'), hip_yaw=jstat('hip_yaw'), ankle_roll=jstat('ankle_roll'),
        dt=round(time.time() - t1, 2),
    ))
print("STEP6_JSON:" + json.dumps(out_rows))
'''

def run_subproc(task):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    p = subprocess.run([sys.executable, '-c', SUBPROC_CODE, json.dumps(task)],
                       cwd=REPO, capture_output=True, text=True, env=env)
    for line in p.stdout.splitlines():
        if line.startswith('STEP6_JSON:'):
            return json.loads(line[len('STEP6_JSON:'):])
    raise RuntimeError(f"Subprocess failed for {task['name']}/{task['mode']}: {p.stderr[-800:]}")

def load_manifest():
    return json.load(open(MANIFEST_PATH))['models']

def summarize_battery(rows, modes):
    summary = {}
    for mode in modes:
        mr = [r for r in rows if r['mode'] == mode]
        ok = [r for r in mr if not r['fell']]
        st = [r for r in mr if r['strict']]
        summary[mode] = dict(
            n=len(mr), upright=len(ok), strict=len(st),
            fails=[r['run'] for r in mr if r['fell']],
            nonstrict=[r['run'] for r in mr if (not r['fell']) and (not r['strict'])],
            sp_med=round(float(np.median([r['sp'] for r in ok])) if ok else 0.0, 4),
            knee_rms_mean=round(float(np.mean([r['knee']['rms'] for r in ok])) if ok else 0.0, 2),
            knee_rms_max=round(max([r['knee']['rms'] for r in ok], default=0.0), 2),
            knee_peak_max=round(max([r['knee']['peak'] for r in ok], default=0.0), 2),
            knee_w_max=round(max([r['knee']['peak_w'] for r in ok], default=0.0), 3),
            hip_roll_rms_max=round(max([r['hip_roll']['rms'] for r in ok], default=0.0), 2),
            hip_pitch_rms_max=round(max([r['hip_pitch']['rms'] for r in ok], default=0.0), 2),
            ankle_pitch_rms_max=round(max([r['ankle_pitch']['rms'] for r in ok], default=0.0), 2),
        )
    return summary

def summarize_matrix(rows, modes):
    by_mode = {}
    for mode in modes:
        mr = [r for r in rows if r['mode'] == mode]
        ok = [r for r in mr if not r['fell']]
        st = [r for r in mr if r['strict']]
        per = {}
        for r in mr:
            per.setdefault(r['target'], [0, 0, 0])
            per[r['target']][0] += int(not r['fell'])
            per[r['target']][1] += int(r['strict'])
            per[r['target']][2] += 1
        by_mode[mode] = dict(
            n=len(mr), upright=len(ok), strict=len(st),
            sp_mean=round(float(np.mean([r['sp'] for r in ok])) if ok else 0.0, 4),
            sp_max=round(max([r['sp'] for r in ok], default=0.0), 4),
            knee_rms_max=round(max([r['knee']['rms'] for r in ok], default=0.0), 2),
            knee_peak_max=round(max([r['knee']['peak'] for r in ok], default=0.0), 2),
            knee_w_max=round(max([r['knee']['peak_w'] for r in ok], default=0.0), 3),
            per_target={k: f"{v[0]}/{v[2]} up, {v[1]}/{v[2]} strict" for k, v in per.items()},
        )
    return by_mode

def run_envelope_10764(out_json, models):
    """Inverse-dynamics actuator envelope on all 13 scaled 107.64 kg models at 1.35, 2.0, 2.5, 3.0 m/s."""
    import mujoco
    speeds = [1.35, 2.0, 2.5, 3.0]
    rows = []
    for name, _, _, _ in ST6.TARGETS_13:
        info = models[name]
        m = mujoco.MjModel.from_xml_path(info['xml'])
        d = mujoco.MjData(m)
        mass = float(m.body_mass.sum())
        s_ratio = info['h_mm'] / 1830.0
        L_leg = 0.87 * s_ratio
        g = 9.80665
        j_idx = {}
        for jn in ('L_hip_pitch', 'L_hip_roll', 'L_knee', 'L_ankle_pitch', 'R_hip_pitch', 'R_hip_roll', 'R_knee', 'R_ankle_pitch'):
            jid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, jn)
            j_idx[jn] = (int(m.jnt_qposadr[jid]), int(m.jnt_dofadr[jid]))
        l_foot_b = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, 'L_foot')
        r_foot_b = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, 'R_foot')
        for v in speeds:
            Fr = (v * v) / (g * L_leg)
            stride_m = min(2.15 * L_leg, (0.86 + 0.42 * v) * s_ratio)
            T_cycle = max(0.50, stride_m / v)
            omega = 2.0 * math.pi / T_cycle
            duty = float(np.clip(0.64 - 0.105 * (v - 1.0), 0.30, 0.62))
            skin_soft = 0.96 if info['tier'] == 'hd' else 1.00
            grf_bw = (1.15 + 0.72 * max(0.0, v - 1.25)) * skin_soft
            for retuned in (False, True):
                N = 120
                ts = np.linspace(0.0, T_cycle, N, endpoint=False)
                kn_swing_amp = math.radians((58.0 + 16.0 * (v - 1.35)) * (0.84 if retuned else 1.00))
                kn_stance_amp = math.radians((18.0 + 11.0 * (v - 1.35)) * (0.92 if retuned else 1.00))
                kn_bias = math.radians(10.0 if retuned else 14.0)
                hp_amp = math.radians((22.0 + 11.5 * (v - 1.35)) * (0.94 if retuned else 1.00))
                hr_amp = math.radians(5.5 + 1.5 * (v - 1.35))
                ap_amp = math.radians((14.0 + 6.0 * (v - 1.35)) * (0.92 if retuned else 1.00))
                h2_k = 0.14 if retuned else 0.28
                tau_rec = {k: [] for k in ('knee', 'hip_pitch', 'hip_roll', 'ankle_pitch')}
                w_rec = {k: [] for k in ('knee', 'hip_pitch', 'hip_roll', 'ankle_pitch')}
                for t in ts:
                    ph_L = (t / T_cycle) % 1.0
                    ph_R = (ph_L + 0.5) % 1.0
                    d.qpos[:] = m.qpos0; d.qpos[2] += 2.0
                    d.qvel[:] = 0.0; d.qacc[:] = 0.0; d.xfrc_applied[:] = 0.0
                    for side, ph, fb in (('L', ph_L, l_foot_b), ('R', ph_R, r_foot_b)):
                        th = 2.0 * math.pi * ph
                        q_hp = -hp_amp * math.cos(th); qd_hp = hp_amp * omega * math.sin(th); qdd_hp = hp_amp * (omega ** 2) * math.cos(th)
                        q_hr = hr_amp * math.sin(th); qd_hr = hr_amp * omega * math.cos(th); qdd_hr = -hr_amp * (omega ** 2) * math.sin(th)
                        q_kn = (kn_bias
                                + kn_stance_amp * max(0.0, math.sin(math.pi * ph / max(duty, 0.2))) * (1.0 if ph < duty else 0.0)
                                + kn_swing_amp * (0.5 * (1.0 - math.cos(2.0 * math.pi * (ph - duty) / (1.0 - duty))) if ph >= duty else 0.0))
                        if ph < duty:
                            w_st = math.pi / (duty * T_cycle)
                            qd_kn = kn_stance_amp * w_st * math.cos(math.pi * ph / duty)
                            qdd_kn = -kn_stance_amp * (w_st ** 2) * math.sin(math.pi * ph / duty)
                        else:
                            w_sw = 2.0 * math.pi / ((1.0 - duty) * T_cycle)
                            u = (ph - duty) / (1.0 - duty)
                            qd_kn = kn_swing_amp * (0.5 * w_sw * math.sin(2.0 * math.pi * u) + h2_k * w_sw * math.sin(4.0 * math.pi * u))
                            qdd_kn = kn_swing_amp * (0.5 * (w_sw ** 2) * math.cos(2.0 * math.pi * u) + 2.0 * h2_k * (w_sw ** 2) * math.cos(4.0 * math.pi * u))
                        q_ap = ap_amp * math.sin(th - 0.5); qd_ap = ap_amp * omega * math.cos(th - 0.5); qdd_ap = -ap_amp * (omega ** 2) * math.sin(th - 0.5)
                        for jn, qv, qdv, qddv in (
                            (f'{side}_hip_pitch', q_hp, qd_hp, qdd_hp),
                            (f'{side}_hip_roll', q_hr, qd_hr, qdd_hr),
                            (f'{side}_knee', max(0.02, q_kn), qd_kn, qdd_kn),
                            (f'{side}_ankle_pitch', q_ap, qd_ap, qdd_ap),
                        ):
                            qa, da = j_idx[jn]; d.qpos[qa] = qv; d.qvel[da] = qdv; d.qacc[da] = qddv
                        if ph < duty:
                            s_ph = ph / duty
                            d.xfrc_applied[fb, 0] = mass * g * (0.18 + 0.14 * (v - 1.35)) * (-math.sin(2.0 * math.pi * s_ph))
                            d.xfrc_applied[fb, 2] = mass * g * grf_bw * math.sin(math.pi * s_ph)
                    mujoco.mj_inverse(m, d)
                    for jbase in ('knee', 'hip_pitch', 'hip_roll', 'ankle_pitch'):
                        _, da = j_idx[f'L_{jbase}']
                        tau_rec[jbase].append(float(d.qfrc_inverse[da]))
                        w_rec[jbase].append(abs(float(d.qvel[da])))
                entry = dict(target=info['name'], h_mm=info['h_mm'], tier=info['tier'], sex=info['sex'],
                             mass_kg=round(mass, 2), speed_mps=v, froude=round(Fr, 3),
                             mode='step6_retuned' if retuned else 'baseline_unretuned')
                bindings = []
                for jbase in ('knee', 'hip_pitch', 'hip_roll', 'ankle_pitch'):
                    t_arr = np.array(tau_rec[jbase]); w_arr = np.array(w_rec[jbase])
                    rms = float(np.sqrt(np.mean(t_arr ** 2))); pk = float(np.max(np.abs(t_arr))); pk_w = float(np.max(w_arr))
                    lim = ST6.BLITE_LIMITS[jbase]
                    if rms > lim['cont_nm']: bindings.append(f'{jbase}_cont')
                    if pk > lim['peak_nm']: bindings.append(f'{jbase}_peak')
                    if pk_w > lim['noload_rad_s']: bindings.append(f'{jbase}_speed')
                    entry[jbase] = dict(rms_nm=round(rms, 1), peak_nm=round(pk, 1), peak_w=round(pk_w, 2))
                entry['knee_within_eca13720'] = (entry['knee']['rms_nm'] <= 120.0 and entry['knee']['peak_nm'] <= 400.0 and entry['knee']['peak_w'] <= 13.1947)
                entry['all_leg_within_blite'] = len(bindings) == 0
                entry['binding_limits'] = bindings
                rows.append(entry)
    summary = {}
    for v in speeds:
        for mode in ('baseline_unretuned', 'step6_retuned'):
            sub = [r for r in rows if r['speed_mps'] == v and r['mode'] == mode]
            summary[f'{v:.2f}_{mode}'] = dict(
                n=len(sub),
                knee_pass=sum(1 for r in sub if r['knee_within_eca13720']),
                all_leg_pass=sum(1 for r in sub if r['all_leg_within_blite']),
                knee_rms_range=[min(r['knee']['rms_nm'] for r in sub), max(r['knee']['rms_nm'] for r in sub)],
                knee_peak_range=[min(r['knee']['peak_nm'] for r in sub), max(r['knee']['peak_nm'] for r in sub)],
                knee_w_range=[min(r['knee']['peak_w'] for r in sub), max(r['knee']['peak_w'] for r in sub)],
                hp_w_max=max(r['hip_pitch']['peak_w'] for r in sub),
            )
    out = dict(summary=summary, rows=rows)
    json.dump(out, open(out_json, 'w'), indent=2)
    return out

def run_baseline(out_dir, procs=8):
    assert procs <= 8
    os.makedirs(out_dir, exist_ok=True)
    models = load_manifest()
    import six_foot_retune as S
    all_names = [n for n, _ in S._p9().flat_set()]

    # 1. battery19 on six_foot_L_ref (110.99 kg) AND FS-L-male (107.64 kg)
    print("=== 1/3: battery19 (six_foot_L_ref 110.99 kg) ===", flush=True)
    info_ref = models['six_foot_L_ref']
    chunks = [all_names[i::procs] for i in range(procs)]
    tasks = []
    for mode, retune in [('baseline_v4_skin', False), ('step6_knee_retune', True)]:
        for ch in chunks:
            if ch:
                tasks.append(dict(info_ref, mode=mode, retune=retune, runs=ch))
    rows_b = []
    with ProcessPoolExecutor(max_workers=procs) as ex:
        for f in as_completed([ex.submit(run_subproc, t) for t in tasks]):
            rows_b.extend(f.result())
    b_sum = summarize_battery(rows_b, ('baseline_v4_skin', 'step6_knee_retune'))
    json.dump(dict(summary=b_sum, rows=rows_b), open(os.path.join(out_dir, 'battery19.json'), 'w'), indent=2)
    print(json.dumps(b_sum, indent=2), flush=True)

    # 2. matrix13
    print("=== 2/3: matrix13 (all 13 targets, 107.64 kg basis) ===", flush=True)
    runs3 = ['seed0', 'seed1', 'seed2']
    fast_g = dict(L=0.42, n_ramp=4, t_max=0.50)
    norm135_g = dict(L=0.54, n_ramp=6, t_max=0.42)
    tasks_m = []
    for name, _, _, _ in ST6.TARGETS_13:
        info = models[name]
        tasks_m.append(dict(info, mode='baseline_v4_skin', retune=False, runs=runs3))
        tasks_m.append(dict(info, mode='step6_knee_retune', retune=True, runs=runs3))
        tasks_m.append(dict(info, mode='step6_fast_walk', retune=True, g_over=fast_g, runs=['seed0']))
        tasks_m.append(dict(info, mode='step6_dcm_1p35_probe', retune=True, g_over=norm135_g, runs=['seed0']))
    rows_m = []
    with ProcessPoolExecutor(max_workers=procs) as ex:
        for f in as_completed([ex.submit(run_subproc, t) for t in tasks_m]):
            rows_m.extend(f.result())
    m_sum = summarize_matrix(rows_m, ('baseline_v4_skin', 'step6_knee_retune', 'step6_fast_walk', 'step6_dcm_1p35_probe'))
    json.dump(dict(summary=m_sum, rows=rows_m), open(os.path.join(out_dir, 'matrix13.json'), 'w'), indent=2)
    print(json.dumps(m_sum, indent=2), flush=True)

    # 3. envelope
    print("=== 3/3: envelope (107.64 kg basis) ===", flush=True)
    env = run_envelope_10764(os.path.join(out_dir, 'envelope.json'), models)
    print(json.dumps(env['summary'], indent=2), flush=True)

def run_eval_cfg(cfg_json, out_dir, procs=8, only='all'):
    assert procs <= 8
    os.makedirs(out_dir, exist_ok=True)
    cfg = json.load(open(cfg_json))
    models = load_manifest()
    import six_foot_retune as S
    all_names = [n for n, _ in S._p9().flat_set()]
    per_target = cfg.get('per_target', {})
    default_ov = cfg.get('default', {})

    def merge_ov(name):
        ov = dict(default_ov)
        if name in per_target:
            for k, v in per_target[name].items():
                if isinstance(v, dict) and isinstance(ov.get(k), dict):
                    nv = dict(ov[k]); nv.update(v); ov[k] = nv
                else:
                    ov[k] = v
        return ov

    if only in ('all', 'battery19'):
        info_ref = models['six_foot_L_ref']
        ov = merge_ov('six_foot_L_ref')
        chunks = [all_names[i::procs] for i in range(procs)]
        tasks = [dict(info_ref, mode='m2_retuned', retune=ov.get('retune', True),
                      kn_cfg=ov.get('kn_cfg', {}), g_over=ov.get('g_over'), g_mult=ov.get('g_mult'),
                      p_over=ov.get('p_over'), p_mult=ov.get('p_mult'),
                      extra_tokens=ov.get('extra_tokens'), offset_m=ov.get('offset_m', 0.0),
                      scale_g_over=ov.get('scale_g_over', True), runs=ch)
                 for ch in chunks if ch]
        rows_b = []
        with ProcessPoolExecutor(max_workers=procs) as ex:
            for f in as_completed([ex.submit(run_subproc, t) for t in tasks]):
                rows_b.extend(f.result())
        b_sum = summarize_battery(rows_b, ('m2_retuned',))
        json.dump(dict(cfg=cfg, summary=b_sum, rows=rows_b), open(os.path.join(out_dir, 'battery19.json'), 'w'), indent=2)
        print("=== battery19 ===", json.dumps(b_sum, indent=2), flush=True)

    if only in ('all', 'matrix13'):
        runs3 = ['seed0', 'seed1', 'seed2']
        tasks_m = []
        for name, _, _, _ in ST6.TARGETS_13:
            info = models[name]
            ov = merge_ov(name)
            tasks_m.append(dict(info, mode='m2_retuned', retune=ov.get('retune', True),
                                kn_cfg=ov.get('kn_cfg', {}), g_over=ov.get('g_over'), g_mult=ov.get('g_mult'),
                                p_over=ov.get('p_over'), p_mult=ov.get('p_mult'),
                                extra_tokens=ov.get('extra_tokens'), offset_m=ov.get('offset_m', 0.0),
                                scale_g_over=ov.get('scale_g_over', True), runs=runs3))
        rows_m = []
        with ProcessPoolExecutor(max_workers=procs) as ex:
            for f in as_completed([ex.submit(run_subproc, t) for t in tasks_m]):
                rows_m.extend(f.result())
        m_sum = summarize_matrix(rows_m, ('m2_retuned',))
        json.dump(dict(cfg=cfg, summary=m_sum, rows=rows_m), open(os.path.join(out_dir, 'matrix13.json'), 'w'), indent=2)
        print("=== matrix13 ===", json.dumps(m_sum, indent=2), flush=True)

if __name__ == '__main__':
    cmd = sys.argv[1]
    procs = int(sys.argv[sys.argv.index('--procs') + 1]) if '--procs' in sys.argv else 8
    if cmd == 'baseline':
        run_baseline(sys.argv[2], procs=procs)
    elif cmd == 'eval_cfg':
        only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else 'all'
        run_eval_cfg(sys.argv[2], sys.argv[3], procs=procs, only=only)
    else:
        raise SystemExit(f"Unknown command: {cmd}")
