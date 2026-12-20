"""Unit-1 full-size fab package generator (local, Dec 20, 2026).

Derives, for the 12 full-size variants (FS-S, FS-HD-S, FS-M, FS-HD-M, FS-L, FS-HD-L x male / female):
  - sim-model envelope STEP files (layout geometry from the Step 3 parametric MuJoCo model; ESTIMATE, NOT fabrication CAD)
  - uniformly scaled frame STEP files from the six-foot L frame CAD rev B, ONLY for the 3 male Standard variants
    (FS-L-male is the rev B geometry unchanged; FS-M-male and FS-S-male are uniform scales; ESTIMATE)
  - per-variant frame parts lists, bills of materials, variant dimension sheets
Every derived dimension, mass and cost is an ESTIMATE. Nothing is built or measured.

Run from the repo root with a Python that has CadQuery and MuJoCo:
  taskset -c 7 nice -n 19 python cad/fab_package_fullsize/scripts/build_fab_package.py
Reads existing files only; writes only under cad/fab_package_fullsize/.
"""
import os, sys, csv, json, glob, shutil, math
import xml.etree.ElementTree as ET
import numpy as np
import mujoco
import cadquery as cq
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Trsf, gp_Ax2, gp_Pnt, gp_Dir, gp_Ax3
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeSphere, BRepPrimAPI_MakeCone
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PKG))
SIM = os.path.join(REPO, 'sim', 'mujoco')
sys.path.insert(0, SIM)
import fullsize_parametric as fp

REVB = os.path.join(REPO, 'cad', 'frame_6ftL', 'revB', 'pkg')
REVB_STEP = os.path.join(REVB, 'step')
PARTS_CSV = os.path.join(REVB, 'U1L_frame_parts_list_revB.csv')
SLOTMAP = os.path.join(REPO, 'docs', 'mechanical', 'SLOT_MAP_6FT_L.md')

VARIANTS = []
for h, code in ((1524.0, 'S'), (1676.0, 'M'), (1830.0, 'L')):
    for tier in ('standard', 'hd'):
        for sex in ('male', 'female'):
            VARIANTS.append(dict(name='FS-%s%s-%s' % ('HD-' if tier == 'hd' else '', code, sex),
                                 model='FS-%s%s' % ('HD-' if tier == 'hd' else '', code),
                                 h=h, tier=tier, sex=sex))

def r2(x): return round(float(x), 2)

# ------------------------------------------------------------------ sim model facts
def model_facts(xml):
    m = mujoco.MjModel.from_xml_string(xml); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
    bid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, n)
    P = lambda n: d.xpos[bid(n)] * 1000.0
    dist = lambda a, b: float(np.linalg.norm(P(a) - P(b)))
    f = dict(
        thigh_len_mm=dist('L_shank', 'L_thigh'), shank_len_mm=dist('L_ankle', 'L_shank'),
        upper_arm_len_mm=dist('L_forearm', 'L_upper_arm'), forearm_len_mm=dist('L_wrist_a', 'L_forearm'),
        hip_joint_spacing_mm=abs(P('L_hip_yaw')[1] - P('R_hip_yaw')[1]),
        shoulder_joint_spacing_mm=abs(P('L_shoulder_pitch')[1] - P('R_shoulder_pitch')[1]),
        knee_spacing_mm=abs(P('L_shank')[1] - P('R_shank')[1]),
        ankle_spacing_mm=abs(P('L_ankle')[1] - P('R_ankle')[1]),
        total_mass_kg=float(m.body_mass.sum()))
    G = {}
    for i in range(m.ngeom):
        n = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, i)
        if n: G[n] = m.geom_size[i] * 1000.0
    f['ribcage_width_mm'] = 2 * G['pelvis_col0'][1]
    f['pelvis_depth_mm'] = 2 * G['pelvis_col0'][0]
    f['foot_box_length_mm'] = 2 * G['L_foot_col0'][0]
    f['foot_box_width_mm'] = 2 * G['L_foot_col0'][1]
    f['hand_box_length_mm'] = 2 * G['L_hand_col0'][2]
    f['hand_box_width_mm'] = 2 * G['L_hand_col0'][1]
    f['head_box_mm'] = '%.1f x %.1f x %.1f' % tuple(2 * G['head_col0'])
    lo, hi = fp.vertical_extent(m, d)
    f['standing_height_mm'] = (hi - lo) * 1000.0
    return {k: (r2(v) if isinstance(v, (float, np.floating)) else v) for k, v in f.items()}, m, d

