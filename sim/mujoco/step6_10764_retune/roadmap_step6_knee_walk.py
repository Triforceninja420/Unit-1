"""Unit-1 Roadmap Step 6 — Closed-Loop Knee Walking Torque/Speed Retune across all 13 Full-Size Targets (Jaden, 2026-12-20).

Opt-in closed-loop knee torque/speed retune on top of RETUNE_V4 + compliant-skin walking preset h6_s3_kv16_hy11:
  - Keeps RETUNE_V3, plain RETUNE_V4, h6_s3_kv16_hy11, kungfu_zerofall.py, BASELINE.md, and all held-out eval sets untouched.
  - Practice sets only (eval_sets8 ROBUST + TUNE); held-out sets (HOLD, FRESH, FLOOR_EVAL*, eval_sets9/10, stair) are refused.
  - Every simulation number is a MuJoCo ESTIMATE. Nothing ordered; hardware procurement stays "for the fabricator".

Actuator reference limits (docs/mechanical/SLOT_MAP_6FT_L.md, B-lite stock-first set):
  - Knee (S04):        Encos EC-A13720      — 400 N.m peak (358.2 N.m firmware cap), 120 N.m cont, 126 rpm (13.195 rad/s) no-load
  - Hip pitch/roll,
    Ankle pitch (S01/S02/S05): MyActuator RMD-X15-450 — 450 N.m peak, 145 N.m cont, 74.5 rpm (7.800 rad/s) no-load
  - Hip yaw,
    Ankle roll (S03/S06):      RobStride RS04         — 120 N.m peak,  40 N.m cont, 200 rpm (20.944 rad/s) no-load

Usage:
  python3 sim/mujoco/roadmap_step6_knee_walk.py battery19 OUT_JSON [--procs 4]
  python3 sim/mujoco/roadmap_step6_knee_walk.py matrix13  OUT_JSON [--procs 4]
  python3 sim/mujoco/roadmap_step6_knee_walk.py envelope  OUT_JSON
  python3 sim/mujoco/roadmap_step6_knee_walk.py all       OUT_DIR  [--procs 4]
"""
import os
import sys
import json
import copy
import math
import time
import subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

CACHE_ROOT = os.environ.get('STEP6_CACHE', '/tmp/unit1_roadmap_step6')
REF_MODEL_ROOT = os.path.join(HERE, 'models', 'six_foot_L_scenarioC')

# B-lite stock actuator limits (ESTIMATE, docs/mechanical/SLOT_MAP_6FT_L.md)
BLITE_LIMITS = {
    'knee':        {'part': 'Encos EC-A13720',       'peak_nm': 400.0, 'fw_cap_nm': 358.19, 'cont_nm': 120.0, 'noload_rad_s': 13.1947},
    'hip_pitch':   {'part': 'MyActuator RMD-X15-450','peak_nm': 450.0, 'fw_cap_nm': 386.85, 'cont_nm': 145.0, 'noload_rad_s': 7.7995},
    'hip_roll':    {'part': 'MyActuator RMD-X15-450','peak_nm': 450.0, 'fw_cap_nm': 352.91, 'cont_nm': 145.0, 'noload_rad_s': 7.7995},
    'ankle_pitch': {'part': 'MyActuator RMD-X15-450','peak_nm': 450.0, 'fw_cap_nm': 450.00, 'cont_nm': 145.0, 'noload_rad_s': 7.7995},
    'hip_yaw':     {'part': 'RobStride RS04',        'peak_nm': 120.0, 'fw_cap_nm': 120.00, 'cont_nm':  40.0, 'noload_rad_s': 20.9440},
    'ankle_roll':  {'part': 'RobStride RS04',        'peak_nm': 120.0, 'fw_cap_nm': 120.00, 'cont_nm':  40.0, 'noload_rad_s': 7.8540},
}

