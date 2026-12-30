"""Refresh the full-size fab package dimension tables and sim masses for the T-800 proportions (Dec 30, 2026, ESTIMATE).

Reads each variant from the regenerated Step 6 T-800 model (sim/mujoco/step6_10764_retune/models/<variant>/clrfull_L/unit1_L.xml,
T-800 proportions, standing height normalised to the design height) and rewrites the dimension and sim-mass fields of:
  - variant_dimensions_ESTIMATE.csv
  - fab_package_summary.json (variants[*].dims and reference_sim from six_foot_L_scenarioC)
  - variants/<variant>/<variant>_sim_params.json (facts)
  - variants/<variant>/README.md (dimension table)
design_baseline_mass_kg_ESTIMATE is the Step 6 107.64 kg anchored mass of the same model (FS-L-male = 107.64 kg, unchanged anchor).
Writes only under cad/fab_package_fullsize/. Usage: python update_t800_dimensions.py
"""
import os, sys, json, csv, re
import xml.etree.ElementTree as ET
import numpy as np
import mujoco

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(PKG, '..', '..'))
MODELS = os.path.join(REPO, 'sim', 'mujoco', 'step6_10764_retune', 'models')
REF = os.path.join(REPO, 'sim', 'mujoco', 'models', 'six_foot_L_scenarioC', 'clrfull_L', 'unit1_L.xml')
ORDER = ['FS-S-male','FS-S-female','FS-HD-S-male','FS-HD-S-female','FS-M-male','FS-M-female','FS-HD-M-male','FS-HD-M-female',
         'FS-L-male','FS-L-female','FS-HD-L-male','FS-HD-L-female']

def measure(path):
    m = mujoco.MjModel.from_xml_path(path); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
    B = {b.get('name'): b for b in ET.parse(path).getroot().iter('body')}
    f = lambda s: [float(v) for v in s.split()]
    jid = lambda nm: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, nm)
    j = lambda nm: d.xanchor[jid(nm)]
    def col(nm):
        g = [g for g in B[nm].findall('geom') if (g.get('name') or '').endswith('col0')][0]
        return [2 * v * 1000 for v in f(g.get('size'))]
    pel = col('pelvis'); foot = col('L_foot'); hand = col('L_hand'); head = col('head')
    r2 = lambda x: round(float(x), 2)
    return dict(
        thigh_len_mm=r2(np.linalg.norm(j('L_knee') - j('L_hip_pitch')) * 1000),
        shank_len_mm=r2(np.linalg.norm(j('L_ankle_pitch') - j('L_knee')) * 1000),
        upper_arm_len_mm=r2(-f(B['L_forearm'].get('pos'))[2] * 1000),
        forearm_len_mm=r2(-f(B['L_wrist_a'].get('pos'))[2] * 1000),
        hip_joint_spacing_mm=r2(2 * f(B['L_hip_yaw'].get('pos'))[1] * 1000),
        shoulder_joint_spacing_mm=r2(2 * f(B['L_shoulder_pitch'].get('pos'))[1] * 1000),
        knee_spacing_mm=r2(abs(j('L_knee')[1] - j('R_knee')[1]) * 1000),
        ankle_spacing_mm=r2(abs(j('L_ankle_pitch')[1] - j('R_ankle_pitch')[1]) * 1000),
        total_mass_kg=r2(m.body_mass.sum()),
        ribcage_width_mm=r2(pel[1]), pelvis_depth_mm=r2(pel[0]),
        foot_box_length_mm=r2(foot[0]), foot_box_width_mm=r2(foot[1]),
        hand_box_length_mm=r2(hand[2]), hand_box_width_mm=r2(hand[1]),
        head_box_mm='%.1f x %.1f x %.1f' % tuple(head))

D = {n: measure(os.path.join(MODELS, n, 'clrfull_L', 'unit1_L.xml')) for n in ORDER}
SRC = 'sim/mujoco/step6_10764_retune/models/<variant>/clrfull_L/unit1_L.xml (T-800 proportions, Dec 30 2026), upright pose qpos0'

# variant_dimensions_ESTIMATE.csv
p = os.path.join(PKG, 'variant_dimensions_ESTIMATE.csv')
rows = list(csv.DictReader(open(p))); fields = list(rows[0].keys())
for r in rows:
    d = D[r['variant']]
    for k, v in d.items():
        col = k + '_ESTIMATE'
        if col in r:
            r[col] = v if isinstance(v, str) else ('%.2f' % v if k == 'total_mass_kg' else ('%.1f' % v if k == 'shoulder_joint_spacing_mm' else '%g' % v))
    r['design_baseline_mass_kg_ESTIMATE'] = '%.2f' % d['total_mass_kg']
    r['source'] = SRC
