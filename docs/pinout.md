# pinout.md — Unit-1 hardware pin mapping and power specs

Board default in `platformio.ini`: **ESP32-S3-DevKitC-1**.
Classic ESP32 DevKit pin numbers are the alt column only.

## Power

- **Two servo rails (Craig-decided, t319u), both downstream of the hardware kill switch on the battery main feed (cuts all power, independent of firmware and all three controller lines; `docs/SYSTEMS_SPEC.md` section 8), common ground:** V_SERVO6 +6.0 V regulated (STS3032 extremities and head; STS3215 elbows, spec 6–7.4 V) and V_SERVO12 12 V class, worst case ≤ 12.0 V (DYNAMIXEL MX-64 and XL430 on hips, shoulders, knees; ST-3215-C018 ankles). Each rail has an inline fuse + TVS; sizes are in `docs/SYSTEMS_SPEC.md`. The Dynamixel TTL data line is a third controller line (data only). See `docs/SCALE.md`.
- **V_LOGIC (+3.3 V DC):** MCU, IMU, transceiver logic. Separate buck, >= 1 A.
- **Common ground.** Star at the pack negative.
- **SERVO_ENABLE:** firmware-driven enable. Boot default is **disabled**.

## MCU pins (S3 DevKitC-1 lock)

| Function | S3 GPIO | Classic ESP32 alt | Dir | Notes |
| :--- | :--- | :--- | :--- | :--- |
| SERVO_BUS_TX | 17 | 17 | Out | 1 Mbps UART |
| SERVO_BUS_RX | 16 | 16 | In | Wired for later ack. V0.8 does not read |
| SERVO_BUS_DIR | 18 | 4 | Out | Optional half-duplex DIR. HIGH = TX |
| I2C_SDA | 8 | 21 | I/O | IMU. 4.7 k to 3.3 V |
| I2C_SCL | 9 | 22 | Out | IMU. 4.7 k to 3.3 V |
| SERVO_ENABLE | 5 | 5 | Out | Default LOW (rail off) |
| STATUS_LED | 2 | 2 | Out | Heartbeat when loop is alive |

V0.8 firmware is TX-only on the servo bus. DIR is driven TX before each packet.

## Bus servo IDs (V0.8 coupon firmware)

This table is the V0.8 firmware map, which is locked (`docs/LOCKS.md`). The hip, knee and ankle classes in the current spec (MX-64AT knees and hip pitch/roll, XL430 hip yaw, ST-3215-C018 ankles; `docs/SYSTEMS_SPEC.md` section 10) are not on this STS-style map; their ID assignment is TBD (flagged in `docs/POLISH_NOTES.md`).

| ID | Axis |
| :--- | :--- |
| 1 | Left hip yaw |
| 2 | Left hip roll |
| 3 | Left hip pitch |
| 4 | Left knee |
| 5 | Left ankle pitch |
| 6 | Left ankle roll |
| 7 | Right hip yaw |
| 8 | Right hip roll |
| 9 | Right hip pitch |
| 10 | Right knee |
| 11 | Right ankle pitch |
| 12 | Right ankle roll |

Protocol lock: Feetech / Waveshare STS-style write to goal position register 0x2A, 4096 counts / rev, center 2048.

## Head eyes

The earlier version of this file listed ESP32-CAM eye modules, an NVIDIA Orin host and a head STM32 node (CAN IDs 0x020 and 0x022). None of them is in `docs/SYSTEMS_SPEC.md`, so they are removed here. The current spec has:

- **Eyes:** two servo-driven hemispheres (2 × Feetech STS3032, 6 V, IDs 68–69) on the shared neck tilt (1 × STS3215, ID 71), with an LED behind a clear lens for the pupil glow (`docs/SYSTEMS_SPEC.md` section 4). No camera is specified.
- **Compute:** one ESP32-S3 motion controller with three UARTs, plus a Jetson Orin Nano class SBC for inference (`docs/SYSTEMS_SPEC.md` section 6). There is no CAN bus and no STM32 node in the spec.
- **Camera or vision input:** TBD. Not selected; the SBC 5 V and the S3 GPIOs are not allocated to one.
