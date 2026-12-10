# JOINT_STOPS.md — real hard and soft stops for the joints that used human stand-in ranges

Written 2026-12-09 (Craig-approved follow-up, 11:28 PM PT; scope widened to every size at 11:46 PM PT). **Status: design and estimate only. Nothing here is measured.** Generator: `sim/joint_stops.py` (numbers, per-size JSON `docs/joint_stops_S.json` … `docs/joint_stops_HD.json`, the generated block in section 3); CAD: `cad/joint_stops.scad` with its generated table `cad/joint_stops_data.scad`; renders generated from `cad/joint_stops.scad` (section 4); bench tests B33–B36 in `docs/BENCH_PROCEDURES.md`; design choices in `docs/DECISIONS.md` (2026-12-09, joint stops).

## 1. Scope

| Joint group | Joints | In this document |
| :--- | :--- | :--- |
| Hips | pitch, roll, yaw | yes |
| Shoulders | pitch, roll, yaw | yes |
| Elbow, forearm | elbow, forearm roll | yes |
| Wrist | flex, deviation | yes |
| Neck | neck tilt, head yaw | yes |
| Ankle | pitch, roll | **no**: drawn by the separate ankle CAD job (stops at 20° up / 50° down, stock and 2.5 : 1). Referenced only; the ankle rows in `sim/mujoco/build_model.py` stay as they are until that job lands |
| Knee | flexion 0–135° (`cad/femur_knee.scad`) | **no**: it changes with the AK45-10 knee block of another job; the knee numbers used here (spring-assisted cap 100°, release to 135°, second spring 60 / 56 / 52°) are unchanged |
| Toes, fingers, thumb | MTP, MCP / PIP / DIP, CMC / MCP / IP, opposition | no: already stopped in `cad/toe_joint.scad`, `cad/finger_joint.scad`, `firmware/include/hand_config.h` |

Sizes: S (s 1.00), HD-S (1.075), M (1.15, the reference size), HD-M (1.225), L (1.30), HD (1.30, wall_k 1.5). HD-S and HD-M are not yet in `sim/variants.py` or `cad/pelvis_bay.scad`, so `sim/joint_stops.py` carries their s, H, wall_k and pelvis core-set height (HD-S 123.1 mm with the 6S1P pack, `docs/POWER_6S.md`; HD-M 131.5 mm, `docs/SIZE_LADDER_PROPOSAL.md` section 10).

## 2. Method

**Sweep.** Each joint is swept alone in its plane of motion, the other joints at zero, in 0.25° steps (the point-sampled signed-distance method of `sim/unit1_sim.py`). Two clearances are checked at every angle:
- bare frame: at least 0.5 mm between parts (`docs/DIMENSION_SHEET.md` section 4a, the locked bare-frame rule);
- skin-on: the two skins (3 mm Standard, Craig-approved; 5 mm Heavy at HD, HD-S and HD-M, `sim/variants.py`) may touch and compress to half their thickness (Dragon Skin 10, Shore 10A). **Jade's call for Craig's review**; a no-touch rule would give smaller ranges at the skin-limited joints.

**Stop rule (Jade's call for Craig's review).**
- soft limit (firmware) = the smallest of: the AAOS target, the skin-on contact angle, the bare-frame contact angle minus 5°; rounded down to 0.5°;
- bumper (first pad contact) = soft + 2°;
- hard stop (rigid) = soft + 5°: the 5° buffer the repo already uses (`ANGLE_BUFFER_DEG` in `sim/unit1_sim.py`). By construction the hard stop is never past the bare-frame contact angle.

**What sets a hard stop and what does not.** A hard stop covers the joint's own range and any clash with its parent that happens whatever the other joints do. Clashes that depend on another joint's angle (leg against leg, arm against torso when the shoulder pitch changes) are **firmware coupled limits** (section 3.2), not hard stops: a hard stop at the coupled value would forbid useful poses (for example crossing the arm in front of the chest).

**Layout (what is drawn and what is assumed).** Drawn and used: the femur bar and its pocket (`cad/unit1_master.scad`), the knee servo case (X540, `cad/dxl_servos.scad`), the knee-assist anchor (`cad/knee_assist.scad`), the pelvis bay shell (`cad/pelvis_bay.scad`), the palm and forefoot sizes. Not drawn, taken from the sim layout (`sim/mujoco/build_model.py`: `cad/dock.scad` body ratios) and labelled ESTIMATE in each JSON (`layout_notes`):
- hip pitch axis 23.6 mm below the pelvis bay's outer floor (MX-64 half width 20.1 + 3 mm pocket wall + 0.5 mm): the least that clears the hip pitch servo case; **Jade's call**. The hip-to-pelvis interface is not drawn, and the committed stacked hip blocks and the pelvis bay claim the same space above the hip plane; the bay is used as the obstacle because it is the larger envelope;
- the knee servo stands 26 mm proud of the femur's **posterior** face (the knee-assist anchor is on the front face); the knee-assist anchor (11 mm proud, 44 mm long) ends 14 mm above the knee;
- tibia, upper arm and forearm are the 31 s × 22 s bar of the sim, pivot 10 s from the bar end as at the knee; the elbow STS3215 is proud on the upper arm's posterior face (**Jade's call**, so elbow flexion keeps its range);
- shoulder joint at y = 0.259 H / 2, z = 0.288 H; upper-arm bar from 10 s below the roll axis; head box 0.11 H × 0.086 H from the neck-tilt axis 25 mm above the shoulder line (all sim ESTIMATES).

