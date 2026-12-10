# ANKLE_JOINT.md — Ankle joint, first drawing (STS3250 pitch over roll, hard stops)

Written 2026-12-10, about 12:20 AM PT, against main at 30d85d4. Craig approved at 11:45 PM PT on 2026-12-09 drawing the ankle mechanically for the first time, with real hard stops, at 20° up (dorsiflexion) and 50° down (plantarflexion). CAD: `cad/ankle_joint.scad` (all six sizes, every part renders with `openscad --hardwarnings`). Numbers: `python3 bom/ankle_joint.py`; `test/test_ankle_joint.py` keeps this file, the script and the CAD equal. Masses and centres of mass are **ESTIMATES** (rendered volume × 1.20 g/cm³ Tough 2000; steel parts from their volume); nothing was built or weighed. HD-S and HD-M are **PROPOSALS** (`docs/SIZE_LADDER_PROPOSAL.md`), drawn because the CAD is parametric; they are not in the size table.

**Not in scope:** the 2.5:1 ankle stage (`docs/ANKLE_STAGE.md`, `cad/ankle_stage.scad`) stays an option only. This joint is the stock Feetech STS3250 in direct drive. Space for the stage is not reserved (it needs a 73 × 55 mm footprint per servo; see section 9).

## 1. What is drawn

Two STS3250 per leg, 4 per robot: ankle pitch (IDs 5 left, 11 right) and ankle roll (IDs 6, 12), `docs/pinout.md`. The chain follows `sim/mujoco/build_model.py` (pitch on the shank side, roll on the foot side):

shank → **fork** → pitch axis → **P** (pitch servo, body bolted to the cradle) → **cradle** → roll axis → **R** (roll servo, body bolted to the foot) → **heel base** → forefoot (`cad/forefoot.scad`).

