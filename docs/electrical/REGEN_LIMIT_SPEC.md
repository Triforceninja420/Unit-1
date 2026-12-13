# REGEN_LIMIT_SPEC.md — Unit-1 six-foot L: firmware regenerative-braking limit (replaces a second hardware clamp)

**Status:** SPEC ONLY. Written by Jaden (executor) on Sat Dec 12 2026, about 7:40–8:10 PM PT. Local only: nothing committed, pushed, opened as a pull request, ordered or sent. No firmware code is changed. Every threshold below is a **proposal (ESTIMATE)** for review, not an approved spec.
**Basis:** repo Triforceninja420/Unit-1 main **1fd128a** (PR #72 girdle + neck roll merged, 102.77 kg ESTIMATE), read-only clone at /workspace/unit1_regen/repo. Inputs: docs/mechanical/SLOT_MAP_6FT_L.md, docs/electrical/REGEN_BRAKING.md, docs/electrical/ELECTRONICS.md, and /workspace/unit1_powerspec/POWER_BOARDS_SPEC.md (S67 leg clamp, S63 hand-rail converters, open item A13).
**Pack:** 13S6P Molicel P50B, 54.6 V full (4.20 V/cell), 46.8 V nominal. BMS: JK PB2A16S20P (S53).

---

## 0. Summary

1. **Why firmware.** Arm, torso, neck and girdle regen on the non-leg bus (+B) reaches the pack through K2. At full charge the BMS does not open the pack path on a cell over-voltage (repo finding), so regen at 100 % state of charge (SOC) pushes the cells past 4.20 V (power spec A13). The choice was a second hardware clamp on +B or a firmware braking limit. This spec is the firmware limit.
2. **Leg bus is different.** Leg regen cannot reach the pack, because D1 is one-way. It goes to the other leg loads and to the S67 clamp (ON 56.5 V, OFF 55.8 V, 1.6 kW, ceiling 58 V). The power spec already asks for a firmware +LEG braking-power limit of **≤ 1.5 kW**. This spec includes it.
3. **Sim finding (ESTIMATE, from new logs, section 5).** In the 19 practice flat runs at 102.77 kg, leg braking power averages about **790 W** while walking and peaks at **8.0–11.8 kW** (1 ms samples), or **3.2–4.2 kW** after 20 Hz smoothing. The legs brake above 1.5 kW for about **18 %** of walking time. The excess over 1.5 kW is **0.86–1.04 kJ per run** (about 7 s of walking), close to the S67 pulse rating of 1.09 kJ. **The 1.2 kW walking estimate in the power spec is low by about 3×.** Either the firmware limit must clip real walking braking, or the clamp needs the heavier 1.0 Ω / 3.2 kW option. This is a design question (section 9).
4. **Non-leg regen is small:** peak 84–163 W, about 11 W mean while walking, at most about 7.5 J in any 200 ms. A firmware limit on the non-leg joints costs almost nothing in motion.
5. **Fall (seed8):** from the start of the fall to the end of the log (5.3–5.93 s) the legs braked **686 J** and the non-leg joints **14 J**. The fall log stops when the robot is down, so treat this as a lower bound.
6. **Torso roll AK80-64 (S30)** has a 52 V driver maximum, below the 54.6 V full charge (fabchecks finding). No regen threshold can fix that. It is flagged, not solved here.

---

## 1. Bus topology and regen paths

| Bus | Fed by | Loads (slot map branches S78) | Where regen goes | Sink limit |
|---|---|---|---|---|
| +B / non-leg (+NL) | pack through K1, K2 | left arm, right arm, torso/waist/neck/head/girdle, logic, hand-rail brick inputs | **back into the pack** through K2 (bidirectional contactor) | pack charge acceptance, which is about 0 at full charge |
| +L / leg | +B through the one-way ideal diode D1, plus the reserve bank (S66) | left/right leg hip-knee, left/right leg ankle-toe | other +LEG loads, +LEG capacitance, **S67 clamp**. Never the pack or the bank (D1 and the bank path are one-way) | S67: 1.6 kW at 56.5 V; the firmware limit is ≤ 1.5 kW |
| Hand 12 V rails (2 × S63) | bricks from +B (one-way buck) | 16 × STS3215 per hand | rail bulk capacitance (4.7–10 mF) and the **60 A-class output OVP / eFuse, trip about 13.8 V** | STS3215 max 14 V; brick output OVP 13.5–16.5 V is too high |
| Eye 6 V rail | Pololu buck from 12 V (one-way) | 2 × STS3032 | rail capacitance | STS3032 limit (small energy) |

Open dependencies (from the power spec): **A1**, D1 has no six-foot slot; **A2**, S62 is one bar but two bus sections are needed. The leg-side logic below assumes D1 is fitted as a reverse-blocking diode.

**Sensing assumed:** bus voltage on +B and on +LEG, and pack current with sign (the JK BMS current sensing, S41). Whether the six-foot controller reads all three is **TBD (for the fabricator)**. If +LEG voltage is not sensed, the leg limiter uses the S67 CLAMP_ACTIVE status line plus the estimated regen power.

---

## 2. Bus over-voltage thresholds

The limits are set by the hardware: fuses are 58 V class, the actuators are 60 V max (RobStride; X15-450 and Encos on the same bus), and the S67 clamp turns on at 56.5 ± 0.5 V. The full-charge resting bus is 54.6 V, and the charger tolerance adds up to about 55.2 V.

### 2.1 Non-leg bus +B (pack side): the firmware limit replaces the second clamp

| Level | +B voltage | Cell equivalent | Extra condition | Firmware action |
|---|---|---|---|---|
| **Warn** | ≥ 55.3 V | ≥ 4.25 V | or pack current into the pack while max cell ≥ 4.15 V | log and telemetry flag. Non-leg regen budget set from section 2.3 |
| **Derate** | ≥ 55.6 V | ≥ 4.28 V | | non-leg regen torque scaled linearly from 100 % at 55.6 V to 0 % at 56.0 V |
| **Cutoff** | ≥ 56.0 V | ≥ 4.31 V | | non-leg regen torque = 0 (braking joints go to damping only as far as the driver allows; no commanded braking against motion). Motoring is not limited |
| Release | < 55.2 V for 500 ms | | and regen budget > 0 | ramp limits back at 20 %/s |

The cutoff sits below the S67 turn-on (56.5 V) and leaves 2.0 V to the 58 V fuse class.

### 2.2 Leg bus +LEG (clamp side)

| Level | +LEG voltage | Firmware action |
|---|---|---|
| **Warn** | ≥ 56.0 V, or CLAMP_ACTIVE asserted | log. Leg regen power budget drops to 1.5 kW (section 4) |
| **Derate** | ≥ 56.8 V (clamp should be on) | leg regen power budget scaled from 1.5 kW at 56.8 V to 0.5 kW at 57.5 V |
| **Cutoff** | ≥ 57.5 V | leg regen torque = 0 on every leg joint. Fault F2 (clamp not holding) |
| Hardware ceiling | 58.0 V (fuse class), 60 V absolute (actuators) | S67 must hold ≤ 58 V at rated clamp power |

### 2.3 BMS and pack charge limits at full charge

- **Cell limit:** P50B charge voltage 4.20 V/cell (datasheet, repo REGEN_BRAKING.md). Charge current: 5.0 A standard, 25 A maximum per cell, so 30 A standard and 150 A maximum for 6P (Molicel figures as quoted in the repo dock doc).
- **Pack resistance:** about 27.7 mΩ for the cells (13 × 12.8 mΩ / 6), plus feed resistance. Call it about 30 mΩ (ESTIMATE).
- **Rule (proposed):** the allowed regen current into the pack is
  I_allow = min(I_chg_bms, max(0, (4.20 − V_cell,max) × 13 / R_pack)), and I_chg_bms is the BMS charge-current setting (TBD, for the fabricator).
  - Max cell ≥ 4.18 V: I_allow ≈ 0. The non-leg regen budget is **0 W**.
  - Max cell 4.10–4.18 V: I_allow is a few amps. Budget = I_allow × V_bus.
  - Max cell < 4.10 V: budget = min(30 A, I_chg_bms) × V_bus, about 1.4 kW at 46.8 V. Non-leg regen (≤ 163 W peak in sim) never reaches this.
- **Without cell data:** if the BMS cell readings are not available to the controller, use SOC ≥ 95 % or resting +B ≥ 54.3 V as "near full", and set the budget to 0. This is conservative.
- **Why voltage alone is not enough:** at full charge a small regen current raises the cells only slightly at first, and the BMS does not disconnect. So the SOC / cell gate acts **before** the voltage thresholds in 2.1. The voltage thresholds are the backstop.

### 2.4 Hand 12 V rails

| Level | Rail voltage | Action |
|---|---|---|
| Warn | ≥ 12.8 V | log |
| Derate | ≥ 13.2 V | finger regen (braking) speed limit scaled down |
| Firmware cutoff | ≥ 13.5 V | finger braking torque = 0 |
| Hardware | about 13.8 V | 60 A-class OVP / eFuse trips (part pick for the fabricator, power spec A11) |
| Servo limit | 14.0 V | STS3215 maximum |

The hand-rail node (XIAO hand node) needs a rail-voltage reading for this. Whether it has one is **TBD (for the fabricator)**. Without one, the fallback is a fixed finger braking-speed limit (section 3, last row).

---

## 3. Per-actuator regen caps

Two caps apply to every joint, and the lower one wins:
- **Torque cap while braking:** the braking torque is capped at the actuator's **continuous** rating. Peak torque stays allowed for motoring.
- **Power cap while braking:** P_regen = |τ·ω| while τ and ω have opposite signs. This is mechanical power at the joint, an upper bound on the electrical regen.

Caps are allocated from the bus budgets (section 4). The table gives the per-actuator ceiling used when the bus budget is not binding. Ceilings are about 1.0–1.3 × the peak regen power seen in the sim (20 Hz smoothed), rounded. They are proposals (ESTIMATE).

| Slot | Joint | Actuator (count) | Cont. torque N·m | Braking torque cap N·m | Peak regen in sim, raw / 20 Hz (W) | Proposed regen power ceiling per actuator (W) | Bus |
|---|---|---|---|---|---|---|---|
| S01 | Hip pitch | MyActuator X15-450 (2) | 145 | 145 | 2958 / 1399 | 1600 | +LEG |
| S02 | Hip roll | MyActuator X15-450 (2) | 145 | 145 | 1333 / 626 | 800 | +LEG |
| S03 | Hip yaw | RobStride RS03 (2) | 21 | 21 | 330 / 189 | 250 | +LEG |
| S04 | Knee | Encos EC-A13720 (2) | 120 | 120 | 5148 / 2323 | 2500 | +LEG |
| S05 | Ankle pitch | MyActuator X15-450 (2) | 145 | 145 | 2404 / 1689 | 1800 | +LEG |
| S06 | Ankle roll | RobStride RS04 (2), through 0.6:1 crank | 40 | 40 | 748 / 511 | 600 | +LEG |
| S11 | Toes | RobStride RS05 (10) | 1.8 | 1.8 | < 1 / < 1 | 5 | +LEG |
| S07 | Shoulder pitch | RobStride RS03 (2) | 21 | 21 | 70 / 51 | 70 | +B |
| S08 | Shoulder roll | RobStride RS06 (2) | 11 | 11 | 19 / 14 | 20 | +B |
| S09 | Shoulder yaw | RobStride RS05 (2) | 1.8 | 1.8 | 1.8 / 1.5 | 3 | +B |
| S10 | Elbow | RobStride RS03 (2) | 21 | 21 | 33 / 26 | 35 | +B |
| S20–S22 | Forearm roll, wrists | RobStride RS05 (6) | 1.8 | 1.8 | 12 / 11 | 15 | +B |
| S23 | Neck tilt | RobStride RS06 (1) | 11 | 11 | 14 / 9 | 15 | +B |
| S24, S27 | Head yaw, jaw | RobStride RS05 (2) | 1.8 | 1.8 | < 1 | 3 | +B |
| S25 | Neck roll | RobStride RS00 (1) | 5 | 5 | 2.6 / 1.4 | 5 | +B |
| S28 | Waist yaw | RobStride RS03 (1) | 21 | 21 | not modelled separately | 35 | +B |
| S29 | Torso pitch | MyActuator X12-320 (1) | 85 | 85 | not modelled separately | 200 | +B |
| S30 | Torso roll | CubeMars AK80-64 (1) | 48 | 48 | not modelled separately | 100 (see 52 V flag) | +B |
| S31 | Girdle elevation | MyActuator RMD-X8-P18-90-C-N (2), 1:1 (replaces RS04 + custom 3:1 stage; local revision, see note) | 25 rated | 25 | 22 / 17 (joint side, logged with the RS04 + 3:1 model) | 30 | +B |
| S32 | Girdle protraction | RobStride RS03 (2) | 20 | 20 | 10 / 8.5 | 15 | +B |
| S33 | Knee stage-2 release | RobStride RS05 (2) | 1.8 | 1.8 | not modelled | 5 | +LEG (assumed) |
| S12–S19 | Fingers, thumbs | Feetech STS3215-C018 (32), 12 V | — | 50 % of stall (proposal) | not modelled (hands are rigid blocks in sim) | fallback: braking speed ≤ 50 % of no-load speed | hand 12 V |

**S31 update (steering note, 7:47 PM PT):** girdle elevation is now the **MyActuator RMD-X8-P18-90-C-N**, 1:1, on the pack-side bus (+B). Source: /workspace/unit1_hwdesign/S31_stage.md, a local revision pending Craig's OK, not on main 1fd128a. Its voltage window is 10–57 V: it **alarms at 57–60 V** and **can be damaged above 60 V**. So the pack-side derate must start before 56 V.

**Check of the +B thresholds against the X8-P18-90:**
- Derate starts at **55.6 V**, which is 0.4 V before 56 V and 1.4 V below the 57 V alarm. Pass.
- Regen braking reaches zero at the **56.0 V** cutoff, 1.0 V below the alarm and 4.0 V below the damage level. Pass.
- Margin caveat: the controller acts within 20 ms (section 4). Millisecond spikes from passive rectification are not stopped by firmware. The X8 alarm starts at 57 V, 1.0 V above the cutoff, so a spike of more than 1.0 V above the cutoff would reach the alarm band. The +B bus capacitance is not measured (bench B-R1). Non-leg regen peaks are ≤ 163 W in the sim, so spikes on +B are expected to be small. Bench B-R4 should record the +B peak with the X8 fitted.
- The sim logs in section 5 used the earlier RS04 + 3:1 girdle model. The joint-side power is the same order, so the S31 ceiling of 30 W is kept.

Regen current at the bus follows from power: I_regen ≈ η × P_regen / V_bus. With η ≈ 0.8 (ESTIMATE) and V_bus = 54.6 V, 1 kW of joint braking returns about 14.7 A. Driver regen-current registers and their units are **TBD (for the fabricator)**. Until they are confirmed, the limiter is written in torque and speed, which the controller already commands.

The knee reaches its no-load speed in the sim: peak knee speed is 13.2–14.4 rad/s (126–137 rpm) against 126 rpm no-load. Above no-load speed the driver cannot hold back the back-EMF, and the body diodes rectify onto the bus whatever the firmware commands. **A firmware limit cannot stop passive rectification.** The S67 clamp remains the protection for that case.

---

## 4. Coordinated derate across the CAN buses

The six-foot has **10 CAN buses** (S79, about 95 nodes, ESTIMATE). The bus-to-joint assignment is not in the repo, so the scheme below does not depend on it.

**Supervisor (motion controller), every 10 ms control tick:**
1. Read +B, +LEG, pack current sign, max cell voltage or SOC, S67 CLAMP_ACTIVE and resistor NTC.
2. Compute two budgets:
   - **B_NL**, the non-leg regen budget (W): from section 2.3, then reduced by the 2.1 voltage levels.
   - **B_L**, the leg regen budget (W): 1.5 kW normally. Lower it per 2.2. Also lower it if the S67 resistor NTC reports over-temperature.
3. Estimate each joint's regen power for the next tick from commanded torque and measured speed: P̂_i = max(0, −τ_cmd,i × ω_i).
4. Scale by priority. Joints are cut in this order until the sum fits the budget:
   1. Non-leg, non-balance joints: arms, wrists, neck, head, girdle.
   2. Torso and waist.
   3. Swing-leg joints and toes.
   4. Stance-leg joints last. These carry balance, so they keep regen longest.
   Within a class, scale all joints by the same factor.
5. Apply the per-actuator ceilings from section 3.
6. Send the result.

**Broadcast:** one regen-limit frame per CAN bus per tick (10 frames, well under 1 % of a 1 Mbit bus). Frame contents: sequence counter, B_L and B_NL scale class, fault bits. Per-joint limits go in the normal command frame (torque limit or current limit field), so no extra traffic per joint.

**Actuator-side rule:** the driver or the controller clamps only the braking part of the torque. If τ and ω have opposite signs, |τ| ≤ τ_brake_limit. Motoring torque is untouched.

**Timing budget (ESTIMATE):** sense to applied limit ≤ 20 ms (2 ticks). Bus capacitance and the S67 clamp (≤ 50 µs response) cover the gap. For scale, a 1 mF bus (repo GUESS) at 2 kW excess rises about 35 V/ms, so the clamp, not firmware, handles millisecond spikes. Firmware handles the energy and the full-charge case.

**Lost bus or lost supervisor:** if a node misses 3 limit frames (30 ms), it keeps its last scale for at most 100 ms, then falls back to its continuous-torque braking cap. Non-leg nodes also assume "near full" and cap braking at 30 % of continuous. Leg nodes keep balance authority.

---

## 5. Worst-case regen energy from the sim (ESTIMATE)

**Method:** the six-foot girdle model at 102.77 kg (/workspace/unit1_girdle_neck/work/models_gn98b) ran the 19 practice flat runs of the girdle battery with the PR #68 step-adjust setting (GN_RETUNE=C100). Held-out sets were not used. Results matched the recorded girdle battery: 17/19, with seed4 and seed8 failing. Per-actuator torque and speed were logged at every 1 ms physics step, including settling and the seed8 fall. Regen power is −τ·ω where τ·ω < 0, summed over joints. "Leg" means hips, knees, ankles and toes. Scripts and logs: /workspace/unit1_regen/work/.

| Quantity (19 practice runs) | Leg joints (+LEG) | Non-leg joints (+B) |
|---|---|---|
| Peak regen power, 1 ms samples | 8.0–11.8 kW | 84–163 W |
| Peak regen power, 20 Hz smoothed | 3.2–4.2 kW | 71–135 W |
| 99th percentile while walking (2–9 s) | 3.6–4.2 kW | — |
| Mean regen power while walking (2–9 s) | about 780–860 W | about 10–14 W |
| Mean motoring power while walking | about 800–940 W | — |
| Share of walking time above 1.5 kW | about 17–20 % | 0 % |
| Longest stretch above 1.5 kW | 68–83 ms | — |
| Regen energy above 1.5 kW, per run | 0.86–1.04 kJ | — |
| Largest excess over 1.5 kW in any 100 ms | 61–91 J | — |
| Total regen energy per full run (about 13.7 s incl. standing) | 5.5–5.7 kJ | 71–86 J |
| Largest regen energy in any 200 ms | — | 4.2–7.5 J |
| Largest regen energy in any 50 ms | 110–138 J | 2.2–3.9 J |

**By joint (peak over all runs):** knee 5.15 kW raw / 2.32 kW smoothed; hip pitch 2.96 / 1.40 kW; ankle pitch 2.40 / 1.69 kW; hip roll 1.33 / 0.63 kW; ankle roll 0.75 / 0.51 kW; hip yaw 0.33 / 0.19 kW; shoulder pitch 70 / 51 W; elbow 33 / 26 W; all others below 22 W.

**Fast leg swing:** peak hip pitch speed 6.4 rad/s (61 rpm), peak knee speed 13.2 rad/s (126 rpm), peak ankle pitch speed 4.2 rad/s (40 rpm) in seed0. The swing and touchdown braking is inside the walking numbers above.

**Fall (seed8):** the fall starts at about 5.3 s (pelvis 0.95 m) and the log ends at 5.93 s (pelvis 0.68 m, tilt about 43°).

| seed8, 5.3–5.93 s | Value |
|---|---|
| Leg regen energy | **686 J** |
| Non-leg regen energy | **14 J** |
| Leg regen peak | 7.1 kW |
| Leg regen energy above 1.5 kW | 138 J |
| Largest contributors | right knee 184 J, left hip pitch 102 J, right ankle pitch 76 J, right hip pitch 74 J |

For comparison, the power spec's drop estimate is m·g·h = 545 J and its pulse rule 2·m·g·h ≈ 1.09 kJ. The logged 686 J fits between them. The log ends at the fall, so later settling on the floor is not counted.

**seed4** is scored as failed but stays upright and keeps walking to about 8.5 s. Its regen looks like normal walking.

**Caveat:** the sim's actuator torque is the ideal joint torque. Real drives lose energy in the motor and gearbox, so electrical regen is lower than these numbers (η ≈ 0.7–0.85, ESTIMATE). The peaks also include 1 ms contact spikes, which is why the 20 Hz smoothed values are shown too.

**Reading:**
- Non-leg: ≤ 163 W peak and ≤ 7.5 J per 200 ms. At full charge even this small amount overcharges the cells slightly over time. The firmware limit removes it at near-zero cost to motion.
- Leg: walking regen regularly exceeds the 1.5 kW firmware limit in the power spec. A hard 1.5 kW cap would clip stance and touchdown braking about 18 % of the time, and that can change the gait. Options are in section 9.

---

## 6. Fault response

| ID | Condition | Response | Clears |
|---|---|---|---|
| F1 | +B ≥ 55.3 V (warn) | log, telemetry, apply budget | < 55.2 V for 500 ms |
| F2 | +LEG ≥ 57.5 V, or CLAMP_ACTIVE for > 2 s continuously | leg regen = 0. Controlled lowering on the legs (existing lowering profile), then stop | operator |
| F3 | +B ≥ 56.0 V (cutoff) | non-leg regen = 0. Stop arm and torso motions that brake, hold position | operator if it repeats within 10 s |
| F4 | S67 resistor over-temperature (NTC) | leg budget halved. Clamp stays enabled (hardware never disabled by temperature) | NTC cool |
| F5 | BMS cell data stale > 1 s | assume near full: non-leg budget 0 | data returns |
| F6 | Bus voltage reading out of range or missing | assume worst case for that bus: regen = 0 on that bus, controlled stop | operator |
| F7 | Regen-limit frame missed 3 times on a bus | node fallback (section 4) | frames resume |
| F8 | Hand rail ≥ 13.5 V | finger braking = 0 on that hand | < 13.0 V |
| — | E-stop, BMS trip, +B loss | unchanged existing behaviour: K2 drops, legs lower on the bank, S61 watchdog. Regen limiting does not override safety cuts | — |

Every fault is logged with time, bus voltages, budget and scale per class.

---

## 7. Test plan

### 7.1 Sim tests (practice sets only)

| # | Test | Pass criterion |
|---|---|---|
| S1 | Add a regen ledger to the walk logger: per-joint regen power, +LEG and +B sums, simulated bus voltage from a capacitance and sink model | ledger matches section 5 within 5 % on seed0 |
| S2 | Implement the limiter in the sim controller. Run the 19 practice flat runs at partial SOC (budget open) | flat score not worse than 17/19. No new falls |
| S3 | Same runs at full charge (non-leg budget 0) | non-leg regen to +B ≤ 5 W average. Flat score unchanged |
| S4 | Leg budget 1.5 kW hard cap | report flat score and the +LEG peak. If the score drops, report it; do not retune without a go |
| S5 | Leg budget with priority (stance last) at 1.5, 2.0, 2.5, 3.2 kW | find the lowest budget with no score loss |
| S6 | Fall replay (seed8) with the limiter | leg regen energy and +LEG peak reported. Clamp energy below 1.09 kJ per event |
| S7 | Inject faults F5, F6, F7 | fallback within the stated times |
| S8 | Fast arm swing and pick-and-place motions, once the hand model exists | non-leg and hand-rail regen reported |

### 7.2 Bench tests (for the fabricator)

| # | Test | Pass criterion |
|---|---|---|
| B-R1 | Measure +LEG and +B capacitance and the S67 response time (repo B42) | values recorded; sim model updated |
| B-R2 | Back-drive one leg actuator on a dynamometer into +LEG at full charge, clamp fitted | +LEG ≤ 58 V. Clamp turns on at 56.5 ± 0.5 V |
| B-R3 | Back-drive one arm actuator into +B at 100 % SOC with the firmware limit off, then on | limit off: record cell voltage rise. Limit on: max cell ≤ 4.20 V + 10 mV |
| B-R4 | Full-charge regen from several arm and torso joints together | +B ≤ 56.0 V. No cell above 4.21 V |
| B-R5 | Leg regen power above 1.5 kW with the limiter on | measured +LEG regen ≤ 1.5 kW + 10 % after 20 ms |
| B-R6 | Clamp resistor pulse: 1.09 kJ, repeated at walking duty | resistor temperature within rating (HS150 pulse rating not published, power spec A10) |
| B-R7 | Hand rail: back-drive a finger servo, measure rail voltage with and without the finger limit | rail ≤ 13.8 V. OVP does not trip with the limit on |
| B-R8 | CAN limit-frame loss on one bus | node fallback as in section 4 |
| B-R9 | AK80-64 torso roll driver voltage at full charge plus regen | record. Known 52 V max vs 54.6 V issue |
| B-R10 | Fall onto a mat with logging of both bus voltages (only after B-R2 to B-R5 pass) | +LEG ≤ 58 V, +B ≤ 56.0 V |

---

## 8. For the fabricator
- Whether +B, +LEG and signed pack current are readable by the controller, and at what rate.
- Whether each driver reports bus voltage and accepts a regen or braking current limit.
- JK BMS charge-current setting and whether cell voltages are available to the controller.
- D1 six-foot slot (A1) and the two bus sections (A2).
- Hand-rail voltage sensing and the 60 A OVP part (A11).
- S67 resistor pulse and thermal rating (A10).
- All bench tests in 7.2.

## 9. Open design questions
1. **Leg regen vs the 1.5 kW limit.** Walking exceeds 1.5 kW about 18 % of the time (sim, ESTIMATE). Options: (a) keep 1.5 kW and accept clipped braking, (b) raise the firmware limit to about 3.0 kW and fit the 1.0 Ω / 3.2 kW clamp option from the power spec (+mass), or (c) keep 1.6 kW hardware but let short peaks through, limiting only the energy per event. Sim test S5 decides between them.
2. **AK80-64 torso roll at 52 V max** vs 54.6 V full charge. This is a separate design or part question.
3. Whether the firmware limit fully replaces a +B clamp, or a small +B clamp stays as a backstop for passive rectification. The recommendation here is firmware only, with the voltage cutoff at 56.0 V, because non-leg regen is small.

## 10. Leg regen-limit sweep (closed loop, practice flat runs, 102.77 kg, PR #68 setting)

**Run:** Sat Dec 12 2026, about 7:50–8:15 PM PT. 19 practice flat runs × 6 cases = 114 closed-loop runs. Held-out sets were not used. One sweep process at a time; it waited whenever two other heavy sim processes were running.

**Limiter model:** every 1 ms physics step, the braking torque of the leg joints (hips, knees, ankles, toes) is scaled by one common factor so the total leg regen power meets the option's cap. Motoring torque is untouched. This is the "scale all joints by the same factor" rule of section 4 without the stance-last priority.
- **(a)** hard cap at 1.5 kW, S67 clamp 2.0 Ω / 1.6 kW.
- **(b)** hard cap at 3.0 kW, clamp 1.0 Ω / 3.2 kW.
- **(c)** event-energy limit with the 2.0 Ω clamp: peaks above 1.5 kW pass until the energy above 1.5 kW in that event reaches E; then the cap is 1.5 kW until regen drops back under 1.5 kW. E = 1, 2 and 5 J were run.

**Leg-bus voltage:** the sim has no electrical bus, so +LEG voltage comes from a bus model driven by the logged joint power (ESTIMATE): η = 0.8, idle sink 100 W, clamp on at 56.5 V / off at 55.8 V with 50 µs resolution, D1 holding the bus at 54.6 V from below, pack at full charge. The +LEG capacitance is **not measured** (bench B-R1), so results are given for 5, 10, 20 and 50 mF.

| Case | Clamp | Walking strict | Extra fails vs baseline | Peak leg regen after limiting (W) | Peak +LEG voltage, C = 5 / 10 / 20 / 50 mF (V) | Clamp energy per run, C = 10 mF (J) | Mass / cost vs current S67 (ESTIMATE) |
|---|---|---|---|---|---|---|---|
| Baseline, no limit | 2.0 Ω / 1.6 kW | **17/19** | — (seed4, seed8) | 11,786 | 92.5 / 79.4 / 69.7 / 62.0 | 1,403 | 0 |
| (a) hard 1.5 kW | 2.0 Ω / 1.6 kW | **0/19** | all 19 | 1,608 | 56.7 / 56.6 / 56.5 / 56.5 | 355 | 0 |
| (b) hard 3.0 kW | 1.0 Ω / 3.2 kW | **16/19** | knee_x0.99 | 3,362 | 56.9 / 56.7 / 56.6 / 56.5 | 1,325 | about +0.35 kg, +$30–40 (2 more HS150) |
| (c) event 1 J | 2.0 Ω / 1.6 kW | **0/19** | all 19 | 2,429 | 57.5 / 56.9 / 56.7 / 56.6 | 377 | 0 |
| (c) event 2 J | 2.0 Ω / 1.6 kW | **0/19** | all 19 | 3,371 | 59.6 / 58.0 / 57.2 / 56.7 | 409 | 0 |
| (c) event 5 J | 2.0 Ω / 1.6 kW | **2/19** | 15 more | 6,465 | 67.9 / 61.8 / 59.2 / 57.5 | 775 | 0 |

The peak regen after limiting can sit slightly above the cap because the limiter uses the previous step's speed and the logged actuator force includes the next step.

**Result: no option meets both rules** (walking ≥ 17/19 and +LEG < 57.5 V).
- (a) and all three (c) settings keep the bus down but destroy walking: 0/19, 0/19, 0/19 and 2/19.
- (b) keeps the bus under 57.5 V at every capacitance tested, but walking drops to 16/19, one below the baseline.
- The baseline without a limit walks 17/19, but its leg bus goes far above 57.5 V (62–92 V in the model) because touchdown braking spikes reach 8–12 kW for a few ms.

**Closest option: (b)**, 16/19 with the bus under 57.5 V. It is not selected, because it misses the walking rule and is the heavier option. **No option is chosen.**

**Recommended next step (not run):** re-run (b), and (a) if useful, with the section 4 priority: swing-leg joints and toes are clipped first, stance-leg joints last. The uniform scaling used here cuts stance braking, which carries balance, and that is the likely cause of the falls. If the priority version of (b) reaches 17/19, it becomes the pick, at about +0.35 kg. A lighter alternative to test is a bigger +LEG bus capacitance, which lowers the spike voltage without clipping braking; its mass is for the fabricator to size.

Files: /workspace/unit1_regen/work/sweep.py, run_sweep.sh, sweep_report.py, busmodel.py, sweep_results.json, sweep/.

## 11. Human-pace push-off without overheating, especially on turns (added scope, Craig 8:06 PM PT)

**Status:** parameters and test plan only. No faster-walk or turn run was made in this job. The current flat walk is about 0.71 m/s median (practice runs, ESTIMATE). 1.3 m/s is an **assumption**.

### 11.1 Tuning parameters (proposals, ESTIMATE)

| Group | Parameter | Proposed value | Note |
|---|---|---|---|
| Per-joint regen caps | section 3 table | unchanged | braking torque ≤ continuous rating; power ceilings as listed |
| Leg bus budget | B_L | 3.0 kW with the 1.0 Ω clamp, if (b) is adopted | 1.5 kW with uniform scaling gave 0/19 |
| Leg priority | clip order | toes, swing leg, stance leg last | not yet tested |
| Push-off | ankle pitch motoring at toe-off | not regen; no regen cap applies | push-off is motoring (τ and ω same sign). It is limited by the motor torque-speed line and heat, not by regen |
| +B thresholds | warn / derate / cutoff | 55.3 / 55.6 / 56.0 V | derate starts before 56 V, as the X8-P18-90 requires |
| +LEG thresholds | warn / derate / cutoff | 56.0 / 56.8 / 57.5 V | unchanged |
| Thermal model | winding estimate | reuse the repo first-order form: dΔT/dt = (ΔT_rated × (I / I_rated)² − ΔT) / τ_w | τ_w and ΔT_rated per six-foot actuator are **TBD**; the repo fits exist only for the small AK45-10 |
| Thermal limits | derate start / floor / fault | 80 °C / 90 °C with a floor / 83 °C NTC fault, as the AK45 firmware placeholders | placeholders, not vendor ratings; vendor limits for X15-450, EC-A13720, RS03/04/05 and X8-P18-90 are **TBD (for the fabricator)** |
| Turn-specific | hip yaw and ankle roll regen and heat | hip yaw RS03 ceiling 250 W, ankle roll RS04 ceiling 600 W (section 3) | turns load hip yaw more than straight walking; check RMS against continuous rating |

### 11.2 Test plan (practice seeds only)

| # | Test | Pass criterion |
|---|---|---|
| P1 | Re-run (b) with stance-last priority, 19 practice flat runs | ≥ 17/19, +LEG < 57.5 V |
| P2 | Speed ramp 0.7 → 1.0 → 1.3 m/s (1.3 m/s assumed), practice seeds, chosen leg limit | record success, speed reached, push-off ankle power, leg regen peaks and +LEG voltage |
| P3 | Push-off check: ankle pitch torque and speed at toe-off at each speed | ankle torque within rating; no regen clipping during push-off |
| P4 | Turn in place 90° and walking turn, practice seeds only (no held-out turn sets) | turn holds, ≥ 85° yaw, clearance ≥ 20 mm; hip yaw and ankle roll RMS ≤ continuous rating |
| P5 | Thermal estimate over 10 min of walking at each speed and over repeated turns | winding estimate stays below the derate start; otherwise report time to derate |
| P6 | Regen and clamp energy at 1.3 m/s and in turns | clamp energy per event within resistor pulse rating (A10) |

### 11.3 Blocked on
- **Flat 19/19:** the baseline is 17/19 (seed4, seed8 fail). The walking gain retune for 102.77 kg is a separate job. Speed and turn tuning should start from its result, otherwise failures cannot be told apart from the existing flat failures.
- **Pending merges:** the S31 X8-P18-90 revision is local and pending Craig's OK; it changes mass to about 101.20 kg (ESTIMATE). The part picks change mass again. Re-run P1–P6 on the merged mass.
- **Data:** +LEG bus capacitance (B-R1), six-foot actuator thermal constants and vendor temperature limits (fabricator).

## 12. Files

- This spec: /workspace/unit1_regen/REGEN_LIMIT_SPEC.md and .pdf
- Sim logs and analysis: /workspace/unit1_regen/work/ (regenlog.py, analyze.py, log_*.npz, regen_analysis.json, regen_analysis2.json)

## 13. Option (b) with the priority clip order, and the bus-capacitance alternative (Sat Dec 12 2026, about 8:20–8:35 PM PT)

**Run:** option (b), 3.0 kW leg cap with the 1.0 Ω / 3.2 kW clamp, re-run closed loop on the same 19 practice flat runs at 102.77 kg with the PR #68 setting. Held-out sets were not used. One sweep process at a time; it waited whenever two other heavy sim processes were running.

**Priority clip order:** every 1 ms step, the stance of each leg comes from foot and toe contacts with the floor. When leg regen is above 3.0 kW, braking is cut in this order: (1) toe joints, down to zero if needed; (2) joints of a leg whose foot is not in contact (swing leg); (3) joints of a leg whose foot is in contact (stance leg), last. In double support both legs count as stance. Motoring torque is untouched.

**Capacitance alternative:** baseline logs (no braking clip, 2.0 Ω clamp) were replayed through the same leg-bus model with larger +LEG capacitance. This needed no new sim runs.

| Case | Clamp | Walking strict | Fails | Peak +LEG voltage, C = 5 / 10 / 20 / 50 mF (V) | Clamp energy per run, C = 10 mF (J) | Mass / cost vs current S67 (ESTIMATE) | Meets ≥ 17/19 and < 57.5 V? |
|---|---|---|---|---|---|---|---|
| Baseline, no limit | 2.0 Ω | 17/19 | seed4, seed8 | 92.5 / 79.4 / 69.7 / 62.0 | 1,403 | 0 | No (bus) |
| (b) uniform scaling | 1.0 Ω | 16/19 | seed4, seed8, knee_x0.99 | 56.9 / 56.7 / 56.6 / 56.5 | 1,325 | about +0.35 kg, +$30–40 | No (walking) |
| **(b) priority clip order** | 1.0 Ω | **17/19** | mass_+3pct, mass_+4pct | 56.9 / 56.7 / 56.6 / 56.5 | 1,325 | about +0.35 kg, +$30–40 | **Yes** |
| Baseline, +LEG 100 mF | 2.0 Ω | 17/19 | seed4, seed8 | 59.1 (17 runs over 57.5) | 992 | capacitor mass TBD, for the fabricator | No (bus) |
| Baseline, +LEG 200 mF | 2.0 Ω | 17/19 | seed4, seed8 | 57.7 (1 run over) | 771 | TBD | No (bus) |
| Baseline, +LEG 300 mF | 2.0 Ω | 17/19 | seed4, seed8 | 57.1 (0 runs over) | 587 | TBD, likely well above +0.35 kg | Yes, if 300 mF is fitted |

**Result:**
- **Pick: option (b) with the priority clip order.** It walks 17/19, the same count as the baseline, and the leg bus stays at or below 56.9 V at every capacitance modelled. Cost: the 1.0 Ω clamp, about +0.35 kg and +$30–40 (ESTIMATE).
- The 20 and 50 mF capacitance alternatives fail the bus rule (69.7 V and 62.0 V). The baseline only drops under 57.5 V at about 300 mF, and that much 60 V-class capacitance is likely heavier than +0.35 kg. Its mass is for the fabricator to size.
- **Caveat on the 17/19:** the priority run passes seed4 and seed8, which fail in the baseline, but fails mass_+3pct and mass_+4pct, which pass in the baseline. The count is equal, but the passing set changed. Median speed of the passing runs is 0.70 m/s, against 0.71 m/s for the baseline.
- The leg-bus capacitance is still unmeasured (bench B-R1). The voltage figures are model estimates.

Files: /workspace/unit1_regen/work/sweep_prio.py, run_sweep2.sh, sweep2/, sweep2_results.json.
