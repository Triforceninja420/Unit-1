# L_STANDING_ANALYSIS.md — L standing stability: failure analysis and fix plan (sim ESTIMATES)

Jade, Dec 11 2026, for Craig's 4:11 PM PT direction: large-frame (L) standing stability is the top remaining pass-8 item. Craig's view is that L's problem is general, not floor-specific, so this doc covers standing on level ground, after a stop, on slopes and under pushes. The floor test is a secondary metric.

All numbers are MuJoCo sim estimates on the pass-8 model, with the stabilizer and the frozen pass-8 A picks (picks8.json in the pass-8 box working folder, flat tuning). The pass rule is the strict one: no fall and an end tilt of 10° or less after a 3 s stand.

## 0. Data hygiene

- **Used:** practice conditions only.
  - ROBUST + TUNE flat walks (19).
  - FLOOR_TUNE (11 in-between floors) x ROBUST + TUNE, or x ROBUST in the fix screens.
  - `eval_sets8.slope_episodes(2.0)` (the seed already used for variant-B tuning) and a new practice seed `slope_episodes(1.0, seed=909)`.
  - Practice pushes on ROBUST. Each push is a 0.1 s horizontal impulse of 0.1 or 0.2 m/s of body speed (forward, back, left or right), applied 0.8 s after the last landing.
- **Not run:** HOLD, FRESH, FLOOR_EVAL and the new eval_sets9.
- **FLOOR_EVAL:** cited only as the published pass-8 aggregate (one-shot val8b): L 11/81, HD 62/81, HD-M 58/81.
- **Held-out 3 s stand:** L 11/14 (published).
- **Fresh one-shot set:** `sim/mujoco/eval_sets9.py` (commit 9fa2ae9, digest c1fa8973). It was frozen before any tuning and is untouched.
  - FLOOR_EVAL9: the nine FLOOR_EVAL levels x 9 new perturbation runs (seeds 200-299) = 81 episodes.
  - STAND_EVAL9: 18 post-stop pushes.

## 1. Anchor facts

- With the pass-8 A pick, L passes the 3 s stand on 17/19 tuning runs and 11/14 held-out runs. Before the stabilizer it was 0/19.
- Static standing with no walking held at every size, even before pass 8.
- So L's failures come from the post-stop transition plus a perturbation (floor, slope, friction or push), not from quiet standing.

## 2. Practice baseline: L vs HD vs HD-M (pass-8 A picks, N = 338 runs per size)

| Condition (practice) | N | L | HD | HD-M |
|---|---|---|---|---|
| Flat 3 s stand (ROBUST+TUNE) | 19 | 17 | 19 | 19 |
| Pushes, 0.1 m/s | 36 | 34 | 33 | 35 |
| Pushes, 0.2 m/s | 36 | 14 | 13 | 19 |
| FLOOR_TUNE x ROBUST+TUNE | 209 | **50** | 141 | 136 |
| Random slopes, ±2° | 19 | 1 | 5 | 4 |
| Random slopes, ±1° (seed 909) | 19 | **2** | 13 | 11 |

FLOOR_TUNE results by level for L (of 19): up 0.25° 14, up 0.75° 1, up 1.5° 0, down 0.25° 13, down 0.75° 4, down 1.5° 0, tilt 0.25° 17, tilt 0.75° 0, tilt 1.5° 0, μ 0.45 1 and μ 0.35 0.

At μ 0.45 and μ 0.35, HD passes 18/19 and 17/19, while L passes 1/19 and 0/19.

**Reading:** L's quiet-stand and push robustness after a stop is on par with HD. It passes 48 of 72 pushes, against 46 for HD and 54 for HD-M. L collapses once the floor is off-nominal by about 0.75° or the friction is low. It also collapses on its 2 flat low-friction runs, at the stop.

## 3. L failure modes (220 failures of 338 practice runs)

