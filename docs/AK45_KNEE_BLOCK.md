# AK45_KNEE_BLOCK.md — AK45-10 knee block, applied (items 2 and 3 of the AK45 adoption)

Craig approved the CubeMars AK45-10 V3.0 knees at all six sizes on 2026-12-09, 11:37 PM PT. This document covers the knee
block CAD that is now the **applied** knee (`cad/ak45_knee.scad`, `cad/ak45_knee_lib.scad`), the stiffer stage-1 assist
spring, the stage-2 refit and the B29 release allowance. The study behind the adoption is `docs/AK45_DEEP_KNEE_PROPOSAL.md`
(its CAD sketch `cad/knee_block_ak45.scad` is superseded by this block; same block depths and drums). Numbers in the
generated block below come from `sim/ak45_knee.py`. Every number is an **ESTIMATE** from the CubeMars drawing and page, the
repo models and the CAD renders; nothing is measured on hardware.

## 1. Motor interface (CubeMars 2D drawing, Rev A, 2026-12-07, and the product page, read 2026-12-09)

| Item | Value | Source |
| :--- | :--- | :--- |
| Body | Ø53 ±0.15 × 45.2 ±0.3 mm including the Ø37 rotor boss, 1 mm proud | drawing |
| Output (rotor) | 3 × M2.5, 6 deep, on a Ø27 PCD | drawing |
| Output-side stator ring | 3 × M2.5, 5 deep, on a Ø47.5 PCD (not used) | drawing |
| Rear face | 4 × M2.5, 5 deep, on a Ø47 PCD (the floor plate bolts here) | drawing |
| Power + CAN plug | XT30PW(2+2)-M on the cylinder at the rear end; axial position about 5.8–13.6 mm from the rear face **scaled off the drawing (ESTIMATE)** | drawing |
| Mass, ratio, torque | 262 g, 10:1, rated 2.5 N·m at 120 rpm, peak 7 N·m, no-load 150 rpm at 24 V | page |
| Rotor inertia | 157.33 g·cm² (1.573 × 10⁻³ kg·m² reflected through 10:1) | page |
| Bearing | C 2810 N, C0 2760 N | page |
| **TBD for the fabricator** | plug clocking against the rear holes, the undimensioned extra holes on both faces, the central bore, the mating plug's protrusion | CubeMars STEP model |

## 2. Layout (Jade's call for Craig's review)

- The motor is **coaxial with the knee axis** and sits **medial**; the drums and the second cheek are **lateral**. The printed
  femur cup (bore 53.5 mm, wall 3.4 s k) holds the stator; a 5 mm aluminium floor plate bolts to the rear face (4 × M2.5) and to
  the cup (3 radial M2.5). The plate's hub carries the knee tube (the existing 304 pin tube, glued, 15 + 11 mm embedded).
- The shank side is a **two-cheek yoke**: cheek A bolts to the rotor (3 × M2.5 on Ø27 carry the knee torque), cheek B runs on
  the tube (printed running fit +0.15 mm), and a bridge behind the axis joins them. The knee is supported on both sides.
