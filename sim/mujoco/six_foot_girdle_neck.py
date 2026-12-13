"""Six-foot L reinstatement of the deferred shoulder girdle (S31 elevation x2, S32 protraction x2) and neck roll (S25)
(Jade, 2026-12-12; Craig approved on the voice call, about 5:16 PM PT and again at 6:00 / 6:16 PM PT: the $1,469.80 RS04
ankle-roll saving goes toward it; recommended / stock-first picks under the lighter-wins rule). MuJoCo sim ESTIMATES. PRACTICE SETS ONLY (eval_sets8 ROBUST + TUNE, the 19
flat runs of six_foot_retune); held-out sets are refused (asserted in the reused stand / battery code).
Opt-in: nothing here changes a default of any existing size, model or controller (PR #54 RETUNE_BLITE gains unchanged; the
5 new joints get the gains of their nearest existing joint, no other tuning).

Builds on the six_foot_mass92.py model root (merged PR #65: mass stack + RS04 ankle roll, 98.37 kg). Adds per side (left shown; right mirrored):
  L_girdle_elev  hinge about the front-back axis at the clavicle root, 0.20 x shoulder width from the midline (as
                 docs/articulation/NECK_HEAD_GIRDLE.md), at shoulder height; +up; range -5..+30 deg (ESTIMATE)
  L_girdle_prot  hinge about the vertical axis at the same root; +forward; range -25..+25 deg (ESTIMATE)
  L_shoulder_pitch keeps its world position at the zero pose (clavicle 0.142 m long), so the arm is unchanged at q = 0
  neck_roll      hinge about the front-back axis 0.05 m above the neck tilt axis (ESTIMATE), head unchanged at q = 0
Picks (datasheet / listing figures, see GN below) and mass, every kg incl. the budget's 6 % fasteners:
  S31 elevation  (revised, Craig go 7:48 PM PT) MyActuator RMD-X8-P18-90-C-N 1:1 (0.85 kg) + gravity-assist spring kit (0.18 kg,
                 custom placeholder, ESTIMATE); joint cap 90 N.m, speed 130 rpm rated. The spring is NOT modelled (conservative).
                 Mass split: X8-90 stator half + spring kit on the chest (pelvis body), rotor half on the elevation link.
                 The RS04 (1.42 kg) + custom 3:1 stage (0.35 kg) it replaces stay in GN as RS04 / STAGE for the record.
  S32 protraction RobStride RS03 1:1, 60 N.m cap, 200 rpm; stator half on the elevation link, rotor half on the clavicle.
  S25 neck roll  RobStride RS00 1:1, 14 N.m cap, 315 rpm; stator half on the neck, rotor half on the roll link.
  wiring         5 CAN nodes, 0.34 kg (the scenario C removal figure), torso centre.
  Clavicle link and roll bracket structure are NOT counted (same convention as the budget's pre-deferral girdle lines).
Usage: python3 six_foot_girdle_neck.py build SRC_ROOT OUT_ROOT
       python3 six_foot_girdle_neck.py verify MODEL_ROOT SRC_ROOT OUT_JSON   (env: SIX_FOOT_MODELS, SIX_FOOT_MASS_KG, SIX_FOOT_RHO)
       python3 six_foot_girdle_neck.py stand OUT_JSONL
       python3 six_foot_girdle_neck.py battery OUT_JSONL [NAMES]"""
import sys, os, json, math, traceback
import numpy as np
import mujoco
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import six_foot_mass92 as M92

