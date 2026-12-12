# pinout.md — Unit-1 hardware pin mapping and power specs

## Power

- **Two servo rails (Craig-decided, t319u), both downstream of the hardware kill switch on the battery main feed (cuts all power, independent of firmware and all three controller lines; `docs/overview/SYSTEMS_SPEC.md` section 8), common ground:** V_SERVO6 +6.0 V regulated (STS3032 extremities and head; STS3215 elbows, spec 6–7.4 V) and V_SERVO12 11.5 V nominal, worst case ≤ 12.0 V (Dynamixel MX-64AT on the shoulders, XM540-W270-T on hip roll and XM430-W350-T on hip and shoulder yaw; STS3250 ankles; the knees and the hip pitch are AK45-10 on CAN from the 6S pack, not on this rail). Each rail is split into converter branches, each with an input fuse and an output fuse, and the 12 V branches have an overvoltage cut-off; branch table in `docs/overview/SYSTEMS_SPEC.md` section 11. The Dynamixel TTL data line is a third controller line (data only).
- **Logic:** a 5 V converter (Pololu D36V28F5, `docs/parts/BOM.md`; `docs/overview/SYSTEMS_SPEC.md` section 11) feeds the ESP32-S3 DevKitC-1 5 V pin from the battery; the board's own regulator provides the 3.3 V for the IMU and the bus buffers.
- **Common ground.** Star at the pack negative.
- **SERVO_ENABLE:** firmware-driven secondary enable (the E-stop is the battery-feed switch, not this pin). Boot default is **disabled**.

## MCU pins (S3 DevKitC-1 lock)

Board default in `platformio.ini`: **ESP32-S3-DevKitC-1**. The first seven rows (GPIO 17, 16, 18, 8, 9, 5, 2) are what `firmware/include/config.h` defines today. The next six rows (GPIO 4, 6, 7, 10, 11, 12) are the assignment for the other two controller lines; they are documentation only: neither `config.h` nor the firmware uses them yet. The last two rows (GPIO 13, 14) are the AK45-10 knee CAN bus, used by `firmware/include/knee_ak45_config.h` and `firmware/src/knee_can_twai.cpp`.

