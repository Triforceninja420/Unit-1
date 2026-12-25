# ANKLE_RETUNE_2026-12-25.md — RSU ankle re-tune, pass 14: stance-width / hip-roll offset with k_ank 1.5 at L and a trunk-pitch offset -0.01 rad at M, fast pass with re-used 12-24 runs (branch only)

Written 2026-12-25 (PT) by Jade, branch auto-opt-ankle-2026-12-25, cut from main 8a03718. Step 5 of the daily "Unit-1 daily parts scan and auto-tune" routine (scheduled run, fired 7:52 AM PT on 12-25), under Craig's standing instruction for the daily ankle auto-tune (set up Dec 12, 2026, 1:54 AM PT). It continues the 2026-12-24 pass (pass 13, branch auto-opt-ankle-2026-12-24, head 069dd62, not merged into main). That pass's `--stance13` code in `sim/mujoco/rsu_tune.py` is carried forward onto this branch: main's `rsu_tune.py` (8a03718) is byte-identical to the 12-24 branch base a1253bf, so the 149 lines the 12-24 branch added apply unchanged, and main's newer checkpoint / boxing files are kept. Everything here is a MuJoCo sim ESTIMATE on practice and tuning sets only. No hardware or spec changed. main is untouched until Craig approves a branch.

## 1. Verdict

- **Strict stays 0 at every size** (strict = no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned), before and after. The 20 mm clearance margin is unchanged. ESTIMATE.
- **Adopted at S:** lift 1.0 -> 0.85 on the S record (dw 0, trunk +0.05, k_roll_f 1.125 kept): upright of 120 practice runs 21 -> 25, strict 0 -> 0, WIDE14 0 -> 0 of 6. The other five sizes keep their 12-24 records.
- **Randomization range widened one step** to WIDE14 (section 4).
- Completeness: 828 new runs planned (138 per size: record WIDE14 6, re-used candidate WIDE14 6, new candidate 126), 828 logged, 0 run errors. Ran 07:56:57-08:15:19 PT, 2 processes, nice 19, exit code 0; load 0.20 and no heavy python process at start. Only practice / tuning groups appear (ROBUST, TUNE, FLOOR_TUNE floors, PRACTICE_UP1 uphill, WIDE1-WIDE14). Each size's starting record equals its 12-24 record.

## 2. Fast pass design

Same design as 12-23 and 12-24: the runner is deterministic, so this pass **re-uses the 12-24 runs** of each size's record and of its best 12-24 candidate (120 runs each: 114 practice runs + WIDE13) and simulates only the new WIDE14 runs (6 per re-used configuration) plus one new candidate per size on the full sets (126 runs). That is 6 x (6 + 6 + 126) = **828 new runs** instead of 2,268. The re-used runs come from the 12-24 full run file (RSU_TUNE_FULL14); each re-used record's 120 runs were checked to be the 12-24 record.

## 3. The lever and the candidates

Lever: stance-width / hip-roll offset dw_mm (every planned footstep widened laterally by dw_mm per side), following the 12-24 next-pass note: at L try k_ank between 1 and 2 (k_ank 1.5 at the record dw 27.5 mm); at M try a small negative trunk-pitch offset (trunk -0.01 rad). The 12-24 note says "do not repeat swing_knee x1.25"; the 12-24 code's swing-knee step was the multiplier sk_f 1.25, which moved swing_knee 0.6 -> 0.75 at L, HD-M and S, and it is not repeated here. Other sizes, Jade's call: HD lift 0.6 -> 0.5 (the lift direction not tried on 12-24, where lift 0.75 lost), HD-M dw 2.8125 mm with k_roll_f 1.3125 (halfway from the record to the near-tie dw 3.125 / k_roll_f 1.375), S lift 1.0 -> 0.85, HD-S k_ank 1 -> 2. `trunk` is the controller's trunk pitch offset (rad, + = forward lean); `lift` multiplies the foot lift; k_ank is the ankle-gain multiplier. Controller settings in the sim only.

