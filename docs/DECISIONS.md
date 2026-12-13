[... earlier output omitted: 2455 lines, 424032 characters dropped from the start ...]
   - the serial ankle keeps its drawn bolt pattern on a spacer adapter to the frame's ankle interface plane
   - the bays stay empty and reserved
   - capped 6S and CAN pairs are pre-routed to each bay (the J6248P uses an XT30(2+2) cable [m1])
   - the DAMIAO bay bolt circle is TBD for the fabricator
6. **Jade's calls for Craig's review:**
   - the bay is OD + 3 mm cradle wall all round
   - both lugs sit ahead of U, level with it
   - ground clearance is 5 mm with the skin on, over stance pitch −15° to +25°
   - the U keep-out is 15 s mm
   - "with margin" means ≤ 90 % of peak

Flags: OPEN_FLAGS E82 (per-size conflict table), E83 (J8006 24 V supply on 6S), E84. No other approved spec changed with this entry: the sizes, the mass cap, the AK45-10 knees, the knee range, 6S and the 3-DOF spec are unchanged.

## 2026-12-11, 4:06 PM PT — Foundational fall-recovery / get-up skills added to the walk pass 8 spec (Craig; spec logged by Jade)

Craig's brief of 4:06 PM PT adds a foundational fall-recovery / get-up skill set to the pass-8 spec, written in `docs/sim/FALL_RECOVERY.md` and linked from `docs/sim/WALK_MODE_PASS8.md` section 8. Spec and docs only: nothing was trained or tuned.

1. **Three reusable primitives:** fall cushioning (detection from the stabilizer's IMU-fused attitude and measured DCM; forward, backward and side contact postures; arm and leg compliance at impact), roll-over from supine to prone, and self-rise (knees → squat → stand). Chain: cushion → (roll-over if supine) → knees → squat → stand → hand-off to the 3 s stand check and the stabilizer.
2. **Ordering (Craig 4:06 PM PT):** these primitives are **prerequisites for any future sparring or dynamic-movement work** and are trained as foundational skills **before** any dynamic movement.
3. **Data hygiene:** practice falls, poses and seeds for training; held-out fall poses and seeds kept clean for one-shot validation, as in `sim/mujoco/eval_sets8.py`.
4. **Torque shortfall (hand-calculation ESTIMATE):** quasi-static squat-to-stand knee torque is over the AK45-10 peak (7.0 N·m) at every size except S at 90° knee flexion, and at all sizes at 120°; HD-M, L and HD need 1.4–1.9 × peak. Open in OPEN_FLAGS B24, with picks for Craig in the doc section 8.

Open items: OPEN_FLAGS B24. No approved spec changed with this entry.


## 2026-12-11, 4:35 PM PT — Hand design study: open questions and picks for Craig (Jade; for Craig's review)

Craig's brief of 3:57 PM PT: design the hands (grip strength, finger count, DOF per finger, actuator approach for fine motor control) for folding laundry, gripping a leash, holding a knife for cooking and, by 2040, hair-combing. Mass matters by the ankle logic. Compare tendon-driven and direct-drive fingers, with a target of human-comparable grip and sub-100 g fingers. Study: `docs/mechanical/HAND_DESIGN.md`, numbers from `bom/hands.py`. All paper ESTIMATES; nothing built or ordered.

Findings:
- **Configuration:** unchanged from the approved picks. Five digits, four motions per long finger and four in the thumb; 20 actuators per hand at HD-M, L and HD, and 13 at S, HD-S and M (coupled DIP, splay fan).
- **Approach (recommended):** tendon drive with the actuators in the chest pack. Swinging mass is 18–38 g per finger.
- **Grip, recommended:** 41–57 N per hand at the rated torque; 78 N as a short squeeze, capped by the stock 13 RW MCP pin. Today's hand makes 5.5–9.7 N.
- **Targets:** the robot-mass-scaled human grip is 100–123 N (men). The literal 538 N is 2.8–3.5 × the robot's weight and would need 1714 N on a pin that yields at about 500 N.
- **Direct drive:** adds 85–100 g per hand at the wrist (arm inertia +19–34 %, wrist payload 0 g at L and HD). Its MCP motor fits only at HD-M, L and HD.
- **What binds the tasks:** the wrist payload, the elbow push and the robot's floor grip (leash), not the fingers.

**Open questions, numbered picks (my recommendation in [brackets]):**

1. Grip-force target: (a) literal human 538 / 322 N; (b) robot-mass-scaled human 100–123 N continuous; (c) task-derived continuous (knife 42.8 N, leash hook to the 38–47 N release, pinch 2.5 N), with the mass-scaled grip as a short-squeeze goal. **[c]**
2. Finger actuator approach: (a) tendon, actuators in the chest pack, as today; (b) direct drive in the hand; (c) direct drive at the MCP at HD-M, L and HD only. **[a]**
3. MCP power flexor: (a) a stronger actuator class on each long finger's MCP (STS3215 class, +280 g and +249 cm³ in the chest pack per robot), torque-capped at 0.536 N·m; (b) STS3032 with the new geometry only; (c) today's hand. **[a]**
4. Finger force vs speed: (a) 3 mm spools with 4.0 s / 3.5 s mm MCP / PIP pulleys (about 2.4 × the force, about 0.4 × the speed); (b) keep the 5 mm spools. **[a]**
5. Leash: (a) hook grip with a torque-capped release at half the robot's slide load (38–47 N); (b) a pelvis-mounted leash point with a quick release; (c) hold with no release. **[a]**
6. Wrist payload: (a) extend the approved 1.5:1 wrist-flex stage to S, HD-S and M; (b) keep pick 6 as approved and cap hand loads at the payload (57–135 g). **[b]**, conservative.
7. Comb caps for 2040: (a) 5 N normal, 20 N/cm², 1.0 N along-hair pull, 4 N comb grip, 50 mm/s near the head, face excluded (all far under ISO/TS 15066 Table A.2); (b) other numbers. **[a]**
8. Knife scope for 2030: (a) soft foods with a light knife within the wrist payload; (b) a chef's-knife class (needs elbow and wrist upgrades first). **[a]**

**Jade's calls for Craig's review:**
- a new file, because `docs/mechanical/HANDS.md` is the firmware doc;
- "sub-100 g fingers" read as the mass that swings with the arm (the total with the chest actuators is given too);
- the model constants (μ 0.5, safety factor 2, the contact and hook levers, the release at 0.5 × the slide load, the pin at half its yield);
- the 3 mm spool and the 4.0 s / 3.5 s mm pulleys.

For the fabricator (HN1–HN7 in `docs/OPEN_FLAGS.md`): the power-flexor part pick, chest-pack brackets, the line rating and pulley prints, pad friction, leash release, current feedback and the 2040 comb force sensor.

No approved spec, servo, pick or joint stop changed with this entry.

## 2026-12-11, 4:21 PM PT — Parallel ankle picks A, B and C: Craig chose option 1 on each (Craig's approved picks)

**Craig, Dec 11, 2026, 4:21 PM PT, voice call:** he chose **option 1 on all three picks A, B and C** of `docs/mechanical/PARALLEL_ANKLE_RSU.md` section 18.

- **A approved: option 1, a kneel pad over the front-stacked motor bays at M, HD-M, L and HD,** so kneeling on the shin stays a supported posture.
  - Rejected:
    - A2: stop using kneel-on-shin as a supported posture, and use sit-on-a-seat only.
    - A3: move the upper bay lower and forward, at the cost of more toe overhang.
- **B approved: option 1, the DM-J6248P-2EC front stack at S and HD-S as well.** This replaces the conditional smaller-DAMIAO (DM-J8006-2EC V1.1) status of the 4:05 PM PT entry. All six frames now reserve the J6248P front stack.
  - Rejected:
    - B2: keep the J8006 and lengthen the S and HD-S knee-to-ankle distance, which breaks the no-lengthening pick.
    - B3: keep the J8006 with its axis vertical and a bell-crank, still 8.0 / 2.9 mm short.
- **C approved: option 1, 4 mm cranks instead of 6 mm,** to fix the width at M (+1.9 mm) and L (+0.6 mm).
  - Rejected: C2, accept the 1.9 / 0.6 mm over the knee block.
- **Follow-up, not done in this entry:** applying the 4 mm cranks and the S/HD-S status change in the generated data (`cad/rsu_shank_frame_data.scad`, `bom/rsu_shank_frame.py`, and the tables and flags that quote them). This entry only records the decisions: no geometry, CAD data or script changed.

`docs/mechanical/PARALLEL_ANKLE_RSU.md` section 18 marks A, B and C resolved. No other approved spec changed with this entry.


## 2026-12-11, 4:35 PM PT — Actuator sizing re-run at a literal 1.2 and 1.4 m/s; HD turn stays not passed (Craig's two approved picks; analysis by Jade)

Craig approved two picks at 4:06 PM PT. Paper study only: every number is an ESTIMATE; no part, locked decision, controller or sim parameter changed, and the walking sim was not re-run. Report: `docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md`; script `sim/actuator_sizing_literal.py` (`--check` is pinned in `test/sim/test_walk_speed_requirements.py`).

1. **Pick 1: re-run the actuator sizing at a literal 1.4 m/s (and 1.2 m/s).** The old tables sized the E43 speed (human 1.40 m/s scaled by the leg length, 0.71–0.81 m/s, Froude 0.22). The literal 1.4 m/s is Froude 0.65–0.84 and a human-equivalent 2.42–2.76 m/s, between the human fast walk and run; the gait is a linear bridge between those two entries (ESTIMATE; bracketed in report section 6b). Commits [a3bc9d0](https://github.com/Triforceninja420/Unit-1/commit/a3bc9d07a5114c50460d45ddba457bba824da317) (script, report, README rows) and [11cd3be](https://github.com/Triforceninja420/Unit-1/commit/11cd3be3418bb302d2c681e33053fb309e3a0e00) (sim README row, table 8, pinned tests); this entry, OPEN_FLAGS E86–E88 and the MASTER_SPEC and WALK_MODE_PASS8 notes are the third commit.
   - **Required, 1.4 m/s over the old walk (all sizes):** peak torque x1.40–1.61 (hip pitch), x1.40–1.61 (hip roll), x2.15–2.75 (knee), x1.19–1.34 (ankle pitch); power x1.70–1.97, x1.84–2.30, x2.83–3.80, x2.66–3.51.
   - **Shortfall at 1.4 m/s (the largest of peak-torque, speed and power factors):** AK45-10 knee x2.70 (S), 2.80, 2.78, 2.99, 2.87, 3.07 (HD); at 1.2 m/s x1.91–2.11. MX-64AT hip pitch x3.83–5.05; XM540-W270-T hip roll x1.09–1.28; the AK45-10 at the hip x1.36–1.95 (pitch) and x1.24–1.88 (roll). Serial STS3250 + 2.5:1 ankle pitch x12.5–14.4 (power), STS3250 roll x1.13–1.26 at HD-M, L and HD. Two-DM-J6248P RSU ankle pitch x0.99–1.00 (crank sized to the 1.4 m/s speed corner, no spare speed; x0.91–0.92 at 1.2 m/s), roll x0.10–0.14.
   - **Mass budget:** closing the requirement with the actuator classes of record converges at 29.02 kg (S) to 37.14 kg (HD) against 17.88–23.79 kg today, under the 40.82 kg cap by 11.80 to 3.68 kg; HD is 0.40 kg over the 90 % sizing guide. Design-of-record masses and the BOM are unchanged.
   - **Specs updated:** `docs/MASTER_SPEC.md` section 2 note, `docs/sim/WALK_MODE_PASS8.md` sections 6 and 7, OPEN_FLAGS B23(g) closed, new E86 (knee), E87 (hips), E88 (no human gait data between 1.75 and 3.50 m/s).
2. **Companion pick: the HD turn stays recorded as not passed until a turn fix lands.** Already recorded in [ec78a4e](https://github.com/Triforceninja420/Unit-1/commit/ec78a4e) (3 of 23 runs pass the strict 3 s rule; OPEN_FLAGS B23(a)); nothing re-done here.
3. **Picks for Craig from the report (conservative option taken for each, none applied):**
   1. The AK45-10 knee misses the target at every size. (a) Keep it and the target; record the gap as the 2030 actuator requirement **[recommended]**; (b) lower the small-size target; (c) have the daily parts scan screen against the knee row.
   2. The hips of record fall short. Move the hip class to the AK45-10 class in the spec, with the part pick for the fabricator? **[recommended: yes]**
   3. Gait basis: use the linear bridge for sizing and the fast-walk-moment bound as the pass/fail floor for part screening **[recommended: yes]**.
   4. HD mass 37.14 kg converged at 1.4 m/s: accept (under the cap by 3.68 kg) **[recommended]**, or hold HD to the 90 % guide.
4. **Jade's calls for Craig's review:** RMS torque is estimated as peak x sqrt(stance duty / 2) (peak / sqrt(2) at the hip pitch) and is reported beside, not inside, the shortfall factor; the MX-64AT and XM540 continuous torque stays the repo's 20 %-of-stall ESTIMATE.

For the fabricator: the per-joint required peak torque, no-load speed and power are report tables 2–4 and 8 (needed per-motor torque x speed for the ankle, 270–305 N·m·rad/s); no supplier, price or lead time is stated.

Flags: OPEN_FLAGS E86, E87, E88; B23(g) closed. No approved spec changed with this entry.

## 2026-12-11, 4:31 PM PT — FLOOR_EVAL10: fresh frozen one-shot floor set, committed before the in-gait stabilizer search

**Craig, Dec 11, 2026, 4:26 PM PT:** approved the in-gait stabilizer work, starting with a fresh frozen floor set (his standing rule: never tune on held-out runs; FLOOR_EVAL was spent by the pass-8 one-shot validation val8b).

- **Set:** FLOOR_EVAL10, 32 episodes per size, drawn by `sim/mujoco/eval_sets10.py` from seed 20261215 and saved to `sim/mujoco/results/floor_eval10.json` (6,321 bytes, **sha256 2167a28fa986d0f0badc72422f4073286882eda2024052e119e1ff44c63c509a**), commit 20554f8 (4:31 PM PT), pinned by `test/sim/test_eval_sets10.py`.
- **Contents:** level-floor friction mu 0.32–0.58 (4), uphill 0.3–1.4° (4), downhill (4), left-side-up tilt (3), right-side-up tilt (3, a direction no earlier set used), diagonal pitch + tilt (6), and diagonal + low friction (8). Every angle is ≥ 0.05° and every mu ≥ 0.01 away from the FLOOR_TUNE / FLOOR_EVAL levels; walk seeds 300–399 are disjoint from every earlier set (0–10, 100–199, 200–299).
- **Use:** committed before any tuning and **never run by any controller**. It is reserved for one one-shot validation, when Craig asks. FLOOR_EVAL9 (4:11 PM PT, standing-stability pass) stays reserved for that pass.
- **Jade's call for Craig's review:** the name FLOOR_EVAL10 (FLOOR_EVAL9 was already taken), 32 episodes, the 0.3–1.4° range (below the 2° levels where every size already fails), and pairing each floor with its own walk perturbation. Pass-8 variant B trained on ±2° random slopes, so these angles are in-distribution for B (unseen episodes); the variant-A walks of record never trained on slopes.

No approved spec, servo, pick or joint stop changed with this entry.


## 2026-12-11, 4:41 PM PT — Craig approved all four picks of the literal-1.4 m/s actuator sizing report (recorded by Jade)

Craig approved all four bracketed picks of `docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md` section 4 at 4:41 PM PT. Applied in commit [b52b2c8](https://github.com/Triforceninja420/Unit-1/commit/b52b2c8d0b2730e97a9744f45156cf4948a978ec) (MASTER_SPEC section 9, OPEN_FLAGS E86–E88, LEGS.md section 7, MASS_GAPS.md note); this entry and the report's approval note are the second commit. Paper ESTIMATES; no drawn part, BOM row, controller or sim parameter changed.

1. **Knee, pick 1a:** keep the AK45-10 knee and the 1.2–1.4 m/s target, and record the gap as the **2030 knee motor requirement**. Required at 1.4 m/s, peak N·m / rad/s / W: S 11.8 / 23.2 / 69, HD-S 12.9 / 22.0 / 71, M 13.4 / 21.0 / 71, HD-M 15.1 / 20.1 / 76, L 15.1 / 19.3 / 73, HD 16.2 / 19.3 / 78. Shortfall x2.70, 2.80, 2.78, 2.99, 2.87, 3.07 (x1.91–2.11 at 1.2 m/s). Written in MASTER_SPEC section 9 and OPEN_FLAGS E86.
2. **Hips, pick 2:** the hip class of record moves to the **AK45-10 class as a minimum class**, still x1.36–1.95 short at the hip pitch and x1.24–1.88 at the hip roll. Written in MASTER_SPEC section 9 and LEGS.md section 7; OPEN_FLAGS E87 updated. The drawn and BOM hip parts stay MX-64AT and XM540-W270-T, so no generated BOM or mass number changes. If the four hip actuators were physically swapped for AK45-10 the robot would gain 0.448 kg (ESTIMATE), the hip block (`cad/hip_block.scad`) is drawn for the Dynamixel pockets, and the AK45-10 is a 6S CAN drive while the hips are on the 12 V Dynamixel branch. No mass budget is broken by the class statement alone (HD complete design 19.29 kg high end, 21.53 kg under the 40.82 kg cap).
3. **Gait basis, pick 3:** size with the **linear bridge** between the human fast-walk (1.75 m/s) and run (3.50 m/s) data, and use the **fast-walk-moment bound** as the pass/fail floor for part screening. Documented as the sizing rule in MASTER_SPEC section 9 item 3, including for the daily parts sweep; OPEN_FLAGS E88 closed as a rule.
4. **HD mass, pick 4a:** the fully sized HD mass of **37.14 kg** at 1.4 m/s is accepted, 3.68 kg under the 40.82 kg cap (0.40 kg over the 90 % sizing guide, not a hard limit). Written in MASS_GAPS.md and MASTER_SPEC section 9. The design-of-record mass is unchanged (HD complete design 16.46–19.29 kg).

Flags: OPEN_FLAGS E86 (2030 knee motor requirement), E87 (hip class floor), E88 (sizing rule). No approved spec changed beyond these four calls.

## 2026-12-11, 4:23 PM PT — Stair test set up for all six sizes: geometry, harness, frozen split, practice-only baseline (Craig's brief; Jade)

Craig's brief of 4:23 PM PT (third priority): set up stair testing for S, HD-S, M, HD-M, L and HD in the MuJoCo sim. Doc: `docs/sim/STAIR_TEST.md`; script: `sim/mujoco/stair_test.py`; results: `sim/mujoco/results/stair_baseline_practice.json`. Every number is a sim ESTIMATE. No controller was changed or tuned; no uphill-slope or walking-speed work was started; `sim/mujoco/build_model.py` was not touched.

1. **Existing stair specs:** none had geometry. SIM_STEP5 ("stairs NOT RUN: no stair geometry"), OPEN_FLAGS A13 and tier_revalidation (stairs not counted), BODY_AUDIT and GAIT_GAP_PROPOSAL (analytic stair knee torque only), MASTER_SPEC (a named stair-climbing target) and the parallel RSU ankle entry (stairs met on paper).
2. **Geometry per size (Jade's call for Craig's review):** the 2021 IRC residential limits (R311.7.5.1 riser at most 7 3/4 in = 196.85 mm; R311.7.5.2 tread at least 10 in = 254 mm) scaled by H / 1740 mm: riser 50.8 / 54.6 / 58.4 / 62.2 / 66.1 / 66.1 mm and tread 88.2 / 93.4 / 98.4 / 103.6 / 108.8 / 108.8 mm at S / HD-S / M / HD-M / L / HD (tread = sole + 20 mm, because the scaled IRC tread is shorter than the sole at every size). Four risers up and four down, square nosing, 1.0 m wide. Riser over leg is 0.231 at every size (a person on a full-size stair: 0.213). Full-size stairs are not simulated: a 196.85 mm riser is 69 to 89 % of the leg (pick 1).
3. **Harness (Jade's call):** the flight is injected into the walk-mode model XML as world boxes (up, down, and a flat control with no flight); the pass-8 pick of record (`picks.walk.<size>.A`) runs unchanged through the pass-8 servo law, with the pass-8 planner's footsteps (ramp, one step per riser, closing step) and no terrain height. Alternating (step-over-step) gait, because the literal step-to gait falls on the plain floor (M, L, HD).
4. **Strict pass rule (pass-8 style):** no fall; every tread loaded by a foot with the whole sole on it, both feet together on the top / bottom landing; 3.0 s stand; end tilt at most 10 deg; stage clearance at least 20 mm.
5. **Frozen split:** 12 PRACTICE variants (rise 0.5 to 1.25 x, tread margin 10 to 40 mm, mu 0.5 to 1.0) and 12 HELDOUT variants (seeded draw, rise 0.4 to 1.5 x, margin 8 to 45 mm, mu 0.4 to 1.0), run up and down. HELDOUT is frozen by sha256 `98832c32a4bc08a51bca4b96048a6b49e95ca248ec9491d83e68375f5f95a263` (covers the variants, directions, geometry constants and the pass-rule source); it was NOT run and is not to be tuned on; the script refuses it without STAIR_HELDOUT_ONE_SHOT=1 and tests pin the constants.
6. **Baseline (practice only):** 0 of 144 flights strict at every size and direction (0 of 72 up, 0 of 72 down; no-fall 0 of 144; no foot beyond tread 2); the plain-floor control passes 6 of 6. Up: the swing lift (27.8 to 52.0 mm) is below the riser (50.8 to 66.1 mm); 71 of 72 flights strike a riser. Down: the feet lose support (end tilt under 10 deg in 71 of 72). Half-rise variants (25 to 33 mm) also fail 12 of 12.
7. **Picks for Craig (numbered, recommendation in brackets):**
   - **Pick 1, which stairs Unit-1 must climb:** 1) scaled stairs (riser 50.8 to 66.1 mm) for all six sizes; 2) full-size residential stairs (196.85 mm riser, 69 to 89 % of the leg; needs a leg redesign); 3) scaled now, full-size only if a bigger frame is ever added. [1]
   - **Pick 2, start a stair-capable controller next** (terrain-height foot targets, riser-clearing swing, tread-centred strides, stance on the tread; practice set only, then one held-out check): 1) yes, after the parallel-ankle model lands; 2) not yet, wait for slopes and walking speed. [1]
