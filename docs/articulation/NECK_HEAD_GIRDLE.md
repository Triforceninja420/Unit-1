# NECK_HEAD_GIRDLE.md — neck side bend, head turn to ±80° and the shoulder girdle (full articulation items 4, 9 and 5)

Written 2026-12-10 by Jade (JAD-83) for Craig. **Status: designed on paper and drawn as concept CAD; nothing built or measured.** Concepts: Craig's 4:05 AM PT entry in `docs/DECISIONS.md` (neck side bend ±30° on an STS3215, or an STS3032 if the head-load check passes; head turn ±80° by firmware limit plus a longer cable loop; shoulder girdle with MX-64 elevation and XM430 protraction per side). Numbers: `bom/articulation.py` (generated block below). CAD: `cad/upper_articulation.scad`. Primary configuration: the full silicone body.

## 1. Neck side bend (item 4)

**Target range.** ±30° (Craig). The human cervical lateral flexion reference is 45° (VA 38 CFR 4.71a reference, tabulated on physio-pedia's Range of Motion Normative Values page); 30° is the approved robot range.

**Head-load check: passes, so STS3032** (Craig's rule: STS3032 if the head load allows; the pass test used here is rated torque ≥ 2 × the static need, Jade's call). Static need = gravity on the head at 30°, or the gravity less the restoring neck sleeve, whichever is larger. Rated / static is 3.50 (S) down to 2.10 (HD); stall / peak 4.7–8.5. +20 g of servo per robot instead of +55 g.

**Mechanism and placement** (`cad/upper_articulation.scad`, part "neck"). Chain: neck tilt (the existing STS3215, unchanged) → a U bracket on its output → **roll pin, axis front-to-back**, 22 mm × s above the tilt axis → the **STS3032 roll servo** on the bracket side → the head-yaw base 12 mm × s above the roll axis → the existing head-yaw STS3032 and the head. Stops at ±30° (firmware soft limit, then the bracket). The neck-tilt servo gains 0.003–0.005 N·m of load from the stage above it (table).

**Height.** In this concept the head-yaw base sits 34 mm (S) to 44 mm (L, HD) above the tilt axis (ESTIMATE), so the roll stage adds stack under the head (how much depends on today's tilt-to-head distance, which this page does not model). The standing height is an approved spec, so the stage has to sink into the head's lower volume rather than lift the head (Jade's call for Craig's review). Whether the head shell has that room beside the eyes, jaw and camera (`bom/head_design.py`) is not checked: E65.

**Skin.** The neck sleeve is a slack band (modeled at 5 % of a tight tube; a tight tube would need 0.86–2.0 N·m at 80° of yaw, more than any STS3032 gives). Roll fold allowance is the sleeve radius × 30°.

## 2. Head turn to ±80° (item 9)

**Target range.** ±80° (Craig; human cervical rotation 80°, VA reference). Today's firmware soft limit is 60° (`docs/mechanical/JOINT_STOPS.md`). In a standing turn people use the head-neck for about a third of the turn (Suzuki et al. 2018: 51.7° of 150°), so with the ±45° waist and ±45° pelvis turn, ±80° lets the gaze reach about ±170°.

**Actuator.** The existing STS3032 head yaw, unchanged. Peak need at the IRCOBI 2023 goal-directed head-turn speed (about 4 rad/s, 229 deg/s; STS3032 no-load 666 deg/s): stall margin 4.3 (HD) to 10 (S). Holding at 80° against the slack neck band: rated margin 1.46 (HD) to 3.44 (S).

**What changes.** The firmware soft limit 60 → 80° (a joint-stop change for Craig to approve, overview pick 8) and the **cable loop**: a clock-spring loop in a housing around the yaw axis (6–14 mm radius at S, 7.8–18.2 mm at L and HD in the CAD) takes the eye and camera cables through ±80°, 32–39 mm longer than today's loop. The skin needs 29.6–38.5 mm of slack allowance around the neck at 80°.

## 3. Shoulder girdle (item 5)

**Target range.** Elevation 30° up and 8° down; protraction and retraction 25° each way (Jade's call for Craig's review). Human: scapular elevation 37.74°, depression 8.39° (Hallaçeli & Günal 2002, Arch Orthop Trauma Surg 122:99, n = 30); protraction-retraction range about 51° (J Shoulder Elbow Surg 2008;17:936–942).

**Mechanism and placement** (`cad/upper_articulation.scad`, part "girdle"). Per side, a **clavicle link** pivots at its root, 0.20 × shoulder width from the midline (23.3 mm at S to 30.3 mm at L and HD), and carries the existing shoulder block (`cad/shoulder_block.scad`) at its outer end, 34.9–45.4 mm out. At the root, on the chest frame:

- **elevation**: an **MX-64AT through a 3:1 stage** (Jade's call: 2:1 could not hold the arm out level continuously at most sizes), with a **spring that carries 0.6 of the hanging-arm moment** (Jade's call), axis front-to-back; the MX-64 lies with its 61.1 mm length front-to-back so the left and right units leave 14.3 mm (S) to 30.7 mm (L, HD) between them at the midline;
- **protraction**: an **XM430-W350-T**, vertical axis, in front of the MX-64.

The shoulder rises 17.4–22.7 mm at 30° and moves forward 14.7–19.2 mm at 25°.

**Reading the table.** The elevation holds the hanging arm with 10–21× continuous margin. Holding the girdle up with the arm out level is the hard case: 1.75× at S, about 1.3× at HD-S and M, about 1.0× at HD-M and L, and **0.88× at HD**, so at HD that pose is time-limited (or the girdle drops to 0° and the shoulder holds the arm, which it already does today). Protraction needs only 0.06–0.085 N·m against the XM430's 3.93 N·m stall.

**Skin.** The shoulder sleeve gets a fold over the top of the shoulder for the rise (allowance = the sleeve radius × 30°); the chest-to-arm skin at the front and back stretches with protraction. Both are pleat lines in the mass table.

## 4. Numbers (ESTIMATES)

<!-- articulation.py BEGIN NECK_HEAD_GIRDLE.md (generated by bom/articulation.py; do not edit by hand) -->

**Neck side bend (item 4): ±30° roll stage between the neck tilt and the head yaw; head-load check (Craig: STS3032 if it passes, else STS3215; pass = rated torque ≥ 2 x the static need).**

| Size | Head g | Gravity at 30° N.m | Skin (slack band) N.m | Static need N.m (worst of bare, skin-on) | Peak need N.m | STS3032 rated / static | STS3032 stall / peak | Pick | Added neck-tilt load N.m |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 212 | 0.0420 | 0.0241 | 0.0420 | 0.0522 | 3.50 | 8.5 | STS3032 | 0.0032 |
| HD-S | 228 | 0.0495 | 0.0357 | 0.0495 | 0.0627 | 2.97 | 7.0 | STS3032 | 0.0036 |
| M | 226 | 0.0534 | 0.0341 | 0.0534 | 0.0688 | 2.76 | 6.4 | STS3032 | 0.0041 |
| HD-M | 245 | 0.0628 | 0.0489 | 0.0628 | 0.0824 | 2.34 | 5.4 | STS3032 | 0.0047 |
| L | 239 | 0.0659 | 0.0465 | 0.0659 | 0.0882 | 2.23 | 5.0 | STS3032 | 0.0053 |
| HD | 254 | 0.0700 | 0.0565 | 0.0700 | 0.0936 | 2.10 | 4.7 | STS3032 | 0.0053 |

**Head turn (item 9): ±80° on the existing STS3032 head yaw.**

| Size | Peak need N.m (slack band) | Hold at 80° N.m | Rated / hold | Skin twist at 80°, tight sleeve N.m | Stall / peak | Speed need deg/s | No-load deg/s | Tight-sleeve shear | Slack allowance mm | Cable loop extra mm |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 0.0441 | 0.0428 | 3.44 | 0.856 | 10.0 | 229 | 666 | 1.18 | 29.6 | 32 |
| HD-S | 0.0650 | 0.0634 | 2.32 | 1.268 | 6.8 | 229 | 666 | 1.18 | 31.8 | 34 |
| M | 0.0625 | 0.0607 | 2.42 | 1.213 | 7.1 | 229 | 666 | 1.18 | 34.1 | 36 |
| HD-M | 0.0892 | 0.0869 | 1.69 | 1.739 | 4.9 | 229 | 666 | 1.18 | 36.3 | 37 |
| L | 0.0852 | 0.0827 | 1.78 | 1.654 | 5.2 | 229 | 666 | 1.18 | 38.5 | 39 |
| HD | 0.1032 | 0.1005 | 1.46 | 2.010 | 4.3 | 229 | 666 | 1.18 | 38.5 | 39 |

**Shoulder girdle (item 5), per side: MX-64AT elevation through 3:1 with a spring carrying 0.6 of the hanging-arm moment; XM430-W350-T protraction direct.**

| Size | Arm kg (skin-on) | Lever mm | Hold, arm hanging N.m | Hold, arm out level N.m | Elev stall / cont N.m | Cont / hang | Cont / arm out | Stall / peak | Protraction need N.m | Shoulder rise at 30° mm | Shoulder forward at 25° mm |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 1.13 | 34.9 | 0.15 | 1.86 | 16.31 / 3.26 | 21.2 | 1.75 | 7.5 | 0.063 | 17.4 | 14.7 |
| HD-S | 1.39 | 37.5 | 0.20 | 2.45 | 16.31 / 3.26 | 16.0 | 1.33 | 5.6 | 0.068 | 18.8 | 15.9 |
| M | 1.34 | 40.1 | 0.21 | 2.46 | 16.31 / 3.26 | 15.5 | 1.32 | 5.6 | 0.070 | 20.0 | 16.9 |
| HD-M | 1.66 | 42.7 | 0.28 | 3.24 | 16.31 / 3.26 | 11.7 | 1.01 | 4.2 | 0.078 | 21.4 | 18.1 |
| L | 1.59 | 45.4 | 0.28 | 3.20 | 16.31 / 3.26 | 11.6 | 1.02 | 4.2 | 0.080 | 22.7 | 19.2 |
| HD | 1.81 | 45.4 | 0.32 | 3.70 | 16.31 / 3.26 | 10.1 | 0.88 | 3.6 | 0.085 | 22.7 | 19.2 |

<!-- articulation.py END NECK_HEAD_GIRDLE.md -->

## 5. Mass, centre of mass and packaging

Item 4 adds 34–55 g, item 9 adds 6–12 g and item 5 adds 0.60–0.81 kg per robot (the overview has the per-size totals). The neck items sit on the midline. The girdle's 2 × (135 + 82) g of servos sit high in the chest, which raises the upper-body CoM a little (not computed).

**The chest is the problem.** The servo bodies that the full articulation puts above the waist (AK45-10, two MX-64AT, two XM430, eight splay STS3032, the two STS3215 swaps) are about 513 cm³; with today's 32 hand servos (256 cm³) that is 75 % (L, HD) to 133 % (HD-S) of the whole chest volume above the waist, before the upper pod half, the wiring and the structure. This is the headline packaging flag (E61, and overview pick 1).

## 6. Controller impact

Two new neck joints in the head controller (roll on the existing STS bus with the head servos; head yaw limit 80°), gaze shared between the eyes, head, waist and pelvis as in section 2. Four new girdle joints on the Dynamixel line (two MX-64AT, two XM430): the arm controller's reach and lift move the girdle first for overhead reach (shrug) and forward reach (protraction), and the girdle drops to 0° and locks when the arm carries a load out level at HD. The extra current is in the overview's controller section.

## 7. For the fabricator

Roll pin and bushings, the head-base bracket inside the head, the clock-spring cable loop and its housing; the clavicle link, the 3:1 elevation stage, the elevation spring, the protraction shaft and bearing at the root, the cable extensions to the shoulder blocks. Bench: docs/articulation/ARTICULATION_BENCH.md B67–B69.
