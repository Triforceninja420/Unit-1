# MASTER_SPEC.md — Unit-1 master spec: Craig's current specs and targets in one place

> **Dec 30, 2026 (Craig, voice, 6:04–6:18 AM PT):** the real full-size Unit-1 body matches the T-800 rig proportions, scaled by height (K = 1.8385 / 1.852 = 0.992711), in length, width and depth. This replaces the Dec 12 uniform scaling of the 584 mm desktop L by 1830/584 for the full-size body. Segment dimensions and mass deltas (ESTIMATE): `docs/overview/FULLSIZE_MASS_BUDGET.md` section 24. The CAD tube lengths, the other 12 body targets, the Step 8 outfits and kung fu are still TODO on the new body.

**Single source of truth for Craig's current specs.** Created 2026-12-11 by Jade to hold Craig's confirmed specs of 2026-12-11, 12:22 PM PT (`docs/DECISIONS.md`, same date). Where another doc disagrees with this page on the items below, **this page wins**, and the other doc should point here rather than copy it. Detail pages keep their own numbers; this page only records the specs, the targets and where the detail lives. Every sim or paper number is an ESTIMATE unless labeled otherwise; nothing has been built or measured.

## 1. Craig's specs of 2026-12-11, 12:22 PM PT

| # | Item | Current spec (Craig, 2026-12-11 12:22 PM PT) | What it replaces | Detail |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Normal walking speed target | **1.2–1.4 m/s (human pace)**, skin-on | the leg-length-scaled normal walk of 0.61–0.81 m/s (E43, 2026-12-10 5:00 PM PT), which had rejected the literal 1.2–1.4 m/s | section 2 |
| 2 | Ankles | **3-DOF ankles: plantarflexion, dorsiflexion and inversion-eversion** | "a single STS3250 servo" at the ankle | section 3 |
| 3 | Roadmap targets | **Walking by 2030. Full articulation by 2035. Small sizes fully articulated by 2032. L and HD possibly by 2027.** These are Craig's targets, not estimates | nothing written down before | section 5 |
| 4 | Chassis | **Under 90 lb (40.82 kg); absolute ceiling 150 lb (68.04 kg); 6S battery** | no change (the same cap and ceiling as 2026-12-10 3:02 PM PT) | `docs/overview/SPEC_SHEET.md`, `bom/mass_budget.py` |
| 5 | Size lineup | **Six sizes:** S (small), HD-S (HD small), M (medium), HD-M (medium HD), L (large), HD | no change | section 4 |
| 6 | Daily parts sweep | **A standing daily process** | — | section 6 |

## 2. Walking speed target

- **Target (Craig, 2026-12-11):** normal walk **1.2–1.4 m/s** at human pace, skin-on, full silicone body.
- **Previous target (2026-12-10 5:00 PM PT, E43):** human gait scaled to Unit-1's leg length, normal walk S 0.61–0.71, HD-S 0.63–0.74, M 0.65–0.76, HD-M 0.67–0.79, L and HD 0.70–0.81 m/s. The run (1.78–2.03 m/s) and sprint (3.54–4.04 m/s) targets of E43 were not part of the 12:22 PM PT specs and are left as they are.
- **Older passes measured against the old bar.** Walk passes 3–7 (`retired/docs/sim/WALK_MODE_PASS3.md` … `retired/docs/sim/WALK_MODE_PASS7.md`) report percentages "of the normal-walk low end" against the old 0.61–0.81 m/s target. Those docs are kept as the historical record. Against the new 1.2 m/s low end, every pass-6 speed is a smaller share (table below).
- **Milestone 1, the slow-walk bars, is unchanged:** S 0.483, HD-S 0.501, M 0.517, HD-M 0.534, L 0.55, HD 0.55 m/s. They come from the Basic tier's 0.95 √(H / 1740) m/s, 70 % of the comfortable human speed (`sim/mujoco/baselines.py`, `retired/docs/sim/WALK_MODE_PASS3.md` section 4), not from the old normal-walk target, so they are kept as milestone 1.
- **Flag E78 closed (walk pass 8, commit d323d2f):** the sim now carries the 1.2–1.4 m/s normal-walk target at every size (`sim/walk_speed_requirements.py` `targets()`, pinned in `test/sim/test_walk_speed_requirements.py`); the E43 scaled values are kept as history. **The actuator sizing was re-run at a literal 1.2 and 1.4 m/s (Craig 2026-12-11 4:06 PM PT; `docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md`; paper ESTIMATES, no part changed):** against the old E43 walk the knee needs x2.15–2.75 the peak torque and x2.83–3.80 the power; the AK45-10 knee falls short by x2.70–3.07 at 1.4 m/s (E86), the BOM hips by x3.83–5.05 (hip pitch) and x1.09–1.28 (hip roll) (E87), the serial STS3250 ankle pitch by x12.5–14.4, and the two-J6248P RSU ankle meets the pitch at x0.99–1.00 (its crank is sized to the 1.4 m/s speed corner). Closing the requirement with actuator classes of record would cost 29.0–37.1 kg converged (cap 40.82 kg; HD 0.40 kg over the 90 % sizing guide). The knee, hip and ankle gaps are the actuator requirement for the 2030-class parts (OPEN_FLAGS E86–E88; B23(g) closed).

