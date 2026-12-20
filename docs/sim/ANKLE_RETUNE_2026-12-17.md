# ANKLE_RETUNE_2026-12-17.md — RSU ankle re-tune, pass 6: trunk-pitch fine steps with stance width (branch only)

Written 2026-12-17 (PT) by Jade, branch `auto-opt-ankle-2026-12-17`, cut from main `590dd9b`. Step 5 of the daily "Unit-1 daily parts scan and auto-tune" routine (scheduled run, 7:48 AM PT), under Craig's standing instruction for the daily ankle auto-tune (set up Dec 12, 2026, 1:54 AM PT). It continues the 2026-12-16 pass (branch auto-opt-ankle-2026-12-16, head `3f847d1`, still not merged, so not on main; its `--stance5` code and the earlier stance passes are carried into `sim/mujoco/rsu_tune.py` on this branch unchanged). The 12-13, 12-14 and 12-15 ankle branches are also still unmerged; main is still `590dd9b`, unchanged since the 12-14 pass. Everything here is a MuJoCo sim ESTIMATE on practice and tuning sets only. No hardware or spec changed. main is untouched until Craig approves a branch.

## 1. Verdict

- **Strict stays 0 at every size** (strict = no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). Nothing passes, before or after. The 20 mm clearance margin is unchanged. ESTIMATE.
- **Nothing adopted.** No candidate improved the practice count at its size, so every size keeps its 12-16 pick of record (HD-M trunk -0.05 rad, L trunk +0.05 rad with dw 30 mm, the rest as before).
- **Randomization range widened one step** to WIDE6 (section 3): the 12-16 pass was stable (strict 0 held at every size; gains adopted at HD-M and L raised the practice counts; the rejected candidates at S, M and HD were not record changes).

## 2. The lever and the candidates

Following the 12-16 "Next pass" note: trunk-pitch fine steps around the new records (HD-M -0.03 / -0.07, L +0.03 / +0.07) and trunk -0.05 at HD (second in HD selection on 12-16). `trunk` is the controller's trunk pitch offset (rad, + = forward lean; 0.05 rad = 2.9 deg). `dw_mm` is the stance-width lever of the earlier passes (every planned footstep widened laterally by dw_mm per side). Swing-knee steps, which won selection at no size on 12-16, were not retried. These are controller settings in the sim only.

6 candidates per size, around the 12-16 record:
- **HD-M** (record trunk -0.05, dw 0): trunk -0.03; trunk -0.07; trunk -0.01; trunk -0.09; dw 5 mm (trunk -0.05 kept); dw 5 mm with trunk -0.03.
- **L** (record trunk +0.05, dw 30 mm): trunk +0.03; trunk +0.07; trunk +0.01; trunk +0.09; dw 35 mm (trunk +0.05 kept); dw 35 mm with trunk +0.03.
- **S, HD-S, M, HD** (records trunk 0): trunk +0.03; trunk -0.03; trunk +0.07; trunk -0.07; dw +5 mm per side (M 5 -> 10 mm); trunk -0.05.

Selection: 4 stand + 1 floor + 1 uphill practice run per candidate, key `score5`. The winner is then scored on ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1-WIDE5 (6 each) and the new WIDE6, and the record is run on WIDE6. **Adopted only if** strict does not drop, the upright total over those 72 runs is higher than the record's, WIDE6 upright drops by at most 2 (STABLE_TOL_RUNS), and there is a net gain.

Selection ranking (upright of 6 selection runs, best first; median clearance of the upright runs in brackets):
- **HD-M:** trunk -0.09 (6, -38.8 mm), trunk -0.03 (6, -39.5), dw 5 (6, -39.8), trunk -0.07 (5), dw 5 with trunk -0.03 (5), trunk -0.01 (4). Winner trunk -0.09.
- **L:** trunk +0.09 (6, -15.8 mm), dw 35 (5, -13.1), dw 35 with trunk +0.03 (5, -13.6), trunk +0.07 (5), trunk +0.01 (5), trunk +0.03 (5). Winner trunk +0.09.
- **HD:** dw 5 (6, -46.7 mm), trunk -0.07 (6, -50.9), trunk -0.03 (6, -51.9), trunk +0.07 (6, -54.2), trunk +0.03 (5), trunk -0.05 (5). Winner dw 5, the same candidate that lost 6 upright runs on 12-16.
- **S:** dw 5 (1, -22.7 mm) ahead of the five trunk candidates (1 each, -30.5 to -34.3). **M:** trunk +0.03 (1). **HD-S:** all 0.