| Where it fails | Count | Typical direction | Mechanism |
|---|---|---|---|
| During the gait, mostly the last 3-7 steps | 172 | back-left (up and tilt floors), forward (down floors and μ 0.45) | Tip on up and tilt floors: shear/normal 0.26-0.27, below μ. Slip on μ 0.45: shear 0.44, at the friction limit. |
| At the stop (last landing to +0.6 s) | 20 | forward-right | Tip. The capture point leaves the support polygon by 70 mm before the closing step. Ankle pitch is commanded at 2-6x its available torque, hip pitch up to 8.5x. Shear stays at or below 0.26, so it is not a slip. |
| During the 3 s stand | 26 | back or back-left | Mostly 0.2 m/s back and left pushes. Stand CoM margin falls from 19.5 mm (passing runs, median) to 9 mm (failing runs), then goes negative. |
| End tilt over 10° with no fall | 2 | - | - |

Flat failures (2/19: friction x0.65, and seed 10 with mass +2% and friction x0.75) are both a forward-right tip 0.13-0.4 s after the closing step.

## 4. Why HD beats L (numbers)

| Item | L | HD | HD-M |
|---|---|---|---|
| Scale / foot contact patch, length x width (mm) | 1.30 / 78.6 x 78.0 | 1.30 / 78.6 x 78.0 | 1.225 / 74.1 x 73.5 |
| Mass (kg) / CoM height (mm) | 20.43 / 311 | 21.84 / 306 | 20.45 / 287 |
| Leg mass share | 0.309 | 0.324 | 0.324 |
| Foot length / CoM height | 0.253 | 0.257 | 0.258 |
| Quiet-stand CoM margin to the heel edge (CoM 19 mm behind patch centre) | 20.3 mm | 20.5 mm | 19.0 mm |
| Ankle STS3250 stall / no-load speed | 11.65 N·m / 3.14 rad/s | same | same |
| Static torque per ankle to hold the CoM at the foot edge | 3.94 N·m (34% stall) | 4.21 (36%) | 3.72 (32%) |
| Stop window: ankle-pitch command / available (median of runs) | **1.53** | 0.43 | 0.61 |
| Stop window: ankle-roll command / available | 4.94 | 1.27 | 4.28 |
| Torque-limiter active share of control ticks (median) | **78%** | 54% | 54% |
| Stop window: worst capture-point margin (median) | -22 mm | -22 mm | -13 mm |
| Post-stop stand CoM margin, passing / failing runs (median) | 19.5 / 9.0 mm | 15.1 / 3.8 mm | 17.3 / 10.0 mm |
| Gait: step / t_min / speed cap | 0.094 m / 0.192 s / none (plan 0.364 m/s) | 0.088 m / 0.214 s / 0.345 m/s | 0.086 m / 0.173 s / none (0.337) |
| Stop: closing steps / recovery gain / trunk lean | 2 / 1.0 / 0 | 3 / 0.83 / 5.77 deg per m/s | 2 (ease 0.39) / 1.0 / 0 |
| Stabilizer: k_ank x,y (rad/m) / limits (deg) | 6.46, -0.15 / 10, 6 | 5.41, -1.50 / 8.9, 10.3 | 8.95, -1.27 / 12.4, 5.3 |
| Stabilizer: IMU weight / hip gain / integral ki | 0.60 / 0 / 2.0 | 1.0 / -0.23 / 1.17 | 1.0 / -0.65 / -0.27 |

**Mechanically:**
- L and HD share the same legs and feet. The foot-to-CoM-height ratio and the heel margin are within 2% of each other, so geometry is not what separates them.
- HD carries 1.41 kg more mass, mostly in the legs, and its CoM is 5 mm lower. HD's control is also gentler: it walks slower (speed capped at 0.345 m/s, longer step time), stops over 3 steps instead of 2, leans its trunk with speed, uses a full IMU and hip strategy, and has a real roll gain.
- L stands only at k_ank_x of 6 or more, and its pick has no roll gain (-0.15) and no lean. It arrives at the stop with more forward momentum, and the ankle saturates: the command reaches 1.5x stall in the median run.
- Because L's ankle saturates, its control margin is used up on flat ground. That leaves nothing for a 0.75° slope or low friction during the last steps.
- The swap test supports this split. HD's pick on the L body lifts FLOOR_TUNE from 25 to 39 of 99, but drops flat from 17 to 12 and pushes from 48 to 24 of 72. Part of the gap is the pick, and part is the 1.4 kg and inertia difference. Neither one alone explains it.