8. **For the fabricator:** a physical stair at the scaled riser and tread of item 2 for the first bench test. Nothing for Craig.

Flags: OPEN_FLAGS B25 (new), A13 (pointer added). No approved spec changed with this entry: the sizes, the mass cap, the AK45-10 knees, 6S, the pod, the joint stops and the 3-DOF ankle spec are unchanged.

Commits: [04c2711](https://github.com/Triforceninja420/Unit-1/commit/04c2711) (script, test, doc, results, docs README row) and [a24b6e6](https://github.com/Triforceninja420/Unit-1/commit/a24b6e6) (folder README rows, OPEN_FLAGS B25 and A13).
## 2026-12-11, 4:30 PM PT: hand design picks, Craig approved all eight (recorded by Jade)

Craig approved all eight bracketed picks of `docs/mechanical/HAND_DESIGN.md` section 11 at 4:30 PM PT: **1c, 2a, 3a, 4a, 5a, 6b, 7a, 8a**. The recommended hand design is now the hand baseline. Paper ESTIMATES; nothing built, measured or ordered.

1. **Grip-force target, 1c:** task-derived continuous targets (knife 42.8 N, leash hook to the 38–47 N release, pinch 2.5 N), with the robot-mass-scaled human grip (100–123 N, men) as a short-squeeze goal.
2. **Finger actuator approach, 2a:** tendon drive with the actuators in the chest pack, as today.
3. **MCP power flexor, 3a:** a stronger actuator class on each long finger's MCP (STS3215 class meets it; **the exact part stays for the fabricator**), torque-capped at 0.536 N·m. +280 g and +249 cm³ of servo body in the chest pack per robot.
4. **Spool and pulley, 4a:** 3 mm spools with the 4.0 s / 3.5 s mm MCP / PIP pulleys.
5. **Leash, 5a:** hook grip with a torque-capped release at half the robot's slide load (38–47 N).
6. **Wrist payload, 6b:** keep wrist pick 6 as approved (1.5:1 stage at HD-M, L and HD only) and cap hand loads at the payload.
7. **Comb caps for 2040, 7a:** the caps in HAND_DESIGN section 10 (5 N, 20 N/cm², 1.0 N pull, 4 N comb grip, 50 mm/s, face excluded).
8. **Knife scope for 2030, 8a:** soft foods (cucumber class) with a light knife within the wrist payload.

**Applied:**
- `docs/mechanical/HAND_DESIGN.md`: section 11 marks the eight picks decided; the recommendation is written as the baseline; a chest-pack budget paragraph is added.
- `bom/articulation.py`: `hands()` carries the 3 mm spool, the 4.0 s / 3.5 s mm pulleys and the larger-pulley mass (+5 g per hand, so the hand is 142–293 g and the wrist payload 57–135 g). The hand mass adds the power-flexor swap (+280 g) and the pulleys (+10 g) per robot. A chest-pack table for the baseline is generated into `docs/articulation/CHEST_AND_ARMS.md` and `docs/articulation/ARTICULATION_OVERVIEW.md`; `docs/articulation/HANDS_WRISTS.md` wrist table and `docs/articulation/articulation.json` regenerated; `docs/articulation/POD_RELOCATION_STUDY.md` regenerated (CoM drop shifts by 0.1 mm or less).
- `docs/parts/BOM.md` / `BOM.csv` (via `bom/build_bom.py`): two TBD rows, the MCP power flexors (part for the fabricator) and the baseline spools and pulleys. The 50 STS3032 row is left as the priced interim; totals unchanged.
- `docs/mechanical/HANDS.md`: a note that the firmware constants assume the V1 hardware (STS3032, 5 mm spool) and need recalibration (B19) for the baseline. Firmware unchanged.
- `docs/OPEN_FLAGS.md`: HN1, HN4, HN6, HN7 updated; HN8 added.

**Budgets.** Chest volume: **broken at every size.** As-built fill on the pick 1 re-check goes from 85 / 89 / 98 / 94 / 89 / 89 % to 124 / 141 / 140 / 128 / 118 / 118 % (S / HD-S / M / HD-M / L / HD), 305–472 cm³ over the space, with the +497 cm³ packed volume (2 × the 249 cm³ body). It is over 100 % even on body volume alone (103–119 %). Mass: not broken; complete high mass as built 16.59–20.84 kg, 19.98–24.23 kg under the 40.82 kg cap. The pick 1 build ranking is left as approved. HN8.

No approved spec changed beyond these eight picks.

## 2026-12-11, 4:28 PM PT — Get-up spec: Craig approved all five picks (Craig; logged by Jade)

Craig approved all five picks of `docs/sim/FALL_RECOVERY.md` section 8 at 4:28 PM PT, Dec 11 2026. Spec and docs only; nothing trained or tuned.

1. **Rise strategy: (a), the momentum rise from a half-kneeling lunge with arm support on the thighs.** Craig framed it as "M size and up". The doc's torque table shows HD-S at 7.2 N·m at 90° knee flexion, also over the AK45-10 peak of 7.0 N·m, so it is applied at every size except S; squat-to-stand stays an allowed path at S. **Extending it to HD-S is a Jade's call for Craig's review.**
2. **Impact limits:** ≤ 4 × body weight per contact and ≤ 8 × total, adopted as provisional sim limits.
3. **Ankle assumed: the parallel DAMIAO RSU ankle with the front-stacked DM-J6248P at all six sizes.** This changes the earlier recommendation (serial STS3250 + 2.5:1 stage). It follows Craig's 4:21 PM PT approvals: J6248P at S and HD-S too, a kneel pad over the front motor bays at M through HD, and 4 mm cranks. The STS3250 stays the interim placeholder actuator only. The kneeling phase of the rise loads the kneel pad over the motor bays. RSU torque per `docs/mechanical/PARALLEL_ANKLE_RSU.md`: about 40–57 N·m pitch and 27–39 N·m roll per size (brief); the doc's section 5 table gives worst-pose 39.4–55.2 N·m pitch and 34.3–44.1 N·m roll.
4. **Ordering confirmed:** no dynamic-movement or sparring training starts before the full recovery chain passes its one-shot validation.
5. **Padding:** checking the silicone thickness on the forearms, buttocks and hip sides for impact is a required step before sim contact tuning; the physical check is for the fabricator.

Open items: OPEN_FLAGS B24. No approved spec changed with this entry.

## 2026-12-11, 5:03 PM PT — Craig's calls on the voice call: HD-S rise, 1° uphill fix, 1.2–1.4 m/s walking work (Craig; logged by Jade)

1. **Craig approved extending the momentum rise to HD-S (Jade's call confirmed), approved 5:03 PM PT, size name confirmed 5:05 PM PT; resolved.** The momentum rise from a half-kneeling lunge with arm support on the thighs (get-up pick 1, approved 4:28 PM PT) covers **HD-S, M, HD-M, L and HD; only S is excluded**, and squat-to-stand stays an allowed path at S. Craig approved the bracketed "[Keep HD-S in]"; the size name was confirmed at 5:05 PM PT. Applied in `docs/sim/FALL_RECOVERY.md`, `docs/sim/WALK_MODE_PASS8.md` section 8 and OPEN_FLAGS B24 (f).
2. **GO on the 1° uphill fix**, which had been parked earlier today. Work is starting. The failure itself (OPEN_FLAGS B23 (b): uphill 1° fails at every size) stays open until the fix is shown.
3. **GO on the 1.2–1.4 m/s walking work**, which had been parked earlier today. Work is starting. OPEN_FLAGS B23 (i) records the GO; the tracking gap (B23 (e)) stays open.

No approved spec changed with this entry.

## 2026-12-11, about 5:30 PM PT — Parallel ankle in the sim: the DM-J6248P RSU ankle is a selectable model; the pass-8 picks do not stand on it (Craig 4:23 PM PT)

**Craig, Dec 11, 2026, 4:23 PM PT (added scope 4:26 PM PT):** model the approved front-stacked DM-J6248P RSU ankle in the MuJoCo sim, keep the serial model available, run a practice-only stand / walk / floor sanity check with the pass-8 picks unchanged, no retuning, no held-out sets.

- **Built:** `sim/mujoco/rsu_ankle.py` and `build_model.py --ankle rsu_j6248p` (`serial_sts3250` = the pass-8 ankle, default unchanged). Coupled J^-T motor limits (97 N m peak, 5.81 rad/s no-load per motor), +-25 deg stops, reflected rotor armature, motor mass on the shank (660 g each, manual V1.4; the product page says 628 g), 4 mm cranks (pick C). Worst-pose roll 27.1-39.2 N m against the serial 4.90; pitch 40.8-56.9 N m against 11.6. Doc `docs/sim/PARALLEL_ANKLE_SIM.md`; tests `test/sim/test_rsu_ankle.py`; results `sim/mujoco/results/parallel_ankle_sim.json`.
- **Result (MuJoCo ESTIMATES, practice sets only, 19 stand runs + 11 floors per size):** serial reproduces pass 8 (stand 19 / 17 / 19 / 19 / 17 / 19 at S / HD-S / M / HD-M / L / HD). The full RSU model stands 0 of 19 and passes 0 of 11 floors at every size. Attribution runs are in the doc. OPEN_FLAGS E85 updated, E89 (the picks do not carry over; an RSU tuning pass is needed) and E90 (dorsiflexion 29-30 deg against the +-25 deg stop) added.
- **Jade's calls for Craig's review:** keep the serial pitch servo mass on the shank (about 0.1 kg heavier than the net figure of PARALLEL_ANKLE_RSU.md section 6, the conservative side); diagonal armature at neutral only; the controller keeps the serial ratings in the model of record so nothing is retuned; U-joint at the sim's ankle point; kneel pad mass not included (not sized).
- **Not run (by instruction):** HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, any retuning, the 0.5 and 1 deg floor levels (they are FLOOR_EVAL levels; the practice neighbours were run instead).
- **Pick for Craig:** start an RSU-specific tuning pass on practice sets only? [yes]

No approved spec changed with this entry.


## 2026-12-11, 5:00 PM PT — Hip interpretation approved (Craig approved)

Craig approved the hip interpretation on the voice call at 5:00 PM PT. **Craig approved:** the drawn hip motors (MX-64AT for hip pitch, XM540-W270-T for hip roll) are fine for both hips. The AK45-10 class hip pick of 4:41 PM PT is a **minimum standard for screening parts only**, with no changes to the drawn hip motors.

- Recorded in `docs/MASTER_SPEC.md` section 9 item 2, `docs/articulation/LEGS.md` section 7 and `docs/OPEN_FLAGS.md` E87 (marked resolved).
- The fabricator notes stay as conditional: only if a fabricator later swaps the hips for AK45-10 would the robot gain +0.448 kg, the hip block (`cad/hip_block.scad`) need a redraw, and the drive move from the 12 V Dynamixel branch to the 6S CAN bus.
- No drawn part, BOM row, mass number, controller or sim parameter changed.

## 2026-12-11, 5:25 PM PT — In-gait stabilizer search: no in-gait gain kept at any size

**Craig, Dec 11, 2026, 4:26 PM PT** approved the in-gait stabilizer search (OPEN_FLAGS B23 h) on practice conditions only, after the frozen FLOOR_EVAL10 set (sha256 2167a28fa986d0f0badc72422f4073286882eda2024052e119e1ff44c63c509a, commit 20554f8, recorded in the 4:31 PM PT entry above).

- **What ran:** `stab_gait` 0.03 to 1.0 and a ramp variant, per size, on the 19 ROBUST + TUNE level walks and the 11 FLOOR_TUNE floors (N = 30 each), strict pass-8 rule. HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and FLOOR_EVAL10 were never run.
- **Result (sim ESTIMATE, serial ankle model):** no candidate met the keep rule at any size. `stab_gait` ≥ 0.15 drops S, M, L and HD level walks to 0/19 (HD-S 13/19 at 0.15; HD-M 19/19 at 0.15 and 10/19 at 0.3). Before (pass-8 pick, `stab_gait` 0), walks + floors: S 19/19 + 9/11, HD-S 17/19 + 5/11, M 19/19 + 5/11, HD-M 19/19 + 7/11, L 17/19 + 3/11, HD 19/19 + 8/11.
- **Jade's call for Craig's review:** keep every pass-8 variant-A pick unchanged (`stab_gait` = 0). HD-M at 0.075 ties on passes (+7 % mean speed) and is not adopted.
- **To re-check:** the same search on the RSU parallel-ankle model once its option lands in `sim/mujoco/build_model.py`. B23(h) updated; details in `docs/sim/STABILIZER_IN_GAIT.md` and `sim/mujoco/results/stabilizer_in_gait.json`.

No approved spec, pick or joint stop changed with this entry.

## 2026-12-11, about 5:30 PM PT — Stabilizer envelope: rise-mode transitions, slow CoM mode, practice tilt stress test (Craig 4:45 PM PT; logged by Jade)

Brief (voice, 4:45 PM PT): widen the walk-pass-8 continuous stabilizer so it holds balance through transitions between rise modes and, later, yoga-like holds. Add a slow centre-of-mass mode, stress-test on 0.5° and 1° tilt floors, and say what is feasible now and what needs the 2030 motor class. Write-up `docs/sim/STABILIZER_ENVELOPE.md`, code `sim/mujoco/stabilizer_envelope.py`, results `sim/mujoco/results/stabilizer_envelope.json`. Commits e8f2350 (script, JSON, sim and results README rows) and 10355e0 (doc, docs and root README rows, OPEN_FLAGS E91–E96). All numbers are sim or paper ESTIMATES.

**Data hygiene.** No held-out or frozen set was run or tuned on (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10). Practice-only tilt episodes were generated: 8 levels (tilt L / R, up, down at 0.5° and 1°) × 3 runs, seed 20261298, walk seeds 500–599, disjoint from every held-out seed range; the script checks this from the set definitions.

**Results (practice, 672 episodes).** The pass-8 picks pass 56/144 (S 16, HD-S 8, M 8, HD-M 11, L 2, HD 11 of 24). With ankle roll at 27 N·m (stall-only RSU approximation) they pass 74/144; lateral tilt 1° goes from 9/36 to 23/36, but HD-S falls from 8 to 2/24. Roll 27 + pitch 40.7 N·m: 61/144. `stab_gait` 0.3: 14/144; 0.1: 11/48. Uphill 1°: 0/72 in the four main variants. The full RSU model landed after these runs and does not stand with the pass-8 picks (E89), so the stall-only numbers are optimistic.

**Feasible now vs 2030 (paper, 1.3 reserve).**
- Feasible now: two-foot CoM sway, half-squat transitions, quadruped / bear with straight arms, a deep squat with the hands taking 40 %, and an arm-assisted chair rise at S, HD-S and M.
- Hip pitch limits the hands-free chair rise and deep squat (×1.02–1.91).
- Hip roll limits the leaned single-leg hold (×1.00–1.67 against the AK45-10 class; 0.68–1.14 against the drawn XM540).
- The knee limits the bent-knee single-leg hold (×1.44–2.39).
- The pistol squat and a quasi-static half-kneel rise are over even the 2030 class.
- Long holds are over rated torque even with the 2030 class.

**Jade's calls for Craig's review:**
1. Practice tilt episodes generated at the 0.5° / 1° levels with new seeds.
2. RSU approximated by stall torque only (S worst-pose values).
3. No tuning beyond two 1-run probes; the in-gait search stays JAD-96's.
4. Feasibility rule: 1.3 reserve on peak torque for transitions, rated torque for holds over 5 s, and the 2030 class taken as the MASTER_SPEC section 9 requirement.
5. The 25° RSU dorsiflexion cap is used for the poses (E90 open).
6. No test file this pass.
7. The doc landed one commit after its script, because doc + script + three README rows + JSON would have exceeded 4 hand-edited files. Each commit leaves no dangling reference.

**Update after writing.** Craig's 5:03 PM PT GO on the 1° uphill fix supersedes "parked" in doc section 7 item 9 and in E92. The uphill job should take E92 and E95 (short heel) as inputs.

**Picks for Craig (open):**
1. Rise style on current actuators: hands-assisted chair rise and deep squat as the default at every size, hands-free as the 2030 goal [recommended].
2. Yoga-like single-leg holds as a 2030-class goal, with only short leaned holds at S near-term [recommended].
3. A practice sim study of a longer heel contact before any drawing change [recommended].

No approved spec changed with this entry.


## 2026-12-11, 5:33 PM PT — Get-up skill set expanded: docs/sim/GETUP_SKILLS.md (skills 3-11, spec and paper estimates only)

**Craig approved expanding the get-up skill set, 4:44 PM PT 2026-12-11** (voice call): human-style get-up methods beyond the roll-over and the half-kneel momentum rise, each with the same fall-cushioning and balance-hold requirements as the recovery spec.

- **What landed:** commit 4c3ab52 (docs/sim/GETUP_SKILLS.md, sim/getup_skills.py, docs and sim README rows) and commit a98d8fa (test/sim/test_getup_skills.py, test and root README rows, OPEN_FLAGS B26-B29). Skills added: 3 chair or seated rise (hands-free 3a, arm push 3b), 4 quadruped rise, 5 prone push-up to all fours, 6 supine to side-sit, 7 side-lying to kneel, 8 two-knee kneel to half-kneel, 9 deep squat to stand, 10 long-sit or cross-leg floor sit to stand, 11 assisted rise with a fixed support. The doc has the stage sequences, entry and exit poses, a state graph from every fall end pose to STAND (prone, supine, side, seated on the floor, kneeling, the 135 degree crouch, and a chair), per-size quasi-static torque ESTIMATES for knee, hip, ankle (J6248P RSU ankle, pitch 40.7-56.7 N m and roll 27-39 N m worst pose), shoulder, elbow and wrist, feasible / marginal / infeasible per skill and size with fallback routes, and chair heights. Nothing is simulated, trained or bench-measured; no held-out set (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10) was read or used.
- **Same constraints as the recovery spec:** at most 4 x body weight per contact and 8 x in total, padded contacts only (cross-reference to the padding thickness check), a balance hold before each next stage, the J6248P RSU ankle, no sparring or dynamic training until the recovery chain passes one-shot validation, tuning on practice sets only.
- **Momentum rise coverage as applied in the doc:** HD-S, M, HD-M, L and HD (the HD-S extension is recorded in its own entry above, approved 5:03 PM PT); S has no momentum route. HD-S is marginal (7.2 N m needed at 90 degrees against the 7.0 N m AK45-10 peak, rise work need / available 0.67); its backups are the pike rise of skill 4 (knee 5.8 N m, r 0.83) and the assisted rise (5.0 N m, r 0.72). S rises by the pike rise of skill 4 (knee 4.8 N m, r 0.69).
- **Results in short (ESTIMATES, sim masses, drawn actuators):** the arm-push chair rise (3b) is feasible at S, HD-S and M and marginal at HD-M, L and HD (r 0.87-0.98); the assisted rise (11) is feasible at S to M and marginal at HD-M, L and HD; kneel to half-kneel (8) is feasible to marginal at all sizes. The floor rises 5, 6 and 7 are limited by the shoulder and the elbow (STS3250, 4.90 N m stall) at HD-S and up, and skill 4 and skill 10 are limited by the wrist servo (STS3032, 0.44 N m stall) at HD-M, L and HD, so those three sizes have no unassisted floor rise on today's parts. Skills 2, 4 (squat stage) and 9 pass above S only on a thin rise-work check.
- **Jade's calls for Craig's review:** numbering (1 roll-over, 2 half-kneel momentum rise, 3-11 as briefed); rating thresholds (feasible r at most 0.85, marginal at most 1.0, or over 1.0 on a rise stage that passes the rise-work check); body and arm model constants; chair height 1.3-1.8 x thigh length, recommended 1.6 x (176 / 189 / 202 / 216 / 229 / 229 mm at S / HD-S / M / HD-M / L / HD); balance holds 0.5 s at ground-supported nodes, 1.0 s before one-knee or one-foot stages, then the 3 s stand check; touchdown speed at most 0.5 m/s at planned contacts; forearm prop as the default side-sit posture; skill 10 routed through skill 4 or skill 7; skill 11 support at about the standing hip height, fixed and push-tested at 0.3 x body weight; a palm-heel push contact defined separately from the wrist payload cap; the pike rise added to skill 4 as the non-momentum stand at S and the HD-S backup.
- **Flags:** OPEN_FLAGS B26 (torque and work shortfalls of the new skills), B27 (palm weight-bearing is not supported by the current hand design: no load case, no wrist extension stop rating; wrist cap 39-51 N at stall and 13-17 N rated per hand against palm stage loads of 34-59 N), B28 (padding check does not cover the new contacts), B29 (foot and ankle geometry for the new poses, kneel pad at S and HD-S, cross-leg hip range).
- **Picks for Craig (my recommendation in brackets):** (1) palm weight-bearing for the hands: (a) make it a hand requirement [recommended], (b) forearm contact only, (c) accept the wrist servo as the limit. (2) Kneel pad at S and HD-S too: (a) add it [recommended], (b) leave them without. (3) Floor rises at HD-M, L and HD: (a) accept assisted rises and the half-kneel route only until the sim shows otherwise [recommended], (b) require a stronger elbow and shoulder there.
- **For the fabricator (not Craig):** the wrist extension stop and palm structure rating, the elbow extension stop rating, the physical padding thickness check for all contacts, the seat, step and rail test fixtures, bay-to-hand clearance in the bear stance. Follow-up for the walk sim job: new initial-pose scenarios on practice seeds only; cross-reference from FALL_RECOVERY.md once JAD-74's edit has landed.

No approved spec changed with this entry.

## 2026-12-11, 5:25 PM PT — L standing stability analysis and fix plan (Jade; sim ESTIMATES)

Craig's direction (4:11 PM PT): L's standing stability is the top remaining item, treated as a general problem, not a floor-only one. Write-up: `docs/sim/L_STANDING_ANALYSIS.md`.

**Data hygiene:** practice conditions only (ROBUST+TUNE, FLOOR_TUNE, practice slope seeds, practice pushes). No HOLD, FRESH, FLOOR_EVAL or eval_sets9 run was made.

**Jade's calls for Craig's review:**
- Fresh one-shot sets `sim/mujoco/eval_sets9.py` (FLOOR_EVAL9 and STAND_EVAL9), frozen before tuning in commit 9fa2ae9.
- Diagnosis: L's gap is mainly control tuning (a narrow fore-aft ridge), with ankle saturation at the stop as a contributing cause. Foot geometry is not the cause.
- Next pass: re-search L on a broad standing objective, with trunk lean in the search. The pass-8 A pick stays the walk of record until then.

**Needs Craig (design picks, conservative defaults):**
- Ankle torque target at L/HD: no new call now [recommended].
- Heel-side margin: control first [recommended]; heel extension and torso mass shift come after the re-tune.

No approved spec, servo, pick or joint stop changed with this entry.

## 2026-12-11, 5:45 PM PT — Realistic torque budget: makers' curves, efficiency, reflected inertia, thermal derating and tendon losses (Craig's request of 5:14 PM PT; analysis by Jade)

**Request.** Craig asked on the call at 5:14 PM PT to upgrade the Unit-1 torque math from ideal transmission efficiency to realistic numbers. **Produced:** `docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md`, `sim/torque_budget_realistic.py` and `test/sim/test_torque_budget_realistic.py`. The requirement side is the approved 1.4 m/s sizing, unchanged. The available side now uses the ROBOTIS performance graphs, the CubeMars AK45-10 load points, the DAMIAO rated point and the Feetech STS3215 spec, with the reflected rotor inertia, the 6S / 11.5 V / 6 V bus speeds, the RSU linkage efficiency, thermal derating (35 °C, silicone sleeve) and, for the hands, the capstan losses of the tendon line. Every number is labeled datasheet, calculated or estimate.

**Status changes (pass -> fail, flagged):** ankle pitch (2 x J6248P RSU) at every size, x0.99–1.00 -> x1.30–1.37 at 1.4 m/s and x0.91–0.92 -> x1.17–1.20 at 1.2 m/s, plus continuous x1.14–1.31 (E100); the hand continuous grip, 41–57 N -> 19–34 N against the 42.8 N knife need, with the 78 N squeeze still holding (E101); the hip roll XM540-W270-T at 1.2 m/s at M and HD-M (E102). **No fail -> pass.** The hips (already failing) get worse; the knee peak ratio improves to x2.29–2.47 while its continuous ratio worsens to x3.10–4.40; the ankle roll stays a large pass.

**Updated:** OPEN_FLAGS E86 (revised 2030 knee requirement: peak 12.7–16.8 N·m, continuous rating 7.8–11.0 N·m, 19.3–23.2 rad/s under load at 3.2–4.2 N·m, 69–78 W); new flags E100–E104. **Not edited (owned elsewhere):** MASTER_SPEC, HAND_DESIGN, PARALLEL_ANKLE_RSU and the running jobs' docs; the follow-up edits they need are listed in the report section 8.

**Picks for Craig (report section 6, none decided yet):** 1 speed under load as the sizing rule [yes]; 2 rotor torque added straight onto the peak [yes, for screening]; 3 ankle speed gap recorded as a 2030 ankle requirement [yes]; 4 knife grip as a short-duty squeeze [yes]; 5 a tendon stretch limit of 5 mm or less at continuous tension [yes]. Jade's calls for Craig's review: 25 % torque at peak speed, 35 °C ambient, x1.5 sleeve thermal resistance, 0.92 RSU linkage efficiency, the 12 V reading of the ROBOTIS graphs, the arm-pose wrap angles. No part, approved spec, controller or sim parameter changed.

## 2026-12-11, 5:35 PM PT — Chest packing picks for the hand baseline (HN8): packing levers, staggered layout by size, HD-S torso +11.6 mm; 3 mm spool = radius (Craig on the call, 5:35 PM PT; applied by Jade on branch `hand-packing-2026-12-11`, not merged)

**Craig approved (5:35 PM PT):**
- **Pick 1, YES, option 2:** tighter packing levers (hand servos 1.5 ×, structure and wiring 15 %) plus the staggered layout by size: S levers only; M levers plus four power flexors in the pelvis bay; HD-M, L and HD levers plus upper-arm STS3032 servos (2, 3 and 2 per arm); no forearm slots. This approves actuators leaving the chest (the reading of hand pick 2a).
- **Pick 2, option 1:** HD-S torso depth +11.6 mm, with the levers on.
- **Pick 3:** the 3 mm spool is a radius (6 mm diameter). **Craig approved (5:35 PM PT, confirmed 5:37 PM PT): 3 mm spool = radius, as the repo already has it.** (The 5:35 PM PT relay did not state this pick clearly and a first reading logged it as a Jade's call; Craig's 5:37 PM PT confirmation replaces that. The Jade's-call wording was never pushed.) No change to pick 4a.

**Applied (branch only; main untouched until Craig says go):** `bom/articulation.py` (levers `PACK_HAND_LEVER` 1.5 and `STRUCT_LEVER` 0.15, `STAGGER`, `stagger_layout()`, `upper_arm_slots()`, `hds_torso()`, HD-S `TORSO_D_OVERRIDE` 86.85 mm), `bom/mass_gaps.py` (HD-S torso depth and gap line), `bom/hands.py` (Table 7), HAND_DESIGN section 11 and section 14, OPEN_FLAGS HN8 resolved pending merge and new HN9-HN11, and the generators downstream of the HD-S mass (articulation docs and JSON, MASS_GAPS, elbow and ankle studies, walk-speed requirements, the 1.4 m/s sizing report, the realistic torque budget). Pins moved with the HD-S mass: walk-speed HD-S knee shortfall 2.80 -> 2.81, `sim/mujoco/walk_speed_2030.py` `REQ_1P4` HD-S hip pitch 10.1 / 14.8 / 37 -> 10.2 / 14.8 / 38 and knee 12.9 -> 13.0. The approved hand picks (1c, 2a, 3a, 4a, 5a, 6b, 7a, 8a) are unchanged. **No part, price or approved servo changed.**

**Result (screen, ESTIMATES; every compartment under 100 %):**

| Size | Chest, screen 2.0 × / 20 % | Chest, levers | Chest, staggered | Pelvis bay | Upper arm | Forearm |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 124.1 % | 99.5 % | 99.5 % | - | 76 % | 72 % |
| HD-S | 124.7 % (at 86.85 mm) | 100.0 % | 99.97 % | - | 66 % | 72 % |
| M | 140.0 % | 113.7 % | 93.8 % | 91 % of 257.8 cm³ | 42 % | 52 % |
| HD-M | 128.5 % | 101.4 % | 98.0 % | - | 75 % | 52 % |
| L | 117.9 % | 94.4 % | 90.2 % | - | 76 % | 39 % |
| HD | 117.9 % | 94.4 % | 91.6 % | - | 59 % | 45 % |

Arm compartments keep the screen's 2.0 ×; the forearm is unchanged (3 wrist and roll servos at 1.3 ×). The pick 1 build ranking is left as approved (run at the torso depth of the day, HD-S 75.25 mm).

**HD-S torso, mass and CoM (ESTIMATES):** 75.25 -> 86.85 mm; shell +17 g, skin +25 g = **+41.9 g** (29.3-54.4 g at ±30 %, the S method of `bom/torso_shell.py`). Complete high mass 16.607 -> 16.661 kg (+0.054 kg). CoM from the ankle (high mass): x 4.90 -> 4.11 mm in the torso job's symmetric-growth convention (0.79 mm further aft) or 4.93 mm with the pod fixed at the bay back wall (+0.04 mm); z 232.19 -> 232.42 mm (+0.23 mm).

**Other mass and CoM:** the upper-arm servos move mass, they add none (CoM 0.21 / 0.33 / 0.20 mm lower at HD-M / L / HD); M four flexors to the pelvis: CoM 1.17 mm lower, +6.2 g of sheath. Upper-arm effect per arm (Table 7 of HAND_DESIGN): shoulder inertia +0.67 / +1.06 / +0.60 % (+0.38e-3 / +0.63e-3 / +0.42e-3 kg·m²), 1.4 m/s shoulder swing peak 2.59 -> 2.62, 2.64 -> 2.69, 3.18 -> 3.21 N·m (46-56 % of the MX-64AT stall, ESTIMATE; the 1.4 m/s swing is the standing-sim swing x1.25 amplitude and x1.12 frequency, not simulated), arm angular momentum +1.7 / +3.0 / +1.7 %, nothing at the elbow, so the half-kneel push at the hand is unchanged.

**Jade's calls for Craig's review:**
- arm compartments kept at 2.0 × (the levers apply to the chest only);
- the HD-S depth applied is Craig's 11.6 mm (86.85 mm), not the pod rule's 87.5 mm (HN9);
- the M pelvis grip estimate (rated hand grip about 4-7 % lower, from an extra 90° of sheath wrap; the sheath split is unsourced);
- the CoM heights (chest centroid 0.3 of the torso height below the top, pelvis bay 0.6 of it below that);
- the build ranking is frozen at its approved depth (HN10).

**Flags:** HN8 resolved pending merge. **HN9** HD-S fills to 99.97 % with no margin and the pod stands 0.61 mm proud of the picked torso; 87.5 mm (+0.65 mm, +2.3 g) gives 99.3 % and a flush pod [recommended; Craig's number]. **HN10** the levers are unmeasured; +0.1 × on the hand packing adds 2.9-4.2 points (1.6 × puts S, HD-S and HD-M over 100 %); structure at 20 % adds 5 points; and re-running the build ranking at the levers would build spine bending at HD-S and HD-M and the key-pinch swaps at HD-S, which the chest cannot hold with the flexors. **HN11** M pelvis-bay layout and sheath path, upper-arm layout (L has 1.4 mm to spare; the elbow servo pocket is not subtracted from the upper-arm free length). Stale elsewhere (not edited): `bom/build_bom.py` `FRX_TORSO` and the skin kit for the HD-S torso (+42 g); the TORSO_SHELL HD-S 87.5 mm rule text.

**For the fabricator (never Craig):** the exact power-flexor part; the M pelvis-bay layout; the bench pack that checks the 1.5 × and 15 % levers (B71, E72); line bend ratio and fatigue (0.80 mm line on the 3 mm radius spool, 7.5 × its diameter); sheath friction per path.

## 2026-12-11, 6:08 PM PT — Craig approved 6:08 PM PT: HD-S torso 87.5 mm (pod flush) (HN9; applied by Jade on branch `hand-packing-2026-12-11`, not merged)

**Craig approved 6:08 PM PT: HD-S torso 87.5 mm (pod flush).** This replaces the +11.6 mm (86.85 mm) of the 5:35 PM PT pick 2. The pod rule of `docs/mechanical/TORSO_SHELL.md` (torso depth at least the pod depth) gives 87.5 mm, and the pod with the second series contactor is 87.46 mm deep, so the torso is 0.04 mm deeper than the pod: flush.

**Applied (branch only; main untouched until Craig says go):** `bom/articulation.py` (HD-S `TORSO_D_OVERRIDE` 87.5, `HDS_TORSO_EXTRA_MM` 12.25, the generated HD-S torso note), `bom/mass_gaps.py` (HD-S torso depth 87.5 and the HD-S gap line), `bom/build_bom.py` (HD-S shell +17.8 g in `FRX_TORSO`, HD-S skin 752 -> 778 g in `SK`; HD-S pro-rata total $10,738.19 -> $10,742.34), `docs/mechanical/TORSO_SHELL.md` (the mass-delta note now names the HD-S line), HAND_DESIGN section 11, OPEN_FLAGS HN9 resolved, tests, and the generated docs and JSON downstream of the HD-S mass. The approved hand picks are unchanged. No part, price or approved servo changed.

**Result (ESTIMATES):**
- HD-S torso depth 86.85 -> **87.5 mm** (+0.65 mm; +12.25 mm over 75.25 mm).
- Shell +17.8 g and skin +26.4 g = **+44.2 g** (30.9-57.5 g at ±30 %), against +41.9 g at 86.85 mm (+2.3 g).
- Complete high mass 16.661 -> **16.665 kg** (+0.003 kg; 16.607 kg before any deepening).
- CoM from the ankle (high mass): x 4.105 -> **4.061 mm** in the torso job's symmetric-growth convention (0.04 mm further aft) or 4.934 -> 4.936 mm with the pod fixed at the bay back wall; z 232.416 -> 232.429 mm (+0.01 mm).
- Chest fill, S / HD-S / M / HD-M / L / HD: 99.5 / **99.3** / 93.8 / 98.0 / 90.2 / 91.6 % (HD-S was 99.97 %). Pelvis bay (M) 91 %, upper arm 76 / 66 / 42 / 75 / 76 / 59 %, forearm 72 / 72 / 52 / 52 / 39 / 45 %, unchanged.
- Pins: the walk-speed HD-S knee pin (2.81) and `sim/mujoco/walk_speed_2030.py` `REQ_1P4` HD-S did not move.
- HN9 resolved. HN10 (unmeasured packing levers) stays open: the HD-S chest is still close to 100 %.
## 2026-12-11, 5:37 PM PT — Stabilizer envelope: Craig approved all three picks; heel-length study approved on practice floors (Craig; logged by Jade)

Craig approved the three picks of `docs/sim/STABILIZER_ENVELOPE.md` section 9 on the voice call at 5:37 PM PT, Dec 11 2026, each as recommended:
1. **Pick 1a.** Hands-assisted chair rise and deep squat-to-stand are the default at every size (arms take 25–40 % through straight-arm struts), with hands-free as a 2030 goal.
2. **Pick 2a.** Hands-free rises and yoga-style single-leg holds are 2030-motor goals. Only short (≤ 2–3 s) leaned-trunk single-leg holds at S are a near-term skill.
3. **Pick 3a.** Run the heel-length study (sole +0, +17 and +21 mm, +10 mm if cheap, at all six sizes) on PRACTICE floors only, before any drawing change. No held-out set (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10) is run. Serial-ankle model of record; the RSU caveat (OPEN_FLAGS E89) applies.
4. **E92 (uphill 1°) stays an open gap.** The uphill fix is a separate running job and is not touched here.

**Applied:** `docs/sim/STABILIZER_ENVELOPE.md` (section 9 marked approved, section 7 items 5, 7, 8 and 9, new section 13) and OPEN_FLAGS E92, E94 and E95. The work is on branch `envelope-picks-2026-12-11`, not on main; it is not merged without Craig's go.

**Jade's call for Craig's review:** while preparing the study the model showed that the flat rear contact of the sole is the heelmid box, 7.5 mm behind the ankle axis at HD. The 12–16 mm of the envelope doc was the raised heel-pad corner. The study therefore measures the +10 / +17 / +21 mm extension from the real contact. Both figures are recorded in the doc and in E95.

No approved spec changed with this entry.

## 2026-12-11, about 6:15 PM PT — Heel-length study result: a longer heel trades downhill and walks for uphill; no drawing change (Craig's pick 3a of 5:37 PM PT; logged by Jade)

Study `docs/sim/HEEL_STUDY.md`, code `sim/mujoco/heel_study.py`, results `sim/mujoco/results/heel_study.json`, on branch `envelope-picks-2026-12-11` (not main). PRACTICE episodes only (the 30 of the in-gait search: 19 level walks with a 3 s stand + 11 FLOOR_TUNE floors); HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and FLOOR_EVAL10 were not run. Serial ankle, pass-8 picks unchanged, RSU caveat E89. 720 episodes, about 41 CPU-minutes on 2 processes. All numbers are MuJoCo sim ESTIMATES.

**Results (sole extended rearward by +0 / +10 / +17 / +21 mm; the flat rear contact is 6.0–7.5 mm behind the axis at +0):**
- Total passes of 180: 147 / 135 / 147 / 145. The +0 control equals the in-gait search baseline exactly.
- Uphill practice floors of 18: 7 / 12 / 16 / 15 (1.5° uphill: 0 / 2 / 4 / 4 of 6).
- Downhill of 18: 13 / 10 / 7 / 6. Lateral tilt of 18: 10 / 11 / 11 / 13. Low friction of 12: 7 / 9 / 7 / 8.
- Level walks of 114: 110 / 93 / 106 / 103 (L 17 / 14 / 15 / 14 of 19, HD 19 / 17 / 17 / 15 of 19).
- Backward-push recovery was not measured (no practice push harness; STAND_EVAL9 is held out).

**Recommendation:** no sole drawing change yet. Keep +17 mm as the candidate and run a practice-only retune with the longer heel in the loop, with the RSU tuning pass (E89). The uphill job (E92, separate) can use the heel result as an input; E92 stays open and was not touched.

**Jade's calls for Craig's review:** the extension was applied from the measured flat contact, not from the 12–16 mm of the envelope doc; +10 mm was added because it was cheap; no retune, no push test, no RSU run.

**Picks for Craig (open):**
1. What next for the heel: (a) no drawing change, retune with +17 mm on practice floors [recommended]; (b) draw +17–21 mm now; (c) drop the heel lever.
2. Backward-push recovery: (a) build a practice-only push harness and run +0 and +17 [recommended]; (b) skip it.

**For the fabricator:** heel drawing, skin and clearance checks, and bench friction and push tests are not started.

No approved spec changed with this entry.

## 2026-12-11, 6:13 PM PT — Craig approved the heel-study picks: no heel drawing change yet, retune with +17 mm alongside the RSU ankle tuning, and a practice-only backward-push test

Both open picks of `docs/sim/HEEL_STUDY.md` (branch `envelope-picks-2026-12-11`, not main) were answered on the voice call at 6:13 PM PT:
1. **Pick 1a approved: no heel drawing change yet.** The longer heel (+17 mm candidate) is retuned on practice floors together with the RSU ankle tuning (OPEN_FLAGS E89). The RSU tuning job has been told to include the +17 mm heel variant, so this job does not run that retune. Heel drawing and parts stay with the fabricator and wait for the retune.
2. **Pick 2a approved: build a practice-only backward-push test on NEW seeds and run it at +0 and +17 mm at all six sizes (serial ankle model).** STAND_EVAL9 and every other held-out set stay unrun. The new seed list is frozen and its sha256 recorded before the first run. The set is `sim/mujoco/eval_sets_push.py`: 10 new runs (seeds 400-499, disjoint from every earlier set) x straight-back pushes of 0 (control), 0.10, 0.15 and 0.20 m/s, 0.1 s long, 0.8 s after the last landing = 40 episodes per size and heel length. Frozen in commit ef0d3f5 before any run. Seed-list sha256 69eaea244444c0468d3c6fffd29268b54a67dfb226869142979126f5803cf330, set sha256 17f68191f075d1109bce8beddd650e259388e4c2df1f0d766bb5e03d1dca4f4c.

E92 (1° uphill failure) stays open and is not touched by this job. The result of the push test is logged in a later entry. No approved spec changed with this entry.

## 2026-12-11, 6:40 PM PT — Backward-push test result: the +17 mm heel helps at 0.15 and 0.20 m/s pushes, not at 0.10 m/s, and costs level walks (Craig's pick 2a of 6:13 PM PT; logged by Jade)

Study `docs/sim/PUSH_STUDY.md`, code `sim/mujoco/push_study.py`, frozen set `sim/mujoco/eval_sets_push.py` (commit ef0d3f5, before the first run), results `sim/mujoco/results/push_study.json`, on branch `envelope-picks-2026-12-11` (not main). PRACTICE only: 10 new runs (seeds 400-499; seed-list sha256 69eaea244444c0468d3c6fffd29268b54a67dfb226869142979126f5803cf330, set sha256 17f68191f075d1109bce8beddd650e259388e4c2df1f0d766bb5e03d1dca4f4c) x straight-back pushes of 0 (control) / 0.10 / 0.15 / 0.20 m/s, 480 episodes, serial ankle, pass-8 picks unchanged. STAND_EVAL9 and every held-out set were not run. All numbers are MuJoCo sim ESTIMATES.

**Passes of 60 (six sizes x 10 runs), +0 → +17 mm:** control 49 → 44; 0.10 m/s 42 → 41; 0.15 m/s 17 → 29; 0.20 m/s 3 → 8. On the 36 runs that pass their control at both lengths: 30 → 33, 11 → 21, 2 → 7 of 36. By size, the pushes passed of 30 are S 15 → 18, HD-S 8 → 21, M 9 → 17, HD-M 14 → 7, L 8 → 5, HD 8 → 10. A 0.20 m/s backward push is still mostly a fall.

**Reading:** the longer heel moves the 0.15 m/s case (the E92 failure class), at the price of level walks (control 49 → 44, HD 10 → 5). Mixed by size: better at S, HD-S, M, HD; worse at HD-M and L. Small numbers (10 runs per cell, read as ±2); no retune; RSU not run (E89). Supports pick 1a: keep +17 mm in the retune inside the RSU tuning job, no drawing change.

**Jade's calls for Craig's review:** backward only, levels 0.10 / 0.15 / 0.20 m/s, a no-push control and a paired table added, +10 and +21 mm not run.

**Pick for Craig (open):** when to spend a held-out push check (STAND_EVAL9, one-shot): (a) after the retune has frozen its picks, on the retuned robot and the +0 baseline [recommended]; (b) now on the pass-8 picks (not recommended).

**For the fabricator:** unchanged; heel drawing and parts wait for the retune; bench-test backward push on a real foot at +0 and +17 mm.

No approved spec changed with this entry. E92 untouched.

## 2026-12-11, 5:50 PM PT — Uphill 1° diagnosis and fix 1: Craig approved the sequence (JAD-99; logged by Jade; branch uphill-diagnosis-2026-12-11, nothing on main)

**Craig approved at 5:50 PM PT, as a sequence:** (1) the slope-aware step plan first; (2) the ankle stop stays at ±25°; (3) change the walking posture; (4) fix 2, the parallel-ankle (RSU) tuning, is applied after fix 1; fix 3, the paper check on moving the ankle motors up or back on the shank, comes after fix 2. Fix 2 is folded into the separate RSU tuning job.

**Diagnosis (docs/sim/UPHILL_DIAGNOSIS.md, sim ESTIMATES, practice floors only).** The 1° uphill failure is a backward fall during the walk (median 3–11 of 14 landings), not a collapse after the stop. The DCM runs 26–33 mm behind its reference and the stance ankle sits on its dorsiflexion stop. The gait reference is not slope-aware; ankle torque, slip and heel length are ruled out. On the RSU model the +1.5 kg per shank is the main contributor (0 vs 11 of 72 with the serial shank mass).

**Fix 1 (docs/sim/UPHILL_FIX.md, sim/mujoco/uphill.py, an opt-in option, off by default).** The slope estimate drives trunk lean, CoM (hip) shift and step shortening, uphill only. Strict passes on the serial pass-8 model: tuning floors 5 → 54 of 72, never-searched check floors 1 → 54 of 72, level ROBUST + TUNE 110 → 110 of 114 (no change in any run). L stays 0 of 24. HD-M is knife-edge (lean 0.5: 1 of 12; lean 0.75: 12 of 12), and the result depends on the pre-walk start state. Assumption: the IMU's static bias is calibrated out on a level floor at bring-up (±0.25° left). No held-out set was run (HOLD, FRESH, FLOOR_EVAL*, FLOOR_EVAL10, stair held-out).

**Updated on the branch:** OPEN_FLAGS E90 (decided: keep ±25° and change the posture) and E92 (corrected failure description); new flags E107–E109. Nothing changed in main, MASTER_SPEC, the approved specs or any controller default. **Picks still open for Craig (UPHILL_FIX section 8):** per-size or shared lean [per-size for now]; keep the plan opt-in until the RSU retune and an L fix [yes]; the IMU bring-up calibration as a requirement [yes].


## 2026-12-11, 6:42 PM PT — Uphill fix 1 picks: Craig picked all three recommendations (JAD-99; logged by Jade; branch uphill-diagnosis-2026-12-11, nothing on main)

**Craig picked at 6:42 PM PT:**
1. **Per-size lean for now:** UP_PICK_BY_SIZE is the gain set used when the slope plan is enabled (lean 0.75 at S and HD-M, 0.5 elsewhere). Revisit after the parallel-ankle re-tune.
2. **The slope plan stays opt-in and off by default** until the parallel-ankle re-tune and an L fix are in. The controller defaults are unchanged (UP_DEFAULT is all zeros; the runner applies the plan only when a config passes opts).
3. **Startup level-floor IMU calibration becomes a hard requirement** (spec / bring-up requirement), residual ±0.25° (estimate). Recorded in docs/BENCH_PROCEDURES.md section 4. The physical calibration procedure and the bench ramp test stay under "For the fabricator".

**Flag renumbering:** the uphill flags added in the 5:50 PM PT entry as E107–E109 collided with E107 on branch rsu-ankle-tuning-2026-12-11 (AK45-10 knee saturation under the RSU shank). They are renumbered on this branch to **E108** (IMU calibration requirement), **E109** (plan knife-edge at HD-M, fails at L) and **E110** (toe stubs and real ramps not modelled). The earlier entry's "new flags E107–E109" now means E108–E110. DECISIONS is append-only, so that earlier line was not edited.

**Updated on the branch:** docs/OPEN_FLAGS.md (renumbered; E108 marked as the hard requirement), docs/BENCH_PROCEDURES.md (requirement appended), docs/sim/UPHILL_FIX.md section 8 (picks decided), comments in sim/mujoco/uphill.py, tests pinning picks 1 and 2. No approved spec, controller default or main-branch file changed. No held-out set was run.
## 2026-12-11, 5:42 PM PT — S knee block widened by 5.3 mm (73.20 to 78.50 mm) so the 78.5 mm crank width fits (Craig approved 5:42 PM PT; applied by Jade on branch `s-knee-block-2026-12-11`)

**Craig approved 5:42 PM PT: widen S knee block +5.3 mm.** The S knee block width (cheek A outer face to cheek B outer face) goes from 73.20 to 78.50 mm, all on the lateral side (drum 1 and cheek B move 5.3 mm lateral), so the 78.5 mm width over the 4 mm cranks of the J6248P front stack fits at S with 0.0 mm to spare. HD-S, M, HD-M, L and HD are unchanged (84.35 / 80.65 / 86.15 / 81.85 / 87.05 mm). Applied on branch `s-knee-block-2026-12-11` off main cec9048; not merged to main until Craig's explicit go.

**Changed:** `cad/ak45_knee_lib.scad` (ak_wide_s = 5.3 at S), `sim/joint_stops.py` (same offset), `sim/ak45_knee.py` (re-rendered S tube 0.758 -> 0.930 cm3, yoke 35.335 -> 36.985 cm3), and the generated blocks and records that follow from them (AK45_KNEE_BLOCK, JOINT_STOPS and joint_stops_S.json, SIM_MASS, MASS_GAPS, SYSTEMS_SPEC mass block, mass_com.json and the downstream generated docs). PARALLEL_ANKLE_RSU section 16 and 18, OPEN_FLAGS E82 and the MASTER_SPEC per-size ankle line now show the S width resolved.

**Mass (CAD render, ESTIMATE):** +3.36 g per S knee (yoke +2.06 g printed, tube +1.38 g steel), +6.71 g per S robot. S skin-on final() 12.23-14.23 -> 12.24-14.24 kg.

**Jade's calls for Craig's review:** the widening is on the lateral side only, so the medial reach, the knee-to-knee gap and the foot-to-foot gap are unchanged; the pinned test values that quote the S mass or shank CoM were updated to the new numbers.

## 2026-12-11, 6:50 PM PT — Hanging-forearm overlap with the lateral side of the knee block accepted for now; fabricator fit check (Craig picked option 1 at 6:50 PM PT; recorded by Jade on branch `s-knee-block-2026-12-11`)

**Craig picked option 1 at 6:50 PM PT:** accept the hanging-forearm overlap with the knee block lateral side for now, and have the fabricator check it on the built robot. Recorded only on branch `s-knee-block-2026-12-11`; not merged to main until Craig's explicit go.

**The overlap (layout geometry from `sim/joint_stops.py` plus the knee STL, ESTIMATE):** with the arm hanging, the forearm's outer face is inboard of the lateral face of the knee block at knee height.
- S, after the 5:42 PM PT widening (73.20 -> 78.50 mm): forearm overlap 8.30 mm at the knee tube end and 6.30 mm at the yoke cheeks. Before the widening it was 3.00 / 1.00 mm.
- S hanging hand still clears: 1.70 mm to the tube end (was 7.00) and 3.70 mm to the cheeks (was 9.00).
- Pre-existing at the other sizes, forearm overlap at the tube end: HD-S 6.46, M 5.71, HD-M 3.47, L 2.17, HD 1.98 mm.

**Recorded as:** OPEN_FLAGS E111 (next free E-number: E107–E108 are used on rsu-ankle-tuning-2026-12-11 and E108–E110 on uphill-diagnosis-2026-12-11). **For the fabricator:** BENCH_PROCEDURES B47 (fit check of the hanging arm against the knee block at all six sizes on the built robot, plus the 4 mm crank plate and the longer S knee tube).
## 2026-12-11, 5:58 PM PT — Walk speed picks 1–3 approved (Craig; logged by Jade on branch `speed-picks-2026-12-11`, not on main)

**Decision.** Craig approved all three picks of `docs/sim/WALK_SPEED_1P2_1P4.md` section 6 at 5:58 PM PT, as recommended:

1. **Gait above Fr ≈ 0.5:** a jog or grounded-run gait (brief flight or compliant bent-knee stance) is allowed above about Fr 0.5 on the leg-length scale (Fr = v² / (g × leg)). That covers 1.4 m/s at every size and 1.2 m/s at S–HD-M (Fr 0.47–0.62 at 1.2 m/s, 0.65–0.84 at 1.4 m/s; paper ESTIMATES from the sizing doc). The 1.2–1.4 m/s target itself is unchanged. OPEN_FLAGS E106 resolved.
2. **Speed controller:** a new speed controller is started against the hypothetical 2030-class actuator variant, on practice floors only. The pass-8 walker stays the controller of record for slow walking and standing. Jade picks the method (whole-body MPC or a learned policy), logged as Jade's call for Craig's review in the controller doc.
3. **2030 hip-roll requirement:** marked **under review from sim** (OPEN_FLAGS E105). Hip roll binds on the 2030 numbers at every size that walked (19–43 % of the steady window at its torque limit, sim ESTIMATE), and the paper figure (8.7–13.2 N·m) is below the drawn XM540-W270-T stall (10.27 N·m) at S and HD-S. The paper number stays in the sizing doc as the paper requirement until the speed controller gives a sim-based one.

**Where.** Recorded on branch `speed-picks-2026-12-11` only; main needs Craig's explicit go. Updated on the branch: OPEN_FLAGS B30 (g), E105 status, E106 resolved; WALK_SPEED_1P2_1P4.md section 6 approval note. No approved spec (sizes, mass cap, AK45-10, 6S, pod, joint stops, 3-DOF ankle, targets) changed. Held-out sets (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 / 10, eval_sets9, stair held-out, the frozen floor set) are not run or tuned on.

## 2026-12-11, 7:55 PM PT — S hip-yaw clearance: the full swept circle is not reachable; a flexed-hip gap is open (Craig's request 6:55 PM PT; branch `s-hipyaw-clearance-2026-12-11`, not merged)

**Request (written at main 889d471).** At size S the conservative full-swept-circle hip-yaw check was negative (-4.20 mm at main cec9048, swept radius 44.98 mm; -13.96 mm, radius 49.86 mm, since the 78.50 mm S knee block was merged, main 889d471) while the coupled check (both legs at the hard stop) passed at 7.81 mm. Find out whether the collision is reachable and fix it the cheapest correct way. All figures are ESTIMATES from the `sim/joint_stops.py` layout.

**Reachability: no.** The circle's farthest point is the block's lateral-front corner (21.8 deg off the lateral axis now, 24.3 deg before the widening). It meets the midline only after 158.2 deg of yaw (155.7 deg before the widening); the hard stops are at 50 deg (soft 45). Rotating the real footprint through the real range with both legs at the worst yaw leaves **7.81 mm at S**, the same before and after the widening (the widening is all lateral; medial reach 38.97 mm), against 0.5 mm bare and 3.0 mm skin. Other sizes, reachable gap (mm) / full-circle gap (mm): HD-S 13.79 / -17.72, M 20.48 / -5.00, HD-M 26.40 / -8.29, L 33.35 / +5.91, HD 32.80 / -4.06; all clear the skin rule (3.0 / 5.0 mm); the circle needs 158.2-160.6 deg of yaw at every size (155.7 deg at S before the widening).

**Fix (the check, not the design).** The circle number was an over-conservative bound, so the correct fix is to say so and pin the reachable check: new `sim/hip_yaw_clearance.py` (numpy only) recomputes both per size and the yaw the circle would need; new `docs/mechanical/HIP_YAW_CLEARANCE.md` (generated tables); new `test/mechanical/test_hip_yaw_clearance.py` (34 tests: matches the committed JSON, circle needs more than 150 deg, reachable gap above the skin rule at every size, S numbers pinned, doc block current); the two hip-yaw rows in the generated table of JOINT_STOPS.md are relabelled (no value changed, no JSON regenerated) and the sentence there that said hip yaw needs no coupled limit now says "with the hips at 0 deg" and points to the new document. No firmware, CAD, spec or sim parameter changed. The fix is valid with the widened S knee block, which is in main now (PR #1): only the unreachable circle radius changed (44.98 to 49.86 mm); every reachable number is identical before and after (checked by running the new module on both versions).

**Found while checking: a flexed-hip gap (OPEN_FLAGS E113).** The planar check assumes the knee is below the yaw axis. Yaw is the outermost hip axis, so with both hips flexed and both legs turned in equally the thighs touch at a small yaw. At S (thigh bar plus knee block, bare 0.5 mm / skin rule): 20.8 / 18.2 deg at 10 deg of flexion, 9.0 / 8.0 at 30, 6.8 / 6.2 at 45, 5.8 / 5.2 at 60, 5.5 / 5.0 at 75-90 deg; L 36.8 / 15.8 / 9.0 deg (bare) at 10 / 30 / 90 deg. Against the 45 deg soft limit. The same numbers hold for external yaw with the hips extended 10 / 20 / 30 deg. The thigh bar limits it at every size; pelvis, shank and feet are not modelled, so the true limits are smaller. `firmware/include/joint_limits.h` has no hip-yaw coupled limit, and I did not add one.

**Pick for Craig (open): hip-yaw coupled limit with the hips flexed.** (a) A per-leg toe-in table by the leg's own hip pitch, assuming the other leg is at the same flexion (S about 5 deg in deep flexion): simple, safe [recommended]; (b) a live pair check in the driver, more range, needs the pelvis and shank modelled first; (c) widen the hip spacing (geometry change, not made); (d) accept and rely on the bench check. Second pick: bare rule (0.5 mm) or skin rule (one skin thickness) for the limit [skin, as for hip adduction].

**Jade's calls for Craig's review:** the symmetric equal-flexion worst case is the limiting convention; the knee block is modelled as boxes (conservative at corners); the shank is a bar in the femur bar's lateral plane (ESTIMATE); hip roll held at 0; the skin column is used. **For the fabricator:** with a built S leg pair, flex both hips to 30 / 60 / 90 deg, turn both in until the thighs or knee blocks touch and record the yaw (compare with the table, soft limit 45 deg); repeat with the hips extended 10 / 20 / 30 deg and both legs turned out; check the shank and feet too.

No approved spec changed with this entry. Flag number E113 is the next free one (E107 and E112 are used on the unmerged ankle branch).

## 2026-12-11, 5:50 PM PT — Get-up picks approved: palm weight-bearing requirement, kneel pad at S and HD-S, assisted and half-kneel rises at HD-M, L and HD (branch getup-picks-2026-12-11)

**Craig approved 5:50 PM PT** all three picks of `docs/sim/GETUP_SKILLS.md` section 12, as recommended. Applied on the branch `getup-picks-2026-12-11`, off origin/main cec9048; **not on main** (main changes only with Craig's explicit go).

1. **Palm weight-bearing (pick 1a, B27):** palm-heel weight-bearing becomes a hand requirement. **Palm load target 34–59 N per palm**, the palm stage loads of the get-up skills at the sim masses (bear stance 34–48 N, knee push-up 42–59 N). The load goes through the wrist's extension stop and the palm structure, not the wrist servo. The wrist stop and palm structure ratings, and the palm pad overpressure rating, stay **for the fabricator**. Recorded in GETUP_SKILLS.md section 10, HAND_DESIGN.md section 11, MASTER_SPEC.md section 8 and OPEN_FLAGS B27.
2. **Kneel pad at S and HD-S (pick 2a):** the kneel pad over the front motor bays is added at S and HD-S too, so all six sizes have it (M through HD were approved at 4:21 PM PT). Pad geometry is for the fabricator. Recorded in GETUP_SKILLS.md, OPEN_FLAGS B29 and MASTER_SPEC.md.
3. **Floor rises at HD-M, L and HD (pick 3a, B26):** assisted rises (skill 11) and the half-kneel route only at those sizes, with no hardware change, until the sim shows otherwise. Recorded in GETUP_SKILLS.md, OPEN_FLAGS B26 and MASTER_SPEC.md.

Commit a5f1539 on the branch holds the four doc edits. Paper estimates only; nothing simulated, drawn or measured. No other approved spec changed.
## 2026-12-11, 5:45 PM PT — L standing: Craig's picks, trunk-lean fix approved, L re-tune on a branch (Craig's approved picks)

**Craig, Dec 11, 2026, 5:44 PM PT,** on the picks in `docs/sim/L_STANDING_ANALYSIS.md`:

1. **Approved:** run the full L re-tune pass, on branch `l-retune-2026-12-11` only. Nothing goes to main without Craig's go.
2. **No ankle torque call now.** The parallel DAMIAO ankle stays the locked requirement.
3. **Heel margin: fix it in control first.** The heel-length study runs in a separate job as the backup.

**Craig approved 5:45 PM PT: trunk lean 2.9°/m/s as the L fix; full re-tune refines it.**
- Setting of record on the branch: `sim/mujoco/results/l_retune_picks.json` (the pass-8 A pick with `lean_per_mps` 0 -> 2.9, nothing else changed).
- Practice screen, N = 209: 91 -> 117. Flat 17/19 both; FLOOR_TUNE 25 -> 52 of 99.
- The re-tune starts from this setting and may refine the lean within 1.5–4.5.
- Sim ESTIMATES, practice conditions only.

**Jade's call for Craig's review:**
- L's one-shot check uses eval_sets9: FLOOR_EVAL9 plus STAND_EVAL9 (commit 9fa2ae9, frozen before any tuning).
- FLOOR_EVAL10 is reserved for the general gait check.
- No one-shot set, HOLD, FRESH or FLOOR_EVAL* run is made without Craig's say-so.

No approved spec, servo, pick or joint stop changed with this entry.

## 2026-12-11, 5:31 PM PT — Stair picks approved: scaled stairs, and a stair controller after the RSU tuning (Craig approved; recorded by Jade)

**Craig approved both stair picks on the voice call at 5:31 PM PT, Dec 11 2026.** Recorded on branch `stair-picks-2026-12-11`; not merged to main without Craig's explicit go.

1. **Pick 1 = scaled stairs** (option 1): the 2021 IRC residential stair scaled by H / 1740, tread = sole + 20 mm, for all six sizes. Approved.
2. **Pick 2 = yes, stair controller after RSU tuning lands** (option 1): start the stair-capable controller after the parallel-ankle (RSU) tuning on branch `rsu-ankle-tuning-2026-12-11` lands. Approved. The controller is not started with this entry.
3. **Jade's calls confirmed by Craig at the same time:** the scaled IRC geometry, and the alternating gait with every tread loaded and both feet together on the landings.
4. **Finding:** pass-8 walk fails 0/144 practice stair runs because swing lift (27.8–52.0 mm) is below the riser height (50.8–66.1 mm) and the walker has no terrain height in its foot targets. Sim ESTIMATE, practice set only; the plain-floor control passes 6 of 6. The HELDOUT set (sha256 `98832c32a4bc08a51bca4b96048a6b49e95ca248ec9491d83e68375f5f95a263`) stays frozen and was not run.
5. **Docs:** `docs/sim/STAIR_TEST.md` sections 6 to 8 and OPEN_FLAGS B25 updated to match.
6. **For the fabricator:** unchanged from the 4:23 PM PT entry (a physical stair at the scaled riser and tread for the first bench test).

No approved spec changed with this entry beyond these two picks.

## 2026-12-11, about 5:55 PM PT — Realistic torque budget picks applied on branch torque-picks-2026-12-11 (Jade)

**Craig approved 5:49 PM PT** all five picks of `docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md` (section 6):

1. **Speed under load:** a joint's peak speed is met under load (at 25 % of its peak torque), not at no-load, for sizing and the daily parts scan.
2. **Rotor inertia:** the reflected-rotor torque is added straight onto the peak torque for screening.
3. **Ankle pitch:** keep the J6248P RSU and record the gap as a **2030 ankle pitch requirement**: 12.8–15.7 rad/s at 8.5–10.6 N·m (25 % of peak), 34–43 N·m peak including the rotor term.
4. **Knife grip:** the knife grip is a short-duty squeeze (the 78 N squeeze holds at every size); the continuous target stays at 19–34 N.
5. **Tendon stretch:** the hand spec gets a stretch limit of 5 mm or less at the 131 N continuous line tension, line stiffness EA 14.6–17.9 kN; the line material is for the fabricator.

Applied on the branch only (no main push without Craig's go): the report (picks marked approved, section 5a and table R9 for the 2030 ankle requirement, R6 with the knife-as-squeeze and EA columns), `sim/torque_budget_realistic.py` and the torque-budget test; OPEN_FLAGS E86 (revised knee requirement approved), E100, E101 and E103 resolved as decisions; the section 8 follow-up notes in MASTER_SPEC section 9 (item 5), PARALLEL_ANKLE_RSU section 5 and HAND_DESIGN sections 1, 5 and 12. No part, drawn design, BOM row, controller or sim parameter changed.
## 2026-12-11, 5:28 PM PT — Parallel ankle tuning: Craig approved both picks (voice call)

**Craig, Dec 11, 2026, 5:28 PM PT, voice call:** he approved both picks of the parallel-ankle sim entry (`docs/sim/PARALLEL_ANKLE_SIM.md`).

1. **Approved: an RSU-specific tuning pass on practice sets only** (OPEN_FLAGS E89). The reason: with today's pass-8 settings no size can stand on the parallel DM-J6248P ankle (0 of 19 at every size), mainly because of the +1.5 kg on each shank, ahead of the toes. Selection and scoring use ROBUST + TUNE and FLOOR_TUNE only; HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and FLOOR_EVAL10 are not run.
2. **Approved: keep the +-25 deg pitch stop and change the gait to stay inside it** (E90; step length, stance knee flexion, pelvis drop, trailing-heel and toe-off strategy). Rejected: extending the pitch stop past 25 deg.

The work is on branch `rsu-ankle-tuning-2026-12-11`, off main at this entry. It is not merged to main without Craig's explicit go. No approved spec changed with this entry.

## 2026-12-11, 6:15 PM PT — RSU ankle tuning pass: results (branch only)

Craig approved 5:44 PM PT: in-gait stabilizer searched inside the RSU tuning pass; serial picks stay at stab_gait 0.

**Craig, Dec 11, 2026, 5:50 PM PT (approved):** (a) keep +-25 deg and change the walking posture so stance keeps the ankle 3-5 deg inside the stop; (b) include the 1 deg uphill PRACTICE floors (PRACTICE_UP1, seeds 700-799, generator seed 20261219) in the RSU tuning score; (c) use the slope-aware step plan once the uphill job lands it.

Results (`docs/sim/RSU_ANKLE_TUNING.md`, `sim/mujoco/results/rsu_ankle_tuning.json`; MuJoCo ESTIMATES, practice sets only):

- Strict pass after tuning: 0/19 stand, 0/11 FLOOR_TUNE floors and 0/12 PRACTICE_UP1 at all six sizes (before: 0/19 and 0/11 at all sizes). Upright (no fall) stand runs: S 1, HD-S 0, M 0, HD-M 11, L 0, HD 7 of 19. Upright uphill runs: HD-M 12, HD 4, others 0 of 12.
- stab_gait 0 / 0.03 / 0.075, upright of 19: HD-M 11 / 4 / 1, HD 7 / 1 / 3, S 1 / 1 / 0, HD-S, M and L 0 at every gain. Strict 0 everywhere. stab_gait stays 0.
- Peak dorsiflexion: upright runs 25.0-25.7 deg (at the stop). Item (a) was not reached: no candidate stayed upright at 22 deg or less.
- **Craig, 6:13 PM PT (added scope):** a +17 mm longer-heel variant next to the current heel, practice floors only, sole drawing unchanged. Result, floors strict / upright of 11, current heel -> +17 mm best: S 0/0 -> 0/1, HD-S 0/0 -> 0/0, M 0/0 -> 0/0, HD-M 0/4 -> 0/7, L 0/0 -> 0/1, HD 0/3 -> 0/7. The CoM-back control on the current heel gives HD 0/6, HD-M 0/6, S 0/2, L 0/0, so most of that gain is the CoM shift. Neither heel passes a floor.
- Item (c) not integrated yet; it waits until the RSU robot walks on flat floor.
- Jade's calls for Craig's review: the round-2 picks stay the RSU picks of record (the round-3 posture picks fell more); the optional stab_gait variants were not run; the new flag is E107.
- New flag E107 (AK45-10 knee saturates under the RSU shank mass; gait-only levers do not fix it).
- Picks for Craig: a deeper RSU controller re-tune including the torque layer, admittance and knee load [yes]; keep the serial ankle as the sim of record until the RSU robot walks [yes].

Not merged to main without Craig's explicit go. No approved spec changed with this entry.

## 2026-12-11, 6:30 PM PT — RSU ankle: Craig answered both picks (deeper re-tune; serial stays sim of record)

**Craig, Dec 11, 2026, 6:30 PM PT:** he answered both picks of `docs/sim/RSU_ANKLE_TUNING.md` as recommended.

1. **YES: run the deeper RSU controller re-tune, including the torque layer, admittance and knee load** (OPEN_FLAGS E107, AK45-10 knee saturation under the RSU shank mass). Practice and tuning sets only (ROBUST + TUNE, FLOOR_TUNE, PRACTICE_UP1). HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9 and the stair held-out set are not run. The posture-round scoring bug (a run that fell could pass the 22 deg dorsiflexion check) is fixed before that scoring is used again. Max 2 worker processes.
2. **Keep the serial STS3250 ankle as the sim of record until the RSU robot walks.** Serial picks and serial results stay the reference for every other sim job. The RSU model is a study model on this branch.

The work stays on branch `rsu-ankle-tuning-2026-12-11`: not pushed to main, not merged, no PR, without Craig's explicit go. Compute estimate for the re-tune (ESTIMATE): about 35-45 min wall at 2 worker processes, with the box loaded (load average about 11-13 on 8 cores). No approved spec changed with this entry.

## 2026-12-11, 6:55 PM PT — RSU controller re-tune (round 4): results (branch only)

Per Craig's 6:30 PM PT picks: a deeper RSU re-tune (torque layer, admittance, knee load), with the serial STS3250 ankle as sim of record. Practice and tuning sets only. MuJoCo sim ESTIMATES. Details: `docs/sim/RSU_ANKLE_TUNING.md` section 11, data `sim/mujoco/results/rsu_ankle_tuning.json` (`retune`, `record4`).

- Strict / upright, before -> after. Stand /19: S 0/1 -> 0/0, HD-S 0/0 -> 0/0, M 0/0 -> 0/0, HD-M 0/11 -> 0/15, L 0/0 -> 0/3, HD 0/7 -> 0/19. Floors /11: S 0/0 -> 0/2, HD-S 0/0 -> 0/0, M 0/0 -> 0/1, HD-M 0/4 -> 0/6, L 0/0 -> 0/2, HD 0/3 -> 0/7. Uphill /12: S 0/0 -> 0/12, HD-S 0/0 -> 0/0, M 0/0 -> 0/7, HD-M 0/12 -> 0/0, L 0/0 -> 0/0, HD 0/4 -> 0/7.
- Knee saturation on stand runs (longest continuous, s): S 0.093 -> 0.045, HD-S 0.032 -> 0.015, M 0.024 -> 0.017, HD-M 0.063 -> 0.053, L 0.231 -> 0.298, HD 0.102 -> 0.074. L is not fixed by controller knobs (E107).
- Finding (E108): strict cannot pass on the RSU model. The clearance probe measures the serial stage geoms, which the RSU model does not have, so clearance is None in every RSU run. The earlier statement that upright runs "fail on clearance" is corrected in the doc. The upright runs also move at 0.00-0.09 m/s against 0.18-0.38 m/s planned: the RSU robot stays up but does not walk.
- Posture-round scoring bug fixed: a candidate whose runs all fell no longer passes the 22 deg dorsiflexion check, and round 4 counts the 22 deg check only on upright runs. Upright stance still sits at the 25 deg stop (25.1-25.8 deg).
- Jade's calls for Craig's review: the round-4 pick is the RSU pick of record at S, HD-S, M, L and HD. HD-M keeps its round-2 pick, because round 4 loses all 12 uphill runs there. No new clearance geometry was invented.
- Compute: round 4 took 13.6 min wall at 2 worker processes (estimate given before the run: 35-45 min); the box load was about 8-12 on 8 cores.
- New picks for Craig: [yes] check RSU leg clearance as the motor bay, crank and rod envelope against the other leg, with the 20 mm margin (E108); [yes] add a walking-speed floor (at least 50 % of the planned speed) to the RSU pass rule. For the fabricator: a higher-torque knee option or less shank mass at L.

The serial ankle stays sim of record. Not merged to main, no PR, without Craig's explicit go. No approved spec changed with this entry.

## 2026-12-11, 6:56 PM PT — RSU ankle: Craig picked all three (clearance check, walking-speed rule, hold STAND_EVAL9)

**Craig, Dec 11, 2026, 6:56 PM PT:** he answered the three picks of `docs/sim/RSU_ANKLE_TUNING.md` section 11 (OPEN_FLAGS E108 on this branch, renumbered below).

1. **RSU leg clearance check = the minimum distance from the RSU motor bays, cranks and rods to the other leg, with the same 20 mm margin as the serial stage.** It replaces the serial stage-geometry probe, which the RSU model cannot use.
2. **The RSU pass rule adds a minimum walking speed: at least 50 % of the planned speed**, so standing still does not pass.
3. **Hold the one-shot held-out push check (STAND_EVAL9) until the RSU ankle can pass.** It is not run, and no other held-out set is run either (HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9, the stair held-out set).

Work stays on branch `rsu-ankle-tuning-2026-12-11`; not pushed to main, not merged, no PR, without Craig's explicit go. The serial STS3250 ankle stays the sim of record. No approved spec changed with this entry.

## 2026-12-11, 7:20 PM PT — RSU clearance check and walking-speed rule: implemented and re-scored (branch only)

Per Craig's 6:56 PM PT picks (entry above). Details: `docs/sim/RSU_ANKLE_TUNING.md` section 12; code `sim/mujoco/rsu_ankle.py` (`clearance_shapes`, `strict_rsu`), `sim/mujoco/rsu_tune.py --rescore`; tests `test/sim/test_rsu_ankle.py`; data `sim/mujoco/results/rsu_ankle_tuning.json` (`rescore`). MuJoCo sim ESTIMATES, practice sets only; no new tuning; STAND_EVAL9 and every held-out set not run.

- **Flag renumbering:** the flag added in the 6:55 PM PT entry as E108 (RSU model has no clearance geometry) collided with E108-E110 on branch uphill-diagnosis-2026-12-11 and E111 on s-knee-block-2026-12-11. It is renumbered on this branch to **E112**, and rewritten: the clearance is now measured. The 6:55 PM PT entry above is append-only and still says E108; read it as E112.
- **Rule:** RSU strict = no fall, end tilt 10 deg or less, RSU leg clearance 20 mm or more (motor cradles, cranks and rods against the other leg), walked speed at least 50 % of planned. The serial rule is unchanged.
- **Strict / upright under the new rule, pick of record:** stand /19: S 0/0, HD-S 0/0, M 0/0, HD-M 0/9, L 0/2, HD 0/18. Floors /11: S 0/2, HD-S 0/0, M 0/1, HD-M 0/6, L 0/1, HD 0/7. Uphill /12: S 0/12, HD-S 0/0, M 0/4, HD-M 0/11, L 0/0, HD 0/11. The upright counts moved by 0 to 2 runs from the 6:55 PM PT entry because the converted models were regenerated (0.1 g of total mass) and the walks are sensitive.
- **Why strict stays 0:** no upright run reaches 20 mm clearance (worst 35-78 mm inside the other leg's envelope; the legs swing together), and the best upright run walks at 37 % of the planned speed (HD-M). The standing envelope gap at neutral is S 8.3, HD-S 14.3, M 21.1, HD-M 27.5, L 34.0, HD 34.0 mm, so S and HD-S are under 20 mm before any step.
- **Jade's calls for Craig's review:** the envelope is conservative (rod diameters and plate corners rounded up), so a small shortfall may be CAD margin; the cranks and rods follow the ankle pose; the 20 mm margin and 50 % speed are exactly Craig's numbers.
- **Picks for Craig:** a stance-width lever in the RSU re-tune (practice sets) [yes]; keep the 20 mm margin at every size [yes]. **For the fabricator:** S and HD-S leg spacing against the RSU bays in CAD.

The serial ankle stays sim of record. Not merged to main, no PR, without Craig's explicit go. No approved spec changed with this entry.

## 2026-12-11, 7:20 PM PT — Kneel pad option 1: the whole front stack up the shank, tested in sim (Craig's pick; analysis by Jade)

**Decided (Craig):** 5:50 PM PT kneel pad at S and HD-S; 6:14 PM PT raise the lower bay and give the controller the real torque caps (hip pitch 2.75 N·m, hip roll 8.33 N·m) with a practice-only re-tune; 7:20 PM PT kneel pad option 1: move the whole front ankle stack (both bays) up the shank by about 40 mm and test it in sim.

**Result (sim ESTIMATES, practice sets only, no held-out set run; docs/sim/SIM_FIDELITY_UPGRADES.md section 2c):** +40 mm does not clear the pads. Pad-on walks pass 8/180 (51/180 pad-off with the real caps and the wide re-tune), a pad touches the floor in 172 of 180 runs, and at S and HD-S the lower bay hits the thigh above 42° and 38° of knee flexion. The raise that clears both pads by 5 mm is S 94, HD-S 94, M 132, HD-M 64, L 56, HD 56 mm (Jade's call; HD-S taken from S and L from HD, which have no walk that holds up). At those amounts pad-on walks pass 49/180, no walk that held up touches the floor with a pad except one HD-S run, the linkage reaches 121 of 121 poses, keep-outs K1-K4 hold at 0-135° of knee flexion, the CoM rises 10-28 mm and the rods are 129-277 mm long, but the upper bay ends 113-193 mm above the knee axis. The knee-to-ankle length is unchanged. The sim walks also put the 76.5 mm wide stacks 23-59 mm into the other leg (shank spacing 45-56 mm), with or without the raise.

**Picks for Craig (open):** (1) how to get the stack off the floor: per-size raise, +40 mm as picked, or keep the stack and cap the swing knee flexion, with the raise at HD-M, L and HD as fallback [the cap]; (2) step width against stack width [make the walker keep the shank spacing above about 80 mm]; (3) a higher-torque hip pitch actuator at HD-S, L and HD [yes]; (4) more search at those sizes [wait for 3].

**For the fabricator:** measure the stack and pad clearance at 90-120° of knee flexion with the foot lifted, the bay-to-thigh gap at the raise used, the rod lengths and buckling, and the bay moment about the knee. No ordering questions for Craig.

No approved spec changed with this entry. No OPEN_FLAGS entry added. Branch front-stack-raise-2026-12-11 (not merged).

## 2026-12-11, 7:55 PM PT — Craig's 7:55 PM picks: stack as drawn at S, HD-S and M, raise HD-M 64 / L 56 / HD 56 mm, swing-knee cap, shank spacing above 80 mm (Craig's picks; analysis by Jade)

**Decided (Craig), 7:55 PM PT:** (1) kneel pad, Jade's option 3: keep the stack as drawn at S, HD-S and M; raise only HD-M 64, L 56 and HD 56 mm; cap the swing knee flexion; re-tune on practice sets only; re-check the pad clearance (5 mm in swing) at every size. (2) Stack width, Jade's option 1: make the walker keep the shank-axis spacing above about 80 mm (76.5 mm stacks plus margin) and re-tune. (3) Add a bay-to-other-leg clearance check to the eval so leg overlap is caught.

**Result (sim ESTIMATES, practice sets only, no held-out set run; real torque caps 2.75 / 8.33 N·m; docs/sim/SIM_FIDELITY_UPGRADES.md section 2d):** no gait found, 0/180 passes pad-on against the 51/180 pad-off baseline. The eval now checks the bay-to-other-leg distance and the shank-axis spacing (sim/mujoco/stack_raise_sim.py legs_ok, strict_stack). A 468-walk practice-only search (swing-knee cap 55 / 70 deg, stance knee 14 / 20 deg, width floor and lateral guard) fell every time. Separation test, 3 ROBUST seeds: pad off, the baseline pick holds 3/3 at S, M and HD-M, and adding only the 80 mm spacing guard makes it fall 0/3 at all three, so the spacing rule itself is not walkable by this controller. Pad on, the as-drawn stack already falls at S and M (the pad touches the floor in 143-253 steps per run). At HD-M with the 64 mm raise the pick holds 1/3 and clears the pad by 6.6-17.0 mm in swing, but the shank spacing is 15.6-23.5 mm and the bays overlap the other leg by 48-51 mm. The raise amounts keep K1-K4 at 0-135 deg and reach 121/121 poses; CoM rises 11.8 / 10.7 / 9.9 mm (HD-M / L / HD, bays only). A stale lateral-guard setting found in the walker patch was fixed and the search re-run.

**Picks for Craig (open):** (5) the kneel pad at S, HD-S and M [put the pad on the shin above the stack, option 2]; (6) the 80 mm spacing rule [put the stacks on the outboard side of each shank, option 1]; (7) the hip actuator is unchanged, since none was picked.

**For the fabricator:** measure the bay-to-other-shank gap and the shank-to-shank distance in a walking pose, the stack width as built, and the pad and bay clearance in swing at HD-M, L and HD. No ordering questions for Craig.

No approved spec changed with this entry. No OPEN_FLAGS entry added. Branch front-stack-raise-2026-12-11 (not merged).

## 2026-12-11, 9:59 PM PT — Hip pitch of record moves to the CubeMars AK45-10 at all six sizes; hip roll unchanged (Jade's delegated pick A; Craig delegated at 9:59 PM PT)

Craig delegated the two open hip picks to Jade on the voice call at 9:59 PM PT ("choose the optimized option, without further input"). This entry is pick A. Branch `hip-picks-2026-12-11`, not merged; Craig merges.

**Pick: the hip pitch of record is the CubeMars AK45-10 V3.0 at all six sizes (S, HD-S, M, HD-M, L, HD), not only at HD-S, HD-M, L and HD.** It replaces the MX-64AT kept by the 5:00 PM PT interpretation (OPEN_FLAGS E87), which the delegation lets me resolve.

**Why all six sizes.** The repo's 1.4 m/s numbers (`docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md` table 6b; MASTER_SPEC section 9 item 3 makes the fast-walk-moment bound the pass/fail floor):
- The fast-walk floor at the hip pitch is 5.7 / 6.6 / 7.2 / 8.7 / 9.1 / 9.8 N·m at S / HD-S / M / HD-M / L / HD, at a peak joint speed of 15.4 / 14.8 / 14.3 / 13.8 / 13.4 / 13.4 rad/s.
- The MX-64AT's performance graph tops out at 2.75 N·m at 11.5 V (`sim/torque_budget_realistic.py`), with 6.3 rad/s no-load. It fails the floor at every size, S and M included: x2.07 at S and x2.62 at M on torque alone, and x2.44 at S on speed (15.4 / 6.3).
- The AK45-10 gives 7.0 N·m peak, 2.5 N·m rated and 14.5 rad/s no-load at 22.2 V. Against the floor it is x1.06 (S, speed), x1.02 (HD-S), x1.03 (M), x1.24 (HD-M), x1.30 (L) and x1.40 (HD). Against the bridge it is x1.36–1.95.

So the AK45-10 is still short. It is the AK45-10 class minimum of record (Craig, 4:41 PM PT) and the strongest option that uses the CAN bus and 6S power the knees already have, not the 2030 answer (E86 and E88 stay open). A subset split would leave S and M on a motor that fails the floor by about 2x and keep two hip pitch types. All six sizes give one motor type for hip pitch and knee.

**Why not the alternatives (7:15 PM PT research; ESTIMATES).**
- Damiao DM-J4340-2EC: +454 g, low confidence.
- ENCOS EC-A4310-P2-36: about +$660, +498 g and a 19.5 mm deeper pocket.
- 14.8 V MX-64AT: 90–105 / 180 practice passes; with a re-tune 100–120.
- Controller-only changes or a 1.5:1 external stage: 85–100.
- AK45-10 at HD-S, HD-M, L and HD only: 135–145.
- AK45-10 at all six sizes: 130–147, against 147/180 at the pass-8 baseline and 75/180 with the realistic MX-64AT curves (`docs/sim/SIM_FIDELITY_UPGRADES.md`).

Pass counts are the research's sim estimates; they were not re-run on this branch.

**Hip roll stays the XM540-W270-T (unchanged by instruction), but the repo's 1.4 m/s numbers show it short.** On the bridge it is x1.09–1.28 (speed at S and HD-S, power at M and HD-M, peak torque at L and HD; table 3). With the realistic curves it is x1.43–1.63 (TORQUE_BUDGET_REALISTIC). At the fast-walk floor its 8.33 N·m graph maximum carries the 5.4–9.4 N·m, except at HD (9.4 N·m), but its 3.0 rad/s no-load speed is below the 3.0–3.7 rad/s peak joint speed. I record this here and in OPEN_FLAGS E114; nothing changed. Hip yaw stays the XM430-W350-T.

**Numbers (exact where datasheet, ESTIMATE where marked).**
- Cost: -$428.00 per robot (2 x ($369.90 MX-64AT snapshot - $155.90 AK45-10)). BOM pro-rata totals are now S $10,246.01 / M $10,289.55 / L $10,583.51 / HD $10,712.59 / HD-S $10,314.34 / HD-M $10,637.33.
- Mass: +254 g per robot (2 x (262 - 135) g, ESTIMATE until the hip block is redrawn). The HD complete design goes from 19.29 to about 19.54 kg at the high end, against the 40.82 kg cap. It is not yet in the mass model or the sim masses (E114).
- Controller torque budget at zero speed: 7.0 N·m, was 2.75.

**Applied on this branch.**
- BOM (`bom/build_bom.py`, regenerated `docs/parts/BOM.md` and `BOM.csv`): the hip pitch row is 2 x AK45-10, the MX-64AT row is down to the 4 shoulder servos, and there is a TBD integration row.
- `docs/overview/SPEC_SHEET.md` and `README.md` carry the new totals.
- `firmware/include/servo_map.h` and `docs/electrical/pinout.md`: IDs 3 and 9 are AK45-10 on CAN. Dynamixel 10 IDs, CAN 4.
- `firmware/include/hip_pitch_ak45_config.h` (new): CAN IDs 3 and 9 and the knee's actuator constants. It is config only.
- `firmware/include/joint_zero.h`: the serial-line leg slots are hip yaw, hip roll, ankle pitch and ankle roll.
- `firmware/src/main.cpp`: no serial frame goes to the hip pitch.
- `sim/mujoco/build_model.py`: `HIP_PITCH_SERVO = "AK45-10"`, and `--hip-pitch-servo MX-64AT` rebuilds the walk results on file.
- `sim/mujoco/hil.py`: docstrings.
- MASTER_SPEC section 9 item 2, `docs/articulation/LEGS.md` section 7, and OPEN_FLAGS E87 (superseded for the hip pitch) and E114 (new).

**Jade's calls for Craig's review.**
- CAN IDs 3 and 9, the same numbers as the old servo IDs.
- The hip pitch shares the knee TWAI bus (pins 13 and 14).
- Direct drive (OUTPUT_PER_HIP_DEG 1.0) until the redraw.
- The walk models and pass counts on file stay MX-64AT builds until a practice-only re-tune.

**Open (OPEN_FLAGS E114).** There is no hip pitch CAN driver yet. The hip block still draws the MX-64AT pocket. The mass, the 6S current budget and the walk controller have not been re-run with the AK45-10 hip.

**For the fabricator.**
- Redraw `cad/hip_block.scad` for the Ø53 x 45.2 mm actuator; after that, the hip-pitch axis drop in `sim/joint_stops.py` and the hip-yaw table are recomputed.
- Extend the knee CAN bus to the two hip pitch nodes and move the terminators to the bus ends.
- Add two 6S feeds with fuses.
- Prices, stock and order timing of the actuators and wiring.
- Bench the AK45-10 hip pitch torque at speed under the sleeve.

None of these go to Craig.

Approved specs that changed with this entry: the hip pitch actuator of record (delegated by Craig at 9:59 PM PT). The sizes, mass cap, knees, 6S packs, pod, joint-stop decisions and 3-DOF ankle spec are unchanged.

## 2026-12-11, 9:59 PM PT — Hip-yaw flexed limit (E113): per-leg toe-in table by the leg's own hip pitch, skin rule (Jade's delegated pick B; Craig delegated at 9:59 PM PT)

Pick B of Craig's 9:59 PM PT delegation. Branch `hip-picks-2026-12-11`, not merged.

**Picks.**
1. **Limit form: option (a), a per-leg table by the leg's own hip pitch.** It assumes the other leg is at the same pitch (the worst case), so it needs no cross-leg data and holds whatever the other leg does.
2. **Gap rule: the skin rule**, a gap of one skin thickness: 3.0 mm at S, M and L, and 5.0 mm at HD-S, HD-M and HD.

Both were the recommendations in `docs/mechanical/HIP_YAW_CLEARANCE.md` section 5, and the repo shows no concrete reason against them. Walking has one leg forward and one back and almost no yaw, and the walk sim does not command hip yaw, so no walk result changes. Option (b), the live pair check, needs the pelvis and shank modelled first. The bare rule would give up to 5.0 deg more yaw (HD-S at 10 deg of flexion: 26.0 against 21.0 deg) and no margin for the skin.

**How it is implemented.**
- `sim/hip_yaw_clearance.py` `firmware_table()` builds 54 bands of 2.5 deg of hip pitch from -105 to +30 deg, for toe-in and toe-out.
- Each band's value is the smallest skin-rule yaw limit found at 0.25 deg steps across the band. It uses the drawn thigh bar plus knee block, or the same with the shank bar (ESTIMATE), whichever is smaller, and is capped at the 45 deg soft limit.
- `python3 sim/hip_yaw_clearance.py --firmware` writes `HIP_YAW_TOE_IN_DEG` and `HIP_YAW_TOE_OUT_DEG` into `firmware/include/joint_limits.h`.
- `JointLimits::hipYawRange()` and `clampHipYaw()` apply them per leg. The right side mirrors. A NaN pitch gets the smallest band, and a NaN goal goes to 0.
- Tests:
  - `test/mechanical/test_hip_yaw_clearance.py` checks that the table is never above the computed limit at any 0.25 deg pitch step at every size, that the fast yaw scan equals the reference scan, that the header block is current and that S is pinned.
  - `test/firmware/test_joint_limits.py` checks the band lookup against the header rows, mirroring, staying inside the soft range, the clamp, NaN handling and bad indices.

**Numbers (sim ESTIMATES from the `sim/joint_stops.py` layout).**
- S toe-in: 18.25 deg at 10 deg of flexion, 8.0 at 30 deg and 5.0 at 90 deg (E113: 18.2 / 8.0 / 5.0).
- Worst toe-in band: 4.75 deg at S, 5.25 at HD-S, 6.75 at M, 6.5 at HD-M, 6.75 at L and 6.5 at HD.
- Toe-out with the hips extended 30 deg: 8.0 / 9.0 / 11.75 / 12.25 / 12.75 / 12.25 deg.
- Standing straight (band 0 to +2.5 deg), S toe-out is 36.25 deg, because the band includes 2.5 deg of extension.
- Before this entry it was 45 deg in every pose.

**Caveats.** Hip roll is held at 0. The pelvis and feet are not modelled. The table is computed on today's hip geometry, and the AK45-10 hip pitch redraw (pick A) will move it.

**For the fabricator.** With a built leg pair, flex both hips to 30, 60 and 90 deg and turn both in until contact; then extend them 10, 20 and 30 deg and turn both out. Record the yaw each time and compare with the firmware table. E113 stays open only for this bench check.

No approved spec changed with this entry beyond the delegated limit form and gap rule.

## 2026-12-11, about 10:30 PM PT — ROADMAP.md: the roadmap targets in one timeline (Craig's request, 10:25 PM PT; summary by Jade)

Craig asked for a dedicated 2035 roadmap file. New top-level `ROADMAP.md` pulls together the roadmap targets and paper estimates from `docs/MASTER_SPEC.md` section 1 row 3 and section 5, `docs/mechanical/HAND_DESIGN.md` section 9 (hand stages 2030 / 2035 / 2040), `docs/articulation/CHEST_AND_ARMS.md` section 7.1, `docs/articulation/POD_RELOCATION_STUDY.md` section 4 and `docs/OPEN_FLAGS.md` E80, plus MASTER_SPEC section 8 (fall recovery before dynamic movement) and the chore roadmap picks E29–E35. Each row is labeled Craig's target or paper estimate and links its source. The page states that the estimates stop at 2032 or are open-ended and that 2035 is after every dated estimate. ROADMAP.md is a summary; the source docs remain the reference.

Root README layout row added for `ROADMAP.md`. No source doc, spec, flag or number changed. Branch roadmap-2026-12-11, based on `hip-picks-2026-12-11` (0d49fa4), not merged.


## 2026-12-11, 11:13 PM PT — Hip block redrawn for the AK45-10 hip pitch at all six sizes (E114 item 2; Jade's calls for Craig's review)

Craig asked on the call for the hip block redraw that PR #24 left for the fabricator. Branch `hip-block-ak45-v2` (off main f453822), not merged; Craig merges. Details: `docs/mechanical/HIP_BLOCK_AK45.md`.

**What changed.** `cad/hip_block.scad` replaces the MX-64AT pocket with a bored cup for the CubeMars AK45-10, stacked above the unchanged XM430 yaw and XM540 roll pockets (same Z and Y positions). Every motor number comes from `cad/ak45_knee_lib.scad` (CubeMars drawing Rev A and spec table, https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html), reused with the knee block's bore, wall, plate and window rules. Nothing new was invented, and the unknowns are TBD for the fabricator. Parts: `block` (Tough 2000), `plate` (6061-T6 floor plate with a pivot hub, 29.6 g each, ESTIMATE) and `assembly`.

- The block was 47.2 x 65.1 x 132.5 mm, 140.581 cm³, at one size.
- Now (W x L x D, cm³) at S / HD-S / M / HD-M / L / HD: 48.7 x 62.5 x 144.9, 152.475; 48.7 x 64.465 x 146.983, 170.831; 48.7 x 62.5 x 145.41, 156.075; 48.7 x 65.995 x 147.748, 179.141; 48.7 x 62.5 x 145.92, 159.715; 48.7 x 66.76 x 148.13, 183.328.
- Cup wall: 3.40 / 5.4825 / 3.91 / 6.2475 / 4.42 / 6.63 mm.
- Pitch axis to the pitch-end face: 30.15–33.38 mm, was 23.6.
- Printed mass: +28.5 / +72.6 / +37.2 / +92.5 / +45.9 / +102.6 g per robot (ESTIMATE). The plates add +59.2 g per robot. Both come on top of the motor's +254 g.

**Toe-in table.** The per-leg table (pick B) does not use the hip block, and the redraw keeps its layout, so the table is unchanged. The thigh stays centred on the hip joint, with the yoke straddling the cup. The two blocks clear each other by 6.53 / 11.46 / 19.32 / 23.03 / 32.31 / 28.91 mm at any yaw (plan-view ESTIMATE, yaw axis at the block centre). That is more than the skin rule at every size.

**Also on this branch.**
- Regenerated print manifest. It also picks up the S knee yoke at 76.5 mm, which the manifest had not yet measured.
- BOM resin row `FRX_HIP`. Pro-rata totals: S $10,250.33 / M $10,295.36 / L $10,590.66 / HD $10,728.38 / HD-S $10,325.52 / HD-M $10,651.63.
- CAD tests, OPEN_FLAGS E114 (the hip block part is drawn; the bench tests remain) and LEGS section 7.

**Not changed.** `cad/unit1_master.scad` part hip_block, `bom/mass_budget.py` 140.58 cm³ and the `sim/joint_stops.py` hip drop. These belong to the sim and mass owner. Firmware is not touched.

**Jade's calls for Craig's review** (HIP_BLOCK_AK45 section 6):
1. The cup wall scales with the size (knee rule).
2. The cup is stacked above the roll pocket.
3. The thigh yoke straddles the cup, with the rotor on the lateral side.
4. The plug window faces +Y.

**For the fabricator** (HIP_BLOCK_AK45 section 4; none go to Craig):
- Confirm the motor dimensions, the rear bolt clocking and the extra holes.
- Confirm the XT30 position (scaled ESTIMATE), plug protrusion and UART connector.
- Confirm the pivot, bushing, fasteners and material.
- Print HD-S and up diagonally.
- The bench tests.

No approved spec changed with this entry.

## 2026-12-11, 11:40 PM PT — L re-tune finished: practice targets not met, best setting kept on the branch (Jade; sim ESTIMATES)

The L re-tune search (`sim/mujoco/l_retune.py`, practice sets only) finished at 8:51 PM PT. It made 101 evaluations (8,468 sim runs).

- **No setting met all four practice targets.** The `meets` flag was False in all 21 full evaluations.
- **Best setting (round 5) vs target:** flat 18/19 (target 18, met); 0.2 m/s pushes 14/36 (target 20); FLOOR_TUNE 48/99 (target 70); ±1° slopes 5/19 (target 10).
- **Before (pass-8 A pick):** 17, 14, 25 and 2.
- **Approved lean 2.9 alone:** 17, 15, 52 and 4.

**Jade's call for Craig's review:** the branch setting is the round-5 refinement, in `sim/mujoco/results/l_retune_picks.json`:
- lean 2.519°/(m/s), 3 stop steps, recovery gain 0.936
- k_ank (6.955, 0), ankle limits (9.81°, 6.0°), IMU weight 0.612
- the lean-2.9 setting is kept in the same file

Write-up: `docs/sim/L_STANDING_ANALYSIS.md` section 9.

**Per Craig's standing decision (5:44 PM PT):** the targets are missed, so no one-shot check (eval_sets9) is run. It waits for the heel-length study. No held-out set was run.

**Needs Craig:** keep the round-5 refinement [recommended] or plain lean 2.9.

No approved spec, servo, pick or joint stop changed with this entry.

## 2026-12-11, about 11:30 PM PT — AK45-10 hip pitch follow-ups (OPEN_FLAGS E114): CAN driver, +254 g, 6S budget, practice-only re-tune (Jade; branch hip-flags-2026-12-11, not merged)

**What changed.**
- Firmware: `firmware/include/hip_pitch_ak45.h` and `firmware/src/hip_pitch_ak45.cpp` drive hip pitch (IDs 3 and 9) on the knee CAN bus, reusing the knee MIT and thermal code; `main.cpp` now sends hip pitch goals. Host tests in `test/firmware/test_hip_pitch_ak45.py`. Not bench-tested.
- Mass: +254 g per robot, 2 x (262 − 135) g (ESTIMATE), in `sim/sim_mass.py` hip_pitch_net_g, `bom/mass_budget.py` final() step 13 and `sim/mujoco/build_model.py`. Sim totals (kg, low–high): S 12.50–14.49, HD-S 13.94–16.09, M 13.56–15.72, HD-M 15.58–17.96, L 15.01–17.37, HD 16.23–18.73 (each +0.254). Generated docs re-run; S CoM record re-run (`sim/mujoco/results/mass_com.json`).
- 6S budget (`bom/power_6s.py`, ESTIMATES): the two hip pitch joints leave the 12 V hip converters (hip branches 10.8 -> 6.7 A) and run from the pack. Repo bound 91.2 -> 105.3 A (81.2 -> 85.3 A at the 5 A peak); with logic 91.6 -> 105.8 A; worst real case 51.6 -> 53.7 A at 18.0 V (43.0 -> 44.7 A at 21.6 V, 36.8 -> 38.3 A at 25.2 V); quiet standing 26.2 -> 27.0 A; HD-S 10 s RMS 35.8 -> 37.6 A, peak headroom on the 60 A P50B 1.16x -> 1.12x; sustained 66.7 A unchanged. Reserve-bank inputs not re-derived.
- Practice-only re-tune (`sim/mujoco/hip_ak45_retune.py`, results `sim/mujoco/results/hip_ak45_retune_practice.json`): practice sets only (ROBUST + TUNE level, FLOOR_TUNE seed 0; 30 runs per size). Pass-8 on the AK45-10 hip models: 0/30 at every size (147/180 on the MX-64AT models). Best re-tuned candidate: S 1/30, HD 3/30, others 0/30. Practice-only sim estimates, not pass counts of record. No held-out set (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, stair held-out) was run or tuned on.
- `test/sim/test_stair_test.py::test_one_flight_runs_end_to_end`: skips when `import mujoco` resolves to the sim/mujoco folder instead of the real package (same guard as test_walk8_runner.py).

**For Craig's review (recommendation in brackets).**
1. Hip fault behaviour: any hip fault puts both hips in damping and asks the knees for the planned lowering (the knees keep their planned-stop caps). [Keep.]
2. The 2P packs (HD-M, L, HD) are now 1.13x against the 10 A-per-drive bound, under the 1.2x rule (1.40x at the 5 A peak; real cases 2.24x). [Accept the 5 A peak as the hip bound or cap the hip drives at 8 A in firmware; no pack change.]
3. The walk does not carry over to the AK45-10 hip pitch with gain-only changes. [Run a gait-level re-tune on practice sets before any validation.]

**For the fabricator.** The confirm-before-cutting list of the AK45-10 hip block (docs/mechanical/HIP_BLOCK_AK45.md section 4); CAN extension to IDs 3 and 9 and the bus terminators; two 6S hip feeds and fuses; bench B32 for IDs 3 and 9 (direction, zero, gains).

No approved spec changed with this entry.

## 2026-12-12, about 1:10 AM PT — Old walk docs retired, GAIT_GAP_PROPOSAL superseded banner (Craig approved at about 12:45 AM PT; Jade, branch retire-walk-docs-2026-12-12)

Craig approved both open items of the 2026-12-12 repo audit (`docs/AUDIT_2026-12-12.md`). (1) `docs/sim/WALK_MODE_PASS2.md` to `WALK_MODE_PASS7.md` and `docs/sim/UPHILL_DIAGNOSIS.md` were moved to `retired/docs/sim/` (same file names; content unchanged except path references). Every doc, code comment, test docstring and result-note reference was updated to the new paths, and `docs/MOVED_FILES.md` now maps the old paths, which is how the older entries in this file still resolve. Walk pass 8 (`docs/sim/WALK_MODE_PASS8.md`) is the walk of record. (2) A superseded banner was added at the top of `docs/mechanical/GAIT_GAP_PROPOSAL.md`: the XH540-W150-T knee approval is superseded by the AK45-10 decision of 2026-12-09, 11:37 PM PT. No design value, threshold or logic changed.

No approved spec changed with this entry.

## 2026-12-12, about 1:16 AM PT — Auto-PR + auto-merge workflow (Craig, Dec 12, 2026 1:16 AM PT)

Auto-PR + auto-merge: once a non-main, non-auto-opt branch's push CI passes, a PR is opened and merged (merge commit) automatically; head branch is deleted after main's CI passes on the merge. Supersedes 'Craig merges every PR' (Craig, Dec 12, 2026 1:16 AM PT).

- `.github/workflows/auto-pr.yml` runs when the CI workflow completes with success on a push to a branch other than main, skipping branches named `auto-opt-*`. It skips a branch that no longer exists or has 0 commits ahead of main, opens a PR to main only if none is open (title: the branch's latest commit subject; body: an auto-generated note, the CI run link and the commit list), and merges with `gh pr merge --merge` only if the PR head equals the commit CI passed on. A failed merge leaves the PR open, adds a comment with the reason and fails the job.
- `.github/workflows/auto-branch-cleanup.yml` runs when the CI workflow completes with success on a push to main. For each PR merged into main by that commit it deletes the head branch only if the branch is not main and its tip is contained in main (compare status behind or identical, ahead_by 0).
- Needs the repo setting "Allow GitHub Actions to create and approve pull requests".

## 2026-12-12, about 4:50 AM PT — Custom model added (buildable today, software track alongside); Craig's 4:10 AM PT design picks, budget bands and target dates recorded (Craig, Dec 12, 2026; Jade, branch custom-model-2026-12-12)

Craig asked (about 4:37 AM PT, voice call) for a separate "custom model" entry alongside the six size models, and answered the placement and cost-note picks at about 4:38 AM PT.

- **Custom model (new files only, merged to main, every existing model file untouched):** `sim/custom_model.json` (data), `docs/sim/CUSTOM_MODEL.md` (values, sources, interpreted wording, cost recompute) and `test/sim/test_custom_model.py`. It is Unit-1 with a custom 2035-spec motor at the knee, the ankle pair, the hip pitch and the hip roll, with the same morphology, skin and controller as main. It is not a size and is not in `sim/variants.py` `VARIANTS`. Torque lines are the 2035-spec definition used in the 2035-spec simulation (E86 knee, E100 ankle pitch, ACTUATOR_SIZING_1P4 table 2 for hip pitch and hip roll, E102, E105, E114). Craig's "AK45-10-class knee" is read as the 2035-spec knee (the AK45-10 is the current part), and his hip roll "1.4×" as the 1.4 m/s requirement line (the repo gap is x1.09–1.28); both are recorded in the file for Craig to confirm. No simulation was run for it.
- **Build cost (ROUGH GUESS, NOT A QUOTE): $30,000 per robot.** Provenance: Craig ruling 2026-12-12 4:51 AM: $30,000 reference price (it replaced the first figure, which was computed from the authored example page). **Craig ruling 2026-12-12 4:48 AM: custom motors treated as orderable now; buildable today.** This replaces his 4:38 AM wording ("buildable once vendor quotes confirm the custom motors"); it is his ruling, not a vendor statement, and no real vendor quote exists. 10 motors per robot (2 knee, 2 hip pitch, 2 hip roll, 4 ankle). The page-based estimates ($33,204 per robot at a 5-robot batch, $32,376 at 10 robots, $39,844 for a single-robot prototype set; unrounded $33,206.40 / $32,376.96 / $39,841.92) are kept only in the JSON field build_cost.source_estimate_note, labeled as not the displayed cost. No other model's cost changed. No vendor was contacted; quotes are for the fabricator.
- **Budget bands for total custom-parts cost (Craig, corrected from the first version because the baseline Unit-1 cost is already over $10,000):** under $15,000 is fine; $15,000–20,000 means sweating it but possibly proceeding; over $20,000 means walking away from custom parts and sticking with stock motors plus better software. The $30,000 reference price lands over $20,000 (a rough guess, unconfirmed).
- **Companion software track (Craig, 4:48 AM PT):** better software is a parallel workstream, not a blocker. The software improvement plan card (speed, slopes, HD turn, stairs, L standing) is committed as `docs/sim/CUSTOM_MODEL_SOFTWARE_TRACK.md`, marked CONTINGENT, with no implementation done, and is referenced from `sim/custom_model.json`. The custom model's morphology, skin and controller stay the same as main; no other model was changed.
- **Three design picks (Craig, about 4:10 AM PT, all "recommended"):** (1) widen the hip spacing at S and HD-S (E112); (2) at the L heel, re-tune with the +17 mm heel first and draw the heel only if it works; (3) an 18 V minimum in the custom ankle spec, with firmware derating (E83).
- **Target dates (Craig, about 4:08 AM PT):** committed target July 2028, stretch target December 2027. The relay did not say which milestone these apply to; they are recorded as Craig gave them.

No approved spec changed with this entry. The custom model is a paper entry only.


## 2026-12-12, about 5:00 AM PT — Six-foot full-size L paper model (Craig, voice, 4:55–5:00 AM PT)

New paper model `sim/unit1_L_fullsize_6ft.json` ("six-foot target (1830 mm), full-size L"), checked by `test/sim/test_unit1_L_fullsize_6ft.py`. Craig's rulings: rescale the whole L geometry by the exact factor 1830/584 = 3.1335616 (k^4 = 96.417, k^3 = 30.769); lock the scaled geometry; assign no motor (actuator choice is an output of the scaled requirements); keep S, HD-S, M, HD-M, L and HD unchanged; the hybrid build (custom skeleton, catalog parts where they meet the requirement) is a chat card, with its ROUGH GUESS cost in the model's notes.

- Scaled geometry: H 1830 mm (standing 1840.97 mm), link 448.10 mm, leg 969.90 mm; the 20 mm clearance rule scales to 62.67 mm, and the plain 20 mm rule still holds. Clearances of catalog parts that do not scale are TBD until parts are selected.
- Mass at constant geometry and density: 694.48 kg with the full silicone body (22.5706 kg × k^3); the approved 40.82 kg cap is unchanged, so the paper model is ×17.0 over it — needs Craig.
- Per-joint peak torque from `sim/actuator_sizing_literal.py` req() on the scaled L at 1.4 × √k = 2.478 m/s (ESTIMATES): hip pitch 1211.6, hip roll 1196.2, knee 1460.0, ankle pitch 1849.7, ankle roll 546.6 N·m.
- Cost ROUGH GUESS (not a quote): $52,526–$97,691 per robot, 1.75–3.26 × the $30,000 anchor; band: under $100k; servo drives, machining labor and engineering not included.

No approved spec changed with this entry.

## 2026-12-12, 5:04 AM PT — Full-size target size ladder: FS-S 5 ft, FS-M 5 ft 6 in, FS-L 6 ft (Craig, voice, 5:04 AM PT, Medium corrected 5:05 AM PT; Jade, branch fullsize-size-ladder-2026-12-12)

Craig defined a new size ladder for the Unit-1 target sizes going forward, with Medium corrected by Craig at 5:05 AM PT to 5 ft 6 in:

- **Small (FS-S):** 5 ft = 60 in = 152.4 cm = 1524 mm.
- **Medium (FS-M):** 5 ft 6 in = 66 in = 167.64 cm = 1676 mm (Craig's correction, 5:05 AM PT).
- **Large (FS-L):** 6 ft = 72 in = 182.88 cm; 1830 mm is the design value, matching the six-foot L scaling work.

This ladder replaces the old small-scale S/M/L millimeter ladder (449 / 516 / 584 mm) as the target sizes. The existing small-scale S, HD-S, M, HD-M, L and HD models, and the custom model, stay in the repo untouched and active; they will be reviewed for porting only after the six-foot build exists. The six-foot L full-size scaling (factor 1830/584) is a parallel effort, built first. The sizing spec is `docs/overview/FULLSIZE_SIZE_LADDER.md` (docs only, no model files). No approved spec changed with this entry.

- **Standing build rule, full-size project (Craig, 2026-12-12 5:06 AM PT): custom-assemble-first.** Build every component custom from the start; swap in off-the-shelf stock parts only as they are found and verified to meet the scaled requirements. Custom is the default; catalog is the upgrade path.
- **Cost philosophy, full-size project (Craig, 2026-12-12 5:06 AM PT).** Phase one: build-at-any-cost. Get a working full-size robot assembled with custom parts first, without optimizing for price. Phase two: cheapen-as-much-as-possible, which means swapping in cheaper stock parts and simplifying components, as a separate later phase. This applies to the full-size project; the earlier small-scale budget bands (under $15,000 fine, $15,000–20,000 sweating it, over $20,000 walk away) were for the small-scale custom model.


## 2026-12-12, about 5:45 AM PT — Main CI after auto-merge: dispatch CI on main (automation rule: main CI green, merged branches deleted)

Cause: the Auto PR workflow merges with GITHUB_TOKEN, and GitHub does not start push-triggered workflows for events made with that token, so CI never ran on main merge commits (e.g. 5660510, PR #40; 42c77fe, PR #41). The branch cleanup only runs after a successful push-event CI on main, so merged branches stayed undeleted.

- `.github/workflows/auto-pr.yml`: after a successful merge, `gh workflow run ci.yml --ref main` (ci.yml has `workflow_dispatch`, commit 7707b8e); permission `actions: write` added.
- `.github/workflows/auto-branch-cleanup.yml`: also runs for a CI run on main with event `workflow_dispatch`; on such a run it also sweeps head branches of earlier merged PRs into main. Unchanged safety checks: the branch tip must be fully contained in main (status behind or identical, ahead_by 0), never main; added: never `auto-opt-*`.
- Bootstrapping: this PR is itself merged by the old workflow on main, so main CI on its own merge is not dispatched; the next auto-merge uses the new workflow.

No approved spec changed with this entry.


## 2026-12-12, about 6:35 AM PT — Merged-branch cleanup runs inside main CI (automation rule: main CI green, merged branches deleted)

Cause: main CI after an auto-merge is started by `gh workflow run` with GITHUB_TOKEN. GitHub does not start `workflow_run` workflows for runs created with GITHUB_TOKEN, except for `workflow_dispatch` itself, so `.github/workflows/auto-branch-cleanup.yml` never ran for the dispatched main CI (run 48984965804 and earlier). The skipped cleanup runs were triggered by CI completions on other branches and correctly skipped by the `head_branch == 'main'` condition. Cleanup is not gated on Auto PR. Separately, the Auto PR dispatch step printed `PR #$pr`, but `pr` is set in the previous step and step shells do not share variables, so `set -u` failed the step with `pr: unbound variable` after the dispatch had succeeded.

- `.github/workflows/ci.yml`: new job `cleanup-merged-branches` (`needs: build-and-test`, only on `refs/heads/main` for push or workflow_dispatch) that sweeps head branches of merged PRs into main.
- `.github/workflows/auto-branch-cleanup.yml`: adds the open-PR guard (kept as a fallback).
- `.github/workflows/auto-pr.yml`: dispatch step no longer references `$pr`.
- Safety rules: delete only when the branch tip is fully contained in main (status behind or identical, ahead_by 0); never main; never `auto-opt-*`; never a branch with an open PR.

No approved spec changed with this entry.


## 2026-12-12, 6:42 AM PT — Six-foot L: B-lite adopted, 13S8P battery, 2 mm skin (recommended picks, Craig's standing rule)

Craig's standing rule: on design picks he always takes the recommended option; he gave a go-ahead for today to auto-pick (5:58 AM PT). Applied, docs only:

- **B-lite is the six-foot L design:** 97.15 kg total (ESTIMATE), within the 80-100 kg target (Craig, 5:52 AM PT). Single stock actuators, 1:1, no gear stages: hip pitch, hip roll and ankle pitch MyActuator RMD-X15-450; knee Encos EC-A13720; ankle roll RS04; hip yaw, shoulder pitch, shoulder roll and elbow RS03; shoulder yaw RS05. Wrists (wrist flexion, wrist deviation) plus forearm roll, toes and head yaw: RS05 1:1. Neck tilt: RS03 1:1. Waist stays the 5:58 AM PT picks (X15-450, RS04, RS03).
- **Config B ($18,010) stays recorded as the 628.5 kg baseline** and is not edited.
- **Battery: 13S8P** Molicel P42A, 104 cells, 1,572 Wh nominal, 8.74 kg with pack overhead (ESTIMATE), replacing 2 x 13S8P (13S16P).
- **Skin: 2 mm** Dragon Skin 10, as budgeted.
- Cost (priced parts): B-lite $16,360 for the ten config-B joint groups (config B $18,010); $18,455 with toes, forearm roll, wrists, head yaw and neck; $21,593.66 for all actuators and servos. Re-based parts total about $29,198.84 against the $69,338.19 table (config B, its steel stages, model-basis small joints and waist stages, 13S16P cells), with the BMS count kept at 2.
- Slot counts: covered 0, filled 105, open 88 (was 20 / 67 / 106).
- Sim status unchanged: the light-frame variants walk 0/19 flat with the unchanged controller (torque is not the limit; the controller needs re-tuning for the light mass distribution). Controller files not touched.
- For the fabricator: X15-450 speed at 54.6 V, Encos rated voltage, ankle transmissions, packaging vs the 62.67 mm rule, 13S8P pack build.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 7:10 AM PT — Six-foot L walking-controller re-tune, proportional motors (Craig 5:22-5:23 AM PT; B-lite input 6:42 AM PT)

- `sim/mujoco/six_foot_retune.py` (opt-in; no default changes): gain similarity for the dimensional controller gains, settle time x sqrt(k), standstill IMU calibration. Six-foot L, proportional motors, 628.5 kg similar model: 19/19 flat practice (ROBUST + TUNE); small L with the same settings 18/19 (no regression). MuJoCo ESTIMATES.
- Retargeted to B-lite 97.15 kg (PR #48 models, torque capped at ref stall x rho): 13/19 with leg servo kp x5 / kv x7.5 over the rho-scaled gains and stance knee 30 deg (0/19 before). Not 19/19.
- Ankle clip (RSU envelope against the other leg): not fixed by gait trajectory changes; open.

No approved spec changed with this entry.

## 2026-12-12, about 5:45 AM PT — RSU ankle re-tune with a stance-width lever, early daily run (Craig, 3:24 AM PT; Jade, branch auto-opt-ankle-2026-12-12)

Craig asked at 3:24 AM PT for step 5 of the daily routine (the RSU ankle re-tune) to run early. The lever was the stance-width / hip-roll offset Craig picked at 6:56 PM PT on Dec 11. Practice sets only, one process; the sim run started at 3:46 AM PT and finished at 5:34 AM PT, after waiting for a free heavy slot. All numbers are MuJoCo sim ESTIMATES. Write-up: `docs/sim/ANKLE_RETUNE_2026-12-12.md`; results `sim/mujoco/results/ankle_retune_2026-12-12.json`; code `sim/mujoco/rsu_tune.py --stance`.

- Strict stays 0 at every size (strict = no fall, end tilt 10 deg or less, RSU clearance 20 mm or more, speed at least 50 % of planned). The 20 mm margin is unchanged at every size.
- The lever (dw per side, grid 0 / 5 / 10 / 15 / 20 / 30 mm, with k_ank 1 and 2) helps only at L: 30 mm per side (feet 60 mm wider, hip-roll offset about 6.0 deg) with k_ank 2 takes upright runs over stand + floors + uphill from 3 to 19 of 42 and the worst upright clearance on the stand set from -75.6 to -33.0 mm. It is not adopted at S, HD-S, M, HD-M or HD (no gain, or fewer upright runs); those keep the round-4 picks.
- The randomization range widened one step (practice set WIDE1, 6 runs: friction x0.50, pelvis mass +7 %, knee x0.975 / x1.025), because the previous pass was stable (strict 0 held and upright counts moved by 2 runs or fewer). Push, terrain and latency are not perturbations the runner supports and were not widened.
- No held-out set was run (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, eval_sets10, stair held-out). This branch is not merged; main waits for Craig.
- Jade's call for Craig's review: adopt the L lever as the RSU pick of record at L only. Open pick for Craig: try 40 and 50 mm at L (the pick sits at the top of the grid), practice sets only.
- For the fabricator: the S and HD-S standing envelope gap (8.3 mm and 14.3 mm against 20 mm) and the AK45-10 knee saturation under the RSU shank mass (E107) cannot move with the controller.

No approved spec changed with this entry.


## 2026-12-12, 7:40 AM PT — Six-foot L: all 193 slots filled and priced (recommended picks, Craig's standing auto-pick rule)

Craig's standing rule: on design picks he takes the recommended option; auto-pick go-ahead for today at 5:58 AM PT; pricing for every slot requested at 7:23 AM PT. Applied, docs only (`docs/mechanical/SLOT_MAP_6FT_L.md`, `docs/overview/FULLSIZE_MASS_BUDGET.md`):

- **The 88 open slots are filled:** 70 stock, 8 custom placeholders sized to requirement (2 fuse / distribution boards, safety board, bus bar, charge-path OVC, reserve bank, regen clamp, PCM enclosure), 10 n/a under 13S (8 of the 12 small-L branch-converter positions and 2 of the 7 OVC positions; every CAN actuator runs direct from 54.6 V). Map totals: 175 stock, 8 custom, 10 n/a, 0 open. New joint picks: finger splay 8 x STS3215-C018 (12 V rail), neck roll RS03, girdle elevation 2 x RS04 + custom 3:1 stage, girdle protraction 2 x RS03, knee stage-2 release 2 x RS05.
- **Priced parts list (slot map section 8):** $31,784.67 = $29,344.67 stock list + $2,440.00 custom ESTIMATE; 12 lines unpriced (frame stock, covers, pad sensors, shunt, sheaths and tendon line, CAN cable, knee springs, small items). All actuators and servos: $23,238.58.
- **Basis correction:** the 6:42 AM PT re-based total of $29,198.84 counted the fingers, eyes and jaw ($1,143.66) twice; the corrected basis is $28,055.18.
- **Mass:** 112.42 kg (ESTIMATE), 12.42 kg over the 100 kg ceiling of Craig's 80-100 kg target. Sim at 112.42 kg (practice sets only): 5/5 verify checks, stand 19/19, flat 0/19, push 0/72 with the unchanged controller, same as B-lite; with the PR #51 re-tuned controller (RETUNE_BLITE) flat is 6/19, against 13/19 at 97.15 kg. Controller files not touched.
- **Needs Craig (design choices, not decided here):** keep or defer the later-phase girdle and neck-roll joints on the six-foot L (about 6.55 kg); the 18 V minimum vs the stepped-down 12 V finger and 6 V eye rails (recommended: keep the stepped-down rails, as the repo already does).
- For the fabricator: rating checks listed in the slot map section 6 (contactors, fuses, holders, XT90, disconnect, shunt, camera FOV, regulators, USB hub, reserve bank, regen clamp, PCM enclosure).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 8:05 AM PT — Six-foot L B-lite (97.15 kg) walking re-tune to 19/19: per-joint servo gains sized to the B-lite load (Craig's go 7:25 AM PT)

- `sim/mujoco/six_foot_retune.py` (opt-in): new `kpg_<group>` / `kvr` tokens; `RETUNE_BLITE` now sizes each leg joint group's gains to its B-lite load instead of one uniform multiplier: net over the rho-scaled gains kp x4 / kv x6 on hip yaw, knee and both ankle axes, hip roll x2.6 / x3.9, hip pitch x2 / x3 (the B-lite hip pitch carries about 0.85x its rho-scaled walking torque, hip roll 1.4x, knee 1.3x); swing-leg inverse-dynamics feed-forward 0.5 (model-based, follows the heavier legs); trunk-roll posture gain 0.8. Torque cap at ref stall x rho kept.
- B-lite flat practice (ROBUST + TUNE): 19/19 (was 13/19; seed3, seed7, knee_x0.99, knee_x0.985, mass_+6pct and friction_x0.65 now pass); end tilt 0.5-2.6 deg. Neighbouring settings score 18-19/19. 628.5 kg RETUNE6 19/19 and small L 18/19 re-run unchanged. MuJoCo ESTIMATES; no held-out set.

No approved spec changed with this entry.

## 2026-12-12, 8:10 AM PT — Six-foot L mass-reduction pass (stock swaps, Craig's standing auto-pick rule)

- **Goal:** the all-slots-filled six-foot L budgeted 112.42 kg (ESTIMATE), over Craig's 80-100 kg target. Rule: stock first; every swap meets its slot's scaled requirement, re-checked at a 100 kg basis (Jade's call, for margin).
- **Applied (recommended stock picks):** torso pitch X15-450 → MyActuator X12-320; torso roll, ankle roll x2 and girdle elevation x2 RS04 → CubeMars AK80-64; shoulder roll x2 and neck tilt RS03 → RobStride RS06; neck roll RS03 → RobStride RS00; cover shell 1.5 → 1.0 mm (Jade's call for Craig's review). Swaps -7.05 kg, +$3,104.50.
- **Correction:** Victron Orion-Tr 48/12-30 is 1.8 kg each per datasheet (was ESTIMATE 1.3 kg): +1.06 kg. Shank tube wall 2.0 → 2.25 mm at the 100 kg basis: +0.09 kg.
- **Result:** 106.53 kg (ESTIMATE), 6.53 kg over the ceiling. Priced list $34,889.17 ($32,449.17 stock + $2,440.00 custom ESTIMATE), from $31,784.67. At this mass B-lite falls short at: ankle pitch X15-450 (need 283.7 / 146.9 N·m vs 450 / 145); shoulder pitch RS03 (need 63.4 / 14.7 N·m vs 60 / 20).
- **Sim (practice sets only, torque cap at ref stall x mass ratio):** 106.53 kg: 5/5 verify, stand 19/19, flat 0/19, push 0/72 with the unchanged controller; flat 6/19 with the PR #51 RETUNE_BLITE controller (13/19 at 97.15 kg, 6/19 at 112.42 kg) and 18/19 with the PR #54 per-joint gains (19/19 at 97.15 kg). Controller files not touched.
- **Needs Craig (design choice, not decided here):** to reach 100 kg, defer the later-phase shoulder girdle (4 joints) and neck roll (101.43 kg) and hold out the PCM until a measured thermal need sizes it (98.74 kg, flat 14/19 PR #51, 18/19 PR #54). Recommended: both. Alternative: 13S6P instead of the PCM step (99.12 kg, about 57 min walking).
- **For the fabricator:** AK80-64 input window vs 54.6 V (fallback RS04); mounting and CAN mix for X12-320, AK80-64, RS06, RS00; 1.0 mm shell stiffness; harness gauges; end fittings to the actuator flanges. Details: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 9.

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, 8:55 AM PT — Six-foot L: scenario C adopted; 18 V rail question settled (Craig's standing rule: always the recommended option)

- **Adopted (recommended option, section 9.3 of `docs/overview/FULLSIZE_MASS_BUDGET.md`):** scenario C. The later-phase shoulder girdle (S31 elevation x2, S32 protraction x2) and neck roll (S25) are deferred to later phase, and the PCM brick (S75) is left out until a measured thermal need sizes it. The slots stay in the slot map, marked "deferred to later phase", not deleted.
- **Mass:** 98.74 kg (ESTIMATE), 1.26 kg under the 100 kg ceiling of the 80-100 kg target (was 106.53 kg after the mass pass, 112.42 kg with all slots filled).
- **Priced parts list:** $31,565.37 = $29,705.37 stock list + $1,860.00 custom ESTIMATE; -$3,323.80 from $34,889.17. Slot counts: 193 total = 170 stock, 7 custom placeholders, 10 n/a under 13S, 6 deferred to later phase, 0 open.
- **Sim at 98.74 kg (practice sets only):** 5/5 verify, stand 19/19, flat 0/19 and push 0/72 with the unchanged controller; flat 14/19 with the PR #51 RETUNE_BLITE controller, 18/19 with the PR #54 per-joint gains. Controller files not touched.
- **18 V decision (recommended option, same rule):** keep the STS3215 finger and splay servos on the stepped-down 12 V rails and the STS3032 eye servos on the 6 V buck. The 18 V minimum is met at the 54.6 V pack.
- **For the fabricator:** the scenario C build drops the girdle and neck-roll actuators and the PCM; harness node counts drop by 5 CAN nodes (prices not reduced). Earlier fabricator items in section 9.5 stand, except the RS00 neck-roll mount (deferred).

No approved spec of the small-scale sizes changed with this entry.

## 2026-12-12, about 10:50 AM PT — Six-foot L ankle clearance fix for scenario C (Craig's standing rule: always the recommended option)

The 133.7 mm walking overlap was measured with the RSU envelope (small-L J6248P cradles x k) on the 628.5 kg similarity model. The scenario C models (98.74 kg) had no ankle envelope. `sim/mujoco/six_foot_ankle_envelope.py` adds one at real part sizes: X15-450 166 x 69 mm, AK80-64 98 x 61.9 mm (+3 mm each), cranks, rods and lugs (ESTIMATE). The shapes are massless and contact-free, so the light-frame dynamics are unchanged. Clearance rule: 62.67 mm (20 mm x k). Controller: PR #54 RETUNE_BLITE, practice ROBUST + TUNE only (19 flat). All numbers are MuJoCo sim ESTIMATES; results in `sim/mujoco/results/six_foot_ankle_envelope.json`.

- **Before (motors on the inner face of the lower shank, symmetric heel lugs ±45 mm):** overlap 79.6 mm (gap -79.6 mm, motor to motor), flat 18/19.
- **Candidates:** moving the motors alone (X15-450 inline in the shank, AK80-64 on the outer face) leaves 17.3 mm, because the inner heel lug still sits inside the other foot's path. A wider stance with heel lugs at ±25 mm reaches 72.0 mm at +15 mm per side but flat drops to 17/19, and 79.1 mm at +25 mm per side drops it to 15/19. Rejected for the walking cost.
- **Pick (recommended: clears with margin, no walking cost, least mass):** ankle pitch X15-450 inline in the shank, centre 260 mm below the knee; ankle roll AK80-64 on the outer face of the shank, 230 mm below the knee; pitch rod lug 120 mm behind the ankle and 25 mm to the outer side of centre; roll rod lug on the outer side of the ankle (on the pitch axis, 90 mm out), roll crank about 0.6 x the lug lever. Walking gap: **83.2 mm** minimum on the passing runs, 75.5 mm including the failing run until it fell (rule 62.67 mm, margin +20.5 mm). Verify 5/5, stand 19/19, flat **18/19** (same as before; the fail is mass_+6pct, as in PR #57). Own-leg checks over the walking range all clear (thigh 131.9 mm, lugs 5.2 mm, motors to foot 69.4 mm).
- **Actuator load from the offset pitch lug (ESTIMATE, 98.74 kg basis):** the roll rod also carries 25/120 of the pitch torque. AK80-64 at 0.6:1: peak 79.2 of 120 N·m, continuous 41.5 of 48 N·m. X15-450 load is unchanged (263.2 / 136.2 N·m needed vs 450 / 145 N·m).
- **Mass and cost:** +0.09 kg (ESTIMATE, the longer heel post on both feet), giving 98.83 kg (ESTIMATE), under 100 kg. Stock $0.00. Custom: inside the existing ankle transmission ESTIMATES ($300.00 + $200.00), so the priced list stays $31,565.37.
- **Open (design):** the bare feet still overlap while walking (-49.4 mm, feet are not contacts in the sim). This is a step-width / foot-placement controller item, not an ankle part. At the extreme model ankle angles (pitch -30/+50, roll -35/+15 deg) the heel lug comes within -5.2 mm of the placeholder shank tube; the lower shank needs a taper there in detail design.
- **For the fabricator:** crank and rod-end sizes, the heel-post bracket, and checking rod-end loads (pitch rod up to about 2.2 kN, roll rod up to about 1.5 kN, ESTIMATE).

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-12, about 4:35 PM PT — Six-foot L lower-shank taper, ankle linkage and PCM estimate, scenario C (Craig's standing rule: always the recommended option)

Craig asked (voice, about 4:10 PM PT) for the next mechanical work: the lower-shank taper, the rod ends and linkage for the PR #58 ankle mounts, and the PCM brick (S75). Design picks only, stock first; nothing is ordered and nobody is contacted. Code: `sim/mujoco/six_foot_shank_taper.py`; results: `sim/mujoco/results/six_foot_shank_taper.json`; detail: `docs/overview/FULLSIZE_MASS_BUDGET.md` section 11. Practice sim sets only (ROBUST + TUNE, 19 flat), PR #54 gains, controller files not touched; no held-out set was used. All numbers are ESTIMATES unless sourced.

- **Taper (pick):** CF tubes 2 x 45 x 2.25 mm from the knee fitting to 170 mm below the knee (unchanged); 7075-T6 motor cradle 170-335 mm (two 5 mm cheek plates either side of the X15-450, 89.6 x 87.0 mm); 7075-T6 closed box, 3 mm wall, tapering from 76.0 x 80.0 mm at 335 mm to 56.0 x 58.0 mm at 430 mm; yoke around the ankle pitch bearings. Von Mises SF on yield at the sim peaks: cradle 3.04, taper box 7.26-9.70; CF tubes 3.47; ankle deflection 2.92 mm vs the 4.48 mm rule.
- **Motor move (part of the pick):** the PR #58 "-5.2 mm" was the heel lug against the X15-450 at full plantarflexion, not the shank. The X15-450 moves from 260 to 245 mm below the knee and 20 mm to the outer side: lug to motor +8.3 mm, lug to shank +6.7 mm over the full ankle range.
- **Linkage (stock first):** 8 x Aurora CW-M10 rod ends ($24.39, motion.com; 22.75 kN ultimate radial static), 4 rods cut from one M10 class 8.8 1 m rod ($15.20), 8 x 10 x 12 mm M8 shoulder screws ($3.10), M10 DIN 439 jam nuts (100-pack $22.08): +$257.20 stock. Cranks custom 7075-T6: pitch 120 mm (1:1), roll 54 mm (0.6:1). Sim peak rod loads (actuator-limited): pitch 3.88 kN, roll 2.48 kN (PR #58 had 2.2 / 1.5 kN from the required torque). Margins: rod ends SF 5.87 / 9.19; rod buckling SF 2.96 / 3.69 (full centres, conservative); cranks SF 2.22 / 2.03 on yield.
- **Mass and cost:** **99.96 kg (ESTIMATE)**, +1.13 kg from 98.83 kg, 0.04 kg under the 100 kg ceiling; the sim model now carries the design masses. Priced list **$31,822.57** ($29,962.57 stock + $1,860.00 custom ESTIMATE), +$257.20 from $31,565.37; the S05 / S06 custom ESTIMATES are kept for the cranks and brackets.
- **Sim at 99.96 kg:** verify 5/5, stand 19/19, **flat 18/19** (fail seed4). Leg-to-leg envelope gap 73.9 mm on the passing runs (rule 62.67 mm; was 83.2 mm). Same geometry at the old masses: 18/19 and 86.3 mm, so the drop comes from the heavier legs changing the gait, not the geometry. Foot-to-foot gap -44.6 mm (was -49.4 mm): still a foot-placement controller item, not fixed here.
- **PCM (S75), thermal ESTIMATE:** torso heat 79.4 W standing, 103.2 W walking; one-lump skin model with the torso's thermal mass: no trip (39 °C inner skin) within the 30 min session at 20 or 25 °C rooms. A need appears only in warm rooms (walking 0.27 kg at 30 °C, 0.73 kg at 35 °C). **Not slotted**; S75 stays deferred, and the real bench measurement is logged for the fabricator.
- **New flag (design, not decided here):** the sim walking duty on the torso-mounted RS03s (shoulder pitch RMS 37.8-39.6 N.m, hip yaw 25.9-26.4 N.m) is above the RS03's 20 N.m continuous rating; it is an arm / hip-yaw duty or actuator-pick item, not a PCM item.
- **Mass margin:** 0.04 kg under the ceiling. Any later addition needs a trim elsewhere.
- **For the fabricator:** X15-450 output flange and the crank hub; cradle bolting and the AK80-64 standoff; ankle pitch bearings; rod-end thread engagement and jam-nut torque; real part masses; heel post and lug brackets; the torso heat bench measurement (30 min walking session at a known room temperature, PCM out).

No approved spec of the small-scale sizes changed with this entry.


## 2026-12-12, about 5:20 PM PT — Six-foot L decoupled from the small-scale files, D1–D4 (Craig's go, 4:39 PM PT; recommended options)

Craig approved decoupling the active six-foot L code, tests and data from the small-scale files so they can be retired later. **Nothing small-scale was moved, retired or changed.** Options taken (recommended): decouple now, keep the walking controller (`sim/mujoco` w3 / w4 / dcm_walk / eval_sets8 and the rest of its closure) as a shared core, keep the small-L k = 1 controller regression check, drop the RSU 628.5 kg measurement path (D5; stopped, see below), leave the bench docs and the README headline scale untouched.

- **D1 (PR #60):** `sim/unit1_L_fullsize_6ft_base.json`, a frozen small-L base snapshot copied from `sim/variants.py` at 0ccfcc0; `test/sim/test_unit1_L_fullsize_6ft.py` checks against it and no longer imports `sim/variants.py`.
- **D2 (this entry):** `sim/unit1_L_fullsize_6ft.json` provenance strings now name the frozen snapshot instead of `sim/variants.py`, `sim/actuator_sizing_literal.py`, `bom/power_6s.py` and `sim/custom_model.json`. Every number and non-string field is byte-for-byte the same value (checked field by field).
- **D3 (PR #61):** `sim/mujoco/models/small_L_pass8/` is a byte-identical repo copy of the small-L pass-8 clrfull root. It is the default source of `sim/mujoco/six_foot_retune.py` build() and of the k = 1 regression.
- **D4 (PR #62):** `sim/mujoco/models/six_foot_L_scenarioC/` is a byte-identical repo copy of the scenario C light-frame root. It is the default SRC_ROOT of `sim/mujoco/six_foot_ankle_envelope.py` build; the PR #58 pick and the PR #59 taper models rebuild byte-identically from it.
- **Sim check (practice sets only, eval_sets8 ROBUST + TUNE; no held-out set run):** per-run identical to the committed results. Scenario C: verify 5/5, stand 19/19, flat 18/19, 98.74 kg sim mass. Shank taper: verify 5/5, stand 19/19, flat 18/19, 99.96 kg. Small-L k = 1 regression: 18/19 on the built root.
- **D5 stopped, not landed:** dropping the RSU gap probe from `sim/mujoco/six_foot_retune.py` (static ghost shapes kept, so built models stay byte-identical, checked at k = 1 and k = 1830/584) leaves the six-foot scenario C and taper results alone (their roots carry no RSU shapes), but it changes the small-L k = 1 regression: still 18/19 with the same pass/fail per run, but clear_mm moves by 0.1 mm in 6 of 19 runs (the probe's mid-step kinematics refresh feeds the stage-clearance reading). Under the "identical per run" rule it stopped there. The six-foot path still imports `rsu_ankle` for that probe; the D7 guard test will list it as the one known pending edge. Craig's call: accept the 0.1 mm shift and land D5, or keep the probe.
- **Jade's call for Craig's review:** the committed model files match the `sim/mujoco/.gitignore` pattern `unit1_*.xml` / `unit1_*.meta.json` (meant for generated models). They are tracked, so git and CI see them, but a local `git status` does not show them as new.

No approved spec of the small-scale sizes changed with this entry.
