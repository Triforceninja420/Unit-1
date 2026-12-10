# TOE_TENDON_REDESIGN.md — A tendon that reacts on the shank and unloads the ankle

Written 2026-12-10, about 12:50 AM PT; **thigh mount added about 2:40 AM PT (section 12; Craig's 2:01 AM PT decision for S, Jade's call for the other sizes)**. Craig approved at 12:08 AM PT redesigning the toe tendons so that they take load off the ankle, as part of the sim step 5 fix. Study script: `sim/toe_tendon_study.py`. Raw sim rows: `sim/toe_tendon_results.json`. Drop-in sim parameters: `sim/toe_tendon_params.json`. Thigh-mount numbers: `sim/toe_thigh_mount.py`. Parts drawn: `cad/toe_tendon_spring.scad`. Tests: `test/mechanical/test_toe_tendon.py`.

All sim numbers are **ESTIMATES**: MuJoCo, stock STS3250 ankle, realistic sensing, the step 2 balance controller, high mass unless noted, and no bench data. The models were built at commit 4920ccc, the step 3 ankle-study commit, so the "before" rows reproduce `sim/mujoco/results/ankle_study.md` section 4 (stock). Nothing under `sim/mujoco/`, `firmware/` or the mass budget is changed here. The sim job owns those files and is running step 5.

## 1. Verdict

- **Chosen (Jade's call for Craig's review):** option (c), a **passive spring line per foot**.
  - The line is anchored through a spring on the **medial face of the thigh** (section 12; it was on the shank before 1:46 AM PT, but the drawn shank has no room for it). It crosses the knee **on the knee axis** and runs down the medial side of the shank in free space to the idler.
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
  - About **43–52 g per robot** (ESTIMATE, section 12).
  - The thigh spring puts a **4.0 mm gap between the legs at S** (hip width), and the other sizes 12–33 mm (section 12.5). The eyelet friction at the knee is the risk at HD (section 12.7).
  - Both are listed under "Needs Craig's OK" (section 9 and 12.8).
- **Not fixed by this:** the weight-shift **roll** RMS (1.12–2.32 N·m) is untouched. It is the step 5 double-support controller item.

## 2. Why today's tendons cannot unload the ankle

Each toe has its own MTP joint, one Feetech STS3032 per toe on the shin, a 5 mm spool, and a closed tendon loop in Bowden sheaths whose ends sit on the foot (`docs/overview/SCALE.md` option B). The sheath pushes on the foot exactly as hard as the line pulls on the toe, so the tendon force is internal to the foot and toe. It can move the centre of pressure forward past the MTP line, but it cannot put a moment across the ankle.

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
- Replacing the five toe servos would break the extremity lock of one actuator per toe (`docs/overview/SCALE.md`). Adding a sixth servo per foot adds 20.6 g, a bus ID and a heat source for less offload than the spring.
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

