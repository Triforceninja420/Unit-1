# ROADMAP_STEP3_PARAMETRIC_FULLSIZE.md — full-size parametric MuJoCo model and male / female skeletal-frame visual (Roadmap Step 3)

> **Dec 30, 2026 note:** the six-foot L Scenario C reference was reproportioned to the T-800 rig (95.6963 kg compiled, ESTIMATE; was 98.74 kg), and the parametric variants built from it were regenerated with those proportions. The 98.74 kg figure and the old segment lengths below describe the old Dec 12 scaled proportions. The controllers of the 12 variants have not been retuned on the new body yet (TODO).

Jaden, 2026-12-18. Roadmap Step 3: a continuously scaled parametric full-size sim model and the Step 3 side-by-side visual (visual #4 of 6). Every sim number here is an ESTIMATE; nothing has been built or measured. Generator: sim/mujoco/fullsize_parametric.py (model, checks, CLI) and sim/mujoco/fullsize_parametric_visual.py (visual). Both are read-only on every existing model: they load the repo six-foot L Scenario C model sim/mujoco/models/six_foot_L_scenarioC/clrfull_L/unit1_L.xml and write new XML only to a cache folder outside the repo. The 450-600 mm small-scale models are untouched.

## 1. Parametric architecture

- **Reference:** the six-foot L Scenario C MuJoCo model (98.74 kg, ESTIMATE), the verified kinematic and structural reference. Its sole-to-crown extent in the upright pose (all joints 0) is 1848.8 mm for the 1830 mm design height, so the uniform height scale is set from that measured extent and every variant reaches its target standing height.
- **Anchor and tiers:** anchored on FS-M (5 ft 6 in, 1676 mm); FS-S (5 ft, 1524 mm) is scaled down and FS-L (6 ft, 1830 mm design value) scaled up (docs/overview/FULLSIZE_SIZE_LADDER.md).
- **Two continuous bands:** Medium-Small 1524-1676 mm and Large-Medium 1676-1830 mm, sharing the FS-M anchor. Any target height in [1524, 1830] mm is accepted; heights outside are refused. Lengths scale linearly with height, masses with height^3 (same construction), inertias with mass x length^2, skin-sleeve tendon stiffness with length^3, and actuator torque ranges with height^4 (mass x lever; ESTIMATE sizing only).
- **Preserved from the reference:** joint names, axes, ranges and types, actuator definitions, the 18 skin-sleeve tendons, and the compliant sole pads. Self-collision follows the kung fu harness (ea87103): body collision geoms conaffinity 3 with the 2 mm Dragon Skin 10 pad solref 0.001907 s / 1.0, and 44 contact excludes (38 parent-child pairs + 6 adjacent socket pairs). The rolling-heel sole cylinder (r 0.442 m at FS-L, reaching up past the shank and thigh) stays floor-only, as in the reference where body geoms do not collide with each other; otherwise it creates false thigh / shank contacts.
- **Structural tiers:** Standard (FS-S, FS-M, FS-L) and Heavy Duty (FS-HD-S, FS-HD-M, FS-HD-L). The small-scale HD spec (docs/build/FAB_GUIDE.md section 1, docs/overview/SIZE_LADDER_PROPOSAL.md) makes HD the L size with spar walls x 1.5 (wall_k 1.5), the 3/8 in knee pin and Heavy 5 mm skin, at the same height, for the heavier-payload class. The full-size HD tiers carry this over: same geometry as the Standard tier at the same height, spar walls x 1.5, Heavy 5 mm skin, and **mass x 1.1174**, the mean small-scale HD / L skin-on mass ratio (L 8.81-10.51 kg, HD 9.84-11.75 kg; 1.1169 low, 1.1180 high). HD skin-sleeve stiffness scales with the 5 / 2 mm skin thickness.
- **Male and female whole-body skeletal frames:** the reference is the male frame. Female multipliers on the reference (ESTIMATE, from published adult anthropometric female / male ratios): shoulder joint width 0.97, hip joint width 1.06, ribcage width 0.94, pelvis depth 1.03, upper arm 0.98, forearm 0.97, thigh 0.99, shank 0.98, hand length / width 0.95 / 0.92, foot length / width 0.96 / 0.94; Q-angle 17 deg vs 12 deg (knees drawn inward by thigh length x tan 5 deg); elbow carrying angle 15 deg vs 10 deg (forearm line offset outward); whole-body mass 0.92, with segment shares pelvis 1.08, hip 1.06, thigh 1.03, shoulder 0.90, arm 0.90 (renormalised to the frame total). The published female biacromial ratio is about 0.95-0.96; 0.97 is used because narrower shoulders plus wider hips close the arm-leg gap at the approved 11 deg outward shoulder-roll start pose (0.92 / 1.07 gave forearm-thigh overlap of about 8-10 mm). After the frame change a uniform vertical re-fit (about 1.007 for the female frame) brings the standing height back to the target; joint axes, limits and angles are unchanged.

## 2. Verified MuJoCo checks (static mj_forward, ESTIMATE)

All 12 core variants (S / M / L x Standard / HD x male / female) plus mid-band samples 5 ft 3 in (1600 mm, Medium-Small) and 5 ft 9 in (1753 mm, Large-Medium), male and female: every model compiles with 0 errors and has no NaN (finite qpos, body positions, inertias and CoM). Joint signatures (names, types, axes, ranges) and actuator-to-joint mapping are identical to the reference for all 16 models. Standing height = sole-to-crown in the upright pose. Start pose = stance legs + 11 deg outward shoulder roll (L +11, R -11 deg). CoM height is measured above the floor in the start pose. Minimum clearance is over all non-excluded self-collision pairs; its minimum is the adjacent-toe gap (about 1.6-2.0 mm, as in the reference). Arm-leg clearance is the minimum forearm / hand to thigh / shank distance.

| Variant | Band | Target mm | Standing mm | Error mm | Mass kg | CoM mm (fraction of H) | Shoulder mm | Hip mm | Ribcage mm | Knee span mm | Pelvis depth mm | Self-contacts | Min clearance mm | Arm-leg clearance mm |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FS-S male | Medium-Small | 1524 | 1524.00 | -0.000 | 55.31 | 745.7 (0.492) | 390.7 | 288.1 | 288.1 | 288.1 | 235.1 | 0 | 1.68 | 17.28 |
| FS-S female | Medium-Small | 1524 | 1524.00 | +0.000 | 52.01 | 749.9 (0.495) | 381.8 | 307.6 | 272.8 | 243.2 | 243.9 | 0 | 1.59 | 3.07 |
| FS-HD-S male | Medium-Small | 1524 | 1524.00 | -0.000 | 61.80 | 745.7 (0.492) | 390.7 | 288.1 | 288.1 | 288.1 | 235.1 | 0 | 1.68 | 17.28 |
| FS-HD-S female | Medium-Small | 1524 | 1524.00 | +0.000 | 58.11 | 749.9 (0.495) | 381.8 | 307.6 | 272.8 | 243.2 | 243.9 | 0 | 1.59 | 3.07 |
| FS-M male | Medium-Small | 1676 | 1676.00 | +0.000 | 73.56 | 820.1 (0.492) | 429.7 | 316.9 | 316.9 | 316.9 | 258.5 | 0 | 1.85 | 19.01 |
| FS-M female | Medium-Small | 1676 | 1676.00 | -0.000 | 69.17 | 824.7 (0.495) | 419.8 | 338.3 | 300.0 | 267.4 | 268.2 | 0 | 1.75 | 3.37 |
| FS-HD-M male | Medium-Small | 1676 | 1676.00 | +0.000 | 82.20 | 820.1 (0.492) | 429.7 | 316.9 | 316.9 | 316.9 | 258.5 | 0 | 1.85 | 19.01 |
| FS-HD-M female | Medium-Small | 1676 | 1676.00 | -0.000 | 77.29 | 824.7 (0.495) | 419.8 | 338.3 | 300.0 | 267.4 | 268.2 | 0 | 1.75 | 3.37 |
| FS-L male | Large-Medium | 1830 | 1830.00 | -0.000 | 95.76 | 895.4 (0.492) | 469.2 | 346.0 | 346.0 | 346.0 | 282.3 | 0 | 2.02 | 20.75 |
| FS-L female | Large-Medium | 1830 | 1830.00 | +0.000 | 90.05 | 900.5 (0.495) | 458.4 | 369.4 | 327.6 | 292.0 | 292.9 | 0 | 1.91 | 3.68 |
| FS-HD-L male | Large-Medium | 1830 | 1830.00 | -0.000 | 107.00 | 895.4 (0.492) | 469.2 | 346.0 | 346.0 | 346.0 | 282.3 | 0 | 2.02 | 20.75 |
| FS-HD-L female | Large-Medium | 1830 | 1830.00 | +0.000 | 100.62 | 900.5 (0.495) | 458.4 | 369.4 | 327.6 | 292.0 | 292.9 | 0 | 1.91 | 3.68 |
| 1600 mm male | Medium-Small | 1600 | 1600.00 | +0.000 | 64.00 | 782.9 (0.492) | 410.2 | 302.5 | 302.5 | 302.5 | 246.8 | 0 | 1.76 | 18.15 |
| 1600 mm female | Medium-Small | 1600 | 1600.00 | +0.000 | 60.18 | 787.3 (0.495) | 400.8 | 323.0 | 286.4 | 255.3 | 256.0 | 0 | 1.67 | 3.22 |
| 1753 mm male | Large-Medium | 1753 | 1753.00 | -0.000 | 84.17 | 857.8 (0.492) | 449.4 | 331.4 | 331.4 | 331.4 | 270.4 | 0 | 1.93 | 19.88 |
| 1753 mm female | Large-Medium | 1753 | 1753.00 | +0.000 | 79.15 | 862.6 (0.495) | 439.1 | 353.9 | 313.8 | 279.7 | 280.5 | 0 | 1.83 | 3.53 |

Reading (ESTIMATE): standing height matches the target within 0.001 mm. FS-L male is 95.76 kg because the reference is scaled by 1830 / 1848.8 to make its sole-to-crown height equal the 1830 mm design height; the later 107.64 kg six-foot L budget (docs/overview/FULLSIZE_MASS_BUDGET.md section 23) is not in the repo model and is not used here. Masses scale with height^3 from FS-M, the anchor. The female frame is lighter, with wider hips, narrower ribcage and shoulders, and knees closer together. Its CoM is slightly higher as a fraction of height (0.495 vs 0.492) because its legs are relatively shorter. 0 self-collision contacts at the 11 deg start pose for every variant; female arm-leg clearance is smaller (3.1-3.7 mm) than male (17.3-20.8 mm).

## 3. Visual

| Visual | File | What it shows |
| :--- | :--- | :--- |
| Male / female skeletal frames at FS-S / FS-M / FS-L | docs/img/roadmap/fullsize_male_female_sml_comparison.png | Six MuJoCo orthographic front renders (FS-S male / female, FS-M male / female, FS-L male / female) side by side on a common floor and a 0-1900 mm height scale, upright pose with 11 deg outward shoulder roll, with standing height, Standard and HD mass, CoM height, shoulder / hip / ribcage / knee-span widths, arm-leg clearance and ESTIMATE labels. |

## 4. Regenerate (from sim/mujoco)

    python3 fullsize_parametric.py verify OUT.json
    python3 fullsize_parametric.py build 1600 standard female OUT.xml
    python3 fullsize_parametric.py visual ../../docs/img/roadmap/fullsize_male_female_sml_comparison.png

For the fabricator: HD wall stock, knee pins, Heavy skin and any payload rating for the full-size HD tiers; nothing here is a procurement or bench-test item.
