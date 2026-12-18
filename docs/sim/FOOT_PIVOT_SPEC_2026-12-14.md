# FOOT_PIVOT_SPEC_2026-12-14.md — six-foot L ball-of-foot yaw pivot, fabricator spec (balance-rework phase 4)

**Spec for the fabricator. Every number is an ESTIMATE unless it is quoted from a datasheet or measured in the sim (labelled).** Written by Jaden on Dec 14, 2026, at Craig's request on the voice call. Craig locked foot pivots, not slower spins (decision L1, Dec 13, 1:17 PM PT): the spinning moves keep full-speed timing. This is phase 4 of the balance-controller rework, on the critical path, **5 days (ESTIMATE)**.

- Craig does design and specs only. Buying parts and every bench test below are **for the fabricator**. Nothing was ordered and no vendor was contacted.
- No kung fu move was re-timed or redesigned. The pivot-path move adjustments are deferred (see risk R1). The zero-fall harness decisions (299 runs per move, thresholds) are left for Craig.
- Sim side: `sim/mujoco/six_foot_pivot.py` and the opt-in flag `OPT_FOOT_PIVOT=1` in `sim/mujoco/six_foot_optapply.py` (off by default).

## 1. Requirement and its basis

| Item | Value | Basis |
| :--- | :--- | :--- |
| Twist to carry (lock and structure) | **730 N·m** (0.53 m × about 1.1 kN × 1.25 = 728.75 N·m) | Spinning heel kick at full speed: stance yaw moment / Fz up to 0.53 m at about 1.1 kN stance load, 1.25× margin. Source: fictional_hw/SUMMARY.md (box run folder /workspace/unit1-night-2026-12-13_out, not in the repo) of the Dec 13 fictional-hardware study and `docs/sim/FICTIONAL_HW_CEILING_2026-12-13.md` section 3 (analysis: inverse dynamics on the keyframed v2 references, no closed loop). |
| Same move, p98 stance yaw moment | 481 N·m before any time-stretch | kungfu_insole/SUMMARY.md (same run folder) (Dec 13). The in-sole re-optimisation cut it to 115 N·m only by stretching the spin 2.06× in time, which is the slower-spin path Craig ruled out, so it is **not** used here. |
| Turn | 360° on the stance foot in 1.0 s | Spinning heel kick reference (kungfu/SUMMARY.md in the same run folder). |
| Pivot speed | 11.78 rad/s peak, 36.28 rad/s² peak (quintic 360° in 1.0 s) | ESTIMATE: the rig profile; the reference's own profile may peak higher. |
| Stance load | 1.1 kN nominal; 107.64 kg build × 9.81 = 1,056 N standing on one foot | The 1.1 kN figure of the basis above. Landing peaks are not yet measured (risk R5). |

## 2. Mechanism (custom placeholder, no full stock match)

One pivot per foot, at the **ball of the foot**: the centre of the forefoot sole, **110.2 mm ahead of the ankle axis** on the foot centreline (107.64 kg model geometry), in the sole plane.

- **Tread disc:** 90 mm diameter, underside flush with the forefoot sole (±0.2 mm). Rubber tread, μ ≥ 1.0 on the test floors (ESTIMATE). The forefoot sole gets a 92 mm cut-out around it.
- **Bearing:** IKO CRBH 7013 A crossed-roller bearing (stock): 70 mm bore, 100 mm OD, 13 mm wide, 0.38 kg, C 20.1 kN dynamic, C0 27.7 kN static (datasheet). The outer ring is in the foot plate; the inner ring carries the tread disc.
- **Walking lock (how it locks during walking):** a spring-engaged, solenoid-released hardened index pin into a ring on the disc. It engages with no power (fail-safe), so the foot is rigid for walking, standing and pushes. The pin sits at 40 mm radius and sees 730 / 0.040 = **18,250 N** of shear at the full requirement. A 10 mm through-hardened pin (about 720 MPa shear, 78.5 mm²) holds about 56.5 kN, 3.1× (ESTIMATE). There is one detent per turn, at 0°, so the pin also re-engages after a full 360° turn. The lock releases only on a controller command in kick mode with the heel up, and must re-engage before the next heel strike.
- **Controlled-stop brake (optional):** a friction brake of **62 N·m**. That is 1.25× the tread's floor-friction limit (μ 1.0 × 1.1 kN × 0.045 m = 49.5 N·m): a bigger brake only spins the tread on the floor. The 730 N·m is carried by the lock, not the brake.
- **Free-spin drag:** ≤ 2.0 N·m at 1.1 kN axial (bearing plus seal, ESTIMATE; sim value).
- **Angle range:** continuous rotation mechanically; the sim limits it to ±370° (one full turn either way plus 10°). The angle is read by an absolute magnetic encoder on the disc, and the pin has an engaged switch.