### 2.1 Walk results per size (latest committed pass: walk pass 7, `retired/docs/sim/WALK_MODE_PASS7.md`, commit 45e45ca)

All sim ESTIMATES on the rated-torque servo model with the torque-aware layer on, full silicone body (`retired/docs/sim/WALK_MODE_PASS7.md`, `sim/mujoco/results/walk_mode_pass7_results.json`). Speed is the steady CoM speed, the minimum over the seed-0 and 8 robustness runs. Adopting the pass-7 picks as the walks of record is logged as Jade's call for Craig's review.

| Size | Name | Pass 7 m/s | Pass 6 m/s | Robust (of 8) | Held-out (of 6) | Limiter active % | Tracking % | Share of the 1.2 m/s low end (ESTIMATE) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | small | 0.393 | 0.381 | 8/8 | 6/6 | 59.6 | 111.3 | 33 % |
| HD-S | HD small | 0.401 | 0.386 | 8/8 | 6/6 | 71.3 | 108.2 | 33 % |
| M | medium | 0.339 | 0.317 | 8/8 | 6/6 | 70.2 | 88.1 | 28 % |
| HD-M | medium HD | 0.257 | 0.251 | 8/8 | 6/6 | 71.6 | 76.2 | 21 % |
| L | large | 0.235 | 0.228 | 8/8 | 6/6 | 73.9 | 64.5 | 20 % |
| HD | HD | 0.193 | 0.188 | 8/8 | 6/6 | 70.3 | 54.8 | 16 % |

(The pass-6 doc lists HD-S at 0.384; pass 7 reran the pass-6 walks through its own final check, which reads 0.386.)

- **What the data shows:** in pass 7 all six sizes hold 8/8 robust and 6/6 held-out, so M and HD-M (and every other size) do hold 100 % of both. **Caveat from the pass-7 doc:** each size's final pick was chosen on the 6 held-out runs, so held-out is no longer an independent check for these picks. In pass 6 (21d7351) the held-out counts were S 6/6, HD-S 6/6, M 6/6, HD-M 5/6, L 4/6, HD 5/6, all 8/8 robust.
- **No size reaches its milestone-1 slow-walk bar** (best 80 %, HD-S); gains over pass 6 are +0.005 to +0.022 m/s.
- **Turns:** the pass 5 HD turn held 7/8 robust and 2/6 held-out (`retired/docs/sim/WALK_MODE_PASS5.md`). The "HD 4/6 held-out" figure is the **HD turn** with the pass-7 HD timing (8/8 robust, 4/6 held-out; `retired/docs/sim/WALK_MODE_PASS7.md` section 4), not the HD walk, which holds 6/6.
- **Bottleneck:** pass 7 does **not** say hardware is the bottleneck. It says timing is not what limits speed, the torque-aware layer still clips on 60–74 % of control steps at every size, and the big sizes realise only 55 % (HD), 64 % (L) and 76 % (HD-M) of their planned speed (tracking). Passes 5 and 6 likewise found the large sizes limited mostly by step-to-step tracking. Whether the remaining gap is the controller or the motors is not settled by the committed docs (E81).
- **Pass 7's stand window was too short.** The pass-7 walks of record pass the 1.5 s stand but collapse after stopping within a 3 s stand at M, HD-M, L and HD (and the HD turn falls in every run), so pass 7's pass counts used a too-short stand window. With a 3 s stand and the stabilizer off they hold S 19/19, HD-S 12/19, M 10/19, HD-M 2/19, L 0/19, HD 7/19 tuning runs (sim ESTIMATE). See `docs/sim/WALK_MODE_PASS8.md`.
- **Walk pass 8 (`docs/sim/WALK_MODE_PASS8.md`):** with the continuous stabilizer (variant A, Jade's call for Craig's review), the 3 s stand holds HD 19/19, L 17/19, HD-M 19/19, S 19/19, HD-S 17/19, M 19/19, at speeds within −0.006 to +0.014 m/s of the table above; the HD turn still fails (3/23 strict); the tracking gap is unchanged. The table above stays on the pass-7 numbers (1.5 s window) for history.

