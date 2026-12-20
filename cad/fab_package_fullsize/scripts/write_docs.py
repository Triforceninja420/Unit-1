"""Writes the fab package README, per-variant README files, dimension table, inventory, open items and changes log
from fab_package_summary.json (produced by build_fab_package.py). Text files only."""
import os, json, csv
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(os.path.join(PKG, 'fab_package_summary.json')))
V = S['variants']
ORDER = ['FS-S-male','FS-S-female','FS-HD-S-male','FS-HD-S-female','FS-M-male','FS-M-female','FS-HD-M-male','FS-HD-M-female',
         'FS-L-male','FS-L-female','FS-HD-L-male','FS-HD-L-female']

def cad_label(n):
    v = V[n]
    if n == 'FS-L-male': return 'rev B frame CAD, unchanged copy (49 STEP)'
    if v['frame'] == 'male' and v['tier'] == 'standard': return 'rev B frame CAD uniformly scaled x %.5f, ESTIMATE (49 STEP)' % v['uniform_scale_vs_6ftL_design']
    return 'OPEN: no fabrication CAD'

def bom_label(n):
    return 'six-foot L priced list carried as-is' if n == 'FS-L-male' else 'six-foot L list shown as reference; variant selection OPEN'

# dimension table
cols = ['standing_height_mm','total_mass_kg','thigh_len_mm','shank_len_mm','upper_arm_len_mm','forearm_len_mm','hip_joint_spacing_mm',
        'shoulder_joint_spacing_mm','knee_spacing_mm','ankle_spacing_mm','ribcage_width_mm','pelvis_depth_mm','foot_box_length_mm',
        'foot_box_width_mm','hand_box_length_mm','hand_box_width_mm','head_box_mm']
