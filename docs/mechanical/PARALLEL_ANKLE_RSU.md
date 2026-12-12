# PARALLEL_ANKLE_RSU.md — Parallel RSU ankle with two DAMIAO actuators on the shank (design spec, paper study)

Written 2026-12-11 (PT) by Jade for Craig's brief of 12:46 PM PT: two actuators mounted on the shank near the knee drive the foot through revolute-spherical-universal (RSU) chains. Rods moving together pitch the foot, rods moving in opposition roll it, which gives inversion-eversion without actuator mass at the foot. The primary actuator is the DAMIAO DM-J6248P-2EC, the heavy-duty option for the large and HD sizes is the DM-J10010-2EC, and the workspace target is ±25° of pitch and ±25° of roll, combined. It is compared with the drawn serial ankle, which uses STS3250 servos (`docs/mechanical/ANKLE_JOINT.md`, `docs/mechanical/ANKLE_STAGE.md`).

Every number comes from `bom/parallel_ankle_rsu.py`; run it with `--md` to print every table below. Datasheet figures are cited in section 2. Everything else is an **ESTIMATE**: formula-level paper numbers, not CAD, not measured. Nothing is drawn, ordered or built. The drawn serial ankle stays the design of record until Craig decides otherwise. Actuator selection stays **for the fabricator** (OPEN_FLAGS E79).

> **Status update, 2026-12-11 (PT).** Craig, 3:04 PM PT: the parallel DAMIAO ankle layout is a **HARD requirement**, not a target. The shank frame is reserved for the DAMIAO motors now, the serial STS3250 stays the interim placeholder actuator, and the production motor stays open until 2030-class parts arrive. Craig, 3:55 PM PT: S and HD-S take the smaller DAMIAO, and M, HD-M, L and HD take the front-stacked J6248P. Craig, 4:21 PM PT (picks A, B and C, option 1 each): a kneel pad over the front bays at M–HD; the J6248P front stack at S and HD-S as well; 4 mm cranks instead of 6 mm. These are applied in sections 16–18 and in the generated CAD data. **Sections 13–18 hold the hard-requirement frame, the per-size plan and the conflicts. They supersede the "target layout" status of sections 1 and 9.** Sections 1–12 are kept as the study of record.

## 1. Verdict

- **On paper the RSU chain works with either DAMIAO motor.** It reaches all 121 poses of the ±25° × ±25° grid at every size. Transmission angles stay between 76° and 111°, and the worst Jacobian determinant is 0.67 to 0.73 of neutral, so the chain is nowhere near a singularity. It meets the pitch torque, roll torque and joint speed that Craig's literal 1.2–1.4 m/s walk needs (section 4). The mass that moves with the foot drops from 258–312 g (serial) to 90–129 g. The estimated large-signal bandwidth rises from 5.7 Hz (serial pitch) to 21.6–28.9 Hz.
- **Neither DAMIAO pair fits Unit-1's shank at any size.** Unit-1 is 449–584 mm tall, and its knee-to-ankle shank is 110–143 mm. A J6248P is Ø76 × 62.5 mm, and a J10010 is Ø112 × 62 mm (120 mm maximum outline). Between the AK45-10 knee yoke and the foot's keep-out, the band left for the motors is only 38.0–65.3 mm tall. "Near the knee" is not available: the J6248P is 10.7–38.0 mm too tall for the band and the J10010 is 54.7–82.0 mm too tall. Two motors side by side are 69.5–81.9 mm wider than today's ankle. Because the speed need forces a crank of about 71–73 mm, the motor bodies would sit 64–81 mm behind the heel (section 7).
- **The speed requirement, not torque, sizes the actuator.** At 1.4 m/s Unit-1's legs run at a Froude number of 0.65–0.84, beyond the human walk-to-run transition (about 0.5), so the ankle has to turn at 12.8–15.7 rad/s (with the 1.25× headroom). The J6248P's 48:1 gearbox gives only 5.81 rad/s at 22.2 V. The crank therefore has to gear the motion **up** 2.5–3.2×, and that throws away most of the torque: the pair uses 48–54 % of its peak. The J10010 is rated at 48 V and runs at half its rated speed on 6S, so it barely helps.
- **Mass is not the problem; size and leg inertia are.** A J6248P pair adds 2.19–2.29 kg per robot and a J10010 pair adds 5.70–5.81 kg. The robot stays 11.33–20.65 kg under the 40.82 kg cap in every case. Leg inertia about the hip, however, rises 60–81 % (J6248P) or 126–152 % (J10010), which loads the hip pitch servo, and that servo is already short of the walk target.
- **Headline:** the parallel RSU ankle is the right architecture for the 3-DOF spec, but both DAMIAO motors are sized for a robot about three times Unit-1's height. Neither fits the shank at any size. The J10010 is not recommended anywhere, the J6248P only on paper. The actuator Unit-1 actually needs is specified in section 8.

## 2. Actuator specs, checked against the manufacturer and sellers

Checked 2026-12-11 (PT). Sources:
- [m1] DAMIAO DM-J6248P-2EC User Manual V1.4, 2026-11-18, manufacturer-authored, hosted in the dmBots GitHub repository: https://raw.githubusercontent.com/dmBots/DM-J6248P-2EC/b31d427aece394a8bc402d634f24964b0015e29d/manual/DM-J6248P-2EC%20Gear%20Motor%20User%20Manual%20%20V1.4%20%202026-11-18%20.pdf
- [m2] DAMIAO official product page, which gives rated 30 N·m and peak 97 N·m in text (the rest of its table is an image): https://www.mdmbot.com/index.php?c=show&id=110
- [m3] DAMIAO 2025 product selection manual (2025-06-30, hosted by the World Robot Conference): https://www.worldrobotconference.com/profile/robot/download/2025/06/30/%E8%BE%BE%E5%A6%99%E7%A7%91%E6%8A%80DAMIAO%20-%202025%E5%B9%B4%E4%BA%A7%E5%93%81%E9%80%89%E5%9E%8B%E6%89%8B%E5%86%8C_20250630192546A441.pdf
- [m4] DM-J10010-2EC V1.0 manual (OpenELAB wiki copy): https://wiki.openelab.io/robotics/damiao/damiao-dm-j10010-2ec-v1.0-motor-instruction-manual
- [s1] AIFITLAB product pages, prices read from their store feed on 2026-12-11: https://aifitlab.com/products/damiao-dm-j6248p-2ec-motor and https://aifitlab.com/products/damiao-dm-j10010-2ec-servo-motor
- [s2] actuatorlist.com: https://actuatorlist.com/actuators/damiao-dm-j6248p-2ec and https://actuatorlist.com/actuators/damiao-dm-j10010-2ec
- [s3] robotparts.dev offer log for the J10010: https://robotparts.dev/actuator/aifitlab-8573733240968/