### Interfaces

| To | Interface |
| :--- | :--- |
| Sole | 92 mm cut-out in the forefoot sole. The disc is flush, so the sole outline and walking contact are unchanged when the pivot is locked. Stack height: bearing 13 mm + disc 6 mm + tread 3 mm = 22 mm, inside the 73.7 mm foot structure. |
| Foot plate | Bearing outer-ring seat and clamp ring machined into the foot plate; the lock pin, solenoid and encoder sit beside the bearing, ahead of the ankle. |
| Ankle | No change to the ankle pitch / roll joints or their actuators. The pivot sits below the ankle inside the foot, so the whole leg turns with the foot about the disc. Two new wires per foot (solenoid power, encoder and switch on the foot's existing CAN or sensor run). |

## 3. Stock-first search

| Candidate | Result |
| :--- | :--- |
| Integrated yaw-pivot module with a 730 N·m lock in a foot envelope (about 196 mm wide, 74 mm tall) | None found. |
| Spring-applied electromagnetic brake as the 730 N·m holding element (PRECIMA FDB) | Size 30 holds 200–600 N·m (short of 730 N·m). Size 40 holds 800–1,500 N·m but is 400 mm OD × 120.6 mm tall, about twice the foot's width. **No fit.** |
| Crossed-roller bearing for the pivot | **Stock: IKO CRBH 7013 A** (above). Used inside the custom assembly. |

**Result: custom placeholder (no full stock match), sized to the full 730 N·m requirement**, built around the stock IKO bearing.

## 4. Mass and cost budget (ESTIMATE)

| Line (per foot) | Mass (kg) | Cost (USD) |
| :--- | :--- | :--- |
| IKO CRBH 7013 A bearing | 0.38 (datasheet) | 180.00 ESTIMATE |
| Tread disc, plate and clamp ring (7075, machined) | 0.20 | 220.00 ESTIMATE |
| Index ring, 10 mm pin, spring, solenoid | 0.18 | 90.00 ESTIMATE |
| Foot-plate seat, housing changes, fasteners | 0.18 | 130.00 ESTIMATE |
| Encoder, pin switch, wiring | 0.04 | 30.00 ESTIMATE |
| **Per foot** | **0.98** | **650.00** |
| **Pair** | **1.96** | **1,300.00** |
| Optional 62 N·m brake (custom, per foot) | +0.25 | +150.00 ESTIMATE |

In the sim the 107.64 kg mass-cut model becomes **109.60 kg** with the pivot (0.30 kg on the disc body and 0.68 kg on the foot, per foot). Not yet in SLOT_MAP or the mass budget, because it has no slot yet (risk R6).

## 5. Sim (MuJoCo ESTIMATES, practice seeds only)

The model and generator are opt-in: `OPT_FOOT_PIVOT=1` in `six_foot_optapply.build`, or `python3 sim/mujoco/six_foot_pivot.py build SRC_ROOT OUT_ROOT`. Each foot gets a disc body (`<s>_pivot_pad`), a yaw hinge with its own range and drag (`<s>_foot_pivot`, ±370°, 2.0 N·m), and a walking lock (`<s>_pivot_lock`, an equality, active by default). `set_mode()` switches between lock, free and brake.

Smoke test, Dec 14:

| Check | Result |
| :--- | :--- |
| Compiles with the pivot on (107.64 kg mass-cut root) | Yes: 109.60 kg, 2 lock constraints, 51 DOF. A 0.5 s drop with no control keeps the locked pivot within 0.00005°. |
| Default-off walking unchanged (RETUNE_V3, 107.64 kg, flat 19) | **Identical rows**, 17/19, same as the hip-yaw-corrected run. Off-default builds and batteries never touch the pivot code. |
| Pivot on and locked, walking (RETUNE_V3, flat 19, 109.60 kg) | 17/19 (fails seed9, knee_x1.015), no negative leg gap, median speed 0.717 m/s (0.710 without the pivot). |
| Lock holding 730 N·m (rig, disc held to the floor) | 0.0023° creep. The pin's real backlash and stiffness are not modelled (bench test B3). |

**Full-speed spin twist rig** (`six_foot_pivot.py rig`). A 1.1 kN load column stands on one 90 mm tread disc, heel up, and is turned 360° in 1.0 s at full speed. Practice seeds 0–2 jitter floor μ (0.90–1.05) and load (1,075–1,150 N).

| Case | Tread slip on the floor | Pivot travel | Floor yaw moment on the tread, peak / RMS |
| :--- | :--- | :--- | :--- |
| Locked (today's rigid foot) | **360.0°** every seed (the tread scrubs round) | 0° | 216.04–283.49 / 74.19–90.40 N·m |
| Pivot free | **0.08–0.09°** | 359.91–359.92° | 2.60 / 2.22 N·m (the bearing drag) |

The pivot carries the whole twist, and the stance foot no longer scrubs, so floor friction no longer limits the turn. The simple rim estimate of the floor's limit is 43.88–51.97 N·m across the seeds; the locked case reads higher because of MuJoCo's soft-contact breakaway.

## 6. Bench tests (for the fabricator)

| # | Test | Pass |
| :--- | :--- | :--- |
| B1 | Static lock hold: 730 N·m for 60 s, then a 912 N·m (1.25×) proof load | Creep ≤ 0.5°, no yield, pin still releases |
| B2 | Free-spin drag at 1.1 kN axial, 0–11.8 rad/s | ≤ 2.0 N·m |
| B3 | Lock backlash and torsional stiffness | Backlash ≤ 0.2°; stiffness measured (sim assumes near-rigid) |
| B4 | Lock release and engage under 1.1 kN | Release ≤ 50 ms; engages only within ±1° of the detent; fails safe (engaged) with no power |
| B5 | Tread torsional friction on each test floor at 1.1 kN | Record μ and the limiting moment (the sim assumes about 49.5 N·m at μ 1.0) |
| B6 | Endurance: 10,000 release / spin / re-engage cycles plus walking load cycles | No wear past B1–B4 limits |
| B7 | Axial impact on the disc at 3× body weight (landing stand-in) | No brinelling, B2 still met |
| B8 | Optional brake: 62 N·m dynamic at 11.8 rad/s | ±10 % of 62 N·m, fade measured |

## 7. Open risks

| # | Severity | Risk | Impact | Fix |
| :--- | :--- | :--- | :--- | :--- |
| R1 | **High** | The floor cannot supply the twist. The 730 N·m (583 N·m before margin) is a yaw moment the floor would have to push into the body, but a 90 mm tread reacts only about 49.5 N·m (the whole flat sole about 77 N·m). The pivot stops the foot scrubbing; it cannot create spin. | The full-speed spinning heel kick cannot follow today's reference, pivot or not. | Build the spin's angular momentum in double support (wind-up) and with arm and leg counter-rotation, then free-spin on the pivot: the deferred pivot-path move adjustment, at full speed, not slower spins. Needs Craig's go. |
| R2 | High | Ball stance on a 90 mm disc gives a 45 mm-radius support patch during the spin. | Balance on the disc needs the centroidal-momentum kick controller (balance-rework phases). | Kick-mode balance controller; zero-fall harness checks per move. |
| R3 | Medium | The basis (0.53 m × 1.1 kN) is analysis on the flawed v2 references (ceiling issue H3). | 730 N·m may be high or low. | Re-derive it from the closed-loop pivot-path references once they exist; the lock has 3.1× pin margin. |
| R4 | Medium | Relocking after a spin requires the disc to land within ±1° of a detent. | A missed detent leaves the foot free at heel strike. | Encoder-guided final approach with the brake; the controller blocks heel strike until the pin switch reads engaged. |
| R5 | Medium | Landing loads on the disc are not measured (jump kick). | Bearing or tread overload. | Measure the landing Fz in the sim; bench test B7. |
| R6 | Low | Not yet in SLOT_MAP or the mass budget (+1.96 kg, +$1,300.00 ESTIMATE). | Mass and cost totals understate the pivot build. | Slot it once Craig accepts the spec; rerun buildability then. |

Sim, specs and documentation only; nothing ordered, built or contacted.
