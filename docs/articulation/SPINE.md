# SPINE.md — spine rotation and spine bending (full articulation items 1 and 6)

Written 2026-12-10 by Jade (JAD-83) for Craig. **Status: designed on paper and drawn as concept CAD; nothing built, simulated in MuJoCo or measured.** The concepts are the ones Craig approved at 4:05 AM PT (`docs/DECISIONS.md`, "later-phase articulation"): waist yaw at the torso floor on an XM430 with a hollow bearing ring, plus hip yaw, for about ±90°; spine bending forward and back only on an AK45-10 with a spring assist; one pod split. This page sizes them. Numbers: `bom/articulation.py` (generated block below). CAD: `cad/spine.scad`. Overview of all nine items: docs/articulation/ARTICULATION_OVERVIEW.md (written in a later chunk). Primary configuration: the full silicone body (Craig 3:29 PM PT).

## 1. Spine rotation (item 1): turning like a person, feet planted

**Target range.** Torso about ±90° relative to the planted feet, made of **±45° at the waist plus ±45° of pelvis turn at the hip yaw joints** (Craig 4:05 AM PT). That is how people do it: standing and turning toward a target 150° to the side, 22 healthy adults used 42.0° of pelvis rotation, 32.7° of thoracolumbar rotation and 51.7° of head-neck rotation, and at a 90° target 27.9° / 10.5° / 33.4° (Suzuki et al. 2018, J Phys Ther Sci 30(8), PMC6110212, Table 2). The trunk reference range is 30° each side (VA 38 CFR 4.71a thoracolumbar reference, as tabulated on physio-pedia's Range of Motion Normative Values page); 45° at the waist is above it on purpose, because the robot has no rib cage to share the twist. With the head turn of ±80° (item 9) the gaze reaches about ±170°. Hip yaw stays the existing XM430-W350-T at ±45° (AAOS hip rotation 45°).

**Mechanism and placement.** The waist plane sits at 0.40 of the torso height above the hip axis (the walk-mode model's `waist_frac`, 51.7 mm at S to 67.3 mm at L and HD). From the bottom (`cad/spine.scad`):

- a **lower flange** on the torso floor (the top of the lower pod half), OD 0.70 × the smaller torso dimension (52.7 mm at HD-S to 63.7 mm at L and HD; 60.0 at S, 56.4 at M), with a harness bore of 24 mm × s;
- a **hollow bearing ring** (envelope only; the bearing type and part are the fabricator's);
- an **upper flange** with a ring gear rim; the **XM430-W350-T** hangs under the lower flange behind the bore and drives the ring through a **2.5:1 pinion** (Jade's call: 2:1 left the S size short of continuous torque at the 45° stop, see the table);
- everything above turns with the waist: the spine-bend yoke, the AK45-10 and the chest.

The harness (12 V arm branches, 6 V hand and face rails, SBC, signal, CAN) goes up the hollow bore with a service loop that takes ±45° of twist (+15 g × s of copper in the mass table, ESTIMATE). The 6S pack feed stays below the waist.

**Pod split** (Craig 4:05 AM PT, item 4). The lower half of the pod stays fixed in the pelvis with the battery, BMS, contactors and the heavy parts; the upper half (ESP32-S3, IMU, signal wiring, SBC, speakers, drivers; 398 g, the walk-mode model's figure) rides the chest. +40 g for the split housing and connectors (ESTIMATE).

## 2. Spine bending (item 6): forward and back

**Target range.** **45° flexion, 20° extension** (Jade's call for Craig's review). The human thoracolumbar reference is 90° / 30° (VA reference, same table); the rest of a human forward bend comes from the hips, and item 8 takes hip flexion to 120°. **No side bend** (Craig 4:05 AM PT); a side-bend option is sized below so it is ready if Craig wants it, but it is not in the baseline or the mass totals.

**Mechanism and placement.** Two cheeks stand on the upper yaw flange; the **pitch axis runs left-right** through both at 96.2 mm (S), 106.3 mm (M) and 116.6 mm (L) above the hip axis. The **CubeMars AK45-10** (Craig's pick, 7 N·m peak, 2.5 N·m rated, 262 g, 53 × 43 mm) sits on the left cheek, coaxial with the pitch axis and driving the chest directly; the right cheek carries a plain bearing and the **torsion-spring assist** (spring part TBD, for the fabricator). The chest frame (an open floor ring, then the upper pod half, the 40 finger and thumb servos, the shoulder girdle and the neck) hangs on the AK45 output and the right bearing. The AK45 needs its own 6S feed and CAN pair across the waist (+12 g × s, ESTIMATE).

**The spring assist, re-thought for the full body.** With the full silicone body the trunk sleeve itself pulls the chest back toward upright, the same way a spring does. A spring sized for the bare chassis would then load the motor the other way when the skin is on. So the spring rate is set per size to make the bare-chassis hold and the skin-on hold equal at full flexion (`spine_pitch()`); at S the pleated sleeve already balances most of the chest weight and the spring comes out small. The spring needs an adjustable preload, because the real sleeve stiffness is unknown until the skin is cast (bench B61).

## 3. Numbers (ESTIMATES)

<!-- articulation.py BEGIN SPINE.md (generated by bom/articulation.py; do not edit by hand) -->

**Waist yaw (item 1): XM430-W350-T through a 2.5:1 pinion and ring gear on a hollow bearing, at 0.40 of the torso height above the hip axis.** Chest = everything above the waist after the pod split (ESTIMATE lumping in `chest()`).

| Size | Chest kg | Chest CoM above waist mm | Yaw inertia 1e-4 kg.m2 | 45° move s | Inertia N.m | Skin twist at 45°, tight N.m | Pleated N.m | Peak need N.m | Stall / cont at joint N.m | Stall margin | Loaded speed deg/s | Hip yaw need (pelvis turn) N.m | Hip yaw stall margin |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 4.71 | 62.6 | 122.119 | 0.94 | 0.063 | 20.93 | 1.570 | 1.633 | 9.34 / 1.87 | 5.7 | 88 | 0.195 | 20.2 |
| HD-S | 4.56 | 72.9 | 126.101 | 0.94 | 0.065 | 11.98 | 1.198 | 1.263 | 9.34 / 1.87 | 7.4 | 92 | 0.199 | 19.7 |
| M | 4.41 | 77.6 | 134.006 | 0.94 | 0.069 | 11.37 | 1.137 | 1.206 | 9.34 / 1.87 | 7.7 | 93 | 0.220 | 17.9 |
| HD-M | 5.08 | 84.0 | 183.643 | 0.94 | 0.095 | 13.75 | 1.375 | 1.470 | 9.34 / 1.87 | 6.4 | 90 | 0.256 | 15.4 |
| L | 5.65 | 83.4 | 215.346 | 0.94 | 0.111 | 16.45 | 1.645 | 1.756 | 9.34 / 1.87 | 5.3 | 86 | 0.301 | 13.1 |
| HD | 5.35 | 89.7 | 221.631 | 0.94 | 0.114 | 16.45 | 1.645 | 1.759 | 9.34 / 1.87 | 5.3 | 86 | 0.290 | 13.6 |

**Spine bend (item 6): CubeMars AK45-10 direct at the spine, flexion 45° / extension 20°, with a balanced torsion-spring assist.** Gravity drives the bend; the pleated trunk sleeve and the spring pull back toward upright, so they cancel part of it. The spring rate is set per size so the bare-chassis and the skin-on holds at full flexion are equal (zero where the skin alone already balances gravity).

| Size | Chest gravity at 45° N.m | Skin bend, tight sleeve N.m | Pleated N.m | Spring N.m/rad | Hold at 45° flex, bare / skin-on N.m | Hold at 20° ext, bare / skin-on N.m | Worst hold N.m | Rated 2.5 N.m / hold | Peak N.m | Stall 7 N.m / peak | Worst hold without spring N.m | Front pleat allowance mm | Back pleat allowance mm |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 2.04 | 31.4 | 3.14 | 0.60 | +1.57 / -1.57 | +0.78 / -0.62 | 1.57 | 1.6 | 1.70 | 4.1 | 2.04 | 61.3 | 27.2 |
| HD-S | 2.30 | 18.0 | 1.80 | 1.79 | +0.90 / -0.90 | +0.49 / -0.31 | 0.90 | 2.8 | 1.06 | 6.6 | 2.30 | 50.8 | 22.6 |
| M | 2.38 | 17.1 | 1.71 | 1.94 | +0.85 / -0.85 | +0.47 / -0.29 | 0.85 | 2.9 | 1.02 | 6.8 | 2.38 | 49.8 | 22.1 |
| HD-M | 2.96 | 20.6 | 2.06 | 2.46 | +1.03 / -1.03 | +0.57 / -0.34 | 1.03 | 2.4 | 1.26 | 5.5 | 2.96 | 53.0 | 23.6 |
| L | 3.27 | 24.7 | 2.47 | 2.59 | +1.23 / -1.23 | +0.68 / -0.42 | 1.23 | 2.0 | 1.49 | 4.7 | 3.27 | 56.3 | 25.0 |
| HD | 3.33 | 24.7 | 2.47 | 2.67 | +1.23 / -1.23 | +0.68 / -0.42 | 1.23 | 2.0 | 1.51 | 4.6 | 3.33 | 56.3 | 25.0 |

**Side-bend OPTION (not in the baseline; Craig said no side bend at 4:05 AM PT): MX-64AT through 2:1, ±20°.**

| Size | Gravity at 20° N.m | Skin (pleated) N.m | Hold N.m | Stall / cont N.m | Cont / hold | No-load deg/s |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 0.99 | 1.40 | 0.99 | 10.87 / 2.17 | 2.20 | 181 |
| HD-S | 1.11 | 0.80 | 1.11 | 10.87 / 2.17 | 1.95 | 181 |
| M | 1.15 | 0.76 | 1.15 | 10.87 / 2.17 | 1.89 | 181 |
| HD-M | 1.43 | 0.92 | 1.43 | 10.87 / 2.17 | 1.52 | 181 |
| L | 1.58 | 1.10 | 1.58 | 10.87 / 2.17 | 1.38 | 181 |
| HD | 1.61 | 1.10 | 1.61 | 10.87 / 2.17 | 1.35 | 181 |

<!-- articulation.py END SPINE.md -->

**Reading.** The waist yaw has 5.3× (L, HD) to 9.4× (HD-S) stall margin and the 45° move takes 0.94 s at the 90 deg/s design speed (no-load 106 deg/s through 2.5:1; loaded 86–95 deg/s, under 90 at S, L and HD, where the skin twist is largest). The inertia of the chest is a small part of the load: **the skin is the load**. A plain silicone tube over the waist would take 9.30–20.93 N·m to twist 45°, more than the XM430 can give at any ratio that keeps the speed; the waist needs a **pleated or slack waist band** (modeled at 10 % of the tight tube). Even pleated, **S needs 2.09 N·m to hold the full 45° twist against 1.87 N·m continuous**, so at S a hold at full twist is time-limited (other sizes are under continuous). S has the largest numbers because its accepted torso is 116 mm deep, which makes its human-outline fill thick. Ways out at S, for Craig in the overview (pick 3): a looser band (7.5 % residual would bring S under continuous; whether the skin can be made that slack is a bench question, B60), or 3:1 (88 deg/s no-load). **Resolved (Craig, 5:04 PM PT, pick 3): the looser band at S.** The waist band at S is now modeled at 7.5 % (table above). The hold at 45° drops to 1.57 N·m against 1.87 N·m continuous (1.19×), and S is no longer time-limited. B60 confirms the residual; 3:1 is the fallback if B60 fails. The hip yaw XM430s turn the pelvis with the chest on top with 13–20× stall margin.

The AK45-10 holds every size inside its 2.5 N·m rating with the balanced spring (worst holds 0.70–1.57 N·m; rated margin 1.6–3.6) with 4.1–8.2× stall margin on the 7 N·m peak. Without any spring the bare-chassis hold at 45° is 2.04–3.33 N·m: under the 2.5 N·m rating at S, HD-S and M, above it at HD-M, L and HD. So the spring is what keeps the large sizes inside the rating, and it is a heat measure, not a strength one. The side-bend option on an MX-64AT through 2:1 holds 1.35–2.20× under its continuous rating.

## 4. Mass and centre of mass

Item 1 adds 0.39–0.57 kg and item 6 adds 0.44–0.57 kg per robot (overview table; the pleat material is the largest single line after the servos at S). Both sit on the torso axis, so the lateral CoM does not move. The pitch axis is 44.5–54.5 mm above the waist; the chest CoM is 63–90 mm above the waist (`chest()`), so a 45° bend moves the chest CoM forward by about 44–63 mm: the walking controller must lock the spine (both axes at 0°, held) during walk mode until it models them (section 6).

## 5. Interference and fit

- **AK45-10 in the S and HD-S torso.** The AK45 (53 mm diameter) takes the middle of the upper torso: the chest floor ring above the motor sits 4.6 mm under the shoulder line at S and 5.0 mm at HD-S (`cad/spine.scad` echo: chest floor at 124.7 / 134.1 mm, torso height 129.3 / 139.1 mm), so the chest contents pack **around** the motor, not above it. The AK45 is 95 cm³, 12 % of the S torso volume above the waist. This needs the torso packaging re-check (`docs/OPEN_FLAGS.md` E61). If it fails at S or HD-S, the fallback is an MX-64AT through 3:1 (pick 2 in the overview).
- **Waist ring vs the pelvis bay.** The lower flange sits on the bay's top; the XM430 hangs 34 mm below the flange behind the bore. Whether that clears the TinyBMS and the converter decks is part of the same re-check (it interacts with the item 8 deck moves).
- **Harness bend at the pitch axis.** The bundle passes in front of the AK45; at 30 mm from the axis it changes length by about 24 mm over 45° (30 mm × 0.785 rad), so it needs a service loop of that size (fabricator).
- **Skin.** Pleated waist band: front fold allowance 46.5–61.3 mm for flexion, back 20.7–27.2 mm for extension, and the twist allowance (r × 45°) for the yaw. These are fold lengths in the skin pattern, not stretch.

## 6. Controller impact

- Walk mode: lock both spine axes (position hold at 0°) until the controller models them; the earlier walk-mode run with a free waist yaw and spine pitch walked slower or not at all with the unchanged controller (`docs/sim/WALK_MODE_FOOT_SKIN.md` section 5).
- Turning in place: share the turn between the hips (pelvis), the waist and the head in the human proportions above (at a 150° target: pelvis 42 / trunk 33 / head-neck 52 / eyes 24°), so the CoM stays over the feet.
- Bending: the CoM moves forward with flexion; a bend needs the hips to move back (hip pitch) to keep the CoM over the feet, like a person.
- New firmware: two joints (waist yaw on the Dynamixel line; spine pitch on CAN like the knees), soft limits ±45° and −20 / +45°, the AK45 temperature rules of the knees.

## 7. For the fabricator

Hollow bearing ring (type, size, preload), ring gear module and tooth count for the 2.5:1 mesh, the XM430 pinion, the AK45 output adapter and the right-cheek bearing, the torsion spring with adjustable preload, the harness service loops at the ring and at the pitch axis, the waist-band skin pattern with its pleats, fasteners. Bench: docs/articulation/ARTICULATION_BENCH.md B60–B61.
