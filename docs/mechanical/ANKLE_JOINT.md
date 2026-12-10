# ANKLE_JOINT.md — Ankle joint, first drawing (STS3250 pitch over roll, hard stops)

Written 2026-12-10, about 12:20 AM PT, against main at 30d85d4. Craig approved at 11:45 PM PT on 2026-12-09 drawing the ankle mechanically for the first time, with real hard stops, at 20° up (dorsiflexion) and 50° down (plantarflexion). CAD: `cad/ankle_joint.scad` (all six sizes, every part renders with `openscad --hardwarnings`). Numbers: `python3 bom/ankle_joint.py`; `test/mechanical/test_ankle_joint.py` keeps this file, the script and the CAD equal. Masses and centres of mass are **ESTIMATES** (rendered volume × 1.20 g/cm³ Tough 2000; steel parts from their volume); nothing was built or weighed. HD-S and HD-M are **PROPOSALS** (`docs/overview/SIZE_LADDER_PROPOSAL.md`), drawn because the CAD is parametric; they are not in the size table.

**Status: finalized, 2026-12-10, about 1:10 AM PT.** Craig answered the three needs-OK items at 12:48 AM PT (section 8): (1) keep the leg height and the raised ankle axis as drawn; (2) widen the foot so it covers R's lateral overhang at all six sizes (done: a lateral wing on the heel base, section 2); (3) study a parallel-linkage ankle as an alternative, not a replacement (ANKLE_LINKAGE_STUDY, a separate document). The numbers the sim and firmware need for the offset pitch and roll axes are in section 11; their files are not edited here.

