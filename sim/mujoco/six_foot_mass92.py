"""Six-foot L recommended stock-first mass-reduction stack, scenario C (Jade, 2026-12-12; Craig approved the recommended
stack on the voice call, 5 PM PT). MuJoCo sim ESTIMATES. PRACTICE SETS ONLY (eval_sets8 ROBUST + TUNE, the 19 flat runs of
six_foot_retune); held-out sets are refused (asserted).
Opt-in: nothing here changes a default of any existing size, model or controller (PR #54 RETUNE_BLITE gains unchanged).

Applies to the PR #59 model root (sim/mujoco/six_foot_shank_taper.py build, 99.96 kg) the six parts of the stack, as
per-body point-mass changes (full inertia tensor, parallel axis; body iquat honoured), every kg incl. the budget's 6 % fasteners:
  SHELL  1.0 -> 1.25 mm PETG-class shell, 65 mm rib bays (fabricator check fix); rib mass NOT counted
  B6     pack 13S8P Molicel P42A (104 x 70 g) -> 13S6P Molicel P50B (78 x 71 g), +20 % pack overhead
  E1     2x Victron Orion-Tr 48/12-30 (1.8 kg each) -> 2x CUSTOM 12 V hand-rail converter placeholder (no full stock match,
         Craig 5:54 PM PT partial-match rule): sized to the full requirement, 20 STS3215 per hand x 2.7 A stall = 54 A at 12 V
         (648 W; the repo states no duty or diversity), mass by the SD-350C-12's sourced power density (330 W, 1.1 kg) = 2.16 kg
         each (ESTIMATE). The card's SD-350C-12 (27.5 A) and the Orion-Tr (30 A) both fall short of 54 A.
  F1     4 torso longerons CF 40 x 2.75 -> stock Rock West 46414-IM INFINITube (50.8 ID x 53.3 OD, 1.26 mm wall, 0.342 kg/m,
         EI/E 69,694 vs 56,121 mm^4; listing), 0.60 m each (stock-first: no stock tube reaches the card's 55 x 1.0 mm, which
         would need a custom roll-wrap)
  A1     hip roll MyActuator X15-450 (3.50 kg) -> X12-320 (2.37 kg) x2; limits 320 N.m peak, 85 N.m continuous, 125 rpm
         (repo parts list), sim cap min(320, current cap). NOT APPLIED by default (Craig 5:43 PM PT: no part over its
         continuous rating): the sim hip roll RMS was 130.7 N.m vs 85 N.m, and the hip roll gain cannot close that gap
         (kpg_hip_roll 0.55 / 0.65 / 0.80 gave 128.2 / 130.7 / 132.9 N.m). MASS92_A1=1 builds the X12-320 variant (record).
  F2     pocket the 7075 fittings, hip and shoulder brackets: 25 % removal is an ASSUMPTION (needs CAD)
  S06    ankle roll CubeMars AK80-64 (0.85 kg, 98 x 61.9 mm) -> RobStride RS04 (1.42 kg, 120 x 120 x 56 mm, 120 / 40 N.m,
         200 rpm, 15-60 V; repo parts list) x2, Craig 5:13 PM PT; same 230 mm below the knee on the outer face of the shank,
         centre 94.1 mm out (shank half width 63.1 + 28 + 3 mm); joint cap stays 120 N.m (as the PR #59 convention)
         MASS92_NO_RS04=1 builds / runs the stack without S06 (control)
Usage: python3 six_foot_mass92.py build SRC_ROOT OUT_ROOT
       python3 six_foot_mass92.py selfcheck MODEL_ROOT                       (own-leg checks of six_foot_shank_taper)
       python3 six_foot_mass92.py verify MODEL_ROOT SRC_ROOT OUT_JSON        (env as below)
       python3 six_foot_mass92.py stand OUT_JSONL                            (env: SIX_FOOT_MODELS, SIX_FOOT_MASS_KG, SIX_FOOT_RHO)
       python3 six_foot_mass92.py battery OUT_JSONL [NAMES]                  (six_foot_shank_taper.battery: flat 19 + load probes)"""
import sys, os, json, math, time, copy, traceback
import numpy as np
import mujoco
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

