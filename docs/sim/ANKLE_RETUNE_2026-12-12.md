# ANKLE_RETUNE_2026-12-12.md — RSU ankle re-tune with a stance-width lever (branch only)

Written 2026-12-12 (PT) by Jade, branch `auto-opt-ankle-2026-12-12`. Craig asked at 3:24 AM PT for step 5 of the daily routine to run early (ahead of 7:45 AM). The lever is the stance-width / hip-roll offset that Craig picked at 6:56 PM PT on Dec 11 (section 12 of `docs/sim/RSU_ANKLE_TUNING.md`). Everything here is a MuJoCo sim ESTIMATE on practice and tuning sets only. No hardware or spec changed. main is untouched until Craig approves this branch.

## 1. Verdict

- **Strict stays 0 at every size** (strict = no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). Nothing passes, before or after.
- **The lever helps at L only.** At L, a 30 mm per-side widening (feet 60 mm further apart, hip-roll offset about 6.0 deg) with k_ank 2 takes upright runs from 3 to 19 over the 42 practice runs (stand 2 -> 15 of 19, floors 1 -> 4 of 11, uphill 0 -> 0 of 12), and the worst upright clearance from -75.6 mm to -33.0 mm on the stand set. It is still 13 mm short of the 20 mm margin at its best run (-17.9 mm), so it does not pass.
- **At S, HD-S, M, HD-M and HD the lever is not adopted** (no gain, or a loss of upright runs). The pick of record stays the round-4 pick at those sizes.
- **Randomization range widened one step** (section 3).

## 2. The lever

`dw_mm` widens every planned footstep laterally by dw_mm per side (planned foot-to-foot width + 2 x dw_mm), in `sim/mujoco/rsu_tune.py --stance`. Equivalent hip-roll offset = atan(dw / hip-roll-to-ankle height), heights from the model: S 220.0, HD-S 236.5, M 253.0, HD-M 269.5, L and HD 286.0 mm. Grid: 0, 5, 10, 15, 20, 30 mm, each with the pick's k_ank and k_ank toggled 1 <-> 2 (12 candidates per size). Selection runs: 4 stand + 1 floor + 1 uphill practice run per candidate, key = strict, upright runs with clearance 20 mm or more, upright runs, median clearance, shorter knee saturation. The pick is scored on ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12) and the widened set WIDE1 (6). Adopted only if strict does not drop and upright runs over stand + floors + uphill drop by at most 2.

HD was first run on a coarse grid (0, 10, 20, 30, 40 mm; every run at 20 mm or more fell) and rerun on the finer grid above (the coarse result is kept in the JSON as `stance_1212_coarse`). L's best candidate is at the top of the grid (30 mm); 40 mm was not tried at L (see section 7).

## 3. Randomization range

The previous pass was stable (strict 0 held at every size and upright counts moved by at most 2 runs per set between section 11 and the section-12 rescore, tolerance 2 runs), so the range widened one step. New practice set WIDE1 (6 runs, seeds 40-45): friction x0.55 -> x0.50, pelvis mass +6 % -> +7 %, knee rating x0.985 / x1.015 -> x0.975 / x1.025, plus two combined runs. Push, terrain-roughness and latency are not perturbations the runner supports, so they were not widened. WIDE1 is a practice set; no HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10 or stair held-out run was made.

## 4. Per-size before / after (strict / upright; ESTIMATES)

Before = round-4 pick of record, cached section-12 rescore (stand, floors, uphill) and a fresh WIDE1 run. After = the pick of record after this pass. Sizes marked "kept" tested a candidate and rejected it, so the after counts there are the before counts.

