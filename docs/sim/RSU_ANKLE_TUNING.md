# RSU_ANKLE_TUNING.md — RSU ankle tuning pass on practice sets (branch only)

Written 2026-12-11 (PT) by Jade. Craig approved the pass at 5:28 PM PT (OPEN_FLAGS E89, E90), the stab_gait grid at 5:44 PM PT and the uphill and posture picks at 5:50 PM PT, and the +17 mm heel variant at 6:13 PM PT. This work is on branch `rsu-ankle-tuning-2026-12-11` only. It is not merged to main without Craig's explicit go. All numbers are MuJoCo sim ESTIMATES on the full RSU model (stops, coupled limits, armature and motor mass), from `sim/mujoco/rsu_tune.py`, written to `sim/mujoco/results/rsu_ankle_tuning.json`.

## 1. Verdict

- **The tuning pass did not make the RSU robot pass at any size.** After three rounds of gait search, strict stand is 0 of 19, practice floors 0 of 11 and 1 deg uphill 0 of 12 at every size. The strict rule is no fall, end tilt 10 deg or less, and clearance 20 mm or more.
- **There is partial progress.** The robot stays upright (does not fall) in 11 of 19 stand runs at HD-M and 7 of 19 at HD, up from 0 of 19 before. HD-M also stays upright in all 12 uphill runs. But the upright runs barely step (seed 0 speed 0.077 m/s at HD-M, 0 at the other sizes), so they fail on clearance.
- **The driver is still the AK45-10 knee under the RSU shank mass.** At L the knee is saturated for 0.134 s at a time on the RSU model, against 0.006 s serial. Step length, timing, lift, knee flexion, heel strategy, ankle gain, CoM offset and trunk lean (the gait levers) do not fix this (new flag E107).
- **The in-gait stabilizer does not help.** stab_gait 0.03 and 0.075 give fewer upright runs than 0 at every size that has any. Serial picks stay at stab_gait 0.
- **The +17 mm longer heel does not change the result.** Practice floors stay strict 0 of 11 at every size with either heel. With the CoM 5 mm back, it adds 1 upright floor at HD and HD-M (6 -> 7 of 11) over the current heel (section 5).
- **The posture target was not reached.** No posture candidate kept upright stance 3-5 deg inside the 25 deg stop. Every candidate that stayed upright went past 22 deg. Upright runs sit at the stop (25.0-25.7 deg).

## 2. Per-size results

Strict pass counts. "Upright" means no fall. RSU before = pass-8 picks unchanged (`sim/mujoco/results/parallel_ankle_sim.json`). RSU after = the pick of record (round 2, section 4).

| Size | Serial stand /19 | Serial floors /11 | RSU before stand /19 | RSU before floors /11 | RSU after stand /19 (upright) | RSU after floors /11 | RSU after uphill /12 (upright) |
|---|---|---|---|---|---|---|---|
| S | 19 | 9 | 0 | 0 | 0 (1) | 0 | 0 (0) |
| HD-S | 17 | 5 | 0 | 0 | 0 (0) | 0 | 0 (0) |
| M | 19 | 5 | 0 | 0 | 0 (0) | 0 | 0 (0) |
| HD-M | 19 | 7 | 0 | 0 | 0 (11) | 0 | 0 (12) |
| L | 17 | 3 | 0 | 0 | 0 (0) | 0 | 0 (0) |
| HD | 19 | 8 | 0 | 0 | 0 (7) | 0 | 0 (4) |

Uphill = PRACTICE_UP1: 12 runs on a 1 deg uphill floor, seeds 700-799, generator seed 20261219, from the uphill script on branch `uphill-diagnosis-2026-12-11` (commit ae16c28; digest b7a5b09f9fcf...). The RSU before uphill count and serial uphill counts were not run in this pass.

## 3. stab_gait grid (Craig, 5:44 PM PT)

Round-2 pick at each size, all 19 ROBUST + TUNE runs. Strict / upright of 19, then peak dorsiflexion over all runs.

| Size | 0 | 0.03 | 0.075 |
|---|---|---|---|
| S | 0 / 1, 25.19 deg | 0 / 1, 25.25 deg | 0 / 0, 25.19 deg |
| HD-S | 0 / 0, 25.04 deg | 0 / 0, 25.04 deg | 0 / 0, 25.04 deg |
| M | 0 / 0, 24.97 deg | 0 / 0, 24.97 deg | 0 / 0, 24.96 deg |
| HD-M | 0 / 11, 25.14 deg | 0 / 4, 25.14 deg | 0 / 1, 25.14 deg |
| L | 0 / 0, 26.12 deg | 0 / 0, 26.11 deg | 0 / 0, 25.96 deg |
| HD | 0 / 7, 27.88 deg | 0 / 1, 29.82 deg | 0 / 3, 29.89 deg |

The optional variants (ankle feed-forward, roll-only, double-support-only) were not run, because the plain gain already makes things worse.

## 4. The search

