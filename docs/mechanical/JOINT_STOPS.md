# JOINT_STOPS.md — real hard and soft stops for the joints that used human stand-in ranges

Written 2026-12-09 (Craig-approved follow-up, 11:28 PM PT; scope widened to every size at 11:46 PM PT). **Updated 2026-12-10 for the 6S core-set bay heights in `cad/pelvis_bay.scad` (Craig 3:27 AM PT, section 2a item 3 and open question 2) and for Craig's joint-stop decisions of 12:15 AM PT (section 2a) and the applied AK45-10 knee block (`cad/ak45_knee_lib.scad`, on main since 3de78cb).** **Status: design and estimate only. Nothing here is measured.** Generator: `sim/joint_stops.py` (numbers, per-size JSON `docs/mechanical/joint_stops/joint_stops_S.json` … `docs/mechanical/joint_stops/joint_stops_HD.json`, the generated block in section 3); CAD: `cad/joint_stops.scad` with its generated table `cad/joint_stops_data.scad`; renders generated from `cad/joint_stops.scad` (section 4); bench tests B33–B36 in `docs/BENCH_PROCEDURES.md`; design choices in `docs/DECISIONS.md` (2026-12-09, joint stops).

## 1. Scope

| Joint group | Joints | In this document |
| :--- | :--- | :--- |
| Hips | pitch, roll, yaw | yes |
| Shoulders | pitch, roll, yaw | yes |
| Elbow, forearm | elbow, forearm roll | yes |
| Wrist | flex, deviation | yes |
| Neck | neck tilt, head yaw | yes |
| Ankle | pitch, roll | **no**: owned by the ankle CAD job, which has landed its drawing (`docs/mechanical/ANKLE_JOINT.md` section 3, all six sizes). Referenced only, not set here: bumper contact at **30° up / 50° down** (pitch; 30° is Craig's 6:31 AM PT call A3 on 2026-12-10, was 20°) and **35° inversion / 15° eversion** (roll); rigid stops 34.34 / 54.34° and 39.47 / 17.77°; firmware soft limits 28 / 48° and 33 / 13° (`firmware/include/joint_limits.h` `ANKLE_PITCH_SOFT_DEG` / `ANKLE_ROLL_SOFT_DEG`). The 2.5 : 1 stage on the pitch servo is Craig's call A1 for all six sizes (6:31 AM PT), not yet drawn into the joint (`docs/mechanical/ANKLE_JOINT.md` section 14). |
| Knee | flexion 0–135° firmware, −5° / 140° hard (`cad/ak45_knee.scad`, `docs/mechanical/AK45_KNEE_BLOCK.md`) | **no**: owned by the AK45-10 knee job. The knee **block** is used here as an obstacle (hip pitch, hip roll vs the other leg, hip yaw) |
| Toes, fingers, thumb | MTP, MCP / PIP / DIP, CMC / MCP / IP, opposition | no: already stopped in `cad/toe_joint.scad`, `cad/finger_joint.scad`, `firmware/include/hand_config.h` |

Sizes: S (s 1.00), HD-S (1.075), M (1.15, the reference size), HD-M (1.225), L (1.30), HD (1.30, wall_k 1.5). HD-S and HD-M are not yet in `sim/variants.py` or `cad/pelvis_bay.scad`, so `sim/joint_stops.py` carries their s, H, wall_k and pelvis core-set height (HD-S 123.1 mm with the 6S1P pack, `docs/electrical/POWER_6S.md`; HD-M 145.0 mm, the 6S2P core set of `bom/pelvis_packaging.py` `core6()`; 131.5 mm in `docs/overview/SIZE_LADDER_PROPOSAL.md` section 10 before the 6S2P pack).

## 2. Method

**Sweep.** Each joint is swept alone in its plane of motion, the other joints at zero, in 0.25° steps (the point-sampled signed-distance method of `sim/unit1_sim.py`). Two clearances are checked at every angle:
- bare frame: at least 0.5 mm between parts (`docs/overview/DIMENSION_SHEET.md` section 4a, the locked bare-frame rule);
- skin-on: the two skins (3 mm Standard, Craig-approved; 5 mm Heavy at HD, HD-S and HD-M, `sim/variants.py`) may touch and compress to half their thickness (Dragon Skin 10, Shore 10A). **Jade's call for Craig's review**; a no-touch rule would give smaller ranges at the skin-limited joints.

**Stop rule (Jade's call for Craig's review).**
- soft limit (firmware) = the smallest of: the AAOS target, the skin-on contact angle, the bare-frame contact angle minus 5°; rounded down to 0.5°;
- bumper (first pad contact) = soft + 2°;
- hard stop (rigid) = soft + 5°: the 5° buffer the repo already uses (`ANGLE_BUFFER_DEG` in `sim/unit1_sim.py`). By construction the hard stop is never past the bare-frame contact angle.

**What sets a hard stop and what does not.** A hard stop covers the joint's own range and any clash with its parent that happens whatever the other joints do. Clashes that depend on another joint's angle (leg against leg, arm against torso when the shoulder pitch changes) are **firmware coupled limits** (section 3.2), not hard stops: a hard stop at the coupled value would forbid useful poses (for example crossing the arm in front of the chest).

**Layout (what is drawn and what is assumed).** Drawn and used: the femur bar (`cad/unit1_master.scad`, same section in `cad/ak45_knee_lib.scad`), the AK45-10 knee block (cup, yoke, tube; `cad/ak45_knee_lib.scad` formulas), the knee-assist anchor (`cad/knee_assist.scad`), the pelvis bay shell (`cad/pelvis_bay.scad`), the palm and forefoot sizes. Not drawn, taken from the sim layout (`sim/mujoco/build_model.py`: `cad/dock.scad` body ratios) and labelled ESTIMATE in each JSON (`layout_notes`):
- hip pitch axis 23.6 mm below the pelvis bay's outer floor (MX-64 half width 20.1 + 3 mm pocket wall + 0.5 mm): the least that clears the hip pitch servo case; **Jade's call**. The hip-to-pelvis interface is not drawn, and the committed stacked hip blocks and the pelvis bay claim the same space above the hip plane; the bay is used as the obstacle because it is the larger envelope;
- the AK45-10 knee block replaces the XH540 that stood 26 mm proud of the femur's back face: in the hip-pitch plane the cup is a circle of radius 26.75 + 3.4 s k mm (block depth 60.30 / 64.47 / 61.32 / 66.00 / 62.34 / 66.76 mm at S / HD-S / M / HD-M / L / HD) on the knee axis, the yoke's stop bridge is taken as a full circle of its outer radius (conservative), plus the extension lug; in plan the block runs from the medial cheek to the tube end, 73.20 / 84.35 / 80.65 / 86.15 / 81.85 / 87.05 mm, with the hip-yaw axis on the femur bar centre (ESTIMATE). The knee-assist anchor (11 mm proud, 44 mm long, ends 14 mm above the knee) is kept on the front face as an envelope (position ESTIMATE);
- tibia, upper arm and forearm are the 31 s × 22 s bar of the sim, pivot 10 s from the bar end as at the knee; the elbow STS3215 is proud on the upper arm's posterior face (**Jade's call**, so elbow flexion keeps its range);
- shoulder joint at z = 0.288 H, y = 0.259 H / 2 **plus the outward move of section 2a**; upper-arm bar from 10 s below the roll axis; head box 0.11 H × 0.086 H from the neck-tilt axis 25 mm above the shoulder line **plus the neck rise of section 2a** (all sim ESTIMATES).