# ------------------------------------------------------------------ envelope STEP from sim geoms
def geom_shape(m, d, g):
    t = m.geom_type[g]; s = m.geom_size[g] * 1000.0
    R = d.geom_xmat[g].reshape(3, 3); c = d.geom_xpos[g] * 1000.0
    zax = R[:, 2]
    ax = lambda origin, z: gp_Ax2(gp_Pnt(*origin), gp_Dir(*z))
    if t == mujoco.mjtGeom.mjGEOM_BOX:
        loc = c - R @ s
        a3 = gp_Ax2(gp_Pnt(*loc), gp_Dir(*zax), gp_Dir(*R[:, 0]))
        return BRepPrimAPI_MakeBox(a3, float(2 * s[0]), float(2 * s[1]), float(2 * s[2])).Shape()
    if t == mujoco.mjtGeom.mjGEOM_CYLINDER:
        return BRepPrimAPI_MakeCylinder(ax(c - zax * s[1], zax), float(s[0]), float(2 * s[1])).Shape()
    if t == mujoco.mjtGeom.mjGEOM_SPHERE:
        return BRepPrimAPI_MakeSphere(gp_Pnt(*c), float(s[0])).Shape()
    if t == mujoco.mjtGeom.mjGEOM_CAPSULE:
        cyl = BRepPrimAPI_MakeCylinder(ax(c - zax * s[1], zax), float(s[0]), float(2 * s[1])).Shape()
        comp = TopoDS_Compound(); b = BRep_Builder(); b.MakeCompound(comp)
        b.Add(comp, cyl)
        b.Add(comp, BRepPrimAPI_MakeSphere(gp_Pnt(*(c - zax * s[1])), float(s[0])).Shape())
        b.Add(comp, BRepPrimAPI_MakeSphere(gp_Pnt(*(c + zax * s[1])), float(s[0])).Shape())
        return comp
    return None

def envelope_step(m, d, out):
    comp = TopoDS_Compound(); b = BRep_Builder(); b.MakeCompound(comp)
    n = 0; skipped = []
    for g in range(m.ngeom):
        name = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g) or ''
        if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_PLANE or name == 'floor': continue
        if name.endswith('_fill'): continue   # visual fill shells duplicate the structural boxes
        sh = geom_shape(m, d, g)
        if sh is None: skipped.append(name); continue
        b.Add(comp, sh); n += 1
    cq.exporters.export(cq.Shape.cast(comp), out)
    return n, skipped

# ------------------------------------------------------------------ scaled frame STEP
def scale_step(src, dst, k):
    s = cq.importers.importStep(src)
    if abs(k - 1.0) < 1e-12:
        shutil.copyfile(src, dst)
        o = s.val()
    else:
        t = gp_Trsf(); t.SetScaleFactor(k)
        o = cq.Shape.cast(BRepBuilderAPI_Transform(s.val().wrapped, t, True).Shape())
        cq.exporters.export(o, dst)
    v0 = sum(x.Volume() for x in s.solids().vals())
    chk = cq.importers.importStep(dst)
    v1 = sum(x.Volume() for x in chk.solids().vals())
    valid = all(BRepCheck_Analyzer(x.wrapped).IsValid() for x in chk.solids().vals())
    bb0 = s.val().BoundingBox(); bb1 = chk.val().BoundingBox()
    ok = valid and abs(v1 / v0 / k ** 3 - 1) < 1e-6 and all(abs(b1 / b0 / k - 1) < 1e-6 for b0, b1 in ((bb0.xlen, bb1.xlen), (bb0.ylen, bb1.ylen), (bb0.zlen, bb1.zlen)))
    return dict(volume_ratio_over_k3=v1 / v0 / k ** 3, valid=valid, ok=ok,
                bbox=[r2(bb1.xlen), r2(bb1.ylen), r2(bb1.zlen)], nsolids=len(chk.solids().vals()))

