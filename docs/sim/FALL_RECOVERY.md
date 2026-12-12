# FALL_RECOVERY.md — foundational fall-recovery / get-up skill set (spec, walk pass 8)

*Jade, Dec 11 2026, written after Craig's 4:06 PM PT brief. Spec and docs only: nothing here has been trained, tuned or simulated. Linked from `docs/sim/WALK_MODE_PASS8.md` section 8. **Every number is an ESTIMATE unless it says otherwise.** The geometry and actuator figures are read from the committed sim model (`sim/mujoco/build_model.py`, `sim/mujoco/servos.py`, full silicone body, `clrfull` ankle model); the torque and impact figures are hand calculations from those, not sim runs. No approved spec changed.*

## 1. Purpose, ordering and dependencies

- **Three reusable primitives,** chained into one recovery:
  1. **Fall cushioning** (§3): spread the impact over several body surfaces.
  2. **Roll-over, supine to prone** (§4): turn from the back onto the belly.
  3. **Self-rise** (§5): knees → half-kneeling lunge → stand (momentum rise at every size except S; squat-to-stand stays an allowed path at S).
- **Chain:** cushion → (roll-over if supine) → knees → lunge (or squat at S) → stand → hand off to the 3 s stand check and the pass-8 continuous stabilizer.
- **Ordering (Craig 4:06 PM PT):** these primitives are **prerequisites for any future sparring or dynamic-movement work**. They are trained as foundational skills **before** any dynamic movement. No sparring, jumping, running or other dynamic-movement training starts until the self-rise chain passes its one-shot validation (§6).
- **Depends on:**
  - the pass-8 stabilizer and its measured-state estimates (IMU-fused, gravity-referenced attitude; measured DCM), `docs/sim/WALK_MODE_PASS8.md` §2.1;
  - the 3 s stand rule (same doc, §2.3);
  - the committed set discipline of `sim/mujoco/eval_sets8.py`.
- **Model limits that shape the spec** (read from the sim model):
  - no spine or waist joint: the trunk is one rigid body, so rolling and sitting up come from the hips, shoulders and arms;
  - no neck fall protection beyond neck tilt (±45°) and head yaw;
  - knee flexion 0–135° (the 135° seated-crouch pad, `docs/mechanical/KNEE_PAD.md`);
  - hip pitch −91° to −103° (flexion) to +30° (extension), per size.

## 2. Actuators and geometry used below

| Joint | Actuator (current) | Stall N·m | Continuous / rated N·m |
|---|---|---|---|
| Hip pitch, shoulder pitch / roll | MX-64AT | 5.72 | ≈ 1.14 (20 % of stall) |
| Hip roll | XM540-W270-T | 10.27 | ≈ 2.05 |
| Hip yaw, shoulder yaw | XM430-W350-T | 3.93 | ≈ 0.79 |
| Knee | CubeMars AK45-10 | 7.0 peak | 2.5 rated |
| Ankle pitch / roll (recovery spec) | Parallel DAMIAO RSU ankle, front-stacked DM-J6248P pair, 4 mm cranks, all six sizes (Craig 4:21 and 4:28 PM PT) | pitch 60.1–76.2 neutral / 39.4–55.2 worst pose; roll 43.7–55.4 neutral / 34.3–44.1 worst pose (`docs/mechanical/PARALLEL_ANKLE_RSU.md` §5, J6248P table) | — |
| Ankle pitch / roll (interim placeholder only) | STS3250, interim placeholder actuator until the DAMIAO parts arrive | 4.90 (pitch 11.65 with the 2.5:1 stage in the walk sim model) | 1.57 |
| Elbow | STS3250 | 4.90 | 1.57 (16 kg·cm) |
| Forearm roll, wrist | STS3032 | 0.44 | 0.15 |

**Ankle assumed (Craig 4:28 PM PT, pick 3):** the recovery spec assumes the **parallel DAMIAO RSU ankle with the front-stacked DM-J6248P at all six sizes**, with the 4 mm cranks, and the kneel pad over the front motor bays at M, HD-M, L and HD (Craig 4:21 PM PT, `docs/mechanical/PARALLEL_ANKLE_RSU.md` §18). The STS3250 stays the **interim placeholder actuator only**. The RSU ankle gives about 40–57 N·m pitch and 27–39 N·m roll per size on the brief's figures; the §5 table of that doc gives worst-pose 39.4–55.2 N·m pitch and 34.3–44.1 N·m roll. Either way the ankle is far above the STS3250 and is not a recovery shortfall. The walk sim still runs the serial ankle model, so a recovery sim needs an RSU ankle model or a torque-limit stand-in (open, B24).