**Headline findings (design questions for Craig, section 5).**
1. **Shoulder.** At every size the hanging upper arm overlaps the torso / pelvis-bay side by 2.2–3.3 mm at shoulder roll 0 (bare). The arms cannot hang straight down until the torso shell is narrowed or the shoulder pivot moves out (section 3.2).
2. **Hip flexion** is set by the thigh's front face meeting the pelvis bay's front-bottom edge: soft 91–102.5° against the 120° target (M 98.5°). Sitting (90° hip, 90° knee) works at every size; a deep squat with forward lean past about 100° is only reached at S (soft 102.5°). The knee angle does not change it (same contact at knee 90° and 135°): the thigh is the binding part.
3. **Pelvis bay height vs the neck.** With the hip servo under it, the bay's top rises above the shoulder line at S (+46.3 mm, already flagged in `cad/pelvis_bay.scad`), HD-S (+10.6) and M (+19.0). If the bay stays that tall, the head meets it at 0–21° of neck flexion. The neck stops below assume the bay is kept below the shoulder line.
4. **Elbow 150°** needs the forearm's full section to start 56.75–76.5 mm (skin-on) from the elbow pivot, the first part being a narrow tongue in the upper-arm clevis. With a knee-style 31.5 s setback the elbow would stop at about 133–137° skin-on.

## 3. Results

<!-- JOINT_STOPS:BEGIN (generated by sim/joint_stops.py --doc) -->
### 3.1 Stops per size (degrees; soft = firmware limit, bumper = first pad contact, hard = rigid stop)

Bare = first angle with less than 0.5 mm bare-frame gap; skin = first angle where the two skins pass 50 % compression; "none" = no contact up to the sweep end (target + 30° or more). All values are estimates from the layout in section 2.

#### S (s = 1, H = 449 mm, wall_k = 1, skin 3 mm)

| Joint | Direction | Target | Soft | Bumper | Hard | Bare contact | Skin contact | Binding | Limiting factor |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| Hip pitch | flexion | 120 | **102.5** | 104.5 | **107.5** | 107.5 | 104.0 | bare-frame contact - 5 deg | thigh front face vs pelvis bay front-bottom edge |
| Hip pitch | extension | 30 | **30** | 32 | **35** | 66.5 | 63.0 | target (AAOS human range) | knee servo (posterior) vs pelvis bay rear-bottom edge |
| Hip roll | abduction | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none in the chain (thigh top passes below the bay) |
| Hip roll | adduction | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | none in the chain; the other leg is a firmware coupled limit |
| Hip yaw | external rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); Dynamixel cable service loop sized to the hard stop |
| Hip yaw | internal rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); Dynamixel cable service loop sized to the hard stop |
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
| Neck tilt | flexion | 45 | **45** | 47 | **50** | 83.0 | 63.0 | target (AAOS human range) | head chin edge vs torso top (shoulder line) |
| Neck tilt | extension | 45 | **45** | 47 | **50** | 83.0 | 63.0 | target (AAOS human range) | head back edge vs torso top (shoulder line) |
| Head yaw | left | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |
| Head yaw | right | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |

#### HD-S (s = 1.075, H = 483 mm, wall_k = 1.5, skin 5 mm)

| Joint | Direction | Target | Soft | Bumper | Hard | Bare contact | Skin contact | Binding | Limiting factor |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| Hip pitch | flexion | 120 | **95.5** | 97.5 | **100.5** | 101.2 | 95.5 | skin-on contact | thigh front face vs pelvis bay front-bottom edge |
| Hip pitch | extension | 30 | **30** | 32 | **35** | 64.5 | 58.0 | target (AAOS human range) | knee servo (posterior) vs pelvis bay rear-bottom edge |
| Hip roll | abduction | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none in the chain (thigh top passes below the bay) |
| Hip roll | adduction | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | none in the chain; the other leg is a firmware coupled limit |
| Hip yaw | external rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); Dynamixel cable service loop sized to the hard stop |
| Hip yaw | internal rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); Dynamixel cable service loop sized to the hard stop |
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
| Neck tilt | flexion | 45 | **45** | 47 | **50** | 67.5 | 49.0 | target (AAOS human range) | head chin edge vs torso top (shoulder line) |
| Neck tilt | extension | 45 | **45** | 47 | **50** | 67.5 | 49.0 | target (AAOS human range) | head back edge vs torso top (shoulder line) |
| Head yaw | left | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |
| Head yaw | right | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |

#### M (s = 1.15, H = 516 mm, wall_k = 1, skin 3 mm)

| Joint | Direction | Target | Soft | Bumper | Hard | Bare contact | Skin contact | Binding | Limiting factor |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| Hip pitch | flexion | 120 | **98.5** | 100.5 | **103.5** | 103.5 | 100.5 | bare-frame contact - 5 deg | thigh front face vs pelvis bay front-bottom edge |
| Hip pitch | extension | 30 | **30** | 32 | **35** | 65.5 | 62.5 | target (AAOS human range) | knee servo (posterior) vs pelvis bay rear-bottom edge |
| Hip roll | abduction | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none in the chain (thigh top passes below the bay) |
| Hip roll | adduction | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | none in the chain; the other leg is a firmware coupled limit |
| Hip yaw | external rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); Dynamixel cable service loop sized to the hard stop |
| Hip yaw | internal rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); Dynamixel cable service loop sized to the hard stop |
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
| Neck tilt | flexion | 45 | **45** | 47 | **50** | 59.8 | 51.0 | target (AAOS human range) | head chin edge vs torso top (shoulder line) |
| Neck tilt | extension | 45 | **45** | 47 | **50** | 59.8 | 51.0 | target (AAOS human range) | head back edge vs torso top (shoulder line) |
| Head yaw | left | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |
| Head yaw | right | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |

#### HD-M (s = 1.225, H = 550 mm, wall_k = 1.5, skin 5 mm)

| Joint | Direction | Target | Soft | Bumper | Hard | Bare contact | Skin contact | Binding | Limiting factor |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| Hip pitch | flexion | 120 | **92** | 94 | **97** | 97.8 | 92.2 | skin-on contact | thigh front face vs pelvis bay front-bottom edge |
| Hip pitch | extension | 30 | **30** | 32 | **35** | 63.0 | 57.5 | target (AAOS human range) | knee servo (posterior) vs pelvis bay rear-bottom edge |
| Hip roll | abduction | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none in the chain (thigh top passes below the bay) |
| Hip roll | adduction | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | none in the chain; the other leg is a firmware coupled limit |
| Hip yaw | external rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); Dynamixel cable service loop sized to the hard stop |
| Hip yaw | internal rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); Dynamixel cable service loop sized to the hard stop |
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
| Neck tilt | flexion | 45 | **41.5** | 43.5 | **46.5** | 54.2 | 41.5 | skin-on contact | head chin edge vs torso top (shoulder line) |
| Neck tilt | extension | 45 | **41.5** | 43.5 | **46.5** | 54.2 | 41.5 | skin-on contact | head back edge vs torso top (shoulder line) |
| Head yaw | left | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |
| Head yaw | right | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |

#### L (s = 1.3, H = 584 mm, wall_k = 1, skin 3 mm)

| Joint | Direction | Target | Soft | Bumper | Hard | Bare contact | Skin contact | Binding | Limiting factor |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| Hip pitch | flexion | 120 | **95** | 97 | **100** | 100.2 | 97.5 | bare-frame contact - 5 deg | thigh front face vs pelvis bay front-bottom edge |
| Hip pitch | extension | 30 | **30** | 32 | **35** | 65.5 | 62.5 | target (AAOS human range) | knee servo (posterior) vs pelvis bay rear-bottom edge |
| Hip roll | abduction | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none in the chain (thigh top passes below the bay) |
| Hip roll | adduction | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | none in the chain; the other leg is a firmware coupled limit |
| Hip yaw | external rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); Dynamixel cable service loop sized to the hard stop |
| Hip yaw | internal rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); Dynamixel cable service loop sized to the hard stop |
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
| Neck tilt | flexion | 45 | **43** | 45 | **48** | 49.8 | 43.2 | skin-on contact | head chin edge vs torso top (shoulder line) |
| Neck tilt | extension | 45 | **43** | 45 | **48** | 49.8 | 43.2 | skin-on contact | head back edge vs torso top (shoulder line) |
| Head yaw | left | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |
| Head yaw | right | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |

#### HD (s = 1.3, H = 584 mm, wall_k = 1.5, skin 5 mm)

