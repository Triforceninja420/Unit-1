# HEEL_STUDY.md — does a longer heel help? Practice-floor study of a +10 / +17 / +21 mm rear sole extension (serial-ankle model)

*Jade, Dec 11 2026, about 6:10 PM PT. Brief: Craig's approval of pick 3a at 5:37 PM PT (`docs/sim/STABILIZER_ENVELOPE.md` section 13, OPEN_FLAGS E95): run a heel-length study on PRACTICE floors only, before any drawing change. Code: `sim/mujoco/heel_study.py`. Results: `sim/mujoco/results/heel_study.json`. **Every number is a MuJoCo sim ESTIMATE.** No approved spec, part, drawing or controller default is changed; this was on branch `envelope-picks-2026-12-11` (deleted 2026-12-11; content on main).*

## 1. Verdict

- **A longer heel with the pass-8 picks unchanged is a trade, not a gain.** Over the 30 practice episodes at all six sizes (180 per heel length) the total passes are **147 (+0), 135 (+10), 147 (+17) and 145 (+21)**. It moves passes from downhill and level walking to uphill and tilted floors.
- **Uphill practice floors improve a lot:** 7 → 12 → **16** → 15 of 18 (+0 / +10 / +17 / +21 mm). At 1.5° uphill, which no size passes at +0, 4 of 6 sizes pass at +17 and +21. This is the failure of OPEN_FLAGS E92, and it is the first lever that moves it; the uphill job (separate, running) should treat the heel as an input. Not touched here.
- **Downhill gets worse:** 13 → 10 → **7** → 6 of 18; 1.5° downhill goes from 3 of 6 to 0 of 6 at +17 and +21.
- **Level walks with a 3 s stand lose passes:** 110 → 93 → 106 → 103 of 114. L (17 → 15 → 14 of 19) and HD (19 → 17 → 15 of 19, at +21) lose the most. The +10 mm cell is lower than both of its neighbours (HD-S 10 of 19), so single walks sit on a knife edge and small changes flip them; read each cell as ±2.
- **Lateral tilt gets a little better** (10 → 11 → 11 → 13 of 18; tilt 0.75° is 3 → 6 of 6 at +21). Low friction is flat (7, 9, 7, 8 of 12).
- **Falls are the failure at every length:** 33 / 43 / 30 / 33 of the 180 episodes fall; the rest of the failures are 2 or 3 end-tilt or clearance misses per length. The +0 control equals the baseline of `docs/sim/STABILIZER_IN_GAIT.md` in all six sizes (walks 19 / 17 / 19 / 19 / 17 / 19, floors 9 / 5 / 5 / 7 / 3 / 8).
- **Recommended: do not change the sole drawing yet. Keep +17 mm as the candidate and test it with a retune on practice floors** (pick 1, below). The picks were tuned for the short heel; the downhill and level-walk losses look like the heel-strike and ankle strategy meeting a longer lever, not a limit of the sole.

## 2. Method