| Size | Sim mass kg | Upper arm mm | Forearm mm | Thigh = shin mm |
|---|---|---|---|---|
| S | 15.52 | 110 | 146 | 110 |
| HD-S | 17.57 | 118 | 155 | 118 |
| M | 17.64 | 126 | 154 | 126 |
| HD-M | 20.45 | 135 | 162 | 135 |
| L | 20.43 | 143 | 161 | 143 |
| HD | 21.84 | 143 | 166 | 143 |

## 3. Primitive 1 — fall cushioning

### 3.1 Entry, exit

- **Entry:** any state in which the gait, the stabilizer or the stand detects a fall (§3.2). The robot may be walking, turning, standing or mid-stop.
- **Exit:** the robot is at rest on the floor (CoM speed < 0.05 m/s and angular rate < 10°/s for 0.5 s, proposed thresholds) in one of the landing postures of §3.3, or the abort state of §3.6.

### 3.2 Fall detection triggers (proposed thresholds, ESTIMATE; to be set on practice falls only)

All triggers use measured state only: the IMU (accelerometer + gyro), the stabilizer's gravity-referenced attitude estimate, joint encoders and the stabilizer's measured DCM.

1. **Capture-point trigger (early):** the measured DCM leaves the reachable step region. The DCM is outside the support hull plus the largest step the swing leg can make in the remaining swing time, given joint speed limits. This is the earliest trigger, so the arms have time to move.
2. **Tilt trigger:** the stabilizer's attitude estimate exceeds 20° from upright, **and** the tilt rate is growing.
3. **Free-fall trigger:** the accelerometer norm stays below 0.5 g for more than 60 ms.
4. **Impact trigger:** the accelerometer norm exceeds 2.5 g, or a joint torque jumps past its limit. This confirms contact and switches to the compliance phase.

- The fall direction is the horizontal direction of the measured DCM relative to the support hull: forward, backward, left or right.
- On a trigger:
  - the gait and the step adjustment stop;
  - the arms and the neck go to the target posture for that direction;
  - the leg compliance drops (§3.4).
- The trigger must fire at least 150 ms before first contact for the arms to reach the posture (ESTIMATE, from arm travel at servo no-load speed; to be checked in sim).

### 3.3 Target contact postures

The goal is to land on several padded surfaces at once, never on one hard point (a knee cap, an elbow tip, the head or the pod).

| Fall | Target posture | Contact points (target ≥ 3 at once) |
|---|---|---|
| **Forward** | Arms swing forward and down, elbows bent about 90°, forearms turned so their flat inner side faces the floor; knees flex toward the 135° crouch; neck tilt tucks the chin | Both forearms, both knees (knee pads), then the torso front / thighs |
| **Backward** | Hips and knees flex so the robot sits down onto the buttocks; arms go back and out with elbows bent, forearms and palms behind the hips; chin tucked | Buttocks / rear pod underside, both forearms or hands behind, then the back |
| **Side (left / right)** | The lower arm goes out and down with the elbow bent, forearm along the floor; the lower hip and knee flex; the upper arm crosses the chest | Lower forearm, lower hip / thigh side, lower shin side |

- Contact surfaces should be the silicone skin and pads. The knee pad (`docs/mechanical/KNEE_PAD.md`) is drawn for the crouch stop, not for falls. Whether the forearm, buttock and hip sides carry enough silicone for impact is **not checked**. **Required step (Craig 4:28 PM PT, pick 5):** check the silicone thickness on the forearms, buttocks and hip sides for impact **before** sim contact tuning. The physical thickness check and any padding are **for the fabricator**.
- **Head rule:** no posture may put the head in contact first. The neck tucks the chin in forward falls and holds the head off the floor in backward and side falls.

### 3.4 Compliance and damping at impact

- **Arms:** from the impact trigger, the shoulder pitch / roll and the elbow switch to a low-gain, damped mode:
  - position gain about 20–30 % of the standing gain (proposed);
  - damping sized so the arm yields over 30–60 mm of forearm travel (proposed).
  - Torque limits stay at or below the continuous rating where possible, so the joint back-drives instead of holding rigid.
- **Legs:** the knee (AK45-10, torque-controlled) and the hips go to low impedance. The knees flex toward the crouch to absorb energy instead of locking.
- **Timing:** compliance starts at the impact trigger and is held until the body is at rest. Then the joints return to position control for the roll-over or the rise.
- **Servo caveat:** the bus servos (MX-64AT, STS3250) are position servos. True low impedance needs a torque or current limit plus a low position gain, and back-driving through their gearboxes. Whether they can yield fast enough is **unverified** (sim and bench, open).

