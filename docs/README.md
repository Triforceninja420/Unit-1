# FICTIONAL_HW_CEILING_2026-12-13.md — six-foot L fictional-hardware ceiling for the unified 19/19 bar (documented example of the hardware-and-controller gap)

**FICTIONAL DESIGN CEILING. Every number is an ESTIMATE.** Written by Jaden on Dec 13, 2026, at Craig's request (voice, 9:12 AM PT), to document the gap between today's build and the goal of **19/19 on every task at all five weights** (104.58, 106.11, 107.64, 107.80 and 109.26 kg).

- **Today's build** means the 107.64 kg mass-cut build with the gait RETUNE_V3 (local commit `f18791c`, which is not on main).
- **This is not a design change.** No slot, part, mass, cost or controller on main changes because of this page. It is a record of what 19/19 would demand if the hardware had no real-world limits, and of why hardware alone would not get there.
- **Practice sets only.** The runs used the flat 19 practice battery (ROBUST + TUNE) and PUSH19. No held-out set (HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9/10, stair held-out) was run.
- **Labels:**
  - **verified** means closed-loop MuJoCo runs.
  - **analysis** means inverse dynamics on keyframed reference moves, with no closed-loop controller.
  - **spec** means demanded value plus margin, not a sim result.
- **The ceiling is a spec, not a proven result.** No hardware configuration tried reached 19/19 in the sim (see section 6).
- Source: the fictional-ceiling study of Dec 13, 2026, 7:46–7:57 AM PT, and the earlier kung fu and ideal-hardware studies. The same content is on the Page "Unit-1 fictional-hardware ceiling (unified 19/19)".

## 1. Upshot

1. **Kung fu sets most of the ceiling.** With a 1.25× margin, hip yaw needs **9.5×** today's stall torque, ankle roll **5.4×** and the elbow **5.2×**. Kung fu also needs a powered or braked ball-of-foot pivot, a longer sole and about twice today's hip-roll range.
2. **Hardware alone does not reach 19/19.** PUSH19 (0.5 m/s pushes) stayed at 13/19 or below in every fictional configuration, because the controller cannot take a recovery step.
3. **RETUNE_V3's gains assume today's torque and speed limits.** Raising the hip-pitch cap 1.5× dropped walking to 3/19, and raising all no-load speeds 1.5× dropped it to 7/19. The ceiling therefore needs a controller whose gains do not depend on the caps.

## 2. Margin

The margin is **1.25×** on peak torque, **1.25×** on RMS (continuous) torque and **1.25×** on peak speed. It is applied to the worst demand over walking, PUSH19 and the kung fu moves, at any of the five weights.

## 3. Fictional-hardware spec: per-joint demands (ESTIMATE, spec)

"Continuous" is the RMS torque over the move or run.

| Joint | Demanded peak / continuous (N·m) | With 1.25× margin, peak / continuous (N·m) | Speed with margin (rad/s) | Driving task | Worst weight (kg) | Basis |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Hip yaw | 454 / 164 | 567 / 205 | 6.5 | Spinning heel kick | 109.26 | analysis |
| Hip roll | 529 / 168 | 662 / 210 | 6.6 | Walking with raised cap / roundhouse | 107.64–109.26 | verified walk + analysis |
| Hip pitch | 580 / 142 | 725 / 177 | 10.3 | Walking with raised cap | 107.64 | verified (lower bound, at cap) |
| Knee | 559 / 202 (16.6 rad/s demanded) | 699 / 252 | 20.8 | Jump kick (torque), walking at ×1.5 speed (speed) | 109.26 / 104.58 | analysis (torque), verified (speed) |
| Ankle pitch | 675 / 253 | 844 / 317 | 6.8 | Walking + PUSH19 (at cap); punch combo 649 | 104.58 | verified (lower bound, at cap) |
| Ankle roll | 522 / 162 | 652 / 203 | — | Spinning heel kick, one-foot balance | 109.26 | analysis (lower bound, at cap) |
| Shoulder pitch | 400 / 148 | 500 / 185 | 7.9 | Punch combo | 107.64 | analysis |
| Shoulder roll | 207 / 58 | 259 / 73 | — | Spinning heel kick | 107.64 | analysis |
| Shoulder yaw | 28.2 / 11.2 | 35 / 14 | — | Manipulation stand-in (earlier sim) | — | verified (earlier) |
| Elbow | 376 / 103 (24.8 rad/s demanded) | 469 / 128 | 31 | Punch combo (4 punches in 2.0 s) | 104.58 | analysis |
| Wrist | 13.5 / 3.3 | 17 / 4.1 | — | Walking arm swing | 107.64 | verified |

Other hardware items in the ceiling (ESTIMATE, spec unless noted):