## 3. Ankles: 3-DOF

- **Spec (Craig, 2026-12-11):** each ankle is **3-DOF: plantarflexion, dorsiflexion and inversion-eversion**. It is no longer described as a single STS3250 servo.
- **Today's design, for comparison:** the drawn ankle has pitch (plantarflexion and dorsiflexion, with the 2.5:1 pitch stage of Craig's 6:31 AM PT pick A1, drawn beside the ankle, D9) and roll (`cad/ankle_joint.scad`, two STS3250 in direct drive), plus the swiveling subtalar roll re-clock of the full-articulation design (`docs/articulation/LEGS.md`). The parallel RSU ankle study (1:05 PM PT, `docs/mechanical/PARALLEL_ANKLE_RSU.md`) maps the three motions on paper: plantarflexion and dorsiflexion are pitch, inversion-eversion is roll.
- **Parallel RSU ankle study** (`docs/mechanical/PARALLEL_ANKLE_RSU.md`): the RSU chain was the target 3-DOF layout at 1:19 PM PT and became a hard requirement at 3:04 PM PT (status below). No DAMIAO bay fits the old 38–65 mm on-axis shank band at any size (E82 per-size table).
- **Locked ankle decisions (Craig confirmed 2026-12-11, 1:19 PM PT; `docs/DECISIONS.md`):**
  1. The RSU parallel linkage is the target 3-DOF ankle layout. The serial STS3250 ankle stays the design of record until a fitting motor exists.
  2. The knee-to-ankle distance is **not** lengthened.
  3. ±25° roll is a parallel-ankle-only target. The serial ankle keeps its −35°/+15° roll stops.
  4. "3-DOF" means plantarflexion, dorsiflexion and inversion-eversion on two axes (pitch and roll), with no ankle twist.
