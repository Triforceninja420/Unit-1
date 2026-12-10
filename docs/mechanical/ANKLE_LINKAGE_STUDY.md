# ANKLE_LINKAGE_STUDY.md — Parallel-linkage ankle against the drawn direct-drive ankle (study, option only)

Written 2026-12-10 (PT) by Jade for Craig's item 3 of his 12:48 AM PT answers: study a parallel-linkage ankle as an alternative to the drawn design, compare it with direct drive per size, give a recommendation. The drawn ankle (`docs/mechanical/ANKLE_JOINT.md`, `cad/ankle_joint.scad`, `bom/ankle_joint.py`) is **not replaced**. Numbers come from `bom/ankle_linkage_study.py` (run it to reproduce every table); concept CAD is `cad/ankle_linkage.scad` (envelopes only). Everything marked ESTIMATE is a formula-level figure, not a CAD or vendor number. No parts are sourced and there are no prices.

## 1. Verdict

**Keep direct drive as the design of record. Do not switch now.** The linkage is a credible fallback, not a better ankle across the board. Per size, the reading is:

- **What the linkage wins.** The joint centre sits at 21.5 to 24.2 mm (pitch and roll axes meet in one point), against 64.50 to 71.95 mm for the drawn pitch axis. That is within 0.7 to 3.5 mm of the sim's single ankle point, so it needs none of the offset-axes work of `docs/mechanical/ANKLE_JOINT.md` section 11 and no foot wing (foot stays 48 to 62.4 mm wide, against 61.2 to 68.4 mm). At neutral it has 8.17 N m of pitch torque at S against the stock 4.90 (x1.67 at every size) and 9.92 to 10.32 N m of roll. The swing inertia of the ankle about the knee is 3.5 to 9.3 % lower at every size, and per ankle the mass differs by -36.6 to -0.5 g (ESTIMATE; the difference at S and M is inside the estimate's error).
- **What it loses.** It does not reach the whole drawn range: 1 to 3 of 165 test poses are lost at the corner of full dorsiflexion with full inversion (table in section 4). In the weakest poses its torque falls to 4.20 to 5.08 N m of pitch and 7.03 to 7.33 N m of roll, no better than the stock 4.90 on pitch (x0.86 at S). Its speed falls to 175 to 225 deg/s in the worst poses against 450. Backlash is about 0.85 to 1.04 deg against 0.56 (ESTIMATE; four rod ends are the extra play). It has 28 parts against 14, a coupled two-servo drive for both axes, two rods that must be set to length, and a cage that is not yet fitted to the shank.
- **So:** direct drive is simpler, drawn to the stops, and Craig chose it. The linkage buys a low axis and a narrow foot at the price of range, speed, play and complexity. Revisit it only on a trigger (section 7).

## 2. What was studied

A concept, not a drawing. Dimensions scale with the size factor s (as `cad/ankle_joint.scad`); the servo packaging does not.

- **Joint.** A universal joint (cross with four 688ZZ and four 8 mm stubs, ESTIMATE of the parts) with the two axes meeting at U, pitch over roll as in the drawn ankle. U sits 10.5 mm above the deck top: 9.5 mm bearing boss plus 1.0 mm (ESTIMATE).
- **Drive.** Two STS3250 in a printed cage in the shank, shafts along X side by side (shaft offset 13.4 mm from the centre plane, shaft 30 mm above U), each with a crank of radius 18 s mm. A rod runs from each crank pin to a lug on the foot at 15 s mm forward of U and 15 s mm to the side, 9.5 mm below U. Both servos turning the same way pitch the foot; turning opposite ways roll it.
- **Kinematics.** Exact per-pose inverse kinematics (circle-sphere intersection, the branch nearest the neutral crank angle), on the grid of all poses of the drawn stops: pitch -20 to 50 deg in 5 deg steps by roll -35 to 15 deg in 5 deg steps (165 poses). A pose counts as reached when the crank swing is at most 80 deg from neutral and the rod-to-crank transmission angle stays between 20 and 160 deg (design rules, ESTIMATE). Torque and speed come from the numerical Jacobian of crank angle against joint angle: servo torque is the transpose-inverse of the Jacobian times the joint torque, capability is the joint torque that brings the first servo to 4.903 N m (stall) or 1.57 N m (rated); speed is 450 deg/s divided by the largest Jacobian column (stock figures from `docs/mechanical/ANKLE_STAGE.md`).
- **Mass, inertia, backlash.** Printed parts by formula from the geometry (Tough 2000 at 1.20 g/cm3, walls scaled with wall_k like the drawn ankle), hardware by the drawn ankle's own figures, rods 4 mm aluminium (material TBD), rod ends 1.5 g each (generic, not sourced). The direct drive uses its rendered volumes, so the two columns have different precision. Swing inertia is the point-mass sum of the lumps about the knee axis, straight leg. Backlash adds the servo's 0.5 deg (scaled by the lever ratio), 0.05 mm of play at each rod end and 0.02 mm of bearing play over 20 mm (all ESTIMATE).

