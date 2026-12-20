import sys; sys.path.insert(0,'.')
from gen_hd_parts import *
from genlib import round_features, run_generator
import cadquery as cq
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Trsf
H = build_hd(1.0)
for k in (0.83279, 0.91585):
    for pn in ['U1L-SC-TBX-01']:
        s = H[pn]['shape']
        t = gp_Trsf(); t.SetScaleFactor(k)
        o = cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, t, True).Shape())
        print(k, pn, 'k1 vol', round(s.Volume(),1), 'scaled vol/k3 ratio', round(o.Volume()/s.Volume()/k**3, 5), o.isValid(), len(o.Solids()))
    G = run_generator(k); B={p['pn']:p for p in G['PARTS']}
    print('  male generator TBX vol', round(B['U1L-SC-TBX-01']['shape'].Volume(),1), len(B['U1L-SC-TBX-01']['shape'].Solids()))
for pn in ['U1L-FT-TH-01','U1L-SC-BRG-01']:
    pass