with open(os.path.join(PKG, 'variant_dimensions_ESTIMATE.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['variant','model','tier','frame','uniform_scale_vs_6ftL_design'] + [c + ('' if c.endswith('ESTIMATE') else '_ESTIMATE') for c in cols] + ['source'])
    for n in ORDER:
        v = V[n]
        w.writerow([n, v['model'], v['tier'], v['frame'], v['uniform_scale_vs_6ftL_design']] + [v['dims'][c] for c in cols] +
                   ['sim/mujoco/fullsize_parametric.py build_xml, upright pose qpos0'])

def dim_table(n):
    d = V[n]['dims']
    rows = [('Standing height (sole to crown, upright)', '%.1f mm' % d['standing_height_mm']),
            ('Sim total mass', '%.2f kg' % d['total_mass_kg']),
            ('Thigh joint-to-joint length', '%.1f mm' % d['thigh_len_mm']),
            ('Shank joint-to-joint length', '%.1f mm' % d['shank_len_mm']),
            ('Upper arm joint-to-joint length', '%.1f mm' % d['upper_arm_len_mm']),
            ('Forearm joint-to-joint length', '%.1f mm' % d['forearm_len_mm']),
            ('Hip joint spacing', '%.1f mm' % d['hip_joint_spacing_mm']),
            ('Shoulder joint spacing', '%.1f mm' % d['shoulder_joint_spacing_mm']),
            ('Knee spacing', '%.1f mm' % d['knee_spacing_mm']),
            ('Ankle spacing', '%.1f mm' % d['ankle_spacing_mm']),
            ('Ribcage width (sim torso box)', '%.1f mm' % d['ribcage_width_mm']),
            ('Pelvis depth (sim torso box)', '%.1f mm' % d['pelvis_depth_mm']),
            ('Foot box length x width (sim)', '%.1f x %.1f mm' % (d['foot_box_length_mm'], d['foot_box_width_mm'])),
            ('Hand box length x width (sim)', '%.1f x %.1f mm' % (d['hand_box_length_mm'], d['hand_box_width_mm'])),
            ('Head box (sim)', d['head_box_mm'] + ' mm')]
    return '| Dimension | Value (ESTIMATE) |\n| :--- | :--- |\n' + '\n'.join('| %s | %s |' % r for r in rows)

for n in ORDER:
    v = V[n]; vd = os.path.join(PKG, 'variants', n)
    male_std = v['frame'] == 'male' and v['tier'] == 'standard'
    lines = ['# %s: fab package variant sheet' % n, '',
             'Model %s, %s tier, %s skeletal frame, design height %d mm. Generated locally on Dec 20, 2026. Every dimension, mass and cost on this sheet is an ESTIMATE from the simulation model or the six-foot L frame CAD rev B. Nothing here has been built or measured.' % (v['model'], 'Heavy Duty' if v['tier']=='hd' else 'Standard', v['frame'], int(v['height_mm'])), '',
             '## Files', '',
             '| File | What it is |', '| :--- | :--- |',
             '| `envelope/%s_sim_envelope_ESTIMATE.step` | Sim-model envelope: the Step 3 parametric MuJoCo geoms (boxes, cylinders, capsules) of this variant as STEP solids, upright pose. Layout reference only, **not fabrication CAD**. |' % n,
             '| `%s_sim_params.json` | Scale factors and frame factors used by the generator, plus the measured sim dimensions. |' % n,
             '| `%s_frame_parts_list_ESTIMATE.csv` | The 31 rev B frame part designs with this variant\'s status. |' % n,
             '| `%s_BOM_ESTIMATE.csv` | Bill of materials: the six-foot L slot-map priced list (%d lines) with this variant\'s status. |' % (n, S['bom_lines'])]
    if male_std:
        lines.append('| `step/%s-*.step` | Frame fabrication CAD: %s. |' % (n, cad_label(n)))
    lines += ['', '## Frame CAD status', '', cad_label(n) + '.', '']
    if n == 'FS-L-male':
        lines.append('FS-L-male is the six-foot L design basis. The STEP files are byte-identical copies of `cad/frame_6ftL/revB/pkg/step/`, renamed with the variant prefix. The rev B drawings, parts list PDF, STL meshes and preview are not in the repo; see `cad/frame_6ftL/revB/BINARIES_ON_DRIVE.md`.')
    elif male_std:
        lines.append('Each rev B part is scaled uniformly by the design-height ratio %d / 1830 = %.5f. Scaling keeps circles circular and solids valid: every exported file was re-read, and its volume ratio matched k^3 and its bounding box matched k within 1e-6. Limits: bolt patterns, bearing bores and actuator mounting faces scale too, so they only fit actuators that are also scaled. Which actuators this variant uses is an open design item, so these files are scaled geometry ESTIMATES, not released fabrication drawings. Uniform scaling also scales the six-foot L male proportions, which matches the male frame in the parametric model.' % (int(v['height_mm']), v['uniform_scale_vs_6ftL_design']))
    elif v['frame'] == 'female':
        lines.append('The female frame is not a uniform scale of the male frame. The Step 3 model changes widths and segment lengths by different factors (shoulder width 0.97, hip width 1.06, ribcage width 0.94, pelvis depth 1.03, thigh 0.99, shank 0.98, upper arm 0.98, forearm 0.97, foot 0.96 / 0.94, hand 0.95 / 0.92), adds a 5 degree larger Q-angle that draws the knees inward, and then applies a uniform vertical re-fit of about %.5f. A non-uniform stretch of the rev B solids turns round holes and bearing bores into ellipses (checked: cylinders become B-spline surfaces), so it would not be fabrication CAD. Female frame parts are an open design item. The envelope STEP and the dimension table below show the female proportions.' % v['sim_vertical_refit'])
    else:
        lines.append('The Heavy Duty tier keeps the Standard tier geometry at the same height and frame, with spar walls x 1.5, Heavy 5 mm skin and sim mass x %.4f (Step 3). The HD frame parts, tube stock and fittings have not been designed for full size, so HD fabrication CAD is an open design item. The envelope is the same as the Standard tier of the same height and frame, because the sim geometry is unchanged.' % v['hd_mass_k'])
    if v['frame'] == 'female' and v['tier'] == 'hd':
        lines.append('')
        lines.append('This variant is both Heavy Duty and female, so both gaps apply.')
    lines += ['', '## Dimensions from the Step 3 parametric model', '', dim_table(n), '',
              'Joint-to-joint lengths are sim body offsets, not tube cut lengths.', '',
              '## Bill of materials status', '', bom_label(n) + '.', '']
    open(os.path.join(vd, 'README.md'), 'w').write('\n'.join(lines) + '\n')

# top-level README
T = []
T.append('# Unit-1 full-size fab package (DRAFT, local only)')
T.append('')
T.append('Fabrication package for the six full-size models FS-S (5 ft, 1524 mm), FS-HD-S, FS-M (5 ft 6 in, 1676 mm), FS-HD-M, FS-L (6 ft, 1830 mm) and FS-HD-L, each with a male and a female variant: 12 variants. Added locally on Dec 20, 2026 for Craig\'s request for the whole fabrication package: CAD, bill of materials, parts lists and build guidance. **Nothing was committed, pushed, ordered or sent.** Every derived dimension, mass and cost is an ESTIMATE. Nothing here has been built or measured.')
T.append('')
T.append('It follows the layout of the six-foot L frame fabrication CAD rev B (`cad/frame_6ftL/revB/`): a README, STEP files, a parts list, notes on changes and ambiguities, and generator scripts. It adds a bill of materials and build guidance per variant.')
T.append('')
T.append('## Coverage')
T.append('')
T.append('| Variant | Sim envelope STEP (layout, ESTIMATE) | Frame fabrication CAD | Frame parts list | Bill of materials | Build guidance |')
T.append('| :--- | :--- | :--- | :--- | :--- | :--- |')
for n in ORDER:
    T.append('| [%s](variants/%s/README.md) | yes | %s | yes (31 designs, status per part) | %s | yes, `BUILD_GUIDANCE.md` |' % (n, n, cad_label(n), bom_label(n)))
T.append('')
T.append('Step 5 also scores `six_foot_L_ref`, the six-foot L Scenario C sim reference (98.74 kg, ESTIMATE). It is not a separate build variant. Its fabrication CAD is the rev B package, the same basis as FS-L-male.')
T.append('')
T.append('## What is complete and what is missing')
T.append('')
T.append('- **Complete for all 12 variants:** a sim-model envelope STEP (layout geometry, not fabrication CAD), a dimension sheet from the Step 3 parametric model, a frame parts list with a status per part, a bill of materials with a status per line, and build guidance.')
T.append('- **Frame fabrication CAD:** FS-L-male is the rev B geometry unchanged. FS-M-male and FS-S-male are uniform scales of rev B (ESTIMATE), with scaled bolt patterns and actuator faces (see open items). The 6 female variants and the 3 male Heavy Duty variants have **no fabrication CAD**. Those are open design items, not derived.')
T.append('- **Drawings:** there are no per-part PDF drawings for any variant in this package. The rev B drawing PDFs are not in the repo (`cad/frame_6ftL/revB/BINARIES_ON_DRIVE.md`), and no drawings were generated for the scaled variants.')
T.append('- **Bill of materials:** only FS-L-male carries the six-foot L priced list as its own (%d lines; $%s priced total excluding the deferred S75 lines, as recorded in the slot map; %d unpriced lines). For the other 11 variants the same list is shown as a reference, and the variant selection is open.' % (S['bom_lines'], format(S['bom_priced_total_excl_deferred'], ',.2f'), S['bom_unpriced_lines']))
T.append('')
T.append('## Files')
T.append('')
T.append('| File | What it is |')
T.append('| :--- | :--- |')
for a, b in [('README.md', 'this index'),
             ('BUILD_GUIDANCE.md', 'build guidance for the full-size variants, indexing the files per model'),
             ('INVENTORY.md', 'what existed for each full-size model before this package'),
             ('OPEN_DESIGN_ITEMS.md', 'open design items and ambiguity notes'),
             ('CHANGES.md', 'what this package adds'),
             ('variant_dimensions_ESTIMATE.csv', 'dimensions of all 12 variants from the Step 3 parametric model'),
             ('fab_package_summary.json', 'generator output: factors, dimensions, STEP checks'),
             ('scripts/build_fab_package.py', 'generates the STEP files, parts lists and BOMs (needs CadQuery and MuJoCo)'),
             ('scripts/write_docs.py', 'writes these text files from fab_package_summary.json'),
             ('variants/<variant>/', 'per-variant sheet, envelope, parts list, BOM, and frame STEP where derived')]:
    T.append('| `%s` | %s |' % (a, b))
T.append('')
T.append('## Later, deferred until requested')
T.append('')
T.append('Craig (voice, Dec 20, 2026, 3:53 AM PT) mentioned a sliding scale for how to build Unit-1 as a later addition, and at 3:55 AM PT said to focus on the six models plus their two variants and only sliding-scale from there if someone requests another size. The sliding scale is **not built here** and is deferred until requested.')
T.append('')
T.append('## Regenerate')
T.append('')
T.append('    taskset -c 7 nice -n 19 python cad/fab_package_fullsize/scripts/build_fab_package.py')
T.append('    python cad/fab_package_fullsize/scripts/write_docs.py')
T.append('')
T.append('The generator reads existing files only and writes only under `cad/fab_package_fullsize/`.')
open(os.path.join(PKG, 'README.md'), 'w').write('\n'.join(T) + '\n')
print('ok')