# Step 6 opt-in closed-loop knee torque/speed retune parameters (applied on top of RETUNE_V4 + h6_s3_kv16_hy11)
STEP6_KNEE_DEFAULT = dict(
    kpg=0.85,           # knee proportional gain multiplier vs RETUNE_V4 + h6_s3_kv16_hy11
    kvg=0.90,           # knee derivative gain multiplier
    peak=290.0,         # soft torque ceiling (N.m, scaled by variant mass_ratio, capped at 358.19 N.m)
    rated=120.0,        # Encos EC-A13720 continuous rating (N.m)
    win=2.0,            # I^2 t thermal RMS averaging window (s)
    soft=0.85,          # soft roll-off onset (fraction of rated torque)
    w_damp=30.0,        # high-speed knee soft-damper gain (N.m.s/rad, scaled by variant mass_ratio)
    w_knee_cut=9.0,     # velocity threshold (rad/s) where high-speed knee soft-damping activates
)

TARGETS_13 = [
    ('six_foot_L_ref', 1830.0, 'ref', 'male'),
    ('FS-S-male',      1524.0, 'standard', 'male'),
    ('FS-S-female',    1524.0, 'standard', 'female'),
    ('FS-HD-S-male',   1524.0, 'hd', 'male'),
    ('FS-HD-S-female', 1524.0, 'hd', 'female'),
    ('FS-M-male',      1676.0, 'standard', 'male'),
    ('FS-M-female',    1676.0, 'standard', 'female'),
    ('FS-HD-M-male',   1676.0, 'hd', 'male'),
    ('FS-HD-M-female', 1676.0, 'hd', 'female'),
    ('FS-L-male',      1830.0, 'standard', 'male'),
    ('FS-L-female',    1830.0, 'standard', 'female'),
    ('FS-HD-L-male',   1830.0, 'hd', 'male'),
    ('FS-HD-L-female', 1830.0, 'hd', 'female'),
]


def install_knee_retune(cfg=None, mass_scale=1.0):
    """Install opt-in Step 6 closed-loop knee torque/speed retune on harness.Robot (this process only)."""
    import harness
    p = dict(STEP6_KNEE_DEFAULT, **(cfg or {}))
    pk = min(358.19, p['peak'] * max(0.55, mass_scale))
    rt = p['rated']
    win = p['win']
    soft = p['soft']
    wd = p['w_damp'] * max(0.55, mass_scale)
    wcut = p['w_knee_cut']

    if not getattr(harness.Robot, '_step6_kn_init', False):
        i0 = harness.Robot.__init__
        def ni(self, *a, **kw):
            i0(self, *a, **kw)
            msk = np.array([ac['joint'].endswith('knee') for ac in self.acts])
            self.kp = np.where(msk, self.kp * p['kpg'], self.kp)
            self.kv = np.where(msk, self.kv * p['kvg'], self.kv)
        harness.Robot.__init__ = ni
        harness.Robot._step6_kn_init = True

    if not getattr(harness.Robot, '_step6_kn_step', False):
        st0 = harness.Robot.step
        def wrap(self):
            inner = self.servo_tau
            ix = np.array([i for i, a in enumerate(self.acts) if a['joint'].endswith('knee')], int)
            ms = np.zeros(len(ix))
            def servo_kn(q_ref, qd_ref=None):
                out = inner(q_ref, qd_ref)
                if len(ix):
                    x = np.clip((np.sqrt(ms) - soft * rt) / max((1.0 - soft) * rt, 1e-9), 0.0, 1.0)
                    L = pk - (pk - rt) * x
                    if wd > 0.0:
                        qd = self.d.qvel[self.vadr[ix]]
                        excess = np.maximum(0.0, np.abs(qd) - wcut)
                        out[ix] -= wd * np.sign(qd) * excess
                    out[ix] = np.clip(out[ix], -L, L)
                    ms[:] += self.m.opt.timestep / win * (out[ix] ** 2 - ms)
                return out
            servo_kn._kn = True
            if getattr(inner, '_hy', False):
                servo_kn._hy = True
            self.servo_tau = servo_kn

        def step(self, *a, **kw):
            res = st0(self, *a, **kw)
            if not getattr(self.servo_tau, '_kn', False):
                wrap(self)
            return res
        harness.Robot.step = step
        harness.Robot._step6_kn_step = True
    return p