| Item | DM-J6248P-2EC | Source | DM-J10010-2EC | Source |
| :--- | :--- | :--- | :--- | :--- |
| Peak torque | **97 N·m** (Craig: 97, matches) | m1, m2, m3 | **150 N·m** (Craig: 150, matches) | m3, m4 |
| Rated torque | 30 N·m | m1, m2, m3 | 40 N·m | m3, m4 |
| Mass | **about 660 g** in m1 (V1.4 records a "motor weight update"); **about 628 g** in m3 and the seller table | m1 / m3, s1 | about 1,485 g (Craig: 1.485 kg, matches) | m3, m4 |
| Torque density | 147 N·m/kg at 660 g (Craig: 147, matches); 154 N·m/kg at 628 g | computed from the above | 101 N·m/kg | computed |
| Gear ratio | 48:1 | m1, m3 | 10:1 | m3, m4 |
| Rated voltage | **24 V (supports 24–48 V)** | m1 | 24 V (supports 24–48 V) in m3; **48 V rated** in m4 | m3 / m4 |
| Operating voltage window | 20 V minimum, 54 V maximum; under-voltage cut recommended ≥ 20 V | m1 | under-voltage recommended not below 15 V | m4 |
| Speed | 40 rpm rated; no-load 60 rpm at 24 V, 115 rpm at 48 V | m1 | rated 50 rpm at 24 V, 100 at 48 V; no-load 75 at 24 V, 150 at 48 V | m3, m4 |
| Speed on 6S (22.2 V nominal) | **55.5 rpm = 5.81 rad/s** no-load (ESTIMATE, scaled linearly with bus voltage, DAMIAO's speed formula); 50.0 rpm at the 20.0 V floor | — | **69.4 rpm = 7.26 rad/s** (ESTIMATE, same scaling) | — |
| Current | rated 11.3 A phase / 7 A supply, peak 38.7 A phase / 16 A supply at 24 V | m1 | rated 18.4 A, peak 80.2 A phase at 24 V (m3); 20 A / 70 A at 48 V (m4) | m3 / m4 |
| Phase resistance, pole pairs | 0.17 Ω, 14 | m1 | 0.125 Ω (m3) or 0.13 Ω (m4), 21 | m3, m4 |
| Size | Ø76 × 62.5 mm | m1, m3 | Ø112 × 62 mm, 120 mm maximum outline | m3, m4 |
| Encoder | 2 × 16-bit magnetic, single-turn (output absolute) | m1 | 2 × 14-bit magnetic, single-turn | m4 |
| Bus | CAN FD, 5 Mbps maximum; UART configuration | m1 | CAN 1 Mbps (m4); CAN and CAN FD (m3) | m4 / m3 |
| Rotor inertia | **not published** (ESTIMATE used here: 665 g·cm², from the AK45-10's published 157.33 g·cm² scaled by the diameter ratio to the 4th power, ±50 %) | — | not published (ESTIMATE 3,137 g·cm², same method) | — |
| Price | **$265.00** with the driver (Craig: $265, matches); $270–295 with add-ons | s1, s2 | **$355.00** at s1 today (Craig: $357, the Foxtech figure listed in s2); s3 logged $455.00 on 2026-10-22 | s1, s2, s3 |

**Discrepancies with Craig's figures:** the J6248P mass is 660 g in the V1.4 manual and 628 g on the product page and in the 2025 selection manual. This spec uses 660 g (heavier, conservative). The J10010 price is $355 at AIFITLAB today against Craig's $357; seller prices move. Everything else matches. **"Best on the market"** is not used here. No source found this turn ranks it, and torque per kilogram alone would not decide the ankle in any case (section 8).

**6S voltage note.** The pack swings from 25.2 V full through 22.2 V nominal (21.6 V in `docs/electrical/POWER_6S.md`) down to the repo's 18.0 V BMS cut. The J6248P's minimum is 20.0 V, so the **last 18.0–20.0 V of the pack is outside its spec** (flag E83). The J10010 tolerates down to 15 V, but it is rated at 48 V, so on 6S it gets half its rated speed.

## 3. Today's serial ankle (from the repo)

- **Drawn ankle** (`docs/mechanical/ANKLE_JOINT.md`, `cad/ankle_joint.scad`): pitch over roll, two Feetech STS3250 in direct drive. Each servo is 74.5 g, 4.903 N·m stall, 1.569 N·m rated, 75 rpm at 12 V and has backlash of 0.5° or less (`sim/mujoco/servos.py`). Craig's pick A1 (2026-12-10, 6:31 AM PT) put the 2.5:1 spur stage on pitch, giving **11.65 N·m stall, 3.73 N·m rated and 30 rpm = 3.14 rad/s** at the joint (`docs/mechanical/ANKLE_STAGE.md`). Roll stays direct at 4.90 N·m and 7.85 rad/s. Drawn stops: pitch from −30° (dorsiflexion) to +50° (plantarflexion); roll from −35° (inversion) to +15° (eversion).
- **Per ankle:** 468–562 g including the stage, of which 258–312 g moves with the foot (section 6).
- **The conflict (E79):** the shared rules file used to say "stock STS3250 ankle" while the walk specs use the AK45-10 at every leg joint. `sim/walk_speed_requirements.py` actually sizes the ankle with the STS3250 + 2.5:1 stage. Craig's 12:22 PM PT spec makes the ankle 3-DOF and no longer a single STS3250. For scale, an AK45-10 at the ankle (7 N·m peak, 14.5 rad/s at 22.2 V) has a peak-torque × speed product of 101.7 N·m·rad/s, 0.33 of what this ankle needs per motor (section 8). This spec does not choose between them. It states the requirement any ankle actuator has to meet.

## 4. What the ankle has to do, per size

Method (ESTIMATE): the repo's dynamic-similarity method from `sim/walk_speed_requirements.py`, with its 1.2× design margin and its 1.25× no-load speed headroom, at the skin-on mass of `mass0(n, "full")`. Craig's target is the **literal** robot speed of 1.4 m/s, the top of 1.2–1.4 m/s. For Unit-1's leg that equals a human at 2.42–2.76 m/s, between the repo's fast-walk data (1.75 m/s, 1.6 N·m/kg) and its run data (3.50 m/s, 2.94 N·m/kg, Schache 2011). This spec bridges the two linearly (ESTIMATE: no single human gait data set covers that range).
- **Stairs:** the ankle plantarflexor peak of stair ascent, 19.58 % of body weight × leg length (level walking 18.31 %, descent 16.41 %), from the NTU stair-kinetics study of ten adults: https://scholars.lib.ntu.edu.tw/server/api/core/bitstreams/e934e817-cae3-4323-aaf7-108b7e623eaa/content
- **Roll:** the largest invertor peak in the same study, 1.91 % BW × LL (stair descent; level walking 1.46 %, evertor up to 0.78 %), or the step-5 sim's ankle-roll peak × 1.2 (`sim/mujoco/results/ankle_margin.json`), whichever is larger.
- **Pitch:** the largest of the 1.4 m/s walk, stairs and the sim's balance peak × 1.2.

| Size | Skin-on mass today (kg) | Leg length (mm) | Froude number at 1.4 m/s | Human-equivalent speed (m/s) | Pitch: 1.4 m/s walk (N m) | Pitch: stairs (N m) | Pitch: sim balance peak x 1.2 (N m) | **Pitch requirement (N m)** | **Roll requirement (N m)** | Peak joint speed x 1.25 (rad/s) |
|---|---|---|---|---|---|---|---|---|---|---|
| S | 18.14 | 238.0 | 0.84 | 2.76 | 13.3 | 10.0 | 5.16 | **13.3** | **3.54** | 15.7 |
| HD-S | 19.65 | 256.0 | 0.78 | 2.66 | 15.0 | 11.6 | 5.93 | **15.0** | **4.32** | 14.8 |
| M | 20.23 | 273.5 | 0.73 | 2.57 | 16.0 | 12.8 | 6.23 | **16.0** | **4.60** | 14.1 |
| HD-M | 22.60 | 291.5 | 0.69 | 2.49 | 18.6 | 15.2 | 6.79 | **18.6** | **5.55** | 13.4 |
| L | 22.57 | 309.5 | 0.65 | 2.42 | 19.2 | 16.1 | 7.18 | **19.2** | **5.67** | 12.8 |
| HD | 24.05 | 309.5 | 0.65 | 2.42 | 20.4 | 17.2 | 7.29 | **20.4** | **6.19** | 12.8 |

At every size the 1.4 m/s walk sets pitch, not the stairs. The robot mass in the RSU rows of sections 5 and 6 includes the motors' own added mass, so their pitch requirement is 1.68–1.92 N·m (J6248P) or 4.26–4.91 N·m (J10010) higher than this table.

## 5. The RSU linkage, per size

**Geometry (Jade's call for Craig's review).** The universal joint U sits 10.5 mm above the foot deck, as in the earlier linkage concept (`docs/mechanical/ANKLE_LINKAGE_STUDY.md`). It is 21.50–24.20 mm above the ground, 0.68–3.53 mm above the sim's ankle point. Pitch and roll meet in one point, so the sim's two-hinge ankle is almost exact.
- **Foot lugs:** a = 22 s mm forward of U and b = ±16 s mm to each side, 9.5 mm below U. That keeps them inside the foot's 0.8 × length ahead of the joint and its 24 s mm half width.
- **Motors and cranks:** each motor axis runs along y (lateral). Its crank swings in the sagittal plane, horizontal at neutral, with the pin directly above its lug, so the rods are vertical at neutral. Rods moving together pitch the foot; one rod up and one down rolls it.
- **Motor height:** "near the knee" means the motor's top edge 2 mm under the AK45-10 yoke (`sim/joint_stops.py` `ak45_knee`, yoke end 47.15–55.18 mm below the knee axis). At every size that places the motor body inside the foot's keep-out: U ears 10 mm, plus the lug's rise at 25°, a sin 25°. So the motor is placed at the **lowest height that clears the foot**, and the conflict is reported in section 7 as "shank short by".
- **Crank radius:** the smallest radius, in 0.5 mm steps, at which the no-load joint speed meets 1.25 × the peak demand at **every** pose. All 121 poses must also stay inside the design rules: transmission angle 30–150° and crank swing 80° or less (ESTIMATE rules, stricter than the 20–160° of the STS3250 study).
- **Kinematics:** exact inverse kinematics per pose, a numerical Jacobian J = dα/d(pitch, roll), and motor torques = J⁻ᵀ × joint torque. "Motor use" is the largest motor torque over the grid with the pitch and roll requirements applied together, in all four sign combinations.

**DM-J6248P-2EC pair**

| Size | Crank radius (mm) | Rod length (mm) | Lug a / b (mm) | Poses reached | Transmission angle (deg) | Crank swing (deg) | det J, worst / neutral | Pitch peak, neutral / worst (N m) | Roll peak, neutral / worst (N m) | Pitch speed, worst (rad/s) | Motor use, pitch + roll together (% of peak / of rated) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S | 71.0 | 66.8 | 22.0 / 16.0 | 121 / 121 | 84 to 103 | 14 | 0.70 | 60.1 / 39.4 | 43.7 / 34.3 | 15.8 | 48 / 156 |
| HD-S | 71.3 | 67.5 | 23.6 / 17.2 | 121 / 121 | 83 to 104 | 15 | 0.71 | 64.3 / 43.5 | 46.8 / 36.8 | 14.9 | 50 / 162 |
| M | 71.7 | 68.2 | 25.3 / 18.4 | 121 / 121 | 83 to 105 | 16 | 0.72 | 68.5 / 47.5 | 49.8 / 39.3 | 14.1 | 49 / 159 |
| HD-M | 72.0 | 68.9 | 27.0 / 19.6 | 121 / 121 | 82 to 106 | 17 | 0.73 | 72.6 / 51.6 | 52.8 / 41.9 | 13.4 | 53 / 171 |
| L | 72.8 | 69.6 | 28.6 / 20.8 | 121 / 121 | 81 to 107 | 17 | 0.73 | 76.2 / 55.2 | 55.4 / 44.1 | 12.8 | 51 / 165 |
| HD | 72.8 | 69.6 | 28.6 / 20.8 | 121 / 121 | 81 to 107 | 17 | 0.73 | 76.2 / 55.2 | 55.4 / 44.1 | 12.8 | 54 / 176 |

**DM-J10010-2EC pair**

| Size | Crank radius (mm) | Rod length (mm) | Lug a / b (mm) | Poses reached | Transmission angle (deg) | Crank swing (deg) | det J, worst / neutral | Pitch peak, neutral / worst (N m) | Roll peak, neutral / worst (N m) | Pitch speed, worst (rad/s) | Motor use, pitch + roll together (% of peak / of rated) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S | 57.0 | 88.8 | 22.0 / 16.0 | 121 / 121 | 80 to 107 | 17 | 0.67 | 115.8 / 73.6 | 84.2 / 64.1 | 15.8 | 29 / 110 |
| HD-S | 57.3 | 89.5 | 23.6 / 17.2 | 121 / 121 | 79 to 108 | 19 | 0.69 | 123.8 / 81.3 | 90.0 / 69.0 | 14.9 | 30 / 113 |
| M | 57.6 | 90.2 | 25.3 / 18.4 | 121 / 121 | 78 to 109 | 20 | 0.70 | 131.7 / 89.1 | 95.8 / 73.8 | 14.1 | 29 / 110 |
| HD-M | 58.0 | 90.9 | 27.0 / 19.6 | 121 / 121 | 77 to 110 | 21 | 0.71 | 139.5 / 96.9 | 101.4 / 78.7 | 13.4 | 31 / 116 |
| L | 58.3 | 91.6 | 28.6 / 20.8 | 121 / 121 | 76 to 111 | 22 | 0.72 | 147.2 / 104.8 | 107.0 / 83.6 | 12.8 | 30 / 112 |
| HD | 58.3 | 91.6 | 28.6 / 20.8 | 121 / 121 | 76 to 111 | 22 | 0.72 | 147.2 / 104.8 | 107.0 / 83.6 | 12.8 | 32 / 118 |

- **Reading:** the speed corner drives the crank to 71.0–72.8 mm (J6248P) or 57.0–58.3 mm (J10010), about 2.0–3.2 times the lug lever. The crank turns only 14–22° for the full ±25° workspace, and the linkage stays far from singularity (transmission angle 76° or more).
- **Realistic torque budget (Craig approved 5:49 PM PT, 2026-12-11; `docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md`):** the crank sizing above uses the **no-load** joint speed, so "meets the speed corner" holds only at no-load. With the J6248P's torque-speed curve, the speed the motor still gives while carrying 25 % of peak torque (the approved sizing rule, pick 1) and the reflected rotor inertia at the joint (0.041–0.063 kg·m², added to the peak, pick 2), the ankle pitch pair is short at 1.4 m/s (x1.30–1.37) and at 1.2 m/s (x1.17–1.20), with the 0.92 linkage efficiency (E). Craig kept the J6248P RSU (pick 3) and recorded the gap as the 2030 ankle pitch requirement: 12.8–15.7 rad/s under load at 8.5–10.6 N·m, 34–43 N·m peak including the rotor term (report table R9). The crank, layout and drawn parts are unchanged.
- **Torque:** the pitch-and-roll-together demand uses 48–54 % of the J6248P's peak and 29–31 % of the J10010's. Against the rated (continuous) torque, the J6248P is at 155–175 % at the walk's push-off peak; the walk's RMS is lower (not computed: TBD, bench).
- **Rod loads:** one motor at peak puts 1,332–1,366 N (J6248P) or 2,573–2,632 N (J10010) on its rod. Solid 6061 rods of 4.5 mm or 6.0 mm carry that at 2× Euler buckling and half the yield stress (ESTIMATE). The rod ends at these loads are a GUESS of 12–15 g each and are not sourced.

## 6. Comparison: serial STS3250, J6248P pair, J10010 pair

| Size | Option | Pitch torque meets the requirement | Roll torque meets | Pitch speed meets (22.2 V) | +-25 x +-25 deg poses | Mass at the foot (g) | Bandwidth, ESTIMATE (Hz) |
|---|---|---|---|---|---|---|---|
| S | serial STS3250 | **no** (11.6 vs 13.3 N m) | yes (4.90 vs 3.54) | **no** (3.14 vs 15.7 rad/s) | 99 / 121 | 258 | 5.7 pitch, 10.9 roll |
| S | RSU 2 x J6248P | yes (48 % of peak) | yes | yes (15.8 vs 15.7) | 121 / 121 | 90 | 24.3 |
| S | RSU 2 x J10010 | yes (29 % of peak) | yes | yes (15.8 vs 15.7) | 121 / 121 | 96 | 28.9 |
| HD-S | serial STS3250 | **no** (11.6 vs 15.0 N m) | yes (4.90 vs 4.32) | **no** (3.14 vs 14.8 rad/s) | 99 / 121 | 285 | 5.7 pitch, 10.9 roll |
| HD-S | RSU 2 x J6248P | yes (50 % of peak) | yes | yes (14.9 vs 14.8) | 121 / 121 | 103 | 23.5 |
| HD-S | RSU 2 x J10010 | yes (30 % of peak) | yes | yes (14.9 vs 14.8) | 121 / 121 | 109 | 27.2 |
| M | serial STS3250 | **no** (11.6 vs 16.0 N m) | yes (4.90 vs 4.60) | **no** (3.14 vs 14.1 rad/s) | 99 / 121 | 271 | 5.7 pitch, 10.9 roll |
| M | RSU 2 x J6248P | yes (49 % of peak) | yes | yes (14.1 vs 14.1) | 121 / 121 | 101 | 22.8 |
| M | RSU 2 x J10010 | yes (29 % of peak) | yes | yes (14.1 vs 14.1) | 121 / 121 | 107 | 25.8 |
| HD-M | serial STS3250 | **no** (11.6 vs 18.6 N m) | **no** (4.90 vs 5.55) | **no** (3.14 vs 13.4 rad/s) | 99 / 121 | 303 | 5.7 pitch, 10.9 roll |
| HD-M | RSU 2 x J6248P | yes (53 % of peak) | yes | yes (13.4 vs 13.4) | 121 / 121 | 116 | 22.1 |
| HD-M | RSU 2 x J10010 | yes (31 % of peak) | yes | yes (13.4 vs 13.4) | 121 / 121 | 122 | 24.5 |
| L | serial STS3250 | **no** (11.6 vs 19.2 N m) | **no** (4.90 vs 5.67) | **no** (3.14 vs 12.8 rad/s) | 99 / 121 | 286 | 5.7 pitch, 10.9 roll |
| L | RSU 2 x J6248P | yes (51 % of peak) | yes | yes (12.8 vs 12.8) | 121 / 121 | 114 | 21.6 |
| L | RSU 2 x J10010 | yes (30 % of peak) | yes | yes (12.8 vs 12.8) | 121 / 121 | 120 | 23.4 |
| HD | serial STS3250 | **no** (11.6 vs 20.4 N m) | **no** (4.90 vs 6.19) | **no** (3.14 vs 12.8 rad/s) | 99 / 121 | 312 | 5.7 pitch, 10.9 roll |
| HD | RSU 2 x J6248P | yes (54 % of peak) | yes | yes (12.8 vs 12.8) | 121 / 121 | 123 | 21.6 |
| HD | RSU 2 x J10010 | yes (32 % of peak) | yes | yes (12.8 vs 12.8) | 121 / 121 | 129 | 23.4 |

**Mass and inertia.** Per ankle, with the actuators. "Moves with the foot" means the foot base, the U cross and the lower rod ends (RSU), or everything below the pitch axis (serial). The robot change counts both ankles net of the drawn serial ankles they replace. Leg inertia about the hip is the point-mass change of the ankle lumps (straight leg), against today's whole-leg inertia (skin-on leg mass × (0.560 × leg length)², Winter's total-leg radius of gyration, ESTIMATE).

| Size | Option | Per ankle (g) | Actuator centre height above the ground (mm) | Moves with the foot (g) | Robot change vs serial (kg) | Robot skin-on (kg) | Under the 40.82 kg cap by (kg) | Leg inertia about the hip, change (%) |
|---|---|---|---|---|---|---|---|---|
| S | serial STS3250 (drawn + 2.5:1 stage) | 468 | 64 (pitch axis) | 258 | 0 | 18.14 | 22.68 | 0 |
| S | RSU, 2 x J6248P | 1614 | 79 | 90 | +2.29 | 20.43 | 20.39 | +81 |
| S | RSU, 2 x J10010 | 3370 | 101 | 96 | +5.81 | 23.95 | 16.87 | +151 |
| HD-S | serial STS3250 (drawn + 2.5:1 stage) | 516 | 68 (pitch axis) | 285 | 0 | 19.65 | 21.17 | 0 |
| HD-S | RSU, 2 x J6248P | 1632 | 80 | 103 | +2.23 | 21.88 | 18.94 | +69 |
| HD-S | RSU, 2 x J10010 | 3389 | 102 | 109 | +5.74 | 25.40 | 15.42 | +134 |
| M | serial STS3250 (drawn + 2.5:1 stage) | 487 | 67 (pitch axis) | 271 | 0 | 20.23 | 20.59 | 0 |
| M | RSU, 2 x J6248P | 1626 | 82 | 101 | +2.28 | 22.50 | 18.32 | +77 |
| M | RSU, 2 x J10010 | 3382 | 104 | 107 | +5.79 | 26.02 | 14.80 | +152 |
| HD-M | serial STS3250 (drawn + 2.5:1 stage) | 546 | 71 (pitch axis) | 303 | 0 | 22.60 | 18.22 | 0 |
| HD-M | RSU, 2 x J6248P | 1647 | 83 | 116 | +2.20 | 24.80 | 16.02 | +63 |
| HD-M | RSU, 2 x J10010 | 3404 | 105 | 122 | +5.72 | 28.31 | 12.51 | +129 |
| L | serial STS3250 (drawn + 2.5:1 stage) | 510 | 69 (pitch axis) | 286 | 0 | 22.57 | 18.25 | 0 |
| L | RSU, 2 x J6248P | 1640 | 84 | 114 | +2.26 | 24.83 | 15.99 | +71 |
| L | RSU, 2 x J10010 | 3397 | 106 | 120 | +5.77 | 28.34 | 12.48 | +147 |
| HD | serial STS3250 (drawn + 2.5:1 stage) | 562 | 72 (pitch axis) | 312 | 0 | 24.05 | 16.77 | 0 |
| HD | RSU, 2 x J6248P | 1656 | 84 | 123 | +2.19 | 26.24 | 14.58 | +60 |
| HD | RSU, 2 x J10010 | 3412 | 106 | 129 | +5.70 | 29.75 | 11.07 | +126 |

**Control bandwidth (ESTIMATE).** This is the frequency of a ±5° joint sine the actuator can still follow. It is the lowest of three limits:
- **speed:** no-load joint speed ÷ amplitude
- **torque:** the peak joint torque accelerating the reflected rotor inertia
- **linkage mode:** rod and rod-end stiffness against the reflected inertia. The rod ends are taken at 1 × 10⁷ N/m (ESTIMATE), and the printed motor cradle's compliance is not included, so the real linkage mode is lower.

Reflected rotor inertia dominates: 0.153 kg·m² at the J6248P output (665 g·cm² × 48²) and 0.031 kg·m² at the J10010 output (ESTIMATES; section 2). Serial: the STS3250 output 0.0119 kg·m² (`sim/mujoco/servos.py`), × 6.25 through the stage. Bus and loop rates come on top and are firmware (TBD).

| Size | Serial: pitch / roll (Hz) | J6248P RSU: speed / torque / linkage mode (Hz) | J6248P RSU (Hz) | J10010 RSU: speed / torque / linkage mode (Hz) | J10010 RSU (Hz) |
|---|---|---|---|---|---|
| S | 5.7 / 10.9 | 28.9 / 24.3 / 56.5 | **24.3** | 28.9 / 60.0 / 103.4 | **28.9** |
| HD-S | 5.7 / 10.9 | 27.2 / 23.5 / 56.7 | **23.5** | 27.2 / 58.0 / 103.9 | **27.2** |
| M | 5.7 / 10.9 | 25.8 / 22.8 / 56.9 | **22.8** | 25.8 / 56.2 / 104.4 | **25.8** |
| HD-M | 5.7 / 10.9 | 24.4 / 22.1 / 57.1 | **22.1** | 24.5 / 54.6 / 104.9 | **24.5** |
| L | 5.7 / 10.9 | 23.4 / 21.6 / 57.7 | **21.6** | 23.4 / 53.2 / 105.4 | **23.4** |
| HD | 5.7 / 10.9 | 23.4 / 21.6 / 57.7 | **21.6** | 23.4 / 53.2 / 105.4 | **23.4** |

## 7. Packaging and mass flags

**Fit in the shank (ESTIMATE, envelopes only).**
- **Height band:** from 2 mm under the AK45-10 yoke down to the foot keep-out. The knee-twist stage of `docs/articulation/LEGS.md` (9.0–15.6 mm at the top of the shank) is **not** subtracted yet, so the real band is smaller still.
- **Width:** measured over the drawn ankle's fork width (58.10–69.50 mm, the shank's width today), with two motors side by side and coaxial, or fore-aft/stacked with one motor's width plus the cranks.
- **Depth:** measured over the foot length, a packaging rule of Jade's: the shank should be no deeper than the foot is long.
- **Behind the heel:** how far the motor body reaches behind the heel line once the crank offsets it rearward.

