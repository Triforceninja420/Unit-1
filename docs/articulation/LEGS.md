# LEGS.md — swiveling subtalar ankle, knee twist and hip flexion to 120° (full articulation items 3, 7 and 8)

Written 2026-12-10 by Jade (JAD-83) for Craig. **Status: designed on paper and drawn as concept CAD; nothing built, and the MuJoCo walk was not re-run for these changes** (the walk-sim files belong to the walk pass 3 job). Concepts: Craig's 4:05 AM PT entry in `docs/DECISIONS.md` (ankle roll re-clocked to about 40° oblique; passive knee twist ±15°; hip 120° with the HIP_RELIEF_120 cuts and the deck moves). The D9 2.5:1 pitch stage and the stock STS3250 ankle servos are kept. Numbers: `bom/articulation.py` (generated block below). CAD: `cad/leg_articulation.scad`. Primary configuration: the full silicone body.

## 1. Swiveling subtalar ankle (item 3)

**Target range.** Inversion 35°, eversion 15° (AAOS subtalar values, as used in `sim/audit/human_ref.py`; Milgrom et al. 1985, Foot Ankle 6(3), measured a mean inversion of 32°). The human subtalar axis rises 41 ± 9° from the horizontal and points 23 ± 11° medially (Isman & Inman 1969, Bull Prosthet Res 10-11), so a turn of the heel about it combines inversion with toe-in (adduction): the swivel a foot makes on uneven ground.

**Mechanism and placement** (`cad/leg_articulation.scad`, part "subtalar"). The roll axis moves from horizontal to a **hinge rising forward at 40° in the sagittal plane** (Craig's "about 40° oblique"; the 23° medial angle is left out so the left and right feet mirror simply: Jade's call for Craig's review). The **STS3250 roll servo stays flat** in the cradle under the pitch fork, because tilting it along the axis would add 16.7 mm of ankle height. Its horn drives a **lever on the hinge through a push rod**, horn : lever = 1 : 1.3, which buys back most of the frontal torque the tilt costs (cos 40° = 0.766). The hinge pin, the rod ends and the push rod are for the fabricator. The foot below the hinge is unchanged (the toe and foot jobs' files are not touched).

**What the re-clock does.** Turning 35° about the 40° axis gives 28.2° of frontal roll and 24.2° of toe-in; reaching the full 35° of inversion needs 42.4° about the axis (19.3° for 15° of eversion). Through the 1 : 1.3 lever the servo turns 55.1° and 25.1° for those, well inside its travel; new firmware soft limits for the roll are a proposal for Craig (pick 8 in the overview), since the joint-stop numbers are an approved spec that this page does not change. Frontal stall at the foot is 4.64 N·m against 4.90 N·m for the stock direct roll (−5 %); no-load speed about the axis 346 deg/s.

**Controller and sim.** The roll now also yaws the foot. The foot-placement model and the balance terms must use the coupled axis (frontal roll and toe-in together), and the walk must be re-checked in MuJoCo with the oblique axis before it is built (E63): the ankle-roll peaks of walk pass 2 were not found in the results, so whether −5 % of frontal stall matters is TBD.

**Skin.** The ankle sleeve now sees a twist (the 24° of toe-in at full inversion) as well as the roll bend. The ankle pleat was sized for a plain roll; whether it also takes the twist is not computed here (TBD; bench B64 checks the skin-on range).

## 2. Knee twist (item 7)

**Target range.** **±15°, passive** (Craig 4:05 AM PT). Zarins, Rowe, Harris & Watkins, "Rotational motion of the knee", Am J Sports Med 1983;11(3) (PMID 6869656), measured passive rotation in 17 normal knees: about 45° external and 25° internal at 30–90° of flexion, and about 23° / 10° near extension (5°). ±15° sits inside the near-extension band, so the robot's knee never twists more than a human one standing.

**Mechanism and placement** (`cad/leg_articulation.scad`, part "knee_twist"). A **torsion stage at the top of the shank, under the AK45-10 knee block**: two printed discs on a centre pin, six elastomer blocks between them (the spring), a rim lug on the upper disc that runs in a ±17° window of the lower disc's rim wall (hard stop 2° past the range), and a **removable lock pin** through both discs at 0°. The stack is 9.0 mm (S) to 15.6 mm (HD) tall and is taken out of the shank bar, so the leg lengths do not change. Spring rate 3.0 N·m/rad (Jade's call): 0.79 N·m at 15°, equal to the hip-yaw XM430's continuous torque, so the hip yaw can wind the knee through its full range on purpose and the knee gives way under a twisting foot load the same size. Elastomer grade and block size for the fabricator.