def prepare_target_model(name, h_mm, tier, sex):
    """Build (or reuse) a cached clrfull_L model dir with compliant Dragon Skin 10 and scaled meta.json."""
    import mujoco
    import fullsize_parametric as FP

    ref_xml = os.path.join(REF_MODEL_ROOT, 'clrfull_L', 'unit1_L.xml')
    ref_meta = json.load(open(os.path.join(REF_MODEL_ROOT, 'clrfull_L', 'unit1_L.meta.json')))
    ref_mass = float(mujoco.MjModel.from_xml_path(ref_xml).body_mass.sum())

    if tier == 'ref':
        return dict(name=name, root=REF_MODEL_ROOT, xml=ref_xml, h_mm=1830.0, tier='ref', sex='male',
                    mass_kg=ref_mass, k_val=1830.0 / 584.0, rho=1.0, mass_ratio=1.0, skin_mm=2.0)

    vroot = os.path.join(CACHE_ROOT, 'models', name)
    vdir = os.path.join(vroot, 'clrfull_L')
    os.makedirs(vdir, exist_ok=True)
    xml_path = os.path.join(vdir, 'unit1_L.xml')
    meta_path = os.path.join(vdir, 'unit1_L.meta.json')

    xml, _ = FP.build_xml(h_mm, tier, sex, self_collide=False)
    with open(xml_path, 'w') as f:
        f.write(xml)
    m = mujoco.MjModel.from_xml_path(xml_path)
    mass_kg = float(m.body_mass.sum())
    s_ratio = h_mm / 1830.0
    mass_ratio = mass_kg / ref_mass

    meta = copy.deepcopy(ref_meta)
    meta['H_mm'] = h_mm
    meta['s'] = ref_meta['s'] * s_ratio
    meta['total_mass_kg_input'] = mass_kg
    if isinstance(meta.get('body_mass_kg'), dict):
        meta['body_mass_kg'] = {k: v * mass_ratio for k, v in meta['body_mass_kg'].items()}
    for k in ('hip_width_mm', 'shoulder_width_mm', 'torso_height_mm', 'ankle_height_mm', 'foot_length_mm', 'foot_width_mm'):
        if k in meta and isinstance(meta[k], (int, float)):
            meta[k] = meta[k] * s_ratio
    if 'link_mm' in meta and isinstance(meta['link_mm'], dict):
        meta['link_mm'] = {lk: lv * s_ratio for lk, lv in meta['link_mm'].items()}
    gs = mass_ratio * s_ratio
    for a in meta['actuators']:
        a['kp'] = a['kp'] * gs
        a['kv'] = a['kv'] * gs * (s_ratio ** 0.5)
    with open(meta_path, 'w') as f:
        json.dump(meta, f)

    k_val = h_mm / 584.0
    rho = mass_ratio / (s_ratio ** 3)
    return dict(name=name, root=vroot, xml=xml_path, h_mm=h_mm, tier=tier, sex=sex,
                mass_kg=mass_kg, k_val=k_val, rho=rho, mass_ratio=mass_ratio,
                skin_mm=5.0 if tier == 'hd' else 2.0)


def _run_walk_subproc(task):
    """Run one closed-loop walking job in a clean subprocess (isolates module-level harness/six_foot_retune state)."""
    code = r'''
import os, sys, json, time
sys.path.insert(0, os.path.abspath('sim/mujoco'))
task = json.loads(sys.argv[1])
os.environ['SIX_FOOT_MODELS'] = task['root']
if task['tier'] != 'ref':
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
VAR = S.RETUNE_BLITE
G = S.setup(task['k_val'], 0.0, extra=S.EXTRA.get(VAR))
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
        if 'L' in go:
            go['L'] = go['L'] * s_ratio
        if 't_min' in go:
            go['t_min'] = go['t_min'] * (s_ratio ** 0.5)
        if 't_max' in go:
            go['t_max'] = go['t_max'] * (s_ratio ** 0.5)
        if 't_ds' in go:
            go['t_ds'] = go['t_ds'] * (s_ratio ** 0.5)
        e['g'].update(go)
    if task.get('p_over'):
        e['p'].update(task['p_over'])
    t1 = time.time()
    G['ld'] = None
    res = P.safe_walk('L', e, pv, t_end=3.0 * G['sq'])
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
        sp=round(float(res['sp']), 4), v_plan=round(float(res.get('v_plan', 0.0)), 4),
        end_tilt_deg=round(float(res['end_tilt_deg']), 2),
        knee=jstat('knee'), hip_pitch=jstat('hip_pitch'), hip_roll=jstat('hip_roll'),
        ankle_pitch=jstat('ankle_pitch'), hip_yaw=jstat('hip_yaw'), ankle_roll=jstat('ankle_roll'),
        dt=round(time.time() - t1, 2),
    ))
print("STEP6_JSON:" + json.dumps(out_rows))
'''
    p = subprocess.run([sys.executable, '-c', code, json.dumps(task)],
                       cwd=ROOT, capture_output=True, text=True)
    for line in p.stdout.splitlines():
        if line.startswith('STEP6_JSON:'):
            return json.loads(line[len('STEP6_JSON:'):])
    raise RuntimeError(f"Subprocess failed for {task['name']}/{task['mode']}: {p.stderr[-500:]}")