## 3. Randomization range

New practice set **WIDE6** (6 runs, seeds 90-95), one step past WIDE5: friction x0.30 -> x0.25, pelvis mass +11 % -> +12 %, knee rating x0.935 / x1.065 -> x0.925 / x1.075, plus two combined runs (mass +9.5 % with friction x0.30; mass +12 % with friction x0.25). Push, terrain roughness and latency are still not perturbations this runner supports, so they were not widened. WIDE6 is a practice set. No HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10 or stair held-out run was made.

## 4. Per-size before / after (strict 0 -> 0 everywhere; ESTIMATES)

"Upright" = runs that stay up (no fall, end tilt 10 deg or less) out of 72 (stand 19, floors 11, uphill 12, WIDE1-5 30). "Before" = the 12-16 record. "After" = the best (selection-winning) candidate of this pass, none adopted. The 72-run basis adds WIDE5 to the 12-16 "of 60" basis, so the before counts are higher than on 12-16: HD-M 51 + 2, L 30 + 3, HD 49 + 2.

| Size | Record (before), kept | Lever of the record (dw mm / trunk rad) | Upright of 72, before -> after | WIDE6 upright of 6, record -> candidate | Best candidate | Strict before -> after | Adopted |
|---|---|---|---|---|---|---|---|
| S | dw 0 mm | 0 / 0 | 14 -> 12 | 0 / 6 -> 0 / 6 | dw 5 | 0 -> 0 | no |
| HD-S | dw 0 mm | 0 / 0 | 0 -> 0 | 0 / 6 -> 0 / 6 | trunk +0.07 | 0 -> 0 | no |
| M | dw 5 mm, k_roll_f 1.5 | 5 / 0 | 7 -> 6 | 0 / 6 -> 0 / 6 | trunk +0.03 | 0 -> 0 | no |
| HD-M | dw 0 mm, k_roll_f 1.25, trunk -0.05 | 0 / -0.05 | 53 -> 48 | 2 / 6 -> 3 / 6 | trunk -0.09 | 0 -> 0 | no |
| L | dw 30 mm, k_ank 2, trunk +0.05 | 30 / +0.05 | 33 -> 32 | 2 / 6 -> 2 / 6 | trunk +0.09 | 0 -> 0 | no |
| HD | dw 0 mm | 0 / 0 | 51 -> 45 | 3 / 6 -> 2 / 6 | dw 5 | 0 -> 0 | no |

Per-set upright runs, record -> candidate: HD-M stand 18 -> 19, floors 7 -> 3, uphill 11 -> 7, WIDE1 6 -> 6, WIDE2 2 -> 5, WIDE3 4 -> 3, WIDE4 3 -> 3, WIDE5 2 -> 2. L stand 14 -> 13, floors 5 -> 6, uphill 1 -> 4, WIDE1 3 -> 2, WIDE2 3 -> 2, WIDE3 2 -> 2, WIDE4 2 -> 1, WIDE5 3 -> 2. HD stand 18 -> 18, floors 7 -> 7, uphill 11 -> 6. S uphill 12 -> 9. M floors 2 -> 1.

The 20 mm RSU clearance margin still fails in every upright run at every size (upright runs with clearance 20 mm or more: 0 everywhere, before and after). Best (least negative) upright clearance of the kept records: HD-M -36.6 mm (stand and WIDE4), L -13.5 mm (WIDE5). Negative = inside the margin. ESTIMATE.

## 5. Next pass

This pass was stable (strict 0 held at every size and no record changed) -> widen one more step (WIDE7), Jade's call. Lever: selection picked the extreme trunk step at HD-M (-0.09) and L (+0.09), and both lost on the full practice sets (floors and uphill at HD-M); at HD, selection again picked dw 5, which repeats the 12-16 loss. Ideas: score the second and third selection candidates on the full practice sets as well (HD-M trunk -0.03, L dw 35 mm), and stop retrying dw 5 at HD and S, where it has now lost twice. Trunk pitch around the HD-M and L records looks close to its best at -0.05 / +0.05. S, M and HD-S still do not stand on the stand set. Jade's call for Craig's review; no hardware or spec change implied.

Reproduce: `RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance6 --procs 2` (run 7:50-8:09 AM PT, 2 processes at nice 19, 720 runs), compact results from `--export-stance6` in `sim/mujoco/results/ankle_retune_2026-12-17.json`.