**Controller.** Walk mode keeps the lock pin in (Craig approved, 5:04 PM PT, pick 9) until the controller models a passive knee twist: a free twist puts an unmodeled yaw spring in the stance leg. Unlocked it is for turning on the spot and for kneeling or sitting poses.

**Skin.** A tight shank sleeve would take 0.12–0.28 N·m and shear 0.25 over its free length at 15°; with the pleat it is 0.01–0.03 N·m and needs a 4.9–6.4 mm fold allowance.

## 3. Hip flexion to 120° (item 8)

**Target.** 120° (AAOS hip flexion). Today's soft limits are S 103, HD-S 96, M 101, HD-M 92.5, L 98, HD 91°.

**Is hip flexion what limits the squat?** Craig asked for this check first. In the planar squat model of `bom/articulation.py` (feet flat, CoM in the middle 80 % of the foot, dorsiflexion ≤ 28°, knee ≤ 135°), **yes**: at today's limits the deepest squat runs into the hip limit at every size (to within the model's 1° steps), and at 120° the squat goes 16–38 mm deeper until ankle dorsiflexion (28°) becomes the limit. This is a static ESTIMATE; the MuJoCo check of the squat is E64.

**Mechanism** (no new CAD part). The hip block's range comes from the **HIP_RELIEF_120** cuts of `sim/joint_stops.py` on the pelvis bay's front-bottom edge (S 55° face, 24.57 × 35.09 mm; HD-S 45°, 39.36 × 39.36; M 35°, 32.68 × 22.88; HD-M 30°, 50.89 × 29.38; L 35°, 41.19 × 28.84; HD 30°, 56.46 × 32.60). The cuts collide with bay contents, which Craig's concept moves: TinyBMS and converter decks back 19.0 / 23.5 / 14.0 mm at S / HD-S / M (against the conflicts of 17.79 / 19.02 at S, 23.47 at HD-S, 14.01 / 11.86 at M), and the parts relocated to the pod or torso at HD-M, L and HD (pack 15.41 / 11.01 / 16.88 mm, TinyBMS 19.66 / 15.88 / 21.13, decks 18.32 / 10.72 / 16.63). **One conflict is not covered by the concept:** at HD-S the pack is also in the way, by 16.78 mm (overview pick 10).

**HD-S (Craig picks 10 and 12, 5:04 and 5:23 PM PT).** The pack moves back against the rear wall (`cad/pelvis_bay.scad` `hds_pack_back = 1`). That is 13.575 mm, all the bay allows, and the converter stack on it moves back 4.725 mm. The relief then reaches **105°** (today 96°); 120° would need 23.7 mm. The robot CoM moves back about 0.42 mm at the high HD-S mass, and the clearance to the rear top bosses is 1 mm. **Craig accepted 105° at HD-S only** as a size-specific limit: walking and running need far less, and 120° only matters for deep squats. Revisit if chores return (E74). Details: `docs/articulation/CHEST_AND_ARMS.md` section 6.

**Skin.** Full-body fill at the groin cannot fold 120° as a solid; a thin-skin crease band at the hip front is needed, with a fold allowance of 39.8–51.7 mm at 120° (the table). Mass of that band is in the overview.

**Controller.** New soft limits, approved as targets (pick 8): 120° at every size except HD-S, which gets 105° (pick 12). They are listed in `docs/mechanical/JOINT_STOPS.md` section 8, and the firmware changes after the bench. The squat and sit-to-stand motions get the extra range.

## 4. Numbers (ESTIMATES)

<!-- articulation.py BEGIN LEGS.md (generated by bom/articulation.py; do not edit by hand) -->

**Subtalar (item 3): the ankle roll axis re-clocked to 40° oblique (Craig 4:05 AM PT), driven through a 1 : 1.3 push-rod lever.**