| Function | S3 GPIO | Classic ESP32 alt | Dir | Notes |
| :--- | :--- | :--- | :--- | :--- |
| SERVO_BUS_TX (STS A) | 17 | 17 | Out | 1 Mbps UART (`Serial1`) |
| SERVO_BUS_RX (STS A) | 16 | 16 | In | Wired for later ack. V0.8 does not read |
| SERVO_BUS_DIR (STS A) | 18 | 4 | Out | Optional half-duplex DIR. HIGH = TX |
| I2C_SDA | 8 | 21 | I/O | IMU. 4.7 k to 3.3 V |
| I2C_SCL | 9 | 22 | Out | IMU. 4.7 k to 3.3 V |
| SERVO_ENABLE | 5 | 5 | Out | Default LOW (rail off) |
| STATUS_LED | 2 | 2 | Out | Heartbeat when loop is alive |
| STS_B_TX | 4 | n/a | Out | Second STS branch (`Serial2`), 1 Mbps. Assigned, not yet in firmware |
| STS_B_RX | 6 | n/a | In | As above |
| STS_B_DIR | 7 | n/a | Out | As above. HIGH = TX |
| DXL_TX | 10 | n/a | Out | Dynamixel TTL line (UART0 remapped from GPIO 43/44: `docs/overview/SYSTEMS_SPEC.md` section 14 item o moves the console to native USB, which needs a firmware build change; today `Serial` is UART0). Baud rate 1,000,000 (see Protocol locks). Assigned, not yet in firmware |
| DXL_RX | 11 | n/a | In | As above |
| DXL_DIR | 12 | n/a | Out | Half-duplex buffer direction, HIGH = TX. Buffer: TI SN74LVC2G241 at 3.3 V (see Dynamixel line buffer below) |
| CAN_TX (knees) | 13 | n/a | Out | TWAI TX to the CAN transceiver's TXD: the two AK45-10 knee actuators and, since 2026-12-11 9:59 PM PT, the two AK45-10 hip pitch actuators on the same bus, 1 Mbps (Craig-approved AK45-10 knees, 2026-12-09 11:37 PM PT; pins are Jade's call for Craig's review; `firmware/include/knee_ak45_config.h`, `docs/overview/SYSTEMS_SPEC.md` section 16) |
| CAN_RX (knees) | 14 | n/a | In | TWAI RX from the transceiver's RXD. Transceiver part TBD (fabricator) |
| KILL_SENSE (knees) | 15 | n/a | In | Main feed downstream of the hardware kill switch, level-shifted to 3.3 V (part for the fabricator). HIGH = healthy; LOW or a broken wire (internal pull-down) = trip, 30 ms debounce; starts the knee lowering (`docs/overview/SYSTEMS_SPEC.md` 16.7). Jade's call for Craig's review |
| POWER_SENSE (knees) | 21 | n/a | In | Battery bus present (pack side), level-shifted to 3.3 V (part for the fabricator). Same fail-safe sense as KILL_SENSE. **A BMS trip does not show here:** in contactor mode it opens the main contactor K1 and the pack stays connected on its own side, so +B collapses and the **KILL_SENSE** row sees it (`docs/electrical/ELECTRONICS.md` section 6; `docs/overview/SYSTEMS_SPEC.md` 16.7). Jade's call for Craig's review |
| LEG_CUT (proposed) | 1 | n/a | Out | In firmware since 2026-12-10: `PIN_LEG_CUT = 1` in `firmware/include/knee_ak45_config.h`, driven HIGH by `main.cpp` while `cutRequested()` (Jade's call for Craig's review; `docs/electrical/ELECTRONICS.md` section 6): HIGH for 20 ms or more latches the leg-group contactor (K3) open at the end of the controlled lowering (`cutRequested()`, `docs/overview/SYSTEMS_SPEC.md` 16.7). External 10 kΩ pull-down so a reset never cuts. J3 pin 4. Free before this row |
| IR_RX_L (proposed) | 39 | n/a | In | Proposed 2026-12-10 (`docs/electrical/ELECTRONICS.md` section 7): left dock IR receiver output, 3.3 V. J3 pin 9 (MTCK; pad JTAG given up, USB JTAG kept). Free before this row |
| EYE_LED_PWM (proposed) | 40 | n/a | Out | Proposed 2026-12-10 (`docs/electrical/ELECTRONICS.md` section 7): LEDC PWM, ≥ 1 kHz, to the eye LED MOSFET; pupils pulse on the beat. J3 pin 8 (MTDO). Free before this row |
| FAN_PWM (proposed) | 41 | n/a | Out | Proposed 2026-12-10 (`docs/electrical/ELECTRONICS.md` section 7): torso fan MOSFET. J3 pin 7 (MTDI). Free before this row |
| IR_RX_R (proposed) | 42 | n/a | In | Proposed 2026-12-10 (`docs/electrical/ELECTRONICS.md` section 7): right dock IR receiver output, 3.3 V. J3 pin 6 (MTMS). Free before this row |
| FAN_TACH (proposed) | 47 | n/a | In | Proposed 2026-12-10 (`docs/electrical/ELECTRONICS.md` section 7): fan tach, pull-up to 3.3 V. J3 pin 17. 3.3 V only on 3.3 V VDD_SPI modules such as the N8R8 stand-in; 1.8 V on R16V / R8V modules. Free before this row |