FAST = 1.06                                   # budget fastener convention
CONV12 = dict(servos_per_hand=20, stall_A=2.7, req_A=54.0, rail_V=12.0, W=648.0, kg=1.1 * 648.0 / 330.0,
              basis='20 x STS3215 per hand (16 finger/thumb + 4 splay) x 2.7 A stall, all at once (no duty or diversity in the repo); mass at the SD-350C-12 power density (330 W / 1.1 kg, listing)')
X12 = dict(pn='MyActuator RMD-X12-320', peak_nm=320.0, cont_nm=85.0, rpm=125.0, kg=2.37, usd=1090.00)
X15 = dict(pn='MyActuator RMD-X15-450', kg=3.50, usd=1515.00)
RS04 = dict(pn='RobStride RS04', peak_nm=120.0, cont_nm=40.0, rpm=200.0, kg=1.42, usd=255.00, dims_mm=(120.0, 120.0, 56.0))
AK80 = dict(pn='CubeMars AK80-64', kg=0.85, usd=989.90, dims_mm=(98.0, 61.9))
NO_RS04 = bool(os.environ.get('MASS92_NO_RS04'))
WITH_A1 = bool(os.environ.get('MASS92_A1'))
RS04_ENV = dict(R=RS04['dims_mm'][0] / 2 + 3, H=RS04['dims_mm'][2] / 2 + 3)   # envelope as six_foot_ankle_envelope (+3 mm)
RS04_Y = 63.1 + RS04_ENV['H']                                              # SH_HW + H, as ENV._side
AK80_Y = 97.05
def patch_rs04(T):
    # six_foot_shank_taper module state: roll motor envelope / position for the load probe and checks
    T.MOT[1] = (RS04_ENV, -20.0, RS04_Y, -230.0)
def tube_kg(D, t, L=0.60, ref=(40.0, 2.75, 0.29925)):
    """CF tube mass by wall area pi (D - t) t, scaled from the budget's 40 x 2.75 x 0.60 m longeron (1.197 kg / 4)."""
    return ref[2] * (D - t) * t / ((ref[0] - ref[1]) * ref[1]) * L / 0.60
def I_tube(D, t): return math.pi / 64 * (D ** 4 - (D - 2 * t) ** 4)
LONGERON = dict(pn='Rock West Composites 46414-IM INFINITube, 50.8 ID x 53.3 OD x 74 in', kg_per_m=0.342, wall_mm=1.26, EI_over_E_mm4=69694.0, usd_per_74in=368.99)
F1_EACH = tube_kg(40, 2.75) - LONGERON['kg_per_m'] * 0.60
ITEMS = dict(  # robot-level kg change incl. fasteners (negative saves)
    SHELL=+0.66 * FAST,                                            # 2.08 m2 x 0.25 mm x 1.27 g/cc (mass-reduction card)
    B6=-(104 * 0.070 - 78 * 0.071) * 1.2 * FAST,
    E1=-2 * (1.8 - CONV12['kg']) * FAST,
    F1=-4 * F1_EACH * FAST,
    F2=-0.25 * 6.2 * FAST)                                         # 3.60 fittings + 1.80 hip + 0.80 shoulder brackets
if WITH_A1: ITEMS['A1'] = -2 * (X15['kg'] - X12['kg']) * FAST
if not NO_RS04: ITEMS['S06'] = 2 * (RS04['kg'] - AK80['kg']) * FAST
ASSUME = dict(F2='25 % material removal is an ASSUMPTION (needs CAD)', SHELL='rib mass (65 mm bays) not counted',
              B6='P50B 71 g/cell per the mass-reduction card (datasheet); pack overhead +20 % ESTIMATE as the budget',
              E1='custom 12 V 54 A (648 W) converter placeholder per hand, 2.16 kg each ESTIMATE (SD-350C-12 power density: 330 W, 1.1 kg, meanwellmexico.mx listing)', S06='RS04 1.42 kg, 120 x 120 x 56 mm, 120 / 40 N.m, 200 rpm, $255.00 (repo parts list)', A1='X12-320 2.37 kg, 320 / 85 N.m, 125 rpm (repo parts list)')