| Size | Frontal roll at 35° about the axis | Adduction (toe-in) at 35° | Axis angle for 35° inversion | Axis angle for 15° eversion | Stock frontal stall N.m | Re-clocked frontal stall N.m (lever) | No-load deg/s | Height gain if the servo were tilted in place mm |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 28.2 | 24.2 | 42.4 | 19.3 | 4.90 | 4.64 | 346 | 16.7 |
| HD-S | 28.2 | 24.2 | 42.4 | 19.3 | 4.90 | 4.64 | 346 | 16.7 |
| M | 28.2 | 24.2 | 42.4 | 19.3 | 4.90 | 4.64 | 346 | 16.7 |
| HD-M | 28.2 | 24.2 | 42.4 | 19.3 | 4.90 | 4.64 | 346 | 16.7 |
| L | 28.2 | 24.2 | 42.4 | 19.3 | 4.90 | 4.64 | 346 | 16.7 |
| HD | 28.2 | 24.2 | 42.4 | 19.3 | 4.90 | 4.64 | 346 | 16.7 |

**Knee twist (item 7): passive ±15°, torsion stage k = 3.0 N.m/rad, hard stop at ±17°.**

| Size | Torque at 15° N.m | Hip yaw stall / cont N.m | Skin twist tight N.m | Pleated N.m | Tight-sleeve shear strain | Pleat allowance mm |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 0.79 | 3.93 / 0.79 | 0.118 | 0.012 | 0.25 | 4.9 |
| HD-S | 0.79 | 3.93 / 0.79 | 0.177 | 0.018 | 0.25 | 5.3 |
| M | 0.79 | 3.93 / 0.79 | 0.167 | 0.017 | 0.25 | 5.6 |
| HD-M | 0.79 | 3.93 / 0.79 | 0.242 | 0.024 | 0.25 | 6.0 |
| L | 0.79 | 3.93 / 0.79 | 0.227 | 0.023 | 0.25 | 6.4 |
| HD | 0.79 | 3.93 / 0.79 | 0.279 | 0.028 | 0.25 | 6.4 |

**Hip flexion (item 8): deepest flat-foot squat, today's soft limit vs 120° (planar CoM model, ESTIMATE; CoM in the middle 80 % of the foot, dorsiflexion ≤ 28°, knee ≤ 135°).**

| Size | Soft limit today ° | Deepest hip height today mm (of standing) | Knee / dorsi / hip flex used ° | At 120° mm | Knee / dorsi / hip flex used ° | Extra depth mm | Hip pleat allowance at 120° mm |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 103.0 | 144 (65 %) | 93 / 28 / 102 | 127 (58 %) | 102 / 28 / 120 | 16 | 39.8 |
| HD-S | 96.0 | 158 (67 %) | 91 / 28 / 96 | 135 (57 %) | 103 / 28 / 120 | 23 | 42.8 |
| M | 101.0 | 161 (64 %) | 95 / 28 / 101 | 140 (55 %) | 105 / 28 / 120 | 21 | 45.8 |
| HD-M | 92.5 | 180 (67 %) | 91 / 28 / 91 | 147 (55 %) | 106 / 28 / 120 | 33 | 48.8 |
| L | 98.0 | 191 (67 %) | 91 / 28 / 97 | 166 (58 %) | 102 / 28 / 119 | 26 | 51.7 |
| HD | 91.0 | 187 (65 %) | 93 / 28 / 91 | 149 (52 %) | 109 / 28 / 120 | 38 | 51.7 |

<!-- articulation.py END LEGS.md -->

## 5. Mass and centre of mass

Item 3 adds 48–123 g per robot, item 7 adds 29–58 g and item 8 adds 4–50 g (overview table). The subtalar linkage sits at the ankle, the lowest point, so the whole-body CoM drops very slightly; the knee stage is at the knee and the hip changes are in the pelvis. None of them moves the lateral CoM.

## 6. For the fabricator

Subtalar hinge pin, bearings or bushings, push rod and rod ends, the horn and lever; knee-twist elastomer grade and block size for 3.0 N·m/rad, the centre pin or bearing, the lock pin; the hip relief cuts and the relocation of the TinyBMS, decks and (HD-M, L, HD) pack with their cable lengths; the groin crease band. Bench: docs/articulation/ARTICULATION_BENCH.md B64–B66.

## 7. Hip actuator class of record (Craig, 2026-12-11 4:41 PM PT)

