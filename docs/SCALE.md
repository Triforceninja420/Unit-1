# SCALE.md — which machine this repo is

Locked 2026-09-20. Updated 2026-12-09 for articulated extremities.

This tree builds **one** robot. Firmware, CAD numbers, and the README table must agree.

## Active product (firmware + `cad/`)

| Item | Value |
| :--- | :--- |
| Class | 1/3–1/4 scale articulated endoskeleton |
| Height | 450–600 mm |
| Bare mass | 1.2–1.8 kg skeleton, no skin |
| Leg links | L1 = L2 = 110 mm (`EndoskeletonConfig`) |
| Stance IK target | x = −15 mm, y = −200 mm |
| DoF this loop | 52 frame DoF = 12 legs + 10 toes + 30 fingers (V1.1 head yaw makes 53). Arithmetic below |
| Extremities | 5 articulated toes per foot (big toe + 4); thumb + 4 fingers per hand. Fingers MCP/PIP/DIP, thumb CMC/MCP/IP. One actuator per joint |
| Walk claim | None. Open-loop stand + PD trim only |
| Skin | Later add-on, not V1. Removable elastomer skin. Not a walk or stand claim |
| Aesthetic | Bare exposed-frame endoskeleton (T-800-style brief). Style reference only: original geometry, no film-accurate replica, no official marks (`LOCKS.md` frozen item 6) |

If you change L1/L2, change the stance target and this table in the same commit.

All toe and finger joints must demonstrate full range of motion on the bare frame with no binding or collisions.

## Extremity lock (2026-12-09)

### Toes — 5 per foot

- Big toe + 4 lesser toes. Each toe has its own pivot (one flexion/extension pivot per toe at the toe base) and its own actuator.
- Two drive options. **Flag: Craig picks one.**
  - **A. Direct micro servo per toe.** Servo sits in the forefoot behind its toe, output shaft on the toe pivot. Simple, no tendon routing. Cost: the foot gets wide. Five side-by-side micro servos at 12.1 mm body width (SCS0009 datasheet) plus walls put the forefoot near 70–77 mm wide (estimate: 5 × (12.1 + 2 × 1.5–3 mm walls)). That is wider than a human-proportioned foot at 450–600 mm height. The repo already favors wide feet for stance (`MIN_PARTS.md` item 9).
  - **B. Tendon drive.** Five servos in the shin pull tendons across the ankle to each toe. Proportional foot, cleaner for a later skin. Cost: tendon routing, a return spring or antagonist line per toe, and tendon slack management across ankle pitch/roll.
- Either way, the bare-frame clearance requirement below applies.

### Fingers — thumb + 4 per hand

- Fingers 2–5: MCP, PIP, DIP flexion joints, each individually actuated.
- Thumb: CMC, MCP, IP, each individually actuated.
- Actuation: tendon drive from forearm-mounted servos, one servo per joint. A servo inside the phalanx does not fit at this scale: the smallest cited serial servo body is 23.2 × 12.1 × 25.25 mm (SCS0009 datasheet), larger than a finger segment of a 450–600 mm figure.
- **Flags (joint naming / DoF scope):**
  - Human thumb CMC has two axes (flexion/extension and abduction/adduction). V1 counts **one** actuated CMC axis. A second CMC axis would add 1 DoF per hand.
  - Finger MCP abduction (side spread) is not actuated in V1. Adding it would add 4 DoF per hand.
  - Human DIP is mechanically coupled to PIP. This lock keeps DIP individually actuated as specified, which costs one servo per finger over a coupled design.

### DoF arithmetic

| Group | Per side | Arithmetic | DoF |
| :--- | :--- | :--- | :--- |
| Legs (existing IDs 1–12) | 6 | 6 × 2 legs | 12 |
| Toes | 5 | 5 toes × 1 pivot × 2 feet | 10 |
| Fingers 2–5 | 12 | 4 fingers × 3 joints (MCP, PIP, DIP) × 2 hands | 24 |
| Thumb | 3 | 1 thumb × 3 joints (CMC, MCP, IP) × 2 hands | 6 |
| **Frame total (V0.8 frame)** | | 12 + 10 + 24 + 6 | **52** |
| Head yaw (V1.1, `DESIGN.md`) | | +1 | 53 |

- Before this lock: 12 counted DoF (lower-body base IDs), with toes and fingers named but not counted.
- Not counted (not defined at active scale): shoulders, elbows, wrists, torso. **Flag.** `MIN_PARTS.md` lists 2 optional shoulder servos; they are outside this count until Craig sets the arm DoF.

### Servo budget (estimates; datasheet figures cited)

One actuator per DoF: 52 frame servos (53 with head yaw). The 40 new extremity servos are micro serial-bus servos. Exact model is not locked (`LOCKS.md`); two real, commonly sold classes:

