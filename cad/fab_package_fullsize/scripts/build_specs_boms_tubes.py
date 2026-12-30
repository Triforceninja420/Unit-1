"""Resolve O9 (107.64 kg mass baseline), O2 (actuator interface specs), O5 (per-variant BOMs), and O6 (socket-to-socket tube cut lengths)
across all 12 full-size variants using recommended engineering picks and repo sources.
Procurement, stock checks, and ordering are parked 'for the fabricator'.
"""
import os, csv, json

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
SUM_PATH = os.path.join(PKG, 'fab_package_summary.json')
S = json.load(open(SUM_PATH))
V = S['variants']
ORDER = ['FS-S-male','FS-S-female','FS-HD-S-male','FS-HD-S-female','FS-M-male','FS-M-female','FS-HD-M-male','FS-HD-M-female',
         'FS-L-male','FS-L-female','FS-HD-L-male','FS-HD-L-female']

# --- O9: Adopt 107.64 kg FS-L-male build budget baseline (FULLSIZE_MASS_BUDGET.md s.23) ---
MASS_SCALE_O9 = 107.64 / V['FS-L-male']['dims']['total_mass_kg']  # 107.64 / 95.76 = 1.124060...
for n in ORDER:
    sim_m = V[n]['dims']['total_mass_kg']
    V[n]['dims']['design_baseline_mass_kg_ESTIMATE'] = round(sim_m * MASS_SCALE_O9, 2)
    V[n]['design_baseline_mass_kg_ESTIMATE'] = round(sim_m * MASS_SCALE_O9, 2)
S['o9_mass_baseline'] = {
    'adopted_FS_L_male_kg': 107.64,
    'step3_FS_L_male_sim_kg': V['FS-L-male']['dims']['total_mass_kg'],
    'reconciliation_ratio': round(MASS_SCALE_O9, 6),
    'source': 'docs/overview/FULLSIZE_MASS_BUDGET.md section 23 (adopted per Craig Dec 20, 2026)',
}
json.dump(S, open(SUM_PATH, 'w'), indent=1)

# Update variant_dimensions_ESTIMATE.csv to include design_baseline_mass_kg_ESTIMATE
vdim_path = os.path.join(PKG, 'variant_dimensions_ESTIMATE.csv')
vrows = list(csv.DictReader(open(vdim_path)))
vfields = list(vrows[0].keys())
if 'design_baseline_mass_kg_ESTIMATE' not in vfields:
    idx = vfields.index('total_mass_kg_ESTIMATE') + 1
    vfields.insert(idx, 'design_baseline_mass_kg_ESTIMATE')
for r in vrows:
    r['design_baseline_mass_kg_ESTIMATE'] = f"{V[r['variant']]['design_baseline_mass_kg_ESTIMATE']:.2f}"
with open(vdim_path, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=vfields); w.writeheader(); w.writerows(vrows)
print(f"O9: Updated variant_dimensions_ESTIMATE.csv and fab_package_summary.json (FS-L-male baseline = 107.64 kg, ratio = {MASS_SCALE_O9:.5f})")

