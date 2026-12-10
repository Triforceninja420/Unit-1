# SCALE.md — which machine this repo is

Locked 2026-09-20. Updated 2026-12-09 for articulated extremities; same day: toe drive set, extremity servo class set, servo rail reconciled. Craig's decisions of 2026-12-09 (t310u) applied: mass limit 3.5 kg (raised to 15 kg by Craig, t320u, later the same day), 7 DoF per arm, 12 V shoulder servo, hand servos moved out of the forearm, stronger knee servo (pending sim).

This tree builds **one** robot. Firmware, CAD numbers, and the README table must agree.

## Active product (firmware + `cad/`)

| Item | Value |
| :--- | :--- |
| Class | 1/3–1/4 scale articulated endoskeleton |
| Height | 450–600 mm |
| Mass limit | **≤ 15 kg (about 33.1 lb)**. Craig, 2026-12-09, t320u (was 3.5 kg set earlier the same day, t310u; before that 1.2–1.8 kg). A cap, not an estimate. Frame and servos alone are estimated at 3.24–3.68 kg, which fits with 11.3–11.8 kg of headroom (see Mass). The brain board, PCM brick, battery, speakers, eyes, jaw, fan and dock magnets count toward the limit (`SYSTEMS_SPEC.md`) |
| Leg links | L1 = L2 = 110 mm (`EndoskeletonConfig`) |
| Stance IK target | x = −15 mm, y = −200 mm |
| DoF this loop | **66** frame DoF = 12 legs + 10 toes + 30 fingers + 14 arms (7 per arm, locked 2026-12-09); head yaw makes 67. Arithmetic below |
| Extremities | 5 articulated toes per foot (big toe + 4); thumb + 4 fingers per hand. Fingers MCP/PIP/DIP, thumb CMC/MCP/IP. One actuator per joint. Toes and fingers tendon-driven; extremity servo Feetech STS3032. Finger servos sit in a torso pack and drive through Bowden sheaths |
| Servo rails | Three, each fused, each cut by the hardware E-stop enable: 12.0 V (shoulders, knees: STS3250), 6.0–7.4 V (hips, ankles, elbows: STS3215), 6.0 V (extremities, forearm roll, wrists, head: STS3032) |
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
- Actuation: tendon drive, one servo per joint, servos in a torso pack (30 STS3032, 15 per hand), tendons in Bowden sheaths down the arm (see Arms). A servo inside the phalanx does not fit at this scale: the smallest cited serial servo body is 23.2 × 12.1 × 25.25 mm (SCS0009 datasheet), larger than a finger segment of a 450–600 mm figure.
- **Flags (joint naming / DoF scope):**
  - Human thumb CMC has two axes (flexion/extension and abduction/adduction). V1 counts **one** actuated CMC axis. A second CMC axis would add 1 DoF per hand.
  - Finger MCP abduction (side spread) is not actuated in V1. Adding it would add 4 DoF per hand.
  - Human DIP is mechanically coupled to PIP. This lock keeps DIP individually actuated as specified, which costs one servo per finger over a coupled design.
  - **Forearm packaging: resolved 2026-12-09 (Craig: move the servos up the arm).** The 15 hand servos per arm are out of the forearm and in a torso pack. See Arms.

### DoF arithmetic

| Group | Per side | Arithmetic | DoF |
| :--- | :--- | :--- | :--- |
| Legs (existing IDs 1–12) | 6 | 6 × 2 legs | 12 |
| Toes | 5 | 5 toes × 1 pivot × 2 feet | 10 |
| Fingers 2–5 | 12 | 4 fingers × 3 joints (MCP, PIP, DIP) × 2 hands | 24 |
| Thumb | 3 | 1 thumb × 3 joints (CMC, MCP, IP) × 2 hands | 6 |
| Subtotal: legs + extremities | | 12 + 10 + 24 + 6 | 52 |
| Head yaw (V1.1, `DESIGN.md`) | | 52 + 1, before arms | 53 |
| Arms (locked 2026-12-09) | 7 | (3 shoulder + 1 elbow + 1 forearm roll + 2 wrist) × 2 arms | +14 |
| **Frame total with arms** | | 52 + 14 | **66** |
| **Frame total with arms + head yaw** | | 52 + 14 + 1 | **67** |

- Before this lock: 12 counted DoF (lower-body base IDs), with toes and fingers named but not counted.
- Arms: 7 DoF per arm locked by Craig on 2026-12-09 (shoulder pitch, roll, yaw; elbow; forearm roll; two wrist axes). Torso DoF: none.

### Servo budget (estimates; datasheet figures cited)

One actuator per DoF: 66 frame servos (67 with head yaw). The 40 extremity servos are micro serial-bus servos. Exact brand is not locked (`LOCKS.md`); two real, commonly sold classes were compared:

