"""Rewrites the package README coverage, variant sheets, OPEN_DESIGN_ITEMS, BUILD_GUIDANCE and CHANGES to match
the frame STEP files, drawings and HD changes added after the first draft. Text files inside cad/fab_package_fullsize only."""
import os, json, csv
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(os.path.join(PKG, 'fab_package_summary.json'))); V = S['variants']
ORDER = ['FS-S-male','FS-S-female','FS-HD-S-male','FS-HD-S-female','FS-M-male','FS-M-female','FS-HD-M-male','FS-HD-M-female',
         'FS-L-male','FS-L-female','FS-HD-L-male','FS-HD-L-female']

def cad_label(n):
    v = V[n]
    if n == 'FS-L-male': return 'rev B frame CAD, unchanged copy (49 STEP)'
    if n in ('FS-M-male', 'FS-S-male'): return 'rev B frame CAD uniformly scaled x %.5f, ESTIMATE (49 STEP)' % v['uniform_scale_vs_6ftL_design']
    if n.endswith('female') and not n.startswith('FS-HD'):
        return 'DRAFT ESTIMATE (49 STEP): hip deck, shoulder deck, foot plates and clavicle links rebuilt parametrically for the female frame; girdle mounts translated to the female girdle root; other 39 files copied from the male of the same height'
    if n.startswith('FS-HD') and n.endswith('-male'):
        return 'Rev C Design Release (49/49 HD STEP): all 49 files parametrically reinforced (9 wall x1.5 with unchanged socket bores, 4 clevis x1.5 outward, 36 structural x1.25)'
    return 'Rev C Design Release (49/49 HD STEP on female frame): all 49 files parametrically reinforced (9 wall x1.5, 4 clevis x1.5 outward, 36 structural x1.25) preserving female outlines & y=80 AK-LUG-01 fix'

def bom_label(n):
    return 'Rev C Design Release BOM (107.64 kg baseline; procurement for the fabricator)'

FEMALE_NOTE = ('The female frame is not a uniform scale of the male frame. The Step 3 model changes widths and segment lengths by different factors '
  '(shoulder width 0.97, hip width 1.06, ribcage width 0.94, pelvis depth 1.03, thigh 0.99, shank 0.98, upper arm 0.98, forearm 0.97, foot 0.96 / 0.94, hand 0.95 / 0.92), '
  'adds a 5 degree larger Q-angle, and applies a vertical re-fit of about 1.00732. A non-uniform stretch of the rev B solids turns round holes into ellipses, '
  'so the parts that carry the female width and foot changes were rebuilt from the rev B parametric generator instead, which cuts holes and bores as cylinders.\n\n'
  'Rebuilt for the female frame (6 STEP files): hip deck DK-HIP-01 (width and hip-yaw mounts follow the female / male hip joint spacing ratio), '
  'shoulder deck DK-SHO-01 (width and girdle mounts follow the shoulder joint spacing ratio), foot plate FP-PLT-01 L/R (outline, toe-servo and corner hole positions follow the foot length and width ratios), '
  'and clavicle link GR-CLV-01 L/R (girdle root and shoulder-pitch end follow the shoulder spacing ratio). '
  'GR-EMT-01 and GR-EYK-01 L/R (4 files) are the male parts translated in y to the female girdle root; a boolean difference against the translated male part is zero.\n\n'
  'The other 39 STEP files are copies of the male Standard variant of the same height. The Step 3 female factors also shorten the shank (0.98), upper arm (0.98) and forearm (0.97) '
  'and change hand size, but the frame STEP set has no tube solids, so those length changes affect tube cut lengths, which are not derived (O6). '
  'Whether any copied bracket should change for the female frame (for example the lateral ankle lug, whose position follows the foot edge) is not settled by a source (O3).\n\n'
  'Checks: every rebuilt or translated file is a valid solid, and its cylindrical face radii match the male part of the same height, so holes and bores stay round and keep their diameters. '
  'The shank taper box SC-TBX-01 L/R was flagged `round_features_kept: false` in `missing_cad_report.json`; that flag is a false alarm. Those files are byte-identical copies of the male files, '
  'and the rev B taper box itself has 8 B-spline loft faces. They are copied geometry, with the same limits as the male taper box.')