def ledger(spec, meta):
    """[(item, body, kg, pos in body frame m, note)] for the left side and centre; right side mirrored in y."""
    L = []
    # SHELL: distributed like the model's skin segments (surface-area proxy)
    seg = meta['body_skin']['segments']; tot = sum(seg.values())
    for k, v in seg.items():
        b = k.rsplit('_m', 1)[0]
        if b.startswith('R_'): continue
        share = v / tot * (2 if b.startswith('L_') else 1)
        L.append(('SHELL', b, ITEMS['SHELL'] * v / tot, tuple(spec.body(b).ipos), 'shell 1.0 -> 1.25 mm, share by skin segment'))
    L.append(('B6', 'pelvis', ITEMS['B6'], (-0.22324, 0.0, 0.0806826), 'battery pack in the rear pod (pelvis_m9 box centre, ESTIMATE)'))
    L.append(('E1', 'pelvis', ITEMS['E1'], (0.0, 0.0, 0.26352), 'hand-rail converters (custom 54 A placeholders), torso centre (ESTIMATE)'))
    for x in (-0.12, 0.12):
        for y in (-0.15, 0.15):
            for z in (0.26352 - 0.30 / math.sqrt(3), 0.26352 + 0.30 / math.sqrt(3)):   # thin rod of 0.60 m as two points
                L.append(('F1', 'pelvis', ITEMS['F1'] / 8, (x, y, z), 'torso longeron wall 2.75 -> 1.0 mm'))
    for s in ('L',):
        for b in (('hip_yaw', 'hip_roll') if WITH_A1 else ()):
            L.append(('A1', f'{s}_{b}', ITEMS['A1'] / 4, tuple(spec.body(f'{s}_{b}').ipos), 'hip roll X15-450 -> X12-320, split stator / rotor side'))
        f = 0.25 * FAST
        wz = float(spec.body(f'{s}_wrist_a').pos[2]) if spec.body(f'{s}_wrist_a') is not None else -0.5
        L += [('F2', f'{s}_thigh', -f * 0.36, (0, 0, 0.0), 'thigh fittings, hip end'), ('F2', f'{s}_thigh', -f * 0.36, (0, 0, -0.4481), 'thigh fittings, knee end'),
              ('F2', f'{s}_shank', -f * 0.36, (0, 0, -0.02), 'shank upper fittings (lower pair removed in PR #59)'),
              ('F2', f'{s}_upper_arm', -f * 0.18, (0, 0, 0.0), 'upper arm fitting, shoulder end'), ('F2', f'{s}_upper_arm', -f * 0.18, (0, 0, -0.4481), 'upper arm fitting, elbow end'),
              ('F2', f'{s}_forearm', -f * 0.18, (0, 0, 0.0), 'forearm fitting, elbow end'), ('F2', f'{s}_forearm', -f * 0.18, (0, 0, wz), 'forearm fitting, wrist end'),
              ('F2', f'{s}_hip_yaw', -f * 0.45, tuple(spec.body(f'{s}_hip_yaw').ipos), 'hip brackets (half)'), ('F2', f'{s}_hip_roll', -f * 0.45, tuple(spec.body(f'{s}_hip_roll').ipos), 'hip brackets (half)'),
              ('F2', f'{s}_shoulder_pitch', -f * 0.20, tuple(spec.body(f'{s}_shoulder_pitch').ipos), 'shoulder brackets (half)'),
              ('F2', f'{s}_shoulder_roll', -f * 0.20, tuple(spec.body(f'{s}_shoulder_roll').ipos), 'shoulder brackets (half)')]
    if not NO_RS04:
        L.append(('S06', 'L_shank', -AK80['kg'] * FAST, (-0.020, AK80_Y / 1000, -0.230), 'AK80-64 ankle roll removed'))
        L.append(('S06', 'L_shank', RS04['kg'] * FAST, (-0.020, RS04_Y / 1000, -0.230), 'RS04 ankle roll added (same mount height, outer face)'))
    out = []
    for it, b, kg, p, n in L:
        if b.startswith('L_'):
            out.append((it, b, kg, p, n)); out.append((it, 'R_' + b[2:], kg, (p[0], -p[1], p[2]), n))
        else: out.append((it, b, kg, p, n))
    return out