- **Episodes (practice only).** The 30 episodes of `sim/mujoco/stab_gait_search.py`: eval_sets8 ROBUST + TUNE level walks (19, each with a 3 s stand after the last step) and the FLOOR_TUNE practice floors (11, seed 0: up / down / tilt at 0.25, 0.75, 1.5°, mu 0.45 and 0.35). HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and FLOOR_EVAL10 are not run; the script reads only `eval_sets8` ROBUST, TUNE and FLOOR_TUNE (sets digest 3250de79…, as pass 8). The picks (variant A, frozen 2:58 PM PT) are unchanged and not retuned.
- **Rule.** Strict pass-8 rule: no fall, end tilt ≤ 10°, clearance ≥ 20 mm, 3 s stand after the last step.
- **Model.** The serial (two-hinge) ankle model of record. **RSU caveat (OPEN_FLAGS E89):** with the pass-8 picks the RSU robot stands 0 of 19 at every size, so the study cannot be run on it until its tuning pass; the heel result needs a recheck there.
- **Heel change.** At run time the loaded model's heelmid box (the flat rear contact), the heel_bottom box and the heel pad are lengthened rearward by d, front edge fixed. The pad's mass is added to the foot (robot mass +9 g at S to +17 g at HD for d = 21 mm, both feet). Inertia and foot CoM are not updated. The rolling heel cylinder is unchanged. The sole stays flat, so this is a longer flat heel, not a longer rocker.
- **Measured contact (settled stand, from the ankle axis).** The flat rear contact is 6.0 to 7.5 mm behind the axis at +0 (S to HD). The 12–16 mm of the envelope doc was the raised heel-pad corner, which is 3.6 mm above the floor in a flat stand. The +17 to +21 mm range therefore gives a rear contact of 22.5–28.2 mm, which at +21 is 48 % (S) to 40 % (HD) of the front reach.
- **Not measured here (measured afterwards, Craig's pick 2a: `docs/sim/PUSH_STUDY.md`): backward-push recovery.** The pass-8 runner has no push hook for a stand after a walk, and the held-out push set (STAND_EVAL9) must not be run. The closest practice proxies are the 3 s stand after the last step and the uphill floors (backward gravity along the slope). A practice-only push harness is pick 2.
- **Compute.** 720 episodes (4 lengths × 6 sizes × 30), 2 processes, about 41 CPU-minutes (wall time about 20 minutes).

## 3. Results

### 3.1 Sole contact reach and robot mass

| Size | +0 mm: rear / front contact (mm), robot kg | +10 mm: rear / front contact (mm), robot kg | +17 mm: rear / front contact (mm), robot kg | +21 mm: rear / front contact (mm), robot kg |
|---|---|---|---|---|
| S | 6.0 / 54.7, 15.522 | 15.4 / 54.7, 15.526 | 22.5 / 54.7, 15.530 | 26.5 / 54.6, 15.531 |
| HD-S | 6.4 / 58.9, 17.570 | 15.9 / 58.8, 17.575 | 22.9 / 58.8, 17.579 | 26.9 / 58.8, 17.581 |
| M | 6.8 / 62.9, 17.640 | 16.3 / 62.8, 17.646 | 23.3 / 62.8, 17.650 | 27.3 / 62.8, 17.653 |
| HD-M | 7.1 / 67.0, 20.452 | 16.7 / 66.9, 20.459 | 23.7 / 66.9, 20.464 | 27.7 / 66.9, 20.467 |
| L | 7.5 / 71.1, 20.426 | 17.1 / 71.1, 20.434 | 24.1 / 71.1, 20.440 | 28.1 / 71.1, 20.443 |
| HD | 7.5 / 71.1, 21.841 | 17.1 / 71.1, 21.849 | 24.1 / 71.1, 21.854 | 28.2 / 71.0, 21.858 |

### 3.2 Passes per size (walks of 19, floors of 11, mean level-walk speed)

| Size | +0 mm: walks /19, floors /11, mean walk speed m/s | +10 mm: walks /19, floors /11, mean walk speed m/s | +17 mm: walks /19, floors /11, mean walk speed m/s | +21 mm: walks /19, floors /11, mean walk speed m/s |
|---|---|---|---|---|
| S | 19, 9, 0.415 | 18, 11, 0.399 | 19, 8, 0.394 | 19, 8, 0.387 |
| HD-S | 17, 5, 0.406 | 10, 7, 0.403 | 18, 7, 0.394 | 18, 7, 0.389 |
| M | 19, 5, 0.367 | 16, 6, 0.369 | 18, 8, 0.365 | 18, 7, 0.366 |
| HD-M | 19, 7, 0.258 | 18, 6, 0.276 | 19, 7, 0.275 | 19, 8, 0.271 |
| L | 17, 3, 0.252 | 14, 4, 0.257 | 15, 3, 0.252 | 14, 4, 0.251 |
| HD | 19, 8, 0.191 | 17, 8, 0.211 | 17, 8, 0.220 | 15, 8, 0.216 |
| All six (/114, /66) | 110, 37 | 93, 42 | 106, 41 | 103, 42 |

### 3.3 Passes per floor level, all six sizes

| Floor level (passes of 6 sizes) | +0 mm | +10 mm | +17 mm | +21 mm |
|---|---|---|---|---|
| down0.25 | 6 | 5 | 5 | 3 |
| down0.75 | 4 | 4 | 2 | 3 |
| down1.5 | 3 | 1 | 0 | 0 |
| mu0.35 | 3 | 4 | 2 | 4 |
| mu0.45 | 4 | 5 | 5 | 4 |
| tilt0.25 | 6 | 6 | 5 | 5 |
| tilt0.75 | 3 | 4 | 5 | 6 |
| tilt1.5 | 1 | 1 | 1 | 2 |
| up0.25 | 5 | 6 | 6 | 6 |
| up0.75 | 2 | 4 | 6 | 5 |
| up1.5 | 0 | 2 | 4 | 4 |
| **uphill (up0.25 / 0.75 / 1.5), of 18** | **7** | **12** | **16** | **15** |
| **downhill, of 18** | **13** | **10** | **7** | **6** |
| **lateral tilt, of 18** | **10** | **11** | **11** | **13** |
| **low friction (mu 0.35 / 0.45), of 12** | **7** | **9** | **7** | **8** |

### 3.4 Per size, floors of 3 per family

| Size | uphill +0 / +10 / +17 / +21 | downhill | lateral tilt | low friction (of 2) |
|---|---|---|---|---|
| S | 2 / 3 / 3 / 3 | 3 / 3 / 2 / 1 | 3 / 3 / 2 / 3 | 1 / 2 / 1 / 1 |
| HD-S | 1 / 2 / 2 / 1 | 2 / 2 / 1 / 1 | 2 / 2 / 3 / 3 | 0 / 1 / 1 / 2 |
| M | 0 / 2 / 3 / 3 | 1 / 0 / 1 / 0 | 2 / 2 / 2 / 2 | 2 / 2 / 2 / 2 |
| HD-M | 1 / 1 / 3 / 3 | 3 / 2 / 2 / 2 | 1 / 1 / 2 / 2 | 2 / 2 / 0 / 1 |
| L | 1 / 1 / 2 / 2 | 1 / 1 / 0 / 1 | 1 / 2 / 0 / 1 | 0 / 0 / 1 / 0 |
| HD | 2 / 3 / 3 / 3 | 3 / 2 / 1 / 1 | 1 / 1 / 2 / 2 | 2 / 2 / 2 / 2 |

Uphill improves at M, HD-M and L (the large and mid sizes with the weakest uphill baseline); downhill loses at S, HD-S, HD and HD-M.

## 4. Reading

1. **Backward CoP authority was a real part of the uphill failure.** Going from a 6–8 mm to a 22–28 mm rear contact lifts uphill 0.75° from 2 to 6 of 6 and 1.5° from 0 to 4 of 6 without touching the controller. The envelope doc's E92 reading (backward collapse after the stop, short heel) holds.
2. **The same lever costs forward balance.** On a downhill floor the CoM must be held over the front of the foot, and a longer flat heel plus a stiff pass-8 ankle clip changes the heel-strike. The downhill and walk losses grow with length (+10 is the least bad of the losing lengths on floors, +17 on walks).
3. **The result is a hardware lever for the uphill job, not a fix.** This study did not run FLOOR_EVAL (held out) and does not claim that 1° uphill passes; 1.5° uphill is the nearest practice level (4 of 6 sizes at +17).
4. **Limits.** N = 6 per floor level and 6 per size and family (one floor episode per size at seed 0); the walk cells swing by ±2 between neighbouring lengths. The model change is a flat box with a simple mass add; the real foot has skin, a toe and a different heel geometry. A longer heel also lengthens the heel overhang behind the ankle (clearance for stairs, kneeling and the kneel pad of the ankle picks are not checked here).

## 5. Picks for Craig (design choices; [recommended])

1. **What next for the heel.** (a) Do not change the sole drawing yet; take +17 mm as the candidate and run a practice-only retune with the longer heel in the loop (stabilizer limits as CoP limits, heel-strike timing and ankle gains), together with the RSU tuning pass when that is approved (E89) **[recommended]**; (b) draw a +17–21 mm heel now and accept the downhill and level-walk losses until the controller catches up; (c) keep the sole as is and drop the heel lever.
2. **Backward-push recovery.** (a) Build a practice-only push harness (backward pushes after a stand and after a stop, 0.05–0.25 m/s body speed, drawn from new seeds, never the STAND_EVAL9 set) and run it on +0 and +17 **[recommended]**; (b) skip it and judge the heel on the uphill floors only.

## 6. Jade's calls (for Craig's review)

1. The heel was extended from the measured flat contact (6.0–7.5 mm), not from the 12–16 mm of the envelope doc; the approved +17 and +21 mm values were kept as asked, and +10 mm was run because it was cheap.
2. The comparison uses the 30-episode practice set of the in-gait search, so the +0 control equals that baseline exactly and no new practice episodes were generated.
3. No retuning, no push test, no RSU run (E89), and no uphill tuning (E92 belongs to the separate job).
4. Heel part and drawing work is not started; it is the fabricator's if pick 1 goes beyond the study.

## 7. For the fabricator (not Craig's items)

- Heel drawing, foot and sole parts, and the skin around a +17–21 mm longer heel: nothing started. Check heel overhang against the skin, the kneel pad and the stair and stage clearances before any drawing.
- Bench: sole friction and heel-strike force on a flat heel, backward-push tests on a real foot, once a foot exists. No vendor, price or lead time is stated here.

## 8. Reproduce

`python3 sim/mujoco/heel_study.py --md sim/mujoco/results/heel_study.json` prints the section 3 tables from the stored episodes. Re-running needs the pass-8 walk runner (a Jade work file, not in the repo: OPEN_FLAGS B23(f), E96): set WALK8_DIR to the folder with it and run `NP=2 LENGTHS=0,17,21 python3 sim/mujoco/heel_study.py picks8.json out.json`.