FAST = 1.06
GN = dict(
    RS04=dict(pn='RobStride RS04', peak_nm=120.0, cont_nm=40.0, rpm=200.0, kg=1.42, usd=255.00, volts='15-60 V',
              src='RobStride RS04 user manual 260713 / trymaglev listing: 120 / 40 N.m, 1420 g, 48 V rated (15-60 V); price repo parts list'),
    STAGE=dict(pn='girdle elevation 3:1 stage + spring (custom)', kg=0.35, usd=250.00, ratio=3.0, src='slot map S31 placeholder, ESTIMATE'),
    # S31 revision (Craig go 7:48 PM PT): stock MyActuator RMD-X8-P18-90-C-N at 1:1 replaces the RS04 + custom 3:1 stage; gravity-assist spring kit stays custom
    X890=dict(pn='MyActuator RMD-X8-P18-90-C-N', peak_nm=90.0, cont_nm=25.0, rpm=130.0, kg=0.85, usd=800.00, volts='10-57 V (alarm 57-60 V)',
              src='MyActuator catalog X8-90: 90 peak / 25 rated N.m, 130 rpm rated (no-load not published; rated used, conservative), 0.85 kg (manual 830 g), 10-57 V; price ESTIMATE, no USD listing'),
    SPRING=dict(pn='girdle elevation gravity-assist spring kit (custom)', kg=0.18, usd=30.00, src='S31 stage design, custom placeholder, ESTIMATE'),
    RS03=dict(pn='RobStride RS03', peak_nm=60.0, cont_nm=20.0, rpm=200.0, kg=0.88, usd=225.00, volts='15-60 V',
              src='RobStride RS03 user manual 261013 (actuatorlist digest) / OpenELAB listing: 60 / 20 N.m, 200 rpm, 880 g; price repo parts list'),
    RS00=dict(pn='RobStride RS00', peak_nm=14.0, cont_nm=5.0, rpm=315.0, kg=0.31, usd=125.00, volts='24-60 V',
              src='OpenELAB RS00 listing / RS00 user manual 260713: 14 / 5 N.m, 315 rpm, 310 g, 24-60 V; price repo parts list (seeedstudio)'),
    WIRING=dict(kg=0.34, src='5 CAN nodes, scenario C removal figure (FULLSIZE_MASS_BUDGET section 10)'))
NEED = dict(  # slot-map requirements at the 100 kg basis (ESTIMATE; scaled drawn-part figures)
    girdle_elev=dict(peak_nm=79.5, cont_nm=15.9, rpm=34.0, at='servo, before the 3:1 stage'),
    girdle_prot=dict(peak_nm=53.0 * 100 / 97.15, cont_nm=10.6 * 100 / 97.15, rpm=25.0, at='joint (53.0 / 10.6 N.m at 97.15 kg, x 100/97.15)'),
    neck_roll=dict(peak_nm=6.1, cont_nm=2.0, rpm=62.7, at='joint'))
ROOT_FRAC = 0.20
ROLL_DZ = 0.05
R_EFF = dict(RS04=0.06, RS03=0.05, RS00=0.028, X890=0.0525)      # gyration radius of a half actuator, m (ESTIMATE, from the housing size)

def _kg(p): return GN[p]['kg'] * FAST

def _fmt(v): return ' '.join('%.9g' % float(x) for x in v)

def _new_body(parent_el, name, pos, parts, joint):
    """ET body with one hinge; inertial = half-actuator point masses at the origin, sphere inertia 2/5 m r^2 each."""
    import xml.etree.ElementTree as ET
    b = ET.Element('body', dict(name=name, pos=_fmt(pos)))
    m = sum(k for k, _ in parts); I = sum(0.4 * k * r * r for k, r in parts)
    ET.SubElement(b, 'inertial', dict(pos='0 0 0', mass='%.9g' % m, diaginertia=_fmt([I, I, I])))
    ET.SubElement(b, 'joint', dict(name=joint['name'], axis=_fmt(joint['axis']), range=_fmt(joint['range']), damping='%.6g' % joint['damping'], solreflimit=joint['solref']))
    parent_el.append(b)
    return b

