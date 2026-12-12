# WALK_MODE_PASS3.md — Walk pass 3: 20 mm stage clearance as a hard rule, a rated-torque controller pass, speed targets and actuator requirements (full silicone body headline)

*Jade, Dec 10 2026 (PT). Craig's picks on the call at 2:51 PM PT, the speed goal at 3:00 PM PT, the 40.82 kg cap at 3:02 PM PT, the full silicone body as the primary configuration at 3:29 PM PT, and skin-on at human speeds as the goal at 3:30 PM PT (`docs/DECISIONS.md`). Sim results: `sim/mujoco/results/walk_mode_pass3_results.json`. Paper study: `sim/walk_speed_requirements.py`, data in `sim/mujoco/results/walk_speed_requirements.json`. **Every number is a MuJoCo sim ESTIMATE or a paper ESTIMATE; nothing here is measured on hardware.** No hardware changed: same models as pass 2 (`retired/docs/sim/WALK_MODE_PASS2.md`), same servos, 2.5:1 ankle pitch stage kept. This page sets requirements only; part picks, prices and sourcing are for the fabricator (section 9).*

## 1. Summary

| Item | Result (sim or paper ESTIMATE) |
|---|---|
| Pick 1: gear stage kept, 20 mm stage clearance a hard rule | Every turn and walk search now counts a run as passing only if the stage envelope stays at least 20 mm from the other leg and the ground. All six pass-3 turns hold 8/8 robust and 4–6/6 held-out, with the minimum clearance 39.5–50.2 mm (+19.5 to +30.2 mm over the rule). **L's 90° turn**, re-verified: the pass-2 turn of record holds only 4/8 robust (2/6 held-out) with 33.7 mm (+13.7 mm), and the pass-2 fastest L turn has only +1.8 mm. The pass-3 L turn (0.790 s against the 0.886 s bar) holds 8/8 and 6/6 with **48.6 mm (+28.6 mm)**. **Full silicone body (headline)**, with its own turn settings: S, HD-S and M hold 8/8 and 6/6 (51.5–55.9 mm); HD-M 6/8 and 4/6 (50.3 mm); L 8/8 and 3/6 at 36.7 mm (**+16.7 mm**), 0.718 s; HD has no full-body turn yet (0/8). |
| Pick 2: smarter controller, no hardware change | **Robustness up, speed not, and the servos are still over stall.** Full silicone body: 8/8 robust under the 20 mm rule at S, HD-S, M and HD, 7/8 at HD-M and L; slowest held run 0.157 (HD-M) to 0.339 m/s (HD-S), 30–68 % of the slow bar. Baseline skin: 8/8 at five sizes and 7/8 at L, 0.237–0.292 m/s (46–58 %), where pass 2 had 6–8/8. On the rated-torque servo model (damping inside the clip), which is what a real servo can do, **no walk holds**: 0–1/8 at every size, in both skin configurations. On the pass-2 servo model the hip pitch, knee and hip roll still peak at 1.07–1.65 × stall. **Goal not met**: all sizes robust 8/8 with the servos under stall. Pass 3 got 8/8 at most sizes, but not under stall. |
| Pick 3: slow-walk bars unchanged | S 0.483, HD-S 0.501, M 0.517, HD-M 0.534, L 0.55, HD 0.55 m/s (`sim/mujoco/dcm_basic.py` `bars()`, unchanged; `test/sim/test_walk_speed_requirements.py` pins them). Gap per size in section 4. |
| Full silicone body (Craig 3:29 PM PT) | The headline configuration in sections 3 to 6. The baseline skin is the second column. |
| Speed targets (Craig 3:00 / 3:30 PM PT) | Skin-on normal walk 0.61–0.81 m/s and run 1.78–2.03 m/s per size (human 1.2–1.4 and 3.5 m/s, Froude-scaled; Jade's call for Craig's review). |
| Actuator study | Normal walk (full body): today's torques mostly suffice, but the hip pitch needs about 1.75–2× and the ankle 3.1–3.6× today's no-load speed, and the hip pitch peaks 4.9–8.5× over its continuous rating. Run: about 1.1–4.3× today's torques at 1.3–5.9× the speeds; it fits the 40.82 kg cap only with leg actuators of at least 71–110 W/kg (full body). Bare chassis with the same skin-on-sized actuators: about 5 % faster than the target (section 6.5). |
| Normal-walk progress (sim) | The slowest held full-body walk reaches 23–54 % of the low end of the normal-walk target (baseline skin 36–46 %). The sim walk is limited by the gait planner, not the actuators (section 3.6). Table in section 4. |

## 2. Pick 1: 20 mm stage clearance as a hard rule; L's 90° turn

The 2.5:1 ankle pitch stage is kept (drawn beside the ankle on the lateral side, D9). Its envelope (output gear cylinder and plate box, read from `bom/ankle_joint.py`) is tracked against the other leg's foot, toes, shank and stage and against the ground every fourth control tick. Every pass-3 search (turn and walk) **rejects a candidate if any of its training runs comes closer than 20 mm**, and the final evaluations report the minimum over the robust and held-out runs.

**Pass-2 turns of record, re-verified under the rule** (3 noise seeds, the 8 robustness perturbations and 6 held-out runs: noise seeds 5 and 6, knee ×0.98 / ×1.02, friction ×0.6, mass +5 %):

| Size | Duration s (bar) | Seeds | Robust (of 8) | Held-out (of 6) | Min clearance mm | Margin over 20 mm | Yaw range deg | Peak delivered / stall: hip pitch / knee / hip roll / ankle pitch |
|---|---|---|---|---|---|---|---|---|
| S of_record | 0.716 (0.777) | 3/3 | 8/8 | 6/6 | 38.0 | +18.0 | 92-95 | 1.17 / 0.67 / 0.87 / 0.98 |
| HD-S of_record | 0.510 (0.806) | 3/3 | 6/8 | 3/6 | 47.2 | +27.2 | 74-91 | 1.30 / 0.76 / 1.00 / 1.20 |
| M of_record | 0.802 (0.833) | 3/3 | 8/8 | 5/6 | 35.4 | +15.4 | 88-107 | 1.31 / 0.75 / 1.06 / 1.03 |
| HD-M of_record | 0.854 (0.860) | 3/3 | 7/8 | 6/6 | 49.5 | +29.5 | 85-113 | 1.28 / 0.98 / 1.20 / 0.98 |
| L fastest_clearance_aware | 0.748 (0.886) | 3/3 | 8/8 | 6/6 | 21.8 | +1.8 | 88-98 | 1.38 / 1.33 / 1.48 / 1.20 |
| L of_record | 0.824 (0.886) | 3/3 | 4/8 | 2/6 | 33.7 | +13.7 | 107-139 | 1.42 / 1.33 / 1.47 / 1.19 |
| HD of_record | 0.804 (0.886) | 3/3 | 7/8 | 6/6 | 31.7 | +11.7 | 80-96 | 1.47 / 1.24 / 1.23 / 1.15 |

**Pass-3 turns** (searched with the rule, trained on seeds 0–2, knee ±1 %, friction ×0.7 and mass +3 %; baseline-skin models):

| Size | Duration s (bar) | Seeds | Robust (of 8) | Held-out (of 6) | Min clearance mm | Margin over 20 mm | Yaw range deg | Peak delivered / stall: hip pitch / knee / hip roll / ankle pitch |
|---|---|---|---|---|---|---|---|---|
| S pass3 | 0.648 (0.777) | 3/3 | 8/8 | 6/6 | 39.9 | +19.9 | 93-99 | 1.20 / 0.74 / 0.83 / 1.10 |
| HD-S pass3 | 0.658 (0.806) | 3/3 | 8/8 | 6/6 | 50.2 | +30.2 | 85-99 | 1.05 / 0.72 / 1.11 / 1.03 |
| M pass3 | 0.776 (0.833) | 3/3 | 8/8 | 5/6 | 44.8 | +24.8 | 92-113 | 1.20 / 0.93 / 1.30 / 1.10 |
| HD-M pass3 | 0.778 (0.860) | 3/3 | 8/8 | 4/6 | 42.7 | +22.7 | 83-114 | 1.25 / 1.17 / 1.15 / 1.11 |
| L pass3 | 0.790 (0.886) | 3/3 | 8/8 | 6/6 | 48.6 | +28.6 | 86-92 | 1.14 / 1.06 / 1.42 / 1.17 |
| HD pass3 | 0.834 (0.886) | 3/3 | 8/8 | 5/6 | 39.5 | +19.5 | 86-104 | 1.31 / 1.19 / 1.36 / 1.17 |

