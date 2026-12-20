import sys; sys.path.insert(0,'.')
from genlib import *
import cadquery as cq
G2 = run_generator(0.91585)
p=[p for p in G2['PARTS'] if p['pn']=='U1L-SC-TBX-01'][0]
s=p['shape']; print(s.Volume(), len(s.Solids()))
for so in s.Solids(): print(so.Volume(), so.BoundingBox().zmin, so.BoundingBox().zmax)
ref = cq.importers.importStep('../variants/FS-M-male/step/FS-M-male-SC-TBX-01-L.step')
print(ref.val().Volume(), len(ref.solids().vals()))