| Size | s | Joint centre height h_u (mm) | Attach point forward of U, a = b (mm) | Crank radius (mm) | Rod length, centre to centre (mm) | Shank length knee to joint (mm) | Offset of h_u over the sim ankle point (mm) |
|---|---|---|---|---|---|---|---|
| S | 1.00 | 21.50 | 15.0 | 18.0 | 42.8 | 106.47 | +3.53 |
| HD-S (PROPOSAL) | 1.07 | 22.17 | 16.1 | 19.3 | 42.9 | 115.57 | +2.68 |
| M | 1.15 | 22.85 | 17.2 | 20.7 | 42.9 | 124.13 | +2.37 |
| HD-M (PROPOSAL) | 1.23 | 23.52 | 18.4 | 22.1 | 43.0 | 133.22 | +1.52 |
| L | 1.30 | 24.20 | 19.5 | 23.4 | 43.1 | 142.32 | +0.68 |
| HD | 1.30 | 24.20 | 19.5 | 23.4 | 43.1 | 142.32 | +0.68 |

## 3. Pitch axis height and the sim

| Size | Linkage: pitch axis = roll axis (mm) | Direct: pitch axis (mm) | Direct: roll axis (mm) | Sim ankle point (mm) | Direct pitch axis over sim (mm) | Linkage axis over sim (mm) | Shank length knee to pitch axis: direct / linkage (mm) |
|---|---|---|---|---|---|---|---|
| S | 21.50 | 64.50 | 23.36 | 17.97 | +46.53 | +3.53 | 63.47 / 106.47 |
| HD-S (PROPOSAL) | 22.17 | 68.24 | 24.03 | 19.49 | +48.75 | +2.68 | 69.50 / 115.57 |
| M | 22.85 | 66.60 | 24.71 | 20.48 | +46.12 | +2.37 | 80.38 / 124.13 |
| HD-M (PROPOSAL) | 23.52 | 70.71 | 25.38 | 22.00 | +48.71 | +1.52 | 86.04 / 133.22 |
| L | 24.20 | 68.70 | 26.06 | 23.52 | +45.18 | +0.68 | 97.82 / 142.32 |
| HD | 24.20 | 71.95 | 26.06 | 23.52 | +48.43 | +0.68 | 94.57 / 142.32 |

Reading: the linkage puts both axes at one point 0.68 to 3.53 mm over the sim's ankle point, so the sim's ankle model (two hinges at one point) is almost the real thing, and the offset-axes section of `docs/mechanical/ANKLE_JOINT.md` (section 11) would not be needed for it. The shank would be 106.47 to 142.32 mm instead of the sim's 110 s (or the 63.5 to 97.8 mm left over the drawn pitch axis). The drawn design costs 41 to 46 mm of offset between the pitch and roll axes, which Craig accepted at 12:48 AM PT.

## 4. Width, mass, range of motion

