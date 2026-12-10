# TOE_TENDON_REDESIGN.md — A tendon that reacts on the shank and unloads the ankle

Written 2026-12-10, about 12:50 AM PT. Craig approved at 12:08 AM PT redesigning the toe tendons so that they take load off the ankle, as part of the sim step 5 fix. Study script: `sim/toe_tendon_study.py`. Raw sim rows: `sim/toe_tendon_results.json`. Drop-in sim parameters: `sim/toe_tendon_params.json`. Parts drawn: `cad/toe_tendon_spring.scad`. Tests: `test/test_toe_tendon.py`.

All sim numbers are **ESTIMATES**: MuJoCo, stock STS3250 ankle, realistic sensing, the step 2 balance controller, high mass unless noted, and no bench data. The models were built at commit 4920ccc, the step 3 ankle-study commit, so the "before" rows reproduce `sim/mujoco/ankle_study.md` section 4 (stock). Nothing under `sim/mujoco/`, `firmware/` or the mass budget is changed here. The sim job owns those files and is running step 5.

## 1. Verdict

- **Chosen (Jade's call for Craig's review):** option (c), a **passive spring line per foot**.
  - The line is anchored through a spring on the **shank**.
  - It crosses the ankle behind the pitch axis over an idler coaxial with that axis, with a **12.0 mm** moment arm.
  - It runs along the roll axis through the heel and ends under the **forefoot at the MTP line**.
  - At the settled stance it carries **40.75–54.32 N**, which is **0.489–0.652 N·m** of plantarflexion (0.040 N·m per kg of robot).
- **Result:** the sustained ankle-pitch load meets Craig's 1.05 N·m bar at every size.
  - Before: **0.90 / 1.06 / 1.08 / 1.32 / 1.38 / 1.49 N·m** at S / HD-S / M / HD-M / L / HD.
  - After: **0.53 / 0.66 / 0.69 / 0.86 / 0.90 / 0.98 N·m**.
  - Quiet stand alone, at HD-M / L / HD: **1.14 / 1.17 / 1.24 → 0.52 / 0.55 / 0.60 N·m**.
  - Nothing falls. Push tolerance is unchanged within the bisection step.
- **The ten toe servo loops are not changed.** The same servos, Bowden sheaths, spools, IDs and firmware toe logic stay. The toe servos' load is unchanged: RMS 0.39–0.56 × rated.
- **Cost:**
  - The swing ankle now holds the spring: **0.53–0.79 N·m RMS** (0.34–0.50 × rated), up from 0.02–0.07 N·m.
  - About **49 g per robot** (ESTIMATE).
  - The spring has **no home in the drawn shank yet** (section 5).
  - Both are listed under "Needs Craig's OK" (section 9).
- **Not fixed by this:** the weight-shift **roll** RMS (1.12–2.32 N·m) is untouched. It is the step 5 double-support controller item.

## 2. Why today's tendons cannot unload the ankle

Each toe has its own MTP joint, one Feetech STS3032 per toe on the shin, a 5 mm spool, and a closed tendon loop in Bowden sheaths whose ends sit on the foot (`docs/SCALE.md` option B). The sheath pushes on the foot exactly as hard as the line pulls on the toe, so the tendon force is internal to the foot and toe. It can move the centre of pressure forward past the MTP line, but it cannot put a moment across the ankle.

In step 3 the +5–10 % pitch "offload" with toes on came from better CoP control, not from load sharing (`docs/DECISIONS.md`, step 3). For quiet stand the ankle must supply m·g·(x_CoM − x_ankle) whatever the toes do.

A tension T that runs from the **shank** to the foot behind the pitch axis at arm r_a adds a plantarflexion moment T·r_a. The ankle servo then supplies the remainder. This is the human long toe flexors' trick (flexor hallucis longus passes behind the ankle).

## 3. Options compared

### 3.1 In the sim (S, M, HD; pitch RMS in N·m)

Rows are from `sim/toe_tendon_results.json`. "Toe servo RMS" is the servo-side torque: the joint torque × 5 mm spool ÷ (channel × 0.889 sheath efficiency). The STS3032 rated torque is 0.147 N·m, and Craig's 0.67 × is 0.098 N·m.

The full set of generated tables is in section 7. The first of them is this comparison.