| Item | Demand | Fictional ceiling | Basis |
| :--- | :--- | :--- | :--- |
| Foot pivot | Yaw moment / Fz up to 0.53 m (spinning heel kick) | Powered or braked ball-of-foot pivot, about 730 N·m (0.53 × about 1.1 kN × 1.25) | analysis |
| Sole length | Balance point (ZMP) leaves the support foot by up to 0.24 m in the kick references; the 40 N·s strike bar needs a half-length of 0.129–0.141 m | Half-length 0.13–0.14 m against 0.111 m today for the strike bar; up to ≥ 0.44 m with 1.25× margin to cover the 0.24 m ZMP excursion, unless a momentum controller supplies the same reach (see section 4) | analysis |
| Sole friction | — | μ ≥ 1.75 nominal (0.96 needed on the ×0.55 friction run) | analysis |
| Mass | Today's 107.64 kg build | 102–104 kg, same COM height. A 5 % lighter build helped walking (F2); the strike bar favours heavier, because the allowed impulse scales with mass | verified (F2) + analysis |
| Range of motion | Hip roll abduction 45°, hip flexion 98°, hip yaw ±45° | Hip roll abduction ≥ 75° (about 2× today) to ≥ 90° in the later ceiling; hip flexion ≥ 105°; hip yaw ±50°; knee 0–135° (unchanged) | analysis |

## 4. Kung fu requirements (analysis only)

The kung fu set is five moves: spinning heel kick, roundhouse, jump kick, rapid punch combo and low sweep. It is scored on a 19-run battery that uses the walking battery's practice perturbations. **No closed-loop kung fu controller was written or run, so every kung fu figure is analysis.**

- **Ball-of-foot pivot.** The spinning moves need a yaw moment / Fz of up to 0.53 m in the v2 references (0.41 m in the first pass), against about 0.07 m that torsional friction can give on today's foot. The ceiling is a powered or braked (or clutched) ball-of-foot pivot of about 730 N·m.
- **Longer sole.** To keep the COM within 5 cm after a 40 N·s strike with an ankle strategy on one foot, the sole half-length needs to be **0.129–0.141 m, against 0.111 m today**. In the v2 references the ZMP leaves the support foot by up to 0.24 m, which gives the larger fictional figure of ≥ 0.44 m with margin, or the same reach from a centroidal-momentum controller.
- **Hip-roll range.** Kicks at mid-section height with ≤ 15° torso lean need hip-roll abduction of about **75°, against 45° today** (about 2×). The later fictional ceiling lists ≥ 90°. With today's ranges the roundhouse foot reached 0.80 m and the heel kick 0.47 m. With the range limits removed, the v2 references reach **roundhouse 0.99 m** and **heel kick 1.11 m**.
- **Sweep.** In the v2 references the sweep foot stays 0.03 m above the floor (it went below the floor in the first pass).
- **Elbow correction.** The earlier elbow figure of **909 N·m** was mostly the model's built-in servo D-gain damping (39.4 N·m·s/rad × 24.8 rad/s), not the skin spring (the skin spring changes it by less than 5 %). The corrected elbow demand is **376 N·m** peak before margin, at a 0.12 s punch extension, and 469 N·m with the 1.25× margin.
- **Still flawed.** The soles still touch in the yaw-arc moves (−59 to −102 mm), and the ZMP leaves the support foot by up to 0.24 m. The strike impulses (20 / 40 N·s) are uncited ESTIMATES.
- **Pass count.** Kung fu is **0/19 at every weight**, on current hardware and on every fictional point (analysis).

## 5. Controller requirements (one parameter set)

The ceiling needs **one controller with one parameter set** across all five weights, with these modes:

| Mode | Requirement |
| :--- | :--- |
| Walk | The RETUNE_V3 gait (swing clearance 0.30 m, step-width floor), but with **gains that do not depend on the torque or speed caps**. |
| Step-recovery | A **recovery-step mode** (capture-point step) for 0.5 m/s pushes from any direction. No hardware change lifted PUSH19 past 13/19 without it. |
| Kick | Centroidal-momentum balance on one foot, torso within 15° of upright, COM within 5 cm of the reference move's COM, driving the ball-of-foot pivot during spins. |
| Brace | Absorb the strike impulse (20–40 N·s) and return to stance within 2 s, using the ankle, the hip or a step. |

**Move the torque limits inside the controller.** The controller should apply its own command limits, so its gains stay the same when the hardware caps change (cap-independent gains). Then retune on the fictional caps.

## 6. What the sim showed (verified, MuJoCo, RETUNE_V3, 107.64 kg cut unless noted)

- **No fictional configuration tried reaches 19/19.**

Raising one cap 1.5× at a time, walking at 107.64 kg:

| Change | Walking passes / 19 |
| :--- | :--- |
| RETUNE_V3 base | 19 |
| Knee stall ×1.5 | 19 |
| Ankle pitch stall ×1.5 | 19 |
| Hip yaw ×1.5 | 18 |
| Ankle roll ×1.5 | 16 |
| Hip roll ×1.5 | 15 |
| All no-load speeds ×1.5 | **7** |
| Hip pitch ×1.5 | **3** |

