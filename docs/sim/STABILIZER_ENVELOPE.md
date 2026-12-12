# STABILIZER_ENVELOPE.md — widening the pass-8 continuous stabilizer: rise-mode transitions, a slow CoM mode, practice tilt-floor stress test

*Jade, Dec 11 2026, about 5:10 PM PT. Brief: Craig, 4:45 PM PT (voice): make the walk-pass-8 real-time stabilizer robust enough for the new rise modes and, later, yoga-like balance; (1) hold balance through the transitions between rise modes, not only in gait and after a stop; (2) a mode that manages the centre of mass during slow, deliberate moves; (3) stress-test the loop on 0.5° and 1° tilt floors; report what is feasible now and what needs the 2030 motor class. Start: the pass-8 stabilizer (`docs/sim/WALK_MODE_PASS8.md` section 2.1, `sim/mujoco/dcm_walk.py` `stab=True`) and the frozen variant-A walk picks. Code: `sim/mujoco/stabilizer_envelope.py`. Results: `sim/mujoco/results/stabilizer_envelope.json`. **Every number is a MuJoCo sim ESTIMATE or a paper (hand-calculation) ESTIMATE, not a measurement.** No approved spec, part or controller default is changed.*

## 1. Summary

- **Data hygiene.** Nothing here touches a held-out set. HOLD, FRESH, FLOOR_EVAL (spent), FLOOR_EVAL9 and the new frozen FLOOR_EVAL10 (`sim/mujoco/eval_sets10.py`, JAD-96) were not run and nothing was tuned on them. The repo had no practice floors at 0.5° and 1° (FLOOR_TUNE uses 0.25, 0.75 and 1.5°), so practice-only episodes were generated: 8 levels (tilt left / right, uphill, downhill, each at 0.5° and 1°) × 3 practice walk perturbations drawn from `random.Random(20261298)` with walk seeds 500–599. Those seeds are disjoint from every held-out or frozen set (0–10, 100–199, 200–299, 300–399); the script checks this from the set definitions and finds no overlap. The angles equal the FLOOR_EVAL / FLOOR_EVAL9 levels, but none of their episodes is reused.
- **Stress test (practice, 672 episodes, sim ESTIMATES; strict pass = no fall, 3 s stand after the last step, end tilt ≤ 10°, clearance ≥ 20 mm).** The pass-8 picks as frozen (A, sim ankle roll 4.90 N·m) pass **56/144**: S 16/24, HD-S 8/24, M 8/24, HD-M 11/24, L 2/24, HD 11/24. **Raising the ankle-roll stall to 27 N·m (the J6248P RSU roll; labeled approximation, stall only) lifts it to 74/144**: S 17, HD-S **2**, M 13, HD-M 17, L 7, HD 18 (of 24). The lateral-tilt levels gain most (tilt 1°: 9/36 → 23/36). HD-S gets worse because its high base roll gain (`k_ank_roll` −7.83) over-corrects once the clip is gone: **more roll authority needs retuned roll gains.** Raising the pitch stall to 40.7 N·m as well gives 61/144 (HD drops 18 → 4/24) for the same reason.
- **Uphill 1° stays at 0/18 in every 3-run variant at every size** (0 of 72 in the four main variants). One 1-run probe (stabilizer roll gain −1.5 rad/m with roll 27 N·m) passed 2 of 6. Craig's 4:23 PM PT call (no uphill fix today) is kept: stress test only, no uphill tuning.
- **Keeping the stabilizer on during the steps (B23(h)) still breaks the walks.** With roll 27 N·m, `stab_gait` 0.3 passes 14/144 (HD-M 13/24, every other size 0–1/24) and `stab_gait` 0.1 passes 11/48 (p_1 only). The in-gait gain needs a phase-scheduled design and a search (JAD-96 owns that search, docs/sim/STABILIZER_IN_GAIT.md), not a constant gain.
- **The foot, not the motor, sets the ankle authority once the RSU lands.** The sim sole reaches only 55–71 mm ahead of the ankle axis and **12–16 mm behind it** (corner of the raised heel pad; the flat rear contact of the sole measures only 7.5 mm behind the axis at HD, see section 13), and is 60–78 mm wide. With the CoP at 80 % of the sole edge, the foot passes only 8.7–14.5 N·m of pitch and 4.8–8.0 N·m of roll on one foot (today's mass with the J6248P pair). That is below the J6248P's worst-pose 40.7–56.7 N·m pitch and 27.0–39.1 N·m roll. With the sim's 4.90 N·m roll the actuator was the limit in single support at every size (×1.26–2.11 of the 80 %-of-edge need with the 1.3 reserve). So the stabilizer's ankle limits should move from fixed angles to CoP (support-polygon) limits.
- **Feasible now vs the 2030 class (paper, section 6).** Feasible now with the current actuators: slow two-foot CoM sway, half-squat transition poses, quadruped / bear holds with straight-arm struts, the deep squat-to-stand with the hands taking about 40 %, and the chair rise with 25 % of the weight through the arms at S, HD-S and M. **Hip pitch** limits the hands-free chair rise and deep squat (×1.02–1.91 of the AK45-10-class peak with the 1.3 control reserve; over 1 at every size). **Hip roll** limits the single-leg hold (leaned trunk: ×1.00 at S, ×1.15–1.67 at the other sizes). The **knee** limits the bent-knee single-leg hold (×1.44–2.39). With the 2030 class most of these fit (×0.79–0.99). The exceptions are the hands-free chair rise at L (×1.02) and the bent-knee single-leg hold at L and HD (×1.06, ×1.03). The single-leg squat (pistol) and the quasi-static half-kneel rise stay over even the 2030 class at every size, so the half-kneel stays a momentum rise as approved. Holds longer than about 5 s are set by rated torque: a single-leg hold is ×2.16–3.61 over the AK45-10 rated torque at the hip roll, and ×1.74–1.93 over the estimated 2030 rated torque.
- **Bandwidth is not the limit for slow moves.** The CoM pendulum is 0.88–1.00 Hz (ω₀ 5.5–6.3 rad/s), so the joint loops need about 4.4–5.0 Hz (5 × ω₀). The J6248P RSU gives 21.6–24.3 Hz (`docs/mechanical/PARALLEL_ANKLE_RSU.md`). The sim's serial ankle pitch gives 5.7 Hz, which is marginal. Slow skills need about 1.6 rad/s at a joint: 0.11 of the AK45-10 no-load speed and 0.10–0.12 of the RSU pitch speed. **Speed matters only in gait**: at 1.4 m/s the RSU pitch has no spare speed (×1.00, actuator sizing report). The knee is short ×2.70–3.07, so in-gait corrections at the target speed need the 2030 class.

## 2. Starting point (walk pass 8)

The pass-8 stabilizer (`sim/mujoco/dcm_walk.py` `stab=True`) blends the IMU attitude into its own CoM / DCM estimate. It then puts the low-passed DCM error e on the loaded ankles (`stab_k_ank`, clipped at `stab_ank_lim` degrees) and the rest on the loaded hips (`stab_k_hip`). A slow integral of e shifts the commanded CoM (`stab_ki`). The gain is full in the stands and × `stab_gait` during the steps; most picks chose `stab_gait` 0 (OPEN_FLAGS B23(h)). Its envelope today is therefore two-foot (or one-foot in the stop) standing on flat ground. It has no notion of hand or knee contacts, and its limits are joint angles, not support-polygon limits. The walk sim's ankle is the pre-RSU two-hinge model: roll 4.90 N·m at 7.85 rad/s, pitch 11.65 N·m at 3.14 rad/s. The RSU ankle model (JAD-94) had not landed on main when this ran, so the RSU is approximated by raised stall torques only, as the brief allowed. It has since landed (`docs/sim/PARALLEL_ANKLE_SIM.md`, `sim/mujoco/rsu_ankle.py`, `build_model.py --ankle rsu_j6248p`). With the pass-8 picks unchanged, the full RSU robot (coupled limits, ±25° stops, armature, and +2.33–2.40 kg of shank motors ahead of the toes) stands 0 of 19 at every size (OPEN_FLAGS E89). **The stall-only numbers of section 3 are therefore optimistic**: they show what roll authority alone buys, not what the RSU robot does. The stress test was not rerun on the RSU model, because of the box-load cap and because the RSU tuning pass is Craig-gated (E89).

## 3. Practice tilt-floor stress test (sim ESTIMATES)

### 3.1 Set and variants

- **Floors.** `("grav2", (pitch°, tilt°))` as in `eval_sets8.slope_episodes` (gravity rotated in the floor frame; the controller's inverse dynamics stay blind to the slope, as in the pass-8 runner): tiltL0.5 (0, +0.5), tiltR0.5 (0, −0.5), tiltL1, tiltR1, up0.5, up1, down0.5, down1.
- **Practice walk perturbations** (`practice_runs()`, seed 20261298): p_1 seed 589, knee spring ×1.011, friction ×0.606, pelvis mass +1.1 %; p_2 seed 560, ×1.008, ×0.687, +2.2 %; p_3 seed 582, ×0.987, ×0.647, +4.6 %.
- **Variants** on the frozen pass-8 variant-A picks (frozen 2026-12-11 2:58 PM PT): A (unchanged), A_roll27 (ankle-roll stall 27.0 N·m), A_rsu (roll 27.0 and pitch 40.7 N·m), A_roll27_gait0.3 (stabilizer at 0.3 × gain during the steps), and two 1-run probes: A_roll27_gait0.1, and A_roll27_kroll-1.5 (stabilizer ankle-roll gain −1.5 rad/m, roll clip 10°, at every size). The 27.0 and 40.7 N·m values are the S worst-pose J6248P torques, which are the smallest of the six sizes. The approximation leaves out RSU armature, coupling and speed.
- **Rule** as pass 8: no fall, 3 s stand after the last step, end tilt ≤ 10°, clearance ≥ 20 mm. 672 episodes in total, about 38 CPU-minutes (ESTIMATE from 3.4 s per episode; 95 worker-minutes of wall time on the shared box).

### 3.2 Results per size (strict passes)

| Variant | S | HD-S | M | HD-M | L | HD | Total |
|---|---|---|---|---|---|---|---|
| A (pass 8 as frozen) | 16/24 | 8/24 | 8/24 | 11/24 | 2/24 | 11/24 | 56/144 |
| A_roll27 | 17/24 | 2/24 | 13/24 | 17/24 | 7/24 | 18/24 | 74/144 |
| A_rsu (roll 27 + pitch 40.7) | 16/24 | 4/24 | 14/24 | 14/24 | 9/24 | 4/24 | 61/144 |
| A_roll27_gait0.3 | 0/24 | 1/24 | 0/24 | 13/24 | 0/24 | 0/24 | 14/144 |
| A_roll27_gait0.1 (p_1 only) | 0/8 | 0/8 | 1/8 | 5/8 | 0/8 | 5/8 | 11/48 |
| A_roll27_kroll-1.5 (p_1 only) | 7/8 | 1/8 | 3/8 | 6/8 | 6/8 | 6/8 | 29/48 |
| for the probes: A_roll27 on p_1 only | 5/8 | 1/8 | 6/8 | 7/8 | 5/8 | 6/8 | 30/48 |

Almost every failure is a fall: 356 of 371 failures in the four main variants. The rest are 12 clearance failures and 3 end-tilt failures.

### 3.3 Results per floor level (all six sizes, strict passes of 18)

| Variant | tiltL0.5 | tiltR0.5 | tiltL1 | tiltR1 | up0.5 | up1 | down0.5 | down1 |
|---|---|---|---|---|---|---|---|---|
| A | 10 | 10 | 4 | 5 | 4 | **0** | 13 | 10 |
| A_roll27 | 14 | 11 | 12 | 11 | 7 | **0** | 11 | 8 |
| A_rsu | 10 | 8 | 9 | 11 | 3 | **0** | 10 | 10 |
| A_roll27_gait0.3 | 0 | 3 | 3 | 1 | 2 | **0** | 3 | 2 |

### 3.4 Reading

1. **Roll authority is the lateral-tilt fix.** A → A_roll27 lifts tilt 1° from 9/36 to 23/36 and helps M, HD-M, L and HD. The pass-8 roll clip (4.90 N·m) was a real limit on tilted floors, which matches the hand numbers of section 1.
2. **Authority without retuning hurts the size with the hottest gain.** HD-S has the largest base roll gain of the six (`k_ank_roll` −7.83 against −2.20 to −4.11). It drops from 8 to 2/24 with roll 27 N·m. HD drops from 18 to 4/24 when pitch authority is also raised. The pass-8 gains were tuned against the old torque clips; the RSU needs its own practice-only retune.
3. **Uphill 1° fails at every size in every main variant (0/72), and uphill 0.5° is weak (2–7/18).** This is not a torque limit. The along-slope gravity at 1° is 1.7 % of body weight, and the ankle-pitch capacity is far larger. It is the pass-8 backward-collapse mode after the stop, made worse by a sole that reaches only 12–16 mm behind the ankle axis. Not tuned here (Craig, 4:23 PM PT).
4. **The in-gait gain is a design problem, not a gain value.** 0.1 and 0.3 both break five of six sizes. Only HD-M tolerates it. The stabilizer's ankle offsets fight the pass-7 gait's own ankle policy during single support. Section 4.4 gives the phase-scheduled alternative.
5. **The practice numbers are lower than the pass-8 FLOOR_EVAL score** (e.g. HD 11/24 = 46 % here against 62/81 = 77 % there). The practice runs add friction ×0.61–0.69, mass and knee-spring changes on top of each slope, and they include right-side-up tilts. The two sets are different by design and should not be compared run by run.

## 4. Widening the envelope to rise-mode transitions

### 4.1 One stabilizer, a changing support set

Keep a single loop with one estimator (the pass-8 IMU-fused attitude and the measured CoM / DCM). Feed it a **contact set** instead of a gait phase. The support polygon is the convex hull of the active contact patches, and the stabilizer's targets and limits come from that hull:

| Contact set (get-up skills of docs/sim/GETUP_SKILLS.md, JAD-97) | Support polygon | CoM target | What carries the correction |
|---|---|---|---|
| Two feet (stand, squat, chair rise after seat-off) | Hull of both soles | Hull centroid, shifted by the slope lean (FLOOR_GENERALIZATION lean term) | Ankles (CoP), then hips |
| One foot (single-leg hold, step) | One sole: 67–87 mm × 60–78 mm, offset forward of the ankle | Sole centre, 0.8 × edge as the CoP clip | Stance ankle (CoP), stance hip roll, trunk lean |
| Seat + feet (chair, bench, step) | Hull of the seat patch and both soles | Moves from the seat to the feet before seat-off | Seat force first, then the feet (ankles and hips) |
| Two knees + two feet / shins (two-knee kneel) | Knee pads to toes | Between knees and toes | Hips; ankles weakly (toe contact) |
| Half-kneel (one knee + other foot) | Rear knee pad to front sole | Moves forward to the front sole before the rear knee lifts | Front ankle, front hip, then the momentum rise |
| Hands + knees (quadruped) | Hull of the palms and knee pads | Near the hull centre, shifted toward the knees before a hand lifts | Straight-arm struts (shoulder load along the arm), hips |
| Hands + feet (bear) | Hull of the palms and soles | Shifted back toward the soles before the hands lift | Hips, ankles; arms as struts |
| Side-sit, long-sit (buttock / hip side + hand / feet) | Hull of the buttock pad, prop hand and feet | Over the buttock pad, then toward the prop hand | Prop arm (straight), trunk |
| Assisted (rail / wall / furniture edge + feet) | Feet hull plus a grasp wrench limit (not a polygon) | Over the feet; the hand adds a bounded force | Feet; hand load capped at the wrist / grip limits of `docs/mechanical/HAND_DESIGN.md` |

The polygon is computed from contact state (sensed force, or joint-current / kinematic contact detection, with the pads of `docs/sim/FALL_RECOVERY.md`) and from the known patch geometry. Patch geometry per size goes into the model with the get-up spec (fabricator item for the sensing; section 10).

### 4.2 Contact-switch handling

1. **Before removing a contact:** move the CoM projection (the DCM, when moving) into the polygon of the contacts that will remain, with margin: at least 20 % of the remaining polygon's inradius, and at least 10 mm. Hold it there for the balance-hold time of the get-up spec.
2. **Unload ramp:** move that contact's normal force to under 5 % of body weight over 0.3–0.5 s (minimum-jerk), with the wrench distribution of section 5.2 doing the redistribution. Lift only when the force is under the threshold and the DCM is inside the remaining polygon.
3. **Adding a contact:** approach in low impedance (the fall-cushioning compliance), detect touchdown by force or current over a threshold for at least 20 ms, then ramp load in over 0.2–0.4 s. A missed or early contact holds the stage. It never forces it.
4. **Impact rule:** contact speed is limited so the per-contact peak stays at or below 4 × body weight and at or below 8 × in total, the approved get-up limits. Pads only at contact points.
5. **Abort:** if the DCM leaves the current polygon by more than the margin, or a contact slips (tangential/normal force over 0.8 μ), revert to the previous contact set. If that is not possible, hand off to fall cushioning.

### 4.3 Mode handoff

- **Bumpless transfer.** At every switch, the CoM integral, the filtered DCM error and the joint references carry over. The new mode starts with its targets equal to the measured state and ramps to its own targets over 0.3 s. No controller state resets.
- **Gate.** A handoff happens only when (a) the DCM is inside the next mode's polygon with the margin of 4.2, (b) CoM speed is under 0.05 m/s (slow mode) or inside the gait's capture region (gait), and (c) every joint the next mode loads is under 0.77 of peak (the 1.3 reserve) at the current pose.
- **Order in a get-up chain.** Example (quadruped rise): cushion → roll to prone → prone push to hands-and-knees (straight arms) → hold → shift the CoM back → knees off (bear) → hold → shift the CoM onto the soles → hands off (deep squat) → hold → rise (slow CoM mode) → two-foot stand (pass-8 stance gains) → 3 s stand check → gait allowed.
- **Gait boundary.** The slow CoM mode hands off to the pass-8 stance stabilizer at quiet stand. Gait starts only from that state, as today.

### 4.4 In-gait (B23(h)) — what the stress test says

A constant `stab_gait` fails here (0.1: 11/48; 0.3: 14/144). JAD-96's practice-only search (`sim/mujoco/stab_gait_search.py`, `sim/mujoco/results/stabilizer_in_gait.json`) reached the same result independently and kept no in-gait gain at any size. Proposed instead, as a new structure for that search (practice floors only):
- Apply the stabilizer's ankle term only in **double support and early single support**, with the stance-foot CoP clip from the polygon rather than a fixed angle.
- Put single-support corrections into the **next footstep** (the capture-step term already in `sim/mujoco/dcm_walk.py`) rather than into the stance ankle.
- **Retune the base `k_ank_roll` together with the RSU authority**, starting at HD-S.

## 5. Slow CoM mode (get-up stages, later yoga-like holds)

### 5.1 Approach

- **Quasi-static centroidal control.** The CoM follows a planned path whose projection stays inside the current polygon shrunk by the margin of 4.2. Each stage ends in a hold. Commanded CoM speed is at most 0.05 m/s, and CoM acceleration is kept small enough that the ZMP–CoM difference (z_c ẍ / g) stays under 20 % of the margin.
- **The DCM loop stays the inner loop** (as pass 8): CMP / ZMP command p = ξ_d + (1 + k_ξ / ω₀)(ξ − ξ_d), clipped to the polygon, where ξ = x + ẋ / ω₀ and ω₀ = √(g / z_c). The CoM integral (`stab_ki`) handles slope and model bias.
- **Multi-contact wrench distribution.** A small QP (or weighted pseudo-inverse) splits the desired total wrench over the active contacts, minimising Σ (τ_j / τ_j,peak)². Joint torques are weighted by actuator capacity, so the hips, the limiting joints of section 6, are unloaded first. Arms are used as straight struts so the shoulders carry load along the arm. Friction cones (μ 0.5 assumed for pads, ESTIMATE) and the per-contact impact caps are constraints.
- **Angular momentum.** Hip / trunk strategy as pass 8 (`stab_k_hip`) for what the CoP clip cannot take, and the arms as a counter-mass in single-leg holds (the HAT CoM sits only 46–63 mm above the hip axis, so trunk lean alone moves the CoM very little).

### 5.2 Starting gains (practice-only tuning; ESTIMATES)

| Size | z_c m (stand) | ω₀ rad/s | LIP Hz | k_ξ (= 1.5 ω₀) 1/s | CoM integral `stab_ki` 1/s | Joint loop needed Hz (5 ω₀) | RSU ankle Hz | Sim serial ankle Hz (pitch / roll) |
|---|---|---|---|---|---|---|---|---|
| S | 0.25 | 6.26 | 1.00 | 9.4 | 0.5–2.0 | 5.0 | 24.3 | 5.7 / 10.9 |
| HD-S | 0.27 | 6.03 | 0.96 | 9.0 | 0.5–2.0 | 4.8 | 23.5 | 5.7 / 10.9 |
| M | 0.28 | 5.92 | 0.94 | 8.9 | 0.5–2.0 | 4.7 | 22.8 | 5.7 / 10.9 |
| HD-M | 0.30 | 5.72 | 0.91 | 8.6 | 0.5–2.0 | 4.5 | 22.1 | 5.7 / 10.9 |
| L | 0.32 | 5.54 | 0.88 | 8.3 | 0.5–2.0 | 4.4 | 21.6 | 5.7 / 10.9 |
| HD | 0.32 | 5.54 | 0.88 | 8.3 | 0.5–2.0 | 4.4 | 21.6 | 5.7 / 10.9 |

z_c is the standing CoM height above the floor from the sim models (ESTIMATE, rounded). It falls in a squat or kneel, which raises ω₀, so the gains are scheduled on the measured z_c. The `stab_ki` range is the pass-8 picks' range (1.17–2.0 at the sizes that use a positive one). The AK45-10 and hip torque-loop bandwidth is not in the repo: bench item for the fabricator.

### 5.3 Torque needs per joint per size (quasi-static, today's mass with the J6248P pair: 20.17 / 21.57 / 22.25 / 24.55 / 24.58 / 25.98 kg)

Need in N·m (static, before the 1.3 reserve), per leg or per foot:

| Pose | Joint | S | HD-S | M | HD-M | L | HD |
|---|---|---|---|---|---|---|---|
| Two-foot CoM sway, CoP at 80 % of the sole | ankle pitch / roll | 4.3 / 2.4 | 5.0 / 2.8 | 5.5 / 3.0 | 6.5 / 3.5 | 6.8 / 3.8 | 7.2 / 4.0 |
| Chair rise, seat at knee height (knee 115°), hands-free | knee / hip pitch | 2.2 / 6.3 | 2.5 / 7.1 | 2.7 / 7.9 | 3.2 / 9.2 | 3.5 / 9.9 | 3.6 / 10.3 |
| Same, 25 % of the weight through the arms | knee / hip pitch | 1.6 / 4.2 | 1.8 / 4.7 | 1.9 / 5.2 | 2.3 / 6.1 | 2.5 / 6.6 | 2.6 / 6.8 |
| Deep squat to stand (knee 140°), hands-free | knee / hip pitch | 2.2 / 5.5 | 2.5 / 6.2 | 2.7 / 6.9 | 3.2 / 8.0 | 3.5 / 8.7 | 3.6 / 9.0 |
| Same, hands taking 40 % | knee / hip pitch | 1.2 / 2.5 | 1.3 / 2.8 | 1.5 / 3.2 | 1.7 / 3.6 | 1.9 / 4.0 | 1.9 / 4.0 |
| Half-squat transition (knee 60°) | knee / hip pitch | 2.2 / 2.7 | 2.5 / 3.0 | 2.7 / 3.4 | 3.2 / 3.9 | 3.5 / 4.2 | 3.6 / 4.3 |
| Quadruped / bear, legs carry 60 % | knee / hip pitch | 1.2 / 2.9 | 1.3 / 3.2 | 1.5 / 3.6 | 1.7 / 4.2 | 1.9 / 4.6 | 1.9 / 4.7 |
| Half-kneel, quasi-static, front leg 70 % (reference; the approved rise is a momentum rise) | knee / hip pitch | 3.2 / 8.4 | 3.6 / 9.6 | 4.0 / 10.6 | 4.7 / 12.4 | 5.0 / 13.3 | 5.3 / 13.9 |
| Single-leg, straight knee, trunk upright | hip roll | 8.5 | 9.7 | 10.7 | 12.8 | 13.5 | 14.3 |
| Single-leg, straight knee, trunk leaned 30° | hip roll | 5.4 | 6.2 | 6.7 | 8.3 | 8.2 | 9.0 |
| Single-leg (any), CoP at 80 % of the sole edge | ankle roll / pitch | 4.8 / 8.7 | 5.5 / 10.0 | 6.0 / 11.0 | 7.0 / 12.9 | 7.5 / 13.7 | 8.0 / 14.5 |
| Single-leg, bent knee 45° | knee | 7.8 | 8.9 | 9.8 | 11.5 | 12.3 | 12.9 |
| Single-leg squat (pistol, knee 90°) | knee | 14.4 | 16.4 | 18.1 | 21.3 | 22.7 | 23.8 |

**Method (hand calculation, ESTIMATE).** Sagittal: the shin lean is capped at the RSU's 25° dorsiflexion workspace. The pose is balanced with the CoM over the sole centre. Joint torque comes from the ground reaction under the sole and the leg-segment weights. With the cap, a deep squat moves load from the knee to the hip pitch. Under FALL_RECOVERY 5.3's hips-over-ankles hand formula (no dorsiflexion cap), the knee instead carries 5.9–10.8 N·m at 90° on the sim mass. Both say the same thing: hands-free deep rises exceed the current class above S. "†" in section 6 marks poses where the trunk and arms cannot bring the CoM over the soles without hand support: lean to 90° plus the arms forward still falls short. That is a balance limit as well as a torque limit, and it is why hands-assisted rises are recommended. Frontal: pelvis level, CoM over the stance sole. The stance hip roll carries the HAT and swing leg about the hip. A 30° trunk lean over the stance hip cuts it by 37 %. Segment shares, sole and hip geometry come from the sim models (`sim/mujoco/stabilizer_envelope.py` `GEO`, `SHARE`).

Joint speed: about 1.6 rad/s peak for a 2 s rise (ESTIMATE), against 14.5 rad/s (AK45-10) and 12.9–16.0 rad/s (RSU pitch). Speed is not limiting for any slow skill.

## 6. Feasible now vs needs the 2030 motor class

**Rule.** ratio = static need × 1.3 (balance-control reserve) ÷ available peak torque.
- **now**: ratio ≤ 1 with the current actuators. These are the AK45-10 knee (7.0 N·m), the AK45-10-class hips (7.0 N·m, MASTER_SPEC section 9 pick 2), the J6248P RSU ankle (worst pose 40.7–56.7 N·m pitch, 27.0–39.1 N·m roll; front stack, PARALLEL_ANKLE_RSU section 18) and the MX-64AT shoulder / STS3215-class elbow arms used as struts.
- **2030**: ratio ≤ 1 only with the 2030 class (the 1.4 m/s requirement of MASTER_SPEC section 9: knee 11.8–16.2, hip pitch 9.0–13.6, hip roll 8.7–13.2 N·m).
- **>2030**: over even that.

**Drawn hip parts (Craig, 5:00 PM PT: the drawn MX-64AT hip pitch and XM540-W270-T hip roll stay, with the AK45-10 class as a minimum).** Against the drawn parts, the hip pitch ratios below are ×1.22 higher (5.72 vs 7.0 N·m stall). The hip roll ratios are ×0.68 lower (10.27 N·m stall), so the leaned single-leg hold becomes 0.68 (S) to 1.14 (HD) at the hip roll. The knee and ankle are unchanged.

Cells read verdict (limiting joint ratio now / ratio with the 2030 class). Mass basis: today's mass with the J6248P pair for both columns. If the robot grows to the converged 1.4 m/s mass (29.02–37.14 kg), the 2030 ratios rise by that mass ratio (×1.39–1.46 at the same actuator; `c2030_at_2030_mass` in the JSON), and the actuators would grow with it under the sizing rule. † = no hands-free static balance (section 5.3). ‡ = shin lean over the 25° dorsiflexion cap.

| Capability | S | HD-S | M | HD-M | L | HD |
|---|---|---|---|---|---|---|
| Two-foot slow CoM sway (ankle strategy, CoP to 80 % of the sole) | now (ankle pitch 0.14 / 0.14) | now (ankle pitch 0.15 / 0.15) | now (ankle pitch 0.14 / 0.14) | now (ankle pitch 0.15 / 0.15) | now (ankle pitch 0.16 / 0.16) | now (ankle pitch 0.17 / 0.17) |
| Chair / seat rise, seat at knee height (knee 115 deg), hands-free | 2030† (hip pitch 1.16 / 0.91) | 2030† (hip pitch 1.31 / 0.91) | 2030† (hip pitch 1.47 / 0.96) | 2030† (hip pitch 1.71 / 0.96) | >2030† (hip pitch 1.84 / 1.02) | 2030† (hip pitch 1.91 / 0.98) |
| Chair / seat rise, seat at knee height, 25 % of weight through the arms | now (hip pitch 0.77 / 0.60) | now (hip pitch 0.87 / 0.60) | now (hip pitch 0.97 / 0.64) | 2030 (hip pitch 1.13 / 0.64) | 2030 (hip pitch 1.23 / 0.68) | 2030 (hip pitch 1.26 / 0.65) |
| Deep squat to stand (knee 140 deg), hands-free | 2030† (hip pitch 1.02 / 0.79) | 2030 (hip pitch 1.15 / 0.80) | 2030† (hip pitch 1.28 / 0.84) | 2030† (hip pitch 1.49 / 0.84) | 2030 (hip pitch 1.61 / 0.89) | 2030 (hip pitch 1.67 / 0.86) |
| Deep squat to stand, hands on thighs / floor taking 40 % | now (hip pitch 0.47 / 0.36) | now (hip pitch 0.52 / 0.36) | now (hip pitch 0.59 / 0.38) | now (hip pitch 0.67 / 0.38) | now (hip pitch 0.74 / 0.41) | now (hip pitch 0.75 / 0.39) |
| Half squat hold / transition pose (knee 60 deg) | now (hip pitch 0.50 / 0.39) | now (hip pitch 0.56 / 0.39) | now (hip pitch 0.62 / 0.41) | now (hip pitch 0.72 / 0.41) | now (hip pitch 0.78 / 0.43) | now (hip pitch 0.81 / 0.42) |
| Quadruped / bear: knees or feet carry 60 %, hands 40 % (straight arms) | now (hip pitch 0.54 / 0.42) | now (hip pitch 0.59 / 0.41) | now (hip pitch 0.67 / 0.44) | now (hip pitch 0.77 / 0.44) | now (hip pitch 0.85 / 0.47) | now (hip pitch 0.86 / 0.44) |
| Half-kneel quasi-static rise, front leg carries 70 % (knee 90 deg) | >2030† (hip pitch 1.57 / 1.22) | >2030 (hip pitch 1.78 / 1.23) | >2030† (hip pitch 1.97 / 1.29) | >2030† (hip pitch 2.31 / 1.30) | >2030 (hip pitch 2.47 / 1.36) | >2030 (hip pitch 2.58 / 1.33) |
| Single-leg hold, straight knee (10 deg), trunk upright | >2030 (hip roll 1.58 / 1.27) | >2030 (hip roll 1.81 / 1.29) | >2030 (hip roll 1.99 / 1.34) | >2030 (hip roll 2.37 / 1.38) | >2030 (hip roll 2.51 / 1.43) | >2030 (hip roll 2.65 / 1.41) |
| Single-leg hold, straight knee, trunk leaned 30 deg over the stance hip | now (hip roll 1.00 / 0.81) | 2030 (hip roll 1.15 / 0.82) | 2030 (hip roll 1.24 / 0.83) | 2030 (hip roll 1.54 / 0.90) | 2030 (hip roll 1.53 / 0.87) | 2030 (hip roll 1.67 / 0.89) |
| Single-leg bent-knee hold (knee 45 deg), trunk leaned 30 deg | 2030 (knee 1.44 / 0.86) | 2030 (knee 1.65 / 0.89) | 2030 (knee 1.82 / 0.95) | 2030 (knee 2.14 / 0.99) | >2030 (knee 2.28 / 1.06) | >2030 (knee 2.39 / 1.03) |
| Single-leg squat (pistol, knee 90 deg) | >2030‡ (knee 2.67 / 1.58) | >2030‡ (knee 3.04 / 1.65) | >2030‡ (knee 3.36 / 1.76) | >2030‡ (knee 3.96 / 1.83) | >2030‡ (knee 4.21 / 1.95) | >2030‡ (knee 4.43 / 1.91) |

**Sim-based rows (practice floors, section 3):**

| Capability | S | HD-S | M | HD-M | L | HD |
|---|---|---|---|---|---|---|
| Stand + walk on 0.5° / 1° lateral tilt, roll authority 27 N·m (A_roll27, 12 per size) | now 12/12 | retune needed 0/12 | now 10/12 | now 10/12 | retune needed 5/12 | now 11/12 |
| Uphill 1° stand after the stop | controller (deferred, Craig 4:23 PM PT) 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| Stabilizer active during the steps at the sim's slow walks (0.19–0.34 m/s) | controller (phase schedule, JAD-96) | same | same | same | same | same |
| Stabilizer corrections during a 1.2–1.4 m/s walk | 2030 (knee ×2.70 at 1.4 m/s; RSU pitch speed ×1.00, no spare) | 2030 (×2.80) | 2030 (×2.78) | 2030 (×2.99) | 2030 (×2.87) | 2030 (×3.07) |

**Holds longer than about 5 s** (static need ÷ rated torque, no reserve; the 2030 rated torque is ESTIMATED as the 2030 peak × 2.5 / 7.0, the AK45-10 share):

| Hold | S | HD-S | M | HD-M | L | HD |
|---|---|---|---|---|---|---|
| Single-leg straight (leaned), hip roll ÷ AK45-10 rated 2.5 N·m | 2.16 | 2.47 | 2.67 | 3.31 | 3.30 | 3.61 |
| Same ÷ 2030 rated (ESTIMATE) | 1.74 | 1.76 | 1.79 | 1.93 | 1.88 | 1.91 |
| Half squat 60°, knee ÷ AK45-10 rated | 0.87 | 0.99 | 1.10 | 1.29 | 1.39 | 1.45 |
| Single-leg 45°, knee ÷ AK45-10 rated | 3.11 | 3.55 | 3.92 | 4.61 | 4.91 | 5.16 |
| Single-leg 45°, knee ÷ 2030 rated (ESTIMATE) | 1.85 | 1.92 | 2.05 | 2.14 | 2.28 | 2.23 |

So static yoga-style holds beyond a few seconds are not feasible on rated torque even with the 2030 class. They need short holds with a thermal guard, or a later class with more continuous torque.

## 7. Prioritized change list

1. **CoP-based ankle limits** in the stabilizer: the clip becomes the support-polygon edge (0.8 × edge) instead of `stab_ank_lim` degrees, so the J6248P authority is used up to what the foot can pass. Needed before any RSU retune. *(feasible now; controller)*
2. **Practice-only retune on the RSU model** (landed: `sim/mujoco/rsu_ankle.py`; Craig-gated tuning pass, OPEN_FLAGS E89), with the shank-motor mass in the loop. Start with the base `k_ank_roll` at HD-S, then HD with pitch authority. Rerun this stress test there before trusting section 3's 27 N·m approximation. *(feasible now)*
3. **Contact-set support polygon + contact-switch protocol** (sections 4.1–4.2) as an opt-in stabilizer mode in `sim/mujoco/dcm_walk.py` or a get-up controller, with the knee / hand / buttock patches in the model. *(feasible now; needs contact sensing on hardware, fabricator)*
4. **Slow CoM mode** (section 5): quasi-static path planner, DCM inner loop, capacity-weighted wrench split, gain schedule on z_c. Tune on practice get-up episodes only, with the held-out get-up set frozen first (FALL_RECOVERY 6.2). *(feasible now)*
5. **Hands-assisted rise variants as the default** for chair rise and deep squat at every size (25–40 % through straight arms), hands-free kept as a 2030 goal. *(Craig pick 1, approved 5:37 PM PT)*
6. **Phase-scheduled in-gait term** (section 4.4), handed to the JAD-96 search as a candidate structure. *(controller)*
7. **Single-leg holds**: trunk-lean strategy mandatory, a hold-time limit from rated torque and a thermal guard, CoP clip at 0.8 × edge. Short holds (≤ 2–3 s) at S now. Longer holds and other sizes wait for the 2030 class. *(Craig pick 2, approved 5:37 PM PT)*
8. **Heel reach**: the sim sole reaches 12–16 mm behind the ankle axis, which leaves almost no backward CoP authority. That matches the backward collapse after stops and the uphill failures. A practice-floor sim study of a longer heel comes before any drawing change. *(Craig pick 3)* **Craig approved the study at 5:37 PM PT (pick 3a); it runs on practice floors only (section 13). Correction:** the flat rear contact is the heelmid box, 7.5 mm behind the axis at HD, and the 12–16 mm figure was the raised heel-pad corner, so the +17–21 mm range is measured from the contact, not from 12–16 mm.
9. **Uphill 1° (E92) stays an open gap.** Craig GO of 5:03 PM PT made it a separate running job; this study does not touch it. Items 1, 2 and 8 remain its likely inputs. *(Craig 5:37 PM PT: leave E92 open.)*

## 8. Jade's calls (for Craig's review)

1. **Practice tilt episodes were generated** at the 0.5° and 1° levels with new walk seeds 500–599 (seed 20261298), because no practice floors existed at those angles. The levels equal FLOOR_EVAL / FLOOR_EVAL9's levels, but no held-out episode is reused, and FLOOR_EVAL10 avoids those angles by design.
2. **RSU approximated by stall torque only** (27.0 N·m roll; 40.7 N·m pitch in one variant), the S worst-pose values, because JAD-94's model had not landed. Labeled an approximation everywhere.
3. **No tuning beyond small probes.** Two 1-run probes (`stab_gait` 0.1 and a roll gain of −1.5 rad/m). The in-gait search is JAD-96's, and the uphill fix is a separate running job.
4. **Feasibility rule**: a 1.3 balance reserve on peak torque for transitions; rated torque for holds over about 5 s; the 2030 class = the MASTER_SPEC section 9 1.4 m/s requirement; same mass basis for both columns, with the mass sensitivity in the JSON.
5. **The dorsiflexion cap of 25° (RSU workspace; the open stop question is OPEN_FLAGS E90) was used** for the sagittal poses, not the serial ankle's 30°, because the RSU is the ankle of record for recovery (get-up spec).
6. **No test file this pass.** The script is deterministic and its outputs are in the JSON. A pinned test can follow when the slow CoM mode is implemented.

## 9. Picks for Craig (design choices; [recommended])

**All three recommended options (1a, 2a, 3a) were approved by Craig on the voice call at 5:37 PM PT, Dec 11 2026.** Recorded in section 13, `docs/DECISIONS.md` and OPEN_FLAGS E94 and E95.

1. **Rise style on current actuators.** (a) Hands-assisted as the default for the chair rise and the deep squat-to-stand at every size (arms take 25–40 % through straight-arm struts on thighs, seat or floor), with hands-free as the 2030 goal **[recommended]**; (b) hands-free at every size now, which needs the 2030 hip pitch at every size (×1.02–1.91 today).
2. **Yoga-like single-leg holds as a target.** (a) A 2030-class goal, with short (≤ 2–3 s) leaned-trunk holds at S as the only near-term single-leg skill **[recommended]**; (b) a near-term goal at every size, which would need a hip-roll class above the AK45-10 class now (×1.15–1.67 short with a leaned trunk, ×2.2–3.6 over rated for long holds).
3. **Heel reach.** (a) Approve a practice-floor sim study of a longer heel contact (to about 30 % of the toe reach behind the ankle axis, about 17–21 mm more), result back before any drawing change **[recommended]**; (b) keep the sole as is and handle backward balance in the controller only.

## 10. For the fabricator (not Craig's items)

- Contact sensing for the support polygon: knee pads, palms and buttock / hip-side pads need touchdown and load detection (force sensing or motor-current inference); sensor choice and mounting are open.
- Bench: torque-loop bandwidth of the AK45-10 at the knee and in the hip class (not in the repo); the J6248P RSU speed corner at 22.2 V (already listed in the actuator sizing report).
- Bench: continuous-torque thermal limits for multi-second holds at the hip roll and knee (holds table of section 6).
- No vendor, price or lead time is stated here.

## 11. Flags opened

See `docs/OPEN_FLAGS.md`, section "Stabilizer envelope open items".

## 12. Reproduce

- `python3 sim/mujoco/stabilizer_envelope.py --md` prints the section 6 table. Without arguments it rewrites the torque and feasibility parts of the JSON and keeps the stored stress-test block.
- `--raw RAW.json` summarizes stress-test episodes (one row per episode: variant, size, floor, run, ok, fell, speed, clearance, end tilt) into the JSON. The 672 episodes used here are stored in the JSON (`stress_test_raw`).
- The episodes ran through the pass-8 walk runner and the walk-mode model folder (`clrfull_<size>`), which are Jade's work files and not in the repo (OPEN_FLAGS B23(f), B25(d)). The practice set, variants and rule are fully defined in the script, so the episodes can be regenerated once the runner is committed.

## 13. Craig's approval of the three picks (2026-12-11, 5:37 PM PT)

1. **Pick 1a: hands-assisted chair rise and deep squat-to-stand are the default at every size** (arms take 25–40 % through straight-arm struts), with hands-free as a 2030 goal. Hands-free needs the 2030 hip pitch at every size (×1.02–1.91 today).
2. **Pick 2a: hands-free rises and yoga-style single-leg holds are 2030-motor goals; only short (≤ 2–3 s) leaned-trunk holds at S are a near-term skill.**
3. **Pick 3a: run the heel-length study on PRACTICE floors only** (sole extended by +17 and +21 mm, and +0 as the control, with +10 if cheap), before any drawing change. Held-out sets (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10) are not run. The study, its script and its result are docs/sim/HEEL_STUDY.md (not yet written) (added after this entry; see its README row), on branch `envelope-picks-2026-12-11`.
4. **E92 (uphill 1°) stays an open gap** and is not touched here; the uphill fix is a separate running job.

No approved spec changed: these are targets and a study, not a part or drawing change. Heel drawing and part work, if the study supports it, are for the fabricator (section 10).