1. **Spring on the medial face of the thigh** (section 12). It is a bought part, TBD, drawn only as the envelope `spring_env`; its upper hook hangs from the **thigh anchor** (`part="thigh_anchor"`, 2 × M3 into the femur's medial face).
   - The preload adjuster is a miniature turnbuckle or set-screw line clamp in the free span of the line below the knee (envelope Ø4 × 30 mm, `part="adjuster_env"`; the part is TBD for the fabricator). It sets ±5 mm of line, or ±15 N at 3 N/mm. A preload of zero gives back today's behaviour.
   - The 14 × 12 × 30 mm tensioner block and slider of the shank layout (`part="tensioner"`, `"slider"`) are **superseded**: no drawn space fits them (section 12.2). They stay in the CAD file only because `tools/print_manifest.py` still lists them.
2. **Through the knee eyelet, then down the medial side of the shank to the idler.**
   - The line runs straight down the plane x = x_E (the medial plane, 4.0 mm outboard of cheek A's face; 2.75 mm at S, section 12.8) to the **eyelet post** (`part="eyelet_post"`) on the knee axis. A line through the knee axis has no moment arm about it and does not change length with knee flexion (section 12.5).
   - From the eyelet it runs in free space to the **idler** (`part="idler"`), coaxial with the ankle **pitch** axis. The idler is a printed pulley on its own 688ZZ, with the line centre at **r_a = 12.0 mm**. The groove bottom is 11.6 mm and the flanges 14.0 mm, so the flange stands 2.0 mm above the line centre and keeps the line in place.
   - Because the idler is coaxial with the axis, the moment arm is exactly 12.0 mm at every pitch angle.
   - Placement (Jade's call): **medial**, on an 8 mm extension of the cradle's medial stub, outboard of the fork's medial arm (`docs/mechanical/ANKLE_JOINT.md` section 1). It reuses the existing stub, so no new shaft is needed. The medial knee eyelet lines up with it to within 0.4–4.0 mm of lateral drift over 63–98 mm of shank.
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
  - That is 0.489–0.652 N·m. The adjuster trims it ±5 mm of line (±15 N at 3 N/mm).
- **Rate:** 3 N/mm at HD-S to HD, **2.5 N/mm at S** (1.5–6 N/mm sim-checked). Rule: the largest rate in 0.1 N/mm steps, capped at 3, that leaves 4.6 N (M's value at 3 N/mm) at the 50° plantarflexion stop. It scales with the size's preload (robot mass) and geometry (arm, settled stance angle).
- **Stroke:**
  - +0.74 mm (S) to +1.83 mm (HD) more extension at the 20° dorsiflexion stop.
  - −14.66 mm over the full 70° of travel.
  - With the S rate at 2.5 N/mm the line goes slack only above 61.4° plantarflexion at S (it was 48.4° at 3 N/mm, inside the 50° stop). At every size the line is taut through the 50° stop: 4.62–15.83 N left.
- **Maximum working force:** 42.6–59.8 N at the dorsiflexion stop. The thigh spring is sized for the worst combination of dorsiflexion stop, +5 mm trim and a 2 mm eyelet offset at the 140° knee stop: **67–90 N** per size (section 12.3).
- **Line:** the BOM's 0.80 mm nylon-coated 1×7, rated 110 lb (489 N), has a safety factor of 8.2–11.4. The added ~0.4 m per leg is not in that row's length formula; the 100 m reel it buys has room for it (the formula uses well under 50 m at every size).
- **Envelope (ESTIMATE, generic spec):** a per-size music-wire extension spring (wire Ø1.4 mm, mean coil Ø 7.0–11.0 mm, 11–37 active coils, 5.6–10.4 g), from about Ø8.4 × 67 mm free at L to Ø12.4 × 39 mm at S, and 66–96 mm long at full working extension. The table is in section 12.3. The example in the first version (Ø9.8 × 81 mm, 37 coils) is the shank-mount spring.
  - A 6 N/mm spring would be about 50 mm long, but it goes slack from about 16–32° plantarflexion.
  - The spring itself is for the fabricator to pick against this requirement.

### 4.3 Effect on the ankle's range (20° up / 50° down, `docs/mechanical/ANKLE_JOINT.md`)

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

## 5. Coordination with the ankle drawing (`cad/ankle_joint.scad`, `docs/mechanical/ANKLE_JOINT.md`)

The ankle job owns these parts. Nothing of theirs is edited here. What this design needs from the ankle:

| Item | Requirement |
| :--- | :--- |
| Idler keep-out | Ø30 × 8 mm (the Ø28 × 6 mm idler plus 1 mm all round), coaxial with the pitch axis, outboard of the fork's medial arm. This adds about 8 mm of medial width to the 58.10–69.50 mm fork. The ankle job checks the gap to the other foot. The fallback is lateral, outboard of the fork's lateral arm, on a stub over P's horn, which moves the horn-screw access |
| Medial stub | The cradle's 8 mm medial stub is 8 mm longer, with retention for a second 688ZZ |
| Fairlead 1 | A cradle bracket in the idler plane, below the axis, ≥ 2 mm clear of the fork's medial arm over −20…+50° pitch. It goes in the ankle job's `check_pitch` sweep |
| Fairlead 2 | On the cradle, on the roll axis, just behind the rear roll arm. Keep ≥ 3 mm from the toe-sheath loop, which leaves the heel's back face and rises behind the rear arm (`docs/mechanical/ANKLE_JOINT.md` section 4). Route the sheath loop lateral of it |
| Rear roll stub | 2.0 mm axial bore through the heel base's rear 8 mm stub for the line, with radiused entry and exit (the bending loss from the bore is under 0.5 %, an ESTIMATE) |
| Heel base | One guide turning the line forward and down into a 1.4 mm sole channel to the forefoot anchor. It is separate from the 10 toe-sheath tunnels |
| Toe sheaths | **Unchanged.** Same 10 tunnels, same free loop to the shin |
| Spring and adjuster | **Not on the shank any more.** At `docs/mechanical/ANKLE_JOINT.md`'s geometry only 32.22–64.77 mm of shank is left between the fork plate and the knee axis, and the knee yoke's own distal end reaches 47.2 / 50.4 / 50.1 / 53.6 / 53.0 / 55.2 mm below the knee axis, **past the ankle's shank interface plane at S, HD-S, M and HD-M by 14.9 / 15.9 / 1.8 / 3.8 mm** (flagged for the knee and ankle jobs). The spring is on the thigh (section 12). The adjuster hangs in the line's free span and needs ≥ 2.0 mm to the fork's medial arm (the idler plane puts it 2.0 mm clear at every size) |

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

"Continuous" is the largest RMS over the 30 s stand, the 10 s one-leg hold and the 13 s weight shift, as `sim/mujoco/results/ankle_study.md` defines it.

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
| S | none | 1.74 / 2.04 → 1.72 / 1.76 | 1.88 / 1.56 / 5.00 → 2.19 / 1.56 / 5.00 | 3.48 → 3.06 | 1.12 → 1.12 | 0.02 / 0.77 → 0.53 / 1.26 |
| HD-S | none | 4.87 / 4.98 → 1.60 / 1.52 | 2.50 / 1.88 / 5.94 → 2.81 / 1.88 / 5.94 | 4.20 → 3.64 | 1.93 → 1.93 | 0.03 / 1.32 → 0.63 / 1.88 |
| M | none | 2.12 / 2.07 → 2.25 / 2.09 | 2.50 / 1.88 / 5.94 → 2.81 / 1.88 / 5.94 | 4.71 → 4.06 | 1.43 → 1.43 | 0.03 / 0.87 → 0.61 / 1.33 |
| HD-M | none | 2.63 / 2.41 → 2.18 / 2.12 | 3.44 / 2.19 / 7.19 → 3.12 / 2.19 / 7.19 | 4.90 → 4.90 | 2.26 → 2.26 | 0.06 / 1.32 → 0.74 / 1.95 |
| L | none | 3.68 / 2.94 → 2.22 / 2.06 | 3.44 / 2.19 / 7.19 → 3.44 / 2.19 / 7.19 | 4.90 → 4.90 | 2.26 → 2.26 | 0.05 / 2.04 → 0.72 / 2.65 |
| HD | none | 2.29 / 2.48 → 2.87 / 2.73 | 3.44 / 2.50 / 7.81 → 3.44 / 2.50 / 7.81 | 4.90 → 4.90 | 2.32 → 2.32 | 0.07 / 2.11 → 0.79 / 2.76 |

| Size | Robot kg (high) | M0 = 0.040 × kg (N·m) | T0 at stance (N) | Rate (N/mm) / x0 at that rate (mm) | T at 20° dorsi stop (N) / moment (N·m) | T at 50° plantar stop (N) | Line slack above (° plantar) | Stroke over 70° (mm) | Passive stiffness (N·m/rad) | Line safety factor (489 N) |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: |
| S | 12.23 | 0.489 | 40.75 | 2.5 / 16.30 | 42.61 / 0.511 | 5.96 | 61.4 | 14.66 | 0.360 | 11.5 |
| HD-S | 13.78 | 0.551 | 45.94 | 3.0 / 15.31 | 49.69 / 0.596 | 5.70 | 59.1 | 14.66 | 0.432 | 9.8 |
| M | 13.44 | 0.537 | 44.78 | 3.0 / 14.93 | 48.61 / 0.583 | 4.62 | 57.4 | 14.66 | 0.432 | 10.1 |
| HD-M | 15.51 | 0.620 | 51.68 | 3.0 / 17.23 | 56.70 / 0.680 | 12.72 | 70.2 | 14.66 | 0.432 | 8.6 |
| L | 15.05 | 0.602 | 50.17 | 3.0 / 16.72 | 55.37 / 0.664 | 11.39 | 68.1 | 14.66 | 0.432 | 8.8 |
| HD | 16.30 | 0.652 | 54.32 | 3.0 / 18.11 | 59.81 / 0.718 | 15.83 | 75.2 | 14.66 | 0.432 | 8.2 |

| Size | Toe servo RMS, N·m (before → after; rated 0.147, 0.67 × = 0.098) | Toe servo peak, N·m (before → after; stall 0.441) | Added per leg (g) | Added per robot (g) | CoM height change (mm) | Knee swing inertia added (%) | If the 5 toe servos moved from L/2 to L/4 below the knee: knee inertia (%) |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| S | 0.057 → 0.056 | 0.348 → 0.319 | 21.2 | 42.5 | -0.54 | +2.05 | −4.3 |
| HD-S | 0.067 → 0.067 | 0.354 → 0.333 | 22.9 | 45.8 | -0.52 | +1.55 | −3.2 |
| M | 0.070 → 0.070 | 0.354 → 0.337 | 24.3 | 48.6 | -0.60 | +1.71 | −3.5 |
| HD-M | 0.079 → 0.079 | 0.355 → 0.349 | 24.6 | 49.3 | -0.53 | +1.26 | −2.5 |
| L | 0.081 → 0.081 | 0.356 → 0.353 | 26.0 | 52.0 | -0.62 | +1.42 | −2.8 |
| HD | 0.082 → 0.082 | 0.359 → 0.356 | 25.2 | 50.4 | -0.54 | +1.13 | −2.3 |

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
  - CoM heights use the sim frame: the spring and thigh anchor at the middle of the spring stack on the thigh, the eyelet post at the knee, the adjuster on the shank, the idler and fairleads at the ankle.
  - The thigh layout lowers the robot CoM by 0.52–0.62 mm and adds 1.1–2.1 % to the shank-plus-foot inertia about the knee (the shank layout was 0.74–0.83 mm and 1.4–2.7 %).
- **Moving mass up the shin helps the knee swing.** The five toe servos already sit on the shin (option B), at L/2 below the knee in the sim. Moving them up to L/4 would cut the knee swing inertia by 2.3–4.3 %. This design does not move them, because the drawn shank has no room (section 5). The spring now sits on the thigh, so it adds nothing to the knee swing inertia.

## 8. Bench tests (for the fabricator to run)

| ID | Test | Pass |
| :--- | :--- | :--- |
| TT1 | Spring force at x0, x0 + 2 mm and x0 − 15 mm (spring scale or hanging weights) | within ±10 % of the section 4.2 force at each point; rate within ±20 % of the size's rate (2.5 N/mm at S, 3 N/mm elsewhere) |
| TT2 | Ankle moment vs angle, servos torque-off: force gauge on a 100 mm lever at −20, −10, 0, θ0, +25, +50° | within ±15 % of T(θ)·12 mm; slack only above 61° at S (above 57° at the other sizes) |
| TT3 | Roll invariance: line extension at the spring over roll −35…+15° at pitch θ0 (dial gauge on the slider) | ≤ 0.3 mm (≤ 0.9 N) |
| TT4 | Quiet stand, 10 min: ankle-pitch Present Load and temperature, spring at T0 vs slackened | load down by ≥ 40 % (sim: 52–64 % lower in stand); temperature lower |
| TT5 | Swing heat: foot unloaded, ankle swung ±15° at 1 Hz for 10 min, spring at T0 vs slackened | ankle temperature below 70 % of the time-to-protection margin; record both |
| TT6 | Clearance sweep with the toe sheaths fitted: pitch −20…+50° × roll −35…+15° | line touches only the idler groove and the fairleads; no sheath rub |
| TT7 | Line creep: 72 N on the crimped line for 24 h | slip at the crimp ≤ 0.2 mm |
| TT8 | Eyelet friction: tension at the spring and at the ankle idler with the knee at 0°, 25° and 90°, line cycled ±7 mm | the ankle-side tension within ±8 % of the spring-side tension at 25° (HD's margin before the 1.05 N·m bar is 10 %, section 12.7); record the effective offset r_k from the knee torque at 0 N·m ankle load |
| TT9 | Knee sweep with the line, spring and adjuster fitted: knee −5…+140° | no contact of the line or adjuster with the thigh, yoke, spring pocket or fork arm (the CAD shows ≥ 4.7 mm from the line to the spring pocket over 0–140°; the Ø4 adjuster is 1.15 mm from the yoke face at S and 1.8–4.3 mm at the other sizes); tension at 140° within 15 N of the stance value |

## 9. Decisions

**Jade's calls for Craig's review:**
- Option (c) passive spring line over (a), which needs controller co-design and overloaded the toe servos and one-leg hold with today's controller, and (b), which is too weak at HD-M, L and HD and breaks the one-actuator-per-toe lock.
- Forefoot insertion over toe insertion: no toe CAD change, no swing load on the toe servos, and an equal or better ankle result.
- r_a = 12.0 mm at every size (a 688ZZ inside the idler, like the fixed-size ankle stops). Preload 0.040 N·m/kg, the middle of the 0.030–0.050 sweep. Rate 3 N/mm (2.5 N/mm at S, section 4.2).
- Idler medial, on the cradle's stub extension. The line goes along the roll axis through a bored rear stub so that roll does not change it.
- Firmware ankle feed-forward includes the spring moment. The toe servo loops, IDs and firmware toe logic are unchanged.

**Needs Craig's OK (hard calls; the conservative option is what is specified):**
1. **Where the spring goes: decided, now confirm the layout.** Craig decided on the thigh (1:46 AM PT: thigh if the heel base fails; 2:01 AM PT: S gets a thigh spring too). The earlier options are kept for the record:
   - (i) ~~Along the back of the shank once the leg is lengthened~~ — **ruled out:** Craig decided at 12:48 AM PT to keep the leg height (DECISIONS, ankle layout entry).
   - (ii) A stiffer, shorter 6 N/mm spring (about 50 mm): fits L and HD on the shank, does not fit S or HD-S, goes slack from about 16–32° plantarflexion. Not chosen.
   - (iii) ~~Heel base~~ — **ruled out (Jade's call, needs Craig's OK):** the pocket needs 111.0 mm × Ø10.8 for the 81 mm spring and the 30 mm tensioner, against a heel-base fore-aft of 44.60 / 44.60 / 48.18 / 47.80 / 54.77 / 50.87 mm (short by 66.4 / 66.4 / 62.8 / 63.2 / 56.2 / 60.1 mm at any size), and a line routed inside it reacts on the foot with a **moment arm of 0.0 mm**, so the ankle RMS stays at the base 0.90 / 1.06 / 1.08 / 1.32 / 1.38 / 1.49 N·m (fails the bar at HD-S to HD). The edits were discarded and never pushed.
   - (iv) **Spring in the thigh: CHOSEN (section 12).**
   - (v) Spring inside the foot, above the sole from the heel to the MTP line. At S that run is 0.80 × 0.152 × 449 = 54.6 mm and at HD 71.0 mm, shorter than 81 mm. Not recommended.
   - (vi) The same tension from a constant-force spring. None is sourced.

   The remaining open points of the thigh layout are in section 12.8.
2. **Swing-ankle load.** The spring adds 0.53–0.79 N·m RMS on the swing ankle. Walking is not simulated yet (step 5). Recommendation: accept, keep the preload adjustable down to zero, and have step 5 report the walking-cycle ankle RMS with and without the spring.
3. **Toe insertion instead of forefoot** (a true long toe flexor). It meets the bar too (one-leg hold 0.07–0.13 N·m higher at the smaller sizes), with lower stance toe load (0.03–0.06 N·m) and higher swing toe load (0.05–0.07 N·m), and it needs a whiffletree and a sixth line anchor in each toe. Recommendation: no, forefoot.

**Unchanged and still open:** Craig's 1.5 × margin for ankle **roll** (weight-shift roll RMS 1.12–2.32 N·m) is not touched by any tendon here. It is the step 5 double-support controller item.

## 10. For the fabricator (not Craig's items)

- **Spring:** pick against section 4.2 and the section 12.3 table. Force at stance per size ±10 %, the size's rate (2.5 N/mm at S, 3 N/mm elsewhere), max working force per size, free length and OD as listed, ends that fit the thigh anchor's Ø1.6 mm cross pin and the line loop. Check the hook stress and fatigue life (not done here). No part is sourced here (TBD).
- **Preload adjuster:** a miniature turnbuckle or set-screw line clamp, Ø4 × 30 mm envelope, ±5 mm of line. TBD.
- **Line bend:** the 0.80 mm 1×7 line's minimum bend radius over the eyelet's 1.0 mm bell mouth is not sourced; confirm it, and the friction (TT8).
- **Thigh anchor and eyelet post:** the thigh anchor bolts to the femur's medial face with 2 × M3; the eyelet post screws onto an M3 stud in cheek A (the knee job's request, section 12.8).
- **688ZZ:** one per idler, two per robot, the bearing `docs/mechanical/ANKLE_STAGE.md` section 5 sourced. Order with the ankle's own 688ZZ.
- **Crimp sleeves** for the 0.80 mm line, 2 per leg (TBD). Use M3 screw and nut from the repo kits.
- **The 2.0 mm bore** in the rear roll stub (ankle job's stub; hollow or drilled stock).
- Print the idler, eyelet post, thigh anchor, forefoot anchor and 2 fairleads per leg in Tough 2000 (`cad/toe_tendon_spring.scad`). Ream the fairlead bores to 1.4 mm and the eyelet's cross bore to 1.4 mm.
- Run bench TT1–TT9. Weigh the parts against section 7 table 4.

## 11. Reproduce

```
python3 sim/toe_tendon_study.py spec      # numbers
python3 sim/toe_tendon_study.py write     # sim/toe_tendon_params.json + section 7 tables
python3 sim/toe_thigh_mount.py spec      # thigh-mount numbers (section 12)
python3 sim/toe_thigh_mount.py measure   # re-measure the CAD numbers it uses (openscad and trimesh; slow)
openscad --hardwarnings -D 'part="eyelet_post"' -D 'variant="S"' -o eyelet_post.stl cad/toe_tendon_spring.scad   # variant sets the post length (S 2.75 mm) and the anchor arm; parts: idler eyelet_post thigh_anchor anchor fairlead spring_env adjuster_env all (superseded: tensioner slider)
```

## 12. Thigh mount (Craig: S gets a thigh spring, 2:01 AM PT; the layout for all sizes is Jade's call, needs Craig's OK)

All numbers here are **ESTIMATES** unless a source is named. Geometry is measured from the rendered CAD at commit 0d2d623 (`cad/ak45_knee.scad` parts at knee = 0, `cad/ankle_joint.scad`); `python3 sim/toe_thigh_mount.py measure` re-measures it. The knee frame is the AK45 knee's: x along the knee axis (+ lateral), y distal, z front, the leg centre line at the femur bar's centre.

### 12.1 What was decided and what it replaces

- Craig, 1:27 AM PT: heel base. **Ruled out** by the numbers in section 9 item 1 (no fit at any size; a 0.0 mm moment arm). Craig, 1:46 AM PT: thigh if the heel base fails. Craig, 2:01 AM PT: **S gets a toe spring on the thigh too**, sized for S, with a rate that scales with S's mass and geometry.
- Jade's calls for Craig's review: the **medial** side of the thigh for every size; a per-size spring that fits the stack at the size's rate (the 81 mm, 3 N/mm shank spring does not fit the thigh stack at HD-S, M or HD-M with the real end stack, and S needs a lower rate); the preload adjuster moved into the free span of the line below the knee.

### 12.2 Layout (left leg; right is the mirror)

1. **Spring** on the femur's medial face, above the knee, axis in the plane x = x_E at z = 0 (the front-back centre line), upper hook on the **thigh anchor** (`thigh_anchor`, 2 × M3 into the femur's medial face, 5 mm below the femur's hip end plus 4 mm to the hook pin), lower end 4 mm above cheek A's swept circle.
2. **Eyelet post** on cheek A's medial face, on the knee axis, 4.0 mm out from the face (**2.75 mm at S**, Jade's call, section 12.8). Its Ø1.4 cross bore with 1.0 mm bell mouths is the eyelet E. The line runs straight down x = x_E from the spring to E.
3. **Free span below the knee:** from E the line runs straight to the tangent point on the ankle idler (medial, line radius 12 mm). It tilts 7.0–10.9° toward the back (it is tangent to the idler, which is behind the pitch axis) and drifts 0.35–4.0 mm in x. Nothing drawn lies in that space; the nearest drawn parts are the yoke's medial face (3.6 mm from the line at the eyelet) and the ankle fork's medial arm.
4. **Preload adjuster** (Ø4 × 30 mm envelope) in that free span, hanging on the line, ≥ 1.15 mm from the yoke face and 2.0 mm from the fork arm (table 12.2).
5. **Why not the shank, the lateral side or the hollow tube?**
   - **Shank:** the drawn shank has 32.22–64.77 mm between the fork plate and the knee axis, and the yoke already runs 14.9 / 15.9 / 1.8 / 3.8 mm past that interface plane at S / HD-S / M / HD-M. There is no drawn room for the 30 mm tensioner block (14 × 12 × 30 mm), so it is replaced by the Ø4 × 30 mm adjuster in free space.
   - **Lateral side of the thigh:** the lateral thigh run is longer (81.5 mm at S against 69.8 mm medial, where the motor boss reaches 2.2 mm past the S femur's medial face), and the lateral spring would not widen the leg (it sits inside the knee's lateral reach). But the line would reach the knee axis at the knee tube's lateral tip and then have to cross **77–96 mm** sideways to the medial ankle idler through the undrawn shank, with 0.66–0.80 of the tension acting sideways. The medial eyelet lines up with the idler to within 4 mm.
   - **Hollow knee tube:** not needed. The tube's bore (Ø4.636 / Ø6.223 mm) already carries the knee wiring path (its fill is not checked), and a line through it would still exit on the lateral side.

### 12.3 What fits, per size (generated)

The stack: hip end to knee axis (100 × s), less 5 mm at the hip end (the hip block is not drawn at the femur's end: **unverified**), 4 mm for the anchor, and cheek A's radius plus 4 mm at the knee. The spring is the smallest mean coil (0.25 mm steps) of Ø1.4 mm music wire that fits that stack with 2 mm to spare at its longest and stays under 45 % of UTS at its largest working force. Longest = free length (hooks ≈ D each end) + settled extension x0 + the stretch to the 20° dorsiflexion stop + 5 mm of trim + 2 mm × the 140° knee angle (the eyelet-offset bound). Initial tension is ignored (conservative for length).

<!-- generated: toe_thigh_mount.py -->
**Table 12.1: the spring that fits the stack, per size**

| Size | Femur hip end to knee axis | Cheek A radius | Spring stack available (hip end to cheek A's swept circle, after 5 mm at the hip, 4 mm bracket, 4 mm at the knee) | Rate (N/mm) | Wire Ø / mean coil Ø / active coils | Spring OD | Free length, hook to hook (ESTIMATE) | Longest, at the 140° stop with trim and the eyelet bound | Spare | Max working force (N) | Shear stress at that force (A228, static) | Spring mass (g) |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 100.0 | 18.50 | 68.5 | 2.5 | 1.4 / 11.00 / 11.4 | 12.40 | 39.4 | 66.4 | 2.1 | 67.3 | 39 % of UTS (allow 45 %) | 5.6 |
| HD-S | 107.5 | 18.50 | 76.0 | 3.0 | 1.4 / 8.50 / 20.7 | 9.90 | 47.3 | 73.8 | 2.2 | 79.3 | 37 % of UTS (allow 45 %) | 7.3 |
| M | 115.0 | 18.50 | 83.5 | 3.0 | 1.4 / 7.75 / 27.3 | 9.15 | 55.1 | 81.2 | 2.3 | 78.3 | 34 % of UTS (allow 45 %) | 8.6 |
| HD-M | 122.5 | 18.84 | 90.7 | 3.0 | 1.4 / 7.50 / 30.1 | 8.90 | 58.5 | 87.3 | 3.4 | 86.4 | 37 % of UTS (allow 45 %) | 9.1 |
| L | 130.0 | 18.50 | 98.5 | 3.0 | 1.4 / 7.00 / 37.0 | 8.40 | 67.2 | 95.6 | 2.9 | 85.0 | 34 % of UTS (allow 45 %) | 10.4 |
| HD | 130.0 | 19.88 | 97.1 | 3.0 | 1.4 / 7.25 / 33.3 | 8.65 | 62.5 | 92.4 | 4.8 | 89.5 | 37 % of UTS (allow 45 %) | 9.7 |

**Table 12.2: line, spring pocket and adjuster clearances (mm)**

| Size | Eyelet x (knee frame) | Spring pocket medial edge x | Pocket to femur bar face (mm) | Line to cheek A face (mm) | Adjuster (Ø4) to yoke face / fork arm face (mm) | Line drift, eyelet to idler (mm) | Tilt of the shank line toward the back (°) | Knee to pitch axis (mm) | Free span below the yoke end (mm) |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| S | -6.75 | -13.45 | 2.25 | 2.35 | 0.82 / 2.00 | -0.10 | 10.9 | 63.47 | 16.3 |
| HD-S | -10.45 | -15.90 | 3.03 | 3.60 | 3.57 / 2.00 | -2.16 | 9.9 | 69.50 | 19.1 |
| M | -8.60 | -13.68 | 4.70 | 3.60 | 1.79 / 2.00 | +0.34 | 8.6 | 80.38 | 30.3 |
| HD-M | -11.35 | -16.30 | 2.90 | 3.60 | 4.10 / 2.00 | -3.38 | 8.0 | 86.04 | 32.4 |
| L | -9.20 | -13.90 | 4.66 | 3.60 | 2.25 / 2.00 | -0.47 | 7.0 | 97.82 | 44.9 |
| HD | -11.80 | -16.62 | 2.72 | 3.60 | 4.32 / 2.00 | -3.98 | 7.3 | 94.57 | 39.4 |

**Table 12.3: width and knee sweep**

| Size | Spring pocket, medial reach from the leg centre line (mm) | Knee block, same (mm) | Ankle idler, same (mm) | Inner gap between the two legs at the hip width, spring / knee block alone / ankle (mm) | Skin-on gap at the spring (gap − 2 × skin; rule ≥ 0.5 mm) | Shank line to the spring pocket: closest over 0–140° knee (mm) | First contact (° knee) |
| :--- | ---: | ---: | ---: | :--- | ---: | ---: | ---: |
| S | 39.7 | 30.2 | 36.5 | 6.5 / 25.4 / 12.7 | 0.5 OK | 4.7 | 155 |
| HD-S | 40.0 | 30.6 | 40.2 | 12.3 / 31.2 / 11.8 | 2.3 OK | 6.2 | 160 |
| M | 39.4 | 30.3 | 37.5 | 19.9 / 38.0 / 23.7 | 13.9 OK | 7.0 | 160 |
| HD-M | 39.7 | 30.7 | 41.6 | 25.7 / 43.6 / 21.8 | 15.7 OK | 7.5 | 160 |
| L | 39.1 | 30.4 | 38.4 | 33.3 / 50.7 / 34.8 | 27.3 OK | 7.9 | 165 |
| HD | 39.6 | 30.8 | 42.2 | 32.3 / 50.0 / 27.0 | 22.3 OK | 8.4 | 165 |

**Table 12.4: knee torque, line length and AK45 thermal**

| Size | Line tension at stance T0 (N) | Knee torque from the line per mm of offset (N·m/mm) | Offset +2 mm: knee torque (N·m, extends) / extra tension at 140° (N) / extra ankle moment (N·m) | Offset −2 mm: knee torque / tension change at 140° | Winding temperature rise change, one-leg hold (K): offset +2 / −2 mm |
| :--- | ---: | ---: | :--- | :--- | :--- |
| S | 40.75 | 0.0408 | 0.082 / +12.2 / +0.147 | -0.082 / -12.2 | -2.3 / +2.4 |
| HD-S | 45.94 | 0.0459 | 0.092 / +14.7 / +0.176 | -0.092 / -14.7 | -2.6 / +2.7 |
| M | 44.78 | 0.0448 | 0.090 / +14.7 / +0.176 | -0.090 / -14.7 | -2.5 / +2.6 |
| HD-M | 51.68 | 0.0517 | 0.103 / +14.7 / +0.176 | -0.103 / -14.7 | -2.9 / +3.0 |
| L | 50.17 | 0.0502 | 0.100 / +14.7 / +0.176 | -0.100 / -14.7 | -2.8 / +2.9 |
| HD | 54.32 | 0.0543 | 0.109 / +14.7 / +0.176 | -0.109 / -14.7 | -3.1 / +3.2 |

**Table 12.5: ankle RMS, knee RMS and friction margin (MuJoCo ESTIMATES)**

| Size | Rate (N/mm) | Slack above (° plantar) | Tension at the 50° stop (N) | Ankle pitch continuous RMS before → after (N·m; bar 1.05) | After, offset +2 / −2 mm | Knee RMS, worst sustained case (N·m): 0 / +2 / −2 mm | Stand sway at +2 / −2 mm (mm/s; bar 4.54) | Spring moment that can be lost before the bar (% of M0) | Eyelet friction loss at the stance knee, μ 0.2 (% of T, ESTIMATE) |
| :--- | ---: | ---: | ---: | :--- | :--- | :--- | :--- | ---: | ---: |
| S | 2.5 | 61.4 | 5.96 | 0.90 → **0.53** | 0.54 / 0.53 | 2.22 / 2.12 / 2.31 | 1.85 / 2.34 | 106 | 11.7 |
| HD-S | 3.0 | 59.1 | 5.70 | 1.06 → **0.66** | 0.67 / 0.64 | 2.23 / 2.12 / 2.33 | 2.76 / 1.68 | 72 | 11.5 |
| M | 3.0 | 57.4 | 4.62 | 1.08 → **0.69** | 0.70 / 0.68 | 2.42 / 2.32 / 2.53 | 2.71 / 2.28 | 68 | 11.0 |
| HD-M | 3.0 | 70.2 | 12.72 | 1.32 → **0.86** | 0.88 / 0.85 | 2.56 / 2.44 / 2.67 | 2.18 / 2.76 | 30 | 10.9 |
| L | 3.0 | 68.1 | 11.39 | 1.38 → **0.90** | 0.92 / 0.88 | 2.71 / 2.60 / 2.84 | 3.65 / 2.16 | 25 | 10.6 |
| HD | 3.0 | 75.2 | 15.83 | 1.49 → **0.98** | 1.00 / 0.96 | 2.74 / 2.61 / 2.87 | 3.07 / 2.25 | 10 | 10.6 |
<!-- end generated thigh -->

### 12.4 Per-size reading

- **S (Craig's decision):** 2.5 N/mm, wire Ø1.4 mm, mean coil Ø11.0 mm, about 11.4 active coils, OD 12.4 mm, about 39 mm free and 66 mm at its longest, in a 68.5 mm stack (2.1 mm to spare). The rule gives 2.5 N/mm because 3 N/mm slackens the line at 48.4°, inside the 50° plantarflexion stop. At 2.5 N/mm the slack point is 61.4° and 5.96 N is left at the 50° stop. The S ankle RMS is 0.53 N·m (the bar is 1.05). The rate scales with the size: the same rule gives 3.0 at every other size.
- **The shank-mount example spring (Ø1.4, D 7, 37 coils, 3 N/mm)** is what the rule picks at L (95.6 mm longest in a 98.5 mm stack). The other sizes need a larger coil at the same rate (D 7.25 at HD, 7.5 at HD-M, 7.75 at M, 8.5 at HD-S) to fit; the 81 mm spring does not fit the thigh stack at HD-S, M or HD-M. Every spring runs at 34–39 % of UTS at its largest working force, against 45 % allowed.
- **Spring stress and life are static, generic checks.** Hook stress, fatigue (the load swings from about zero to the dorsiflexion-stop force each step) and the part pick are the fabricator's.

### 12.5 The knee crossing

- **Route:** outside the knee, on the medial side, through the eyelet on the axis. No hole in the tube, no change to the tube, the wiring path or the knee's bearing parts. The only knee-job requests: a boss and an M3 stud on cheek A's medial face on the axis, and a femur medial-face anchor (section 12.8).
- **Clearances (tables 12.2 and 12.3):** the line is 3.6 mm from cheek A's face; the spring pocket (OD + 1 mm) is 2.7–4.7 mm from the femur's medial face; the shank line stays at least 4.7 mm (S) to 8.4 mm (HD) from the spring pocket over knee angles 0–140°, and first touches it at 155–165°. The knee's flexion limit stays at **135°** (hard stop 140°); the line does not restrict it.
- **On the axis, nothing happens:** a line through the axis has no knee moment and no length change. The real eyelet has a contact radius r_k. Expected r_k is −0.5 to +1.5 mm (1.0 mm bell radius, ±0.5 mm placement); the sim bound is ±2 mm. A positive r_k means the line passes in front of the axis, which is what the bell mouth does whenever the knee flexes (the shank-side line turns toward the back).
- **Knee torque:** M = T × r_k, 0.041–0.054 N·m per mm of offset at the stance tension. At +2 mm: 0.082–0.109 N·m **extending** the knee (3–4 % of the 2.8–3.0 N·m one-leg hold, 6–8 % of the 1.3–1.4 N·m two-leg hold with the stage-1 assist). At −2 mm the same amount flexes it.
- **Line length and tension:** ΔL = r_k × knee angle: +4.9 mm at +2 mm and the 140° stop, so +12.2 N (S, 2.5 N/mm) to +14.7 N (3 N/mm) in the spring, and +0.15–0.18 N·m on the ankle at the knee stop. At −2 mm the line shortens by the same, and the spring still carries about 28 N or more, so it never slackens.
- **AK45 RMS (MuJoCo, same models and controller):** at +2 mm the worst sustained knee RMS is 4–5 % lower (2.12–2.61 N·m), at −2 mm 4–5 % higher (2.31–2.88 N·m), against 2.22–2.74 N·m at zero offset (table 12.5). The one-leg hold RMS at zero offset is already 2.22–2.74 N·m in this model, against the AK45's 2.5 N·m rated torque; that baseline is not caused by the line.
- **AK45 thermal (the firmware's first-order model, `bom/knee_thermal.py`):** the one-leg hold winding rise of about 41.7 K changes by −2.3 to −3.1 K at +2 mm and +2.4 to +3.2 K at −2 mm (table 12.4). That is 5–8 % of the rise, inside the model's uncertainty (the model's thermal limits are themselves TBD).
- **Sway:** the stand sway grows at ±2 mm (L at +2 mm: 2.22 → 3.65 mm/s; HD-S at +2 mm: 1.60 → 2.76 mm/s), all under the 4.54 mm/s bar. The seed spread of this metric is not re-measured, so treat the ±2 mm sway numbers as a flag, not a result.

### 12.6 Ankle RMS with this layout (table 12.5)

The MuJoCo rows are the same models and controller as sections 3 and 7. At offset 0 the thigh layout is the same physics as the shank layout at the same rate: the new `THIGH_ks3_rk+0` rows reproduce the shank-layout `CHOSEN` rows within 0.002 N·m, and the S rows at 2.5 N/mm match the 3 N/mm rows within 0.001 N·m. Result: the sustained ankle-pitch RMS is **0.53 / 0.66 / 0.69 / 0.86 / 0.90 / 0.98 N·m** at S / HD-S / M / HD-M / L / HD, under the 1.05 N·m bar at every size, and still under it at ±2 mm of eyelet offset (HD 1.00 at +2 mm). Nothing falls at any offset.

### 12.7 The risk that is not in the sim: friction at the eyelet

The sim has no line friction. The line slides through the eyelet whenever the ankle moves, bent through the knee angle plus the shank line's tilt (24.9° stance knee + 7–11° ≈ 32–36°). With a friction coefficient of 0.2 (ESTIMATE; nothing is sourced) that costs or adds about 10.6–11.7 % of the tension depending on the direction of the last motion. The margin before the 1.05 N·m bar is, as a share of the spring moment, **106 / 72 / 68 / 30 / 25 / 10 %** (S to HD). **HD has the least margin: at the full 10.6 % the one-leg, stand and weight-shift RMS sits at the bar.** A ball-bearing pulley on the axis removes the friction but gives r_k equal to the pulley radius (3 mm: 0.12–0.16 N·m of extending knee torque). Bench TT8 measures it.

### 12.8 Needs Craig's OK, for other jobs, for the fabricator

**Needs Craig's OK (conservative option taken):**
1. **S legs 4.0 mm apart at the thigh spring.** At the S hip width (85.8 mm) the medial thigh spring leaves a 4.0 mm gap between the legs, against 25.4 mm for the knee blocks alone and 12.7 mm at the ankle idlers. The other sizes keep 12.3 / 19.9 / 25.7 / 33.3 / 32.3 mm. Conservative: build as drawn and tell the pelvis job that the S thighs have no abduction room; the alternative is a lateral spring at S with the line crossing 77 mm sideways below the knee (not drawn).
   **Checked with skin and fixed (Jade's call for Craig's review, 3:30 AM PT):** the 4.0 mm gap is for the bare pockets. With 3 mm Standard skin on each facing surface the skin-on gap is 4.0 − 6.0 = **−2.0 mm: the skins collide at rest** (the repo's bare clearance rule is 0.5 mm, so 6.5 mm of bare gap is needed). The eyelet post at S is shortened from 4.0 to **2.75 mm** (`POST_SIZE` in `sim/toe_thigh_mount.py`, `post` in `cad/toe_tendon_spring.scad`): the spring axis moves 1.25 mm toward the leg centre on each leg, the gap is **6.5 mm, skin-on 0.5 mm** (Table 12.3 now has the column; every other size passes by 2.3 mm or more). What it costs at S: line to cheek A 3.6 → 2.35 mm, spring pocket to the femur face 3.5 → 2.25 mm, adjuster to the yoke face 1.15 → 0.82 mm, line drift +1.15 → −0.10 mm, the anchor arm 10.2 → 8.95 mm; nothing else in the table moves and the spring, rate and sim inputs are unchanged. The post's head is 3 mm thick, so a 2.75 mm post leaves a 1.25 mm base. The lateral spring at S stays the alternative. Skin over the pocket is a bulge 3 mm thick on a 13.4 mm pocket: the skin job should cut the skin to follow it.
2. **The preload adjuster moves from a 30 mm printed tensioner block to a bought turnbuckle or line clamp** (Ø4 × 30 mm, TBD).
3. **HD eyelet friction** has 10 % margin (section 12.7). Conservative: keep it, bench TT8 first; if friction is over 8 %, switch the HD eyelet to a pulley (extending knee torque 0.16 N·m).

**For other jobs (not Craig's items):**
- **Knee job:** a boss and an M3 stud on cheek A's medial face, on the axis (the eyelet post screws onto it); a femur medial-face anchor face for 2 × M3; the hip end of the femur is 5 mm clear of the anchor only if the hip block does not hang below its end plane (the hip block's end structure is not drawn).
- **Ankle job:** nothing new on the idler. The yoke runs 14.9 / 15.9 / 1.8 / 3.8 mm past the shank interface plane at S / HD-S / M / HD-M: not caused by this line, but it means there is no drawn shank to put anything on.
- **Pelvis job:** the S hip width leaves 4.0 mm between the thigh springs.
- **Mass job:** `bom/mass_gaps.py` still reads the shank-layout mass (49.0 g per robot); the thigh layout is 42.6–52.0 g (`sim/toe_tendon_study.py` `mass_com_thigh`). `tools/print_manifest.py` still lists the superseded tensioner and slider and not the eyelet post and thigh anchor. The BOM row text still names the tensioner.

**For the fabricator:** the generic spring specs above (rate, free length, OD, wire), the adjuster, the minimum bend radius of the line over a 1.0 mm bell mouth, hook stress and fatigue. No part is picked here and no price is added.