**Findings of the first pass (2026-12-09), now answered by Craig (section 2a).** (1) The hanging upper arm overlapped the bay side by 2.2–3.3 mm. (2) Hip flexion stopped at 91–102.5° (thigh front face against the **pelvis bay**'s front-bottom edge, `cad/pelvis_bay.scad`). (3) The same **pelvis bay** (the electronics core set, standing on the hip plane) rises above the shoulder line at S (+46.3 mm), HD-S (+10.6) and M (+19.0), so the head met it at 0 / 20.75 / 6.25° of neck flexion; at HD-M, L and HD the head met the shoulder line at 41.5 / 43 / 38.5°. All three limits come from the pelvis bay; there is no other bay in the torso model. (4) Elbow 150° needs the long forearm tongue (56.75–76.5 mm setback skin-on).

## 2a. Craig's decisions of 2026-12-10, 12:15 AM PT, as applied

1. **Shoulder pivot moved out** until the hanging upper arm clears the bay side with both skins on and 1.0 mm of air between them (bare gap = 2 × skin + 1.0 mm: 7.0 mm with the 3 mm skin, 11.0 mm with the 5 mm Heavy skin; the 1.0 mm is **Jade's call for Craig's review**). The torso shell keeps its 0.259 H width; the shoulder blocks sit further out on their mounts.
2. **Hip relief** on the pelvis bay's front-bottom edge over each thigh's strip (side wall to the thigh's inner face plus one skin), drawn in `cad/pelvis_bay.scad` (`HIP_RELIEF`; the shell follows the cut one wall thick). Following Craig's rule the bay contents are **not moved**: each relief is the deepest cut whose inner face keeps the wall plus 0.5 mm to every content box, at the face angle that gives the most flexion (`python sim/joint_stops.py --design`). The contents sit 1.0–13 mm behind the front wall, so the gain is small: +0 to +3.0°. Reaching 120° would need the larger cuts in the table, which pass through the pack, TinyBMS or converter decks by 7.8–23.5 mm: **needs Craig's OK** (section 5). Jade's calls for Craig's review: the bay's +Y end is the front (the file gave no front; +Y has the larger gaps); the 5 mm under the contents is their mounting zone (strap plate and bosses, not drawn), so the relief does not enter it; the two front floor bosses move back behind the relief (S 0.0, HD-S and HD-M not drawn in the file, M 6.1, L 9.0 mm; HD unchanged).
3. **Neck raised** by the smallest rise (0.5 mm steps) that gives the 45° AAOS flexion and extension against the higher of the shoulder line and the bay top. The head keeps its size, so the standing height grows by the rise. The rise is computed from the bay height in `cad/pelvis_bay.scad` (`neck_rise()`), so it follows the bay when that file changes. **Applied 3:27 AM PT:** `cad/pelvis_bay.scad` now carries the 6S core-set heights of `bom/pelvis_packaging.py` `core6()` (S 106.0, M 106.0, L 145.0, HD 145.0 mm; HD-S 123.1 and HD-M 145.0 mm in `sim/joint_stops.py` `EXTRA_SIZES`), because Craig's 12:36 AM PT decision puts the S and M 6S1P packs in the rear pod. The rises are **S 0.0, HD-S 9.5, M 0.0, HD-M 14.5, L 3.5, HD 6.5 mm** and the standing heights 449.0 / 492.5 / 516.0 / 564.5 / 587.5 / 590.5 mm. Before that (4S bay heights, the S bay set by the 136 mm Rapid pack on end) the S rise was 42.0 mm (491.0 mm tall), M 17.0, HD-M 1.5, L 1.0, HD 3.0 mm. The hip flexion limits and the neck soft limits do not change; only the neck-to-bay contact angles and impact energies do.
4. **Elbow 150°** with the long forearm tongue (confirmed; soft 150° in the tables, setback in section 3.2).
5. **Skin rule** confirmed: skins may compress to half their thickness at a soft limit (the skin-on contact column).

| Per size | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shoulder pivots apart, mm (was 0.259 H) | 116.29 → **134.76** | 125.10 → **153.58** | 133.64 → **152.21** | 142.45 → **171.03** | 151.26 → **169.84** | 151.26 → **179.84** |
| Pivot moved out per side, mm | +9.23 | +14.24 | +9.28 | +14.29 | +9.29 | +14.29 |
| Hanging-arm gap to the bay side, bare, mm (was) | 7.00 (-2.23) | 11.00 (-3.24) | 7.00 (-2.28) | 11.00 (-3.29) | 7.00 (-2.29) | 11.00 (-3.29) |
| Hip relief, mm along the floor × up the front (face angle) | 1.00 × 0.58 (30°) | 4.32 × 0.76 (10°) | 7.31 × 2.66 (20°) | 7.20 × 1.27 (10°) | 10.46 × 7.32 (35°) | none |
| Hip flexion soft limit, deg (was) | **103** (102.5) | **96** (95.5) | **101** (98.5) | **92.5** (92) | **98** (95) | **91** (91) |
| Relief for 120°, mm (cuts into) | 24.6 × 35.1 (TinyBMS 17.8, converter decks 19.0) | 39.4 × 39.4 (TinyBMS 23.5, converter decks 22.7) | 32.7 × 22.9 (TinyBMS 14.0, converter decks 11.9) | 50.9 × 29.4 (pack 21.2, TinyBMS 19.7) | 41.2 × 28.8 (pack 17.6, TinyBMS 15.9) | 56.5 × 32.6 (pack 22.6, TinyBMS 21.1) |
| Neck rise, mm | **0.0** | **9.5** | **0.0** | **14.5** | **3.5** | **6.5** |
| Neck flexion / extension soft, deg (was) | **45 / 45** (45 / 45; bay contact at 0.0) | **45 / 45** (45 / 45; bay contact at 20.75) | **45 / 45** (45 / 45; bay contact at 6.25) | **45 / 45** (41.5 / 41.5; bay contact at none) | **45 / 45** (43 / 43; bay contact at none) | **45 / 45** (38.5 / 38.5; bay contact at none) |
| Standing height, mm (was H) | **449.0** (449) | **492.5** (483) | **516.0** (516) | **564.5** (550) | **587.5** (584) | **590.5** (584) |
| Other-leg hip adduction limit, skin-on, deg (AK45 knee blocks; XH540 era in brackets) | 9 (17.5) | 9.75 (16.5) | 12.5 (20.5) | 13 (19) | 15.5 (23) | 14.5 (20.25) |
| Knee gap at hip roll 0 / both legs at the worst hip yaw, bare, mm | 25.4 / 7.8 | 31.1 / 13.8 | 38.0 / 20.5 | 43.6 / 26.4 | 50.8 / 33.3 | 50.0 / 32.8 |
| Hip extension contact with the bay, bare, deg (XH540 era) | none to 80 (66.5) | none to 80 (64.5) | none to 80 (65.5) | none to 80 (63.0) | none to 80 (65.5) | none to 80 (62.5) |

Notes. Hip flexion is still set by the femur bar's front face; the AK45-10 knee block does not bind in hip pitch (with or without the knee bent to 90° or 135°). With the XH540 gone, nothing on the thigh meets the bay in hip extension up to 80°. The wider AK45 knee blocks make the "other leg" coupled limit on hip adduction tighter: 9–15.5° skin-on (was 16.5–23°). The knees keep 7.8–33.3 mm of bare gap with both legs at the worst hip yaw (±50° hard stops) at every size, so hip yaw needs no coupled limit for the knees with the hips at 0° (the skin rule, both skins at half thickness, needs 3.0 / 5.0 mm). [Clarified 2026-12-11, S hip-yaw fix: the 'full swept circle' gap in section 3.2 is an unreachable bound (it needs 156-161° of yaw); with the hips flexed the thighs meet at a much smaller toe-in, see docs/mechanical/HIP_YAW_CLEARANCE.md and OPEN_FLAGS E113.] Mass and CoM (ESTIMATE): the neck rise lifts the head (0.205–0.247 kg in the MuJoCo model) by the rise, so the whole-robot CoM rises by 0.69 mm at S, 0.15 HD-S, 0.27 M, 0.02 HD-M, 0.02 L, 0.05 HD, plus the neck spacer's own mass (TBD, the neck is not drawn); the shoulder move is symmetric (no lateral CoM shift) and adds the longer shoulder mounts' mass (TBD, the shoulder-to-torso interface is not drawn). Arm reach grows by the move (9.23–14.29 mm per side, sideways only). The upper-torso skin must cover the wider shoulders (pivot spacing in the table) and the taller neck.

## 3. Results

<!-- JOINT_STOPS:BEGIN (generated by sim/joint_stops.py --doc) -->
### 3.1 Stops per size (degrees; soft = firmware limit, bumper = first pad contact, hard = rigid stop)

Bare = first angle with less than 0.5 mm bare-frame gap; skin = first angle where the two skins pass 50 % compression; "none" = no contact up to the sweep end (target + 30° or more). All values are estimates from the layout in section 2.

#### S (s = 1, H = 449 mm, wall_k = 1, skin 3 mm)

| Joint | Direction | Target | Soft | Bumper | Hard | Bare contact | Skin contact | Binding | Limiting factor |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| Hip pitch | flexion | 120 | **103** | 105 | **108** | 108.0 | 104.5 | bare-frame contact - 5 deg | femur bar front face vs pelvis bay front-bottom edge (relieved 1.0 x 0.6 mm) |
| Hip pitch | extension | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | target; no thigh part meets the bay to 80 deg (the XH540 that stood proud of the femur's back face is gone with the AK45 block) |
| Hip roll | abduction | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none in the chain (thigh top passes below the bay) |
| Hip roll | adduction | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | none in the chain; the other leg (AK45 knee blocks) is a firmware coupled limit |
| Hip yaw | external rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); knee blocks vs each other is a coupled limit; Dynamixel cable service loop sized to the hard stop |
| Hip yaw | internal rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); knee blocks vs each other is a coupled limit; Dynamixel cable service loop sized to the hard stop |
| Shoulder roll | abduction | 180 | **180** | 182 | **185** | none | none | target (AAOS human range) | head box (ESTIMATE) at full abduction |
| Shoulder roll | adduction | 40 | **40** | 42 | **45** | none | none | target (AAOS human range) | torso / pelvis-bay side: coupled limit (arm must be abducted or pitched clear first) |
| Shoulder pitch | flexion | 180 | **180** | 182 | **185** | none | none | target (AAOS human range) | target; nothing in its plane once the arm is clear of the torso (coupled limit) |
| Shoulder pitch | extension | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; nothing in its plane once the arm is clear of the torso (coupled limit) |
| Shoulder yaw | external rotation | 90 | **90** | 92 | **95** | none | none | target (AAOS human range) | target; forearm vs torso when the elbow is bent is a coupled limit; cable and sheath loop sized to the hard stop |
| Shoulder yaw | internal rotation | 70 | **70** | 72 | **75** | none | none | target (AAOS human range) | target; forearm vs torso when the elbow is bent is a coupled limit; cable and sheath loop sized to the hard stop |
| Elbow | flexion | 150 | **150** | 152 | **155** | none | none | target (AAOS human range) | target; forearm near face setback (undrawn forearm) |
| Elbow | extension (hyperextension) | 0 | **0** | 2 | **5** | none | none | target (no hyperextension) | stop lug only (bars are collinear at 0) |
| Forearm roll | pronation | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; 30-sheath bundle twist across the roll (helical service length TBD on the bench) |
| Forearm roll | supination | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; 30-sheath bundle twist across the roll (helical service length TBD on the bench) |
| Wrist flex | flexion | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist flex | extension | 70 | **70** | 72 | **75** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist deviation | radial | 20 | **20** | 22 | **25** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist deviation | ulnar | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Neck tilt | flexion | 45 | **45** | 47 | **50** | 64.2 | 53.0 | target (AAOS human range) | head chin edge vs bay top (neck raised 0.0 mm) |
| Neck tilt | extension | 45 | **45** | 47 | **50** | 64.2 | 53.0 | target (AAOS human range) | head back edge vs bay top (neck raised 0.0 mm) |
| Head yaw | left | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |
| Head yaw | right | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |

#### HD-S (s = 1.075, H = 483 mm, wall_k = 1.5, skin 5 mm)

| Joint | Direction | Target | Soft | Bumper | Hard | Bare contact | Skin contact | Binding | Limiting factor |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| Hip pitch | flexion | 120 | **96** | 98 | **101** | 102.2 | 96.0 | skin-on contact | femur bar front face vs pelvis bay front-bottom edge (relieved 4.3 x 0.8 mm) |
| Hip pitch | extension | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | target; no thigh part meets the bay to 80 deg (the XH540 that stood proud of the femur's back face is gone with the AK45 block) |
| Hip roll | abduction | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none in the chain (thigh top passes below the bay) |
| Hip roll | adduction | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | none in the chain; the other leg (AK45 knee blocks) is a firmware coupled limit |
| Hip yaw | external rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); knee blocks vs each other is a coupled limit; Dynamixel cable service loop sized to the hard stop |
| Hip yaw | internal rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); knee blocks vs each other is a coupled limit; Dynamixel cable service loop sized to the hard stop |
| Shoulder roll | abduction | 180 | **180** | 182 | **185** | none | none | target (AAOS human range) | head box (ESTIMATE) at full abduction |
| Shoulder roll | adduction | 40 | **40** | 42 | **45** | none | none | target (AAOS human range) | torso / pelvis-bay side: coupled limit (arm must be abducted or pitched clear first) |
| Shoulder pitch | flexion | 180 | **180** | 182 | **185** | none | none | target (AAOS human range) | target; nothing in its plane once the arm is clear of the torso (coupled limit) |
| Shoulder pitch | extension | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; nothing in its plane once the arm is clear of the torso (coupled limit) |
| Shoulder yaw | external rotation | 90 | **90** | 92 | **95** | none | none | target (AAOS human range) | target; forearm vs torso when the elbow is bent is a coupled limit; cable and sheath loop sized to the hard stop |
| Shoulder yaw | internal rotation | 70 | **70** | 72 | **75** | none | none | target (AAOS human range) | target; forearm vs torso when the elbow is bent is a coupled limit; cable and sheath loop sized to the hard stop |
| Elbow | flexion | 150 | **150** | 152 | **155** | none | none | target (AAOS human range) | target; forearm near face setback (undrawn forearm) |
| Elbow | extension (hyperextension) | 0 | **0** | 2 | **5** | none | none | target (no hyperextension) | stop lug only (bars are collinear at 0) |
| Forearm roll | pronation | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; 30-sheath bundle twist across the roll (helical service length TBD on the bench) |
| Forearm roll | supination | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; 30-sheath bundle twist across the roll (helical service length TBD on the bench) |
| Wrist flex | flexion | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist flex | extension | 70 | **70** | 72 | **75** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist deviation | radial | 20 | **20** | 22 | **25** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist deviation | ulnar | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Neck tilt | flexion | 45 | **45** | 47 | **50** | 62.0 | 45.5 | target (AAOS human range) | head chin edge vs bay top (neck raised 9.5 mm) |
| Neck tilt | extension | 45 | **45** | 47 | **50** | 62.0 | 45.5 | target (AAOS human range) | head back edge vs bay top (neck raised 9.5 mm) |
| Head yaw | left | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |
| Head yaw | right | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |

#### M (s = 1.15, H = 516 mm, wall_k = 1, skin 3 mm)

| Joint | Direction | Target | Soft | Bumper | Hard | Bare contact | Skin contact | Binding | Limiting factor |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| Hip pitch | flexion | 120 | **101** | 103 | **106** | 106.0 | 102.5 | bare-frame contact - 5 deg | femur bar front face vs pelvis bay front-bottom edge (relieved 7.3 x 2.7 mm) |
| Hip pitch | extension | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | target; no thigh part meets the bay to 80 deg (the XH540 that stood proud of the femur's back face is gone with the AK45 block) |
| Hip roll | abduction | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none in the chain (thigh top passes below the bay) |
| Hip roll | adduction | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | none in the chain; the other leg (AK45 knee blocks) is a firmware coupled limit |
| Hip yaw | external rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); knee blocks vs each other is a coupled limit; Dynamixel cable service loop sized to the hard stop |
| Hip yaw | internal rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); knee blocks vs each other is a coupled limit; Dynamixel cable service loop sized to the hard stop |
| Shoulder roll | abduction | 180 | **180** | 182 | **185** | none | none | target (AAOS human range) | head box (ESTIMATE) at full abduction |
| Shoulder roll | adduction | 40 | **40** | 42 | **45** | none | none | target (AAOS human range) | torso / pelvis-bay side: coupled limit (arm must be abducted or pitched clear first) |
| Shoulder pitch | flexion | 180 | **180** | 182 | **185** | none | none | target (AAOS human range) | target; nothing in its plane once the arm is clear of the torso (coupled limit) |
| Shoulder pitch | extension | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; nothing in its plane once the arm is clear of the torso (coupled limit) |
| Shoulder yaw | external rotation | 90 | **90** | 92 | **95** | none | none | target (AAOS human range) | target; forearm vs torso when the elbow is bent is a coupled limit; cable and sheath loop sized to the hard stop |
| Shoulder yaw | internal rotation | 70 | **70** | 72 | **75** | none | none | target (AAOS human range) | target; forearm vs torso when the elbow is bent is a coupled limit; cable and sheath loop sized to the hard stop |
| Elbow | flexion | 150 | **150** | 152 | **155** | none | none | target (AAOS human range) | target; forearm near face setback (undrawn forearm) |
| Elbow | extension (hyperextension) | 0 | **0** | 2 | **5** | none | none | target (no hyperextension) | stop lug only (bars are collinear at 0) |
| Forearm roll | pronation | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; 30-sheath bundle twist across the roll (helical service length TBD on the bench) |
| Forearm roll | supination | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; 30-sheath bundle twist across the roll (helical service length TBD on the bench) |
| Wrist flex | flexion | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist flex | extension | 70 | **70** | 72 | **75** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist deviation | radial | 20 | **20** | 22 | **25** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist deviation | ulnar | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Neck tilt | flexion | 45 | **45** | 47 | **50** | 59.8 | 51.0 | target (AAOS human range) | head chin edge vs torso top (shoulder line) (neck raised 0.0 mm) |
| Neck tilt | extension | 45 | **45** | 47 | **50** | 59.8 | 51.0 | target (AAOS human range) | head back edge vs torso top (shoulder line) (neck raised 0.0 mm) |
| Head yaw | left | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |
| Head yaw | right | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |

#### HD-M (s = 1.225, H = 550 mm, wall_k = 1.5, skin 5 mm)

| Joint | Direction | Target | Soft | Bumper | Hard | Bare contact | Skin contact | Binding | Limiting factor |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| Hip pitch | flexion | 120 | **92.5** | 94.5 | **97.5** | 99.0 | 92.8 | skin-on contact | femur bar front face vs pelvis bay front-bottom edge (relieved 7.2 x 1.3 mm) |
| Hip pitch | extension | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | target; no thigh part meets the bay to 80 deg (the XH540 that stood proud of the femur's back face is gone with the AK45 block) |
| Hip roll | abduction | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none in the chain (thigh top passes below the bay) |
| Hip roll | adduction | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | none in the chain; the other leg (AK45 knee blocks) is a firmware coupled limit |
| Hip yaw | external rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); knee blocks vs each other is a coupled limit; Dynamixel cable service loop sized to the hard stop |
| Hip yaw | internal rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); knee blocks vs each other is a coupled limit; Dynamixel cable service loop sized to the hard stop |
| Shoulder roll | abduction | 180 | **180** | 182 | **185** | none | none | target (AAOS human range) | head box (ESTIMATE) at full abduction |
| Shoulder roll | adduction | 40 | **40** | 42 | **45** | none | none | target (AAOS human range) | torso / pelvis-bay side: coupled limit (arm must be abducted or pitched clear first) |
| Shoulder pitch | flexion | 180 | **180** | 182 | **185** | none | none | target (AAOS human range) | target; nothing in its plane once the arm is clear of the torso (coupled limit) |
| Shoulder pitch | extension | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; nothing in its plane once the arm is clear of the torso (coupled limit) |
| Shoulder yaw | external rotation | 90 | **90** | 92 | **95** | none | none | target (AAOS human range) | target; forearm vs torso when the elbow is bent is a coupled limit; cable and sheath loop sized to the hard stop |
| Shoulder yaw | internal rotation | 70 | **70** | 72 | **75** | none | none | target (AAOS human range) | target; forearm vs torso when the elbow is bent is a coupled limit; cable and sheath loop sized to the hard stop |
| Elbow | flexion | 150 | **150** | 152 | **155** | none | none | target (AAOS human range) | target; forearm near face setback (undrawn forearm) |
| Elbow | extension (hyperextension) | 0 | **0** | 2 | **5** | none | none | target (no hyperextension) | stop lug only (bars are collinear at 0) |
| Forearm roll | pronation | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; 30-sheath bundle twist across the roll (helical service length TBD on the bench) |
| Forearm roll | supination | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; 30-sheath bundle twist across the roll (helical service length TBD on the bench) |
| Wrist flex | flexion | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist flex | extension | 70 | **70** | 72 | **75** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist deviation | radial | 20 | **20** | 22 | **25** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist deviation | ulnar | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Neck tilt | flexion | 45 | **45** | 47 | **50** | 58.8 | 45.0 | target (AAOS human range) | head chin edge vs bay top (neck raised 14.5 mm) |
| Neck tilt | extension | 45 | **45** | 47 | **50** | 58.8 | 45.0 | target (AAOS human range) | head back edge vs bay top (neck raised 14.5 mm) |
| Head yaw | left | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |
| Head yaw | right | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |

#### L (s = 1.3, H = 584 mm, wall_k = 1, skin 3 mm)

| Joint | Direction | Target | Soft | Bumper | Hard | Bare contact | Skin contact | Binding | Limiting factor |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| Hip pitch | flexion | 120 | **98** | 100 | **103** | 103.0 | 99.5 | bare-frame contact - 5 deg | femur bar front face vs pelvis bay front-bottom edge (relieved 10.5 x 7.3 mm) |
| Hip pitch | extension | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | target; no thigh part meets the bay to 80 deg (the XH540 that stood proud of the femur's back face is gone with the AK45 block) |
| Hip roll | abduction | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none in the chain (thigh top passes below the bay) |
| Hip roll | adduction | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | none in the chain; the other leg (AK45 knee blocks) is a firmware coupled limit |
| Hip yaw | external rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); knee blocks vs each other is a coupled limit; Dynamixel cable service loop sized to the hard stop |
| Hip yaw | internal rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); knee blocks vs each other is a coupled limit; Dynamixel cable service loop sized to the hard stop |
| Shoulder roll | abduction | 180 | **180** | 182 | **185** | none | none | target (AAOS human range) | head box (ESTIMATE) at full abduction |
| Shoulder roll | adduction | 40 | **40** | 42 | **45** | none | none | target (AAOS human range) | torso / pelvis-bay side: coupled limit (arm must be abducted or pitched clear first) |
| Shoulder pitch | flexion | 180 | **180** | 182 | **185** | none | none | target (AAOS human range) | target; nothing in its plane once the arm is clear of the torso (coupled limit) |
| Shoulder pitch | extension | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; nothing in its plane once the arm is clear of the torso (coupled limit) |
| Shoulder yaw | external rotation | 90 | **90** | 92 | **95** | none | none | target (AAOS human range) | target; forearm vs torso when the elbow is bent is a coupled limit; cable and sheath loop sized to the hard stop |
| Shoulder yaw | internal rotation | 70 | **70** | 72 | **75** | none | none | target (AAOS human range) | target; forearm vs torso when the elbow is bent is a coupled limit; cable and sheath loop sized to the hard stop |
| Elbow | flexion | 150 | **150** | 152 | **155** | none | none | target (AAOS human range) | target; forearm near face setback (undrawn forearm) |
| Elbow | extension (hyperextension) | 0 | **0** | 2 | **5** | none | none | target (no hyperextension) | stop lug only (bars are collinear at 0) |
| Forearm roll | pronation | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; 30-sheath bundle twist across the roll (helical service length TBD on the bench) |
| Forearm roll | supination | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; 30-sheath bundle twist across the roll (helical service length TBD on the bench) |
| Wrist flex | flexion | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist flex | extension | 70 | **70** | 72 | **75** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist deviation | radial | 20 | **20** | 22 | **25** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist deviation | ulnar | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Neck tilt | flexion | 45 | **45** | 47 | **50** | 53.0 | 46.0 | target (AAOS human range) | head chin edge vs bay top (neck raised 3.5 mm) |
| Neck tilt | extension | 45 | **45** | 47 | **50** | 53.0 | 46.0 | target (AAOS human range) | head back edge vs bay top (neck raised 3.5 mm) |
| Head yaw | left | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |
| Head yaw | right | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |

#### HD (s = 1.3, H = 584 mm, wall_k = 1.5, skin 5 mm)