**Verdict:** this is mainly a control-tuning problem. The L pick sits on a narrow fore-aft ridge, chosen on flat ROBUST+TUNE only. Actuator saturation at the stop transition is a contributing cause. Foot or stance geometry is not.

The evidence for the narrow ridge: nudging it forward (lean, speed cap) fixes floors but turns failures into backward stand falls, and the original setting falls forward at the stop.

## 5. Fix screen on practice conditions (L, N = 209 per candidate, single change, no re-tuning)

Set per candidate: flat ROBUST+TUNE (19), FLOOR_TUNE x ROBUST (99), slopes ±2° (19) and pushes on ROBUST (72).

| Rank | Candidate | Flat /19 | FLOOR_TUNE /99 | Slope ±2 /19 | Push 0.1 /36 | Push 0.2 /36 | Total /209 |
|---|---|---|---|---|---|---|---|
| - | **base (pass-8 A pick)** | 17 | 25 | 1 | 34 | 14 | 91 |
| 1 | **trunk lean 2.9 deg per m/s** | **17** | **52** | 1 | 32 | 15 | **117** |
| 2 | ankle stall x1.5 (virtual hardware) | 14 | 40 | 5 | 24 | 12 | 95 |
| 3 | trunk lean 5.77 (HD value) | 11 | 47 | 3 | 20 | 10 | 91 |
| 4 | hip strategy k_hip -0.3 (HD-like) | 17 | 25 | 1 | 34 | 14 | 91 (no effect) |
| 5 | stop timing: 3 steps, rec_gain 0.83, ease 0.4 | 17 | 25 | 1 | 32 | 14 | 89 |
| 6 | torso CoM 20 mm forward + speed cap | 12 | 49 | 3 | 17 | 6 | 87 |
| 7 | ankle gain x 8, limit 12° | 15 | 28 | 1 | 29 | 12 | 85 |
| 8 | speed cap 0.345 m/s | 12 | 45 | 2 | 20 | 4 | 83 |
| 8 | lean + stall x1.5 | 6 | 50 | 3 | 15 | 9 | 83 |
| 10 | roll gain -1.5 / ankle pre-load | 14 / 16 | 22 / 23 | 1 / 1 | 30 / 32 | 14 / 9 | 81 / 81 |
| 12 | vcap + stall x1.5 | 8 | 53 | 3 | 13 | 3 | 80 |
| 13 | torso CoM 10 mm forward | 11 | 38 | 4 | 21 | 5 | 79 |
| 14 | stance width x1.1 / HD pick on L | 14 / 12 | 21 / 39 | 1 / 2 | 29 / 15 | 12 / 9 | 77 / 77 |
| 16 | lean + vcap | 9 | 46 | 3 | 14 | 4 | 76 |
| 17 | 0.8 kg torso to shank / IMU weight 1.0 | 11 / 13 | 24 / 21 | 1 / 0 | 24 / 27 | 11 / 9 | 71 / 70 |
| 19 | ankle no-load speed x2 | 10 | 18 | 1 | 15 | 4 | 48 |
| 20 | 0.8 kg shank ballast / torso CoM 20 mm forward | 5 / 3 | 7 / 18 | 0 / 0 | 15 / 3 | 6 / 1 | 33 / 25 |
| 22 | HD step timing / speed cap 0.30 / torso 20 mm + lean | 0 | 2 / 0 / 8 | 0 / 0 / 1 | 0 | 0 | 2 / 0 / 9 |

