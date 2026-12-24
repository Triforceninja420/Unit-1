# ANKLE_RETUNE_2026-12-24.md — RSU ankle re-tune, pass 13: stance-width / hip-roll offset with swing-knee / foot-lift multipliers (trunk-pitch offset at M), fast pass with re-used 12-23 runs (branch only)

Written 2026-12-24 (PT) by Jade, branch auto-opt-ankle-2026-12-24, cut from main a1253bf (which includes the 2026-12-23 pass, merged by PR #107). Step 5 of the daily "Unit-1 daily parts scan and auto-tune" routine (scheduled run, fired 7:47 AM PT on 12-24), under Craig's standing instruction for the daily ankle auto-tune (set up Dec 12, 2026, 1:54 AM PT). It continues the 2026-12-23 pass (`docs/sim/ANKLE_RETUNE_2026-12-23.md`). Everything here is a MuJoCo sim ESTIMATE on practice and tuning sets only. No hardware or spec changed. main is untouched until Craig approves a branch.

## 1. Verdict

- **Strict stays 0 at every size** (strict = no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned), before and after. The 20 mm clearance margin is unchanged. ESTIMATE.
- **Nothing adopted.** Every size keeps its 12-23 record (which is its 12-22 record).
- **Randomization range widened one step** to WIDE13 (section 4).
- Completeness: 792 new runs planned (132 per size: record WIDE13 6, re-used candidate WIDE13 6, new candidate 120), 0 run errors. The per-run log holds 799 lines because HD-M was restarted: the pass began at 07:50:32 PT with 1 process (another job, a render, was using about 3 cores), and at 08:06:14 PT, with the box idle, the driver was restarted with 2 processes; HD-M had 7 logged runs at that point, which were re-simulated (7 repeated lines) and are not used; the results file holds exactly 132 new runs per size. Finished 08:16:07 PT, exit code 0, all at nice 19. Only practice / tuning groups appear (ROBUST, TUNE, FLOOR_TUNE floors, PRACTICE_UP1 uphill, WIDE1-WIDE13). Each size's starting record equals its 12-23 record.

## 2. Fast pass design

Same design as 12-23: the runner is deterministic, so this pass **re-uses the 12-23 runs** of each size's record and of its best 12-23 candidate (114 runs each: 108 practice runs + WIDE12) and simulates only the new WIDE13 runs (6 per re-used configuration) plus one new candidate per size on the full sets (120 runs). That is 6 x (6 + 6 + 120) = **792 new runs** instead of 2,160.

## 3. The lever and the candidates

Lever: stance-width / hip-roll offset dw_mm (every planned footstep widened laterally by dw_mm per side), following the 12-23 next-pass note: pair dw with the swing-knee / foot-lift multipliers or k_ank at L, and try trunk-pitch offsets at M. `swing_knee` multiplies the swing-knee flexion `swing_knee_deg`; `lift` multiplies the foot lift; `trunk` is the controller's trunk pitch offset (rad, + = forward lean). Controller settings in the sim only.

2 candidates per size, each on the full practice sets: ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1-WIDE12 (6 each) = 114 runs, plus WIDE13 (6). Best candidate = most upright runs of 114, ties by score5. **Adopted only if** strict does not drop, the upright total of 114 is higher than the record's, WIDE13 upright drops by at most 2 (STABLE_TOL_RUNS), and the net gain over 114 runs plus WIDE13 is positive.

- **L** (record dw 27.5 mm, k_ank 2, trunk +0.06, swing_knee 0.6): re-used 12-23 dw 28.75 mm + trunk 0.05 (48 vs 49 of 108 on 12-23); new dw 26.875 mm + swing_knee 0.75.
- **M** (record dw 6.875 mm, k_roll_f 1.75, no trunk offset): re-used 12-23 dw 6.25 mm + k_roll_f 1.625 (8 vs 10); new trunk +0.02 rad on the record.
- **HD** (record dw 0, trunk -0.02, k_roll_f 1.5, lift 0.6): re-used 12-23 k_roll_f 1.4375 (tie 70); new lift 0.75.
- **HD-M** (record dw 2.5 mm, trunk -0.05, k_roll_f 1.25, swing_knee 0.6): re-used 12-23 dw 3.125 mm + k_roll_f 1.375 (tie 70); new dw 3.125 mm + swing_knee 0.75.
- **S** (record dw 0, trunk +0.05, k_roll_f 1.125, swing_knee 0.6): re-used 12-23 trunk 0.045 (tie 20); new swing_knee 0.75.
- **HD-S** (record dw 0; 0 upright everywhere so far): re-used 12-23 dw 2.5 mm; new dw 1.25 mm + lift 1.25.

## 4. Randomization range

The 12-23 pass was stable: strict 0 held at every size, nothing was adopted, and no record changed or regressed (its own next-pass note: "stable but no gain -> WIDE13"). Under the rule (widen one step if the previous pass was stable, practice counts held or improved), this pass widens to **WIDE13** (6 runs, seeds 160-165), one step past WIDE12: friction stays at x0.00 (the floor since WIDE11), pelvis mass +18 % -> +19 %, knee rating x0.865 / x1.135 -> x0.855 / x1.145, plus two combined runs (mass +16.5 % with friction x0.05; mass +19 % with friction x0.00). Push, terrain roughness and latency are still not perturbations this runner supports. WIDE13 is a practice set. No HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9 or stair held-out run was made.

## 5. Per-size before / after (strict 0 -> 0 everywhere; ESTIMATES)

"Upright" = runs that stay up out of 114 (stand 19, floors 11, uphill 12, WIDE1-12 72), the same basis as the 12-23 "of 108" plus WIDE12. "Before" = the 12-23 record (its 114 runs re-used from 12-23, WIDE13 simulated). "After" = the best candidate of this pass.

| Size | Record (before) | Best candidate | Upright of 114, before -> after | WIDE13 upright of 6, record -> candidate | Strict before -> after | Adopted | Record after 12-24 |
|---|---|---|---|---|---|---|---|
| S | dw 0 mm, trunk +0.05, k_roll_f 1.125 | trunk 0.045 (no k_roll_f), re-used | 21 -> 20 | 0 / 6 -> 0 / 6 | 0 -> 0 | no | dw 0 mm, trunk +0.05, k_roll_f 1.125 |
| HD-S | dw 0 mm | dw 2.5 mm, re-used | 0 -> 0 | 0 / 6 -> 0 / 6 | 0 -> 0 | no | dw 0 mm |
| M | dw 6.875 mm, k_roll_f 1.75 | dw 6.25 mm, k_roll_f 1.625, re-used | 10 -> 8 | 0 / 6 -> 0 / 6 | 0 -> 0 | no | dw 6.875 mm, k_roll_f 1.75 |
| HD-M | dw 2.5 mm, trunk -0.05, k_roll_f 1.25 | dw 3.125 mm, trunk -0.05, k_roll_f 1.375, re-used | 72 -> 71 | 2 / 6 -> 2 / 6 | 0 -> 0 | no | dw 2.5 mm, trunk -0.05, k_roll_f 1.25 |
| L | dw 27.5 mm, k_ank 2, trunk +0.06 | dw 28.75 mm, trunk +0.05, re-used | 51 -> 50 | 2 / 6 -> 2 / 6 | 0 -> 0 | no | dw 27.5 mm, k_ank 2, trunk +0.06 |
| HD | dw 0 mm, trunk -0.02, k_roll_f 1.5 | dw 0 mm, trunk -0.02, k_roll_f 1.4375, re-used | 72 -> 72 | 2 / 6 -> 2 / 6 | 0 -> 0 | no (tie) | dw 0 mm, trunk -0.02, k_roll_f 1.5 |

Lever values tried (new candidates), upright of 114 (WIDE13 of 6): L dw 26.875 mm + swing_knee 0.75: 30 (1), stand 18 -> 10; M trunk +0.02: 4 (0), uphill 9 -> 3; HD lift 0.75: 65 (2); HD-M dw 3.125 mm + swing_knee 0.75: 63 (2); S swing_knee 0.75: 15 (1); HD-S dw 1.25 mm + lift 1.25: 0 (0). Every new lever lost to the record.

Including WIDE13 (upright of 120), record -> best candidate: S 21 -> 20, HD-S 0 -> 0, M 10 -> 8, HD-M 74 -> 73, L 53 -> 52, HD 74 -> 74. On the 12-23 basis (of 108), record -> best candidate: S 20 -> 20, HD-S 0 -> 0, M 10 -> 8, HD-M 70 -> 70, L 49 -> 48, HD 70 -> 70.

The 20 mm RSU clearance margin still fails in every upright run at every size (upright runs with clearance 20 mm or more: 0 everywhere, before and after). Best (least negative) upright clearance: L record -14.9 mm (best candidate -13.9 mm); S record -26.7 mm; HD-M record -37.2 mm; HD record -41.9 mm; M record -56.5 mm. HD-S has no upright run. Negative = inside the margin. ESTIMATE.

## 6. Next pass

This pass was stable (strict 0 held, no record changed or regressed) but nothing improved, so under the same rule the next pass widens randomization one more step (WIDE14: mass +20 %, knee x0.845 / x1.155, friction at the x0.00 floor, seeds 170-175). The swing-knee x1.25 step lost clearly at L (51 -> 30), HD-M (72 -> 63) and S (21 -> 15); lift x1.25 lost at HD (72 -> 65); trunk +0.02 lost at M (10 -> 4). Do not repeat swing_knee x1.25. Untried at L: k_ank between 1 and 2 (e.g. 1.5) or lift steps at the record dw; at M a small negative trunk offset (-0.01 / -0.02) is the only trunk direction not yet tried on the current record. Keep the fast design (re-use cached deterministic runs, about 800 new runs). Jade's call for Craig's review; no hardware or spec change implied.

Reproduce: RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance13 --procs 2 (ran 7:50-8:16 AM PT on 12-24, nice 19, 792 new runs); compact results from --export-stance13 in `sim/mujoco/results/ankle_retune_2026-12-24.json`. The re-used 12-23 runs come from the 12-23 full run file (RSU_TUNE_FULL13).