**Width.** The linkage has no wing: the rods land on lugs inside the foot's 48 s width. Its cost is a servo cage of 56.8 to 59.8 mm that sits in the shank; it is not fitted, because there is no shank part in `cad/`.

| Size | Linkage: servo cage width (mm) | Direct: fork width (mm) | Linkage: foot width (mm) | Direct: foot width with the wing (mm) | Linkage: cage behind the heel line (mm) | Direct: cradle rear arm behind the heel line (mm) |
|---|---|---|---|---|---|---|
| S | 56.8 | 58.1 | 48.00 | 61.22 | 12.0 | 9.4 |
| HD-S (PROPOSAL) | 59.8 | 65.5 | 51.60 | 63.02 | 11.3 | 13.0 |
| M | 56.8 | 59.9 | 55.20 | 64.82 | 7.7 | 3.8 |
| HD-M (PROPOSAL) | 59.8 | 68.2 | 58.80 | 66.62 | 7.0 | 8.3 |
| L | 56.8 | 61.7 | 62.40 | 68.42 | 3.3 | 0.0 |
| HD | 59.8 | 69.5 | 62.40 | 68.42 | 4.8 | 5.9 |

**Mass and inertia** (per ankle, servos included in both columns; the drawn ankle's numbers include the foot wing, `docs/mechanical/ANKLE_JOINT.md` section 5). The linkage puts both servos in the shank and none at the foot.

| Size | Linkage per ankle (g) | Direct per ankle, with the wing (g) | Difference (g) | Linkage CoM height (mm) | Direct CoM height (mm) | Linkage swing inertia about the knee (g m²) | Direct (g m²) | Difference |
|---|---|---|---|---|---|---|---|---|
| S | 266.9 | 267.4 | -0.5 | 49.5 | 44.4 | 1.763 | 1.944 | -9.3 % |
| HD-S (PROPOSAL) | 299.7 | 314.7 | -15.0 | 49.1 | 49.1 | 2.500 | 2.598 | -3.8 % |
| M | 278.8 | 286.7 | -7.9 | 49.3 | 46.2 | 2.800 | 3.017 | -7.2 % |
| HD-M (PROPOSAL) | 314.5 | 343.5 | -29.0 | 48.7 | 51.5 | 3.834 | 3.974 | -3.5 % |
| L | 293.0 | 309.1 | -16.1 | 48.8 | 47.7 | 4.220 | 4.497 | -6.1 % |
| HD | 322.9 | 359.5 | -36.6 | 48.5 | 52.6 | 4.674 | 4.857 | -3.8 % |

At S and M the difference is within the error of the estimate. At HD-S, HD-M and HD the linkage is lighter by 15 to 37 g per ankle, mostly because the drawn parts grow with wall_k (the cage wall and cranks are scaled the same way, so this is not a thickness advantage).

**Range of motion** against the stops of the drawn ankle (20 deg dorsiflexion, 50 deg plantarflexion, 35 deg inversion, 15 deg eversion). The drawn ankle reaches the whole rectangle by construction (102 poses checked in CAD).

| Size | Direct: grid poses reached | Linkage: grid poses reached | Linkage: poses lost (pitch / roll, deg) | Largest crank swing (deg) | Transmission angle range (deg) |
|---|---|---|---|---|---|
| S | 165 / 165 | 162 / 165 | -20 / -35; -20 / -30; -15 / -35 | 63 | 53 to 158 |
| HD-S (PROPOSAL) | 165 / 165 | 162 / 165 | -20 / -35; -20 / -30; -15 / -35 | 64 | 52 to 156 |
| M | 165 / 165 | 163 / 165 | -20 / -35; -15 / -35 | 68 | 51 to 160 |
| HD-M (PROPOSAL) | 165 / 165 | 164 / 165 | -20 / -35 | 68 | 50 to 159 |
| L | 165 / 165 | 164 / 165 | -20 / -35 | 68 | 49 to 158 |
| HD | 165 / 165 | 164 / 165 | -20 / -35 | 68 | 49 to 158 |

The poses lost are all the corner of dorsiflexion with strong inversion, where one rod must lift the foot's lateral edge while the other lowers it and the crank runs past 80 deg or the rod lines up with the crank (transmission angle near 160 deg). A longer crank would recover them at the cost of torque; the crank was sized to keep the neutral ratio at x1.67.

## 5. Torque, speed, backlash, rod load

Stock STS3250: 4.903 N m stall, 1.57 N m rated, 450 deg/s no load, backlash up to 0.5 deg (`docs/mechanical/ANKLE_STAGE.md`). Drawn direct drive uses one servo per axis at 1:1. In the linkage, both servos share both axes, so the pure-pitch number is the joint torque that brings the first servo to its limit, and the "together" column is pitch and roll torque equal and at the same time.

| Size | Direct: stall per axis (N m) | Linkage: pitch at neutral (N m) | Linkage: roll at neutral (N m) | Linkage: pitch, weakest pose (N m) | Linkage: roll, weakest pose (N m) | Linkage: pitch and roll together (equal), weakest pose (N m) | Weakest pitch vs direct | Rated (continuous) pitch, weakest pose (N m) |
|---|---|---|---|---|---|---|---|---|
| S | 4.90 | 8.17 | 10.32 | 4.20 | 7.33 | 2.85 | x0.86 | 1.35 |
| HD-S (PROPOSAL) | 4.90 | 8.17 | 10.20 | 4.47 | 7.32 | 2.97 | x0.91 | 1.43 |
| M | 4.90 | 8.17 | 10.09 | 4.70 | 7.30 | 3.05 | x0.96 | 1.50 |
| HD-M (PROPOSAL) | 4.90 | 8.17 | 10.00 | 4.90 | 7.25 | 3.11 | x1.00 | 1.57 |
| L | 4.90 | 8.17 | 9.92 | 5.08 | 7.03 | 3.14 | x1.04 | 1.63 |
| HD | 4.90 | 8.17 | 9.92 | 5.08 | 7.03 | 3.14 | x1.04 | 1.63 |

The sim's HD toe-edge peak is 4.13 N m (`docs/mechanical/ANKLE_STAGE.md`): the weakest linkage pitch pose stays above it at every size (4.20 N m at S to 5.08 N m at L and HD, x1.02 to x1.23 over 4.13), but pitch and roll together in the worst pose get only about 2.9 to 3.1 N m. Against the stock 4.90 the weakest pitch pose is x0.86 at S, x0.91 at HD-S, x0.96 at M, x1.00 at HD-M and x1.04 at L and HD.

| Size | Direct: speed (deg/s, no load) | Linkage: pitch at neutral (deg/s) | Linkage: roll at neutral (deg/s) | Linkage: pitch, slowest pose (deg/s) | Linkage: roll, slowest pose (deg/s) |
|---|---|---|---|---|---|
| S | 450 | 540 | 428 | 209 | 176 |
| HD-S (PROPOSAL) | 450 | 540 | 433 | 225 | 192 |
| M | 450 | 540 | 437 | 202 | 175 |
| HD-M (PROPOSAL) | 450 | 540 | 441 | 208 | 178 |
| L | 450 | 540 | 445 | 223 | 193 |
| HD | 450 | 540 | 445 | 223 | 193 |

Pitch is x1.20 faster than stock at neutral (the crank turns 0.83 deg per joint degree), roll is x0.95 to x0.99; in the worst poses both fall to about 40 % of stock. Rated (continuous) pitch torque in the weakest pose is 1.35 to 1.63 N m against 1.57 for the drawn ankle.

| Size | Direct (deg) | Linkage: servos (pitch / roll, deg) | Linkage: rod ends (pitch / roll, deg) | Linkage: bearings (deg) | Linkage: total (pitch / roll, deg) |
|---|---|---|---|---|---|
| S | 0.56 | 0.60 / 0.48 | 0.38 / 0.38 | 0.06 | 1.04 / 0.91 |
| HD-S (PROPOSAL) | 0.56 | 0.60 / 0.48 | 0.36 / 0.36 | 0.06 | 1.01 / 0.89 |
| M | 0.56 | 0.60 / 0.49 | 0.33 / 0.33 | 0.06 | 0.99 / 0.88 |
| HD-M (PROPOSAL) | 0.56 | 0.60 / 0.49 | 0.31 / 0.31 | 0.06 | 0.97 / 0.86 |
| L | 0.56 | 0.60 / 0.49 | 0.29 / 0.29 | 0.06 | 0.95 / 0.85 |
| HD | 0.56 | 0.60 / 0.49 | 0.29 / 0.29 | 0.06 | 0.95 / 0.85 |

Rod loading, worst pose, one servo at stall (the foot's load goes through the joint, not the rods, so this is the torque path only):

| Size | Rod axial force at one servo's stall, worst pose (N) | Euler buckling load of a 4 mm aluminium rod (N) | Margin |
|---|---|---|---|
| S | 727 | 4678 | x6.4 |
| HD-S (PROPOSAL) | 633 | 4659 | x7.4 |
| M | 687 | 4640 | x6.8 |
| HD-M (PROPOSAL) | 631 | 4621 | x7.3 |
| L | 559 | 4602 | x8.2 |
| HD | 559 | 4602 | x8.2 |

## 6. Part count and building it

| Direct drive (drawn) | Count | Linkage (concept) | Count |
|---|---|---|---|
| fork | 1 | foot base | 1 |
| cradle | 1 | cross | 1 |
| heel base | 1 | shank clevis | 1 |
| STS3250 | 2 | servo cage | 1 |
| 688ZZ | 2 | crank | 2 |
| 8 mm stub | 2 | STS3250 | 2 |
| 4 mm dowel | 1 | 688ZZ | 4 |
| bumper pad | 4 | 8 mm stub | 4 |
|  |  | rod | 2 |
|  |  | rod end | 4 |
|  |  | stop dowel | 2 |
|  |  | bumper pad | 4 |

Counted per ankle, without fasteners: **14 direct, 28 linkage**. Complexity to build:

| Item | Direct drive (drawn) | Parallel linkage (concept) |
|---|---|---|
| Printed parts | 3 | 6 (foot base, cross, shank clevis, servo cage, two cranks) |
| Press fits and bearing seats | 2 stubs, 2 bearings | 4 stubs, 4 bearings, plus 4 rod-end seats |
| Lengths that must be set | none | 2 rod lengths (threaded ends or shims), to about 0.1 mm for matched cranks |
| Calibration | 2 servo zeros | 2 servo zeros plus a pose check (pitch and roll sweep against an inclinometer) |
| Firmware | 1 servo per axis, direct command | one 2 x 2 mapping with a per-pose solve or table, coupled torque limit (a parallelogram in pitch-roll torque space) |
| Sim | two hinges with their own actuators (as `sim/mujoco/build_model.py`) | closed chain (equality constraints) or a tabulated transmission, new actuator model |
| Failure of one servo | one axis lost | both axes degraded |
| Hard stops | drawn, proven in CAD (A-J2 to A-J4) | not drawn: needed at the joint (two dowel stops, ESTIMATE of the parts) |
| Fit to the shank and the toe sheaths | drawn with the interface plate and sheath tunnels | not checked: the 37.6 mm cage over the heel and the rods across the sheath path need a fit check |

## 7. Why this verdict, and what would change it

1. **The drawn design is finished, drawn to its stops and fit-checked** at all six sizes, and Craig chose it at 12:48 AM PT. The linkage is a concept with unchecked fits.
2. **The linkage's gain is the low axis**, and that matters only if the offset axes cost something. The sim has not run them yet (`docs/mechanical/ANKLE_JOINT.md` section 11 is the work the sim and firmware jobs still owe). Until then the cost is a guess.
3. **Range, speed and play get worse**, and two of the three are what the drawn ankle's hard stops and the 450 deg/s no-load figure rely on.
4. **It doubles the part count and couples the two ankle servos.** The firmware, sim and fault handling all change.

Revisit the linkage if **any** of these happens:

- the sim with the offset axes (the sim job's opt-in) shows the 41 to 46 mm offset hurts balance, push recovery or gait, by the existing sim criteria;
- the bench test A-J5 or the shank fit check shows the drawn ankle's fork does not fit the shank at S or HD-S (the shank above the fork is the shortest there);
- a heavy size needs more ankle torque than the stock 4.903 N m (the linkage gives x1.67 on pitch at neutral, but only x0.86 to x1.04 in the worst pose), and the 2.5:1 stage (`docs/mechanical/ANKLE_STAGE.md`, failed Craig's condition, option only) is not preferred.

If it is revived, build one at M first and run the bench tests below.

## 8. Bench tests if the concept is built

| ID | Test | Pass |
|---|---|---|
| L-B1 | Rod lengths: set both to the table's centre-to-centre length, sweep pitch and roll with an inclinometer | foot angles within 0.5 deg of the table over the grid |
| L-B2 | Reach: drive each of the 165 grid poses | the lost corner poses of section 4 match the prediction, no rod or crank contact |
| L-B3 | Joint backlash: rock the foot by hand at neutral, measure the angle at the servo-held position | about 1 deg or less, otherwise rod-end preload is needed |
| L-B4 | Torque: hold pitch and roll against a force gauge at three poses (neutral, weakest, corner) | within 15 % of section 5 |
| L-B5 | Rod buckling: load a rod end to end to twice the table's force | no bend |

## 9. Jade's calls

- **Concept parameters.** a = b = 15 s mm and crank 18 s mm were picked after a sweep (crank 12 to 18 mm, attach 13 to 15 mm): a longer attach lever than crank loses the stroke, a longer crank costs torque. The first sweep (attach 20 s mm, crank 12 to 18 mm) lost 22 to 116 of the 165 poses at S and L. With a = b = 15 s, a crank of 16 s lost 4 to 7 poses and 18 s lost 1 to 3, which is what is used.
- **Joint height** 10.5 mm over the deck follows the drawn heel base's deck at 9 s + 2 mm (the same as `docs/mechanical/ANKLE_JOINT.md`).
- **Cranks point outward, rods run inward and down**, so the rods stay outside the cross (lugs at 15 s mm from the centre plane, the cross is 11 mm half-width).
- **Pose rules** (crank swing at most 80 deg, transmission 20 to 160 deg) are design rules of thumb, not tested limits.
- **Left out on purpose:** a draw of the shank interface (no shank CAD in the repo), and any pricing.

## 10. Needs Craig's OK

Nothing is open: his 12:48 AM PT decision stands (the drawn ankle is not replaced). The only choice that would come back to him is a design one, if he wants the linkage built anyway: it is option only here.

## 11. For the fabricator (not Craig's items)

- Rod ends and rods: nothing is sourced. Needed for the study only if it is built: 4 small ball-link rod ends (the 1.5 g each is a placeholder), 2 rods of 4 mm (aluminium or carbon, TBD), measured play.
- Measure on an STS3250 sample: horn bolt pattern and seat height for the crank, and shaft offset, as in `docs/mechanical/ANKLE_JOINT.md` section 9.
- A cross with four 688ZZ pockets and 4 stubs, in the same press-fit practice as the drawn ankle.
- Two dowel stops at the cross, 4 bumper pads (same as the drawn ankle).
- No BOM rows are added: nothing here is sourced.

## 12. Reproduce

```
python3 bom/ankle_linkage_study.py                       # all tables
python3 bom/ankle_linkage_study.py --pose S 50 -20      # crank angles for a pose (CAD input)
openscad -D 'sz="S"' -D th=50 -D ph=-20 -D al1=-49.084 -D al2=-13.552 cad/ankle_linkage.scad
python3 -m pytest test/mechanical/test_ankle_linkage_study.py
```

Preview renders of S at neutral and at two poses (pitch 50 and roll -20; pitch -10 and roll -35) come from the openscad line above with the crank angles the script prints; they are not stored in the repo.
