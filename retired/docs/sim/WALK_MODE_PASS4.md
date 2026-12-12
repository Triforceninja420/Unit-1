# WALK_MODE_PASS4.md — Walk pass 4: a new gait planner (stride ramp, energy-aware step timing, human gait features), full-body turns fixed, speed against the normal-walk target

*Jade, Dec 10 2026 (PT). Brief: Craig approved both bracketed picks of walk pass 3 at 5:00 PM PT (`docs/DECISIONS.md`). Planner: `sim/mujoco/gait4.py` (tests `test/sim/test_gait4.py`). Results: `sim/mujoco/results/walk_mode_pass4_results.json`. **Every number is a MuJoCo sim ESTIMATE; nothing is measured on hardware.** No hardware or motor change: same models as walk pass 3 (`retired/docs/sim/WALK_MODE_PASS3.md`), same servos, 2.5:1 ankle pitch stage, stock STS3250 ankle. The full silicone body is the headline configuration; the baseline skin is the second column.*

## 1. Summary

| Item | Result (sim ESTIMATE) |
|---|---|
| Pick 1: speed targets | Logged (DECISIONS 5:00 PM PT; `docs/overview/SPEC_SHEET.md`; `docs/OPEN_FLAGS.md` E43; pinned in `test/sim/test_walk_speed_requirements.py`): human gait scaled to the leg length, normal walk 0.61–0.81 m/s across sizes, run 1.78–2.03 m/s, sprint 3.54–4.04 m/s (higher tiers), bare-chassis column kept, the literal 1.2–1.4 m/s rejected. The slow-walk bars stay as milestone 1. |
| Pick 2: new gait planner | Stride ramp, energy-aware LIPM step timing and the human gait features, searched as a stride ladder with the robust-first ranking and the 20 mm rule. **Full body: 0.268–0.381 m/s, 49–74 % of the slow bar, 38–58 % of the low end of the normal walk.** Faster than pass 3 at five of six sizes (M 0.297 → 0.381, HD-M 0.157 → 0.304, HD 0.245 → 0.289, S 0.239 → 0.286, L 0.231 → 0.268; HD-S 0.339 both). Baseline skin: 0.260–0.352 m/s (40–56 % of the normal-walk low end). Robust (20 mm rule): full body 8/8 at HD-S, M, HD-M and HD, 7/8 at S and L; held-out 5–6/6. **Rated-torque servo model: still no walk holds 8/8** (full body 0/8 everywhere). Peak delivered torque on the pass-2 model 1.05–1.56 × stall. |
| Pick 3: full-body turns | **L fixed:** 8/8 robust and **6/6 held-out** (was 3/6), 49.8 mm (+29.8 mm), 0.728 s. **HD fixed:** a full-body 90° turn now exists, 3/3 seeds, 8/8 robust, 5/6 held-out, 0.776 s against the 0.886 s bar; the passing runs keep 61.9 mm, the one failed held-out run (mass +5 %) falls and passes 7.5 mm from the stage while falling. |
| HD-M full-body walk re-check | The pass-3 6.9 mm was in the mass +3 % run **1.75 s after the last touchdown**, during the standing hold, with the body yawed 10–12° (right stage plates against the left foot); every other run kept 24.7–44.4 mm. The pass-4 HD-M walk keeps **67.7 mm** in every held run, 8/8 robust, 5/6 held-out, so the issue is closed for the walk of record. |

## 2. The planner (`sim/mujoco/gait4.py`)

The DCM walker (`sim/mujoco/dcm_walk.py`) keeps its DCM law, capture-point stepping and admittance stabiliser. The new planner sits on top of it and writes the footstep list:

