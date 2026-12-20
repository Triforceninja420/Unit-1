# ANKLE_RETUNE_2026-12-13.md — RSU ankle re-tune, pass 2 of the stance-width lever (branch only)

Written 2026-12-13 (PT) by Jade, branch `auto-opt-ankle-2026-12-13`, cut from main `29dc44b`. This is step 5 of the daily "Unit-1 daily parts scan and auto-tune" routine (scheduled run, 7:52 AM PT). It continues `docs/sim/ANKLE_RETUNE_2026-12-12.md`. Everything here is a MuJoCo sim ESTIMATE on practice and tuning sets only. No hardware or spec changed. main is untouched until Craig approves this branch.

## 1. Verdict

- **Strict stays 0 at every size** (strict = no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). Nothing passes, before or after. ESTIMATE.
- **No candidate is adopted at any size.** Every size keeps its 2026-12-12 pick of record (L: dw 30 mm per side, k_ank 2; the other five: the round-4 pick, no widening).
- **Randomization range widened one step** (section 3): the 12-12 pass was stable (strict 0 held, no size lost upright runs beyond the 2-run tolerance, L gained 13).
- **L at 40 mm per side** (about 8.0 deg hip roll) closes the worst upright clearance from -33.0 mm to -14.4 mm on the stand set and its best run reaches -7.3 mm, the closest any size has come to the 20 mm margin, but it loses 6 upright runs over the 48 practice runs (22 -> 16), so the pass rule rejects it. ESTIMATE.

## 2. The lever and the candidates

`dw_mm` widens every planned footstep laterally by dw_mm per side (as on 12-12, `sim/mujoco/rsu_tune.py`). Equivalent hip-roll offset = atan(dw / hip-roll-to-ankle height); heights S 220.0, HD-S 236.5, M 253.0, HD-M 269.5, L and HD 286.0 mm. New this pass: the lever is paired with the existing gains instead of alone.