Craig approved (4:41 PM PT, and the interpretation at 5:00 PM PT): the hip class of record moves to the **AK45-10 class as a minimum class** for hip pitch and hip roll, from the literal-1.4 m/s sizing (`docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md`). It is still short at 1.4 m/s: hip pitch x1.36 (S) to x1.95 (HD), hip roll x1.24 to x1.88 (MASTER_SPEC section 9). **Craig approved at 5:00 PM PT: the drawn hip motors (MX-64AT for hip pitch, XM540-W270-T for hip roll) are fine for both hips, and the AK45-10 class is a minimum standard for screening parts only, with no changes to the drawn hip motors.** The drawn hip block (`cad/hip_block.scad`: hip pitch MX-64AT, hip roll XM540-W270-T, hip yaw XM430-W350-T) and the BOM rows are unchanged. Only if a fabricator later swaps the four hip actuators for AK45-10: the robot gains 0.448 kg (ESTIMATE from the datasheet masses 262, 135 and 165 g), the hip block would need a redraw, and the AK45-10 runs on the 6S CAN bus, not the 12 V Dynamixel branch.

**Hip pitch of record moved to the AK45-10 at all six sizes (Jade's delegated pick, Craig delegated 2026-12-11 9:59 PM PT; DECISIONS entry of 9:59 PM PT, pick A).** Craig delegated the hip pick at 9:59 PM PT, which resolves the 5:00 PM PT "drawn hip motors stay" for the hip pitch. Reason: at 1.4 m/s the fast-walk floor (MASTER_SPEC section 9 item 3) needs 5.7 / 6.6 / 7.2 / 8.7 / 9.1 / 9.8 N·m at the hip pitch (S / HD-S / M / HD-M / L / HD; ACTUATOR_SIZING_1P4 table 6b) and the MX-64AT graph gives 2.75 N·m at 11.5 V, so it fails the floor at every size, S and M included (x2.07 and x2.62 on torque alone). The AK45-10 (7.0 N·m peak, 2.5 N·m rated, 14.5 rad/s no-load at 22.2 V) is x1.02–1.40 short of the floor and x1.36–1.95 short of the bridge: it is the class minimum of record and the closest part on the bus that already exists, not the 2030 answer. **Hip roll stays the XM540-W270-T** (unchanged by instruction), although the same numbers show it short at 1.4 m/s at every size (x1.09–1.28 on the bridge, x1.43–1.63 with the realistic curves): that is recorded, not changed. Hip yaw stays the XM430-W350-T.

- Changed with it: BOM (2 x AK45-10 hip pitch row, MX-64AT row down to the 4 shoulder servos, -$428.00 per robot), `firmware/include/servo_map.h` and `docs/electrical/pinout.md` (IDs 3 and 9 on CAN), `firmware/include/hip_pitch_ak45_config.h` (new: CAN IDs 3 and 9, the knee's actuator constants), `firmware/include/joint_zero.h` (the hip pitch left the serial-line zero table), `firmware/src/main.cpp` (no serial frame to the hip pitch), `sim/mujoco/build_model.py` (`HIP_PITCH_SERVO = "AK45-10"`, `--hip-pitch-servo MX-64AT` rebuilds the results on file).
- Mass (ESTIMATE): +254 g per robot (2 x (262 − 135) g); not yet in the mass model or the sim (it lands with the hip block redraw). Sim pass estimate from the 7:15 PM PT research: 130–147 of 180 practice runs against 75/180 with the MX-64AT curves (ESTIMATE; not re-run on this branch).
- **Hip block drawn (2026-12-11, branch hip-block-ak45-v2):** `cad/hip_block.scad` now holds the AK45-10 in a bored cup above the unchanged yaw and roll pockets at all six sizes (48.7 x 62.5–66.76 x 144.9–148.13 mm, was 47.2 x 65.1 x 132.5 mm); the toe-in table is unchanged. Changes, the fabricator's confirm list and the calls for Craig's review: `docs/mechanical/HIP_BLOCK_AK45.md`. The bench tests remain (E114).
- **For the fabricator:** confirm the redrawn `cad/hip_block.scad` before cutting (`docs/mechanical/HIP_BLOCK_AK45.md` section 4; the hip-pitch axis drop below the bay in `sim/joint_stops.py` still uses the MX-64AT geometry, sim owner), extend the knee CAN bus to the two hip pitch nodes (terminators at the bus ends), and add two 6S feeds with fuses; prices and stock of all of it. The hip pitch CAN driver is OPEN_FLAGS E114.