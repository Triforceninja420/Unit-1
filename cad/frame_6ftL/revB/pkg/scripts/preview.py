import runpy, os, sys, math, json
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import cadquery as cq
OUT = sys.argv[1]
G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_parts.py'), run_name='gen')
PP = {p['pn']: p['shape'] for p in G['PARTS']}; V = cq.Vector; cyl = G['cyl']; box = G['box']
GR_Y = G['GR_Y']; ANK_Z = G['ANK_Z']; SHO_Y = G['SHO_Y']; DZ_ANK = G['DZ_ANK']   # T-800 proportions (Dec 30, 2026)
X8_X0, X8_X1, HUB_X1, TRAY_X1 = G['X8_X0'], G['X8_X1'], G['HUB_X1'], G['TRAY_X1']; NZ, RZ = G['NZ'], G['RZ']
AL, DUM, CF, BR, ROD = '#b8c4d6', '#777777', '#222222', '#d9a441', '#c0392b'
# ---------- lower leg (left) ----------
low = []
for pn in ['U1L-SC-CHA-01', 'U1L-SC-CHB-01', 'U1L-SC-BRG-01', 'U1L-SC-TBX-01', 'U1L-SC-YKE-01']: low.append((PP[pn], AL))
for yy in (-40.6, 40.6):
    low.append((cyl(45.29 / 2, (0, yy, -90), (0, 0, 1), 120), CF)); low.append((PP['U1L-FT-SH-01'].mirror('XY').translate(V(0, yy, -10)), AL))
low.append((cyl(83, (0, 20, -245), (0, 1, 0), 69), DUM)); low.append((cyl(60, (0, 94.1, -230), (0, 1, 0), 56), DUM))
low.append((PP['U1L-AK-PCR-01'].translate(V(0, -33, -245)), BR))
low.append((PP['U1L-AK-RCR-01'].rotate(V(0, 0, 0), V(0, 1, 0), 90).translate(V(0, 94.1 + 28 + 13.2 + 5, -230)), BR))
for pn in ['U1L-FP-PLT-01', 'U1L-AK-HPT-01', 'U1L-AK-LUG-01', 'U1L-FP-XBK-01']: low.append((PP[pn].translate(V(0, 0, ANK_Z)), '#9fb3c8' if pn != 'U1L-FP-XBK-01' else BR))
low_rods = [((-120, -33, -245), (-120, -33, -438.1 + DZ_ANK)), ((0, 140.3, -284), (0, 125, -438.1 + DZ_ANK))]   # foot-end pins rise with the ankle (T-800)
# ---------- upper: shoulder deck, girdle (both sides), neck stack ----------
def girdle_moving(th):
    m = [(PP['U1L-GR-EYK-01'], BR), (PP['U1L-GR-CLV-01'], BR), (cyl(50, ((X8_X1 + HUB_X1) / 2, GR_Y, 0), (1, 0, 0), HUB_X1 - X8_X1), '#e8a87c'),
         (cyl(53, (0, GR_Y, 0), (0, 0, 1), 54), DUM), (cyl(53, (0, SHO_Y, 0), (0, 1, 0), 54.1), DUM)]
    return [(s.rotate(V(0, GR_Y, 0), V(1, GR_Y, 0), th), c) for s, c in m]
fixedL = [(PP['U1L-GR-EMT-01'], AL), (cyl(52.5, ((X8_X0 + X8_X1) / 2, GR_Y, 0), (1, 0, 0), X8_X1 - X8_X0), '#5b7db1'),
          (box(HUB_X1, TRAY_X1, GR_Y - 65, GR_Y + 65, 20, 56), '#9fd6b5')]
neck = [(PP['U1L-BR-NCK-01'], AL), (PP['U1L-NK-RLB-01'], BR), (PP['U1L-NK-HYB-01'], BR), (cyl(44, (0, -3.5, NZ), (0, 1, 0), 49), DUM),
        (cyl(28.5, (0, 0, RZ), (1, 0, 0), 51), DUM), (cyl(23, (-2, 0, RZ + 56 + 22), (0, 0, 1), 44), DUM), (PP['U1L-BR-HED-01'].translate(V(-2, 0, RZ + 56 + 44)), AL)]
