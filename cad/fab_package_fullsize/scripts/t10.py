import sys; sys.path.insert(0,'.')
from gen_hd_parts import *
from genlib import run_generator, round_features
import cadquery as cq
B = {p['pn']: p for p in run_generator(1.0)['PARTS']}
H = build_hd(1.0)
for pn in H:
    a = B[pn]['shape']; b = H[pn]['shape']
    if abs(b.Volume()/a.Volume() - 1) > 1e-6:
        ra = sorted(set(round_features(a)['cylinder_radii'])); rb = sorted(set(round_features(b)['cylinder_radii']))
        bba = a.BoundingBox(); bbb = b.BoundingBox()
        print(pn, 'vol ratio %.4f' % (b.Volume()/a.Volume()), 'valid', b.isValid(), 'solids', len(b.Solids()),
              'bbox %.1fx%.1fx%.1f -> %.1fx%.1fx%.1f' % (bba.xlen,bba.ylen,bba.zlen,bbb.xlen,bbb.ylen,bbb.zlen), 'radii', ra, rb, round_features(b)['surface_types'])