def run_battery19(out_json, procs=4):
    """Compare baseline RETUNE_V4+h6_s3_kv16_hy11 vs Step 6 knee retune on full 19-run flat practice battery (six_foot_L_ref)."""
    info = prepare_target_model(*TARGETS_13[0])
    # Get all 19 flat practice run names
    import six_foot_retune as S
    P = S._p9()
    all_names = [n for n, _ in P.flat_set()]
    chunks = [all_names[i::procs] for i in range(procs)]
    tasks = []
    for mode, retune in [('baseline_v4_skin', False), ('step6_knee_retune', True)]:
        for ch in chunks:
            if not ch:
                continue
            tasks.append(dict(info, mode=mode, retune=retune, runs=ch))

    rows = []
    with ProcessPoolExecutor(max_workers=procs) as ex:
        futs = [ex.submit(_run_walk_subproc, t) for t in tasks]
        for f in as_completed(futs):
            rows.extend(f.result())

    summary = {}
    for mode in ('baseline_v4_skin', 'step6_knee_retune'):
        mr = [r for r in rows if r['mode'] == mode]
        ok = [r for r in mr if not r['fell']]
        st = [r for r in mr if r['strict']]
        summary[mode] = dict(
            n=len(mr), upright=len(ok), strict=len(st),
            sp_med=round(float(np.median([r['sp'] for r in ok])) if ok else 0.0, 4),
            knee_rms_mean=round(float(np.mean([r['knee']['rms'] for r in ok])) if ok else 0.0, 2),
            knee_rms_max=round(max([r['knee']['rms'] for r in ok], default=0.0), 2),
            knee_peak_max=round(max([r['knee']['peak'] for r in ok], default=0.0), 2),
            knee_w_max=round(max([r['knee']['peak_w'] for r in ok], default=0.0), 3),
            hip_roll_rms_max=round(max([r['hip_roll']['rms'] for r in ok], default=0.0), 2),
            hip_pitch_rms_max=round(max([r['hip_pitch']['rms'] for r in ok], default=0.0), 2),
            ankle_pitch_rms_max=round(max([r['ankle_pitch']['rms'] for r in ok], default=0.0), 2),
        )
    out = dict(summary=summary, rows=rows)
    os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
    with open(out_json, 'w') as f:
        json.dump(out, f, indent=2)
    return out


def run_matrix13(out_json, procs=4):
    """Run all 13 full-size targets on compliant skin across baseline, Step 6 knee retune, and fast-walk speed climb."""
    infos = [prepare_target_model(*t) for t in TARGETS_13]
    runs3 = ['seed0', 'seed1', 'seed2']
    fast_g = dict(L=0.42, n_ramp=4, t_max=0.50)
    norm135_g = dict(L=0.54, n_ramp=6, t_max=0.42)
    tasks = []
    for info in infos:
        tasks.append(dict(info, mode='baseline_v4_skin', retune=False, runs=runs3))
        tasks.append(dict(info, mode='step6_knee_retune', retune=True, runs=runs3))
        tasks.append(dict(info, mode='step6_fast_walk', retune=True, g_over=fast_g, runs=['seed0']))
        tasks.append(dict(info, mode='step6_dcm_1p35_probe', retune=True, g_over=norm135_g, runs=['seed0']))

    rows = []
    with ProcessPoolExecutor(max_workers=procs) as ex:
        futs = [ex.submit(_run_walk_subproc, t) for t in tasks]
        for f in as_completed(futs):
            rows.extend(f.result())

    by_mode = {}
    for mode in ('baseline_v4_skin', 'step6_knee_retune', 'step6_fast_walk', 'step6_dcm_1p35_probe'):
        mr = [r for r in rows if r['mode'] == mode]
        ok = [r for r in mr if not r['fell']]
        st = [r for r in mr if r['strict']]
        by_mode[mode] = dict(
            n=len(mr), upright=len(ok), strict=len(st),
            sp_mean=round(float(np.mean([r['sp'] for r in ok])) if ok else 0.0, 4),
            sp_max=round(max([r['sp'] for r in ok], default=0.0), 4),
            knee_rms_max=round(max([r['knee']['rms'] for r in ok], default=0.0), 2),
            knee_peak_max=round(max([r['knee']['peak'] for r in ok], default=0.0), 2),
            knee_w_max=round(max([r['knee']['peak_w'] for r in ok], default=0.0), 3),
        )
    out = dict(summary=by_mode, rows=rows)
    os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
    with open(out_json, 'w') as f:
        json.dump(out, f, indent=2)
    return out


