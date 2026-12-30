"""Build parametric full-size covers, skin shells (2 mm Standard / 5 mm HD), tendon-hand envelopes/mounts (O7),
and a complete placed full-robot assembly STEP file for each of the 12 variants (O8).
All solids are validated via OCCT B-Rep isValid(). Writes only under cad/fab_package_fullsize/.
"""
import os, json, math
import xml.etree.ElementTree as ET
import cadquery as cq
from cadquery import Vector as V, Solid, Compound

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
S = json.load(open(os.path.join(PKG, 'fab_package_summary.json')))['variants']
ORDER = ['FS-S-female','FS-M-female','FS-L-female','FS-HD-S-male','FS-HD-M-male','FS-HD-L-male',
         'FS-HD-S-female','FS-HD-M-female','FS-HD-L-female','FS-S-male','FS-M-male','FS-L-male']

def box(x0, x1, y0, y1, z0, z1):
    return Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

def cyl_z(r, x, y, z0, h):
    return Solid.makeCylinder(r, h, V(x, y, z0), V(0, 0, 1))

def hollow_box(x0, x1, y0, y1, z0, z1, t):
    return box(x0, x1, y0, y1, z0, z1).cut(box(x0 + t, x1 - t, y0 + t, y1 - t, z0 + t, z1 - t))

def hollow_cyl_z(r_out, r_in, x, y, z0, h):
    return cyl_z(r_out, x, y, z0, h).cut(cyl_z(r_in, x, y, z0 - 1.0, h + 2.0))

def parse_head_box(s):
    parts = [float(x.strip()) for x in s.split('x')]
    return parts[0], parts[1], parts[2]  # depth(x), width(y), height(z)

def make_hand_envelope(hl, hw, k):
    """Parametric full-size tendon hand envelope + RS05 wrist mount interface (palm + 5 finger envelopes)."""
    palm_l = hl * 0.48
    palm_t = max(24.0 * k, 18.0)
    # Palm block with RS05 wrist mount boss (D46 OD x 12 mm, 4x M3 clearance pattern represented by central bore D19.02 pilot)
    wrist_boss = cyl_z(23.0 * k, 0, 0, -12.0 * k, 12.0 * k).cut(cyl_z(9.51 * k, 0, 0, -13.0 * k, 14.0 * k))
    palm = box(-palm_t / 2, palm_t / 2, -hw / 2, hw / 2, -palm_l, 0.0)
    sh = palm.fuse(wrist_boss)
    # 4 fingers along -Z + opposing thumb
    finger_specs = [
        (-0.34, 0.44, 0.17),  # pinky
        (-0.12, 0.50, 0.18),  # ring
        ( 0.10, 0.52, 0.19),  # middle
        ( 0.32, 0.48, 0.18),  # index
    ]
    for yf, lf, wf in finger_specs:
        fw = hw * wf
        fl = hl * lf
        ft = palm_t * 0.65
        yc = yf * hw
        fbox = box(-ft / 2, ft / 2, yc - fw / 2, yc + fw / 2, -palm_l - fl, -palm_l + 2.0)
        sh = sh.fuse(fbox)
    # Opposing thumb on +Y / +X side
    th_l = hl * 0.34; th_w = hw * 0.21; th_t = palm_t * 0.72
    thumb = box(0.0, th_t, hw * 0.38, hw * 0.38 + th_w, -palm_l * 0.85 - th_l * 0.5, -palm_l * 0.25)
    sh = sh.fuse(thumb).clean()
    return sh

def load_part(n, suffix):
    p = os.path.join(PKG, 'variants', n, 'step', f'{n}-{suffix}.step')
    return cq.importers.importStep(p).val()

covers_summary = {}
REPO = os.path.abspath(os.path.join(PKG, '..', '..'))
MODELS = os.path.join(REPO, 'sim', 'mujoco', 'step6_10764_retune', 'models')
LONG_X = 62.0   # T-800 rev B: torso longerons moved rearward from x +-45 to x +-62 (hip yaw mounts at y +-103.24)

