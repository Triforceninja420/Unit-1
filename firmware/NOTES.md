# firmware/NOTES.md — notes that change the firmware (Craig-approved t331u)

Nothing here is flashed yet; the firmware in `src/` is the open-loop stand with IMU PD trim. These are requirements for the next firmware pass. Numbers come from `docs/SIM_RESULTS.md`.

## Stance target
- `STANCE_Y_MM` is now −212.0 mm (was −200.0): knee flexion 29.95° at the 110 mm links (was 48.5°). The knee holds the stance at 1.33–1.80× of its continuous rating at the base size (1.00–1.24× without the spring assist). Other sizes need their own target and links: see the comment in `include/config.h`.
- Do not command a deeper stance for more than short periods: below the stance flexion the knee hold exceeds the continuous rating (an 8.95 kg unit at 48.5° holds 0.63× of continuous on two legs).

## Elbow sheath lost-motion compensation
- Uncompensated, the elbow sheath moves the line 0.524 mm over 150° and the torso-to-palm path 1.431 mm over 410° of bend, against a 0.377 mm limit (`SIM_RESULTS.md` section 5).
- Compensation: for each tendon loop whose sheath crosses a joint, add to the spool command `SHEATH_GAP_MM × θ_rad` of every joint the sheath crosses, using that joint's measured angle. `SHEATH_GAP_MM = 0.2` (1.0 mm sheath ID − 0.8 mm line), which is 0.0035 mm per degree. Sign: the line moves relative to the sheath in the direction of the bend; fix the sign on the bench.
- Residual from the 4096-count elbow encoder: 0.0003 mm. Not modeled: sheath friction and hysteresis (flagged in `docs/POLISH_NOTES.md`).
- The same term applies to the proximal-joint coupling of the finger and thumb chains (`SIM_RESULTS.md`, coupling table): compensate the distal spool by the proximal angle.

## Tendon take-up springs
- Each closed loop has a spring take-up (`cad/tendon_takeup.scad`, 16 mm stroke). Firmware treats the loop as a position command at the spool; it needs no extra state. The spring absorbs the loop-length error of the joint's own flexor/extensor pair (up to 14.06 mm peak to peak, finger PIP).

## Controller lines and IMU (documentation only; nothing here is implemented)
- `src/main.cpp` drives one STS bus (`Serial1`, GPIO 17 / 16 / 18) and sends all twelve leg IDs on it. With Dynamixel hips and knees the next firmware pass must send IDs 1–4 and 7–10 on the Dynamixel line and keep only the ankles (5, 6, 11, 12) on STS bus A.
- The pins of the second STS bus (B, GPIO 4 / 6 / 7) and of the Dynamixel line (GPIO 10 / 11 / 12), and the servo ID map, are assigned in `docs/pinout.md` (review item, `docs/POLISH_NOTES.md` item 22). Moving the console to native USB (`docs/SYSTEMS_SPEC.md` section 14 item o) frees UART0 for the Dynamixel line.
- The IMU code writes MPU-6050 registers at I2C address 0x68. Since the 2026-12-09 switch the BOM IMU is the BNO085 (Craig-decided), which does not use that register map: **a BNO08x driver (SH-2 over I2C) is an open firmware change** (`docs/POLISH_NOTES.md` item 26). Until it is written, the stand pose code cannot read the BNO085.
- Open firmware requirements from 2026-12-09 (Craig-approved, not implemented): the two-level battery current limit (Craig-decided 2026-12-09 11:00 PM PT; section below and `docs/SYSTEMS_SPEC.md` section 11; register support unverified), pins TBD, not in the E-stop path), the SBC link over the S3 native USB shared with the console, and Protocol 2.0 handling of the XM540 / XH540 / XM430 (same protocol as the MX(2.0) servos).

## Hand module (2026-12-09; written, host-tested, not run on a servo)
- `include/hand.h` and `src/hand.cpp` (with `hand_config.h`, `hand_math.h`, `hand_grip.h`, `hand_sts.h`, `hand_bus_sts.h` and `src/hand_bus_sts.cpp`) drive the 15 STS3032 finger servos of one hand on STS bus B (`Serial2`, GPIO 4 / 6 / 7): grips, stop on contact with a torque cap, min-jerk finger motion. Design, sources, calibration and limits: `docs/HANDS.md`. `src/main.cpp` does not call it yet.
- `HandController::enable()` refuses until a bench calibration is loaded (`docs/BENCH_PROCEDURES.md` B19). The sheath compensation above is applied to the hand loops through `setSheathBendDeg()` once `sheath_sign` is set from B4; the proximal-to-distal coupling compensation above is `coupling_sign`, off until B19.
- The hand module caps servo torque, not current. It does not count toward the battery-side current limit yet; under the two-level limit its torque cap is the step-1 / step-2 shedding hook (section below).

## Two-level battery current limit (Craig-decided 2026-12-09, 11:00 PM PT; spec only, not implemented)
Requirement text and numbers: `docs/SYSTEMS_SPEC.md` section 11 ("Firmware current limit: two-level"); study `docs/CURRENT_LIMIT_STUDY.md`; bench test `docs/BENCH_PROCEDURES.md` B27. No code was changed (Craig: spec only).
- **Inputs:** battery current from the main-feed sensor (part TBD) at ≥ 100 Hz; the TinyBMS pack current (LEM sensor, 3.3 %, 70 Hz: misses the ±2 % and 100 Hz of the limit, so it is the cross-check only, link TBD; 11:11 PM PT, Jade's call for Craig's review); the main-feed sensor stays a separate ±2 %, ≥ 100 Hz part (TBD); fallback estimate from Dynamixel Present Current (126) + STS load + 30 W fixed, at 90 % and 12.0 V, +10 % bias, logged as fallback.
- **State:** 100 ms bins; a ring of 100 bins for the 10 s average; a peak timer; a shed level 0–3; a latched fault flag.
- **Logic per 100 ms bin:** if bin > 120 A → level 3 now, latch fault. Else if 10 s average ≥ 100 A, or the peak timer (running while bin > 95 A after first exceeding 100 A) reaches 2.0 s → raise one level, then at most one more level per 0.5 s while still over. Peak allowance re-arms after bin < 95 A for 1 s and average < 90 A.
- **Levels:** 0 = every servo at its full limit; 1 = hands and small 6 V servos (fingers, thumbs, toes, wrists, forearm rolls, head yaw, eyes, jaw, neck) at 50 %; 2 = those at 30 % and arms (shoulders, elbows) at 70 %; 3 = level 2 plus legs (hips, knees, ankles) at 85 %. Leg limits never go below 85 %.
- **Recovery:** lower one level when average < 90 A and bin < 95 A for 2 s, 2 s between levels, ramp limits back at 10 % of rating per second; reverse order (legs first, hands last). The fault latch clears only on an operator command.
- **Outputs:** Dynamixel Current Limit (38) or Goal Current per servo, STS torque limit per servo (hand module torque cap for the hands); the shed level, average and peak timer in telemetry.
- **BMS trip (11:11 PM PT):** the TinyBMS opens the GV200 contactor itself through the coil driver (hardware path, not firmware). The firmware only reads BMS status and logs a trip; a contactor-open event cuts all power, so the log line must be written from the last telemetry before power-down. Bench B31.
- **AK60-6 caveat:** not in the design (another job is fit-checking it). If adopted, the bound may reach about 137.5 A at 18 V if its peak is all DC, so the thresholds must be re-derived for 6S (in watts) before use.

