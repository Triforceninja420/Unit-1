import sys; sys.path.insert(0,'.')
from gen_female_parts import *
from genlib import round_features, run_generator
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
G = run_generator(1.0); base = {p['pn']: p for p in G['PARTS']}
fs = 458.41/469.15
src = female_source(1.0, fs, 1.0, 1.0)
g={'__name__':'gen'}; exec(compile(src,'x','exec'), g)
F={p['pn']:p for p in g['PARTS']}
for pn in ['U1L-GR-EMT-01','U1L-GR-EYK-01','U1L-GR-CLV-01','U1L-DK-SHO-01']:
    a=base[pn]['shape']; b=F[pn]['shape']
    ba=a.BoundingBox(); bb=b.BoundingBox()
    print(pn, 'vol ratio %.4f'%(b.Volume()/a.Volume()), 'valid', b.isValid(), 'y %.2f..%.2f -> %.2f..%.2f'%(ba.ymin,ba.ymax,bb.ymin,bb.ymax))
    if pn in ('U1L-GR-EMT-01','U1L-GR-EYK-01'):
        dy = 94.8*(fs-1)
        moved = a.translate((0,dy,0))
        d1 = BRepAlgoAPI_Cut(moved.wrapped, b.wrapped).Shape(); d2 = BRepAlgoAPI_Cut(b.wrapped, moved.wrapped).Shape()
        print('   diff vs translated male: %.4f %.4f' % (cq.Shape.cast(d1).Volume(), cq.Shape.cast(d2).Volume()))
    else:
        ra=round_features(a); rb=round_features(b); print('   radii same', sorted(set(ra['cylinder_radii']))==sorted(set(rb['cylinder_radii'])), sorted(set(rb['cylinder_radii'])))
# deck mount alignment: girdle base holes on shoulder deck
sd=F['U1L-DK-SHO-01']
