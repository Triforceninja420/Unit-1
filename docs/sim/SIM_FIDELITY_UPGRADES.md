# SIM_FIDELITY_UPGRADES.md — sim fidelity upgrades 1–8 (branch sim-fidelity-2026-12-11)

Written 2026-12-11 (PT) by Jade for Craig's request on the voice call at about 5:20 PM PT: implement the eight ranked sim fidelity upgrades in order, re-tune on practice sets only, and do not push to main without Craig's go. **Everything here lives on the branch sim-fidelity-2026-12-11. It is not merged.** All numbers are MuJoCo sim ESTIMATES unless a source is given.

Code: `sim/mujoco/fidelity.py` (upgrades 1–7 and the practice runner), `sim/mujoco/hil.py` (upgrade 8), tests in `test/sim/test_sim_fidelity.py`, results in `sim/mujoco/results/sim_fidelity_practice.json`. The upgrades are **opt-in**: `sim/mujoco/build_model.py`, `sim/mujoco/harness.py` and the pass-8 walks of record are unchanged. A built model gets upgrades 1, 2, 4 and 7 through `fidelity.convert()`, and a robot gets 3 and 4 through `fidelity.install()`.

## Summary

| # | Upgrade | Status | What changed |
| :--- | :--- | :--- | :--- |
| 1 | Realistic friction | Done | Per-surface static friction from the UF EML2322L table replaces 1.0 on every geom: silicone soles, toes and kneel pad 0.85 on concrete and 0.95 on wood; shins, forearms and other skin-over-shell surfaces 0.60 / 0.70. Configurable per surface and per floor. |
| 2 | Kneel pad and soft contact | Done | A silicone kneel pad over the two front RSU bays at M, HD-M, L and HD. Soft contact (solref / solimp from the skin modulus and thickness) on shins, forearms and the pad. |
| 3 | Motor model | Done, wired to JAD-101 | Torque at speed from JAD-101's published curves (`sim/torque_budget_realistic.py`), efficiency, continuous rating and winding temperature with derating, hip rotor inertia as armature. |
| 4 | Backlash and joint friction | Done | Datasheet backlash plus Coulomb frictionloss and viscous loss on knees and hips, and on the RSU ankle when the model has it. |
| 5 | Randomized physics | Done, practice only | Friction, mass, motor strength, command latency and pad stiffness. A guard refuses every held-out set by name and by content. |
| 6 | Hand tendon stretch and sheath friction | **Gated, inactive** | Parameter block and capstan / stretch functions only. No hand sim exists, so nothing runs. |
| 7 | Pad stiffness and damping | Done (literature), measurement slots open | Dragon Skin 10 modulus from Shore 10A. The damping ratio stays 1.0 because no loss factor is published. The fabricator's measured values plug in. |
| 8 | Hardware-in-the-loop | **Scaffold only** | Sim / real switch, driver frame builders for the AK45-10, the Dynamixels and the DM-J6248P. No hardware call can run by accident. |

**Headline (practice sets only):** with upgrades 1–4 and 7 on, and JAD-101's realistic motor curves, practice passes drop from **147/180** to **75/180**. With the same upgrades but the old straight-line motor ratings they are 138/180. So the motor curves cause most of the drop, chiefly the MX-64AT hip pitch: its performance graph tops out at 2.75 N·m at 11.5 V, against the 5.72 N·m stall rating the controller still reads. HD-M and L lose every level walk. The kneel pad as placed touches the floor in every walk at M through HD (pick 1 below).

## 1. Friction

