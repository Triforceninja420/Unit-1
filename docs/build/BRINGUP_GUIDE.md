# BRINGUP_GUIDE.md — first power-on and calibration of Unit-1, step by step (for a builder)

Status: written 2026-12-10 by Jade (Craig's design is the spec; the builder, not Craig, runs these steps). Every limit, address and
angle below comes from a repo document named next to it; what is not sourced is marked **TBD** and is settled by the bench test named
with it. Nothing here has been run on hardware: the repo has no measured data yet (`docs/BENCH_PROCEDURES.md` section 3 is the results
table). Do the steps **in order**; each one has a pass condition, and a failed step stops the build until it is understood.

How to read the references: **B##** is a bench test in `docs/BENCH_PROCEDURES.md` (measure, equipment, conditions, pass, record). The
servo ID map is in `docs/electrical/pinout.md` ("Servo IDs and lines"); the joint limits are in `docs/mechanical/JOINT_STOPS.md` (section 3.4).

**What the firmware can and cannot do today (read this first).** The driver layer for this guide is written and host-tested but
has never run on hardware, and `firmware/src/main.cpp` is still the V0.8 stand loop (all twelve leg IDs on the one STS bus with the
fixed 2048-count centre of `degToCounts`; the Dynamixel and second STS lines are assigned in `docs/electrical/pinout.md` but not in that loop).
So until the loop is moved onto the new layer (**TBD**, after B25 settles the ankle line), steps 4 to 9 are run with the bus
tools named in them and a test sketch built on the driver headers: `firmware/include/dxl2.h` (Dynamixel Protocol 2.0 packets),
`firmware/include/sts_bus.h` (Feetech STS frames), `firmware/include/servo_map.h` (the 73-ID map), `firmware/include/imu_mpu6050.h`
(IMU), `firmware/include/joint_zero.h` (zeros, directions, mirroring), `firmware/include/joint_limits.h` and
`firmware/include/arm_head.h` (soft limits, arm and head planner). Their host tests are `test/firmware/test_dxl2.py`,
`test/firmware/test_sts_servo_map.py`, `test/firmware/test_imu.py`, `test/firmware/test_joint_zero.py`, `test/firmware/test_joint_limits.py` and `test/firmware/test_arm_head.py`.

## 0. Before anything is powered

1. **Read `docs/overview/SAFETY.md` first.** The robot has a main contactor, a hardware kill switch and a one-way manual service disconnect
   (`docs/overview/SYSTEMS_SPEC.md` sections 5 and 8, `docs/electrical/ELECTRONICS.md`). The kill switch is a controlled stop, not an instant cut
   (`docs/mechanical/GAIT_GAP_PROPOSAL.md` section 14.4): the legs lower for up to 15 s. The service disconnect cuts everything at once.
2. **Never power the robot with its legs under load and the knees uncalibrated.** The AK45-10 knees back-drive at only 0.1 N·m
   (`docs/overview/SYSTEMS_SPEC.md` 16.7): an unpowered or limp knee does not hold the robot up. Hang the robot from a gantry or put it on a jig,
   with the feet off the floor, for every step until step 9.
3. **Know your size.** Six sizes (S, HD-S, M, HD-M, L, HD); the joint limits, the stance and the knee springs differ per size
   (`docs/overview/SIZE_LADDER_PROPOSAL.md`, `docs/mechanical/JOINT_STOPS.md`, `docs/mechanical/AK45_KNEE_BLOCK.md`). The mass cap is 27.2 kg.
4. **Bench supply, if you use one for the first steps:** a 6S pack is 18.0 V (empty) to 25.2 V (full) (`docs/electrical/POWER_6S.md`). Set a
   current limit of 5 A for steps 1 to 4. Every converter downstream of the contactor is rated for the 18.0–25.2 V window.
5. **Tools:** a multimeter, an oscilloscope or logic analyser (UART at 1 Mbps, CAN at 1 Mbps), a USB-serial adapter or the ESP32-S3 USB
   console, the CAN adapter named in B32 (knees), Dynamixel Wizard 2.0 and a U2D2 or equivalent (Dynamixel IDs), a Feetech debug board or
   a Waveshare-style bus servo adapter (STS IDs), a digital inclinometer (0.1°), a thermocouple.
6. **Build the firmware** with PlatformIO: `pio run -d firmware` (environment `esp32-s3-devkitc-1` in `firmware/platformio.ini`). The
   host tests run with `pytest test/` and need a C++ compiler.

## 1. Power-off checks (nothing connected to the pack)

- **Harness and interconnect, B38** (`docs/electrical/ELECTRONICS.md`; wire list `hardware/schematics/harness_wirelist.csv`): continuity of every
  wire, no short between any rail and ground, the fuse positions, the sense dividers.
- **Pack, BMS and contactor, B24 and B31:** cell voltages, the TinyBMS settings, the GV200 contactor opening when the BMS trips,
  the E-stop switch DC rating at 25.2 V.
- **ESP32-S3 pins, B18:** the pins on a real DevKitC-1 are the pins in `docs/electrical/pinout.md`. Fit the external 10 kΩ pull-downs on
  SERVO_ENABLE (GPIO 5), the three direction pins (GPIO 7, 12, 18) and LEG_CUT (GPIO 1): the pins float while the chip resets.
- **Pass:** every B38 and B18 line passes, and the three servo lines and the CAN pair are not shorted to anything.

## 2. First power-on of the logic only (servo rails off)

1. Connect USB only. Flash the firmware. The firmware boots with **SERVO_ENABLE low** (servo rails off: `docs/electrical/pinout.md`) and the
   knees off: `KneeAk45::enable()` refuses until a bench calibration exists, which is the intended state. (The sketch needs the
   IMU before it asserts the servo enable; with no IMU fitted it stays off, which is fine for this step.)
2. Read the serial console at 115200 baud. The V0.8 stand sketch keeps the servo enable off until the IMU answers (`[ERROR] IMU init failed. Enable stays OFF.`
   otherwise); with the servos enabled and no knee calibration you will see `[WARN] Knees not enabled: calibration missing or no
   CAN feedback.` once.
3. **5 V logic rail, B15,** then connect the battery to the logic converter only (servo branches fused out) and check the 5 V and 3.3 V.
4. **Kill-sense and power-sense pins (GPIO 15 and 21):** both are fail-safe, HIGH = healthy. With the real sense circuits not yet
   built, tie both to 3.3 V through 1 kΩ for the bench, or the knees will lower the moment they are enabled
   (`docs/overview/SYSTEMS_SPEC.md` 16.7). A BMS trip shows on the kill sense (the +B bus collapses), not on the power sense
   (`docs/electrical/ELECTRONICS.md` section 6). Do not leave the ties in the finished robot.
5. **LEG_CUT (GPIO 1)** is an output, LOW = run, with its external pull-down. Check with the multimeter that it reads 0 V at boot.
- **Pass:** boot is repeatable, the 5 V rail is within its limits at every battery voltage in B15, SERVO_ENABLE reads 0 V.

## 3. Power rails with no servos connected

- **12 V and 6 V branches, B10 and B11:** the converter output across input voltage and load, the 12 V setpoint and the overvoltage
  cut-off. **Branch stall currents, B12.** Fit the fuses of `docs/overview/SYSTEMS_SPEC.md` section 11 and `docs/electrical/ELECTRONICS.md`.
- **Battery current limit, B27** (two-level limit, 50/60 A at S, HD-S and M and 1,200 W at HD-M, L and HD: `docs/electrical/POWER_6S.md`).
- **Pass:** each rail is inside its tolerance with the converter unloaded and at a resistive test load; the fuse-block voltage drop
  at the test current matches B12.

## 4. Servo buses: IDs, framing, scan (still no motion)

Connect **one servo at a time** to a bus when you set its ID, so no two servos ever share an ID (`docs/electrical/pinout.md`: IDs are unique
across all 73). The map: IDs 1–2 and 7–8 are the hip yaw and roll (Dynamixel XM430, XM540), 3 and 9 the hip pitch and 4 and 10 the knees
(**CAN, AK45-10, not Dynamixel**; the hip pitch moved to the AK45-10 at all six sizes by Jade's delegated pick, Craig delegated 2026-12-11 9:59 PM PT, DECISIONS 9:59 PM PT pick A), 5–6 and 11–12 the STS3250 ankles, 13–22 the
toes, 23–52 the hands, 53 head yaw, 54–56 and 61–63 the shoulders (MX-64AT pitch and roll, XM430 yaw), 57 and 64 the elbows
(STS3215), 58–60 and 65–67 forearm roll and wrist, 68–69 eyes, 70 jaw, 71 neck tilt, 72–73 thumb opposition.

1. **STS lines A and B, B16:** frame timing at 1 Mbps (A: GPIO 17 / 16 / 18; B: GPIO 4 / 6 / 7). Set each servo ID with the Feetech
   debug board before it goes on the bus. STS servos are position-centred at 2048 counts, 4096 counts per revolution.
2. **Dynamixel line, B17:** the SN74LVC2G241 buffer, the baud rate (1,000,000: `docs/electrical/pinout.md`) and the cycle time. Set each ID and the
   protocol with Dynamixel Wizard. The MX-64AT must be on Protocol 2.0 firmware (`docs/electrical/pinout.md` protocol locks). Every Dynamixel on
   the line answers a Protocol 2.0 ping with its model number.
3. **CAN, knees: B32 steps (a) and (b)** (60 Ω across CAN_H and CAN_L with both terminators, 0x29 feedback at 500 Hz). Do not
   enable the knees yet.
4. **Scan.** Ping every ID on its line and compare with the table above (`ServoMap::TABLE` in `firmware/include/servo_map.h` is that
   table, checked row by row against `docs/electrical/pinout.md` by `test/firmware/test_sts_servo_map.py`): 12 on the Dynamixel line, 14 on STS A, 45 on
   STS B, 2 on CAN. The scan sends no motion command: `Dxl2::buildPing` and `StsBus::buildPing` are the only frames used, and the
   answers are checked with `Dxl2::parseStatus` (CRC-16) and `StsBus::parsePingAnswer` (checksum). The UART and direction-pin
   adapter that moves these bytes (one class per line; GPIO 10 / 11 / 12 for Dynamixel, 17 / 16 / 18 for STS A, 4 / 6 / 7 for STS B)
   is **TBD**: it is written at the first bring-up, with B16 and B17 as its timing checks.
- **Pass:** all 73 IDs answer, none twice; the status packets have good checksums; STS A and B read their present position near
  the value the horn was left at.

## 5. IMU

The IMU part is **not selected** (`docs/parts/BOM.md` carries an Adafruit BNO085 as a STAND-IN). The V0.8 balance controller
(`firmware/src/balance_controller.cpp`) talks to an MPU-6050-style part at I2C address 0x68 on GPIO 8 / 9 (`docs/electrical/pinout.md`). The driver is `Mpu6050` in `firmware/include/imu_mpu6050.h` (behind the `ImuDriver` interface of `firmware/include/imu.h`; a
`Bno08xUnselected` placeholder refuses to start, so nothing runs on an unwritten driver). It sets the same ranges as the V0.8
controller (+-500 deg/s, +-4 g). The Arduino `Wire` adapter for its `I2cBus` is **TBD** (written at this step). Scan the I2C bus,
read WHO_AM_I (0x75, expect 0x68 for an MPU-6050) and read the gravity vector with the robot hanging still: it must read about 1 g on the vertical axis and about 0
g on the other two; rotate by hand and the gyro must follow. If you fit another part, record it and its mounting in
`docs/BENCH_PROCEDURES.md` section 3; the driver for it is **TBD**.

## 6. Knees (before any leg motion)

Follow B32 in full, in the order the test gives: CAN framing, MIT-mode ranges, the temperature byte, command-loss behaviour, then
loaded runs; then **B28** (controlled lowering), **B29** (stage-2 spring release, supported postures only), **B30** and **B39** (kill
switch as a controlled stop, the 15 s watchdog, the service disconnect). The thermal values (the 83 °C fault, the 80 / 70 °C rest
window and the heat-model constants) are estimates that B32 fits (`docs/overview/SYSTEMS_SPEC.md` 16.5). The knee zero and
direction come from B32, not from step 8 below.
- **Pass:** the B32, B28 and B30 pass conditions, and `KneeAk45::enable()` accepts the calibration.

## 7. Servo order for the first motion

Bring the actuators up in this order, each alone, torque limited, horn unloaded, then loaded (`docs/overview/SYSTEMS_SPEC.md` section 11):
STS3250 ankles and STS3215, STS3032 extremities, XM430, MX-64, then XM540. The knees come last and only through step 6. Power
each branch from its own fuse and watch the branch current against B12. **Stop at any servo over-temperature, over-load or
hardware-error flag** (Dynamixel Hardware Error Status, STS status byte).

## 8. Leg zero calibration and left/right mirroring (each leg on a jig, foot off the floor)

The zero table is `JointZero::Table` (`firmware/include/joint_zero.h`): one zero, one direction and one "captured" flag per servo ID,
stored as a 300-byte blob with a CRC-16. Until a servo's zero is captured, every angle-to-count conversion for it **refuses**.
Writing the blob to flash (NVS) and reading it back at boot is **TBD**; the blob format and its refusal of any corrupted copy are
host-tested (`test/firmware/test_joint_zero.py`).

1. **Mount the horns at their marked zero** (the zero pose: leg straight down, thigh vertical, shank in line, sole level and
   parallel to the pelvis, feet pointing forward). Do this with torque off.
2. **Capture the zero counts** of the four serial-line leg joints per leg (hip yaw, hip roll, ankle pitch, ankle roll) by
   reading the present position at the zero pose (`Table::captureZero`). Hold the pose with a jig, not by hand. The knee and the hip pitch have no
   entry in this table (they are on CAN; the knee zero comes from B32, and the hip pitch CAN driver is OPEN_FLAGS E114). `Table::legCounts` converts all four joints of a leg or none.
3. **Direction and mirroring.** A command is an angle in the left-side convention of `docs/mechanical/JOINT_STOPS.md` section 3.4. Pitch joints
   have the same sign on both sides; roll and yaw joints (and ankle roll) are mirror images: the same shared command is the
   negative counts direction on the right (`docs/mechanical/JOINT_STOPS.md`: "the right side mirrors roll, yaw and deviation"). That is the
   **default** of `Table::defaultDir()`, a design rule and not a measurement. Check each joint by a small command (+5°),
   confirm the direction on a protractor, and override a wrong one with `Table::setDir()`. The ankle line in `solveLegIK` is a known finding (B25): check the sole is level at three targets before trusting it.
4. **Range check.** The range around each zero must fit inside 0 to 4095 counts (one revolution, 4096 counts, for Dynamixel and STS
   alike) with the soft limits of `docs/mechanical/JOINT_STOPS.md`; if the horn zero puts a limit past a count of 0 or 4095, re-mount the horn
   one spline tooth over and capture again.
5. **B25** (pitch-chain sign and zero: is the stance foot flat?) and **B33 / B36** for the stops and the firmware soft limits.
- **Pass:** B25 passes on both legs, the foot is flat at the stance, left and right joints mirror as above, and (once the flash
  storage exists, **TBD**) the saved zeros survive a power cycle: a blob with a bad CRC is refused and the table stays uncalibrated.

## 9. Arms and head

Soft limits come from `docs/mechanical/JOINT_STOPS.md` section 3.4 (degrees; the table is generated per size): `firmware/include/joint_limits.h`
holds them (`test/firmware/test_joint_limits.py` fails if the doc block and the header ever differ), and `ArmHead::planMove` in
`firmware/include/arm_head.h` clamps a goal to them, caps the speed in the approach zone, converts to counts through the zero table
and refuses an uncalibrated servo, a joint with no soft-limit row (eyes, jaw, hands, toes: **TBD**) or a CAN knee. Do **B33** (stop angles), **B34**
(stop impact), **B35** (clearance sweep with skin including the coupled poses) and **B36** (soft limits, the approach zone (speed at most 30 % of no-load
in the last 10°) and the coupled limits). Coupled limits (hip adduction against the other leg, shoulder minimum
abduction, skin column of section 3.2) are applied in **every** pose until B35 measures the pose dependence (Jade's call,
conservative): as a result the planner will not command an arm to hang at shoulder roll 0 (it goes to the coupled minimum, 19.0 to
32.25° of abduction depending on size). The speed in the 10° approach zone is 30 % of the servo's no-load speed as a fraction; the
fraction-to-units conversion needs the no-load speeds, which are not in the repo (**TBD**), so `ArmHead::speedUnits` returns the
slowest non-zero unit (a goal speed of 0 means maximum speed on both protocols). The lip-sync hook (`ArmHead::LipSyncHook`) is an
interface only, with a null implementation: nothing moves the jaw until the closed and open counts of servo ID 70 are measured
(**TBD**, B-step to be added with the jaw design).
- **While a knee lowering is running** (kill switch, BMS trip, power loss, any fault) the arm payload lift is blocked by the
  interlock of `docs/overview/SYSTEMS_SPEC.md` 16.7: the arm code passes every payload-lift request through
  `ArmHead::payloadLiftRequest(knees.armLiftBlocked(), request)`, which calls the knee code's `gateArmLift`. Verify that no arm
  payload lift starts during a lowering in B30.

## 10. First stand and the first walk

Only after steps 1 to 9 pass. Lower the robot from the gantry until the feet take the weight, **with the gantry rope slack but
attached**. Start with torque capped, the knee springs fitted (the B29 second-spring release is only allowed in supported
postures), and the kill switch within reach. Run **B39** (full-robot E-stop). The first stand is the open-loop stance with the IMU
PD trim of the V0.8 firmware (`firmware/src/main.cpp`); it is not a walk.

## 11. Record and keep

For each step write the measured values in `docs/BENCH_PROCEDURES.md` section 3 (the results table) and the zeros, directions and
IDs in the build log. Anything you change in a document must say why.

## For the fabricator (not Craig)

Parts, stock, lead times and the connector pairs: CAN transceiver and cable, the Molex-to-JST hybrid cables for the Dynamixel line,
the sense-circuit level shifters, the leg-cut latch board (`docs/electrical/ELECTRONICS.md`), the I2C pull-ups. Craig supplies the design, not
the build or the orders.

## TBD

The IMU part (the MPU-6050 driver is the working one; the BNO08x driver is a placeholder); the UART, direction-pin and `Wire` adapters
for the buses and the IMU; moving `main.cpp` onto the zero table, the servo map and the soft limits; flash storage of the zero table;
the definition of the zero pose of each joint (this guide proposes a straight leg with a level sole; B25 confirms it); the servo no-load speeds for the approach-zone cap; soft limits for the eyes, jaw, toes, hands and thumb opposition; the jaw counts; the pose dependence of the coupled limits (B35); the per-size rest stance of the knees;
the knee calibration zeros and directions (B32); the horn zero of every joint (this guide, step 8).
