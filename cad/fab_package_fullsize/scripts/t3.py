import sys; sys.path.insert(0,'.')
from genlib import *
import cadquery as cq
G1 = run_generator(1.0); G2 = run_generator(0.91585)
for p1,p2 in zip(G1['PARTS'], G2['PARTS']):
    s1=p1['shape']; s2=p2['shape']
    ref = cq.importers.importStep('/workspace/handoff/u1_review_1217/cad/frame_6ftL/revB/pkg/step/'+p1['files'][0]+'.step')
    vr = sum(x.Volume() for x in ref.solids().vals())
    print(p1['pn'], round(s1.Volume(),1), round(vr,1), round(s1.Volume()/vr,5), round(s2.Volume()/s1.Volume()/0.91585**3,5), s2.isValid(), p1['bbox'], tuple(round(x,1) for x in (s2.BoundingBox().xlen,s2.BoundingBox().ylen,s2.BoundingBox().zlen)))
