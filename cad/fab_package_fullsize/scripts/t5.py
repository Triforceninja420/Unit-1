import cadquery as cq
for f in ['U1L-DK-HIP-01','U1L-DK-SHO-01','U1L-FP-PLT-01-L','U1L-GR-CLV-01-L','U1L-GR-EMT-01-L','U1L-GR-EYK-01-L']:
    s=cq.importers.importStep('/workspace/handoff/u1_review_1217/cad/frame_6ftL/revB/pkg/step/'+f+'.step').val(); b=s.BoundingBox()
    print(f, 'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax), len(s.Solids()))