| Joint | Direction | Target | Soft | Bumper | Hard | Bare contact | Skin contact | Binding | Limiting factor |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| Hip pitch | flexion | 120 | **91** | 93 | **96** | 96.2 | 91.0 | skin-on contact | thigh front face vs pelvis bay front-bottom edge |
| Hip pitch | extension | 30 | **30** | 32 | **35** | 62.5 | 57.2 | target (AAOS human range) | knee servo (posterior) vs pelvis bay rear-bottom edge |
| Hip roll | abduction | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none in the chain (thigh top passes below the bay) |
| Hip roll | adduction | 30 | **30** | 32 | **35** | none | none | target (AAOS human range) | none in the chain; the other leg is a firmware coupled limit |
| Hip yaw | external rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); Dynamixel cable service loop sized to the hard stop |
| Hip yaw | internal rotation | 45 | **45** | 47 | **50** | none | none | target (AAOS human range) | none (thigh top is below the bay); Dynamixel cable service loop sized to the hard stop |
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
| Neck tilt | flexion | 45 | **38.5** | 40.5 | **43.5** | 49.8 | 38.8 | skin-on contact | head chin edge vs torso top (shoulder line) |
| Neck tilt | extension | 45 | **38.5** | 40.5 | **43.5** | 49.8 | 38.8 | skin-on contact | head back edge vs torso top (shoulder line) |
| Head yaw | left | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |
| Head yaw | right | 60 | **60** | 62 | **65** | none | none | target (AAOS human range) | target; head turns above the neck, nothing in its plane; eye / camera cable loop |

### 3.2 Requirements on undrawn brackets and coupled (pose-dependent) limits

| Item | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Hip axis below the pelvis bay floor (mm) | 23.6 | 23.6 | 23.6 | 23.6 | 23.6 | 23.6 |
| Bay top above the hip axis vs shoulder line (mm) | 175.6 / 129.3 | 149.7 / 139.1 | 167.6 / 148.6 | 158.1 / 158.4 | 142.6 / 168.2 | 143.6 / 168.2 |
| Hip flexion skin contact, knee 90° / 135° (deg) | 104.0 / 104.0 | 95.5 / 95.5 | 100.5 / 100.5 | 92.2 / 92.2 | 97.5 / 97.5 | 91.0 / 91.0 |
| Hip adduction vs the other (straight) leg, bare / skin (deg): firmware coupled limit | 18.8 / 17.5 | 18.8 / 16.5 | 21.8 / 20.5 | 21.0 / 19.0 | 24.0 / 23.0 | 22.2 / 20.2 |
| Hip yaw: gap between the two swept thighs (mm, bare) | 4.1 | 3.7 | 13.9 | 12.7 | 23.9 | 17.3 |
| Shoulder: upper-arm gap to the torso / bay side at roll 0 (mm, bare; negative = overlap) | -2.23 | -3.24 | -2.28 | -3.29 | -2.29 | -3.29 |
| Shoulder: minimum abduction to clear it, bare / skin (deg): firmware coupled limit | 13.50 / 23.50 | 16.75 / 32.25 | 12.25 / 21.00 | 15.00 / 29.00 | 11.00 / 19.00 | 14.25 / 27.75 |
| Shoulder: torso half-width that lets the arm hang at roll 0, bare / skin (mm) | 42.1 / 36.6 | 45.4 / 35.9 | 48.5 / 43.0 | 51.7 / 42.2 | 55.0 / 49.5 | 55.0 / 45.5 |
| Elbow: forearm near-face setback for 150° soft, bare / skin (mm) | 51.00 / 56.75 | 54.75 / 65.25 | 58.25 / 64.25 | 62.00 / 72.75 | 65.75 / 71.75 | 65.75 / 76.50 |
| Elbow: contact with the knee-style setback 31.5 s, bare / skin (deg) | 140.8 / 136.0 | 140.8 / 133.0 | 140.8 / 136.8 | 141.0 / 134.0 | 141.0 / 137.2 | 141.0 / 134.5 |
| Wrist flex: palm wrist-face setback, bare / skin (mm) | 15.50 / 18.00 | 16.50 / 21.00 | 17.75 / 20.25 | 18.75 / 23.25 | 20.00 / 22.50 | 20.00 / 24.50 |
| Wrist deviation: palm wrist-face setback, bare / skin (mm) | 17.75 / 20.25 | 19.00 / 23.50 | 20.25 / 22.75 | 21.50 / 26.00 | 22.75 / 25.25 | 22.75 / 27.25 |
| Neck flexion skin contact if the bay rises above the shoulder line (deg) | 0.0 | 20.8 | 6.2 | none | none | none |

### 3.3 Stop loads (ESTIMATE)

Stall = the servo's stall torque at the 11.5 V / 6 V rail (`sim/mujoco/servos.py`) pushing the dowel at the lug radius. Run-away = the joint arriving at no-load speed with the subtree inertia about its axis (MuJoCo model, mid mass case, zero pose); the pad absorbs it over the 3° bumper arc (linear pad: peak = stall force + 2 KE / travel). Capped = the same with the firmware approach cap (30 % of no-load speed in the last 10° before a soft limit). HD-S and HD-M: no MuJoCo model row yet, run-away TBD.

#### S

