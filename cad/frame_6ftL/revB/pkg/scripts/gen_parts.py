# Unit-1 six-foot L frame - parametric fab-part generator (rev B DRAFT; rev A + every AMBIGUITIES item resolved with the recommended option + girdle / neck roll mounts)
# CadQuery. Units mm. Shank frame: x forward, y lateral (+ = outboard for the LEFT leg), z up, knee axis z=0.
import cadquery as cq, math, json, os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else '/workspace/unit1_cad_revB/pkg'
V = cq.Vector
RHO = {'7075-T651': 2.81e-3, '6061-T6': 2.70e-3}   # g/mm3

def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def cyl(r, c, axis, L):
    a = V(*axis).normalized(); p = V(*c) - a * (L / 2.0)
    return cq.Solid.makeCylinder(r, L, p, a)
def basis(axis):
    a = V(*axis).normalized(); t = V(1, 0, 0) if abs(a.x) < 0.9 else V(0, 1, 0)
    u = a.cross(t).normalized(); w = a.cross(u).normalized(); return u, w
def pattern(c, axis, pcd, n, d, L, phase=0.0):
    u, w = basis(axis); out = None
    for i in range(n):
        th = math.radians(phase) + 2 * math.pi * i / n
        p = V(*c) + u * (pcd / 2 * math.cos(th)) + w * (pcd / 2 * math.sin(th))
        s = cyl(d / 2, (p.x, p.y, p.z), axis, L); out = s if out is None else out.fuse(s)
    return out
def U(*s):
    r = s[0]
    for x in s[1:]: r = r.fuse(x)
    return r.clean()

# ---------------- sourced data ----------------
SRC = dict(
 repo='Triforceninja420/Unit-1 main 1fd128a (PR #72: girdle S31/S32 + neck roll S25 + carbon-foam shell merged)',
 s31='/workspace/unit1_hwdesign/S31_stage.md (local, 7:55 PM PT): S31 = MyActuator RMD-X8-P18-90 1:1, custom 3:1 stage retired',
 x8='MyActuator catalog p.48 X8-90 installation drawing (/workspace/unit1_cad/datasheets/myact_catalog.pdf)',
 rs00='RobStride RS00 user manual 260713 s.1.1', rs05='RobStride RS05 user manual 260713 s.1.1', rs06='RobStride RS06 user manual 260713 s.1.1',
 taper='repo sim/mujoco/results/six_foot_shank_taper.json + FULLSIZE_MASS_BUDGET.md s.11',
 budget='repo docs/overview/FULLSIZE_MASS_BUDGET.md s.2 (B-lite line items)',
 model='repo sim/mujoco/models/six_foot_L_scenarioC/clrfull_L/unit1_L.xml',
 x15='MyActuator catalog p.20 X15-450 installation drawing https://www.daonautomation.com/upload/file/251212_MYACTUATOR_General_Catalog_L.pdf',
 rs04='RobStride RS04 user manual s.1.1 https://raw.githubusercontent.com/RobStride/Product_Information/main/Product%20Literature/CAN2.0/RS04/RS04User%20Manual260713.pdf',
 rs03='RobStride RS03 user manual s.1.1 https://raw.githubusercontent.com/RobStride/Product_Information/main/Product%20Literature/CAN2.0/RS03/RS03User%20Manual261013.pdf',
 tubes='/workspace/unit1_frame/FRAME_RESEARCH.md + vendor pages (rockwestcomposites.com 46414-IM, 35054-U; easycomposites.us 40 mm)',
 gauge='repo s.11: 3 mm = minimum machining gauge (taper box wall)',
)
TUBES = {  # OD, ID mm (vendor), qty of fittings
 'TH': (53.3, 50.8, 8, 'Thigh tube Rock West 46414-IM'),
 'SH': (45.29, 41.28, 4, 'Shank tube Rock West 35054-U (1.783 x 1.625 in)'),
 'UA': (40.0, 37.0, 4, 'Upper-arm tube Easy Composites 40/37'),
 'FA': (40.0, 37.0, 4, 'Forearm tube Easy Composites 40/37'),
 'LG': (53.3, 50.8, 8, 'Torso longeron Rock West 46414-IM'),
}
VEND_TOL = 0.3      # vendor OD tolerance, +-0.3 (brief)
BONDLINE = 0.10     # TBD-B2: placeholder radial bond gap
WALL = 3.0          # 3 mm minimum machining gauge (repo)
FLANGE_T = 8.0      # TBD-F1 placeholder
X15 = dict(OD=166, spigot=144, out_pilot=115, front_pcd=154, front_n=16, out_pcd=100, out_n=12, rear_pcd=157, rear_n=12, rear_hole=21.5, L=69, M='M5')
RS04 = dict(OD=120, boss=94, pcd=106, n=10, out_pcd=36, out_n=9, pin_pcd=35.86, pin_n=3, pin_d=6, L=56)
RS03 = dict(pcd=98, n=8, out_pcd=30.36, out_n=6, pilot=70)
M5C, M4C, M3C = 5.5, 4.5, 3.4   # ISO 273 medium clearance
# rev B: patterns pulled from the RobStride / MyActuator manuals (S1/S2 resolved; verify against vendor STEP before release, fabricator)
RS06 = dict(OD=88, L=49, h_pcd=82, h_n=8, h_d=M3C, pilot=52.05, out_pcd=24, out_n=6, out_d=M4C, dowel_d=4.0)       # housing pattern on the output face
RS05 = dict(OD=46, L=44, h_pcd=41.5, h_n=8, rear_pcd=38.5, rear_n=4, out_pcd=24, out_n=6, out_d=M4C, pilot=19.02, dowel_d=4.0)
RS00 = dict(OD=57, L=51, h_pcd=50, h_n=6, boss=35, out_pcd=24.46, out_n=6, pilot=27.0, rear_pcd=38, rear_n=4)
RS03.update(OD=106, L=54.1, spigot=70.05)
X8 = dict(OD=105, L=53, pcd=97, n=8, spigot=85.03, out_pcd=50, out_n=6, out_pilot=60.0)   # X8-90 catalog p.48
POCKET = {'Decks': 0.0, 'Tube-end fittings': 0.25, 'Brackets': 0.25, 'Girdle + neck': 0.25, 'Lower shank': 0.25, 'Ankle cranks + lugs': 0.0, 'Foot': 0.25}  # P1 (decks modelled pocketed)
POCKET_PN = {'U1L-SC-CHA-01': 0.40, 'U1L-SC-CHB-01': 0.40, 'U1L-BT-TRY-01': 0.0, 'U1L-BT-POD-01': 0.0, 'U1L-SC-TBX-01': 0.0, 'U1L-SC-YKE-01': 0.0, 'U1L-FP-XBK-01': 0.0}
PARTS = []

# ---------------- T-800 proportions (Dec 30, 2026) ----------------
# Joint-to-joint lengths and body extents read from the regenerated six_foot_L_scenarioC reference model
# (sim/mujoco/models/six_foot_L_scenarioC/clrfull_L/unit1_L.xml, written by sim/mujoco/reproportion_t800.py;
# T-800 rig scaled by K = 1.8385 / 1.852 = 0.992711). Old rev B values (Dec 12 uniform 1830/584 scale) in comments.
# Actuator envelopes, bolt patterns, tube ODs and socket depths are NOT changed (stock BOM actuators).
T800 = dict(
    hip_half_y=103.2419,        # was 174.765 (hip width 206.48 vs 349.53)
    shoulder_half_y=224.3526,   # was 236.985 (shoulder width 448.71 vs 473.97)
    shoulder_z=570.8086,        # hip origin -> shoulder-pitch axis; was 527.04
    neck_z=600.5899,            # hip origin -> neck; was 605.4
    shank=416.9384,             # knee -> ankle; was 448.1
    torso_depth=219.8854,       # was 285
    torso_width=337.5216,       # was 350
    foot_x0=-79.4168, foot_x1=146.9212, foot_half_w=61.5481,   # rear-foot box; was x -55.6..165.5, y +-97.8
)
HIP_Y = T800['hip_half_y']
SHO_Y = T800['shoulder_half_y']
ANK_Z = -T800['shank']                 # ankle pitch axis in the shank frame (knee axis z = 0)
DZ_ANK = ANK_Z - (-448.1)              # +31.1616: the lower-shank bottom (taper box flange + ankle yoke) moves up by this
# Hip deck: narrowed from 450 to the T-800 torso width so it stays inside the torso envelope.
HD_W_T800 = round(T800['torso_width'], 1)
# Torso longerons: the hip yaw mounts move inboard to y = +-103.24 and their D70 spigot / PCD 98 pattern would cut into the
# longeron fitting bolt groups at x +-45, y +-110 (see T800_FIT_CHECK). The longerons move rearward in x only, keeping y +-110.
LONG_X = 62.0                          # was 45.0
def add(pn, name, fam, qty, hand, mat, shape, dims, tbd, proc, hrs, fin=None, budget=None, note='', res=None, new=False):
    PARTS.append(dict(pn=pn, name=name, family=fam, qty=qty, handing=hand, material=mat, shape=shape, dims=dims, tbd=tbd,
                      process=proc, hours=hrs, finish=fin or 'MIL-PRF-8625 Type II Class 1 clear anodize (F2, adopted); bond surfaces masked from anodize and grit-abraded, glass-scrim isolation ply between CF and Al (B3)',
                      budget=budget, note=note, res=res or [], new=new))