# total_mass_kg_ESTIMATE: the Step 3 parametric sim mass (not mass-anchored). Recompute from the un-anchored parametric model.
sys.path.insert(0, os.path.join(REPO, 'sim', 'mujoco'))
import fullsize_parametric as FP
SPEC = {'S': 1524.0, 'M': 1676.0, 'L': 1830.0}
for r in rows:
    n = r['variant']; size = n.split('-')[-2] if 'HD' in n else n.split('-')[1]
    tier = 'hd' if 'HD' in n else 'standard'; sex = n.split('-')[-1]
    x, _ = FP.build_xml(SPEC[size], tier, sex, self_collide=False)
    r['total_mass_kg_ESTIMATE'] = '%.2f' % float(mujoco.MjModel.from_xml_string(x).body_mass.sum())
with open(p, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)
VD = {r['variant']: r for r in rows}

# fab_package_summary.json
p = os.path.join(PKG, 'fab_package_summary.json')
S = json.load(open(p))
ref = measure(REF)
rs = S['reference_sim']
for k, v in ref.items():
    if k in rs:
        rs[k] = v
rs['total_mass_kg'] = 95.6963
rs['proportions_source'] = 'T-800 rig x K = 1.8385/1.852 (sim/mujoco/reproportion_t800.py, Dec 30 2026)'
for n in ORDER:
    dims = S['variants'][n]['dims']
    for k, v in D[n].items():
        if k in dims:
            dims[k] = v
    dims['total_mass_kg'] = float(VD[n]['total_mass_kg_ESTIMATE'])
    dims['design_baseline_mass_kg_ESTIMATE'] = float(VD[n]['design_baseline_mass_kg_ESTIMATE'])
    S['variants'][n]['design_baseline_mass_kg_ESTIMATE'] = float(VD[n]['design_baseline_mass_kg_ESTIMATE'])
o9 = S.get('o9_mass_baseline', {})
o9['step3_FS_L_male_sim_kg'] = float(VD['FS-L-male']['total_mass_kg_ESTIMATE'])
o9['reconciliation_ratio'] = round(107.64 / o9['step3_FS_L_male_sim_kg'], 6)
o9['note_t800'] = 'Dec 30 2026: Step 3 FS-L-male sim mass on the T-800 proportions; the 107.64 kg anchor is unchanged.'
json.dump(S, open(p, 'w'), indent=1)

# sim params + variant README tables
LABELS = [
    ('Sim total mass', 'total_mass_kg', ' kg'),
    ('Thigh joint-to-joint length', 'thigh_len_mm', ' mm'),
    ('Shank joint-to-joint length', 'shank_len_mm', ' mm'),
    ('Upper arm joint-to-joint length', 'upper_arm_len_mm', ' mm'),
    ('Forearm joint-to-joint length', 'forearm_len_mm', ' mm'),
    ('Hip joint spacing', 'hip_joint_spacing_mm', ' mm'),
    ('Shoulder joint spacing', 'shoulder_joint_spacing_mm', ' mm'),
    ('Knee spacing', 'knee_spacing_mm', ' mm'),
    ('Ankle spacing', 'ankle_spacing_mm', ' mm'),
    ('Ribcage width (sim torso box)', 'ribcage_width_mm', ' mm'),
    ('Pelvis depth (sim torso box)', 'pelvis_depth_mm', ' mm'),
    ('Foot box length (sim)', 'foot_box_length_mm', ' mm'),
    ('Foot box width (sim)', 'foot_box_width_mm', ' mm'),
    ('Hand box length (sim)', 'hand_box_length_mm', ' mm'),
    ('Hand box width (sim)', 'hand_box_width_mm', ' mm'),
    ('Head box (sim)', 'head_box_mm', ' mm'),
]
for n in ORDER:
    p = os.path.join(PKG, 'variants', n, n + '_sim_params.json')
    J = json.load(open(p))
    facts = J.get('facts', J)
    for k, v in D[n].items():
        if k in facts:
            facts[k] = v
    if 'total_mass_kg' in facts:
        facts['total_mass_kg'] = float(VD[n]['total_mass_kg_ESTIMATE'])
    facts['proportions_source'] = 'T-800 proportions (Dec 30 2026)'
    json.dump(J, open(p, 'w'), indent=1)

    p = os.path.join(PKG, 'variants', n, 'README.md')
    t = open(p).read()
    t = t.replace('## Dimensions from the Step 3 parametric model', '## Dimensions from the Step 3 parametric model (T-800 proportions, Dec 30, 2026)')
    vals = dict(D[n]); vals['total_mass_kg'] = float(VD[n]['total_mass_kg_ESTIMATE'])
    for label, key, unit in LABELS:
        v = vals[key]
        txt = v if isinstance(v, str) else ('%.2f' % v if unit == ' kg' else '%.1f' % v)
        t = re.sub(r'^\| ' + re.escape(label) + r' \| [^|]*\|$', '| ' + label + ' | ' + txt + unit + ' |', t, flags=re.M)
    open(p, 'w').write(t)
print('T-800 dimension tables updated for', len(ORDER), 'variants')
for n in ORDER:
    print(n, VD[n]['total_mass_kg_ESTIMATE'], VD[n]['design_baseline_mass_kg_ESTIMATE'], D[n]['thigh_len_mm'], D[n]['shank_len_mm'], D[n]['upper_arm_len_mm'], D[n]['forearm_len_mm'])