| Size | Actuator | Height band for the motors (mm) | Motor height needed (mm) | Shank short by (mm) | Motor body behind the heel (mm) | Width over the fork, side by side / fore-aft or stacked (mm) | Depth over the foot length, side by side (mm) |
|---|---|---|---|---|---|---|---|
| S | J6248P | 38.0 | 76.0 | **38.0** | 73.4 | 81.9 / 16.4 | 45.8 |
| S | J10010 | 38.0 | 120.0 | **82.0** | 81.4 | 80.9 / 15.9 | 53.8 |
| HD-S | J6248P | 43.1 | 76.0 | **32.9** | 71.0 | 74.5 / 9.0 | 40.9 |
| HD-S | J10010 | 43.1 | 120.0 | **76.9** | 79.0 | 73.5 / 8.5 | 48.9 |
| M | J6248P | 51.4 | 76.0 | **24.6** | 68.7 | 80.1 / 14.6 | 36.2 |
| M | J10010 | 51.4 | 120.0 | **68.6** | 76.7 | 79.1 / 14.1 | 44.2 |
| HD-M | J6248P | 56.2 | 76.0 | **19.8** | 66.3 | 71.8 / 6.3 | 31.4 |
| HD-M | J10010 | 56.2 | 120.0 | **63.8** | 74.3 | 70.8 / 5.8 | 39.4 |
| L | J6248P | 65.3 | 76.0 | **10.7** | 64.4 | 78.3 / 12.8 | 27.0 |
| L | J10010 | 65.3 | 120.0 | **54.7** | 71.9 | 77.3 / 12.3 | 34.5 |
| HD | J6248P | 63.1 | 76.0 | **12.9** | 64.4 | 70.5 / 5.0 | 27.0 |
| HD | J10010 | 63.1 | 120.0 | **56.9** | 71.9 | 69.5 / 4.5 | 34.5 |

