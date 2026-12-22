"""Step 6 M2 Workstream C: Closed-loop speed ladder & grounded-run probe (0.90 -> 1.35 -> 2.0-3.0 m/s)
on 107.64 kg basis models (Linux canonical).
Practice set seed0 only; held-out sets refused. Every number is a MuJoCo simulation ESTIMATE."""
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
    # Fast-walk ladder (DCM walker with smooth ramp, tuned cadence, forward lean, toe-off)
    's01_fast_0p90': dict(kn=KN_SOFT,   g=dict(L=0.42, n_ramp=4, n_steps=16, t_max=0.50, t_min=0.30)),
    's02_fast_0p95': dict(kn=KN_GENTLE, g=dict(L=0.44, n_ramp=5, n_steps=18, t_max=0.48, t_min=0.28, t_ds=0.020),
                          p=dict(lean_per_mps=2.2, heel_deg=8.0, push_deg=3.0)),
    's03_fast_1p05': dict(kn=KN_GENTLE, g=dict(L=0.48, n_ramp=6, n_steps=18, t_max=0.46, t_min=0.26, t_ds=0.018),
                          p=dict(lean_per_mps=2.6, heel_deg=8.0, push_deg=4.0, swing_knee_deg=50.0, lift=0.042)),
    's04_fast_1p15': dict(kn=KN_GENTLE, g=dict(L=0.50, n_ramp=6, n_steps=20, t_max=0.44, t_min=0.25, t_ds=0.015),
                          p=dict(lean_per_mps=3.0, heel_deg=9.0, push_deg=5.0, knee_nom=36.0, swing_knee_deg=54.0, lift=0.046)),
    's05_fast_1p25': dict(kn=KN_GENTLE, g=dict(L=0.52, n_ramp=7, n_steps=20, t_max=0.42, t_min=0.24, t_ds=0.012),
                          p=dict(lean_per_mps=3.4, heel_deg=10.0, push_deg=6.0, knee_nom=38.0, swing_knee_deg=56.0, lift=0.050)),
    # 1.35 m/s normal human walk target (3 variants: long stride, high cadence, bent-knee grounded-run)
    's06_1p35_stride': dict(kn=KN_GENTLE, g=dict(L=0.56, n_ramp=8, n_steps=22, t_max=0.42, t_min=0.24, t_ds=0.012),
                            p=dict(lean_per_mps=3.5, heel_deg=10.0, push_deg=6.0, knee_nom=38.0, swing_knee_deg=58.0, lift=0.052)),
    's07_1p35_cadence': dict(kn=KN_GENTLE, g=dict(L=0.48, n_ramp=8, n_steps=22, t_max=0.36, t_min=0.22, t_ds=0.010),
                             p=dict(lean_per_mps=3.2, heel_deg=9.0, push_deg=5.0, knee_nom=36.0, swing_knee_deg=55.0, lift=0.048)),
    's08_1p35_grun': dict(kn=KN_GENTLE, g=dict(L=0.54, n_ramp=8, n_steps=22, t_max=0.40, t_min=0.22, t_ds=0.006),
                          p=dict(lean_per_mps=3.8, heel_deg=10.0, push_deg=6.0, knee_nom=42.0, swing_knee_deg=60.0, lift=0.055)),
    # Fast 2.0 / 2.5 / 3.0 m/s grounded-run probes
    's09_2p00_grun': dict(kn=KN_GENTLE, g=dict(L=0.62, n_ramp=10, n_steps=24, t_max=0.32, t_min=0.18, t_ds=0.005),
                          p=dict(lean_per_mps=4.2, heel_deg=10.0, push_deg=7.0, knee_nom=44.0, swing_knee_deg=64.0, lift=0.060)),
    's10_2p50_grun': dict(kn=KN_GENTLE, g=dict(L=0.68, n_ramp=10, n_steps=24, t_max=0.28, t_min=0.16, t_ds=0.004),
                          p=dict(lean_per_mps=4.5, heel_deg=10.0, push_deg=8.0, knee_nom=45.0, swing_knee_deg=66.0, lift=0.065)),
    's11_3p00_grun': dict(kn=KN_GENTLE, g=dict(L=0.72, n_ramp=10, n_steps=24, t_max=0.24, t_min=0.15, t_ds=0.004),
                          p=dict(lean_per_mps=5.0, heel_deg=10.0, push_deg=8.0, knee_nom=45.0, swing_knee_deg=68.0, lift=0.070)),
}

TARGETS = ['FS-L-male', 'six_foot_L_ref', 'FS-L-female', 'FS-HD-L-male', 'FS-M-male', 'FS-S-male']

t0 = time.time()
tasks = []
for pname, pr in PRESETS.items():
    for tn in TARGETS:
        info = models[tn]
        s_ratio = info['h_mm'] / 1830.0
        p_ov = dict(pr.get('p', {}))
        if 'lift' in p_ov:
            p_ov['lift'] = p_ov['lift'] * s_ratio
        tasks.append(dict(info, mode=pname, retune=True, kn_cfg=pr['kn'],
                          g_over=pr['g'], p_over=p_ov if p_ov else None,
                          scale_g_over=True, runs=['seed0']))

rows = []
with ProcessPoolExecutor(max_workers=8) as ex:
    for f in as_completed([ex.submit(R.run_subproc, t) for t in tasks]):
        rows.extend(f.result())

os.makedirs('/workspace/unit1_step6/m2', exist_ok=True)
json.dump(dict(presets=PRESETS, rows=rows), open('/workspace/unit1_step6/m2/speed_probe_10764.json', 'w'), indent=2)

print(f"Speed probe done in {time.time()-t0:.0f}s. Results by preset (seed0, 107.64 kg basis):", flush=True)
by_p = defaultdict(list)
for r in rows: by_p[r['mode']].append(r)
for pn in PRESETS:
    rs = by_p[pn]
    ok = [r for r in rs if not r['fell']]
    st = [r for r in rs if r['strict']]
    best_r = max(ok, key=lambda x: x['sp']) if ok else None
    vplans = sorted(set(round(r['v_plan'], 2) for r in rs))
    if best_r:
        print(f"  {pn:17s}: up={len(ok)}/{len(rs)} st={len(st)}/{len(rs)} v_plan={vplans[0]:.2f}-{vplans[-1]:.2f} "
              f"BEST={best_r['target']} sp={best_r['sp']:.4f} m/s (kn_rms={best_r['knee']['rms']}, kn_w={best_r['knee']['peak_w']}, "
              f"hr_rms={best_r['hip_roll']['rms']}, ap_rms={best_r['ankle_pitch']['rms']})")
    else:
        print(f"  {pn:17s}: up=0/{len(rs)} st=0/{len(rs)} v_plan={vplans[0]:.2f}-{vplans[-1]:.2f} (all fell)")