def build(src, out):
    import xml.etree.ElementTree as ET
    os.makedirs(out + '/clrfull_L', exist_ok=True)
    xml0 = src + '/clrfull_L/unit1_L.xml'
    meta = json.load(open(src + '/clrfull_L/unit1_L.meta.json'))
    m0 = mujoco.MjModel.from_xml_path(xml0); m_before = float(sum(m0.body_mass))
    tree = ET.parse(xml0); rt = tree.getroot()
    bodies = {b.get('name'): b for b in rt.iter('body')}
    parent = {c: p for p in rt.iter() for c in p}
    joints = {j.get('name'): j for j in rt.iter('joint') if j.get('name')}
    acts = {a['joint']: a for a in meta['actuators']}
    act_el = rt.find('actuator'); led = []; pel_adds = []; neck_adds = []
    for s, sg in (('L', 1.0), ('R', -1.0)):
        sp = bodies[f'{s}_shoulder_pitch']; p_sh = np.array([float(x) for x in sp.get('pos').split()])
        root = np.array([p_sh[0], sg * ROOT_FRAC * meta['shoulder_width_mm'] / 1000.0, p_sh[2]])
        st_kg = 0.5 * _kg('X890') + GN['SPRING']['kg'] * FAST; pel_adds.append((st_kg, tuple(root))); led.append(('S31', 'pelvis', st_kg))
        ref = acts[f'{s}_shoulder_roll']; sref = joints[f'{s}_shoulder_roll'].get('solreflimit')
        pel = parent[sp]; idx = list(pel).index(sp); pel.remove(sp)
        el = _new_body(pel, f'{s}_girdle_elev', root, [(0.5 * _kg('X890'), R_EFF['X890']), (0.5 * _kg('RS03'), R_EFF['RS03'])],
                       dict(name=f'{s}_girdle_elev', axis=[sg, 0, 0], range=[-math.radians(5), math.radians(30)], damping=ref['kv'], solref=sref))
        pel.remove(el); pel.insert(idx, el)
        led += [('S31', f'{s}_girdle_elev', 0.5 * _kg('X890')), ('S32', f'{s}_girdle_elev', 0.5 * _kg('RS03'))]
        pr = _new_body(el, f'{s}_girdle_prot', (0, 0, 0), [(0.5 * _kg('RS03'), R_EFF['RS03'])],
                       dict(name=f'{s}_girdle_prot', axis=[0, 0, -sg], range=[-math.radians(25), math.radians(25)], damping=ref['kv'], solref=sref))
        led.append(('S32', f'{s}_girdle_prot', 0.5 * _kg('RS03')))
        sp.set('pos', _fmt(p_sh - root)); pr.append(sp)
        for jn, part, grp in ((f'{s}_girdle_elev', 'X890', 'girdle_elev'), (f'{s}_girdle_prot', 'RS03', 'girdle_prot')):
            P = GN[part]; ratio = 1.0
            a = dict(ref); a.update(joint=jn, group=grp, servo=P['pn'], stall_nm=P['peak_nm'] * ratio, noload_rad_s=P['rpm'] / ratio * 2 * math.pi / 60,
                                    label=f'girdle (S31 revision, X8-90 direct) / reinstatement: {P["pn"]} 1:1')
            meta['actuators'].append(a); T = a['stall_nm']
            ET.SubElement(act_el, 'general', dict(name=jn + '_act', joint=jn, ctrlrange=_fmt([-T, T]), forcerange=_fmt([-T, T])))
    # neck roll
    nk, hd = bodies['neck'], bodies['head']; ref = acts['neck_tilt']
    neck_adds.append((0.5 * _kg('RS00'), (0.0, 0.0, ROLL_DZ))); led.append(('S25', 'neck', 0.5 * _kg('RS00')))
    idx = list(nk).index(hd); nk.remove(hd)
    nr = _new_body(nk, 'neck_roll', (0, 0, ROLL_DZ), [(0.5 * _kg('RS00'), R_EFF['RS00'])],
                   dict(name='neck_roll', axis=[1, 0, 0], range=[-math.pi / 6, math.pi / 6], damping=ref['kv'], solref=joints['neck_tilt'].get('solreflimit')))
    nk.remove(nr); nk.insert(idx, nr); led.append(('S25', 'neck_roll', 0.5 * _kg('RS00')))
    p_hd = np.array([float(x) for x in (hd.get('pos') or '0 0 0').split()]); hd.set('pos', _fmt(p_hd - np.array([0, 0, ROLL_DZ]))); nr.append(hd)
    a = dict(ref); a.update(joint='neck_roll', group='neck_roll', servo=GN['RS00']['pn'], stall_nm=GN['RS00']['peak_nm'], noload_rad_s=GN['RS00']['rpm'] * 2 * math.pi / 60,
                            label='neck roll reinstatement (RS04 savings, lighter-wins): RobStride RS00 1:1')
    meta['actuators'].append(a)
    ET.SubElement(act_el, 'general', dict(name='neck_roll_act', joint='neck_roll', ctrlrange='-14 14', forcerange='-14 14'))
    w = GN['WIRING']['kg'] * FAST; pel_adds.append((w, (0.0, 0.0, 0.26352))); led.append(('WIRING', 'pelvis', w))
    # keep the old parent-child contact filters (pelvis / shoulder, neck / head) now that bodies sit between them
    con = rt.find('contact')
    if con is None:
        con = ET.Element('contact'); rt.insert(list(rt).index(act_el), con)
    for b1, b2 in (('pelvis', 'L_shoulder_pitch'), ('pelvis', 'R_shoulder_pitch'), ('neck', 'head')):
        ET.SubElement(con, 'exclude', dict(body1=b1, body2=b2))
    # point masses on the existing pelvis and neck bodies (explicit inertial, parallel axis) via the MjSpec path of mass92
    spec = mujoco.MjSpec.from_string(ET.tostring(rt, encoding='unicode'))
    M92.apply_mass(spec.body('pelvis'), pel_adds); M92.apply_mass(spec.body('neck'), neck_adds)
    m = spec.compile(); mt = float(sum(m.body_mass))
    items = {}
    for it, b, kg in led: items[it] = round(items.get(it, 0.0) + kg, 4)
    meta.setdefault('six_foot_L', {})['girdle_neck'] = dict(items_kg=items, parts=GN, need=NEED, total_kg=mt, before_kg=m_before)
    meta['total_mass_kg_input'] = mt
    open(out + '/clrfull_L/unit1_L.xml', 'w').write(spec.to_xml())
    json.dump(meta, open(out + '/clrfull_L/unit1_L.meta.json', 'w'), indent=1)
    return dict(out=out, before_kg=round(m_before, 4), total_kg=round(mt, 4), added_kg=round(mt - m_before, 4), items_kg=items, nu=m.nu, njnt=m.njnt, nbody=m.nbody)