- **Status (Craig, 3:04 PM PT): the parallel DAMIAO layout is a HARD requirement, and the shank frame is reserved for the DAMIAO motors. The STS3250 is the interim placeholder on all six frames. The production motor is open until 2030-class parts arrive.** This supersedes the "target layout" status of decision 1 above; decisions 2–4 stand.
- **Per-size motors and layout (Craig, 3:55 PM PT; `docs/mechanical/PARALLEL_ANKLE_RSU.md` section 16):**
  - **All six sizes (Craig, 4:21 PM PT, pick B, option 1; supersedes the 3:55 PM PT split):** front-stacked DM-J6248P-2EC pair, both bays ahead of the shin, 4 mm cranks (pick C, option 1). It fits and meets the requirement at every size. The bays do not fit the old on-axis band (16.7–44.0 mm short) and stand 73.0–135.4 mm beyond the toes. A kneel pad over the front bays at M–HD (pick A, option 1) keeps kneeling on the shin a supported posture. Width over the cranks 78.5 mm: under the knee block at every size; at S after Craig approved 5:42 PM PT widening the S knee block by 5.3 mm (73.20 to 78.50 mm).
  - The serial STS3250 fails pitch torque and speed at S and HD-S (Craig's 3:37 PM PT check).
- **Open question (flag E79):** the shared rules file on the box (`/workspace/unit1_common_rules.md`) said "stock STS3250 ankle", while the walk specs use the AK45-10 at every leg joint. Which actuator drives the ankle is **unresolved**. Actuator selection is parked **for the fabricator**; the DOF spec itself is Craig's.
- **Mass and volume:** 3-DOF ankles add mass and volume that are **not yet budgeted** anywhere (later quantified for one candidate, the DAMIAO pairs of the RSU study: +2.19–2.29 kg or +5.70–5.81 kg per robot, ESTIMATE, E79 update; neither pair fits the shank, E82). Any added mass is re-checked against the 40.82 kg cap (B16).

## 4. Size lineup

| Code | Name | Scale |
| :--- | :--- | ---: |
| S | small | 1.00 |
| HD-S | HD small | 1.075 |
| M | medium | 1.15 |
| HD-M | medium HD | 1.225 |
| L | large | 1.30 |
| HD | HD | 1.30 (wall_k 1.5) |

Walk results per size: section 2.1.

## 5. Roadmap targets against the paper estimates

Craig's roadmap targets (2026-12-11; targets, not estimates) beside the paper ESTIMATES of `docs/articulation/CHEST_AND_ARMS.md` section 7.1 and `docs/articulation/POD_RELOCATION_STUDY.md`. "Full articulation" = stage 3 (S3): 40-servo hands, spine bend, spine rotation and the shoulder girdle.

| Craig's target | Year | Paper estimate | Gap |
| :--- | :--- | :--- | :--- |
| Walking | by 2030 | No dated estimate exists for reaching the walk target. Pass 6 walks are 0.188–0.384 m/s against the 1.2–1.4 m/s target (sim ESTIMATE) | not comparable yet |
| Full articulation, all sizes | by 2035 | S3 at every size: not reached by 2032 on the slow trend; HD-S about 2034 on the fast trend (7.1, screen basis) | the estimates stop at 2032 or are open-ended; 2035 is after every dated estimate |
| Small sizes fully articulated | by 2032 | S 2030–2031, M 2029–2032, HD-M 2029–2030 on the fast trend only (pod study, shell basis); HD-S 2032 on the fast trend with pod-out plus levers, but **about 2034 without pod-out** (7.1) | **HD-S:** Craig approved leaving HD-S unchanged with no relocation (12:09 PM PT), so its estimate is about 2034, **later than the 2032 small-size target** |
| L and HD fully articulated | possibly by 2027 | 2027–2028 with pod-out plus levers 2 and 3 (pod study, shell basis, k 0.94); 2029 on the 7.1 screen basis | in line with the earliest estimate (2027) |

Where a target is earlier than the estimate it is flagged (E80). All estimates assume actuator density keeps rising at the sourced trend rates; the larger actuators have been flat since 2016, so the fast-trend years are optimistic.

## 6. Daily parts sweep (standing process)

Every day, around 8 AM PT, a routine scans the web for newly released or announced parts in six categories:

1. Actuators and servos (RobStride RS00, MyActuator RMD-X4 V4.1, the Dynamixel-Q line, Silica Q-9, AK45-10 alternatives, harmonic drives, high-torque-density actuators under 1 kg)
2. Structural components (carbon fiber frames, 3D-printable joints, lightweight alloys)
3. Power systems (6S LiPo batteries, power distribution boards, DC-DC converters)
4. Sensors (IMUs, joint encoders, force/torque sensors, vision cameras)
5. Compute (edge AI boards, single-board computers, motor drivers such as DRV8871)
6. Hands and grippers (dexterous hands, parallel grippers, tendon-driven fingers)

It reports new releases, price drops, spec improvements and shipping-date changes since the previous day, compares them against this spec (6S battery, under 90 lb chassis, 1.2–1.4 m/s normal walk, stair climbing with 3-DOF ankles, walking by 2030, full articulation by 2035), flags anything that could move those timelines earlier, and organizes the result by category. Results are logged to /workspace/unit1_parts_watch/log.md (on the box, not in the repo) and reported to Craig in chat.

## 7. Open items from this update

| Flag | Item | Who |
| :--- | :--- | :--- |
| E78 | Sim and pinned test still use the old 0.61–0.81 m/s normal-walk target | walk sim job |
| E79 | Ankle actuator unresolved: "stock STS3250" in the rules file vs AK45-10 at every leg joint elsewhere (axis mapping and candidate masses added by the RSU study, 1:05 PM PT; E82–E85) | design pass; actuator pick for the fabricator |
| E80 | Roadmap targets vs estimates: HD-S about 2034 without pod-out, later than the 2032 small-size target | tracked; daily parts sweep |
| E81 | Walk-result claims compared with the pass-7 data (see `docs/OPEN_FLAGS.md`) | walk sim job, next pass |

## 8. Roadmap note: fall recovery before dynamic movement (Craig, 2026-12-11 4:06 PM PT)

The foundational fall-recovery / get-up skills (fall cushioning, roll-over supine to prone, self-rise) are specified in `docs/sim/FALL_RECOVERY.md` (walk pass 8; spec only, nothing trained). They are **prerequisites for any future sparring or dynamic-movement work** and are trained as foundational skills before any dynamic movement. Open torque shortfalls: `docs/OPEN_FLAGS.md` B24. The expanded get-up skill set (Craig 4:44 PM PT) is in `docs/sim/GETUP_SKILLS.md`; open items: `docs/OPEN_FLAGS.md` B26-B29.

**Get-up picks (Craig, 2026-12-11 5:50 PM PT, approved on the branch `getup-picks-2026-12-11`):** (1) **palm-heel weight-bearing is a hand requirement**, palm load target **34–59 N per palm** (the palm stage loads of `docs/sim/GETUP_SKILLS.md` at the sim masses); the wrist extension stop and palm structure ratings are for the fabricator; (2) **the kneel pad over the front motor bays is added at S and HD-S too**, so all six sizes have it (M through HD: 4:21 PM PT); (3) **HD-M, L and HD use assisted rises and the half-kneel route only**, with no hardware change, until the sim shows otherwise.

## 9. Actuator sizing calls (Craig, 2026-12-11 4:41 PM PT; `docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md`)

Craig approved all four picks of the literal-1.4 m/s actuator sizing report at 4:41 PM PT. Paper ESTIMATES; the drawn parts, the BOM rows and the sim are unchanged.

1. **Knee (pick 1a): the AK45-10 knee and the 1.2–1.4 m/s target both stay; the gap is the 2030 knee motor requirement.** Required at the knee joint (x1.2 margin, sleeve included; speed = peak joint speed x 1.25; power = the required power capability; RMS is an ESTIMATE). AK45-10 available: 7.0 N·m peak, 2.5 N·m rated, 14.5 rad/s no-load at 22.2 V, 25 W (peak x no-load / 4).

| Size | Knee required at 1.4 m/s: peak N·m / rad/s / W | RMS N·m (ESTIMATE) | Shortfall at 1.4 m/s | Knee required at 1.2 m/s: peak N·m / rad/s / W | Shortfall at 1.2 m/s |
| :--- | :--- | ---: | :--- | :--- | :--- |
| S | 11.8 / 23.2 / 69 | 5.9 | x2.70 | 8.9 / 21.9 / 49 | x1.91 |
| HD-S | 12.9 / 22.0 / 71 | 6.5 | x2.80 | 9.6 / 20.8 / 50 | x1.97 |
| M | 13.4 / 21.0 / 71 | 6.8 | x2.78 | 9.9 / 19.9 / 49 | x1.94 |
| HD-M | 15.1 / 20.1 / 76 | 7.8 | x2.99 | 11.1 / 19.1 / 53 | x2.08 |
| L | 15.1 / 19.3 / 73 | 7.8 | x2.87 | 10.9 / 18.4 / 50 | x1.98 |
| HD | 16.2 / 19.3 / 78 | 8.4 | x3.07 | 11.7 / 18.4 / 54 | x2.11 |

2. **Hips (pick 2, approved by Craig at 4:41 PM PT; interpretation approved by Craig at 5:00 PM PT):** the hip class of record moves to the AK45-10 class as a minimum class. It is still short at 1.4 m/s: hip pitch x1.36 (S), 1.47, 1.53, 1.78, 1.81, 1.95 (HD); hip roll x1.24, 1.40, 1.48, 1.71, 1.76, 1.88. So it is a floor for screening, not an answer. **Craig approved at 5:00 PM PT: the drawn hip motors (MX-64AT for hip pitch, XM540-W270-T for hip roll) are fine for both hips, and the AK45-10 class is a minimum standard for screening parts only, with no changes to the drawn hip motors.** The BOM rows are unchanged. The knock-on notes (+0.448 kg, the hip block redraw, the CAN bus) apply only if a fabricator later swaps the hip motors. **Hip pitch changed by Jade's delegated pick (Craig delegated 2026-12-11 9:59 PM PT; DECISIONS 9:59 PM PT, pick A): the hip pitch of record is the CubeMars AK45-10 at all six sizes** (the MX-64AT's 2.75 N·m graph maximum fails the 1.4 m/s fast-walk floor of 5.7–9.8 N·m at every size); hip roll stays the XM540-W270-T (short at 1.4 m/s, x1.09–1.28, recorded, not changed). +254 g per robot (ESTIMATE), -$428.00 per robot; the hip block redraw, CAN wiring and feeds are for the fabricator (docs/articulation/LEGS.md section 7).

