"""Adds frame STEP files for the 9 variants that had none (DRAFT, ESTIMATE). Order: Standard female, HD male, HD female.

Standard female (FS-S/M/L-female):
  - DK-HIP-01, DK-SHO-01, FP-PLT-01 L/R, GR-CLV-01 L/R rebuilt parametrically from the rev B generator with the female
    hip / shoulder spacing and foot length / width ratios (gen_female_parts.py); holes and bores stay round.
  - GR-EMT-01 and GR-EYK-01: the male parts of the same height translated in y to the female girdle root (same shape).
  - all other frame parts: copies of the male Standard variant of the same height.
HD male: same geometry as the male Standard variant of the same height (Step 3: HD keeps the Standard geometry);
  copies of that variant's STEP files.
HD female: same geometry as the Standard female variant of the same height; copies.
Writes only under cad/fab_package_fullsize/variants/.
"""
import os, sys, json, glob, shutil, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
from gen_female_parts import build_female
from genlib import round_features

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
SUM = json.load(open(os.path.join(PKG, 'fab_package_summary.json')))
V = SUM['variants']
RHO = {'7075-T651': 2.81e-3, '6061-T6': 2.70e-3}

def vdir(n): return os.path.join(PKG, 'variants', n)
def stepdir(n):
    d = os.path.join(vdir(n), 'step'); os.makedirs(d, exist_ok=True); return d

def male_name(n): return n.replace('-female', '-male')
def std_name(n): return n.replace('FS-HD-', 'FS-')

def load(path):
    s = cq.importers.importStep(path)
    return s

def vol(s): return sum(x.Volume() for x in s.solids().vals())

def export_shape(shape, path):
    cq.exporters.export(shape, path)

def check_round(path_a, path_b, k):
    """Radii in b equal radii in a times k (same set), and no non-planar/non-cylindrical surfaces introduced."""
    ra = round_features(load(path_a).val()); rb = round_features(load(path_b).val())
    sa = sorted(set(ra['cylinder_radii'])); sb = sorted(set(rb['cylinder_radii']))
    ok_r = len(sa) == len(sb) and all(abs(b - a * k) < 2e-3 for a, b in zip(sa, sb))
    ok_t = set(rb['surface_types']) <= {'PLANE', 'CYLINDER'} and set(rb['surface_types']) <= set(ra['surface_types']) | {'PLANE', 'CYLINDER'}
    return ok_r and ok_t, sb

def factors(size):
    m = V['FS-%s-male' % size]['dims']; f = V['FS-%s-female' % size]['dims']
    return dict(fh=f['hip_joint_spacing_mm'] / m['hip_joint_spacing_mm'], fs=f['shoulder_joint_spacing_mm'] / m['shoulder_joint_spacing_mm'],
                ffl=f['foot_box_length_mm'] / m['foot_box_length_mm'], ffw=f['foot_box_width_mm'] / m['foot_box_width_mm'])

report = dict(order=[], variants={})

def build_standard_female(size):
    n = 'FS-%s-female' % size; src = 'FS-%s-male' % size
    k = V[n]['uniform_scale_vs_6ftL_design']; fac = factors(size)
    out = stepdir(n); srcd = os.path.join(vdir(src), 'step')
    F = build_female(k, fac['fh'], fac['fs'], fac['ffl'], fac['ffw'])
    status = {}; checks = {}
    rebuilt = {'DK-HIP-01': 'U1L-DK-HIP-01', 'DK-SHO-01': 'U1L-DK-SHO-01', 'FP-PLT-01': 'U1L-FP-PLT-01',
               'GR-CLV-01': 'U1L-GR-CLV-01', 'GR-EMT-01': 'U1L-GR-EMT-01', 'GR-EYK-01': 'U1L-GR-EYK-01'}
    for f in sorted(glob.glob(os.path.join(srcd, '*.step'))):
        b = os.path.basename(f).replace(src + '-', '', 1)
        key = b.replace('-L.step', '').replace('-R.step', '').replace('.step', '')
        dst = os.path.join(out, n + '-' + b)
        if key in rebuilt:
            p = F[rebuilt[key]]
            shape = p['shape']
            if b.endswith('-R.step'): shape = shape.mirror('XZ')
            export_shape(shape, dst)
            status[n + '-' + b] = ('rebuilt parametrically for the female frame' if key not in ('GR-EMT-01', 'GR-EYK-01')
                                   else 'male part translated in y to the female girdle root (same shape)')
        else:
            shutil.copyfile(f, dst)
            status[n + '-' + b] = 'same as %s (female factors do not change this part in the Step 3 model)' % src
        okr, radii = check_round(f, dst, 1.0)
        s = load(dst)
        checks[n + '-' + b] = dict(round_features_kept=okr, valid=all(x.isValid() for x in s.solids().vals()),
                                   volume_mm3=round(vol(s), 1), source_volume_mm3=round(vol(load(f)), 1))
    return n, dict(group='Standard female', source_male=src, k=k, factors={a: round(b, 5) for a, b in fac.items()},
                   file_status=status, checks=checks)

def copy_variant(n, src, group, why):
    out = stepdir(n); srcd = os.path.join(vdir(src), 'step')
    status = {}; checks = {}
    for f in sorted(glob.glob(os.path.join(srcd, '*.step'))):
        b = os.path.basename(f).replace(src + '-', '', 1)
        dst = os.path.join(out, n + '-' + b)
        shutil.copyfile(f, dst)
        status[n + '-' + b] = why
        s = load(dst)
        checks[n + '-' + b] = dict(identical_to_source=open(f, 'rb').read() == open(dst, 'rb').read(),
                                   valid=all(x.isValid() for x in s.solids().vals()), volume_mm3=round(vol(s), 1))
    return n, dict(group=group, source=src, file_status=status, checks=checks)

def main():
    for size in ('S', 'M', 'L'):
        n, r = build_standard_female(size); report['variants'][n] = r; report['order'].append(n)
    for size in ('S', 'M', 'L'):
        src = 'FS-%s-male' % size; n = 'FS-HD-%s-male' % size
        n, r = copy_variant(n, src, 'HD male', 'same geometry as %s (Step 3: HD keeps the Standard tier geometry)' % src)
        report['variants'][n] = r; report['order'].append(n)
    for size in ('S', 'M', 'L'):
        src = 'FS-%s-female' % size; n = 'FS-HD-%s-female' % size
        n, r = copy_variant(n, src, 'HD female', 'same geometry as %s (Step 3: HD keeps the Standard tier geometry)' % src)
        report['variants'][n] = r; report['order'].append(n)
    for n in report['order']:
        r = report['variants'][n]; c = r['checks']
        bad = [f for f, x in c.items() if not x['valid'] or x.get('round_features_kept') is False or x.get('identical_to_source') is False]
        rebuilt = sum(1 for s in r['file_status'].values() if s.startswith('rebuilt'))
        moved = sum(1 for s in r['file_status'].values() if s.startswith('male part translated'))
        print(r['group'], n, 'files', len(c), 'rebuilt', rebuilt, 'translated', moved, 'failed checks', bad)
    json.dump(report, open(os.path.join(PKG, 'missing_cad_report.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
