"""Rebuild the 12 full-size variant frame STEP sets on the T-800 proportions (Dec 30, 2026, ESTIMATE).

Basis: cad/frame_6ftL/revB (T-800 rebuild of the six-foot L frame CAD, from the regenerated six_foot_L_scenarioC model).
  - FS-L-male: copy of the T-800 rev B STEP files (renamed).
  - FS-S-male, FS-M-male: uniform scale of the T-800 rev B by height / 1830 (0.83279, 0.91585), as in the Dec 20 package (ESTIMATE).
  - FS-*-female: DK-HIP-01, DK-SHO-01, FP-PLT-01 L/R, GR-CLV-01 L/R rebuilt with the female / male ratios of the same height,
    GR-EMT-01 and GR-EYK-01 translated to the female girdle root, other parts copied from the male of the same height
    (build_missing_cad.py method). Ratios come from the regenerated Step 6 T-800 variant models, not the old summary.
  - HD male / HD female: all 49 STEP files rebuilt with the HD reinforcement (rebuild_female_and_hd.py method).
Then refresh the variant frame parts lists (bbox and masses from the rev B parts list) and regenerate the subassemblies,
covers / hands and full assemblies.
Usage: python rebuild_t800_variants.py
"""
import os, sys, json, glob, shutil, csv
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from gen_female_parts import build_female
from gen_hd_parts import build_hd

PKG = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(PKG, '..', '..'))
REVB = os.path.join(REPO, 'cad', 'frame_6ftL', 'revB', 'pkg')
MODELS = os.path.join(REPO, 'sim', 'mujoco', 'step6_10764_retune', 'models')
SUM = json.load(open(os.path.join(PKG, 'fab_package_summary.json')))
V = SUM['variants']

def scale_shape(sh, k):
    if abs(k - 1.0) < 1e-12:
        return sh
    tr = gp_Trsf(); tr.SetScale(gp_Pnt(0, 0, 0), k)
    return cq.Shape(BRepBuilderAPI_Transform(sh.wrapped, tr, True).Shape())

def model_dims(n):
    p = os.path.join(MODELS, n, 'clrfull_L', 'unit1_L.xml')
    r = ET.parse(p).getroot(); B = {b.get('name'): b for b in r.iter('body')}
    f = lambda s: [float(x) for x in s.split()]
    foot = [g for g in B['L_foot'].findall('geom') if g.get('name') == 'L_foot_col0'][0]
    fs, fp = f(foot.get('size')), f(foot.get('pos') or '0 0 0')
    return dict(hip=2 * f(B['L_hip_yaw'].get('pos'))[1] * 1000,
                sho=2 * f(B['L_shoulder_pitch'].get('pos'))[1] * 1000,
                foot_len=2 * fs[0] * 1000, foot_w=2 * fs[1] * 1000,
                thigh=-f(B['L_shank'].get('pos'))[2] * 1000, shank=-f(B['L_ankle'].get('pos'))[2] * 1000)

def factors(size):
    m = model_dims(f'FS-{size}-male'); w = model_dims(f'FS-{size}-female')
    return (w['hip'] / m['hip'], w['sho'] / m['sho'], w['foot_len'] / m['foot_len'], w['foot_w'] / m['foot_w'])

def stepdir(n):
    return os.path.join(PKG, 'variants', n, 'step')

def export(shape, path):
    cq.exporters.export(shape, path)
    s = cq.importers.importStep(path)
    assert all(x.isValid() for x in s.solids().vals()), path

log = {}
# 1. male standard
for size in ('S', 'M', 'L'):
    n = f'FS-{size}-male'; k = V[n]['uniform_scale_vs_6ftL_design']
    for src in sorted(glob.glob(os.path.join(REVB, 'step', '*.step'))):
        dst = os.path.join(stepdir(n), os.path.basename(src).replace('U1L-', n + '-', 1))
        if abs(k - 1.0) < 1e-12:
            shutil.copyfile(src, dst)
        else:
            export(scale_shape(cq.importers.importStep(src).val(), k), dst)
    log[n] = f'T-800 rev B, uniform scale {k}'
    print(n, log[n], flush=True)

# 2. standard female
FEM = {'DK-HIP-01', 'DK-SHO-01', 'FP-PLT-01', 'GR-CLV-01', 'GR-EMT-01', 'GR-EYK-01'}
for size in ('S', 'M', 'L'):
    n = f'FS-{size}-female'; src = f'FS-{size}-male'; k = V[n]['uniform_scale_vs_6ftL_design']
    fac = factors(size)
    F = build_female(k, *fac)
    for f in sorted(glob.glob(os.path.join(stepdir(src), '*.step'))):
        b = os.path.basename(f).replace(src + '-', '', 1)
        key = b.replace('-L.step', '').replace('-R.step', '').replace('.step', '')
        dst = os.path.join(stepdir(n), n + '-' + b)
        if key in FEM:
            sh = F['U1L-' + key]['shape']
            if b.endswith('-R.step'): sh = sh.mirror('XZ')
            export(sh, dst)
        else:
            shutil.copyfile(f, dst)
    log[n] = dict(k=k, factors=[round(x, 5) for x in fac])
    print(n, log[n], flush=True)

# 3. HD
for sex in ('male', 'female'):
    H = build_hd(1.0, female=None if sex == 'male' else factors('L'))
    for size in ('S', 'M', 'L'):
        n = f'FS-HD-{size}-{sex}'; k = V[n]['uniform_scale_vs_6ftL_design']
        for fpath in sorted(glob.glob(os.path.join(stepdir(n), '*.step'))):
            b = os.path.basename(fpath)
            key = b[len(n) + 1:-5]
            key = key[:-2] if key.endswith(('-L', '-R')) else key
            sh = scale_shape(H['U1L-' + key]['shape'], k)
            if b.endswith('-R.step'): sh = sh.mirror('XZ')
            export(sh, fpath)
        log[n] = f'HD reinforcement on T-800 geometry, uniform scale {k}'
        print(n, log[n], flush=True)

# 4. variant frame parts lists: bbox and masses from the regenerated rev B parts list
rows = list(csv.DictReader(open(os.path.join(REVB, 'U1L_frame_parts_list_revB.csv'))))
by_pn = {r['part_no']: r for r in rows}
for n in sorted(V):
    p = os.path.join(PKG, 'variants', n, f'{n}_frame_parts_list_ESTIMATE.csv')
    lr = list(csv.DictReader(open(p))); fields = list(lr[0].keys())
    k = V[n]['uniform_scale_vs_6ftL_design']
    for r in lr:
        src = by_pn.get(r['source_revB_part_no'])
        if not src or r['bbox_mm_xyz_ESTIMATE'] == 'open':
            continue
        r['bbox_mm_xyz_ESTIMATE'] = 'x'.join('%.1f' % (float(x) * k) for x in src['bbox_mm_xyz'].split('x'))
        r['model_mass_line_kg_ESTIMATE'] = '%.4f' % (float(src['model_mass_line_kg']) * k ** 3)
        r['est_mass_line_kg_ESTIMATE'] = '%.4f' % (float(src['est_mass_line_kg']) * k ** 3)
    with open(p, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(lr)
json.dump(log, open(os.path.join(PKG, 't800_variant_rebuild_log.json'), 'w'), indent=1)
print('variant frame STEP rebuild done')
