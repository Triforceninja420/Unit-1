# ANKLE_RETUNE_2026-12-23.md — RSU ankle re-tune, pass 12: stance-width / hip-roll offset with trunk-pitch and ankle-roll gain steps, fast pass with re-used 12-22 runs (branch only)

Written 2026-12-23 (PT) by Jade, branch auto-opt-ankle-2026-12-23, cut from main c930cd8. Step 5 of the daily "Unit-1 daily parts scan and auto-tune" routine (scheduled run, about 7:55 AM PT on 12-23), under Craig's standing instruction for the daily ankle auto-tune (set up Dec 12, 2026, 1:54 AM PT). It continues the 2026-12-22 pass. Everything here is a MuJoCo sim ESTIMATE on practice and tuning sets only. No hardware or spec changed. main is untouched until Craig approves a branch.

## 0. State of the 12-18 to 12-22 passes

- The 12-22 pass ran its sims to completion (driver log 08:00:13 to 13:26:45 PT, exit code 0, 4,536 runs), but it was never written up, its compact results were never exported, and its local branch auto-opt-ankle-2026-12-22 was never committed or pushed. It also left the lock /workspace/ankle_retune.lock behind (taken "Tue Dec 22 07:57:35 PST 2026"), which was still there, stale, when this run started.
- The 12-18 to 12-21 passes were also never pushed: origin has only main, and main's newest ankle re-tune write-up is the 2026-12-17 one. The 12-22 working folder holds recovered write-ups and compact results for 12-18 to 12-21, which are not added here (they are not listed in the README layout, and adding them is outside this pass). This branch carries the 12-22 `sim/mujoco/rsu_tune.py` (with the `--stance7` to `--stance11` code) forward from main, as the earlier passes carried the latest unmerged code.
- 12-22 result (from its full run file, ESTIMATE): strict 0 at every size. Adopted at S only (trunk +0.05 with k_roll_f 1.125: upright of 102 19 -> 20). HD-M best candidate dw 3.125 mm + k_roll_f 1.375 reached 68 vs 67 of 102 but lost one WIDE11 run (3 -> 2), net gain 0, not adopted. HD best candidate k_roll_f 1.4375 tied 68. L 47 -> 46, M 10 -> 8, HD-S 0 -> 0. No record regressed, so the 12-22 pass was stable and this pass widens randomization one step (WIDE12).

## 1. Why 12-22 took about 5.5 hours, and how this pass stays fast

The 12-22 driver ran 08:00:13 to 13:26:45 PT (5 h 26 min). Per-size wall times: HD 1,638 s, HD-M 1,556 s, **L 14,427 s (about 4.0 h)**, M 688 s, S 800 s, HD-S 483 s. L on 12-21 took 1,302 s for the same kind of work (7 x 102 runs), and the same pattern hit S on 12-20 (12,988 s) and every size on 12-19 (3,100-4,200 s each, 07:56-13:48 PT). On 12-23, single re-runs of L, HD and S record runs took 0.6-7.3 s each and reproduced the stored 12-22 numbers exactly, so the runner is deterministic and L is not inherently slow. The long days came from the shared box being busy with other jobs while the niced (nice 19) workers waited for CPU, not from the sim itself.

Fast pass design: because the runner is deterministic, this pass **re-uses the 12-22 runs** of each size's record and of one 12-22 candidate per size (108 runs each: 102 practice runs + WIDE11) and simulates only the new WIDE12 runs (6 per re-used configuration) plus one new candidate per size on the full sets (114 runs). That is 6 x (6 + 6 + 114) = **756 new runs** instead of 4,536-4,788, at 2 processes nice 19, 07:59:42 to 08:16:13 PT (about 16.5 min), no run errors.

## 2. Verdict

- **Strict stays 0 at every size** (strict = no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned), before and after. The 20 mm clearance margin is unchanged. ESTIMATE.
- **Nothing adopted.** Every size keeps its 12-22 record.
- **Randomization range widened one step** to WIDE12 (section 4).
- Completeness: 756 new runs in the per-run log, 126 per size (record WIDE12 6, re-used candidate WIDE12 6, new candidate 114), 0 errors. Only practice / tuning groups appear (ROBUST, TUNE, FLOOR_TUNE floors, PRACTICE_UP1 uphill, WIDE1-WIDE12). Each size's starting record equals its 12-22 record.