**(a) Toe servos with their loops crossing the ankle (biarticular).**
- **Routing:** each toe's closed loop runs flexor behind and extensor in front of the ankle at equal arms r_a = k·r_m, so the loop length is kept. The toe servos already sit on the shin, so no servo moves. The tendon gives k × the toe joint torque as ankle plantarflexion.
- **Quiet stand:** it works, 1.24 → 0.69 N·m at HD with k = 3.
- **With the existing controller it fails Craig's margins:**
  - The one-leg hold gets worse at S and M: 0.65 → 1.76 and 0.72 → 1.50 N·m. The balance controller's toe curl now also pushes the ankle, and the ankle servo ends up working against the tendon.
  - The toe servos reach 0.157–0.205 N·m RMS, above their 0.147 N·m rating.
  - An allocator that hands half the ankle demand to the toes fixed the toe load but made M's quiet stand unstable (51.6 mm/s sway).
  - Taking the toe compensation from the measured ankle angle instead of the reference gave 9.3–10.2 mm/s sway.
- **Coupling:** the toe angle is tied to the ankle at k rad per rad unless the spool follows every ankle move: 1.62–2.11 servo turns per ankle turn, and 176–228° of the STS3032's 360° spool range.
- **Verdict:** it is a controller co-design, not a drop-in. **Rejected for now**, and kept on file as the higher-performance path for a later controller.

**(b) One shared shin servo per foot driving all toes through a whiffletree.**
- At Craig's margin one STS3032 gives 17.4 N of line tension, which is **0.209 N·m** at the ankle. HD-M, L and HD need 0.27–0.44 N·m (section 7).
- Replacing the five toe servos would break the extremity lock of one actuator per toe (`docs/SCALE.md`). Adding a sixth servo per foot adds 20.6 g, a bus ID and a heat source for less offload than the spring.
- **Rejected.**

**(c) A passive spring in the flexor path.**
- No actuator, no heat and no controller change. The firmware only feeds forward the known spring moment.
- It meets the bar at every size in every sustained case, and it also cures HD-S's borderline sway: 4.87 → 1.60 mm/s.
- Two insertions were simulated:
  - **On the toes through a whiffletree:** a true toe flexor. Stance toe load falls to 0.03–0.06 N·m, but the toe servos hold 0.05–0.07 N·m in swing, and each toe needs a sixth line anchor in a 9 mm × s toe.
  - **On the forefoot plate:** no toe change at all.
- Both meet the bar at every size. Their stand and weight-shift results agree within 0.06 N·m. The one-leg hold is 0.07–0.13 N·m lower with the forefoot insertion at S, HD-S, M and HD-M. **Forefoot insertion is the conservative pick.** Toe insertion is a design question for Craig (section 9).

### 3.2 Preload and rate sweep (option (c), forefoot, r_a 12 mm; rows in the results file)

| Preload | HD weight-shift pitch RMS | HD one-leg swing-ankle hold RMS | Verdict |
| :--- | ---: | ---: | :--- |
| 0.030 N·m/kg | 1.10 | 0.63 | misses the bar at HD |
| **0.040 N·m/kg (chosen)** | **0.98** | **0.79** | meets at every size, 7 % margin at HD |
| 0.050 N·m/kg | 0.89 | 0.95 | more margin, more swing load |

- **Spring rate barely changes the ankle numbers:** 1.5 vs 3 N/mm moves them by 0.02 N·m or less.
- **But a stiffer spring steadies HD-S** (high mass, three noise seeds each):
  - 1.5 N/mm: 4.13–4.25 mm/s against the 4.54 bar.
  - 3 N/mm: 1.56–1.60 mm/s.
  - Before the spring: 4.73–4.87 mm/s.
- **3 N/mm is the design value.**

## 4. The chosen design

### 4.1 Routing (left foot; right is the mirror)

1. **Spring on the shank.** The spring is a bought part, TBD. Its upper hook hangs from the **slider** of the **tensioner** (`part="tensioner"`, `"slider"`), which is bolted to the back of the shank with 2 × M3.
   - An M3 screw moves the slider through 10 mm to set the preload: ±5 mm of line, or ±15 N at 3 N/mm.
   - A preload of zero gives back today's behaviour.
