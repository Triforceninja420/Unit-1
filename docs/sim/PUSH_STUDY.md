# PUSH_STUDY.md — backward-push recovery with and without a +17 mm heel (practice only, serial-ankle model)

*Jade, Dec 11 2026, about 06:35 PM PT. Brief: Craig's 6:13 PM PT pick 2a of `docs/sim/HEEL_STUDY.md` (OPEN_FLAGS E95): build a practice-only backward-push test on NEW seeds and run it at +0 and +17 mm at all six sizes. Code: `sim/mujoco/push_study.py` with the frozen set `sim/mujoco/eval_sets_push.py`. Results: `sim/mujoco/results/push_study.json`. All numbers are MuJoCo sim ESTIMATES on the serial ankle model; the RSU ankle is not run (OPEN_FLAGS E89).*

## 1. Verdict

- **The +17 mm heel helps against harder backward pushes, but not against light ones, and it costs level walks.** Of 60 episodes per push level (six sizes x 10 runs): 0.10 m/s 42 → 41 (+0 → +17 mm), **0.15 m/s 17 → 29**, **0.20 m/s 3 → 8**. All 180 pushed episodes: 62 → 78 passes.
- **The same runs without a push (control) lose passes at +17 mm: 49 → 44 of 60.** HD goes 10 → 5, L 7 → 5, HD-M 9 → 7, while HD-S goes 4 → 10. This matches the heel study (level walks 110 → 106 of 114).
- **Fair comparison, runs that walk and stop cleanly at both lengths (36 of 60):** 0.10 m/s 30 → 33, 0.15 m/s 11 → 21, 0.20 m/s 2 → 7 (of 36).
- **Mixed by size.** +17 mm is better at S (0.15 m/s: 3 → 8 of 9 paired runs), M (1 → 5 of 7; 0.20 m/s 0 → 3) and HD (0 → 4 of 5); HD-S is better (control 4 → 10 of 10; paired n is only 4). It is worse at HD-M (pushes 14 → 7 of 30) and L (8 → 5 of 30).
- **A 0.20 m/s backward push is still mostly a fall** (8 of 60 at best), so the heel alone does not fix backward stability. It moves the 0.15 m/s case, which is the E92 failure class.
- **Recommendation (supports Craig's pick 1a): keep +17 mm in the retune** that the RSU ankle tuning job is running, and use the push set below as one of its practice objectives. No drawing change on this evidence.

## 2. Method

- **Set (frozen before the first run, commit ef0d3f5).** `sim/mujoco/eval_sets_push.py`: 10 NEW perturbation runs (sim seeds drawn from 400-499 by `random.Random(20261214)`, knee spring x0.975-1.025, friction 0.55-0.95, added pelvis mass 0-6 %, the RUNS9 recipe), each at 4 push levels: 0 (no-push control), 0.10, 0.15 and 0.20 m/s of body speed, straight back, 0.1 s long = 40 episodes per size and heel length. **Seed list (in drawn order) 411, 439, 443, 409, 404, 430, 421, 487, 410, 438; seed-list sha256 `69eaea244444c0468d3c6fffd29268b54a67dfb226869142979126f5803cf330`; whole-set sha256 `17f68191f075d1109bce8beddd650e259388e4c2df1f0d766bb5e03d1dca4f4c`.** The test `test/sim/test_eval_sets_push.py` pins both digests and checks the seeds are disjoint from the pass-8 sets (0-10, HOLD, FRESH), RUNS9 (200-299) and FLOOR_EVAL10 (300-399).
- **Held-out sets not run.** STAND_EVAL9, HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and FLOOR_EVAL10 are not imported as run sets and were not run. Level floor only.
- **Push.** A horizontal force on the pelvis of robot mass x dv / 0.1 s, straight back, from 0.8 s after the last planned landing (the practice push of `docs/sim/L_STANDING_ANALYSIS.md`, backward only). The mass is taken before the heel change, so +0 and +17 mm get the same force. The robot then has about 2.1 s of the usual 3 s stand to recover. The peak backward change of CoM speed that was realised averages 0.077 / 0.124 / 0.173 m/s for the 0.10 / 0.15 / 0.20 m/s levels (the feet push back).
- **Pass rule.** The strict pass-8 rule: no fall, end tilt ≤ 10°, clearance ≥ 20 mm. A run that falls before its last landing never gets pushed and counts as a fail (30 of the 480 episodes: HD-S +0 15, HD +17 6, S +17 3, L +0 3, L +17 3; these are runs whose walk already fails, so they also fail their control).
- **Model.** Serial (two-hinge) ankle, pass-8 variant-A picks unchanged (no retune). The +17 mm heel is the `sim/mujoco/heel_study.py` change (the flat rear contact lengthened rearward; contact reach 6.0-7.5 mm at +0 → 22-24 mm at +17).
- **Compute.** 480 episodes (6 sizes x 2 lengths x 40), 2 processes, about 15 minutes wall.

## 3. Results

### 3.1 Passes per size (of 10 runs per level; "pushes" is the sum of the three push levels, of 30)

| Size | +0 mm: control /10, 0.10 /10, 0.15 /10, 0.20 /10, pushes /30 | +17 mm: control /10, 0.10 /10, 0.15 /10, 0.20 /10, pushes /30 |
|---|---|---|
| S | 10, 10, 4, 1, **15** | 9, 9, 8, 1, **18** |
| HD-S | 4, 4, 3, 1, **8** | 10, 9, 9, 3, **21** |
| M | 9, 7, 2, 0, **9** | 8, 8, 6, 3, **17** |
| HD-M | 9, 8, 5, 1, **14** | 7, 6, 1, 0, **7** |
| L | 7, 6, 2, 0, **8** | 5, 4, 1, 0, **5** |
| HD | 10, 7, 1, 0, **8** | 5, 5, 4, 1, **10** |
| All six (/60, /180) | 49, 62 | 44, 78 |

### 3.2 All six sizes by push level (of 60)

| Push level | +0 mm | +17 mm |
|---|---|---|
| 0 (control) | 49 | 44 |
| 0.10 m/s | 42 | 41 |
| 0.15 m/s | 17 | 29 |
| 0.20 m/s | 3 | 8 |

### 3.3 Paired runs (control passes at both lengths); pushes passed at 0.10 / 0.15 / 0.20 m/s

| Size | paired runs | +0 mm | +17 mm |
|---|---|---|---|
| S | 9 | 9 / 3 / 1 | 9 / 8 / 1 |
| HD-S | 4 | 4 / 3 / 1 | 3 / 3 / 2 |
| M | 7 | 5 / 1 / 0 | 7 / 5 / 3 |
| HD-M | 7 | 6 / 3 / 0 | 6 / 1 / 0 |
| L | 4 | 3 / 1 / 0 | 3 / 0 / 0 |
| HD | 5 | 3 / 0 / 0 | 5 / 4 / 1 |
| All six | 36 | 30 / 11 / 2 | 33 / 21 / 7 |

## 4. Caveats

- **Small numbers.** 10 runs per cell. Read cells as ±2; the paired table can have only 3-4 runs per size. Only the all-sizes totals at 0.15 and 0.20 m/s (17 → 29, 3 → 8) and the paired totals (11 → 21, 2 → 7) are large enough to read as a trend.
- **The heel changes the controls.** The controls differ between lengths (49 vs 44 of 60) because the longer heel changes the walk and stop, not only the push. The paired table removes this but also drops runs.
- **Backward only.** No forward, lateral or diagonal push; one 0.8 s delay; a pelvis force, not a hand shove. The L analysis found lateral and backward-left pushes the hardest at L.
- **No retune, serial model only.** The picks were tuned for the short heel (HEEL_STUDY section 5). The RSU ankle is not run (E89), so none of this is a statement about the RSU robot. The model change is a flat box with no inertia update; stairs, kneel pad and skin clearance are not checked.
- **A practice set, now seen.** This set is for practice and tuning; once the retune uses it, it no longer tells the retuned robot's real result. A one-shot check needs a held-out set (STAND_EVAL9 or a new one), which is not run without Craig's go.

## 5. Jade's calls and picks for Craig

**Jade's calls for Craig's review:** backward only, straight back (180°), levels 0.10 / 0.15 / 0.20 m/s (the 0.10 and 0.20 levels of the L analysis plus 0.15 between them); 10 runs, so 40 episodes per cell; a no-push control level added to every run so push failures can be told from walk failures; the paired table added for the same reason; +10 and +21 mm not run (only +0 and +17 mm were asked).

**Pick for Craig:**
1. When to spend a held-out push check (STAND_EVAL9, one-shot): (a) after the RSU + +17 mm retune has frozen its picks, on both the retuned robot and the +0 baseline [recommended]; (b) now, on the pass-8 picks (not recommended: the picks are about to change, and the set would be spent).

**For the fabricator:** unchanged from `docs/sim/HEEL_STUDY.md` section 7. Heel drawing and parts wait for the retune. When a foot exists, bench-test backward-push recovery on the real foot at +0 and +17 mm heel together with sole friction and heel-strike force. No vendor, price or lead time is stated here.
