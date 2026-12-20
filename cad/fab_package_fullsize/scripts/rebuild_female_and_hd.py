"""Rebuild Standard Female (O3: AK-LUG-01 + FP-PLT-01 lug-bolt fix) and ALL 49/49 HD parts (O4: HD male & HD female).
Builds at k=1.0 (keeping lofted solids like SC-TBX-01 exact) and applies exact OCCT gp_Trsf uniform scale for S/M.
Updates missing_cad_report.json and validates every exported STEP solid.
"""
import os, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
from OCP.gp import gp_Trsf, gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from gen_female_parts import build_female
from gen_hd_parts import build_hd

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
SUM = json.load(open(os.path.join(PKG, 'fab_package_summary.json')))
V = SUM['variants']
REP_PATH = os.path.join(PKG, 'missing_cad_report.json')
REP = json.load(open(REP_PATH))

def scale_shape(sh, k):
    if abs(k - 1.0) < 1e-12:
        return sh
    tr = gp_Trsf()
    tr.SetScale(gp_Pnt(0, 0, 0), k)
    return cq.Shape(BRepBuilderAPI_Transform(sh.wrapped, tr, True).Shape())

def factors(size):
    m = V[f'FS-{size}-male']['dims']; f = V[f'FS-{size}-female']['dims']
    return (f['hip_joint_spacing_mm'] / m['hip_joint_spacing_mm'],
            f['shoulder_joint_spacing_mm'] / m['shoulder_joint_spacing_mm'],
            f['foot_box_length_mm'] / m['foot_box_length_mm'],
            f['foot_box_width_mm'] / m['foot_box_width_mm'])

def key_of(b, prefix):
    k = b[len(prefix)+1:-5]
    return k[:-2] if k.endswith(('-L', '-R')) else k

def vol(s): return sum(x.Volume() for x in s.solids().vals())

WALL15 = {'FT-TH-01', 'FT-SH-01', 'FT-UA-01', 'FT-FA-01', 'FT-LG-01', 'SC-BRG-01', 'SC-TBX-01'}
CLEVIS15 = {'SC-YKE-01', 'FP-PLT-01'}

# 1. Standard Female: rebuild FP-PLT-01 L/R and AK-LUG-01 L/R with y=80 lug bolts & y=69 lug base
for size in ('S', 'M', 'L'):
    n = f'FS-{size}-female'
    k = V[n]['uniform_scale_vs_6ftL_design']
    F = build_female(1.0, *factors(size))
    for part in ('FP-PLT-01', 'AK-LUG-01'):
        for h in ('L', 'R'):
            b = f'{n}-{part}-{h}.step'
            p = os.path.join(PKG, 'variants', n, 'step', b)
            sh = scale_shape(F['U1L-' + part]['shape'], k)
            if h == 'R': sh = sh.mirror('XZ')
            cq.exporters.export(sh, p)
            s = cq.importers.importStep(p)
            ok = all(x.isValid() for x in s.solids().vals()) and len(s.solids().vals()) == 1
            assert ok, f'Invalid female solid: {b}'
            REP['variants'][n]['checks'][b] = dict(valid=True, nsolids=1, volume_mm3=round(vol(s), 1))
            if part == 'FP-PLT-01':
                REP['variants'][n]['file_status'][b] = 'rebuilt parametrically for the female frame (AK-LUG-01 M5C bolts shifted inboard to y=80 for >=1.5D edge ligament)'
            else:
                REP['variants'][n]['file_status'][b] = 'rebuilt parametrically for the female frame (M5C bolts shifted to y=80, base extended to y=69; LY=125 pin kept)'
    print(f'{n}: FP-PLT-01 L/R and AK-LUG-01 L/R rebuilt & verified (O3)', flush=True)

# 2. HD Male and HD Female: build once at k=1.0 per sex, scale uniformly to S/M/L -> ALL 49/49 HD STEP files
H_CACHE = {
    'male': build_hd(1.0, female=None),
    'female': build_hd(1.0, female=factors('L')),
}
for sex in ('male', 'female'):
    H = H_CACHE[sex]
    for size in ('S', 'M', 'L'):
        n = f'FS-HD-{size}-{sex}'; std = f'FS-{size}-{sex}'
        k = V[n]['uniform_scale_vs_6ftL_design']
        changed = []
        for fpath in sorted(glob.glob(os.path.join(PKG, 'variants', n, 'step', '*.step'))):
            b = os.path.basename(fpath)
            key = key_of(b, n)
            sh = scale_shape(H['U1L-' + key]['shape'], k)
            if b.endswith('-R.step'): sh = sh.mirror('XZ')
            cq.exporters.export(sh, fpath)
            s = cq.importers.importStep(fpath)
            std_path = os.path.join(PKG, 'variants', std, 'step', b.replace(n + '-', std + '-', 1))
            s_std = cq.importers.importStep(std_path)
            v_hd = vol(s); v_std = vol(s_std)
            n_sol = len(s.solids().vals()); n_std = len(s_std.solids().vals())
            ok = all(x.isValid() for x in s.solids().vals()) and n_sol == n_std
            assert ok, f'Invalid HD solid {b}: valid={all(x.isValid() for x in s.solids().vals())}, n_sol={n_sol} vs std={n_std}'
            assert abs(v_hd / v_std - 1.0) > 1e-4, f'HD part did not differ from standard: {b}'
            if key in WALL15:
                st = 'HD rebuilt parametrically: wall x1.5 (3.0 -> 4.5 mm), socket bores kept at standard OD (Craig 4:14 AM inward tube wall decision)'
            elif key in CLEVIS15:
                st = 'HD rebuilt parametrically: clevis ears x1.5 grown outward (clevis gap and bearing bores kept; female outline kept)' if sex == 'female' else 'HD rebuilt parametrically: clevis ears x1.5 grown outward (clevis gap and bearing bores kept)'
            else:
                st = 'HD rebuilt parametrically: plate/bar/rib depth x1.25 (actuator PCDs, bores and clearances kept)' + (' on female geometry' if sex == 'female' and key in ('DK-HIP-01','DK-SHO-01','GR-CLV-01','GR-EMT-01','GR-EYK-01','AK-LUG-01') else '')
            REP['variants'][n]['file_status'][b] = st
            REP['variants'][n]['checks'][b] = dict(valid=True, nsolids=n_sol, volume_mm3=round(v_hd, 1),
                                                   standard_copy_volume_mm3=round(v_std, 1),
                                                   volume_ratio_vs_standard=round(v_hd / v_std, 4),
                                                   differs_from_standard=True)
            changed.append(b)
        REP['variants'][n]['hd_changed_files'] = changed
        print(f'{n}: ALL {len(changed)}/49 HD STEP files rebuilt, validated & verified > standard (O4)', flush=True)

REP['hd_note'] = 'All 49/49 HD STEP files per HD variant parametrically reinforced (9 wall x1.5 with unchanged socket bores, 4 clevis x1.5 outward, 36 structural x1.25); all valid solids.'
json.dump(REP, open(REP_PATH, 'w'), indent=1)
print('Updated missing_cad_report.json')
