"""Step 6 M2 Speed Push Round 2: Controlled push past 0.90 m/s toward 1.35 m/s starting from s02_fast_0p95 (0.8447 m/s strict).
Practice set seed0 only; held-out refused. All numbers are MuJoCo simulation ESTIMATES."""
import os, sys, json, time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
sys.dont_write_bytecode = True
sys.path.insert(0, '/workspace/unit1_step6')
import step6_10764_runner as R

models = R.load_manifest()
KN_GENTLE = dict(kpg=1.0, kvg=1.0, peak=358.19, w_knee_cut=12.7, w_damp=35.0)
KN_SOFT   = dict(kpg=0.85, kvg=0.90, peak=290.0, w_knee_cut=9.0, w_damp=30.0)

PRESETS = {
    'p1_L46_tm48':        dict(kn=KN_GENTLE, g=dict(L=0.46, n_ramp=6, n_steps=18, t_max=0.48, t_min=0.28, t_ds=0.020), p=dict(lean_per_mps=2.2, heel_deg=8.0, push_deg=3.0)),
    'p2_L48_tm48':        dict(kn=KN_GENTLE, g=dict(L=0.48, n_ramp=6, n_steps=18, t_max=0.48, t_min=0.28, t_ds=0.020), p=dict(lean_per_mps=2.2, heel_deg=8.0, push_deg=3.0)),
    'p3_L50_tm48':        dict(kn=KN_GENTLE, g=dict(L=0.50, n_ramp=8, n_steps=20, t_max=0.48, t_min=0.28, t_ds=0.020), p=dict(lean_per_mps=2.4, heel_deg=8.0, push_deg=3.0)),
    'p4_L46_tm44':        dict(kn=KN_GENTLE, g=dict(L=0.46, n_ramp=6, n_steps=18, t_max=0.44, t_min=0.26, t_ds=0.020), p=dict(lean_per_mps=2.2, heel_deg=8.0, push_deg=3.0)),
    'p5_L48_tm44':        dict(kn=KN_GENTLE, g=dict(L=0.48, n_ramp=8, n_steps=20, t_max=0.44, t_min=0.26, t_ds=0.020), p=dict(lean_per_mps=2.4, heel_deg=8.0, push_deg=3.0)),
    'p6_L50_tm42':        dict(kn=KN_GENTLE, g=dict(L=0.50, n_ramp=8, n_steps=20, t_max=0.42, t_min=0.25, t_ds=0.018), p=dict(lean_per_mps=2.6, heel_deg=8.0, push_deg=3.0)),
    'p7_L52_tm42':        dict(kn=KN_GENTLE, g=dict(L=0.52, n_ramp=8, n_steps=22, t_max=0.42, t_min=0.25, t_ds=0.018), p=dict(lean_per_mps=2.8, heel_deg=8.0, push_deg=3.0)),
    'p8_L54_tm40_1p35':   dict(kn=KN_GENTLE, g=dict(L=0.54, n_ramp=10, n_steps=24, t_max=0.40, t_min=0.24, t_ds=0.015), p=dict(lean_per_mps=2.8, heel_deg=8.0, push_deg=3.0)),
    'p9_L46_tm46_soft':   dict(kn=KN_SOFT,   g=dict(L=0.46, n_ramp=6, n_steps=18, t_max=0.46, t_min=0.28, t_ds=0.020), p=dict(lean_per_mps=2.2, heel_deg=8.0, push_deg=3.0)),
    'p10_L48_tm46_soft':  dict(kn=KN_SOFT,   g=dict(L=0.48, n_ramp=8, n_steps=20, t_max=0.46, t_min=0.28, t_ds=0.020), p=dict(lean_per_mps=2.4, heel_deg=8.0, push_deg=3.0)),
    'p11_L50_tm44_soft':  dict(kn=KN_SOFT,   g=dict(L=0.50, n_ramp=8, n_steps=20, t_max=0.44, t_min=0.26, t_ds=0.018), p=dict(lean_per_mps=2.6, heel_deg=8.0, push_deg=3.0)),
    'p12_L54_tm40_soft':  dict(kn=KN_SOFT,   g=dict(L=0.54, n_ramp=10, n_steps=24, t_max=0.40, t_min=0.24, t_ds=0.015), p=dict(lean_per_mps=2.8, heel_deg=8.0, push_deg=3.0)),
}

TARGETS = ['FS-L-male', 'six_foot_L_ref', 'FS-L-female', 'FS-HD-L-male', 'FS-M-male', 'FS-S-male']

t0 = time.time()
tasks = []
for pname, pr in PRESETS.items():
    for tn in TARGETS:
        tasks.append(dict(models[tn], mode=pname, retune=True, kn_cfg=pr['kn'],
                          g_over=pr['g'], p_over=pr.get('p'), scale_g_over=True, runs=['seed0']))

rows = []
with ProcessPoolExecutor(max_workers=8) as ex:
    for f in as_completed([ex.submit(R.run_subproc, t) for t in tasks]):
        rows.extend(f.result())

json.dump(dict(presets=PRESETS, rows=rows), open('/workspace/unit1_step6/m2/speed_probe2_10764.json', 'w'), indent=2)
print(f"Speed probe R2 done in {time.time()-t0:.0f}s:", flush=True)
by_p = defaultdict(list)
for r in rows: by_p[r['mode']].append(r)
for pn in PRESETS:
    rs = by_p[pn]
    ok = [r for r in rs if not r['fell']]
    st = [r for r in rs if r['strict']]
    vplans = sorted(set(round(r['v_plan'], 2) for r in rs))
    if ok:
        best_r = max(ok, key=lambda x: x['sp'])
        print(f"  {pn:19s}: up={len(ok)}/{len(rs)} st={len(st)}/{len(rs)} v_plan={vplans[0]:.2f}-{vplans[-1]:.2f} "
              f"BEST={best_r['target']} sp={best_r['sp']:.4f} m/s (kn_rms={best_r['knee']['rms']}, kn_w={best_r['knee']['peak_w']}, "
              f"hr_rms={best_r['hip_roll']['rms']}, ap_rms={best_r['ankle_pitch']['rms']})")
    else:
        print(f"  {pn:19s}: up=0/{len(rs)} st=0/{len(rs)} v_plan={vplans[0]:.2f}-{vplans[-1]:.2f} (all fell)")