| Size | Stand /19 | Floors /11 | Uphill /12 | WIDE1 /6 | Lever of record |
|---|---|---|---|---|---|
| S | 0/0 -> 0/0 | 0/2 -> 0/2 | 0/12 -> 0/12 | 0/0 -> 0/0 | none (dw 0, kept; 20 mm tested: upright 14 -> 3, rejected) |
| HD-S | 0/0 -> 0/0 | 0/0 -> 0/0 | 0/0 -> 0/0 | 0/0 -> 0/0 | none (nothing stands in selection, kept) |
| M | 0/0 -> 0/0 | 0/1 -> 0/1 | 0/4 -> 0/4 | 0/0 -> 0/0 | none (dw 0 was the best candidate) |
| HD-M | 0/9 -> 0/9 | 0/6 -> 0/6 | 0/11 -> 0/11 | 0/4 -> 0/4 | none (dw 0 was the best candidate) |
| L | 0/2 -> 0/15 | 0/1 -> 0/4 | 0/0 -> 0/0 | 0/0 -> 0/3 | dw 30 mm per side (about 6.0 deg hip roll), k_ank 2.0 |
| HD | 0/18 -> 0/18 | 0/7 -> 0/7 | 0/11 -> 0/11 | 0/4 -> 0/4 | none (5 mm tested: upright 36 -> 31, rejected) |

Worst measured clearance of the upright runs, before -> after (mm, RSU envelope against the other leg; the 20 mm margin is kept at every size):

| Size | Stand | Floors | Uphill |
|---|---|---|---|
| L | -75.6 -> -33.0 | -69.7 -> -21.2 | -67.3 -> none upright |
| Others | unchanged (lever not adopted) | | |

L's best upright speed rises from 8.7 % to 18.0 % of planned on stand and from 1.2 % to 19.8 % on floors; the 50 % rule still fails.

## 5. What it means

- Widening the stance works at L (the clearance gap closes from about 76 mm to about 33 mm at its worst and to about 18 mm at its best run) because the leg swing there was the main source of the overlap. It does not work at HD and S: the extra width costs lateral balance, and upright runs fall from 36 to 31 at HD and 14 to 3 at S.
- Nothing reaches the 20 mm clearance or 50 % speed rule. The robot still shuffles.

## 6. Jade's calls for Craig's review

- Adopt the L lever (dw 30 mm, k_ank 2) as the RSU pick of record at L only; keep round-4 picks at the other five sizes.
- HD-S: nothing stood in any candidate, so the round-4 pick stays (no lever).
- Widened the range one step (section 3) because the previous pass was stable.
- Rejected, not tried again: HD at 20 mm or more fell in the coarse run; S at 20 mm lost 11 upright runs.

## 7. Picks for Craig

- [ ] **Try a wider lever at L (40 mm and 50 mm per side, practice sets only)**, since the L pick sits at the top of the 30 mm grid. Jade's pick: [yes].
- [ ] **One-shot held-out check** (STAND_EVAL9) of the L lever. Jade's pick: [no, not until L clears 20 mm on practice sets].

## 8. Cannot move without hardware

- **S and HD-S standing envelope gap** (8.3 mm and 14.3 mm against 20 mm, before any step) is leg spacing in CAD; the stance lever cannot fix it. For the fabricator.
- **The AK45-10 knee saturation under the RSU shank mass** (E107) caps speed; the walks stay at 0-37 % of planned. For the fabricator: whether motor mass can move up the shank.
- **Clearance and speed gates** still fail at all six sizes; a controller-only fix is not shown.

## 9. Data hygiene and compute

Practice sets only: ROBUST + TUNE, FLOOR_TUNE x seed 0, PRACTICE_UP1, WIDE1. Sets digest unchanged from section 6 of `RSU_ANKLE_TUNING.md`. 1 worker process at nice 19; 870 runs logged across the HD coarse, five fine-grid sizes and the HD fine rerun; about 30 min of compute at one process, started once the box had a free heavy slot (the early request was at 3:24 AM PT; the first sim run started 3:46 AM PT). Results: `sim/mujoco/results/ankle_retune_2026-12-12.json` (compact per-size summary, `stance_1212` fields: candidates, before / after counts, pick; written by `rsu_tune.py --export-stance` from the full run file, which also holds the per-run records, about 2 MB, kept on the box at /workspace/unit1_ankle_retune/rsu_ankle_tuning.with_stance.json and not committed). Re-run: `RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance`.