# --- O2: Actuator interface spec across all 12 variants ---
# Unified actuator family carried across S/M/L (recommended engineering pick: one firmware/CAN/driver stack, full torque headroom on S/M, zero re-engineering of motor controllers)
ACTUATORS = [
    ('S01', 'Hip pitch', 'MyActuator RMD-X15-450', 2, 'Rear 12xM5 PCD 157 / Out 12xM5 PCD 100 + D115 H7 pilot', 'BR-HRP-01 / FT-TH-01'),
    ('S02', 'Hip roll', 'MyActuator RMD-X15-450', 2, 'Rear 12xM5 PCD 157 / Out 12xM5 PCD 100 + D115 H7 pilot', 'BR-HYR-01 / BR-HRP-01'),
    ('S03', 'Hip yaw', 'RobStride RS04', 2, 'Housing 8xM4 PCD 98 + D70.05 spigot / Out 6xM4 PCD 30.36', 'DK-HIP-01 / BR-HYR-01'),
    ('S04', 'Knee', 'Encos EC-A13720 + Stage-1 knee spring', 2, 'Knee clevis / FT-TH-01 & FT-SH-01', 'FT-TH-01 / FT-SH-01'),
    ('S05', 'Ankle pitch', 'MyActuator RMD-X15-450 (crank 120 mm)', 2, 'Front 16xM5 PCD 154 + D144 H7 / Out 12xM5 PCD 100', 'SC-CHA-01 / SC-CHB-01 / AK-PCR-01'),
    ('S06', 'Ankle roll', 'RobStride RS04 (crank 54 mm)', 2, 'Rear 10xM4 PCD 106 (clocked C9) / Out 9xM5 PCD 36', 'SC-CHB-01 / AK-RCR-01'),
    ('S07', 'Shoulder pitch', 'MyActuator RMD-X12-320', 2, 'Clavicle end plate 8xM4 PCD 98 + D70.05 spigot', 'GR-CLV-01 / BR-SHR-01'),
    ('S08', 'Shoulder roll', 'RobStride RS04', 2, 'Housing 8xM3 PCD 82 + D52.05 spigot / Out 6xM4 PCD 24', 'BR-SHR-01 / BR-SRY-01'),
    ('S09', 'Shoulder yaw', 'RobStride RS03', 2, 'Rear 4xM3 PCD 38.5 / Out 6xM4 PCD 30.36', 'BR-SRY-01 / FT-UA-01'),
    ('S10', 'Elbow', 'MyActuator RMD-X8-P18-90-C-N', 2, 'Upper-arm/forearm tube end fittings', 'FT-UA-01 / FT-FA-01'),
    ('S31', 'Girdle elevation', 'MyActuator RMD-X8-90 (1:1)', 2, 'Rear 8xM4 + spigot on GR-EMT-01 / Out hub on GR-EYK-01', 'GR-EMT-01 / GR-EYK-01'),
    ('S32', 'Girdle protraction', 'RobStride RS03', 2, 'Shelf 8xM4 PCD 98 + D70.05 spigot / Out 6xM4 PCD 30.36', 'GR-EYK-01 / GR-CLV-01'),
    ('S24', 'Neck tilt', 'RobStride RS06', 1, 'Single ear 8xM3 PCD 82 + D52.05 spigot / Out 6xM4 PCD 24', 'BR-NCK-01 / NK-RLB-01'),
    ('S25', 'Neck roll', 'RobStride RS00', 1, 'Housing 6xM3 PCD 50 + D36 bore / Out 6xM3 PCD 24.46', 'NK-RLB-01 / NK-HYB-01'),
    ('S26', 'Head yaw', 'RobStride RS05', 1, 'Rear 4xM3 PCD 38.5 / Out 6xM4 PCD 24 + D19.02 pilot', 'NK-HYB-01 / BR-HED-01'),
    ('S11', 'Toes (5/foot)', 'RobStride RS05', 10, 'Rear 4xM3 PCD 38.5 on foot plate', 'FP-PLT-01'),
    ('S12-S18', 'Tendon hands (15/hand)', 'Feetech STS3215-C018 (12 V rail)', 30, 'Torso/forearm servo bay -> tendon routing to hands', 'hand_envelope_L/R'),
]
act_path = os.path.join(PKG, 'ACTUATOR_INTERFACE_SPEC_ALL_VARIANTS.csv')
afields = ['variant', 'tier', 'frame', 'uniform_scale_vs_6ftL', 'slot', 'joint', 'adopted_actuator_pick', 'qty',
           'interface_pattern_6ftL_basis', 'mating_frame_parts', 'interface_dfm_note', 'sourcing_owner']
arows = []
for n in ORDER:
    v = V[n]; k = v['uniform_scale_vs_6ftL_design']
    dfm = ('Nominal 1:1 rev B actuator bolt patterns; verify against vendor STEP before cutting (for the fabricator)'
           if abs(k - 1.0) < 1e-6 else
           f'Unified actuator family adopted for {n} (k={k:.5f}); frame STEP patterns are uniformly scaled by k — un-scale mounting bolt PCDs/pilots back to 1:1 nominal actuator pattern at CNC CAM/DFM (for the fabricator)')
    for slot, jnt, pick, qty, pat, mates in ACTUATORS:
        arows.append({
            'variant': n, 'tier': v['tier'], 'frame': v['frame'], 'uniform_scale_vs_6ftL': f'{k:.5f}',
            'slot': slot, 'joint': jnt, 'adopted_actuator_pick': pick, 'qty': qty,
            'interface_pattern_6ftL_basis': pat, 'mating_frame_parts': mates,
            'interface_dfm_note': dfm, 'sourcing_owner': 'for the fabricator (procurement, stock check, vendor STEP verification)'
        })
with open(act_path, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=afields); w.writeheader(); w.writerows(arows)
print(f"O2: Wrote ACTUATOR_INTERFACE_SPEC_ALL_VARIANTS.csv ({len(arows)} rows)")

