# ARTICULATION_BENCH.md — bench procedures B60–B69 for the full articulation (JAD-83)

Written 2026-12-10 by Jade. These are for the fabricator; none has been run. They live here, not in `docs/BENCH_PROCEDURES.md`, because that file's numbering is contiguous (B1–B46 at the time of writing) and B60–B99 is this job's range. Overview: `docs/articulation/ARTICULATION_OVERVIEW.md`. All pass numbers are the design numbers of `bom/articulation.py` (ESTIMATES) unless marked; replace them with the measured ones and re-run `python bom/articulation.py --write`.

### B60. Waist band twist torque (item 1, `docs/articulation/SPINE.md`)

- **Measure:** torque to twist the cast waist skin band (on the real torso, no servo) to ±15, ±30 and ±45°, loading and unloading.
- **Equipment:** torque gauge or a lever arm and force gauge, protractor, the cast skin at the size under test.
- **Pass:** at 45° at most 0.10 × the tight-tube value of the SPINE.md table (the modeled pleat), and at S at most 0.075 × (pick 3): S ≤ 1.57 N·m, so that the hold stays under the XM430's 1.87 N·m continuous at the joint.
- **Record:** SPINE.md section 3; the pleat factor in `bom/articulation.py`.

### B61. Trunk sleeve bend and the spine spring preload (item 6)

- **Measure:** torque about the spine pitch axis with the skin on and off, 0 to 45° flexion and 0 to 20° extension, motor unpowered; then set the spring preload so the bare and skin-on holds at 45° are equal.
- **Pass:** worst hold at most 2.5 N·m (the AK45-10 rating) at every angle; AK45 winding temperature stable over a 10 min hold at 45° (the knee rules' limits).
- **Record:** SPINE.md section 3 (spring rate per size).

### B62. Fingertip and palm pad sensor calibration (item 2, `docs/articulation/HANDS_WRISTS.md`)

- **Measure:** sensor reading against a known normal force at the pad centre, 0 to 25 N in steps, at 20 and 35 °C; repeat after the skin is cast over the finger.
- **Equipment:** force gauge on a stand, the pad sensor in its cast silicone, the palm hub.
- **Pass:** monotonic response to at least 25 N (above the 22.5 N HD key-pinch target); contact detected at the lowest step; drift with temperature recorded. Resolution target TBD (no human reference set).
- **Record:** HANDS_WRISTS.md section 3; the hand controller's pad-force thresholds.

### B63. Tendon bundle across the wrist and the forearm roll with 20 loops per hand (item 2)

- **Measure:** the finger and splay joint position error while the forearm rolls ±80° and the wrist moves through flexion 80 / extension 70 and deviation 20 / 30; key-pinch force at the thumb pad against the STS3215 torque cap.
- **Pass:** splay and flexion positions within the stop-on-contact lag window of `docs/mechanical/HANDS.md` section 6 (40 counts); key pinch at least the size target of the HANDS_WRISTS.md table in a 2 s squeeze, with the line tension under its rating (line part and rating for the fabricator).
- **Record:** HANDS_WRISTS.md sections 2 and 7.

### B64. Subtalar range and frontal torque, skin on (item 3, `docs/articulation/LEGS.md`)

- **Measure:** frontal roll and toe-in against servo angle through the push rod, 15° eversion to 35° inversion; frontal stall torque at the sole; the ankle skin through the range.
- **Pass:** 35° inversion and 15° eversion reached with the skin on; frontal stall at least 4.6 N·m (the 1 : 1.3 lever's design value, against 4.90 N·m stock); no rod-end bind.
- **Record:** LEGS.md section 1.

### B65. Knee-twist stage stiffness and stops (item 7)

- **Measure:** torque against twist angle, ±17°, with the lock pin out; lock-pin backlash with it in.
- **Pass:** 3.0 N·m/rad ± 20 % `[none]` (0.79 N·m at 15°); the stop at 17 ± 1°; lock-pin backlash at most 1° `[none]`.
- **Record:** LEGS.md section 2.

### B66. Hip flexion to 120° clearance (item 8)

- **Measure:** hip flexion to 120° with the relief cuts and the moved or relocated bay contents, skin on, at every size; the deepest flat-foot squat.
- **Pass:** 120° reached without contact (the skins may touch and compress up to half their thickness, the joint-stop skin rule); the squat at least as deep as the LEGS.md table.
- **Record:** LEGS.md section 3.

### B67. Neck roll head-load hold (item 4, `docs/articulation/NECK_HEAD_GIRDLE.md`)

- **Measure:** the STS3032 roll servo's load reading and temperature holding the skin-on head at ±30° for 10 min.
- **Pass:** temperature under the hand module's 60 °C derate point; no creep past 1°.
- **Record:** NECK_HEAD_GIRDLE.md section 1.

### B68. Head turn to ±80°: cable loop cycling (item 9)

- **Measure:** 10 000 cycles of ±80° at the design speed; eye and camera signal continuity during the cycling.
- **Pass:** no dropout, no cable wear through the jacket.
- **Record:** NECK_HEAD_GIRDLE.md section 2.

### B69. Girdle hold with the arm out level (item 5)

- **Measure:** elevation MX-64AT temperature holding the girdle at 30° with the skin-on arm out level, at HD first; the spring preload.
- **Pass:** at S to L, stable temperature for 10 min; at HD, record the time to the MX-64AT temperature limit (the hold is 0.88× continuous by design, so it is time-limited).
- **Record:** NECK_HEAD_GIRDLE.md section 3.

## Round 2 (Craig's picks of 5:04 and 5:23 PM PT)

B60's 7.5 % pass line at S is Craig's pick 3 (approved 5:04 PM PT); 3:1 on the waist is the fallback if S fails it.

### B70. Hand bus timing with the hand nodes (pick 7, `docs/mechanical/HANDS.md` section 6)

- **Measure:** on each hand node, the SYNC WRITE plus the position reads per frame on the hand bus: 13 servos at S, HD-S and M, 20 at HD-M, L and HD. On bus B, the frame time with the two hand nodes (IDs 82 / 83) in place of the hand servos.
- **Pass:** hand bus 1.12 ms (13) or 1.68 ms (20) of writes plus reads under B16's 3.7 ms; bus B about 2.3 ms, under 3.7 ms; no missed frame in 10 min of hand motion.
- **Record:** `docs/articulation/CHEST_AND_ARMS.md` section 3; B16 in `docs/BENCH_PROCEDURES.md` gets the hand-bus split noted when it is rerun.

### B71. Coupled hand at S, HD-S and M: splay fan and DIP coupler (pick 11)

- **Measure:** with the one upper-arm splay STS3032 per arm, the spread angle of index, ring and little (and the middle's travel) at full spool travel, the servo load at full spread with the skin on, and line friction across the elbow, forearm roll and wrist; DIP angle against PIP angle over the PIP range.
- **Pass:** each finger reaches its splay target (`docs/mechanical/JOINT_STOPS.md` section 8) within 2°; load under the STS3032 rating; DIP at 0.9 × PIP within 5° and 90° at full PIP.
- **Record:** `docs/articulation/CHEST_AND_ARMS.md` section 4.

### B72. Wrist 1.5:1 stage (pick 6, HD-M, L, HD)

- **Measure:** backlash at the wrist, the servo load holding the skin-on hand level for 10 min, and the temperature.
- **Pass:** backlash under 1°; load at most 80 % of the staged rating (design 61 / 73 / 76 %); temperature under the hand module's 60 °C derate point.
- **Record:** `docs/articulation/HANDS_WRISTS.md` section 5.
