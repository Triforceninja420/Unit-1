# REGEN_BRAKING.md — Regenerative braking on the 6S bus

**Status.** Study, 2026-12-10 (Jade; Craig's 1:21 AM PT job). Generator `bom/regen_study.py` (tables between the markers are written by `python bom/regen_study.py --write` and checked by `test/electrical/test_regen.py`). Every number is an ESTIMATE from the repo's own models (`bom/ak45_study.py`, `bom/power_6s.py`, `sim/mujoco/servos.py`) unless a datasheet is named; the bus capacitance is a GUESS (1 mF) with a sensitivity line. Firmware is not changed. No approved spec is changed.

## 1. Findings

1. **The pack and the reserve bank never see knee regeneration.** `docs/electrical/ELECTRONICS.md` section 2: the knees hang on +LEG (+L through K3). +L is fed from +B by the ideal diode D1 and from the bank through Q2; the converters are buck stages. All are one-way. So the only sinks are the other +LEG loads, the bus capacitance and a clamp. The earlier statement in `docs/electrical/POWER_6S.md` ("the pack absorbs it in normal running") is corrected there.
2. **Question asked, per size: does the BMS/pack accept it at full charge? It does not, and does not need to.** Table C shows the pack would be pushed to 4.21–4.32 V per cell at 100 % SOC by any regeneration (the P50B charge limit is 4.20 V, datasheet v1.1; 12.8 mOhm DC internal resistance at 50 % SOC). The TinyBMS in contactor mode does not open the contactor on an over-voltage fault (it only turns off its own charger switch), so the pack is not protected by the BMS against this either. **Requirement: D1 stays reverse-blocking (an ideal diode that never conducts from +L to +B). It must not be replaced by a bidirectional switch.**
3. **Powers (table A).** Controlled lowering (30 deg/s, two knees) 4.3–4.9 W; fast crouch (90 deg/s, ESTIMATE) 13–15 W; walking weight acceptance (167 deg/s from the sim, two knees) 24–30 W; the theoretical bound (7.0 N.m at the 25.2 V no-load speed, 157.5 rpm, two knees) 231 W. Energy in one drop is at most m g h = 17.6–30.6 J.
4. **The legs' own loads eat the lowering and the crouch.** With no knee motion +LEG draws at least 16.0 W (legs idle) and 276.9 W standing quietly (hip and ankle servos through their converters, logic, knee standbys). The controlled lowering and the fast crouch stay under the idle sink at every size, so the bus stays at 25.2 V. The walking weight acceptance is 8–14 W above the idle sink but well below the standing sink; only the bound (215 W over idle) is a real problem.
5. **Without a clamp the bound is not survivable:** the bus rises from 25.2 V to the AK48 driver's 28 V limit in 0.35 ms (1 mF GUESS), and the walking weight acceptance alone, if the legs are idle, takes 5–10 ms. **A clamp is needed.**

## 2. Clamp (Jade's call for Craig's review)

A brake-resistor clamp on +LEG, after K3: **turns on at 26.3 V, off at 26.0 V (hysteresis), 2.7 Ohm, response 50 us (ESTIMATE)**. At 26.3 V it dissipates 256 W, which covers the 215 W bound excess; the peak bus voltage with the clamp is 26.3 V on the walking case and **26.7 V on the theoretical bound** (1 mF), both below the 28 V driver limit (the TDK converters take 10–53 V). The resistor must take a pulse of **at least 61 J** (2 x m g h at the heaviest size) and the average power in a series of knee dips is the fabricator's thermal question. Part pick, MOSFET and comparator: **TBD (for the fabricator)**; `bom/build_bom.py` carries a TBD row, unpriced.

Where the OVP modules fit: the PN Labs Protect module (5–30 V, 25 A, ideal diode, trips on its input, 3 % accuracy) is **not** usable in series with a knee because its ideal diode would block regeneration into the bus and it cannot see hub regeneration. It does fit on the dock's charge path, where it is the 7th module with trip 26.2 V (`docs/electrical/CHARGING_DOCK.md`). The clamp is therefore a separate circuit, not an OVP module.

Peak bus voltage of the bound at other bus capacitances is in the generated block. With 0.5 mF it rises to 27.1 V, still under 28 V.

**Firmware requirement (the firmware job owns it; no code changed here):** a speed limit on knee braking so that regenerated power stays under the clamp's 256 W (the bound is reached only at 157 rpm with 7.0 N.m, not in any commanded motion in the repo).

## 3. Servo hubs (table D)

The 12 V hub rails use a one-way buck and the Protect module blocks reverse current, so the servos' back-EMF has only the hub's bulk capacitance. The worst case (stall torque at the no-load speed) is 77–90 W; a decelerating servo returns an event energy between about 0.05 J and 0.5 J (GUESS). The bulk capacitance needed to hold the voltage limit is 1.3–13 mF per hip or arm hub (limit 14.8 V), but **94.9–949 mF per ankle hub** because the STS3250 limit is 12.0 V and the worst converter output is 11.956 V: **there is no regeneration margin at the ankles.** Not solved here. Options in order: (a) a firmware speed limit on ankle braking, (b) a bulk capacitor or TVS at each ankle hub, (c) a clamp at the hub. Needs the bench measurement B42 first.

## 4. Generated tables

<!-- regen_study.py BEGIN (generated by bom/regen_study.py; do not edit by hand) -->

**A. Knee regeneration (AK45-10, both knees, mechanical braking power = electrical power before losses)**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Robot mass used, published high end (kg) | 14.23 | 15.83 | 15.47 | 17.70 | 17.12 | 18.47 |
| Peak net knee torque stance to 90° (N·m; the 7.0 N·m peak is the limit) | 4.33 | 4.67 | 4.67 | 4.67 | 4.67 | 4.67 |
| One-leg weight-acceptance torque, 15° past the stance (N·m) | 4.24 | 4.50 | 4.55 | 5.03 | 5.10 | 5.37 |
| **Controlled lowering, 30°/s, two knees (W)** | 4.5 | 4.9 | 4.9 | 4.9 | 4.9 | 4.9 |
| **Fast crouch, 90°/s (ESTIMATE), two knees (W)** | 13.6 | 14.7 | 14.7 | 14.7 | 14.7 | 14.7 |
| **Walking weight acceptance, 167°/s (sim peak knee speed), two knees (W)** | 24.7 | 26.3 | 26.5 | 29.3 | 29.7 | 31.3 |
| Bound: 7.0 N·m at the 25.2 V no-load speed (157.5 rpm), two knees (W) | 231 | 231 | 231 | 231 | 231 | 231 |
| Whole-robot drop, stance to 135° (mm) | 131 | 142 | 152 | 164 | 174 | 174 |
| **Most energy the legs can brake in one drop, m g h (J)** | 18.2 | 22.1 | 23.1 | 28.4 | 29.2 | 31.6 |

Sinks on +LEG with no knee motion: legs idle **16.0 W**, quiet standing **276.9 W** (hip and ankle servos through the 11.5 V converters at 90 %, 5 W logic, two AK45-10 standbys). The controlled lowering and the fast crouch are below the idle sink at every size, so the other leg loads eat them and the bus does not rise. The walking weight acceptance is above the idle sink by 8–14 W but far below the quiet-standing sink (the legs are loaded when it happens), so it does not raise the bus either; the clamp covers it if the sink were only idle. The all-up bound is above both. Above 25.2 V the knee back-EMF exceeds the bus (the AK45-10 is 150 rpm at 24 V, KV 75, 10:1): the driver can no longer hold the stop and its body diodes rectify onto the bus; the lowering and the swing never reach that speed (the sim's peak knee speed is 167°/s against 945°/s).

**B. Peak bus voltage (+LEG, pack at 25.2 V full; C_bus 1 mF GUESS; clamp 26.3 V on, 2.7 Ω, response 50 µs ESTIMATE)**

| Case, two knees | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Controlled lowering: excess over the idle sink (W) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Controlled lowering: peak bus voltage without / with the clamp (V) | 25.2 / 25.2 | 25.2 / 25.2 | 25.2 / 25.2 | 25.2 / 25.2 | 25.2 / 25.2 | 25.2 / 25.2 |
| Controlled lowering: excess over the quiet-standing sink (W) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Fast crouch: excess over the idle sink (W) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Fast crouch: peak bus voltage without / with the clamp (V) | 25.2 / 25.2 | 25.2 / 25.2 | 25.2 / 25.2 | 25.2 / 25.2 | 25.2 / 25.2 | 25.2 / 25.2 |
| Fast crouch: excess over the quiet-standing sink (W) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Walking weight acceptance: excess over the idle sink (W) | 8.7 | 10.3 | 10.5 | 13.3 | 13.7 | 15.3 |
| Walking weight acceptance: peak bus voltage without / with the clamp (V) | 28 (driver trips in 9 ms) / 26.32 | 28 (driver trips in 7 ms) / 26.32 | 28 (driver trips in 7 ms) / 26.32 | 28 (driver trips in 6 ms) / 26.33 | 28 (driver trips in 5 ms) / 26.33 | 28 (driver trips in 5 ms) / 26.33 |
| Walking weight acceptance: excess over the quiet-standing sink (W) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Bound: excess over the idle sink (W) | 215 | 215 | 215 | 215 | 215 | 215 |
| Bound, **no clamp**: time from 25.2 V to the driver's 28 V (ms) | 0.35 | 0.35 | 0.35 | 0.35 | 0.35 | 0.35 |
| Bound, **with the clamp**: peak bus voltage (V) | 26.71 | 26.71 | 26.71 | 26.71 | 26.71 | 26.71 |
| Clamp power at 26.3 V (W) / current (A) | 256 / 9.7 | 256 / 9.7 | 256 / 9.7 | 256 / 9.7 | 256 / 9.7 | 256 / 9.7 |
| Clamp covers the bound's excess | yes | yes | yes | yes | yes | yes |
| Pulse energy the clamp resistor must take, 2 × m g h (J) | 36 | 44 | 46 | 57 | 58 | 63 |

Peak bus voltage of the bound at the clamp for other bus capacitances (S; all sizes within 0.1 V): 0.5 mF → 27.12 V; 1 mF → 26.71 V; 2 mF → 26.50 V; 5 mF → 26.38 V.

**C. Does the pack take it at full charge? (not relied on: D1 blocks reverse current)**

| If the pack were the sink | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Pack | 6S1P | 6S1P | 6S1P | 6S2P | 6S2P | 6S2P |
| Pack plus feed resistance (mΩ; 6 × 12.8 ÷ strings + 3) | 80 | 80 | 80 | 41 | 41 | 41 |
| Walking case: current (A) / bus rise (mV) / cell voltage at 100 % SOC (V) | 1.0 / 78 / 4.213 | 1.0 / 83 / 4.213 | 1.1 / 84 / 4.213 | 1.2 / 48 / 4.207 | 1.2 / 49 / 4.208 | 1.2 / 51 / 4.208 |
| Bound: current (A) / bus rise (mV) / cell voltage at 100 % SOC (V) | 9.2 / 731 / 4.317 | 9.2 / 731 / 4.317 | 9.2 / 731 / 4.317 | 9.2 / 379 / 4.259 | 9.2 / 379 / 4.259 | 9.2 / 379 / 4.259 |
| P50B charge limit 4.20 V per cell, 25 A | exceeded by any regeneration at 100 % SOC | | | | | |

**D. Servo hubs (12 V rails; the converter is one-way, the Protect module blocks reverse current and trips on its input)**

| Hub | Corner bound T_stall × ω_no-load at 11.5 V (W) | Voltage limit (V) | Bulk C to hold the limit, event energy 0.05 J / 0.1 J / 0.25 J / 0.5 J (mF) |
| :--- | :--- | :--- | :--- |
| Hip, one leg (XM430 yaw, XM540 roll, MX-64 pitch) | 85 | 14.8 | 1.3 / 2.6 / 6.6 / 13.1 |
| Ankle, one leg (2 x STS3250) | 77 | 12 | 94.9 / 189.7 / 474.4 / 948.7 |
| Arm, one (MX-64 x 2, XM430) | 90 | 14.8 | 1.3 / 2.6 / 6.6 / 13.1 |

<!-- regen_study.py END -->

## 5. Open items

- Bus capacitance (GUESS 1 mF) and the real response time of the clamp: B42.
- Servo-hub regeneration and the ankle 12.0 V margin: B42.
- Clamp resistor, switch and comparator parts and their rating at 61 J: for the fabricator.
- The unfused 2 AWG run and pod placement are not affected by this.

## 6. For the fabricator

The clamp circuit (resistor of at least 61 J per pulse at about 2.7 Ohm, N-channel switch rated above 28 V and 10 A, comparator with 0.3 V hysteresis), its mounting on the heat path, and the ankle-hub bulk capacitance if the bench asks for it. No prices are invented; the BOM row is TBD.