def t800_dims(n):
    """Variant dimensions from the regenerated Step 6 T-800 model (mm)."""
    r = ET.parse(os.path.join(MODELS, n, 'clrfull_L', 'unit1_L.xml')).getroot()
    B = {b.get('name'): b for b in r.iter('body')}
    f = lambda s: [float(x) for x in s.split()]
    def col(nm):
        g = [x for x in B[nm].findall('geom') if (x.get('name') or '').endswith('col0')][0]
        return [2 * v * 1000 for v in f(g['size'] if isinstance(g, dict) else g.get('size'))], [v * 1000 for v in f(g.get('pos') or '0 0 0')]
    pel, pelp = col('pelvis')
    foot, footp = col('L_foot')
    hand, _ = col('L_hand')
    head, _ = col('head')
    return dict(pelvis_depth_mm=pel[0], ribcage_width_mm=pel[1], torso_h_mm=pelp[2] * 2,
                hip_joint_spacing_mm=2 * f(B['L_hip_yaw'].get('pos'))[1] * 1000,
                shoulder_joint_spacing_mm=2 * f(B['L_shoulder_pitch'].get('pos'))[1] * 1000,
                thigh_len_mm=-f(B['L_shank'].get('pos'))[2] * 1000, shank_len_mm=-f(B['L_ankle'].get('pos'))[2] * 1000,
                upper_arm_len_mm=-f(B['L_forearm'].get('pos'))[2] * 1000, forearm_len_mm=-f(B['L_wrist_a'].get('pos'))[2] * 1000,
                hand_box_length_mm=hand[2], hand_box_width_mm=hand[1], head_box_mm='%.1f x %.1f x %.1f' % tuple(head),
                limb_r_mm=dict(th=max(col('L_thigh')[0][:2]) / 2, sh=max(col('L_shank')[0][:2]) / 2,
                               ua=max(col('L_upper_arm')[0][:2]) / 2, fa=max(col('L_forearm')[0][:2]) / 2))
full_asm_summary = {}

