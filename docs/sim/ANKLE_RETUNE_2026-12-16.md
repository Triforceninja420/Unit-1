# ANKLE_RETUNE_2026-12-16.md — RSU ankle re-tune, pass 5: trunk pitch and swing-knee lift with stance width (branch only)

Written 2026-12-16 (PT) by Jade, branch `auto-opt-ankle-2026-12-16`, cut from main `590dd9b`. Step 5 of the daily "Unit-1 daily parts scan and auto-tune" routine (scheduled run, 7:46 AM PT). It continues the 2026-12-15 pass (branch auto-opt-ankle-2026-12-15, still not merged, so not on main; its `--stance4` code and the earlier stance passes are carried into `sim/mujoco/rsu_tune.py` on this branch unchanged). The 12-13 and 12-14 ankle branches are also still unmerged. Everything here is a MuJoCo sim ESTIMATE on practice and tuning sets only. No hardware or spec changed. main is untouched until Craig approves a branch.

## 1. Verdict

- **Strict stays 0 at every size** (strict = no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). Nothing passes, before or after. The 20 mm clearance margin is unchanged. ESTIMATE.
- **Adopted (pass rule met): HD-M and L, both with a trunk pitch offset.**
  - **HD-M** trunk -0.05 rad (about 2.9 deg backward lean), dw 0, k_roll_f 1.25 kept: upright 45 -> 51 of 60 practice runs, WIDE5 0 -> 2 of 6, stand 14 -> 18 of 19.
  - **L** trunk +0.05 rad (about 2.9 deg forward lean), dw 30 mm kept: upright 28 -> 30 of 60, WIDE5 2 -> 3 of 6; worst stand clearance -33.0 -> -24.3 mm, but the worst WIDE5 clearance of an upright run went -21.5 -> -50.8 mm.
- **Not adopted:** S (14 -> 11 of 60), M (7 -> 5), HD (49 -> 43; the dw 5 mm candidate lost 5 uphill runs), HD-S (0 -> 0, nothing stands). These keep their 12-15 picks of record.
- **Randomization range widened one step** to WIDE5 (section 3): the 12-15 pass was stable (strict 0 held at every size and no record changed).

## 2. The lever and the candidates

Following the 12-15 "Next pass" note (roll lever looks exhausted; try trunk pitch / swing-knee lift). `trunk` adds to the controller's trunk pitch `trunk_pitch` (rad, + = forward lean; 0.05 rad = 2.9 deg). `sk_f` multiplies the record's swing-knee multiplier `swing_knee` on `swing_knee_deg` (extra swing-knee flexion at mid swing, which also flexes the hip and dorsiflexes the swing ankle by half of it). `dw_mm` is the stance-width lever of the earlier passes (every planned footstep widened laterally by dw_mm per side). These are controller settings in the sim only.

6 candidates per size, around the 12-15 record:
- **S, HD-S, M, HD-M, HD:** trunk +0.05; trunk -0.05; swing knee x0.8; swing knee x1.25; dw +5 mm per side; trunk +0.05 with swing knee x0.8.
- **L** (record dw 30 mm): trunk +0.05; trunk -0.05; swing knee x0.8; swing knee x1.25; dw 25 mm; trunk +0.05 with dw 25 mm.

Selection: 4 stand + 1 floor + 1 uphill practice run per candidate, key `score5`. The winner is then scored on ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1-WIDE4 (6 each) and the new WIDE5, and the record is run on WIDE5. **Adopted only if** strict does not drop, the upright total over those 60 runs drops by at most 2 (STABLE_TOL_RUNS), WIDE5 upright drops by at most 2, and there is a net gain.

Selection ranking (upright of 6 selection runs, best first): HD-M trunk -0.05 (6) beat the rest (1-4); L trunk +0.05 (5, best median clearance -19.2 mm) ahead of four other candidates at 5 and trunk -0.05 at 2; HD dw 5 (6) beat the rest (4-5); S dw 5 (1); M trunk -0.05 (1); HD-S all 0.