| Joint | Servo | Lug r (mm) | Stall into stop (N) | Inertia (kg·m²) | Run-away KE (mJ) | Run-away peak (N) | Capped KE (mJ) | Capped peak (N) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hip pitch | MX-64AT | 18 | 318 | 0.0237 | 470.5 | 1316 | 42.3 | 408 |
| Hip roll | XM540-W270-T | 18 | 570 | 0.0238 | 109.0 | 802 | 9.8 | 591 |
| Hip yaw | XM430-W350-T | 16 | 246 | 0.0004 | 4.4 | 256 | 0.4 | 247 |
| Shoulder roll | MX-64AT | 18 | 318 | 0.0153 | 303.6 | 962 | 27.3 | 376 |
| Shoulder pitch | MX-64AT | 18 | 318 | 0.0154 | 306.1 | 968 | 27.6 | 376 |
| Shoulder yaw | XM430-W350-T | 16 | 246 | 0.0001 | 0.8 | 248 | 0.1 | 246 |
| Elbow | STS3215 | 14 | 116 | 0.0038 | 36.7 | 216 | 3.3 | 125 |
| Forearm roll | STS3032 | 10 | 44 | 0.0000 | 1.9 | 51 | 0.2 | 45 |
| Wrist flex | STS3032 | 10 | 44 | 0.0003 | 16.9 | 109 | 1.5 | 50 |
| Wrist deviation | STS3032 | 10 | 44 | 0.0003 | 18.1 | 113 | 1.6 | 50 |
| Neck tilt | STS3215 | 14 | 116 | 0.0002 | 2.2 | 122 | 0.2 | 116 |
| Head yaw | STS3032 | 10 | 44 | 0.0001 | 3.9 | 59 | 0.4 | 45 |

#### HD-S

| Joint | Servo | Lug r (mm) | Stall into stop (N) | Inertia (kg·m²) | Run-away KE (mJ) | Run-away peak (N) | Capped KE (mJ) | Capped peak (N) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hip pitch | MX-64AT | 18 | 318 | none | none | none | none | none |
| Hip roll | XM540-W270-T | 18 | 570 | none | none | none | none | none |
| Hip yaw | XM430-W350-T | 16 | 246 | none | none | none | none | none |
| Shoulder roll | MX-64AT | 18 | 318 | none | none | none | none | none |
| Shoulder pitch | MX-64AT | 18 | 318 | none | none | none | none | none |
| Shoulder yaw | XM430-W350-T | 16 | 246 | none | none | none | none | none |
| Elbow | STS3215 | 14 | 116 | none | none | none | none | none |
| Forearm roll | STS3032 | 10 | 44 | none | none | none | none | none |
| Wrist flex | STS3032 | 10 | 44 | none | none | none | none | none |
| Wrist deviation | STS3032 | 10 | 44 | none | none | none | none | none |
| Neck tilt | STS3215 | 14 | 116 | none | none | none | none | none |
| Head yaw | STS3032 | 10 | 44 | none | none | none | none | none |

#### M

| Joint | Servo | Lug r (mm) | Stall into stop (N) | Inertia (kg·m²) | Run-away KE (mJ) | Run-away peak (N) | Capped KE (mJ) | Capped peak (N) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hip pitch | MX-64AT | 18 | 318 | 0.0377 | 750.2 | 1910 | 67.5 | 461 |
| Hip roll | XM540-W270-T | 18 | 570 | 0.0379 | 173.3 | 938 | 15.6 | 603 |
| Hip yaw | XM430-W350-T | 16 | 246 | 0.0005 | 5.8 | 260 | 0.5 | 247 |
| Shoulder roll | MX-64AT | 18 | 318 | 0.0274 | 543.9 | 1472 | 49.0 | 422 |
| Shoulder pitch | MX-64AT | 18 | 318 | 0.0275 | 546.0 | 1477 | 49.1 | 422 |
| Shoulder yaw | XM430-W350-T | 16 | 246 | 0.0001 | 1.4 | 249 | 0.1 | 246 |
| Elbow | STS3215 | 14 | 116 | 0.0069 | 67.1 | 299 | 6.0 | 132 |
| Forearm roll | STS3032 | 10 | 44 | 0.0000 | 3.4 | 57 | 0.3 | 45 |
| Wrist flex | STS3032 | 10 | 44 | 0.0005 | 33.5 | 172 | 3.0 | 56 |
| Wrist deviation | STS3032 | 10 | 44 | 0.0005 | 36.1 | 182 | 3.2 | 57 |
| Neck tilt | STS3215 | 14 | 116 | 0.0004 | 3.4 | 125 | 0.3 | 116 |
| Head yaw | STS3032 | 10 | 44 | 0.0001 | 5.5 | 65 | 0.5 | 46 |

#### HD-M

