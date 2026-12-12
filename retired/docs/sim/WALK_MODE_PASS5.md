# WALK_MODE_PASS5.md — Walk pass 5: a torque-aware controller that holds walks on the rated-torque servo model

*Jade, Dec 11 2026 (PT). Brief: Craig approved the bracketed next step of walk pass 4 at 11:17 PM PT (`docs/DECISIONS.md`). Layer: `sim/mujoco/torque5.py` (tests `test/sim/test_torque5.py`). Results: `sim/mujoco/results/walk_mode_pass5_results.json`. **Every number is a MuJoCo sim ESTIMATE; nothing is measured on hardware.** No hardware or motor change: same models as walk pass 4 (`retired/docs/sim/WALK_MODE_PASS4.md`), same servos, 2.5:1 ankle pitch stage, stock STS3250 ankle. The full silicone body is the headline configuration; the baseline skin is the second column.*

## 1. Summary

| Item | Result (sim ESTIMATE) |
|---|---|
| Goal 1: walks that hold on the rated-torque servo model | **Met.** With the torque-aware layer (`sim/mujoco/torque5.py`) and a re-searched gait4 plan, every size holds **8/8 robust** on the rated-torque model (the servo's D term inside its torque–speed clip) under the 20 mm stage-clearance rule, for both the full silicone body and the baseline skin. Held-out: full body 4–6/6, baseline 4–6/6. Pass 4 on the same model held **0/8** at every full-body size. |
| Goal 2: speed toward the slow bar and the normal walk | Full body, rated: **0.188–0.384 m/s** (34–77 % of the slow bar, 27–61 % of the normal-walk low end). Baseline, rated: **0.244–0.390 m/s** (44–78 % of the bar, 35–62 % of the normal-walk low end). Closest to the bar: HD-S full 77 %, HD-S base 78 %. The normal walk (0.61–0.81 m/s) is not reached (27–62 % of its low end). Tracking (steady / planned) 54–117 % over sizes and configurations; the larger full-body sizes still lag the plan (HD-M, L, HD 54–70 %). |
| Diagnosis of the pass-4 rated failures | The pass-4 walks commanded 6–27 × stall (p99) on the hip pitch and knee; the clip turned the servos into bang-bang drives, the D term lost its authority and the knee / ankle pitch over-sped past the servo's no-load speed (p99 1.0–1.7 × w₀). Falls after 2–10 of 14 steps. |
| Torque-aware layer | Reference rate limit (`vf` × no-load speed), error clamp (`ef` × stall / kp, damping priority) and a speed governor that brakes a joint past `vs` × no-load speed. It reshapes the reference and adds a feed-forward the servo's own clip still bounds, so delivered torque never exceeds the rating. Gains are searched per walk entry (`p['tac']`). |
| Full-body turns, re-checked under the new controller and the rated model | **L:** 3/3 seeds, **8/8 robust, 6/6 held-out**, 72.2 mm, 0.752 s (bar 0.886). **HD:** 3/3 seeds, **7/8 robust, 2/6 held-out**, 61.5 mm, 0.670 s; mass +3 %, mass +5 % and seed 6 fall, knee ×0.98 and seed 5 hold but turn 84.7° / 84.9° (rule ≥ 85°). A paper stall ×1.3 / ×1.6 / ×2.0 sweep on the HD turn did not give an all-pass turn (best 4/7 at ×2.0), while the stock servos reached 6/7 from a better start: the HD turn limit is the turn controller and its search, not the servo rating. |
| Torque upgrade for walks | **None.** Every size holds 8/8 on the stock rated servos. No part names or prices; the HD turn paper numbers are in the results JSON under `torque_upgrade_paper`. |

## 2. The torque-aware layer (`sim/mujoco/torque5.py`)

The DCM walker and the gait4 planner are unchanged. The new layer sits between them and the leg servos and keeps every request inside the rated envelope, in priority order:

1. **Reference rate limit.** `|dq_ref / dt| ≤ vf × w₀`. The plan is slowed instead of the servo being over-asked.
2. **Error clamp (damping priority).** `|q_ref − q| ≤ ef × stall / kp`. The P term saturates before the clip, so the D term keeps headroom.
3. **Speed governor.** `τ_ff −= kg × stall × (|qd| / w₀ − vs)_+ × sign(qd)`. Brakes a joint nearing no-load speed; braking torque is always available up to stall.

It only reshapes the reference and adds a feed-forward the servo's own clip still bounds. Per-group overrides are allowed (`tac['knee'] = {…}`). Defaults: `vf=0.8`, `ef=1.5`, `vs=0.8`, `kg=4.0`. The adopted walks use searched values (often a looser rate limit `vf≈5` with a tight error clamp `ef≈0.6–1.0`, or a tight rate limit with a soft clamp).

**Search.** Same stride ladder as pass 4 (× 0.8, 1.0, 1.15, 1.3, 1.5, 1.75, 2.0, 2.3 of the pass-3 step), now on the **rated** model with the layer gains, knee bend and servo P-gain multipliers searched with the gait4 genes. Ranking: all 6 training runs held with ≥ 20 mm clearance (robust first), then the 8 pass-2 perturbations as a pick validator, then speed. A second round with cross-size starts lifted full-body L (0.184 → 0.228) and filled in baseline S. Final evaluation: seed 0, the 8 robustness perturbations and the 6 held-out perturbations, on the rated model and on the pass-2 servo model. Entries are tuned for the rated model and most of them fall on the pass-2 model (listed in the tables). Check on full-body M: the adopted walk without the layer holds on the pass-2 model (0.417 m/s) and falls on the rated one after 6 steps; with the layer it is the other way round. The rated model is the honest one, so pass 5 ranks on it.

## 3. Results

### 3.1 Full silicone body (headline)

| Size | Servo model | Steady m/s (min over held runs) | % of slow bar | % of normal-walk low end | Robust (of 8, 20 mm rule) | Held-out (of 6, 20 mm rule) | Tracking % (steady / planned, min-median) | Share of ticks at the torque limit, max: hip pitch / knee / hip roll / ankle pitch | Min stage clearance mm | Steady stride m | Pass 4: m/s on the pass-2 model, rated robust |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S | **rated-torque** | 0.337 | 70 | 55 | 8/8 | 4/6 | 104.2–114.1 | 0.17 / 0.07 / 0.12 / 0.02 | 50.4 | 0.075 | 0.29, 0/8 |
| S | pass-2 | 0.322 | 67 | 53 | 2/8 | 1/6 | 99.6–103.8 | 0.06 / 0.01 / 0.06 / 0.00 | 54.9 | 0.075 | 0.29, 0/8 |
| HD-S | **rated-torque** | 0.384 | 77 | 61 | 8/8 | 6/6 | 100.4–101.7 | 0.19 / 0.23 / 0.25 / 0.11 | 50.4 | 0.118 | 0.34, 0/8 |
| HD-S | pass-2 | 0.000 | 0 | 0 | 0/8 | 0/6 | -–- | - / - / - / - | - | 0.118 | 0.34, 0/8 |
| M | **rated-torque** | 0.317 | 61 | 48 | 8/8 | 6/6 | 82.5–90.5 | 0.15 / 0.19 / 0.25 / 0.08 | 50.5 | 0.097 | 0.38, 0/8 |
| M | pass-2 | 0.000 | 0 | 0 | 0/8 | 0/6 | -–- | - / - / - / - | - | 0.097 | 0.38, 0/8 |
| HD-M | **rated-torque** | 0.240 | 45 | 36 | 8/8 | 4/6 | 65.7–69.6 | 0.26 / 0.25 / 0.28 / 0.10 | 34.1 | 0.086 | 0.30, 0/8 |
| HD-M | pass-2 | 0.000 | 0 | 0 | 0/8 | 0/6 | -–- | - / - / - / - | - | 0.086 | 0.30, 0/8 |
| L | **rated-torque** | 0.228 | 41 | 33 | 8/8 | 4/6 | 62.8–68.1 | 0.19 / 0.35 / 0.29 / 0.09 | 22.1 | 0.094 | 0.27, 0/8 |
| L | pass-2 | 0.000 | 0 | 0 | 0/8 | 0/6 | -–- | - / - / - / - | - | 0.094 | 0.27, 0/8 |
| HD | **rated-torque** | 0.188 | 34 | 27 | 8/8 | 5/6 | 53.7–55.5 | 0.26 / 0.35 / 0.32 / 0.01 | 37.1 | 0.085 | 0.29, 0/8 |
| HD | pass-2 | 0.000 | 0 | 0 | 0/8 | 0/6 | -–- | - / - / - / - | - | 0.085 | 0.29, 0/8 |

### 3.2 Baseline skin

| Size | Servo model | Steady m/s (min over held runs) | % of slow bar | % of normal-walk low end | Robust (of 8, 20 mm rule) | Held-out (of 6, 20 mm rule) | Tracking % (steady / planned, min-median) | Share of ticks at the torque limit, max: hip pitch / knee / hip roll / ankle pitch | Min stage clearance mm | Steady stride m | Pass 4: m/s on the pass-2 model, rated robust |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S | **rated-torque** | 0.352 | 73 | 58 | 8/8 | 6/6 | 113.3–117.3 | 0.13 / 0.05 / 0.11 / 0.01 | 54.8 | 0.060 | 0.30, 0/8 |
| S | pass-2 | 0.000 | 0 | 0 | 0/8 | 0/6 | -–- | - / - / - / - | - | 0.060 | 0.30, 0/8 |
| HD-S | **rated-torque** | 0.390 | 78 | 62 | 8/8 | 5/6 | 112.4–114.4 | 0.16 / 0.20 / 0.15 / 0.05 | 54.4 | 0.101 | 0.35, 0/8 |
| HD-S | pass-2 | 0.000 | 0 | 0 | 0/8 | 0/6 | -–- | - / - / - / - | - | 0.101 | 0.35, 0/8 |
| M | **rated-torque** | 0.383 | 74 | 59 | 8/8 | 5/6 | 104.6–106.0 | 0.17 / 0.08 / 0.14 / 0.04 | 51.6 | 0.097 | 0.26, 0/8 |
| M | pass-2 | 0.379 | 73 | 58 | 8/8 | 6/6 | 103.4–105.2 | 0.03 / 0.01 / 0.06 / 0.00 | 56.6 | 0.097 | 0.26, 0/8 |
| HD-M | **rated-torque** | 0.245 | 46 | 36 | 8/8 | 4/6 | 85.7–93.6 | 0.24 / 0.08 / 0.23 / 0.02 | 54.8 | 0.086 | 0.35, 0/8 |
| HD-M | pass-2 | 0.000 | 0 | 0 | 0/8 | 0/6 | -–- | - / - / - / - | - | 0.086 | 0.35, 0/8 |
| L | **rated-torque** | 0.259 | 47 | 37 | 8/8 | 4/6 | 89.0–102.7 | 0.41 / 0.29 / 0.14 / 0.11 | 84.1 | 0.073 | 0.33, 0/8 |
| L | pass-2 | 0.000 | 0 | 0 | 0/8 | 0/6 | -–- | - / - / - / - | - | 0.073 | 0.33, 0/8 |
| HD | **rated-torque** | 0.244 | 44 | 35 | 8/8 | 6/6 | 68.1–86.1 | 0.36 / 0.34 / 0.20 / 0.04 | 91.0 | 0.085 | 0.29, 1/8 |
| HD | pass-2 | 0.000 | 0 | 0 | 0/8 | 0/6 | -–- | - / - / - / - | - | 0.085 | 0.29, 1/8 |

### 3.3 Stride ladders (rated model)

| Size | Config | Robust rungs (stride x pass-3 step) | Best steady m/s on the 6 training runs (min) | First failing rung |
|---|---|---|---|---|
| S | full body | 0.8, 1, 1.15 | 0.337 | x1.3 |
| HD-S | full body | 0.8, 1, 1.15, 1.3, 1.5, 1.75 | 0.388 | x2 |
| M | full body | 0.8, 1, 1.15, 1.3 | 0.328 | x1.5 |
| HD-M | full body | 0.8, 1 | 0.255 | x1.15 |
| L | full body | 0.8, 1, 1.15, 1.3 | 0.184 | x1.5 |
| HD | full body | 0.8, 1, 1.15, 1.3 | 0.188 | x1.5 |
| HD-M | full body, round 2 (cross-size starts) | 0.8, 1 | 0.244 | x1.15 |
| L | full body, round 2 (cross-size starts) | 0.8, 1, 1.15, 1.3 | 0.228 | x1.5 |
| HD | full body, round 2 (cross-size starts) | 0.8 | 0.165 | x1 |
| S | baseline skin | none | 0.000 | x1 |
| HD-S | baseline skin | 0.8, 1, 1.15, 1.3, 1.5 | 0.390 | x1.75 |
| M | baseline skin | 0.8, 1, 1.15 | 0.384 | x1.3 |
| HD-M | baseline skin | 0.8, 1 | 0.281 | x1.15 |
| L | baseline skin | 1 | 0.259 | x1.15 |
| HD | baseline skin | 0.8, 1, 1.15, 1.3, 1.5, 1.75, 2 | 0.307 | x2.3 |
| S | baseline skin, round 2 (cross-size starts) | 0.8 | 0.352 | x1 |

### 3.4 Gap to the targets (rated model)

| Size | Slow bar m/s | Normal walk m/s | Full body, rated m/s | % of bar / % of normal low end | Baseline, rated m/s | % of bar / % of normal low end |
|---|---|---|---|---|---|---|
| S | 0.483 | 0.61–0.71 | 0.337 | 70 % / 55 % | 0.352 | 73 % / 58 % |
| HD-S | 0.501 | 0.63–0.74 | 0.384 | 77 % / 61 % | 0.390 | 78 % / 62 % |
| M | 0.517 | 0.65–0.76 | 0.317 | 61 % / 49 % | 0.383 | 74 % / 59 % |
| HD-M | 0.534 | 0.67–0.79 | 0.240 | 45 % / 36 % | 0.245 | 46 % / 36 % |
| L | 0.550 | 0.70–0.81 | 0.228 | 41 % / 33 % | 0.259 | 47 % / 37 % |
| HD | 0.550 | 0.70–0.81 | 0.188 | 34 % / 27 % | 0.244 | 44 % / 35 % |

### 3.5 Pass-4 walks on the rated model (diagnosis)

| Size | Fell after (s) | Steps landed of 14 | Share of ticks at the limit: hip pitch / knee / ankle pitch | Commanded p99 / stall: hip pitch / knee | Speed p99 / no-load: knee / ankle pitch |
|---|---|---|---|---|---|
| S | 1.56 | 2 | 0.25 / 0.30 / 0.10 | 6.8 / 20.2 | 1.09 / 1.55 |
| HD-S | 1.64 | 3 | 0.34 / 0.42 / 0.15 | 5.8 / 15.1 | 1.42 / 1.21 |
| M | 1.68 | 4 | 0.37 / 0.45 / 0.20 | 9.8 / 17.0 | 1.45 / 1.72 |
| HD-M | 1.51 | 3 | 0.34 / 0.33 / 0.29 | 11.4 / 26.6 | 1.22 / 1.48 |
| L | 2.63 | 7 | 0.47 / 0.56 / 0.32 | 13.4 / 16.7 | 1.00 / 1.08 |
| HD | 3.55 | 10 | 0.49 / 0.34 / 0.28 | 8.7 / 13.4 | 0.80 / 1.59 |

## 4. Full-body turns under the new controller (rated model)

| Size | Servo model | Duration s (bar) | Seeds | Robust (of 8) | Held-out (of 6) | Min clearance mm (all runs) | Yaw range deg |
|---|---|---|---|---|---|---|---|
| L | **rated-torque** | 0.752 (0.886) | 3/3 | 8/8 | 6/6 | 72.2 | 95–103 |
| HD | **rated-torque** | 0.670 (0.886) | 3/3 | 7/8 | 2/6 | 61.5 | 85–109 |
| L | pass-2 | 0.752 (0.886) | 0/3 | 0/8 | 0/6 | -2.6 | 26–112 |
| HD | pass-2 | 0.670 (0.886) | 0/3 | 0/8 | 0/6 | 4.1 | 65–105 |

- **L:** the round-2 search (wider WIDE training set, torque-aware gains, yaw_cmd up to 150°, n up to 4) found a turn that holds every robust and held-out run on the rated model (8/8, 6/6), 72.2 mm, 0.752 s against the 0.886 s bar.
- **HD:** seeded from the L turn of record and then searched; the adopted turn holds 3/3 seeds and 7/8 robust (mass +3 % falls), 2/6 held-out (mass +5 % and seed 6 fall; knee ×0.98 and seed 5 turn 84.7° / 84.9° against the 85° rule). Clearance over the held runs ≥ 61.5 mm, 0.670 s. A paper stall ×1.3 / ×1.6 / ×2.0 re-search (same budget) never reached 7/7; stock servos with a better start reached 6/7. So the HD turn gap is not closed by more stall torque.
- Entries tuned for the rated model fail on the pass-2 model (same pattern as the walks).

## 5. What did not change

Sizes, the 40.82 kg cap, AK45-10 knees, 6S, the pod, joint stops, the stock STS3250 ankle and the 2.5:1 stage. The slow-walk bars (milestone 1) and the normal-walk / run / sprint targets (E43). The servo ratings themselves.

## 6. For the fabricator

No torque upgrade is required to hold a walk at any size on the stock rated servos (sim ESTIMATE). The HD full-body turn on the rated model is still short of 8/8 robust and 6/6 held-out; a paper stall ×k sweep (k = 1.3, 1.6, 2.0 on every leg group, same no-load speed) did not give an all-pass turn in the same search budget, so a motor change is not the first lever for that gap. Part choices and prices are out of scope here.

## 7. Open items (`docs/OPEN_FLAGS.md` B19)

- Normal walk (0.61–0.81 m/s) not reached: full body 27–61 % of the low end, baseline 35–62 %. Larger sizes follow only 54–70 % of the planned speed (tracking).
- HD full-body turn on the rated model: 7/8 robust, 2/6 held-out (mass +3 %, mass +5 % and seed 6 fall; two held-out runs turn 84.7° / 84.9°). Not closed by a stall ×2.0 paper sweep.
- Full-body L and HD-M: held-out 4/6. Baseline L and HD-M: held-out 4/6.
- Pass-5 entries are rated-model specialised; they are not a drop-in replacement for the pass-4 pass-2-model walks of record.

## 8. Reproduce

- Layer: `sim/mujoco/torque5.py` `install(r, tac)` wraps `Robot.step`. Every adopted entry (`g` planner genes, `p` walker parameters including `p['tac']`, `kneeT`) and every per-run number is in `sim/mujoco/results/walk_mode_pass5_results.json`.
- Rerun a walk: build the walk-mode models (`sim/mujoco/walk_mode_model.py`, full or baseline skin), apply the entry's `p` (including `tac`) to `dcm_walk.DEFAULT`, install the torque-aware layer, call `gait4.plan` with the settled CoM height, the size scale and `g`, and run `Walker.run` with the rated-torque servo law (`honest=True` in the harness / `w3.install_servo`).