### 3.5 Per-size impact and torque limits (hand-calculation ESTIMATES)

Assumptions:
- the CoM falls from about hip height (thigh + shin, 2 × thigh length) with no initial speed;
- impact speed v = √(2gh);
- the peak force is m·v² / (2·d) + m·g, for a stopping distance d of 40 mm (stiff landing) or 80 mm (compliant landing with skin and yielding joints).

| Size | Mass kg | Fall height m | v m/s | Peak force, d = 40 mm (N, × body weight) | Peak force, d = 80 mm (N, × body weight) | Provisional per-contact limit (adopted) |
|---|---|---|---|---|---|---|
| S | 15.52 | 0.220 | 2.08 | 990 (6.5 ×) | 571 (3.8 ×) | ≤ 4 × body weight per contact, ≤ 8 × total |
| HD-S | 17.57 | 0.236 | 2.15 | 1189 (6.9 ×) | 681 (4.0 ×) | same |
| M | 17.64 | 0.252 | 2.22 | 1263 (7.3 ×) | 718 (4.1 ×) | same |
| HD-M | 20.45 | 0.270 | 2.30 | 1555 (7.8 ×) | 878 (4.4 ×) | same |
| L | 20.43 | 0.286 | 2.37 | 1633 (8.2 ×) | 917 (4.6 ×) | same |
| HD | 21.84 | 0.286 | 2.37 | 1746 (8.2 ×) | 980 (4.6 ×) | same |

- **Adopted (Craig 4:28 PM PT, pick 2):** ≤ 4 × body weight per contact and ≤ 8 × total are the **provisional sim limits**. They are not computed allowables. The structural and servo-gear impact allowables are not in the repo.
- With three or more contacts, the per-contact force is roughly the total divided by the number of contacts, if the contacts share the load. That sharing is the point of the postures.
- **Joint torque at impact (ESTIMATE):** a landing on a bent arm with the forearm near horizontal puts a large share of the impact force on the elbow and shoulder. At 3–4 × body weight per arm, the elbow torque can exceed the STS3250 stall (4.90 N·m) at every size. So the arms must **yield** (low impedance), not brace. A braced arm is a failure mode (§3.6).

### 3.6 Failure and abort

- **Trigger missed** (contact before the posture is reached): go straight to compliance and record a late trigger.
- **Braced arm or locked knee at impact** (joint torque above stall, or a joint speed reversal): record a hard landing.
- **Head contact first:** the run fails, whatever else happens.
- **Not at rest after 5 s:** hold compliance and retry the posture once. After that, go limp-damped and report "needs help".
- **Abort never powers off mid-motion** unless the firmware safety path asks for it. The existing firmware lowers the robot to the 135° seated crouch and cuts power (`docs/mechanical/KNEE_PAD.md`); recovery must hand back to that path on a safety fault.

### 3.7 Hand-off to the next primitive

After rest, classify the resting pose from the gravity-referenced attitude:
- **prone** (face down, pitch ≈ +90°): go to self-rise at the "prone" entry (§5);
- **supine** (face up, pitch ≈ −90°): go to roll-over (§4);
- **side:** roll to prone with the roll-over primitive's side-roll step;
- **seated** (pelvis down, trunk near upright): go to self-rise at the "seated" entry.

## 4. Primitive 2 — roll-over, supine to prone

- **Entry:** at rest, supine or on a side.
- **Exit:** at rest, prone, with the arms beside the chest ready for the push to the knees.
- **Motion** (no spine joint, so the roll is driven from the hips and shoulders):
  1. Bend both knees and the hips, feet flat or on their sides, to shorten the body.
  2. Throw the arms and the bent legs toward the roll side to start the roll (angular momentum).
  3. Let the body roll over the side, with the lower arm and the lower hip as the contact surfaces. This is the side-fall cushioning posture, reused.
  4. Land prone on the forearms, chest and thighs: several contacts, as in §3.3.
- **Joints:** hip yaw / roll / pitch, knee, shoulder pitch / roll / yaw, elbow. The arms give the momentum, so their torque demand is low (moving their own mass). The hip roll carries the leg swing.
- **Torque check (ESTIMATE):** swinging one leg (about 0.18 of body mass, human-proportion ESTIMATE) about the hip is well below the hip stall at all sizes. The limit is speed and momentum, not torque.
- **Success:** prone at rest within 6 s, no head contact, peak contact force within the §3.5 limits.
- **Failure / abort:**
  - stuck on the side after 2 attempts: try the other roll direction once;
  - still stuck: report "needs help".
