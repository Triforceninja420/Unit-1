import sys; sys.path.insert(0,'.')
from gen_female_parts import *
from genlib import round_features, run_generator
import cadquery as cq
G = run_generator(1.0); base = {p['pn']: p for p in G['PARTS']}
F = build_female(1.0, 369.42/345.98, 458.41/469.15, 211.67/218.88, 183.27/193.55)
for pn in ['U1L-DK-HIP-01','U1L-DK-SHO-01','U1L-FP-PLT-01']:
    a = base[pn]['shape']; b = F[pn]['shape']
    bb = b.BoundingBox()
    ra = round_features(a); rb = round_features(b)
    print(pn, 'valid', b.isValid(), 'solids', len(b.Solids()), 'bbox %.1f x %.1f x %.1f' % (bb.xlen, bb.ylen, bb.zlen),
          'vol ratio %.4f' % (b.Volume()/a.Volume()))
    print('   base cyl radii', sorted(set(ra['cylinder_radii'])))
    print('   fem  cyl radii', sorted(set(rb['cylinder_radii'])))
    print('   types', ra['surface_types'], rb['surface_types'])
    print('   circles subset:', set(rb['circle_edge_radii']) <= set(ra['circle_edge_radii']))