2 candidates per size, each on the full practice sets: ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1-WIDE13 (6 each) = 120 runs, plus WIDE14 (6). Best candidate = most upright runs of 120, ties by score5. **Adopted only if** strict does not drop, the upright total of 120 is higher than the record's, WIDE14 upright drops by at most 2 (STABLE_TOL_RUNS), and the net gain over 120 runs plus WIDE14 is positive.

- **L** (record dw 27.5 mm, k_ank 2, trunk +0.06, swing_knee 0.6): re-used 12-24 dw 28.75 mm + trunk 0.05 (50 vs 51 of 114 on 12-24); new k_ank 1.5 at the record.
- **M** (record dw 6.875 mm, k_roll_f 1.75, no trunk offset): re-used 12-24 dw 6.25 mm + k_roll_f 1.625 (8 vs 10); new trunk -0.01 rad on the record.
- **HD** (record dw 0, trunk -0.02, k_roll_f 1.5, lift 0.6): re-used 12-24 k_roll_f 1.4375 (tie 72); new lift 0.5.
- **HD-M** (record dw 2.5 mm, trunk -0.05, k_roll_f 1.25, swing_knee 0.6): re-used 12-24 dw 3.125 mm + k_roll_f 1.375 (71 vs 72); new dw 2.8125 mm + k_roll_f 1.3125.
- **S** (record dw 0, trunk +0.05, k_roll_f 1.125, swing_knee 0.6, lift 1.0): re-used 12-24 trunk 0.045 (20 vs 21); new lift 0.85.
- **HD-S** (record dw 0; 0 upright everywhere so far): re-used 12-24 dw 2.5 mm; new k_ank 2.

## 4. Randomization range

The 12-24 pass was stable: strict 0 held at every size, nothing was adopted, and no record changed or regressed (verified from its results: adopted False at all six sizes, and each 12-24 record equals its 12-23 record). Under the rule (widen one step if the previous pass was stable), this pass widens to **WIDE14** (6 runs, seeds 170-175), one step past WIDE13: friction stays at x0.00 (the floor since WIDE11), pelvis mass +19 % -> +20 %, knee rating x0.855 / x1.145 -> x0.845 / x1.155, plus two combined runs (mass +17.5 % with friction x0.05; mass +20 % with friction x0.00). Push, terrain roughness and latency are still not perturbations this runner supports. WIDE14 is a practice set. No HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10 or stair held-out run was made.

## 5. Per-size before / after (strict 0 -> 0 everywhere; ESTIMATES)

"Upright" = runs that stay up out of 120 (stand 19, floors 11, uphill 12, WIDE1-13 78), the same basis as the 12-24 "of 114" plus WIDE13. "Before" = the 12-24 record (its 120 runs re-used from 12-24, WIDE14 simulated). "After" = the best candidate of this pass.

| Size | Record (before) | Best candidate | Upright of 120, before -> after | WIDE14 upright of 6, record -> candidate | Strict before -> after | Adopted | Record after 12-25 |
|---|---|---|---|---|---|---|---|
| S | dw 0 mm, trunk +0.05, k_roll_f 1.125, lift 1.0 | lift 0.85, new | 21 -> 25 | 0 / 6 -> 0 / 6 | 0 -> 0 | **yes** | dw 0 mm, trunk +0.05, k_roll_f 1.125, lift 0.85 |
| HD-S | dw 0 mm | dw 2.5 mm, re-used | 0 -> 0 | 0 / 6 -> 0 / 6 | 0 -> 0 | no | dw 0 mm |
| M | dw 6.875 mm, k_roll_f 1.75 | dw 6.25 mm, k_roll_f 1.625, re-used | 10 -> 8 | 0 / 6 -> 0 / 6 | 0 -> 0 | no | dw 6.875 mm, k_roll_f 1.75 |
| HD-M | dw 2.5 mm, trunk -0.05, k_roll_f 1.25 | dw 3.125 mm, trunk -0.05, k_roll_f 1.375, re-used | 74 -> 73 | 2 / 6 -> 2 / 6 | 0 -> 0 | no | dw 2.5 mm, trunk -0.05, k_roll_f 1.25 |
| L | dw 27.5 mm, k_ank 2, trunk +0.06 | dw 28.75 mm, trunk +0.05, re-used | 53 -> 52 | 2 / 6 -> 2 / 6 | 0 -> 0 | no | dw 27.5 mm, k_ank 2, trunk +0.06 |
| HD | dw 0 mm, trunk -0.02, k_roll_f 1.5, lift 0.6 | dw 0 mm, trunk -0.02, k_roll_f 1.4375, re-used | 74 -> 74 | 2 / 6 -> 2 / 6 | 0 -> 0 | no (tie) | dw 0 mm, trunk -0.02, k_roll_f 1.5, lift 0.6 |