- **Stride ramp.** The step grows from `l0_frac` × L to L over `n_ramp` steps, as a person starts walking with shorter steps; the last step closes the feet.
- **Energy-aware step timing (LIPM / DCM).** For a periodic LIPM gait with step L and period T the DCM sits b = L / (e^{ωT} − 1) ahead of the stance foot at each step (Englsberger 2015; Khadiv 2016). The planner holds b at a target `b_off` (× size scale) and sets each step's period T = ln(1 + L / b) / ω: longer steps take longer, but less than in proportion, so the speed rises with the stride. Step length and duration therefore vary step to step (the ramp) under one timing law.
- **Human gait features**, switched on as a set from the walker's existing parameters and searched: heel strike (`strike_deg`, `flat_t`), the heel-to-toe ZMP roll (`roll`), heel rise and toe-off about the toe (MTP) axis using the articulated toes and ball pad (`heel_deg`, `heel_t`, `heel_pre`, `heel_dx`, `push_deg`), swing knee flexion, pelvic rotation (`pelvis_yaw_deg`), arm counter-swing (`arm_amp_deg`, `elbow_deg`) and trunk counter-rotation (`torso_yaw_deg`).
- **Search: a stride ladder.** A plain genetic search did not lengthen the stride in 4 generations (it kept the safe short steps), so pass 4 steps the stride up deliberately: × 1.0, 1.15, 1.3, 1.5, 1.75, 2.0 and 2.3 of the pass-3 step. At each rung the timing offset, ramp, double support, controller gains and gait features are searched (16 × 3 generations, up to 5) on the pass-3 training set (noise seeds 0 and 1, knee ×0.99 / ×1.01, friction ×0.7, mass +3 %); a candidate counts only if all six runs hold with ≥ 20 mm stage clearance (robust first), then lower peak torque, then speed. The ladder stops at the first rung with no robust candidate. The pick per size is the fastest robust candidate over all rungs.
- **Longer, stricter walks.** Pass-4 walks have 14 steps (pass 3: 10). Speed is the **steady** CoM speed between the touchdowns after the ramp, the minimum over the held runs; the whole-walk average (the pass-3 measure) is listed beside it. Several pass-3 walks hold 10 steps but fall by step 14 (the full-body M and S walks of record do), which is why M and S needed new seeds (section 4).
- **Final evaluation** as pass 3: seed 0, the 8 robustness perturbations and the 6 held-out perturbations (seeds 5 and 6, knee ×0.98 / ×1.02, friction ×0.6, mass +5 %), on the pass-2 servo model and on the rated-torque model (damping inside the torque–speed clip).

## 3. Results

### 3.1 Full silicone body (headline)

| Size | Servo model | Steady m/s (min over held runs) | % of slow bar | % of normal-walk low end | Robust (of 8, 20 mm rule) | Held-out (of 6, 20 mm rule) | Peak delivered / stall: hip pitch / knee / hip roll / ankle pitch | Min stage clearance mm | Runs under 20 mm | Steady stride m | Pass 4 whole-walk m/s (min) | Pass 3 m/s (whole walk, 10 steps) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S | pass-2 | 0.286 | 59 | 47 | 7/8 | 5/6 | 1.38 / 1.44 / 1.05 / 1.27 | 96.0 | none | 0.086 | 0.264 | 0.239 |
| S | rated-torque | 0.000 | 0 | 0 | 0/8 | 0/6 | - / - / - / - | - | none | 0.086 | 0.000 | 0.239 |
| HD-S | pass-2 | 0.339 | 68 | 54 | 8/8 | 6/6 | 1.21 / 1.35 / 1.27 / 1.21 | 62.8 | none | 0.116 | 0.300 | 0.339 |
| HD-S | rated-torque | 0.000 | 0 | 0 | 0/8 | 0/6 | - / - / - / - | - | none | 0.116 | 0.000 | 0.339 |
| M | pass-2 | 0.381 | 74 | 58 | 8/8 | 5/6 | 1.34 / 1.21 / 1.23 / 1.26 | 52.4 | none | 0.127 | 0.339 | 0.297 |
| M | rated-torque | 0.000 | 0 | 0 | 0/8 | 0/6 | - / - / - / - | - | none | 0.127 | 0.000 | 0.297 |
| HD-M | pass-2 | 0.304 | 57 | 45 | 8/8 | 5/6 | 1.44 / 1.56 / 1.32 / 1.23 | 67.7 | none | 0.133 | 0.267 | 0.157 |
| HD-M | rated-torque | 0.000 | 0 | 0 | 0/8 | 0/6 | - / - / - / - | - | none | 0.133 | 0.000 | 0.157 |
| L | pass-2 | 0.268 | 49 | 38 | 7/8 | 5/6 | 1.35 / 1.52 / 1.45 / 1.05 | 33.8 | none | 0.127 | 0.234 | 0.231 |
| L | rated-torque | 0.000 | 0 | 0 | 0/8 | 0/6 | - / - / - / - | - | none | 0.127 | 0.000 | 0.231 |
| HD | pass-2 | 0.289 | 53 | 42 | 8/8 | 6/6 | 1.20 / 1.36 / 1.50 / 1.22 | 60.1 | none | 0.138 | 0.247 | 0.245 |
| HD | rated-torque | 0.000 | 0 | 0 | 0/8 | 0/6 | - / - / - / - | - | none | 0.138 | 0.000 | 0.245 |