- **Leg length is unchanged**: the knee axis stays 100 s from the femur's hip end, and both links stay 110 s.
- **Wiring:** power + CAN stay on the stator (no joint crossing; the plug window and a channel on the neck's front face lead
  up the femur). Leg wiring below the knee crosses inside the knee tube (radial hole in the plate, cross-hole at the plate's
  mid-plane, out the tube's lateral end with a service loop to cheek B).
- **Stops (JAD-47 rule, `sim/joint_stops.py`: hard = soft + 5°):** soft 0 / 135° in firmware (ROM kept); hard −5° (an
  extension lug on the cup meets the bridge) and 140° (the bridge's flat flexion face meets the back of the femur neck, a line
  contact across the whole block). The sweep in table D is a rendered femur ∩ yoke check at every size.
- **Stage 2 and the B29 release:** drum 2 turns free on the plate hub at M, L, HD, HD-S, HD-M (engagement unchanged: 60 / 56 /
  52 / 60 / 56°). The stack keeps a 4 mm allowance between the plate and drum 2 for the release gate hardware (the 19 mm stack
  of `docs/GAIT_GAP_PROPOSAL.md` section 15); the keeper and gate parts of `cad/knee_assist.scad` are reused unchanged at the
  spring end. S has no stage 2 (6 mm stack).
- The XH540-era femur stays renderable: `openscad -D 'knee_block="xh540"' cad/femur_knee.scad` and
  `-D 'part="femur_xh540"' cad/unit1_master.scad`; the last commit with it as the default is `30d85d4`.

Renders: `openscad --hardwarnings -D 'variant="M"' -D 'part="assembly"' cad/ak45_knee.scad` (parts: femur, plate, yoke, tube,
drum1, drum2, motor, assembly, section). All six sizes × all parts render clean with `--hardwarnings`.

## 3. Stage-1 spring pick (Craig's decisions about 12:30 AM PT, 2026-12-10)

The brief: carry more of the stance load so the 2.5 N·m continuous rating has margin, with two-leg hold ≥ 2× and the one-leg
walking-stance hold at or under the rating, as long as swing speed stays at the bar. The study proposed 1.25 N·m at the stance
at every size. Since then Craig raised the swing bar (12:10 AM PT) to 770 / 742 / 718 / 695 / 675 / 675 °/s, and this block adds
the reflected rotor inertia and the yoke to the swing load (about 0.22 N·m at every size, table B). With 1.25 N·m, S and HD-S
then miss the raised bar at 22.2 V (0.938 / 0.969).

**Jade's rule (3/n):** the stiffest stage 1, in 0.05 N·m steps up to the study's 1.25 N·m, whose loaded knee still reaches the
raised bar at 22.2 V: 1.25 N·m at M, HD-M, L and HD, 0.85 N·m at HD-S, 0.45 N·m at S.

**Applied (Craig, about 12:30 AM PT, on the three needs-OK items):**
1. **S uses the full 1.25 N·m stage 1** and accepts **0.938** of the raised swing bar at 22.2 V (one-leg stance margin 1.49×,
   was 1.01× at 0.45 N·m).
2. **HD-S keeps 0.85 N·m** and meets the bar (1.001 at 22.2 V).
3. **The B29 second-spring release is allowed only in supported postures** (kneel on the shin, sit on a seat).

So the applied stage 1 is **1.25 / 0.85 / 1.25 / 1.25 / 1.25 / 1.25 N·m** (S / HD-S / M / HD-M / L / HD): not one spring at all
six sizes. The rate stays 0.2 N/mm and the drum radius is 0.5 × bar depth (study section 5), **S drum radius 11.000 mm,
unchanged**: the spring torque is set by the spring preload, not the drum. S has no second spring, so there is no S
second-spring number to re-solve. Stage 2 is re-solved with the applied stage 1: it keeps 1.5× on the 7 N·m peak to 90° of a
two-leg bend.

## 4. Generated tables

<!-- ak45_knee.py BEGIN (generated by sim/ak45_knee.py; do not edit by hand) -->

**A. Block geometry, masses and centres of mass (cad/ak45_knee.scad renders; leg length unchanged)**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Scale s / wall factor | 1.000 / 1.0 | 1.075 / 1.5 | 1.150 / 1.0 | 1.225 / 1.5 | 1.300 / 1.0 | 1.300 / 1.5 |
| Hip-knee and knee-ankle link, mm (unchanged, 110 s) | 110.0 | 118.2 | 126.5 | 134.8 | 143.0 | 143.0 |
| Leg length hip to ankle, mm (unchanged) | 220.0 | 236.5 | 253.0 | 269.5 | 286.0 | 286.0 |
| Block depth front-back, mm (target 60-66) | 60.30 | 64.47 | 61.32 | 66.00 | 62.34 | 66.76 |
| Knee width along the axis, cheek A to cheek B, mm | 73.20 | 84.35 | 80.65 | 86.15 | 81.85 | 87.05 |
| Knee tube 304, OD x ID mm | 7.938 x 4.636 | 9.525 x 6.223 | 7.938 x 4.636 | 9.525 x 6.223 | 9.525 x 6.223 | 9.525 x 6.223 |
| Drum radius (0.5 x bar depth), mm | 11.000 | 14.781 | 12.650 | 16.844 | 14.300 | 17.875 |
| Stage-2 engagement, deg (unchanged) | none | 60 | 60 | 56 | 56 | 52 |
| **Masses per knee, g (rendered volume x density; resin 1.20, 6061 2.70, 304 8.0)** |  |  |  |  |  |  |
| Femur (printed, with cup, neck, bay) | 89.3 | 159.7 | 122.8 | 212.9 | 162.9 | 243.0 |
| AK45-10 (vendor) | 262.0 | 262.0 | 262.0 | 262.0 | 262.0 | 262.0 |
| Floor plate + hub (6061) | 29.4 | 30.0 | 30.0 | 30.0 | 30.0 | 30.0 |
| Knee tube (304) | 6.1 | 10.4 | 7.8 | 10.7 | 10.0 | 10.9 |
| Yoke, two cheeks + bridge (printed) | 42.4 | 66.6 | 55.5 | 82.8 | 67.1 | 93.1 |
| Drum 1 (printed) | 2.1 | 4.2 | 3.0 | 5.6 | 3.8 | 6.4 |
| Drum 2 (aluminium assumed; material TBD) | 0.0 | 8.5 | 6.1 | 11.7 | 7.8 | 13.5 |
| Old femur (XH540 era), g | 57.2 | 125.2 | 97.5 | 186.7 | 144.5 | 221.5 |
| **Knee block mass per knee, g** (motor, plate, tube, yoke, drums, femur gain) | **374.1** | **416.1** | **389.7** | **429.0** | **399.1** | **437.3** |
| Change vs the XH540 knee per robot, g (2 x (block - 165 g XH540)); springs, cable, pack not included | 418.1 | 502.2 | 449.4 | 528.0 | 468.2 | 544.6 |
| **Centre of mass** |  |  |  |  |  |  |
| Thigh (femur + knee actuator) mass old -> new, g | 222.2 -> 386.7 | 290.2 -> 470.6 | 262.5 -> 428.7 | 351.7 -> 527.3 | 309.5 -> 472.7 | 386.5 -> 559.3 |
| Thigh CoM from the hip end old -> new, mm | 45.8 -> 91.7 | 49.0 -> 93.3 | 51.0 -> 102.0 | 55.1 -> 102.0 | 56.8 -> 111.2 | 58.4 -> 106.0 |
| **Thigh CoM change, mm toward the knee** | **+45.9** | **+44.3** | **+51.1** | **+46.8** | **+54.5** | **+47.5** |
| Shank-side knee parts added (yoke + drum 1), g at mm below the axis | 44.5 at 26.9 | 70.7 at 28.1 | 58.5 at 29.3 | 88.4 at 29.8 | 71.0 at 31.2 | 99.5 at 30.1 |
| **Shank CoM from the knee, mm (0.319 kg at L/2 assumed -> with the parts)** | 55.0 -> **51.6** | 59.1 -> **53.5** | 63.2 -> **58.0** | 67.4 -> **59.2** | 71.5 -> **64.2** | 71.5 -> **61.7** |

**B. Stage-1 assist spring (stiffer), holds and swing-speed cost**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mass used (high end with the AK45, kg; bom/ak45_study.py) | 12.68 | 14.21 | 13.93 | 16.13 | 15.63 | 16.96 |
| Stance flexion, deg | 25.0 | 20.0 | 20.0 | 16.0 | 15.5 | 14.5 |
| **Stage-1 torque at the stance, N.m: applied** | **1.25** | **0.85** | **1.25** | **1.25** | **1.25** | **1.25** |
| Stage 1: who set it | **Craig 12:30 AM PT** | **Jade's call (rule), kept by Craig 12:30 AM PT** | Jade's call (rule) | Jade's call (rule) | Jade's call (rule) | Jade's call (rule) |
| Two-leg stance hold net, N.m = rated / net (old 0.355) | 1.09 = 2.3x | 1.04 = 2.4x | 1.11 = 2.3x | 1.10 = 2.3x | 1.09 = 2.3x | 1.12 = 2.2x |
| One-leg walking-stance hold, N.m (rated 2.5) (old 0.355) | 2.57 (0.97x) | 2.48 (1.01x) | 2.61 (0.96x) | 2.58 (0.97x) | 2.57 (0.97x) | 2.62 (0.96x) |
| Two-leg stance hold net, N.m = rated / net (study 1.25) | 0.19 = 12.9x | 0.15 = 16.8x | 0.22 = 11.6x | 0.20 = 12.2x | 0.20 = 12.7x | 0.22 = 11.2x |
| One-leg walking-stance hold, N.m (rated 2.5) (study 1.25) | 1.67 (1.49x) | 1.58 (1.58x) | 1.72 (1.46x) | 1.69 (1.48x) | 1.67 (1.49x) | 1.72 (1.45x) |
| Two-leg stance hold net, N.m = rated / net (applied) | 0.19 = 12.9x | 0.55 = 4.6x | 0.22 = 11.6x | 0.20 = 12.2x | 0.20 = 12.7x | 0.22 = 11.2x |
| One-leg walking-stance hold, N.m (rated 2.5) (applied) | 1.67 (1.49x) | 1.98 (1.26x) | 1.72 (1.46x) | 1.69 (1.48x) | 1.67 (1.49x) | 1.72 (1.45x) |
| Swing at 18.0 V / raised bar: old 0.355 | applied (rotor + yoke in) | 0.803 / 0.734 | 0.829 / 0.789 | 0.856 / 0.781 | 0.878 / 0.801 | 0.904 / 0.824 | 0.901 / 0.820 |
| Swing at 21.0 V / raised bar: old 0.355 | applied (rotor + yoke in) | 0.950 / 0.880 | 0.981 / 0.941 | 1.012 / 0.938 | 1.040 / 0.962 | 1.070 / 0.991 | 1.068 / 0.987 |
| Swing at 21.6 V / raised bar: old 0.355 | applied (rotor + yoke in) | 0.979 / 0.909 | 1.011 / 0.971 | 1.044 / 0.969 | 1.072 / 0.995 | 1.104 / 1.024 | 1.101 / 1.020 |
| Swing at 22.2 V / raised bar: old 0.355 | applied (rotor + yoke in) | 1.008 / 0.938 | 1.041 / 1.001 | 1.075 / 1.000 | 1.104 / 1.027 | 1.137 / 1.058 | 1.134 / 1.053 |
| Swing at 25.2 V / raised bar: old 0.355 | applied (rotor + yoke in) | 1.154 / 1.085 | 1.193 / 1.153 | 1.232 / 1.157 | 1.266 / 1.189 | 1.304 / 1.224 | 1.301 / 1.220 |
| Swing at 22.2 V / raised bar, study 1.25 (rotor + yoke in) | 0.938 | 0.969 | 1.000 | 1.027 | 1.058 | 1.053 |
| Swing at 18.0 V / old toe-off bar (576 ... 505), applied (study method, no rotor) | 1.015 | 1.091 | 1.082 | 1.111 | 1.143 | 1.141 |
| **Swing-speed cost of the stiffer spring at 22.2 V, deg/s lost (applied vs 0.355)** | **53.7** | **29.7** | **53.7** | **53.7** | **53.7** | **54.6** |
| B29 release, supported postures only (Craig 12:30 AM PT): free two-leg net at 135 deg, stage 2 released, N.m = 7 N.m peak / net | 4.86 = 1.44x | 6.51 = 1.08x | 6.49 = 1.08x | 8.29 = 0.84x | 8.58 = 0.82x | 9.39 = 0.75x |
| Rotor + yoke + drum 1 share of the swing load at the raised bar, N.m | 0.227 | 0.230 | 0.220 | 0.226 | 0.215 | 0.225 |

**C. Spring requirements (for the fabricator; part TBD)**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stage 1: rate at the cord, N/mm (kept) | 0.20 | 0.20 | 0.20 | 0.20 | 0.20 | 0.20 |
| Stage 1: cord tension straight (0 deg), N (preload) | 112.7 | 56.5 | 97.9 | 73.3 | 86.6 | 69.0 |
| Stage 1: at the stance, N | 113.6 | 57.5 | 98.8 | 74.2 | 87.4 | 69.9 |
| Stage 1: at 135 deg (soft limit) / 140 deg (hard stop), N | 117.9 / 118.1 | 63.4 / 63.7 | 103.9 / 104.1 | 81.2 / 81.5 | 93.4 / 93.6 | 77.4 / 77.8 |
| Stage 1: travel 0 -> 140 deg, mm (spring must stretch at least this) | 26.9 | 36.1 | 30.9 | 41.2 | 34.9 | 43.7 |
| Stage 2: rate at the cord to keep 1.5x on the 7 N.m peak to 90 deg, N/mm (5 N preload) | none (no stage 2) | 0.5 | preload only | 7.8 | 12.8 | 10.2 |
| Stage 2: travel engagement -> 100 deg release, mm | - | 10.3 | 8.8 | 12.9 | 11.0 | 15.0 |
| Stage 2: working load at 100 deg, N | - | 9.8 | 5.0 | 106.0 | 145.1 | 157.6 |
| Cord: highest tension, stage 1 at 140 deg + stage 2 at 100 deg, N (rate the cord for 2x this) | 118.1 | 73.5 | 109.1 | 187.5 | 238.7 | 235.3 |

**D. Load checks (ESTIMATE; hand calculations)**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stops: femur-yoke overlap-free from / to, deg (sweep; soft 0 / 135, hard -5 / 140) | -4.5 / 139.5 | -4.5 / 139.5 | -4.5 / 139.5 | -4.5 / 139.5 | -4.5 / 139.5 | -4.5 / 139.5 |
| Stops: overlap 1 deg past the hard stop (-6 / 141 deg), cm3 (contact made) | 0.158 / 0.173 | 0.182 / 0.199 | 0.189 / 0.204 | 0.217 / 0.391 | 0.221 / 0.238 | 0.235 / 0.512 |
| Tube: load to cheek B (half of 3 x weight), N | 187 | 209 | 205 | 237 | 230 | 249 |
| Tube: lever from the hub end, mm | 8.5 | 12.0 | 11.0 | 12.4 | 11.3 | 12.7 |
| Tube: bending stress, MPa / margin to 234 MPa yield | 36.6 / 6.4x | 36.1 / 6.5x | 52.2 / 4.5x | 42.5 / 5.5x | 37.6 / 6.2x | 45.5 / 5.1x |
| Motor bearing radial share (half of 3 x weight), N / static rating C0 2760 N | 187 / 14.8x | 209 / 13.2x | 205 / 13.5x | 237 / 11.6x | 230 / 12.0x | 249 / 11.1x |

- Screw loads at the 7 N.m peak (all sizes): rotor 3 x M2.5 on the 27 PCD 172.8 N each in shear; rear 4 x M2.5 on the 47 PCD 74.5 N each; cup radial 3 x M2.5 at r 26.75 87.2 N each.

<!-- ak45_knee.py END -->

Notes: the thigh is the femur plus the knee actuator (hip parts excluded); the shank row assumes the repo's 0.319 kg shank
assembly with its CoM at L/2 (ESTIMATE) and adds the shank-side knee parts. The kneel / sit row is a free two-leg squat at 135°
with stage 2 released: it fails at HD-M, L and HD, so the B29 release must stay a supported-posture command (kneel on the shin,
sit on a seat), never a free deep squat (section 6).

## 5. For the fabricator (requirements; not Craig's items)

- **Stage-1 spring, per knee:** extension spring in series with the cord on drum 1. Rate 0.2 N/mm at the cord; preload (straight
  knee), stance, 135° and 140° tensions and minimum travel per size in table C. Free length, OD and body length to fit the spring
  run on the femur; OD at or under the bar depth minus 2 × 2 mm of wall is the envelope used here (ESTIMATE; check in assembly).
- **Stage-2 spring (HD-S, M, HD-M, L, HD):** rate, 5 N preload, travel to the 100° release and working load per size in table C
  (M preload only; HD-S 0.5 N/mm). The physical spring, cord and ferrule are to source.
- **Cord:** rate it for 2× the highest tension in table C.
- **Motor:** get the CubeMars STEP model and confirm the plug clocking, the extra holes and the central bore before cutting the
  cup window and the floor plate; the CAD places the 14 mm plug window front-proximal (225° about the axis in the knee frame), which assumes the plug can be clocked there when the motor is fitted.
- **Floor plate:** 6061, 5 mm, 4 counterbored Ø2.7 holes on Ø47, 3 radial M2.5 taps, the tube bore and the wire hole.
- **Cheek B on the tube:** printed running fit +0.15 mm (the repo rule); a flanged bushing is an option if the bench shows wear.
- **Screws:** M2.5 grade and length for the rotor (172.8 N each in shear at the peak), the rear face and the cup (table D).
- **Stops:** elastomer pads at the −5° and 140° faces are optional (bench B33–B36 in `docs/BENCH_PROCEDURES.md`).

## 6. Closed: Craig's decisions (about 12:30 AM PT, 2026-12-10)

1. S stage 1: **1.25 N·m**, accepting 0.938 of the raised bar at 22.2 V; one-leg stance 1.49× (closed).
2. HD-S stage 1: **0.85 N·m**, meets the bar (closed).
3. B29 release: **only in supported postures** (closed; see section 8 for the geometry check).

## 7. Open items

- The sim (`sim/unit1_sim.py`, `sim/mujoco/build_model.py`) still models the XH540 knee, the 0.4 × bar-depth drum and the old
  pocket mass boxes; `cad/femur_knee.scad` keeps those parameters for it until the sim job switches.
- The BOM and mass budget still carry the XH540 knee and the old femur volume (`sim/variants.py` femur_cm3); table A gives
  the replacements (femur, plate, tube, yoke, drums, thigh and shank CoM) for the mass job.
- Joint stops (`sim/joint_stops.py`): the XH540 knee body that stood proud of the femur's back face is gone; the knee block's
  medial extent and the knee width (table A) are the new inputs for the hip-pitch and hip-yaw checks.
- Motor STEP details (section 1) and a bench check of the swing speed and droop (the vendor speed graph was not read).