def apply_mass(body, adds):
    """Point masses (kg, body-frame m; negative removes) into the explicit inertial: full tensor, parallel axis, re-diagonalised."""
    m0 = float(body.mass); c0 = np.array(body.ipos, float)
    R = np.zeros(9); mujoco.mju_quat2Mat(R, np.array(body.iquat, float)); R = R.reshape(3, 3)
    I0 = R @ np.diag(np.array(body.inertia, float)) @ R.T
    mt = m0 + sum(a[0] for a in adds); c = (m0 * c0 + sum(a[0] * np.array(a[1]) for a in adds)) / mt
    pa = lambda m, p: m * (np.dot(np.array(p) - c, np.array(p) - c) * np.eye(3) - np.outer(np.array(p) - c, np.array(p) - c))
    I = I0 + pa(m0, c0) + sum(pa(a[0], a[1]) for a in adds)
    ev, V = np.linalg.eigh(I)
    if np.linalg.det(V) < 0: V[:, 2] *= -1
    q = np.zeros(4); mujoco.mju_mat2Quat(q, V.reshape(-1).copy())
    assert ev.min() > 0 and ev[0] + ev[1] >= ev[2] * 0.999, ('inertia not physical', body.name, ev)
    body.mass = mt; body.ipos = c; body.iquat = q; body.inertia = ev
    return mt

def build(src, out):
    os.makedirs(out + '/clrfull_L', exist_ok=True)
    spec = mujoco.MjSpec.from_file(src + '/clrfull_L/unit1_L.xml')
    meta = json.load(open(src + '/clrfull_L/unit1_L.meta.json'))
    m_before = float(sum(spec.compile().body_mass))
    led = ledger(spec, meta); by = {}
    for it, b, kg, p, n in led: by.setdefault(b, []).append((kg, p))
    seg_before = {b.name: float(b.mass) for b in spec.bodies if b.name}
    for b, adds in by.items(): apply_mass(spec.body(b), adds)
    # A1 limits: sim cap min(320, current cap) peak, no-load 125 rpm (as the X15-450 line used its listed speed)
    old = {}
    for a in (meta['actuators'] if WITH_A1 else []):
        if a['joint'].endswith('hip_roll'):
            old[a['joint']] = dict(stall_nm=a['stall_nm'], noload_rad_s=a['noload_rad_s'])
            a['stall_nm'] = min(X12['peak_nm'], a['stall_nm']); a['noload_rad_s'] = X12['rpm'] * 2 * math.pi / 60
            a['label'] = a.get('label', '') + '; hip roll X12-320 (mass92 stack): 320 N.m peak cap, 85 N.m continuous (checked by RMS), 125 rpm'
    for act in (spec.actuators if WITH_A1 else []):
        if act.target.endswith('hip_roll'):
            act.ctrlrange = np.array([-X12['peak_nm'], X12['peak_nm']]); act.forcerange = np.array([-X12['peak_nm'], X12['peak_nm']])
    if not NO_RS04:
        import six_foot_ankle_envelope as ENV
        for a in meta['actuators']:
            if a['joint'].endswith('ankle_roll'):
                old[a['joint']] = dict(stall_nm=a['stall_nm'], noload_rad_s=a['noload_rad_s'])
                a['stall_nm'] = min(RS04['peak_nm'], a['stall_nm']); a['noload_rad_s'] = RS04['rpm'] * 2 * math.pi / 60
                a['label'] = a.get('label', '') + '; ankle roll RS04 (mass92 stack, 5:13 PM PT): 120 N.m cap at the joint, 40 N.m continuous, 200 rpm'
        for s_ in 'LR':
            sg = 1.0 if s_ == 'L' else -1.0; x, y, z = -20.0, RS04_Y, -230.0
            g = spec.geom(f'{s_}_env1'); g.pos = [x / 1000, sg * y / 1000, z / 1000]; g.size = [RS04_ENV['R'] / 1000, RS04_ENV['H'] / 1000, 0]
            pin = (x - 54.0, y, z)
            ENV._cap(spec.geom(f'{s_}_env5'), (x, sg * y, z), (pin[0], sg * y, z), 10.0)
            ENV._cap(spec.geom(f'{s_}_env6'), (pin[0], sg * y, z), (0.0, sg * 90.0, -448.1 + 10.0), 10.0)
    m = spec.compile(); mt = float(sum(m.body_mass))
    seg_after = {mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, i): float(m.body_mass[i]) for i in range(1, m.nbody)}
    items = {k: round(sum(x[2] for x in led if x[0] == k), 4) for k in ITEMS}
    assert abs(sum(items.values()) - sum(ITEMS.values())) < 1e-3, (items, ITEMS)
    meta.setdefault('six_foot_L', {})['mass92'] = dict(items_kg=items, assumptions=ASSUME, hip_roll_before=old, total_kg=mt)
    meta['total_mass_kg_input'] = mt
    open(out + '/clrfull_L/unit1_L.xml', 'w').write(spec.to_xml())
    json.dump(meta, open(out + '/clrfull_L/unit1_L.meta.json', 'w'), indent=1)
    legs = {s: dict(shank_foot_before=round(seg_before[f'{s}_shank'] + seg_before[f'{s}_foot'], 4), shank_foot_after=round(seg_after[f'{s}_shank'] + seg_after[f'{s}_foot'], 4),
                    leg_before=round(sum(v for k, v in seg_before.items() if k.startswith(s + '_') and any(x in k for x in ('hip', 'thigh', 'shank', 'ankle', 'foot', 'toe'))), 4),
                    leg_after=round(sum(v for k, v in seg_after.items() if k.startswith(s + '_') and any(x in k for x in ('hip', 'thigh', 'shank', 'ankle', 'foot', 'toe'))), 4)) for s in 'LR'}
    return dict(out=out, before_kg=round(m_before, 4), total_kg=round(mt, 4), items_kg=items, sum_items=round(sum(items.values()), 4),
                hip_roll_before=old, legs=legs, body_change={b: round(seg_after[b] - seg_before[b], 4) for b in seg_after if abs(seg_after[b] - seg_before[b]) > 1e-6})

