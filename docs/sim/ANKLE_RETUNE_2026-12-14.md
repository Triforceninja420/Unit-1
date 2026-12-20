# ANKLE_RETUNE_2026-12-14.md — RSU ankle re-tune, pass 3: stance width with the ankle-roll gain (branch only)

Written 2026-12-14 (PT) by Jade, branch `auto-opt-ankle-2026-12-14`, cut from main `590dd9b`. Step 5 of the daily "Unit-1 daily parts scan and auto-tune" routine (scheduled run, 7:46 AM PT). It continues docs/sim/ANKLE_RETUNE_2026-12-13.md on branch `auto-opt-ankle-2026-12-13` (not merged, so not on main; its `--stance2` code is carried into `sim/mujoco/rsu_tune.py` on this branch unchanged). Everything here is a MuJoCo sim ESTIMATE on practice and tuning sets only. No hardware or spec changed. main is untouched until Craig approves this branch.

## 1. Verdict

- **Strict stays 0 at every size** (strict = no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). Nothing passes, before or after. The 20 mm clearance margin is unchanged. ESTIMATE.
- **Adopted at two sizes** under the pass rule (section 2):
  - **HD-M:** ankle-roll gain x1.25 (k_ank_roll -2.763 -> -3.453 rad/m), stance width unchanged (dw 0). Upright runs over the 54 practice runs 35 -> 37, WIDE3 2 -> 6 of 6; stand set 9 -> 14 of 19. ESTIMATE.
  - **M:** stance width 5 mm per side (about 1.1 deg hip roll) with ankle-roll gain x1.5 (k_ank_roll -4.113 -> -6.169 rad/m). Upright 5 -> 7 of 54 (floors 1 -> 2, uphill 4 -> 5). ESTIMATE.
- **Not adopted:** S (upright 14 -> 12 of 54, no gain), HD-S (nothing stands, before or after), L (35 mm and the gain steps lose 7 upright runs), HD (loses 6, mostly uphill). These sizes keep the 12-13 pick of record.
- **Randomization range widened one step** to WIDE3 (section 3): the 12-13 pass was stable (strict 0 held, no record changed, so no practice count dropped).

## 2. The lever and the candidates

`dw_mm` widens every planned footstep laterally by dw_mm per side (as on 12-12 and 12-13). Equivalent hip-roll offset = atan(dw / hip-roll-to-ankle height); heights S 220.0, HD-S 236.5, M 253.0, HD-M 269.5, L and HD 286.0 mm. New this pass: `k_roll_f` multiplies the walk controller's lateral ankle-roll DCM feedback `k_ank_roll` (stance ankle-roll offset per m of lateral DCM error, rad/m, clipped by the existing `ank_roll_lim`); this is the "ankle-roll stabilizer gain step" planned in section 6 of the 12-13 doc. A quick check (L, seed0) confirmed the lever is live: k_roll_f 0 falls where 1.0 stays up.

- **L** (6 candidates, around dw 30 mm, k_ank 2): dw 35 mm with k_roll_f 1.0 / 1.25 / 1.5; dw 30 mm with 1.25 / 1.5; dw 40 mm with 1.5.
- **S, HD-S, M, HD-M, HD** (6 candidates each, around the round-4 pick): dw 0 mm with k_roll_f 0.75 / 1.25 / 1.5; dw 5 mm with 1.0 / 1.25 / 1.5.
- stab_gait still not used (it lost upright runs at every size in round 3).

Selection: 4 stand + 1 floor + 1 uphill practice run per candidate, key `score5` (strict, upright runs with clearance 20 mm or more, upright runs, median clearance, shorter knee saturation). The winner is scored on ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1 (6), WIDE2 (6) and the new WIDE3 (6); the 12-13 record is also run on WIDE3. **Adopted only if** strict does not drop, the upright total over stand + floors + uphill + WIDE1 + WIDE2 (54 runs) drops by at most 2, WIDE3 upright drops by at most 2, and there is a net gain.

## 3. Randomization range

New practice set **WIDE3** (6 runs, seeds 60-65), one step past WIDE2: friction x0.45 -> x0.40, pelvis mass +8 % -> +9 %, knee rating x0.965 / x1.035 -> x0.955 / x1.045, plus combined runs (mass +6.5 % with friction x0.45; mass +9 % with friction x0.40). Push, terrain roughness and latency are still not perturbations this runner supports, so they were not widened. WIDE3 is a practice set. No HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10 or stair held-out run was made.

## 4. Per-size before / after (strict / upright; ESTIMATES)

Before = the 12-13 pick of record (cached counts on stand, floors, uphill, WIDE1, WIDE2; a fresh WIDE3 run). After = the best candidate of this pass (adopted only at HD-M and M).