- **Shank width and the knee actuator's space:** the J6248P is taller than the band at every size, by 10.7 mm at L and 38.0 mm at S, before the knee-twist stage is counted. Stacking or staggering the pair to save width makes the height or depth conflict twice as large. The yoke already passes the drawn ankle's interface plane at S and HD-S (`docs/mechanical/AK45_KNEE_BLOCK.md`, item 4), so there is no slack to give.
- **Leg spacing:** two J6248P side by side are 140 mm across per leg, against a whole-pelvis hip width of 85.8 mm (S) to 111.5 mm (L and HD), 0.191 H. The legs would collide in stance.
- **Mass budget against the under-90-lb chassis:** no conflict with the cap. Section 6 shows 11.33–20.65 kg left under 40.82 kg in every case, and the 68.04 kg ceiling is further still. This was not part of B16's check before and is now: +2.19–2.29 kg per robot for the J6248P, +5.70–5.81 kg for the J10010. The real cost is distal: +60–81 % (J6248P) or +126–152 % (J10010) of leg inertia about the hip. The MX-64AT hip pitch (the hip pitch of record is now the AK45-10 at all six sizes, DECISIONS 2026-12-11 9:59 PM PT pick A; this figure is the MX-64AT's) is already short of torque in `sim/walk_speed_requirements.py` at every size but S, even at the old normal walk: skin-on torque ratio 0.59 (HD) to 0.87 (HD-S), and S at 1.02.
- **Battery draw on 6S (ESTIMATE):**
  - **Push-off estimate:** one stance ankle at the scaled peak ankle power (129–144 W with the margin), plus copper loss at the pitch demand, the swing ankle at 10 %, and drives at 90 %.
  - **Datasheet bound:** J6248P, 4 × 16 A peak supply at 24 V scaled by power. J10010 publishes no supply current, so the repo's convention (`docs/electrical/POWER_6S.md`: DC current no more than the phase current) gives 4 × 80.2 A.
  - **Against the pack:** the existing bound is 91.2 A, the worst real case 51.6 A, and the sustained limit 66.7 A at 18.0 V (`docs/electrical/POWER_6S.md`). The push-off estimate adds 12–16 A to the worst real case. The J6248P bound adds 69–77 A, which by itself is above the sustained limit.

