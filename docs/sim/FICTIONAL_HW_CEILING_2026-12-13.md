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

1. **Kung fu sets most of the ceiling.** With a 1.25× margin, ankle roll needs **5.4×** today's stall torque, the elbow **5.2×** and hip yaw **4.725×** (567 N·m against the RobStride RS04's 120 N·m on slot S03; corrected Dec 14, 2026, from 9.5× against the sim's old 59.6 N·m cap, see section 7.3). Kung fu also needs a powered or braked ball-of-foot pivot, a longer sole and about twice today's hip-roll range.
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

## 3.1 Theoretical / hypothetical top-speed walking knee motor (added Dec 17, 2026, Craig voice 5:05 PM PT)

**FICTIONAL CEILING HARDWARE. HYPOTHETICAL: no real stock motor is claimed to exist or to match this row.** Craig asked (voice, Dec 17, 5:05 PM PT): "We should also throw walking at top speed. We should find a, we should just create a theoretical motor, even if one doesn't exist, that matches the knee walking speed we need." This row is a spec for the fictional ceiling only. It changes no slot, part, mass, cost or controller, and it is not a purchase or a design change.

| Item | Demanded peak / continuous (N·m) | Speed demanded | Provisional row with 1.25× margin | Status |
| :--- | :--- | :--- | :--- | :--- |
| Theoretical top-speed walking knee motor | Walking: 537.3 peak (at the raised knee stall cap, so a lower bound) / 123.48 RMS, from the Dec 13 fictional-hardware walk demand; jump kick (analysis): 559 / 202 | Walking with all no-load speeds ×1.5: **16.62 rad/s (158.7 rpm)**, recorded at 107.64 kg, walking 0.741 m/s | Speed **20.8 rad/s (198.6 rpm)**; torque **699 / 252 N·m** (the existing ceiling knee row, section 3) | **Provisional.** Top-speed walking at a chosen target (for example 2.0–3.0 m/s) is **not yet measured** |

**What is measured today (recorded in the repo and the Dec 13 study outputs, MuJoCo ESTIMATES, practice seeds only):**

- Current knee actuator on the real build: slot S04, Encos EC-A13720, 400 / 120 N·m, 126 rpm no-load (`docs/mechanical/SLOT_MAP_6FT_L.md`). The sim knee cap is 358.2 N·m and 13.19 rad/s (126.0 rpm), the "today" value in section 7.2.
- Ceiling knee row (section 3): 699 / 252 N·m and 20.8 rad/s with the 1.25× margin, from 559 / 202 N·m (jump kick, analysis) and 16.6 rad/s (walking at ×1.5 speed, verified).
- Knee speed in normal walking: RETUNE_V3 base at 107.64 kg reached 13.18 rad/s peak, at its 13.19 rad/s no-load speed, walking about 0.68 m/s median.
- Knee speed with all no-load speeds ×1.5 (107.64 kg, 7/19 passing): 16.67 rad/s peak over all runs, 16.62 rad/s on a passing run (seed7, 0.741 m/s). The ideal-hardware "all legs stall ×1.5, speed ×1.3" runs reached 17.04 rad/s (109.26 kg). These are the fastest knee speeds recorded, and they come from raising the motor speed limits, not from a faster planned gait.
- Walking speed reached on the six-foot build: about 0.65–0.80 m/s. The stage-1 speed study found a software-only ceiling of about 0.78–0.80 m/s on the current hardware, with the knee at its no-load speed. No closed-loop walk at 1.2 m/s or above is recorded for the six-foot build, and none at 2.0–3.0 m/s.

**Sizing formula for Friday (demand × 1.25, the section 2 margin):**

- Peak speed row = 1.25 × worst measured peak knee angular velocity (rad/s) over the top-speed walking runs, at any of the five weights, on the 20 practice perturbations. Convert with rpm = rad/s × 60 / (2π).
- Peak torque row = 1.25 × worst measured peak knee torque. Continuous row = 1.25 × worst knee RMS torque.
- Take the larger of this row and the existing ceiling knee row (699 / 252 N·m, 20.8 rad/s), so the jump kick torque is still covered.
- Measure on passing and failing runs separately, and report the walking speed actually reached. If the top-speed gait falls, the knee demand is not yet the top-speed demand; say so rather than locking the row.
- Use the peak, not a percentile. Log the knee caps lifted for the demand measurement, as for the shoulder rows.

### 3.1.1 1.35 m/s normal-walking custom knee motor, combined with the kung fu ceiling knee (added Dec 17, 2026, Craig voice 5:14 PM PT)

**ESTIMATE throughout this subsection.** Craig said (voice, Dec 17, 5:14 PM PT): "Okay, throw that one in there because honestly, custom, be like, custom costs hardly any more to get it walking normal speed." The custom knee sized for normal walking speed is folded into the Unit-1 kung fu hardware upgrade path, as one combined knee that covers both normal walking and kung fu.

- **Target walking speed:** normal human walking, **1.35 m/s (about 3 mph)**. Today's stock knee walks at about 0.65–0.80 m/s, roughly half speed, because the knee reaches its no-load speed on today's short-step gait (about 0.41 m steps).
- **Stock knee today:** slot S04, Encos EC-A13720, 400 / 120 N·m, 126 rpm rated speed (139 rpm peak), 11.4:1, 3.109 kg (datasheet), $4,740 per pair.