| Joint | Servo | Lug r (mm) | Stall into stop (N) | Inertia (kg·m²) | Run-away KE (mJ) | Run-away peak (N) | Capped KE (mJ) | Capped peak (N) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hip pitch | MX-64AT | 18 | 318 | none | none | none | none | none |
| Hip roll | XM540-W270-T | 18 | 570 | none | none | none | none | none |
| Hip yaw | XM430-W350-T | 16 | 246 | none | none | none | none | none |
| Shoulder roll | MX-64AT | 18 | 318 | none | none | none | none | none |
| Shoulder pitch | MX-64AT | 18 | 318 | none | none | none | none | none |
| Shoulder yaw | XM430-W350-T | 16 | 246 | none | none | none | none | none |
| Elbow | STS3215 | 14 | 116 | none | none | none | none | none |
| Forearm roll | STS3032 | 10 | 44 | none | none | none | none | none |
| Wrist flex | STS3032 | 10 | 44 | none | none | none | none | none |
| Wrist deviation | STS3032 | 10 | 44 | none | none | none | none | none |
| Neck tilt | STS3215 | 14 | 116 | none | none | none | none | none |
| Head yaw | STS3032 | 10 | 44 | none | none | none | none | none |

#### L

| Joint | Servo | Lug r (mm) | Stall into stop (N) | Inertia (kg·m²) | Run-away KE (mJ) | Run-away peak (N) | Capped KE (mJ) | Capped peak (N) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hip pitch | MX-64AT | 18 | 318 | 0.0581 | 1154.8 | 2768 | 103.9 | 538 |
| Hip roll | XM540-W270-T | 18 | 570 | 0.0582 | 266.2 | 1135 | 24.0 | 621 |
| Hip yaw | XM430-W350-T | 16 | 246 | 0.0007 | 7.8 | 264 | 0.7 | 248 |
| Shoulder roll | MX-64AT | 18 | 318 | 0.0461 | 916.4 | 2262 | 82.5 | 493 |
| Shoulder pitch | MX-64AT | 18 | 318 | 0.0461 | 917.5 | 2265 | 82.6 | 493 |
| Shoulder yaw | XM430-W350-T | 16 | 246 | 0.0002 | 2.3 | 251 | 0.2 | 246 |
| Elbow | STS3215 | 14 | 116 | 0.0119 | 115.1 | 430 | 10.4 | 144 |
| Forearm roll | STS3032 | 10 | 44 | 0.0001 | 5.8 | 66 | 0.5 | 46 |
| Wrist flex | STS3032 | 10 | 44 | 0.0009 | 60.9 | 277 | 5.5 | 65 |
| Wrist deviation | STS3032 | 10 | 44 | 0.0010 | 65.7 | 295 | 5.9 | 67 |
| Neck tilt | STS3215 | 14 | 116 | 0.0005 | 5.0 | 129 | 0.5 | 117 |
| Head yaw | STS3032 | 10 | 44 | 0.0001 | 7.6 | 73 | 0.7 | 47 |

#### HD

| Joint | Servo | Lug r (mm) | Stall into stop (N) | Inertia (kg·m²) | Run-away KE (mJ) | Run-away peak (N) | Capped KE (mJ) | Capped peak (N) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hip pitch | MX-64AT | 18 | 318 | 0.0707 | 1406.2 | 3302 | 126.6 | 586 |
| Hip roll | XM540-W270-T | 18 | 570 | 0.0708 | 323.9 | 1258 | 29.2 | 632 |
| Hip yaw | XM430-W350-T | 16 | 246 | 0.0009 | 9.7 | 269 | 0.9 | 248 |
| Shoulder roll | MX-64AT | 18 | 318 | 0.0532 | 1058.8 | 2565 | 95.3 | 520 |
| Shoulder pitch | MX-64AT | 18 | 318 | 0.0533 | 1059.5 | 2566 | 95.4 | 520 |
| Shoulder yaw | XM430-W350-T | 16 | 246 | 0.0003 | 2.8 | 252 | 0.2 | 246 |
| Elbow | STS3215 | 14 | 116 | 0.0131 | 127.0 | 462 | 11.4 | 147 |
| Forearm roll | STS3032 | 10 | 44 | 0.0001 | 6.1 | 67 | 0.5 | 46 |
| Wrist flex | STS3032 | 10 | 44 | 0.0010 | 64.2 | 289 | 5.8 | 66 |
| Wrist deviation | STS3032 | 10 | 44 | 0.0010 | 69.3 | 309 | 6.2 | 68 |
| Neck tilt | STS3215 | 14 | 116 | 0.0006 | 5.4 | 130 | 0.5 | 117 |
| Head yaw | STS3032 | 10 | 44 | 0.0001 | 8.2 | 75 | 0.7 | 47 |

### 3.4 Firmware soft-limit constants (spec; not yet in `firmware/include/config.h`)