| Size | Option | Push-off estimate per robot, 22.2 V / 20.0 V (A) | Datasheet bound, 4 motors, 22.2 V / 20.0 V (A) |
|---|---|---|---|
| S | J6248P | 12.6 / 14.0 | 69 / 77 |
| S | J10010 | 14.1 / 15.6 | 321 / 321 |
| HD-S | J6248P | 13.0 / 14.4 | 69 / 77 |
| HD-S | J10010 | 14.2 / 15.8 | 321 / 321 |
| M | J6248P | 12.7 / 14.1 | 69 / 77 |
| M | J10010 | 13.8 / 15.3 | 321 / 321 |
| HD-M | J6248P | 13.7 / 15.2 | 69 / 77 |
| HD-M | J10010 | 14.6 / 16.2 | 321 / 321 |
| L | J6248P | 13.1 / 14.5 | 69 / 77 |
| L | J10010 | 13.9 / 15.4 | 321 / 321 |
| HD | J6248P | 14.1 / 15.7 | 69 / 77 |
| HD | J10010 | 14.8 / 16.4 | 321 / 321 |

- **Ankle-mounted foot sensors:** no foot sensor is specified in the current docs; the archived design had a 4-zone FSR matrix in each sole (`retired/superseded/docs/VISION.md`). With the RSU, the foot carries only the U-joint, the two lugs and the lower rod ends, so a sole sensor and its harness have the foot to themselves. The harness, and the toe-tendon sheaths of `docs/mechanical/TOE_TENDON_REDESIGN.md`, must pass the lugs and the U-joint and flex through ±25°. Each DAMIAO motor reports position, speed, torque and temperature over CAN (m1), which gives an ankle torque estimate without an ankle sensor (ESTIMATE through J⁻ᵀ; accuracy TBD, bench).
- **Bus:** four more CAN nodes per robot on the leg bus, beside the AK45-10 knees.

## 8. What the requirement says about the actuator

Through the crank, torque and speed trade one for one, so the figure of merit per motor is **peak torque × no-load speed**. The figure needed is the J6248P solution's actual use: use × 97 N·m × 5.81 rad/s. That is 270.0 (S) to 304.5 (HD) N·m·rad/s per motor (ESTIMATE, valid while the crank stays inside the swing and transmission rules), with the whole motor inside the band of section 7 (38.0–65.3 mm tall) and as light as possible. A screen of DAMIAO's own catalogue (m3, 24 V figures scaled to 22.2 V) follows. It is a requirement screen, **not a pick**: actuator selection is for the fabricator.

| DAMIAO model | Rated / peak (N m) | No-load at 24 V (rpm) | Mass (g) | OD x height (mm) | Peak x no-load speed at 22.2 V (N m rad/s) | Against the largest need (306.7) |
|---|---|---|---|---|---|---|
| DM-J3507-2EC | 0.8 / 3.0 | 460.0 | 150 | 46 x 37.9 | 133.7 | x0.44 |
| DM-J4310-2EC V1.1 | 3.0 / 7.0 | 200.0 | 300 | 57 x 46 | 135.6 | x0.44 |
| DM-J4340-2EC | 9.0 / 27.0 | 52.5 | 362 | 57 x 53.3 | 137.3 | x0.45 |
| DM-J4340P-2EC | 9.0 / 27.0 | 52.5 | 375 | 57 x 56.5 | 137.3 | x0.45 |
| DM-J6006-2EC | 4.0 / 11.0 | 226.0 | 335 | 76 x 36.5 | 240.8 | x0.79 |
| DM-J6248P-2EC | 30.0 / 97.0 | 60.0 | 628 | 76 x 62.5 | 563.8 | x1.84 |
| DM-J8006-2EC V1.1 | 8.0 / 20.0 | 194.2 | 559 | 96 x 40 | 376.2 | x1.23 |
| DM-J8009-2EC | 20.0 / 40.0 | 168.0 | 896 | 98 x 61.7 | 650.9 | x2.12 |
| DM-J10010-2EC | 40.0 / 150.0 | 75.0 | 1485 | 112 x 62 (120 max) | 1089.7 | x3.55 |
| DM-J10010L-2EC | 40.0 / 120.0 | 100.0 | 1375 | 120 x 53 | 1162.4 | x3.79 |

**Reading:**
- Every DAMIAO motor that meets the product is Ø96 mm or larger, or is the J6248P itself.
- Every motor small enough for the band (Ø57 mm and below) has 0.44–0.45 of the product.
- The AK45-10 has 0.33.
- So no catalogue actuator meets the 1.4 m/s ankle at Unit-1's scale and also fits.

That is the same gap the walk passes found at the hip and knee (`docs/MASTER_SPEC.md` section 2.1), now quantified at the ankle. The daily parts sweep watches for an actuator around 300 N·m·rad/s peak × speed, Ø60 mm or less, and well under 600 g.

## 9. Per-size recommendation (Jade's call for Craig's review)

**Confirmed: Craig confirmed 2026-12-11, 1:19 PM PT, yes to all four design choices below** (`docs/DECISIONS.md`; `docs/MASTER_SPEC.md` section 3). Status (superseded 3:04 PM PT, section 13): the layout is a hard requirement, the frame is reserved for the DAMIAO motors, the STS3250 is the interim placeholder, and the production motor is open until 2030-class parts arrive.

| Size | Recommendation | Why |
| :--- | :--- | :--- |
| S | **Keep the drawn serial STS3250 ankle as the design of record. Adopt the RSU chain as the 3-DOF ankle's target architecture, actuator TBD (section 8).** Do not adopt the J6248P or the J10010 | J6248P band short by 38.0 mm, 81.9 mm too wide side by side, +2.29 kg, leg inertia +81 % |
| HD-S | Same as S | J6248P short by 32.9 mm, 74.5 mm too wide |
| M | Same as S | J6248P short by 24.6 mm, 80.1 mm too wide |
| HD-M | Same as S | J6248P short by 19.8 mm, 71.8 mm too wide |
| L | Same as S. **The J6248P comes closest here** (10.7 mm short) but is still 78.3 mm too wide and hangs 64.4 mm behind the heel. **J10010: no** (54.7 mm short, +5.77 kg, half speed on 6S, uses 30 % of its peak) | the heavy-duty option is heavier and larger without being faster |
| HD | Same as L (J6248P 12.9 mm short, 70.5 mm too wide; J10010 56.9 mm short, +5.70 kg) | as L |

**Why the serial stays for now:** it is drawn, Craig approved it, and today's sim walks (0.193–0.401 m/s, walk pass 7, `retired/docs/sim/WALK_MODE_PASS7.md`) run on it. It does **not** meet the literal 1.2–1.4 m/s ankle requirement at any size. Its pitch speed is 3.14 rad/s against a need of 12.8–15.7, its pitch torque is 11.6 N·m against 13.1–20.2, and the 15° eversion stop misses 22 of the 121 ±25° poses. No option in this spec meets that requirement and also fits.

