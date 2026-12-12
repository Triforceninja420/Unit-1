# AK45_KNEE_BLOCK.md — AK45-10 knee block, applied (items 2 and 3 of the AK45 adoption)

Craig approved the CubeMars AK45-10 V3.0 knees at all six sizes on 2026-12-09, 11:37 PM PT. This document covers the knee
block CAD that is now the **applied** knee (`cad/ak45_knee.scad`, `cad/ak45_knee_lib.scad`), the stiffer stage-1 assist
spring, the stage-2 refit and the B29 release allowance. The study behind the adoption is `docs/mechanical/AK45_DEEP_KNEE_PROPOSAL.md`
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
  of `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 15); the keeper and gate parts of `cad/knee_assist.scad` are reused unchanged at the
  spring end. S has no stage 2 (6 mm stack).
- The XH540-era femur stays renderable: `openscad -D 'knee_block="xh540"' cad/femur_knee.scad` and
  `-D 'part="femur_xh540"' cad/unit1_master.scad`; the last commit with it as the default is `30d85d4`.

Renders: `openscad --hardwarnings -D 'variant="M"' -D 'part="assembly"' cad/ak45_knee.scad` (parts: femur, plate, yoke, tube,
drum1, drum2, cap, motor, assembly, section). All six sizes × all parts render clean with `--hardwarnings`. (S `drum2` renders empty: S has no stage 2.)

## 3. Stage-1 spring pick (Craig's decisions: about 12:30 AM PT, then 12:47 AM PT, 2026-12-10)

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

**Applied now (Craig, 12:47 AM PT, 2026-12-10): the in-between springs of the follow-up B study (section 9).**
**S 0.95, HD-S 0.95, M 1.15, HD-M 1.15, L 1.15, HD 1.15 N·m.** This replaces the 12:30 AM PT picks 1.25 / 0.85 / 1.25 / 1.25 /
1.25 / 1.25 (commits 3d48361, 687d92f, db7d280). Stage-2 engagement angles are unchanged (none / 60 / 60 / 56 / 56 / 52°), and
the B29 release is still at the 98° request, supported postures only, with flexion capped at 100° while ARMED. The per-size
checks are in table G.

Before that, the applied stage 1 was **1.25 / 0.85 / 1.25 / 1.25 / 1.25 / 1.25 N·m** (S / HD-S / M / HD-M / L / HD): not one spring at all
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
| Knee width along the axis, cheek A to cheek B, mm | 78.50 | 84.35 | 80.65 | 86.15 | 81.85 | 87.05 |
| Knee tube 304, OD x ID mm | 7.938 x 4.636 | 9.525 x 6.223 | 7.938 x 4.636 | 9.525 x 6.223 | 9.525 x 6.223 | 9.525 x 6.223 |
| Drum radius (0.5 x bar depth), mm | 11.000 | 14.781 | 12.650 | 16.844 | 14.300 | 17.875 |
| Stage-2 engagement, deg (unchanged) | none | 60 | 60 | 56 | 56 | 52 |
| **Masses per knee, g (rendered volume x density; resin 1.20, 6061 2.70, 304 8.0)** |  |  |  |  |  |  |
| Femur (printed, with cup, neck, bay) | 89.3 | 159.7 | 122.8 | 212.9 | 162.9 | 243.0 |
| AK45-10 (vendor) | 262.0 | 262.0 | 262.0 | 262.0 | 262.0 | 262.0 |
| Floor plate + hub (6061) | 29.4 | 30.0 | 30.0 | 30.0 | 30.0 | 30.0 |
| Knee tube (304) | 7.4 | 10.4 | 7.8 | 10.7 | 10.0 | 10.9 |
| Yoke, two cheeks + bridge (printed) | 44.4 | 66.6 | 55.5 | 82.8 | 67.1 | 93.1 |
| Drum 1 (printed) | 2.1 | 4.2 | 3.0 | 5.6 | 3.8 | 6.4 |
| Drum 2 (aluminium assumed; material TBD) | 0.0 | 8.5 | 6.1 | 11.7 | 7.8 | 13.5 |
| Old femur (XH540 era), g | 57.2 | 125.2 | 97.5 | 186.7 | 144.5 | 221.5 |
| **Knee block mass per knee, g** (motor, plate, tube, yoke, drums, femur gain) | **377.4** | **416.1** | **389.7** | **429.0** | **399.1** | **437.3** |
| Change vs the XH540 knee per robot, g (2 x (block - 165 g XH540)); springs, cable, pack not included | 424.9 | 502.2 | 449.4 | 528.0 | 468.2 | 544.6 |
| **Centre of mass** |  |  |  |  |  |  |
| Thigh (femur + knee actuator) mass old -> new, g | 222.2 -> 388.1 | 290.2 -> 470.6 | 262.5 -> 428.7 | 351.7 -> 527.3 | 309.5 -> 472.7 | 386.5 -> 559.3 |
| Thigh CoM from the hip end old -> new, mm | 45.8 -> 91.7 | 49.0 -> 93.3 | 51.0 -> 102.0 | 55.1 -> 102.0 | 56.8 -> 111.2 | 58.4 -> 106.0 |
| **Thigh CoM change, mm toward the knee** | **+45.9** | **+44.3** | **+51.1** | **+46.8** | **+54.5** | **+47.5** |
| Shank-side knee parts added (yoke + drum 1), g at mm below the axis | 46.5 at 27.5 | 70.7 at 28.1 | 58.5 at 29.3 | 88.4 at 29.8 | 71.0 at 31.2 | 99.5 at 30.1 |
| **Shank CoM from the knee, mm (0.319 kg at L/2 assumed -> with the parts)** | 55.0 -> **51.5** | 59.1 -> **53.5** | 63.2 -> **58.0** | 67.4 -> **59.2** | 71.5 -> **64.2** | 71.5 -> **61.7** |

**B. Stage-1 assist spring (stiffer), holds and swing-speed cost**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mass used (high end with the AK45, kg; bom/ak45_study.py) | 12.68 | 14.21 | 13.93 | 16.13 | 15.63 | 16.96 |
| Stance flexion, deg | 25.0 | 20.0 | 20.0 | 16.0 | 15.5 | 14.5 |
| **Stage-1 torque at the stance, N.m: applied** | **0.95** | **0.95** | **1.15** | **1.15** | **1.15** | **1.15** |
| Stage 1: who set it | **Craig 12:47 AM PT** | **Craig 12:47 AM PT** | **Craig 12:47 AM PT** | **Craig 12:47 AM PT** | **Craig 12:47 AM PT** | **Craig 12:47 AM PT** |
| Two-leg stance hold net, N.m = rated / net (old 0.355) | 1.09 = 2.3x | 1.04 = 2.4x | 1.11 = 2.3x | 1.10 = 2.3x | 1.09 = 2.3x | 1.12 = 2.2x |
| One-leg walking-stance hold, N.m (rated 2.5) (old 0.355) | 2.57 (0.97x) | 2.48 (1.01x) | 2.61 (0.96x) | 2.58 (0.97x) | 2.57 (0.97x) | 2.62 (0.96x) |
| Two-leg stance hold net, N.m = rated / net (study 1.25) | 0.19 = 12.9x | 0.15 = 16.8x | 0.22 = 11.6x | 0.20 = 12.2x | 0.20 = 12.7x | 0.22 = 11.2x |
| One-leg walking-stance hold, N.m (rated 2.5) (study 1.25) | 1.67 (1.49x) | 1.58 (1.58x) | 1.72 (1.46x) | 1.69 (1.48x) | 1.67 (1.49x) | 1.72 (1.45x) |
| Two-leg stance hold net, N.m = rated / net (applied) | 0.49 = 5.1x | 0.45 = 5.6x | 0.32 = 7.9x | 0.30 = 8.2x | 0.30 = 8.4x | 0.32 = 7.8x |
| One-leg walking-stance hold, N.m (rated 2.5) (applied) | 1.97 (1.27x) | 1.88 (1.33x) | 1.82 (1.38x) | 1.79 (1.40x) | 1.77 (1.41x) | 1.82 (1.37x) |
| Swing at 18.0 V / raised bar: old 0.355 | applied (rotor + yoke in) | 0.803 / 0.757 | 0.829 / 0.781 | 0.856 / 0.789 | 0.878 / 0.809 | 0.904 / 0.833 | 0.901 / 0.830 |
| Swing at 21.0 V / raised bar: old 0.355 | applied (rotor + yoke in) | 0.950 / 0.903 | 0.981 / 0.932 | 1.012 / 0.946 | 1.040 / 0.971 | 1.070 / 1.000 | 1.068 / 0.997 |
| Swing at 21.6 V / raised bar: old 0.355 | applied (rotor + yoke in) | 0.979 / 0.932 | 1.011 / 0.963 | 1.044 / 0.977 | 1.072 / 1.003 | 1.104 / 1.033 | 1.101 / 1.030 |
| Swing at 22.2 V / raised bar: old 0.355 | applied (rotor + yoke in) | 1.008 / 0.962 | 1.041 / 0.993 | 1.075 / 1.009 | 1.104 / 1.036 | 1.137 / 1.066 | 1.134 / 1.064 |
| Swing at 25.2 V / raised bar: old 0.355 | applied (rotor + yoke in) | 1.154 / 1.108 | 1.193 / 1.145 | 1.232 / 1.165 | 1.266 / 1.198 | 1.304 / 1.233 | 1.301 / 1.230 |
| Swing at 22.2 V / raised bar, study 1.25 (rotor + yoke in) | 0.938 | 0.969 | 1.000 | 1.027 | 1.058 | 1.053 |
| Swing at 18.0 V / old toe-off bar (576 ... 505), applied (study method, no rotor) | 1.046 | 1.080 | 1.093 | 1.122 | 1.155 | 1.153 |
| **Swing-speed cost of the stiffer spring at 22.2 V, deg/s lost (applied vs 0.355)** | **35.7** | **35.7** | **47.7** | **47.7** | **47.7** | **47.7** |
| B29 release, supported postures only (Craig 12:30 AM PT): free two-leg net at 135 deg, stage 2 released, N.m = 7 N.m peak / net | 5.16 = 1.36x | 6.41 = 1.09x | 6.59 = 1.06x | 8.39 = 0.83x | 8.68 = 0.81x | 9.49 = 0.74x |
| Rotor + yoke + drum 1 share of the swing load at the raised bar, N.m | 0.229 | 0.230 | 0.220 | 0.226 | 0.215 | 0.225 |

**C. Spring requirements (for the fabricator; part TBD)**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stage 1: rate at the cord, N/mm (kept) | 0.20 | 0.20 | 0.20 | 0.20 | 0.20 | 0.20 |
| Stage 1: cord tension straight (0 deg), N (preload) | 85.4 | 63.2 | 90.0 | 67.3 | 79.6 | 63.4 |
| Stage 1: at the stance, N | 86.4 | 64.3 | 90.9 | 68.3 | 80.4 | 64.3 |
| Stage 1: at 135 deg (soft limit) / 140 deg (hard stop), N | 90.6 / 90.8 | 70.2 / 70.5 | 96.0 / 96.2 | 75.3 / 75.6 | 86.4 / 86.6 | 71.9 / 72.2 |
| Stage 1: travel 0 -> 140 deg, mm (spring must stretch at least this) | 26.9 | 36.1 | 30.9 | 41.2 | 34.9 | 43.7 |
| Stage 2: rate at the cord to keep 1.5x on the 7 N.m peak to 90 deg, N/mm (5 N preload) | none (no stage 2) | preload only | 0.6 | 8.4 | 13.6 | 10.7 |
| Stage 2: travel engagement -> 100 deg release, mm | - | 10.3 | 8.8 | 12.9 | 11.0 | 15.0 |
| Stage 2: working load at 100 deg, N | - | 5.0 | 10.4 | 113.6 | 154.1 | 164.6 |
| Cord: tension on the old basis, stage 1 at 140 deg + stage 2 at the 100 deg release point, N (superseded as the rating basis) | 90.8 | 75.5 | 106.6 | 189.2 | 240.8 | 236.8 |
| Stage 2: working load at 135 deg, latched (5 N + rate x travel from engagement), N | - | 5.0 | 15.0 | 200.1 | 272.8 | 281.0 |
| **Cord: tension at 135 deg with the keeper latched (stage 1 + stage 2), N** | **90.6** | **75.2** | **111.0** | **275.3** | **359.1** | **352.9** |
| **Cord, ferrule and crimp rating: 2x the 135 deg latched tension (SYSTEMS_SPEC 17.5, SAFETY 6.3), N** | **182** | **151** | **222** | **551** | **719** | **708** |

**D. Load checks (ESTIMATE; hand calculations)**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stops: femur-yoke overlap-free from / to, deg (sweep; soft 0 / 135, hard -5 / 140) | -4.5 / 139.5 | -4.5 / 139.5 | -4.5 / 139.5 | -4.5 / 139.5 | -4.5 / 139.5 | -4.5 / 139.5 |
| Stops: overlap 1 deg past the hard stop (-6 / 141 deg), cm3 (contact made) | 0.158 / 0.173 | 0.182 / 0.199 | 0.189 / 0.204 | 0.217 / 0.391 | 0.221 / 0.238 | 0.235 / 0.512 |
| Tube: load to cheek B (half of 3 x weight), N | 187 | 209 | 205 | 237 | 230 | 249 |
| Tube: lever from the hub end, mm | 13.8 | 12.0 | 11.0 | 12.4 | 11.3 | 12.7 |
| Tube: bending stress, MPa / margin to 234 MPa yield | 59.3 / 3.9x | 36.1 / 6.5x | 52.2 / 4.5x | 42.5 / 5.5x | 37.6 / 6.2x | 45.5 / 5.1x |
| Motor bearing radial share (half of 3 x weight), N / static rating C0 2760 N | 187 / 14.8x | 209 / 13.2x | 205 / 13.5x | 237 / 11.6x | 230 / 12.0x | 249 / 11.1x |

- Screw loads at the 7 N.m peak (all sizes): rotor 3 x M2.5 on the 27 PCD 172.8 N each in shear; rear 4 x M2.5 on the 47 PCD 74.5 N each; cup radial 3 x M2.5 at r 26.75 87.2 N each.

**E. Deep squat and the B29 second-spring release (follow-up A; ESTIMATE, static repo model)**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stage-2 engagement (dog picks up drum 2), deg | none (no stage 2) | 60 | 60 | 56 | 56 | 52 |
| Stage-2 rate re-solved at the applied stage 1, N/mm | - | preload only | 0.6 | 8.4 | 13.6 | 10.7 |
| Stage-2 torque at 90 (crouch), N.m | - | 0.07 | 0.11 | 1.50 | 1.72 | 2.35 |
| Stage-2 torque at 98 (release request), N.m | - | 0.07 | 0.13 | 1.83 | 2.11 | 2.82 |
| Stage-2 torque at 100 (ARMED cap), N.m | - | 0.07 | 0.13 | 1.91 | 2.20 | 2.94 |
| Stage-2 torque at 135 (deep crouch), N.m | - | 0.07 | 0.19 | 3.37 | 3.90 | 5.02 |
| two-leg, stage 2 engaged, 90 deg: motor net N.m = 7 N.m peak / net | 3.74 = 1.87x | 4.62 = 1.52x | 4.67 = 1.50x | 4.67 = 1.50x | 4.67 = 1.50x | 4.67 = 1.50x |
| two-leg, stage 2 engaged, 135 deg: motor net N.m = 7 N.m peak / net | 5.16 = 1.36x | 6.33 = 1.11x | 6.40 = 1.09x | 5.02 = 1.40x | 4.78 = 1.46x | 4.47 = 1.57x |
| two-leg, stage 2 released, 90 deg: motor net N.m = 7 N.m peak / net | 3.74 = 1.87x | 4.69 = 1.49x | 4.78 = 1.46x | 6.17 = 1.14x | 6.39 = 1.10x | 7.02 = 1.00x |
| two-leg, stage 2 released, 135 deg: motor net N.m = 7 N.m peak / net | 5.16 = 1.36x | 6.41 = 1.09x | 6.59 = 1.06x | 8.39 = 0.83x | 8.68 = 0.81x | 9.49 = 0.74x |
| one-leg, full weight, stage 2 engaged, 90 deg: motor net N.m = 7 N.m peak / net | 8.58 = 0.82x | 10.45 = 0.67x | 10.78 = 0.65x | 12.20 = 0.57x | 12.41 = 0.56x | 13.07 = 0.54x |
| one-leg, full weight, stage 2 engaged, 135 deg: motor net N.m = 7 N.m peak / net | 11.49 = 0.61x | 13.95 = 0.50x | 14.38 = 0.49x | 14.86 = 0.47x | 14.90 = 0.47x | 15.46 = 0.45x |
| one-leg, full weight, stage 2 released, 90 deg: motor net N.m = 7 N.m peak / net | 8.58 = 0.82x | 10.52 = 0.67x | 10.89 = 0.64x | 13.70 = 0.51x | 14.13 = 0.50x | 15.42 = 0.45x |
| one-leg, full weight, stage 2 released, 135 deg: motor net N.m = 7 N.m peak / net | 11.49 = 0.61x | 14.02 = 0.50x | 14.57 = 0.48x | 18.23 = 0.38x | 18.80 = 0.37x | 20.48 = 0.34x |
| Extra motor torque when stage 2 is released, 100 / 135 deg, N.m (= stage-2 torque) | - | 0.07 / 0.07 | 0.13 / 0.19 | 1.91 / 3.37 | 2.20 / 3.90 | 2.94 / 5.02 |
| Drum 1 x drum 2 rendered intersection, 0-140 deg: solid overlap (cm3) | - | 0 at every angle | 0 at every angle | 0 at every angle | 0 at every angle | 0 at every angle |

**G. Applied stage-1 springs (Craig 12:47 AM PT): per-size checks (ESTIMATE)**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stage-1 torque at the stance, N.m (applied) / previous 12:30 AM PT | **0.95** / 1.25 | **0.95** / 0.85 | **1.15** / 1.25 | **1.15** / 1.25 | **1.15** / 1.25 | **1.15** / 1.25 |
| Raised swing bar (Craig 12:10 AM PT), deg/s | 770 | 742 | 718 | 695 | 675 | 675 |
| Loaded swing speed at 22.2 V, deg/s = **% of the swing bar** | 740 = **96.2 %** | 737 = **99.3 %** | 724 = **100.9 %** | 720 = **103.6 %** | 720 = **106.6 %** | 718 = **106.4 %** |
| Loaded swing speed at 25.2 V (full) / 21.6 V / 18.0 V cut, % of the bar | 110.8 / 93.2 / 75.7 % | 114.5 / 96.3 / 78.1 % | 116.5 / 97.7 / 78.9 % | 119.8 / 100.3 / 80.9 % | 123.3 / 103.3 / 83.3 % | 123.0 / 103.0 / 83.0 % |
| Bus voltage at which the loaded knee reaches the bar, V | 23.0 | 22.3 | 22.0 | 21.5 | 21.0 | 21.1 |
| One-leg walking-stance net, N.m = **stance margin** (rated 2.5) | 1.97 = **1.27x** | 1.88 = **1.33x** | 1.82 = **1.38x** | 1.79 = **1.40x** | 1.77 = **1.41x** | 1.82 = **1.37x** |
| Two-leg stance net, N.m = rated / net | 0.49 = 5.1x | 0.45 = 5.6x | 0.32 = 7.9x | 0.30 = 8.2x | 0.30 = 8.4x | 0.32 = 7.8x |
| **Two-leg heat margin** (KNEE_THERMAL section 7: P = 1 W + 2.05 tau^2, ceiling 1.95 W) | 1.50 W = **23 %** | 1.41 W = **27 %** | 1.20 W = **38 %** | 1.19 W = **39 %** | 1.18 W = **39 %** | 1.21 W = **38 %** |
| One-leg hold heat, W (steady-state heat margin) | 8.99 (-361 %) | 8.25 (-323 %) | 7.76 (-298 %) | 7.55 (-287 %) | 7.46 (-283 %) | 7.81 (-301 %) |
| **One-leg hold time limit**: minutes from cold to the 41 C cap, 0.45 / 0.60 / 0.90 J/(g K) (ESTIMATE) | 7.0 / 9.4 / 14.1 | 7.8 / 10.4 / 15.5 | 8.3 / 11.1 / 16.7 | 8.6 / 11.5 / 17.2 | 8.7 / 11.6 / 17.5 | 8.3 / 11.0 / 16.5 |
| Drum radius / **drum diameter** (0.5 x bar depth), mm | 11.000 / **22.00** | 14.781 / **29.56** | 12.650 / **25.30** | 16.844 / **33.69** | 14.300 / **28.60** | 17.875 / **35.75** |
| Stage-2 engagement, deg (unchanged) | none | 60 | 60 | 56 | 56 | 52 |
| **Binding check**: femur x yoke overlap-free range, deg (stops at -5 / 140; rendered) | -4.5 to 139.5 | -4.5 to 139.5 | -4.5 to 139.5 | -4.5 to 139.5 | -4.5 to 139.5 | -4.5 to 139.5 |
| **Binding check**: drum 1 (dowel) x drum 2 overlap, 0-140 deg (rendered) | no stage 2 | none | none | none | none | none |

**F. In-between stage-1 springs (follow-up B study; the study compromise is applied since Craig 12:47 AM PT)**

Stance margin = 2.5 N.m rating / one-leg walking-stance net. Heat: `docs/thermal/KNEE_THERMAL.md` section 7 method (P = 1 W + 2.05 tau^2, central; ceiling = skin as drawn, B0, 41 C at 25 C ambient = 1.95 W). Heat margin = (ceiling - P) / ceiling, steady state.

| Size | Stage 1 (N.m) | Swing / raised bar at 22.2 V | One-leg stance net (N.m) = stance margin | Two-leg stance net (N.m): heat (W) = heat margin | One-leg hold heat (W) = heat margin | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| S | 0.85 | 96.9 % | 2.07 = 1.21x | 0.59: 1.72 = 12 % | 9.82 = -404 % |  |
| S | 0.95 | 96.2 % | 1.97 = 1.27x | 0.49: 1.50 = 23 % | 8.99 = -361 % | **applied**, study compromise |
| S | 1.05 | 95.4 % | 1.87 = 1.33x | 0.39: 1.32 = 32 % | 8.20 = -321 % |  |
| S | 1.15 | 94.6 % | 1.77 = 1.41x | 0.29: 1.18 = 40 % | 7.45 = -282 % |  |
| S | 1.25 | 93.8 % | 1.67 = 1.49x | 0.19: 1.08 = 45 % | 6.75 = -246 % |  |
| HD-S | 0.85 | 100.1 % | 1.98 = 1.26x | 0.55: 1.62 = 17 % | 9.04 = -364 % |  |
| HD-S | 0.95 | 99.3 % | 1.88 = 1.33x | 0.45: 1.41 = 27 % | 8.25 = -323 % | **applied**, study compromise |
| HD-S | 1.05 | 98.5 % | 1.78 = 1.40x | 0.35: 1.25 = 36 % | 7.50 = -285 % |  |
| HD-S | 1.15 | 97.7 % | 1.68 = 1.49x | 0.25: 1.13 = 42 % | 6.79 = -248 % |  |
| HD-S | 1.25 | 96.9 % | 1.58 = 1.58x | 0.15: 1.05 = 46 % | 6.12 = -214 % |  |
| M | 0.85 | 103.4 % | 2.12 = 1.18x | 0.62: 1.78 = 9 % | 10.18 = -422 % |  |
| M | 0.95 | 102.5 % | 2.02 = 1.24x | 0.52: 1.55 = 21 % | 9.34 = -379 % |  |
| M | 1.05 | 101.7 % | 1.92 = 1.30x | 0.42: 1.35 = 30 % | 8.53 = -338 % |  |
| M | 1.15 | 100.9 % | 1.82 = 1.38x | 0.32: 1.20 = 38 % | 7.76 = -298 % | **applied**, study compromise |
| M | 1.25 | 100.0 % | 1.72 = 1.46x | 0.22: 1.10 = 44 % | 7.04 = -261 % |  |
| HD-M | 0.85 | 106.2 % | 2.09 = 1.20x | 0.60: 1.75 = 10 % | 9.93 = -410 % |  |
| HD-M | 0.95 | 105.3 % | 1.99 = 1.26x | 0.50: 1.52 = 22 % | 9.10 = -367 % |  |
| HD-M | 1.05 | 104.4 % | 1.89 = 1.32x | 0.40: 1.33 = 32 % | 8.30 = -326 % |  |
| HD-M | 1.15 | 103.6 % | 1.79 = 1.40x | 0.30: 1.19 = 39 % | 7.55 = -287 % | **applied**, study compromise |
| HD-M | 1.25 | 102.7 % | 1.69 = 1.48x | 0.20: 1.09 = 44 % | 6.84 = -251 % |  |
| L | 0.85 | 109.3 % | 2.07 = 1.20x | 0.60: 1.73 = 11 % | 9.83 = -404 % |  |
| L | 0.95 | 108.4 % | 1.97 = 1.27x | 0.50: 1.51 = 23 % | 8.99 = -361 % |  |
| L | 1.05 | 107.5 % | 1.87 = 1.33x | 0.40: 1.32 = 32 % | 8.21 = -321 % |  |
| L | 1.15 | 106.6 % | 1.77 = 1.41x | 0.30: 1.18 = 39 % | 7.46 = -283 % | **applied**, study compromise |
| L | 1.25 | 105.8 % | 1.67 = 1.49x | 0.20: 1.08 = 45 % | 6.75 = -246 % |  |
| HD | 0.85 | 109.0 % | 2.12 = 1.18x | 0.62: 1.79 = 8 % | 10.24 = -425 % |  |
| HD | 0.95 | 108.1 % | 2.02 = 1.24x | 0.52: 1.56 = 20 % | 9.39 = -382 % |  |
| HD | 1.05 | 107.2 % | 1.92 = 1.30x | 0.42: 1.37 = 30 % | 8.58 = -340 % |  |
| HD | 1.15 | 106.4 % | 1.82 = 1.37x | 0.32: 1.21 = 38 % | 7.81 = -301 % | **applied**, study compromise |
| HD | 1.25 | 105.3 % | 1.72 = 1.45x | 0.22: 1.10 = 44 % | 7.08 = -263 % |  |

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
  (since the 12:47 AM PT stage 1: HD-S preload only, M 0.6 N/mm, HD-M 8.4, L 13.6, HD 10.7 N/mm). The physical spring, cord and ferrule are to source.
- **Spring class:** the applied stage-1 springs (Craig 12:47 AM PT: 0.95 N·m at S and HD-S, 1.15 N·m at M, HD-M, L and HD) are **low-rate (0.2 N/mm), high-preload extension springs**, and are **probably custom**: the cord preload (straight knee, table C) is 85.4 N at S and 63.2 N at HD-S, while the added stretch over the 26.9 / 36.1 mm travel is only about 5–7 N. No catalog was checked and no part is picked here; CubeMars makes the motor, not the spring.
- **Cord, ferrule and crimp:** rate them for at least **2× the tension at 135° with the keeper latched** (SYSTEMS_SPEC 17.5, SAFETY 6.3): **S 182, HD-S 151, M 222, HD-M 551, L 719, HD 708 N** (table C). ~~Rate it for 2× the highest tension in table C~~ (the old basis, stage 1 at 140° + stage 2 at the 100° release point, is superseded: every lowering ends at 135° with the keeper latched).
- **Motor:** get the CubeMars STEP model and confirm the plug clocking, the extra holes and the central bore before cutting the
  cup window and the floor plate; the CAD places the 14 mm plug window front-proximal (225° about the axis in the knee frame), which assumes the plug can be clocked there when the motor is fitted.
- **Floor plate:** 6061, 5 mm, 4 counterbored Ø2.7 holes on Ø47, 3 radial M2.5 taps, the tube bore and the wire hole.
- **Cheek B on the tube:** printed running fit +0.15 mm (the repo rule); a flanged bushing is an option if the bench shows wear.
- **Screws:** M2.5 grade and length for the rotor (172.8 N each in shear at the peak), the rear face and the cup (table D).
- **Stops:** elastomer pads at the −5° and 140° faces are optional (bench B33–B36 in `docs/BENCH_PROCEDURES.md`).

## 6. Closed: Craig's decisions

**12:47 AM PT, 2026-12-10 (current):** stage 1 = **0.95 / 0.95 / 1.15 / 1.15 / 1.15 / 1.15 N·m** (S / HD-S / M / HD-M / L / HD),
the in-between values of the follow-up B study. Table G has the per-size checks.

About 12:30 AM PT, 2026-12-10 (spring values superseded by 12:47 AM PT):

1. S stage 1: 1.25 N·m, accepting 0.938 of the raised bar at 22.2 V; one-leg stance 1.49×.
2. HD-S stage 1: 0.85 N·m, meets the bar.
3. B29 release: **only in supported postures** (still in force).

### Swing speed above and below 100 % of the bar (table G)

- **M, HD-M, L, HD (100.9 / 103.6 / 106.6 / 106.4 % at 22.2 V):** over 100 % means the loaded knee, with the spring, the reflected
  rotor, the yoke and drum 1, reaches the raised swing bar **on the motor alone**. No extra help is needed; the margin is
  **+0.9 / +3.6 / +6.6 / +6.4 %** (about +6 / +25 / +45 / +43 °/s over the bar).
- **S 96.2 %, HD-S 99.3 % (at 22.2 V):** under 100 %. The motor alone reaches **740 of 770 °/s at S (30 °/s short)** and
  **737 of 742 °/s at HD-S (5 °/s short)**. Nothing else drives the knee in swing, so the shortfall is a swing-speed gap, not a
  torque limit: the swing load is well under the 2.5 N·m rating. S reaches the bar at about **23.0 V** and HD-S at about
  **22.3 V** (linear model, ESTIMATE), i.e. with a fuller 6S pack. At the 18.0 V cut all six are at 75.7–83.3 %.
- This is the trade Craig chose at 12:47 AM PT: more stance and two-leg heat margin at S and HD-S for a small swing shortfall.

### Binding check (table G)

Rendered with openscad 2021.01 after the spring change (the springs are not drawn in the CAD, so the geometry is unchanged):
the femur ∩ yoke intersection is empty from −4.5° to 139.5° at all six sizes and has contact only past the −5° / 140° hard
stops; drum 1 (dowel) ∩ drum 2 has no solid overlap from 0 to 140° at HD-S, M, HD-M, L and HD. **No size binds.**

## 7. Open items

- The sim (`sim/unit1_sim.py`, `sim/mujoco/build_model.py`) still models the XH540 knee, the 0.4 × bar-depth drum and the old
  pocket mass boxes; `cad/femur_knee.scad` keeps those parameters for it until the sim job switches.
- The BOM and mass budget still carry the XH540 knee and the old femur volume (`sim/variants.py` femur_cm3); table A gives
  the replacements (femur, plate, tube, yoke, drums, thigh and shank CoM) for the mass job.
- Joint stops (`sim/joint_stops.py`): the XH540 knee body that stood proud of the femur's back face is gone; the knee block's
  medial extent and the knee width (table A) are the new inputs for the hip-pitch and hip-yaw checks.
- Motor STEP details (section 1) and a bench check of the swing speed and droop (the vendor speed graph was not read).

## 8. Deep squat and the B29 second-spring release (follow-up A, Craig by voice, 2026-12-10 ~12:32 AM PT)

Checked against `cad/ak45_knee_lib.scad` (drums, dowel, lugs), `cad/knee_assist.scad` (keeper and gate) and `sim/ak45_knee.py`
(table E). Estimates from the static repo model.

- **Where stage 2 engages:** the dowel on drum 1 (turns with the shank) meets the drive lug on drum 2 (free on the hub) at
  **60° HD-S and M, 56° L and HD-M, 52° HD**. S has no stage 2 and no release. Below that angle stage 2 adds nothing.
- **How it is released:** not by a knee angle. The B29 keeper is a commanded cord keeper at the spring end
  (`docs/mechanical/GAIT_GAP_PROPOSAL.md` section 15): the gate lets the stage-2 cord ferrule pass, the spring returns to its stop and
  drum 2 turns free, dragged by the dowel. The firmware (SYSTEMS_SPEC 16.7a) asks for the release at both knees at 98°, and
  ARMED limits commanded flexion to 100° outside supported postures. Craig (about 12:30 AM PT): **supported postures only**.
- **Supported deep squat with the release open:** stage 2 is out from 98° on, so it neither resists nor helps past 98°. Only
  stage 1 stays (about 1.3 N·m at 135°). The crouch at 90° is below the release request, so stage 2 is still engaged there and
  helps. A supported posture carries part of the weight on the shin or seat, so the free two-leg numbers in table E are an
  upper bound on the knee load.
- **Does it bind:** no. The rendered intersection of drum 1 (with its dowel) and drum 2 has no solid overlap at any angle from
  0 to 140° at HD-S, M, HD-M, L and HD (facet count of the exported intersection is the empty-shell artefact). The dowel keeps
  pushing the lug and the lug never passes it, so drum 2 stays coupled and nothing needs re-timing; the rest lug and its plate
  pin are on the other face of drum 2. **No change to the release geometry or the engagement angles.**
- **Unsupported, stage 2 stays engaged:** two-leg, the motor holds 3.44–4.67 N·m at 90° and 4.59–6.42 N·m at 135°, within the
  7 N·m peak (1.09–2.04×). Releasing stage 2 costs the motor the stage-2 torque: 0.06–2.82 N·m at 100° and 0.06–4.81 N·m at
  135°. With stage 2 released, a free two-leg squat at 135° needs 8.29 / 8.58 / 9.39 N·m at HD-M / L / HD, over the peak, which
  is why the release is for supported postures only. A one-leg deep squat with the full weight is over the peak at every size
  (8.3–15.6 N·m at 90–135°), engaged or not.

## 9. In-between stage-1 springs (follow-up B study; applied by Craig at 12:47 AM PT)

Table F sweeps the stage-1 torque at the stance over 0.85 / 0.95 / 1.05 / 1.15 / 1.25 N·m at all six sizes.

- **Speed:** swing speed over Craig's raised bar at 22.2 V, with the reflected rotor, yoke and drum 1 (`swing_load`).
- **Stance margin:** 2.5 N·m rating / one-leg walking-stance net.
- **Heat:** the `docs/thermal/KNEE_THERMAL.md` section 7 method, P = 1 W + 2.05 τ² (central), ceiling 1.95 W (skin as drawn, 41 °C at
  25 °C ambient). Heat margin = (ceiling − P) / ceiling.
  - **Two-leg** standing hold: the margin is 8–46 % across the sweep.
  - **One-leg** hold: 6.1–10.2 W, so the steady-state margin is **−214 % to −425 %** at every size and every spring.
    `docs/thermal/KNEE_THERMAL.md` table E turns this into a time limit (minutes to the cap), not a steady margin. No spring in the
    sweep gives a positive one-leg steady heat margin.
- **Study compromise** (closest to 100 % of the bar among the springs with a two-leg heat margin of 20–40 %): S 0.95 N·m
  (96.2 %, 23 %), HD-S 0.95 (99.3 %, 27 %), M 1.15 (100.9 %, 38 %), HD-M 1.15 (103.6 %, 39 %), L 1.15 (106.6 %, 39 %), HD 1.15
  (106.4 %, 38 %). Craig applied these study compromises at 12:47 AM PT (S 0.95, HD-S 0.95, others 1.15), replacing S 1.25, HD-S 0.85, others 1.25.
- **Spring class:** every point in the sweep is the same geometry class, a low-rate extension spring (0.2 N/mm) with a high
  preload. S at 0.85–1.25 N·m needs about 76–113 N of cord preload on the 11.0 mm drum and 26.9 mm of travel; HD-S needs
  57–84 N and 36.1 mm. That combination (preload well above the rate × travel) is usually a **custom** extension spring or a
  catalog spring used with a long initial stretch; no catalog was checked. **For the fabricator:** source to table C (rate,
  preload, travel, cord rating); no vendor part is picked here.

## 10. Toe-spring mounts and the yoke past the ankle plane (steering from the toe-spring job, 2026-12-10 3:30 AM PT; Jade's calls for Craig's review)

Requests from `docs/mechanical/TOE_TENDON_REDESIGN.md` section 12, done in `cad/ak45_knee_lib.scad` (all six sizes, every part, render clean with `--hardwarnings`; `test/mechanical/test_knee_cheek_cap.py` probes S, L, HD).

1. **Cheek A cap and M3 stud (the "boss").** A Ø12.0 × 1.0 mm **flush pocket** in cheek A's medial face on the knee axis, over the Ø8 rotor-centre clearance hole, takes a Ø11.8 × 1.0 mm cap washer (`part="cap"`: cap plus an Ø3 stud standing **2.5 mm proud** of the face, 0.5 mm more than the post's 2.0 mm M3 tap hole). Why flush and not a raised boss: the toe job measures its post length (4.0 mm, **2.75 mm at S**) from the cheek face, so a raised boss would add to the standoff and bring back the S skin collision (TOE_TENDON_REDESIGN.md 12.8). Cheek A keeps at least 2.5 mm behind the pocket (assert; S cheek is 4.0 mm). Cap and stud are bought or machined parts, **for the fabricator** (material, how the stud is fixed in the cap, thread locker): no BOM row is added, unpriced. The cap closes the Ø8 rotor-centre hole on the medial side: if the fabricator needs that hole for the rotor bore or the encoder, the stud has to move to a side bracket (open).
2. **Femur anchor face.** Two Ø2.5 pilot holes for the thigh anchor's 2 × M3 (`thigh_anchor`: plate 5 mm below the hip end, holes 15 mm along it, z = ±4.5 mm) through the bar's medial wall at **20 mm from the hip end**. The wall is 3.4 × s × k thick (3.4 mm at S, 3.9 M, 5.1 HD-S, ...): about 6 pitches of M3 thread at S, so self-tapping or a nut in the cable bay is the fabricator's choice. At S, HD-S and M the holes open into the cable bay (it starts at 15 × s mm); at HD-M, L, HD (bay starts at 18.4-19.5 mm) they are blind in solid. The anchor plate's flat face is the existing flat medial face of the bar (fx0 in `sim/toe_thigh_mount.py`).
3. **Hip-end clearance (5 mm assumed).** The hip block is not drawn and not this job's. The anchor plate starts 5 mm below the femur's hip end, so the clearance to whatever sits at the hip end is whatever the hip block leaves there: **unverified**; it is listed in the toe doc's open items. When the hip block exists, the check is the anchor plate (3 mm × 20 × 16) and the spring's upper end (OD 12.4 mm at S) against the hip block's lower face.
4. **Yoke past the ankle interface plane: real; M and HD-M yokes could be trimmed, S and HD-S cannot, so none is changed.** The yoke's distal end is `yjoin = rout + 10 s` below the knee axis (S 47.15, HD-S 50.43, M 50.06, HD-M 53.60, L 52.97, HD 55.18 mm); the ankle's shank interface plane is the shank left of `docs/mechanical/ANKLE_JOINT.md` section 2 below the axis (S 32.22, HD-S 34.58, M 48.23, HD-M 49.76, L 64.77, HD 57.62 mm). Past the plane: **S 14.93, HD-S 15.85, M 1.83, HD-M 3.84 mm**; L and HD are 11.8 and 2.4 mm clear. The shortest yoke that still has its stop bridge is `rout` (the bridge ring radius, set by the knee block radius): that is **4.93 mm (S) and 5.10 mm (HD-S) past the plane**, so no yoke change fixes S or HD-S (a yoke trimmed to `rout` also loses the 8 s tibia-joint crossbar, whose window is 2.0-2.5 mm). Only M (1.83 mm) and HD-M (3.84 mm) could be trimmed, and that moves `yoke_dist` in `sim/toe_thigh_mount.py` and `yjoin` in `sim/joint_stops.py` (generated firmware tables), so it was **not done on a 2-4 mm gain while S and HD-S stay unsolved**. **Needs Craig's OK / the ankle and knee jobs:** the S and HD-S knee block ring (radius 37.15 / 39.68 mm) is larger than the 32.22 / 34.58 mm the ankle drawing leaves for the shank. The levers are the ankle (a lower interface plane means a shorter stack under the fork plate, or a fork plate that straddles the yoke) or the knee-to-ankle distance (approved link lengths: not touched). No tibia is drawn, so nothing physical is lost yet; the yoke tail and the fork plate overlap in the drawn assembly.