Lever values tried (new candidates), upright of 120 (WIDE14 of 6): S lift 0.85: 25 (0), adopted; L k_ank 1.5: 50 (1), uphill 1 -> 4 but floors 6 -> 3; M trunk -0.01: 6 (0), uphill 9 -> 5; HD lift 0.5: 65 (1); HD-M dw 2.8125 mm + k_roll_f 1.3125: 68 (2); HD-S k_ank 2: 0 (0).

S lift 0.85 by group, record -> new (upright): floors 2 -> 2, stand 0 -> 0, uphill 12 -> 10, WIDE1-13 7 -> 13. The gain is in the randomized WIDE runs; uphill lost 2.

Including WIDE14 (upright of 126), record -> best candidate: S 21 -> 25, HD-S 0 -> 0, M 10 -> 8, HD-M 76 -> 75, L 55 -> 54, HD 76 -> 76. On the 12-24 basis (of 114), record -> best candidate: S 21 -> 25, HD-S 0 -> 0, M 10 -> 8, HD-M 72 -> 71, L 51 -> 50, HD 72 -> 72.

The 20 mm RSU clearance margin still fails in every upright run at every size (upright runs with clearance 20 mm or more: 0 everywhere, before and after). Best (least negative) upright clearance: L record -14.9 mm (best candidate -13.9 mm; new k_ank 1.5 candidate -19.5 mm); S record -26.7 mm, adopted lift 0.85 -24.4 mm; HD-M record -37.2 mm; HD record -41.9 mm; M record -56.5 mm. HD-S has no upright run. Negative = inside the margin. ESTIMATE.

## 6. Next pass

This pass adopted S (lift 0.85, 21 -> 25 of 120) with strict 0 held and no record regressed, so it counts as stable and the next pass widens randomization one more step (WIDE15: seeds 180-185, friction at the x0.00 floor, mass +21 %, knee x0.835 / x1.165, combined runs mass +18.5 % with friction x0.05 and mass +21 % with friction x0.00), if that still counts as stable. At S, try lift steps around the new 0.85 (e.g. 0.75 and 0.925) on the new record. At L, k_ank 1.5 lost overall (53 -> 50 of 120) but raised uphill 1 -> 4, so a lift step at the record dw, the other untried L option from the 12-24 note, is next. At M both trunk directions lost on the current record (trunk +0.02: 4 of 114 on 12-24; trunk -0.01: 6 of 120), so trunk -0.02 is unlikely to help; a lift step is untried at M. Do not repeat swing_knee 0.75, HD lift 0.5 / 0.75, or HD-S k_ank 2. Keep the fast design (re-use cached deterministic runs, about 830 new runs). Jade's call for Craig's review; no hardware or spec change implied.

Reproduce: RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance14 --procs 2 (ran 7:57-8:15 AM PT on 12-25, nice 19, 828 new runs); compact results from --export-stance14 in `sim/mujoco/results/ankle_retune_2026-12-25.json`. The re-used 12-24 runs come from the 12-24 full run file (RSU_TUNE_FULL14).