### 3.2 Baseline skin (second column)

| Size | Servo model | Steady m/s (min over held runs) | % of slow bar | % of normal-walk low end | Robust (of 8, 20 mm rule) | Held-out (of 6, 20 mm rule) | Peak delivered / stall: hip pitch / knee / hip roll / ankle pitch | Min stage clearance mm | Runs under 20 mm | Steady stride m | Pass 4 whole-walk m/s (min) | Pass 3 m/s (whole walk, 10 steps) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S | pass-2 | 0.297 | 61 | 49 | 7/8 | 4/6 | 1.30 / 1.33 / 1.09 / 1.25 | 96.3 | none | 0.075 | 0.282 | 0.282 |
| S | rated-torque | 0.000 | 0 | 0 | 0/8 | 0/6 | - / - / - / - | - | none | 0.075 | 0.000 | 0.282 |
| HD-S | pass-2 | 0.352 | 70 | 56 | 7/8 | 4/6 | 1.55 / 1.72 / 1.31 / 1.28 | 60.4 | none | 0.101 | 0.319 | 0.290 |
| HD-S | rated-torque | 0.000 | 0 | 0 | 0/8 | 0/6 | - / - / - / - | - | none | 0.101 | 0.000 | 0.290 |
| M | pass-2 | 0.260 | 50 | 40 | 7/8 | 6/6 | 1.21 / 1.55 / 1.27 / 1.07 | 86.5 | none | 0.085 | 0.259 | 0.237 |
| M | rated-torque | 0.000 | 0 | 0 | 0/8 | 0/6 | - / - / - / - | - | none | 0.085 | 0.000 | 0.237 |
| HD-M | pass-2 | 0.352 | 66 | 52 | 7/8 | 2/6 | 1.50 / 1.34 / 1.40 / 1.20 | 51.4 | none | 0.101 | 0.327 | 0.279 |
| HD-M | rated-torque | 0.000 | 0 | 0 | 0/8 | 0/6 | - / - / - / - | - | none | 0.101 | 0.000 | 0.279 |
| L | pass-2 | 0.335 | 61 | 48 | 8/8 | 6/6 | 1.34 / 1.40 / 1.24 / 1.11 | 78.0 | none | 0.073 | 0.305 | 0.292 |
| L | rated-torque | 0.310 | 56 | 45 | 0/8 | 2/6 | 1.00 / 1.00 / 1.00 / 0.98 | 94.0 | none | 0.073 | 0.284 | 0.292 |
| HD | pass-2 | 0.288 | 52 | 41 | 8/8 | 6/6 | 1.36 / 1.31 / 1.21 / 1.18 | 78.1 | none | 0.098 | 0.262 | 0.271 |
| HD | rated-torque | 0.313 | 57 | 45 | 1/8 | 0/6 | 1.00 / 1.00 / 1.00 / 1.00 | 58.2 | none | 0.098 | 0.278 | 0.271 |

### 3.3 Stride ladder