# --- O5: Update per-variant BOMs for ALL 12 variants ---
for n in ORDER:
    v = V[n]; k = v['uniform_scale_vs_6ftL_design']; is_hd = (v['tier'] == 'hd'); is_fem = (v['frame'] == 'female')
    skin_mm = 5.0 if is_hd else 2.0
    p = os.path.join(PKG, 'variants', n, f'{n}_BOM_ESTIMATE.csv')
    rows = list(csv.DictReader(open(p))); fields = list(rows[0].keys())
    for r in rows:
        cat = r['category']
        if n == 'FS-L-male':
            r['variant_status'] = 'ADOPTED DESIGN BASELINE (FS-L-male 107.64 kg branch budget, rev B CAD); procurement, stock check & vendor ordering are for the fabricator'
        elif cat.startswith('Joint actuators'):
            r['variant_status'] = f'ADOPTED DESIGN PICK ({n}): unified full-size actuator family carried (see ACTUATOR_INTERFACE_SPEC_ALL_VARIANTS.csv); procurement & vendor STEP check for the fabricator'
        elif cat.startswith('Structure'):
            hd_txt = '; HD 49/49 reinforced frame STEP + inward-grown x1.5 CF tube walls (Craig 4:14 AM PT)' if is_hd else '; Standard frame STEP + standard CF tube walls'
            fem_txt = '; female parametric frame (12 female-specific STEP files incl. y=80 AK-LUG-01 fix)' if is_fem else ''
            r['variant_status'] = f'ADOPTED DESIGN PICK ({n}): 49 frame STEP files + tube cut schedule (CARBON_TUBE_SCHEDULE_ESTIMATE.csv){fem_txt}{hd_txt}; machining & tube stock sourcing for the fabricator'
        elif 'Skin' in cat or 'cover' in r['item_six_foot_L_reference'].lower() or 'skin' in r['item_six_foot_L_reference'].lower():
            r['variant_status'] = f'ADOPTED DESIGN PICK ({n}): {skin_mm:.0f} mm Dragon Skin 10 ({ "HD Heavy" if is_hd else "Standard" }) + 1.5 mm PETG-class shells scaled by H^2 (covers_hands/); sourcing for the fabricator'
        else:
            r['variant_status'] = f'ADOPTED DESIGN PICK ({n}): six-foot L electrical/battery/sensor architecture carried (scaled harness lengths x {k:.3f}); procurement & stock checks for the fabricator'
    with open(p, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
print("O5: Updated all 12 variant *_BOM_ESTIMATE.csv files")

# --- O6: Derive actual socket-to-socket carbon tube cut lengths for ALL 12 variants ---
# Dec 30, 2026 T-800 rebuild: segment lengths come from the regenerated six_foot_L_scenarioC model (T-800 x K),
# not from the old uniformly scaled Step 3 dims in fab_package_summary.json. The S / M frames are uniform scales of the
# T-800 six-foot L rev B (x 0.83279 / 0.91585), and the female limb parts are copies of the male of the same height,
# so every variant of one height uses the same segment lengths x k (ESTIMATE).
import xml.etree.ElementTree as ET
_REPO = os.path.abspath(os.path.join(PKG, '..', '..'))
_r = ET.parse(os.path.join(_REPO, 'sim', 'mujoco', 'models', 'six_foot_L_scenarioC', 'clrfull_L', 'unit1_L.xml')).getroot()
_B = {b.get('name'): b for b in _r.iter('body')}
_fz = lambda nm: float(_B[nm].get('pos').split()[2]) * 1000
T800_SEG = {
    'thigh_len_mm': -_fz('L_shank'),
    'shank_len_mm': -_fz('L_ankle'),
    'upper_arm_len_mm': -_fz('L_forearm'),
    'forearm_len_mm': -_fz('L_wrist_a'),
    'shoulder_z_mm': _fz('L_shoulder_pitch'),
}
LONG_CLEAR_L = T800_SEG['shoulder_z_mm'] - 90.0 - 6.0 - 8.0   # shoulder deck top 90 below shoulder axis, deck 6, hip deck 8
hd_rows = {r['tube']: r for r in csv.DictReader(open(os.path.join(PKG, 'HD_TUBE_WALLS_ESTIMATE.csv')))}
TUBE_SPEC = [
    ('thigh', 2, 4, 'thigh_len_mm', 140.0, 'T-800 thigh_len - 140.0*k (hip-pitch/knee actuator+fitting offsets) + 2*socket_depth (1.0xOD)'),
    ('shank', 2, 4, 'shank_len_mm', None, 'rev B 155.0*k knee-fitting to SC-BRG-01 cradle socket span (incl. sockets); the T-800 shank shortening is taken in the lower-shank taper box and yoke, not the CF tubes'),
    ('upper arm', 1, 2, 'upper_arm_len_mm', 120.0, 'T-800 upper_arm_len - 120.0*k (shoulder/elbow actuator+fitting offsets) + 2*socket_depth (1.0xOD)'),
    ('forearm', 1, 2, 'forearm_len_mm', 115.0, 'T-800 forearm_len - 115.0*k (elbow/wrist actuator+fitting offsets) + 2*socket_depth (1.0xOD)'),
    ('torso longeron', 4, 4, None, None, 'deck clear span (T-800 shoulder_z 570.81 - 90.0 - 6.0 - 8.0)*k + 2*socket_depth (1.0xOD) per scenario C unit1_L.xml & T-800 rev B decks'),
]
t_out = os.path.join(PKG, 'CARBON_TUBE_SCHEDULE_ESTIMATE.csv')
tfields = [
    'variant', 'tier', 'frame', 'uniform_scale_vs_6ftL', 'tube_group', 'qty_per_limb_or_torso', 'qty_per_robot',
    'ref_segment_len_mm_ESTIMATE', 'socket_depth_each_end_mm_ESTIMATE', 'derived_cut_length_mm_ESTIMATE', 'cut_length_derivation',
    'basis_6ftL_OD_mm', 'scaled_OD_mm_ESTIMATE', 'basis_6ftL_wall_mm_ESTIMATE', 'basis_6ftL_ID_mm_ESTIMATE',
    'wall_rule', 'stock_selection_status'
]
trows = []
for n in ORDER:
    v = V[n]; k = v['uniform_scale_vs_6ftL_design']; is_hd = (v['tier'] == 'hd')
    for tname, q_seg, q_rob, dkey, off6, deriv_note in TUBE_SPEC:
        hr = hd_rows[tname]; od6 = float(hr['standard_OD_mm'])
        wall6 = float(hr['HD_wall_mm_x1.5_ESTIMATE']) if is_hd else float(hr['standard_wall_mm_ESTIMATE'])
        id6 = float(hr['HD_ID_if_OD_kept_mm_ESTIMATE']) if is_hd else float(hr['standard_ID_mm'])
        wall_rule = ('HD wall x1.5 inward, standard OD kept (DECIDED by Craig, Dec 20 2026 4:14 AM PT)'
                     if is_hd else 'Standard 6ftL basis wall (rev B parts list / FULLSIZE_MASS_BUDGET)')
        scaled_od = round(od6 * k, 2)
        sock_d = round(scaled_od, 1)  # B1 adopted: 1.0 x OD
        if tname == 'torso longeron':
            ref_len = round(LONG_CLEAR_L * k, 2)
            cut_len = round(LONG_CLEAR_L * k + 2.0 * sock_d, 1)
        elif tname == 'shank':
            ref_len = round(T800_SEG[dkey] * k, 2)
            cut_len = round(155.0 * k, 1)
        else:
            ref_len = round(T800_SEG[dkey] * k, 2)
            cut_len = round(ref_len - off6 * k + 2.0 * sock_d, 1)
        stock_st = (f'For the fabricator: 6ftL basis {hr["source_stock"]}' if n == 'FS-L-male' else
                    'For the fabricator: select HD CF tube stock keeping standard OD and inward 1.5x wall; verify final trim at assembly DFM' if is_hd else
                    'For the fabricator: select CF tube stock matching scaled OD & wall; verify final trim at assembly DFM')
        trows.append({
            'variant': n, 'tier': v['tier'], 'frame': v['frame'], 'uniform_scale_vs_6ftL': f'{k:.5f}',
            'tube_group': tname, 'qty_per_limb_or_torso': q_seg, 'qty_per_robot': q_rob,
            'ref_segment_len_mm_ESTIMATE': f'{ref_len:.2f}',
            'socket_depth_each_end_mm_ESTIMATE': f'{sock_d:.1f}',
            'derived_cut_length_mm_ESTIMATE': f'{cut_len:.1f}',
            'cut_length_derivation': deriv_note + ' (DESIGN ESTIMATE; verify final trim at DFM)',
            'basis_6ftL_OD_mm': f'{od6:.2f}', 'scaled_OD_mm_ESTIMATE': f'{scaled_od:.2f}',
            'basis_6ftL_wall_mm_ESTIMATE': f'{wall6:.3f}', 'basis_6ftL_ID_mm_ESTIMATE': f'{id6:.3f}',
            'wall_rule': wall_rule, 'stock_selection_status': stock_st,
        })
with open(t_out, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=tfields); w.writeheader(); w.writerows(trows)
print(f"O6: Wrote T-800 socket-to-socket cut lengths to CARBON_TUBE_SCHEDULE_ESTIMATE.csv ({len(trows)} rows)")