| Spec | Stock EC-A13720 today | Normal-walk custom knee (ESTIMATE) | Combined normal-walk + kung fu knee (ESTIMATE) |
| :--- | :--- | :--- | :--- |
| No-load speed | 126 rpm (13.19 rad/s) | about 315 rpm (33 rad/s) | **about 315 rpm (33 rad/s)** |
| Peak / continuous torque | 400 / 120 N·m | 672 / 154 N·m (demand × 1.25) | **699 / 252 N·m** |
| Gear ratio | 11.4:1 | about 4.6–6:1 | about 4.6–6:1 |
| Mass each | 3.109 kg | about 4–5.5 kg | about 4–5.5 kg |
| Cost per pair | $4,740 | $4,000–$8,000 small batch; $6,000–$12,000 prototype | same custom knee |

- **Speed basis:** about 315 rpm (33 rad/s) covers 1.35 m/s on today's short-step 0.41 m gait with the 1.25× margin; the bare demand is 22.5–26.1 rad/s. A brisk 1.6 m/s walk would need about 319–369 rpm. These are computed ESTIMATES from the Dec 17 sizing, not closed-loop sim results: no closed-loop walk at 1.35 m/s is recorded.
- **Torque basis:** the combined row takes the larger of the normal-walk row (672 / 154 N·m, demand × 1.25) and the kung fu ceiling knee row (699 / 252 N·m, jump kick), so **699 / 252 N·m** covers both.
- **Architecture:** about 4.6–6:1 quasi-direct-drive / planetary reduction on a larger-diameter stator.
- **Cost per pair (ESTIMATE):** $4,000–$8,000 in small batch (−$740 to +$3,260 against the $4,740 stock pair), or $6,000–$12,000 for a prototype (+$1,260 to +$7,260). This matches Craig's point that the custom knee costs hardly any more than stock.
- **Electrical:** at 48 V the multi-kW knee peaks draw about 80–190 A per knee, against the 100 A leg contactor and the 150 A main fuse. A 72–96 V knee bus cuts the peak current roughly in half and makes 315 rpm easier to reach. Not yet priced.
- **Caveats:** a faster knee alone is not proven to reach 1.35 m/s, because hip pitch and ankle pitch torque and balance also bind. If a future controller unlocks human-like long steps (about 0.72 m) instead of 0.41 m, 1.35 m/s would need only about 11 rad/s (105 rpm).
- **Relation to the 5:05 PM PT row:** the provisional top-speed row above (20.8 rad/s, 198.6 rpm) stays as the record of the measured ×1.5-speed walking demand. The combined 1.35 m/s knee (about 315 rpm, 699 / 252 N·m) is the knee for the upgrade path. Walking faster than 1.35 m/s ("top speed") is still not measured.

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
| Hip yaw ×1.5 (of the old 59.6 N·m cap, 89.4 N·m) | 18 |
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
| Walking battery, hip yaw at the RS04's 120 N·m / 200 rpm (Dec 14) | 16 / 16 / 17 / 18 / 15 | verified |
| PUSH19, hip yaw at the RS04's 120 N·m / 200 rpm (Dec 14) | 7 / 5 / 9 / 14 / 12 | verified |
| Kung fu set (5 moves) | 0 / 19 at every weight | analysis |
| Goal | 19 / 19 on every task at every weight | — |

### 7.2 Per-joint shortfall (fictional peak with margin ÷ today's stall)

| Joint / item | Today | Fictional ceiling | Ratio |
| :--- | :--- | :--- | :--- |
| Ankle roll | 120 N·m | 652 N·m | **5.4×** |
| Elbow | 90 N·m, 20.4 rad/s | 469 N·m, 31 rad/s | **5.2×** torque, 1.5× speed |
| Hip yaw | 120 N·m (RobStride RS04 on S03; the sim cap was 59.6 N·m until Dec 14) | 567 N·m | **4.725×** |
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

### 7.3 Hip yaw correction (Dec 14, 2026)

Slot S03 hip yaw is a RobStride RS04 at 1:1 (120 N·m peak, 40 N·m rated, 200 rpm, 1.42 kg). The sim had been capping it at 59.579 N·m and 195 rpm, the size-ladder value of the drawn small-L servo (XM430-W350-T: 379.24 N·m × ρ 0.15710169). The earlier 9.5× gap was measured against that cap; against the real part it is **567 / 120 = 4.725×**. Since Dec 14 the sim uses the RS04 limits by default (`sim/mujoco/six_foot_optapply.py`, `OPT_HIPYAW_RS04_LIMITS`). Re-running RETUNE_V3 with the corrected limits (practice sets only) gives walking **16 / 16 / 17 / 18 / 15** (82/95, was 87/95) and PUSH19 **7 / 5 / 9 / 14 / 12** (47/95, was 53/95). Hip yaw now reaches the 120 N·m cap, with RMS up to 39.94 N·m on passing walking runs and 51.62 N·m over all walking and PUSH19 runs, against the 40 N·m rating. This matches issue H2: the RETUNE_V3 gains assume the old caps.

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