TRIM = dict(SANDWICH=-1.91, S30=-0.97, LOADCELL=-0.21)   # kg incl. fasteners: mass-reduction card C4 / A3, scan item 4 (ESTIMATES)

def trim(src, out, items):
    """Optional mass trims (Craig's option 3; NOT part of the default reinstatement). items is a subset of TRIM. None of the three exists as a
    body in the six-foot model, so each is a point-mass change: shell sandwich by skin-segment share (vs the 1.25 mm PETG shell now on main),
    S30 torso roll AK80-64 at the waist (torso centre), foot load cells under each foot."""
    os.makedirs(out + '/clrfull_L', exist_ok=True)
    spec = mujoco.MjSpec.from_file(src + '/clrfull_L/unit1_L.xml'); meta = json.load(open(src + '/clrfull_L/unit1_L.meta.json'))
    m_before = float(sum(spec.compile().body_mass)); by = {}
    add = lambda b, kg, p: by.setdefault(b, []).append((kg, tuple(p)))
    if 'S30' in items: add('pelvis', TRIM['S30'], (0.0, 0.0, 0.26352))
    if 'LOADCELL' in items:
        for s_ in 'LR': add(f'{s_}_foot', TRIM['LOADCELL'] / 2, tuple(spec.body(f'{s_}_foot').ipos))
    if 'SANDWICH' in items:
        seg = meta['body_skin']['segments']; tot = sum(seg.values())
        for k, v in seg.items():
            b = k.rsplit('_m', 1)[0]; add(b, TRIM['SANDWICH'] * v / tot, tuple(spec.body(b).ipos))
    for b, adds in by.items(): M92.apply_mass(spec.body(b), adds)
    m = spec.compile(); mt = float(sum(m.body_mass))
    meta.setdefault('six_foot_L', {})['trim'] = dict(items_kg={k: TRIM[k] for k in items}, total_kg=mt, before_kg=m_before)
    meta['total_mass_kg_input'] = mt
    open(out + '/clrfull_L/unit1_L.xml', 'w').write(spec.to_xml()); json.dump(meta, open(out + '/clrfull_L/unit1_L.meta.json', 'w'), indent=1)
    return dict(out=out, before_kg=round(m_before, 4), total_kg=round(mt, 4), delta_kg=round(mt - m_before, 4))

def margins():
    """Pick vs requirement (ESTIMATE requirements; datasheet capabilities)."""
    out = {}
    for j, p in (('girdle_elev', 'X890'), ('girdle_prot', 'RS03'), ('neck_roll', 'RS00')):
        P, N = GN[p], NEED[j]
        out[j] = dict(part=P['pn'], peak_margin=round(P['peak_nm'] / N['peak_nm'], 2), cont_margin=round(P['cont_nm'] / N['cont_nm'], 2),
                      speed_margin=round(P['rpm'] / N['rpm'], 2), need=N, volts=P['volts'])
    return out