| Joint | Direction | Target | Soft | Bumper | Hard | Bare contact | Skin contact | Binding | Limiting factor |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| Hip pitch | flexion | 120 | **91** | 93 | **96** | 96.2 | 91.0 | skin-on contact | femur bar front face vs pelvis bay front-bottom edge |
| Hip pitch | extension | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | target; no thigh part meets the bay to 80 deg (the XH540 that stood proud of the femur's back face is gone with the AK45 block) |
| Hip roll | abduction | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none in the chain (thigh top passes below the bay) |
| Hip roll | adduction | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | none in the chain; the other leg (AK45 knee blocks) is a firmware coupled limit |
| Hip yaw | external rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); knee blocks vs each other is a coupled limit; Dynamixel cable service loop sized to the hard stop |
| Hip yaw | internal rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); knee blocks vs each other is a coupled limit; Dynamixel cable service loop sized to the hard stop |
| Shoulder roll | abduction | 180 | **180** | 182 | **185** | none | none | target (AAOS human range) | head box (ESTIMATE) at full abduction |
| Shoulder roll | adduction | 40 | **40** | 42 | **45** | none | none | target (AAOS human range) | torso / pelvis-bay side: coupled limit (arm must be abducted or pitched clear first) |
| Shoulder pitch | flexion | 180 | **180** | 182 | **185** | none | none | target (AAOS human range) | target; nothing in its plane once the arm is clear of the torso (coupled limit) |
| Shoulder pitch | extension | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; nothing in its plane once the arm is clear of the torso (coupled limit) |
| Shoulder yaw | external rotation | 90 | **90** | 92 | **95** | none | none | target (AAOS human range) | target; forearm vs torso when the elbow is bent is a coupled limit; cable and sheath loop sized to the hard stop |
| Shoulder yaw | internal rotation | 70 | **70** | 72 | **75** | none | none | target (AAOS human range) | target; forearm vs torso when the elbow is bent is a coupled limit; cable and sheath loop sized to the hard stop |
| Elbow | flexion | 150 | **150** | 152 | **155** | none | none | target (AAOS human range) | target; forearm near face setback (undrawn forearm) |
| Elbow | extension (hyperextension) | 0 | **0** | 2 | **5** | none | none | target (no hyperextension) | stop lug only (bars are collinear at 0) |
| Forearm roll | pronation | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; 30-sheath bundle twist across the roll (helical service length TBD on the bench) |
| Forearm roll | supination | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; 30-sheath bundle twist across the roll (helical service length TBD on the bench) |
| Wrist flex | flexion | 80 | **80** | 82 | **85** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist flex | extension | 70 | **70** | 72 | **75** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist deviation | radial | 20 | **20** | 22 | **25** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Wrist deviation | ulnar | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | target; palm wrist-face setback (undrawn wrist bracket); 30-sheath bend |
| Neck tilt | flexion | 45 | **45** | 47 | **50** | 59.2 | 46.0 | target (AAOS human range) | head chin edge vs bay top (neck raised 6.5 mm) |
| Neck tilt | extension | 45 | **45** | 47 | **50** | 59.2 | 46.0 | target (AAOS human range) | head back edge vs bay top (neck raised 6.5 mm) |
| Head yaw | left | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |
| Head yaw | right | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |

### 3.2 Requirements on undrawn brackets and coupled (pose-dependent) limits

| Item | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Hip axis below the pelvis bay floor (mm) | 23.6 | 23.6 | 23.6 | 23.6 | 23.6 | 23.6 |
| Bay top above the hip axis vs shoulder line (mm) | 131.6 / 129.3 | 149.7 / 139.1 | 131.6 / 148.6 | 171.6 / 158.4 | 170.6 / 168.2 | 171.6 / 168.2 |
| Hip relief on the bay's front-bottom edge, along the floor x up the front face (mm; face angle) | 1.0 x 0.6 (30°) | 4.3 x 0.8 (10°) | 7.3 x 2.7 (20°) | 7.2 x 1.3 (10°) | 10.5 x 7.3 (35°) | 0.0 x 0.0 (0°) |
| Hip relief: least wall-less distance to a content corner (mm; ≥ 0.5 required) | 0.73 | 0.61 | 0.71 | 1.03 | 2.24 | none |
| Hip flexion soft limit without / with the relief (deg) | 102.5 / 103 | 95.5 / 96 | 98.5 / 101 | 92 / 92.5 | 95 / 98 | 91 / 91 |
| Relief that would give 120° (mm; face angle) | 24.6 x 35.1 (55°) | 39.4 x 39.4 (45°) | 32.7 x 22.9 (35°) | 50.9 x 29.4 (30°) | 41.2 x 28.8 (35°) | 56.5 x 32.6 (30°) |
| Contents that 120° relief would cut into (mm short of wall + 0.5) | TinyBMS 17.8, converter decks 19.0 | pack 16.8, TinyBMS 23.5 | TinyBMS 14.0, converter decks 11.9 | pack 15.4, TinyBMS 19.7, converter decks 18.3 | pack 11.0, TinyBMS 15.9, converter decks 10.7 | pack 16.9, TinyBMS 21.1, converter decks 16.6 |
| Hip flexion skin contact, knee 90° / 135° (deg) | 104.5 / 104.5 | 96.0 / 96.0 | 102.5 / 102.5 | 92.8 / 92.8 | 99.5 / 99.5 | 91.0 / 91.0 |
| Hip adduction vs the other (straight) leg, bare / skin (deg): firmware coupled limit | 10.0 / 9.0 | 11.5 / 9.8 | 13.5 / 12.5 | 14.8 / 13.0 | 16.5 / 15.5 | 16.0 / 14.5 |
| AK45 knee blocks: gap between the knees at hip roll 0, yaw 0 (mm, bare) | 25.4 | 31.1 | 38.0 | 43.6 | 50.8 | 50.0 |
| Hip yaw: AK45 knee swept radius about the yaw axis (mm); gap between full swept circles (mm; a bound the 50° hard stops cannot reach, it needs 156-161° of yaw, see HIP_YAW_CLEARANCE.md) | 49.9; -14.0 | 55.0; -17.7 | 51.8; -5.0 | 56.7; -8.3 | 52.8; 5.9 | 57.8; -4.1 |
| Hip yaw: knee medial reach over ±50° (mm); reachable knee gap with both legs at the worst yaw, hip flexion 0 (mm, bare; negative = clash: coupled limit; flexed hips: HIP_YAW_CLEARANCE.md) | 39.0; 7.8 | 39.2; 13.8 | 39.0; 20.5 | 39.3; 26.4 | 39.1; 33.3 | 39.4; 32.8 |
| Shoulder pivots apart, old 0.259 H -> moved out (mm); per side | 116.29 -> 134.76; +9.23 | 125.10 -> 153.58; +14.24 | 133.64 -> 152.21; +9.28 | 142.45 -> 171.03; +14.29 | 151.26 -> 169.84; +9.29 | 151.26 -> 179.84; +14.29 |
| Shoulder: upper-arm gap to the torso / bay side at roll 0 (mm, bare; negative = overlap) | 7.00 | 11.00 | 7.00 | 11.00 | 7.00 | 11.00 |
| Shoulder: minimum abduction to clear it, bare / skin (deg): firmware coupled limit | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| Shoulder: torso half-width that lets the arm hang at roll 0, bare / skin (mm) | 51.4 / 45.9 | 59.6 / 50.1 | 57.8 / 52.3 | 66.0 / 56.5 | 64.3 / 58.8 | 69.3 / 59.8 |
| Elbow: forearm near-face setback for 150° soft, bare / skin (mm) | 51.00 / 56.75 | 54.75 / 65.25 | 58.25 / 64.25 | 62.00 / 72.75 | 65.75 / 71.75 | 65.75 / 76.50 |
| Elbow: contact with the knee-style setback 31.5 s, bare / skin (deg) | 140.8 / 136.0 | 140.8 / 133.0 | 140.8 / 136.8 | 141.0 / 134.0 | 141.0 / 137.2 | 141.0 / 134.5 |
| Wrist flex: palm wrist-face setback, bare / skin (mm) | 15.50 / 18.00 | 16.50 / 21.00 | 17.75 / 20.25 | 18.75 / 23.25 | 20.00 / 22.50 | 20.00 / 24.50 |
| Wrist deviation: palm wrist-face setback, bare / skin (mm) | 17.75 / 20.25 | 19.00 / 23.50 | 20.25 / 22.75 | 21.50 / 26.00 | 22.75 / 25.25 | 22.75 / 27.25 |
| Neck: bay top above the shoulder line (mm) | +2.3 | +10.6 | -17.0 | +13.2 | +2.4 | +3.4 |
| Neck flexion skin contact before the rise, bay included (deg) | 53.0 | 20.8 | 51.0 | 13.0 | 37.8 | 31.2 |
| Neck rise (mm); standing height H -> H + rise (mm) | 0.0; 449 -> 449.0 | 9.5; 483 -> 492.5 | 0.0; 516 -> 516.0 | 14.5; 550 -> 564.5 | 3.5; 584 -> 587.5 | 6.5; 584 -> 590.5 |

### 3.3 Stop loads (ESTIMATE)

Stall = the servo's stall torque at the 11.5 V / 6 V rail (`sim/mujoco/servos.py`) pushing the dowel at the lug radius. Run-away = the joint arriving at no-load speed with the subtree inertia about its axis (MuJoCo model built by `sim/mujoco/build_model.py` with its default mass model, mid mass case, zero pose: that model places the AK45-10 knee block, the drawn ankles and the rear pod from `sim/sim_mass.py` and reconciles the total to `sim/sim_mass.py` `total_kg`, so the leg inertias carry the knee block and ankle mass that `docs/sim/SIM_MASS.md` found missing); the pad absorbs it over the 3° bumper arc (linear pad: peak = stall force + 2 KE / travel). Capped = the same with the firmware approach cap (30 % of no-load speed in the last 10° before a soft limit). All six sizes have a MuJoCo model row (HD-S and HD-M since they joined `sim/variants.py`).

