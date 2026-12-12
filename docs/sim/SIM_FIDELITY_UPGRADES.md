# SIM_FIDELITY_UPGRADES.md — sim fidelity upgrades 1–8 (branch sim-fidelity-2026-12-11)

Written 2026-12-11 (PT) by Jade for Craig's request on the voice call at about 5:20 PM PT: implement the eight ranked sim fidelity upgrades in order, re-tune on practice sets only, and do not push to main without Craig's go. **Everything here lives on the branch sim-fidelity-2026-12-11. It is not merged.** All numbers are MuJoCo sim ESTIMATES unless a source is given.

Code: `sim/mujoco/fidelity.py` (upgrades 1–7 and the practice runner), `sim/mujoco/hil.py` (upgrade 8), tests in `test/sim/test_sim_fidelity.py`, results in `sim/mujoco/results/sim_fidelity_practice.json`. The upgrades are **opt-in**: `sim/mujoco/build_model.py`, `sim/mujoco/harness.py` and the pass-8 walks of record are unchanged. A built model gets upgrades 1, 2, 4 and 7 through `fidelity.convert()`, and a robot gets 3 and 4 through `fidelity.install()`.

## Summary

| # | Upgrade | Status | What changed |
| :--- | :--- | :--- | :--- |
| 1 | Realistic friction | Done | Per-surface static friction from the UF EML2322L table replaces 1.0 on every geom: silicone soles, toes and kneel pad 0.85 on concrete and 0.95 on wood; shins, forearms and other skin-over-shell surfaces 0.60 / 0.70. Configurable per surface and per floor. |
| 2 | Kneel pad and soft contact | Done; walks do not hold up with the pad on | A silicone kneel pad over the two front RSU bays at all six sizes (S and HD-S added, approved 5:50 PM PT); the lower bay is raised by 6.5-11.5 mm (section 2b). Soft contact (solref / solimp from the skin modulus and thickness) on shins, forearms and the pad. |
| 2b | Lower-bay raise | Done as far as the geometry allows | Raise per size S 11.5, HD-S 10.0, M 7.0, HD-M 6.5, L 10.0, HD 9.5 mm (Jade's call, bay gap kept at 2 mm). The swing clearance asks for about 28-40 mm, so the pad still reaches the floor. |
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

## 2b. Lower-bay raise (Craig 6:14 PM PT, pick 1; Jade's call)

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

Decided: **kneel pad at S and HD-S** (approved 5:50 PM PT, built); **raise the lower bay** (6:14 PM PT, built, section 2b) and **tell the controller the real caps and re-tune on practice sets** (6:14 PM PT, built). To record in DECISIONS.md at merge (append-only).

1. **Kneel pad versus floor, again (the raise did not clear it).** The raise asked for is 28-40 mm and the stack allows 6.5-11.5 mm; the pad (and, with no pad, the bays themselves, about 2 mm higher than the pad) still reach the floor in swing. (1) Move the whole front stack (both bays together, not only the lower one) up the shank by about 40 mm and re-check rod length and ankle torque; I would test it in sim before you commit. (2) Make the pad a stowable one: folded up flat against the bays while walking, deployed to kneel. (3) Keep the stack as drawn and give up walking with the pad on. **[1]**: it removes the contact for the pad and the bays, and the geometry stays one rigid piece.
2. **Real torque caps leave HD-S, L and HD without a walking gait (HD-S 1/30, L 0/30, HD 0/30).** The hip pitch Dynamixel (2.75 N·m on JAD-101's graph) is the limit. (1) Put the hip pitch on a higher-torque actuator at those three sizes (the 2030-class option in `docs/sim/WALK_SPEED_1P2_1P4.md` is the stand-in). (2) Keep the MX-64AT and accept walking at S, M and HD-M only. **[1]**: the three largest robots fail on this one limit.
3. **More search at L, HD and HD-S?** (1) Run a third, larger practice-only search at those three sizes (slower gaits, shorter strides, a different foot sequence). (2) Wait for pick 2 first, because a bigger hip actuator changes the problem. **[2]**: the search found nothing at those sizes in four wide rounds.
4. **Merging.** (1) Merge the branch as opt-in code (no result on main changes). (2) Hold it on the branch. **[1]**, once CI is green and after your review. CI has not run on this branch yet: no PR exists, and the draft PR form is still with you.

## For the fabricator

- **Pad stiffness (indentation):** for each pad type (sole heel, sole forefoot, kneel pad, shin skin over shell, forearm skin over shell), cast a coupon at production thickness on a rigid backing. Press a 20 mm flat indenter in 0.5 mm steps to 60 % of the thickness, logging force with a load cell or kitchen scale. Do three cycles at about 1 mm/s and record K as the slope over 10–40 % strain, in N/m for the stated patch area. Enter it as `MEASURED_PAD[name] = {"K_n_per_m": K}`.
- **Pad damping (drop test):** drop a 1 kg flat mass from 20 mm onto the coupon, filmed at ≥ 240 fps or logged with an accelerometer. Restitution e = √(rebound height / drop height), and ζ ≈ −ln e / √(π² + ln² e). Enter it as `"dampratio": ζ`.
- **Friction:** on a tilting plate covered with the target floor (sealed concrete, wood), find the angle at which a weighted sole coupon slides, for each surface class: μ = tan(angle). Replace the table values through `friction_overrides`.
- **Backlash and joint friction:** per joint type on the bench (`docs/BENCH_PROCEDURES.md` B20 free-motion load), measure output play with a dial indicator and the breakaway torque. Replace `JOINT_LOSS`.
- **Motor thermal time constant:** hold the continuous torque on the bench under the sleeve and log the internal temperature register over time. Fit the time constant (replaces the 300 s estimate).
- **Kneel pad sizing and bay clearance:** depend on pick 1. Measure on a real front stack the lowest point of the bays and the pad over the full ankle range (floor to lowest point at the largest forward shank pitch), and the gap between the bays at the raise used (2 mm in sim).
- **Hip pitch and roll torque (for pick 2):** run the MX-64AT hip pitch and XM540 hip roll on a dyno at stall and at walking speed, at 35 C with the sleeve, to confirm the 2.75 N·m and 8.33 N·m curves the controller now uses. Any actuator ordering or stock check is for the fabricator.
- **HIL bring-up:** fill the AK45-10 and DM-J6248P MIT ranges from the maker manuals and the Dynamixel current-per-torque map, write the bus transports, and run with the robot on a stand and the e-stop in hand. Nothing here buys or connects anything.

## How to run

    python3 sim/mujoco/fidelity.py --convert IN.xml SIZE OUT.xml
    PASS8_WORK=... PASS8_MODELS=... python3 sim/mujoco/fidelity.py --practice --procs 2 --budget-min 30   # practice sets only

    FID_RESUME=... FID_RESULTS=... python3 sim/mujoco/fidelity.py --practice-caps   # controller caps + first re-tune, practice sets only
    FID_RESUME=... FID_RESULTS=... python3 sim/mujoco/fidelity.py --search-caps --rounds 4 --budget-min 32   # wider capped search

## Open items

- A hand sim, for upgrade 6.
- RSU ankle walks with the upgrades, after the RSU ankle passes practice walks at all.
- A DECISIONS.md entry when the branch merges (DECISIONS is append-only on main, so it is not written on the branch).
- Bay collision geoms for the RSU sim (pick 1).