| Class | Size (mm) | Mass | Stall torque | Rated torque / current | Stall current | Voltage | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Feetech SCS0009 (SCS family) | 23.2 × 12.1 × 25.25 | 13.2 g | 2.3 kg·cm @ 6 V | 0.75 kg·cm / 400 mA @ 6 V | 1.0 A @ 6 V | 4–7.4 V | [SCS0009 spec](https://www.feetechrc.com/Data/feetechrc/upload/file/20220915/6379883463905538176347522.pdf) |
| Feetech STS3032 (STS family) | 23.2 × 12.1 × 28.5 body | 20 g | 4.5 kg·cm @ 6 V | 1.5 kg·cm / 400 mA @ 6 V | 1.2 A @ 6 V | 4.8–6 V (product page) | [STS3032 spec](https://www.feetech.cn/Data/feetechrc/upload/file/20200611/6372749220559698399729459.pdf), [product page](https://www.feetech.cn/en/6v-45kg-magnetic-code-360-degree-serial-bus-steering-gear) |

- **Flag:** STS3032 is the same STS family the firmware already writes (`STS_REG_GOAL_POSITION = 0x2A`). SCS0009 is lighter but SCS family; check its register map against its datasheet before putting it on the STS bus. Firmware support for SCS is not written.
- **Flag:** STS3032 voltage differs between sources: product page 4.8–6 V, spec sheet input 4–7.4 V. Design for 6.0 V.
- Servo mass for 40 extremity servos (estimate): 40 × 13.2 g = 528 g (SCS0009) or 40 × 20 g = 800 g (STS3032).
- **Flag:** that alone is 29–44 % of the 1.8 kg upper bare-mass bound before leg servos, frame and electronics. The locked 1.2–1.8 kg bare mass is **not** changed here; expect the bare frame to exceed it and record the real number on the measurement card.
- Tendon force check (estimate): SCS0009 rated 0.75 kg·cm on a 5 mm radius tendon spool gives about 1.5 kgf tendon tension (0.75 / 0.5). STS3032 rated 1.5 kg·cm gives about 3 kgf. Enough to move unloaded fingers; grip force is not a V1 claim.

### Channel and wiring budget (estimates)

- **Serial bus (default).** Feetech serial servos take IDs 0–253 (datasheets above). Legs already use IDs 1–12. Proposed allocation (not locked): left toes 13–17, right toes 18–22, left hand 23–37, right hand 38–52, head yaw 53.
- **Bus time at 100 Hz (estimate).** A Feetech-style SYNC WRITE of position + time + speed (6 data bytes) is about 8 + 7N bytes. N = 53 gives 379 bytes = 3.8 ms at 1 Mbps (10 bits per byte), 38 % of the 10 ms loop (`LOOP_PERIOD_MS = 10`) with no read-back. Fits, with little room for feedback reads.
- **Recommendation:** split into two bus branches (legs + toes = 22 IDs; hands + head = 31 IDs). The ESP32-S3 has three UART controllers ([ESP32-S3 datasheet §4.2.1.1](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf)). **Flag:** `config.h` defines one bus today; a second branch needs new pins and firmware.
- **PWM alternative.** With analog PWM micro servos (e.g. TowerPro SG90 class, 22.2 × 11.8 × 31 mm, 1.8 kgf·cm stall, [SG90 datasheet](https://www.picuino.com/_static/document/SG90Servo.pdf)), the 40 extremity channels need 3 × 16-channel PCA9685 boards (48 channels; [NXP PCA9685 datasheet](https://www.nxp.com/docs/en/data-sheet/PCA9685.pdf)). PWM servos give no position, load or temperature feedback.
- **Wiring.** Serial servos daisy-chain on one 3-wire lead (GND, V+, signal; 5264-3P per datasheets). Per hand, 15 servos sit in the forearm; tendons, not wires, cross the wrist. Toes option A: one 3-wire lead crosses the ankle into the foot. Toes option B: tendons cross the ankle, servos stay in the shin.

### Power impact (estimates from datasheet currents)

| Case (40 extremity servos @ 6 V) | SCS0009 | STS3032 |
| :--- | :--- | :--- |
| All idle (6 mA each) | 0.24 A | 0.24 A |
| All moving, no load (150 mA each) | 6.0 A | 6.0 A |
| All at rated torque (400 mA each) | 16 A | 16 A |
| All stalled (theoretical bound) | 40 A | 48 A |

- These are upper-bound sums, not a duty cycle. Real draw depends on how many joints move at once; measure it.
- **Rail:** the existing servo rail (6–8.4 V in `DESIGN.md`, 7.4–12 V in `README.md`) exceeds both micro servos' maximum. The extremities need their own regulated 6.0 V rail, fused, switched by the same hardware E-stop enable. **Flag:** `README.md` and `DESIGN.md` already disagree on the main rail range; not resolved here.
- **Gate:** `LOCKS.md` gate 6 says one new actuator class at a time until fuse / stall A is on the card. The micro extremity servo is a new class: bring it up after the leg class has its fuse and stall current recorded. Fuse ratings are TBD on the measurement card.

### Bare-frame clearance requirement (locked)

- Every joint (legs, toes, fingers, thumb) must reach its full range of motion on the **bare frame with zero skin**.
- No binding, no segment-to-segment clash, no tendon or wire pinch, anywhere in the sweep.
- Minimum gap between adjacent parts through the sweep: 0.5 mm, the minimum clearance Formlabs recommends between printed parts ([Formlabs Form 3 design specifications](https://formlabs.com/eu/support/Design-specifications-for-3D-models-form-3/)).
- Per-joint range-of-motion limits are TBD; they get set as CAD parameters in the next phase.
- The skin is designed around a frame that already passes this; the skin never fixes a frame clash.

## Archived envelope (docs only)

`FRAME.md` still describes a 160–168 cm, 8–14 kg protocol-droid coupon.
That is **not** what `firmware/` compiles.
Do not mix those mass/height numbers into `config.h`.

## Not this repo

DittoBot 25 mm voxel latch lives in `Triforceninja420/DittoBot`.
Do not paste EPM / 40 N coupon numbers here.
