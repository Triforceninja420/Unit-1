"""Fixes HD shank taper box STEP files at FS-HD-S and FS-HD-M: the scaled generator loft is faulty, so the HD taper box
is built at six-foot scale and scaled with an OCC uniform transform (as for the male scaled STEP files)."""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
from gen_hd_parts import build_hd
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Trsf
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
SUM = json.load(open(os.path.join(PKG, 'fab_package_summary.json'))); V = SUM['variants']
REP = json.load(open(os.path.join(PKG, 'missing_cad_report.json')))
H = build_hd(1.0)['U1L-SC-TBX-01']['shape']
def vol(p):
    s = cq.importers.importStep(p); return sum(x.Volume() for x in s.solids().vals()), all(x.isValid() for x in s.solids().vals()), len(s.solids().vals())
for size in ('S', 'M'):
    k = V['FS-HD-%s-male' % size]['uniform_scale_vs_6ftL_design']
    t = gp_Trsf(); t.SetScaleFactor(k)
    o = cq.Shape.cast(BRepBuilderAPI_Transform(H.wrapped, t, True).Shape())
    for sex in ('male', 'female'):
        n = 'FS-HD-%s-%s' % (size, sex)
        for h in ('L', 'R'):
            p = os.path.join(PKG, 'variants', n, 'step', '%s-SC-TBX-01-%s.step' % (n, h))
            cq.exporters.export(o.mirror('XZ') if h == 'R' else o, p)
            v, ok, ns = vol(p)
            std = 'FS-%s-%s' % (size, sex)
            sv = vol(os.path.join(PKG, 'variants', std, 'step', '%s-SC-TBX-01-%s.step' % (std, h)))[0]
            c = REP['variants'][n]['checks'][os.path.basename(p)]
            c.update(valid=ok, nsolids=ns, volume_mm3=round(v, 1), standard_copy_volume_mm3=round(sv, 1), volume_ratio_vs_standard=round(v / sv, 4),
                     differs_from_standard=abs(v / sv - 1) > 1e-4, rebuilt_method='HD taper box built at six-foot scale, then OCC uniform scale')
            print(n, h, 'vol', round(v, 1), 'valid', ok, 'solids', ns, 'ratio vs std', round(v / sv, 4))
json.dump(REP, open(os.path.join(PKG, 'missing_cad_report.json'), 'w'), indent=1)