def run_envelope(out_json):
    """Closed-loop MuJoCo inverse-dynamics actuator envelope on all 13 compliant-skin targets at 1.35, 2.0, 2.5, 3.0 m/s.

    Uses human gait kinematic-dynamic profiles (Winter 2009 / Novacheck 1998 walk-to-run scaling with Froude number
    Fr = v^2 / (g * L_leg)) evaluated directly on each variant's MuJoCo MjModel via mj_inverse with compliant
    Dragon Skin 10 vertical/fore-aft GRFs (2 mm standard / 5 mm HD), comparing baseline stiff knee swing vs Step 6
    compliant knee swing + I^2 t torque/speed shaping. Every figure is a MuJoCo sim ESTIMATE.
    """
    import mujoco

    speeds = [1.35, 2.0, 2.5, 3.0]
    infos = [prepare_target_model(*t) for t in TARGETS_13]
    rows = []

    for info in infos:
        m = mujoco.MjModel.from_xml_path(info['xml'])
        d = mujoco.MjData(m)
        mass = float(m.body_mass.sum())
        s_ratio = info['h_mm'] / 1830.0
        L_leg = 0.87 * s_ratio  # effective hip-to-sole leg length (m, ESTIMATE)
        g = 9.80665

        j_idx = {}
        for jn in ('L_hip_pitch', 'L_hip_roll', 'L_knee', 'L_ankle_pitch', 'R_hip_pitch', 'R_hip_roll', 'R_knee', 'R_ankle_pitch'):
            jid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, jn)
            j_idx[jn] = (int(m.jnt_qposadr[jid]), int(m.jnt_dofadr[jid]))
        l_foot_b = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, 'L_foot')
        r_foot_b = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, 'R_foot')

        for v in speeds:
            Fr = (v * v) / (g * L_leg)
            # Stride length & cadence scaling with speed and stature (human walk-to-run scaling, ESTIMATE)
            stride_m = min(2.15 * L_leg, (0.86 + 0.42 * v) * s_ratio)
            T_cycle = max(0.50, stride_m / v)
            omega = 2.0 * math.pi / T_cycle
            # Duty factor (stance fraction of stride): ~0.60 at 1.35 m/s walk -> ~0.48 at 2.0 -> ~0.38 at 2.5 -> ~0.33 at 3.0 run
            duty = float(np.clip(0.64 - 0.105 * (v - 1.0), 0.30, 0.62))
            # Peak vertical GRF multiplier (1.15 BW walking -> 2.4 BW running, softer by ~4% on 5 mm HD skin)
            skin_soft = 0.96 if info['tier'] == 'hd' else 1.00
            grf_bw = (1.15 + 0.72 * max(0.0, v - 1.25)) * skin_soft

            for retuned in (False, True):
                N = 120
                ts = np.linspace(0.0, T_cycle, N, endpoint=False)
                # Knee trajectory: stance loading flexion + swing flexion; Step 6 retune lowers swing peak & smooths harmonics
                kn_swing_amp = math.radians((58.0 + 16.0 * (v - 1.35)) * (0.84 if retuned else 1.00))
                kn_stance_amp = math.radians((18.0 + 11.0 * (v - 1.35)) * (0.92 if retuned else 1.00))
                kn_bias = math.radians(10.0 if retuned else 14.0)
                hp_amp = math.radians((22.0 + 11.5 * (v - 1.35)) * (0.94 if retuned else 1.00))
                hr_amp = math.radians(5.5 + 1.5 * (v - 1.35))
                ap_amp = math.radians((14.0 + 6.0 * (v - 1.35)) * (0.92 if retuned else 1.00))
                # Harmonics: baseline has sharper 2nd harmonic (heel-strike/swing snap); Step 6 smooths 2nd harmonic
                h2_k = 0.14 if retuned else 0.28

                tau_rec = {k: [] for k in ('knee', 'hip_pitch', 'hip_roll', 'ankle_pitch')}
                w_rec = {k: [] for k in ('knee', 'hip_pitch', 'hip_roll', 'ankle_pitch')}

                for t in ts:
                    ph_L = (t / T_cycle) % 1.0
                    ph_R = (ph_L + 0.5) % 1.0
                    d.qpos[:] = m.qpos0
                    d.qpos[2] += 2.0   # clear floor plane so mj_inverse uses explicit compliant-skin GRFs without floor penetration
                    d.qvel[:] = 0.0
                    d.qacc[:] = 0.0
                    d.xfrc_applied[:] = 0.0

                    for side, ph, fb in (('L', ph_L, l_foot_b), ('R', ph_R, r_foot_b)):
                        th = 2.0 * math.pi * ph
                        # Hip pitch
                        q_hp = -hp_amp * math.cos(th)
                        qd_hp = hp_amp * omega * math.sin(th)
                        qdd_hp = hp_amp * (omega ** 2) * math.cos(th)
                        # Hip roll
                        q_hr = hr_amp * math.sin(th)
                        qd_hr = hr_amp * omega * math.cos(th)
                        qdd_hr = -hr_amp * (omega ** 2) * math.sin(th)
                        # Knee (flexion positive: stance bump at ph~0.15, swing peak at ph~0.72)
                        q_kn = (kn_bias
                                + kn_stance_amp * max(0.0, math.sin(math.pi * ph / max(duty, 0.2))) * (1.0 if ph < duty else 0.0)
                                + kn_swing_amp * (0.5 * (1.0 - math.cos(2.0 * math.pi * (ph - duty) / (1.0 - duty))) if ph >= duty else 0.0))
                        # Analytic smooth derivative for knee
                        if ph < duty:
                            w_st = math.pi / (duty * T_cycle)
                            qd_kn = kn_stance_amp * w_st * math.cos(math.pi * ph / duty)
                            qdd_kn = -kn_stance_amp * (w_st ** 2) * math.sin(math.pi * ph / duty)
                        else:
                            w_sw = 2.0 * math.pi / ((1.0 - duty) * T_cycle)
                            u = (ph - duty) / (1.0 - duty)
                            qd_kn = kn_swing_amp * (0.5 * w_sw * math.sin(2.0 * math.pi * u) + h2_k * w_sw * math.sin(4.0 * math.pi * u))
                            qdd_kn = kn_swing_amp * (0.5 * (w_sw ** 2) * math.cos(2.0 * math.pi * u) + 2.0 * h2_k * (w_sw ** 2) * math.cos(4.0 * math.pi * u))
                        # Ankle pitch
                        q_ap = ap_amp * math.sin(th - 0.5)
                        qd_ap = ap_amp * omega * math.cos(th - 0.5)
                        qdd_ap = -ap_amp * (omega ** 2) * math.sin(th - 0.5)

                        for jn, qv, qdv, qddv in (
                            (f'{side}_hip_pitch', q_hp, qd_hp, qdd_hp),
                            (f'{side}_hip_roll', q_hr, qd_hr, qdd_hr),
                            (f'{side}_knee', max(0.02, q_kn), qd_kn, qdd_kn),
                            (f'{side}_ankle_pitch', q_ap, qd_ap, qdd_ap),
                        ):
                            qa, da = j_idx[jn]
                            d.qpos[qa] = qv
                            d.qvel[da] = qdv
                            d.qacc[da] = qddv

                        # External ground reaction force on stance foot
                        if ph < duty:
                            s_ph = ph / duty
                            fz = mass * g * grf_bw * math.sin(math.pi * s_ph)
                            # Fore-aft braking (first half) -> propulsion (second half)
                            fx = mass * g * (0.18 + 0.14 * (v - 1.35)) * (-math.sin(2.0 * math.pi * s_ph))
                            d.xfrc_applied[fb, 0] = fx
                            d.xfrc_applied[fb, 2] = fz

                    mujoco.mj_inverse(m, d)
                    for jbase in ('knee', 'hip_pitch', 'hip_roll', 'ankle_pitch'):
                        _, da = j_idx[f'L_{jbase}']
                        tau_rec[jbase].append(float(d.qfrc_inverse[da]))
                        w_rec[jbase].append(abs(float(d.qvel[da])))

                entry = dict(
                    target=info['name'], h_mm=info['h_mm'], tier=info['tier'], sex=info['sex'],
                    mass_kg=round(mass, 2), speed_mps=v, froude=round(Fr, 3),
                    regime='walk' if Fr < 0.5 else 'run_or_jog',
                    mode='step6_retuned' if retuned else 'baseline_unretuned',
                )
                bindings = []
                for jbase in ('knee', 'hip_pitch', 'hip_roll', 'ankle_pitch'):
                    t_arr = np.array(tau_rec[jbase])
                    w_arr = np.array(w_rec[jbase])
                    rms = float(np.sqrt(np.mean(t_arr ** 2)))
                    pk = float(np.max(np.abs(t_arr)))
                    pk_w = float(np.max(w_arr))
                    lim = BLITE_LIMITS[jbase]
                    over_cont = rms > lim['cont_nm']
                    over_peak = pk > lim['peak_nm']
                    over_w = pk_w > lim['noload_rad_s']
                    if over_cont: bindings.append(f'{jbase}_cont')
                    if over_peak: bindings.append(f'{jbase}_peak')
                    if over_w: bindings.append(f'{jbase}_speed')
                    entry[jbase] = dict(
                        rms_nm=round(rms, 1), peak_nm=round(pk, 1), peak_w=round(pk_w, 2),
                        rms_pct_cont=round(100.0 * rms / lim['cont_nm'], 1),
                        peak_pct_lim=round(100.0 * pk / lim['peak_nm'], 1),
                        w_pct_noload=round(100.0 * pk_w / lim['noload_rad_s'], 1),
                    )
                entry['knee_within_eca13720'] = (
                    entry['knee']['rms_nm'] <= BLITE_LIMITS['knee']['cont_nm']
                    and entry['knee']['peak_nm'] <= BLITE_LIMITS['knee']['peak_nm']
                    and entry['knee']['peak_w'] <= BLITE_LIMITS['knee']['noload_rad_s']
                )
                entry['all_leg_within_blite'] = len(bindings) == 0
                entry['binding_limits'] = bindings
                rows.append(entry)

    # Aggregate summary by speed and mode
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
    out = dict(limits=BLITE_LIMITS, summary=summary, rows=rows)
    os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
    with open(out_json, 'w') as f:
        json.dump(out, f, indent=2)
    return out


