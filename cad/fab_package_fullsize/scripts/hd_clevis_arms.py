"""Heavy Duty clevis arms x wall_k (1.5) on the six HD variants (DRAFT, ESTIMATE).

Documented HD difference (cad/unit1_master.scad line 70: clevis_arm = base_arm * s * wall_k):
  ankle pitch yoke SC-YKE-01 ears 10 -> 15 mm (six-foot scale), foot plate roll clevis FP-PLT-01 ears 8 -> 12 mm.
The arms grow OUTWARD: the inner faces and the clevis gap stay where they are, so the cross block, bearings and
pitch shaft fit as before; the bearing bores are unchanged. Applied directly to the variant's existing STEP files
by extruding each outer ear face outward, so female foot plates keep their female outline.
Only files inside variants/FS-HD-*/step/ are written.
Usage: python hd_clevis_arms.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stepgeo import *
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
from OCP.gp import gp_Vec
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs

HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
SUM = json.load(open(os.path.join(PKG, 'fab_package_summary.json'))); V = SUM['variants']
REP_PATH = os.path.join(PKG, 'missing_cad_report.json'); REP = json.load(open(REP_PATH))
# part: (axis, outer ear coordinate at six-foot scale, added thickness at six-foot scale, description)
SPEC = {'SC-YKE-01': ('y', 29.0, 5.0, 'ankle pitch yoke clevis ears 10 -> 15 mm, grown outward'),
        'FP-PLT-01': ('x', 18.0, 4.0, 'foot plate roll clevis ears 8 -> 12 mm, grown outward')}

def outer_faces(s, axis, coord, tol=0.01):
    out = []; e = TopExp_Explorer(s, TopAbs_FACE)
    while e.More():
        f = TopoDS.Face_s(e.Current()); a = BRepAdaptor_Surface(f)
        if a.GetType() == GeomAbs_Plane:
            pl = a.Plane(); n = pl.Axis().Direction(); l = pl.Location()
            c = l.Y() if axis == 'y' else l.X(); nv = n.Y() if axis == 'y' else n.X()
            if abs(c - coord) < tol and abs(nv) > 0.99: out.append(f)
        e.Next()
    return out

def thicken(s, axis, coord, add):
    res = s
    for c, sign in ((-coord, -1), (coord, 1)):
        fs = outer_faces(s, axis, c)
        if len(fs) != 1: raise RuntimeError('expected one outer ear face at %s=%.3f, found %d' % (axis, c, len(fs)))
        vec = gp_Vec(0, sign * add, 0) if axis == 'y' else gp_Vec(sign * add, 0, 0)
        fu = BRepAlgoAPI_Fuse(res, BRepPrimAPI_MakePrism(fs[0], vec).Shape()); fu.Build(); res = fu.Shape()
    u = ShapeUpgrade_UnifySameDomain(res, True, True, False); u.Build()
    return u.Shape()

def save(shape, path):
    w = STEPControl_Writer(); w.Transfer(shape, STEPControl_AsIs); w.Write(path)

if __name__ == '__main__':
    for size in 'SML':
        k = V['FS-HD-%s-male' % size]['uniform_scale_vs_6ftL_design']
        for sex in ('male', 'female'):
            n = 'FS-HD-%s-%s' % (size, sex); std = 'FS-%s-%s' % (size, sex)
            for part, (axis, co, add, desc) in SPEC.items():
                for h in 'LR':
                    b = '%s-%s-%s.step' % (n, part, h)
                    p = os.path.join(PKG, 'variants', n, 'step', b)
                    src = os.path.join(PKG, 'variants', std, 'step', '%s-%s-%s.step' % (std, part, h))
                    s = load(src)   # start from the standard counterpart so a rerun does not thicken twice
                    t = thicken(s, axis, co * k, add * k)
                    save(t, p)
                    t2 = load(p)
                    rs = sorted(set(round(c[0], 3) for c in cyls(s))); rt = sorted(set(round(c[0], 3) for c in cyls(t2)))
                    chk = dict(valid=BRepCheck_Analyzer(t2).IsValid(), nsolids=nsolids(t2), volume_mm3=round(vol(t2), 1),
                               standard_copy_volume_mm3=round(vol(s), 1), volume_ratio_vs_standard=round(vol(t2) / vol(s), 4),
                               standard_cylinder_radii_kept=(rs == rt), differs_from_standard=True,
                               rebuilt_method='HD clevis arms x1.5: outer ear faces extruded outward on the standard STEP (inner faces and gap kept)')
                    REP['variants'][n]['checks'][b] = chk
                    REP['variants'][n]['file_status'][b] = 'HD rebuilt: %s; clevis gap and bores kept (DRAFT ESTIMATE)' % desc
                    ch = REP['variants'][n].setdefault('hd_changed_files', [])
                    if b not in ch: ch.append(b)
                    print(n, part, h, 'vol %.1f -> %.1f' % (vol(s), vol(t2)), 'valid', chk['valid'], 'solids', chk['nsolids'], 'radii kept', rs == rt)
    json.dump(REP, open(REP_PATH, 'w'), indent=1)