- **Hand-off:** to self-rise at the prone entry.

## 5. Primitive 3 — self-rise

### 5.1 Entry, exit

- **Entry:** at rest, prone, seated, or on the knees.
- **Exit:** standing, handed to the 3 s stand check with the stabilizer on. Pass = the 3 s stand rule of pass 8 (no fall, end tilt ≤ 10°).

### 5.2 Phases

1. **To the knees.**
   - From prone: push the torso up with both forearms and hands, draw the knees under the hips, and come to a kneeling or all-fours pose.
   - From seated: roll to the side or forward onto the knees.
2. **Kneeling and the half-kneeling lunge.** From kneeling, bring one foot forward into a half-kneeling lunge and plant it flat.
   - **Kneeling contact:** at M, HD-M, L and HD the kneeling shin bears on the **kneel pad over the front motor bays** of the RSU ankle (Craig 4:21 PM PT), not on the bare bays. At S and HD-S no kneel pad was specified; the front-stacked J6248P bays are there too, so whether those sizes need the same pad is open (B24).
3. **Rise to stand.**
   - **HD-S, M, HD-M, L and HD: momentum rise (Craig 4:28 PM PT, pick 1).** Push up out of the half-kneeling lunge with the front leg, with both hands or forearms pressing on the thighs for support, and use the upward momentum to carry the body through the deep-knee range where the quasi-static knee torque is over the AK45-10 peak. Bring the rear foot forward and stand.
   - **S:** squat-to-stand stays an allowed path (bring the rear foot forward into a squat, then extend), as is the momentum rise.
   - The stabilizer comes on from the moment both feet carry the weight.

### 5.3 Joints and torque needs against the current actuators (ESTIMATES)

**Squat-to-stand knee torque, hand calculation.** Assumptions:
- equal thigh and shin;
- hips over the ankles;
- both legs share the load;
- quasi-static.

Each knee then carries about ½·m·g·L·sin(φ/2), with φ the knee flexion and L the thigh length.

| Size | Knee at 90° flexion N·m | Knee at 120° flexion N·m | AK45-10 peak 7.0 N·m | Share of peak at 90° / 120° | Against 2.5 N·m rated (90°) |
|---|---|---|---|---|---|
| S | 5.9 | 7.3 | 7.0 | 0.85 / 1.04 | 2.4 × |
| HD-S | 7.2 | 8.8 | 7.0 | 1.03 / 1.26 | 2.9 × |
| M | 7.7 | 9.4 | 7.0 | 1.10 / 1.35 | 3.1 × |
| HD-M | 9.6 | 11.7 | 7.0 | 1.37 / 1.68 | 3.8 × |
| L | 10.1 | 12.4 | 7.0 | 1.45 / 1.77 | 4.1 × |
| HD | 10.8 | 13.3 | 7.0 | 1.55 / 1.90 | 4.3 × |