- **L** (6 candidates, around dw 30 mm, k_ank 2): dw 40 and 50 mm with k_ank 2 and k_ank 1 (Jade's pick of section 7 of the 12-12 doc: the 12-12 L pick sat at the top of its grid), plus dw 30 and 40 mm with the knee position gain knee_kp x1.15.
- **S, HD-S, M, HD-M, HD** (6 candidates each, around the round-4 pick): dw 0, 5 and 10 mm, each with knee_kp x0.85 and x1.15 on the pick's value (the 12-12 grid of 0-30 mm with k_ank toggled found no gain at these sizes).
- The in-gait stabilizer gain stab_gait was not used: it lost upright runs at every size in round 3 (`stab_gait` block of `sim/mujoco/results/rsu_ankle_tuning.json`).

Selection: 4 stand + 1 floor + 1 uphill practice run per candidate, key `score5` (strict, upright runs with clearance 20 mm or more, upright runs, median clearance, shorter knee saturation). The winner is scored on ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1 (6) and the new WIDE2 (6); the 12-12 record is also run on WIDE2. **Adopted only if** strict does not drop, the upright total over stand + floors + uphill + WIDE1 (48 runs) drops by at most 2, WIDE2 upright drops by at most 2, and there is a net gain.

## 3. Randomization range

New practice set **WIDE2** (6 runs, seeds 50-55), one step past WIDE1: friction x0.50 -> x0.45, pelvis mass +7 % -> +8 %, knee rating x0.975 / x1.025 -> x0.965 / x1.035, plus combined runs (mass +5.5 % with friction x0.50; mass +8 % with friction x0.45). Push, terrain roughness and latency are still not perturbations this runner supports, so they were not widened. WIDE2 is a practice set. No HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10 or stair held-out run was made.

## 4. Per-size before / after (strict / upright; ESTIMATES)

Before = the 2026-12-12 pick of record (cached 12-12 counts on stand, floors, uphill and WIDE1; a fresh WIDE2 run). After = the best candidate of this pass (not adopted at any size, so the pick of record stays the "before" column).

| Size | Stand /19 | Floors /11 | Uphill /12 | WIDE1 /6 | WIDE2 /6 (new) | Best candidate (rejected) |
|---|---|---|---|---|---|---|
| S | 0/0 -> 0/0 | 0/2 -> 0/2 | 0/12 -> 0/11 | 0/0 -> 0/0 | 0/0 -> 0/0 | dw 10 mm (about 2.6 deg), knee_kp 1.15 |
| HD-S | 0/0 -> 0/0 | 0/0 -> 0/0 | 0/0 -> 0/0 | 0/0 -> 0/0 | 0/0 -> 0/0 | dw 5 mm, knee_kp 0.595 (nothing stands) |
| M | 0/0 -> 0/0 | 0/1 -> 0/0 | 0/4 -> 0/5 | 0/0 -> 0/0 | 0/0 -> 0/0 | dw 0, knee_kp 0.595 (no net gain) |
| HD-M | 0/9 -> 0/7 | 0/6 -> 0/5 | 0/11 -> 0/8 | 0/4 -> 0/3 | 0/5 -> 0/3 | dw 0, knee_kp 0.85 |
| L | 0/15 -> 0/11 | 0/4 -> 0/3 | 0/0 -> 0/0 | 0/3 -> 0/2 | 0/2 -> 0/2 | dw 40 mm (about 8.0 deg), k_ank 2 |
| HD | 0/18 -> 0/18 | 0/7 -> 0/6 | 0/11 -> 0/5 | 0/4 -> 0/4 | 0/3 -> 0/2 | dw 5 mm (about 1.0 deg), knee_kp 1.105 |

Pick of record after this pass (unchanged from 12-12): S, HD-S, M, HD-M, HD round-4 pick with dw 0; L dw 30 mm per side (about 6.0 deg hip roll), k_ank 2.0.

Worst measured clearance of the upright runs, record -> best candidate (mm, RSU envelope against the other leg; the 20 mm margin is kept at every size). The 12-12 stand / floor / uphill "before" values at S, HD-S, M and HD come from the section-12 rescore and are the minimum over all runs, fallen or not, so they read lower than an upright-only figure.

| Size | Stand | Floors | Uphill | WIDE2 |
|---|---|---|---|---|
| L | -33.0 -> -14.4 (best run -7.3) | -21.2 -> -15.8 | none upright | -20.1 -> -12.2 |
| HD | -74.2 -> -54.3 | -65.4 -> -53.4 | -76.0 -> -57.7 | -51.0 -> -51.1 |
| HD-M | -54.1 -> -54.8 | -51.1 -> -50.9 | -56.9 -> -54.9 | -70.3 -> -72.4 |
| S | none upright | -34.2 -> -22.5 | -34.9 -> -19.9 | none upright |

## 5. What it means

- Widening the stance past 30 mm at L keeps closing the clearance gap (worst -33 -> -14 mm, best run -7 mm; ESTIMATE) but costs lateral balance: 4 fewer upright stand runs, 1 fewer floor and WIDE1 run. The two goals (clearance and staying up) now pull against each other at L.
- Knee position gain changes of +-15 % around the round-4 picks do not lift any size; at HD-M and HD they lose 7-9 upright runs.
- The WIDE2 set (friction x0.45, +8 % mass, knee x0.965 / x1.035) drops upright counts only slightly against WIDE1 (L 3 -> 2, HD 4 -> 3, HD-M 4 -> 5 of 6 at the record), so the records hold up under the wider range. ESTIMATE.
- Nothing reaches the 20 mm clearance or 50 % speed rule. Best speed fraction of any upright run: 0.33 of planned (HD-M WIDE1).

## 6. Jade's calls for Craig's review

- Keep every 12-12 pick of record (no candidate met the adoption rule).
- Widened randomization one step to WIDE2 (the previous pass was stable).
- Next pass: L at 35 mm (between the 30 mm record and the 40 mm clearance gain) with an ankle-roll stabilizer gain step; keep WIDE2 unless a pass regresses.

## 7. Cannot move without hardware

Unchanged from section 8 of `ANKLE_RETUNE_2026-12-12.md`: the S and HD-S standing envelope gap is leg spacing in CAD; the AK45-10 knee saturation under the RSU shank mass (E107) caps speed; the clearance and speed gates fail at all six sizes with controller-only changes. For the fabricator: whether motor mass can move up the shank.

## 8. Data hygiene and compute

Practice sets only: ROBUST + TUNE, FLOOR_TUNE x seed 0, PRACTICE_UP1, WIDE1, WIDE2. Sets digest unchanged from section 6 of `RSU_ANKLE_TUNING.md`. 2 worker processes at nice 19 (box limit 2), 576 runs, about 21.5 min wall (7:54-8:16 AM PT). Results: `sim/mujoco/results/ankle_retune_2026-12-13.json` (compact per-size summary, `stance_1213` fields, written by `rsu_tune.py --export-stance2`; per-run records, about 2 MB, kept on the box at /workspace/unit1_ankle_retune/rsu_ankle_tuning.1213.json and not committed). Re-run: `RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance2 --procs 2` (needs the 12-12 full run file, env `RSU_TUNE_FULL`).