## 3. The lever and the candidates

Lever: stance-width / hip-roll offset dw_mm (every planned footstep widened laterally by dw_mm per side), with trunk-pitch and ankle-roll gain (k_roll_f) steps alongside, following the 12-21 / 12-22 progression. trunk is the controller's trunk pitch offset (rad, + = forward lean), given as the absolute value. k_roll_f is the absolute multiplier on the lateral ankle-roll DCM feedback. Controller settings in the sim only.

2 candidates per size, each on the full practice sets: ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1-WIDE11 (6 each) = 108 runs, plus WIDE12 (6). Best candidate = most upright runs of 108, ties by score5. **Adopted only if** strict does not drop, the upright total of 108 is higher than the record's, WIDE12 upright drops by at most 2 (STABLE_TOL_RUNS), and the net gain over 108 runs plus WIDE12 is positive.

- **S** (record dw 0, trunk +0.05, k_roll_f 1.125): re-used 12-22 trunk 0.045 (20 of 102 on 12-22); new k_roll_f 1.0625.
- **HD-S** (record dw 0): re-used 12-22 trunk +0.03; new dw 2.5 mm.
- **M** (record dw 6.875 mm, k_roll_f 1.75): re-used 12-22 dw 6.25 mm + k_roll_f 1.625 (best 12-22 candidate, 8 vs 10); new dw 6.5625 mm + k_roll_f 1.6875.
- **HD-M** (record dw 2.5 mm, trunk -0.05, k_roll_f 1.25): re-used 12-22 dw 3.125 mm + k_roll_f 1.375 (68 vs 67 of 102 on 12-22); new dw 3.125 mm + k_roll_f 1.3125.
- **L** (record dw 27.5 mm, trunk +0.06): re-used 12-22 dw 28.75 mm + trunk 0.05 (46 vs 47 on 12-22); new dw 28.125 mm + trunk 0.055.
- **HD** (record dw 0, trunk -0.02, k_roll_f 1.5): re-used 12-22 k_roll_f 1.4375 (tie 68 on 12-22); new dw 0.625 mm + k_roll_f 1.4375.

## 4. Randomization range

New practice set **WIDE12** (6 runs, seeds 150-155), one step past WIDE11: friction stays at x0.00 (already the floor on WIDE11), pelvis mass +17 % -> +18 %, knee rating x0.875 / x1.125 -> x0.865 / x1.135, plus two combined runs (mass +15.5 % with friction x0.05; mass +18 % with friction x0.00). Push, terrain roughness and latency are still not perturbations this runner supports. WIDE12 is a practice set. No HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9 or stair held-out run was made.

## 5. Per-size before / after (strict 0 -> 0 everywhere; ESTIMATES)

"Upright" = runs that stay up out of 108 (stand 19, floors 11, uphill 12, WIDE1-11 66). "Before" = the 12-22 record (its 108 runs re-used from 12-22, WIDE12 simulated). "After" = the best candidate of this pass.