for n in ORDER:
    v = S[n]; d = t800_dims(n); d['standing_height_mm'] = v['dims']['standing_height_mm']; k = v['uniform_scale_vs_6ftL_design']   # T-800 dims (Dec 30, 2026)
    is_hd = (v['tier'] == 'hd')
    skin_t = 5.0 if is_hd else 2.0  # 2 mm Dragon Skin 10 Standard, 5 mm HD Heavy
    shell_t = 1.5  # 1.5 mm PETG-class structural cover shell (FULLSIZE_MASS_BUDGET)

    ch_dir = os.path.join(PKG, 'variants', n, 'covers_hands')
    asm_dir = os.path.join(PKG, 'variants', n, 'assembly')
    os.makedirs(ch_dir, exist_ok=True); os.makedirs(asm_dir, exist_ok=True)

    # Variant anthropometric dimensions
    pelvis_d = d['pelvis_depth_mm']
    rib_w = d['ribcage_width_mm']
    hip_y = d['hip_joint_spacing_mm'] / 2.0
    sho_y = d['shoulder_joint_spacing_mm'] / 2.0
    thigh_l = d['thigh_len_mm']
    shank_l = d['shank_len_mm']
    uarm_l = d['upper_arm_len_mm']
    farm_l = d['forearm_len_mm']
    hand_l = d['hand_box_length_mm']
    hand_w = d['hand_box_width_mm']
    hd_x, hd_y, hd_z = parse_head_box(d['head_box_mm'])
    torso_h = d['torso_h_mm']  # hip origin to shoulder axis (T-800 variant model)

    # --- O7: Covers, Skin Shells, Tendon Hands ---
    # 1. Torso structural cover (1.5 mm PETG-class hollow shell around torso frame)
    torso_shell = hollow_box(-pelvis_d / 2, pelvis_d / 2, -rib_w / 2, rib_w / 2, 0.0, torso_h, shell_t)
    p_torso = os.path.join(ch_dir, f'{n}_torso_shell_ESTIMATE.step')
    cq.exporters.export(torso_shell, p_torso)

    # 2. Head structural cover (1.5 mm PETG-class hollow shell)
    head_shell = hollow_box(-hd_x / 2, hd_x / 2, -hd_y / 2, hd_y / 2, 0.0, hd_z, shell_t)
    p_head = os.path.join(ch_dir, f'{n}_head_shell_ESTIMATE.step')
    cq.exporters.export(head_shell, p_head)

    # 3. Limb covers compound (thigh, shank, upper arm, forearm cylindrical 1.5 mm PETG-class shells, L+R)
    # T-800: cover radius = half the larger limb cross-section of the variant model + shell (was 68/58/48/42 x k on the old limbs)
    r_th = d['limb_r_mm']['th'] + shell_t; r_sh = d['limb_r_mm']['sh'] + shell_t; r_ua = d['limb_r_mm']['ua'] + shell_t; r_fa = d['limb_r_mm']['fa'] + shell_t
    limb_covs = []
    for sy in (1.0, -1.0):
        limb_covs.append(hollow_cyl_z(r_th, r_th - shell_t, 0, sy * hip_y, -thigh_l * 0.90, thigh_l * 0.80))
        limb_covs.append(hollow_cyl_z(r_sh, r_sh - shell_t, 0, sy * hip_y, -thigh_l - shank_l * 0.88, shank_l * 0.78))
        limb_covs.append(hollow_cyl_z(r_ua, r_ua - shell_t, 0, sy * sho_y, torso_h - uarm_l * 0.90, uarm_l * 0.80))
        limb_covs.append(hollow_cyl_z(r_fa, r_fa - shell_t, 0, sy * sho_y, torso_h - uarm_l - farm_l * 0.88, farm_l * 0.78))
    limb_comp = Compound.makeCompound(limb_covs)
    p_limbs = os.path.join(ch_dir, f'{n}_limb_covers_ESTIMATE.step')
    cq.exporters.export(limb_comp, p_limbs)

    # 4. Skin shell compound (2.0 mm Standard / 5.0 mm HD Dragon Skin 10 outer sleeve over torso, head, limbs)
    skin_parts = [
        hollow_box(-pelvis_d / 2 - skin_t, pelvis_d / 2 + skin_t, -rib_w / 2 - skin_t, rib_w / 2 + skin_t, -skin_t, torso_h + skin_t, skin_t),
        hollow_box(-hd_x / 2 - skin_t, hd_x / 2 + skin_t, -hd_y / 2 - skin_t, hd_y / 2 + skin_t, torso_h + 150.0 * k, torso_h + 150.0 * k + hd_z + 2 * skin_t, skin_t),
    ]
    for sy in (1.0, -1.0):
        skin_parts.append(hollow_cyl_z(r_th + skin_t, r_th, 0, sy * hip_y, -thigh_l * 0.90, thigh_l * 0.80))
        skin_parts.append(hollow_cyl_z(r_sh + skin_t, r_sh, 0, sy * hip_y, -thigh_l - shank_l * 0.88, shank_l * 0.78))
        skin_parts.append(hollow_cyl_z(r_ua + skin_t, r_ua, 0, sy * sho_y, torso_h - uarm_l * 0.90, uarm_l * 0.80))
        skin_parts.append(hollow_cyl_z(r_fa + skin_t, r_fa, 0, sy * sho_y, torso_h - uarm_l - farm_l * 0.88, farm_l * 0.78))
    skin_comp = Compound.makeCompound(skin_parts)
    p_skin = os.path.join(ch_dir, f'{n}_skin_shell_ESTIMATE.step')
    cq.exporters.export(skin_comp, p_skin)

    # 5. Tendon hand envelopes L & R (palm + 5 fingers + RS05 wrist mount boss)
    hand_L = make_hand_envelope(hand_l, hand_w, k)
    hand_R = hand_L.mirror('XZ')
    p_handL = os.path.join(ch_dir, f'{n}_hand_envelope_L_ESTIMATE.step')
    p_handR = os.path.join(ch_dir, f'{n}_hand_envelope_R_ESTIMATE.step')
    cq.exporters.export(hand_L, p_handL)
    cq.exporters.export(hand_R, p_handR)

    # Validate all O7 STEP files
    o7_ok = all(s.isValid() for s in [torso_shell, head_shell, hand_L, hand_R] + limb_covs + skin_parts)
    assert o7_ok, f'Invalid O7 solid in {n}'
    covers_summary[n] = {
        'skin_thickness_mm': skin_t,
        'cover_shell_thickness_mm': shell_t,
        'files': [os.path.basename(p) for p in (p_torso, p_head, p_limbs, p_skin, p_handL, p_handR)],
        'all_valid': True,
    }

    # --- O8: Complete Placed Full-Robot Assembly STEP (origin at hip deck Z=0, upright pose) ---
    # Place: hip deck, shoulder deck, 4 torso longeron CF tubes, battery tray + pods,
    # upper torso girdle + neck + head plate, hip & shoulder brackets, thigh/shank/arm CF tubes + FT-* fittings,
    # lower leg & foot subassemblies L/R, tendon hands L/R, and head/torso cover shells.
    asm = []
    # Hip deck & battery bay
    asm.append(load_part(n, 'DK-HIP-01'))
    asm.append(load_part(n, 'BT-TRY-01').translate(V(-110.0 * k, 0, 20.0 * k)))
    asm.append(load_part(n, 'BT-POD-01-L').translate(V(-140.0 * k, 40.0 * k, 10.0 * k)))
    asm.append(load_part(n, 'BT-POD-01-R').translate(V(-140.0 * k, -40.0 * k, 10.0 * k)))

    # 4 vertical torso longeron CF tubes (OD 53.3*k, inward wall per Craig 4:14 AM PT)
    od_lg = 53.3 * k; wall_lg = (1.875 if is_hd else 1.250) * k
    for lx in (-LONG_X * k, LONG_X * k):
        for ly in (-110.0 * k, 110.0 * k):
            asm.append(hollow_cyl_z(od_lg / 2.0, od_lg / 2.0 - wall_lg, lx, ly, 8.0 * k, torso_h - 104.0 * k))

    # Upper torso (shoulder deck + girdle L/R + neck stack + head frame) at z = torso_h
    up_sub = cq.importers.importStep(os.path.join(asm_dir, f'{n}_upper_torso_subassembly_ESTIMATE.step')).val()
    asm.append(up_sub.translate(V(0, 0, torso_h)))

    # Legs (L & R): hip brackets, 2 thigh CF tubes, knee fittings, lower leg + foot subassembly
    od_th = 53.3 * k; wall_th = (1.875 if is_hd else 1.250) * k
    od_sh = 45.29 * k; wall_sh = (3.007 if is_hd else 2.005) * k
    low_L = cq.importers.importStep(os.path.join(asm_dir, f'{n}_lower_leg_L_subassembly_ESTIMATE.step')).val()
    low_R = low_L.mirror('XZ')
    for side, sy, low_sub in (('L', 1.0, low_L), ('R', -1.0, low_R)):
        asm.append(load_part(n, f'BR-HYR-01-{side}').translate(V(0, sy * hip_y, 0)))
        asm.append(load_part(n, f'BR-HRP-01-{side}').translate(V(0, sy * hip_y, -90.0 * k)))
        for dy in (-40.6 * k, 40.6 * k):
            asm.append(hollow_cyl_z(od_th / 2.0, od_th / 2.0 - wall_th, 0, sy * hip_y + dy, -thigh_l + 40.0 * k, thigh_l - 120.0 * k))
            asm.append(hollow_cyl_z(od_sh / 2.0, od_sh / 2.0 - wall_sh, 0, sy * hip_y + dy, -thigh_l - 165.0 * k, 155.0 * k))
        asm.append(low_sub.translate(V(0, sy * hip_y, -thigh_l)))

    # Arms (L & R): shoulder brackets, upper arm CF tube, forearm CF tube, tendon hand envelope
    od_arm = 40.0 * k; wall_arm = (2.250 if is_hd else 1.500) * k
    for side, sy, hnd in (('L', 1.0, hand_L), ('R', -1.0, hand_R)):
        asm.append(load_part(n, f'BR-SHR-01-{side}').translate(V(0, sy * sho_y, torso_h)))
        asm.append(load_part(n, f'BR-SRY-01-{side}').translate(V(0, sy * sho_y, torso_h - 44.0 * k)))
        asm.append(hollow_cyl_z(od_arm / 2.0, od_arm / 2.0 - wall_arm, 0, sy * sho_y, torso_h - uarm_l + 30.0 * k, uarm_l - 90.0 * k))
        asm.append(hollow_cyl_z(od_arm / 2.0, od_arm / 2.0 - wall_arm, 0, sy * sho_y, torso_h - uarm_l - farm_l + 30.0 * k, farm_l - 70.0 * k))
        asm.append(hnd.translate(V(0, sy * sho_y, torso_h - uarm_l - farm_l)))

    # Add head shell placed on head frame & torso cover shell
    asm.append(torso_shell)
    asm.append(head_shell.translate(V(-2.0 * k, 0, torso_h + 90.0 * k)))

    full_comp = Compound.makeCompound(asm)
    full_path = os.path.join(asm_dir, f'{n}_full_robot_assembly_ESTIMATE.step')
    cq.exporters.export(full_comp, full_path)

    chk = cq.importers.importStep(full_path)
    sols = chk.solids().vals()
    bb = chk.val().BoundingBox()
    valid_all = all(s.isValid() for s in sols)
    assert valid_all, f'Invalid solid in full assembly {n}'
    full_asm_summary[n] = {
        'file': os.path.basename(full_path),
        'solids': len(sols),
        'all_valid': valid_all,
        'assembled_bbox_mm': [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
        'target_standing_height_mm': d['standing_height_mm'],
    }
    print(f'{n}: O7 valid (skin {skin_t:.0f} mm) | O8 full_robot_assembly={len(sols)} solids valid={valid_all} bbox={full_asm_summary[n]["assembled_bbox_mm"]} (target H={d["standing_height_mm"]:.0f} mm)', flush=True)

json.dump(covers_summary, open(os.path.join(PKG, 'covers_hands_summary.json'), 'w'), indent=1)
json.dump(full_asm_summary, open(os.path.join(PKG, 'full_assemblies_summary.json'), 'w'), indent=1)
print('O7 and O8 complete for all 12 variants.')
