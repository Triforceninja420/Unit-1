# KNEE_THERMAL.md — AK45-10 V3.0 knee under the skin (first-order estimate)

**Status.** Written at Craig's request (11:45 PM PT, 2026-12-09) to close the flag "knee thermal with the skin on is unquantified" for the CubeMars AK45-10 V3.0 knee that Craig approved at 11:37 PM PT. **Every temperature and time below is an ESTIMATE**, not a measurement. The numbers come from `python bom/knee_thermal.py`, and `test/test_knee_thermal.py` fails if the generated block differs from the script. Calls that need Craig's OK are marked; the rest are **Jade's call for Craig's review**. Procurement and bench-supply questions are on the fabricator list at the end, not Craig's.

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

**Not published by CubeMars, so TBD** (no value is invented): maximum winding temperature, maximum or cut-off NTC temperature, any thermal resistance or time constant, the driver's default over-temperature threshold, and the skin's thermal conductivity (also TBD in `docs/SYSTEMS_SPEC.md` section 2). The firmware job's thermal model landed on main while this was written (`firmware/include/knee_thermal.h`, `firmware/include/knee_ak45_config.h`, f307ef3); its constants are compared with these numbers in section 3 (read-only, no firmware file was edited) and section 4 lists what this document can offer it.

## 2. Method

1. Fit each vendor curve with two exponentials (a fast part for the winding, a slow part for the housing), by grid search on the two time constants and least squares on the two amplitudes (`fit_curve`; numpy only).
2. Rise at infinity against torque: the 2.0 and 2.5 N·m curves give rise = a × torque² + c (a copper-loss term and a constant for the other losses of the vendor test, which ran at 110–130 rpm). The 3.0 N·m curve, whose record is only 7 minutes long, is the check; the law comes out 16 % above its fit, which errs on the safe side.
3. The same shape in time (fast fraction and the two time constants, the mean of the 2.0 and 2.5 N·m fits) is applied to a holding torque. A hold has no gear or iron speed losses, so the table also shows the optimistic case without the constant term c.
4. **Under the skin (ASSUMPTION, no sourced skin conductivity):** the skin multiplies the housing-to-air resistance by k (1.0, 1.5 or 2.0), which multiplies the slow part's amplitude and its time constant by k. The air inside the skin at the start is 30, 40 or 50 °C (50 °C is CubeMars's own ambient limit; the PCM plateau of `docs/SYSTEMS_SPEC.md` section 2 is 36.5 °C but it sits in the torso, not the leg).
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

**Comparison with the firmware job's winding model (read-only; `firmware/include/knee_ak45_config.h` at f307ef3).** Its winding estimate is the NTC reading plus 25 K x (I / 1.9 A)^2 with I = torque / 1.1286 N.m per A (a [none] estimate there). Steady NTC from this document (conservative law, start air 40 deg C), then the firmware's winding estimate; its thresholds are derate start 70, rated torque at 85, floor at 90, rest window enter 85 (exit 70), fault 95 deg C on the winding estimate:

| Load (per knee) | k | Steady NTC (deg C) | Firmware winding estimate, steady (deg C) | Thresholds reached at the upper torque |
| :--- | :--- | :--- | :--- | :--- |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 1.0 | 77 to 79 | 92 to 95 | derate start, rest window |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 1.5 | 89 to 92 | 104 to 108 | derate start, rest window, fault |
| Two-leg hold, no spring (1.65 to 1.71 N.m) | 2.0 | 101 to 105 | 116 to 121 | derate start, rest window, fault |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 1.0 | 66 to 69 | 75 to 79 | derate start |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 1.5 | 74 to 78 | 84 to 89 | derate start, rest window |
| Two-leg hold with the 0.355 N.m stage-1 assist (1.3 to 1.4 N.m) | 2.0 | 83 to 88 | 92 to 98 | derate start, rest window, fault |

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
- **Against the firmware job's model (comparison block above):** its constants (winding = NTC + 25 K × (I / 1.9 A)², derate from 70 °C, rest window at 85 °C, fault 95 °C, all [none]-tagged there) reach the rest-window threshold in a steady two-leg hold **without the spring** even at k = 1.0 (winding estimate 92–95 °C), and the fault threshold at k ≥ 1.5. With the stage-1 assist the same constants stay below the rest window at k = 1.0 (75–79 °C) and reach it at k = 1.5 (84–89 °C). The torque floor of 2.0 N·m stays above the 1.65–1.71 N·m hold, so the stance does not sag while derating. The 25 K and 60 s of that model have no source; the vendor curves give a fast time constant of 1.2 min (70 s) and a slow one of 13 min, so a 60 s single time constant misses the slow part that dominates a long hold. These are inputs for the firmware job (JAD-51), not edits.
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
| Driver board limit | 100 °C (sourced, board only); the firmware's 95 °C fault sits 5 °C under it | driver manual section 1.1 |
| Second time constant | the model needs a slow term (13 min at k = 1, longer under the skin); a single 60 s constant under-predicts a long hold | section 3 comparison |

## 5. Jade's calls for Craig's review

- Took the conservative law (the constant term kept) as the headline; the optimistic case is shown beside it.
- Used 80 °C as a placeholder throttle (candidates 70, 80, 90 °C all tabulated) because no maximum is published; it is a design parameter, not a rating.
- Skin factor k = 1.0 to 2.0 and in-skin air 30–50 °C are labeled assumptions; the one-leg hold budget and the sustained caps move with them.
- Did not change the stage-1 spring or the firmware; this document only quantifies the flag.

**Needs Craig's OK (design flag found while writing this):** the skin surface cap is 41 °C (`docs/SYSTEMS_SPEC.md` section 2, from `PHASE0.md`), but the knee housing under the skin is estimated at 74–79 °C in a steady two-leg hold and passes 80 °C in minutes in a one-leg hold. The outside skin temperature depends on a skin conductivity and thickness that are not sourced, so it cannot be estimated here and the 41 °C cap is **not shown to be met**. Conservative option taken: nothing changed and the cap is listed as unverified; the skin-surface thermocouple is added to bench K1 below. Craig decides whether the cap applies over the knees (then the throttle would drop far below 80 °C and the hold budget with it) or only to the torso and arm surfaces a person touches. Otherwise nothing needs his OK: the throttle value and the one-leg hold budget are firmware parameters that the firmware job takes from section 4; if Craig wants a different placeholder than 80 °C he can say so.

## 6. For the fabricator (not Craig's items)

- **Bench test K1 (new, not yet in `docs/BENCH_PROCEDURES.md`):** fit one AK45-10 in a sample of the real skin and frame pocket, log the driver's motor temperature over CAN at 1.7 N·m and at 2.9 N·m holding torque from a 30 °C soak, with a thermocouple on the housing, one on the air inside the skin and one on the outside skin surface (against the 41 °C cap), until the reading is flat or 90 °C; fit k and the time constants from it.
- Read the driver's configured over-temperature thresholds with the CubeMars upper computer (the user manual shows the fields as screens, not as numbers) and record them here; no vendor contact is needed or made.
- Confirm where the NTC sits in the motor (CubeMars does not say).