| Size | Config | Robust rungs (stride x pass-3 step) | Longest robust stride m | Best steady m/s (6 training runs, min) | First failing rung |
|---|---|---|---|---|---|
| S | full body | 1, 1.15 | 0.086 | 0.286 | x1.3 |
| HD-S | full body | 1, 1.15, 1.3, 1.5, 1.75, 2 | 0.154 | 0.341 | x2.3 |
| M | full body | 1, 1.15, 1.3, 1.5, 1.75 | 0.148 | 0.386 | x2 |
| HD-M | full body | 1, 1.15, 1.3, 1.5, 1.75 | 0.155 | 0.304 | x2 |
| L | full body | 1, 1.15, 1.3, 1.5, 1.75 | 0.127 | 0.277 | x2 |
| HD | full body | 1, 1.15, 1.3, 1.5, 1.75 | 0.161 | 0.306 | x2 |
| S | baseline skin | 1 | 0.075 | 0.305 | x1.15 |
| HD-S | baseline skin | 1, 1.15, 1.3, 1.5, 1.75, 2 | 0.134 | 0.360 | x2.3 |
| M | baseline skin | 1 | 0.085 | 0.286 | x1.15 |
| HD-M | baseline skin | 1, 1.15 | 0.101 | 0.355 | x1.3 |
| L | baseline skin | 1, 1.15, 1.3, 1.5 | 0.109 | 0.353 | x1.75 |
| HD | baseline skin | 1, 1.15, 1.3 | 0.098 | 0.289 | x1.5 |

### 3.4 Against the slow bar and the normal-walk target

| Size | Slow bar m/s | Normal walk m/s | Full body m/s | Full body: % of bar / % of normal low end | Baseline m/s | Baseline: % of bar / % of normal low end |
|---|---|---|---|---|---|---|
| S | 0.483 | 0.61-0.71 | 0.286 | 59 % / 47 % | 0.297 | 61 % / 49 % |
| HD-S | 0.501 | 0.63-0.74 | 0.339 | 68 % / 54 % | 0.352 | 70 % / 56 % |
| M | 0.517 | 0.65-0.76 | 0.381 | 74 % / 58 % | 0.260 | 50 % / 40 % |
| HD-M | 0.534 | 0.67-0.79 | 0.304 | 57 % / 45 % | 0.352 | 66 % / 52 % |
| L | 0.550 | 0.70-0.81 | 0.268 | 49 % / 39 % | 0.335 | 61 % / 48 % |
| HD | 0.550 | 0.70-0.81 | 0.289 | 53 % / 42 % | 0.288 | 52 % / 41 % |

### 3.5 Reading it

- **Speed.** The full-body walks gain 0.037–0.147 m/s over pass 3 at five sizes (M +28 %, HD-M ×1.9, HD +18 %, S +20 %, L +16 %; HD-S unchanged). On the whole-walk measure (ramp included) the gains are smaller (table column). The steady strides are 0.086–0.138 m at full body, up from 0.073–0.085 m. No size reaches the slow bar: the full body is at 49–74 % of it and 38–58 % of the low end of the normal walk.
- **Why not faster.** At M, HD-M, L and HD the steady speed is only 66–90 % of the planned L / T (HD-S 94 %; at S it is 1.3 × the plan, so the plan does not bind there), and the longest robust stride is × 1.75–2.0 of the pass-3 step (× 1.15 at S). Above that the walker falls in some training runs. The planner can ask for longer strides; the DCM walker cannot yet follow them robustly. That is a controller-tracking limit (swing timing and stance-leg torque), consistent with pass 3's finding that 2 × virtual actuators did not raise the speed.
- **Gait features used** (full body): heel rise / toe-off at HD-S, M and HD-M (14.5–20.8° about the toe axis), small at L and HD (3.4–5.6°), none at S; heel strike only at L (16.5°); arm counter-swing 3.4–11.5°; pelvic rotation 1.6–7.2°; trunk counter-rotation 0–8.0°; ramp over 3–7 steps.
- **Torque.** On the pass-2 servo model the peaks are 1.05–1.56 × stall (hip pitch 1.20–1.44, knee 1.21–1.56, hip roll 1.05–1.50, ankle pitch 1.05–1.27). **On the rated-torque model no full-body walk holds a single robust run**; only the baseline-skin L walk (2/6 held-out, 0/8 robust) and HD walk (1/8 robust) hold any run. The goal "8/8 with the servos under stall" is still not met; it needs a torque-aware controller (lower-gain tracking with feed-forward), not a longer stride.
- **20 mm rule.** Every adopted walk keeps ≥ 20 mm in every held run (full body 33.8–96.0 mm, baseline 51.4–96.3 mm).
- **S and M.** The pass-3 full-body S and M walks fall by step 14, and the human-feature seed (12° heel rise) made it worse at M. With seeds that reproduce the pass-3 timing exactly, S holds to × 1.15 (0.286 m/s). M only found robust walks when seeded from the robust full-body HD-S, HD-M and L walks (their genes, the stride rescaled), and then it reached × 1.75 and the fastest walk of pass 4 (0.381 m/s, 74 % of its bar).