**The baseline-skin turn settings rerun on the full silicone body** (the same settings, full-body models): they hold only at S. The heavier legs and the stiffer hip sleeves under-rotate the turn (43–89° at M, HD-M, L and HD) or over-rotate and fall (HD-S, 96–101°), and the HD-M turn passes 8.1 mm from the stage, so the full body needs its own turn settings:

| Size | Duration s (bar) | Seeds | Robust (of 8) | Held-out (of 6) | Min clearance mm | Margin over 20 mm | Yaw range deg | Peak delivered / stall: hip pitch / knee / hip roll / ankle pitch |
|---|---|---|---|---|---|---|---|---|
| S pass3 | 0.648 (0.777) | 3/3 | 8/8 | 6/6 | 38.9 | +18.9 | 89-99 | 1.25 / 0.79 / 0.95 / 1.01 |
| HD-S pass3 | 0.658 (0.806) | 0/3 | 1/8 | 2/6 | 50.3 | +30.3 | 96-101 | 1.16 / 0.82 / 1.16 / 1.16 |
| M pass3 | 0.776 (0.833) | 0/3 | 1/8 | 0/6 | 41.0 | +21.0 | 68-89 | 1.28 / 0.76 / 1.28 / 1.04 |
| HD-M pass3 | 0.778 (0.860) | 0/3 | 0/8 | 0/6 | 8.1 | -11.9 | 66-76 | - / - / - / - |
| L pass3 | 0.790 (0.886) | 0/3 | 0/8 | 0/6 | 29.8 | +9.8 | 49-84 | 1.15 / 1.17 / 1.27 / 1.24 |
| HD pass3 | 0.834 (0.886) | 0/3 | 0/8 | 0/6 | 55.3 | +35.3 | 43-64 | 1.41 / 1.32 / 1.36 / 1.10 |

**Pass-3 turns searched on the full silicone body (headline)** (same rule and training set, 6 generations × 24, full-body models):

| Size | Duration s (bar) | Seeds | Robust (of 8) | Held-out (of 6) | Min clearance mm | Margin over 20 mm | Yaw range deg | Peak delivered / stall: hip pitch / knee / hip roll / ankle pitch |
|---|---|---|---|---|---|---|---|---|
| S pass3 | 0.578 (0.777) | 3/3 | 8/8 | 6/6 | 55.9 | +35.9 | 86-96 | 1.23 / 0.93 / 0.86 / 1.16 |
| HD-S pass3 | 0.586 (0.806) | 3/3 | 8/8 | 6/6 | 52.5 | +32.5 | 87-99 | 1.28 / 0.87 / 1.13 / 1.15 |
| M pass3 | 0.608 (0.833) | 3/3 | 8/8 | 6/6 | 51.5 | +31.5 | 93-101 | 1.13 / 0.93 / 1.14 / 1.01 |
| HD-M pass3 | 0.804 (0.860) | 3/3 | 6/8 | 4/6 | 50.3 | +30.3 | 52-102 | 1.18 / 1.27 / 1.14 / 0.96 |
| L pass3 | 0.718 (0.886) | 3/3 | 8/8 | 3/6 | 36.7 | +16.7 | 82-102 | 1.58 / 1.44 / 1.43 / 1.23 |
| HD pass3 | 0.500 (0.886) | 0/3 | 0/8 | 0/6 | 69.7 | +49.7 | 61-70 | - / - / - / - |

**Reading the full-body turns.** With their own settings, the full-body turns hold 8/8 robust and 6/6 held-out at S, HD-S and M, with 51.5–55.9 mm clearance, and they are faster than the baseline-skin turns (0.578–0.608 s against bars of 0.777–0.833 s). HD-M holds 6/8 and 4/6 at 50.3 mm (yaw 52–102°, so it under-rotates in some runs). L holds 8/8 robust but only 3/6 held-out, at 36.7 mm (+16.7 mm). **HD has no full-body turn**: no candidate in the 6 × 24 search held a single training run; the best one stops at 61–70° of yaw. The HD full-body turn needs a larger search or a slower turn (`docs/OPEN_FLAGS.md` B17).

**L margin.** The pass-3 L turn keeps 48.6 mm (+28.6 mm), up from 33.7 mm (+13.7 mm) for the turn of record, and it is the first L turn to hold every robust and held-out run (the turn of record over-rotates to 107–139° and falls in 4 of 8 robust runs). It takes 0.790 s, against 0.824 s before and the 0.886 s bar. The pass-2 fastest L turn (0.748 s) has only +1.8 mm and is not adopted. **On the full silicone body (headline)**, the searched L turn takes 0.718 s with 36.7 mm (**+16.7 mm**) over all its runs, 8/8 robust but 3/6 held-out, so the full-body L turn is not yet robust on the held-out set. Turn torques are on the pass-2 servo model: the hip pitch and hip roll still peak 1.05–1.58 × stall there (section 3.1).

## 3. Pick 2: the controller, planned against the rated servo torque

### 3.1 Two servo models

The pass-2 harness servo clips the commanded torque on the torque-speed line, but the implicit joint damping (kv × joint speed) sits **outside** the clip. A walk can therefore draw 1.1–1.7 × stall at the hip pitch and knee, which a real servo cannot (`docs/sim/WALKING_CONTROLLER.md` already says so). Pass 3 adds a **rated-torque servo model**: the damping goes inside the clip at the six leg joints, so the delivered torque never exceeds the torque-speed line. Moving it on every joint went unstable in the trunk (NaN at DOF 13), so the arms and trunk keep the pass-2 model.

### 3.2 What changed in the controller (no hardware change)

- **Swing profile** (`sim/mujoco/dcm_walk.py` `trap_profile`, parameter `swing_shape`): a trapezoidal-velocity swing whose peak foot speed is 1 / (1 − a) × the mean, against 1.875 × for the pass-2 minimum-jerk swing. With min-jerk, the swing hip pitch runs at up to 0.83 × its no-load speed, where the MX-64AT has little torque left (swing tracking error p50 13°, p90 35°). The default stays 0 (min-jerk), so pass-2 results do not change.
- **Ankle authority** (`ankle_budget`, 0.4–0.95 of the 11.65 N·m geared ankle) and step length up to 1.4 × the planned step are searched.
- **Robust-first ranking.** A candidate counts only if all six training runs hold (two noise seeds, knee ×0.99 / ×1.01, friction ×0.7, mass +3 %) and the stage clearance stays ≥ 20 mm. Then a lower peak torque wins (hip pitch, knee, hip roll and ankle pitch peak ≤ 1.0 × stall), then speed. Searches: 8 generations × 32 at the baseline skin and 6 × 24 on the full body, seeded with the pass-2 bests.

### 3.3 Results: full silicone body (headline)

| Size | Full body m/s (min over held runs) | % of slow bar | Robust (of 8) | Held-out (of 6) | Peak delivered / stall: hip pitch / knee / hip roll / ankle pitch | Min stage clearance, held runs mm | Runs under 20 mm |
|---|---|---|---|---|---|---|---|
| S (pass-2 servo) | 0.239 | 50 | 8/8 | 3/6 | 1.26 / 1.31 / 1.25 / 1.20 | 94.1 | none |
| S (rated-torque servo) | 0.000 | 0 | 0/8 | 0/6 | - / - / - / - | - | none |
| HD-S (pass-2 servo) | 0.339 | 68 | 8/8 | 4/6 | 1.29 / 1.34 / 1.38 / 1.26 | 68.6 | none |
| HD-S (rated-torque servo) | 0.000 | 0 | 0/8 | 0/6 | - / - / - / - | - | none |
| M (pass-2 servo) | 0.297 | 57 | 8/8 | 5/6 | 1.23 / 1.46 / 1.14 / 1.02 | 75.5 | none |
| M (rated-torque servo) | 0.000 | 0 | 0/8 | 0/6 | - / - / - / - | - | none |
| HD-M (pass-2 servo) | 0.157 | 30 | 7/8 | 6/6 | 1.65 / 1.60 / 1.36 / 1.23 | 6.9 | mass_+3pct |
| HD-M (rated-torque servo) | 0.000 | 0 | 0/8 | 0/6 | - / - / - / - | - | none |
| L (pass-2 servo) | 0.231 | 42 | 7/8 | 5/6 | 1.26 / 1.45 / 1.31 / 1.20 | 52.9 | none |
| L (rated-torque servo) | 0.000 | 0 | 0/8 | 0/6 | - / - / - / - | - | none |
| HD (pass-2 servo) | 0.245 | 44 | 8/8 | 6/6 | 1.26 / 1.30 / 1.27 / 1.20 | 38.0 | none |
| HD (rated-torque servo) | 0.217 | 39 | 1/8 | 0/6 | 1.00 / 1.00 / 1.00 / 1.00 | 36.7 | none |