| Class | Size (mm) | Mass | Stall torque | Rated torque / current | Stall current | Voltage | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Feetech SCS0009 (SCS family) | 23.2 × 12.1 × 25.25 | 13.2 g | 2.3 kg·cm @ 6 V | 0.75 kg·cm / 400 mA @ 6 V | 1.0 A @ 6 V | 4–7.4 V | [SCS0009 spec](https://www.feetechrc.com/Data/feetechrc/upload/file/20220915/6379883463905538176347522.pdf) |
| Feetech STS3032 (STS family) | 23.2 × 12.1 × 28.5 body | 20 g | 4.5 kg·cm @ 6 V | 1.5 kg·cm / 400 mA @ 6 V | 1.2 A @ 6 V | 4.8–6 V (product page) | [STS3032 spec](https://www.feetech.cn/Data/feetechrc/upload/file/20200611/6372749220559698399729459.pdf), [product page](https://www.feetech.cn/en/6v-45kg-magnetic-code-360-degree-serial-bus-steering-gear) |

- **Selected: Feetech STS3032** (decided 2026-12-09). It is the same STS family the firmware already writes (`STS_REG_GOAL_POSITION = 0x2A`), so no SCS register work is needed, and it has twice the SCS0009 rated torque for tendon drive. Cost: +6.8 g per servo, +272 g over 40 servos. SCS0009 stays on file as the lighter alternative; it would need its register map checked and SCS support written first.
- **Flag:** STS3032 voltage differs between sources: product page 4.8–6 V, spec sheet input 4–7.4 V. Design for 6.0 V.
- Servo mass for 40 extremity servos: 40 × 20 g = 800 g (STS3032, selected); 40 × 13.2 g = 528 g (SCS0009).
- 800 g is 5.3 % of the 15 kg mass limit (23 % of the earlier 3.5 kg). Full estimate in the Mass section below.
- Tendon force check (estimate): STS3032 rated 1.5 kg·cm on a 5 mm radius tendon spool gives about 3 kgf tendon tension (1.5 / 0.5). On the 2.1–3.6 mm channel offsets in the Phase 2 CAD (toes 2.7, fingers 2.4–3.0, thumb 3.0–3.6) that is ≈ 0.6–1.1 kg·cm at the joint before sheath friction (see Arms for the finger path), enough to move unloaded toes and fingers. Grip force and toe push-off are not V1 claims.

### Arms (locked 2026-12-09, 7 DoF per arm)

Craig decided on 2026-12-09 (t310u): 7 joints per arm, stronger 12 V shoulder servo, hand servos moved up the arm. Per arm:

| Joint | Axes | DoF | Servo | Rail | Human ROM reference (AAOS) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Shoulder | pitch (flexion/extension), roll (abduction), yaw (internal/external rotation) | 3 | Feetech STS3250 | 12 V | flexion 180°, extension 60°, abduction 180°, internal rotation 70°, external rotation 90° |
| Elbow | flexion | 1 | Feetech STS3215 | 6.0–7.4 V | flexion 150° |
| Forearm roll | pronation/supination | 1 | Feetech STS3032 | 6.0 V | pronation 80°, supination 80° |
| Wrist | flexion/extension, radial/ulnar deviation | 2 | Feetech STS3032 | 6.0 V | flexion 80°, extension 70°, radial deviation 20°, ulnar deviation 30° |

- ROM source: AAOS, *Joint Motion: Method of Measuring and Recording* (1965), as tabulated at [goniometer.io](https://goniometer.io/rom-chart.pdf). The frame does not have to reach full human ROM; arm ROM limits get set as CAD parameters when arm CAD exists.
- Forearm roll is included: without it the wrist cannot turn the palm over.
- Servo count per arm: 3 STS3250 + 1 STS3215 + 3 STS3032 = 7. The 30 hand servos (15 per hand) are separate and sit in the torso pack.

#### Shoulder servo: Feetech STS3250 (12 V), verified to exist

| Item | Value | Source |
| :--- | :--- | :--- |
| Model | STS3250 (ST-3250-C001), STS family, same protocol family the firmware writes | [Feetech spec A/0, 2024-01-16](https://www.feetech.cn/Data/feetechrc/upload/file/20260622/6391772424007467984928587.pdf), [Feetech wiki](https://ftservo.github.io/ftservo-wiki/en/products/models/st-3250-c001/main/) |
| Voltage | 12 V typical; spec rated input 6–12 V | spec 5-1, 5-7 |
| Rated torque / current | 16 kg·cm / 1.4 A @ 12 V | spec 5-8, 5-9 |
| Stall torque / current | 50 kg·cm / 4.2 A @ 12 V | spec 5-4, 5-5 |
| No-load / idle current | 280 mA / 24 mA | spec 5-3, 5-6 |
| Size, mass | 45.22 × 24.72 × 35 mm, 74.5 ± 1 g | wiki, [Feetech product list](https://www.feetech.cn/en/sts_ttl_series%20servo.html) |
| Interface | half-duplex TTL, ID 0–253, 38.4 kbps–1 Mbps, 4096 steps/rev | spec, wiki |

- **Flag (voltage):** the spec sheet gives 6–12 V; the Feetech wiki lists input 9–12.6 V. Design for a regulated 12.0 V, which is inside both.
- Same body as the STS3215 (45.2 × 24.7 × 35 mm; 0.02 mm difference), so the same pocket and horn pattern apply.
- A 12 V variant of the STS3215 also exists: ST-3215-C018, 12 V, rated 10 kg·cm / 900 mA, stall 30 kg·cm / 2.7 A, 55 g, plastic case ([spec](https://www.feetech.cn/Data/feetechrc/upload/file/20260622/6391772519923113075854851.pdf)). **Flag:** its spec sheet says 4–14 V input and the wiki says 9–12.6 V, and gear material differs between sources. It is not selected: at 10 kg·cm rated it leaves 1.9× on the shoulder and less than 1× on single-leg knees (below).
- **Why STS3250:** it is the lightest cited 12 V STS-family servo whose rated torque (16 kg·cm) holds the arm with margin, in the existing STS body. Margins are in the torque table below.

#### Hand servos: torso pack, not upper arm (decided by volume)

- Volume (estimate): one STS3032 is 23.2 × 12.1 × 28.5 mm = 8.0 cm³. 15 per hand = 120 cm³; 30 for both hands = 240 cm³ of servo body, about 480 cm³ with room for spools and tendon exits (assumed 50 % fill).
- **Upper arm:** the upper-arm section (femur-style, 110 × 31 × 22 mm) has 75 cm³ gross and already holds the elbow servo pocket. At 50 % fill it holds at most about 4 of the 15 servos. It cannot take the pack.
- **Torso:** at H ≈ 449 mm, shoulder-to-hip height is 0.288 H ≈ 129 mm and shoulder width 0.259 H ≈ 116 mm (Drillis & Contini 1966, Winter Fig. 4.1). With an assumed 70 mm depth that is ≈ 1,050 cm³ gross. The 480 cm³ pack takes ≈ 46 % of it (the 240 cm³ of servos alone is 23 %). The torso also has to hold the brain, regulators and fuses, so this is tight but it fits on volume.
- **Decision: one torso servo pack, 30 STS3032, shoulder level.** It also keeps 600 g of servo mass on the trunk instead of the arm.
- **Forearm now holds only** the forearm-roll servo and two wrist servos (3 × STS3032 = 24 cm³), plus a tendon conduit. It stays at the 110 mm built length (human proportion 0.146 H ≈ 66 mm; 3 servos of 28.5 mm do not fit in 66 mm). **Flag:** the forearm is about 1.7× human length.

#### Tendon routing: Bowden sheaths

- Each tendon line runs in its own PTFE sheath from the torso pack, down the upper arm, across the elbow and wrist, and ends in the palm. Count: 15 joints × 2 lines (flexor + extensor) = 30 lines and 30 sheaths per hand. Sheath ends are fixed at the pack and in the palm, so elbow and wrist motion bends the sheath and does not, to first order, change line length.
- **Sheath type: generic PTFE tube, 1 mm ID × 2 mm OD** (for example [Holocraft PTFE tube, 1 mm ID × 2 mm OD](https://holocraft.dev/parts/ptfe-tube-1mm-id-2mm-od)). Precedent for the same line count: a humanoid hand with 30 Bowden cables (15 antagonistic pairs) uses 0.75 mm nylon-coated stainless wire in 1 mm ID × 2 mm OD PTFE tubes, each wound with a close-fitting spring and held by cable guides at intervals ([arXiv 2512.24657](https://arxiv.org/html/2512.24657)). The line choice here is not sourced: generic 0.5–0.8 mm braided or coated line, fitting the 1.2 mm channels in `cad/finger_joint.scad`.
- Bundle size (estimate): 30 plain 2 mm sheaths = 94 mm², about a Ø13 mm bundle at 70 % packing. With the spring reinforcement in the arXiv design (3.2 mm OD) it is about Ø21 mm. The femur-style section is 31 × 22 mm with a 25.7 mm wide elbow-servo pocket, so there is no room for the bundle beside the pocket. **Flag:** route each bundle outside the bone on cable guides (bare-frame style), and keep 0.5 mm clearance through the sweep. The 7 mm neutral-axis tunnel does not carry it.
- **Friction (estimate, assumed μ):** the loss through a bent sheath is exp(−μθ). Total bend from shoulder, elbow and wrist is up to about 410° (7.2 rad). At an assumed μ of 0.05–0.1 (not sourced; measure it) delivery is 70 %–49 %. STS3032 rated 1.5 kg·cm on a 5 mm spool gives 3 kgf at the spool, so about 1.5–2.1 kgf at the finger, and about 0.4–0.8 kg·cm at the joints on 2.4–3.6 mm channel offsets. Enough for unloaded fingers; no grip claim.
- **Phase 3 sim risk (new flag): elbow/wrist tendon coupling.**
  - Sheath end stops can slide and sheaths can buckle under tension. Sheath length change with elbow and wrist angle becomes line motion at the finger.
  - The effect depends on the posture, so a finger can drift when the elbow or wrist moves.
  - Sim items: sheath path length versus elbow, wrist and shoulder angles; friction hysteresis; compression lost motion; bend radius never below the sheath minimum (not sourced; set from the sheath in use).

#### Torque margins (estimates; margin = servo rated torque ÷ static torque)

Assumptions: 110 mm upper arm and forearm (same section as the femur), resin 1.20 g/cm³, palm 20 g (guess; the drawn palm is 23 g and the hand 56 g against the 53 g assumed, a change under 1 % of shoulder torque, not recomputed), arm held horizontal. Arm ≈ 322 g: upper arm with elbow servo 104 g, forearm structure + roll servo 69 g, wrist servos 40 g, hand 53 g, sheaths 51 g (30 × 0.33 m × 5.2 g/m; PTFE 2.2 g/cm³, a general value), lines 5 g. Shoulder roll and yaw servos (2 × 74.5 g) are carried by the pitch servo at an assumed 3 cm.

| Joint | Static torque | Servo | Rated | Margin |
| :--- | :--- | :--- | :--- | :--- |
| Shoulder pitch, arm horizontal | 4.7 + 0.45 carried = 5.2 kg·cm | STS3250 @ 12 V | 16 kg·cm | **3.1×** |
| Shoulder yaw, elbow bent 90°, forearm horizontal | 1.8 kg·cm | STS3250 | 16 kg·cm | 9× |
| Elbow, forearm horizontal | 1.8 kg·cm | STS3215 @ 7.4 V (6 V) | 5 (4) kg·cm | 2.8× (2.3×) |

- The previous estimate was 8.9 kg·cm with 15 servos per hand in the forearm. With them in the torso the same pose is 5.2 kg·cm. At that figure an STS3215 at 7.4 V (rated 5 kg·cm) has 0.97×, so the 12 V shoulder is still needed. On the earlier 8.9 kg·cm, STS3250 would have had 1.8×.
- Peak and dynamic loads (arm swing, carried payload) are not included. No payload claim.
- Option for mass: shoulder yaw could use the 12 V STS3215 variant (C018, rated 10 kg·cm, 55 g) and save 19.5 g per servo, 39 g total, at 5.7× margin on yaw. Not applied; Craig to decide.

### Channel and wiring budget (estimates)

- **Serial bus (default).** Feetech serial servos take IDs 0–253 (datasheets above). Legs already use IDs 1–12. Allocation (IDs are by joint, not by where the servo sits; firmware not written): left toes 13–17, right toes 18–22, left hand 23–37, right hand 38–52, head yaw 53, left arm 54–60, right arm 61–67 (per arm in order: shoulder pitch, roll, yaw, elbow, forearm roll, wrist flex, wrist deviation). 12 V servos (shoulders, knees) share the bus signal with the others; only V+ differs by rail.
- **Bus time at 100 Hz (estimate).** A Feetech-style SYNC WRITE of position + time + speed (6 data bytes) is about 8 + 7N bytes at 10 bits per byte, 1 Mbps. N = 53: 379 bytes = 3.8 ms. N = 67 (with arms): 8 + 7 × 67 = 477 bytes = 4.8 ms, 48 % of the 10 ms loop (`LOOP_PERIOD_MS = 10`) with no read-back.
- **Recommendation:** split into two bus branches. Branch 1, legs + toes, 22 IDs: 162 bytes = 1.6 ms. Branch 2, arms + hands + head, 45 IDs: 323 bytes = 3.2 ms. Both fit with room for reads. The ESP32-S3 has three UART controllers ([ESP32-S3 datasheet §4.2.1.1](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf)). **Flag:** `config.h` defines one bus today; a second branch needs new pins and firmware.
- **PWM alternative.** With analog PWM micro servos (e.g. TowerPro SG90 class, 22.2 × 11.8 × 31 mm, 1.8 kgf·cm stall, [SG90 datasheet](https://www.picuino.com/_static/document/SG90Servo.pdf)), the 40 extremity channels need 3 × 16-channel PCA9685 boards (48 channels; [NXP PCA9685 datasheet](https://www.nxp.com/docs/en/data-sheet/PCA9685.pdf)). PWM servos give no position, load or temperature feedback.
- **Wiring.** Serial servos daisy-chain on one 3-wire lead (GND, V+, signal; 5264-3P per datasheets). The 30 hand servos sit in the torso pack, so their bus leads are short; tendons in Bowden sheaths, not wires, cross the shoulder, elbow and wrist. Toes (option B, selected): 5 servos per shin; tendons, not wires, cross the ankle. The bus lead runs hip → knee → shin servos only. A common ground ties all three rails. The neutral-axis tunnel in each toe and finger segment is for optional pad-sensor wiring.

### Servo rails (three; reconciled and extended 2026-12-09)

| Rail | Voltage | Servos | Count | Why |
| :--- | :--- | :--- | :--- | :--- |
| 12 V | regulated 12.0 V | Feetech STS3250: 6 shoulder joints, 2 knees (knees **PENDING Phase 3 sim confirmation**) | 8 | STS3250 spec 6–12 V (wiki 9–12.6 V); 16 kg·cm rated @ 12 V |
| Main | regulated 6.0–7.4 V | Feetech STS3215: 10 leg joints (hips, ankles) + 2 elbows | 12 | STS3215 spec 6–7.4 V operating, 4–7.4 V input ([Feetech spec](https://www.feetechrc.com/Data/feetechrc/upload/file/20260622/6391772523943436695270694.pdf)) |
| Extremity | regulated 6.0 V | Feetech STS3032: 10 toes, 30 fingers, 2 × 3 forearm roll + wrist, 1 head | 47 | STS3032 sources differ (4.8–6 V product page, 4–7.4 V spec); 6.0 V is inside both |

- Each rail is fused and cut by the **same hardware E-stop enable** (`LOCKS.md` frozen item 5). Common ground across all three. Fuse ratings are TBD on the measurement card.
- The firmware sets no voltage (`config.h` has none). Earlier wrong figures, now fixed: `README.md` / `pinout.md` 7.4–12 V (12 V is above the STS3215 maximum) and `DESIGN.md` 6–8.4 V (8.4 V is a fully charged 2S LiPo, above 7.4 V).
- 12 V source (**flag, not decided**): a regulated 12.0 V rail from the pack. A fully charged 3S LiPo is 12.6 V, above the STS3250 spec's 12 V; use a regulator, not the pack directly. Battery chemistry and capacity are TBD.
- **Flag:** `FRAME.md` (archived 160 cm coupon) has a locked "Bus | 6–8.4 V servo rail and/or 12 V" row. Not changed; it is coupon text.

### Power impact (estimates from datasheet currents; upper-bound sums, not a duty cycle)

| Case | 12 V rail: 8 × STS3250 | Main 7.4 V rail: 12 × STS3215 | Extremity 6.0 V rail: 47 × STS3032 |
| :--- | :--- | :--- | :--- |
| All idle | 0.19 A (24 mA each) | 0.07 A (6 mA each) | 0.28 A (6 mA each) |
| All moving, no load | 2.2 A (280 mA each) | 1.8 A (150 mA each) | 7.05 A (150 mA each) |
| All at rated torque | 11.2 A (1.4 A each) | 7.8 A (650 mA each) | 18.8 A (400 mA each) |
| All stalled | 33.6 A (4.2 A each) | 30 A (2.5 A each) | 56.4 A (1.2 A each) |

- Servo count 8 + 12 + 47 = 67. Sources: STS3250 spec 5-3, 5-5, 5-6, 5-9; STS3215 and STS3032 specs linked above.
- Real draw depends on how many joints move at once; measure it.
- **Gate:** `LOCKS.md` gate 6 says one new actuator class at a time until fuse / stall A is on the card. There are now three classes. Bring-up order: STS3215 (legs), then STS3032 (extremities), then STS3250 (shoulders, then knees if confirmed). Each waits for the previous class's fuse and stall current on the card.

### Mass (ESTIMATE — not measured)

**Limit: ≤ 15 kg (about 33.1 lb). Craig, 2026-12-09, t320u.** It replaces ≤ 3.5 kg (t310u, same day), which replaced 1.2–1.8 kg. The limit is a cap; the table below is the estimate of the frame and servos only (no brain board, PCM, battery, speakers, eyes, jaw, fan, magnets or skin), and the measurement card number replaces it. All figures below are estimates.

| Item | Basis | Mass |
| :--- | :--- | :--- |
| Servos, STS3215 × 12 (10 leg joints + 2 elbows) | 55 g each (Feetech spec) | 660 g |
| Servos, STS3250 × 8 (6 shoulder + 2 knee, knees pending sim) | 74.5 g each (Feetech spec) | 596 g |
| Servos, STS3032 × 47 (10 toes + 30 fingers + 6 forearm/wrist + 1 head) | 20 g each (Feetech spec) | 940 g |
| Femur × 2 | 40.53 cm³ each, from `cad/femur_knee.scad` STL × 1.20 g/cm³ | 97 g |
| Tibia × 2, upper arm × 2, forearm × 2 | assumed equal to the femur (no CAD yet) | 292 g |
| Toes, 2 feet | 3.75 cm³ per foot, `cad/toe_joint.scad` STL × 1.20 g/cm³ | 9 g |
| Fingers + thumbs, 2 hands | 27.26 cm³ per hand (4 × 4.57 + 8.98), `cad/finger_joint.scad` STL × 1.20 g/cm³ | 65 g |
| Palms × 2 | 19.13 cm³ each, `cad/palm.scad` STL × 1.20 g/cm³ | 46 g |
| Forefeet × 2 | 10.78 cm³ each, `cad/forefoot.scad` STL × 1.20 g/cm³ | 26 g |
| Undrawn structure: pelvis, torso, shoulder and hip brackets, heels and ankles | guess: 4–8 femur equivalents (195–390 g) minus the 72 g of palms and forefeet now drawn | 123–318 g |
| Torso servo pack: bracket, 30 spools, tendon anchors | guess | 100–200 g |
| Bowden sheaths | 60 sheaths × 0.33 m × 5.2 g/m (PTFE 1 × 2 mm, 2.2 g/cm³ general value) | 103 g |
| Tendon lines, pins, fasteners | guess | 60–110 g |
| Electronics: ESP32-S3 board, IMU, three regulators, fuses, E-stop, bus wiring | guess | 120–220 g |
| **Total** | | **≈ 3.24–3.68 kg** |

- Resin density 1.20 g/cm³: Formlabs Tough 2000 (V1), post-cured ([Formlabs, Density of selected SLA resins](https://formlabs.com/support/Density-of-selected-Formlabs-SLA-resins/)). The V2 TDS gives 1.09 g/mL, which takes about 42 g off the 463 g of printed parts.
- **Fit against 15 kg: both estimates fit, with 11.3–11.8 kg of headroom for the brain board, PCM, battery, speakers, eyes, jaw, fan, magnets and skin** (budget in `SYSTEMS_SPEC.md`). The earlier flag that the high end exceeded 3.5 kg by ≈ 0.18 kg is superseded. The guessed lines (undrawn structure, torso pack, fasteners, electronics) still set the spread; the first measured build will settle it.
- Change from the previous estimate (2.85–3.19 kg): +0.39 kg (low) and +0.49 kg (high). Main items: STS3250 in place of STS3215 on shoulders and knees +156 g; torso pack +100–200 g; Bowden sheaths +103 g; extra regulator and fusing +20 g; the arm structure itself is unchanged.
- Servos alone are 2.20 kg, which is why the old 1.8 kg bound could not hold. (Superseded: the limit is now 15 kg.)
- Battery, brain board, PCM, speakers, eyes, jaw, fan, magnets and skin are not in this table; they are budgeted in `SYSTEMS_SPEC.md`.

### Knee torque and knee servo (estimate; PENDING Phase 3 sim confirmation)

- Geometry: at the stance target (x = −15, y = −200 mm) the hip–ankle distance is 200.56 mm and the knee sits 45.2 mm off the hip–ankle line. Below each knee: tibia 49 g + 2 ankle STS3215 (110 g) + 5 toe STS3032 (100 g) + foot 60 g (guess) = 319 g.
- Static torque on one knee = (mass − 2 × 319 g) × 4.52 cm, halved for two-leg stance. Battery not included; each +100 g adds 0.23 kg·cm (two legs) or 0.45 kg·cm (one leg).

| Total mass | Two legs | One leg | STS3215 @ 7.4 V (rated 5 kg·cm) | STS3250 @ 12 V (rated 16 kg·cm) |
| :--- | :--- | :--- | :--- | :--- |
| 1.8 kg (old limit) | 2.6 kg·cm | 5.3 kg·cm | 1.9× / 0.95× | 6.1× / 3.0× |
| 3.24 kg (low est.) | 5.9 kg·cm | 11.8 kg·cm | 0.85× / 0.43× | 2.7× / 1.36× |
| 15 kg (limit, a cap, not an estimate) | 32.5 kg·cm | 64.9 kg·cm | 0.15× / 0.08× | 0.49× / 0.25× |
| 3.68 kg (high est.) | 6.9 kg·cm | 13.8 kg·cm | 0.73× / 0.36× | 2.3× / 1.16× |

(Margins shown as two legs / one leg.)

- **Result:** at the new mass the static knee torque is above the STS3215 rated 5 kg·cm in both stances (5.9–6.9 kg·cm on two legs, 11.8–13.8 on one; stall is 19.5 kg·cm @ 7.4 V). The STS3215 cannot be the knee servo.
- **Proposed knee servo: Feetech STS3250 (12 V), specs in the shoulder section above.** Margin 2.3–2.7× on two legs, 1.16–1.36× on one leg. **Flag:** one-leg margin is thin and is static only; walking and landing loads are higher. **PENDING Phase 3 sim confirmation.** If the sim shows a shortfall, the next class up on the Feetech list is the 12 V ST-3120 / ST-3200 (210 g, 30 × 65 × 48 mm; stall 120 / 200 kg·cm @ 12 V, [Feetech list](https://www.feetech.cn/en/sts_ttl_series%20servo.html)). Rated torque and current for those were not checked; they would also be a new class (gate 6).
- Hip pitch and ankle loads were not computed here. They are a Phase 3 sim item and may need the 12 V class too.
- `cad/femur_knee.scad` is **not changed** in this commit. Its pocket (46.2 × 25.7 mm) was sized to the STS3215 body plus 0.5 mm per side. The STS3250 body is 45.22 × 24.72 mm, 0.02 mm larger, so it would sit with 0.49 mm per side. The pocket will follow the confirmed servo.
- The mass estimate above already assumes STS3250 knees.

### Bare-frame clearance requirement (locked)

- Every joint (legs, toes, fingers, thumb) must reach its full range of motion on the **bare frame with zero skin**.
- No binding, no segment-to-segment clash, no tendon or wire pinch, anywhere in the sweep.
- Minimum gap between adjacent parts through the sweep: 0.5 mm, the minimum clearance Formlabs recommends between printed parts ([Formlabs Form 3 design specifications](https://formlabs.com/eu/support/Design-specifications-for-3D-models-form-3/)).
- Per-joint range-of-motion limits are named CAD parameters (Phase 2: `cad/toe_joint.scad`, `cad/finger_joint.scad`). Values and sources are in the table below.
- The skin is designed around a frame that already passes this; the skin never fixes a frame clash.

### Palm and forefoot (F, 2026-12-09)

`cad/palm.scad` and `cad/forefoot.scad` are the mounting blocks for the finger stacks and the toes. Both are parametric, render headless with `openscad --hardwarnings`, print flat, and use the hollow 13 RW pin (2.41 / 1.80 mm) and the same radiused-edge, neutral-axis-tunnel conventions as the joints.

| | Palm | Forefoot |
| :--- | :--- | :--- |
| Bounding box (X × Y × Z) | 66 × 41 × 12 mm (palm block 51 × 41 × 10; thumb block 14 × 32 × 12 beside it) | 48 × 34.5 × 9 mm |
| Volume (rendered) | 19.13 cm³ (23 g at 1.20 g/cm³) | 10.78 cm³ (13 g) |
| Mounts | 4 finger MCP clevises (slot 8.8 mm, arms 1.6 mm, pitch 13 mm) and the thumb CMC clevis (slot 10.8 mm) | big toe slot 11 mm and 4 lesser-toe slots 7 mm, 6 arms 1.5 mm, toe centres at x = 7, 17.5, 26, 34.5, 43 mm |
| Axle | one 51 mm tube through the four MCP clevises; one 14 mm tube for the thumb | one 48 mm tube through all six arms and five toes |
| Sheath seats (Ø2.1 mm for the 2 mm OD sheath) | 30: 6 per digit (3 columns × 2 rows at 3.2 mm pitch), 6 mm deep, at the wrist face | 10: 2 per toe, 6 mm deep, at the heel face |
| Line channels (Ø1.2) | seat to finger channel columns (x offsets −1.7, 0, +1.7 mm, rows at 0.2 and 0.8 of depth), slanted about 4° for the fingers and about 6° for the thumb | seat to toe channel rows (z = 1.8, 7.2 mm), under 1° |
| Wire tunnel | Ø1.5 mm per digit, wrist face to slot, continues into the finger tunnel through the pin cross-hole | same, one per toe |
| Assumed lengths | wrist face to MCP axis 36 mm; wrist face to CMC axis 26 mm | heel face to MTP axis 30 mm |

- **Interference check (CGAL intersection, run once, not in CI).** Palm with the proximal phalanx from `finger_joint.scad` at 0°, 45° and ±95° of rotation about the MCP axis (the sign convention of the flex direction was not checked, so both signs were run at 95°): empty intersection. Forefoot with the big toe (0°, 75° and −50°, i.e. ROM + 5°) and a lesser toe (±45°): empty. A control with the part shifted 1 mm sideways gave a non-empty intersection, so the test can detect overlap.
- **Consistency.** `test/test_cad_consistency.py` checks the constants repeated across palm, forefoot, finger and toe files, and that all four use the same pin stock. CAD asserts check the seat-to-tunnel, seat-to-face, seat-to-seat and pin-bore-to-channel gaps against the 0.5 mm part clearance.
- **Ankle coupling.** The toe sheaths end in the forefoot and the sheath is continuous through the ankle. A sheath fixed at both ends does not change the line length when it bends, to first order, so the ankle does not move the toes in this design. Friction and the bend limit of the sheath are Phase 3 items.
- **Not drawn:** the wrist joint and forearm interface (the palm's wrist face is flat), the ankle and heel interface, opposition of the thumb (the CMC axis is parallel to the finger axes, V1 locked DoF), and any cable clamp for the sheaths (the seats rely on the printed bore; add a set screw or glue if a bench pull test shows slip).
- **Line-channel spacing.** Adjacent line channels in the finger were 0.4 mm apart (columns 1.6 mm, channel Ø1.2 mm). `tendon_col` in `finger_joint.scad` is now 1.7 mm (0.5 mm wall, the part-clearance value, a print-wall assumption). Finger volume is unchanged to 0.01 cm³.

### Hollow pivot pins and wire path (2026-12-09)

All pivots now use stock hollow stainless pins instead of solid pins or bolts. Each pin has a diametral cross-hole at mid-length on the axis of the neutral-axis wire tunnel, so sensor wires pass straight through the pivot with no bend over a corner.

| Joint | Pin stock | OD | ID | Wall | Cross-hole | Bore in part | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Toes, fingers, thumb (all) | 304 stainless hypodermic, gauge 13 regular wall | 2.41 mm | 1.80 mm | 0.305 mm | Ø1.4 mm | running 2.56 mm; fixed 2.46 mm | [New England Small Tube, metric hypodermic chart](https://nesmalltube.com/wp-content/uploads/2025/06/Metric_Chart_Web.pdf) (13 RW: OD 2.41, wall 0.305, ID 1.80) |
| Knee (femur clevis) | 304 stainless hypodermic, gauge 6 regular wall | 5.15 mm | 4.39 mm | 0.38 mm | Ø2.4 mm | fixed 5.20 mm | same chart (6 RW: OD 5.15, wall 0.381, ID 4.39) |

- Same sizes appear on the Component Supply Company chart (hypodermictubes.com; page not re-opened when this was committed) and the [Connecticut Hypodermics chart](https://connhypo.com/custom-products/tubing-chart) (inch sizes). Bison lists standard hypodermic tube as T304/316 full-hard ([Bison Stainless Tube](https://bisonstainlesstube.com/standard-hypodermic-tubing/)). Supplier stock and lengths were not checked; a 1.4 mm cross-hole is drilled by the builder.
- **Fit (assumption, tune on a test print).** Pin fixed in the clevis arms: bore = OD + 0.05 mm (glued). Part that turns on the pin: bore = OD + 0.15 mm. The 0.5 mm Formlabs clearance applies between printed parts, not to a pin bore.
- **Upsized pins.** Toes and fingers go from Ø2.0 to Ø2.41 (the 2.0 mm solid pin could not carry a wire). The knee goes from a 4 mm bolt to a 5.15 mm tube because the 3.76 mm tube at the same cross-hole stressed to about 1,285 MPa (estimate) under 110 N along the bone axis. The lesser toe depth goes from 7 to 9 mm so the bigger bore keeps 0.5 mm from the tendon channels and all five toe axes sit on one line.
- **Wall check (estimate).** Wall 0.305 mm (toe/finger) and 0.38 mm (knee). With the cross-hole, a beam estimate with the load along the bone axis (the hole sits on the outer fibre) gives about 287 MPa for a 21 N tendon reaction on a 12 mm span (toes and fingers) and about 300 MPa for 110 N on 27 mm (knee). Loaded across the hole (vertical) it is 128 MPa at 36 N (toe) and 125 MPa at 110 N (knee). For comparison, general-purpose annealed 304 is about 215 MPa yield; full-hard tube is higher, but I did not find a figure for this tube. **Flag:** this is thin. The numbers are a hand beam estimate, not a test. Bench-test one pin before relying on it; if it bends, use the next size up (finger/toe 12 RW 2.77/2.16 needs 0.3 mm more depth).
- **Wire (cited).** Alpha Wire 2840/7, 32 AWG 7/40 silver-plated copper, PTFE insulation, nominal OD 0.559 mm (0.022 in) ([Alpha Wire 2840/7](https://www.alphawire.com/products/wire/hook-up-wire/premium/2840_7)).
- **Conductor count: TBD.** Sensor type is not chosen. Toe and finger path sized for 4 conductors (bundle 0.559 × (1 + √2) = 1.35 mm): tunnel Ø1.5, pin ID 1.80, cross-hole Ø1.4. Knee path sized for about 12 (cross-hole Ø2.4, pin ID 4.39, tunnel Ø7). The CAD asserts the 1.35 mm bundle fits in the tunnel, pin ID and cross-hole.
- Pin mass is negligible (about 0.016 g/mm for the small tube, 304 at 7.9 g/cm³).

### Joint range-of-motion limits used in CAD (degrees, human normative values)

All values were fetched 2026-12-09. AAOS = American Academy of Orthopaedic Surgeons, *Joint Motion: Method of Measuring and Recording* (1965).

| Joint | Extension | Flexion | Modeled in V1 | Source |
| :--- | :--- | :--- | :--- | :--- |
| Finger MCP | 0 | 90 | yes | AAOS, [goniometer.io](https://goniometer.io/range-of-motion) |
| Finger PIP | 0 | 100 | yes | same |
| Finger DIP | 0 | 90 | yes | same |
| Thumb MCP | 0 | 50 | yes | same |
| Thumb IP | 0 | 80 | yes | same |
| Thumb CMC (one axis) | 20 | 15 | yes | AAOS, [MotionArc thumb ROM table](https://motionarc.ai/resources/thumb-range-of-motion/) |
| Thumb CMC abduction (second axis) | | 70 abduction | **no** (locked V1 DoF) | AAOS, same page |
| Great toe MTP | 70 | 45 | yes | AAOS as tabulated in Hendriks et al., *Plast Reconstr Surg Glob Open* 2020, [SDC1](https://cdn-links.lww.com/permalink/prsgo/b/prsgo_8_6_2020_04_17_hendriks_gox-d-20-00155r2_sdc1.pdf) |
| Lesser toes 2–5 MTP | 40 | 40 | yes | [OrthopaedicsOne, lesser toe joints passive ROM](https://www.orthopaedicsone.com/orthopaedicsone-articles-lesser-toe-joints-passive-range-of-motion/); Reider, *The Orthopaedic Physical Examination*, ch. 7 |
| Lesser toes PIP | 0 | 35 | no (fixed in V1) | same two sources |
| Lesser toes DIP | 30 | 60 | no (fixed in V1) | same two sources |

- The earlier 40/40 (lesser toe MTP) and 15/20 (thumb CMC) CAD placeholders matched the sourced values, so the numbers are unchanged; they are now cited.
- **Source note:** I did not find the lesser-toe values in an AAOS table I could open. They come from the two clinical references above, which agree with each other. Treat them as standard clinical values, not as AAOS-tabulated.
- **Thumb CMC flag.** The human CMC has two axes. AAOS gives flexion 15 and extension 20 on one axis and abduction 70 on the other. V1 actuates one axis (`thumb_cmc_flex` / `thumb_cmc_ext` in `cad/finger_joint.scad`), so the thumb cannot oppose. The second axis would add 1 DoF per hand (+2 frame DoF, +2 STS3032 and 4 more tendon lines and sheaths); it is not trivially compatible with the locked count and is not added. `thumb_cmc_abd = 70` is named in the CAD, unused. **Craig to decide** whether the single V1 axis should be flexion/extension (current) or abduction, which matters more for grasp.
- Cross-check, Barakat et al. (100 healthy adults, [PMC3653006](https://pmc.ncbi.nlm.nih.gov/articles/PMC3653006/)), a different measurement convention: CMC palmar abduction 61.2° (50–71), radial abduction 62.9° (53–71); thumb MCP flexion 60° (43–70) and extension 8.1°; IP flexion 88° (80–90) and extension 12° (0–45). The AAOS thumb MCP and IP extension of 0° is therefore conservative; V1 keeps 0.
- Knuckle clearances recompute from these (`knuckle_e` in `cad/finger_joint.scad`): MCP 5.5, PIP 6.52, DIP 5.0 mm; the toe segment asserts a ROM below 90°.

## Archived envelope (docs only)

`FRAME.md` still describes a 160–168 cm, 8–14 kg protocol-droid coupon.
That is **not** what `firmware/` compiles.
Do not mix those mass/height numbers into `config.h`.

## Not this repo

DittoBot 25 mm voxel latch lives in `Triforceninja420/DittoBot`.
Do not paste EPM / 40 N coupon numbers here.
