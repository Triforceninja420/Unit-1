# ANKLE_RETUNE_2026-12-15.md — RSU ankle re-tune, pass 4: ankle-roll gain and roll clip with stance width (branch only)

Written 2026-12-15 (PT) by Jade, branch `auto-opt-ankle-2026-12-15`, cut from main `590dd9b`. Step 5 of the daily "Unit-1 daily parts scan and auto-tune" routine (scheduled run, 7:49 AM PT). It continues the 2026-12-14 pass (branch auto-opt-ankle-2026-12-14, not merged, so not on main; its `--stance3` code and `k_roll_f` key are carried into `sim/mujoco/rsu_tune.py` on this branch unchanged). Everything here is a MuJoCo sim ESTIMATE on practice and tuning sets only. No hardware or spec changed. main is untouched until Craig approves a branch.

## 1. Verdict

- **Strict stays 0 at every size** (strict = no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). Nothing passes, before or after. The 20 mm clearance margin is unchanged. ESTIMATE.
- **Nothing adopted.** Every best candidate lost upright runs against the 12-14 record (S -1, M -1, HD-M -4, L -5, HD -3 of 60; HD-S 0 and 0), so no record changes. All six sizes keep their 12-14 picks of record (HD-M k_roll_f 1.25 with dw 0; M dw 5 mm with k_roll_f 1.5; L dw 30 mm with k_ank 2; S, HD-S, HD round-4 / 12-13 picks).
- **Randomization range widened one step** to WIDE4 (section 3): the 12-14 pass was stable (strict 0 held at every size and no practice count dropped, since losing candidates were not adopted).

## 2. The lever and the candidates

`dw_mm` widens every planned footstep laterally by dw_mm per side (equivalent hip-roll offset = atan(dw / hip-roll-to-ankle height); heights S 220.0, HD-S 236.5, M 253.0, HD-M 269.5, L and HD 286.0 mm). `k_roll_f` multiplies the lateral ankle-roll DCM feedback gain `k_ank_roll`. New this pass: `roll_lim_f` multiplies the ankle-roll clip `ank_roll_lim` (dcm_walk default 5 deg), so 1.5 = 7.5 deg and 2.0 = 10 deg of commanded stance ankle-roll offset. These are controller settings in the sim only.

- **L** (6 candidates): dw 30 mm with roll_lim_f 1.5 / 2.0; dw 25 mm with roll_lim_f 1.5, with k_roll_f 1.25 and roll_lim_f 1.5, and with neither; dw 30 mm with k_roll_f 1.25 and roll_lim_f 1.5.
- **HD-M** (6): k_roll_f 1.15 / 1.35; 1.25 and 1.35 with roll_lim_f 1.5; dw 5 mm with k_roll_f 1.25 / 1.35.
- **M** (6): k_roll_f 1.4 / 1.6; 1.5 and 1.6 with roll_lim_f 1.5; dw 10 mm with k_roll_f 1.5 / 1.25.
- **S, HD-S, HD** (6 each): dw 0 with (k 1.0, lim 1.5), (1.25, 1.5), k 1.1, k 0.9; dw 5 mm with (1.0, 1.5); dw 0 with (1.0, lim 2.0).

Selection: 4 stand + 1 floor + 1 uphill practice run per candidate, key `score5`. The winner is then scored on ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1, WIDE2, WIDE3 (6 each) and the new WIDE4, and the record is run on WIDE4. **Adopted only if** strict does not drop, the upright total over those 60 runs drops by at most 2 (STABLE_TOL_RUNS), WIDE4 upright drops by at most 2, and there is a net gain.

## 3. Randomization range

New practice set **WIDE4** (6 runs, seeds 70-75), one step past WIDE3: friction x0.40 -> x0.35, pelvis mass +9 % -> +10 %, knee rating x0.955 / x1.045 -> x0.945 / x1.055, plus two combined runs (mass +7.5 % with friction x0.40; mass +10 % with friction x0.35). Push, terrain roughness and latency are still not perturbations this runner supports, so they were not widened. WIDE4 is a practice set. No HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10 or stair held-out run was made.

## 4. Per-size before / after (strict 0 -> 0 everywhere; ESTIMATES)

"Upright" = runs that stay up (no fall, end tilt 10 deg or less) out of 60 (stand 19, floors 11, uphill 12, WIDE1-3 18). "Before" = the 12-14 record, "after" = the best candidate of this pass (not adopted).

| Size | Record (before) | Upright of 60, before -> best candidate | WIDE4 upright of 6, record -> candidate | Best candidate | Strict before -> after | Adopted |
|---|---|---|---|---|---|---|
| S | dw 0 mm, k_roll_f 1.0 | 14 -> 13 | 0 / 6 -> 0 / 6 | dw 5, k_roll_f 1.0, roll_lim_f 1.5 | 0 -> 0 | no |
| HD-S | dw 0 mm, k_roll_f 1.0 | 0 -> 0 | 0 / 6 -> 0 / 6 | dw 0, k_roll_f 1.0, roll_lim_f 1.5 | 0 -> 0 | no |
| M | dw 5 mm, k_roll_f 1.5 | 7 -> 6 | 0 / 6 -> 0 / 6 | dw 5, k_roll_f 1.6, roll_lim_f 1.5 | 0 -> 0 | no |
| HD-M | dw 0 mm, k_roll_f 1.25 | 43 -> 39 | 2 / 6 -> 1 / 6 | dw 0, k_roll_f 1.25, roll_lim_f 1.5 | 0 -> 0 | no |
| L | dw 30 mm, k_roll_f 1.0 | 26 -> 21 | 2 / 6 -> 2 / 6 | dw 30, k_roll_f 1.0, roll_lim_f 2.0 | 0 -> 0 | no |
| HD | dw 0 mm, k_roll_f 1.0 | 46 -> 43 | 3 / 6 -> 3 / 6 | dw 0, k_roll_f 1.1, roll_lim_f 1.0 | 0 -> 0 | no |

WIDE4 upright of 6 at the kept records: S 0, HD-S 0, M 0, HD-M 2, L 2, HD 3. ESTIMATE. The ankle-roll clip steps (7.5 and 10 deg) did not help at any size; at HD-M the best candidate (roll_lim_f 1.5) loses 4 stand runs (14 -> 10) for +1 floor and +2 WIDE1 runs, net -4 of 60. Raising k_roll_f past the 12-14 values did not help either. The sizes that do not stand (S, HD-S, M) are limited by something other than the ankle-roll lever; the 20 mm RSU clearance margin still fails by tens of mm in the best upright runs (minimum RSU clearance over the upright WIDE4 runs of the kept records: HD-M -39.8 mm, L -19.8 mm, HD -50.5 mm; negative = inside the margin).

## 5. Next pass

Previous pass stable again (nothing adopted, nothing dropped) -> widen WIDE5 one more step. Roll-lever space (stance width, gain, clip) looks exhausted at these step sizes; next tries should use a different lever (for example trunk pitch or swing-knee lift) rather than finer roll steps. Jade's call for Craig's review; no hardware or spec change implied.

Reproduce: `RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance4 --procs 2` (run 7:50-8:07 AM PT, 2 processes at nice 19), compact results from `--export-stance4` in `sim/mujoco/results/ankle_retune_2026-12-15.json`.