**Design choices only Craig can make (Jade's recommendation in brackets):**
1. **The ankle concept.** Adopt the RSU parallel chain as the target architecture of the 3-DOF ankle, with plantar/dorsiflexion as the common mode and inversion-eversion as the differential, while the drawn serial ankle stays the design of record until an actuator fits [yes].
2. **Room for the motors.** To fit even one J6248P height at L and HD, the knee-to-ankle distance would need about 11–13 mm more, beyond the approved link lengths [no: keep the approved links; the motors' width and depth would still not fit].
3. **The workspace.** Is the ±25° roll for the RSU target only, while the drawn serial keeps its −35°/+15° roll stops? [yes]
4. **What "3-DOF" means.** The RSU gives the three motions Craig named (plantarflexion, dorsiflexion, inversion-eversion) on two axes. If "3-DOF" was meant to include an ankle twist (abduction-adduction or toe-in), that is a third actuated axis this chain does not have; the subtalar toe-in coupling of `docs/articulation/LEGS.md` would be lost [the three named motions on two axes].

## 10. What this resolves in E79, and the knock-on effects on the walk sim

- **Resolved:**
  - **How the three motions map onto axes:** pitch is plantar/dorsiflexion, and roll is inversion-eversion, at one point (the U-joint) in the RSU, or at two offset axes in the drawn serial ankle.
  - **The added mass for the two DAMIAO pairs:** +2.19–2.29 kg or +5.70–5.81 kg per robot, under the cap.
  - **The ankle requirement at 1.2–1.4 m/s:** pitch 13.1–20.2 N·m, roll 3.54–6.19 N·m, speed 12.8–15.7 rad/s (with margin and headroom).
- **Still open:** which actuator drives the ankle, now with a stated requirement (section 8), and the STS3250-vs-AK45-10 wording, which this spec does not settle (actuator selection is for the fabricator). The new flags are E82–E85 in `docs/OPEN_FLAGS.md`.
- **Sim (no sim file edited here; the walk sim and floor-test jobs own them):**
  - `sim/mujoco/build_model.py` already has a hinge for ankle pitch and one for ankle roll, each modelled as an STS3250 with the drawn stops.
  - An RSU ankle would need four changes there:
    - coupled torque limits, a pitch-roll polygon from J⁻ᵀ rather than two independent limits
    - ±25° stops
    - the reflected inertia as joint armature: 0.0294–0.0473 kg·m² for the J6248P pair on pitch at neutral, against 0 in the sim today
    - the motor mass on the shank body: +1.1 kg per leg for the J6248P
  - A sim-only roll joint added by the floor-test job should follow the same pitch-roll coupling if it is meant to represent this chain.

## 11. For the fabricator (not Craig's items)

- Actuator selection against the section 8 requirement: peak torque × no-load speed of about 270–305 N·m·rad/s per motor at 22.2 V, inside the shank band, as light as possible. Also the 6S voltage window: the J6248P's 20.0 V minimum against the 18.0 V cut.
- If a DAMIAO motor is used: confirm the mass revision (628 g or 660 g), the rotor inertia (not published), the supply-current curve at 22.2 V, and the mounting drawing from DAMIAO's STEP files.
- Rod ends rated for 1.4–2.7 kN with their stiffness; the rod material (6061 assumed); and the U-joint bearings re-checked for these rod forces. The foot-side parts were sized for STS3250 loads in `bom/ankle_linkage_study.py`.
- A motor cradle in aluminium rather than resin at these torques: the printed cradle in the mass estimate is a placeholder.
- Bench tests once an actuator is chosen: crank-to-joint ratio and backlash on a jig; joint torque against the J⁻ᵀ estimate at five poses; a ±5° sine sweep for the bandwidth; motor temperature over a 10-minute walk-cycle replay (rated-torque use is 155–175 % at push-off for the J6248P); and the DC current at push-off.

## 12. Reproduce

    python3 bom/parallel_ankle_rsu.py          # summary lines per size and option
    python3 bom/parallel_ankle_rsu.py --md     # every table in this document
    python3 -m pytest test/mechanical/test_parallel_ankle_rsu.py


## 13. Hard requirement: the shank frame is reserved for the DAMIAO ankle (Craig, 3:04 PM PT)

Craig, 2026-12-11, 3:04 PM PT, verbatim: "commit to the parallel DAMIAO ankle layout as a HARD requirement, not a target. Redesign the shank geometry around the DM-J6248P's 76mm height requirement now, even though the serial STS3250 stays as the interim placeholder actuator. The goal is that when 2030-class parts land, it's a drop-in swap with zero frame redesign."

- **What "76 mm height" means.** 76 mm is the J6248P's **diameter** (datasheet Ø76 × 62.5 mm, [m1], [m3]). With the motor axis along y (the crank swings in the sagittal plane), the diameter is the vertical extent. The axial length, 62.5 mm, sets the width. The frame reserves a bay of Ø82 × 68.5 mm: the motor plus a 3 mm cradle wall all round (ESTIMATE, the cradle of section 7). Mass is 660 g in manual V1.4 [m1] and about 628 g on the product page and in the 2025 selection manual [m2], [m3].
- **Frame constraints.** The repo has no shank CAD (`cad/ak45_knee_lib.scad`: "tibia not drawn; joint TBD"). The constraints therefore live in `bom/rsu_shank_frame.py` (the checks) and `cad/rsu_shank_frame_data.scad` (generated: the bay size, the bay centres, the crank planes, the lugs and the crank radii per size). Each motor bay must clear:

| Check | Keep-out | Clearance | Source |
| :--- | :--- | :--- | :--- |
| K1 knee yoke | AK45-10 yoke: the rout circle plus the strip of half-width bd/2 down to yjoin | 2 mm | `sim/joint_stops.py` yoke_pts |
| K2 thigh | femur bar, cup, extension lug and knee-assist anchor, swept through knee flexion 0–135° (Craig-approved range) | one skin thickness (3 mm; 5 mm at HD-S, HD-M, HD) | `sim/joint_stops.py` thigh_parts, skin-on rule |
| K3 foot and ground | foot block over the whole ±25° × ±25° grid; the ground with the foot flat (relative pitch −15° to +25°, roll ±25°) | skin plus 2 mm (foot) or 5 mm air (ground), Jade's call | `bom/ankle_joint.py` layout, `bom/ankle_linkage_study.py` |
| K4 U-joint | U cross and shank clevis: a circle of 15 s mm round U (ESTIMATE) | 2 mm | — |
| K5 other motor | the other bay | 2 mm | — |

- **The linkage on each bay.** Each motor has its own chain, crank in the sagittal plane at |y| = bay half-length + 1 mm + half the 6 mm crank. The pin sits straight above its lug at neutral, and the rod leans inward in y down to the lug. **Both lugs sit ahead of U.** With one lug ahead of U and one behind it, pitch and roll would both move the two rods in opposition, and the 2 × 2 Jacobian becomes singular when a₁ + a₂ = 0. The lug sits level with U (Jade's call; the study's 9.5 mm drop would cost a short lever c·sin 25° of its arm in plantarflexion). The crank ratio rc/a is the smallest that meets the speed corner at every pose. Torque, transmission angle (30–150°) and crank swing (≤ 80°) are then checked on the exact-IK grid.
- **What does not fit inside today's knee-to-ankle length, at any size** (`today()`):
  - **On the shank axis, under the yoke** (the task-1 layout): the band is 38.0–65.3 mm against the 82 mm bay (76 mm bare). That is short by 44.0 / 38.9 / 30.6 / 25.8 / 16.7 / 18.9 mm (S / HD-S / M / HD-M / L / HD).
  - **Behind the shank (calf):** at 135° knee flexion the thigh folds back onto the calf. The calf position nearest the shank keeps only 63° (S), 62° (HD-S), 80° (M), 81° (HD-M), 103° (L) or 92° (HD) of the approved 135°.
  - **Recessed into the thigh or knee:** rejected, because the ankle would then couple to knee flexion.
- **What does fit:** the **front stack**, with both bays ahead of the shin, one above the other. It is clear of the yoke, the foot, the ground and the thigh through the full 0–135° knee range. That is the layout Craig picked at 3:55 PM PT for M, HD-M, L and HD (section 16).

## 14. Serial check, S and HD-S (Craig, 3:37 PM PT)

Before any custom motor is specified for S and HD-S, does the drawn serial STS3250 ankle meet their budget? Requirement from section 4. Serial figures are the repo's 12 V STS3250, pitch through the 2.5:1 stage.

| Size | Pitch: STS3250 + 2.5:1 vs need (N m) | Pitch speed vs need (rad/s) | Roll: STS3250 direct vs need (N m) | Pitch power product, have / need (N m rad/s) | Verdict |
|---|---|---|---|---|---|
| S | 11.6 vs 13.3 | 3.14 vs 15.7 | 4.90 vs 3.54 | 36.6 / 209.7 | **fails pitch torque and speed**; roll passes |
| HD-S | 11.6 vs 15.0 | 3.14 vs 14.8 | 4.90 vs 4.32 | 36.6 / 223.0 | **fails pitch torque and speed**; roll passes |

- **The serial ankle fails at S and HD-S on pitch torque and pitch speed. Roll passes.** The parallel ankle is therefore needed at S and HD-S.
- **More reduction cannot fix both together.** A gear stage trades speed for torque at a constant product. The STS3250 pitch product is 11.6 N·m × 3.14 rad/s = 36.6 N·m·rad/s, against 206.7 (S) and 219.5 (HD-S) needed: 5.6–6.0× short. Even direct drive (4.90 N·m at 7.85 rad/s) misses the speed by half.

## 15. The smaller DAMIAO for S and HD-S (Craig, 3:37 and 3:55 PM PT)

Every model in the 2025 selection manual [m3] that is no larger than the J8009 was screened on the task-1 chain (`small_motor()`): lug a = 22 s ahead of U and 9.5 mm below it; the smallest crank that reaches the whole grid and meets the speed corner; then pitch and roll torque together. The requirement is that of the J6248P-pair robot, which is the heavier one, so the screen is conservative. "With margin" means at most 90 % of peak, on top of the requirement's 1.2× torque margin and 1.25× speed headroom (Jade's call). No-load speeds are scaled from 24 V to 22.2 V (ESTIMATE, as for the J6248P).

| DAMIAO model (2025 selection manual) | OD x height (mm) | Envelope volume (cm3) | Rated / peak (N m) | No-load at 24 V (rpm) | Mass (g) | S: clears? | HD-S: clears? | S: speed / torque use (rad/s, % of peak) | HD-S: speed / torque use |
|---|---|---|---|---|---|---|---|---|---|
| DM-J4310-2EC V1.1 | 57 x 46 | 117 | 3.0 / 7.0 | 200.0 | 300 | **no**: pitch torque (9.8 vs 15.0 N m); pitch + roll together (195 % of peak, limit 90 %) | **no**: pitch torque (10.6 vs 16.7 N m); pitch + roll together (205 % of peak, limit 90 %) | 16.2 / 195 | 15.4 / 205 |
| DM-J4340-2EC | 57 x 53.3 | 136 | 9.0 / 27.0 | 52.5 | 362 | **no**: pitch torque (9.6 vs 15.0 N m); pitch + roll together (199 % of peak, limit 90 %) | **no**: pitch torque (10.6 vs 16.7 N m); pitch + roll together (207 % of peak, limit 90 %) | 15.8 / 199 | 14.9 / 207 |
| DM-J4340P-2EC | 57 x 56.5 | 144 | 9.0 / 27.0 | 52.5 | 375 | **no**: pitch torque (9.6 vs 15.0 N m); pitch + roll together (199 % of peak, limit 90 %) | **no**: pitch torque (10.6 vs 16.7 N m); pitch + roll together (207 % of peak, limit 90 %) | 15.8 / 199 | 14.9 / 207 |
| DM-J6006-2EC | 76 x 36.5 | 166 | 4.0 / 11.0 | 226.0 | 335 | **no**: pitch + roll together (112 % of peak, limit 90 %) | **no**: pitch + roll together (118 % of peak, limit 90 %) | 16.1 / 112 | 15.4 / 118 |
| DM-J6248P-2EC | 76 x 62.5 | 284 | 30.0 / 97.0 | 60.0 | 628 | yes | yes | 15.8 / 49 | 14.9 / 50 |
| DM-J8006-2EC V1.1 | 96 x 40 | 290 | 8.0 / 20.0 | 194.2 | 559 | yes | yes | 16.3 / 70 | 15.0 / 72 |
| DM-J8009-2EC | 98 x 61.7 | 465 | 20.0 / 40.0 | 168.0 | 896 | yes | yes | 16.0 / 39 | 14.9 / 40 |

- **Pick: DM-J8006-2EC V1.1.** It is the only model below the J8009 that clears pitch torque, roll and pitch speed at both sizes: 70 % / 71 % of peak with pitch and roll together, and 16.3 vs 15.7 and 15.0 vs 14.8 rad/s. The J6006 (Ø76 × 36.5 mm) misses on torque (111 % / 117 % of peak). The J4310, J4340 and J4340P miss on pitch torque.
- **Datasheet, DM-J8006-2EC V1.1 [m3], exact:**
  - supply 24 V (24–48 V supported)
  - rated phase current 9 A, peak phase current 21 A
  - rated torque 8 N·m, peak 20 N·m
  - rated speed 120 rpm; no-load 194.2 rpm at 24 V, 392.8 rpm at 48 V
  - rated power 100 W, reduction 6:1, 21 pole pairs
  - interphase inductance 215 µH, interphase resistance 0.4 Ω
  - Ø96 × 40 mm, 559 g, magnetic dual encoder, CAN and CAN FD
- **It is not a smaller envelope.** The J8006 is lighter (559 g vs 628–660 g) and shorter axially (40 vs 62.5 mm), but its diameter is 20 mm larger. With the axis along y its bay is 102 mm tall against the J6248P's 82 mm, and its envelope volume is 290 vs 284 cm³. No catalogue model with a smaller envelope than the J6248P clears S and HD-S.
- **Voltage:** the J8006 is specified from 24 V. The 6S pack runs from 25.2 V full through 22.2 V nominal to the 18.0 V cut, so it would spend most of the pack's range below its rated supply (flag E83).
- **Price:** no J8006 price was sourced. Craig's rationale is recorded as his own: the smaller motor "costs less than the custom Beetle Motor route" (not checked).

## 16. Per-size plan (Craig, 3:55 PM PT) and fit table

Craig, 3:55 PM PT: S and HD-S use the smaller DAMIAO in the RSU parallel layout. M, HD-M, L and HD use the front-stacked J6248P parallel layout. **Superseded for S and HD-S at 4:21 PM PT (pick B, option 1): all six sizes use the J6248P front stack, with 4 mm cranks (pick C, option 1).** The STS3250 stays the interim stand-in on all six frames until the DAMIAO parts arrive. Bay centres are given from U (x forward, z up). Pitch and roll torque are the worst-pose joint torque with both motors at peak, and the motor-use column has pitch and roll applied together. Foot mass is the RSU foot base, U cross and lower rod ends, against the drawn serial ankle below its pitch axis (section 6).

| Size | Motor (Craig 3:55 PM PT; S, HD-S J6248P by pick B, 4:21 PM PT) | Layout | Bay height needed, OD + 2 x 3 mm cradle (mm) | Shank band available today (mm) | Band conflict (mm) | Front stack: motor centres x, z from U (mm) | Front surface ahead of U / beyond the toes (mm) | Upper bay above the knee axis (mm) | Width over the 4 mm cranks / vs the knee block (mm) | Pitch torque, worst pose vs need (N m) | Roll torque, worst pose vs need (N m) | Pitch speed, worst pose vs need (rad/s) | Motor use, pitch + roll together (% of peak) | Poses reached | Crank ratio rc/a, rc upper / lower (mm) | Mass at the foot, RSU / serial (g) | Placeholder |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S | DAMIAO DM-J6248P-2EC | RSU front stack (both motors ahead of the shin, one above the other) | 82 | 38.0 | **+44.0** (resolved by moving the bays ahead of the shin) | (146, 126) / (78, 76) | 187.0 / **135.4** | 60.5 | 78.5 / +0.0 | 40.8 vs 15.0 | 27.1 vs 3.5 | 16.0 vs 15.7 | 49 | 121 / 121 | 2.90, 108.6 / 58.0 | 90 / 258 | STS3250 on adapter |
| HD-S | DAMIAO DM-J6248P-2EC | RSU front stack (both motors ahead of the shin, one above the other) | 82 | 43.1 | **+38.9** (resolved by moving the bays ahead of the shin) | (148, 134) / (82, 82) | 189.0 / **135.3** | 59.4 | 78.5 / -5.9 | 44.8 vs 16.7 | 29.0 vs 4.3 | 14.9 vs 14.8 | 51 | 121 / 121 | 2.70, 108.0 / 59.8 | 103 / 285 | STS3250 on adapter |
| M | DAMIAO DM-J6248P-2EC | RSU front stack (both motors ahead of the shin, one above the other) | 82 | 51.4 | **+30.6** (resolved by moving the bays ahead of the shin) | (132, 144) / (92, 70) | 173.0 / **113.3** | 60.9 | 78.5 / -2.1 | 51.5 vs 17.8 | 29.4 vs 4.6 | 14.2 vs 14.1 | 48 | 121 / 121 | 2.55, 94.8 / 66.1 | 101 / 271 | STS3250 on adapter |
| HD-M | DAMIAO DM-J6248P-2EC | RSU front stack (both motors ahead of the shin, one above the other) | 82 | 56.2 | **+25.8** (resolved by moving the bays ahead of the shin) | (130, 152) / (98, 74) | 171.0 / **109.1** | 59.8 | 78.5 / -7.6 | 57.0 vs 20.4 | 31.1 vs 5.5 | 13.4 vs 13.4 | 51 | 121 / 121 | 2.40, 91.8 / 69.2 | 116 / 303 | STS3250 on adapter |
| L | DAMIAO DM-J6248P-2EC | RSU front stack (both motors ahead of the shin, one above the other) | 82 | 65.3 | **+16.7** (resolved by moving the bays ahead of the shin) | (82, 158) / (100, 72) | 141.0 / **73.0** | 56.7 | 78.5 / -3.4 | 55.9 vs 21.1 | 39.2 vs 5.7 | 12.9 vs 12.8 | 52 | 121 / 121 | 2.35, 57.5 / 70.1 | 114 / 286 | STS3250 on adapter |
| HD | DAMIAO DM-J6248P-2EC | RSU front stack (both motors ahead of the shin, one above the other) | 82 | 63.1 | **+18.9** (resolved by moving the bays ahead of the shin) | (86, 160) / (102, 74) | 143.0 / **77.0** | 58.7 | 78.5 / -8.5 | 56.9 vs 22.3 | 38.2 vs 6.2 | 12.9 vs 12.8 | 55 | 121 / 121 | 2.35, 60.3 / 71.6 | 123 / 312 | STS3250 on adapter |

- **All six sizes: the J6248P front stack fits** all of K1–K5 through the full 0–135° knee range. It reaches 121/121 poses and meets pitch torque, roll torque and pitch speed, using 48–55 % of peak. The band conflict of section 13 is resolved by moving the bays out of the band, not by fitting into it: the on-axis band stays 16.7–44.0 mm short of the 82 mm bay. **What it costs:**
  - the bays stand 73.0–135.4 mm beyond the toes (135.4 mm at S, 135.3 mm at HD-S)
  - the upper bay rises 56.7–60.9 mm above the knee axis, in front of the knee
  - kneeling on the shin, a supported posture for the B29 spring release (`docs/mechanical/AK45_KNEE_BLOCK.md`), now bears on the motor bays. **Resolved by pick A, option 1 (Craig, 4:21 PM PT): a kneel pad over the front bays.** The pad's design is not in this spec.
- **S and HD-S: the J8006 does not fit, and Craig picked the J6248P front stack instead** (4:21 PM PT, pick B, option 1). The J8006 analysis above (section 15) is kept as the record:
  - Axis along y: the 102 mm bay is short by 64.0 mm (S) and 58.9 mm (HD-S) against the band.
  - Axis vertical: 46 mm tall, still short by 8.0 mm (S) and 2.9 mm (HD-S), and it needs a bell-crank that is not analysed here.
  - Front stack: the shallowest clear pair puts the front surface 235.0 / 237.0 mm ahead of U, and its far motor cannot be geared to the near-1:1 crank this fast motor needs. A lug lever of 92.0 / 93.0 mm would be needed, against 49.6 / 53.7 mm on the foot.
  - The generated CAD data now labels the J6248P at all six sizes.
- **Width (pick C, option 1, Craig 4:21 PM PT: 4 mm cranks instead of 6 mm).** The width over the cranks is 78.5 mm at every size (motor 62.5 + 2 × 3 cradle + 2 × 1 gap + 2 × 4 crank). Against the knee block width:
  - S 73.20 before, **78.50 after** (Craig approved 5:42 PM PT: widen the S knee block by 5.3 mm on the lateral side): **0.0 mm, fits**
  - HD-S 84.35: −5.9 mm
  - M 80.65: −2.1 mm
  - HD-M 86.15: −7.6 mm
  - L 81.85: −3.4 mm
  - HD 87.05: −8.5 mm

  M and L are fixed. S was not part of pick C, which was about M and L; its width is a new issue (section 18).
- Fabricator check, not a Craig item: the upper chain's rod passes beside the lower bay. At S the rod line lies 0.4 mm inside the lower bay's rear edge in x, so its clearance depends on the y and z of the rod (ESTIMATE). Confirm rod-to-bay clearance in CAD.

## 17. Interim STS3250 placeholder: the interface spec

The frame is built once, around the DAMIAO bays. The drawn serial ankle (`cad/ankle_joint.scad`, pitch over roll, the 2.5:1 pitch stage) bolts to it until the DAMIAO parts arrive.

- **Bolt pattern:** the serial ankle's fork top keeps its drawn bolt pattern. A spacer adapter carries it from the frame's ankle interface plane, where the RSU U-joint clevis bolts in later, to the drawn fork top. The adapter height is the drawn z_if minus the clevis seat height (fabricator, from CAD). The DAMIAO bay mounting face uses the manufacturer's bolt circle, which is **TBD for the fabricator** from DAMIAO's drawings or STEP files (not in the sources read). The bays stay empty under the placeholder.
- **Envelope reservation:** Ø82 × 68.5 mm per J6248P bay at the centres of section 16 (`cad/rsu_shank_frame_data.scad`, `rsu_bay_upper` / `rsu_bay_lower`), plus the crank sweep planes at |y| = 37.25 mm (4 mm cranks) and the rod corridors down to the lugs. Nothing else may enter them.
- **Cable path (Jade's call):** the knee-to-ankle harness runs down the shank frame's rear spine, behind the bays. The interim STS3250 pair stays on its TTL servo bus.
- **6S power and CAN provision for the DAMIAO:** each bay gets a pre-routed 6S power pair and a CAN pair from the knee to the bay, capped until the swap. The J6248P manual [m1] specifies an XT30(2+2) power-plus-CAN cable. The J8006 connector is not in the sources read (TBD for the fabricator).
- **Swap:** remove the serial ankle and adapter, bolt in the U-joint clevis, the two motors, the cranks and the rods, connect the capped harness. **No frame part changes.**

## 18. Picks for Craig (Jade's recommendation in brackets)

- **A. Kneeling with the front stack (M, HD-M, L, HD).**
  1. Kneel on a pad on the front bays (a load path through the cradle into the frame).
  2. Stop using kneel-on-shin as a supported posture for the B29 release, and use sit-on-a-seat only.
  3. Move the upper bay lower and forward, so the kneel contact stays on the shin, at the cost of more toe overhang.

  [1: a pad on the bays; the frame is designed around them anyway].

  **Resolved: Craig approved option 1 on the voice call on Dec 11, 2026 at 4:21 PM PT: add a kneel pad over the front-stacked motor bays at M, HD-M, L and HD, so kneeling on the shin stays a supported posture. Options 2 and 3 were rejected.**
- **B. S and HD-S: the smaller DAMIAO has no package inside today's frame.**
  1. Use the J6248P front stack at S and HD-S as well, 135 mm beyond the toes. It is reserved in the CAD data now.
  2. Keep the J8006 and lengthen the S and HD-S knee-to-ankle distance. This breaks Craig's pick 2 (no lengthening); the amount is not computed here.
  3. Keep the J8006 with its axis vertical and a bell-crank, still 8.0 / 2.9 mm short (needs its own study).

  [1: it is the only option that fits and clears the requirement without changing an approved dimension].

  **Resolved: Craig approved option 1 on the voice call on Dec 11, 2026 at 4:21 PM PT: the J6248P front stack at S and HD-S, which replaces the conditional J8006 status. Options 2 and 3 were rejected.** Applied: the CAD data and the section 16 table label the J6248P at S and HD-S.
- **C. Width at M and L** (82.5 mm over the cranks vs the knee block's 80.65 / 81.85 mm).
  1. 4 mm cranks instead of 6 mm (−4 mm).
  2. Accept the 1.9 / 0.6 mm over the knee block.

  [1].

  **Resolved: Craig approved option 1 on the voice call on Dec 11, 2026 at 4:21 PM PT: 4 mm cranks instead of 6 mm, which fixes the width at M and L. Option 2 was rejected.** Applied: 4 mm cranks in `bom/rsu_shank_frame.py` and the generated data; M and L now fit the width. S was 5.3 mm over its knee block; **resolved: Craig approved 5:42 PM PT widening the S knee block by 5.3 mm (73.20 to 78.50 mm)**, so S now fits (0.0 mm). For the fabricator to check the 4 mm crank plate for stress at the J6248P torques; no stress check was done here.

Reproduce: `python3 bom/rsu_shank_frame.py` (summary), `--md` (the tables of sections 14–16), `--scad` (regenerates `cad/rsu_shank_frame_data.scad`). It runs in about 40 s.