For lean 2.9 by level (of 9, base in brackets): μ 0.45 8 (0), μ 0.35 6 (0), down 0.75° 6 (1) and tilt 0.75° 7 (0). Up 0.75° and the 1.5° floors stay at 0, and 0.2 m/s back and left pushes stay at 0/9.

**Read-out:**
- Moderate trunk lean is the only single change that helps broadly without hurting flat standing or pushes. It is roughly +26 runs, about doubling FLOOR_TUNE.
- Every other change trades floors against flat stand and pushes. Mass and geometry changes (ballast, torso shift) break the pick outright, because the pick is not re-tuned for them. A geometry or mass fix therefore needs a re-search to be judged.
- None of these fixes the 0.2 m/s backward and lateral push or the up-slope backward tip. Both are heel-side problems: only about 20 mm of CoM margin to the heel at every size.

## 6. Next-pass plan (L first, then all sizes)

1. **Re-search the L pick for broad standing.** Search space: lean_per_mps 1.5-4.5 plus speed cap, stop_n, rec_gain, stab_k_ank (x, y), roll limits, IMU weight and hip gain, starting from the lean 2.9 point.
   - **Objective (practice only):** flat ROBUST+TUNE 3 s stand + practice pushes (ROBUST x 4 directions x 0.1/0.2 m/s) + FLOOR_TUNE x ROBUST + slopes ±2° and ±1° (practice seeds).
   - **Hard floor:** flat 17/19 or better.
2. **Practice targets:** flat 18/19 or better, 0.2 m/s pushes 20/36 or better, FLOOR_TUNE 70/99 or better and slopes ±1° 10/19 or better. These match HD's practice level.
3. **Then re-search with the mass distribution free,** if Craig wants the hardware lever (see pick 2 below). Heel-margin items (torso CoM shift, heel extension) are only judged after a re-tune.
4. **One-shot validation, once, after the picks are frozen:** eval_sets9 FLOOR_EVAL9 (81) + STAND_EVAL9 (18), plus the existing HOLD + FRESH 3 s stand. Report against the pass-8 published 11/81 floor and 11/14 held-out numbers.
5. **Compute:** the box is shared and capped at 2 processes for this job. A 4-dimension search of about 400 configs x 209 runs is roughly 12-20 h at 2 processes, so run it as a staged search.

## 7. Picks for Craig (design only)

1. **Ankle torque target for the production parallel ankle at L and HD.**
   - **(a) [recommended]** No new hardware call now. The DAMIAO parallel ankle is already the locked requirement, and a virtual 1.5x stall on the STS3250 adds only +4 of 209 practice runs without re-tuning. Revisit after the re-tune.
   - **(b)** Set a design floor of 1.5x the STS3250's pitch stall (about 17.5 N·m per ankle) for L and HD now.
2. **Heel-side support margin.** The stand CoM sits about 19 mm behind the foot-patch centre at every size, leaving about 20 mm to the heel.
   - **(a) [recommended]** Fix it in control first (re-search, item 6.1).
   - **(b)** Lengthen the heel by about 20 mm on the foot design. Untested in sim; it needs a foot-model change.
   - **(c)** Move torso mass forward by 10-20 mm (pod or battery placement). Untested with a re-tune; untuned, it hurt.

## 8. Files

- Practice runs and scripts are on the box under `/workspace/lstand9/`, not committed:
  - scripts: ldiag.py, batch.py, cand.py, geo.py
  - run results: diag_base.json, cand_L*.json
- Fresh one-shot sets: `sim/mujoco/eval_sets9.py` + `test/sim/test_eval_sets9.py`.


## 9. L re-tune result (branch `l-retune-2026-12-11`, practice sets only, sim ESTIMATES)

Craig approved the re-tune at 5:44 PM PT. At 5:45 PM PT he approved trunk lean 2.9°/m/s as L's fix, with the re-tune refining it.