Pins deliberately not used (Espressif ESP32-S3-DevKitC-1 user guide, header block, [v1.1](https://documentation.espressif.com/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html)): GPIO 0, 3, 45, 46 (strapping), 19, 20 (USB), 43, 44 (UART0 default pins), 35, 36, 37 (internal flash/PSRAM link on octal-PSRAM modules such as the N8R8 stand-in), and 38 / 48 (the on-board RGB LED, depending on board revision). Free for the still-undecided SBC link or a camera: GPIO 1, 39, 40, 41, 42, 47 (GPIO 15 and 21 went to the knee kill and power sense inputs on 2026-12-10; GPIO 13 and 14 went to the knee CAN bus on 2026-12-09; on the DevKitC-1 v1.1 header they are J1 pins 19 and 20, FSPIQ and FSPIWP, not strapping, USB, JTAG, UART0, flash or PSRAM pins; the on-board check is `docs/BENCH_PROCEDURES.md` B18 and B32). The **classic ESP32 alt** column reads n/a for the new rows because no classic-ESP32 build is planned.

## Pin verification (2026-12-09)

Checked against the Espressif ESP32-S3-DevKitC-1 v1.1 user guide (header block J1 and J3, [link](https://documentation.espressif.com/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html)) and the ESP32-S3 Series Datasheet v2.2 (section 2.3.4 GPIO restrictions, Table 2-1 Pin Overview, Table 3-1 strapping pins). The datasheet puts GPIO 0, 3, 45, 46 on strapping duty (priority 3), GPIO 19 and 20 on USB Serial/JTAG, GPIO 39–42 on JTAG, GPIO 43 and 44 on UART0, GPIO 33–37 on the 8-line flash/PSRAM interface and GPIO 26–32 on the in-package flash and PSRAM. The N8R8 module is the BOM stand-in (octal PSRAM), so GPIO 35, 36 and 37 are not available; the guide says so for octal modules.

| Function | GPIO | Header and position | Names in the guide | Restricted by the datasheet? | State at reset (Table 2-1) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| STS A TX | 17 | J1 pin 10 | U1TXD, ADC2_CH6 | No | No pull, input enable on after reset |
| STS A RX | 16 | J1 pin 9 | U0CTS, XTAL_32K_N | No (this is the XTAL_32K_N pin; the user guide's component list shows no 32 kHz crystal) | No pull, input disabled |
| STS A DIR | 18 | J1 pin 11 | U1RXD, CLK_OUT3 | No | No pull, input enable on after reset |
| I2C SDA | 8 | J1 pin 12 | SUBSPICS1 | No | No pull |
| I2C SCL | 9 | J1 pin 15 | FSPIHD | No | No pull |
| SERVO_ENABLE | 5 | J1 pin 5 | TOUCH5 | No | No pull, input disabled |
| STATUS_LED | 2 | J3 pin 5 | TOUCH2 | No | No pull, input enable on |
| STS B TX | 4 | J1 pin 4 | TOUCH4 | No | No pull, input disabled |
| STS B RX | 6 | J1 pin 6 | TOUCH6 | No | No pull, input disabled |
| STS B DIR | 7 | J1 pin 7 | TOUCH7 | No | No pull, input disabled |
| DXL TX | 10 | J1 pin 16 | FSPICS0 | No | No pull |
| DXL RX | 11 | J1 pin 17 | FSPID | No | No pull |
| DXL DIR | 12 | J1 pin 18 | FSPICLK | No | No pull |
| KILL_SENSE | 15 | J1 pin 8 | U0RTS, ADC2_CH4, XTAL_32K_P | No (the XTAL_32K_P pin; no 32 kHz crystal on the board, as for GPIO 16) | not re-read for this row; `setup()` sets the internal pull-down |
| POWER_SENSE | 21 | J3 pin 18 | GPIO21 only | No | not re-read for this row; `setup()` sets the internal pull-down |

Result: all 15 pins are on the headers, none is a strapping, USB, JTAG, UART0, flash or PSRAM pin, and no two functions share a pin. The pins that need a defined level while the chip resets float (the datasheet lists no pull on them), so **fit an external 10 kΩ pull-down to ground on SERVO_ENABLE (GPIO 5) and on the three direction pins (GPIO 18, 7, 12)**; that holds the servo rail disabled and every bus buffer in receive until firmware starts. Each pull-down is a requirement of this document; it is not yet in the BOM, which carries no resistors for it (`docs/parts/BOM.md` section 4 lists the unpriced parts). The remaining checks need a real board: `docs/BENCH_PROCEDURES.md` B18.

## Dynamixel line buffer

Jade's call for Craig's review (`docs/DECISIONS.md`): one TI SN74LVC2G241DCUR (dual 3-state buffer, VSSOP-8) forms the half-duplex link of the ROBOTIS TTL reference circuit (XL430-W250 e-Manual, TTL Communication): one channel drives the data line from DXL_TX (GPIO 10), the other returns it to DXL_RX (GPIO 11), and DXL_DIR (GPIO 12) enables one or the other. It runs at VCC 3.3 V (from the DevKit regulator; the inputs accept 5.5 V) and the RX-side pull-up goes to 3.3 V. The 10 kΩ pull-down on GPIO 12 above keeps the buffer in receive during reset. **Open:** the e-Manual says that circuit is designed for a 5 V or 5 V-tolerant MCU and to use a level shifter otherwise. Whether the servo reads a 3.3 V high on its data line is unverified; the scope check is `docs/BENCH_PROCEDURES.md` B17, and a level shifter replaces the buffer if it fails. The price and stock are in `docs/parts/BOM.md` section 7.

V0.8 firmware is TX-only on the servo bus. DIR is driven TX before each packet. It also sends all twelve leg IDs on the one STS bus (`Serial1`); with Dynamixel hips and knees that routing must be rewritten, which has not been done (the firmware is unchanged).

## Servo IDs and lines (all 73 servo IDs)

IDs are unique across all 73 servo IDs (69 servos on the serial lines plus the 4 AK45-10 on CAN: hip pitch 3 and 9 since 2026-12-11 9:59 PM PT, knees 4 and 10), so a mislabeled servo cannot alias another one on either bus. The leg numbering 1–12 is the locked V0.8 map (`LEFT_LEG` / `RIGHT_LEG` in `firmware/include/config.h`) and the ranges 13–67 are the allocation in `docs/overview/DIMENSION_SHEET.md` section 4a (toes 13–22, hands 23–52, head yaw 53, arms 54–67); the face IDs 68–71 are from `docs/overview/SYSTEMS_SPEC.md` sections 4 and 7. What this table adds is which servo and which line each ID is, including the Dynamixel shoulder IDs, which the sheet left TBD: they are the first three IDs of each arm range (pitch, roll, yaw, in the sheet's joint order). **Assigned 2026-12-09 as Jade's call (t315u rule), for review (`docs/DECISIONS.md`); no hardware has checked it.**

| ID | Joint | Servo | Line |
| :--- | :--- | :--- | :--- |
| 1 | Left hip yaw | XM430-W350-T | Dynamixel |
| 2 | Left hip roll | XM540-W270-T | Dynamixel |
| 3 | Left hip pitch | CubeMars AK45-10 (CAN, not a Dynamixel) | CAN |
| 4 | Left knee | CubeMars AK45-10 (CAN, not a Dynamixel) | CAN |
| 5, 6 | Left ankle pitch, ankle roll | STS3250 | STS A |
| 7 | Right hip yaw | XM430-W350-T | Dynamixel |
| 8 | Right hip roll | XM540-W270-T | Dynamixel |
| 9 | Right hip pitch | CubeMars AK45-10 (CAN, not a Dynamixel) | CAN |
| 10 | Right knee | CubeMars AK45-10 (CAN, not a Dynamixel) | CAN |
| 11, 12 | Right ankle pitch, ankle roll | STS3250 | STS A |
| 13–17 | Left toes: big toe, then the four lesser toes medial to lateral | STS3032 | STS A |
| 18–22 | Right toes, same order | STS3032 | STS A |
| 23–37 | Left hand: index, middle, ring, little finger (MCP, PIP, DIP each; 23–34), then thumb CMC, MCP, IP (35–37) | STS3032 | STS B |
| 38–52 | Right hand, same order | STS3032 | STS B |
| 53 | Head yaw (the 67th DoF, V1.1) | STS3032 | STS B |
| 54, 55 | Left shoulder pitch, shoulder roll | MX-64AT | Dynamixel |
| 56 | Left shoulder yaw | XM430-W350-T | Dynamixel |
| 57 | Left elbow | STS3215 | STS B |
| 58, 59, 60 | Left forearm roll, wrist flexion, wrist deviation | STS3032 | STS B |
| 61, 62 | Right shoulder pitch, shoulder roll | MX-64AT | Dynamixel |
| 63 | Right shoulder yaw | XM430-W350-T | Dynamixel |
| 64 | Right elbow | STS3215 | STS B |
| 65, 66, 67 | Right forearm roll, wrist flexion, wrist deviation | STS3032 | STS B |
| 68, 69 | Eyes (one servo per hemisphere) | STS3032 | STS B |
| 70 | Jaw | STS3032 | STS B |
| 71 | Neck tilt | STS3215 | STS B |
| 72 | Left thumb opposition (second thumb axis, Craig-decided 2026-12-09) | STS3032 | STS B |
| 73 | Right thumb opposition (second thumb axis, Craig-decided 2026-12-09) | STS3032 | STS B |

Totals: Dynamixel line 10 (IDs 1–2, 7–8, 54–56, 61–63: 4 MX-64AT (shoulders) + 2 XM540-W270-T (hip roll) + 4 XM430-W350-T) and CAN 4 (IDs 3 and 9: the CubeMars AK45-10 hip pitch, Jade's delegated pick, Craig delegated 2026-12-11 9:59 PM PT, CAN IDs in firmware/include/hip_pitch_ak45_config.h; IDs 4 and 10: the CubeMars AK45-10 knees, Craig-approved 2026-12-09 11:37 PM PT, which replaced the XH540-W150-T knees of the earlier plan; the IDs did not change); STS A 14 and STS B 45 (59 Feetech servos; STS B was 43 before the two thumb opposition servos, IDs 72 and 73, Craig-decided 2026-12-09). The STS split is the one recommended in `docs/overview/SCALE.md` (channel and wiring budget): A is legs and toes (4 ankles + 10 toes, 106 bytes = 1.1 ms per SYNC WRITE at 1 Mbps), B is arms, hands, head and face (45 servos, 323 bytes = 3.23 ms for the 6-data-byte SYNC WRITE, 368 bytes = 3.68 ms for the 7-data-byte hand-module frame; estimates, `docs/mechanical/HANDS.md` section 10). A uses the pins `config.h` already defines, so the V0.8 bus stays as the leg bus. The Dynamixel line carries only data; its power is the 12 V branches.

Protocol locks: STS lines use Feetech / Waveshare STS-style writes to goal position register 0x2A, 4096 counts / rev, center 2048. Dynamixel line: Protocol 2.0 for every servo (the MX-64AT is flashed to MX(2.0) firmware, Craig-approved; the XM540-W270-T and XM430-W350-T are Protocol 2.0 natively). Topology: a star from one passive TTL hub (ROBOTIS 3P Extension PCB), one spur per limb plus the controller; DATA and GND only through the hub, no VDD between spurs (Craig-approved 2026-12-09; `docs/overview/SYSTEMS_SPEC.md` section 10). Baud rate on the Dynamixel line: **1,000,000 bps** (Jade's call, `docs/DECISIONS.md`, for review), the same rate as the STS buses; it is value 3 in the X-series Baud Rate (8) table (ROBOTIS e-Manual), and the same index must be confirmed for the MX(2.0) firmware at gate 4. The Dynamixel data line is 5 V logic (ROBOTIS e-Manual X-series specification: "TTL Multidrop Bus (5V Logic)").

## Head eyes

The earlier version of this file listed ESP32-CAM eye modules, an NVIDIA Orin host and a head STM32 node (CAN IDs 0x020 and 0x022). None of them is in `docs/overview/SYSTEMS_SPEC.md`, so they are removed here. The current spec has:

- **Eyes:** two servo-driven hemispheres (2 × Feetech STS3032, 6 V, IDs 68–69) on the shared neck tilt (1 × STS3215, ID 71), with an LED behind a clear lens for the pupil glow (`docs/overview/SYSTEMS_SPEC.md` section 4). The eyes themselves have no camera; the vision camera is the separate module below.
- **Compute:** one ESP32-S3 motion controller with three UARTs, plus a Jetson Orin Nano class SBC for inference (`docs/overview/SYSTEMS_SPEC.md` section 6). There is no STM32 node in the spec, and no CAN bus on the servo side. **Optional BMS link (2026-12-09, DALY Smart Active Balance 200 A):** all three UARTs are on servos, so the BMS's CAN or RS485 port would go to the S3's TWAI controller through an external CAN transceiver on two free GPIOs from the list above (pins TBD, not assigned, nothing in the firmware), or the SBC reads the BMS over Bluetooth or USB-UART and forwards it. Read-only; it is never in the E-stop path.
- **Camera or vision input:** Arducam IMX219 B0191 (SparkFun SEN-28170, MIPI CSI-2, about 5 g) on the SBC's CSI port, mounted on the brow above the eyes; Jade's call for Craig's review (`docs/DECISIONS.md`). No S3 GPIO is used. The head is not drawn, so the fit is TBD; the module's 15-pin ribbon does not fit the dev kit's 22-pin connector and needs the Arducam CB014 cable (price TBD, `docs/parts/BOM.md` section 4); its power draw is TBD.
- **SBC link (Craig-approved 2026-12-09):** the SBC (dev kit at M, L, HD; bare module and compact carrier at S) talks to the S3 over its native USB (GPIO 19 and 20), shared with the console (all three UARTs are on servos). The firmware change is TBD, not made. The SBC's VBUS must not back-feed the 5 V logic rail: data-and-ground-only cable or a VBUS isolation diode (`docs/overview/SYSTEMS_SPEC.md` section 6).