| Size | Hip pitch required at 1.4 m/s: peak N·m / rad/s / W | Hip roll required at 1.4 m/s: peak N·m / rad/s / W |
| :--- | :--- | :--- |
| S | 9.0 / 15.4 / 35 | 8.7 / 3.7 / 8 |
| HD-S | 10.1 / 14.8 / 37 | 9.8 / 3.5 / 8 |
| M | 10.7 / 14.3 / 38 | 10.4 / 3.3 / 8 |
| HD-M | 12.4 / 13.8 / 43 | 12.0 / 3.1 / 9 |
| L | 12.7 / 13.4 / 42 | 12.3 / 3.0 / 9 |
| HD | 13.6 / 13.4 / 46 | 13.2 / 3.0 / 10 |

3. **Sizing rule (pick 3), for every actuator sizing and for the daily parts sweep:** size at a literal 1.2–1.4 m/s with the **linear bridge** between the human fast-walk (1.75 m/s) and run (3.50 m/s) data (the literal walk is a human-equivalent 2.07–2.76 m/s on Unit-1's legs), and use the **fast-walk-moment bound** (bridge entry u = 0) as the pass/fail floor when screening parts. A candidate that fails the floor fails; one that passes the floor but not the bridge is marginal (report section 6b).
4. **HD mass (pick 4a): the fully sized HD mass of 37.14 kg at 1.4 m/s is accepted**, 3.68 kg under the 40.82 kg cap (0.40 kg over the 90 % sizing guide, which is not a hard limit). The design-of-record mass is unchanged (HD complete design 16.46–19.29 kg, `docs/parts/MASS_GAPS.md`).

5. **Realistic torque budget picks (Craig, 2026-12-11 5:49 PM PT; `docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md`).** Paper ESTIMATES; the drawn parts, the BOM rows and the sim are unchanged. Craig approved all five picks:
   - **Sizing rule (picks 1 and 2):** for actuator sizing and the daily parts sweep, a joint's peak speed must be met **under load**, at 25 % of its peak torque (the swing torque), not at no-load; and the torque to accelerate the reflected rotor inertia is added straight onto the peak torque for screening.
   - **Revised 2030 knee motor requirement (E86),** at the motor output, 1.4 m/s (the AK45-10 knee stays): peak 12.7 / 13.8 / 14.2 / 15.8 / 15.8 / 16.8 N·m (S / HD-S / M / HD-M / L / HD, sizing torque plus rotor term); continuous rating 7.8 / 8.6 / 9.0 / 10.2 / 10.3 / 11.0 N·m; speed 23.2 / 22.0 / 21.0 / 20.1 / 19.3 / 19.3 rad/s under load at 3.2–4.2 N·m; power 69–78 W. The AK45-10 realistic shortfall is x2.29–2.47 peak (speed under load) and x3.10–4.40 continuous.
   - **Ankle pitch (pick 3): the J6248P RSU stays.** With realistic numbers it is short at 1.4 m/s (x1.30–1.37) and at 1.2 m/s (x1.17–1.20), set by the speed under load (E100). The gap is recorded as the **2030 ankle pitch requirement** at the joint, 1.4 m/s: speed 15.7 / 14.8 / 14.1 / 13.4 / 12.8 / 12.8 rad/s under load at 8.5 / 9.0 / 9.4 / 10.1 / 10.3 / 10.6 N·m; peak 34.1 / 36.1 / 37.6 / 40.5 / 41.2 / 42.5 N·m including the rotor term; power 115–132 W; continuous rating 14.7–18.6 N·m.
   - **Hands (picks 4 and 5):** the knife grip (42.8 N) is a short-duty squeeze (the 78 N squeeze holds at every size); the continuous grip is 19–34 N with the tendon losses (was 41–57 N). The tendon line stretches 5 mm or less at the 131 N continuous line tension, which needs line stiffness EA of 14.6–17.9 kN; the line material is for the fabricator.