# ------------------------------------------------------------------ source tables
def read_parts():
    with open(PARTS_CSV) as f: return list(csv.DictReader(f))

def read_slotmap_bom():
    L = open(SLOTMAP).read().split('\n')
    start = [i for i, l in enumerate(L) if l.startswith('| Slot | Item |')][0]
    rows = []; cat = None
    for l in L[start + 2:]:
        if not l.startswith('|'): break
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if c[0].startswith('**'): cat = c[0].strip('* '); continue
        if 'Subtotal' in c[1]: continue
        rows.append(dict(category=cat, slot=c[0], item=c[1].replace('|', '/'), qty=c[2], unit_usd=c[3], line_usd=c[4],
                         stock_custom=c[5], source=c[6] if len(c) > 6 else ''))
    return rows

def money(s):
    import re
    if 'unpriced' in s: return None
    mm = re.search(r'\$([0-9,]+\.\d\d)', s)
    return float(mm.group(1).replace(',', '')) if mm else None

PART_GROUP = [  # (predicate on part_no, group)
    ('U1L-DK-HIP-01', 'hip deck (width follows hip spacing)'),
    ('U1L-DK-SHO-01', 'shoulder deck (width follows shoulder spacing)'),
    ('U1L-FT-TH-01', 'thigh tube-end fitting'), ('U1L-FT-SH-01', 'shank tube-end fitting'),
    ('U1L-FT-UA-01', 'upper-arm tube-end fitting'), ('U1L-FT-FA-01', 'forearm tube-end fitting'),
    ('U1L-FT-LG-01', 'torso longeron tube-end fitting'),
    ('U1L-FP-', 'foot'), ('U1L-BT-', 'battery / pod brackets'),
]
def group_of(pn):
    for pre, g in PART_GROUP:
        if pn.startswith(pre): return g
    return 'joint brackets / girdle / neck / shank cradle'