#### S

| Joint | Servo | Lug r (mm) | Stall into stop (N) | Inertia (kg·m²) | Run-away KE (mJ) | Run-away peak (N) | Capped KE (mJ) | Capped peak (N) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hip pitch | MX-64AT | 18 | 318 | 0.0356 | 707.1 | 1818 | 63.6 | 453 |
| Hip roll | XM540-W270-T | 18 | 570 | 0.0363 | 165.9 | 922 | 14.9 | 602 |
| Hip yaw | XM430-W350-T | 16 | 246 | 0.0011 | 11.5 | 273 | 1.0 | 248 |
| Shoulder roll | MX-64AT | 18 | 318 | 0.0204 | 406.3 | 1180 | 36.6 | 396 |
| Shoulder pitch | MX-64AT | 18 | 318 | 0.0206 | 408.8 | 1185 | 36.8 | 396 |
| Shoulder yaw | XM430-W350-T | 16 | 246 | 0.0001 | 0.9 | 248 | 0.1 | 246 |
| Elbow | STS3215 | 14 | 116 | 0.0062 | 60.2 | 280 | 5.4 | 130 |
| Forearm roll | STS3032 | 10 | 44 | 0.0000 | 1.9 | 51 | 0.2 | 45 |
| Wrist flex | STS3032 | 10 | 44 | 0.0002 | 16.7 | 108 | 1.5 | 50 |
| Wrist deviation | STS3032 | 10 | 44 | 0.0003 | 17.8 | 112 | 1.6 | 50 |
| Neck tilt | STS3215 | 14 | 116 | 0.0002 | 2.2 | 122 | 0.2 | 116 |
| Head yaw | STS3032 | 10 | 44 | 0.0001 | 3.9 | 59 | 0.3 | 45 |

#### HD-S

| Joint | Servo | Lug r (mm) | Stall into stop (N) | Inertia (kg·m²) | Run-away KE (mJ) | Run-away peak (N) | Capped KE (mJ) | Capped peak (N) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hip pitch | MX-64AT | 18 | 318 | 0.0487 | 967.8 | 2372 | 87.1 | 503 |
| Hip roll | XM540-W270-T | 18 | 570 | 0.0489 | 223.8 | 1045 | 20.1 | 613 |
| Hip yaw | XM430-W350-T | 16 | 246 | 0.0006 | 7.0 | 262 | 0.6 | 247 |
| Shoulder roll | MX-64AT | 18 | 318 | 0.0318 | 631.6 | 1658 | 56.8 | 439 |
| Shoulder pitch | MX-64AT | 18 | 318 | 0.0319 | 633.7 | 1663 | 57.0 | 439 |
| Shoulder yaw | XM430-W350-T | 16 | 246 | 0.0001 | 1.4 | 249 | 0.1 | 246 |
| Elbow | STS3215 | 14 | 116 | 0.0094 | 90.5 | 362 | 8.1 | 138 |
| Forearm roll | STS3032 | 10 | 44 | 0.0000 | 2.7 | 54 | 0.2 | 45 |
| Wrist flex | STS3032 | 10 | 44 | 0.0004 | 25.5 | 142 | 2.3 | 53 |
| Wrist deviation | STS3032 | 10 | 44 | 0.0004 | 27.4 | 149 | 2.5 | 54 |
| Neck tilt | STS3215 | 14 | 116 | 0.0003 | 2.9 | 123 | 0.3 | 116 |
| Head yaw | STS3032 | 10 | 44 | 0.0001 | 4.9 | 63 | 0.4 | 46 |

#### M

| Joint | Servo | Lug r (mm) | Stall into stop (N) | Inertia (kg·m²) | Run-away KE (mJ) | Run-away peak (N) | Capped KE (mJ) | Capped peak (N) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hip pitch | MX-64AT | 18 | 318 | 0.0532 | 1058.3 | 2564 | 95.2 | 520 |
| Hip roll | XM540-W270-T | 18 | 570 | 0.0535 | 244.6 | 1089 | 22.0 | 617 |
| Hip yaw | XM430-W350-T | 16 | 246 | 0.0006 | 6.7 | 262 | 0.6 | 247 |
| Shoulder roll | MX-64AT | 18 | 318 | 0.0331 | 657.7 | 1714 | 59.2 | 444 |
| Shoulder pitch | MX-64AT | 18 | 318 | 0.0332 | 659.7 | 1718 | 59.4 | 444 |
| Shoulder yaw | XM430-W350-T | 16 | 246 | 0.0001 | 1.4 | 249 | 0.1 | 246 |
| Elbow | STS3215 | 14 | 116 | 0.0097 | 93.5 | 371 | 8.4 | 139 |
| Forearm roll | STS3032 | 10 | 44 | 0.0000 | 3.3 | 57 | 0.3 | 45 |
| Wrist flex | STS3032 | 10 | 44 | 0.0005 | 33.2 | 171 | 3.0 | 56 |
| Wrist deviation | STS3032 | 10 | 44 | 0.0005 | 35.7 | 180 | 3.2 | 56 |
| Neck tilt | STS3215 | 14 | 116 | 0.0004 | 3.4 | 125 | 0.3 | 116 |
| Head yaw | STS3032 | 10 | 44 | 0.0001 | 5.5 | 65 | 0.5 | 46 |

#### HD-M

| Joint | Servo | Lug r (mm) | Stall into stop (N) | Inertia (kg·m²) | Run-away KE (mJ) | Run-away peak (N) | Capped KE (mJ) | Capped peak (N) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hip pitch | MX-64AT | 18 | 318 | 0.0743 | 1478.0 | 3454 | 133.0 | 600 |
| Hip roll | XM540-W270-T | 18 | 570 | 0.0745 | 341.1 | 1294 | 30.7 | 636 |
| Hip yaw | XM430-W350-T | 16 | 246 | 0.0008 | 9.2 | 268 | 0.8 | 248 |
| Shoulder roll | MX-64AT | 18 | 318 | 0.0502 | 999.2 | 2438 | 89.9 | 509 |
| Shoulder pitch | MX-64AT | 18 | 318 | 0.0503 | 1000.4 | 2441 | 90.0 | 509 |
| Shoulder yaw | XM430-W350-T | 16 | 246 | 0.0002 | 2.3 | 251 | 0.2 | 246 |
| Elbow | STS3215 | 14 | 116 | 0.0141 | 135.9 | 486 | 12.2 | 149 |
| Forearm roll | STS3032 | 10 | 44 | 0.0001 | 4.7 | 62 | 0.4 | 46 |
| Wrist flex | STS3032 | 10 | 44 | 0.0007 | 47.9 | 227 | 4.3 | 61 |
| Wrist deviation | STS3032 | 10 | 44 | 0.0008 | 51.6 | 241 | 4.6 | 62 |
| Neck tilt | STS3215 | 14 | 116 | 0.0005 | 4.4 | 128 | 0.4 | 117 |
| Head yaw | STS3032 | 10 | 44 | 0.0001 | 6.9 | 71 | 0.6 | 47 |

#### L

| Joint | Servo | Lug r (mm) | Stall into stop (N) | Inertia (kg·m²) | Run-away KE (mJ) | Run-away peak (N) | Capped KE (mJ) | Capped peak (N) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hip pitch | MX-64AT | 18 | 318 | 0.0787 | 1565.3 | 3639 | 140.9 | 617 |
| Hip roll | XM540-W270-T | 18 | 570 | 0.0789 | 361.1 | 1337 | 32.5 | 639 |
| Hip yaw | XM430-W350-T | 16 | 246 | 0.0008 | 8.7 | 267 | 0.8 | 248 |
| Shoulder roll | MX-64AT | 18 | 318 | 0.0517 | 1027.2 | 2498 | 92.4 | 514 |
| Shoulder pitch | MX-64AT | 18 | 318 | 0.0517 | 1028.3 | 2500 | 92.5 | 514 |
| Shoulder yaw | XM430-W350-T | 16 | 246 | 0.0002 | 2.3 | 251 | 0.2 | 246 |
| Elbow | STS3215 | 14 | 116 | 0.0145 | 140.2 | 498 | 12.6 | 150 |
| Forearm roll | STS3032 | 10 | 44 | 0.0001 | 5.7 | 66 | 0.5 | 46 |
| Wrist flex | STS3032 | 10 | 44 | 0.0009 | 60.3 | 275 | 5.4 | 65 |
| Wrist deviation | STS3032 | 10 | 44 | 0.0010 | 65.1 | 293 | 5.9 | 67 |
| Neck tilt | STS3215 | 14 | 116 | 0.0005 | 5.0 | 129 | 0.4 | 117 |
| Head yaw | STS3032 | 10 | 44 | 0.0001 | 7.5 | 73 | 0.7 | 47 |