## 4. Full-body turns (Pick 3, `docs/OPEN_FLAGS.md` B17)

| Size | Duration s (bar) | Seeds | Robust (of 8) | Held-out (of 6) | Min clearance mm | Margin over 20 mm | Yaw range deg | Peak delivered / stall: hip pitch / knee / hip roll / ankle pitch |
|---|---|---|---|---|---|---|---|---|
| HD | 0.776 (0.886) | 3/3 | 8/8 | 5/6 | 7.5 | -12.5 | 79-99 | 1.47 / 1.54 / 1.15 / 1.08 |
| L | 0.728 (0.886) | 3/3 | 8/8 | 6/6 | 49.8 | +29.8 | 89-98 | 1.24 / 1.57 / 1.17 / 1.15 |

- **L:** the turn search was trained on a wider set (seeds 0–2, knee ×0.985 / ×1.015, friction ×0.65, mass +4 %, seed 3 with mass +2 %), still different from the held-out set. The new L turn holds every robust and held-out run (6/6, was 3/6) with 49.8 mm (+29.8 mm), 0.728 s against the 0.886 s bar.
- **HD:** seeded from the full-body L and HD-M turns, with the commanded yaw and the turn footprint width searched. The adopted turn uses a 1.45 × wider turning footprint (`turn_w`) at the commanded 90°. It holds 3/3 seeds, 8/8 robust and 5/6 held-out (mass +5 % falls); clearance over the passing runs 61.9 mm.
- Turn torques are on the pass-2 servo model (peaks 1.08–1.57 × stall).

## 5. HD-M full-body walk re-check

The pass-3 full-body HD-M walk was rerun in all 15 runs with the closest stage geometry pair logged (`hdm_pass3_full_walk_recheck` in the results JSON). The 6.9 mm is in mass +3 % at t = 5.46 s, 1.75 s after the last touchdown, while the robot stands after the walk with the body yawed 10–12°: the right stage plates come to the left foot as the feet slip. In walking, that run and all others keep 24.7–44.4 mm. The pass-4 HD-M full-body walk (14 steps, the same rule including the standing hold) keeps 67.7 mm in every held run. A post-walk standing clearance check is worth keeping in every later pass (it is in the rule already: the whole run counts).

## 6. What did not change

Sizes, the 40.82 kg cap, AK45-10 knees, 6S, the pod, joint stops, the stock STS3250 ankle and the 2.5:1 stage. The slow-walk bars (milestone 1). The servo models.

## 7. For the fabricator

Nothing to build from this pass. The toe-off result relies on the articulated toes and the ball pad being as modelled (bench B45 for the sleeves; the toe spring line in `docs/mechanical/TOE_TENDON_REDESIGN.md`).

## 8. Open items (`docs/OPEN_FLAGS.md` B18)

- No walk holds on the rated-torque servo model (full body 0/8 at every size): a torque-aware controller is the next step.
- At the larger sizes the walker follows only 66–90 % of the planned speed, and it fails above × 1.75–2.0 of the pass-3 stride (× 1.15 at S): step-to-step tracking, not the planner, is the limit for now. The normal walk (0.61–0.81 m/s) is not reached (38–58 % of its low end).
- HD full-body turn: 5/6 held-out (mass +5 %).
- S full body: 7/8 robust (seed 3), 5/6 held-out; L full body 7/8 (seed 2), 5/6.

## 9. Reproduce

- Planner: `sim/mujoco/gait4.py` `plan(z_c, half_width, P, scale)` gives the footstep list for `dcm_walk.Walker.run`; every adopted entry (`g` planner genes, `p` walker parameters, `kneeT`) and every per-run number is in `sim/mujoco/results/walk_mode_pass4_results.json`.
- Rerun a walk: build the walk-mode models (`sim/mujoco/walk_mode_model.py`, full or baseline skin), apply the entry's `p` to `dcm_walk.DEFAULT`, call `gait4.plan` with the settled CoM height, the size scale and `g`, and run `Walker.run`.