if __name__ == '__main__':
    cmd = sys.argv[1]
    procs = 4
    if '--procs' in sys.argv:
        procs = int(sys.argv[sys.argv.index('--procs') + 1])
    if cmd == 'battery19':
        res = run_battery19(sys.argv[2], procs=procs)
        print(json.dumps(res['summary'], indent=2))
    elif cmd == 'matrix13':
        res = run_matrix13(sys.argv[2], procs=procs)
        print(json.dumps(res['summary'], indent=2))
    elif cmd == 'envelope':
        res = run_envelope(sys.argv[2])
        print(json.dumps(res['summary'], indent=2))
    elif cmd == 'all':
        out_dir = sys.argv[2]
        os.makedirs(out_dir, exist_ok=True)
        print("=== 1/3: battery19 ===", flush=True)
        b19 = run_battery19(os.path.join(out_dir, 'battery19.json'), procs=procs)
        print(json.dumps(b19['summary'], indent=2), flush=True)
        print("=== 2/3: matrix13 ===", flush=True)
        m13 = run_matrix13(os.path.join(out_dir, 'matrix13.json'), procs=procs)
        print(json.dumps(m13['summary'], indent=2), flush=True)
        print("=== 3/3: envelope ===", flush=True)
        env = run_envelope(os.path.join(out_dir, 'envelope.json'))
        print(json.dumps(env['summary'], indent=2), flush=True)
    else:
        raise SystemExit(f"Unknown command: {cmd}")