# ---------------- 1. tube-end fittings (B1/B2/B4/F1 adopted; F3: universal 4-bolt flange, actuator patterns carried by the brackets) ----------------
for key, (od, idd, q, desc) in TUBES.items():
    bore = od + VEND_TOL + 2 * BONDLINE
    do = bore + 2 * WALL
    Ls = round(od, 1)
    side = do + 24
    s = cyl(do / 2, (0, 0, FLANGE_T + Ls / 2), (0, 0, 1), Ls)
    s = U(s, box(-side / 2, side / 2, -side / 2, side / 2, 0, FLANGE_T))
    s = s.cut(cyl(bore / 2, (0, 0, FLANGE_T + Ls / 2 + 0.5), (0, 0, 1), Ls + 1.0))
    s = s.cut(cyl(1.5, (0, 0, FLANGE_T / 2), (0, 0, 1), FLANGE_T + 2))
    s = s.cut(pattern((0, 0, FLANGE_T / 2), (0, 0, 1), side - 12, 4, M5C, FLANGE_T + 2, 45))
    add(f'U1L-FT-{key}-01', f'{desc.split(" ")[0]} tube-end fitting ({desc})', 'Tube-end fittings', q, 'none (symmetric)', '7075-T651', s,
        [f'Socket bore D{bore:.2f} +0.10/0 (tube OD {od} +-{VEND_TOL} vendor + 2 x {BONDLINE} radial bond gap, B2 adopted: toughened structural epoxy, 0.08-0.13 mm bondline class)',
         f'Socket OD D{do:.2f}, wall {WALL} (min gauge, repo)', f'Socket depth {Ls} = bond overlap 1.0 x OD (B1 adopted; lap-shear SF 2 check for the fabricator)',
         f'Flange {side:.1f} sq x {FLANGE_T} (F1 adopted)', f'4 x D{M5C} on PCD {side-12:.1f} at 45 deg: universal fitting pattern (F3 adopted); the actuator-face pattern lives on the mating bracket / adapter',
         'D3.0 bond vent, no cross-pin (B4 adopted)', 'Tube ID ' + str(idd) + ' (ref, vendor)', 'Pocketing 25 % (P1): estimated mass only, pattern set by stress check'],
        [], 'Turned (CNC lathe) + 3-axis mill flange', 1.5,
        budget=(0.18 if key != 'LG' else None), note=('budget 0.18 kg each (B-lite)' if key != 'LG' else 'not in budget (FRAME_RESEARCH: budget left these out)'),
        res=['B1', 'B2', 'B3', 'B4', 'F1', 'F3', 'P1'])

# ---------------- 2. decks (D1 straight vertical longerons at x +-45 / y +-110 on both decks; D2 hip deck 450 wide; D3 shoulder pitch on the girdle; P1 decks pocketed in the model) ----------------
LONG_XY = [(sx * LONG_X, sy * 110.0) for sx in (-1, 1) for sy in (-1, 1)]
LG_PCD = 59.8 + 12
def holes_at(s, pts, d, T, z0=0.0):
    for (x, y) in pts:
        s = s.cut(cyl(d / 2, (x, y, z0 + T / 2), (0, 0, 1), T + 2))
    return s
def pat_pts(x, y, pcd, n, phase=0.0):
    # hole centres of pattern() about +z (same angle convention)
    return [(x - pcd / 2 * math.sin(math.radians(phase) + 2 * math.pi * i / n), y + pcd / 2 * math.cos(math.radians(phase) + 2 * math.pi * i / n)) for i in range(n)]