- **Search:** `sim/mujoco/l_retune.py`, 2 processes, finished 8:51 PM PT Dec 11.
  - Free settings: lean 1.5–4.5°/(m/s), speed cap (none or 0.34–0.40 m/s), 2 or 3 stop steps, recovery gain, stabilizer ankle gains and limits, IMU weight and hip gain.
  - Stages: a 5-point lean sweep, then 8 search rounds of 10 quick screens (46 runs each) plus the best 2 on the full practice set.
  - Total: 101 evaluations (21 full, 80 quick), 8,468 sim runs.
  - Full practice set, 228 runs: flat ROBUST+TUNE 19, FLOOR_TUNE x ROBUST 99, slopes ±2° 19, slopes ±1° (seed 909) 19, and pushes 0.1/0.2 m/s x 4 directions x ROBUST 72.
- **Not run:** HOLD, FRESH, FLOOR_EVAL*, eval_sets9 (FLOOR_EVAL9 / STAND_EVAL9), FLOOR_EVAL10 and the stair held-out set.
- **What `meets` means:** each full evaluation in `sim/mujoco/results/l_retune_search.json` carries a `meets` flag. It is `True` only when all four practice targets hold at once: flat 18/19 or better, 0.2 m/s pushes 20/36 or better, FLOOR_TUNE 70/99 or better, and ±1° slopes 10/19 or better (`l_retune.meets`). It is `False` in all 21 full evaluations, including both round-7 ones, so no setting reached every target.

| Practice set | Target | Before (pass-8 A, lean 0) | Lean 2.9 only (approved) | **Re-tune best (round 5, chosen)** | Best single value seen in the search |
|---|---|---|---|---|---|
| Flat 3 s stand /19 | ≥ 18 | 17 | 17 | **18 (met)** | 18 |
| Pushes 0.2 m/s /36 | ≥ 20 | 14 | 15 | **14 (missed by 6)** | 16 |
| FLOOR_TUNE /99 | ≥ 70 | 25 | 52 | **48 (missed by 22)** | 57 |
| Slopes ±1° /19 | ≥ 10 | 2 | 4 | **5 (missed by 5)** | 6 |
| Slopes ±2° /19 | - | 1 | 1 | 2 | 4 |
| Pushes 0.1 m/s /36 | - | 34 | 32 | **36** | 36 |
| Total /228 | - | 93 | 121 | 123 | - |

The "before" column comes from section 5 for the 209 shared runs, plus the section 2 diagnosis for the ±1° slopes. Its 0.1 m/s push count is from the section 5 screen.

The "best single value" column is the best seen on each row in any full evaluation, not one setting.

**Chosen setting (round 5, score 3.162 vs 3.073 for lean 2.9 only)**, written to `sim/mujoco/results/l_retune_picks.json`:
- lean 2.519°/(m/s), no speed cap, 3 stop steps, recovery gain 0.936
- stabilizer k_ank (6.955, 0.0) rad/m, ankle limits (9.81°, 6.0°), IMU weight 0.612, hip gain 0
- everything else is the pass-8 A pick

It is within run-to-run noise of lean 2.9 alone on floors and hard pushes (48 vs 52, 14 vs 15). Its gains are flat 17 → 18 and 0.1 m/s pushes 32 → 36.

**Reading:**
- Control alone has plateaued: the refined L still misses three of four targets.
- The remaining failures are the hard backward and sideways pushes and the uphill or tilted backward tip. Both are heel-side failures, with about 20 mm of CoM margin to the heel (sections 3–5).
- Per Craig's standing decision, no one-shot check (eval_sets9) is run. The next step waits for the heel-length study.

**Pick for Craig:**
1. L's setting on this branch:
   - (a) **[recommended]** The round-5 refinement: lean 2.52, 3 stop steps. It is the only setting to reach the flat target (18/19), and it passes all 36 light pushes.
   - (b) Plain lean 2.9, the approved fix. It is slightly better on floors (52 vs 48) and hard pushes (15 vs 14), but flat is 17/19.
