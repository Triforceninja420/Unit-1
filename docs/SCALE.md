# SCALE.md — which machine this repo is

Locked 2026-09-20. Updated 2026-12-09 for articulated extremities; same day: toe drive set, extremity servo class set, servo rail reconciled, arm proposal and bare-frame mass estimate added.

This tree builds **one** robot. Firmware, CAD numbers, and the README table must agree.

## Active product (firmware + `cad/`)

| Item | Value |
| :--- | :--- |
| Class | 1/3–1/4 scale articulated endoskeleton |
| Height | 450–600 mm |
| Bare mass | 1.2–1.8 kg skeleton, no skin (locked, unchanged). Estimate with extremities + proposed arms: 2.85–3.19 kg, no battery. Proposed new limit 3.5 kg: **PROPOSED — needs Craig sign-off** (see Mass) |
| Leg links | L1 = L2 = 110 mm (`EndoskeletonConfig`) |
| Stance IK target | x = −15 mm, y = −200 mm |
| DoF this loop | 52 frame DoF = 12 legs + 10 toes + 30 fingers (locked). Proposed arms add 14 → 66; head yaw makes 67. Arithmetic below |
| Extremities | 5 articulated toes per foot (big toe + 4); thumb + 4 fingers per hand. Fingers MCP/PIP/DIP, thumb CMC/MCP/IP. One actuator per joint. Toes and fingers tendon-driven; extremity servo Feetech STS3032 |
| Servo rails | Legs/arms (STS3215): regulated 6.0–7.4 V. Extremities (STS3032): separate regulated 6.0 V. Both fused, both cut by the hardware E-stop enable |
| Walk claim | None. Open-loop stand + PD trim only |
| Skin | Later add-on, not V1. Removable elastomer skin. Not a walk or stand claim |
| Aesthetic | Bare exposed-frame endoskeleton (T-800-style brief). Style reference only: original geometry, no film-accurate replica, no official marks (`LOCKS.md` frozen item 6) |

If you change L1/L2, change the stance target and this table in the same commit.

All toe and finger joints must demonstrate full range of motion on the bare frame with no binding or collisions.

## Extremity lock (2026-12-09)

### Toes — 5 per foot

- Big toe + 4 lesser toes. Each toe has its own pivot (one flexion/extension pivot per toe at the toe base) and its own actuator.
- **Drive: option B, tendon drive (decided 2026-12-09; Craig asked for the toe drive to be set and the reasoning recorded).** One servo per toe sits on the shin. A closed tendon loop (plantar flexor + dorsal extensor line on one spool) crosses the ankle and anchors in the toe segment (`cad/toe_joint.scad`).
- Why B over A:
  - **Foot width.** A puts five servos side by side in the forefoot: 5 × (12.1 mm body + 2 × 1.5–3 mm walls) ≈ 70–77 mm (estimate). B needs only toe segments, clevis arms and clearances: 10 + 4 × 6 + 6 × 1.5 + 10 × 0.5 = 48 mm (`forefoot_w` in `cad/toe_joint.scad`). For reference, a human foot breadth is 0.055 H (Drillis & Contini 1966, Winter Fig. 4.1); at H ≈ 449 mm (from the 110 mm thigh at 0.245 H) that is ≈ 25 mm, so both options are wider than human proportion and B is closer.
  - **Mass and inertia.** A puts 5 × 20 g = 100 g per foot (STS3032) at the end of the leg, the worst place for swing inertia and ankle torque. B keeps that 100 g on the shin, nearer the knee.
  - **Wiring.** A runs a servo bus lead across the ankle into the foot. B runs no servo wire into the foot; only tendons cross the ankle.
  - **Clearance rule.** A's servo bodies must clear each other and the forefoot plate. B's tendons must not pinch or bind across ankle pitch and roll. That is the open risk for B.
- **Flag (B):** ankle pitch and roll change tendon path length, which moves the toes unless it is managed (route the tendons near the ankle axes or compensate in firmware). Check this in the Phase 3 sim. A return spring is not needed: each toe has an antagonist line.
- Rejected option A (direct micro servo per toe) stays on file as the fallback if tendon slack cannot be managed.
- The bare-frame clearance requirement below applies.

### Fingers — thumb + 4 per hand