def pocket_plate(s, x0, x1, y0, y1, T, z0, keep, pitch=55.0, rib=6.0, margin=12.0):
    # through pockets: inner plate area minus (boss disk r + rib around every hole / bore) minus an orthogonal rib grid at 'pitch'
    cutter = box(x0 + margin, x1 - margin, y0 + margin, y1 - margin, z0 - 1, z0 + T + 1)
    solids = [cq.Solid.makeCylinder(kr + rib, T + 4, V(kx, ky, z0 - 2), V(0, 0, 1)) for (kx, ky, kr) in keep]
    nx = int((x1 - x0) // pitch); ny = int((y1 - y0) // pitch)
    for i in range(1, nx + 1):
        xc = x0 + (x1 - x0) * i / (nx + 1); solids.append(box(xc - rib / 2, xc + rib / 2, y0, y1, z0 - 2, z0 + T + 2))
    for j in range(1, ny + 1):
        yc = y0 + (y1 - y0) * j / (ny + 1); solids.append(box(x0, x1, yc - rib / 2, yc + rib / 2, z0 - 2, z0 + T + 2))
    cutter = cutter.cut(*solids).clean()
    area = cutter.Volume() / (T + 2)
    s = s.cut(cutter)
    return s.clean(), area
# hip deck 220 (x) x 450 (y) x 8
HD_L, HD_W, HD_T = 220.0, HD_W_T800, 8.0
hd = box(-HD_L / 2, HD_L / 2, -HD_W / 2, HD_W / 2, 0, HD_T)
keep = []
for (x, y) in LONG_XY:
    hd = hd.cut(pattern((x, y, HD_T / 2), (0, 0, 1), LG_PCD, 4, M5C, HD_T + 2, 45)); keep += [(px, py, M5C / 2 + 6) for px, py in pat_pts(x, y, LG_PCD, 4, 45)]
for sy in (-1, 1):   # hip yaw housing (output face, 8 x M4 PCD 98) + D70 spigot bore at y = +-HIP_Y (T-800 model hip_yaw pos; was +-174.77)
    c = (0, sy * HIP_Y, HD_T / 2)
    hd = hd.cut(pattern(c, (0, 0, 1), RS03['pcd'], RS03['n'], M4C, HD_T + 2, 22.5)).cut(cyl(RS03['spigot'] / 2, c, (0, 0, 1), HD_T + 2)); keep.append((0, sy * HIP_Y, 57))
for (x, y) in [(-80, 0), (80, 0)]:    # battery pod bracket tie-down (T4)
    hd = hd.cut(pattern((x, y, HD_T / 2), (0, 0, 1), 40, 2, M5C, HD_T + 2, 90)); keep.append((x, y, 26))
hd, a_hd = pocket_plate(hd, -HD_L / 2, HD_L / 2, -HD_W / 2, HD_W / 2, HD_T, 0, keep)
add('U1L-DK-HIP-01', 'Hip deck', 'Decks', 1, 'none', '7075-T651', hd,
    [f'Envelope {HD_W:.0f} (y) x {HD_L:.0f} (x) x {HD_T:.0f} (D2 adopted: widened from 300 to 450 so the hip yaw RS03s at y = +-174.77 sit on the deck; T-800 Dec 30: narrowed to the 337.5 mm torso width, hip yaw mounts at y = +-103.24)',
     'Hip yaw RS03 x 2: 8 x D4.5 on PCD 98 (output face) + D70.05 spigot bore, at y = +-103.24 (T-800 model hip_yaw pos; was +-174.77; RS03 manual pattern as drawn, BOM hip yaw is now RS04)',
     '4 longeron-fitting groups (4 x D5.5 on PCD 71.8) at x +-62, y +-110 = straight vertical longerons, same xy on both decks (D1 adopted; T-800 Dec 30: moved rearward from x +-45 to x +-62 to clear the hip yaw mounts at y +-103.24)',
     f'Through pockets between a 6 mm rib grid (about 55 mm pitch) and 6 mm bosses round every hole, modelled (P1 adopted: 50 % class); pocketed area {a_hd/ (HD_L*HD_W)*100:.0f} % of the plate',
     'Pod bracket tie-down 2 x D5.5 at x = +-80 (T4)'],
    [], '3-axis mill (plate, 2 setups)', 6.5, budget=0.742, res=['D1', 'D2', 'P1', 'T4'])
# shoulder deck 260 (x -175..85) x 380 (y) x 6, top at z = -70 in the shoulder frame (origin: midline at shoulder-pitch height)
SD_X0, SD_X1, SD_W, SD_T, SD_ZT = -175.0, 110.0, HD_W_T800, 6.0, -90.0   # front edge 85 -> 110 (hip deck front) so the rearward-moved longeron flanges stay on the deck
sd = box(SD_X0, SD_X1, -SD_W / 2, SD_W / 2, SD_ZT - SD_T, SD_ZT)
keep = []
for (x, y) in LONG_XY:
    sd = sd.cut(pattern((x, y, SD_ZT - SD_T / 2), (0, 0, 1), LG_PCD, 4, M5C, SD_T + 2, 45)); keep += [(px, py, M5C / 2 + 6) for px, py in pat_pts(x, y, LG_PCD, 4, 45)]
GR_Y = round(0.20 * 2 * SHO_Y, 1)  # 0.20 x T-800 shoulder width 448.71 = 89.7 (sim six_foot_girdle_neck.py ROOT_FRAC); was 94.8 = 0.20 x 473.97
GR_BASE = [(-167.0, GR_Y - 45), (-167.0, GR_Y + 45), (-118.0, GR_Y - 45), (-118.0, GR_Y + 45)]
NK_BASE = [(-40, -22), (-40, 22), (40, -22), (40, 22)]
pts = NK_BASE + [(x, sy * y) for sy in (-1, 1) for (x, y) in GR_BASE]
sd = holes_at(sd, pts, M5C, SD_T, SD_ZT - SD_T)
for (x, y) in pts: keep.append((x, y, M5C / 2 + 6))
sd, a_sd = pocket_plate(sd, SD_X0, SD_X1, -SD_W / 2, SD_W / 2, SD_T, SD_ZT - SD_T, keep)
add('U1L-DK-SHO-01', 'Shoulder deck', 'Decks', 1, 'none', '7075-T651', sd,
    [f'Envelope {SD_W:.0f} (y) x {SD_X1-SD_X0:.0f} (x {SD_X0:.0f}..{SD_X1:.0f}) x {SD_T:.0f}: deepened rearward from 180 so the girdle actuators sit behind the neck with the protraction axis on the sim root (x = 0)',
     'Top face 90 mm below the shoulder-pitch axis so the clavicle arm clears it at the -5 deg depression stop (ESTIMATE; deck height is not in the repo)',
     'Longeron groups at x +-62, y +-110 (D1 adopted, matches hip deck; T-800 Dec 30)', f'Girdle mounts GR-EMT L/R: 4 x D5.5 each at x -167 / -118, y = +-({GR_Y} +- 45) (T-800; was 94.8)', 'T-800 Dec 30: deck width 380 -> 337.5 (torso width)',
     'Neck clevis BR-NCK: 4 x D5.5 at x +-40, y +-22 (N1 adopted)', 'Shoulder pitch RS03s now ride on the clavicle links GR-CLV, not the deck (D3 resolved by PR #72)',
     f'Through pockets between a 6 mm rib grid and 6 mm hole bosses, modelled (P1); pocketed area {a_sd/((SD_X1-SD_X0)*SD_W)*100:.0f} % of the plate'],
    [], '3-axis mill (plate, 2 setups)', 6.0, budget=0.577, res=['D1', 'D3', 'N1', 'P1', 'A1'])

# ---------------- 3. brackets ----------------
def ring(c, axis, od, idd, t):
    return cyl(od / 2, c, axis, t).cut(cyl(idd / 2, c, axis, t + 2))
T = 8.0
pa = cyl(28, (0, 0, -T / 2), (0, 0, 1), T).cut(pattern((0, 0, -T / 2), (0, 0, 1), RS03['out_pcd'], 6, M4C, T + 2)).cut(pattern((0, 0, -T / 2), (0, 0, 1), RS03['out_pcd'], 3, 4.0, T + 2, 30))
pb = ring((90, 0, -90), (1, 0, 0), 170, 130, T).cut(pattern((90, 0, -90), (1, 0, 0), X15['rear_pcd'], 12, M5C, T + 2))
web = box(0, 86, -6, 6, -90 + 60, 0)
add('U1L-BR-HYR-01', 'Hip yaw-to-roll bracket', 'Brackets', 2, 'L/R mirror', '7075-T651', U(pa, pb, web),
    ['Plate A: RS03 output 6 x D4.5 on PCD 30.36 (RS03 manual) + 3 x D4 H7 dowels on the same PCD between screws (H3 adopted; verify vs RS03 STEP, fabricator)',
     'Plate B: X15-450 rear face 12 x D5.5 on PCD 157; ring OD 170 / ID 130', 'Yaw-to-roll offset 90 / 90 with the roll axis passing through the yaw axis, so the sim joint axes still intersect (H1 adopted)',
     'Plate 8 / web 12 (H2 adopted); pocketing 25 % estimated (P1)'],
    [], '5-axis mill from billet', 4.0, note='hip brackets budget 0.90 kg per side for the set', res=['H1', 'H2', 'H3', 'P1'])
pa = ring((0, 0, 0), (1, 0, 0), 124, 0.01, T).cut(pattern((0, 0, 0), (1, 0, 0), X15['out_pcd'], 12, M5C, T + 2)).cut(cyl(115.03 / 2, (-T / 2 + 1.5, 0, 0), (1, 0, 0), 3.0))
pa = pa.cut(pattern((0, 0, 0), (1, 0, 0), X15['out_pcd'], 2, 5.0, T + 2, 15))
pb = ring((90, 90, 0), (0, 1, 0), 170, 130, T).cut(pattern((90, 90, 0), (0, 1, 0), X15['rear_pcd'], 12, M5C, T + 2))
web = box(T / 2, 90, 0, 86, -6, 6)
add('U1L-BR-HRP-01', 'Hip roll-to-pitch bracket', 'Brackets', 2, 'L/R mirror', '7075-T651', U(pa, pb, web),
    ['Plate A: X15-450 output 12 x D5.5 on PCD 100; pilot recess D115 H7 x 3 deep (H4 adopted); 2 x D5 H7 dowels on PCD 100 at 15 / 195 deg (H3 adopted, verify vs X15 STEP)',
     'Plate B: X15-450 (hip pitch) rear face 12 x D5.5 on PCD 157', 'Offsets 90 / 90, pitch axis passes through the roll axis (H1 adopted)', 'Sections 8 / 12 (H2 adopted); pocketing 25 % estimated'],
    [], '5-axis mill from billet', 4.5, note='hip brackets budget 0.90 kg per side for the set', res=['H1', 'H2', 'H3', 'H4'])
pa = cyl(28, (0, 0, 0), (0, 1, 0), 8).cut(pattern((0, 0, 0), (0, 1, 0), RS03['out_pcd'], 6, M4C, 10)).cut(pattern((0, 0, 0), (0, 1, 0), RS03['out_pcd'], 3, 4.0, 10, 30))
pb = U(box(40, 48, -50, 50, -50, 50))
pb = pb.cut(pattern((44, 0, 0), (1, 0, 0), RS06['h_pcd'], 8, M3C, 10, 22.5)).cut(cyl(RS06['pilot'] / 2, (44, 0, 0), (1, 0, 0), 10))
add('U1L-BR-SHR-01', 'Shoulder pitch-to-roll bracket', 'Brackets', 2, 'L/R mirror', '7075-T651', U(pa, pb, box(0, 44, -6, 6, -20, 20)),
    ['Plate A: RS03 output 6 x D4.5 on PCD 30.36 + 3 x D4 dowels (H3)', 'Plate B (100 x 100 x 8): RS06 housing 8 x D3.4 on PCD 82 + D52.05 spigot bore, output passes through (S1 resolved from the RS06 manual)',
     'Offsets 44 mm (H1 adopted, axes intersect)'], [], '3-axis mill, 2 setups', 3.0, note='shoulder brackets budget 0.40 kg per side', res=['S1', 'H1', 'H2', 'H3'])
pa = box(-35, 35, -35, 35, 0, 8).cut(pattern((0, 0, 4), (0, 0, 1), RS06['out_pcd'], 6, M4C, 10)).cut(pattern((0, 0, 4), (0, 0, 1), RS06['out_pcd'], 3, 4.0, 10, 30)).cut(cyl(5, (0, 0, 4), (0, 0, 1), 10))
pb = box(-35, 35, 27, 35, -60, 0).cut(pattern((0, 31, -30), (0, 1, 0), RS05['rear_pcd'], 4, M3C, 10, 45)).cut(cyl(10, (0, 31, -30), (0, 1, 0), 10))
add('U1L-BR-SRY-01', 'Shoulder roll-to-yaw bracket', 'Brackets', 2, 'L/R mirror', '7075-T651', U(pa, pb),
    ['Plate A: RS06 output 6 x D4.5 on PCD 24 + 3 x D4 dowels on PCD 24 between screws (S1 resolved; verify dowel PCD vs RS06 STEP)', 'Plate B: RS05 rear face 4 x D3.4 on PCD 38.5 at 45 deg + D20 cable hole (S2 resolved from the RS05 manual)',
     '70 x 70 plates, 8 thk (H1/H2 adopted)'], [], '3-axis mill, 2 setups', 2.5, note='shoulder brackets budget 0.40 kg per side', res=['S1', 'S2', 'H1', 'H2'])

# ---- neck stack (shoulder frame; neck tilt axis at z +NZ = sim neck - shoulder: T-800 29.8 mm, was 78 = 605.4 - 527.0 mm; N1/N2/S1/S2 + neck roll S25 added) ----
NZ = round(T800['neck_z'] - T800['shoulder_z'], 1); RZ = NZ + 50.0   # T-800: 600.59 - 570.81 = 29.8 (was 78.0 = 605.4 - 527.0)      # neck roll axis 50 mm above the tilt axis (sim six_foot_girdle_neck.py ROLL_DZ)
EAR_Y0, EAR_Y1 = 21.0, 27.0    # single ear: RS06 body y -28..21 (49 long), housing pattern on its output face against the ear
nck = box(-50, 50, -32, 32, SD_ZT, SD_ZT + 6)
nck = holes_at(nck, NK_BASE, M5C, 6, SD_ZT)
nck = nck.cut(cyl(18, (0, 0, SD_ZT + 3), (0, 0, 1), 8))
ear = U(box(-50, 50, EAR_Y0, EAR_Y1, SD_ZT + 6, NZ), cyl(50, (0, (EAR_Y0 + EAR_Y1) / 2, NZ), (0, 1, 0), EAR_Y1 - EAR_Y0))
ear = ear.cut(pattern((0, (EAR_Y0 + EAR_Y1) / 2, NZ), (0, 1, 0), RS06['h_pcd'], 8, M3C, 8, 22.5)).cut(cyl(RS06['pilot'] / 2, (0, (EAR_Y0 + EAR_Y1) / 2, NZ), (0, 1, 0), 8))
ear = ear.cut(cyl(22, (0, (EAR_Y0 + EAR_Y1) / 2, 0), (0, 1, 0), 8))          # lightening / cable hole
gus = box(-6, 6, -32, EAR_Y0, SD_ZT + 6, SD_ZT + 40)
add('U1L-BR-NCK-01', 'Neck tilt bracket (single-ear, RS06 cantilevered)', 'Girdle + neck', 1, 'none', '7075-T651', U(nck, ear, gus),
    ['Base 100 x 64 x 6 on the shoulder deck, 4 x D5.5 at x +-40 / y +-22 (N1 adopted)', 'Single ear 6 thk at y 21..27, tilt axis 168 above the deck top (z +78 shoulder frame = sim neck height); RS06 cantilevered off its own output bearing (one ear keeps the neck stack inside y +-34)',
     'Ear: RS06 housing 8 x D3.4 on PCD 82 + D52.05 spigot bore (S1 resolved from the RS06 manual)', 'D44 lightening / cable hole; gusset 12 x 40'],
    [], '3-axis mill, 3 setups', 3.5, note='neck bracket + head frame budget 0.60 kg', res=['N1', 'S1'], new=False)
PY0, PY1 = 28.5, 33.5            # roll-bracket plate on the RS06 output face (output 1.5 proud of the ear)
rl = U(cyl(30, (0, (PY0 + PY1) / 2, NZ), (0, 1, 0), PY1 - PY0), box(-15, 15, PY0, PY1, NZ, RZ + 30), box(15, 25.5, PY0, PY1, RZ - 30, RZ + 30), box(25.5, 31.5, -30, PY1, RZ - 30, RZ + 30))
rl = rl.cut(pattern((0, (PY0 + PY1) / 2, NZ), (0, 1, 0), RS06['out_pcd'], 6, M4C, 8)).cut(pattern((0, (PY0 + PY1) / 2, NZ), (0, 1, 0), RS06['out_pcd'], 3, 4.0, 8, 30)).cut(cyl(5, (0, (PY0 + PY1) / 2, NZ), (0, 1, 0), 8))
rl = rl.cut(pattern((28.5, 0, RZ), (1, 0, 0), RS00['h_pcd'], 6, M3C, 8, 30)).cut(cyl(18, (28.5, 0, RZ), (1, 0, 0), 8)).clean()
add('U1L-NK-RLB-01', 'Neck roll bracket (S25 RS00 carrier)', 'Girdle + neck', 1, 'none', '7075-T651', rl,
    ['Disc on the RS06 tilt output: 6 x D4.5 on PCD 24 + 3 x D4 dowels (RS06 manual; dowel PCD verify vs STEP)', 'Riser 30 x 5 to the roll axis 50 above the tilt axis (sim ROLL_DZ 0.05 m, ESTIMATE)',
     'Roll plate 6 thk normal to x: RS00 housing 6 x D3.4 on PCD 50 + D36 bore for the D35 output boss (RS00 manual)', 'Envelope y -30..33.5 keeps 2+ mm to the girdle protraction sweep (ESTIMATE)'],
    [], '3-axis mill, 3 setups', 2.5, note='new for the neck roll (PR #72); clavicle / roll bracket structure is not in the 102.77 kg budget', res=['A1', 'S25'], new=True)
hy = U(cyl(17, (29.3, 0, RZ), (1, 0, 0), 5.4), box(32, 38, -25, 25, RZ - 25, RZ + 56), box(25, 38, -12, 12, RZ + 50, RZ + 56), box(-30, 25, -30, 30, RZ + 50, RZ + 56))
hy = hy.cut(pattern((35, 0, RZ), (1, 0, 0), RS00['out_pcd'], 6, M3C, 20, 15)).cut(cyl(RS00['pilot'] / 2, (37.5, 0, RZ), (1, 0, 0), 3))
hy = hy.cut(pattern((-2, 0, RZ + 53), (0, 0, 1), RS05['rear_pcd'], 4, M3C, 8, 45)).cut(cyl(10, (-2, 0, RZ + 53), (0, 0, 1), 8)).clean()
add('U1L-NK-HYB-01', 'Head-yaw base (on the neck roll output)', 'Girdle + neck', 1, 'none', '7075-T651', hy,
    ['Hub D34 into the roll-plate bore, 6 x D3.4 on PCD 24.46 + D27 pilot (RS00 output, RS00 manual)', 'Shelf 6 thk at 50 above the roll axis; bridge narrowed to y +-12 over the roll plate so +-30 deg of roll clears it (ESTIMATE)',
     'RS05 head yaw rear face 4 x D3.4 on PCD 38.5 at 45 deg + D20 cable hole (S2 resolved from the RS05 manual)'],
    [], '3-axis mill, 3 setups', 2.0, note='new for the neck roll (PR #72)', res=['A1', 'S2', 'S25'], new=True)
hed = box(-60, 60, -50, 50, 0, 5).cut(pattern((0, 0, 2.5), (0, 0, 1), RS05['out_pcd'], 6, M4C, 8)).cut(cyl(RS05['pilot'] / 2, (0, 0, 1.0), (0, 0, 1), 2.2)).cut(cyl(6, (0, 0, 2.5), (0, 0, 1), 8))
hed = hed.cut(cyl(3.3, (45, 0, 2.5), (0, 0, 1), 8)).cut(pattern((-45, 0, 2.5), (0, 0, 1), 40, 2, M3C, 8, 90)).cut(cyl(10, (0, 32, 2.5), (0, 0, 1), 8))
add('U1L-BR-HED-01', 'Head frame / head-yaw plate', 'Brackets', 1, 'none', '7075-T651', hed,
    ['120 x 100 x 5 plate', 'RS05 output 6 x D4.5 on PCD 24 + D19.02 pilot recess 2 deep (S2 resolved)', 'ZED Mini: 1/4-20 clearance D6.6 at x +45 into its bottom tripod thread (N2 adopted)',
     'Speaker: 2 x D3.4 at x -45, 40 apart (N2 adopted)', 'D20 cable hole'], [], '3-axis mill', 2.0, note='with BR-NCK: budget 0.60 kg', res=['S2', 'N2'])
# battery tray: 13S6P P50B (T1-T4 adopted)
tray = box(-145, 145, -70, 70, 0, 25).cut(box(-143, 143, -68, 68, 3, 26))
for xx in (-80, 80):
    tray = tray.cut(box(xx - 12.5, xx + 12.5, -71, 71, 10, 14))
add('U1L-BT-TRY-01', 'Battery tray (13S6P P50B)', 'Brackets', 1, 'none', '6061-T6', tray,
    ['Inside 286 x 136 = 13 x 6 grid of D21.7 cells (282 x 130) + 2 per side for nickel strip and foam (T1 adopted, ESTIMATE until the pack layout is drawn)', 'Floor 3, walls 2, wall height 25 (T2 adopted)',
     '2 x 25 x 4 strap slots per long wall at x = +-80, 2 mm EPDM foam and a 0.25 mm insulating liner inside (T3 adopted)'],
    [], '3-axis mill pocket from plate', 3.5, fin='MIL-PRF-8625 Type II clear anodize; inner faces + insulating liner (T3)', note='tray + pod brackets budget 1.00 kg', res=['T1', 'T2', 'T3'])
pod = U(box(0, 60, 0, 140, 0, 3), box(0, 3, 0, 140, 0, 40)).cut(pattern((30, 70, 1.5), (0, 0, 1), 40, 2, M5C, 5, 90)).cut(pattern((1.5, 70, 25), (1, 0, 0), 100, 2, M5C, 5, 90))
add('U1L-BT-POD-01', 'Pod bracket (angle)', 'Brackets', 2, 'L/R mirror', '6061-T6', pod,
    ['Angle 60 x 40 x 3 x 140', 'Deck leg: 2 x D5.5, 40 apart, to the hip-deck tie-down (T4 adopted)', 'Tray leg: 2 x D5.5, 100 apart (T4 adopted)'], [], 'Waterjet + brake form (or 3-axis from angle)', 1.0, note='in the tray budget', res=['T4'])

# ---- shoulder girdle (S31 MyActuator X8-90 1:1 per S31_stage.md, S32 RS03; shoulder frame, LEFT = +y; RIGHT = mirror) ----
X8_X0 = -151.0; X8_X1 = X8_X0 + X8['L']; HUB_X1 = X8_X1 + 12.0; TRAY_X1 = HUB_X1 + 30.0   # X8 body, S31 output hub (S31 kit), spring tray
emt = U(cyl(56, (X8_X0 - 4, GR_Y, 0), (1, 0, 0), 8), box(X8_X0 - 8, X8_X0, GR_Y - 56, GR_Y + 56, SD_ZT + 8, 0),
        box(-175, X8_X0 + 33, GR_Y - 56, GR_Y + 56, SD_ZT, SD_ZT + 8),
        box(X8_X0 - 8, TRAY_X1 - 10, GR_Y - 15, GR_Y + 15, 57, 63), box(X8_X0 - 8, X8_X0, GR_Y - 15, GR_Y + 15, 0, 63),
        box(X8_X0 + 20, X8_X0 + 33, GR_Y - 4, GR_Y + 4, SD_ZT + 8, -52.5 - 1.5))
emt = emt.cut(pattern((X8_X0 - 4, GR_Y, 0), (1, 0, 0), X8['pcd'], X8['n'], M4C, 10, 22.5)).cut(cyl(X8['spigot'] / 2, (X8_X0 - 1, GR_Y, 0), (1, 0, 0), 2.2)).cut(cyl(20, (X8_X0 - 4, GR_Y, 0), (1, 0, 0), 10))
emt = holes_at(emt, GR_BASE, M5C, 8, SD_ZT)
emt = emt.cut(pattern((HUB_X1 + 15, GR_Y, 60), (0, 1, 0), 0.01, 1, 0.1, 1)) if False else emt
emt = emt.cut(cyl(M5C / 2, (HUB_X1 + 5, GR_Y - 8, 60), (0, 0, 1), 10)).cut(cyl(M5C / 2, (HUB_X1 + 5, GR_Y + 8, 60), (0, 0, 1), 10)).clean()
add('U1L-GR-EMT-01', 'Girdle elevation mount (S31 X8-90 rear face + spring-tray spine)', 'Girdle + neck', 2, 'L/R mirror', '7075-T651', emt,
    [f'Elevation axis along x at y = +-{GR_Y} and shoulder-pitch height (sim root, 0.20 x 473.97); X8-90 body x {X8_X0:.0f}..{X8_X1:.0f}',
     'Upright 8 thk: X8-90 rear face 8 x D4.5 on PCD 97 + D85.03 spigot recess 2 deep + D40 cable hole (X8-90 catalog p.48)',
     'Base 8 thk on the shoulder deck, 4 x D5.5 (matches DK-SHO); centre web 8 thk under the actuator',
     f'Top spine 30 x 6 at z 57..63 over the actuator and hub to the spring tray (x {HUB_X1:.0f}..{TRAY_X1:.0f}); 2 x D5.5 tray tie-down: spring anchor 89.1 mm from the axis (S31_stage.md s.3)',
     'Inner edge y 38.8 (X8 inner edge 42.3 per S31_stage.md); the whole mount sits behind the neck (x < -56) and outboard of the neck base (y +-32)',
     'Depression / elevation stop pins (Ø8, 60 mm radius, S31_stage.md s.0.5) bear on the S31 hub: stop-boss geometry drawn with the hub (rev B open item)'],
    [], '3-axis mill, 3 setups', 3.5, note='new (PR #72 girdle); girdle structure is not in the 102.77 kg budget', res=['A1', 'S31'], new=True)
# elevation output yoke: bolts to the lower rim of the S31 hub (3 x M5 on PCD 84 at 240/270/300 deg, PLACEHOLDER interface) and carries the S32 RS03 on its vertical axis through the sim root
SH_Z0, SH_Z1 = -35.0, -27.0
yk2 = U(box(HUB_X1, HUB_X1 + 8, GR_Y - 30, GR_Y + 30, -50, -24), box(HUB_X1, 0, GR_Y - 25, GR_Y + 25, SH_Z0, SH_Z1), cyl(56, (0, GR_Y, (SH_Z0 + SH_Z1) / 2), (0, 0, 1), SH_Z1 - SH_Z0))
for ang in (240, 270, 300):
    a = math.radians(ang); yk2 = yk2.cut(cyl(M5C / 2, (HUB_X1 + 4, GR_Y + 42 * math.cos(a), 42 * math.sin(a)), (1, 0, 0), 10))
yk2 = yk2.cut(pattern((0, GR_Y, -31), (0, 0, 1), RS03['pcd'], RS03['n'], M4C, 10, 22.5)).cut(cyl(RS03['spigot'] / 2, (0, GR_Y, -31), (0, 0, 1), 10)).clean()
add('U1L-GR-EYK-01', 'Girdle elevation output yoke (S31 hub -> S32 RS03 protraction)', 'Girdle + neck', 2, 'L/R mirror', '7075-T651', yk2,
    [f'Hub plate 8 thk at x {HUB_X1:.0f}: 3 x D5.5 on PCD 84 at 240 / 270 / 300 deg on the lower rim of the S31 output hub (PLACEHOLDER interface, hub drawn by the S31 job); kept below the fixed spring tray through -5..+30 deg',
     'Tongue 50 wide, 8 thk at z -35..-27, forward to the protraction axis', 'Shelf R56: RS03 (S32) output face down, 8 x D4.5 on PCD 98 + D70.05 spigot bore, axis vertical through the sim root (x 0, y 94.8) so it intersects the elevation axis as in the sim',
     'Inboard sweep: shelf corner at y 37 (worst, -5 deg) vs neck envelope y 34 (ESTIMATE)'],
    [], '3-axis mill, 3 setups', 3.0, note='new (PR #72 girdle)', res=['A1', 'S32'], new=True)
CLV_Y0 = SHO_Y + RS03['L'] / 2      # end-plate inner face: shoulder-pitch RS03 body centred at the sim shoulder (T-800 y 224.35; was 236.985), output face on the plate, output out through the bore
clv = U(cyl(30, (0, GR_Y, -39.5), (0, 0, 1), 8), cyl(29.9, (0, GR_Y, -32.6), (0, 0, 1), 5.8), box(-12, 12, GR_Y - 12, GR_Y + 12, -68, -36),
        box(-12, 12, GR_Y - 12, CLV_Y0 + 8, -68, -56), box(-12, 12, CLV_Y0, CLV_Y0 + 8, -68, 0), cyl(58, (0, CLV_Y0 + 4, 0), (0, 1, 0), 8))
clv = clv.cut(pattern((0, GR_Y, -38), (0, 0, 1), RS03['out_pcd'], 6, M4C, 20)).cut(pattern((0, GR_Y, -38), (0, 0, 1), RS03['out_pcd'], 3, 4.0, 20, 30))
clv = clv.cut(pattern((0, CLV_Y0 + 4, 0), (0, 1, 0), RS03['pcd'], RS03['n'], M4C, 10, 22.5)).cut(cyl(RS03['spigot'] / 2, (0, CLV_Y0 + 4, 0), (0, 1, 0), 10)).clean()
add('U1L-GR-CLV-01', 'Clavicle link (S32 RS03 output -> shoulder-pitch RS03)', 'Girdle + neck', 2, 'L/R mirror', '7075-T651', clv,
    ['Hub under the yoke shelf: boss D59.8 into the D70 bore, 6 x D4.5 on PCD 30.36 + 3 x D4 dowels (RS03 output)', 'Arm 24 x 12 at z -68..-56, passing under the shoulder-pitch RS03 (3 mm gap); root-to-shoulder 142.2 mm (sim clavicle 0.142 m)',
     'End plate R58 x 8 normal to y, outboard of the shoulder-pitch RS03: its output face 8 x D4.5 on PCD 98 + D70.05 spigot bore, output passes out to BR-SHR; RS03 body centred at the sim shoulder (y 236.985, z 0)'],
    [], '3-axis mill, 3 setups', 3.0, note='new (PR #72 girdle); D3: shoulder pitch now rides here', res=['A1', 'D3', 'S32'], new=True)

# ---------------- 4. lower shank (left leg modelled; right = mirror y) ----------------
ZM, YM = -245.0, 20.0
CY_IN, CY_OUT = YM - 87.0 / 2 + 2.5, YM + 87.0 / 2 - 2.5
RS04_YC = 94.1
PAD_T = (RS04_YC - RS04['L'] / 2) - (YM + 87.0 / 2)      # 2.6 mm: RS04 mounts direct on a pad on cheek B (R4)
# C9: clock the RS04 pattern to maximise the web to the X15 rear holes
def min_web(phase):
    best = 1e9
    for i in range(10):
        a = math.radians(phase) + 2 * math.pi * i / 10; p = (-53 * math.sin(a), -230 - 53 * math.cos(a))   # same angle convention as pattern() about +y
        for j in range(12):
            b_ = math.radians(15) + 2 * math.pi * j / 12; q = (-78.5 * math.sin(b_), ZM - 78.5 * math.cos(b_))
            best = min(best, math.hypot(p[0] - q[0], p[1] - q[1]) - M4C / 2 - M5C / 2)
        best = min(best, math.hypot(p[0], p[1] - ZM) - 11 - M4C / 2)
    return best
RS04_PH = max([x * 0.5 for x in range(72)], key=min_web); C9_WEB = min_web(RS04_PH); C9_WEB0 = min_web(0.0)
# basis(axis=y) gives u = y x x = -z, w = y x u -> pattern angle measured from -z toward... compute the same way as the cut below
def cheek(yc, side):
    s = U(box(-44.8, 44.8, yc - 2.5, yc + 2.5, -335, -170), cyl(83, (0, yc, ZM), (0, 1, 0), 5))
    for xx in (-18, 18):
        s = s.cut(cyl(M5C / 2, (xx, yc, -320), (0, 1, 0), 7))          # C3: cheek-to-taper-box ear bolts
    if side == 'out_face':
        s = s.cut(cyl(144.02 / 2, (0, yc, ZM), (0, 1, 0), 7)).cut(pattern((0, yc, ZM), (0, 1, 0), 154, 16, M5C, 7))
    else:
        s = U(s, ring((0, yc + 2.5 + PAD_T / 2, -230), (0, 1, 0), 120, 80, PAD_T))
        s = s.cut(cyl(11, (0, yc, ZM), (0, 1, 0), 7)).cut(pattern((0, yc, ZM), (0, 1, 0), 157, 12, M5C, 7, 15))
        s = s.cut(pattern((0, yc + 1.3, -230.0), (0, 1, 0), 106, 10, M4C, 12, RS04_PH))
    return s.clean()
chA = cheek(CY_IN, 'out_face'); chB = cheek(CY_OUT, 'rear')
add('U1L-SC-CHA-01', 'Shank motor cradle cheek A (X15 output-face side, inboard)', 'Lower shank', 2, 'L/R mirror', '7075-T651', chA,
    ['Cheek 5.0 thk; repo envelope 89.6 (x) x 165 (z) plus the R83 round motor land (C1 adopted: round land, minimum material that carries both bolt circles)',
     'Spigot bore D144 H7 (+0.04/0); 16 x D5.5 on PCD 154 (X15 catalog)', 'X15 output faces INBOARD, RS04 stays at the PR #65 position (C2 adopted)',
     '2 x D5.5 at x +-18, z -320 to the taper-box ear (C3 adopted: bolted)', 'Pocketing 40 % (P1): estimated mass, pattern after a stress check'],
    [], '3-axis mill from 6 mm plate (2 setups)', 2.5, note='cradle (2 cheeks + sockets) budget 0.37 kg per leg', res=['C1', 'C2', 'C3', 'P1'])
add('U1L-SC-CHB-01', 'Shank motor cradle cheek B (X15 rear side, outboard, carries the RS04 direct)', 'Lower shank', 2, 'L/R mirror', '7075-T651', chB,
    ['Cheek 5.0 thk, mid-plane y = +61; 12 x D5.5 on PCD 157 + D22 cable hole', f'Integral RS04 pad OD 120 / ID 80 x {PAD_T:.1f} on the outer face: the RS04 rear face bolts straight to the cheek (R4 adopted; the separate standoff ring U1L-SC-STO-01 is deleted, R1 n/a)',
     (f'RS04 10 x D4.5 on PCD 106 at z -230, clocked {RS04_PH:.1f} deg: min web to the X15 holes / cable hole {C9_WEB:.1f} mm (was {C9_WEB0:.1f} mm unclocked) (C9 adopted)' if RS04_PH else f'RS04 10 x D4.5 on PCD 106 at z -230, clocking kept at 0 deg: a 0-36 deg sweep found no better phase; min web to the X15 holes / cable hole {C9_WEB:.1f} mm, > 1.5 x hole dia (C9 adopted)'),
     'RS04 rear face mounts, output faces outboard (R2 adopted)', 'R83 land (C1); 2 x D5.5 taper-box ear bolts (C3); pocketing 40 % estimated (P1)'],
    [], '3-axis mill from 10 mm plate (2 setups)', 3.0, note='cradle budget 0.37 kg per leg + 0.08 kg standoff budget absorbed', res=['C1', 'C2', 'C3', 'C9', 'R1', 'R2', 'R4', 'P1'])
odS = TUBES['SH'][0]; boreS = odS + VEND_TOL + 2 * BONDLINE; doS = boreS + 2 * WALL; LsS = round(odS, 1); BT = 10.0
ymin, ymax = -40.6 - doS / 2, 40.6 + doS / 2
brg = box(-44.8, 44.8, ymin, ymax, -170, -170 + BT)
for yy in (-40.6, 40.6):
    brg = brg.fuse(cyl(doS / 2, (0, yy, -170 + BT + LsS / 2), (0, 0, 1), LsS))
    brg = brg.cut(cyl(boreS / 2, (0, yy, -170 + BT + LsS / 2 + 0.5), (0, 0, 1), LsS + 1))
brg = brg.cut(cyl(85, (0, (CY_IN + CY_OUT) / 2, ZM), (0, 1, 0), CY_OUT - CY_IN - 5)).clean()
add('U1L-SC-BRG-01', 'Shank cradle socket bridge (2 tube sockets)', 'Lower shank', 2, 'L/R mirror', '7075-T651', brg,
    [f'Tube sockets at y = +-40.6 (repo), bore D{boreS:.2f} +0.10/0; depth {LsS} = 1.0 x OD (B1)', f'Bridge spans both tubes y {ymin:.1f}..{ymax:.1f}, tubes not moved (C4 adopted)',
     'Bridge 10 thk (was 15 placeholder) with 25 % pocketing estimated (C5 adopted)', 'R85 motor relief kept, X15 not lowered, so PR #58 clearances stand (C6 adopted)'],
    [], '3-axis mill + turned sockets (or 5-axis one-piece)', 4.0, note='in cradle budget 0.37 kg', res=['B1', 'C4', 'C5', 'C6'])
def rect(z, dx, wy, cy):
    return cq.Wire.makePolygon([V(-dx / 2, cy - wy / 2, z), V(dx / 2, cy - wy / 2, z), V(dx / 2, cy + wy / 2, z), V(-dx / 2, cy + wy / 2, z)], close=True)
outer = cq.Solid.makeLoft([rect(-335, 76, 80, 18), rect(-430 + DZ_ANK, 56, 58, 0)], True)
inner = cq.Solid.makeLoft([rect(-335.5, 70, 74, 18.0316), rect(-429.5 + DZ_ANK, 50, 52, 0.0)], True)
tbx = outer.cut(inner)
eA = box(-30, 30, CY_IN + 2.5, CY_IN + 6.5, -335, -305); eB = box(-30, 30, CY_OUT - 6.5, CY_OUT - 2.5, -335, -305)
tbx = U(tbx, eA, eB, box(-36, 36, -37, 37, -430 + DZ_ANK, -424 + DZ_ANK).cut(box(-25, 25, -26, 26, -431 + DZ_ANK, -423 + DZ_ANK)))
for xx in (-18, 18):
    tbx = tbx.cut(cyl(2.1, (xx, CY_IN + 4.5, -320), (0, 1, 0), 6)).cut(cyl(2.1, (xx, CY_OUT - 4.5, -320), (0, 1, 0), 6))
tbx = tbx.cut(pattern((0, 0, -427 + DZ_ANK), (0, 0, 1), 85, 4, 4.2, 8, 45)).clean()
add('U1L-SC-TBX-01', 'Shank taper box (closed box, 3 mm wall, bolted ends)', 'Lower shank', 2, 'L/R mirror', '7075-T651', tbx,
    ['Top section 76.0 x 80.0 at z -335, centre y +18; bottom 56.0 x 58.0 at z -398.8 (T-800 ankle at z -416.9; was z -430 with the ankle at -448.1)', 'Wall 3.0 +-0.1 (repo min gauge; stress SF 7.26-9.70)',
     'One-piece from billet, machined from both open ends (C8 adopted: no weld, no split)', 'Top: 2 ears 4 thk inside the cheeks, 2 x M5 tapped (D4.2) each (C3 adopted: bolted)',
     'Bottom flange 72 x 74 x 6 with 4 x M5 tapped on PCD 85 at 45 deg to the yoke (C7 adopted: bolted)'],
    [], '5-axis mill from billet (deep thin wall)', 10.0, note='taper box + yoke budget 0.30 kg per leg', res=['C3', 'C7', 'C8'])
EAR, RE, BB = 10.0, 18.0, 24.0
yk = U(box(-36, 36, -37, 37, -436 + DZ_ANK, -430 + DZ_ANK), box(-28, 28, -29, -29 + EAR, ANK_Z - RE, -436 + DZ_ANK), box(-28, 28, 29 - EAR, 29, ANK_Z - RE, -436 + DZ_ANK),
       cyl(RE, (0, -29 + EAR / 2, ANK_Z), (0, 1, 0), EAR), cyl(RE, (0, 29 - EAR / 2, ANK_Z), (0, 1, 0), EAR))
yk = yk.cut(cyl(BB / 2, (0, 0, ANK_Z), (0, 1, 0), 70)).cut(pattern((0, 0, -433 + DZ_ANK), (0, 0, 1), 85, 4, M5C, 8, 45)).clean()
add('U1L-SC-YKE-01', 'Ankle pitch yoke (clevis)', 'Lower shank', 2, 'L/R mirror', '7075-T651', yk,
    ['Base 72 x 74 x 6 matching the taper-box flange, 4 x D5.5 on PCD 85 (C7)', 'Pitch axis z -416.9 (T-800 model knee -> ankle; was -448.1)', f'Ears {EAR} thk, R{RE} (Y1 adopted)',
     f'Bearing bore D{BB} H7 per ear for one 6901-2RS (12 x 24 x 6) each, 12 mm pitch shaft (Y2 adopted)'],
    [], '3-axis mill, 3 setups (or 5-axis)', 3.0, note='in taper box + yoke budget 0.30 kg', res=['Y1', 'Y2', 'C7'])

# ---------------- 5. ankle cranks, heel post, lug ----------------
def crank(L, hub_od, hub_id, t, w, boss, pcd, n, hd, recess=None):
    hub = cyl(hub_od / 2, (0, 0, 0), (0, 1, 0), t)
    arm = box(-L, 0, -t / 2, t / 2, -w / 2, w / 2)
    tip = cyl(boss / 2, (-L, 0, 0), (0, 1, 0), t)
    s = U(hub, arm, tip)
    if hub_id: s = s.cut(cyl(hub_id / 2, (0, 0, 0), (0, 1, 0), t + 2))
    s = s.cut(pattern((0, 0, 0), (0, 1, 0), pcd, n, hd, t + 2))
    s = s.cut(cyl(6.8 / 2, (-L, 0, 0), (0, 1, 0), t + 2))
    if recess: s = s.cut(cyl(recess / 2, (0, -t / 2 + 1.5, 0), (0, 1, 0), 3.0))
    return s.clean()
pc = crank(120, 124, 88, 12, 32, 26, 100, 12, M5C, recess=115.03)
pc = pc.cut(pattern((0, 0, 0), (0, 1, 0), 100, 2, 5.0, 14, 15)).clean()
add('U1L-AK-PCR-01', 'Ankle pitch crank, 120 mm', 'Ankle cranks + lugs', 2, 'L/R mirror', '7075-T651', pc,
    ['Crank 120.00 +-0.05 (repo, 1:1); arm 12 x 32 at the hub (repo; 465 N.m, SF 2.22)', 'Hub: X15 output 12 x D5.5 on PCD 100; pilot recess D115 H7 x 3 (H4); 2 x D5 H7 dowels on PCD 100 at 15 / 195 deg (H3)',
     'Hub ring OD 124 / ID 88 (K1 adopted); pin boss D26, M8x1.25 tapped (K2 adopted)', 'Crank plane y = -33 (X15 output inboard, C2); heel lug moved to y = -33, so the pitch rod runs straight (0 mm skew, was 58)'],
    [], '3-axis mill from plate, 2 setups', 2.5, budget=0.165, res=['C2', 'H3', 'H4', 'K1', 'K2'])
rc = crank(54, 50, 0, 10, 18, 20, RS04['out_pcd'], 9, M5C)
rc = rc.cut(pattern((0, 0, 0), (0, 1, 0), RS04['pin_pcd'], 3, 6.0, 12, 20))
add('U1L-AK-RCR-01', 'Ankle roll crank, 54 mm', 'Ankle cranks + lugs', 2, 'L/R mirror', '7075-T651', rc,
    ['Crank 54.00 +-0.05 (repo, 0.6:1); arm 10 x 18 (repo; 134 N.m, SF 2.03)', 'Hub: RS04 output 9 x D5.5 on PCD 36 (RS04 manual)',
     '3 x D6 H7 dowels on PCD 35.86 clocked 20 deg from the screws (K3 adopted; verify vs RS04 STEP, fabricator)', 'Hub OD 50, boss D20 (K1/K2 adopted)', 'Crank plane y ~140 (RS04 output outboard, R2/R3)'],
    [], '3-axis mill from plate', 1.5, budget=0.08, res=['K1', 'K2', 'K3', 'R3'])
PZ0, PT = -73.7 + 5.0, 6.0
HY = -33.0        # C2: heel lug moved inboard onto the crank plane
hp = U(box(-135, -105, HY - 5, HY + 5, PZ0 + PT, 25), box(-135, -20, HY - 15, HY + 15, PZ0 + PT, PZ0 + PT + 8), box(-105, -40, HY - 4, HY + 4, PZ0 + PT + 8, PZ0 + PT + 24))
hp = hp.cut(cyl(3.4, (-120, HY, 10), (0, 1, 0), 14))
for xx in (-45, -28):
    for dy in (-9, 9): hp = hp.cut(cyl(M5C / 2, (xx, HY + dy, PZ0 + PT + 4), (0, 0, 1), 10))
hp = hp.clean()
add('U1L-AK-HPT-01', 'Heel post (pitch-rod lug)', 'Ankle cranks + lugs', 2, 'L/R mirror', '7075-T651', hp,
    [f'Pin axis at (-120, {HY:.0f}, +10) foot frame: moved 58 inboard onto the pitch-crank plane (C2 adopted)', 'M8x1.25 tapped for the 10 x 12 shoulder screw (repo); tab 30 x 10 (K4 adopted)',
     'Cantilever kept behind the sim foot (x min -55.6), consistent with the Dec 12 heel tests that kept the current heel (FP3 adopted); arm 8 thk + 16 mm rib, 4 x D5.5 on the plate at x -45 / -28'],
    [], '3-axis mill, 2 setups', 1.8, budget=0.045, res=['C2', 'K4', 'FP3'])
LY = 125.0        # R3: lateral lug moved outboard toward the roll-crank plane
lg = U(box(-15, 15, LY - 5, LY + 5, PZ0 + PT, 25), box(-25, 25, 75, LY + 5, PZ0 + PT, PZ0 + PT + 8))
lg = lg.cut(cyl(3.4, (0, LY, 10), (1, 0, 0), 34))
for xx in (-15, 15): lg = lg.cut(cyl(M5C / 2, (xx, 86, PZ0 + PT + 4), (0, 0, 1), 10))
lg = lg.clean()
SKEW = math.degrees(math.atan2(140.3 - LY, 438.1 - 284.0))
add('U1L-AK-LUG-01', 'Lateral roll-rod lug bracket (outrigger)', 'Ankle cranks + lugs', 2, 'L/R mirror', '7075-T651', lg,
    [f'Pin axis at (0, +{LY:.0f}, +10) foot frame, along x: moved outboard from y 90 on an outrigger 27 past the foot edge (outboard side, so the leg-to-leg gap is unchanged) (R3 adopted)',
     f'Rod skew 15.3 mm over 154 mm = {SKEW:.1f} deg rod-end misalignment (was ~18 deg); check against the CW-M10 rating (fabricator)', 'Tab 30 x 10, base 50 x 55 x 8, 2 x D5.5 on the plate (K4 adopted)'],
    [], '3-axis mill', 1.3, res=['R3', 'K4'])
fp = box(T800['foot_x0'], T800['foot_x1'], -T800['foot_half_w'], T800['foot_half_w'], PZ0, PZ0 + PT)
for xx in (-14, 14):
    fp = fp.fuse(box(xx - 4, xx + 4, -18, 18, PZ0 + PT, 0)).fuse(cyl(18, (xx, 0, 0), (1, 0, 0), 8))
fp = fp.cut(cyl(12, (0, 0, 0), (1, 0, 0), 60))
TOES = [(146.9212, -48.1564), (126.1934, -18.4148), (109.2974, 5.6287), (92.4909, 29.7416), (75.6843, 53.7851)]   # T-800 L_toe1..5 body pos (was old sim toes)
for (tx, ty) in TOES:
    fp = fp.cut(pattern((tx - 45, ty, PZ0 + PT / 2), (0, 0, 1), RS05['rear_pcd'], 4, M3C, PT + 2, 45))
for (cx, cy) in [(-40, -53.5), (-40, 53.5), (132, -53.5), (132, 53.5)]:   # T-800: corner holes moved inboard/rearward to stay on the 123.1 mm wide, shorter plate (were +-82, 150)
    fp = fp.cut(cyl(M4C / 2, (cx, cy, PZ0 + PT / 2), (0, 0, 1), PT + 2))
for xx in (-45, -28):
    for dy in (-9, 9): fp = fp.cut(cyl(M5C / 2, (xx, HY + dy, PZ0 + PT / 2), (0, 0, 1), PT + 2))
for xx in (-15, 15): fp = fp.cut(cyl(M5C / 2, (xx, 86, PZ0 + PT / 2), (0, 0, 1), PT + 2))   # lateral lug bolts: y 86 is OUTSIDE the T-800 plate edge y 61.5 (fit flag, not moved)
fp = fp.clean()
add('U1L-FP-PLT-01', 'Foot plate with roll clevis', 'Foot', 2, 'L/R mirror', '7075-T651', fp,
    ['Envelope 226.3 (x -79.4..146.9) x 123.1 (T-800 rear-foot box; was 221.1 x 195.6)', 'Plate 6 thk (FP1 adopted) on a bought 5 mm CF sole, bonded (FP2 adopted)',
     'Roll clevis ears 8 thk at x = +-14, bore D24 H7 for one 6901-2RS per ear on a 12 mm roll pin (Y3 adopted); pitch and roll axes intersect at the ankle origin as in the sim (Y4 adopted)',
     'Toe RS05 x 5: rear face 4 x D3.4 on PCD 38.5 at 45 mm behind each sim toe hinge; load cells 4 x D4.5 at the corners (FP4 adopted)', 'Heel-post and lug-bracket holes; pocketing 25 % estimated (P1)'],
    [], 'Waterjet blank + 3-axis mill (or 5-axis for clevis)', 4.5, note='foot plate + CF sole + cross block budget 1.10 kg per foot', res=['FP1', 'FP2', 'FP4', 'Y3', 'Y4', 'P1'])
xb = box(-9.5, 9.5, -18, 18, -15, 15).cut(cyl(6, (0, 0, 0), (1, 0, 0), 30)).cut(cyl(6, (0, 0, 0), (0, 1, 0), 40)) if False else box(-9.5, 9.5, -18, 18, -15, 15).cut(cyl(6.01, (0, 0, 0), (1, 0, 0), 30))
xb = U(xb, cyl(6, (0, -24, 0), (0, 1, 0), 12), cyl(6, (0, 24, 0), (0, 1, 0), 12))
add('U1L-FP-XBK-01', 'Ankle cross block (pitch x roll)', 'Foot', 2, 'none', '7075-T651', xb,
    ['Pitch and roll axes intersect at the ankle origin (Y4 adopted)', '19 x 36 x 30 body; roll bore D12 H7 through x (Y3)', 'Integral D12 pitch stubs, 12 long each side, into the yoke 6901-2RS bearings (Y2 adopted)'],
    [], 'Turn-mill, 3 setups', 2.5, note='in foot budget 1.10 kg', res=['Y2', 'Y3', 'Y4'])

# ---------------- export ----------------
if __name__ != 'gen':
    os.makedirs(f'{OUT}/step', exist_ok=True); os.makedirs(f'{OUT}/stl', exist_ok=True)
for p in PARTS:
    s = p['shape']; vol = s.Volume(); m = vol * RHO[p['material']] / 1000.0
    bb = s.BoundingBox()
    pf = POCKET_PN.get(p['pn'], POCKET.get(p['family'], 0.0))
    p['mass_kg'] = round(m, 4); p['pocket_frac'] = pf; p['mass_est_kg'] = round(m * (1 - pf), 4)
    p['bbox'] = (round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1))
    p['files'] = [p['pn'] + ('-L' if 'mirror' in p['handing'] else '')] + ([p['pn'] + '-R'] if 'mirror' in p['handing'] else [])
    p['valid'] = s.isValid()
if __name__ != 'gen':
    rows = []
    for p in PARTS:
        s = p['shape']
        variants = [('', s)] + ([('-R', s.mirror('XZ'))] if 'mirror' in p['handing'] else [])
        for (suf, sh), nm in zip(variants, p['files']):
            sh.exportStep(f'{OUT}/step/{nm}.step'); sh.exportStl(f'{OUT}/stl/{nm}.stl', 0.1, 0.2)
        rows.append({k: p[k] for k in p if k != 'shape'})
    json.dump(dict(C9=dict(phase=RS04_PH, web=C9_WEB, web0=C9_WEB0), parts=rows), open(f'{OUT}/parts.json', 'w'), indent=1)
    print(len(PARTS), 'part designs,', sum(p['qty'] for p in PARTS), 'pieces')
    for p in PARTS: print(p['pn'], p['qty'], p['mass_kg'], p['mass_est_kg'], p['bbox'], 'valid' if p['valid'] else 'INVALID')