2. **Line down the back of the leg** to the **idler** (`part="idler"`), which is coaxial with the ankle **pitch** axis.
   - The idler is a printed pulley on its own 688ZZ, with the line centre at **r_a = 12.0 mm**. The groove bottom is 11.6 mm and the flanges 14.0 mm, so the flange stands 2.0 mm above the line centre and keeps the line in place.
   - Because the idler is coaxial with the axis, the moment arm is exactly 12.0 mm at every pitch angle.
   - Placement (Jade's call): **medial**, on an 8 mm extension of the cradle's medial stub, outboard of the fork's medial arm (`docs/ANKLE_JOINT.md` section 1). It reuses the existing stub, so no new shaft is needed.
3. **Fairlead 1 on the cradle** (`part="fairlead"`), in the idler's plane below the pitch axis. The idler-to-fairlead segment lies in a plane at right angles to the pitch axis, which keeps the arm exactly r_a.
4. **Fairlead 2 on the cradle**, on the roll-axis line just behind the rear roll arm. The segment between the two fairleads is fixed in the cradle, so pitch does not change it.
5. **Through the heel base's rear 8 mm stub along the roll axis.** The stub needs a **2.0 mm axial bore**, which is the ankle job's part.
   - A line lying on the roll axis does not change length with roll, so roll has no first-order coupling and no moment from the line.
   - Bench TT3 checks the second-order remainder.
6. **Heel-base guide** turning the line forward, then a sole channel to the **anchor** (`part="anchor"`) bonded under the forefoot at the MTP line. The line ends in a crimped loop; the crimp is TBD.

Tension T acts on the foot through the idler at arm r_a: **ankle moment = T × 12.0 mm (plantarflexion)**. The forefoot anchor takes the reaction inside the foot, so it puts no moment on the toes.

### 4.2 Spring requirement (per size, section 7 table 3)

- **Force at the settled stance:** T0 = 0.040 N·m/kg × robot mass (high) ÷ 12 mm.
  - 40.75 / 45.94 / 44.78 / 51.68 / 50.17 / 54.32 N at S / HD-S / M / HD-M / L / HD.
  - That is 0.489–0.652 N·m. The tensioner trims it ±15 N.
- **Rate:** 3 N/mm (1.5–6 N/mm sim-checked).
- **Stroke:**
  - +0.74 mm (S) to +1.83 mm (HD) more extension at the 20° dorsiflexion stop.
  - −14.66 mm over the full 70° of travel.
  - The line goes slack only above 48.4° plantarflexion at S. That is past the 48° firmware soft limit, and the idler flange keeps the line in place. At the other sizes the line is taut through the 50° stop: 4.62–15.83 N left.
- **Maximum working force:** 42.98–59.81 N at the dorsiflexion stop. Design for **≥ 72 N** (1.2 × HD).
- **Line:** the BOM's 0.80 mm nylon-coated 1×7, rated 110 lb (489 N), has a safety factor of 8.2–11.4. The added ~0.4 m per leg is not in that row's length formula; the 100 m reel it buys has room for it (the formula uses well under 50 m at every size).
- **Envelope (ESTIMATE for a 3 N/mm example):** music wire Ø1.4 mm, 7 mm mean coil, 37 coils, about 10.4 g. That is about **Ø9.8 × 81 mm** at full dorsiflexion.
  - A 6 N/mm spring would be about 50 mm long, but it goes slack from about 16–32° plantarflexion.
  - The spring itself is for the fabricator to pick against this requirement.

### 4.3 Effect on the ankle's range (20° up / 50° down, `docs/ANKLE_JOINT.md`)

- **Range:** unchanged. The line, idler and spring stroke cover −20…+50°, and no stop moves.
- **Does tension resist dorsiflexion?** Yes, always, by the preload moment plus a small stiffness:
  - 0.516–0.718 N·m at the 20° dorsiflexion stop.
  - 0.432 N·m/rad passive stiffness at every size (3 N/mm × 12 mm²).
  - The ankle servo has the headroom: its stall is 4.90 N·m.
  - The stiffness is what steadies quiet standing.
- **Must firmware slack the tendons in swing?** It cannot, because the spring is passive, and it does not need to.
  - The swing ankle holds the spring with **0.53–0.79 N·m RMS**, so swing peaks rise to 1.26–2.76 N·m (0.26–0.56 × stall).
  - The firmware's ankle-pitch feed-forward must include the spring moment **T(θ)·r_a = ks·max(0, x0 − r_a(θ − θ0))·r_a** in stance and in swing. The sim study did exactly this.
  - Walking-cycle heat is a step 5 check (section 9, item 2).
- **Toe servos:** not affected. The toe loops and sheaths are unchanged, and the forefoot insertion puts no load on the toes.

## 5. Coordination with the ankle drawing (`cad/ankle_joint.scad`, `docs/ANKLE_JOINT.md`)

The ankle job owns these parts. Nothing of theirs is edited here. What this design needs from the ankle:

| Item | Requirement |
| :--- | :--- |
| Idler keep-out | Ø30 × 8 mm (the Ø28 × 6 mm idler plus 1 mm all round), coaxial with the pitch axis, outboard of the fork's medial arm. This adds about 8 mm of medial width to the 58.10–69.50 mm fork. The ankle job checks the gap to the other foot. The fallback is lateral, outboard of the fork's lateral arm, on a stub over P's horn, which moves the horn-screw access |
| Medial stub | The cradle's 8 mm medial stub is 8 mm longer, with retention for a second 688ZZ |
| Fairlead 1 | A cradle bracket in the idler plane, below the axis, ≥ 2 mm clear of the fork's medial arm over −20…+50° pitch. It goes in the ankle job's `check_pitch` sweep |
| Fairlead 2 | On the cradle, on the roll axis, just behind the rear roll arm. Keep ≥ 3 mm from the toe-sheath loop, which leaves the heel's back face and rises behind the rear arm (`docs/ANKLE_JOINT.md` section 4). Route the sheath loop lateral of it |
| Rear roll stub | 2.0 mm axial bore through the heel base's rear 8 mm stub for the line, with radiused entry and exit (the bending loss from the bore is under 0.5 %, an ESTIMATE) |
| Heel base | One guide turning the line forward and down into a 1.4 mm sole channel to the forefoot anchor. It is separate from the 10 toe-sheath tunnels |
| Toe sheaths | **Unchanged.** Same 10 tunnels, same free loop to the shin |
| Spring and tensioner | **No home in the drawn shank.** At `docs/ANKLE_JOINT.md`'s geometry only 32.22–64.77 mm of shank is left between the fork plate and the knee axis, against about 81 mm needed (ESTIMATE). This is the same squeeze that keeps the five toe servos off the S shank. See section 9, item 1 |

**Foot widening (Craig, 12:48 AM PT, all six sizes: the foot is widened to cover the roll servo's overhang).** Landed in ankle layout 2/n (e015960): a lateral wing on the heel base, foot width now 61.22–68.42 mm, lateral side only, so the roll axis and the toe block stay on the foot centreline and the medial gap between the feet is unchanged. What the spring line needs from the wider foot:
- The line leaves the heel base's rear stub on the roll axis and runs forward in a 1.4 mm sole channel on the roll-axis line to the forefoot anchor at the MTP line. The widening is lateral only, so this centreline path stays where it is, and the 2.0 mm bore in the rear roll stub is unaffected.
- Keep the anchor clear of any new sole edge or skin-mount feature, and keep the existing 10 toe-sheath tunnels where they are.
- The wing is as high as the sole block (the deck's top, 9 s + 2 mm), below the pitch axis and the idler. The lateral idler fallback (outboard of the fork's lateral arm) is on the side that now carries the roll servo overhang, so the medial idler stays the pick. The medial idler and the gap to the other foot are unaffected by the widening.

The ankle drawing puts the pitch axis 64.50–71.95 mm above the ground, against 17.97–23.52 mm in the sim; Craig finalized that layout at 12:48 AM PT (keep the leg height). The 12 mm arm does not depend on that height. The sim results here use the sim's ankle height.

## 6. Sim parameters and how the sim job applies them

`sim/toe_tendon_params.json` holds r_a, ks, the preload rule, and per size T0, x0 and the stance ankle angle the study used (`q0_ankle_pitch_deg_sim`). To drop it into `sim/mujoco/` (the sim job's call, not done here):

1. **`harness.Robot.__init__`:** load the JSON. Set `spring_q0[side] = None`.
2. **`harness.Robot.step`:** before `mj_step`, for each side:
   - if `spring_q0` is unset, set it to the current ankle-pitch angle (right after `basic_tier.settle`);
   - compute `T = ks*1000*max(0, x0/1000 - ra*(q_ankle_pitch - q0))`;
   - set `d.qfrc_applied[dof(ankle_pitch)] += T*ra` (plantarflexion positive, as `sim/mujoco/build_model.py`).
3. **Firmware feed-forward:** where `tau_ff` reaches the ankle pitch (the `gait.execute` → `robot.step` path), subtract the same `T*ra`.
4. **Results:** report the servo torque (`d.ctrl`) for the ankle. The spring is not servo load.
5. **Toe insertion** (only if Craig picks it): also add `T*rm/5` to each toe joint, and subtract `rm*(mean toe angle - its q0)` from the stretch.

`python3 sim/toe_tendon_study.py run --models DIR --repo . --jobs FILE` reproduces every row of the results file. It patches the harness in memory, and its `TRobot` class is a working reference implementation.

## 7. Generated tables

Table order:
1. Options compared (S, M, HD).
2. Ankle pitch before and after: sustained cases, then falls, sway, pushes, roll and swing.
3. Spring per size.
4. Toe servos, mass, centre of mass and knee inertia.
5. Option (b) arithmetic and option (a) kinematics.

"Continuous" is the largest RMS over the 30 s stand, the 10 s one-leg hold and the 13 s weight shift, as `sim/mujoco/ankle_study.md` defines it.

<!-- generated: toe_tendon_study.py -->
| Size | Variant | Stand pitch RMS (high) | One-leg hold pitch RMS | Weight-shift pitch RMS | Stand sway mm/s | Toe servo RMS, worst sustained case (N·m) | Falls |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| S | today (Bowden toes react on the foot) | 0.77 | 0.65 | 0.90 | 1.74 | 0.057 | none |
| S | (a) toe loops cross the ankle, k = 3 | 0.44 | 1.76 | 0.50 | 2.68 | 0.157 | none |
| S | (a) + offload allocator (half the ankle demand to the toes) | 0.42 | 1.50 | 0.57 | 2.85 | 0.050 | none |
| S | (c) spring line, toe insertion (whiffletree) | 0.31 | 0.30 | 0.53 | 1.59 | 0.029 | none |
| S | (c) spring line, forefoot insertion: CHOSEN | 0.28 | 0.16 | 0.53 | 1.72 | 0.056 | none |
| M | today (Bowden toes react on the foot) | 0.95 | 0.72 | 1.08 | 2.12 | 0.070 | none |
| M | (a) toe loops cross the ankle, k = 3 | 0.35 | 1.50 | 0.52 | 2.98 | 0.205 | none |
| M | (a) + offload allocator (half the ankle demand to the toes) | 0.46 | 1.10 | 0.68 | 51.62 | 0.055 | none |
| M | (c) spring line, toe insertion (whiffletree) | 0.43 | 0.25 | 0.66 | 2.08 | 0.045 | none |
| M | (c) spring line, forefoot insertion: CHOSEN | 0.41 | 0.18 | 0.69 | 2.25 | 0.070 | none |
| HD | today (Bowden toes react on the foot) | 1.24 | 0.95 | 1.49 | 2.29 | 0.082 | none |
| HD | (a) toe loops cross the ankle, k = 3 | 0.69 | 0.86 | 1.04 | 2.38 | 0.090 | none |
| HD | (a) + offload allocator (half the ankle demand to the toes) | 0.91 | 0.77 | 1.29 | 2.26 | 0.081 | none |
| HD | (c) spring line, toe insertion (whiffletree) | 0.58 | 0.29 | 0.93 | 2.22 | 0.060 | none |
| HD | (c) spring line, forefoot insertion: CHOSEN | 0.60 | 0.29 | 0.98 | 2.87 | 0.082 | none |

| Size | Before: stand (mid / high) | Before: one-leg hold | Before: weight shift | **Before: continuous** | After: stand (mid / high) | After: one-leg hold | After: weight shift | **After: continuous** | vs 1.05 N·m bar |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 0.72 / 0.77 | 0.65 | 0.90 | **0.90** | 0.26 / 0.28 | 0.16 | 0.53 | **0.53** | meets (51 %) |
| HD-S | 0.86 / 0.91 | 0.83 | 1.06 | **1.06** | 0.34 / 0.36 | 0.28 | 0.66 | **0.66** | meets (62 %) |
| M | 0.88 / 0.95 | 0.72 | 1.08 | **1.08** | 0.38 / 0.41 | 0.18 | 0.69 | **0.69** | meets (65 %) |
| HD-M | 1.07 / 1.14 | 0.90 | 1.32 | **1.32** | 0.49 / 0.52 | 0.27 | 0.86 | **0.86** | meets (82 %) |
| L | 1.08 / 1.17 | 0.75 | 1.38 | **1.38** | 0.52 / 0.55 | 0.15 | 0.90 | **0.90** | meets (86 %) |
| HD | 1.16 / 1.24 | 0.95 | 1.49 | **1.49** | 0.56 / 0.60 | 0.29 | 0.98 | **0.98** | meets (94 %) |

| Size | Falls (after) | Sway high / mid, mm/s (before → after; bar 4.54) | Push survived fwd / back / side, N·s (before → after) | Push pitch peak, N·m (before → after; stall 4.90) | Weight-shift roll RMS (unchanged item) | Swing-ankle pitch, hold RMS / peak, N·m (before → after) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | none | 1.74 / 2.04 → 1.72 / 1.54 | 1.88 / 1.56 / 5.00 → 2.19 / 1.56 / 5.00 | 3.48 → 3.06 | 1.12 → 1.12 | 0.02 / 0.77 → 0.53 / 1.26 |
| HD-S | none | 4.87 / 4.98 → 1.60 / 1.52 | 2.50 / 1.88 / 5.94 → 2.81 / 1.88 / 5.94 | 4.20 → 3.64 | 1.93 → 1.93 | 0.03 / 1.32 → 0.63 / 1.88 |
| M | none | 2.12 / 2.07 → 2.25 / 2.09 | 2.50 / 1.88 / 5.94 → 2.81 / 1.88 / 5.94 | 4.71 → 4.06 | 1.43 → 1.43 | 0.03 / 0.87 → 0.61 / 1.33 |
| HD-M | none | 2.63 / 2.41 → 2.18 / 2.12 | 3.44 / 2.19 / 7.19 → 3.12 / 2.19 / 7.19 | 4.90 → 4.90 | 2.26 → 2.26 | 0.06 / 1.32 → 0.74 / 1.95 |
| L | none | 3.68 / 2.94 → 2.22 / 2.06 | 3.44 / 2.19 / 7.19 → 3.44 / 2.19 / 7.19 | 4.90 → 4.90 | 2.26 → 2.26 | 0.05 / 2.04 → 0.72 / 2.65 |
| HD | none | 2.29 / 2.48 → 2.87 / 2.73 | 3.44 / 2.50 / 7.81 → 3.44 / 2.50 / 7.81 | 4.90 → 4.90 | 2.32 → 2.32 | 0.07 / 2.11 → 0.79 / 2.76 |

| Size | Robot kg (high) | M0 = 0.040 × kg (N·m) | T0 at stance (N) | x0 at 3 N/mm (mm) | T at 20° dorsi stop (N) / moment (N·m) | T at 50° plantar stop (N) | Line slack above (° plantar) | Stroke over 70° (mm) | Passive stiffness (N·m/rad) | Line safety factor (489 N) |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: |
| S | 12.23 | 0.489 | 40.75 | 13.58 | 42.98 / 0.516 | -1.00 | 48.4 | 14.66 | 0.432 | 11.4 |
| HD-S | 13.78 | 0.551 | 45.94 | 15.31 | 49.69 / 0.596 | 5.70 | 59.1 | 14.66 | 0.432 | 9.8 |
| M | 13.44 | 0.537 | 44.78 | 14.93 | 48.61 / 0.583 | 4.62 | 57.4 | 14.66 | 0.432 | 10.1 |
| HD-M | 15.51 | 0.620 | 51.68 | 17.23 | 56.70 / 0.680 | 12.72 | 70.2 | 14.66 | 0.432 | 8.6 |
| L | 15.05 | 0.602 | 50.17 | 16.72 | 55.37 / 0.664 | 11.39 | 68.1 | 14.66 | 0.432 | 8.8 |
| HD | 16.30 | 0.652 | 54.32 | 18.11 | 59.81 / 0.718 | 15.83 | 75.2 | 14.66 | 0.432 | 8.2 |

| Size | Toe servo RMS, N·m (before → after; rated 0.147, 0.67 × = 0.098) | Toe servo peak, N·m (before → after; stall 0.441) | Added per leg (g) | Added per robot (g) | CoM height change (mm) | Knee swing inertia added (%) | If the 5 toe servos moved from L/2 to L/4 below the knee: knee inertia (%) |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| S | 0.057 → 0.056 | 0.348 → 0.319 | 24.5 | 49.0 | -0.81 | +2.67 | −4.3 |
| HD-S | 0.067 → 0.067 | 0.354 → 0.333 | 24.5 | 49.0 | -0.75 | +2.01 | −3.2 |
| M | 0.070 → 0.070 | 0.354 → 0.337 | 24.5 | 49.0 | -0.83 | +2.18 | −3.5 |
| HD-M | 0.079 → 0.079 | 0.355 → 0.349 | 24.5 | 49.0 | -0.74 | +1.59 | −2.5 |
| L | 0.081 → 0.081 | 0.356 → 0.353 | 24.5 | 49.0 | -0.83 | +1.76 | −2.8 |
| HD | 0.082 → 0.082 | 0.359 → 0.356 | 24.5 | 49.0 | -0.74 | +1.42 | −2.3 |

| Size | Offload needed for the bar (before cont − 1.05, N·m) | (b) one STS3032 at 0.67 × rated: tension (N) / ankle moment (N·m) | (b) passes? | (a) k = 3: r_a (mm) | (a) servo turn per ankle turn | (a) spool travel (° of 360) | (a) ankle speed the spool tracks at no load (rad/s) |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: |
| S | 0.00 | 17.4 / 0.209 | yes | 8.10 | 1.62 | 176 | 7.18 |
| HD-S | 0.01 | 17.4 / 0.209 | yes | 8.71 | 1.74 | 189 | 6.67 |
| M | 0.03 | 17.4 / 0.209 | yes | 9.31 | 1.86 | 202 | 6.24 |
| HD-M | 0.27 | 17.4 / 0.209 | no | 9.92 | 1.98 | 215 | 5.86 |
| L | 0.32 | 17.4 / 0.209 | no | 10.53 | 2.11 | 228 | 5.52 |
| HD | 0.44 | 17.4 / 0.209 | no | 10.53 | 2.11 | 228 | 5.52 |
<!-- end generated -->

Notes:
- **Push impulses** use a 7-step bisection with about 0.31 N·s resolution, against step 3's 9 steps. A change of one step, such as HD-M forward 3.44 → 3.12, is within that resolution.
- **Push peaks** still reach the 4.90 N·m stall at HD-M, L and HD, as before. They are transient, and the robot survives.
- **Mass, CoM and knee inertia** (ESTIMATE):
  - Printed parts come from the CAD volumes × 1.20 g/cm³. The hardware is listed in `sim/toe_tendon_study.py` `HW_G`.
  - CoM heights use the sim frame: the spring and tensioner at mid-shank, the idler and fairleads at the ankle.
  - The parts lower the robot CoM by 0.74–0.83 mm and add 1.4–2.7 % to the shank-plus-foot inertia about the knee.
- **Moving mass up the shin helps the knee swing.** The five toe servos already sit on the shin (option B), at L/2 below the knee in the sim. Moving them up to L/4 would cut the knee swing inertia by 2.3–4.3 %. This design does not move them, because the drawn shank has no room (section 5).

## 8. Bench tests (for the fabricator to run)

| ID | Test | Pass |
| :--- | :--- | :--- |
| TT1 | Spring force at x0, x0 + 2 mm and x0 − 15 mm (spring scale or hanging weights) | within ±10 % of the section 4.2 force at each point; rate 3 ± 0.6 N/mm |
| TT2 | Ankle moment vs angle, servos torque-off: force gauge on a 100 mm lever at −20, −10, 0, θ0, +25, +50° | within ±15 % of T(θ)·12 mm; slack only above 48° at S |
| TT3 | Roll invariance: line extension at the spring over roll −35…+15° at pitch θ0 (dial gauge on the slider) | ≤ 0.3 mm (≤ 0.9 N) |
| TT4 | Quiet stand, 10 min: ankle-pitch Present Load and temperature, spring at T0 vs slackened | load down by ≥ 40 % (sim: 52–64 % lower in stand); temperature lower |
| TT5 | Swing heat: foot unloaded, ankle swung ±15° at 1 Hz for 10 min, spring at T0 vs slackened | ankle temperature below 70 % of the time-to-protection margin; record both |
| TT6 | Clearance sweep with the toe sheaths fitted: pitch −20…+50° × roll −35…+15° | line touches only the idler groove and the fairleads; no sheath rub |
| TT7 | Line creep: 72 N on the crimped line for 24 h | slip at the crimp ≤ 0.2 mm |

## 9. Decisions

**Jade's calls for Craig's review:**
- Option (c) passive spring line over (a), which needs controller co-design and overloaded the toe servos and one-leg hold with today's controller, and (b), which is too weak at HD-M, L and HD and breaks the one-actuator-per-toe lock.
- Forefoot insertion over toe insertion: no toe CAD change, no swing load on the toe servos, and an equal or better ankle result.
- r_a = 12.0 mm at every size (a 688ZZ inside the idler, like the fixed-size ankle stops). Preload 0.040 N·m/kg, the middle of the 0.030–0.050 sweep. Rate 3 N/mm.
- Idler medial, on the cradle's stub extension. The line goes along the roll axis through a bored rear stub so that roll does not change it.
- Firmware ankle feed-forward includes the spring moment. The toe servo loops, IDs and firmware toe logic are unchanged.

**Needs Craig's OK (hard calls; the conservative option is what is specified):**
1. **Where the spring goes.** The drawn shank has 32.22–64.77 mm free against about 81 mm needed (ESTIMATE). Options:
   - (i) ~~Along the back of the shank once the leg is lengthened~~ — **ruled out:** Craig decided at 12:48 AM PT to keep the leg height and move the ankle axis up as drawn (DECISIONS, ankle layout entry). The shank stays 32.22–64.77 mm free.
   - (ii) A stiffer, shorter 6 N/mm spring (about 50 mm) that fits L and HD now (64.77 / 57.62 mm free), is marginal at M and HD-M (48.23 / 49.76 mm), does not fit S or HD-S, and goes slack from about 16–32° plantarflexion.
   - (iii) A home in the heel base (the ankle job redraws it).
   - (iv) **Spring in the thigh, above the knee** (new, since (i) is ruled out). The hip-knee link is 110 s = 110.0 / 118.2 / 126.5 / 134.8 / 143.0 / 143.0 mm (`docs/AK45_KNEE_BLOCK.md`), longer than the about 81 mm spring envelope. The line would cross the knee **on the knee-pitch axis**, for example through a bore in a hollow knee axle, so knee flexion does not change its length. Below the knee it runs down the back of the shank to the idler as in section 4.1. Not checked yet: room for an 81 mm spring beside the AK45 knee block and the stage-1 and stage-2 knee springs, a hollow knee axle, and how much the bore bends the line. Its mass would sit higher than on the shank, which helps knee swing.
   - (v) Spring inside the foot, above the sole from the heel to the MTP line. At S that run is 0.80 × 0.152 × 449 = 54.6 mm and at HD 71.0 mm, shorter than 81 mm. It would also add foot mass and CoP change. Not recommended.
   - (vi) The same tension from a constant-force spring, whose force does not grow with extension, so it can be built as a flat coil in a small space. None is sourced; its size, fatigue life and availability are unknown.

   Conservative: keep the 3 N/mm spec. With the leg length fixed, (iv) is the option that fits every size on length alone; (ii) does not fit S or HD-S and goes slack early. The home is Craig's call, coordinated with the ankle and knee jobs.
2. **Swing-ankle load.** The spring adds 0.53–0.79 N·m RMS on the swing ankle. Walking is not simulated yet (step 5). Recommendation: accept, keep the preload adjustable down to zero, and have step 5 report the walking-cycle ankle RMS with and without the spring.
3. **Toe insertion instead of forefoot** (a true long toe flexor). It meets the bar too (one-leg hold 0.07–0.13 N·m higher at the smaller sizes), with lower stance toe load (0.03–0.06 N·m) and higher swing toe load (0.05–0.07 N·m), and it needs a whiffletree and a sixth line anchor in each toe. Recommendation: no, forefoot.

**Unchanged and still open:** Craig's 1.5 × margin for ankle **roll** (weight-shift roll RMS 1.12–2.32 N·m) is not touched by any tendon here. It is the step 5 double-support controller item.

## 10. For the fabricator (not Craig's items)

- **Spring:** pick against section 4.2. Force at stance per size ±10 %, rate about 3 N/mm, max working force ≥ 72 N, stroke as listed, ends that fit the slider's Ø1.6 mm cross hole and the line loop. No part is sourced here (TBD).
- **688ZZ:** one per idler, two per robot, the bearing `docs/ANKLE_STAGE.md` section 5 sourced. Order with the ankle's own 688ZZ.
- **Crimp sleeves** for the 0.80 mm line, 2 per leg (TBD). Use M3 screw and nut from the repo kits.
- **The 2.0 mm bore** in the rear roll stub (ankle job's stub; hollow or drilled stock).
- Print the idler, tensioner, slider, anchor and 2 fairleads per leg in Tough 2000 (`cad/toe_tendon_spring.scad`). Ream the fairlead bores to 1.4 mm.
- Run bench TT1–TT7. Weigh the parts against section 7 table 4.

## 11. Reproduce

```
python3 sim/toe_tendon_study.py spec      # numbers
python3 sim/toe_tendon_study.py write     # sim/toe_tendon_params.json + section 7 tables
openscad --hardwarnings -D 'part="idler"' -o idler.stl cad/toe_tendon_spring.scad   # parts: idler tensioner slider anchor fairlead spring_env all
```