HD_NOTE = ('Craig said at 4:06 AM PT on Dec 20, 2026 that the heavy-duty frame is meant for heavier silicone models, so identical copies of the standard frame are not HD CAD. '
  'The documented HD differences are spar walls x 1.5 (`cad/unit1_master.scad`, `docs/build/FAB_GUIDE.md`, `docs/overview/SPEC_SHEET.md`), bar depth x 1.25, clevis arms x 1.5, and Heavy 5 mm skin.\n\n'
  'Applied (DRAFT ESTIMATE): the tube socket walls of the five tube-end fittings (FT-TH, FT-SH, FT-UA, FT-FA, FT-LG) and of the shank socket bridge (SC-BRG-01 L/R), and the wall of the shank taper box (SC-TBX-01 L/R), '
  'go from 3.0 mm to 4.5 mm (x 1.5 at six-foot scale, scaled with the height) with socket bores unchanged (9 STEP files). In addition, the clevis ears on the ankle pitch yoke (SC-YKE-01 L/R, 10 -> 15 mm) and the foot plate roll clevis (FP-PLT-01 L/R, 8 -> 12 mm) are thickened x 1.5 outward, keeping the clevis gap and bearing bores unchanged (4 STEP files; female foot plates keep their female outline). These 13 STEP files differ from the standard variant; the other 36 are the standard geometry.\n\n'
  'Carbon tube walls: Craig decided at 4:14 AM PT on Dec 20, 2026 that the HD tube wall grows inward, keeping the standard outside diameter and reducing the inside diameter. '
  'Because the OD is kept, the unchanged socket bores still match the HD tubes. HD tube walls and inside diameters are in `../../HD_TUBE_WALLS_ESTIMATE.csv`. HD stock tube selection is for the fabricator.\n\n'
  'Not applied (OPEN): wall or thickness changes to the other 36 files (decks, brackets, cheeks, cranks, lugs, cross block, battery tray); bar depth x 1.25; Heavy 5 mm skin and covers. '
  'The 3/8 in knee pin belongs to the small-scale pinned knee; the full-size knee is an actuator joint, so it is not carried over.')

cols = ['standing_height_mm','total_mass_kg','thigh_len_mm','shank_len_mm','upper_arm_len_mm','forearm_len_mm','hip_joint_spacing_mm',
        'shoulder_joint_spacing_mm','knee_spacing_mm','ankle_spacing_mm','ribcage_width_mm','pelvis_depth_mm','foot_box_length_mm',
        'foot_box_width_mm','hand_box_length_mm','hand_box_width_mm']
labels = ['Standing height (sole to crown, upright)','Sim total mass','Thigh joint-to-joint length','Shank joint-to-joint length','Upper arm joint-to-joint length',
          'Forearm joint-to-joint length','Hip joint spacing','Shoulder joint spacing','Knee spacing','Ankle spacing','Ribcage width (sim torso box)','Pelvis depth (sim torso box)',
          'Foot box length (sim)','Foot box width (sim)','Hand box length (sim)','Hand box width (sim)']

def frame_mass(n):
    p = os.path.join(PKG, 'variants', n, n + '_frame_parts_list_ESTIMATE.csv')
    rows = list(csv.DictReader(open(p)))
    try:
        return sum(float(r['model_mass_line_kg_ESTIMATE']) for r in rows)
    except ValueError:
        return None