#### HD

| Joint | Servo | Lug r (mm) | Stall into stop (N) | Inertia (kg·m²) | Run-away KE (mJ) | Run-away peak (N) | Capped KE (mJ) | Capped peak (N) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hip pitch | MX-64AT | 18 | 318 | 0.0905 | 1800.1 | 4138 | 162.0 | 662 |
| Hip roll | XM540-W270-T | 18 | 570 | 0.0907 | 415.1 | 1451 | 37.4 | 650 |
| Hip yaw | XM430-W350-T | 16 | 246 | 0.0010 | 10.6 | 271 | 1.0 | 248 |
| Shoulder roll | MX-64AT | 18 | 318 | 0.0620 | 1233.4 | 2935 | 111.0 | 553 |
| Shoulder pitch | MX-64AT | 18 | 318 | 0.0621 | 1234.0 | 2936 | 111.1 | 554 |
| Shoulder yaw | XM430-W350-T | 16 | 246 | 0.0003 | 2.8 | 253 | 0.3 | 246 |
| Elbow | STS3215 | 14 | 116 | 0.0170 | 164.3 | 564 | 14.8 | 156 |
| Forearm roll | STS3032 | 10 | 44 | 0.0001 | 6.0 | 67 | 0.5 | 46 |
| Wrist flex | STS3032 | 10 | 44 | 0.0009 | 63.6 | 287 | 5.7 | 66 |
| Wrist deviation | STS3032 | 10 | 44 | 0.0010 | 68.6 | 306 | 6.2 | 68 |
| Neck tilt | STS3215 | 14 | 116 | 0.0006 | 5.4 | 130 | 0.5 | 117 |
| Head yaw | STS3032 | 10 | 44 | 0.0001 | 8.1 | 75 | 0.7 | 47 |

### 3.4 Firmware soft-limit constants (spec; not yet in `firmware/include/config.h`)

Degrees, sim sign convention for the LEFT side (`sim/mujoco/build_model.py` header); the right side mirrors roll, yaw and deviation. `{min, max}` per joint, in the order S, HD-S, M, HD-M, L, HD.

```cpp
// Unit-1 joint soft limits (docs/mechanical/JOINT_STOPS.md section 3.4; generated). Hard stops are 5 deg beyond each value.
// index: 0 S, 1 HD-S, 2 M, 3 HD-M, 4 L, 5 HD
constexpr float SOFT_HIP_PITCH_DEG[6][2] = {{-103.0f, 30.0f}, {-96.0f, 30.0f}, {-101.0f, 30.0f}, {-92.5f, 30.0f}, {-98.0f, 30.0f}, {-91.0f, 30.0f}};
constexpr float SOFT_HIP_ROLL_DEG[6][2] = {{-30.0f, 45.0f}, {-30.0f, 45.0f}, {-30.0f, 45.0f}, {-30.0f, 45.0f}, {-30.0f, 45.0f}, {-30.0f, 45.0f}};
constexpr float SOFT_HIP_YAW_DEG[6][2] = {{-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}};
constexpr float SOFT_SHOULDER_ROLL_DEG[6][2] = {{-40.0f, 180.0f}, {-40.0f, 180.0f}, {-40.0f, 180.0f}, {-40.0f, 180.0f}, {-40.0f, 180.0f}, {-40.0f, 180.0f}};
constexpr float SOFT_SHOULDER_PITCH_DEG[6][2] = {{-180.0f, 60.0f}, {-180.0f, 60.0f}, {-180.0f, 60.0f}, {-180.0f, 60.0f}, {-180.0f, 60.0f}, {-180.0f, 60.0f}};
constexpr float SOFT_SHOULDER_YAW_DEG[6][2] = {{-70.0f, 90.0f}, {-70.0f, 90.0f}, {-70.0f, 90.0f}, {-70.0f, 90.0f}, {-70.0f, 90.0f}, {-70.0f, 90.0f}};
constexpr float SOFT_ELBOW_DEG[6][2] = {{-150.0f, 0.0f}, {-150.0f, 0.0f}, {-150.0f, 0.0f}, {-150.0f, 0.0f}, {-150.0f, 0.0f}, {-150.0f, 0.0f}};
constexpr float SOFT_FOREARM_ROLL_DEG[6][2] = {{-80.0f, 80.0f}, {-80.0f, 80.0f}, {-80.0f, 80.0f}, {-80.0f, 80.0f}, {-80.0f, 80.0f}, {-80.0f, 80.0f}};
constexpr float SOFT_WRIST_FLEX_DEG[6][2] = {{-80.0f, 70.0f}, {-80.0f, 70.0f}, {-80.0f, 70.0f}, {-80.0f, 70.0f}, {-80.0f, 70.0f}, {-80.0f, 70.0f}};
constexpr float SOFT_WRIST_DEV_DEG[6][2] = {{-30.0f, 20.0f}, {-30.0f, 20.0f}, {-30.0f, 20.0f}, {-30.0f, 20.0f}, {-30.0f, 20.0f}, {-30.0f, 20.0f}};
constexpr float SOFT_NECK_TILT_DEG[6][2] = {{-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}};
constexpr float SOFT_HEAD_YAW_DEG[6][2] = {{-60.0f, 60.0f}, {-60.0f, 60.0f}, {-60.0f, 60.0f}, {-60.0f, 60.0f}, {-60.0f, 60.0f}, {-60.0f, 60.0f}};
constexpr float SOFT_APPROACH_ZONE_DEG = 10.0f;    // speed cap zone before each soft limit
constexpr float SOFT_APPROACH_SPEED_FRAC = 0.30f;  // of the servo's no-load speed
// coupled limit: hip adduction with the other leg straight (AK45 knee blocks meet; skin-on, rounded down to 0.5 deg)
constexpr float COUPLED_HIP_ADD_OTHER_LEG_DEG[6] = {9.0f, 9.5f, 12.5f, 13.0f, 15.5f, 14.5f};
```
<!-- JOINT_STOPS:END -->

## 4. Stop hardware (`cad/joint_stops.scad`)