def main():
    parts = read_parts(); bom = read_slotmap_bom()
    ref_xml = open(fp.REF_XML).read()
    ref_facts, _, _ = model_facts(ref_xml)
    summary = dict(reference_sim=ref_facts, variants={})
    os.makedirs(os.path.join(PKG, 'variants'), exist_ok=True)
    for v in VARIANTS:
        xml, params = fp.build_xml(v['h'], v['tier'], v['sex'])
        facts, m, d = model_facts(xml)
        vd = os.path.join(PKG, 'variants', v['name']); os.makedirs(vd, exist_ok=True)
        k_design = v['h'] / 1830.0
        male_std = v['sex'] == 'male' and v['tier'] == 'standard'
        info = dict(variant=v['name'], model=v['model'], height_mm=v['h'], tier=v['tier'], frame=v['sex'],
                    uniform_scale_vs_6ftL_design=round(k_design, 5),
                    sim_scale_vs_ref_extent=params['scale_vs_ref_extent'], sim_vertical_refit=params['vertical_refit'],
                    hd_mass_k=params['hd_mass_k'], dims=facts)
        # envelope
        env = os.path.join(vd, 'envelope'); os.makedirs(env, exist_ok=True)
        n, skipped = envelope_step(m, d, os.path.join(env, v['name'] + '_sim_envelope_ESTIMATE.step'))
        info['envelope_solids'] = n; info['envelope_skipped'] = skipped
        json.dump(dict(params=params, facts=facts), open(os.path.join(vd, v['name'] + '_sim_params.json'), 'w'), indent=1)
        # frame CAD
        checks = {}
        if male_std:
            sd = os.path.join(vd, 'step'); os.makedirs(sd, exist_ok=True)
            for src in sorted(glob.glob(os.path.join(REVB_STEP, '*.step'))):
                base = os.path.basename(src).replace('U1L-', v['name'] + '-', 1)
                checks[base] = scale_step(src, os.path.join(sd, base), k_design)
            info['frame_cad'] = 'rev B geometry unchanged (copy)' if k_design == 1.0 else 'uniform scale %.5f of rev B (ESTIMATE)' % k_design
        else:
            info['frame_cad'] = 'OPEN DESIGN ITEM: no fabrication CAD derived'
        info['step_checks'] = checks
        info['step_all_ok'] = all(c['ok'] for c in checks.values()) if checks else None
        # parts list
        with open(os.path.join(vd, v['name'] + '_frame_parts_list_ESTIMATE.csv'), 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['part_no', 'source_revB_part_no', 'name', 'family', 'group', 'qty', 'handing', 'material', 'finish', 'process',
                        'bbox_mm_xyz_ESTIMATE', 'model_mass_line_kg_ESTIMATE', 'est_mass_line_kg_ESTIMATE',
                        'est_fab_cost_line_usd_low', 'est_fab_cost_line_usd_high', 'step_files', 'cad_status', 'derivation'])
            for p in parts:
                pn = p['part_no'].replace('U1L-', v['name'] + '-', 1)
                if male_std:
                    k = k_design
                    bb = 'x'.join('%.1f' % (float(x) * k) for x in p['bbox_mm_xyz'].split('x'))
                    mm = '%.4f' % (float(p['model_mass_line_kg']) * k ** 3)
                    me = '%.4f' % (float(p['est_mass_line_kg']) * k ** 3)
                    steps = ' '.join(s.replace('U1L-', v['name'] + '-', 1) for s in p['step_files'].split())
                    status = 'derived: ' + info['frame_cad']
                    deriv = 'rev B value x %.5f (lengths) / x %.5f (mass, k^3)' % (k, k ** 3) if k != 1 else 'rev B value unchanged'
                    cost = (p['est_fab_cost_line_usd_low'], p['est_fab_cost_line_usd_high']) if k == 1 else ('not derived', 'not derived')
                else:
                    bb = mm = me = 'open'; steps = ''
                    status = 'OPEN DESIGN ITEM'
                    cost = ('not derived', 'not derived')
                    if v['sex'] == 'female':
                        deriv = 'female frame is non-uniform (segment and width factors differ); needs female-specific part design'
                    else:
                        deriv = 'HD tier: same outer geometry as the Standard tier at this height and frame, spar walls x1.5; HD frame parts not designed'
                w.writerow([pn, p['part_no'], p['name'], p['family'], group_of(p['part_no']), p['qty'], p['handing'], p['material'], p['finish'], p['process'],
                            bb, mm, me, cost[0], cost[1], steps, status, deriv])
        # BOM
        with open(os.path.join(vd, v['name'] + '_BOM_ESTIMATE.csv'), 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['category', 'slot', 'item_six_foot_L_reference', 'qty', 'unit_usd_six_foot_L_reference', 'line_usd_six_foot_L_reference',
                        'stock_custom', 'source', 'variant_status', 'variant_line_usd'])
            for b in bom:
                if v['name'] == 'FS-L-male':
                    st = 'six-foot L reference pick carried as-is (the rev B CAD and slot map basis)'
                    vl = b['line_usd']
                else:
                    st = 'OPEN DESIGN ITEM: six-foot L reference line shown for reference only; selection for this variant not designed'
                    vl = 'not derived'
                if v['tier'] == 'hd' and b['category'].startswith('Structure'):
                    st += '; HD: spar walls x1.5 and Heavy 5 mm skin (Step 3), HD stock not designed'
                w.writerow([b['category'], b['slot'], b['item'], b['qty'], b['unit_usd'], b['line_usd'], b['stock_custom'], b['source'], st, vl])
        summary['variants'][v['name']] = info
        print(v['name'], info['frame_cad'], 'env', n, 'steps ok', info['step_all_ok'], 'mass', facts['total_mass_kg'])
    # six_foot_L_ref note values
    summary['bom_lines'] = len(bom)
    summary['bom_priced_total_excl_deferred'] = round(sum(money(b['line_usd']) or 0 for b in bom if 'deferred' not in b['stock_custom']), 2)
    summary['bom_unpriced_lines'] = sum(1 for b in bom if money(b['line_usd']) is None)
    json.dump(summary, open(os.path.join(PKG, 'fab_package_summary.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
