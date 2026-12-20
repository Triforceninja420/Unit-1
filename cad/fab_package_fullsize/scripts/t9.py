import sys; sys.path.insert(0,'.')
from genlib import round_features
import cadquery as cq
for f in ['../variants/FS-L-male/step/FS-L-male-SC-TBX-01-L.step','../variants/FS-S-male/step/FS-S-male-SC-TBX-01-L.step','../variants/FS-L-female/step/FS-L-female-SC-TBX-01-L.step']:
    print(f, round_features(cq.importers.importStep(f).val())['surface_types'])