Fictional configurations, passes / 19 at 104.58 / 106.11 / 107.64 cut / 107.80 / 109.26 kg:

| Configuration | Walking | PUSH19 |
| :--- | :--- | :--- |
| F1: V3 + knee and ankle pitch ×1.5 | 16 / 17 / – / 18 / 17 | 9 / 10 / 11 / 11 / 9 |
| F2: F1 + 5 % lighter (best fictional PUSH19: **13/19**) | 17 / 19 / 18 / 16 / 18 | 9 / 13 / 12 / 10 / 9 |
| F3 / F4: sole ×1.4, friction ×1.5, ankle ×2–2.5 | — | 0 / 19 (modelling artifact, see issue M1) |

## 7. Gap from today: RETUNE_V3 (`f18791c`) on the 107.64 kg mass-cut build

### 7.1 Pass counts today (out of 19, at 104.58 / 106.11 / 107.64 cut / 107.80 / 109.26 kg)

| Task | Today | Label |
| :--- | :--- | :--- |
| Walking battery | 18 / 16 / 19 / 17 / 17 | verified |
| Crossing-free gait | 19 at every weight (no leg crossing on any run) | verified |
| PUSH19, 0.5 m/s | 11 / 10 / 10 / 11 / 11 | verified |
| Kung fu set (5 moves) | 0 / 19 at every weight | analysis |
| Goal | 19 / 19 on every task at every weight | — |

### 7.2 Per-joint shortfall (fictional peak with margin ÷ today's stall)

| Joint / item | Today | Fictional ceiling | Ratio |
| :--- | :--- | :--- | :--- |
| Hip yaw | 59.6 N·m | 567 N·m | **9.5×** |
| Ankle roll | 120 N·m | 652 N·m | **5.4×** |
| Elbow | 90 N·m, 20.4 rad/s | 469 N·m, 31 rad/s | **5.2×** torque, 1.5× speed |
| Shoulder roll | 120 N·m (36 N·m walking cap) | 259 N·m | **2.2×** |
| Knee | 358 N·m, 13.19 rad/s | 699 N·m, 20.8 rad/s | **1.95×** torque, **1.58×** speed |
| Hip roll | 353 N·m (145 N·m continuous) | 662 / 210 N·m | **~1.9×** (1.88×; RMS 1.45×) |
| Ankle pitch | 450 N·m | 844 N·m | **~1.9×** (1.88×) |
| Hip pitch | 387 N·m, 7.8 rad/s | 725 N·m, 10.3 rad/s | **~1.9×** (1.87×; speed 1.32×) |
| Shoulder pitch | 320 N·m (120 N·m walking cap) | 500 N·m | 1.56× |
| Wrist | 14 N·m | 17 N·m | 1.2× |
| Shoulder yaw | 60 N·m | 35 N·m | 0.58× (already enough) |
| Sole half-length | 0.111 m | 0.13–0.14 m (strike bar); up to 0.44 m (ZMP excursion, fictional) | 1.2×; up to 4× |
| Hip-roll abduction range | 45° | ~75° (later ceiling ≥ 90°) | ~1.7–2× |
| Foot pivot | none (friction only, about 0.07 m yaw moment / Fz) | ball-of-foot pivot, about 730 N·m | new hardware |

## 8. Issues

| # | Severity | Issue | Impact | Fix |
| :--- | :--- | :--- | :--- | :--- |
| H1 | **High** | Hardware alone does not reach 19/19: no configuration tried reached it, and PUSH19 topped out at 13/19. | The ceiling is a spec, not a proof; push recovery stays near 50 % whatever the hardware. | Add a recovery-step controller, then rerun PUSH19 and walking at the fictional caps. |
| H2 | **High** | RETUNE_V3's gains depend on today's torque and speed caps (hip pitch ×1.5 → 3/19, all speeds ×1.5 → 7/19). | Stronger or faster parts make walking worse. | Move the torque limits inside the controller (cap-independent gains), then retune. |
| H3 | **High** | The kung fu reference moves are analysis only: the soles still touch in the turning moves, and the balance point leaves the support foot by up to 0.24 m. | The kung fu numbers are estimates from flawed references, and no kick has been run closed-loop. | Reoptimize the moves with collision and balance (ZMP) limits, and build a closed-loop kick controller. |
| M1 | Medium | The bigger-sole test (F3 / F4) fell on every run, an artifact of rescaling the foot geoms in place during the run. | The benefit of a bigger sole is untested. | Rebuild the foot geometry in the model instead of scaling it at runtime. |
| M2 | Medium | Several walking and push peaks sit at the motor cap, so they are lower bounds. | Hip pitch, ankle pitch and ankle roll may need more than listed. | Rerun with caps raised independently of the controller. |

The next step that could show 19/19 is a recovery-step controller with the torque limits inside it, rerun at the ceiling limits (practice seeds only).

Sim, specs and documentation only; nothing ordered, built or contacted.