- **Shortfall:** only S stays under the AK45-10 peak at 90°, and only just. **Every size except S is over peak at 90°, and all six are at or over it at 120°.** The large sizes (HD-M, L, HD) need 1.4–1.9 × peak. The knee spring (0.95–1.15 N·m at the seated crouch) gives back a little, not enough.
- This matches the known stance torque saturation of the walking passes.
- **Arm push-up from prone (ESTIMATE):** with about half the body weight on the arms and a lever of half the arm length, the shoulder torque is about 9.7 (S) to 16.6 (HD) N·m per arm, against 5.72 N·m stall. A straight-arm push (load along the arm) needs much less. So the rise from prone should keep the arms as struts, or use the forearms only to get to all fours.
- **Hip pitch** (MX-64AT, 5.72 N·m) in a deep squat is of the same order as the knee torque, so it is also over stall at the large sizes (ESTIMATE).
- **Chosen (Craig 4:28 PM PT, pick 1): the momentum rise from a half-kneeling lunge with arm support on the thighs**, at every size except S.
  - Craig framed it as "M size and up". The table above shows HD-S at 7.2 N·m at 90°, also over the 7.0 N·m peak, so HD-S uses it too. **Craig approved extending the momentum rise to HD-S (Jade's call confirmed), approved 5:03 PM PT, size name confirmed 5:05 PM PT; resolved.**
  - Whether the momentum rise keeps the knee, and the hip pitch, within peak through the motion is **not yet simulated**; it is the first question of the self-rise sim test (§6).

### 5.4 Failure and abort

- **Knee or hip torque at its limit for more than 0.5 s** without rising: stop pushing, lower back to the knees in a controlled way, and retry once with the other leg leading.
- **Tip during the rise:** go back to cushioning (§3) if the tilt passes the fall trigger.
- **Two failed attempts:** sit down in a controlled way and report "needs help".
- **Stand reached but the 3 s stand check fails:** the stabilizer keeps acting; count it as a failed rise.

## 6. Sim success criteria and test plan (data hygiene per Craig's rule)

### 6.1 Success criteria (per size)

| Primitive | Pass |
|---|---|
| Cushioning | ≥ 3 contacts share the impact; no head contact first; peak total contact force ≤ 8 × body weight and per contact ≤ 4 × (provisional sim limits, adopted); joint torques at impact ≤ stall (joints yield); at rest within 3 s of contact |
| Roll-over | Prone at rest within 6 s; no head contact; impact limits as above |
| Self-rise | Standing within 20 s of the rise start; then the 3 s stand check passes with the stabilizer on |
| Full chain | From a fall during walking or standing: cushion → (roll-over) → rise → 3 s stand passes |

### 6.2 Sets (to be committed before any training, like `sim/mujoco/eval_sets8.py`)

- **Practice falls (training):**
  - pushes to the pelvis in 8 directions, 2 magnitudes;
  - falls from walking at 3 gait phases;
  - the eval_sets8 ROBUST + TUNE perturbations;
  - FLOOR_TUNE floors.
- **Held-out (one-shot validation, run once after the picks are frozen):**
  - fall poses and seeds not in practice: new push directions between the practice ones, new magnitudes, mid-turn falls;
  - eval_sets8 HOLD + FRESH perturbations;
  - FLOOR_EVAL floors.
- **Resting-pose starts for the rise:** prone, supine, left side, right side, seated, kneeling, each with small pose noise from fixed seeds. Practice and held-out noise seeds are disjoint.
- **Never** tune or select on the held-out falls, poses or seeds.

### 6.3 Test order

1. Cushioning alone, from standing pushes.
2. Cushioning from walking and turning falls.
3. Roll-over from supine and side starts.
4. Self-rise from each resting pose.
5. The full chain from falls.
6. One-shot held-out validation of the chain.

Report per size: success share, peak contact forces, peak joint torques against stall, time to stand.

## 7. Open torque shortfalls (flags)

- **Rise strategy chosen:** momentum rise from a half-kneeling lunge at HD-S, M, HD-M, L and HD; not yet simulated.
- **Squat-to-stand knee:** over the AK45-10 peak at every size except S at 90°, and at all sizes at 120°. HD-M, L and HD need 1.4–1.9 × peak (ESTIMATE).
- **Hip pitch in the deep squat:** of the same order, over the MX-64AT stall at the large sizes (ESTIMATE).
- **Arm push-up from prone:** over the shoulder stall if the arms are bent (ESTIMATE); use strut postures.
- **Impact on a braced arm:** the elbow can exceed the STS3250 stall; compliance is required.
- **Servo compliance:** back-driving the bus servos fast enough at impact is unverified.

## 8. Picks for Craig — all five approved (Craig, 4:28 PM PT, Dec 11 2026)

1. **Rise strategy: (a), the momentum rise from a half-kneeling lunge with arm support on the thighs.** Applied at every size except S; squat-to-stand stays an allowed path at S. Extending it to HD-S (7.2 N·m at 90°, over the 7.0 N·m peak) was a Jade's call for Craig's review. **Craig approved extending the momentum rise to HD-S (Jade's call confirmed), approved 5:03 PM PT, size name confirmed 5:05 PM PT; resolved.**
2. **Impact limits:** ≤ 4 × body weight per contact and ≤ 8 × total, adopted as provisional sim limits.
3. **Ankle:** the parallel DAMIAO RSU ankle with the front-stacked DM-J6248P at all six sizes (Craig 4:21 PM PT: J6248P at S and HD-S too, kneel pad over the front motor bays at M through HD, 4 mm cranks). This differs from the earlier recommendation (the serial STS3250 + 2.5:1 stage). The STS3250 stays the interim placeholder actuator only. The kneeling phase loads the kneel pad over the motor bays.
4. **Ordering:** confirmed. No dynamic-movement or sparring training starts before the full recovery chain passes its one-shot validation.
5. **Padding:** required. Check the silicone thickness on the forearms, buttocks and hip sides for impact before sim contact tuning; the physical check is for the fabricator.