| Size | Stand /19 | Floors /11 | Uphill /12 | WIDE1 /6 | WIDE2 /6 | WIDE3 /6 (new) | Upright /54 | Best candidate | Adopted |
|---|---|---|---|---|---|---|---|---|---|
| S | 0/0 -> 0/0 | 0/2 -> 0/1 | 0/12 -> 0/11 | 0/0 -> 0/0 | 0/0 -> 0/0 | 0/0 -> 0/0 | 14 -> 12 | dw 5 mm (about 1.3 deg), k_roll_f 1.25 | no |
| HD-S | 0/0 -> 0/0 | 0/0 -> 0/0 | 0/0 -> 0/0 | 0/0 -> 0/0 | 0/0 -> 0/0 | 0/0 -> 0/0 | 0 -> 0 | dw 5 mm, k_roll_f 1.0 (nothing stands) | no |
| M | 0/0 -> 0/0 | 0/1 -> 0/2 | 0/4 -> 0/5 | 0/0 -> 0/0 | 0/0 -> 0/0 | 0/0 -> 0/0 | 5 -> 7 | dw 5 mm (about 1.1 deg), k_roll_f 1.5 | **yes** |
| HD-M | 0/9 -> 0/14 | 0/6 -> 0/5 | 0/11 -> 0/12 | 0/4 -> 0/3 | 0/5 -> 0/3 | 0/2 -> 0/6 | 35 -> 37 | dw 0, k_roll_f 1.25 | **yes** |
| L | 0/15 -> 0/9 | 0/4 -> 0/4 | 0/0 -> 0/0 | 0/3 -> 0/2 | 0/2 -> 0/2 | 0/2 -> 0/0 | 24 -> 17 | dw 30 mm (about 6.0 deg), k_roll_f 1.5 | no |
| HD | 0/18 -> 0/18 | 0/7 -> 0/7 | 0/11 -> 0/6 | 0/4 -> 0/3 | 0/3 -> 0/3 | 0/3 -> 0/3 | 43 -> 37 | dw 5 mm (about 1.0 deg), k_roll_f 1.0 | no |

Pick of record after this pass: S, HD-S, HD round-4 pick with dw 0 (unchanged); L dw 30 mm per side (about 6.0 deg hip roll), k_ank 2 (unchanged); **M dw 5 mm, k_roll_f 1.5**; **HD-M dw 0, k_roll_f 1.25**.

Worst measured clearance of the upright runs, record -> best candidate (mm, RSU envelope against the other leg; the 20 mm margin is kept at every size). "Before" stand / floor / uphill values at S, HD-S and HD are the section-12 rescore minimum over all runs, fallen or not.

| Size | Stand | Floors | Uphill | WIDE3 |
|---|---|---|---|---|
| HD-M | -54.1 -> -60.1 (best run -39.2) | -51.1 -> -47.4 | -56.9 -> -57.5 | -70.0 -> -72.1 |
| M | none upright | -60.1 -> -62.5 | -73.7 -> -69.6 | none upright |
| L | -33.0 -> -22.4 (best run -16.8) | -21.2 -> -20.1 | none upright | -19.7 -> none upright |
| HD | -74.2 -> -57.0 | -65.4 -> -54.0 | -76.0 -> -55.8 | -52.3 -> -50.1 |
| S | -35.5 -> none upright | -34.2 -> -26.8 | -34.9 -> -29.1 | none upright |

Best speed fraction of any upright run: 0.36 of planned (HD-M stand set, after). Nothing reaches the 50 % speed rule.

## 5. What it means

- A stronger lateral ankle-roll feedback helps the two middle sizes stay up: HD-M gains 5 upright stand runs and holds all 6 of the new WIDE3 runs; M gains 1 floor and 1 uphill run. It does not move clearance toward +20 mm at either size (HD-M worst stand clearance -54.1 -> -60.1 mm; ESTIMATE).
- At L the 35 mm step and the ankle-roll gain steps narrow the worst clearance (-33.0 -> -22.4 mm) but cost 6 stand runs; the clearance-versus-balance trade seen on 12-13 holds. At HD, uphill drops 11 -> 6 with any change.
- S and HD-S still do not stand on the stand set; their standing envelope gap is leg spacing in CAD (section 7).

## 6. Jade's calls for Craig's review

- Adopt the HD-M and M candidates on this branch (they met the pass rule); keep the other four 12-13 picks.
- Widened randomization one step to WIDE3 (the previous pass was stable).
- Next pass: this pass was stable (strict 0 held, adopted sizes improved, no record lost runs), so widen one more step; try the ankle-roll gain at L with dw 25-30 mm and ank_roll_lim steps, and HD-M / M gain fine steps (x1.1-1.4).

## 7. Cannot move without hardware

Unchanged from section 8 of `ANKLE_RETUNE_2026-12-12.md`: the S and HD-S standing envelope gap is leg spacing in CAD; the AK45-10 knee saturation under the RSU shank mass (E107) caps speed; the clearance and speed gates fail at all six sizes with controller-only changes. For the fabricator: whether motor mass can move up the shank.

## 8. Data hygiene and compute

Practice sets only: ROBUST + TUNE, FLOOR_TUNE x seed 0, PRACTICE_UP1, WIDE1, WIDE2, WIDE3. Sets digest unchanged from section 6 of `RSU_ANKLE_TUNING.md`. 2 worker processes at nice 19 (box limit 2; no other heavy process was running at start), 612 runs, about 15.7 min wall (7:51-8:07 AM PT). Results: `sim/mujoco/results/ankle_retune_2026-12-14.json` (compact per-size summary, `stance_1214` fields, written by `rsu_tune.py --export-stance3`; per-run records kept on the box at /workspace/unit1_ankle_retune/rsu_ankle_tuning.1214.json, not committed). Re-run: `RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance3 --procs 2` (needs the 12-13 full run file, env `RSU_TUNE_FULL3`).
