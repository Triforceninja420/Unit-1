# KNEE_THERMAL.md — AK45-10 V3.0 knee under the skin (first-order estimate)

**Status (updated 2026-12-10, 12:10 AM PT).** Section 7 adds the skin-surface check against the 41 °C cap that Craig decided applies over the knees. **Status (original).** Written at Craig's request (11:45 PM PT, 2026-12-09) to close the flag "knee thermal with the skin on is unquantified" for the CubeMars AK45-10 V3.0 knee that Craig approved at 11:37 PM PT. **Every temperature and time below is an ESTIMATE**, not a measurement. The numbers come from `python bom/knee_thermal.py`, and `test/thermal/test_knee_thermal.py` fails if the generated block differs from the script. Calls that need Craig's OK are marked; the rest are **Jade's call for Craig's review**. Procurement and bench-supply questions are on the fabricator list at the end, not Craig's.

## 1. Sourced inputs

All from the CubeMars product page, [AK45-10 V3.0 KV75](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html), fetched 2026-12-09 about 11:50 PM PT (specification table, "Analysis Chart" and "Temperature Rise Curve" sections), and the CubeMars [AK-Series Motor Module V3 driver and software user manual](https://www.cubemars.com/data/cms/202610/ak-series-motor-module-v3-driver-software-user-manual-en.pdf) (read for temperature limits: none given).

| Quantity | Value | Where |
| :--- | :--- | :--- |
| Size, mass, ratio | Ø53 × 45.2 mm, 262 g, 10:1 | specification table |
| Rated torque / rated current / rated speed | 2.5 N·m / 1.9 A / 120 rpm at 24 V | specification table |
| Peak torque / peak current | 7 N·m / 5 A | specification table |
| Maximum continuous power | 39 W | specification table |
| Phase resistance | 2,200 mΩ (2.2 Ω); whether this is phase-to-neutral or line-to-line is **not stated** | specification table |
| Phase inductance, pole pairs, slots | 1,330 µH, 14, 24 | specification table |
| Torque constant, speed constant | 0.127 N·m/A (motor side), 75 rpm/V | specification table |
| Temperature sensor | NTC MF51B 103F3950 | specification table |
| Operating ambient temperature | −20 to 50 °C | specification table |
| Insulation class | "C" (a class letter; CubeMars gives **no temperature** for it, so none is used here) | specification table |
| Temperature rise curves | three operating points, time in minutes against temperature in °C: 2.0 N·m at 130 rpm, bus 1.68 A (start 30.7 °C, last point 82.0 °C at 60.2 min); 2.5 N·m at 120 rpm, 1.94 A (33.8 °C, 100.3 °C at 22.4 min); 3.0 N·m at 110 rpm, 2.32 A (33.8 °C, 101.5 °C at 7.0 min) | "Temperature Rise Curve" chart data on the page (the page script labels the axes minutes and °C; the sensor position, the mount and the air temperature of the test are **not stated**) |
| Driver (AK48-2405-2D-A2) | standby ≤ 1 W; working environment −20 to 65 °C; **maximum allowable temperature for the driver board 100 °C** (a board limit, not a motor limit) | CubeMars [driver instructions](https://www.cubemars.com/data/cms/202610/ak48-2405-2d-a2-drive-installation-instructions.pdf) section 1.1 |

**Not published by CubeMars, so TBD** (no value is invented): maximum winding temperature, maximum or cut-off NTC temperature, any thermal resistance or time constant, the driver's default over-temperature threshold, and the skin's thermal conductivity (also TBD in `docs/overview/SYSTEMS_SPEC.md` section 2). The firmware job's thermal model landed on main while this was written (`firmware/include/knee_thermal.h`, `firmware/include/knee_ak45_config.h`; first f307ef3, then aligned with this document in c5599b7); its constants are compared with these numbers in section 3 (read-only, no firmware file was edited) and section 4 lists what this document can offer it.

## 2. Method

1. Fit each vendor curve with two exponentials (a fast part for the winding, a slow part for the housing), by grid search on the two time constants and least squares on the two amplitudes (`fit_curve`; numpy only).
2. Rise at infinity against torque: the 2.0 and 2.5 N·m curves give rise = a × torque² + c (a copper-loss term and a constant for the other losses of the vendor test, which ran at 110–130 rpm). The 3.0 N·m curve, whose record is only 7 minutes long, is the check; the law comes out 16 % above its fit, which errs on the safe side.
3. The same shape in time (fast fraction and the two time constants, the mean of the 2.0 and 2.5 N·m fits) is applied to a holding torque. A hold has no gear or iron speed losses, so the table also shows the optimistic case without the constant term c.
4. **Under the skin (ASSUMPTION, no sourced skin conductivity):** the skin multiplies the housing-to-air resistance by k (1.0, 1.5 or 2.0), which multiplies the slow part's amplitude and its time constant by k. The air inside the skin at the start is 30, 40 or 50 °C (50 °C is CubeMars's own ambient limit; the PCM plateau of `docs/overview/SYSTEMS_SPEC.md` section 2 is 36.5 °C but it sits in the torso, not the leg).
5. The loads are Craig's design numbers (estimates): two-leg hold per knee 1.65–1.71 N·m with no spring and 1.3–1.4 N·m with the 0.355 N·m stage-1 assist; one-leg hold 2.8–3.0 N·m.
6. Throttle temperature: **TBD**. CubeMars publishes no limit, so the table gives the time to 70, 80 and 90 °C of the NTC reading, and the headline uses **80 °C as a placeholder (Jade's call, not a vendor rating)**.

## 3. Results

<!-- THERMAL:BEGIN (generated by bom/knee_thermal.py) -->

**Fit of the vendor Temperature Rise Curves** (two-time-constant rise, minutes and kelvin above each curve's own start; fitted by `bom/knee_thermal.py` to the decimated points in that file)

| Curve (page) | Start (deg C) | Fast part A (K) | t1 (min) | Slow part B (K) | t2 (min) | Rise at infinity A + B (K) | Fit rms (K) | Last point |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2.0 N.m at 130 rpm, bus 1.68 A | 30.7 | 18.3 | 1.35 | 32.2 | 12.8 | 50.5 | 0.47 | 82.0 deg C at 60.2 min |
| 2.5 N.m at 120 rpm, bus 1.94 A | 33.8 | 24.2 | 1.00 | 50.2 | 13.2 | 74.4 | 0.58 | 100.3 deg C at 22.4 min |
| 3.0 N.m at 110 rpm, bus 2.32 A | 33.8 | 23.0 | 0.80 | 66.6 | 6.2 | 89.6 | 0.65 | 101.5 deg C at 7.0 min |

**Rise law from the 2.0 and 2.5 N.m curves:** rise at infinity = 10.63 K per (N.m)^2 x torque^2 + 8.0 K. Check against the 3.0 N.m curve: law 103.6 K against fit 89.6 K (the 3 N.m record is only 7 min long, so its asymptote is the least certain). Shape used for time: fast fraction 0.34, t1 = 1.17 min, t2 = 13.0 min (mean of the 2 and 2.5 N.m fits).

**Cross-check: loss power implied by the vendor's own operating points** (bus power at the rated 24 V, an ASSUMPTION, minus mechanical power):

| Curve | Bus power (W) | Mechanical (W) | Loss (W) | Rise at infinity (K) | Implied thermal resistance, NTC to start air, vendor test mount (K/W) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2.0 N.m | 40.3 | 27.2 | 13.1 | 50.5 | 3.86 |
| 2.5 N.m | 46.6 | 31.4 | 15.1 | 74.4 | 4.91 |
| 3.0 N.m | 55.7 | 34.6 | 21.1 | 89.6 | 4.24 |

Copper-loss cross-check at a hold (sourced winding resistance 2.2 ohm, whose convention is not stated, and the vendor's rated current per torque 0.76 A per N.m; loss = k x I^2 with k between 1.65 (resistance is line to line) and 3.3 (phase, amplitude current); k = 6.6 is excluded because it would exceed the total loss of the 2.5 N.m point):

| Hold torque (N.m) | Phase current (A) | Copper loss (W) | With driver standby, 0 to 1 W (W) | Rise at 4.2 K/W, the middle of the vendor-test values above (K) | Model rise with the 8.0 K moving-loss term (K) | Model rise without it (K) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1.30 | 0.99 | 1.6 to 3.2 | 1.6 to 4.2 | 7 to 18 | 25.9 | 18.0 |
| 1.71 | 1.30 | 2.8 to 5.6 | 2.8 to 6.6 | 12 to 28 | 39.0 | 31.1 |
| 2.80 | 2.13 | 7.5 to 14.9 | 7.5 to 15.9 | 31 to 67 | 91.3 | 83.3 |
| 3.00 | 2.28 | 8.6 to 17.2 | 8.6 to 18.2 | 36 to 76 | 103.6 | 95.7 |

**Estimated NTC temperature and time to the throttle temperature.** Model: start air + rise at infinity x (fast fraction x (1 - exp(-t/t1)) + slow fraction x k x (1 - exp(-t/(k t2)))); k is the skin factor on the housing-to-air path (ASSUMPTION 1 to 2); the rise at infinity uses the conservative law (the 8.0 K moving-loss term kept). Throttle temperatures 70, 80 and 90 deg C are candidates: **no maximum winding or NTC temperature is published (TBD)**.

| Load (per knee; first value at the lower torque, second at the upper) | Start air (deg C) | k | Steady NTC (deg C) | to 70 deg C | to 80 deg C | to 90 deg C |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 30 | 1.0 | 67 to 69 | never to never | never to never | never to never |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 30 | 1.5 | 79 to 82 | 27.2 min to 22.9 min | never to 59.2 min | never to never |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 30 | 2.0 | 91 to 95 | 21.6 min to 19.0 min | 38.3 min to 32.5 min | 98.3 min to 62.4 min |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 40 | 1.0 | 77 to 79 | 16.3 min to 13.5 min | never to never | never to never |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 40 | 1.5 | 89 to 92 | 12.6 min to 11.0 min | 27.2 min to 22.9 min | never to 59.2 min |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 40 | 2.0 | 101 to 105 | 11.5 min to 10.2 min | 21.6 min to 19.0 min | 38.3 min to 32.5 min |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 50 | 1.0 | 87 to 89 | 4.8 min to 4.1 min | 16.3 min to 13.5 min | never to never |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 50 | 1.5 | 99 to 102 | 4.6 min to 3.9 min | 12.6 min to 11.0 min | 27.2 min to 22.9 min |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 50 | 2.0 | >110 to >110 | 4.4 min to 3.9 min | 11.5 min to 10.2 min | 21.6 min to 19.0 min |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 30 | 1.0 | 56 to 59 | never to never | never to never | never to never |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 30 | 1.5 | 64 to 68 | never to never | never to never | never to never |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 30 | 2.0 | 73 to 78 | 63.8 min to 41.4 min | never to never | never to never |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 40 | 1.0 | 66 to 69 | never to never | never to never | never to never |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 40 | 1.5 | 74 to 78 | 34.2 min to 24.1 min | never to never | never to never |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 40 | 2.0 | 83 to 88 | 25.2 min to 19.7 min | 63.8 min to 41.4 min | never to never |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 50 | 1.0 | 76 to 79 | 13.7 min to 10.0 min | never to never | never to never |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 50 | 1.5 | 84 to 88 | 11.1 min to 8.6 min | 34.2 min to 24.1 min | never to never |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 50 | 2.0 | 93 to 98 | 10.3 min to 8.1 min | 25.2 min to 19.7 min | 63.8 min to 41.4 min |
| One-leg hold (2.8 to 3.0 N.m) | 30 | 1.0 | >110 to >110 | 2.8 min to 2.1 min | 5.0 min to 3.5 min | 8.5 min to 5.8 min |
| One-leg hold (2.8 to 3.0 N.m) | 30 | 1.5 | >110 to >110 | 2.7 min to 2.1 min | 4.7 min to 3.4 min | 7.5 min to 5.4 min |
| One-leg hold (2.8 to 3.0 N.m) | 30 | 2.0 | >110 to >110 | 2.7 min to 2.1 min | 4.6 min to 3.3 min | 7.1 min to 5.2 min |
| One-leg hold (2.8 to 3.0 N.m) | 40 | 1.0 | >110 to >110 | 1.6 min to 1.3 min | 2.8 min to 2.1 min | 5.0 min to 3.5 min |
| One-leg hold (2.8 to 3.0 N.m) | 40 | 1.5 | >110 to >110 | 1.6 min to 1.3 min | 2.7 min to 2.1 min | 4.7 min to 3.4 min |
| One-leg hold (2.8 to 3.0 N.m) | 40 | 2.0 | >110 to >110 | 1.6 min to 1.3 min | 2.7 min to 2.1 min | 4.6 min to 3.3 min |
| One-leg hold (2.8 to 3.0 N.m) | 50 | 1.0 | >110 to >110 | 0.9 min to 0.7 min | 1.6 min to 1.3 min | 2.8 min to 2.1 min |
| One-leg hold (2.8 to 3.0 N.m) | 50 | 1.5 | >110 to >110 | 0.9 min to 0.7 min | 1.6 min to 1.3 min | 2.7 min to 2.1 min |
| One-leg hold (2.8 to 3.0 N.m) | 50 | 2.0 | >110 to >110 | 0.8 min to 0.7 min | 1.6 min to 1.3 min | 2.7 min to 2.1 min |

**Same, optimistic (no moving-loss term: the joint is holding, not turning)** at the headline throttle 80 deg C:

| Load (per knee) | Start air (deg C) | k | Steady NTC (deg C) | to 80 deg C |
| :--- | :--- | :--- | :--- | :--- |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 30 | 1.0 | 59 to 61 | never to never |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 30 | 2.0 | 78 to 81 | never to 86.2 min |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 40 | 1.0 | 69 to 71 | never to never |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 40 | 2.0 | 88 to 91 | 40.7 min to 33.0 min |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 30 | 1.0 | 48 to 51 | never to never |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 30 | 2.0 | 60 to 65 | never to never |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 40 | 1.0 | 58 to 61 | never to never |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 40 | 2.0 | 70 to 75 | never to never |
| One-leg hold (2.8 to 3.0 N.m) | 30 | 1.0 | >110 to >110 | 6.5 min to 4.4 min |
| One-leg hold (2.8 to 3.0 N.m) | 30 | 2.0 | >110 to >110 | 5.7 min to 4.1 min |
| One-leg hold (2.8 to 3.0 N.m) | 40 | 1.0 | >110 to >110 | 3.5 min to 2.5 min |
| One-leg hold (2.8 to 3.0 N.m) | 40 | 2.0 | >110 to >110 | 3.3 min to 2.4 min |

**Largest hold torque that never reaches the throttle (N.m per knee, conservative law)**

| Throttle (deg C) | Start air (deg C) | k = 1.0 | k = 1.5 | k = 2.0 |
| :--- | :--- | :--- | :--- | :--- |
| 70 | 30 | 1.74 | 1.44 | 1.23 |
| 70 | 40 | 1.44 | 1.17 | 0.98 |
| 80 | 30 | 1.99 | 1.67 | 1.45 |
| 80 | 40 | 1.74 | 1.44 | 1.23 |
| 90 | 30 | 2.21 | 1.87 | 1.63 |
| 90 | 40 | 1.99 | 1.67 | 1.45 |

**Validation against the vendor curves (model at k = 1, vendor start air, time to 80 deg C, conservative law)**

| Curve | Vendor time to 80 deg C (min; first decimated point at or above 80) | Model (min) |
| :--- | :--- | :--- |
| 2.0 N.m | 51.5 | 43.4 min |
| 2.5 N.m | 8.2 | 7.2 min |
| 3.0 N.m | 3.0 | 2.9 min |

**Comparison with the firmware job's thermal model (read-only; `firmware/include/knee_ak45_config.h` at c5599b7, which aligned it with this document; the fault trigger moved from 95 to 83 on the NTC at 9150ee2, Craig 12:42 AM PT, chosen in `bom/knee_lowering_window.py`).** It reads the sensor directly: the rest window and the fault act on the NTC reading, and the torque derate acts on T_est = NTC + dT with dT first order, steady value 22.8 K x (I / 1.9 A)^2 (I = torque / 1.1286 N.m per A) and time constant 70.5 s; these are the fast part of this document's fit [derived, section 2], read there as the winding's lead over the sensor (an estimate: CubeMars does not say where the NTC sits). Thresholds: derate from 80 (peak torque), rated torque at 90, floor 2.0 N.m at 95 deg C on T_est; rest window enter 80 (exit 70 after at least 60 s) and fault 83 deg C on the NTC. Steady NTC from this document (conservative law, start air 40 deg C), then the firmware's T_est and the torque cap it implies (at the upper torque):

| Load (per knee) | k | Steady NTC (deg C) | Firmware T_est, steady (deg C) | Torque cap at the upper torque (N.m) | Thresholds reached at the upper torque |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 1.0 | 77 to 79 | 90 to 94 | 2.15 | derate start |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 1.5 | 89 to 92 | 102 to 106 | 2.00 | derate start, rest window, fault |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 2.0 | 101 to 105 | 115 to 119 | 2.00 | derate start, rest window, fault |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 1.0 | 66 to 69 | 74 to 79 | 7.00 | none |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 1.5 | 74 to 78 | 83 to 88 | 3.42 | derate start |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 2.0 | 83 to 88 | 91 to 97 | 2.00 | derate start, rest window, fault |

**Headline (conservative law, throttle 80 deg C, start air 40 deg C):**

- Two-leg hold, no spring (1.65 to 1.71 N.m), k = 1.0: steady NTC 77 to 79 deg C; time to 80 deg C never to never.
- Two-leg hold, no spring (1.65 to 1.71 N.m), k = 1.5: steady NTC 89 to 92 deg C; time to 80 deg C 27.2 min to 22.9 min.
- Two-leg hold, no spring (1.65 to 1.71 N.m), k = 2.0: steady NTC 101 to 105 deg C; time to 80 deg C 21.6 min to 19.0 min.
- Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m), k = 1.0: steady NTC 66 to 69 deg C; time to 80 deg C never to never.
- Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m), k = 1.5: steady NTC 74 to 78 deg C; time to 80 deg C never to never.
- Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m), k = 2.0: steady NTC 83 to 88 deg C; time to 80 deg C 63.8 min to 41.4 min.
- One-leg hold (2.8 to 3.0 N.m), k = 1.0: steady NTC >110 to >110 deg C; time to 80 deg C 2.8 min to 2.1 min.
- One-leg hold (2.8 to 3.0 N.m), k = 1.5: steady NTC >110 to >110 deg C; time to 80 deg C 2.7 min to 2.1 min.
- One-leg hold (2.8 to 3.0 N.m), k = 2.0: steady NTC >110 to >110 deg C; time to 80 deg C 2.7 min to 2.1 min.

<!-- THERMAL:END -->

### Reading the results

- **The rated 2.5 N·m is not a thermally continuous torque in CubeMars's own test.** The 2.5 N·m curve reaches 100.3 °C in 22.4 minutes from a 33.8 °C start and is still rising (rise at infinity about 74 K). The 39 W maximum continuous power and the 2.5 N·m rating are therefore not a promise that the NTC stays low indefinitely; where the NTC sits and what the mount was is not stated.
- **Two-leg hold with no spring, 1.65–1.71 N·m (66–68 % of rated):** with 40 °C air and no skin penalty (k = 1.0) the NTC settles at 77–79 °C, just under the 80 °C placeholder; with the skin slowing the housing path by 1.5× it reaches 80 °C in 23–27 minutes, and at 2× in 19–22 minutes. With 30 °C air at k = 1.0 it settles at 67–69 °C.
- **Two-leg hold with the stage-1 assist, 1.3–1.4 N·m:** at 40 °C air it never reaches 80 °C for k up to 1.5 (steady 74–78 °C), and at k = 2.0 it takes 41–64 minutes. This supports the approved fix (a stiffer stage-1 spring plus firmware heat throttling): the spring is what keeps the hold thermally sustainable under the skin.
- **One-leg hold, 2.8–3.0 N·m:** 2.1–2.8 minutes to 80 °C with 40 °C air (3.3–5.0 minutes with 30 °C air), whatever k is, because the early rise is set by the winding, not the skin. A one-leg hold is a few-minute event for each knee; the firmware has to shift load or sit down within that time. (The steady temperatures printed as ">110" are outside the vendor data, the highest point of which is 101.5 °C: read them as "exceeds", not as a prediction.)
- **Largest hold that never reaches the throttle** (last table above), for example at an 80 °C throttle and 40 °C air: 1.74 N·m per knee at k = 1.0, 1.44 at k = 1.5, 1.23 at k = 2.0. The two-leg no-spring hold (1.65–1.71) therefore needs k below about 1.04–1.13 (the skin must cost almost nothing); with the assist (1.3–1.4) it needs k below about 1.6–1.8.
- **Cross-check from resistance and current** (second table of the block): the sourced 2.2 Ω with the vendor's 0.76 A per N·m gives a copper loss of 2.8–5.6 W at 1.71 N·m (the resistance convention is unknown, hence the range), which at the vendor-test thermal resistance of about 3.9–4.9 K/W is a 12–28 K rise (plus up to 1 W of driver standby). The optimistic model (no moving-loss term, 31 K at 1.71 N·m) sits just above the top of that range and the conservative law (39 K) above that, so the conservative law is the safe side.
- **Against the firmware job's model (comparison block above, refreshed for c5599b7 and the fault trigger of 9150ee2):** the firmware now reads the sensor directly and takes its dT (22.8 K at the rated 1.9 A, time constant 70.5 s) from the fast part of this document's fit; rest window at an NTC of 80 °C (ends at 70 °C after at least 60 s), fault at an NTC of **83 °C** (Craig, 12:42 AM PT; firmware 9150ee2; the lowering that starts there ends at most 95.1 °C (95.5 °C counting one sensor step above the trigger; 96.1 / 96.6 °C in the all-slow bound), 3 °C or more under the driver board's 100 °C: `bom/knee_lowering_window.py`), torque derate on T_est = NTC + dT (peak torque to 80 °C, the rated 2.5 N·m at 90 °C, the 2.0 N·m floor at 95 °C). In a steady two-leg hold **without the spring** at k = 1.0 the NTC settles at 77–79 °C (just under the rest window), T_est at 90–94 °C, and the cap falls to about 2.15 N·m, still above the 1.65–1.71 N·m hold, so the stance does not sag; at k = 1.5 the NTC passes 80 °C and the rest window opens; at k = 2.0 it passes the 83 °C fault; the table's rows now also show the fault at k = 1.5 (NTC 89–92 °C) without the spring. With the stage-1 assist (1.3–1.4 N·m) nothing trips at k = 1.0, the derate starts at k = 1.5 (cap 3.4 N·m) and the rest window opens at k = 2.0 (the top of that range, 88 °C, also passes the 83 °C fault). The torque floor of 2.0 N·m stays above the no-spring hold. The earlier 25 K and 60 s of the old model, with no source, are gone; the new ones are derived from the vendor curves. With the skin factor of section 7 (3.3 central) every row would sit at or beyond the k = 2.0 row. These are inputs for the firmware job (JAD-51), not edits.
- **Validation:** the model reproduces the vendor's time to 80 °C within 16 % (2.0 N·m: 43 against 51.5 minutes; 2.5 N·m: 7.2 against 8.2; 3.0 N·m: 2.9 against 3.0), always on the fast side.

Limits of this estimate: one lumped node pair, linear in loss power (winding resistance rising with temperature is inside the fitted curves only); the sensor position and test mount are unknown; the skin factor k and the in-skin air temperature are assumptions; the 7 N·m / 5 A peak is not a thermal figure; the numbers are for a single knee with no heat flow to or from the frame, the other joints or the PCM.

## 4. Numbers for the firmware thermal model (documented here; no firmware file was edited)

| Parameter | Value (estimate) | Basis |
| :--- | :--- | :--- |
| Fast and slow time constants | 1.17 min and 13.0 min at k = 1 (slow part × k under the skin) | fitted to the sourced curves |
| Fast fraction of the rise | 0.34 | same |
| Rise at infinity per knee | 10.6 K × torque² (N·m) + 8.0 K, times (0.34 + 0.66 k) | same, conservative law |
| Throttle start (placeholder) | 80 °C NTC | Jade's call, not sourced |
| Sustained torque cap at that throttle | 1.74 / 1.44 / 1.23 N·m for k = 1.0 / 1.5 / 2.0 at 40 °C air | section 3 |
| One-leg hold budget | about 2 min per knee before the 80 °C placeholder at 40 °C air | section 3 |
| NTC | MF51B 103F3950 (10 kΩ, B 3950 K by its part code); read it through the driver's CAN status | specification table |
| Driver board limit | 100 °C (sourced, board only); the firmware's 83 °C fault (Craig, 12:42 AM PT) sits 17 °C under it, so a lowering that starts at the fault ends at most 95.1 °C (95.5 °C with one sensor step; `bom/knee_lowering_window.py`) | driver manual section 1.1 |
| Second time constant | the model needs a slow term (13 min at k = 1, longer under the skin); a single 60 s constant under-predicts a long hold | section 3 comparison |

## 5. Jade's calls for Craig's review

- Took the conservative law (the constant term kept) as the headline; the optimistic case is shown beside it.
- Used 80 °C as a placeholder throttle (candidates 70, 80, 90 °C all tabulated) because no maximum is published; it is a design parameter, not a rating.
- Skin factor k = 1.0 to 2.0 and in-skin air 30–50 °C are labeled assumptions; the one-leg hold budget and the sustained caps move with them.
- Did not change the stage-1 spring or the firmware; this document only quantifies the flag.

**Decided (Craig, 2026-12-10 12:10 AM PT): the 41 °C skin cap applies over the knees.** The fix, the numbers and the firmware thresholds are in section 7; the skin factor k of 1.0–2.0 used in sections 3 and 4 is too low for the knee as drawn (section 7 computes 3.3 as the central value), so read the sections 3–4 times to 80 °C as optimistic for the skin-on case.

## 6. For the fabricator (not Craig's items)

- **Bench test K1 (now `docs/BENCH_PROCEDURES.md` B37):** fit one AK45-10 in a sample of the real skin and frame pocket, log the driver's motor temperature over CAN at 1.7 N·m and at 2.9 N·m holding torque from a 30 °C soak, with a thermocouple on the housing, one on the air inside the skin and one on the outside skin surface (against the 41 °C cap), until the reading is flat or 90 °C; fit k and the time constants from it.
- Read the driver's configured over-temperature thresholds with the CubeMars upper computer (the user manual shows the fields as screens, not as numbers) and record them here; no vendor contact is needed or made.
- Confirm where the NTC sits in the motor (CubeMars does not say).

## 7. Skin surface over the knee against the 41 °C cap (Craig, 2026-12-10 12:10 AM PT; every figure an estimate)

**Decision.** The 41 °C skin cap (`docs/overview/SYSTEMS_SPEC.md` section 2) applies over each AK45-10 knee. The fix must keep the outside of the skin over the knee at or below 41 °C. `bom/knee_skin_thermal.py` (pure Python, imports `bom/ak45_study.py` and `bom/swing_speed_bar.py` read-only) computes the numbers below.

**Model.** A steady-state resistance network per knee: NTC, housing, 0.25 mm air clearance, the printed resin cup wall (`docs/mechanical/AK45_DEEP_KNEE_PROPOSAL.md` section 3: bore Ø53.5, wall 3.4–6.6 mm), the 3 mm Dragon Skin 10 skin (`docs/overview/SPEC_SHEET.md`), and the outside air. Heat is `P = 1 W + a x torque^2` (the 1 W is the driver standby limit, sourced; a = 1.02 / 2.05 / 2.72 W per N·m²: the 2.2 Ω as line-to-line, as phase (the `ak45_power` convention of the AK45 study), and the upper value from the curve fit of section 3). **Sourced:** AK45-10 size and winding data (CubeMars page), silicone rubber about 0.2 W/m·K ([Shin-Etsu general-purpose silicone rubber catalogue](https://www.shinetsusilicone-global.com/catalog/pdf/rubber_e.pdf); Smooth-On publishes no thermal conductivity for Dragon Skin 10, its [technical bulletin](https://www.smooth-on.com/tb/files/DRAGON_SKIN_SERIES_TB.pdf) has none), air 0.026 W/m·K (textbook). **Assumptions, with the range tried:** outside heat transfer coefficient h 6–12 W/m²K (natural convection plus radiation, textbook range, central 9), resin cup conductivity 0.15–0.3 W/m·K (central 0.2; no resin datasheet value is used), skin 2–5 mm and 0.15–0.3 W/m·K, NTC-to-housing resistance 1–3 K/W (central 2), ambient 25 °C (30 °C also run). The skin's conductivity is still unsourced for the product, so it is a range, and the ceiling below hardly depends on it: **the skin can only lose (41 °C − ambient) x h x area, and the area over a knee is 135 cm²**, which is a few watts at 25 °C and about 1.3 W at 30 °C.


<!-- SKIN:BEGIN (generated by bom/knee_skin_thermal.py; do not edit by hand) -->

**Network values at the central assumptions** (S; the knee patch is the same at every size): housing area 97.3 cm2, skin patch over the cup 135.4 cm2; clearance resistance 0.99 K/W, resin cup wall 2.29 K/W, skin 1.17 K/W, outside film 8.21 K/W; NTC to housing 2.0 K/W (assumption). Total NTC-to-air 14.7 K/W against the vendor's 3.9-4.9 K/W: **skin factor k = 3.3** (central), not the 1.0-2.0 assumed in sections 2-4.

**A. What the skin can take, by option** (steady state, cap 41 C, ambient 25 C, h 9 W/m2K; P = heat from one knee that holds the skin at the cap; NTC limit = the driver NTC reading at that heat; central assumptions)

| Option | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| B0 skin directly over the resin cup (as drawn): P at the cap (W) | 1.95 | 1.95 | 1.95 | 1.95 | 1.95 | 1.95 |
| O1 skin stood off 8 mm (air gap, bigger envelope): P at the cap (W) | 2.56 | 2.56 | 2.56 | 2.56 | 2.56 | 2.56 |
| O2 aluminium rear plate + 0.5 mm thigh sleeve (50 % of the thigh available): P at the cap (W) | 2.77 | 3.03 | 3.01 | 3.16 | 3.11 | 3.21 |
| O1 + O2 (the air gap does not add to the plate): P at the cap (W) | 2.36 | 2.62 | 2.60 | 2.74 | 2.70 | 2.80 |
| O3 two 3 cm2 mesh vents (+1.0 W, bounded) on B0: P at the cap (W) | 2.95 | 2.95 | 2.95 | 2.95 | 2.95 | 2.95 |
| O2 + O3: P at the cap (W) | 3.77 | 4.03 | 4.01 | 4.16 | 4.11 | 4.21 |
| B0: NTC reading at the cap (C) | 53.6 | 53.6 | 53.6 | 53.6 | 53.6 | 53.6 |
| O2: NTC reading at the cap (C) | 49.6 | 50.3 | 50.2 | 50.6 | 50.5 | 50.8 |
| Largest steady hold the skin allows, B0 (N.m; P = 1 W + 2.05 tau2) | 0.68 | 0.68 | 0.68 | 0.68 | 0.68 | 0.68 |
| Largest steady hold the skin allows, O2 + O3 (N.m) | 1.16 | 1.22 | 1.21 | 1.24 | 1.23 | 1.25 |

**B. How far the unsourced inputs move it (B0, grid over h 6-12 W/m2K, skin 2-5 mm and 0.15-0.3 W/m.K, cup 3.4-6.6 mm and 0.15-0.3 W/m.K, NTC-to-housing 1-3 K/W)**

| Quantity | Lowest | Central | Highest |
| :--- | ---: | ---: | ---: |
| P at the cap, ambient 25 C (W) | 1.18 | 1.95 | 2.95 |
| P at the cap, ambient 30 C (W) | 0.81 | 1.34 | 2.03 |
| NTC reading at the cap, ambient 25 C (C) | 45.3 | 53.6 | 71.3 |
| NTC reading at the cap, ambient 30 C (C) | 43.9 | 49.6 | 61.8 |
| O2 (size S): P at the cap, ambient 25 C (W) | 1.87 | 2.77 | 3.95 |
| O2 (size S): NTC reading at the cap, ambient 25 C (C) | 44.1 | 49.6 | 60.5 |
| Ambient at which standby (1 W) alone reaches the cap, h 9 (C) | | 32.8 | |

**C. The heat of a hold and the skin temperature it gives** (B0, central network, ambient 25 C; P = 1 W + a tau2 with a = 1.02 / 2.05 / 2.72 W per N.m2; Craig's design holds, shifted by the stage-1 assist TA at the stance flexion)

| Stage-1 assist TA (N.m) | Hold, two-leg (N.m) | P low / central / high (W) | Skin surface, central / high (C) | NTC at the hold, central (C) | AK45-10 ratio to the raised bar at 21.0 V (S / HD-S / M / HD-M / L / HD) | at 22.2 V |
| :--- | ---: | ---: | ---: | ---: | :--- | :--- |
| 0.355 (now) | 1.35 | 2.86 / 4.74 / 5.96 | 63.9 / 73.9 | 94.4 | 0.950 / 0.981 / 1.012 / 1.040 / 1.070 / 1.068 | 1.008 / 1.041 / 1.075 / 1.104 / 1.137 / 1.134 |
| 0.750 | 0.96 | 1.93 / 2.87 / 3.48 | 48.6 / 53.6 | 67.1 | 0.919 / 0.949 / 0.979 / 1.006 / 1.035 / 1.032 | 0.977 / 1.009 / 1.042 / 1.070 / 1.102 / 1.099 |
| 1.000 | 0.71 | 1.51 / 2.02 / 2.35 | 41.6 / 44.3 | 54.6 | 0.899 / 0.928 / 0.958 / 0.984 / 1.013 / 1.010 | 0.958 / 0.989 / 1.021 / 1.049 / 1.080 / 1.077 |
| 1.250 | 0.46 | 1.21 / 1.42 / 1.56 | 36.7 / 37.8 | 45.9 | 0.880 / 0.908 / 0.938 / 0.962 / 0.991 / 0.987 | 0.938 / 0.969 / 1.000 / 1.027 / 1.058 / 1.053 |
| 1.500 | 0.21 | 1.04 / 1.09 / 1.11 | 33.9 / 34.1 | 40.9 | 0.853 / 0.876 / 0.903 / 0.922 / 0.948 / 0.942 | 0.912 / 0.937 / 0.966 / 0.986 / 1.015 / 1.009 |
| none (no spring) | 1.68 | 3.88 / 6.79 / 8.68 | 80.7 / 96.2 | 124.5 | | |

**D. Craig's stage-1 springs (S 0.95, HD-S 0.95, the rest 1.15 N.m; 12:47 AM PT) against the cap** (central network, ambient 25 C; hold A = the knee-block job's two-leg stance net from `bom/ak45_study.py`; hold B = Craig's design hold 1.35 N.m shifted by the same assist, the heavier reading)

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stage-1 assist (N.m) | 0.95 | 0.95 | 1.15 | 1.15 | 1.15 | 1.15 |
| Hold A (N.m) | 0.49 | 0.45 | 0.32 | 0.30 | 0.30 | 0.32 |
| Hold A: heat low / central / high (W) | 1.25 / 1.50 / 1.66 | 1.21 / 1.41 / 1.55 | 1.10 / 1.20 / 1.27 | 1.09 / 1.19 / 1.25 | 1.09 / 1.18 / 1.24 | 1.11 / 1.21 / 1.28 |
| Hold A: skin surface as drawn (B0), central / high (C) | 37.3 / 38.6 | 36.6 / 37.7 | 34.9 / 35.4 | 34.8 / 35.3 | 34.7 / 35.2 | 35.0 / 35.5 |
| Hold A: **verdict at the central heat** | meets (as drawn) | meets (as drawn) | meets (as drawn) | meets (as drawn) | meets (as drawn) | meets (as drawn) |
| Hold B (N.m) | 0.76 | 0.76 | 0.56 | 0.56 | 0.56 | 0.56 |
| Hold B: heat low / central / high (W) | 1.58 / 2.17 / 2.55 | 1.58 / 2.17 / 2.55 | 1.31 / 1.63 / 1.84 | 1.31 / 1.63 / 1.84 | 1.31 / 1.63 / 1.84 | 1.31 / 1.63 / 1.84 |
| Hold B: skin surface as drawn (B0), central / high (C) | 42.8 / 45.9 | 42.8 / 45.9 | 38.4 / 40.1 | 38.4 / 40.1 | 38.4 / 40.1 | 38.4 / 40.1 |
| Hold B: **verdict at the central heat** | needs O2 | needs O2 | meets (as drawn) | meets (as drawn) | meets (as drawn) | meets (as drawn) |

**E. Sustained one-leg stance and walking against the cap** (central network, as drawn, ambient 25 C; torques from `bom/ak45_study.py` `duty_rows` and the one-leg static hold, at Craig's springs and at 1.25 N.m everywhere (the 12:31 AM PT choice for S, M, HD-M, L and HD, kept as the reference); time = minutes from a cold start until the NTC reaches the cap-limit reading, lumped 262 g motor + housing at 0.45 / 0.60 / 0.90 J/(g K): **an estimate, bench item**)

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Craig's springs**: one-leg hold / walking RMS (N.m) | 1.97 / 2.50 | 1.88 / 2.42 | 1.82 / 2.46 | 1.79 / 2.46 | 1.77 / 2.45 | 1.82 / 2.51 |
| Craig's springs: heat one-leg / walking (W; the as-drawn ceiling is 1.95 W) | 9.0 / 13.8 | 8.2 / 13.0 | 7.8 / 13.4 | 7.6 / 13.4 | 7.5 / 13.3 | 7.8 / 13.9 |
| Craig's springs: minutes to the cap, one-leg hold (0.45 / 0.60 / 0.90 J/(g K)) | 7.0 / 9.4 / 14.1 | 7.8 / 10.4 / 15.5 | 8.3 / 11.1 / 16.7 | 8.6 / 11.5 / 17.2 | 8.7 / 11.6 / 17.5 | 8.3 / 11.0 / 16.5 |
| Craig's springs: minutes to the cap, walking | 4.4 / 5.9 / 8.8 | 4.7 / 6.2 / 9.3 | 4.5 / 6.0 / 9.0 | 4.5 / 6.0 / 9.1 | 4.6 / 6.1 / 9.1 | 4.3 / 5.8 / 8.7 |
| **1.25 N.m everywhere**: one-leg hold / walking RMS (N.m) | 1.67 / 2.35 | 1.58 / 2.29 | 1.72 / 2.42 | 1.69 / 2.42 | 1.67 / 2.42 | 1.72 / 2.47 |
| 1.25 N.m everywhere: heat one-leg / walking (W; the as-drawn ceiling is 1.95 W) | 6.7 / 12.3 | 6.1 / 11.8 | 7.0 / 13.0 | 6.8 / 13.0 | 6.8 / 13.0 | 7.1 / 13.5 |
| 1.25 N.m everywhere: minutes to the cap, one-leg hold (0.45 / 0.60 / 0.90 J/(g K)) | 9.8 / 13.1 / 19.7 | 11.1 / 14.7 / 22.1 | 9.3 / 12.5 / 18.7 | 9.7 / 12.9 / 19.3 | 9.8 / 13.1 / 19.6 | 9.3 / 12.4 / 18.5 |
| 1.25 N.m everywhere: minutes to the cap, walking | 5.0 / 6.6 / 9.9 | 5.2 / 7.0 / 10.4 | 4.7 / 6.2 / 9.3 | 4.7 / 6.2 / 9.3 | 4.7 / 6.3 / 9.4 | 4.5 / 6.0 / 9.0 |

<!-- SKIN:END -->

**Reading the tables.**
1. **As drawn (skin directly over the resin cup), the cap is exceeded at every hold.** The skin can take 1.95 W per knee at 25 °C (1.18–2.95 W over the assumption grid; 0.81–2.03 W at 30 °C). The two-leg hold with the present 0.355 N·m assist (1.35 N·m, 4.7 W) puts the skin surface at about 64 °C (74 °C with the high loss figure), the no-spring hold at about 81 °C. Standby alone reaches the cap at about 33 °C ambient. The central skin factor is **3.3** (NTC to air 14.7 K/W against the vendor's 3.9–4.9 K/W free-air figure), not 1–2: with it the steady NTC in the 1.35 N·m hold is about 94 °C, which is above the 80 °C placeholder of sections 3–4. The slow thermal time constant under the skin is about 50 min (housing 262 g at an assumed 0.8 J/g·K times 14.7 K/W), so a one-leg hold of 2–3 minutes (18–24 W) moves the skin surface very little; the sustained holds are what break the cap.
2. **The options compared** (table A, central values): standing the skin off the housing by 8 mm (O1) gives +31 % (2.56 W) by making a larger envelope, not by insulating; an insulating spacer alone does not help the cap because every watt still leaves through the skin over the knee (the housing just runs hotter); an aluminium rear plate on the housing's 4 x M2.5 face plus a 0.5 mm aluminium sleeve over the thigh (O2) gives +42–65 % (2.77–3.21 W; the shank is not credited because the heat would have to cross the actuator's output bearing, whose conductance is unknown) for about 50 g per knee at S and 65–68 g at L and HD (3 mm Ø53 plate 17.9 g plus sleeve 32–50 g, 6061; no price sourced); two 3 cm² mesh vents (O3) remove at most about 1 W (natural draft, estimate) and put a mesh over a housing that is at 50 °C or more; O1 on top of O2 is worse than O2 alone (2.4–2.8 W) because it chokes the knee-patch path. **No passive option raises the ceiling above about 4 W per knee (O2 + O3).** (Tables D and E apply Craig's springs of 12:31 AM PT.)
3. **The lever that works is a smaller holding torque.** Heat goes with the square of the torque, and the stage-1 spring carries the rest of the stance hold. Table C: raising the stage-1 assist at the stance flexion from 0.355 to **1.25 N·m** cuts the two-leg hold from 1.35 to about 0.46 N·m and the heat from 4.7 to 1.4 W; the skin then sits at **36.7 °C (37.8 °C with the high loss figure) at 25 °C ambient**. At 1.00 N·m it is 41.6 °C (44.3 °C): over. At 1.50 N·m 33.9 °C. The 1.25 N·m value is the one `docs/mechanical/AK45_DEEP_KNEE_PROPOSAL.md` already proposes for other reasons.
4. **The price is knee speed.** The stiffer spring raises the swing load. Against the raised bar (`docs/mechanical/GAIT_GAP_PROPOSAL.md` section 2.1.2) the AK45-10 at 22.2 V falls from meeting all six sizes to missing **S (0.938) and HD-S (0.969)** at 1.25 N·m (M is exactly at the bar, 1.000; HD-M, L and HD meet it), and at 21.0 V every size misses (0.880–0.991). At 1.00 N·m S (0.958) and HD-S (0.989) still miss at 22.2 V, and the skin is over the cap. (Table C and the swing load include the reflected rotor, yoke and drum 1 of the applied knee block, `docs/mechanical/AK45_KNEE_BLOCK.md`.) The thermal cap and the speed bar cannot both be met at S and HD-S with the stage-1 spring alone: **Craig's call** (below).
5. **Ambient.** At 30 °C the cap leaves 0.8–2.0 W per knee as drawn; the 1.25 N·m hold (1.2–1.6 W) then needs the O2 plate and sleeve (about +0.8–1.2 W) to stay at the cap. Above about 33 °C ambient even an idle knee exceeds it. **The cap cannot be shown to hold in a hot room by any knee-level fix.**

6. **Craig's stage-1 springs (12:47 AM PT: S 0.95, HD-S 0.95, M, HD-M, L and HD 1.15 N·m; tables D and E).** These replace his 12:31 AM PT picks (S 1.25, HD-S 0.85, the rest 1.25) and the knee-block job's earlier S 0.45. Standing, two-leg, central network, as drawn, at the knee block job's hold: **every size meets the cap.** S: hold 0.49 N·m, 1.5 W, **skin 37.3 °C (38.6 °C high)**. HD-S: 0.45 N·m, 1.4 W, **36.6 °C (37.7 °C high)**. M, HD-M, L, HD: 0.30–0.32 N·m, 1.2 W, 34.7–35.0 °C (35.2–35.5 °C high). The margin to 41 °C is 2.4 K at S and 4.4 K at HD-S, 6 K elsewhere. Against Craig's heavier design hold (1.35 N·m shifted by the assist) the same springs give **42.8 °C (45.9 °C high) at S and HD-S, which needs the O2 plate and sleeve**, and 38.4 °C (40.1 °C high) at M, HD-M, L and HD. Compared with the 12:31 AM PT picks (table E, last block, 1.25 everywhere): S was 33.8 °C and HD-S at 0.85 38.3 °C, so the in-between S gains 3.5 K of skin heat and HD-S at 0.95 is 1.7 K cooler than at 0.85. Speed bar at 22.2 V (`bom/swing_speed_bar.py`): **S 0.962 (misses by 3.8 %), HD-S 0.993 (misses by 0.7 %), M 1.009, HD-M 1.036, L 1.066, HD 1.064 (meet it)**; at 21.0 V: 0.903 / 0.932 / 0.946 / 0.971 / 1.000 / 0.997.
7. **One-leg stance and walking are a different case (table E), at every size and with any spring.** One-leg stance (1.97 / 1.88 / 1.82 / 1.79 / 1.77 / 1.82 N·m at S / HD-S / M / HD-M / L / HD with Craig's springs) dissipates 7.5–9.0 W, walking (RMS 2.42–2.51 N·m) 13.0–13.9 W, against the 1.95 W the skin sheds as drawn. No passive option (ceiling about 4 W) holds the cap in those as a steady state. It holds as a **time limit**: from a cold start the NTC reaches the cap-limit reading in about **4.3–9.3 min of walking** and **7–17.5 min of one-leg stance** (estimates; the motor + housing heat capacity is a mass × specific-heat guess, bench item). S is the shortest on one-leg stance (7.0–14.1 min) because its one-leg hold is the highest (1.97 N·m); walking is 4.3–4.7 / 5.8–6.2 / 8.7–9.3 min at 0.45 / 0.60 / 0.90 J/(g·K) at every size.

**Jade's call for Craig's review (the conservative combination).**
1. **Stage-1 assist: Craig's springs as decided** (S 0.95, HD-S 0.95, the rest 1.15 N·m). They meet the cap in every standing hold at the knee block job's loads. The cost, accepted by Craig, is S at 0.962 and HD-S at 0.993 of the raised swing bar at 22.2 V (`docs/mechanical/AK45_KNEE_BLOCK.md`).
2. **Aluminium rear plate on the housing's rear face plus a 0.5 mm aluminium thigh sleeve (O2)** as the headroom for the heavier hold reading at **S and HD-S** (+0.8–1.2 W per knee, about 50 g per knee, 100 g per robot). Not vents, not a spacer or air gap, not a thicker skin (a thicker skin lowers neither the heat nor the ceiling).
3. **Throttle on the NTC at the cap value, not at 80 °C** (next paragraph), because walking and one-leg stance take the skin to the cap in minutes.

**Firmware thresholds that meet the cap (documented for the firmware job, which owns `firmware/`; no firmware file was edited).** The NTC reading at which the skin surface reaches 41 °C is **45.3 °C in the least favourable corner of the grid at 25 °C ambient (43.9 °C at 30 °C) and 53.6 °C at the central assumptions** (49.6 °C and 44.1 °C with the plate and sleeve). So: **tier 1, derate start / request the rest window: NTC 45 °C; tier 2, stop holding load on that leg (sit, or share load): NTC 50 °C.** The firmware's thresholds (rest window 80 °C, fault 83 °C on the NTC; derate 80 / 90 / 95 °C on T_est) stay as the motor protection above these. Notes: (a) the tier-1 action must **not cut the holding torque** (the knee would collapse); it requests the rest or sit-down. (b) At the 1.25 N·m hold the central NTC is 45.9 °C: the first tier will trip in a standing hold under the central assumptions, which is the model telling Craig the margin is thin; bench K1 settles the real values. (c) The skin lags the NTC by minutes, so an NTC threshold is conservative in transients. (d) The firmware's rest window (NTC 80 °C, c5599b7) and its torque derate (T_est from 80 °C) sit well above these tiers, so they stay as the motor protection; the two tiers are a new, lower layer for the skin. The 2.0 N·m floor does not conflict (the stiffer stage-1 spring brings the hold to about 0.5 N·m).

**Needs Craig's OK (hard call; conservative option kept).**
- **Sustained walking and one-leg stance against the 41 °C cap.** Table E: with a passive skin the cap holds only for standing holds; walking continuously (13–14 W) takes the skin to the cap in roughly 4.3–9.3 min, one-leg stance in 7–17.5 min. Options: (a) accept a **walking-time limit**: the firmware throttles at the NTC tiers below and the knee then rests or sits (the conservative option, taken); (b) **forced air** over the housing (a fan or blower; a part for the fabricator, not chosen here; it would have to raise the skin's heat loss from about 2 W to about 13 W, a factor 6 to 7, which no fan on a 135 cm² patch is likely to do); (c) a **hotter cap** for walking only (Craig's number to give; not Jade's call). The 41 °C figure itself is Craig's decision and is not changed here.
- **S and HD-S at 0.95 N·m** meet the cap by 2.4 K and 4.4 K at the knee block job's hold and fail it (42.8 °C) at Craig's heavier hold reading; the bench (K1, B37) decides whether O2 is needed. The 12:31 AM PT picks would have given S 33.8 °C and HD-S 38.3 °C.

**Bench steps (now `docs/BENCH_PROCEDURES.md` B37; for the fabricator).**
- **K1 (extended):** one AK45-10 in a real cup and a skin sample at the real thickness; thermocouples on the housing, the in-skin air, the outside skin surface (several points: over the end, the side, near the seam) and the room; driver NTC logged over CAN. Hold 1.7 and 0.5 N·m from a 25 °C soak until flat or until the skin surface reaches 41 °C, whichever first (stop at 41 °C). Fit the skin factor k and the three resistances; record the NTC reading at which the skin surface reaches 41 °C. **Pass:** skin surface at most 41 °C at the 0.5 N·m hold at 25 °C ambient, and the measured NTC value at 41 °C within 5 K of the firmware's tier 1.
- **K2:** repeat K1 at 30 °C room (a warm room or a heated enclosure) with the O2 plate and sleeve fitted and not fitted; the difference is the plate's real worth against the 0.8–1.2 W estimate.
- **K3 (conductivity, ahead of K1):** measure the cast Dragon Skin 10 sample's thermal conductivity (heat flux and temperature drop across a 3 mm slab) to replace the 0.2 W/m·K generic value.
- **K4:** one-leg hold, 2.9 N·m, 3 minutes, from a warm soak: skin surface at most 41 °C at the end and 10 minutes later.
- **K5:** log the pack and room temperature of a real 30 minute scene with both knees under the skin; the cap must hold at the end.

**For the fabricator (not Craig's items).** The 3 mm 6061 rear plate and 0.5 mm sleeve for the O2 option (mass above; no price sourced, so it is not in `docs/parts/BOM.md`), the bench steps K1–K5, and the NTC location question of section 6.

## 8. Turn in place and walking against the 2.5 N·m continuous rating with Craig's springs (Jade's call for Craig's review)

Craig's stage-1 springs (12:47 AM PT: S 0.95, HD-S 0.95, M, HD-M, L and HD 1.15 N·m) are kept as decided; nothing here changes a spring. Torques are `bom/ak45_study.py` `duty_rows` (walking RMS model calibrated on the sim, turn = 1.0127 × walking RMS, the sim's turn-in-place ratio). Rating 2.5 N·m. Estimates.

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Turn-in-place RMS (N·m) | 2.530 | 2.452 | 2.492 | 2.491 | 2.485 | 2.541 |
| Turn: rating ÷ RMS | **0.988** | 1.020 | 1.003 | 1.004 | 1.006 | **0.984** |
| Turn: share of time turning allowed with two-leg standing between (RMS rule) | 97.6 % | unlimited | unlimited | unlimited | unlimited | 96.7 % |
| Walking RMS (N·m) | 2.498 | 2.421 | 2.461 | 2.459 | 2.453 | 2.510 |
| Walking: rating ÷ RMS | 1.001 | 1.033 | 1.016 | 1.017 | 1.019 | **0.996** |
| Walking: share of time walking allowed with standing between | unlimited | unlimited | unlimited | unlimited | unlimited | 99.2 % |

**Shortfall.** Turn in place is 1.2 % over the rating at S (2.530 N·m) and 1.7 % at HD (2.541 N·m); the copper heat goes with the square of the torque, so +2.4 % and +3.3 %. The other four sizes pass turning (1.003–1.020×). Walking is 0.09 % under at S (passes) and 0.4 % over at HD (2.510 N·m, +0.8 % heat).

**Proposed fix (Jade's call for Craig's review): a duty limit with short standing rests, no spring change.**
1. **S and HD, turn in place:** at most **95 %** of any 10-minute window turning, the rest two-leg standing (standing hold 0.49 and 0.32 N·m). The RMS rule needs 97.6 % (S) and 96.7 % (HD), so 95 % leaves a margin. In practice that is a standing pause of about **30 s after every 9.5 min** of turning, or about 3 s after every 60 s.
2. **HD, walking:** at most **98 %** of a window walking, the rest standing (needs 99.2 %). About 12 s standing per 10 min.
3. **S walking:** 1.001×, meets the rule; no limit beyond the existing thermal time limit below.
4. The limit is on the share of time, not on turn speed: slowing a turn does not lower the knee holding torque, so a turn-rate cap is not the fix.

**Owners.** The duty limit is a parameter of the behaviour / gait layer and, if enforced in firmware, of the firmware job (`firmware/`); no firmware or sim file was edited here. The springs stay as Craig decided.

**Is it binding?** For the motor's continuous rating only. The 41 °C skin cap (section 7) is reached after about 4.3–9.3 min of walking from a cold start, so it already ends a long walk or turn sooner than these duty limits would; the duty limits matter for the motor winding when the skin is not the constraint (for example with the O2 plate and sleeve, or in short repeated turns).