## 3. Randomization range

New practice set **WIDE5** (6 runs, seeds 80-85), one step past WIDE4: friction x0.35 -> x0.30, pelvis mass +10 % -> +11 %, knee rating x0.945 / x1.055 -> x0.935 / x1.065, plus two combined runs (mass +8.5 % with friction x0.35; mass +11 % with friction x0.30). Push, terrain roughness and latency are still not perturbations this runner supports, so they were not widened. WIDE5 is a practice set. No HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10 or stair held-out run was made.

## 4. Per-size before / after (strict 0 -> 0 everywhere; ESTIMATES)

"Upright" = runs that stay up (no fall, end tilt 10 deg or less) out of 60 (stand 19, floors 11, uphill 12, WIDE1-4 24). "Before" = the 12-15 record. "After" = the adopted candidate at HD-M and L, otherwise the best candidate of this pass (not adopted).

| Size | Record (before) | Upright of 60, before -> after | WIDE5 upright of 6, record -> candidate | Best candidate | Strict before -> after | Adopted |
|---|---|---|---|---|---|---|
| S | dw 0 mm | 14 -> 11 | 0 / 6 -> 1 / 6 | dw 5 | 0 -> 0 | no |
| HD-S | dw 0 mm | 0 -> 0 | 0 / 6 -> 0 / 6 | trunk +0.05 | 0 -> 0 | no |
| M | dw 5 mm, k_roll_f 1.5 | 7 -> 5 | 0 / 6 -> 0 / 6 | trunk -0.05 | 0 -> 0 | no |
| HD-M | dw 0 mm, k_roll_f 1.25 | 45 -> 51 | 0 / 6 -> 2 / 6 | trunk -0.05 | 0 -> 0 | **yes** |
| L | dw 30 mm, k_ank 2 | 28 -> 30 | 2 / 6 -> 3 / 6 | trunk +0.05 | 0 -> 0 | **yes** |
| HD | dw 0 mm | 49 -> 43 | 2 / 6 -> 2 / 6 | dw 5 | 0 -> 0 | no |

Per-set upright runs, record -> candidate: HD-M stand 14 -> 18, floors 5 -> 7, uphill 12 -> 11, WIDE1 3 -> 6, WIDE2 3 -> 2, WIDE3 6 -> 4, WIDE4 2 -> 3. L stand 15 -> 14, floors 4 -> 5, uphill 0 -> 1, WIDE1 3 -> 3, WIDE2 2 -> 3, WIDE3 2 -> 2, WIDE4 2 -> 2. HD stand 18 -> 18, floors 7 -> 7, uphill 11 -> 6. S uphill 12 -> 9. M floors 2 -> 0.

The 20 mm RSU clearance margin still fails in every upright run at every size (upright runs with clearance 20 mm or more: 0 everywhere). Best (least negative) upright clearance after the pass: HD-M -36.6 mm (stand), L -13.5 mm (WIDE5), HD -40.5 mm (stand), S -20.1 mm (uphill), M -55.9 mm (uphill). Negative = inside the margin. ESTIMATE.

## 5. Next pass

This pass was stable (strict 0 held; adopted gains at HD-M and L; the non-adopted losses at S, M and HD are candidates that were rejected, not record regressions) -> widen one more step (WIDE6), Jade's call. Lever ideas: trunk pitch fine steps around the new HD-M (-0.05) and L (+0.05) records (e.g. -0.03 / -0.07 at HD-M, +0.03 / +0.07 at L), trunk -0.05 at HD (second in HD selection, 5 of 6), and the swing-knee steps, which did not win selection at any size this pass. S, M and HD-S still do not stand on the stand set. Jade's call for Craig's review; no hardware or spec change implied.

Reproduce: `RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance5 --procs 2` (run 7:48-8:05 AM PT, 2 processes at nice 19, 684 runs), compact results from `--export-stance5` in `sim/mujoco/results/ankle_retune_2026-12-16.json`.