- **Round 1:** step length, knee flexion, pelvis drop, heel, push and ankle gain k_ank. 12 candidates x 6 runs at HD and L. Nothing stood.
- **Round 2:** step length L, step time T, lift, swing knee, stance knee, trailing heel and k_ank at all six sizes. Selection on 6 ROBUST + TUNE runs; the pick is scored on all 19 stand runs and FLOOR_TUNE x seed 0. These are the picks of record.
- **Round 3 (posture, Craig 5:50 PM PT):** CoM offset (0 to -15 mm), trunk lean (-0.05 to +0.05 rad), stance knee and step length, 10 candidates per size. Selection used 4 stand runs + 2 uphill runs, with candidates whose upright runs pass 22 deg ranked last. The ranking let a candidate with no upright runs pass that gate, so its picks fell more than round 2. The `--finalize` step keeps the round-2 pick when the posture pick has fewer upright runs or upright dorsiflexion over 22 deg. That happened at every size, and the round-2 pick got its own 12 uphill runs.
- **Peak dorsiflexion after the gait change:** upright runs 25.0-25.7 deg (at the stop). Falling runs reach 28.7 deg at HD in round 2 and 29.9 deg in the stab_gait grid. Those are falls hitting the stop.
- **Slope-aware step plan (Craig 5:50 PM PT, item c):** not integrated. The uphill job's UP_PICK (up_lean 0.5, up_step 0.2, up_trunk 2.0, up_dead_deg 0.8, with slope estimation) is still on its own branch. It is left until the RSU robot walks on flat floor, since 0 of 19 flat stand runs pass.

## 5. Longer heel, +17 mm (Craig, 6:13 PM PT)

Practice floors only (FLOOR_TUNE x seed 0, 11 floors). The flat rear contact sits 6.0-7.5 mm behind the ankle axis today. The +17 mm variant lengthens the heel contact rearward at run time, the same change as the heel study script on branch `envelope-picks-2026-12-11` (the heelmid and heel_bottom boxes and the heel pad grow rearward, and the pad mass is added). The sole drawing does not change. At +17 mm, 4 candidates per size were tried around the pick of record: the pick, trailing heel toggled 0 <-> 6 deg, k_ank toggled 1 <-> 2, and CoM 5 mm back (x size scale). Where any of them stayed upright, the CoM-back candidate was also run on the current heel as a control.

Floors strict / upright of 11 (best +17 mm candidate in brackets):

| Size | Current heel, pick | Current heel, CoM 5 mm back | +17 mm, pick | +17 mm, best |
|---|---|---|---|---|
| S | 0 / 0 | 0 / 2 | 0 / 1 | 0 / 1 [heel 0 deg] |
| HD-S | 0 / 0 | not run | 0 / 0 | 0 / 0 [pick] |
| M | 0 / 0 | not run | 0 / 0 | 0 / 0 [k_ank 2] |
| HD-M | 0 / 4 | 0 / 6 | 0 / 4 | 0 / 7 [CoM back] |
| L | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 1 [k_ank 2] |
| HD | 0 / 3 | 0 / 6 | 0 / 3 | 0 / 7 [CoM back] |

- **Neither heel passes a floor at any size (strict 0 of 11).**
- The longer heel alone (same pick) changes nothing: the upright counts are equal at every size.
- With the CoM 5 mm back, the +17 mm heel adds 1 upright floor at HD and HD-M (6 -> 7 of 11), and the current heel does better at S (2 against 1). Most of the gain comes from the CoM shift, not the heel.
- Peak dorsiflexion on the +17 mm floors: 24.96-30.09 deg (falls at HD reach 30.1 deg).

## 6. Data hygiene

Only ROBUST + TUNE, FLOOR_TUNE and PRACTICE_UP1 were run. HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, the stair held-out set and PRACTICE_UP1_CHECK were not run. Sets digest 3250de7988495a746ca6926c08cdb1ac9b43b49eb7779288cf0ec3d618c54f62. Compute: 2 worker processes; about 50 min in total, over the 30 min asked for.

## 7. Jade's calls for Craig's review

- Kept the round-2 picks as the RSU picks of record, instead of the round-3 posture picks (section 4).
- Did not run the optional stab_gait variants (section 3).
- Did not integrate the slope-aware step plan yet (section 4).
- Ran the +17 mm heel on practice floors only (no stand runs), with a 4-candidate tune and a CoM-back control on the current heel (section 5).
- Numbered the new flag E107, not E91, because main already goes up to E106.

## 8. Picks for Craig

- [ ] **A deeper RSU controller re-tune that includes the torque layer, admittance and knee load, on practice sets.** Jade's pick: [yes]. The gait levers alone did not get any size to pass.
- [ ] **Keep the serial STS3250 ankle as the sim of record until the RSU robot walks.** Jade's pick: [yes].

## 9. For the fabricator

- Whether the RSU motor mass on the shank can be moved up or reduced (cradles, cranks, rods). This is the main lever outside the controller (E107).

## 10. Open items

- E107 (new): the AK45-10 knee saturates under the RSU shank mass, and gait-only levers do not fix it.
- E89 and E90: updated with these results. E95 (heel length): RSU +17 mm result added.