deck = [(PP['U1L-DK-SHO-01'], '#c9d3e3')]
def mir(lst): return [(s.mirror('XZ'), c) for s, c in lst]
upper = deck + neck + fixedL + mir(fixedL) + girdle_moving(0) + mir(girdle_moving(0))
# ---------- clash check (left side; right is the mirror) ----------
names_fixed = {'deck': deck[0][0], 'neck clevis': neck[0][0], 'roll bracket': neck[1][0], 'head-yaw base': neck[2][0], 'RS06 neck tilt': neck[3][0], 'RS00 neck roll': neck[4][0],
               'RS05 head yaw': neck[5][0], 'GR-EMT mount': fixedL[0][0], 'X8-90': fixedL[1][0], 'spring tray': fixedL[2][0]}
res = {}
for th in (-5, 0, 30):
    mv = girdle_moving(th); mn = ['GR-EYK yoke', 'GR-CLV clavicle', 'S31 hub', 'RS03 protraction', 'RS03 shoulder pitch']
    hits = []; mind = {}
    for (s, _), n in zip(mv, mn):
        for fn, f in names_fixed.items():
            if (n, fn) in [('S31 hub', 'X8-90'), ('GR-EYK yoke', 'S31 hub')]: continue
            v = s.intersect(f).Volume()
            if v > 5: hits.append((n, fn, round(v, 1)))
    res[str(th)] = hits
# protraction sweep min clearance of the moving set to the neck envelope (y > 34 required)
ymin = {}
for th in (-5, 0, 30):
    mv = girdle_moving(th)
    ymin[str(th)] = round(min(s.BoundingBox().ymin for s, _ in mv[:1] + mv[3:4]), 1)
json.dump(dict(clash_volumes_mm3_over_5=res, inboard_ymin_yoke_and_protraction_bbox=ymin), open(f'{OUT}/clash_check.json', 'w'), indent=1)
print(json.dumps(res), ymin)
def draw(ax, items, el, az, lims, ttl, rods=()):
    polys, cols = [], []
    for sh, c in items:
        vs, tr = sh.tessellate(1.0, 0.5); vs = np.array([(v.x, v.y, v.z) for v in vs])
        for t in tr: polys.append(vs[list(t)]); cols.append(c)
    P = np.array(polys); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= (np.linalg.norm(n, axis=1)[:, None] + 1e-9)
    L = np.array([-0.5, -0.6, 0.62]); L /= np.linalg.norm(L); f = 0.45 + 0.55 * np.abs(n @ L)
    C = np.array([matplotlib.colors.to_rgb(c) for c in cols]) * f[:, None]
    ax.add_collection3d(Poly3DCollection(P, facecolors=np.clip(C, 0, 1), edgecolors='none'))
    for a, b in rods: ax.plot(*zip(a, b), color=ROD, lw=3)
    (x0, x1), (y0, y1), (z0, z1) = lims; ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_zlim(z0, z1); ax.set_box_aspect((x1 - x0, y1 - y0, z1 - z0))
    ax.view_init(elev=el, azim=az); ax.set_title(ttl, fontsize=10); ax.set_xlabel('x fwd'); ax.set_ylabel('y (+ = left)'); ax.set_zlabel('z')
fig = plt.figure(figsize=(20, 10), dpi=100)
draw(fig.add_subplot(1, 3, 1, projection='3d'), low, 18, -60, ((-180, 200), (-190, 190), (-540, -160)), 'Left lower leg, iso (heel lug inboard C2, outrigger lug R3, RS04 on cheek B R4)', low_rods)
draw(fig.add_subplot(1, 3, 2, projection='3d'), upper, 0, 0, ((-200, 120), (-300, 300), (-110, 260)), 'Upper torso, front view (girdle X8-90 L/R + neck roll stack)')
draw(fig.add_subplot(1, 3, 3, projection='3d'), upper, 22, -50, ((-200, 120), (-300, 300), (-110, 260)), 'Upper torso, iso')
fig.suptitle('Unit-1 six-foot L — frame fab parts — rev B DRAFT (grey = actuator dummies, blue = X8-90 S31, green = S31 spring tray envelope, black = CF tube, red = M10 rods)\n'
             'Basis main 1fd128a (PR #72) + S31_stage.md (X8-90 1:1). Masses / costs are ESTIMATES.', fontsize=11)
plt.savefig(f'{OUT}/unit1_6ftL_frame_preview_revB.png', bbox_inches='tight'); print('ok')
