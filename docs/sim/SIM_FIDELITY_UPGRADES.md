# SIM_FIDELITY_UPGRADES.md — sim fidelity upgrades 1–8 (branch sim-fidelity-2026-12-11)

Written 2026-12-11 (PT) by Jade for Craig's request on the voice call at about 5:20 PM PT: implement the eight ranked sim fidelity upgrades in order, re-tune on practice sets only, and do not push to main without Craig's go. **Everything here was on the branch sim-fidelity-2026-12-11 (branch deleted 2026-12-11; content on main).** All numbers are MuJoCo sim ESTIMATES unless a source is given.

Code: `sim/mujoco/fidelity.py` (upgrades 1–7 and the practice runner), `sim/mujoco/hil.py` (upgrade 8), tests in `test/sim/test_sim_fidelity.py`, results in `sim/mujoco/results/sim_fidelity_practice.json`. The upgrades are **opt-in**: `sim/mujoco/build_model.py`, `sim/mujoco/harness.py` and the pass-8 walks of record are unchanged. A built model gets upgrades 1, 2, 4 and 7 through `fidelity.convert()`, and a robot gets 3 and 4 through `fidelity.install()`.

## Summary

| # | Upgrade | Status | What changed |
| :--- | :--- | :--- | :--- |
| 1 | Realistic friction | Done | Per-surface static friction from the UF EML2322L table replaces 1.0 on every geom: silicone soles, toes and kneel pad 0.85 on concrete and 0.95 on wood; shins, forearms and other skin-over-shell surfaces 0.60 / 0.70. Configurable per surface and per floor. |
| 2 | Kneel pad and soft contact | Done; walks do not hold up with the pad on | A silicone kneel pad over the two front RSU bays at all six sizes (S and HD-S added, approved 5:50 PM PT); the whole front stack is raised (sections 2b, 2c). Soft contact (solref / solimp from the skin modulus and thickness) on shins, forearms and the pad. |
| 2b | Lower-bay raise (6:14 PM PT) | Superseded by 2c | The lower bay alone could rise 6.5-11.5 mm (bay gap 2 mm); the clearance asks for much more. Retired. |
| 2c | Front-stack raise (7:20 PM PT) | Done in sim; **+40 mm does not clear** | Both bays up the shank. +40 mm: pad-on walks 8/180, pad-floor contact in 172 of 180 runs, S and HD-S lower bay hits the thigh. Clearing raise S 94, HD-S 94, M 132, HD-M 64, L 56, HD 56 mm: 49/180 pad-on (51/180 pad-off), no floor contact in the walks that hold up; the stack gets 113-193 mm above the knee axis (picks 1-2). |
| 2d | Craig's 7:55 PM PT picks (stack as drawn at S, HD-S, M; raise HD-M 64, L 56, HD 56; swing-knee cap; shank spacing > 80 mm) | Done in sim; **no gait found, 0/180** | Cap, width floor, lateral guard and a leg-overlap check (bay to other leg, shank spacing) are built; a 468-walk practice-only search fell every time. The 80 mm spacing rule alone makes the pad-off walks fall at S, M and HD-M (3/3 to 0/3); with the pad on the as-drawn stack falls at S and M before any rule is added (picks 5-7). |
| 3 | Motor model | Done, wired to JAD-101 | Torque at speed from JAD-101's published curves (`sim/torque_budget_realistic.py`), efficiency, continuous rating and winding temperature with derating, hip rotor inertia as armature. |
| 3b | Controller caps and capped re-tune | Done, practice only | The controller now sees hip pitch 2.75 N·m and hip roll 8.33 N·m. Pass-8 picks 3/180; wide re-tune 51/180 (S 28, HD-S 1, M 14, HD-M 8, L 0, HD 0 of 30). |
| 4 | Backlash and joint friction | Done | Datasheet backlash plus Coulomb frictionloss and viscous loss on knees and hips, and on the RSU ankle when the model has it. |
| 5 | Randomized physics | Done, practice only | Friction, mass, motor strength, command latency and pad stiffness. A guard refuses every held-out set by name and by content. |
| 6 | Hand tendon stretch and sheath friction | **Gated, inactive** | Parameter block and capstan / stretch functions only. No hand sim exists, so nothing runs. |
| 7 | Pad stiffness and damping | Done (literature), measurement slots open | Dragon Skin 10 modulus from Shore 10A. The damping ratio stays 1.0 because no loss factor is published. The fabricator's measured values plug in. |
| 8 | Hardware-in-the-loop | **Scaffold only** | Sim / real switch, driver frame builders for the AK45-10, the Dynamixels and the DM-J6248P. No hardware call can run by accident. |

**Headline (practice sets only):** with upgrades 1–4 and 7 on, and JAD-101's realistic motor curves, practice passes drop from **147/180** to **75/180**. With the same upgrades but the old straight-line motor ratings they are 138/180. So the motor curves cause most of the drop, chiefly the MX-64AT hip pitch: its performance graph tops out at 2.75 N·m at 11.5 V, against the 5.72 N·m stall rating the controller still reads. HD-M and L lose every level walk. The kneel pad as placed touches the floor in every walk at M through HD, and the raise of the lower bay cannot clear it (section 2b). Once the controller is given the real torque caps the pass-8 picks fall to 3/180 and the wide capped re-tune reaches 51/180 (section "Controller caps").

## 1. Friction