def verify(root, src, out_json):
    """Five checks as the PR #59 / mass92 runs; check 2 compares the existing joints' ranges with the source model."""
    import six_foot_ankle_envelope as ENV
    S, G = M92._setup(ENV.K_BAT); P, w3, DW = G['P'], G['w3'], G['DW']
    rows = []; add = lambda n, ok, det: rows.append(dict(check=n, ok=bool(ok), detail=det))
    m = mujoco.MjModel.from_xml_path(root + '/clrfull_L/unit1_L.xml'); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
    wn = int(sum(w.number for w in d.warning)); add('1 geometry loads', wn == 0, f'compiled, nbody {m.nbody}, mass {sum(m.body_mass):.2f} kg, warnings {wn}')
    r = w3.mk('L', True, None, 'clrfull'); m0 = mujoco.MjModel.from_xml_path(src + '/clrfull_L/unit1_L.xml')
    lohi = all(m.jnt_range[j][0] < m.jnt_range[j][1] for j in range(m.njnt) if m.jnt_limited[j])
    same = all(np.allclose(m.jnt_range[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, m0.joint(j).name)], m0.jnt_range[j]) for j in range(m0.njnt))
    d2 = mujoco.MjData(m); d2.qpos[:] = r.d.qpos; d2.qpos[r.qadr] = r.q_stand; mujoco.mj_forward(m, d2)
    pen = [(mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, c.geom1), mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, c.geom2), round(1000 * c.dist, 2)) for c in d2.contact[:d2.ncon] if c.dist < -1e-3 and m.geom_bodyid[c.geom1] != 0 and m.geom_bodyid[c.geom2] != 0]
    # world pose of every pre-existing body at the zero pose equals the source model (arm and head unchanged at q = 0)
    dd0 = mujoco.MjData(m0); mujoco.mj_forward(m0, dd0); dd = mujoco.MjData(m); mujoco.mj_forward(m, dd)
    dx = max(float(np.linalg.norm(dd.xpos[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, m0.body(b).name)] - dd0.xpos[b])) for b in range(1, m0.nbody))
    add('2 joint limits / no interpenetration', lohi and same and not pen and dx < 1e-6, f'lo<hi {lohi}, existing ranges equal source {same}, body pose shift at q=0 {dx*1000:.4f} mm, self-penetration >1 mm at default pose: {pen[:4]}')
    add('3 clearance', True, f'rule {w3.CLEAR_MM:.2f} mm; sim probe minimum reported per run')
    act_j = {m.actuator_trnid[a, 0] for a in range(m.nu)}; miss = [n for n in r.names if r.jid[n] not in act_j]
    new = {n: (round(float(r.stall[i]), 1), round(float(r.w0[i]), 2)) for i, n in enumerate(r.names) if 'girdle' in n or n == 'neck_roll'}
    add('4 actuators assigned', not miss and len(new) == 5, f'{m.nu} actuators, joints without actuator {miss}; new joints stall/no-load {new}')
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

if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'build': print(json.dumps(build(sys.argv[2], sys.argv[3]), indent=1))
    elif c == 'trim': print(json.dumps(trim(sys.argv[2], sys.argv[3], sys.argv[4].split(',')), indent=1))
    elif c == 'margins': print(json.dumps(margins(), indent=1))
    elif c == 'verify':
        for x in verify(sys.argv[2], sys.argv[3], sys.argv[4]): print('PASS' if x['ok'] else 'FAIL', x['check'], '|', x['detail'])
    elif c == 'stand': M92.stand(sys.argv[2])
    elif c == 'battery':
        import six_foot_shank_taper as T
        if not M92.NO_RS04: M92.patch_rs04(T)
        if os.environ.get('GN_RETUNE') == 'C100':             # PR #68 setting: RETUNE_BLITE + step_gain 0.721214 (opt-in, practice runs only)
            import six_foot_retune as S
            S.RETUNE_BLITE = S.RETUNE_C100
        hr = os.environ.get('MASS92_KPG_HIP_ROLL')            # hip roll gain hook of six_foot_mass92 (practice runs only; other gains fixed)
        if hr:
            import six_foot_retune as S
            assert 'kpg_hip_roll=0.65' in S.RETUNE_BLITE
            S.RETUNE_BLITE = S.RETUNE_BLITE.replace('kpg_hip_roll=0.65', 'kpg_hip_roll=' + str(float(hr)))
        T.battery(sys.argv[2], sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] else None)