### 3.4 Results: baseline skin (second column), with the pass-2 bests for comparison

Pass-3 bests:

| Size | Baseline skin m/s (min over held runs) | % of slow bar | Robust (of 8) | Held-out (of 6) | Peak delivered / stall: hip pitch / knee / hip roll / ankle pitch | Min stage clearance, held runs mm | Runs under 20 mm |
|---|---|---|---|---|---|---|---|
| S (pass-2 servo) | 0.282 | 58 | 8/8 | 4/6 | 1.31 / 1.35 / 1.07 / 1.26 | 96.3 | none |
| S (rated-torque servo) | 0.000 | 0 | 0/8 | 0/6 | - / - / - / - | - | none |
| HD-S (pass-2 servo) | 0.290 | 58 | 8/8 | 5/6 | 1.47 / 1.36 / 1.19 / 1.21 | 67.2 | none |
| HD-S (rated-torque servo) | 0.000 | 0 | 0/8 | 0/6 | - / - / - / - | - | none |
| M (pass-2 servo) | 0.237 | 46 | 8/8 | 5/6 | 1.29 / 1.32 / 1.23 / 1.05 | 85.0 | none |
| M (rated-torque servo) | 0.000 | 0 | 0/8 | 0/6 | - / - / - / - | - | none |
| HD-M (pass-2 servo) | 0.279 | 52 | 8/8 | 6/6 | 1.33 / 1.28 / 1.31 / 1.19 | 59.3 | none |
| HD-M (rated-torque servo) | 0.000 | 0 | 0/8 | 0/6 | - / - / - / - | - | none |
| L (pass-2 servo) | 0.292 | 53 | 7/8 | 6/6 | 1.26 / 1.43 / 1.22 / 1.10 | 80.0 | none |
| L (rated-torque servo) | 0.276 | 50 | 1/8 | 0/6 | 1.00 / 1.00 / 1.00 / 0.95 | 93.2 | none |
| HD (pass-2 servo) | 0.271 | 49 | 8/8 | 6/6 | 1.25 / 1.24 / 1.14 / 1.18 | 50.0 | none |
| HD (rated-torque servo) | 0.233 | 42 | 1/8 | 2/6 | 1.00 / 1.00 / 1.00 / 1.00 | 65.2 | none |

Pass-2 bests on the same evaluation:

| Size | Pass-2 best m/s (min over held runs) | % of slow bar | Robust (of 8) | Held-out (of 6) | Peak delivered / stall: hip pitch / knee / hip roll / ankle pitch | Min stage clearance, held runs mm | Runs under 20 mm |
|---|---|---|---|---|---|---|---|
| S (pass-2 servo) | 0.255 | 53 | 7/8 | 6/6 | 1.30 / 1.32 / 1.20 / 1.26 | 96.0 | none |
| S (rated-torque servo) | 0.000 | 0 | 0/8 | 0/6 | - / - / - / - | - | none |
| HD-S (pass-2 servo) | 0.290 | 58 | 7/8 | 3/6 | 1.65 / 1.71 / 1.30 / 1.21 | 73.1 | none |
| HD-S (rated-torque servo) | 0.264 | 53 | 1/8 | 2/6 | 1.00 / 1.00 / 1.00 / 1.00 | 45.4 | none |
| M (pass-2 servo) | 0.272 | 53 | 6/8 | 4/6 | 1.27 / 1.65 / 1.28 / 1.06 | 94.5 | none |
| M (rated-torque servo) | 0.265 | 51 | 3/8 | 3/6 | 1.00 / 1.00 / 1.00 / 1.00 | 86.0 | none |
| HD-M (pass-2 servo) | 0.288 | 54 | 7/8 | 6/6 | 1.59 / 1.49 / 1.41 / 1.18 | 58.3 | none |
| HD-M (rated-torque servo) | 0.000 | 0 | 0/8 | 0/6 | - / - / - / - | - | none |
| L (pass-2 servo) | 0.287 | 52 | 8/8 | 6/6 | 1.37 / 1.49 / 1.22 / 1.09 | 78.2 | none |
| L (rated-torque servo) | 0.277 | 50 | 1/8 | 2/6 | 1.00 / 1.00 / 1.00 / 1.00 | 78.4 | none |
| HD (pass-2 servo) | 0.267 | 49 | 6/8 | 6/6 | 1.30 / 1.54 / 1.23 / 1.24 | 70.6 | none |
| HD (rated-torque servo) | 0.191 | 35 | 2/8 | 0/6 | 1.00 / 1.00 / 1.00 / 1.00 | 52.6 | none |

### 3.5 Reading it

- **Robustness improved.** Robust-first ranking with the clearance rule built into the search lifts the baseline skin from 6–8/8 (pass 2) to 8/8 at S, HD-S, M, HD-M and HD and 7/8 at L (seed 4), with 4–6/6 held-out. On the full body: 8/8 at S, HD-S, M and HD; HD-M 7/8, because one robust run (mass +3 %) passes 6.9 mm from the stage, so that walk breaks the rule and is **not adopted**; L 7/8 (it falls at noise seed 4, and in the held-out set at mass +5 %).
- **Speed did not improve.** Baseline skin: 0.237–0.292 m/s, against pass-2 bests of 0.255–0.290 m/s on the same evaluation. Full body: HD-S is the fastest at 0.339 m/s (68 % of its bar), M 0.297 (57 %), S 0.239, HD 0.245, L 0.231, HD-M 0.157 m/s. The pass-2 full-body search speeds were 0.218–0.283 m/s on a 3-seed minimum.
- **Torque: not under stall.** On the rated-torque model almost every walk falls within the first steps (only baseline L and HD and full-body HD hold one robust run of 8, at 0.217–0.276 m/s). The pass-3 walks lean on the damping torque that the pass-2 model lets through above stall, at the hip pitch and knee in particular. The p99 commanded torque runs at many times stall during swing because the PD gains saturate on tracking error. Ten of the twelve bests adopted the trapezoidal swing (`swing_shape` 0.13–0.25; full-body S 0, full-body L 0.05), but it did not bring the peaks under stall. A controller that holds on the rated-torque model needs lower-gain tracking with torque-aware feed-forward and a swing timed to the speed the hip can reach. That is the next controller step (section 10).
- **The 20 mm rule holds in every adopted walk**: the minimum clearance over held runs is 38.0–96.3 mm, except the full-body HD-M walk above.

### 3.6 Sim headroom with virtual actuators (no part picks)

These runs answer how much the sim walk would gain if the leg actuators were stronger or faster. They are a sim experiment only. The search is rerun on the full-body models with the hip pitch, knee, hip roll and ankle pitch given stall ×2, no-load speed ×2, or both, with step length up to 2 × planned (6 training runs, the pass-2 servo model):

| Size | Virtual actuators (sim only) | Search m/s (6-run min) | % of slow bar | Held (of 6) | Peak delivered / stall: hip pitch / knee / hip roll / ankle pitch | Swing shape |
|---|---|---|---|---|---|---|
| L | stall x2 and speed x2 | 0.234 | 42 | 6/6 | 1.18 / 1.13 / 1.16 / 0.99 | 0.05 |
| L | stall x2 | 0.238 | 43 | 6/6 | 1.13 / 1.15 / 1.22 / 0.68 | 0.05 |
| L | no-load speed x2 | 0.231 | 42 | 6/6 | 1.46 / 1.53 / 1.38 / 1.41 | 0.05 |
| S | stall x2 and speed x2 | 0.000 | 0 | 1/6 | 1.21 / 1.23 / 1.04 / 1.23 | 0.40 |
| S | stall x2 | 0.000 | 0 | 5/6 | 1.20 / 1.25 / 0.59 / 1.11 | 0.00 |
| S | no-load speed x2 | 0.000 | 0 | 3/6 | 1.27 / 1.34 / 1.19 / 1.37 | 0.05 |