**Update, 2026-12-10, about 8:50 AM PT (Craig's calls D9 and D10, 7:53 AM PT; section 15).** The 2.5:1 pitch stage is now **drawn** beside the ankle on the lateral side at all six sizes (`stage_on = true`), clear through the full range; the ankle is 36.67 mm wider (lateral), +59.5 to +82.2 g per robot; the knee-yoke overlap is left until the walking results are in.

**Update, 2026-12-10, about 7:30 AM PT (Craig's ankle picks, 6:31 AM PT; section 14).** A1: the 2.5:1 stage goes on the **pitch** servo at **all six sizes** (roll stays direct; this reverses his 5:06 AM PT call that kept S, HD-S and M stock). A2: HD's 1.17× heel-rise margin against the 1.20 target is accepted, with the stage's real efficiency bench-tested first (`docs/BENCH_PROCEDURES.md` B44). A3: the dorsiflexion stop moves to **30°** with a **28°** firmware soft limit at all sizes. This drawing now carries the 30° stop (sections 2 and 3). The stage is **not drawn into the joint**: its keep-out (`stage_mode="pitch"`) overlaps the fork, the cradle, the roll servo and the heel base at every size (section 14.2), so the fork, cradle and heel base need a redraw before it can be built.

**Formerly not in scope (superseded by A1 above):** the 2.5:1 ankle stage (`docs/mechanical/ANKLE_STAGE.md`, `cad/ankle_stage.scad`) was an option only and this joint was the stock Feetech STS3250 in direct drive.

## 1. What is drawn

Two STS3250 per leg, 4 per robot: ankle pitch (IDs 5 left, 11 right) and ankle roll (IDs 6, 12), `docs/electrical/pinout.md`. The chain follows `sim/mujoco/build_model.py` (pitch on the shank side, roll on the foot side):

shank → **fork** → pitch axis → **P** (pitch servo, body bolted to the cradle) → **cradle** → roll axis → **R** (roll servo, body bolted to the foot) → **heel base** → forefoot (`cad/forefoot.scad`).

| Part | Material | What it does |
|---|---|---|
| Fork (`part="fork"`) | Tough 2000, printed | Shank interface plate on top (4 × M3, section 4); lateral arm bolted to P's horn; medial arm carries a 688ZZ on the cradle's 8 mm stub and the 4 mm pitch stop dowel |
| Cradle (`part="cradle"`) | Tough 2000, printed | Crossbar P lies on; medial P mount plate (P's idler face, 4 × M2, stub socket, plug window, pitch stop pocket); front roll arm bolted to R's horn; rear roll arm with a 688ZZ on the heel base's stub; inversion stop lug |
| Heel base (`part="heel_base"`) | Tough 2000, printed | Sole block from the heel to the forefoot heel face, with a lateral wing that widens the foot under R (section 2); 2 mm deck bonded on the forefoot top; R mount plate (R's idler face, 4 × M2, stub socket, plug window, eversion stop corner and inversion stop ear); 10 sheath tunnels on the forefoot seat pattern |
| P, R | Feetech STS3250 (existing BOM row) | Servos, drawn as envelopes |
| 688ZZ × 2, 8 mm stub × 2, 4 mm dowel × 1, bumper pads × 4 | stock / TBD | Section 7 |

Frame: left foot, X forward from the back of the heel, Y lateral, Z up from the ground; the right foot is the mirror. P lies with its shaft along Y (horn lateral) and its long side forward. R lies with its shaft along X (horn forward), its long side lateral, on the heel-base deck. Each servo's idler side has an external 688ZZ on an 8 mm stub, so the leg load does not hang on the servo's idler boss.

**Why this layout.** The sim puts both axes at one point 0.039 H above the ground (17.97 mm at S). Two 45.22 × 24.72 × 35 mm servos cannot both turn about a point that low: each shaft is at least 9.0 mm from a body face, and the outer servo body must clear the inner one over its whole travel. The lowest direct-drive stack found is the one drawn: R fixed to the foot with its axis 2 mm above the forefoot top, the cradle just clearing R's lateral corner at full eversion, and P lying on the cradle. The pitch axis therefore sits 64.50–71.95 mm above the ground (section 2). That is the main finding of this drawing and the first item needing Craig's OK (section 8).

## 2. Per-size geometry

Formulas: `bom/ankle_joint.py` `layout()`, the same as the SCAD. The foot is the repo's anthropometric foot (`cad/dock.scad`: length 0.152 H) with the forefoot scaled by s (as the sim does); the knee height is the sim's straight-leg geometry (0.530 H − 110 s).

| Size | s / wall_k / H | Roll axis h_r | Pitch axis h_p | Sim ankle height | Shank interface plane | Knee axis (straight leg) | Shank left, interface to knee | Ankle width (fork, Y) | Foot width, before → now | Lateral foot edge past R's end | Fork medial arm past the medial foot edge | Heel overhang (above ground) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S | 1 / 1 / 449 mm | 23.36 mm | 64.50 mm | 17.97 mm | 100.31 mm | 127.97 mm | 27.66 mm | 58.10 mm | 48.00 → **61.22 mm** | 1.00 mm | 5.05 mm | 9.35 mm |
| HD-S (PROPOSAL) | 1.075 / 1.5 / 483 mm | 24.03 mm | 68.24 mm | 19.49 mm | 107.73 mm | 137.74 mm | 30.01 mm | 65.45 mm | 51.60 → **63.02 mm** | 1.00 mm | 6.93 mm | 12.96 mm |
| M | 1.15 / 1 / 516 mm | 24.71 mm | 66.60 mm | 20.48 mm | 103.31 mm | 146.98 mm | 43.67 mm | 59.90 mm | 55.20 → **64.82 mm** | 1.00 mm | 2.35 mm | 3.82 mm |
| HD-M (PROPOSAL) | 1.225 / 1.5 / 550 mm | 25.38 mm | 70.71 mm | 22.00 mm | 111.55 mm | 156.75 mm | 45.20 mm | 68.15 mm | 58.80 → **66.62 mm** | 1.00 mm | 4.68 mm | 8.33 mm |
| L | 1.3 / 1 / 584 mm | 26.06 mm | 68.70 mm | 23.52 mm | 106.31 mm | 166.52 mm | 60.21 mm | 61.70 mm | 62.40 → **68.42 mm** | 1.00 mm | 0.00 mm | 0.00 mm |
| HD | 1.3 / 1.5 / 584 mm | 26.06 mm | 71.95 mm | 23.52 mm | 113.46 mm | 166.52 mm | 53.06 mm | 69.50 mm | 62.40 → **68.42 mm** | 1.00 mm | 3.55 mm | 5.93 mm |

Notes on the table:
- **Roll axis** = forefoot top (9 s) + 2 mm deck + 12.36 mm (half of R's 24.72 mm side). It is 2.54 mm (L, HD) to 5.39 mm (S) above the sim's ankle height.
- **Pitch axis** = crossbar underside (roll axis + 22.28 mm eversion corner height + 1.5 mm bumper) + crossbar (5 s × wall_k) + 12.36 mm.
- **Shank interface plane** = pitch axis + 29.81 mm (P's front corner reaches 28.81 mm at the 30° dorsiflexion stop, Craig 6:31 AM PT A3, and the P mount plate's stop disc reaches 24.25 mm at full plantarflexion; 1 mm clearance) + the fork plate (6 s × wall_k). At the first drawing's 20° stop it was + 25.25 mm (corner 24.00 mm), so the plane is **4.56 mm higher** at every size and the shank above it is 4.56 mm shorter (section 14.1).
- **Shank left** is what remains between that plane and the knee axis if H and the knee height stay as they are. At S it is 27.66 mm (32.22 mm with the 20° stop).
- **Foot width (Craig, 12:48 AM PT).** Before, R's long side reached 5.02–12.22 mm past the lateral edge of the 48.00–62.40 mm foot (the forefoot block, 48 mm × s). Now the heel base carries a lateral wing from the heel line to the deck's front end (X_F − t_a − 1 mm), as high as the sole block (the deck's top, 9 s + 2 mm), and R rests on it. The lateral foot edge is **37.22 mm from the centreline at every size** (R's lateral end, 36.22 mm, plus 1.0 mm, which is also where the crossbar ends); the medial edge is unchanged (−24 s mm). New foot width 61.22 mm (S: 61.22) to 68.42 mm (L, HD), 6.02 to 13.22 mm wider. Forward of the deck the foot is the 48 s mm forefoot block with the toes, unchanged (`cad/forefoot.scad` and `cad/toe_joint.scad` are not touched). The fork is 58.10–69.50 mm across; its medial arm still reaches 0.00–6.93 mm past the medial foot edge, above the ground (the table's last-but-one column); Craig asked only for the roll servo's overhang, so that is not changed.
- **Heel overhang**: the cradle's rear roll arm sits up to 12.96 mm behind the heel line (HD-S), 13.86 mm or more above the ground. The sole length does not change.
- **Pitch axis fore-aft**: 0.20 × foot length from the heel (13.65 mm at S), the sim's value.

## 3. Hard stops

| Joint | Travel (bumper contact) | Rigid stop if the bumper crushed to zero | Firmware soft limit (Jade's call; dorsiflexion Craig's A3) | Stop parts |
|---|---|---|---|---|
| Pitch, dorsiflexion | **30.0°** (Craig 6:31 AM PT, A3; was 20.0°) | 34.34° | 28° (Craig, A3) | 4 mm steel dowel in the fork's medial arm, 20 mm from the axis, runs in an annular pocket 6 mm deep in the cradle's P mount plate; 1.5 mm bumper pad on each pocket end |
| Pitch, plantarflexion | **50.0°** | 54.34° | 48° | same pocket, other end |
| Roll, inversion | **35.0°** | 39.47° | 33° | the heel base's medial stop ear (radial contact face, corner 19.24 mm from the axis) meets a 1.5 mm pad on the cradle's lug |
| Roll, eversion | **15.0°** | 17.77° | 13° | the R mount plate's lateral top corner (1 mm proud of R) meets a 1.5 mm pad on the crossbar underside, 31.5 mm from the axis |

The angles are the same at every size: the stop geometry is set by the servo, the pin radius and the bumper, which do not scale. The bumper material is **TBD** (not sourced); its stiffness sets where between the contact angle and the rigid angle an impact ends.

**Re-checked for the 30° stop (2026-12-10, after A3):** at all six sizes `check_dorsi` and `check_pitch` at −30° and at the rigid −34.34°, each at roll −35 / 0 / 15°, `check_pitch` at 0° and 50°, and `check_roll` at −35° and 15° (at pitch 0 and −30) are all clear; `check_pitch` at −36° collides at every size as intended (dowel against the pocket end, 0.006–0.013 cm³). Firmware: `ANKLE_PITCH_SOFT_DEG` = {−28, 48} and `ANKLE_ROLL_SOFT_DEG` = {−33, 13} in `firmware/include/joint_limits.h`. The first-drawing check below is kept as written.

**Checked in CAD** (OpenSCAD intersection of the moving and fixed groups, `part="check_pitch"` and `part="check_roll"`; empty = clear): at all six sizes, pitch −20 / 0 / 25 / 50° each at roll −35 / 0 / 15°, and roll −35 / −30 / −20 / 0 / 15° — all clear (the stop pads are not counted as obstacles). Beyond the pads the rigid parts collide as intended: pitch −26° and 56° (dowel against the pocket end), roll −41° (ear against the lug) and roll 18° (plate corner against the crossbar), checked at S and, for roll, at HD. The checks include a 12 mm keep-out off each servo's plug face (ESTIMATE).

**Stop loads at servo stall** (4.903 N·m, `docs/mechanical/ANKLE_STAGE.md` section 5): pitch dowel 245 N (20 mm radius; single shear 19.5 MPa in a 4 mm steel dowel); inversion ear 255 N (19.24 mm); eversion corner 156 N (31.5 mm lever). Impact loads in a fall are not estimated: bench test A-J4.

**Against the other joints' stop rule** (`docs/mechanical/JOINT_STOPS.md`, Craig-approved 11:28 PM PT; that job left the ankle to this drawing): there, soft limit = target, bumper at soft + 2°, rigid at soft + 5°, with a firmware approach cap of 30 % of no-load speed in the last 10° before each soft limit. Here the soft limits are 2° inside the travel and the bumpers touch at the travel limits, so the bumper is at soft + 2° as there; the rigid stop lands at soft + 6.34° (pitch), + 6.47° (inversion) and + 4.77° (eversion) instead of + 5°, because the pad is 1.5 mm at a 20 mm pin radius (that file uses 14 mm for STS3215-class lugs; the STS3250 has 4.903 N·m stall, so this pin sits further out). The same approach cap should apply to the ankle in firmware (not changed here).

**ROM check.** Craig's 30° / 50° (A3) equals the sim joint limits (`sim/mujoco/build_model.py` ROM: ankle_plantar 50; its ankle_dorsi default is still the old 20, which the walking job owns and has not yet changed: its walk-mode proposed-ankle case already uses 30° with the 28° soft limit; the committed `sim/mujoco/unit1_*.xml` models are rebuilt by the sim job). **No mismatch** for plantarflexion, inversion and eversion; the dorsiflexion default lags the drawn stop until that job sets ROM ankle_dorsi to 30 (flagged in `docs/DECISIONS.md`, 6:31 AM PT entry). The toe-tendon sheath table in `sim/unit1_sim.py` still lists dorsiflexion 20.0: its worst case is the 50.0° plantarflexion row, so 30° does not change that check's result; it is not edited here (first drawing: 20° / 50°, matching both). Roll 35° inversion / 15° eversion are the sim's values, taken from the AAOS chart at goniometer.io: **human-textbook stand-ins**, not a Unit-1 requirement.

## 4. Interfaces

- **Shank (assumed; the knee job owns the shank).** The fork's top face is a flat plate at the interface plane (section 2), centred over the pitch axis, 2 × max(16, 11 s + 5) mm long in X and as wide as the fork in Y. It has 4 × Ø3.4 mm holes at ±(11 s − 4) mm in X and ±(15.5 s − 4) mm in Y: the corners of the old-femur bar section 31 s × 22 s that the sim uses for the tibia (`bar_w`, `bar_d` in `sim/mujoco/build_model.py`), less 4 mm. Assumed: the shank ends in a flat face of that section with 4 × M3 heat-set inserts. The knee job's `cad/ak45_knee_lib.scad` keeps knee-to-ankle at 110 × s; with this ankle the pitch axis is not at the sim's ankle point (section 8, item 1).
- **Forefoot.** The forefoot's flat heel face butts the heel base's front face, and the heel base's 2 mm deck is bonded on the forefoot top from the heel face to 1 mm behind the front roll arm. Adhesive: TBD (fabricator). `cad/forefoot.scad` is not changed.
- **Toe sheaths.** The heel base has 10 Ø2.1 mm tunnels on the forefoot's seat pattern (toe centres −17, −6.5, 2, 10.5, 19 mm × s from the centreline; rows 1.9 s and 7.1 s). The sheaths leave the heel's back face and rise behind the cradle's rear arm in a free loop to the shin. Minimum bend radius: TBD.
- **Servo cables.** Both servos' plugs are on the idler face; each mount plate has a plug window, and the moving arm on that side is shaped to stay out of a 12 mm plug keep-out over the full travel (checked, section 3). Cable lengths and the loop across the two joints: TBD.

## 5. Mass (ESTIMATE)

Per ankle (one leg). The two servos (2 × 74.5 g) are already in the budget and are not in the delta. The budget share is the feet's 40 % of the undrawn-structure guess (123–318 g × s³ × wall_k, `sim/variants.py`), split over two feet (`sim/mujoco/build_model.py`). Hardware: 2 × 688ZZ at 3.5 g (ESTIMATE from steel volume; vendor mass not sourced), 2 steel stubs Ø8 × (6.5 mm + arm), one Ø4 × 9 mm dowel, 4 g of screws (ESTIMATE).

| Size | Fork / cradle / heel base (cm³) | Printed (g) | Hardware (g) | New per ankle (g) | Budget share per ankle (g) | Delta per ankle (g) | Delta per robot (g) | Ankle CoM height | Sim lumping CoM height | Mass on the pitch side of the roll joint (g) |
|---|---|---|---|---|---|---|---|---|---|---|
| S | 20.01 / 32.57 / 22.13 | 96.6 | 21.8 | 118.4 | 24.6–63.6 | +54.8 to +93.8 | +109.6 to +187.6 | 44.4 mm | 15.9 mm | 137.6 |
| HD-S (PROPOSAL) | 36.27 / 50.99 / 24.89 | 141.0 | 24.7 | 165.7 | 45.8–118.5 | +47.1 to +119.8 | +94.3 to +239.6 | 49.1 mm | 16.0 mm | 179.2 |
| M | 25.26 / 37.04 / 28.26 | 115.2 | 22.5 | 137.7 | 37.4–96.7 | +40.9 to +100.3 | +81.9 to +200.5 | 46.2 mm | 17.3 mm | 149.3 |
| HD-M (PROPOSAL) | 45.57 / 58.64 / 31.79 | 168.8 | 25.7 | 194.5 | 67.8–175.4 | +19.1 to +126.7 | +38.3 to +253.4 | 51.5 mm | 17.1 mm | 199.6 |
| L | 31.20 / 41.90 / 36.68 | 137.0 | 23.2 | 160.1 | 54.0–139.7 | +20.4 to +106.1 | +40.8 to +212.2 | 47.7 mm | 18.9 mm | 162.2 |
| HD | 50.69 / 62.61 / 36.19 | 184.2 | 26.3 | 210.5 | 81.1–209.6 | +0.9 to +129.4 | +1.8 to +258.8 | 52.6 mm | 17.7 mm | 210.5 |

Per ankle the drawn structure is +0.9 g (against the high guess) to +129.4 g (against the low guess) off the budget share; at S it is +54.8 to +93.8 g. Per robot: +1.8 g to +258.8 g. **These include the foot widening** (Craig, 12:48 AM PT): the lateral wing adds 4.04–5.82 cm³ of heel base per ankle, **+4.8 g (L, HD: 5.2 and 4.8) to +7.0 g (S) per ankle, +9.7 to +14.0 g per robot** (ESTIMATE: rendered volume × 1.20 g/cm³; sole material and infill as the rest of the frame). Against the 27.2 kg cap this is small (the HD estimate is 14.14–16.33 kg, `docs/overview/SYSTEMS_SPEC.md` section 12). The mass budget and the sim are **not** changed by this commit; the sim's mass job reads `bom/ankle_joint.py`, so its generated numbers move with this one.

## 6. Centre of mass effect

The sim hangs both ankle servos at its ankle point (17.97–23.52 mm high) and the heel lump at half that height, so the sim's ankle mass centre sits at 15.9–18.9 mm. The drawn ankle's mass centre (structure, both servos, hardware) is at 44.4–52.6 mm: **28.5–34.9 mm higher** (table above). At S, 137.6 g of the drawn ankle's 267.4 g (fork, cradle and P: 51.5 %) rides on the pitch side of the roll joint; the sim puts one servo (74.5 g) there. Effects for the sim job: the foot is lighter and the "ankle" body heavier than modelled; the pitch axis is 41.14–45.89 mm above the roll axis instead of on it; swing inertia about the knee falls slightly (mass moves up the leg). **Sim and firmware are not changed here**; section 11 gives the numbers they need.

## 7. Fit check

- **Against the forefoot:** R rests on the 2 mm deck, so it clears the forefoot top by 2 mm; the front roll arm's boss is 3.36 mm above the forefoot top and its front face is 0.5 mm behind the toe-slot zone (MTP axis − 5 s), outside the big toe's sweep at 70° extension (up to 19.2 × s mm high in front of that line). Checked in CAD at every pose of section 3 with the forefoot block and the toe sweep box as obstacles.
- **Foot wing:** checked in CAD with the same pose sweep as section 3 (pitch −20 / 0 / 25 / 50° each at roll −35 / 0 / 15°, and roll −35 / −30 / −20 / 0 / 15°, all six sizes, 102 poses, empty = clear): the wing is below everything that moves (the lowest moving part over it, the crossbar's lateral end at full eversion, is 25.7 mm above the wing top at every size) and R rests on it, so nothing touches. The toe sweep box (forward of X_F) is unchanged.
- **Servo envelopes:** from the Feetech ST-3250-C001 drawing (ftservo wiki): body 45.22 × 24.72, case 31.6 mm plus the 3.4 mm spline boss. The shaft offset is 9.0 mm from the body end (repo value, `docs/mechanical/ANKLE_STAGE.md`); the drawing's bottom view reads about 10.3 mm. The idler-face M2 holes are drawn at 8.2 and 32.5 mm from the shaft, ±10.25 mm across, read off the drawing's pixels. The horn seat face is **assumed** 6.0 mm off the case, with a Ø20 mm horn. All four go to the fabricator to measure on a sample before printing.
- **Load path:** one-leg static at the HD high estimate is 160 N; with the femur's ×3 factor (`cad/femur_knee.scad`), 481 N, shared by each joint's horn side and its 688ZZ (C0r 710 N, `docs/mechanical/ANKLE_STAGE.md` section 5). Feetech publishes no radial-load limit for the horn side: bench A-J3.

## 8. Decisions

**Needs Craig's OK:** nothing from this drawing is open; the three items of the first version are closed below (his answers of 12:48 AM PT).

**Craig's decisions, 12:48 AM PT, 2026-12-10 (`docs/DECISIONS.md`)** on the three items that were needs-OK in the first version of this document:
1. **Pitch axis height: kept as drawn; the leg height is unchanged.** The pitch axis stays 64.50–71.95 mm above the ground (41.14–45.89 mm above the roll axis), H, the hip and the knee height unchanged, so the knee-to-pitch link is 63.47–97.82 mm instead of 110 × s. Not the longer leg (option b). Closed. The sim and firmware need offset axes: section 11 (their files are not edited here).
2. **Foot widened over R's overhang at all six sizes.** Done (section 2): lateral wing on the heel base, foot width 61.22–68.42 mm, +4.8 to +7.0 g per ankle. Closed.
3. **Parallel-linkage alternative: study it, do not replace the drawn design.** The comparison per size, with a recommendation, is ANKLE_LINKAGE_STUDY (a separate document). The drawn direct-drive ankle stays the design of record.

**Jade's calls for Craig's review:**
- Pitch on the shank side, roll on the foot side (the sim's and firmware's joint order); the roll servo's body on the foot, the pitch servo's body on the cradle.
- External 688ZZ bearings on 8 mm stubs on each idler side (the bearing `docs/mechanical/ANKLE_STAGE.md` already sourced).
- Printed Tough 2000 for fork, cradle and heel base, as the rest of the frame (`docs/build/FAB_GUIDE.md`); bench proof load A-J1.
- Bumper contact at exactly the travel limits; firmware soft limits 2° inside (18 / 48 / 33 / 13°).
- Roll axis on the foot centreline, R's long side lateral (keeps it away from the other foot).
- Forefoot joined by a bonded butt joint plus a 2 mm bonded deck lap (the forefoot's heel face has no fastener features).
- Pitch axis fore-aft at 0.20 × foot length (the sim's value).
- Foot widening (item 2): lateral side only, so the roll axis and the toe block stay on the foot centreline and the medial gap between the feet is unchanged; the edge sits 1.0 mm past R's lateral end at every size (a fixed servo dimension, so one lateral edge for all sizes). The alternative, symmetric widening to ±37.22 mm, would make the foot 74.44 mm wide at every size, 6.02–13.22 mm more than now; not drawn.
- The wing is part of the printed heel base (one part, as high as the sole block), not a separate plate.

## 9. For the fabricator (not Craig's items)

- Measure on an STS3250 sample: shaft offset (9.0 vs about 10.3 mm), idler-face M2 hole positions, horn seat height and diameter and its bolt pattern, idler boss height (1.5 mm drawn), plug height (12 mm keep-out drawn).
- Parts to source (TBD, no prices): bumper pad material and pads (1.5 mm, 4 per ankle); 8 mm hardened stubs, 6 mm press socket plus the arm thickness plus retention (2 per ankle); 4 mm steel dowels, 9 mm (1 per ankle); M2 and M3 screws (the repo kits in the BOM may cover them); M3 heat-set inserts in the shank; adhesive for the forefoot bond. 688ZZ: 2 per ankle, 8 per robot, sourced in `docs/mechanical/ANKLE_STAGE.md` section 5.
- Ankle stage (Craig 6:31 AM PT, A1: pitch only, all six sizes): the stage parts (pinion, lightened and hardened 50 T output gear, three 688ZZ, plates, shaft, horn adapter, eccentric cups) are for the fabricator, `bom/build_bom.py` and `docs/mechanical/ANKLE_STAGE.md` section 9. The fork, cradle and heel base must be redrawn around it first (section 14.2).
- No BOM rows are added in this commit (the parts above are unsourced); the BOM job can add them as TBD rows.

## 10. Bench tests

| ID | Test | Pass |
|---|---|---|
| A-J1 | Proof load: fork interface to sole, 481 N (3 × one-leg HD high) for 60 s at neutral, at full dorsiflexion and at full plantarflexion, servos unpowered, joint held on its stops | no crack, no permanent set above 0.2 mm at the interface |
| A-J2 | Stop angles: drive each joint slowly to each stop with an inclinometer | bumper contact at 20.0 / 50.0 / 35.0 / 15.0° ± 1°; no other part touches first |
| A-J3 | Servo horn-side radial load: one-leg static 160 N for 30 min per joint, measure backlash before and after | backlash change ≤ 0.1° (Feetech lists ≤ 0.5° new) |
| A-J4 | Stop impact: drop the foot onto each stop from the opposite soft limit at full servo speed, 50 cycles | bumper intact; rigid angle not reached; pin and ear undamaged |
| A-J5 | Clearance sweep: both joints through the full travel together (corners and mid points of section 3), cables and sheaths fitted | no contact except at the stop pads; no plug or cable pinch |
| A-J6 | Sheath loop: toe line displacement over full ankle pitch and roll (method of bench B4, `docs/BENCH_PROCEDURES.md`) | within the toe compensation range |
| A-J7 | Forefoot bond: peel and shear of the deck lap at 3 × one-leg load on the toe edge | no debond |
| A-J8 | Mass: weigh fork, cradle, heel base and hardware per size | compare with section 5 |

## 11. Sim and firmware: the offset pitch and roll axes (Craig's item 1)

For the sim job (`sim/mujoco/build_model.py`, `sim/sim_mass.py`) and the firmware job (`firmware/include/config.h`, `solveLegIK`). **Neither is edited here.** All numbers are from `bom/ankle_joint.py` `sim_axes()`; the heights are above the sole of the foot standing flat, in mm.

**What changes.** The two ankle axes are no longer one point at the sim's ankle height (0.530 H − 220 s). The pitch axis is the *ankle point* for the leg's two-link chain (hip, knee, pitch axis); the roll axis is d below it, in the pitch-to-roll body, and the foot hangs from the roll axis. H, the hip height and the knee height are unchanged: hip height 0.530 H = L1 + L2 + d + h_r, with L1 = 110 s as before and L2 = knee height − h_p.

| Size | L1 (knee link above, unchanged) | L2 before → now (knee to pitch axis) | d (pitch to roll axis) | h_p (pitch axis above the sole) | h_r (roll axis above the sole) | Pitch axis fore-aft from the heel | Foot box height now (was the sim ankle height) |
|---|---|---|---|---|---|---|---|
| S | 110.00 | 110.00 → **63.47** | 41.14 | 64.50 | 23.36 | 13.65 | 23.36 (was 17.97) |
| HD-S (PROPOSAL) | 118.25 | 118.25 → **69.50** | 44.20 | 68.24 | 24.03 | 14.68 | 24.03 (was 19.49) |
| M | 126.50 | 126.50 → **80.38** | 41.89 | 66.60 | 24.71 | 15.69 | 24.71 (was 20.48) |
| HD-M (PROPOSAL) | 134.75 | 134.75 → **86.04** | 45.33 | 70.71 | 25.38 | 16.72 | 25.38 (was 22.00) |
| L | 143.00 | 143.00 → **97.82** | 42.64 | 68.70 | 26.06 | 17.75 | 26.06 (was 23.52) |
| HD | 143.00 | 143.00 → **94.57** | 45.89 | 71.95 | 26.06 | 17.75 | 26.06 (was 23.52) |

**Sim (`sim/mujoco/build_model.py`), per leg, in its own conventions:**
- The `*_ankle` body (pitch joint) sits at (0, 0, −L2) below the shank body instead of (0, 0, −L). The `*_foot` body (roll joint, axis X) sits at (0, 0, −d) below the ankle body instead of (0, 0, 0). Joint axes, ranges and ids are unchanged (pitch Y, −20 / +50°; roll X, −35 / +15° for the left foot, mirrored for the right).
- The foot is lower than the old ankle height: its frame origin is the roll axis, the sole is at z = −h_r (table), and the toe MTP axis is at z = −h_r + big_toe_d × s / 2 (was −ankle_h + …). The foot collision box is (half sizes) rear / 2 × foot_width_now / 2 × h_r / 2, centred at x = rear / 2 − x_p, z = −h_r / 2 and **y = ±(lateral edge − medial edge) / 2 = ±(37.22 − 24 s) / 2** (+ lateral; the left foot's wing is on +y, the right foot's on −y), not centred. `rear` and the foot width are in the next table.
- `ankle_h = hip_h − 2 L` is no longer the height of both axes. The old ground-to-ankle height is replaced by h_p for the leg chain and h_r for the foot.
- Masses by body (ESTIMATES, `sim_axes()`): the shank body gets the fork; the pitch-to-roll body gets the cradle, **the pitch servo's body** and the hardware; the foot gets the heel base and **the roll servo's body** (the servo bodies sit on the child side of their joints; the horns are on the parent side). `sim/sim_mass.py` currently puts the servo mass on the parent body; that is the sim job's convention and moves each by 74.5 g. **The sim job's mass numbers are still the pre-wing ones**: `bom/ankle_joint.py` keeps `mass(n)`, `com(n)` and `RENDERED` as they were (its tests pin them) and adds `RENDERED_WING`, `mass(n, wing=True)` and `com(n, wing=True)`; adopting the wing there is +4.8 to +7.0 g per ankle and moves `docs/sim/SIM_MASS.md`, `sim/mujoco/results/mass_com.json` and the hard-coded 111.4 / 159.2 / 131.1 / 188.9 / 154.9 / 205.6 g in `test/sim/test_sim_mass.py`, which this change does not touch. Heights are above each body's own joint axis (shank: P axis; pitch-to-roll body: P axis; foot: roll axis).

| Size | Shank body: fork (g), CoM above the P axis | Pitch-to-roll body: cradle + P + hardware (g), CoM vs the P axis | Foot body: heel base + R (g), CoM vs the roll axis | Rear (heel to the MTP axis) | Foot width now | Foot box centre y (left foot) |
|---|---|---|---|---|---|---|
| S | 24.0 g, +19.9 mm | 135.3 g, -7.3 mm | 108.0 g, -3.8 mm | 54.25 mm | 61.22 mm | +6.61 mm |
| HD-S (PROPOSAL) | 43.5 g, +21.7 mm | 160.3 g, -9.9 mm | 110.8 g, -4.2 mm | 58.37 mm | 63.02 mm | +5.71 mm |
| M | 30.3 g, +20.7 mm | 141.4 g, -7.9 mm | 115.0 g, -4.8 mm | 62.33 mm | 64.82 mm | +4.81 mm |
| HD-M (PROPOSAL) | 54.7 g, +22.6 mm | 170.6 g, -10.8 mm | 118.2 g, -5.3 mm | 66.45 mm | 66.62 mm | +3.91 mm |
| L | 37.4 g, +21.4 mm | 148.0 g, -8.6 mm | 123.7 g, -6.0 mm | 70.57 mm | 68.42 mm | +3.01 mm |
| HD | 60.8 g, +23.1 mm | 175.9 g, -11.3 mm | 122.8 g, -5.9 mm | 70.57 mm | 68.42 mm | +3.01 mm |

**Firmware (`firmware/include/config.h`, `solveLegIK` in `firmware/src/main.cpp`):**
- `L2` per size is the table's "now" value (L1 stays 110 × s). `solveLegIK` itself is unchanged: its target is the **pitch axis** (hip to pitch axis, mm) and `ankle = hip − knee` still gives a level sole, because the foot is flat when the shank is at (hip − knee) from vertical, whatever the link lengths. It needs `|L1 − L2| < r < L1 + L2`: the shortest reach is 46.53 mm (S), clear of every stance below.
- The stance target moves. The approved stances are defined by the knee flexion (`config.h`), so the flexion is kept and y is recomputed for the new links (x = −15 s as before):

| Size | Stance x | y before (110 s links, target = old ankle point) | y now (target = pitch axis) | Knee flexion (kept) | Hip height of the stance, before → now |
|---|---|---|---|---|---|
| S | -15.0 | -214.3 | **-169.0** | 25.0° | 232.3 → 233.5 mm |
| HD-S (PROPOSAL) | -16.1 | -232.3 | **-184.4** | 20.0° | 251.8 → 252.6 mm |
| M | -17.2 | -248.6 | **-203.2** | 20.0° | 269.1 → 269.8 mm |
| HD-M (PROPOSAL) | -18.4 | -266.2 | **-218.0** | 16.0° | 288.2 → 288.7 mm |
| L | -19.5 | -282.7 | **-237.9** | 15.5° | 306.2 → 306.6 mm |
| HD | -19.5 | -283.0 | **-234.9** | 14.5° | 306.5 → 306.9 mm |

  (Jade's call: keep Craig's approved knee flexion, so the hip is 0.4–1.2 mm higher than the old stance; the alternative, keeping the hip height, raises the knee flexion by 1.3–3.7°. Either is one constant per size; the walking and stance jobs choose.)
- **Roll moves the pitch axis.** The roll axis is below it, so a roll angle φ (CAD sign: left foot, + eversion) moves the pitch axis, relative to the foot, by P_y = +d sin φ (lateral for eversion) and P_z = h_r + d cos φ. At the limits:

| Size | d | Inversion 35°: P moves (medial) / drops | Eversion 15°: P moves (lateral) / drops |
|---|---|---|---|
| S | 41.14 | 23.60 mm / 7.44 mm | 10.65 mm / 1.40 mm |
| HD-S (PROPOSAL) | 44.20 | 25.35 mm / 7.99 mm | 11.44 mm / 1.51 mm |
| M | 41.89 | 24.03 mm / 7.58 mm | 10.84 mm / 1.43 mm |
| HD-M (PROPOSAL) | 45.33 | 26.00 mm / 8.20 mm | 11.73 mm / 1.54 mm |
| L | 42.64 | 24.46 mm / 7.71 mm | 11.04 mm / 1.45 mm |
| HD | 45.89 | 26.32 mm / 8.30 mm | 11.88 mm / 1.56 mm |

  A controller that holds the foot flat (roll 0) needs none of this. One that rolls the foot (slope, side step, push recovery) must add it to the frontal-plane IK (hip roll and pelvis): the shank base is not over the roll axis.
- **Soft limits and approach cap** as section 3 (pitch 28° up / 48° down since Craig's A3, 6:31 AM PT, was 18°; roll 33° inversion / 13° eversion, 30 % of no-load speed in the last 10° before each soft limit); servo ids as `docs/electrical/pinout.md`; no new pins. Pitch zero is the neutral pose of the CAD (fork upright over the cradle); roll zero is the cradle level on the foot.
- **Open for the knee and toe jobs:** the knee block of `cad/ak45_knee_lib.scad` still keeps knee-to-ankle at 110 × s; the drawn shank interface plane is the knee axis minus the shank left (section 2: 32.22–64.77 mm), and the sim's 5 toe servos on the shin (`sim/mujoco/build_model.py`) have that much shank, not 110 × s, to sit in. The toe tendon redesign (`docs/mechanical/TOE_TENDON_REDESIGN.md`) puts a passive spring line on the shank; whether it fits is theirs to check against this table.

## 12. Reproduce


```
python3 bom/ankle_joint.py
openscad --hardwarnings -D 'variant="M"' -D 'part="assembly"' -o ankle_M.stl cad/ankle_joint.scad
openscad -D 'variant="S"' -D 'part="check_pitch"' -D 'pitch=50' -D 'roll=-35' -o x.stl cad/ankle_joint.scad   # empty = clear
```

## 13. Dorsiflexion beyond 20° and the 2.5:1 stage keep-out (Craig 2026-12-10, 1:39, 1:46 and 2:04 AM PT)

Written 2026-12-10, about 2:30 AM PT. **Nothing here moves a stop**: `dorsi_deg` stays 20.0, the direct drive stays the default, and the tier job's sim result sets the real angle and decides whether the stage is used. Numbers: `python3 bom/ankle_dorsi_stage.py` (checked by `test/mechanical/test_ankle_dorsi_stage.py`).

### 13.1 How far the mechanism can dorsiflex

**Method (CAD, measured).** The fork turns to −d about the pitch axis, with the stop pocket extended to d, against the cradle, P's servo body and its 12 mm plug keep-out, the heel base, the forefoot block and R's servo and plug. Bisection in 0.5° steps; the answer is the same at roll 0, −35° and +15° (spot-checked at S, L, M, HD, HD-M at 40–60°). `cad/ankle_joint.scad` carries the results as `dorsi_clear` and `part="check_dorsi"`.

**What limited it, and what was built.** As first drawn, the fork's **medial arm hull met P's plug keep-out** (an ESTIMATE: a 12 mm region under the servo) at 24.0–27.5°. The arm is now **relieved**: `plug_swept()` cuts the keep-out, swept through 45° plus 1.0 mm, out of the medial arm (`dorsi_relief_deg = 45`, built in, all six sizes; the arm stays one solid, mass −0.19 to −0.23 g per ankle, not applied to the pinned mass figures of `bom/ankle_joint.py`). After that the first contact is the **crossbar's front-bottom corner against P's top face and the cradle**. Raising the crossbar removes that limit too: **with the crossbar raised by the rule below, nothing touches up to 69.5°** (the end of the scan) at any size, roll 0 / −35° / +15°.

| Size | Last clear as first drawn | **Last clear as built** (arm relieved, crossbar at its 20° height) | First contact as built | **Contact stop with the rigid stop (+4.34°) still clear** | Extra over 20° |
|---|---|---|---|---|---|
| S | 27.5° | **33.0°** | 33.5° | **28.6°** | +8.6° |
| HD-S | 25.0° | **32.0°** | 32.5° | **27.6°** | +7.6° |
| M | 27.0° | **31.0°** | 31.5° | **26.6°** | +6.6° |
| HD-M | 24.5° | **30.5°** | 31.0° | **26.1°** | +6.1° |
| L | 26.5° | **29.5°** | 30.0° | **25.1°** | +5.1° |
| HD | 24.0° | **29.5°** | 30.0° | **25.1°** | +5.1° |

Reading it: **the mechanical maximum with nothing else moved is 29.5–33.0° (S 33.0, HD-S 32.0, M 31.0, HD-M 30.5, L 29.5, HD 29.5)**, 3.0–7.0° more than first drawn (S +5.5°, HD-S +7.0°, M +4.0°, HD-M +6.0°, L +3.0°, HD +5.5°). A bumper-contact stop can sit 4.34° below that and still leave the crushed-bumper (rigid) stop clear: 28.6 / 27.6 / 26.6 / 26.1 / 25.1 / 25.1°. Beyond the as-built limit the geometry allows more, **if the following move with the stop**:

| Contact stop | Plate top must rise, mm | Crossbar rise, S → L/HD, mm | Toe line, mm | Toe spring force at the stop, worst case | Rigid stop |
|---|---|---|---|---|---|
| 30° | 3.25 | 0.0 → 1.3 | 2.09 | 66.1 N | 34.34° |
| 35° | 4.71 | 2.3 → 4.6 | 3.14 | 69.2 N | 39.34° |
| 40° | 6.05 | 5.6 → 8.4 | 4.19 | 72.4 N (over 72 N) | 44.34° |
| 45° | 7.25 | 9.6 → 12.9 | 5.24 | 75.5 N (over 72 N) | 49.34° |

1. **The stop and the P plate.** The pocket end moves 0.349 mm per degree at the 20 mm pin radius. The plate top is clipped at the servo half-width (12.36 mm above the pitch axis), which leaves a **0.96 mm** end wall at 20° (outer radius 22.75 mm, pocket end at stop + 10.08°). The wall is gone at about 22.8°, so any stop beyond about 22° needs the plate top raised by the table's amount to keep a 1.0 mm wall; the plate is a 24.25 mm-radius part, so it has room up to 45°.
2. **The crossbar.** It must clear P's top face by 1.0 mm: its front-bottom corner turns to z = zc·cos θ − xf·sin θ relative to P. The drawn height keeps its 1.0 mm margin up to 31.1° (S), 30.2° (HD-S), 29.4° (M), 28.6° (HD-M) and 27.8° (L, HD), then the crossbar has to rise about 0.7 mm per degree (the table gives S and L/HD; the others lie between). The rise lifts the shank interface and shortens the knee link by the same amount. `dorsi_deg` raised in the CAD does this through `p_corner`, slightly more generously than the formula.
3. **The toe spring.** Dorsiflexion stretches it: 0.209 mm of line, +0.628 N and +7.5 mN·m of plantar moment per degree; the line gets tighter, so **no slack is added**. The worst-case force reaches the 72 N design force at about **39°** (59.81 N at 20°, the high end of `docs/mechanical/TOE_TENDON_REDESIGN.md`); beyond that the spring has to be re-specified or moved (Craig's note: the toe spring may move to the thigh). The guided sheath adds 0.140 mm of lost motion per degree (0.9 mm at 35°), inside the tensioner's ±5 mm.
4. **Not modelled:** the shank, the toe bars and the skin against the foot at deep dorsiflexion; the dowel's 245 N load path at the larger angles (the pocket arc stays 20 mm from the axis); the plug keep-out itself is an estimate, so the relief is cut to it plus 1.0 mm.

**To use the range:** set `dorsi_deg` to the stop angle (the pocket and the crossbar follow), keep `dorsi_relief_deg` at 45 or more, and run `part="check_dorsi"` with `pitch=-angle`.

### 13.2 The stage keep-out, all six sizes

`cad/ankle_joint.scad` reserves the 73 × 55 × 66.6 mm box of `docs/mechanical/ANKLE_STAGE.md` section 4 for **both** servos at **all six sizes** (`stage_mode="keepout"`, part `stage_env`; default `"off"`). The box is the same at every size, so it fits the small sizes worst. The output gear is 35 mm from the servo shaft, so with the joint axis kept where it is drawn the servo moves 35 mm to the other side; the box is drawn there. `stage_p_flip` and `stage_r_flip` choose the gear side: the default (P forward, R lateral) has the least overlap between the two boxes (at HD-M, L and HD the other three combinations overlap by up to 44 cm³; measured there only).

**Where it does not fit without a change** (every row; the boxes are bounding boxes, so each overlap is space to give back, not a collision of parts):

| Size | Mass added per ankle (robot) | With stock KHK gears | Swing inertia about the knee | Envelope width vs the foot | Below the sole | Crossbar must rise | Boxes P∩R, cm³ (roll 0 / −35 / +15) | Boxes in the forefoot block + toe sweep, cm³ | In the heel base |
|---|---|---|---|---|---|---|---|---|---|
| S | +374 g (+748 g) | +674 g (+1348 g) | ×2.50 (stock gears ×3.70) | 99.0 vs 61.2 mm | 4.1 mm | 2.3 mm | 19.4 / 22.4 / 19.0 | 28.3 | 0.1 cm³ |
| HD-S | +374 g (+748 g) | +674 g (+1348 g) | ×2.34 (stock gears ×3.42) | 99.0 vs 63.0 mm | 3.5 mm | 2.2 mm | 15.5 / 18.5 / 15.4 | 33.5 | 0.0 cm³ |
| M | +374 g (+748 g) | +674 g (+1348 g) | ×2.37 (stock gears ×3.48) | 99.0 vs 64.8 mm | 2.8 mm | 2.3 mm | 16.0 / 18.5 / 15.7 | 41.5 | 0.1 cm³ |
| HD-M | +374 g (+748 g) | +674 g (+1348 g) | ×2.21 (stock gears ×3.18) | 99.0 vs 66.6 mm | 2.1 mm | 2.2 mm | 12.4 / 15.1 / 12.4 | 41.5 | 0.0 cm³ |
| L | +374 g (+748 g) | +674 g (+1348 g) | ×2.26 (stock gears ×3.26) | 99.0 vs 68.4 mm | 1.4 mm | 2.3 mm | 12.8 / 15.0 / 12.6 | 51.3 | 0.1 cm³ |
| HD | +374 g (+748 g) | +674 g (+1348 g) | ×2.15 (stock gears ×3.07) | 99.0 vs 68.4 mm | 1.4 mm | 2.2 mm | 10.9 / 13.6 / 11.0 | 45.7 | 0.0 cm³ |

- **It fits nowhere as drawn, and fits the small sizes worst.** The envelope is 99 mm wide at every size against a 61.2–68.4 mm foot (the stage hangs 14.8 mm past the lateral foot edge at every size and 23.0 / 21.2 / 19.4 / 17.6 / 15.8 / 15.8 mm past the medial edge at S / HD-S / M / HD-M / L / HD, unless the foot grows). It dips **4.1 mm (S), 3.5 (HD-S), 2.8 (M), 2.1 (HD-M), 1.4 (L, HD)** below the sole plane at the box corners: the sole needs a notch or the stage mount must sit higher. It tops out 2.2–2.3 mm above the underside of the fork crossbar, so the crossbar and shank interface rise about that much at every size. It overlaps the forefoot block and toe sweep by 28–51 cm³ (the least at S, only because that foot is smallest). The heel base is clear at every size (0–0.1 cm³).
- **Mass (ESTIMATE).** 187 g per stage (`docs/mechanical/ANKLE_STAGE.md` section 2), two per ankle, the same at every size, so the small sizes carry the most relative mass: the ankle mass goes up ×2.40 at S against ×2.04 at HD, and the swing inertia ×2.50 against ×2.15. Inertia is a point-mass estimate at the pitch and roll axes against the drawn ankle with the wing (`mass` and `com` of `bom/ankle_joint.py`).
- **Not done.** No stage parts and no redrawn fork, cradle or heel base. The stage's output interface (joint shaft) is still an open item of `docs/mechanical/ANKLE_STAGE.md`.

## 14. Craig's ankle picks applied: 30° stop drawn, pitch stage reserved (Craig 2026-12-10, 6:31 AM PT)

Written 2026-12-10, about 7:30 AM PT. Craig's calls (parent relay, 6:31 AM PT): **A1** the 2.5:1 stage on the pitch servo at all six sizes (roll direct; `docs/mechanical/ANKLE_REDESIGN_STUDY.md` option B), reversing his 5:06 AM PT call that kept S, HD-S and M stock; **A2** HD at 1.17× against the 1.20 heel-rise target accepted, stage efficiency bench-tested first (`docs/BENCH_PROCEDURES.md` B44); **A3** a 30° dorsiflexion hard stop (bumper contact) with a 28° firmware soft limit, at all sizes. Checks: OpenSCAD 2021.01 with `--hardwarnings`, 228 renders, intersection volumes from the STL; nothing built.

### 14.1 The 30° stop (drawn)

- `cad/ankle_joint.scad` `dorsi_deg = 30.0` and `bom/ankle_joint.py` `DORSI = 30.0`. Rigid stop **34.34°** (contact + 4.34°), soft limit **28°**; plantarflexion, inversion and eversion are unchanged (50 / 35 / 15°, rigid 54.34 / 39.47 / 17.77°, soft 48 / 33 / 13°).
- **Crossbar and shank plane +4.56 mm at every size.** P's front corner reaches 28.81 mm above the pitch axis at 30° (24.00 mm at 20°); the crossbar rule `max(corner, 24.25) + 1` lifts the fork crossbar and the shank interface plane by 4.56 mm, so the shank above it is 4.56 mm shorter (section 2 table). A smaller lift was tried: 3.0 mm collides at every size and 4.0 mm clears only S and HD-S (fork medial arm against P at −34.34°), so the full 4.56 mm is kept.
- **P mount plate top +3.25 mm.** The pocket end moves to 30° + the bumper offset, so the plate is no longer clipped at the servo half-width: `plate_top` keeps the same 0.96 mm end wall over the pocket end that the 20° drawing had (+3.245 mm at 30°).
- **Clearance:** all clear at all six sizes (section 3, re-check paragraph); the rigid parts meet at −36° as intended.
- **Mass:** the fork and cradle grow by 1.18–2.72 cm³ and 1.22–1.23 cm³ (rendered volume against the frozen `RENDERED` figures), about **+6 to +10 g per robot** at 1.20 g/cm³ (ESTIMATE). Not added to `final()` (the frozen-volume precedent of this file); listed so it is not lost.
- **Knee-yoke overlap gets worse (needs Craig, see 14.4).** The undrawn tibia's knee yoke (`docs/mechanical/AK45_KNEE_BLOCK.md` item 4) already reached past the shank interface plane at four sizes; with the plane 4.56 mm higher: S 14.93 → **19.49 mm** past, HD-S 15.85 → **20.41**, M 1.83 → **6.39**, HD-M 3.84 → **8.40**, L 11.8 clear → **7.24 clear**, HD 2.4 clear → **2.16 mm past**.

### 14.2 The pitch stage (A1): reserved, not drawn

`stage_mode="pitch"` reserves the 73 × 55 × 66.6 mm keep-out of `docs/mechanical/ANKLE_STAGE.md` section 4 for the **pitch servo only** (section 13.2 reserved both). With roll direct, the box no longer dips below the sole or overlaps the forefoot: the checks against the ground plane and the foot are **clear at every size**. It still overlaps the drawn joint (intersection volume, cm³, at pitch 0 and roll 0 unless stated):

| Size | Fork (0° / −30° / −34.34° / 50°) | Cradle | Roll servo R (roll 15°) | Heel base (roll 0 / 15°) | Ground, foot |
|---|---|---|---|---|---|
| S | 5.23 / 7.69 / 7.83 / 11.77 | 13.75 | 3.72 | 0.13 / 1.14 | clear |
| HD-S | 8.85 / 11.59 / 11.82 / 20.00 | 23.59 | 1.34 | 0.01 / 0.44 | clear |
| M | 6.37 / 8.88 / 9.09 / 14.49 | 14.68 | 2.89 | 0.10 / 0.94 | clear |
| HD-M | 10.62 / 13.38 / 13.60 / 24.36 | 25.43 | 0.77 | 0.00 / 0.28 | clear |
| L | 7.60 / 10.13 / 10.33 / 17.49 | 15.27 | 1.95 | 0.07 / 0.76 | clear |
| HD | 11.57 / 14.31 / 14.51 / 26.68 | 26.19 | 0.50 | 0.00 / 0.22 | clear |

The fork overlap sits in its lateral arm (Y +23 to +35 mm, Z from 53–61 mm up to the crossbar) and, through the pitch range, the medial region (Y −14.55 mm); the cradle overlap is the P mount plate and the cradle's lateral side (Y −14.55 to +37.22 mm). The stage moves P 35 mm off the joint axis, so the fork arm, the P plate and the cradle must be redrawn around the gear pair, and the stage's output shaft becomes the pitch axis. **This was not forced into the drawing**: the redraw is CAD work for a later pass, and its layout choices are Craig's (14.4). (Superseded by section 15: drawn per Craig's 7:53 AM PT call D9.)

**Mass and CoM (ESTIMATE).** 187 g per stage (`docs/mechanical/ANKLE_STAGE.md` section 2), one per ankle: **+374 g per robot** at every size, added to `final()` through `sim/sim_mass.py` `PITCH_STAGE_G` (placed at the pitch axis on the shank; Jade's call for Craig's review). Whole-robot CoM (`sim/mujoco/results/mass_com.json`): 4.5–5.4 mm lower and within ±0.15 mm fore-aft.

**Heel-rise margin with the stage (option B):** stall over heel-rise need S 1.869, HD-S 1.639, M 1.516, HD-M 1.291, L 1.252, **HD 1.165** (A2 accepts it). The break-even stage efficiency at HD is about 0.815; the bench pass (η ≥ 0.92) gives about 1.13×.

### 14.3 Final masses (sim total, `final()`, high end, kg; margin to the 27.2 kg cap)

As of 7:30 AM PT, with the 187 g stage estimate; with the stage drawn (D9) see section 15.4.

| Size | final() low–high | Margin | With the undrawn items (`docs/parts/MASS_GAPS.md`) | Margin |
|---|---|---|---|---|
| S | 12.18–14.17 | 13.03 | 15.61 | 11.59 |
| HD-S | 13.60–15.76 | 11.44 | 16.53 | 10.67 |
| M | 13.24–15.41 | 11.79 | 16.75 | 10.45 |
| HD-M | 15.24–17.62 | 9.58 | 18.42 | 8.78 |
| L | 14.69–17.06 | 10.14 | 17.87 | 9.33 |
| HD | 15.90–18.39 | 8.81 | 19.21 | 7.99 |

### 14.4 Needs Craig's OK (open picks) — both resolved by Craig at 7:53 AM PT (D9: item 1, the lateral stage, drawn in section 15; D10: item 2, left until the walking results are in)

1. **How the stage is packaged.** Redraw the fork, cradle and heel base around a stage beside P on the lateral side (the keep-out is wider than the foot; section 13.2), or stand it above the pitch axis (raises the shank plane further), or move the stage to the shank and drive the pitch through a link. Not chosen here.
2. **The knee-yoke overlap** (14.1): shorten or reshape the yoke, or raise the knee, at S, HD-S, M, HD-M and HD. Shared with the knee job.

### 14.5 Jade's calls for Craig's review

- The stage mass sits at the pitch axis height on the shank in the mass model (no drawing yet).
- The firmware ankle soft limits are hand-added constants in `firmware/include/joint_limits.h` beside the generated tables (the generator does not rewrite them).
- The fork and cradle growth from the higher crossbar (+6 to +10 g per robot) is listed but not added to `final()`.

### 14.6 For the fabricator

The stage parts at all six sizes, one stage per ankle (2 per robot): pinion, output gear, 3 × 688ZZ per stage, plates, shaft, horn adapter, eccentric cups and fasteners (`bom/build_bom.py`, `docs/mechanical/ANKLE_STAGE.md` section 9). Bench test B44 (stage efficiency and HD heel-lift margin) comes before building the stage into a robot.

## 15. The pitch stage drawn beside the ankle (Craig 2026-12-10, 7:53 AM PT, D9)

Written 2026-12-10, about 8:50 AM PT, against main at d6bde02. Craig's calls (parent relay, 7:53 AM PT): **D9** redraw the fork, cradle and heel base so the 2.5:1 pitch stage fits **beside the ankle on the lateral side**; **D10** leave the knee-yoke overlap (14.1) until the walking results are in. The stage is now **drawn, not a keep-out**, at all six sizes: `cad/ankle_joint.scad` `stage_on = true` (set it false for the earlier direct drive; `stage_mode` and the 13.2/14.2 keep-out stay off). Checks: OpenSCAD 2021.01 with `--hardwarnings`, 336 interference and volume renders plus a bisection of the margins (about 600 renders); nothing built.

### 15.1 Layout

- **Why lateral of R's end.** The output gear's tip radius is 26.0 mm about the pitch axis. In any plane over the roll servo R it meets R before the eversion stop, so the gear plane sits outboard of R's lateral end (y = 36.22 mm): eversion carries the stage outward, inversion lifts it over R.
- **Stack, Y from the centre plane (same at every size):** inner plate 38.22–43.22 mm (bolted to the cradle crossbar's lateral end, which now runs out to 38.22), gear plane 43.72–53.72, outer plate 54.22–59.22, then the fork's lateral arm from 59.72 mm, one arm thickness (t_a) wide. The 50-tooth output gear is on the pitch axis on an 8 mm shaft that also carries the fork's lateral arm (the arm's horn recess is replaced by an 8 mm bore); the medial side (688ZZ on the stub, stop pin and pocket) is unchanged.
- **P moves 35 mm forward and turns end for end:** its shaft is 35 mm ahead of the pitch axis with the long side pointing back, so the servo body spans x_p − 1.22 to x_p + 44.0 mm (was x_p − 9.0 to x_p + 36.22): the body centre moves **7.78 mm forward**. The 20-tooth pinion sits on P's shaft through a **20.67 mm long, 12 mm horn adapter** from P's horn face (y = 23.05) to the gear plane. The cradle's P idler pocket, M2 ear holes and plug window move with it; the crossbar runs forward to cover P's new front end.
- **Plates:** 5 mm, the hull of a 14 mm ring at the output, a 12 mm ring at the pinion and three 6 mm tie posts **below the axis** at (x_p − 24, h_p − 20), (x_p + 21, h_p − 23), (x_p + 38, h_p − 17) mm, so the fork crossbar sweeping overhead clears the plate tops. With the stage on, P's mount plate is clipped at P's top face in front of the pitch axis (the raised 30° pocket wall stays behind it); the first run without that clip touched the fork at −34.34° (1.5 × 10⁻⁶ cm³) and was fixed before the checks below.
- **Heel base: unchanged.** Its lateral wing ends at 37.22 mm, 1.0 mm inside the inner plate; no redraw was needed (rendered volume identical to `RENDERED_WING`).

### 15.2 Interference at full range (empty intersection = clear)

Per size: the stage on the cradle (plates, posts, pinion, adapter and the gear disc) against the heel base, the forefoot and toe sweep, R with its plug keep-out and the ground at roll −35, −30, −20, −10, 0, 5, 10, 15°; the fork against the stage at pitch −34.34 (rigid dorsiflexion stop), −30 (bumper contact), −20, 0, 25, 50, 54.34°; the output gear against P and the cradle; the fork against everything below it at pitch −34.34, −30, 0, 25, 50 × roll −35, 0, 15; the cradle and P against the foot side at roll −35, −30, −20, 0, 15 × pitch 0 and −30; everything that moves with the leg against the ground at pitch −34.34, 0, 54.34 × roll −35, 15. **All clear at all six sizes.** Expected contacts only: the rigid parts meet at −36° (stop pin, 0.006 cm³, as drawn before) and the inner plate and adapter touch their mating faces (zero volume, the bolted and splined joints).

Margins (bisection, 6–7 steps; first contact):

| Size | Stage vs fork, dorsiflexion (rigid stop 34.34°) | Plantarflexion (rigid 54.34°) | Stage vs foot side, inversion (rigid 39.47°) | Eversion (rigid 17.77°) | Stage above ground at full eversion / inversion, mm | Lowest moving part above ground, mm |
|---|---|---|---|---|---|---|
| S | 40.5° | 94.3° | ≥ 79° (end of scan) | 35.4° | 20.6 / ≥ 39 | 11.9 (pitch −34.34°, roll −35°) |
| HD-S | 39.4° | 94.3° | ≥ 79° (end of scan) | 38.2° | 24.4 / ≥ 39 | 12.5 (pitch −34.34°, roll −35°) |
| M | 38.8° | 93.5° | ≥ 79° (end of scan) | 37.5° | 23.1 / ≥ 39 | 13.1 (pitch −34.34°, roll −35°) |
| HD-M | 37.7° | 93.5° | ≥ 79° (end of scan) | 40.3° | 26.9 / ≥ 39 | 14.4 (pitch −34.34°, roll −35°) |
| L | 37.1° | 93.5° | ≥ 79° (end of scan) | 38.9° | 25.0 / ≥ 39 | 15.0 (pitch −34.34°, roll −35°) |
| HD | 37.1° | 93.5° | ≥ 79° (end of scan) | 41.7° | 28.1 / ≥ 39 | 15.0 (pitch −34.34°, roll −35°) |

The tightest is the fork crossbar over the plate top in dorsiflexion: 2.8° (L, HD) to 6.1° (S) past the rigid stop. Ground figures are to a flat floor with the foot flat.

### 15.3 Width and the skin (engineering only)

| Size | Ankle width, direct drive → with the stage, mm | Added (all lateral) | Lateral reach from the centre plane | Past the foot's lateral edge (37.22 mm) | Foot width |
|---|---|---|---|---|---|
| S | 58.10 → 94.77 | +36.67 | 65.72 | 28.50 | 61.22 |
| HD-S | 65.45 → 102.12 | +36.67 | 69.39 | 32.17 | 63.02 |
| M | 59.90 → 96.57 | +36.67 | 66.62 | 29.40 | 64.82 |
| HD-M | 68.15 → 104.82 | +36.67 | 70.75 | 33.53 | 66.62 |
| L | 61.70 → 98.37 | +36.67 | 67.52 | 30.30 | 68.42 |
| HD | 69.50 → 106.17 | +36.67 | 71.42 | 34.20 | 68.42 |

The shank interface bolts stay centred on y = 0, so the fork is now asymmetric (one arm 36.67 mm further out). **Foot skin:** unaffected below the deck (the stage stays 20.6–28.1 mm above the ground and inside the foot's length; it is over the heel, not under the sole). **Ankle skin:** the existing sleeve does not fit over it as is. The sleeve has to cover a lateral bulge 28.5–34.2 mm past the foot edge (ankle cross-section about 95–106 mm wide at the plates instead of 58–70 mm), and three parts move against each other inside it: the fork's lateral arm (with the shank, −34 to +54° of pitch), the plates (with the cradle, −35 to +15° of roll) and the foot. A re-patterned sleeve with a pleat or slack over the lateral stage (as `docs/DECISIONS.md` already asks for at the ankles) is needed; the sleeve's radius grows by about half the added width, which raises the walking model's sleeve bending stiffness (k ∝ r²) if it keeps a tight tube.

### 15.4 Mass and centre of mass (ESTIMATE)

Per stage as drawn: the 187 g estimate (`docs/mechanical/ANKLE_STAGE.md` section 2) with its plates and shaft replaced by the drawn ones and the horn adapter added: plates and posts 21.40 cm³ of 6061 = 57.8 g (estimate 49.0), shaft 10.7–12.9 g (estimate 12.0), adapter 6.3 g (not in the estimate): **200.3–202.5 g per stage**. The fork and cradle grow against the frozen `RENDERED` volumes (which also carries the 30° stop's growth that section 14 left out). All of it is now in `final()` through `sim/sim_mass.py` `d9_net_g` (`bom/ankle_joint.py` `d9_delta_g`, `RENDERED_D9`):

| Size | Fork, cm³ (frozen → drawn) | Cradle, cm³ | Per robot added, g | final() low–high, kg | Margin, kg | Complete high (`docs/parts/MASS_GAPS.md`), kg | Margin, kg | Whole-robot CoM shift (x fwd / z), mm |
|---|---|---|---|---|---|---|---|---|
| S | 20.01 → 28.44 | 32.57 → 37.86 | +59.5 | 12.23–14.23 | 12.97 | 15.67 | 11.53 | +0.12 / -0.73 |
| HD-S | 36.27 → 50.32 | 50.99 → 56.93 | +77.4 | 13.68–15.83 | 11.37 | 16.61 | 10.59 | +0.14 / -0.89 |
| M | 25.26 → 35.83 | 37.04 → 40.68 | +61.4 | 13.30–15.47 | 11.73 | 16.81 | 10.39 | +0.12 / -0.82 |
| HD-M | 45.57 → 62.99 | 58.64 → 61.83 | +80.0 | 15.32–17.70 | 9.50 | 18.50 | 8.70 | +0.11 / -0.94 |
| L | 31.20 → 44.12 | 41.90 → 43.62 | +63.1 | 14.75–17.12 | 10.08 | 17.94 | 9.26 | +0.11 / -0.88 |
| HD | 50.69 → 69.93 | 62.61 → 64.68 | +82.2 | 15.98–18.47 | 8.73 | 19.29 | 7.91 | +0.11 / -0.99 |

Every size stays under the 27.2 kg cap (HD complete high end 7.91 kg under it). In the sim mass items (`sim_mass.ankle_items`) the stage is split by what it rides on: output gear and shaft (89.2–91.5 g) with the fork on the shank, on the pitch axis about 49 mm lateral; plates, posts, pinion, adapter, three 688ZZ and fasteners (111.0 g) on the pitch-to-roll body, about 17.4 mm ahead of the pitch axis and 48 mm lateral. Each shank body is 72–88 g lighter than before (the cradle-side stage parts moved to the pitch-to-roll body); the left and right stages mirror, so the whole-robot CoM moves only 0.11–0.14 mm forward and 0.73–0.99 mm down (`sim/mujoco/results/mass_com.json`, high case). At S the dock-convention CoM over the ankle axis goes from +0.48 to +0.61 mm (`docs/parts/MASS_GAPS.md`; still about 0, Craig's 3:27 AM PT target), and the pod move needed for CoM 0 from 4.37 to 3.47 mm (`docs/electrical/CONTACTOR_FIT.md`).

### 15.5 Jade's calls for Craig's review

- The stage mass split between the shank (output gear and shaft) and the pitch-to-roll body (the rest), at the drawn positions.
- The drawn fork and cradle growth is now added to `final()` (section 14 had left the 30° stop's +6 to +10 g out).
- Solid 6061 for the 12 mm horn adapter; tie posts below the axis; a 2 mm gap between R's end and the inner plate; P turned end for end so its body sits over the foot.

### 15.6 For the fabricator (not Craig's items)

Per stage (2 per robot, all sizes): the two 5 mm 6061 plates in the drawn outline (part `sg_plates`) and three 6 mm tie posts with M3 tie rods; the 8 mm output shaft, which now also carries the fork's lateral arm (shaft-to-arm clamp, key or pin TBD); the 20.67 mm long 12 mm horn adapter (bore and Feetech horn pattern TBD); M3 bolts from the inner plate into the cradle crossbar's lateral end (count TBD); the fork, cradle and P-plate reprints; the rest as section 14.6 and `docs/mechanical/ANKLE_STAGE.md` section 9. Bench B44 before building it in.

### 15.7 For the walking job (its files are not edited here)

- The mass model it reads (`sim/sim_mass.py` `ankle_items`, `total_kg`) now carries the drawn stage: +59.5 to +82.2 g per robot, the split above, and lighter shanks; `sim/mujoco/results/mass_com.json` was re-run with `sim/mujoco/mass_com.py` (no sim file edited). Walking results run before this commit used the 187 g stage at the pitch axis.
- The pitch servo P's body centre is 7.78 mm further forward (and the pinion 35 mm forward on its shaft); `sim/mujoco/build_model.py` places P's servo item, so it does not see this yet.
- The joint axes, ranges and stops are unchanged (30° dorsiflexion stop, rigid 34.34°; plantar 50, inversion 35, eversion 15°). The ankle is 36.67 mm wider on the lateral side: foot-to-foot and ankle-to-ankle clearance in narrow stance and crossover steps, and the ankle sleeve's radius if the walk-mode sleeve model keeps a tight tube.