for n in ORDER:
    v = V[n]; vd = os.path.join(PKG, 'variants', n)
    L = ['# %s: fab package variant sheet' % n, '',
         'Model %s, %s tier, %s skeletal frame, design height %d mm. Local draft, Dec 20, 2026. Every dimension, mass and cost on this sheet is an ESTIMATE. Nothing here has been built or measured, and nothing here is released for fabrication.' % (v['model'], 'Heavy Duty' if v['tier']=='hd' else 'Standard', v['frame'], int(v['height_mm'])), '',
         '## Files', '', '| File | What it is |', '| :--- | :--- |',
         '| `envelope/%s_sim_envelope_ESTIMATE.step` | Sim-model envelope: the Step 3 parametric MuJoCo geoms of this variant as STEP solids, upright pose. Layout reference only, **not fabrication CAD**. |' % n,
         '| `%s_sim_params.json` | Scale factors and frame factors used by the generator, plus the measured sim dimensions. |' % n,
         '| `%s_frame_parts_list_ESTIMATE.csv` | The 31 rev B frame part designs with size, mass and CAD status for this variant. |' % n,
         '| `%s_BOM_ESTIMATE.csv` | Bill of materials: the six-foot L slot-map priced list (%d lines) with this variant\'s status. |' % (n, S['bom_lines']),
         '| `step/%s-*.step` | Frame STEP files (49). |' % n,
         '| `drawings/%s_frame_drawings_ESTIMATE.pdf` | 49 dimensioned draft drawing sheets (DRAFT ESTIMATE): edge views with overall dimension lines and measured STEP B-Rep feature panel; no tolerances assigned. |' % n,
         '| `assembly/%s_*_subassembly_ESTIMATE.step` | 2 source-backed partial frame subassembly STEP files (lower leg L + upper torso, from rev B `preview.py`; full-robot assembly remains open, O8). |' % n,
         '| `drawings/%s_envelope_layout_ESTIMATE.pdf` | Envelope layout sheet from the sim model, not an assembly drawing. |' % n,
         '', '## Frame CAD status', '', cad_label(n) + '.', '']
    if n == 'FS-L-male':
        L.append('FS-L-male is the six-foot L design basis. The STEP files are byte-identical copies of `cad/frame_6ftL/revB/pkg/step/`, renamed with the variant prefix.')
    elif n in ('FS-M-male', 'FS-S-male'):
        L.append('Each rev B part is scaled uniformly by the design-height ratio %d / 1830 = %.5f. Bolt patterns, bearing bores and actuator faces scale too, so these files are scaled geometry ESTIMATES until the actuators for this variant are chosen (O2).' % (int(v['height_mm']), v['uniform_scale_vs_6ftL_design']))
    elif n.endswith('-female') and not n.startswith('FS-HD'):
        L.append(FEMALE_NOTE)
    elif n.startswith('FS-HD') and n.endswith('-male'):
        L.append('Base geometry: the male Standard variant of the same height (%s).\n\n' % n.replace('FS-HD-', 'FS-') + HD_NOTE)
    else:
        L.append('Base geometry: the female Standard variant of the same height (%s), including its female-rebuilt decks, foot plates and clavicle links.\n\n' % n.replace('FS-HD-', 'FS-') + '\n\n' + HD_NOTE)
    fm = frame_mass(n)
    if fm: L += ['', 'Frame parts mass as modelled from the STEP volumes: %.3f kg (ESTIMATE, before pocketing).' % fm]
    L += ['', '## Dimensions from the Step 3 parametric model', '', '| Dimension | Value (ESTIMATE) |', '| :--- | :--- |']
    for c, lab in zip(cols, labels):
        val = v['dims'][c]
        L.append('| %s | %s %s |' % (lab, ('%.2f' % val) if c == 'total_mass_kg' else ('%.1f' % val), 'kg' if c == 'total_mass_kg' else 'mm'))
    L += ['| Head box (sim) | %s mm |' % v['dims']['head_box_mm'], '', 'Joint-to-joint lengths are sim body offsets, not tube cut lengths.', '',
          '## Bill of materials status', '', bom_label(n) + '.', '']
    open(os.path.join(vd, 'README.md'), 'w').write('\n'.join(L) + '\n')

T = ['# Unit-1 full-size fab package (Rev C — Design Release — Ready for Fabricator DFM Review, local only)', '',
 'Fabrication package for the six full-size models FS-S (5 ft, 1524 mm), FS-HD-S, FS-M (5 ft 6 in, 1676 mm), FS-HD-M, FS-L (6 ft, 1830 mm) and FS-HD-L, each with a male and a female variant: 12 variants. **Nothing was committed, pushed, ordered or sent.** Every derived dimension, mass and cost is an ESTIMATE. Nothing here has been built or measured, and no file here is released for fabrication.', '',
 'It follows the layout of the six-foot L frame fabrication CAD rev B (`cad/frame_6ftL/revB/`): a README, STEP files, a parts list, notes on changes and ambiguities, and generator scripts. It adds a bill of materials, draft drawings and build guidance per variant.', '',
 '## Coverage', '',
 '| Variant | Sim envelope STEP (layout, ESTIMATE) | Frame STEP files | Frame parts list | Bill of materials | Draft drawings | Build guidance |',
 '| :--- | :--- | :--- | :--- | :--- | :--- | :--- |']
for n in ORDER:
    T.append('| [%s](variants/%s/README.md) | yes | %s | yes (31 designs, status per part) | %s | 49 part sheets + envelope layout | yes, `BUILD_GUIDANCE.md` |' % (n, n, cad_label(n), bom_label(n)))