Degrees, sim sign convention for the LEFT side (`sim/mujoco/build_model.py` header); the right side mirrors roll, yaw and deviation. `{min, max}` per joint, in the order S, HD-S, M, HD-M, L, HD.

```cpp
// Unit-1 joint soft limits (docs/JOINT_STOPS.md section 3.4; generated). Hard stops are 5 deg beyond each value.
// index: 0 S, 1 HD-S, 2 M, 3 HD-M, 4 L, 5 HD
constexpr float SOFT_HIP_PITCH_DEG[6][2] = {{-102.5f, 30.0f}, {-95.5f, 30.0f}, {-98.5f, 30.0f}, {-92.0f, 30.0f}, {-95.0f, 30.0f}, {-91.0f, 30.0f}};
constexpr float SOFT_HIP_ROLL_DEG[6][2] = {{-30.0f, 45.0f}, {-30.0f, 45.0f}, {-30.0f, 45.0f}, {-30.0f, 45.0f}, {-30.0f, 45.0f}, {-30.0f, 45.0f}};
constexpr float SOFT_HIP_YAW_DEG[6][2] = {{-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}};
constexpr float SOFT_SHOULDER_ROLL_DEG[6][2] = {{-40.0f, 180.0f}, {-40.0f, 180.0f}, {-40.0f, 180.0f}, {-40.0f, 180.0f}, {-40.0f, 180.0f}, {-40.0f, 180.0f}};
constexpr float SOFT_SHOULDER_PITCH_DEG[6][2] = {{-180.0f, 60.0f}, {-180.0f, 60.0f}, {-180.0f, 60.0f}, {-180.0f, 60.0f}, {-180.0f, 60.0f}, {-180.0f, 60.0f}};
constexpr float SOFT_SHOULDER_YAW_DEG[6][2] = {{-70.0f, 90.0f}, {-70.0f, 90.0f}, {-70.0f, 90.0f}, {-70.0f, 90.0f}, {-70.0f, 90.0f}, {-70.0f, 90.0f}};
constexpr float SOFT_ELBOW_DEG[6][2] = {{-150.0f, 0.0f}, {-150.0f, 0.0f}, {-150.0f, 0.0f}, {-150.0f, 0.0f}, {-150.0f, 0.0f}, {-150.0f, 0.0f}};
constexpr float SOFT_FOREARM_ROLL_DEG[6][2] = {{-80.0f, 80.0f}, {-80.0f, 80.0f}, {-80.0f, 80.0f}, {-80.0f, 80.0f}, {-80.0f, 80.0f}, {-80.0f, 80.0f}};
constexpr float SOFT_WRIST_FLEX_DEG[6][2] = {{-80.0f, 70.0f}, {-80.0f, 70.0f}, {-80.0f, 70.0f}, {-80.0f, 70.0f}, {-80.0f, 70.0f}, {-80.0f, 70.0f}};
constexpr float SOFT_WRIST_DEV_DEG[6][2] = {{-30.0f, 20.0f}, {-30.0f, 20.0f}, {-30.0f, 20.0f}, {-30.0f, 20.0f}, {-30.0f, 20.0f}, {-30.0f, 20.0f}};
constexpr float SOFT_NECK_TILT_DEG[6][2] = {{-45.0f, 45.0f}, {-45.0f, 45.0f}, {-45.0f, 45.0f}, {-41.5f, 41.5f}, {-43.0f, 43.0f}, {-38.5f, 38.5f}};
constexpr float SOFT_HEAD_YAW_DEG[6][2] = {{-60.0f, 60.0f}, {-60.0f, 60.0f}, {-60.0f, 60.0f}, {-60.0f, 60.0f}, {-60.0f, 60.0f}, {-60.0f, 60.0f}};
constexpr float SOFT_APPROACH_ZONE_DEG = 10.0f;    // speed cap zone before each soft limit
constexpr float SOFT_APPROACH_SPEED_FRAC = 0.30f;  // of the servo's no-load speed
```
<!-- JOINT_STOPS:END -->

## 4. Stop hardware (`cad/joint_stops.scad`)

