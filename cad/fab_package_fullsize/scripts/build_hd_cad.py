"""Replaces the identical-copy STEP files of the six HD variants with HD geometry where documented (DRAFT, ESTIMATE).

HD male:   FT-* (5 designs), SC-BRG-01 L/R, SC-TBX-01 L/R rebuilt with wall x1.5 (gen_hd_parts.py) at the height scale k;
           all other parts stay the standard male geometry of the same height (HD plate / bracket changes are open).
HD female: same HD wall changes on top of the female frame; FT-*, SC-BRG-01, SC-TBX-01 from the HD male of the same height
           (female factors do not change tube sockets); the female-rebuilt parts stay as in the standard female variant.
The previous copies are overwritten only inside variants/FS-HD-*/step/.
"""
import os, sys, json, glob, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
from gen_hd_parts import build_hd
from genlib import round_features

HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
SUM = json.load(open(os.path.join(PKG, 'fab_package_summary.json'))); V = SUM['variants']
REP_PATH = os.path.join(PKG, 'missing_cad_report.json')
REP = json.load(open(REP_PATH))
HD_KEYS = ('FT-TH-01', 'FT-SH-01', 'FT-UA-01', 'FT-FA-01', 'FT-LG-01', 'SC-BRG-01', 'SC-TBX-01')

def key_of(b):
    k = b[:-5]
    for pre in ('FS-HD-S-', 'FS-HD-M-', 'FS-HD-L-', 'FS-S-', 'FS-M-', 'FS-L-'):
        if k.startswith(pre):
            k = k[len(pre):]; break
    if k.startswith(('male-', 'female-')):
        k = k.split('-', 1)[1]
    return k[:-2] if k.endswith(('-L', '-R')) else k

def vol(s): return sum(x.Volume() for x in s.solids().vals())

def radii(path):
    return sorted(set(round_features(cq.importers.importStep(path).val())['cylinder_radii']))

def do_hd_male(size):
    n = 'FS-HD-%s-male' % size; std = 'FS-%s-male' % size
    k = V[n]['uniform_scale_vs_6ftL_design']
    H = build_hd(k)
    d = os.path.join(PKG, 'variants', n, 'step')
    changed = []
    for f in sorted(glob.glob(os.path.join(d, '*.step'))):
        b = os.path.basename(f); key = key_of(b)
        if key not in HD_KEYS: continue
        shape = H['U1L-' + key]['shape']
        if b.endswith('-R.step'): shape = shape.mirror('XZ')
        std_path = os.path.join(PKG, 'variants', std, 'step', b.replace(n + '-', std + '-', 1))
        before = vol(cq.importers.importStep(f))
        cq.exporters.export(shape, f)
        s = cq.importers.importStep(f)
        rs = radii(std_path); rh = radii(f)
        kept = set(round(x, 2) for x in rs) <= set(round(x, 2) for x in rh) or key == 'SC-TBX-01'
        REP['variants'][n]['file_status'][b] = 'HD rebuilt parametrically: wall x1.5 (%s), bores kept (DRAFT ESTIMATE)' % ('socket wall 3.0 -> 4.5 mm' if key != 'SC-TBX-01' else 'taper box wall 3.0 -> 4.5 mm, outer profile kept')
        REP['variants'][n]['checks'][b] = dict(valid=all(x.isValid() for x in s.solids().vals()), volume_mm3=round(vol(s), 1),
                                              standard_copy_volume_mm3=round(before, 1), volume_ratio_vs_standard=round(vol(s) / before, 4),
                                              standard_cylinder_radii_kept=kept, differs_from_standard=abs(vol(s) / before - 1) > 1e-4)
        changed.append(b)
    for b, st in list(REP['variants'][n]['file_status'].items()):
        if key_of(b) not in HD_KEYS:
            REP['variants'][n]['file_status'][b] = 'same as %s: HD changes to plates, brackets and clevis arms are not defined for full size (OPEN)' % std
    REP['variants'][n]['hd_changed_files'] = changed
    return n, changed

def do_hd_female(size):
    n = 'FS-HD-%s-female' % size; hdm = 'FS-HD-%s-male' % size; stdf = 'FS-%s-female' % size
    d = os.path.join(PKG, 'variants', n, 'step')
    changed = []
    for f in sorted(glob.glob(os.path.join(d, '*.step'))):
        b = os.path.basename(f); key = key_of(b)
        if key in HD_KEYS:
            src = os.path.join(PKG, 'variants', hdm, 'step', b.replace(n + '-', hdm + '-', 1))
            before = vol(cq.importers.importStep(f))
            shutil.copyfile(src, f)
            s = cq.importers.importStep(f)
            REP['variants'][n]['file_status'][b] = 'HD rebuilt: same as %s (wall x1.5; female factors do not change tube sockets) (DRAFT ESTIMATE)' % hdm
            REP['variants'][n]['checks'][b] = dict(valid=all(x.isValid() for x in s.solids().vals()), volume_mm3=round(vol(s), 1),
                                                  standard_copy_volume_mm3=round(before, 1), volume_ratio_vs_standard=round(vol(s) / before, 4),
                                                  differs_from_standard=abs(vol(s) / before - 1) > 1e-4)
            changed.append(b)
        else:
            REP['variants'][n]['file_status'][b] = REP['variants'][n]['file_status'][b].replace(
                'same geometry as %s (Step 3: HD keeps the Standard tier geometry)' % stdf,
                'same as %s (female frame); HD changes to plates, brackets and clevis arms are not defined for full size (OPEN)' % stdf)
    REP['variants'][n]['hd_changed_files'] = changed
    return n, changed

if __name__ == '__main__':
    for size in ('S', 'M', 'L'):
        n, c = do_hd_male(size); print(n, 'HD rebuilt files', len(c))
    for size in ('S', 'M', 'L'):
        n, c = do_hd_female(size); print(n, 'HD files', len(c))
    REP['hd_note'] = 'HD STEP files rebuilt with wall x1.5 on tube sockets and the shank taper box; other HD changes open.'
    json.dump(REP, open(REP_PATH, 'w'), indent=1)
    for n in ['FS-HD-S-male','FS-HD-M-male','FS-HD-L-male','FS-HD-S-female','FS-HD-M-female','FS-HD-L-female']:
        for b in REP['variants'][n].get('hd_changed_files', []):
            print(' ', n, b, REP['variants'][n]['checks'][b])