- Fingers 2–5: MCP, PIP, DIP flexion joints, each individually actuated.
- Thumb: CMC, MCP, IP, each individually actuated.
- Actuation: tendon drive from forearm-mounted servos, one servo per joint. A servo inside the phalanx does not fit at this scale: the smallest cited serial servo body is 23.2 × 12.1 × 25.25 mm (SCS0009 datasheet), larger than a finger segment of a 450–600 mm figure.
- **Flags (joint naming / DoF scope):**
  - Human thumb CMC has two axes (flexion/extension and abduction/adduction). V1 counts **one** actuated CMC axis. A second CMC axis would add 1 DoF per hand.
  - Finger MCP abduction (side spread) is not actuated in V1. Adding it would add 4 DoF per hand.
  - Human DIP is mechanically coupled to PIP. This lock keeps DIP individually actuated as specified, which costs one servo per finger over a coupled design.
  - **Forearm packaging (new flag).** 15 STS3032 per hand (23.2 × 12.1 × 28.5 mm each) need roughly a 70 × 110 × 40 mm forearm (estimate: 5 across × 3 rows, plus spools). A human-proportioned forearm at this scale is 0.146 H ≈ 66 mm long (Drillis & Contini 1966, Winter Fig. 4.1). Options for Craig: (a) accept an oversized forearm, (b) put some hand servos in the upper arm or torso with sheathed tendons across the elbow, (c) couple DIP to PIP (−4 servos per hand).

### DoF arithmetic

| Group | Per side | Arithmetic | DoF |
| :--- | :--- | :--- | :--- |
| Legs (existing IDs 1–12) | 6 | 6 × 2 legs | 12 |
| Toes | 5 | 5 toes × 1 pivot × 2 feet | 10 |
| Fingers 2–5 | 12 | 4 fingers × 3 joints (MCP, PIP, DIP) × 2 hands | 24 |
| Thumb | 3 | 1 thumb × 3 joints (CMC, MCP, IP) × 2 hands | 6 |
| **Frame total (V0.8 frame)** | | 12 + 10 + 24 + 6 | **52** |
| Head yaw (V1.1, `DESIGN.md`) | | +1 | 53 |
| Arms (**proposal**, see below) | 7 | (3 shoulder + 1 elbow + 1 forearm roll + 2 wrist) × 2 arms | +14 |
| **Frame + proposed arms** | | 52 + 14 | **66** |
| **Frame + proposed arms + head yaw** | | 52 + 14 + 1 | **67** |

- Before this lock: 12 counted DoF (lower-body base IDs), with toes and fingers named but not counted.
- Arms are a **proposal**: no lock covers arm DoF (`MIN_PARTS.md` lists 2 optional shoulder servos only). The 52 locked count is unchanged until Craig signs off. Torso DoF: none proposed.

### Servo budget (estimates; datasheet figures cited)

One actuator per DoF: 52 frame servos (53 with head yaw; 67 with the proposed arms). The 40 extremity servos are micro serial-bus servos. Exact brand is not locked (`LOCKS.md`); two real, commonly sold classes were compared:

| Class | Size (mm) | Mass | Stall torque | Rated torque / current | Stall current | Voltage | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Feetech SCS0009 (SCS family) | 23.2 × 12.1 × 25.25 | 13.2 g | 2.3 kg·cm @ 6 V | 0.75 kg·cm / 400 mA @ 6 V | 1.0 A @ 6 V | 4–7.4 V | [SCS0009 spec](https://www.feetechrc.com/Data/feetechrc/upload/file/20220915/6379883463905538176347522.pdf) |
| Feetech STS3032 (STS family) | 23.2 × 12.1 × 28.5 body | 20 g | 4.5 kg·cm @ 6 V | 1.5 kg·cm / 400 mA @ 6 V | 1.2 A @ 6 V | 4.8–6 V (product page) | [STS3032 spec](https://www.feetech.cn/Data/feetechrc/upload/file/20200611/6372749220559698399729459.pdf), [product page](https://www.feetech.cn/en/6v-45kg-magnetic-code-360-degree-serial-bus-steering-gear) |

- **Selected: Feetech STS3032** (decided 2026-12-09). It is the same STS family the firmware already writes (`STS_REG_GOAL_POSITION = 0x2A`), so no SCS register work is needed, and it has twice the SCS0009 rated torque for tendon drive. Cost: +6.8 g per servo, +272 g over 40 servos. SCS0009 stays on file as the lighter alternative; it would need its register map checked and SCS support written first.
- **Flag:** STS3032 voltage differs between sources: product page 4.8–6 V, spec sheet input 4–7.4 V. Design for 6.0 V.
- Servo mass for 40 extremity servos: 40 × 20 g = 800 g (STS3032, selected); 40 × 13.2 g = 528 g (SCS0009).
- That alone is 44 % of the 1.8 kg upper bare-mass bound. Full estimate in the Mass section below.
- Tendon force check (estimate): STS3032 rated 1.5 kg·cm on a 5 mm radius tendon spool gives about 3 kgf tendon tension (1.5 / 0.5). On the 2.1–3.6 mm channel offsets in the Phase 2 CAD (toes 2.1–2.7, fingers 2.4–3.0, thumb 3.0–3.6) that is ≈ 0.6–1.1 kg·cm at the joint, enough to move unloaded toes and fingers. Grip force and toe push-off are not V1 claims.

### Arms at active scale (PROPOSAL — needs Craig sign-off)

Per arm, 7 DoF:

| Joint | Axes | DoF | Servo class | Human ROM reference (AAOS) |
| :--- | :--- | :--- | :--- | :--- |
| Shoulder | pitch (flexion/extension), roll (abduction), yaw (internal/external rotation) | 3 | STS3215 | flexion 180°, extension 60°, abduction 180°, internal rotation 70°, external rotation 90° |
| Elbow | flexion | 1 | STS3215 | flexion 150° |
| Forearm roll | pronation/supination | 1 | STS3032 | pronation 80°, supination 80° |
| Wrist | flexion/extension, radial/ulnar deviation | 2 | STS3032 | flexion 80°, extension 70°, radial deviation 20°, ulnar deviation 30° |

- ROM source: AAOS, *Joint Motion: Method of Measuring and Recording* (1965), as tabulated at [goniometer.io](https://goniometer.io/rom-chart.pdf). The frame does not have to reach full human ROM; arm ROM limits get set as CAD parameters when arm CAD exists.
- Forearm roll is included: without it the wrist cannot turn the palm over.
- Servo classes are the two already on the frame (STS3215 legs, STS3032 extremities). The arms add no third actuator class (`LOCKS.md` gate 6).
- **STS3215** ([Feetech spec](https://www.feetechrc.com/Data/feetechrc/upload/file/20260622/6391772523943436695270694.pdf)): 45.2 × 24.7 × 35 mm, 55 g, 6–7.4 V operating; stall 16.5 kg·cm / 2 A @ 6 V and 19.5 kg·cm / 2.5 A @ 7.4 V; rated 4 kg·cm / 500 mA @ 6 V and 5 kg·cm / 650 mA @ 7.4 V.
- Static torque check (estimate). Assumes 110 mm upper arm and forearm (same section as the femur; human proportion would be 0.186 H ≈ 84 mm and 0.146 H ≈ 66 mm), 15 hand servos in the forearm, resin structure at 1.20 g/cm³, palm 20 g (guess). Arm ≈ 566 g: upper arm 104 g, forearm 369 g, wrist servos 40 g, hand 53 g.
  - Elbow, forearm horizontal: ≈ 3.3 kg·cm. Below STS3215 rated (5 kg·cm @ 7.4 V).
  - Shoulder pitch/roll, whole arm horizontal: ≈ 8.9 kg·cm. **Above rated (5 kg·cm), below stall (19.5 kg·cm @ 7.4 V).** **Flag:** holding the arm out straight for long will overheat the shoulder. Options: limit sustained poses to arm-down, move hand servos out of the forearm, or a higher-torque shoulder servo (e.g. Feetech STS3250, 50 kg·cm stall @ 12 V per [Feetech](https://www.feetech.cn/en/sts_ttl_series%20servo.html)), which is 12 V class and would need its own rail and a gate 6 bring-up.

### Channel and wiring budget (estimates)

- **Serial bus (default).** Feetech serial servos take IDs 0–253 (datasheets above). Legs already use IDs 1–12. Proposed allocation (not locked): left toes 13–17, right toes 18–22, left hand 23–37, right hand 38–52, head yaw 53, left arm 54–60, right arm 61–67 (per arm: shoulder pitch, roll, yaw, elbow, forearm roll, wrist flex, wrist deviation).
- **Bus time at 100 Hz (estimate).** A Feetech-style SYNC WRITE of position + time + speed (6 data bytes) is about 8 + 7N bytes at 10 bits per byte, 1 Mbps. N = 53: 379 bytes = 3.8 ms. N = 67 (with proposed arms): 8 + 7 × 67 = 477 bytes = 4.8 ms, 48 % of the 10 ms loop (`LOOP_PERIOD_MS = 10`) with no read-back.
- **Recommendation:** split into two bus branches. Branch 1, legs + toes, 22 IDs: 162 bytes = 1.6 ms. Branch 2, arms + hands + head, 45 IDs: 323 bytes = 3.2 ms. Both fit with room for reads. The ESP32-S3 has three UART controllers ([ESP32-S3 datasheet §4.2.1.1](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf)). **Flag:** `config.h` defines one bus today; a second branch needs new pins and firmware.
- **PWM alternative.** With analog PWM micro servos (e.g. TowerPro SG90 class, 22.2 × 11.8 × 31 mm, 1.8 kgf·cm stall, [SG90 datasheet](https://www.picuino.com/_static/document/SG90Servo.pdf)), the 40 extremity channels need 3 × 16-channel PCA9685 boards (48 channels; [NXP PCA9685 datasheet](https://www.nxp.com/docs/en/data-sheet/PCA9685.pdf)). PWM servos give no position, load or temperature feedback.
- **Wiring.** Serial servos daisy-chain on one 3-wire lead (GND, V+, signal; 5264-3P per datasheets). Per hand, 15 servos sit in the forearm; tendons, not wires, cross the wrist. Toes (option B, selected): 5 servos per shin; tendons, not wires, cross the ankle. The bus lead runs hip → knee → shin servos only. The neutral-axis tunnel in each toe and finger segment is for optional pad-sensor wiring.

### Servo rails (reconciled 2026-12-09)

- **Main rail (legs + arms, STS3215): regulated 6.0–7.4 V.** The STS3215 spec gives 6–7.4 V operating (4–7.4 V input) ([Feetech spec](https://www.feetechrc.com/Data/feetechrc/upload/file/20260622/6391772523943436695270694.pdf)). The firmware sets no voltage (`config.h` has none). The old `README.md` / `pinout.md` 7.4–12 V was wrong: 12 V is above the STS3215 maximum. The old `DESIGN.md` 6–8.4 V was also over: 8.4 V is a fully charged 2S LiPo, above 7.4 V. A 2S pack therefore feeds the main rail through a regulator (or a 7.4 V-capped BEC), not directly.
- **Extremity rail (toes, hands, forearm roll, wrists, head, STS3032): separate regulated 6.0 V** (unchanged). STS3032 voltage differs between sources (4.8–6 V product page, 4–7.4 V spec), so 6.0 V suits both.
- Both rails fused and both cut by the hardware E-stop enable.
- **Flag:** `FRAME.md` (archived 160 cm coupon) has a locked "Bus | 6–8.4 V servo rail and/or 12 V" row. Not changed here; it is coupon text, not the active build.
- **Flag (unverified):** a 12 V STS3215 variant may be sold. Not verified, not assumed. A 12 V rail would only make sense with a 12 V servo class.

### Power impact (estimates from datasheet currents; upper-bound sums, not a duty cycle)

| Case | Main rail 7.4 V: 20 × STS3215 (12 legs + 8 proposed arm) | Extremity rail 6.0 V: 47 × STS3032 (40 extremity + 6 proposed arm + head) |
| :--- | :--- | :--- |
| All idle (6 mA each) | 0.12 A | 0.28 A |
| All moving, no load (150 mA each) | 3.0 A | 7.05 A |
| All at rated torque (650 mA / 400 mA each) | 13 A | 18.8 A |
| All stalled (2.5 A / 1.2 A each) | 50 A | 56.4 A |

- Without the proposed arms the main rail is 12 × STS3215 (stall 30 A) and the extremity rail 41 × STS3032 including head yaw (stall 49.2 A).
- Real draw depends on how many joints move at once; measure it.
- **Gate:** `LOCKS.md` gate 6 says one new actuator class at a time until fuse / stall A is on the card. Bring up the STS3032 class after the STS3215 leg class has its fuse and stall current recorded. Fuse ratings are TBD on the measurement card.

### Mass (ESTIMATE — not measured)

Bare frame, no skin, no battery. All figures are estimates; the measurement card number replaces them.

| Item | Basis | Mass |
| :--- | :--- | :--- |
| Servos, STS3215 × 20 (12 legs + 8 arms) | 55 g each (Feetech spec) | 1,100 g |
| Servos, STS3032 × 47 (10 toes + 30 fingers + 6 arms + 1 head) | 20 g each (Feetech spec) | 940 g |
| Femur × 2 | 40.60 cm³ each, from `cad/femur_knee.scad` STL (STS3215 pocket), × 1.20 g/cm³ | 97 g |
| Tibia × 2, upper arm × 2, forearm × 2 | assumed equal to the femur (no CAD yet) | 292 g |
| Toes, 2 feet | 3.13 cm³ per foot, from `cad/toe_joint.scad` STL, × 1.20 g/cm³ | 8 g |
| Fingers + thumbs, 2 hands | 27.56 cm³ per hand, from `cad/finger_joint.scad` STL, × 1.20 g/cm³ | 66 g |
| Undrawn structure: pelvis, torso, shoulder and hip brackets, feet, palms | guess: 4–8 femur equivalents | 195–390 g |
| Pins, fasteners, tendons, spools | guess | 50–100 g |
| Electronics: ESP32-S3 board, IMU, two regulators, fuses, E-stop, bus wiring | guess | 100–200 g |
| **Total** | | **≈ 2.85–3.19 kg** |

- Resin density 1.20 g/cm³: Formlabs Tough 2000 (V1), post-cured ([Formlabs, Density of selected SLA resins](https://formlabs.com/support/Density-of-selected-Formlabs-SLA-resins/)). The V2 TDS gives 1.09 g/mL, which takes about 40 g off the printed parts.
- Servos alone are 2.04 kg, above the 1.8 kg lock before any structure. Without the proposed arms: 12 × 55 + 41 × 20 = 1.48 kg of servos, and the total estimate falls by ≈ 0.76 kg (8 × 55 + 6 × 20 = 560 g of arm servos + 195 g of upper-arm and forearm structure) to ≈ 2.09–2.44 kg.
- Battery not included (pack TBD).
- **Locked 1.2–1.8 kg: unchanged.**
- **Proposed revised bare-frame limit: 3.5 kg, no skin, no battery. PROPOSED — needs Craig sign-off.** That is the high estimate plus about 10 %.
- **Flag (knee torque, rough estimate):** at the stance target (x = −15, y = −200 mm), the knee sits ≈ 45 mm off the hip–ankle line. With ≈ 319 g per leg below the knee, the 2.85–3.19 kg estimate puts ≈ 5.0–5.8 kg·cm on each knee in double support and ≈ 10.0–11.6 kg·cm in single support (mass above the knees × 45.2 mm). That is at or above the STS3215 rated 5 kg·cm @ 7.4 V and below its 19.5 kg·cm stall. At 1.8 kg the double-support figure is ≈ 2.6 kg·cm. The stand pose and leg servo class need re-checking against the new mass in the Phase 3 sim.

### Bare-frame clearance requirement (locked)

- Every joint (legs, toes, fingers, thumb) must reach its full range of motion on the **bare frame with zero skin**.
- No binding, no segment-to-segment clash, no tendon or wire pinch, anywhere in the sweep.
- Minimum gap between adjacent parts through the sweep: 0.5 mm, the minimum clearance Formlabs recommends between printed parts ([Formlabs Form 3 design specifications](https://formlabs.com/eu/support/Design-specifications-for-3D-models-form-3/)).
- Per-joint range-of-motion limits are named CAD parameters (Phase 2: `cad/toe_joint.scad`, `cad/finger_joint.scad`), with cited human values or marked TBD.
- The skin is designed around a frame that already passes this; the skin never fixes a frame clash.

## Archived envelope (docs only)

`FRAME.md` still describes a 160–168 cm, 8–14 kg protocol-droid coupon.
That is **not** what `firmware/` compiles.
Do not mix those mass/height numbers into `config.h`.

## Not this repo

DittoBot 25 mm voxel latch lives in `Triforceninja420/DittoBot`.
Do not paste EPM / 40 N coupon numbers here.