The same three-part set at every joint. Renders (one overview per size, `overview_<size>.png`; each M joint, `M_<joint>.png`; the hip and shoulder layout context per size, `hip_context_<size>.png` and `shoulder_context_<size>.png`) are generated, not committed (the repo's commit path takes text files only). Regenerate them from `cad/` with, for example:

```
xvfb-run -a openscad --hardwarnings --colorscheme=Tomorrow --imgsize=1200,900 --viewall --autocenter -D 'size="M"' -D 'part="overview"' -D explode=14 joint_stops.scad -o overview_M.png
xvfb-run -a openscad --hardwarnings --colorscheme=Tomorrow --imgsize=900,900 --viewall --autocenter -D 'size="M"' -D 'part="set"' -D 'joint="hip_pitch"' -D explode=14 joint_stops.scad -o M_hip_pitch.png
xvfb-run -a openscad --hardwarnings --colorscheme=Tomorrow --imgsize=1000,1000 --camera=0,0,0,0,0,0,500 --viewall --autocenter --projection=o -D 'size="M"' -D 'part="hip_context"' joint_stops.scad -o hip_context_M.png
```

Context colours: grey pelvis bay (or torso side), pink skin line, blue limb at 0°, green at the soft limit, red at the hard stop.

| Part | Side | What it is | Numbers |
| :--- | :--- | :--- | :--- |
| Ring | moving (under the servo horn) | Annulus clamped by the horn screws, carrying one hardened steel dowel as the lug | Lug radius by servo class (Jade's call; does not scale with s): MX-64AT and XM540 18 mm, XM430 16 mm, STS3215 14 mm, STS3032 10 mm. Dowel Ø5 / Ø5 / Ø4 / Ø3 mm. Ring 3 × s × wall_k thick |
| Plate with fence | fixed (servo case or parent bracket) | Annulus with a raised fence over the forbidden arc; the fence end faces are the rigid stops at the hard angle | Fence 6 / 6 / 5 / 4 mm tall; plate 3 × s × wall_k; three case screws (pattern TBD) |
| Pad | in a pocket in each fence end | Elastomer bumper, proud of the rigid face by the 3° bumper arc, 50 % maximum compression | Proud 0.52–0.94 mm, at least 2.0 mm thick |

All parts render with `openscad --hardwarnings` at every size, every joint (228 renders: ring, plate and pad for 12 joints × 6 sizes, plus two context parts per size). The asserts fail the render if the fence arc is too short for the pad pockets or the travel plus the dowel exceeds one turn (the largest travel, shoulder pitch and roll, is 230–250° plus the dowel).

**Horn and case screw patterns** are not in the repo (ROBOTIS and Feetech drawings not read, `cad/dxl_servos.scad`), so the screw circles in the stop parts are placeholders, TBD.

## 5. Open design questions for Craig

1. **Shoulder vs torso width.** Options: (a) narrow the upper torso shell to the half-width in section 3.2 (M: 48.5 mm bare, 43.0 mm skin-on; the bay is 51.3 mm), which needs the bay narrowed too; (b) move the shoulder pivot out by the overlap (M: 2.3 mm bare, 8.0 mm skin-on), widening the shoulders past 0.259 H; (c) accept a rest pose with the arms out by the minimum abduction (M: 12.25° bare, 21.0° skin-on). Until decided the firmware coupled limit blocks shoulder roll below that abduction while the arm is beside the torso.
2. **Hip flexion.** Keep 91–102.5° (sitting works; deep squats limited), or relieve the bay's front-bottom edge (a chamfer at the groin) or narrow the bay so less of the thigh passes under it, to get closer to 120°.
3. **Bay height vs the neck at S, HD-S and M.** Lower the bay (repack), raise the neck axis, or accept the neck limit with the bay as tall as it is.
4. **Elbow.** 150° with the long forearm tongue (Jade's call, soft 150° in the tables), or a knee-style setback and about 133–137°.
5. **Skin rule.** 50 % skin compression at the soft limit (Jade's call) or no skin contact.

## 6. For the fabricator

- Pad elastomer and part (polyurethane or NBR sheet, about 80–90 Shore A, with a compression-set rating), cut to the pocket.
- Hardened steel dowels for the lugs, Ø5 / Ø4 / Ø3 mm (ISO 8734 class), length to the fence height plus the ring.
- Horn screw circle and case screw pattern per servo (read from the ROBOTIS and Feetech drawings), then set them in `cad/joint_stops.scad`.
- Print material for rings and plates (the frame resin, `docs/FAB_GUIDE.md`); the run-away peaks of 0.9–1.9 kN at the hip and shoulder (section 3.3) are for B34 to confirm or for the fabricator to answer with a metal plate.

## 7. Not done here, and why

- **`sim/mujoco/build_model.py` ROM is not changed.** The sim step-3 job is editing the sim now, and one shared ROM dict cannot carry per-size limits; the change (read the soft limits from `docs/joint_stops_<size>.json`, cite this file instead of the AAOS placeholder in `est("joint_limits")`) is a small follow-up once that job lands, with pytest and the standing check re-run.
- **`firmware/include/config.h` is not changed.** Section 3.4 is the spec; the firmware has no joint-limit table yet, so adding one is not a trivial edit.
- HD-S and HD-M run-away loads: no MuJoCo model row for those sizes yet (TBD).
- Sign check for the sim job: this document takes shoulder yaw + as external rotation (90°) and − as internal (70°), from `ROM` `sh_er` / `sh_ir`; the sim's left shoulder-yaw range should be checked against that convention when the ROM follow-up is done (it looked mirrored on the left side).