| Size | Record (before) | Best candidate | Upright of 108, before -> after | WIDE12 upright of 6, record -> candidate | Strict before -> after | Adopted | Record after 12-23 |
|---|---|---|---|---|---|---|---|
| S | dw 0 mm, trunk +0.05, k_roll_f 1.125 | trunk 0.045 (no k_roll_f) | 20 -> 20 | 1 / 6 -> 0 / 6 | 0 -> 0 | no (tie, WIDE12 lost) | dw 0 mm, trunk +0.05, k_roll_f 1.125 |
| HD-S | dw 0 mm | dw 2.5 mm | 0 -> 0 | 0 / 6 -> 0 / 6 | 0 -> 0 | no | dw 0 mm |
| M | dw 6.875 mm, k_roll_f 1.75 | dw 6.25 mm, k_roll_f 1.625 | 10 -> 8 | 0 / 6 -> 0 / 6 | 0 -> 0 | no | dw 6.875 mm, k_roll_f 1.75 |
| HD-M | dw 2.5 mm, trunk -0.05, k_roll_f 1.25 | dw 3.125 mm, trunk -0.05, k_roll_f 1.375 | 70 -> 70 | 2 / 6 -> 1 / 6 | 0 -> 0 | no (tie) | dw 2.5 mm, trunk -0.05, k_roll_f 1.25 |
| L | dw 27.5 mm, k_ank 2, trunk +0.06 | dw 28.75 mm, trunk +0.05 | 49 -> 48 | 2 / 6 -> 2 / 6 | 0 -> 0 | no | dw 27.5 mm, k_ank 2, trunk +0.06 |
| HD | dw 0 mm, trunk -0.02, k_roll_f 1.5 | dw 0 mm, trunk -0.02, k_roll_f 1.4375 | 70 -> 70 | 2 / 6 -> 2 / 6 | 0 -> 0 | no (tie) | dw 0 mm, trunk -0.02, k_roll_f 1.5 |

Other candidate, upright of 108 (WIDE12 of 6): S k_roll_f 1.0625 18 (0); HD-S trunk +0.03 0 (0); M dw 6.5625 mm + k_roll_f 1.6875 8 (0); HD-M dw 3.125 mm + k_roll_f 1.3125 65 (2); L dw 28.125 mm + trunk 0.055 47 (2); HD dw 0.625 mm + k_roll_f 1.4375 65 (2).

Including WIDE12 (upright of 114), record -> best candidate: S 21 -> 20, HD-S 0 -> 0, M 10 -> 8, HD-M 72 -> 71, L 51 -> 50, HD 72 -> 72.

Per-set upright runs, record -> best candidate: S WIDE7 1 -> 2, WIDE9 2 -> 1, WIDE12 1 -> 0. M uphill 9 -> 7. HD-M WIDE11 3 -> 2, WIDE12 2 -> 1, WIDE2 6 -> 5, WIDE4 5 -> 3, WIDE8 1 -> 4, WIDE9 2 -> 3. L floors 6 -> 7, uphill 1 -> 0, WIDE1 3 -> 2. HD uphill 8 -> 10, WIDE3 4 -> 3, WIDE9 3 -> 2.

The 20 mm RSU clearance margin still fails in every upright run at every size (upright runs with clearance 20 mm or more: 0 everywhere, before and after). Best (least negative) upright clearance: L record -14.9 mm, best candidate -13.9 mm; S record -26.7 mm; HD-M record -37.2 mm; HD record -41.9 mm; M record -56.5 mm (new candidate dw 6.5625 mm + k_roll_f 1.6875 -49.4 mm, but 8 vs 10 upright). HD-S has no upright run. Negative = inside the margin. ESTIMATE.

## 6. Next pass

This pass was stable (strict 0 held, no record changed or regressed) but nothing improved, so the next pass widens randomization one more step (WIDE13: mass +19 %, knee x0.855 / x1.145, friction at the x0.00 floor). The stance-width / trunk / ankle-roll neighbourhood of every record has now been searched finely for several passes without a gain: HD k_roll_f 1.4375 and 1.5 tie, HD-M dw 3.125 + k_roll_f 1.375 ties on 108 but loses on the newest wide sets, L dw 26.25-28.75 stays 1 below the record, S trunk 0.045 ties on 108 but loses WIDE12. Next lever idea: pair dw with the swing-knee / lift multipliers or k_ank at L, and try trunk-pitch offsets at M, which has had none. Keep the fast design (re-use cached deterministic runs, about 750 new runs) unless the box is idle and a fuller search is wanted. Jade's call for Craig's review; no hardware or spec change implied.

Reproduce: RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance12 --procs 2 (ran 7:59-8:16 AM PT on 12-23, 2 processes at nice 19, 756 new runs); compact results from --export-stance12 in `sim/mujoco/results/ankle_retune_2026-12-23.json`. The re-used 12-22 runs come from the 12-22 full run file (RSU_TUNE_FULL12).