- **Values:** from the UF EML2322L "Friction Coefficient Summary Table" (static, dry; https://web.mae.ufl.edu/designlab/Class%20Projects/Background%20Information/Friction%20coefficients.htm): soft rubber on dry concrete 0.85 and on dry wood 0.95; hard rubber 0.6 and 0.7.
- **Surface dependence:** L. Jakobsen (2023), *Elastomer Friction – Fundamental and Footwear Research*, PhD thesis, DTU Construct (https://backend.orbit.dtu.dk/ws/portalfiles/portal/331584111/PhD_Thesis_Lasse_Jakobsen.pdf). It finds outsole friction "much affected by the counter surface, contaminants and sliding velocity". That is why the value is a per-surface, per-floor setting (`FRICTION_TABLE`, `friction_for(surface, floor, overrides)`) and why upgrade 5 randomizes it. No number is taken from the thesis.
- **Surface classes (ESTIMATE, Jade's call for Craig's review):** silicone soles, toes and the kneel pad are soft rubber. Shins, forearms and every other shell are the hard-rubber row: skin over a printed shell, and the lower value is the conservative choice for slips in get-ups.
- **How it is applied:** MuJoCo combines two geoms' friction with max(). The floor geom is set to 0.30, below every robot value, so each contact uses the robot surface's value. The existing floor-friction runs (the ×mu perturbations and FLOOR_TUNE's "absolute" mu 0.45 and 0.35) scale every geom. With the upgrade on, they act as slipperiness factors on top of the table value: 0.85 × 0.45 = 0.38 on the sole. This makes them harder than before (Jade's call for Craig's review).

## 2. Kneel pad and soft contact

- **Kneel pad (Craig 4:21 PM PT, pick A, option 1):** at M, HD-M, L and HD, one box per bay over the front face of both DM-J6248P bays. The bay centres come from `rsu_ankle.chains` with the 4 mm cranks. The pad is 10 mm thick, 68.5 mm wide (bay half length 34.25 mm) and 80 mm tall (motor OD 76 mm plus 2 mm overhang). **The thickness and overhang are ESTIMATES: the pad is not sized in any spec.** Its mass is Dragon Skin 10 at 1.07 g/cm³, 58.6 g per pad and four pads per robot. Friction 0.85; solref 0.0168 s at M (K = E·A/t = 226 kN/m); solimp width 6 mm (60 % of the thickness).
- **Floor clearance (finding):** standing at the pass-8 stance, the lower-bay pad's lowest point is **21.4 mm (M), 30.8 mm (HD-M), 31.0 mm (L) and 33.8 mm (HD)** above the floor. It sits about 100 mm ahead of the toes. In the walks it touched the floor in every one of the 72 pad-on walks at M through HD (36 with each motor model) runs, and none of those runs passed (table in the results section). The bare lower bay sits about 2 mm higher than the pad's lowest point. The RSU sim (`docs/sim/PARALLEL_ANKLE_SIM.md`) models the bays as mass only, not as colliders, so the same contact risk exists without the pad. The walking comparison below therefore uses the model set **without** the pad (`MODEL_CFGS["nopad"]`), and the pad set is reported separately.
- **Soft contact on shins and forearms (ESTIMATE):** skin thickness by class (`sim/variants.py`: Standard 3.4 mm at S / M / L, Heavy 5 mm at HD-*), E = 0.41 MPa (section 7), a 30 mm contact patch along the segment (ESTIMATE), K = E·A/t mapped to solref = 8 / √K s (the soles' calibrated `pad_alpha`, `walk_mode_model.EST`). That gives 0.0222 s at M, against the 0.02 s default. The solimp width is 60 % of the skin thickness, so contact bottoms out on the shell. The sole pads keep the solref of `walk_mode_model.hybrid_foot`.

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

## Jade's calls for Craig's review

1. Upgrades are opt-in. The walks of record and every result on main are unchanged.
2. Material classes: soles, toes and kneel pad are soft rubber; shins, forearms and shells are hard rubber (the conservative choice).
3. The floor geom at 0.30, so the robot surface's value sets each contact. The FLOOR_TUNE "absolute mu" floors become slipperiness factors.
4. Kneel pad thickness 10 mm and overhang 2 mm (estimates). The walking comparison excludes the pad because of the floor-contact finding.
5. Frictionloss at 2 % of stall and viscous loss at 0.005 × stall (estimates until bench data exists).
6. The baseline is reused from `sim/mujoco/results/parallel_ankle_sim.json` and spot-checked, not re-run.
7. Re-tune keys: adm_lim, adm_tau, k_xi, ankle_budget, hip_d and e_max at ×0.85–1.15, and t_min at ×0.95–1.05. Practice subset only. A candidate is adopted only if it beats the pass-8 pick.

## Picks for Craig (design choices)

1. **Kneel pad versus floor clearance.** As placed over the front bays, the lower pad is 21–34 mm off the floor standing and touched the floor in every walk at M through HD. (1) Keep the front stack and pad as drawn. (2) Pad the upper bay only and keep the lower bay's front flush, with no pad standing proud. (3) Raise the lower bay in the front stack so it clears the floor through the gait. **[3]**: the bare lower bay is only about 2 mm higher than the pad, so (2) does not remove the contact.
2. **Kneel pad at S and HD-S.** The J6248P front stack is there too, but no pad was specified. (1) Add it. (2) Leave it out. **[1]**, for the same kneeling contact.
3. **Next re-tune.** (1) Tell the controller JAD-101's caps (hip pitch 2.75 N·m, hip roll 8.33 N·m) and re-tune on practice sets. (2) Keep gains as they are until hardware changes. **[1]**: the hip pitch cap is what JAD-101 asks every sim job to use.
4. **Merging.** (1) Merge the branch as opt-in code (no result on main changes). (2) Hold it on the branch. **[1]**, once CI is green and after your review.

## For the fabricator

- **Pad stiffness (indentation):** for each pad type (sole heel, sole forefoot, kneel pad, shin skin over shell, forearm skin over shell), cast a coupon at production thickness on a rigid backing. Press a 20 mm flat indenter in 0.5 mm steps to 60 % of the thickness, logging force with a load cell or kitchen scale. Do three cycles at about 1 mm/s and record K as the slope over 10–40 % strain, in N/m for the stated patch area. Enter it as `MEASURED_PAD[name] = {"K_n_per_m": K}`.
- **Pad damping (drop test):** drop a 1 kg flat mass from 20 mm onto the coupon, filmed at ≥ 240 fps or logged with an accelerometer. Restitution e = √(rebound height / drop height), and ζ ≈ −ln e / √(π² + ln² e). Enter it as `"dampratio": ζ`.
- **Friction:** on a tilting plate covered with the target floor (sealed concrete, wood), find the angle at which a weighted sole coupon slides, for each surface class: μ = tan(angle). Replace the table values through `friction_overrides`.
- **Backlash and joint friction:** per joint type on the bench (`docs/BENCH_PROCEDURES.md` B20 free-motion load), measure output play with a dial indicator and the breakaway torque. Replace `JOINT_LOSS`.
- **Motor thermal time constant:** hold the continuous torque on the bench under the sleeve and log the internal temperature register over time. Fit the time constant (replaces the 300 s estimate).
- **Kneel pad sizing and bay clearance:** depend on pick 1.
- **HIL bring-up:** fill the AK45-10 and DM-J6248P MIT ranges from the maker manuals and the Dynamixel current-per-torque map, write the bus transports, and run with the robot on a stand and the e-stop in hand. Nothing here buys or connects anything.

## How to run

    python3 sim/mujoco/fidelity.py --convert IN.xml SIZE OUT.xml
    PASS8_WORK=... PASS8_MODELS=... python3 sim/mujoco/fidelity.py --practice --procs 2 --budget-min 30   # practice sets only

## Open items

- A hand sim, for upgrade 6.
- RSU ankle walks with the upgrades, after the RSU ankle passes practice walks at all.
- A DECISIONS.md entry when the branch merges (DECISIONS is append-only on main, so it is not written on the branch).
- Bay collision geoms for the RSU sim (pick 1).