| Part | Material | What it does |
|---|---|---|
| Fork (`part="fork"`) | Tough 2000, printed | Shank interface plate on top (4 × M3, section 4); lateral arm bolted to P's horn; medial arm carries a 688ZZ on the cradle's 8 mm stub and the 4 mm pitch stop dowel |
| Cradle (`part="cradle"`) | Tough 2000, printed | Crossbar P lies on; medial P mount plate (P's idler face, 4 × M2, stub socket, plug window, pitch stop pocket); front roll arm bolted to R's horn; rear roll arm with a 688ZZ on the heel base's stub; inversion stop lug |
| Heel base (`part="heel_base"`) | Tough 2000, printed | Sole block from the heel to the forefoot heel face; 2 mm deck bonded on the forefoot top; R mount plate (R's idler face, 4 × M2, stub socket, plug window, eversion stop corner and inversion stop ear); 10 sheath tunnels on the forefoot seat pattern |
| P, R | Feetech STS3250 (existing BOM row) | Servos, drawn as envelopes |
| 688ZZ × 2, 8 mm stub × 2, 4 mm dowel × 1, bumper pads × 4 | stock / TBD | Section 7 |

Frame: left foot, X forward from the back of the heel, Y lateral, Z up from the ground; the right foot is the mirror. P lies with its shaft along Y (horn lateral) and its long side forward. R lies with its shaft along X (horn forward), its long side lateral, on the heel-base deck. Each servo's idler side has an external 688ZZ on an 8 mm stub, so the leg load does not hang on the servo's idler boss.

**Why this layout.** The sim puts both axes at one point 0.039 H above the ground (17.97 mm at S). Two 45.22 × 24.72 × 35 mm servos cannot both turn about a point that low: each shaft is at least 9.0 mm from a body face, and the outer servo body must clear the inner one over its whole travel. The lowest direct-drive stack found is the one drawn: R fixed to the foot with its axis 2 mm above the forefoot top, the cradle just clearing R's lateral corner at full eversion, and P lying on the cradle. The pitch axis therefore sits 64.50–71.95 mm above the ground (section 2). That is the main finding of this drawing and the first item needing Craig's OK (section 8).

## 2. Per-size geometry

Formulas: `bom/ankle_joint.py` `layout()`, the same as the SCAD. The foot is the repo's anthropometric foot (`cad/dock.scad`: length 0.152 H) with the forefoot scaled by s (as the sim does); the knee height is the sim's straight-leg geometry (0.530 H − 110 s).

| Size | s / wall_k / H | Roll axis h_r | Pitch axis h_p | Sim ankle height | Shank interface plane | Knee axis (straight leg) | Shank left, interface to knee | Ankle width (fork, Y) | Foot width | R past the foot edge (lateral) | Heel overhang (above ground) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S | 1.0 / 1.0 / 449 mm | 23.36 mm | 64.50 mm | 17.97 mm | 95.75 mm | 127.97 mm | 32.22 mm | 58.10 mm | 48.00 mm | 12.22 mm | 9.35 mm |
| HD-S (PROPOSAL) | 1.075 / 1.5 / 483 mm | 24.03 mm | 68.24 mm | 19.49 mm | 103.16 mm | 137.74 mm | 34.58 mm | 65.45 mm | 51.60 mm | 10.42 mm | 12.96 mm |
| M | 1.15 / 1.0 / 516 mm | 24.71 mm | 66.60 mm | 20.48 mm | 98.75 mm | 146.98 mm | 48.23 mm | 59.90 mm | 55.20 mm | 8.62 mm | 3.82 mm |
| HD-M (PROPOSAL) | 1.225 / 1.5 / 550 mm | 25.38 mm | 70.71 mm | 22.00 mm | 106.99 mm | 156.75 mm | 49.76 mm | 68.15 mm | 58.80 mm | 6.82 mm | 8.33 mm |
| L | 1.3 / 1.0 / 584 mm | 26.06 mm | 68.70 mm | 23.52 mm | 101.75 mm | 166.52 mm | 64.77 mm | 61.70 mm | 62.40 mm | 5.02 mm | 0.00 mm |
| HD | 1.3 / 1.5 / 584 mm | 26.06 mm | 71.95 mm | 23.52 mm | 108.90 mm | 166.52 mm | 57.62 mm | 69.50 mm | 62.40 mm | 5.02 mm | 5.93 mm |

Notes on the table:
- **Roll axis** = forefoot top (9 s) + 2 mm deck + 12.36 mm (half of R's 24.72 mm side). It is 2.54 mm (L, HD) to 5.39 mm (S) above the sim's ankle height.
- **Pitch axis** = crossbar underside (roll axis + 22.28 mm eversion corner height + 1.5 mm bumper) + crossbar (5 s × wall_k) + 12.36 mm.
- **Shank interface plane** = pitch axis + 25.25 mm (P's front corner reaches 24.00 mm at full dorsiflexion and the P mount plate's stop disc reaches 24.25 mm at full plantarflexion; 1 mm clearance) + the fork plate (6 s × wall_k).
- **Shank left** is what remains between that plane and the knee axis if H and the knee height stay as they are. At S it is 32.22 mm.
- **Width**: the fork is 58.10–69.50 mm across, against a 48.00–62.40 mm foot. R's long side reaches 5.02–12.22 mm past the lateral foot edge. Both are above the ground (R's underside is at 11.00 mm or more).
- **Heel overhang**: the cradle's rear roll arm sits up to 12.96 mm behind the heel line (HD-S), 13.86 mm or more above the ground. The sole length does not change.
- **Pitch axis fore-aft**: 0.20 × foot length from the heel (13.65 mm at S), the sim's value.

## 3. Hard stops

| Joint | Travel (bumper contact) | Rigid stop if the bumper crushed to zero | Firmware soft limit (Jade's call) | Stop parts |
|---|---|---|---|---|
| Pitch, dorsiflexion | **20.0°** | 24.34° | 18° | 4 mm steel dowel in the fork's medial arm, 20 mm from the axis, runs in an annular pocket 6 mm deep in the cradle's P mount plate; 1.5 mm bumper pad on each pocket end |
| Pitch, plantarflexion | **50.0°** | 54.34° | 48° | same pocket, other end |
| Roll, inversion | **35.0°** | 39.47° | 33° | the heel base's medial stop ear (radial contact face, corner 19.24 mm from the axis) meets a 1.5 mm pad on the cradle's lug |
| Roll, eversion | **15.0°** | 17.77° | 13° | the R mount plate's lateral top corner (1 mm proud of R) meets a 1.5 mm pad on the crossbar underside, 31.5 mm from the axis |

The angles are the same at every size: the stop geometry is set by the servo, the pin radius and the bumper, which do not scale. The bumper material is **TBD** (not sourced); its stiffness sets where between the contact angle and the rigid angle an impact ends.

**Checked in CAD** (OpenSCAD intersection of the moving and fixed groups, `part="check_pitch"` and `part="check_roll"`; empty = clear): at all six sizes, pitch −20 / 0 / 25 / 50° each at roll −35 / 0 / 15°, and roll −35 / −30 / −20 / 0 / 15° — all clear (the stop pads are not counted as obstacles). Beyond the pads the rigid parts collide as intended: pitch −26° and 56° (dowel against the pocket end), roll −41° (ear against the lug) and roll 18° (plate corner against the crossbar), checked at S and, for roll, at HD. The checks include a 12 mm keep-out off each servo's plug face (ESTIMATE).

**Stop loads at servo stall** (4.903 N·m, `docs/ANKLE_STAGE.md` section 5): pitch dowel 245 N (20 mm radius; single shear 19.5 MPa in a 4 mm steel dowel); inversion ear 255 N (19.24 mm); eversion corner 156 N (31.5 mm lever). Impact loads in a fall are not estimated: bench test A-J4.

**Against the other joints' stop rule** (`docs/JOINT_STOPS.md`, Craig-approved 11:28 PM PT; that job left the ankle to this drawing): there, soft limit = target, bumper at soft + 2°, rigid at soft + 5°, with a firmware approach cap of 30 % of no-load speed in the last 10° before each soft limit. Here the soft limits are 2° inside the travel and the bumpers touch at the travel limits, so the bumper is at soft + 2° as there; the rigid stop lands at soft + 6.34° (pitch), + 6.47° (inversion) and + 4.77° (eversion) instead of + 5°, because the pad is 1.5 mm at a 20 mm pin radius (that file uses 14 mm for STS3215-class lugs; the STS3250 has 4.903 N·m stall, so this pin sits further out). The same approach cap should apply to the ankle in firmware (not changed here).

**ROM check.** Craig's 20° / 50° equals the sim joint limits (`sim/mujoco/build_model.py` ROM: ankle_dorsi 20, ankle_plantar 50) and the sheath table in `sim/unit1_sim.py` (50.0 and 20.0). **No mismatch.** Roll 35° inversion / 15° eversion are the sim's values, taken from the AAOS chart at goniometer.io: **human-textbook stand-ins**, not a Unit-1 requirement.

## 4. Interfaces

- **Shank (assumed; the knee job owns the shank).** The fork's top face is a flat plate at the interface plane (section 2), centred over the pitch axis, 2 × max(16, 11 s + 5) mm long in X and as wide as the fork in Y. It has 4 × Ø3.4 mm holes at ±(11 s − 4) mm in X and ±(15.5 s − 4) mm in Y: the corners of the old-femur bar section 31 s × 22 s that the sim uses for the tibia (`bar_w`, `bar_d` in `sim/mujoco/build_model.py`), less 4 mm. Assumed: the shank ends in a flat face of that section with 4 × M3 heat-set inserts. The knee job's `cad/ak45_knee_lib.scad` keeps knee-to-ankle at 110 × s; with this ankle the pitch axis is not at the sim's ankle point (section 8, item 1).
- **Forefoot.** The forefoot's flat heel face butts the heel base's front face, and the heel base's 2 mm deck is bonded on the forefoot top from the heel face to 1 mm behind the front roll arm. Adhesive: TBD (fabricator). `cad/forefoot.scad` is not changed.
- **Toe sheaths.** The heel base has 10 Ø2.1 mm tunnels on the forefoot's seat pattern (toe centres −17, −6.5, 2, 10.5, 19 mm × s from the centreline; rows 1.9 s and 7.1 s). The sheaths leave the heel's back face and rise behind the cradle's rear arm in a free loop to the shin. Minimum bend radius: TBD.
- **Servo cables.** Both servos' plugs are on the idler face; each mount plate has a plug window, and the moving arm on that side is shaped to stay out of a 12 mm plug keep-out over the full travel (checked, section 3). Cable lengths and the loop across the two joints: TBD.

## 5. Mass (ESTIMATE)

Per ankle (one leg). The two servos (2 × 74.5 g) are already in the budget and are not in the delta. The budget share is the feet's 40 % of the undrawn-structure guess (123–318 g × s³ × wall_k, `sim/variants.py`), split over two feet (`sim/mujoco/build_model.py`). Hardware: 2 × 688ZZ at 3.5 g (ESTIMATE from steel volume; vendor mass not sourced), 2 steel stubs Ø8 × (6.5 mm + arm), one Ø4 × 9 mm dowel, 4 g of screws (ESTIMATE).

| Size | Fork / cradle / heel base (cm³) | Printed (g) | Hardware (g) | New per ankle (g) | Budget share per ankle (g) | Delta per ankle (g) | Delta per robot (g) | Ankle CoM height | Sim lumping CoM height | Mass on the pitch side of the roll joint (g) |
|---|---|---|---|---|---|---|---|---|---|---|
| S | 20.01 / 32.57 / 22.13 | 89.7 | 21.8 | 111.4 | 24.6–63.6 | +47.8 to +86.8 | +95.6 to +173.6 | 45.5 mm | 15.9 mm | 137.6 |
| HD-S (PROPOSAL) | 36.27 / 50.99 / 24.89 | 134.6 | 24.7 | 159.2 | 45.8–118.5 | +40.7 to +113.4 | +81.4 to +226.8 | 50.0 mm | 16.0 mm | 179.2 |
| M | 25.26 / 37.04 / 28.26 | 108.7 | 22.5 | 131.1 | 37.4–96.7 | +34.4 to +93.7 | +68.8 to +187.4 | 47.1 mm | 17.3 mm | 149.3 |
| HD-M (PROPOSAL) | 45.57 / 58.64 / 31.79 | 163.2 | 25.7 | 188.9 | 67.8–175.4 | +13.5 to +121.1 | +27.1 to +242.2 | 52.2 mm | 17.1 mm | 199.6 |
| L | 31.20 / 41.90 / 36.68 | 131.7 | 23.2 | 154.9 | 54.0–139.7 | +15.2 to +100.9 | +30.4 to +201.7 | 48.4 mm | 18.9 mm | 162.2 |
| HD | 50.69 / 62.61 / 36.19 | 179.4 | 26.3 | 205.6 | 81.1–209.6 | -4.0 to +124.6 | -7.9 to +249.1 | 53.3 mm | 17.7 mm | 210.5 |

Per ankle the drawn structure is −4.0 g (HD, against the high guess) to +124.6 g (HD, against the low guess) off the budget share; at S it is +47.8 to +86.8 g. Per robot: −7.9 g to +249.1 g. Against the 27.2 kg cap this is small (the HD estimate is 14.14–16.33 kg, `docs/SYSTEMS_SPEC.md` section 12). The mass budget and the sim are **not** changed by this commit.

## 6. Centre of mass effect

The sim hangs both ankle servos at its ankle point (17.97–23.52 mm high) and the heel lump at half that height, so the sim's ankle mass centre sits at 15.9–18.9 mm. The drawn ankle's mass centre (structure, both servos, hardware) is at 45.5–53.3 mm: **29.5–35.6 mm higher** (table above). At S, 137.6 g of the drawn ankle's 260.4 g (fork, cradle and P: 52.8 %) rides on the pitch side of the roll joint; the sim puts one servo (74.5 g) there. Effects for the sim job: the foot is lighter and the "ankle" body heavier than modelled; the pitch axis is 41.14–45.89 mm above the roll axis instead of on it; swing inertia about the knee falls slightly (mass moves up the leg). **Sim and firmware are not changed here** (section 8).

## 7. Fit check

- **Against the forefoot:** R rests on the 2 mm deck, so it clears the forefoot top by 2 mm; the front roll arm's boss is 3.36 mm above the forefoot top and its front face is 0.5 mm behind the toe-slot zone (MTP axis − 5 s), outside the big toe's sweep at 70° extension (up to 19.2 × s mm high in front of that line). Checked in CAD at every pose of section 3 with the forefoot block and the toe sweep box as obstacles.
- **Servo envelopes:** from the Feetech ST-3250-C001 drawing (ftservo wiki): body 45.22 × 24.72, case 31.6 mm plus the 3.4 mm spline boss. The shaft offset is 9.0 mm from the body end (repo value, `docs/ANKLE_STAGE.md`); the drawing's bottom view reads about 10.3 mm. The idler-face M2 holes are drawn at 8.2 and 32.5 mm from the shaft, ±10.25 mm across, read off the drawing's pixels. The horn seat face is **assumed** 6.0 mm off the case, with a Ø20 mm horn. All four go to the fabricator to measure on a sample before printing.
- **Load path:** one-leg static at the HD high estimate is 160 N; with the femur's ×3 factor (`cad/femur_knee.scad`), 481 N, shared by each joint's horn side and its 688ZZ (C0r 710 N, `docs/ANKLE_STAGE.md` section 5). Feetech publishes no radial-load limit for the horn side: bench A-J3.

## 8. Decisions

**Needs Craig's OK (hard calls; the conservative option is drawn):**
1. **Pitch axis height.** The pitch axis is 64.50–71.95 mm above the ground; the sim and firmware assume both ankle axes at 17.97–23.52 mm. Drawn: H, the hip and the knee height unchanged, so 32.22 mm (S) to 64.77 mm (L) of shank is left above the ankle. Options: (a) accept, and the sim and firmware get offset axes and a shorter knee-to-pitch link; (b) lengthen the leg by 45.18–48.75 mm so the knee-to-pitch link stays 110 × s (H grows; the size table changes). The 5 toe servos, which the sim puts on the shin, may not fit in the shank that remains at S in either case without (b).
2. **Ankle width and lateral overhang.** The fork is wider than the foot (58.10 vs 48.00 mm at S), and R reaches past the lateral foot edge by 5.02–12.22 mm. Narrowing needs a smaller servo or a linkage.
3. **Parallel-linkage alternative.** Both servos on the shank driving the foot through two rods and a universal joint would put both axes at the sim's ankle point and move mass up the leg, but needs rod ends (not sourced) and coupled firmware. Not drawn; listed as the alternative if item 1 is not acceptable.

**Jade's calls for Craig's review:**
- Pitch on the shank side, roll on the foot side (the sim's and firmware's joint order); the roll servo's body on the foot, the pitch servo's body on the cradle.
- External 688ZZ bearings on 8 mm stubs on each idler side (the bearing `docs/ANKLE_STAGE.md` already sourced).
- Printed Tough 2000 for fork, cradle and heel base, as the rest of the frame (`docs/FAB_GUIDE.md`); bench proof load A-J1.
- Bumper contact at exactly the travel limits; firmware soft limits 2° inside (18 / 48 / 33 / 13°).
- Roll axis on the foot centreline, R's long side lateral (keeps it away from the other foot).
- Forefoot joined by a bonded butt joint plus a 2 mm bonded deck lap (the forefoot's heel face has no fastener features).
- Pitch axis fore-aft at 0.20 × foot length (the sim's value).

## 9. For the fabricator (not Craig's items)

- Measure on an STS3250 sample: shaft offset (9.0 vs about 10.3 mm), idler-face M2 hole positions, horn seat height and diameter and its bolt pattern, idler boss height (1.5 mm drawn), plug height (12 mm keep-out drawn).
- Parts to source (TBD, no prices): bumper pad material and pads (1.5 mm, 4 per ankle); 8 mm hardened stubs, 6 mm press socket plus the arm thickness plus retention (2 per ankle); 4 mm steel dowels, 9 mm (1 per ankle); M2 and M3 screws (the repo kits in the BOM may cover them); M3 heat-set inserts in the shank; adhesive for the forefoot bond. 688ZZ: 2 per ankle, 8 per robot, sourced in `docs/ANKLE_STAGE.md` section 5.
- Ankle stage space: not reserved. If the stage option (it failed Craig's condition; option only) is ever revived, the ankle must be redrawn (the stage's 52 mm gear does not fit beside P or R here).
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

## 11. Reproduce

```
python3 bom/ankle_joint.py
openscad --hardwarnings -D 'variant="M"' -D 'part="assembly"' -o ankle_M.stl cad/ankle_joint.scad
openscad -D 'variant="S"' -D 'part="check_pitch"' -D 'pitch=50' -D 'roll=-35' -o x.stl cad/ankle_joint.scad   # empty = clear
```