**Reading it.** At L, doubling stall, no-load speed or both does not speed up the sim walk (0.231–0.238 m/s, against 0.231 m/s with today's actuators on the same search). The 2 × no-load case still draws 1.4–1.5 × stall. At S, no candidate held all six training runs within 5 generations × 24 with the longer steps allowed, so S gives no headroom answer this pass. The sim walk speed is limited by the gait planner and its tuning, not by actuator capability. This matches `docs/OPEN_FLAGS.md` B0 ("Basic is blocked by the walking gait and balance controller, not by an actuator"). The paper study in section 6 is therefore the guide for hardware, and the sim needs a better planner before it can confirm it.

## 4. Pick 3: slow-walk bars unchanged; the gap per size

The bars are the Basic tier's: 0.95 √(H / 1740) m/s, 70 % of the comfortable human speed (Fukuchi 2018, `sim/mujoco/baselines.py` BASIC), from `dcm_basic.bars()`. They are not changed. Gap = bar minus the slowest held run of the final evaluation (pass-2 servo model). The last three columns show how far the same walks get toward the skin-on normal-walk target of section 5.

| Size | Bar m/s | Full body m/s (% of bar) | Gap, full body m/s | Baseline skin m/s (% of bar) | Gap, baseline m/s | Normal-walk target m/s | Full body % of target low end | Baseline % of target low end |
|---|---|---|---|---|---|---|---|---|
| S | 0.483 | 0.239 (50 %) | 0.243 | 0.282 (58 %) | 0.201 | 0.61-0.71 | 39 % | 46 % |
| HD-S | 0.501 | 0.339 (68 %) | 0.162 | 0.290 (58 %) | 0.211 | 0.63-0.74 | 54 % | 46 % |
| M | 0.517 | 0.297 (57 %) | 0.220 | 0.237 (46 %) | 0.280 | 0.65-0.76 | 45 % | 36 % |
| HD-M | 0.534 | 0.157 (30 %) | 0.377 | 0.279 (52 %) | 0.255 | 0.67-0.79 | 23 % | 41 % |
| L | 0.550 | 0.231 (42 %) | 0.319 | 0.292 (53 %) | 0.258 | 0.70-0.81 | 33 % | 42 % |
| HD | 0.550 | 0.245 (44 %) | 0.305 | 0.271 (49 %) | 0.279 | 0.70-0.81 | 35 % | 39 % |

## 5. Speed targets per size (Jade's call for Craig's review)

Craig 3:00 PM PT: "it has a slow march. It needs to be able to sprint and walk normal speeds." Craig 3:30 PM PT: **skin on (the full silicone body) must move like a normal person**, so the targets below are set for the skin-on configuration. Skin off (bare chassis) is lighter and is reported as a second column (section 6.5).

**Rule (dynamic similarity, Alexander & Jayes 1983).** Two legs move alike at the same Froude number v² / (g l). A human hip height of 0.530 × 1740 mm = 922 mm (Winter's segment proportions; the repo's 1740 mm reference) and the robot leg (2 × link + ankle height, hip pitch axis to sole) give v_robot = v_human × √(l_robot / 922 mm). The robot legs are 0.258–0.336 of the human leg, so every human speed is multiplied by 0.51–0.58. The slow bar from `dcm_basic.bars()` (0.95 √(H / 1740)) lands on the same numbers within 0.003 m/s, because the leg is 0.530 H at every size.

- **Normal walk, target 1:** human 1.2–1.4 m/s. Bohannon 1997 (Age Ageing 26:15) puts comfortable gait at 1.27–1.46 m/s in adults; Craig's "normal speeds" is the lower half of that. The study sizes to 1.40 m/s.
- **Run with a flight phase, target 2 (the Basic-tier sprint):** human 3.50 m/s. Humans change from walking to running near Fr ≈ 0.5 (Hreljac 1993, MSSE 25:1158: preferred transition 2.06 m/s), and walking is impossible past Fr = 1 (Alexander 1989; Kram 1997; Usherwood 2005). 3.50 m/s is Fr = 1.35, so it **needs a flight phase**. It is also the slowest speed Schache et al. 2011 (MSSE 43:1260) measured joint moments and powers at, so the requirement uses measured human data instead of an extrapolation. A Basic-tier "sprint" at an easy jog is Jade's call: a full sprint (Schache 6.97 m/s, Fr 5.4) is listed as a reference for higher tiers only.

| Size | Leg mm | Slow bar m/s | Normal walk m/s | Run (flight) m/s | Sprint ref m/s | Full body kg | Baseline skin kg | Bare kg |
|---|---|---|---|---|---|---|---|---|
| S | 238 | 0.483 | 0.61-0.71 | 1.78 | 3.54 | 17.88 | 15.67 | 15.22 |
| HD-S | 256 | 0.500 | 0.63-0.74 | 1.84 | 3.67 | 19.34 | 16.61 | 15.86 |
| M | 273 | 0.517 | 0.65-0.76 | 1.91 | 3.80 | 19.97 | 16.81 | 16.23 |
| HD-M | 292 | 0.534 | 0.67-0.79 | 1.97 | 3.92 | 22.34 | 18.50 | 17.53 |
| L | 310 | 0.550 | 0.70-0.81 | 2.03 | 4.04 | 22.32 | 17.94 | 17.19 |
| HD | 310 | 0.550 | 0.70-0.81 | 2.03 | 4.04 | 23.79 | 19.29 | 18.19 |

## 6. Paper actuator-requirements study (full silicone body headline, baseline skin second)

**Requirements only, paper ESTIMATES.** Code: `sim/walk_speed_requirements.py`; data: `sim/mujoco/results/walk_speed_requirements.json` (CI checks that it is current). No part choice and no price is made here: those are for the fabricator (section 9).

### 6.1 Method

- **Human peak joint moments (N·m/kg).** Walking: Rao & Lewis 2025 (PMC12620131) hip extension, flexion and abduction at 1.25 m/s and at fast walking (0.76 / 0.87 at the slow bar, 0.97 / 0.97 at the normal walk; hip pitch takes the larger of extension and flexion); Kim et al. 2018 (PMC6109584) knee extension 0.62 / 0.65 / 0.76 at 1.01 / 1.34 / 1.68 m/s (0.62 at the slow bar, 0.76 at the normal walk); ankle plantarflexion 1.6 (Winter, the repo HUMAN reference) at every walking speed. Running: Schache 2011 at 3.50 m/s (hip extension 2.02, abduction 2.00, knee extension 3.12, ankle plantarflexion 2.94) and at 6.97 m/s (3.18 / 3.10 / 3.59 / 3.77); at 5.02 m/s for the top-speed branch.
- **Human peak joint powers (W/kg)** where a source gives them: walking ankle push-off 2–3 (repo HUMAN 1–2, some labs about 3); running Schache 2011 hip 3.80 / knee 7.72 / ankle 16.09 at 3.50 m/s and 17.41 / 13.03 / 37.10 at 6.97 m/s.
- **Joint speeds (ESTIMATE).** Peak joint speed = excursion ÷ phase time × π/2 (a half-sine), from textbook gait curves and the stride time (walking 1.25 / 1.05 s at the slow bar / normal walk; running 0.72 s at 3.50 m/s, 0.55 s at 6.97 m/s; Novacheck 1998, Gait Posture 7:77, for the running pattern).
- **Scaling to the robot:** moment × robot mass × (l_r / l_h); joint speed × √(l_h / l_r); power per kg × √(l_r / l_h).
- **Skin (Craig 3:29 PM PT).** Each configuration has its own mass: today's complete-high mass (`bom/mass_gaps.py`, baseline skin) plus the configuration's difference in the pass-2 walk-mode models (`sim/mujoco/walk_mode_model.py`). The full body adds +2.22 (S) to +4.50 kg (HD); the bare chassis is 0.45–1.10 kg lighter than the baseline. The sleeve torque at each joint (k × the gait excursion + c × the peak joint speed, the pass-2 Dragon Skin 10 tube model) is added to the joint moment.
- **Design margin 1.2×** on torque and power (the margin the ankle redesign study uses; Jade's call).
- **Check against today's servos as two corners**, because the peak moment comes in stance at low joint speed and the peak joint speed comes in swing at low torque: stall ≥ the required torque, and no-load speed ≥ 1.25 × the peak swing speed. The 1.25 leaves about 20 % of stall for the swing (ESTIMATE). Power capability (stall × no-load ÷ 4) ≥ the larger of that corner product and the measured human power.

### 6.2 Results at today's skin-on mass

**slow walk (Basic bar, milestone 1), full silicone body (headline)** at today's skin-on mass. Each cell: required peak torque N*m (of which sleeve) / required no-load rpm / required power capability W; today's servo as stall/required and no-load/required; baseline-skin torque in brackets.

| Size | Hip pitch | Hip roll | Knee | Ankle pitch |
|---|---|---|---|---|
| S | 4.4 (0.16) / 90 / 10; T x1.30, rpm x0.67 [3.7] | 4.9 (0.04) / 21 / 3; T x2.11, rpm x1.40 [4.2] | 3.5 (0.07) / 123 / 11; T x1.99, rpm x1.13 [3.0] | 8.9 (0.00) / 91 / 22; T x1.31, rpm x0.33 [7.8] |
| HD-S | 5.2 (0.23) / 86 / 12; T x1.11, rpm x0.70 [4.3] | 5.7 (0.06) / 20 / 3; T x1.81, rpm x1.45 [4.8] | 4.1 (0.11) / 119 / 13; T x1.70, rpm x1.17 [3.5] | 10.3 (0.00) / 88 / 24; T x1.13, rpm x0.34 [8.9] |
| M | 5.6 (0.19) / 84 / 12; T x1.02, rpm x0.72 [4.6] | 6.2 (0.05) / 19 / 3; T x1.65, rpm x1.50 [5.2] | 4.5 (0.10) / 115 / 14; T x1.55, rpm x1.21 [3.7] | 11.4 (0.00) / 85 / 26; T x1.02, rpm x0.35 [9.6] |
| HD-M | 6.8 (0.27) / 81 / 14; T x0.85, rpm x0.74 [5.4] | 7.5 (0.07) / 19 / 4; T x1.38, rpm x1.55 [6.1] | 5.4 (0.15) / 111 / 16; T x1.29, rpm x1.25 [4.4] | 13.6 (0.00) / 82 / 30; T x0.86, rpm x0.37 [11.2] |
| L | 7.1 (0.23) / 79 / 15; T x0.81, rpm x0.77 [5.5] | 7.9 (0.06) / 18 / 4; T x1.30, rpm x1.60 [6.3] | 5.7 (0.14) / 108 / 16; T x1.22, rpm x1.28 [4.5] | 14.4 (0.00) / 80 / 31; T x0.81, rpm x0.38 [11.6] |
| HD | 7.6 (0.30) / 79 / 16; T x0.75, rpm x0.77 [6.0] | 8.4 (0.07) / 18 / 4; T x1.22, rpm x1.60 [6.8] | 6.1 (0.17) / 108 / 17; T x1.14, rpm x1.28 [4.9] | 15.3 (0.00) / 80 / 33; T x0.76, rpm x0.38 [12.4] |

**normal walk (target 1), full silicone body (headline)** at today's skin-on mass. Each cell: required peak torque N*m (of which sleeve) / required no-load rpm / required power capability W; today's servo as stall/required and no-load/required; baseline-skin torque in brackets.

| Size | Hip pitch | Hip roll | Knee | Ankle pitch |
|---|---|---|---|---|
| S | 5.6 (0.19) / 120 / 18; T x1.02, rpm x0.50 [4.7] | 5.4 (0.04) / 25 / 3; T x1.89, rpm x1.18 [4.7] | 4.3 (0.08) / 160 / 18; T x1.63, rpm x0.87 [3.7] | 8.9 (0.00) / 108 / 33; T x1.31, rpm x0.28 [7.8] |
| HD-S | 6.6 (0.26) / 116 / 20; T x0.87, rpm x0.52 [5.4] | 6.3 (0.06) / 24 / 4; T x1.63, rpm x1.22 [5.4] | 5.0 (0.12) / 154 / 20; T x1.39, rpm x0.90 [4.2] | 10.3 (0.00) / 104 / 37; T x1.13, rpm x0.29 [8.9] |
| M | 7.2 (0.22) / 112 / 21; T x0.80, rpm x0.54 [5.8] | 7.0 (0.05) / 23 / 4; T x1.48, rpm x1.26 [5.8] | 5.5 (0.11) / 149 / 22; T x1.26, rpm x0.93 [4.6] | 11.4 (0.00) / 101 / 39; T x1.02, rpm x0.30 [9.6] |
| HD-M | 8.6 (0.31) / 108 / 24; T x0.67, rpm x0.56 [6.9] | 8.3 (0.07) / 22 / 5; T x1.24, rpm x1.30 [6.8] | 6.6 (0.16) / 145 / 25; T x1.05, rpm x0.96 [5.4] | 13.6 (0.00) / 98 / 45; T x0.86, rpm x0.31 [11.2] |
| L | 9.0 (0.26) / 105 / 25; T x0.63, rpm x0.57 [7.0] | 8.8 (0.06) / 22 / 5; T x1.17, rpm x1.34 [7.0] | 7.0 (0.15) / 140 / 26; T x1.00, rpm x0.99 [5.5] | 14.4 (0.00) / 95 / 47; T x0.81, rpm x0.32 [11.6] |
| HD | 9.7 (0.34) / 105 / 27; T x0.59, rpm x0.57 [7.6] | 9.4 (0.08) / 22 / 5; T x1.09, rpm x1.34 [7.6] | 7.5 (0.19) / 140 / 28; T x0.93, rpm x0.99 [6.0] | 15.3 (0.00) / 95 / 50; T x0.76, rpm x0.32 [12.4] |

**run with flight phase (target 2, Basic sprint), full silicone body (headline)** at today's skin-on mass. Each cell: required peak torque N*m (of which sleeve) / required no-load rpm / required power capability W; today's servo as stall/required and no-load/required; baseline-skin torque in brackets.

| Size | Hip pitch | Hip roll | Knee | Ankle pitch |
|---|---|---|---|---|
| S | 11.5 (0.25) / 153 / 46; T x0.50, rpm x0.39 [9.8] | 11.1 (0.05) / 43 / 13; T x0.92, rpm x0.67 [9.7] | 17.4 (0.10) / 251 / 114; T x0.40, rpm x0.55 [15.2] | 16.3 (0.00) / 179 / 175; T x0.72, rpm x0.17 [14.3] |
| HD-S | 13.4 (0.34) / 148 / 52; T x0.43, rpm x0.41 [11.3] | 13.0 (0.07) / 41 / 14; T x0.79, rpm x0.70 [11.1] | 20.3 (0.15) / 242 / 128; T x0.35, rpm x0.57 [17.3] | 18.9 (0.00) / 173 / 197; T x0.61, rpm x0.17 [16.3] |
| M | 14.7 (0.29) / 143 / 55; T x0.39, rpm x0.42 [12.1] | 14.3 (0.06) / 40 / 15; T x0.72, rpm x0.72 [12.0] | 22.3 (0.14) / 234 / 137; T x0.31, rpm x0.59 [18.7] | 20.9 (0.00) / 167 / 210; T x0.56, rpm x0.18 [17.6] |
| HD-M | 17.6 (0.42) / 139 / 64; T x0.32, rpm x0.43 [14.3] | 17.1 (0.09) / 39 / 17; T x0.60, rpm x0.74 [14.1] | 26.7 (0.20) / 226 / 158; T x0.26, rpm x0.61 [22.0] | 24.9 (0.00) / 162 / 243; T x0.47, rpm x0.19 [20.6] |
| L | 18.6 (0.34) / 134 / 65; T x0.31, rpm x0.45 [14.6] | 18.1 (0.07) / 38 / 18; T x0.57, rpm x0.77 [14.5] | 28.3 (0.18) / 220 / 163; T x0.25, rpm x0.63 [22.6] | 26.4 (0.00) / 157 / 250; T x0.44, rpm x0.19 [21.2] |
| HD | 19.9 (0.46) / 134 / 70; T x0.29, rpm x0.45 [15.8] | 19.3 (0.09) / 38 / 19; T x0.53, rpm x0.77 [15.6] | 30.2 (0.23) / 220 / 174; T x0.23, rpm x0.63 [24.3] | 28.2 (0.00) / 157 / 266; T x0.41, rpm x0.19 [22.8] |

**sprint reference (higher tiers only), full silicone body (headline)** at today's skin-on mass. Each cell: required peak torque N*m (of which sleeve) / required no-load rpm / required power capability W; today's servo as stall/required and no-load/required; baseline-skin torque in brackets.

| Size | Hip pitch | Hip roll | Knee | Ankle pitch |
|---|---|---|---|---|
| S | 18.1 (0.39) / 301 / 190; T x0.32, rpm x0.20 [15.5] | 17.2 (0.06) / 66 / 30; T x0.60, rpm x0.44 [15.0] | 20.1 (0.16) / 515 / 271; T x0.35, rpm x0.27 [17.5] | 20.9 (0.00) / 264 / 404; T x0.56, rpm x0.11 [18.3] |
| HD-S | 21.1 (0.53) / 290 / 213; T x0.27, rpm x0.21 [17.7] | 20.1 (0.09) / 63 / 33; T x0.51, rpm x0.46 [17.2] | 23.4 (0.24) / 497 / 305; T x0.30, rpm x0.28 [19.9] | 24.3 (0.00) / 254 / 454; T x0.48, rpm x0.12 [20.9] |
| M | 23.1 (0.45) / 281 / 227; T x0.25, rpm x0.21 [19.1] | 22.1 (0.07) / 61 / 35; T x0.46, rpm x0.47 [18.6] | 25.8 (0.22) / 481 / 325; T x0.27, rpm x0.29 [21.5] | 26.8 (0.00) / 246 / 484; T x0.43, rpm x0.12 [22.6] |
| HD-M | 27.7 (0.64) / 272 / 262; T x0.21, rpm x0.22 [22.5] | 26.4 (0.11) / 59 / 41; T x0.39, rpm x0.49 [21.8] | 30.8 (0.32) / 466 / 376; T x0.23, rpm x0.30 [25.3] | 32.0 (0.00) / 238 / 559; T x0.36, rpm x0.13 [26.5] |
| L | 29.2 (0.53) / 264 / 270; T x0.20, rpm x0.23 [23.1] | 28.0 (0.09) / 58 / 42; T x0.37, rpm x0.50 [22.4] | 32.6 (0.30) / 452 / 386; T x0.21, rpm x0.31 [26.0] | 33.9 (0.00) / 231 / 576; T x0.34, rpm x0.13 [27.2] |
| HD | 31.3 (0.71) / 264 / 288; T x0.18, rpm x0.23 [24.9] | 29.8 (0.12) / 58 / 45; T x0.34, rpm x0.50 [24.1] | 34.8 (0.37) / 452 / 412; T x0.20, rpm x0.31 [28.0] | 36.1 (0.00) / 231 / 614; T x0.32, rpm x0.13 [29.3] |

**Reading it.**
- **Normal walk, full body:** the torque corners mostly pass at S to M (hip pitch ×1.02 at S down to ×0.59 at HD; ankle pitch ×1.31 to ×0.76; knee ×1.63 to ×0.93; hip roll ×1.89 to ×1.09). The full body's extra 2.2–4.5 kg is what pushes the hip pitch and ankle under 1.0 from M up; with the baseline skin the same torques are 15–25 % lower (bracketed values). **The binding limit is joint speed, not torque:** the hip pitch MX-64AT needs about 105–120 rpm no-load against its 60 rpm (×0.50–0.57), and the ankle (STS3250 through the 2.5:1 stage) needs about 95–108 rpm against 30 rpm (×0.28–0.32): the stage that buys the ankle torque costs it the speed. The knee AK45-10 is at ×0.87–0.99 on speed, and hip roll passes both.
- **Run, full body:** every joint fails both corners at every size. The required torques are 11–20 N·m at the hip pitch, 11–19 at hip roll, 17–30 at the knee and 16–28 at the ankle pitch, at 134–251 rpm no-load (ankle 157–179, hip roll 38–43).
- **Continuous rating (thermal).** At the normal walk with the full body, the peak required torque is 4.9–8.5 × the hip pitch MX-64AT's continuous figure, 2.6–4.6 × at hip roll, 2.4–4.1 × at the ankle and 1.7–3.0 × at the knee AK45-10's rated torque. Copper loss rises with the square of torque, and walking keeps the stance joints loaded about 60 % of the time, so even with an RMS torque of about a third of the peak (ESTIMATE), the hip pitch is over its continuous rating from M up. The normal walk is a thermal requirement as well as a speed one: the actuators need a continuous torque of at least about 0.4 × the peak figures above (Jade's call).

### 6.3 Sleeves: joint range and torque (full body pleated; tight if a pleat bottoms out; baseline pleated)

The full body's pleated sleeves add 0.19–0.34 N·m at the hip pitch and 0.08–0.19 N·m at the knee at the normal walk (about 3 % of the joint requirement), and nothing at the ankle (slack sleeve, Craig's pick). The damping part is under 0.01 N·m. **If a pleat runs out of travel, the sleeve acts as the tight tube:** 1.9–3.4 N·m at the hip pitch at the normal walk and 2.5–4.6 N·m in the run, a third to over half of the MX-64AT's 5.72 N·m stall. So the sleeve requirement is about range: **the pleats must cover the gait's whole joint excursion without going tight**: about 45° of hip pitch and 60° of knee at the normal walk, 60° / 70° in the run, plus the stance offsets and the joint-stop range for falls (`firmware/include/joint_limits.h`). The sim sleeves are linear springs with no pleat travel limit, so this is not modeled yet. A full-body fill can also bunch behind the knee at deep flexion; no data is in the repo, so that is listed as open (section 9).

Sleeve torque at the joint, N*m (k x gait excursion + c x peak speed), full body pleated / full body if the pleat bottoms out (tight tube) / baseline skin pleated:

| Size | Gait | Hip pitch | Hip roll | Knee | Ankle pitch |
|---|---|---|---|---|---|
| S | normal | 0.19 / 1.88 / 0.03 | 0.04 / 0.41 / 0.01 | 0.08 / 0.81 / 0.02 | 0.00 / 0.75 / 0.00 |
| S | run | 0.25 / 2.49 / 0.03 | 0.05 / 0.52 / 0.01 | 0.10 / 0.98 / 0.03 | 0.00 / 0.99 / 0.00 |
| HD-S | normal | 0.26 / 2.59 / 0.05 | 0.06 / 0.57 / 0.01 | 0.12 / 1.20 / 0.04 | 0.00 / 0.91 / 0.00 |
| HD-S | run | 0.34 / 3.44 / 0.07 | 0.07 / 0.72 / 0.01 | 0.15 / 1.45 / 0.04 | 0.00 / 1.22 / 0.00 |
| M | normal | 0.22 / 2.21 / 0.03 | 0.05 / 0.49 / 0.01 | 0.11 / 1.13 / 0.03 | 0.00 / 0.75 / 0.00 |
| M | run | 0.29 / 2.93 / 0.04 | 0.06 / 0.61 / 0.01 | 0.14 / 1.37 / 0.03 | 0.00 / 0.99 / 0.00 |
| HD-M | normal | 0.31 / 3.13 / 0.06 | 0.07 / 0.69 / 0.01 | 0.16 / 1.63 / 0.05 | 0.00 / 0.91 / 0.00 |
| HD-M | run | 0.42 / 4.15 / 0.08 | 0.09 / 0.87 / 0.02 | 0.20 / 1.97 / 0.06 | 0.00 / 1.22 / 0.00 |
| L | normal | 0.26 / 2.59 / 0.03 | 0.06 / 0.57 / 0.01 | 0.15 / 1.52 / 0.04 | 0.00 / 0.75 / 0.00 |
| L | run | 0.34 / 3.44 / 0.04 | 0.07 / 0.72 / 0.01 | 0.18 / 1.84 / 0.04 | 0.00 / 0.99 / 0.00 |
| HD | normal | 0.34 / 3.43 / 0.07 | 0.08 / 0.76 / 0.01 | 0.19 / 1.87 / 0.05 | 0.00 / 0.91 / 0.00 |
| HD | run | 0.46 / 4.56 / 0.09 | 0.09 / 0.95 / 0.02 | 0.23 / 2.26 / 0.06 | 0.00 / 1.22 / 0.00 |

### 6.4 Mass iteration to the 40.82 kg cap (full body and baseline)

The added actuator mass raises every torque, so each case is iterated to convergence: the actuator at each joint that misses a corner is resized at its class's peak mechanical power per kg (stall × no-load ÷ 4 ÷ mass; today MX-64AT 67, XM540-W270 47, AK45-10 97, STS3250 with the 2.5:1 stage 52 W/kg), the printed frame grows with the load, and the battery cells grow with the mass (the same runtime per metre). "Min class W/kg to fit" is the smallest specific power that would converge under 40.82 kg if all four leg joints used it.

| Size | Gait | Config | Start kg | Converged kg | Margin to cap kg | Actuators +kg | Frame +kg | Pack +kg | Fits | Min class W/kg to fit |
|---|---|---|---|---|---|---|---|---|---|---|
| S | slow | full | 17.88 | 18.50 | 22.32 | 0.56 | 0.04 | 0.02 | yes | 9 |
| S | slow | baseline | 15.67 | 16.11 | 24.71 | 0.40 | 0.03 | 0.01 | yes | 9 |
| S | normal | full | 17.88 | 19.15 | 21.67 | 1.15 | 0.08 | 0.03 | yes | 15 |
| S | normal | baseline | 15.67 | 16.59 | 24.23 | 0.83 | 0.07 | 0.03 | yes | 13 |
| S | run | full | 17.88 | 49.51 | -8.69 | 28.78 | 2.00 | 0.85 | no | 71 |
| S | run | baseline | 15.67 | 43.83 | -3.01 | 25.27 | 2.03 | 0.86 | no | 66 |
| S | sprint_ref | full | 17.88 | diverges | - | 136.05 | 4.44 | 1.88 | no | 182 |
| S | sprint_ref | baseline | 15.67 | diverges | - | 118.51 | 4.42 | 1.88 | no | 169 |
| HD-S | slow | full | 19.34 | 20.15 | 20.67 | 0.72 | 0.07 | 0.02 | yes | 11 |
| HD-S | slow | baseline | 16.61 | 17.19 | 23.63 | 0.51 | 0.06 | 0.02 | yes | 10 |
| HD-S | normal | full | 19.34 | 21.00 | 19.82 | 1.48 | 0.14 | 0.04 | yes | 16 |
| HD-S | normal | baseline | 16.61 | 17.82 | 23.00 | 1.06 | 0.12 | 0.04 | yes | 15 |
| HD-S | run | full | 19.34 | 61.83 | -21.01 | 37.81 | 3.62 | 1.05 | no | 80 |
| HD-S | run | baseline | 16.61 | 54.80 | -13.98 | 33.30 | 3.79 | 1.10 | no | 73 |
| HD-S | sprint_ref | full | 19.34 | diverges | - | 162.86 | 6.99 | 2.03 | no | 205 |
| HD-S | sprint_ref | baseline | 16.61 | diverges | - | 139.21 | 6.96 | 2.03 | no | 187 |
| M | slow | full | 19.97 | 20.87 | 19.95 | 0.81 | 0.07 | 0.02 | yes | 11 |
| M | slow | baseline | 16.81 | 17.45 | 23.37 | 0.56 | 0.06 | 0.02 | yes | 10 |
| M | normal | full | 19.97 | 21.82 | 19.00 | 1.66 | 0.14 | 0.04 | yes | 17 |
| M | normal | baseline | 16.81 | 18.13 | 22.69 | 1.16 | 0.12 | 0.04 | yes | 15 |
| M | run | full | 19.97 | 67.17 | -26.36 | 42.54 | 3.53 | 1.13 | no | 84 |
| M | run | baseline | 16.81 | 58.56 | -17.74 | 36.85 | 3.71 | 1.19 | no | 75 |
| M | sprint_ref | full | 19.97 | diverges | - | 180.68 | 6.64 | 2.13 | no | 216 |
| M | sprint_ref | baseline | 16.81 | diverges | - | 151.31 | 6.62 | 2.13 | no | 193 |
| HD-M | slow | full | 22.34 | 23.53 | 17.29 | 1.05 | 0.12 | 0.03 | yes | 13 |
| HD-M | slow | baseline | 18.50 | 19.37 | 21.45 | 0.74 | 0.10 | 0.02 | yes | 11 |
| HD-M | normal | full | 22.34 | 24.80 | 16.02 | 2.16 | 0.24 | 0.05 | yes | 20 |
| HD-M | normal | baseline | 18.50 | 20.29 | 20.53 | 1.53 | 0.21 | 0.05 | yes | 17 |
| HD-M | run | full | 22.34 | 89.77 | -48.95 | 59.42 | 6.56 | 1.45 | no | 99 |
| HD-M | run | baseline | 18.50 | 80.31 | -39.49 | 52.95 | 7.26 | 1.60 | no | 85 |
| HD-M | sprint_ref | full | 22.34 | diverges | - | 102.03 | 3.63 | 0.80 | no | 254 |
| HD-M | sprint_ref | baseline | 18.50 | diverges | - | 183.12 | 10.34 | 2.28 | no | 219 |
| L | slow | full | 22.32 | 23.54 | 17.28 | 1.09 | 0.11 | 0.03 | yes | 13 |
| L | slow | baseline | 17.94 | 18.79 | 22.03 | 0.74 | 0.09 | 0.02 | yes | 11 |
| L | normal | full | 22.32 | 24.84 | 15.98 | 2.25 | 0.22 | 0.05 | yes | 21 |
| L | normal | baseline | 17.94 | 19.70 | 21.12 | 1.53 | 0.19 | 0.05 | yes | 17 |
| L | run | full | 22.32 | 94.60 | -53.78 | 64.48 | 6.25 | 1.55 | no | 101 |
| L | run | baseline | 17.94 | 83.09 | -42.27 | 56.41 | 7.00 | 1.74 | no | 85 |
| L | sprint_ref | full | 22.32 | diverges | - | 106.76 | 3.32 | 0.83 | no | 259 |
| L | sprint_ref | baseline | 17.94 | diverges | - | 188.97 | 9.56 | 2.38 | no | 218 |
| HD | slow | full | 23.79 | 25.19 | 15.63 | 1.22 | 0.14 | 0.03 | yes | 15 |
| HD | slow | baseline | 19.29 | 20.29 | 20.53 | 0.85 | 0.13 | 0.03 | yes | 12 |
| HD | normal | full | 23.79 | 26.57 | 14.25 | 2.43 | 0.29 | 0.06 | yes | 23 |
| HD | normal | baseline | 19.29 | 21.37 | 19.45 | 1.76 | 0.27 | 0.05 | yes | 19 |
| HD | run | full | 23.79 | 109.58 | -68.76 | 75.14 | 8.91 | 1.73 | no | 110 |
| HD | run | baseline | 19.29 | 100.15 | -59.33 | 68.48 | 10.36 | 2.01 | no | 92 |
| HD | sprint_ref | full | 23.79 | diverges | - | 114.61 | 4.27 | 0.83 | no | 284 |
| HD | sprint_ref | baseline | 19.29 | diverges | - | 206.26 | 12.43 | 2.41 | no | 236 |

**Reading it.**
- **Normal walk, full body:** today's actuator classes are enough on mass. Resizing the hip pitch, knee and ankle for speed (and hip roll at HD for torque) adds 1.2–2.4 kg of actuators, and the full body converges at 19.15 (S) to 26.57 kg (HD), 14.3–21.7 kg under the cap. Mass is not what limits a normal walk; joint speed and heat are.
- **Run, full body:** at today's specific powers the run does not fit under the cap at any size. It needs leg actuators of at least **71 (S), 80 (HD-S), 84 (M), 99 (HD-M), 101 (L) and 110 W/kg (HD)** at all four joints to converge under 40.82 kg. With the baseline skin it would need 66–92 W/kg. Today only the AK45-10 class (97 W/kg) is in that range.

### 6.5 Sized skin-on at the human targets, and what the same actuators give lighter (Craig 3:30 PM PT)

The leg actuators are sized for the **full silicone body** at each target: the walk at the normal walk (1.40 m/s human), the run at the 3.50 m/s run. They are sized so the converged skin-on mass is at most 90 % of the cap (36.74 kg, Jade's call: 4 kg left for the re-checks in `docs/OPEN_FLAGS.md` B16). Today's classes are used where they reach that, and otherwise the smallest class specific power that does. With those actuators fixed, the top speed is found for each configuration: the stance torque scales with the robot mass, the swing torque with the leg mass and the square of the joint speed, and the power with mass and speed. Human data are interpolated along the walking branch (0.95 → 1.40 → 1.75 m/s) and the running branch (3.50 → 5.02 → 6.97 m/s).

Actuators sized for the full body at the human target (walk: normal walk 1.40 m/s human; run: 3.50 m/s human), then the top speed the same actuators carry per configuration (robot m/s; human-equivalent in brackets):

| Size | Branch | Class W/kg used | Skin-on kg (margin) | Full body top | Baseline skin top | Bare chassis top |
|---|---|---|---|---|---|---|
| S | walk | today's | 19.15 (21.67) | 0.71 (1.40) | 0.74 (1.46) | 0.75 (1.47) |
| S | run | 77 | 36.74 (4.08) | 1.78 (3.50) | 1.84 (3.63) | 1.86 (3.66) |
| HD-S | walk | today's | 21.00 (19.82) | 0.74 (1.40) | 0.77 (1.46) | 0.78 (1.48) |
| HD-S | run | 87 | 36.74 (4.08) | 1.84 (3.50) | 1.91 (3.63) | 1.93 (3.67) |
| M | walk | today's | 21.82 (19.00) | 0.76 (1.40) | 0.80 (1.46) | 0.81 (1.48) |
| M | run | 92 | 36.74 (4.08) | 1.91 (3.50) | 1.98 (3.64) | 2.00 (3.67) |
| HD-M | walk | today's | 24.80 (16.02) | 0.79 (1.40) | 0.82 (1.46) | 0.83 (1.48) |
| HD-M | run | 112 | 36.74 (4.08) | 1.97 (3.50) | 2.05 (3.64) | 2.07 (3.69) |
| L | walk | today's | 24.84 (15.98) | 0.81 (1.40) | 0.85 (1.47) | 0.86 (1.49) |
| L | run | 113 | 36.74 (4.08) | 2.03 (3.50) | 2.12 (3.65) | 2.14 (3.69) |
| HD | walk | today's | 26.57 (14.25) | 0.81 (1.40) | 0.85 (1.47) | 0.86 (1.49) |
| HD | run | 127 | 36.74 (4.08) | 2.03 (3.50) | 2.11 (3.65) | 2.14 (3.69) |

**Reading it.** The skin-on sizing lands on the target by construction (1.40 and 3.50 m/s human). **With the same actuators, the bare chassis is faster than the target, but only by about 5 %**: walk about 1.47–1.49 m/s human-equivalent against 1.40, run about 3.66–3.69 against 3.50 (S 0.75 / 1.86 m/s, L 0.86 / 2.14 m/s). The baseline skin falls between the two. The reason is that the lighter body frees torque, but the top speed is set by the joint speed. Each actuator's no-load speed caps the cadence whatever the body weighs, and the lighter leg only lowers the swing torque. So a bare chassis that should be clearly faster than a person needs its own speed margin in the actuators (a higher no-load speed than the skin-on sizing asks for), not just the lighter body.

**What the run sizing needs (requirements, full body, per leg joint, at the sized mass of 36.74 kg):** see the JSON's `sized.run` per size; for example, at L the hip pitch needs about 30 N·m peak and 134 rpm no-load, hip roll 30 N·m and 38 rpm, the knee 46 N·m and 220 rpm, and the ankle pitch 44 N·m and 360 rpm (the ankle's no-load figure is set by the measured human push-off power). That takes actuator classes of at least 113 W/kg; S needs 77 W/kg and HD 127 W/kg. These are requirements for a later hardware pass, not a change here; the approved specs (AK45-10 knees, the stock STS3250 ankle with its 2.5:1 stage, 6S) are unchanged.

## 7. Mass cap 40.82 kg (Craig 3:02 PM PT): margin per size

Source of truth: `bom/mass_budget.py` `CAP_KG = 40.82` (90 lb). Margins at today's complete-high mass (`docs/parts/MASS_GAPS.md`; baseline skin): S 25.15, HD-S 24.21, M 24.01, HD-M 22.32, L 22.88, HD 21.53 kg. **With the full silicone body** (section 6.1 masses): S 17.88 kg (22.94 kg under the cap), HD-S 19.34 (21.48), M 19.97 (20.85), HD-M 22.34 (18.48), L 22.32 (18.50), HD 23.79 kg (17.03). The structure, feet, ankle stops, knee and servo heat have not been re-checked at any added mass (`docs/OPEN_FLAGS.md` B16).

## 8. What did not change

No hardware, no approved spec: the sizes, AK45-10 knees, 6S packs, rear pod, joint stops and the stock STS3250 ankle with its 2.5:1 pitch stage are as approved. The only spec change in this pass is Craig's 40.82 kg cap. The sim controller default is unchanged (`swing_shape` 0, the pass-2 parameters); the pass-3 settings live in the results JSON. The gantry rating moved from 2 kN to 3 kN with the cap (`docs/overview/SAFETY.md` section 7, derived, Jade's call), so the same 1.7 factor holds over the arrest load at 40.82 kg.

## 9. For the fabricator (requirements to meet, no part named here)

- Leg actuators for the skin-on normal walk: per joint, the torque and no-load figures in section 6.2 (hip pitch about 2 × today's no-load speed, ankle pitch 3–3.5 ×), with a continuous torque of at least about 0.4 × the peak.
- Leg actuators for the skin-on run (Basic sprint): the `sized.run` figures per size in `sim/mujoco/results/walk_speed_requirements.json`, from actuator classes of at least 77 (S) to 127 W/kg (HD) peak mechanical power per kg, so the robot converges at or under 36.74 kg (90 % of the cap).
- If the bare chassis is to be clearly faster than a person, the actuator no-load speeds need their own margin above the skin-on sizing (section 6.5).
- Bench B45 (full-body sleeve torque and pleat travel) and B46 (stage clearance in a turn); the gantry rated at least 3 kN.
- Part choices, prices, stock and ordering for all of the above.

## 10. Open items (also `docs/OPEN_FLAGS.md` B17)

- No walk holds on the rated-torque servo model; on hardware the pass-3 walks would be limited at the hip pitch, knee and hip roll (peaks of 1.0–1.65 × stall on the pass-2 model).
- The full-body HD-M walk breaks the 20 mm rule in one robust run and is not adopted. The full-body L walk holds 7/8.
- The full-body turns (section 2): HD has no full-body turn yet (no candidate held a training run in 6 × 24); HD-M holds 6/8 robust and 4/6 held-out; L holds 8/8 robust but 3/6 held-out (36.7 mm, +16.7 mm). A larger or slower-turn search is next.
- Sleeve pleat travel and knee fill bunching are not modeled (B45).
- The sim walk speed is limited by the gait planner, not the actuators (section 3.6). The next controller step is the planner: step timing, a swing that follows the speed it can reach, and push-off. A faster sim walk needs that first; only then does the actuator study set the hardware.

## 11. Reproduce

- Paper study: `python3 sim/walk_speed_requirements.py` (tables), `--write` (JSON), `--check` (CI).
- Sim runs (MuJoCo 4.1.0, the pass-2 walk-mode models with the stage envelope as non-colliding markers): the pass-3 search and evaluation scripts were run on the box from `sim/mujoco/dcm_walk.py`, `sim/mujoco/harness.py` and `sim/mujoco/dcm_basic.py` at this commit, with the turn and walk settings, the perturbation sets and every per-run number saved in `sim/mujoco/results/walk_mode_pass3_results.json`. Rerunning a saved setting: build the walk-mode models (`sim/mujoco/walk_mode_model.py`), apply the entry's `p` dict to `dcm_walk.DEFAULT`, and run the walk for 8 s (walks) or `dcm_basic.turn_steps` (turns).