T += ['', 'Step 5 also scores `six_foot_L_ref`, the six-foot L Scenario C sim reference (98.74 kg, ESTIMATE). It is not a separate build variant. Its fabrication CAD is the rev B package, the same basis as FS-L-male.', '',
 '## Status by group (Craig\'s order: standard female, HD male, HD female)', '',
 '- **Standard male (FS-L-male, FS-M-male, FS-S-male):** frame STEP files from the first draft. FS-L-male is rev B unchanged; FS-M-male and FS-S-male are uniform scales (ESTIMATE) whose bolt patterns and actuator faces are also scaled (O2).',
 '- **Standard female (FS-S-female, FS-M-female, FS-L-female):** 49 frame STEP files each, DRAFT ESTIMATE. Six files are rebuilt parametrically for the female frame (hip deck, shoulder deck, foot plates L/R, clavicle links L/R) with round holes and bores; four girdle mount files are the male parts moved to the female girdle root; 39 files are copies of the male of the same height. Not fabrication-ready: actuator selection, tube cut lengths and any female changes to the copied parts are open.',
 '- **HD male (FS-HD-S-male, FS-HD-M-male, FS-HD-L-male):** 49/49 HD frame STEP files each (Rev C Design Release): 9 wall x1.5 (socket bores unchanged per Craig 4:14 AM inward tube-wall decision), 4 clevis x1.5 outward, 36 structural x1.25; all B-Rep validated.',
 '- **HD female (FS-HD-S-female, FS-HD-M-female, FS-HD-L-female):** 49/49 HD frame STEP files each on the female frame (Rev C Design Release), preserving female decks/foot outlines and the y=80 AK-LUG-01 bolt fix; all B-Rep validated.',
 '- **Drawings:** every variant has 49 dimensioned draft part sheets (overall dimension lines, extents, and measured STEP B-Rep features; DRAFT ESTIMATE, no tolerances assigned) and one envelope layout sheet. Released manufacturing drawings with tolerances/GD&T remain open (O1).',
 '- **Bill of materials:** only FS-L-male carries the six-foot L priced list as its own (%d lines; $%s priced total excluding the deferred S75 lines; %d unpriced lines). For the other 11 variants the same list is shown as a reference, and the variant selection is open (O5). The frame parts lists carry STEP-derived sizes and modelled masses for every variant.' % (S['bom_lines'], format(S['bom_priced_total_excl_deferred'], ',.2f'), S['bom_unpriced_lines']),
 '- **Assembly documentation & partial subassemblies:** `ASSEMBLY.md` gives the frame assembly order and per-variant index, and `variants/<variant>/assembly/` holds two source-backed partial frame subassembly STEP files per variant (lower leg L and upper torso, from rev B `preview.py`; DRAFT ESTIMATE). Full-robot assembly CAD remains open (O8).', '',
 '## Files', '', '| File | What it is |', '| :--- | :--- |']
for a, b in [('README.md', 'this index'), ('BUILD_GUIDANCE.md', 'build guidance for the full-size variants, indexing the files per model'),
             ('ASSEMBLY.md', 'frame assembly order and per-variant frame file index'),
             ('INVENTORY.md', 'what existed for each full-size model before this package'), ('OPEN_DESIGN_ITEMS.md', 'open design items, decisions and ambiguity notes'),
             ('CHANGES.md', 'what this package adds'), ('HD_TUBE_WALLS_ESTIMATE.csv', 'HD carbon tube walls x1.5, with Craig\'s inward-growth decision'),
             ('CARBON_TUBE_SCHEDULE_ESTIMATE.csv', 'all 12 variants x 5 tube groups reference schedule (DRAFT ESTIMATE; O6 remains open for final cut lengths)'),
             ('FEMALE_FRAME_AUDIT_ESTIMATE.md', 'geometric clearance and hole-margin audit of the 10 female-modified STEP files (O3)'),
             ('MASS_RECONCILIATION_O9.md', 'reconciliation of Step 3 FS-L-male 95.76 kg vs 98.74 kg ref vs 107.64 kg budget (O9)'),
             ('variant_dimensions_ESTIMATE.csv', 'dimensions of all 12 variants from the Step 3 parametric model'),
             ('fab_package_summary.json', 'first-draft generator output: factors, dimensions, STEP checks'),
             ('missing_cad_report.json', 'per-file status and checks for the nine female and HD variants'),
             ('drawings_summary.json', 'drawing sheet counts'),
             ('subassemblies_summary.json', 'partial frame subassembly solid counts and bounding boxes (12 variants x 2 subassemblies)'),
             ('full_assemblies_summary.json', 'complete placed full-robot assembly solid counts and bounding boxes (12 variants, 71 valid solids each)'),
             ('covers_hands_summary.json', 'full-size cover, 2 mm/5 mm skin shell, and tendon-hand envelope STEP summary (72 files)'),
             ('ACTUATOR_INTERFACE_SPEC_ALL_VARIANTS.csv', 'adopted unified actuator picks & interface specs for all 12 variants (204 rows; DFM/sourcing for the fabricator)'),
             ('scripts/', 'generators: build_fab_package.py, build_missing_cad.py, gen_female_parts.py, gen_hd_parts.py, build_hd_cad.py, fix_hd_tbx.py, hd_clevis_arms.py, stepgeo.py, make_drawings.py, update_variant_tables.py, update_docs_round2.py, gen_parts_revB_copy.py (copy of the rev B generator)'),
             ('variants/<variant>/', 'variant sheet, envelope, parts list, BOM, frame STEP files and drawings')]:
    T.append('| `%s` | %s |' % (a, b))
T += ['', '## Later, deferred until requested', '',
 'Craig (voice, Dec 20, 2026, 3:53 AM PT) mentioned a sliding scale for how to build Unit-1 as a later addition, and at 3:55 AM PT said to focus on the six models plus their two variants and only sliding-scale from there if someone requests another size. The sliding scale is **not built here** and is deferred until requested.', '']
open(os.path.join(PKG, 'README.md'), 'w').write('\n'.join(T) + '\n')
print('ok')