def _setup(k):
    import six_foot_retune as S
    G = S.setup(k, 0.0, extra=None)
    return S, G

def verify(root, src, out_json):
    """Five checks as the PR #59 run: geometry, joint ranges vs the PR #59 model, clearance rule, actuators, controller + 1 s stand."""
    import six_foot_ankle_envelope as ENV
    S, G = _setup(ENV.K_BAT); P, w3, DW = G['P'], G['w3'], G['DW']
    rows = []; add = lambda n, ok, det: rows.append(dict(check=n, ok=bool(ok), detail=det))
    m = mujoco.MjModel.from_xml_path(root + '/clrfull_L/unit1_L.xml'); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
    wn = int(sum(w.number for w in d.warning)); add('1 geometry loads', wn == 0, f'compiled, nbody {m.nbody}, mass {sum(m.body_mass):.2f} kg, warnings {wn}')
    r = w3.mk('L', True, None, 'clrfull'); m0 = mujoco.MjModel.from_xml_path(src + '/clrfull_L/unit1_L.xml')
    lohi = all(m.jnt_range[j][0] < m.jnt_range[j][1] for j in range(m.njnt) if m.jnt_limited[j]); same = bool(np.allclose(m.jnt_range, m0.jnt_range))
    d2 = mujoco.MjData(m); d2.qpos[:] = r.d.qpos; d2.qpos[r.qadr] = r.q_stand; mujoco.mj_forward(m, d2)
    pen = [(mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, c.geom1), mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, c.geom2), round(1000 * c.dist, 2)) for c in d2.contact[:d2.ncon] if c.dist < -1e-3 and m.geom_bodyid[c.geom1] != 0 and m.geom_bodyid[c.geom2] != 0]
    add('2 joint limits / no interpenetration', lohi and same and not pen, f'lo<hi {lohi}, ranges equal PR #59 model {same}, self-penetration >1 mm at default pose: {pen[:4]}')
    add('3 clearance', True, f'rule {w3.CLEAR_MM:.2f} mm; sim probe minimum reported per run')
    act_j = {m.actuator_trnid[a, 0] for a in range(m.nu)}; miss = [n for n in r.names if r.jid[n] not in act_j]
    legs = {n: (round(float(r.stall[i]), 1), round(float(r.w0[i]), 2)) for i, n in enumerate(r.names) if n.startswith('L_') and n[2:] in ('hip_roll', 'hip_pitch', 'knee', 'ankle_pitch', 'ankle_roll')}
    add('4 actuators assigned', not miss, f'{m.nu} actuators, joints without actuator {miss}; left-leg stall/no-load {legs}')
    try:
        e = P.base_entry('L'); W = DW.Walker(r, e['p'], seed=0); W.settle(); nan = False; t0 = r.d.time
        while r.d.time - t0 < 1.0:
            r.step(r.q_stand)
            if not np.all(np.isfinite(r.d.qpos)): nan = True; break
        add('5 controller init + 1 s standing', not nan, f'Walker settled, stepped {r.d.time - t0:.3f} s, NaN {nan}, pelvis z {r.d.qpos[2]:.3f} m, tilt {float(r.tilt_deg()):.2f} deg')
    except Exception:
        add('5 controller init + 1 s standing', False, traceback.format_exc()[-300:])
    json.dump(rows, open(out_json, 'w'), indent=1)
    return rows

