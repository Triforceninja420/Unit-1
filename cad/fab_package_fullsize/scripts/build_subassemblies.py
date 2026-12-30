"""Build source-backed partial frame subassembly STEP files for all 12 variants (DRAFT ESTIMATE, partial O8).

Source placements come directly from cad/frame_6ftL/revB/scripts/preview.py (scaled uniformly by uniform_scale_vs_6ftL_design k):
  1. lower_leg_L_subassembly_ESTIMATE.step:
     SC-CHA-01-L, SC-CHB-01-L, SC-BRG-01-L, SC-TBX-01-L, SC-YKE-01-L,
     FT-SH-01 (x2, mirrored XY at y=+-40.6*k, z=-10*k),
     AK-PCR-01-L at (0, -33*k, -245*k),
     AK-RCR-01-L rotated 90 deg about Y at (0, 140.3*k, -230*k),
     FP-PLT-01-L, AK-HPT-01-L, AK-LUG-01-L, FP-XBK-01 at (0, 0, -448.1*k).
  2. upper_torso_subassembly_ESTIMATE.step:
     DK-SHO-01, GR-EMT-01-L/R, GR-EYK-01-L/R, GR-CLV-01-L/R,
     BR-NCK-01, NK-RLB-01, NK-HYB-01, BR-HED-01 translated by (-2*k, 0, (RZ + 56 + 44)*k) where RZ = 128.0 (gen_parts_revB_copy.py).

Full-robot assembly CAD remains OPEN (O8): preview.py does not define assembly transforms for hip deck/brackets,
shoulder/arm brackets, battery tray/pods, carbon tubes, actuators, covers, skin, or hands.
Writes only under cad/fab_package_fullsize/.
"""
import os, json
import cadquery as cq
from cadquery import Vector as V, Compound

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
S = json.load(open(os.path.join(PKG, 'fab_package_summary.json')))['variants']
ORDER = ['FS-S-female','FS-M-female','FS-L-female','FS-HD-S-male','FS-HD-M-male','FS-HD-L-male',
         'FS-HD-S-female','FS-HD-M-female','FS-HD-L-female','FS-S-male','FS-M-male','FS-L-male']

# Read RZ from gen_parts_revB_copy.py (NZ, RZ = 30.0, 80.0)
RZ = 128.0

def load_part(n, suffix):
    p = os.path.join(PKG, 'variants', n, 'step', f'{n}-{suffix}.step')
    return cq.importers.importStep(p).val()

summary = {}
import xml.etree.ElementTree as ET
REPO = os.path.abspath(os.path.join(PKG, '..', '..'))
ANKLE_Z = {}
for _n in ORDER:
    _r = ET.parse(os.path.join(REPO, 'sim', 'mujoco', 'step6_10764_retune', 'models', _n, 'clrfull_L', 'unit1_L.xml')).getroot()
    _B = {b.get('name'): b for b in _r.iter('body')}
    ANKLE_Z[_n] = float(_B['L_ankle'].get('pos').split()[2]) * 1000
for n in ORDER:
    k = S[n]['uniform_scale_vs_6ftL_design']
    outd = os.path.join(PKG, 'variants', n, 'assembly')
    os.makedirs(outd, exist_ok=True)

    # 1. Lower leg (left) subassembly
    low_shapes = [
        load_part(n, 'SC-CHA-01-L'),
        load_part(n, 'SC-CHB-01-L'),
        load_part(n, 'SC-BRG-01-L'),
        load_part(n, 'SC-TBX-01-L'),
        load_part(n, 'SC-YKE-01-L'),
    ]
    ft_sh = load_part(n, 'FT-SH-01')
    for yy in (-40.6 * k, 40.6 * k):
        low_shapes.append(ft_sh.mirror('XY').translate(V(0, yy, -10.0 * k)))
    low_shapes.append(load_part(n, 'AK-PCR-01-L').translate(V(0, -33.0 * k, -245.0 * k)))
    low_shapes.append(load_part(n, 'AK-RCR-01-L').rotate(V(0, 0, 0), V(0, 1, 0), 90).translate(V(0, 140.3 * k, -230.0 * k)))
    ank = -416.9384   # T-800 six-foot L knee -> ankle (scenario C reference); x k places the scaled S/M frames
    for suf in ('FP-PLT-01-L', 'AK-HPT-01-L', 'AK-LUG-01-L', 'FP-XBK-01'):
        low_shapes.append(load_part(n, suf).translate(V(0, 0, ank * k)))
    low_comp = Compound.makeCompound(low_shapes)
    low_path = os.path.join(outd, f'{n}_lower_leg_L_subassembly_ESTIMATE.step')
    cq.exporters.export(low_comp, low_path)

    # 2. Upper torso (shoulder deck + girdle L/R + neck stack) subassembly
    up_shapes = [
        load_part(n, 'DK-SHO-01'),
        load_part(n, 'GR-EMT-01-L'),
        load_part(n, 'GR-EMT-01-R'),
        load_part(n, 'GR-EYK-01-L'),
        load_part(n, 'GR-EYK-01-R'),
        load_part(n, 'GR-CLV-01-L'),
        load_part(n, 'GR-CLV-01-R'),
        load_part(n, 'BR-NCK-01'),
        load_part(n, 'NK-RLB-01'),
        load_part(n, 'NK-HYB-01'),
        load_part(n, 'BR-HED-01').translate(V(-2.0 * k, 0, (RZ + 56.0 + 44.0) * k)),
    ]
    up_comp = Compound.makeCompound(up_shapes)
    up_path = os.path.join(outd, f'{n}_upper_torso_subassembly_ESTIMATE.step')
    cq.exporters.export(up_comp, up_path)

    # Re-import check
    l_chk = cq.importers.importStep(low_path)
    u_chk = cq.importers.importStep(up_path)
    lb = l_chk.val().BoundingBox(); ub = u_chk.val().BoundingBox()
    summary[n] = {
        'lower_leg_L_solids': len(l_chk.solids().vals()),
        'lower_leg_L_bbox_mm': [round(lb.xlen, 1), round(lb.ylen, 1), round(lb.zlen, 1)],
        'upper_torso_solids': len(u_chk.solids().vals()),
        'upper_torso_bbox_mm': [round(ub.xlen, 1), round(ub.ylen, 1), round(ub.zlen, 1)],
    }
    print(f'{n}: lower_leg_L={summary[n]["lower_leg_L_solids"]} solids {summary[n]["lower_leg_L_bbox_mm"]}, upper_torso={summary[n]["upper_torso_solids"]} solids {summary[n]["upper_torso_bbox_mm"]}')

json.dump(summary, open(os.path.join(PKG, 'subassemblies_summary.json'), 'w'), indent=1)
print('Done.')