The same three-part set at every joint. Renders are committed in `docs/img/joint_stops/` by the manual "Render CAD images" workflow (`.github/workflows/render-images.yml`, run by hand; the repo's commit path takes text files only): one overview per size (`overview_<size>.png`), each M joint (`M_<joint>.png`), and the hip and shoulder layout context per size (`hip_context_<size>.png`, `shoulder_context_<size>.png`). **Status:** the committed set was rendered before Craig's 2026-12-10 decisions reached `cad/` (moved-out shoulder pivot, hip relief, raised neck), so the hip and shoulder context images show the old layout until the workflow is run again. The workflow does not render `neck_context_<size>.png`; that image has to be added to its loop (workflow owner). Regenerate by hand from `cad/` with, for example:

```
xvfb-run -a openscad --hardwarnings --colorscheme=Tomorrow --imgsize=1200,900 --viewall --autocenter -D 'size="M"' -D 'part="overview"' -D explode=14 joint_stops.scad -o overview_M.png
xvfb-run -a openscad --hardwarnings --colorscheme=Tomorrow --imgsize=900,900 --viewall --autocenter -D 'size="M"' -D 'part="set"' -D 'joint="hip_pitch"' -D explode=14 joint_stops.scad -o M_hip_pitch.png
xvfb-run -a openscad --hardwarnings --colorscheme=Tomorrow --imgsize=1000,1000 --camera=0,0,0,0,0,0,500 --viewall --autocenter --projection=o -D 'size="M"' -D 'part="hip_context"' joint_stops.scad -o hip_context_M.png
```

Context colours: grey pelvis bay (with the hip relief) or torso side, pink skin line, blue limb at 0°, green at the soft limit, red at the hard stop; the ghost in the shoulder context is the old 0.259 H / 2 pivot.

| Part | Side | What it is | Numbers |
| :--- | :--- | :--- | :--- |
| Ring | moving (under the servo horn) | Annulus clamped by the horn screws, carrying one hardened steel dowel as the lug | Lug radius by servo class (Jade's call; does not scale with s): MX-64AT and XM540 18 mm, XM430 16 mm, STS3215 14 mm, STS3032 10 mm. Dowel Ø5 / Ø5 / Ø4 / Ø3 mm. Ring 3 × s × wall_k thick |
| Plate with fence | fixed (servo case or parent bracket) | Annulus with a raised fence over the forbidden arc; the fence end faces are the rigid stops at the hard angle | Fence 6 / 6 / 5 / 4 mm tall; plate 3 × s × wall_k; three case screws (pattern TBD) |
| Pad | in a pocket in each fence end | Elastomer bumper, proud of the rigid face by the 3° bumper arc, 50 % maximum compression | Proud 0.52–0.94 mm, at least 2.0 mm thick |

All parts render with `openscad --hardwarnings` at every size, every joint (ring, plate and pad for 12 joints × 6 sizes, three context parts and the overview per size, and `cad/pelvis_bay.scad` bay and assembly at S, M, L, HD). The asserts fail the render if the fence arc is too short for the pad pockets or the travel plus the dowel exceeds one turn (the largest travel, shoulder pitch and roll, is 230–250° plus the dowel).

**Horn and case screw patterns** are not in the repo (ROBOTIS and Feetech drawings not read, `cad/dxl_servos.scad`), so the screw circles in the stop parts are placeholders, TBD.

## 5. Open design questions for Craig

The first five questions were answered on 2026-12-10, 12:15 AM PT (section 2a). New questions from applying them:

1. **Hip flexion to 120°.** The relief that fits the contents gives 91–103°. 120° needs the bigger relief of section 2a, which needs room behind the front wall over each thigh strip: move the pack (L, HD, HD-M only; at S and M it is in the rear pod), TinyBMS and converter decks back or up by the amounts in the table (11.9–23.5 mm at S, HD-S and M; up to 22.6 mm at HD-M, L and HD), or accept 91–103°. Conservative option applied: contents stay, 91–103°.
2. **S standing height. Closed 3:27 AM PT (Craig approved the data fix).** `cad/pelvis_bay.scad` now has the 6S core-set bay heights, so the S rise is 0.0 mm and S stands 449.0 mm tall (it was 491.0 mm with the 4S Rapid-on-end bay). The rises are S 0.0, HD-S 9.5, M 0.0, HD-M 14.5, L 3.5, HD 6.5 mm (section 2a). Still open for the CAD job: L and HD draw the 4S Nexus flat in `cad/pelvis_bay.scad`, not the 6S2P pack, so their drawn pack box is a stand-in. Applied: the rule as Craig decided, recomputed from the bay file.
3. **Height labels.** The size table keeps H (449 / 483 / 516 / 550 / 584 / 584 mm) as the scaling base for every body ratio; the standing heights in section 2a are H + rise. Rename the sizes by standing height, or keep H as the nominal label? Conservative option applied: H unchanged everywhere, the standing height reported here.

## 6. For the fabricator

- Pad elastomer and part (polyurethane or NBR sheet, about 80–90 Shore A, with a compression-set rating), cut to the pocket.
- Hardened steel dowels for the lugs, Ø5 / Ø4 / Ø3 mm (ISO 8734 class), length to the fence height plus the ring.
- Horn screw circle and case screw pattern per servo (read from the ROBOTIS and Feetech drawings), then set them in `cad/joint_stops.scad`.
- Print material for rings and plates (the frame resin, `docs/build/FAB_GUIDE.md`); the run-away peaks of 0.9–1.9 kN at the hip and shoulder (section 3.3) are for B34 to confirm or for the fabricator to answer with a metal plate.

## 7. Follow-ups (exact list) and why they are not done here

- **`firmware/include/joint_limits.h`** is the driver-layer header (Drivers 5/8, `b759d9a`). `python sim/joint_stops.py --firmware` updates its number tables in place from the six JSON files and leaves its code as it is; `test/firmware/test_joint_limits.py` checks it against section 3.4 and the section 3.2 skin column. Its tables now carry the new limits: hip-pitch flexion −103 / −96 / −101 / −92.5 / −98 / −91°, neck tilt ±45° at every size, hip-adduction coupled limit 9.0 / 9.8 / 12.5 / 13.0 / 15.5 / 14.5°, shoulder minimum abduction 0° (the pivots moved out). Wiring into the servo loop: `firmware/include/config.h` and the servo loop are being edited by the AK45-10 firmware job. To wire it in: `#include "joint_limits.h"` in `config.h`, a compile-time size index (0 S, 1 HD-S, 2 M, 3 HD-M, 4 L, 5 HD), clamp every joint target to `SOFT_<JOINT>_DEG[size]` (left side; mirror roll, yaw and deviation on the right), the approach speed cap, and the hip-adduction coupled limit.
- **`sim/mujoco/build_model.py` ROM: done by sim step 5 (`5d5dcba`)**, which reads the per-size soft limits from `docs/mechanical/joint_stops/joint_stops_<size>.json`. Still open for the sim job: `sh_w` becomes the moved-out pivot spacing (134.76 / 153.58 / 152.21 / 171.03 / 169.84 / 179.84 mm, `layout.sh_y` × 2 in the JSON) instead of 0.259 H; `neck_z` = torso_h + 25 + rise (42.0 / 9.5 / 17.0 / 1.5 / 1.0 / 3.0 mm) with the head keeping its height (`head_top` + rise); then pytest and the standing check re-run.
- **Shoulder yaw sign (sim): fixed by sim step 5 (`5d5dcba`).** The left `shoulder_yaw` range is now `-(ROM["sh_ir"]), (ROM["sh_er"])` before the JSON soft limits are applied.
- `cad/pelvis_bay.scad` has no HD-S or HD-M row yet; its `HIP_RELIEF` table already carries them (HD-S and HD-M contents not drawn: every content box taken to span the thigh strip; the HD-S 6S1P pack box is TBD). The generator's HD-M bay height is 145.0 mm since 3:27 AM PT.
- Run-away loads for all six sizes come from the MuJoCo model built by `sim/mujoco/build_model.py` (default mass model). That model now places the AK45-10 knee block, the drawn ankles and the rear pod from `sim/sim_mass.py` (`docs/sim/SIM_MASS.md`), which answers that file's note that the leg subtree inertias were low. Re-running `--write` on 2026-12-10 at about 1:30 AM PT changed the stored inertias by −1.9 % to +1.0 % (hip pitch: S 0.0285 → 0.0288, M 0.0448 → 0.0451, HD 0.0815 → 0.0800 kg·m²), so the stored tables already carried that mass. Each JSON records its `inertia_source` (model total, mid case).

## 8. Approved targets for the full articulation (Craig, 2026-12-10, 5:04 PM PT pick 8 and 5:23 PM PT pick 12; firmware after the bench)

These are **targets**, not limits in force: the joint-stop numbers above, the generated block and the firmware are unchanged until the parts are built and benched (`docs/articulation/ARTICULATION_BENCH.md`). Sizing: `docs/articulation/`.

| Joint | Target | Sizes | Source | Bench |
| :--- | :--- | :--- | :--- | :--- |
| Hip flexion | 120° | S, M, HD-M, L, HD | AAOS; `docs/articulation/LEGS.md` section 3 (relief cuts and the content moves) | B66 |
| Hip flexion | **105°** (size-specific; Craig pick 12) | HD-S | pack moved back 13.575 mm, all the bay allows; 120° would need 23.7 mm; revisit if chores return (`docs/OPEN_FLAGS.md` E74) | B66 |
| Head yaw | ±80° (firmware 60 → 80°) | all | `docs/articulation/NECK_HEAD_GIRDLE.md` section 2 | B68 |
| Subtalar | inversion 35° / eversion 15° (42.4° / 19.3° about the 40° oblique axis) | all | `docs/articulation/LEGS.md` section 1 | B64 |
| Waist yaw | ±45° (plus hip yaw ±45° = ±90° torso) | all | `docs/articulation/SPINE.md` section 1 | B60 |
| Spine pitch | flexion 45° / extension 20° | where built | `docs/articulation/SPINE.md` section 2 | B61 |
| Neck roll | ±30° | all | `docs/articulation/NECK_HEAD_GIRDLE.md` section 1 | B67 |
| Shoulder girdle | elevation 30° / depression 8°, protraction ±25° | where built | `docs/articulation/NECK_HEAD_GIRDLE.md` section 3 | B69 |
| Finger splay | index, ring, little 0–20°; middle ±10° (coupled through the fan at S, HD-S, M) | all | `docs/articulation/HANDS_WRISTS.md` section 4, `docs/articulation/CHEST_AND_ARMS.md` section 4 | B71 |
| Finger DIP | coupled to PIP at 0.9 (90° at PIP 100°) | S, HD-S, M | `docs/articulation/CHEST_AND_ARMS.md` section 4 | B71 |
| Knee twist | ±15° passive, hard stops ±17°; locked in walk mode (pick 9) | all | `docs/articulation/LEGS.md` section 2 | B65 |