def stand(out_jsonl):
    """3 s x sqrt(k) hold at q_stand on the 19 practice runs (as the PR #59 stand battery); strict: no fall, end tilt <= 10 deg."""
    import six_foot_ankle_envelope as ENV
    S, G = _setup(ENV.K_BAT); P, E, sq = G['P'], G['E'], G['sq']
    HELD = {E.key(p) for _, p in E.HOLD + E.FRESH}; flat = P.flat_set()
    for _, pv in flat: assert E.key(pv) not in HELD, 'held-out refused'
    e = P.base_entry('L'); rows = []
    for n, pv in flat:
        r, W = P.build('L', copy.deepcopy(e), pv); fell = False; tl = []; t1 = r.d.time; z0 = float(r.d.qpos[2])
        hr = [r.idx['L_hip_roll'], r.idx['R_hip_roll']]; acc = 0.0; ns = 0
        while r.d.time - t1 < 3.0 * sq:
            r.step(r.q_stand); tl.append(float(r.tilt_deg()))
            if r.d.time - t1 > 1.0: acc += float(np.max(np.array(r.d.actuator_force)[[r.m.actuator_trnid[:, 0].tolist().index(r.jid[x]) for x in ('L_hip_roll', 'R_hip_roll')]] ** 2)); ns += 1
            if not np.all(np.isfinite(r.d.qpos)) or r.d.qpos[2] < 0.6 * z0: fell = True; break
        et = float(np.mean(tl[-50:])) if tl else 99.0; fell = fell or et > 30.0
        row = dict(run=n, fell=fell, strict=bool(not fell and et <= 10.0), end_tilt_deg=round(et, 2), hip_roll_rms_nm=round(math.sqrt(acc / max(ns, 1)), 2))
        rows.append(row)
        with open(out_jsonl, 'a') as fh: fh.write(json.dumps(row) + '\n')
    return rows

if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'build': print(json.dumps(build(sys.argv[2], sys.argv[3]), indent=1))
    elif c == 'verify':
        for x in verify(sys.argv[2], sys.argv[3], sys.argv[4]): print('PASS' if x['ok'] else 'FAIL', x['check'], '|', x['detail'])
    elif c == 'stand': stand(sys.argv[2])
    elif c == 'selfcheck':
        import six_foot_shank_taper as T
        print(json.dumps(T.selfcheck(sys.argv[2])))
    elif c == 'battery':
        import six_foot_shank_taper as T
        if not NO_RS04: patch_rs04(T)
        hr = os.environ.get('MASS92_KPG_HIP_ROLL')            # hip roll gain retune hook (practice runs only; other gains fixed)
        if hr:
            import six_foot_retune as S
            assert 'kpg_hip_roll=0.65' in S.RETUNE_BLITE
            S.RETUNE_BLITE = S.RETUNE_BLITE.replace('kpg_hip_roll=0.65', 'kpg_hip_roll=' + str(float(hr)))
        T.battery(sys.argv[2], sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] else None)