- **Values:** from the UF EML2322L "Friction Coefficient Summary Table" (static, dry; https://web.mae.ufl.edu/designlab/Class%20Projects/Background%20Information/Friction%20coefficients.htm): soft rubber on dry concrete 0.85 and on dry wood 0.95; hard rubber 0.6 and 0.7.
- **Surface dependence:** L. Jakobsen (2023), *Elastomer Friction – Fundamental and Footwear Research*, PhD thesis, DTU Construct (https://backend.orbit.dtu.dk/ws/portalfiles/portal/331584111/PhD_Thesis_Lasse_Jakobsen.pdf). It finds outsole friction "much affected by the counter surface, contaminants and sliding velocity". That is why the value is a per-surface, per-floor setting (`FRICTION_TABLE`, `friction_for(surface, floor, overrides)`) and why upgrade 5 randomizes it. No number is taken from the thesis.
- **Surface classes (ESTIMATE, Jade's call for Craig's review):** silicone soles, toes and the kneel pad are soft rubber. Shins, forearms and every other shell are the hard-rubber row: skin over a printed shell, and the lower value is the conservative choice for slips in get-ups.
- **How it is applied:** MuJoCo combines two geoms' friction with max(). The floor geom is set to 0.30, below every robot value, so each contact uses the robot surface's value. The existing floor-friction runs (the ×mu perturbations and FLOOR_TUNE's "absolute" mu 0.45 and 0.35) scale every geom. With the upgrade on, they act as slipperiness factors on top of the table value: 0.85 × 0.45 = 0.38 on the sole. This makes them harder than before (Jade's call for Craig's review).

## 2. Kneel pad and soft contact

- **Kneel pad (Craig 4:21 PM PT, pick A, option 1):** at M, HD-M, L and HD, one box per bay over the front face of both DM-J6248P bays. The bay centres come from `rsu_ankle.chains` with the 4 mm cranks. The pad is 10 mm thick, 68.5 mm wide (bay half length 34.25 mm) and 80 mm tall (motor OD 76 mm plus 2 mm overhang). **The thickness and overhang are ESTIMATES: the pad is not sized in any spec.** Its mass is Dragon Skin 10 at 1.07 g/cm³, 58.6 g per pad and four pads per robot. Friction 0.85; solref 0.0168 s at M (K = E·A/t = 226 kN/m); solimp width 6 mm (60 % of the thickness).
- **Floor clearance (finding):** standing at the pass-8 stance, the lower-bay pad's lowest point is **21.4 mm (M), 30.8 mm (HD-M), 31.0 mm (L) and 33.8 mm (HD)** above the floor. It sits about 100 mm ahead of the toes. In the walks it touched the floor in every one of the 72 pad-on walks at M through HD (36 with each motor model) runs, and none of those runs passed (table in the results section). The bare lower bay sits about 2 mm higher than the pad's lowest point. The RSU sim (`docs/sim/PARALLEL_ANKLE_SIM.md`) models the bays as mass only, not as colliders, so the same contact risk exists without the pad. The walking comparison below therefore uses the model set **without** the pad (`MODEL_CFGS["nopad"]`), and the pad set is reported separately.
- **Soft contact on shins and forearms (ESTIMATE):** skin thickness by class (`sim/variants.py`: Standard 3.4 mm at S / M / L, Heavy 5 mm at HD-*), E = 0.41 MPa (section 7), a 30 mm contact patch along the segment (ESTIMATE), K = E·A/t mapped to solref = 8 / √K s (the soles' calibrated `pad_alpha`, `walk_mode_model.EST`). That gives 0.0222 s at M, against the 0.02 s default. The solimp width is 60 % of the skin thickness, so contact bottoms out on the shell. The sole pads keep the solref of `walk_mode_model.hybrid_foot`.

## 2b. Lower-bay raise (Craig 6:14 PM PT, pick 1; Jade's call; superseded by 2c)

**Pick as given:** raise the lower bay at M, HD-M, L and HD so the kneel pad clears the floor in walking, choosing the amount from the swing-phase floor clearance in sim. The same raise was applied at S and HD-S, where the pad is now on too (approved 5:50 PM PT with the get-up picks). **Result: the raise cannot do the job.** The amount the swing-phase clearance asks for (about 28-40 mm) is three to five times what the front stack can take before the two bays run into each other (6.5-11.5 mm). So the raise below is the most the geometry allows (a call for your review), and the pad still touches the floor in every walk with the controller's real caps (section "Controller caps").

**Swing-phase clearance (sim ESTIMATE).** Walks of the practice sets at the pass-8 picks with JAD-101's motor (controller not yet given the caps), with a massless "virtual" pad so the pad's own weight does not change the gait. Lowest pad point over the swing phase, in mm relative to the floor (negative means below the floor surface, i.e. contact). The lower-bay pad is index 1, the other pad index 0.

| Size | Lower-bay pad, swing min, walks that held up (mm) | same, walks that fell (mm) | Other pad, swing min, held up (mm) | Other pad, fell (mm) | Raise the clearance asks for (mm) | Raise the geometry allows (mm) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| S | -24.9 | n/a | -48.0 | n/a | 30 | 11.8 |
| HD-S | -22.8 | -24.4 | -53.9 | -52.8 | 28 | 10.4 |
| M | -32.9 | -31.9 | -28.3 | -34.2 | 38 | 7.0 |
| HD-M | -22.7 | -36.1 | -2.0 | -20.4 | 28 | 6.9 |
| L | n/a | -58.1 | n/a | -24.6 | no held-up walk | 10.1 |
| HD | -29.6 | -43.7 | 28.9 | 12.4 | 35 | 9.7 |

"Asks for" = the worst held-up swing penetration plus a 5 mm margin (the margin is an ESTIMATE). L has no held-up walk at all (every one fell), so only the fell-run bound (-58.1 mm) exists. Standing, the lower pad is 21-34 mm off the floor (section 2), so it is the gait (ankle and shank pitching forward in swing), not the stance, that puts it in contact. The other pad is below the floor at S, HD-S and M as well (-28 to -54 mm), which raising the lower bay does not touch.

**What the raise is limited by.** Both bays are 76 mm OD, centred at y = 0, one upper and one lower at staggered x and z (RSU front stack, cranks on opposite sides). Raising the lower bay closes the gap to the upper bay in the x-z plane; at about 15-20 mm they overlap (S: gap 8.4 mm at 0 raise, 0.5 mm at 15, -1.7 mm at 20). I raised each size until a 2 mm bay gap is left (the feasible maximum in the last column above) and rounded down to 0.5 mm.

| Size | Raise used (mm) | Feasible max (mm) | Bay gap (mm) | Rod length, longest (mm) | Worst-pose pitch (N·m) | Worst-pose roll (N·m) | Whole-robot CoM z shift (mm) | Lower-bay mass, pair (g) | Robot mass (kg) |
| :--- | ---: | ---: | :--- | :--- | :--- | :--- | ---: | ---: | ---: |
| S | 11.5 | 11.8 | 8.4 → 2.1 | 78.7 → 89.8 | 41.0 → 41.2 | 27.2 → 27.9 | 1.29 | 742 | 13.23 |
| HD-S | 10.0 | 10.4 | 8.0 → 2.2 | 84.2 → 94.0 | 45.0 → 45.2 | 29.1 → 29.7 | 1.01 | 744 | 14.76 |
| M | 7.0 | 7.0 | 8.1 → 2.0 | 72.2 → 79.0 | 51.7 → 52.0 | 29.5 → 30.1 | 0.72 | 743 | 14.39 |
| HD-M | 6.5 | 6.9 | 8.3 → 2.3 | 75.8 → 82.2 | 57.2 → 57.4 | 31.2 → 31.8 | 0.59 | 744 | 16.51 |
| L | 10.0 | 10.1 | 11.9 → 2.1 | 73.6 → 83.4 | 56.3 → 57.8 | 39.3 → 40.4 | 0.93 | 744 | 15.94 |
| HD | 9.5 | 9.7 | 11.5 → 2.2 | 75.6 → 84.9 | 57.1 → 58.5 | 38.3 → 39.2 | 0.82 | 745 | 17.23 |

**Knock-on effects (all ESTIMATES from the sim's geometry).** (1) *Bay volume:* each bay is unchanged at 76 mm OD x 68.5 mm (311 cm³), but the front stack grows taller by the raise (6.5-11.5 mm) and the clear space between the bays drops from 8-12 mm to about 2 mm, so there is no room left for wiring or a crank guard between them. (2) *Rod length:* the ankle rod has to lengthen by about 6-11 mm (e.g. 78.7 to 89.8 mm at S); with the old rod length the inverse kinematics fails beyond about 20 mm. (3) *Worst-pose torque:* pitch and roll torques at the ankle change by less than 1 N·m (e.g. S roll 27.2 to 27.9). (4) *CoM:* the raise moves the lower bays up, 0.6-1.3 mm of whole-robot CoM height (pair of 744 g bays, 13-17 kg robots), too small to matter for the gait.

**Jade's call.** I kept the raise at the geometric maximum (the table's feasible column) because any smaller number buys nothing: even the full raise leaves the pad 15-30 mm short. I did not touch the upper bay. The pick that follows (pick 1 below) is the real design question.

## 2c. Front-stack raise (Craig 7:20 PM PT, kneel pad option 1; supersedes the 6:14 PM PT lower-bay raise)

**Pick:** move the whole front ankle stack (both bays) up the shank by about 40 mm and test it in sim. Code: `sim/mujoco/stack_raise.py` (geometry, the repo's own keep-out maths) and `sim/mujoco/stack_raise_sim.py` (virtual-pad clearance and pad-on walks); `sim/mujoco/rsu_ankle.py` and `bom/rsu_shank_frame.py` are untouched. The lug on the foot and the knee-to-ankle length are unchanged (checked: knee axis above U is 106.5 / 115.6 / 124.1 / 133.2 / 142.3 / 142.3 mm at S / HD-S / M / HD-M / L / HD at every raise), so the rod gets longer by the raise. The lower-bay-only raise of 2b is retired (`RAISE_LOWER_MM` = 0). **The sim ankle is still the serial pitch-geared one:** the bays enter the walks as the kneel pad boxes (geometry and 58.6 g each) and as non-colliding virtual cylinders for distance checks; bay mass, rod length, torque and CoM below are analytic. All numbers are sim or geometry ESTIMATES, practice sets only.

**Result in one line: 40 mm does not clear the pads.** With the stack +40 mm the lower pad is still 3-16 mm below the floor in the walks that held up and the other pad 25-27 mm below at S and M (0.7 mm above at HD-M, 57 mm above at HD), pad-on walks pass **8/180**, and 172 of 180 runs have a pad-floor contact. The raise that does clear both pads with a 5 mm margin is 56-132 mm per size (table 1). At those amounts the walks that hold up have **no** pad-floor contact, the repo's keep-outs hold, and pad-on walks pass **49/180** against 51/180 pad-off, but the stack gets very tall (table 2) and the real cost is in the picks below.

**Why the raise is so inefficient.** The capped gaits fold the knee to 87-122° in swing (`kflex` in the results), which turns the front of the shank, and the stack with it, toward the floor. Moving the stack "up the shank" then moves it mostly backward, so each mm of raise buys only about 0.5-0.65 mm of floor clearance (slope in `sim/mujoco/results/stack_raise_clearance.json`). An earlier 28-40 mm estimate (section 2b) came from the uncapped pass-8 gaits and also assumed 1 mm per mm.

**Table 1: lowest pad point over the walks that held up (mm; negative = below the floor), virtual massless pads, wide re-tuned capped picks.** Lower-bay pad, then the other pad. "Needs" = the raise that gives 5 mm (the margin is an ESTIMATE). * = extrapolated past the 90 mm measured. HD-S and L have no walk that holds up (0/30 under the real caps), so their raise is taken from the nearest geometry (S, HD: same bay positions to within 8 mm).

| Size | Lower pad at 0 | at +40 | at the clearing raise | Needs (mm) | Other pad at 0 | at +40 | at the clearing raise | Needs (mm) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | -30.1 | -4.6 | 29.0* | 55 | -51.4 | -27.4 | 5.1* | 94* |
| HD-S | no walk held up (0/30), raise taken from S | | | | | | |
| M | -35.7 | -15.7 | 18.1* | 95* | -39.0 | -25.3 | 4.9* | 132* |
| HD-M | -30.9 | -7.5 | 5.2 | 64 | -16.5 | 0.7 | 11.0 | 50 |
| L | no walk held up (0/30), raise taken from HD | | | | | | |
| HD | -29.2 | -3.3 | 5.7 | 55 | 35.3 | 56.9 | 65.5 | 0 |

Clearing raise used (Jade's call for Craig's review, the larger of the two pads, rounded up to an even mm): **S 94, HD-S 94, M 132, HD-M 64, L 56, HD 56 mm**. The bay itself bottoms out about 2 mm above the pad's lowest point, so a 5 mm pad margin leaves the bare bay clear too.

**Table 2: what the clearing raise does to the stack (ESTIMATES; rsu_ankle.py and bom/rsu_shank_frame.py maths with the raised chains).** Both bays move together, so the 8-12 mm gap between them is as drawn. Pitch / roll are the worst-pose ankle torque with both motors at peak (as drawn → raised); the linkage still reaches 121 of 121 poses and the transmission angle stays inside 30-150°. K1 knee yoke, K3 foot and ground, K4 U cross and K2 thigh through the approved 0-135° knee range all hold. CoM is the whole-robot centre-of-mass rise from the bays, cranks, rods and rod ends (bays only / with the four 58.6 g pads).

| Size | Raise (mm) | Upper rod (mm) | Lower rod (mm) | Pitch (N·m) | Roll (N·m) | Poses reached | Transmission angle (°) | Bay gap (mm) | K2 flexion (°) | K1, K3, K4 | CoM rise (mm) | Rod mass added per ankle (g) | Upper bay top above the knee axis (mm) |
| :--- | ---: | :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- | :--- | ---: | ---: |
| S | 94 | 127.6 → 220.9 | 78.7 → 171.2 | 41.0 → 43.8 | 27.2 → 29.3 | 121/121 | 73.0-101.9 | 8.4 | 135 | yes | 21.7 / 23.4 | 34 | 155 |
| HD-S | 94 | 135.3 → 228.8 | 84.2 → 177.0 | 45.0 → 47.9 | 29.1 → 31.0 | 121/121 | 71.9-102.7 | 8.0 | 135 | yes | 19.5 / 21.0 | 33 | 153 |
| M | 132 | 145.1 → 276.6 | 72.2 → 202.8 | 51.7 → 56.2 | 29.5 → 33.3 | 121/121 | 71.6-103.1 | 8.1 | 135 | yes | 28.3 / 30.5 | 55 | 193 |
| HD-M | 64 | 152.9 → 216.6 | 75.8 → 139.0 | 57.2 → 60.3 | 31.2 → 34.2 | 121/121 | 69.4-102.3 | 8.3 | 135 | yes | 11.8 / 12.7 | 21 | 124 |
| L | 56 | 158.8 → 214.6 | 73.6 → 128.9 | 56.3 → 62.3 | 39.3 → 42.9 | 121/121 | 68.2-105.8 | 11.9 | 135 | yes | 10.7 / 11.5 | 22 | 113 |
| HD | 56 | 160.7 → 216.6 | 75.6 → 130.9 | 57.1 → 62.9 | 38.3 → 41.5 | 121/121 | 68.4-105.4 | 11.5 | 135 | yes | 9.9 / 10.7 | 22 | 115 |

The upper bay's top edge ends up 113-193 mm above the knee axis at the clearing raise, against a knee-to-ankle length of 107-142 mm and 57-61 mm as drawn. At M the stack's top would sit above the thigh's own length. Bay-to-pelvis distance in the walks stays 44-62 mm at the clearing raise (110-133 mm as drawn); stairs and deep hip flexion are not checked.

**At +40 mm** the keep-outs break at the two small sizes: the lower bay runs into the thigh above 42° (S) and 38° (HD-S) of knee flexion, and the knee yoke check (K1) fails. The walks reach 87-122° of knee flexion, so that is a real collision, not a corner case. The lower bay is clear of the thigh only below about 10 mm of raise or above about 52 mm (S) and 58 mm (HD-S). M, HD-M, L and HD pass every keep-out at +40 mm. CoM rise at +40 mm is 7.0-9.2 mm (bays only).

| Size | Raise (mm) | K2 knee flexion, upper / lower bay (°) | K1 yoke, upper / lower | CoM rise, bays / with pads (mm) |
| :--- | ---: | :--- | :--- | :--- |
| S | 40 | 135 / 42 | ok / FAIL | 9.2 / 9.9 |
| HD-S | 40 | 135 / 38 | ok / FAIL | 8.2 / 8.8 |
| M | 40 | 135 / 135 | ok / ok | 8.4 / 9.1 |
| HD-M | 40 | 135 / 135 | ok / ok | 7.3 / 7.9 |
| L | 40 | 135 / 135 | ok / ok | 7.6 / 8.2 |
| HD | 40 | 135 / 135 | ok / ok | 7.0 / 7.6 |

**Table 3: pad-on walks with the real caps and the wide re-tuned picks (no re-tune done; the picks are unchanged).** Passes out of 30 (strict rule), practice set only. Pad-floor contact counts a run when any step has a pad-floor contact; pad-on and pad-off use the same episodes.

| Size | Pad off, stack as drawn (caps, wide re-tune) | Pad on, +40 mm | Pad on, clearing raise | Clearing raise: detail | Clearing raise: held-up walks with pad-floor contact | As drawn, ROBUST runs with pad-floor contact |
| :--- | ---: | :--- | :--- | :--- | :--- | :--- |
| S | 28/30 | 0/30 (floor contact in 30 of 30 runs) | 24/30 (contact in 0 of 30 runs, 0 of them in walks that held up) | **24/30** (level 18/19, floors 6/11; 0.297 m/s) | 0 of 24 held-up walks | 9/9 |
| HD-S | 1/30 | 0/30 (floor contact in 30 of 30 runs) | 1/30 (contact in 30 of 30 runs, 1 of them in walks that held up) | **1/30** (level 1/19, floors 0/11; 0.292 m/s) | 1 of 1 held-up walks | 9/9 |
| M | 14/30 | 2/30 (floor contact in 30 of 30 runs) | 15/30 (contact in 8 of 30 runs, 0 of them in walks that held up) | **15/30** (level 13/19, floors 2/11; 0.112 m/s) | 0 of 17 held-up walks | 9/9 |
| HD-M | 8/30 | 6/30 (floor contact in 23 of 30 runs) | 8/30 (contact in 8 of 30 runs, 0 of them in walks that held up) | **8/30** (level 6/19, floors 2/11; 0.117 m/s) | 0 of 14 held-up walks | 9/9 |
| L | 0/30 | 0/30 (floor contact in 30 of 30 runs) | 0/30 (contact in 30 of 30 runs, 0 of them in walks that held up) | **0/30** (level 0/19, floors 0/11; 0.000 m/s) | 0 of 0 held-up walks | 9/9 |
| HD | 0/30 | 0/30 (floor contact in 29 of 30 runs) | 1/30 (contact in 26 of 30 runs, 0 of them in walks that held up) | **1/30** (level 0/19, floors 1/11; 0.049 m/s) | 0 of 2 held-up walks | 9/9 |
| **All** | **51/180** | **8/180** (contact in 172 of 180) | **49/180** (contact in 102 of 180) | | | 54/54 |

**Reading.** At the clearing raise no walk that held up touches the floor with a pad, except one HD-S run; every contact is in a walk that fell, which is why L, HD-S and HD, whose gaits do not hold up under the real caps, still show contact. Pad-on passes match pad-off within 4 runs per size (S 24 vs 28, M 15 vs 14, HD 1 vs 0). The as-drawn pad touched the floor in all 54 ROBUST runs, so the earlier "pad contact" count (section 2) was floor contact, not leg-to-leg. The pad's mass at these positions does not by itself stop the walks that hold up. A light re-tune was not run: the pad-on counts are already within the pad-off numbers and the gait is not the limit here.

**Bay-to-knee, pelvis and other leg in the walks (min distance, mm, bay cylinder of 82 mm envelope; clearing raise in held-up walks / as drawn in ROBUST runs before the fall; negative = overlap).**

| Size | Bay to own thigh | Bay to pelvis | Bay to other leg | Bay to other bay | Closest shank-to-shank spacing (mm) | Peak knee flexion (°) |
| :--- | :--- | :--- | :--- | :--- | ---: | ---: |
| S | 41 / 37 | 52 / 119 | -27 / -30 | -22 / -42 | 56 | 91 |
| HD-S | 31 / 38 | 44 / 132 | -32 / -32 | -25 / -44 | 56 | 105 |
| M | 57 / 58 | 59 / 133 | -36 / -27 | -34 / -40 | 46 | 110 |
| HD-M | 40 / 61 | 62 / 132 | -59 / -23 | -58 / -33 | 45 | 100 |
| L | no walk held up | | | | |
| HD | 40 / 29 | 52 / 110 | -59 / -44 | -59 / -46 | 50 | 87 |

**The bays overlap the other leg in the sim gait with and without the raise.** The stack is 76.5 mm wide (two 4 mm cranks) and the walks bring the shank axes to 45-56 mm apart, so the bay of one leg overlaps the other leg's shank and foot by 23-59 mm. The sim's legs do not collide with each other, so this never showed. It is a gait step-width problem, not a raise problem; a real stack needs the shank spacing to stay above about 80 mm (pick 2).

**Not covered:** the kneel posture itself (the pad moves up the shank toward the knee by the raise; kneeling is not simulated here), stairs and the get-up, and the real bay mass in the walks (the sim ankle is the serial one).

## 2d. Craig's 7:55 PM PT picks: stack as drawn at S, HD-S and M, raise HD-M 64, L 56, HD 56 mm, swing-knee cap, shank spacing above 80 mm

**Result (sim ESTIMATES, practice sets only; pad on, real caps 2.75 / 8.33 N·m, 30 runs per size): no gait was found. 0/180 (51/180 pad-off baseline).** Nothing held-out was run.

What was built (`sim/mujoco/stack_raise_sim.py`, `sim/mujoco/stack_raise.py`, `sim/mujoco/fidelity.py`):

- `STACK_RAISE_MM` is now S 0, HD-S 0, M 0, HD-M 64, L 56, HD 56 mm (the 7:20 PM PT clearing amounts stay in `STACK_RAISE_CLEAR_MM`).
- A swing-knee flexion cap (servo wrapper on the knee target), a planned stance-width floor (95 mm) and a capture-step lateral guard (90 mm, `Walker._shift_plan`).
- The eval's leg-overlap check (`legs_ok`, `strict_stack`): the bay envelope must stay >= 2 mm from the other leg and its bays (`bay_other_leg_min_mm`) and the shank axes >= 80 mm apart (`shank_axis_min_mm`), on top of the pass-8 strict rule and no pad-floor contact. The sim legs do not collide, so this is measured by distance, not by contact.
- `--search` screens 16 candidates per size (cap 55 / 70 deg, stance knee 14 / 20 deg, perturbed picks) on 3 ROBUST seeds, then runs the best on the 30-run practice set. Results: `sim/mujoco/results/stack_raise_retune.json`. A bug found on the way (the lateral guard was a class attribute that stayed set in reused workers) is fixed (`_stk_lat` is reset every walk), and the search was re-run after the fix: 468 of 468 walks fell, the same as before the fix.

Per size, the best candidate of the search (all 30 runs fell, so pad and spacing values are from walks that did not hold up; min / median / max over the 30 runs; pads: lower bay / upper bay, lowest point in swing, mm, the requirement is >= 5 mm):

| Size | Raise (mm) | Swing knee cap, deg | Pad swing clearance (lower / upper), min | Passes | Shank spacing min / median / max (mm) | Bay to other leg min / median / max (mm) | CoM rise, bays / with pads (mm) |
| :--- | ---: | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 0 | 70 (stance knee 20) | -1.1 / -3.9 | 0/30 | 50.2 / 74.2 / 83.2 | -34.5 / -3.0 / 6.8 | 0 / 0 |
| HD-S | 0 | 70 (stance knee 20) | -0.3 / -4.6 | 0/30 | 33.9 / 68.8 / 79.1 | -34.2 / -16.6 / -6.0 | 0 / 0 |
| M | 0 | 55 (stance knee 20) | -1.6 / 34.8 | 0/30 | 33.5 / 53.5 / 87.6 | -38.6 / -26.2 / -7.9 | 0 / 0 |
| HD-M | 64 | 55 (stance knee 14) | 47.5 / 88.8 | 0/30 | 0.3 / 30.6 / 58.9 | -46.1 / -39.3 / -23.0 | 11.8 / 12.7 |
| L | 56 | 55 (stance knee 20) | -2.6 / 50.1 | 0/30 | 14.4 / 35.4 / 54.4 | -35.7 / -29.8 / -27.5 | 10.7 / 11.5 |
| HD | 56 | 55 (stance knee 14) | 26.6 / 98.4 | 0/30 | 0.3 / 35.0 / 42.4 | -50.7 / -38.0 / -36.3 | 9.9 / 10.7 |

Pass total pad-on: **0/180** against the pad-off baseline of 51/180 (S 28, HD-S 1, M 14, HD-M 8, L 0, HD 0). The 7:20 PM PT clearing raises gave 49/180.

**Which constraint breaks the walk.** Three ROBUST seeds, same pick otherwise, held up / 3 (`sim/mujoco/results/stack_raise_separation.json`). Pad-off (no stack, the baseline pick) holds 3/3 at S, M and HD-M with the shank axes only 48.1-48.5 (S), 36.2-41.6 (M) and 29.7-34.0 (HD-M) mm apart. Adding only the capture-step lateral guard (90 mm) makes it fall 0/3 at all three sizes, with no pad in the model, so the spacing rule itself is not walkable by this controller. Adding the cap with the width rule falls too. With the pad on and the stack as drawn the pick already falls at S and M (0/3 with no cap and no width rule, pad touches the floor in 143-149 and 237-253 steps, lowest swing pad point -0.3 to -1.9 mm): the pad-off picks need a pad-aware gait, and the cap, the stance knee and the width floor did not give one. At HD-M (raised 64 mm) the pick holds 1/3 and clears the pad by 6.6-17.0 mm in swing, but the shank spacing is 15.6-23.5 mm and the bays overlap the other leg by 48-51 mm.

| Size | Pad | Config | Held up | Shank spacing (mm) | Bay to other leg (mm) | Pad-floor steps | Peak knee flexion (deg) | Pad swing, lower / upper (mm) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | pad off | base | 3/3 | 48.1 to 48.5 | - | 0 | 86 to 86 | - / - |
| S | pad off | lat | 0/3 | 57.2 to 77.9 | - | 0 | 86 to 91 | - / - |
| S | pad off | cap65w | 0/3 | 54.8 to 78.8 | - | 0 | 69 to 69 | - / - |
| S | pad off | cap55w | 0/3 | 55.5 to 60.0 | - | 0 | 59 | - / - |
| M | pad off | base | 3/3 | 36.2 to 41.6 | - | 0 | 108 to 109 | - / - |
| M | pad off | lat | 0/3 | 47.0 to 48.9 | - | 0 | 108 to 108 | - / - |
| M | pad off | cap65w | 0/3 | 49.3 to 62.9 | - | 0 | 71 | - / - |
| M | pad off | cap55w | 0/3 | 73.9 to 78.7 | - | 0 | 61 to 61 | - / - |
| HD-M | pad off | base | 3/3 | 29.7 to 34.0 | - | 0 | 97 to 100 | - / - |
| HD-M | pad off | lat | 0/3 | 25.2 to 41.6 | - | 0 | 97 to 98 | - / - |
| HD-M | pad off | cap65w | 0/3 | 55.1 to 55.6 | - | 0 | 72 | - / - |
| HD-M | pad off | cap55w | 0/3 | 58.9 to 59.4 | - | 0 | 63 | - / - |
| S | pad on | base | 0/3 | 37.8 to 45.4 | -39.3 to -34.7 | 143 to 149 | 88 to 89 | -0.3 / -1.9 to -1.7 |
| S | pad on | cap65 | 0/3 | 36.7 to 38.2 | -41.5 to -40.5 | 123 to 126 | 69 | -0.3 / -1.3 |
| S | pad on | cap80 | 0/3 | 36.4 to 37.9 | -42.2 to -40.7 | 135 to 142 | 81 to 82 | -0.3 / -2.1 to -1.9 |
| S | pad on | width | 0/3 | 56.1 to 57.5 | -25.0 to -23.2 | 134 to 139 | 89 to 90 | -0.4 to -0.3 / -2.3 to -1.7 |
| S | pad on | lat | 0/3 | 82.0 to 82.1 | 5.4 to 6.6 | 137 to 140 | 88 to 90 | -0.5 / -2.2 to -2.0 |
| S | pad on | kn20 | 0/3 | 36.0 to 38.9 | -41.8 to -33.5 | 108 to 184 | 70 to 71 | -0.2 to 0.2 / -2.1 |
| S | pad on | cap65w | 0/3 | 67.7 to 73.6 | -8.8 to -4.9 | 120 | 69 to 69 | -0.7 to -0.5 / -1.3 to -1.1 |
| M | pad on | base | 0/3 | 48.3 to 60.1 | -38.2 to -35.4 | 237 to 253 | 107 to 108 | -1.9 to -1.2 / 18.4 to 21.8 |
| M | pad on | cap65 | 0/3 | 73.6 to 74.8 | -26.6 | 138 to 140 | 70 to 70 | -0.7 to -0.6 / 34.3 to 35.4 |
| M | pad on | cap80 | 0/3 | 68.4 to 70.3 | -28.1 to -26.6 | 194 to 199 | 85 to 85 | -1.4 to -1.2 / 27.4 to 28.8 |
| M | pad on | width | 0/3 | 48.3 to 60.1 | -38.2 to -35.4 | 237 to 253 | 107 to 108 | -1.9 to -1.2 / 18.4 to 21.8 |
| M | pad on | lat | 0/3 | 71.4 to 75.6 | -16.8 to -15.1 | 286 to 305 | 108 to 108 | -2.6 to -1.9 / 16.3 to 18.3 |
| M | pad on | kn20 | 0/3 | 0.6 to 30.7 | -76.6 to -63.7 | 233 to 284 | 98 to 100 | -1.7 to -1.5 / 17.2 to 27.5 |
| M | pad on | cap65w | 0/3 | 86.9 to 87.9 | -6.0 to -5.2 | 137 to 140 | 70 to 70 | -0.4 / 34.9 to 36.6 |
| HD-M | pad on | base | 1/3 | 15.6 to 23.5 | -51.2 to -48.3 | 0 | 98 to 98 | 6.6 to 10.0 / 11.1 to 17.0 |
| HD-M | pad on | cap65 | 0/3 | 40.3 to 42.3 | -45.8 to -40.0 | 206 to 209 | 72 | -4.2 to -3.2 / 10.5 to 11.3 |
| HD-M | pad on | cap80 | 2/3 | 14.7 to 20.4 | -58.4 to -52.9 | 0 | 84 to 84 | 3.4 to 17.7 / 15.4 to 32.0 |
| HD-M | pad on | width | 1/3 | 15.6 to 23.5 | -51.2 to -48.3 | 0 | 98 to 98 | 6.6 to 10.0 / 11.1 to 17.0 |
| HD-M | pad on | lat | 0/3 | 32.3 to 33.5 | -39.9 to -37.7 | 82 to 111 | 98 to 98 | -2.3 to 7.7 / 9.7 to 20.8 |
| HD-M | pad on | kn20 | 0/3 | 25.7 to 27.1 | -58.9 to -46.1 | 270 to 290 | 84 to 84 | -4.6 to -2.4 / 0.1 to 5.5 |
| HD-M | pad on | cap65w | 0/3 | 56.4 to 56.7 | -24.7 to -24.1 | 241 to 343 | 74 to 83 | -4.3 to -3.9 / 5.7 to 12.2 |

Geometry that explains it (ESTIMATES): at S, HD-S and M the stack as drawn sits low enough that any pad pitch or crouch puts it on the floor; the static foot spacing is 86-112 mm, but the walks lean and sway so the shank axes close to 30-48 mm (pad-off, baseline pick); and the bays are 76.5 mm wide, so keeping them clear of the other leg needs the shank axes about 80 mm apart at the moment the legs pass, which the lateral capture step did not produce in any run (a roll-torque limit is a possible cause, not shown).

Knock-on at the 7:55 PM PT raises (`stack_raise.knock_on`, ESTIMATES): HD-M 64 mm: rods 152.9 -> 216.6 (upper) and 75.8 -> 139.0 (lower) mm, worst-pose pitch 60.3 and roll 34.2 N·m, 121/121 poses, K1-K4 hold at 0-135 deg (lowest margins: lower bay K1 13.8 mm, K2 11.3 mm); L 56 mm: rods 158.8 -> 214.6 and 73.6 -> 128.9 mm, pitch 62.3 and roll 42.9 N·m, 121/121, lowest margins 18.1 mm (K1) and 14.4 mm (K2); HD 56 mm: rods 160.7 -> 216.6 and 75.6 -> 130.9 mm, pitch 62.9 and roll 41.5 N·m, 121/121, lowest margins 17.6 mm (K1) and 13.2 mm (K2). The bay gap stays 8.3 / 11.9 / 11.5 mm (bare, HD-M / L / HD).

## 3. Motor model (wired to JAD-101)

JAD-101 landed on main (e3c796b, 27a7f22, e1f12db: `docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md`, `sim/torque_budget_realistic.py`). `fidelity.MotorModel` reads its `MOT` table and functions directly, with no copied numbers:

- **Torque at speed:** `t_at_speed(key, |qd|)` when motoring, capped at the model's stall. The curves are the ROBOTIS MX-64AT and XM540-W270-T performance graphs moved to 11.5 V, the CubeMars AK45-10 load points at 22.2 V and the DAMIAO J6248P hybrid curve. At zero speed the cap is MX-64AT 2.75 N·m (it was 5.72), XM540 8.33 N·m (was 10.27) and AK45-10 7.0 N·m. JAD-101 has no curve for the XM430-W350-T hip yaw, the STS3250 serial ankle or the arms, so those keep the straight line. Braking stays at the rated stall, as in `sim/mujoco/harness.py`.
- **Efficiency:** `eff_at` (diagnostic only; it does not change the torque).
- **Thermal:** first-order winding temperature. Copper loss scales with (τ / continuous rating)², sized so that the continuous rating settles at the winding limit at 25 °C ambient times JAD-101's sleeve factor of 1.5. Design ambient is 35 °C (JAD-101 `T_AMB`). Torque derates linearly over the last 20 °C below the limit (ESTIMATE). The time constant is 300 s (ESTIMATE: no maker publishes it), so the derating cannot act in a 3–10 s walk. It matters for held get-up poses and long walks.
- **Rotor inertia:** JAD-101 rotor inertia × ratio² is added as armature on the hips (MX-64AT 1.0e-7 × 200² = 0.004 kg·m²). The knees (AK45-10) and the ankles already carried it.
- **The controller is not told.** Its feed-forward and torque layer still read the stall ratings in the model meta, so the plant now delivers less than the controller plans for. This mismatch drives the HD-M and L collapse below.

## 4. Backlash, frictionloss and damping

| Joint | Actuator | Backlash | Source | Frictionloss (2 % of stall, ESTIMATE) | Viscous (0.005 × stall N·m·s/rad, ESTIMATE) |
| :--- | :--- | ---: | :--- | ---: | ---: |
| Knee | AK45-10 | 18 arcmin | CubeMars listing (RobotShop) | 0.140 N·m | 0.035 |
| Hip pitch | MX-64AT | 20 arcmin | ROBOTIS e-Manual | 0.114 N·m | 0.029 |
| Hip roll | XM540-W270-T | 15 arcmin | ROBOTIS e-Manual | 0.205 N·m | 0.051 |
| Hip yaw | XM430-W350-T | 15 arcmin | ESTIMATE (equal to the XM540) | 0.079 N·m | 0.020 |
| Ankle pitch / roll (RSU only) | DM-J6248P-2EC pair | 18 arcmin | ESTIMATE (AK45 class; not published) | 2 % of the joint stall | 0.005 × stall |

Backlash is the servo law's dead band on the position error (as `sim/mujoco/harness.py` already does for the serial ankle). Frictionloss is MuJoCo joint `frictionloss`. The viscous term is added outside the servo clip, and the motor ctrlrange is widened by 25 % to leave room for it. The RSU ankle terms apply only when the model meta says `ankle == "rsu_j6248p"` (rsu_ankle.py is on main). The conversion was checked on the RSU M model, which builds. RSU walks were not re-run: the RSU ankle already fails every practice walk (`docs/sim/PARALLEL_ANKLE_SIM.md`).

## 5. Randomized physics (practice only)

Ranges per episode, deterministic from a hash of the set and episode name: friction ×0.85–1.15, all body masses ×0.95–1.05, motor strength ×0.90–1.10, command latency 4–10 ms (nominal 6 ms, `sim/mujoco/sensors.py`), pad stiffness ×0.7–1.3 (solref ÷ √factor). All ranges are ESTIMATES.

**Guard:** `assert_practice()` raises `HeldOutError` for HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, STAND_EVAL9 and FLOOR_EVAL10 by name. It also raises for any episode whose run (seed, knee, mu, mass) or floor matches one of their episodes, even if renamed. Every randomization and re-tune entry point calls it, and the tests check each set. Only ROBUST + TUNE level walks and FLOOR_TUNE × seed0 were run.

## 6. Hand tendon stretch and sheath friction (gated)

`docs/mechanical/HANDS.md` line 114 (section 8, item 3) says "Sheath friction and hysteresis are not modeled". No MuJoCo hand sim exists, so upgrade 6 is a parameter block (`HAND_TENDON`, `active=False`) plus pure functions: the capstan law T_tip = T_spool·e^(−μθ) and series stretch. The ranges come from JAD-101: sheath μ 0.05–0.10, wrap 410–515°, braided line modulus 30–60 GPa, all ESTIMATES. Hysteresis is TBD. `install_hand_tendon()` raises until a hand sim exists. No hand sim was invented.

## 7. Pad stiffness and damping

- **Modulus:** Dragon Skin 10 is Shore 10A with a 100 % modulus of 22 psi = 0.152 MPa (Smooth-On TDS, https://www.smooth-on.com/tb/files/DRAGON_SKIN_SERIES_TB.pdf). Gent's relation gives E ≈ 0.41 MPa at Shore 10A (literature ESTIMATE). That agrees with the 0.4 MPa the soles already use.
- **Damping:** Smooth-On publishes no loss factor, so the contact damping ratio stays at 1.0 (MuJoCo default). TBD by measurement.
- **Measured slots:** `MEASURED_PAD` (sole heel, sole forefoot, kneel pad, shin skin, forearm skin) takes {"K_n_per_m": ..., "dampratio": ...} and then overrides the estimate. The procedure is under "For the fabricator".

## 8. Hardware-in-the-loop (scaffold)

`sim/mujoco/hil.py`: `make_backend("sim", robot)` is the controller-facing interface over the MuJoCo robot. `make_backend("real", ...)` refuses unless all three hold: the environment variable UNIT1_HIL_ARM equals a long arming phrase, the caller passes armed=True, and the caller supplies a transport object for each bus (knee, hip, ankle). The default transport refuses every send. The driver stubs only build frames:

- **AK45-10 (CAN):** MIT-mode 8-byte frame (16-bit position, 12-bit velocity, kp, kd, torque).
- **DM-J6248P-2EC (CAN):** the same bit layout.
- **Dynamixel Protocol 2.0:** packets with the FF FF FD 00 header, byte stuffing and the CRC-16 of `firmware/src/dxl2.cpp` (tested against the ROBOTIS ping example). Goal Current address 102.

The per-model MIT ranges and the Dynamixel torque-to-current map are deliberately unset (TBD), so even an armed driver raises before building a torque frame. The file imports only `os`.

## Practice results: before / after / re-tune

Practice sets only: the ROBUST + TUNE level walks (19, walk + stop + 3 s stand) and FLOOR_TUNE × seed0 (11). Pass-8 A picks on the serial-ankle models of record. Strict rule: no fall, end tilt ≤ 10°, clearance ≥ 20 mm. **No held-out set was run.**

- **Before:** the serial rows of `sim/mujoco/results/parallel_ankle_sim.json` (same runner, models and episodes; not re-run). Spot check: seed 0 re-run at all six sizes gave identical speeds (HD 0.1944, HD-M 0.2555, HD-S 0.4016, L 0.2573, M 0.3677, S 0.4166 m/s).
- **After:** upgrades 1, 2 (soft contact), 3 (JAD-101), 4 and 7, without the kneel pad.

| Size | Before: level | Before: floors | **Before: total** | After: level | After: floors | **After: total** | After, placeholder motor (record) | After re-tune (full practice set) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 19/19 | 9/11 | **28/30** | 19/19 | 10/11 | **29/30** | 27/30 | pick kept (29/30) |
| HD-S | 17/19 | 5/11 | **22/30** | 12/19 | 2/11 | **14/30** | 24/30 | 13/30 |
| M | 19/19 | 5/11 | **24/30** | 19/19 | 4/11 | **23/30** | 20/30 | 23/30 |
| HD-M | 19/19 | 7/11 | **26/30** | 0/19 | 2/11 | **2/30** | 23/30 | pick kept (2/30) |
| L | 17/19 | 3/11 | **20/30** | 0/19 | 1/11 | **1/30** | 16/30 | pick kept (1/30) |
| HD | 19/19 | 8/11 | **27/30** | 4/19 | 2/11 | **6/30** | 28/30 | pick kept (6/30) |
| **All** | | | **147/180** | | | **75/180** | 138/180 | 74/180 |

Notes: Upgrade 3 replaced the stub mid-run, after JAD-101 landed at 5:48 PM PT. The "placeholder motor" column is the same model with the straight-line motor ratings, kept as the attribution record.

Randomization and the kneel pad (placeholder-motor runs, made before JAD-101 landed):

| Size | No randomization (placeholder motor), level | With practice-only randomization, level | Kneel pad on, ROBUST level (placeholder motor) | Kneel pad on, ROBUST level (JAD-101 motor) | Runs with pad-floor contact |
| :--- | ---: | ---: | ---: | ---: | ---: |
| S | 19/19 | 14/19 | no pad (S / HD-S) | no pad (S / HD-S) | - |
| HD-S | 19/19 | 11/19 | no pad (S / HD-S) | no pad (S / HD-S) | - |
| M | 16/19 | 12/19 | 0/9 | 0/9 | 18/18 |
| HD-M | 17/19 | 6/19 | 0/9 | 0/9 | 18/18 |
| L | 15/19 | 6/19 | 0/9 | 0/9 | 18/18 |
| HD | 19/19 | 9/19 | 0/9 | 0/9 | 18/18 |

**Re-tune:** one perturbation round (candidate 0) ran before the budget stopped the search. On the 14-run practice subset it beat the pass-8 pick only at HD-S (6/14 vs 5/14) and M (8/14 vs 7/14). On the full practice set those candidates scored HD-S 13/30 (vs 14/30) and M 23/30 (vs 23/30), so **the re-tune gained nothing and the pass-8 picks stay** (practice-only, in-sample; nothing adopted into any pick of record). Small gain changes cannot recover a torque cap the controller does not know about (pick 3).

| Size | Pass-8 pick on the subset | Candidate 0 | Candidate 1 | Adopted |
| :--- | ---: | ---: | ---: | :--- |
| S | 13/14 (0.363 m/s) | 11/14 (0.314 m/s) | not run (budget) | pass-8 pick kept |
| HD-S | 5/14 (0.136 m/s) | 6/14 (0.166 m/s) | not run (budget) | candidate 0 |
| M | 7/14 (0.199 m/s) | 8/14 (0.198 m/s) | not run (budget) | candidate 0 |
| HD-M | 2/14 (0.032 m/s) | 1/14 (0.017 m/s) | not run (budget) | pass-8 pick kept |
| L | 1/14 (0.017 m/s) | 0/14 (0.000 m/s) | not run (budget) | pass-8 pick kept |
| HD | 4/14 (0.037 m/s) | 2/14 (0.019 m/s) | not run (budget) | pass-8 pick kept |

Wall time: about 35 min of runner time on 2 worker processes, on the shared, overloaded box. That is over the 30 min budget, because the motor upgrade was re-run once JAD-101 landed.

## Controller caps and capped re-tune (Craig 6:14 PM PT, pick 3)

**Change.** The controller read the motors' stall ratings (`r.stall`, `r.w0`). With `ctrl_caps` on, those arrays are overwritten in place (the walker, torque5 and the w3 servo hold them by reference) with JAD-101's real graph values: hip pitch (MX-64AT) **2.75 N·m**, hip roll (XM540) **8.33 N·m**, the rest from the motor model (`sim/torque_budget_realistic.py`, 35 C ambient, sleeve x1.5). The servo law also re-clips the commanded torque to the motor model's torque-speed graph, so the controller's budget and what the plant can deliver now agree. Practice sets only; no held-out set was run.

**Re-tune (practice only, two stages).** Stage 1 was a local perturbation of the pass-8 keys (RETUNE_KEYS2) with slower-gait factors. Stage 2 was a wider search, four rounds: per size and round four candidates drawn wide around the pass-8 pick (keys x U(0.75, 1.25), t_min x U(1.0, 1.6), L x U(0.55, 1.0)) and four local moves around the size's best. Each was screened on the three ROBUST seeds, the best two ran the 8-run practice subset, and a candidate was adopted only when it beat the size's best there. Winners then got the full 30-run practice set. Compute: 31.1 min of wall time for the whole capped work on two processes (stage 1 11.1 min, stage 2 26.0 min of that in the wide search), on a box at load 13 on 8 cores.

| Size | Before (pass-8, uncapped) | After upgrades 1-4, 7 (old controller) | Pass-8 picks with caps | First capped re-tune | **Wide capped re-tune: full practice set** | Mean speed of its passes (m/s) | Pad on, ROBUST, pass-8 picks + caps | Pad on, ROBUST, re-tuned |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 28/30 | 29/30 | 0/30 | 14/30 | **28/30** (level 19/19, floors 9/11) | 0.345 | 0/9 | 0/9 |
| HD-S | 22/30 | 14/30 | 0/30 | 0/30 | **1/30** (level 0/19, floors 1/11) | 0.283 | 0/9 | 0/9 |
| M | 24/30 | 23/30 | 0/30 | 4/30 | **14/30** (level 13/19, floors 1/11) | 0.168 | 0/9 | 0/9 |
| HD-M | 26/30 | 2/30 | 3/30 | 7/30 | **8/30** (level 7/19, floors 1/11) | 0.133 | 0/9 | 0/9 |
| L | 20/30 | 1/30 | 0/30 | no winner | **0/30** (level 0/19, floors 0/11) | 0.000 | 0/9 | 0/9 |
| HD | 27/30 | 6/30 | 0/30 | no winner | **0/30** (level 0/19, floors 0/11) | 0.000 | 0/9 | 0/9 |
| **All** | **147/180** | **75/180** | **3/180** | **25/180** (4 sizes) | **51/180** | | 0/54 | 0/54 |

Adopted picks (practice only, in-sample): S `r0c7` (28/30 at 0.345 m/s), M `r3c1` (14/30), HD-M `r0c4` (8/30), HD-S `r0c7` (1/30), HD `r3c2` (0/30; no pass on the subset, the one with the best speed was kept), L the pass-8 pick (0/30, no candidate walked). Every number is a sim ESTIMATE. The pick parameters are in `sim/mujoco/results/sim_fidelity_caps_practice.json` (`picks`).

**Reading.** With the real caps the pass-8 gaits collapse (3/180). The wide re-tune recovers **51/180** (S nearly fully, M and HD-M half or less), against 147/180 before and 75/180 with the real motor curves but a controller that did not know the caps. HD-S, L and HD are not recovered: the search found no walk that holds up with a 2.75 N·m hip pitch at their mass and leg length. With the pad on (58.6 g each, four per robot, plus floor contact) the ROBUST level walks were 0/9 at every size, with and without the re-tune, and every one of those 54 pad-on runs had floor contact. The pad mass itself matters: massless pads walked, the 58.6 g pads fell more. Speeds fall too: capped passes run at 0.13-0.35 m/s.

## Jade's calls for Craig's review

1. Upgrades are opt-in. The walks of record and every result on main are unchanged.
2. Material classes: soles, toes and kneel pad are soft rubber; shins, forearms and shells are hard rubber (the conservative choice).
3. The floor geom at 0.30, so the robot surface's value sets each contact. The FLOOR_TUNE "absolute mu" floors become slipperiness factors.
4. Kneel pad thickness 10 mm and overhang 2 mm (estimates). The walking comparison excludes the pad because of the floor-contact finding.
5. Frictionloss at 2 % of stall and viscous loss at 0.005 × stall (estimates until bench data exists).
6. The baseline is reused from `sim/mujoco/results/parallel_ankle_sim.json` and spot-checked, not re-run.
7. Re-tune keys: adm_lim, adm_tau, k_xi, ankle_budget, hip_d and e_max at ×0.85–1.15, and t_min at ×0.95–1.05. Practice subset only. A candidate is adopted only if it beats the pass-8 pick.
8. Lower-bay raise at the geometric maximum with a 2 mm bay gap (6.5-11.5 mm), because the clearance asks for more than the front stack can give (section 2b). Rod length grows with it; the raise is applied to the lower bay only.
9. Pad clearance margin 5 mm over the worst held-up swing penetration (ESTIMATE).
10. Capped re-tune scope: the wider search draws t_min up to 1.6x and L down to 0.55x of the pass-8 pick, and keeps a candidate only when it beats the incumbent on the 8-run practice subset. The adopted picks are in-sample on practice sets.
11. Controller caps are 2.75 N·m (hip pitch) and 8.33 N·m (hip roll) at zero speed on the JAD-101 graphs at 35 C, not the datasheet 5.72 and 10.27.

## Picks for Craig (design choices)

Decided: **kneel pad at S and HD-S** (5:50 PM PT, built); **lower-bay raise** and **real caps plus practice-only re-tune** (6:14 PM PT, built); **kneel pad option 1, the whole front stack up the shank by about 40 mm** (7:20 PM PT, tested in sim, section 2c). **7:55 PM PT: kneel pad option 3 (stack as drawn at S, HD-S, M; raise HD-M 64, L 56, HD 56 mm; swing-knee cap; practice-only re-tune) and stack width option 1 (shank spacing above about 80 mm), plus a bay-to-other-leg check in the eval** (built and tested in sim, section 2d: no gait found). PR #9 and PR #11 were merged at 7:30 PM PT (main a4a2621, the sim-fidelity head); this work was on branch front-stack-raise-2026-12-11 (branch deleted 2026-12-11; content on main). Recorded in DECISIONS.md.

1. **How to get the stack off the floor.** 40 mm clears nothing (section 2c), and at S and HD-S it also drives the lower bay into the thigh. (1) Raise per size by the amounts that clear in sim (S 94, HD-S 94, M 132, HD-M 64, L 56, HD 56 mm): no pad-floor contact in the walks that hold up, but the upper bay sits 113-193 mm above the knee axis (above the thigh at S, HD-S and M), the CoM rises 10-28 mm and the rods are 129-277 mm long. (2) Keep +40 mm as picked: not recommended, it clears nothing. (3) Keep the stack as drawn (or raise only HD-M, L and HD by 56-64 mm) and change the swing instead: the gaits fold the knee to 87-122° in swing, which turns the stack toward the floor; cap the swing knee flexion, re-tune on practice sets only and re-check the pad clearance. **[3]**, with (1) at HD-M, L and HD as the fallback: 94-132 mm at S, HD-S and M is not a credible stack, and I can run (3) next in sim.
2. **Stack width against step width.** The 76.5 mm wide stacks overlap the other leg by 23-59 mm in the sim walks (shank spacing 45-56 mm), raise or no raise. (1) Make the walker keep the shank spacing above about 80 mm and re-tune. (2) Narrow the stack (shorter bays or cranks). (3) Leave it, since the sim legs do not collide. **[1]**: the real legs cannot pass through each other.
3. **Real torque caps leave HD-S, L and HD without a walking gait (HD-S 1/30, L 0/30, HD 0/30, pad off).** (1) Put the hip pitch on a higher-torque actuator at those sizes (the 2030-class option in `docs/sim/WALK_SPEED_1P2_1P4.md` is the stand-in). (2) Keep the MX-64AT and accept walking at S, M and HD-M only. **[1]**.
4. **More search at L, HD and HD-S?** (1) Run a larger practice-only search. (2) Wait for pick 3. **[2]**.

**Open after the 7:55 PM PT picks (section 2d):**

5. **The kneel pad at S, HD-S and M, stack as drawn, does not walk with the pad on.** The pass-8 gaits put the pad on the floor in 143-253 steps per run at S and M with no other rule applied, and the cap and the stance knee did not help. (1) Go back to the clearing raise (S 94, HD-S 94, M 132 mm; 24/30 at S, 15/30 at M, 1/30 at HD-S, but the upper bay ends up to 193 mm above the knee axis). (2) Put the kneel pad on the shin above the stack instead of over the bays, so nothing the walker lowers is soft. (3) Drop the kneel pad at S, HD-S and M and kneel on the shin shell. **[2]**: it is the one option that does not make the stack taller or lose the pad; I can test it in sim next (the pad box moves up the shank, a small change in `kneel_pads`).
6. **The 80 mm shank spacing rule is not walkable by this controller (pad off, 0/3 at S, M and HD-M).** (1) Put the stacks on the outboard side of each shank (and shift the pad to match) so that the other leg passes the bare shank, then measure the bay to other leg distance again. (2) Narrow the stack from 76.5 mm (shorter cranks, smaller bay OD) to about 60 mm so the rule becomes about 64 mm. (3) Widen the hips so the static foot spacing is larger; this costs hip roll torque, which is capped at 8.33 N·m. **[1]**: it removes the conflict instead of fighting the lateral dynamics, and I can add an outboard bay offset to the sim and re-run the same check.
7. **Torque or actuator at the hip.** Unchanged: no hip actuator change is made (not picked). The lateral guard may need more roll authority than the 8.33 N·m cap gives (not shown: I did not test a higher cap); a higher-torque hip roll would be one way to test it, but only if you pick it.

## For the fabricator

- **Pad stiffness (indentation):** for each pad type (sole heel, sole forefoot, kneel pad, shin skin over shell, forearm skin over shell), cast a coupon at production thickness on a rigid backing. Press a 20 mm flat indenter in 0.5 mm steps to 60 % of the thickness, logging force with a load cell or kitchen scale. Do three cycles at about 1 mm/s and record K as the slope over 10–40 % strain, in N/m for the stated patch area. Enter it as `MEASURED_PAD[name] = {"K_n_per_m": K}`.
- **Pad damping (drop test):** drop a 1 kg flat mass from 20 mm onto the coupon, filmed at ≥ 240 fps or logged with an accelerometer. Restitution e = √(rebound height / drop height), and ζ ≈ −ln e / √(π² + ln² e). Enter it as `"dampratio": ζ`.
- **Friction:** on a tilting plate covered with the target floor (sealed concrete, wood), find the angle at which a weighted sole coupon slides, for each surface class: μ = tan(angle). Replace the table values through `friction_overrides`.
- **Backlash and joint friction:** per joint type on the bench (`docs/BENCH_PROCEDURES.md` B20 free-motion load), measure output play with a dial indicator and the breakaway torque. Replace `JOINT_LOSS`.
- **Motor thermal time constant:** hold the continuous torque on the bench under the sleeve and log the internal temperature register over time. Fit the time constant (replaces the 300 s estimate).
- **Kneel pad sizing, bay clearance and the raise:** depend on pick 1. On a real front stack, measure the lowest point of the bays and pad with the knee at 90-120° and the foot lifted (the walks reach 87-122°), and the bay-to-thigh gap at the raise used. Check the real rod lengths (129-277 mm at the clearing raise) for buckling, mass and the rod end swing, and the real moment of the bays about the knee. Measure on a real front stack the lowest point of the bays and the pad over the full ankle range (floor to lowest point at the largest forward shank pitch), and the gap between the bays at the raise used (2 mm in sim).
- **Hip pitch and roll torque (for pick 2):** run the MX-64AT hip pitch and XM540 hip roll on a dyno at stall and at walking speed, at 35 C with the sleeve, to confirm the 2.75 N·m and 8.33 N·m curves the controller now uses. Any actuator ordering or stock check is for the fabricator.
- **HIL bring-up:** fill the AK45-10 and DM-J6248P MIT ranges from the maker manuals and the Dynamixel current-per-torque map, write the bus transports, and run with the robot on a stand and the e-stop in hand. Nothing here buys or connects anything.

- **Leg clearance (picks 6, 2d):** with the real legs in a walking pose (feet passing, knees 60-100 deg), measure the gap between a bay and the other shank, and the smallest shank-to-shank distance. Report the stack width as built (the sim uses 76.5 mm over cranks). This replaces the sim estimate; nothing here is for Craig.
- **Pad clearance in swing:** measure the lowest point of the pad and of both bays with the knee at 60-90 deg and the foot lifted 20 mm, at HD-M, L and HD with the raise used (64 / 56 / 56 mm).

## How to run

    python3 sim/mujoco/fidelity.py --convert IN.xml SIZE OUT.xml
    PASS8_WORK=... PASS8_MODELS=... python3 sim/mujoco/fidelity.py --practice --procs 2 --budget-min 30   # practice sets only

    FID_RESUME=... FID_RESULTS=... python3 sim/mujoco/fidelity.py --practice-caps   # controller caps + first re-tune, practice sets only
    FID_RESUME=... FID_RESULTS=... python3 sim/mujoco/fidelity.py --search-caps --rounds 4 --budget-min 32   # wider capped search

    FID_MODELS=... FID_RESULTS=... python3 sim/mujoco/stack_raise_sim.py --measure            # virtual pads at raises 0-90 mm, practice sets only
    FID_MODELS=... FID_RESULTS=... python3 sim/mujoco/stack_raise_sim.py --walk --raise-json '{"S": 94, ...}'   # pad-on walks, real caps
    FID_MODELS=... FID_RESULTS=... python3 sim/mujoco/stack_raise_sim.py --search --procs 1   # 7:55 PM PT picks: cap + width floor search, practice sets only

## Open items

- A hand sim, for upgrade 6.
- RSU ankle walks with the upgrades, after the RSU ankle passes practice walks at all.
- The swing-knee cap re-tune (pick 1, option 3) and the step-width re-tune (pick 2), both practice-only; the kneel posture with the raised pad.
- Bay collision geoms for the RSU sim (pick 1).
