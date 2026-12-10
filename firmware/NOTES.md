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
- Open firmware requirements from 2026-12-09 (Craig-approved, not implemented): the current budget (servo current or torque limits keeping the battery-side sum ≤ 100 A, the 80 % of the 125 A fuse still awaiting Craig's OK and unchanged by the 2026-12-09 BMS replacement, whose protection is 300 A; register support unverified), a read-only BMS link (DALY CAN or RS485 to the S3's TWAI controller through a transceiver, or via the SBC; pins TBD, not in the E-stop path), the SBC link over the S3 native USB shared with the console, and Protocol 2.0 handling of the XM540 / XH540 / XM430 (same protocol as the MX(2.0) servos).

## Hand module (2026-12-09; written, host-tested, not run on a servo)
- `include/hand.h` and `src/hand.cpp` (with `hand_config.h`, `hand_math.h`, `hand_grip.h`, `hand_sts.h`, `hand_bus_sts.h` and `src/hand_bus_sts.cpp`) drive the 15 STS3032 finger servos of one hand on STS bus B (`Serial2`, GPIO 4 / 6 / 7): grips, stop on contact with a torque cap, min-jerk finger motion. Design, sources, calibration and limits: `docs/HANDS.md`. `src/main.cpp` does not call it yet.
- `HandController::enable()` refuses until a bench calibration is loaded (`docs/BENCH_PROCEDURES.md` B19). The sheath compensation above is applied to the hand loops through `setSheathBendDeg()` once `sheath_sign` is set from B4; the proximal-to-distal coupling compensation above is `coupling_sign`, off until B19.
- The hand module caps servo torque, not current. It does not count toward the battery-side current budget yet (open item above).

