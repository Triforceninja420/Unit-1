# SCALE.md — which machine this repo is

> **2026-12-09 switch (Craig-decided, 9:37–9:45 PM PT):** main is now the optimized variant with best parts: XM540-W270-T knees and hip roll, XM430-W350-T hip and shoulder yaw, MX-64AT hip pitch and shoulder pitch/roll, STS3250 ankles, leg branches split (hip/knee + ankle), two arm branches, 125 A main fuse, BNO085 IMU, Nexus 4S3P at L and HD (Panther at L until the 10:22 PM PT limit change), stepped spools, Dynamixel star hub, bare Orin Nano module at S (`docs/DECISIONS.md`, "Switch to the optimized variant"). This file's servo tables, torque margins, Dynamixel cost ($3,794.60 for the previous 10 MX-64AT + 4 XL430; now $5,392.52 for 6 MX-64AT + 4 XM540-W270-T + 4 XM430-W350-T at the BOM prices) and the generated variant block still describe the previous baseline until `sim/` is re-run with the new servos; the hip block stack is now 132.5 mm tall in CAD (was 129.5 mm). The mass lines of the generated variant block below still use the 300–600 g electrical guess and the 120.57 cm³ hip block; the corrected post-switch masses are in `docs/overview/SYSTEMS_SPEC.md` section 12 (`bom/mass_budget.py`).

> **Update 2026-12-11 (current picks, `docs/parts/BOM.md` section 1; DECISIONS is the log of record):** knees CubeMars AK45-10 V3.0 (Craig-approved 2026-12-09 11:37 PM PT; replaced the XH540-W150-T and the MX-106T); hip pitch CubeMars AK45-10 V3.0 at all six sizes (Jade's delegated pick, Craig delegated 2026-12-11 9:59 PM PT, DECISIONS 9:59 PM PT pick A); hip roll XM540-W270-T; hip and shoulder yaw XM430-W350-T; STS3250 ankles at every size; 6S packs (4S retired); 1/0 AWG main feed (Craig 2026-12-10 1:09 AM PT; was 2 AWG). Wherever this file below names the MX-64AT knee or hip pitch, the XH540-W150-T knee, the 4S battery or the 2 AWG feed as current, that text is the previous baseline.

Locked 2026-09-20. Updated 2026-12-09 for articulated extremities; same day: toe drive set, extremity servo class set, servo rail reconciled. Craig's decisions of 2026-12-09 (t310u) applied: mass limit 3.5 kg (raised to 15 kg by Craig, t320u, later the same day), 7 DoF per arm, 12 V shoulder servo, hand servos moved out of the forearm, stronger knee servo (sim done later the same day: the MX-64AT stays at every size, t331u; the MX-106T is an option only). Later the same day: two-rail 6 V / 12 V, 4S battery, skin-on operation, 15 kg limit (t319u, t320u; now 27.2 kg, 10:22 PM PT) and the tiered-servo plan with Dynamixel on hips, shoulders and knees (t322u, t323u); systems detail in `docs/overview/SYSTEMS_SPEC.md`.

This tree builds **one** robot. Firmware, CAD numbers, and the README table must agree.

## Active product (firmware + `cad/`)

| Item | Value |
| :--- | :--- |
| Class | 1/3–1/4 scale articulated endoskeleton |
| Height | 450–600 mm |
| Mass limit | **≤ 40.82 kg (90 lb)**, all sizes. Craig, 2026-12-10 3:02 PM PT; source of truth `bom/mass_budget.py` `CAP_KG` (was ≤ 27.2 kg (60 lb) from 2026-12-09 10:22 PM PT, ≤ 15 kg, t320u, earlier the same day; 3.5 kg, t310u, and 1.2–1.8 kg before that). A cap, not an estimate. Frame and servos alone are estimated at 4.48–4.93 kg; the full skin-on estimate (battery, SBC, PCM, speakers, eyes, jaw, fan, dock magnets, harness, converters, skin) is 7.25–8.95 kg, which left 6.05–7.75 kg of headroom under the old 15 kg limit; the post-switch estimate is S 10.72–12.26 to HD 14.14–16.33 kg, under 27.2 kg at every size (see Mass and `docs/overview/SYSTEMS_SPEC.md` section 12) |
| Leg links | L1 = L2 = 110 mm (`EndoskeletonConfig`) |
| Stance IK target | x = −15 mm, y = −212 mm (knee flexion 29.95°; was y = −200 mm, 48.5°; Craig-approved t331u, straighter stance for the knee duty, `docs/sim/SIM_RESULTS.md`) |
| DoF this loop | **66** frame DoF = 12 legs + 10 toes + 30 fingers + 14 arms (7 per arm, locked 2026-12-09); head yaw makes 67. Arithmetic below |
| Extremities | 5 articulated toes per foot (big toe + 4); thumb + 4 fingers per hand. Fingers MCP/PIP/DIP, thumb CMC/MCP/IP. One actuator per joint. Toes and fingers tendon-driven; extremity servo Feetech STS3032; hips, shoulders and knees are Dynamixel (below). Finger servos sit in a torso pack and drive through Bowden sheaths |
| Servo rails | Two (Craig-decided, t319u), each fused, each downstream of the hardware kill switch, which cuts all power independent of firmware and all three controller lines (`docs/overview/SYSTEMS_SPEC.md` section 8): 12 V class (Dynamixel MX-64 and XL430 on hips, shoulders and knees; ST-3215-C018 ankles) and 6 V (STS3032 extremities, forearm roll, wrists, head; STS3215 elbows). Battery 4S or larger. Details: `docs/overview/SYSTEMS_SPEC.md` |
| Walk claim | None. Open-loop stand + PD trim only |
| Skin | **Skin-on is the fully operational condition** (Craig-decided, t319u). Removable elastomer skin, Craig-approved 3 mm body / 5 mm load patches, estimated 444–789 g (`docs/overview/SYSTEMS_SPEC.md` section 13). Not a walk or stand claim. The frame still has to pass bare (clearance requirement below) |
| Aesthetic | Bare exposed-frame endoskeleton (T-800-style brief). Style reference only: original geometry, no film-accurate replica, no official marks (`docs/overview/LOCKS.md` frozen item 6) |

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
| Head yaw (V1.1, `docs/overview/DESIGN.md`) | | 52 + 1, before arms | 53 |
| Arms (locked 2026-12-09) | 7 | (3 shoulder + 1 elbow + 1 forearm roll + 2 wrist) × 2 arms | +14 |
| **Frame total with arms** | | 52 + 14 | **66** |
| **Frame total with arms + head yaw** | | 52 + 14 + 1 | **67** |

- Before this lock: 12 counted DoF (lower-body base IDs), with toes and fingers named but not counted.
- Arms: 7 DoF per arm locked by Craig on 2026-12-09 (shoulder pitch, roll, yaw; elbow; forearm roll; two wrist axes). Torso DoF: none.

### Servo budget (estimates; datasheet figures cited)

One actuator per DoF: 66 frame servos (67 with head yaw). The 40 extremity servos are micro serial-bus servos. Exact brand is not locked (`docs/overview/LOCKS.md`); two real, commonly sold classes were compared:

| Class | Size (mm) | Mass | Stall torque | Rated torque / current | Stall current | Voltage | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Feetech SCS0009 (SCS family) | 23.2 × 12.1 × 25.25 | 13.2 g | 2.3 kg·cm @ 6 V | 0.75 kg·cm / 400 mA @ 6 V | 1.0 A @ 6 V | 4–7.4 V | [SCS0009 spec](https://www.feetechrc.com/Data/feetechrc/upload/file/20220915/6379883463905538176347522.pdf) |
| Feetech STS3032 (STS family) | 23.2 × 12.1 × 28.5 body | 20 g | 4.5 kg·cm @ 6 V | 1.5 kg·cm / 400 mA @ 6 V | 1.2 A @ 6 V | 4.8–6 V (product page) | [STS3032 spec](https://www.feetech.cn/Data/feetechrc/upload/file/20200611/6372749220559698399729459.pdf), [product page](https://www.feetech.cn/en/6v-45kg-magnetic-code-360-degree-serial-bus-steering-gear) |

- **Selected: Feetech STS3032** (decided 2026-12-09). It is the same STS family the firmware already writes (`STS_REG_GOAL_POSITION = 0x2A`), so no SCS register work is needed, and it has twice the SCS0009 rated torque for tendon drive. Cost: +6.8 g per servo, +272 g over 40 servos. SCS0009 stays on file as the lighter alternative; it would need its register map checked and SCS support written first.
- **Flag:** STS3032 voltage differs between sources: product page 4.8–6 V, spec sheet input 4–7.4 V. Design for 6.0 V.
- Servo mass for 40 extremity servos: 40 × 20 g = 800 g (STS3032, selected); 40 × 13.2 g = 528 g (SCS0009).
- 800 g is 5.3 % of the earlier 15 kg mass limit (2.9 % of the 27.2 kg limit; 23 % of the 3.5 kg before that). Full estimate in the Mass section below.
- Tendon force check (estimate): STS3032 rated 1.5 kg·cm on a 5 mm radius tendon spool gives about 3 kgf tendon tension (1.5 / 0.5). On the 2.1–3.6 mm channel offsets in the Phase 2 CAD (toes 2.7, fingers 2.4–3.0, thumb 3.0–3.6) that is ≈ 0.6–1.1 kg·cm at the joint before sheath friction (see Arms for the finger path), enough to move unloaded toes and fingers. Grip force and toe push-off are not V1 claims.

### Arms (locked 2026-12-09, 7 DoF per arm)

Craig decided on 2026-12-09 (t310u): 7 joints per arm, stronger 12 V shoulder servo (now Dynamixel, t322u), hand servos moved up the arm. Per arm:

| Joint | Axes | DoF | Servo | Rail | Human ROM reference (AAOS) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Shoulder | pitch (flexion/extension), roll (abduction), yaw (internal/external rotation) | 3 | Dynamixel MX-64AT (pitch, roll) + XL430 (yaw), Craig-approved split | 12 V | flexion 180°, extension 60°, abduction 180°, internal rotation 70°, external rotation 90° |
| Elbow | flexion | 1 | Feetech STS3215 | 6 V | flexion 150° |
| Forearm roll | pronation/supination | 1 | Feetech STS3032 | 6 V | pronation 80°, supination 80° |
| Wrist | flexion/extension, radial/ulnar deviation | 2 | Feetech STS3032 | 6 V | flexion 80°, extension 70°, radial deviation 20°, ulnar deviation 30° |

- ROM source: AAOS, *Joint Motion: Method of Measuring and Recording* (1965), as tabulated at [goniometer.io](https://goniometer.io/rom-chart.pdf). The frame does not have to reach full human ROM; arm ROM limits get set as CAD parameters when arm CAD exists.
- Forearm roll is included: without it the wrist cannot turn the palm over.
- Servo count per arm: 2 MX-64 + 1 XL430 + 1 STS3215 + 3 STS3032 = 7. The 30 hand servos (15 per hand) are separate and sit in the torso pack.

#### Hip, shoulder and knee servos: Dynamixel (tiered, Craig-decided t322u; XL430 / MX-64 split Craig-approved t327u)

The Feetech STS3250 proposed earlier for shoulders and knees is **dropped** (no STS3250 remains in the design). Hips, shoulders and knees use ROBOTIS Dynamixel servos; all other joints keep Feetech (STS3032 extremities and head, STS3215 elbows, ST-3215-C018 ankles). Specs are from the ROBOTIS e-Manual pages fetched 2026-12-09.

| Item | XL430-W250-T | MX-64AT (TTL) | Source |
| :--- | :--- | :--- | :--- |
| Size (W × H × D) | 28.5 × 46.5 × 34 mm | 40.2 × 61.1 × 41 mm | [XL430](https://emanual.robotis.com/docs/en/dxl/x/xl430-w250/), [MX-64](https://emanual.robotis.com/docs/en/dxl/mx/mx-64/) |
| Mass | 57.2 g | 135 g (MX-64T 126 g) | same |
| Stall torque / current at 12 V | 1.5 N·m (15.3 kg·cm) / 1.4 A | 6.0 N·m (61.2 kg·cm) / 4.1 A | same |
| At 11.1 V | 1.4 N·m / 1.3 A | 5.5 N·m / 3.9 A | same |
| At 14.8 V | n/a (max 12.0 V) | 7.3 N·m / 5.2 A | same |
| Input voltage | 6.5–12.0 V | 10.0–14.8 V | same |
| Standby current | 52 mA | 100 mA | same |
| Estimated rated (continuous) torque, 20 % of stall | 0.28 N·m (2.9 kg·cm) | 1.2 N·m (12.2 kg·cm) | [ROBOTIS America XL430](https://robotis.us/products/dynamixel-xl430-w250-t), [MX-64AT](https://robotis.us/products/dynamixel-mx-64at) |
| Radial / axial load limit | n/a | 40 N / 20 N | ROBOTIS America MX-64AT |
| Protocol, link | Protocol 2.0, TTL half duplex | Protocol 1.0 default, 2.0 with MX(2.0) firmware; TTL | e-Manuals |
| Connector | JST EHR-03 | Molex 3-pin TTL | e-Manuals |

- **Per joint (Craig-approved, t331u):** MX-64 on hip pitch, hip roll, shoulder pitch, shoulder roll and the knees (10 units); XL430 on hip yaw and shoulder yaw (4 units). **Flag:** the XL430 is *weaker* than the STS3250 (15.3 vs 50 kg·cm stall) and the STS3215 (19.5 kg·cm at 7.4 V), so Craig's XL430-over-Feetech torque premise does not hold; only the MX-64 is an upgrade. Where torque is needed the MX-64 is used.
- **Drawn pockets (`cad/`, all render with `openscad --hardwarnings`):** `femur_knee.scad` carries an MX-64 pocket (41.2 × 62.1 mm, 18 mm deep, body 41 mm deep standing proud); `dxl_servos.scad` holds the envelope data; `hip_block.scad` (XL430 + 2 × MX-64) and `shoulder_block.scad` (2 × MX-64 + XL430) are 123.9 × 68.1 × 44.5 mm, 113.79 cm³ each (136.5 g at 1.20 g/cm³). Not drawn: axles, horns, links, interface to pelvis and torso. The MX-64 mounting-hole pattern is **not verified** (the ROBOTIS drawing PDFs downloaded empty); XL430 pattern from a third-party summary of the ROBOTIS drawing. Bodies are retained by envelope plus a cover plate (screws **TBD**).
- **Flag (proportion):** a 124 mm block is wider than the human hip width (0.191 H, 86–115 mm at 450–600 mm) and the shoulder width 0.259 H (117–155 mm); two do not sit side by side at the hips. Layout is a Phase 4 item (`docs/overview/SYSTEMS_SPEC.md` section 14, item k).
- **Flag (femur):** the femur bar goes from 31 × 22 mm to 48 × 22 mm for the MX-64 pocket; the clevis section stays 31 mm wide so the pin span is still 27 mm. Femur volume 40.53 → 47.68 cm³.
- ST-3215-C018 (ankles, 12 V): 12 V rated, 4–14 V input (wiki 9–12.6 V, flagged), 900 mA rated, stall about 30 kg·cm / 2.7 A, 55 g, PA + GF plastic case, copper gears ([spec](https://www.feetech.cn/Data/feetechrc/upload/file/20260622/6391772519923113075854851.pdf)). Gear material differs between sources.

#### Hand servos: torso pack, not upper arm (decided by volume)

- Volume (estimate): one STS3032 is 23.2 × 12.1 × 28.5 mm = 8.0 cm³. 15 per hand = 120 cm³; 30 for both hands = 240 cm³ of servo body, about 480 cm³ with room for spools and tendon exits (assumed 50 % fill).
- **Upper arm:** the upper-arm section (femur-style, 110 × 31 × 22 mm) has 75 cm³ gross and already holds the elbow servo pocket. At 50 % fill it holds at most about 4 of the 15 servos. It cannot take the pack.
- **Torso:** at H ≈ 449 mm, shoulder-to-hip height is 0.288 H ≈ 129 mm and shoulder width 0.259 H ≈ 116 mm (Drillis & Contini 1966, Winter Fig. 4.1). With an assumed 70 mm depth that is ≈ 1,050 cm³ gross. The 480 cm³ pack takes ≈ 46 % of it (the 240 cm³ of servos alone is 23 %). The torso also has to hold the brain, regulators and fuses, so this is tight but it fits on volume.
- **Decision: one torso servo pack, 30 STS3032, shoulder level.** It also keeps 600 g of servo mass on the trunk instead of the arm.
- **Forearm now holds only** the forearm-roll servo and two wrist servos (3 × STS3032 = 24 cm³), plus a tendon conduit. At the old 110 mm built length (human proportion 0.146 H ≈ 66 mm; 3 servos of 28.5 mm do not fit in 66 mm) it could not hold its three servos behind the elbow tongue that lets the elbow reach 150°. **Updated (Craig, 2:53 AM PT 2026-12-10, `docs/mechanical/ARM_WRIST.md`):** the forearm is lengthened and the 150° elbow kept; the forearm link (elbow pivot to wrist axis) is now S 146.25, HD-S 154.75, M 153.75, HD-M 162.25, L 161.25, HD 166.00 mm (+18.25 to +36.50 mm). The upper arm stays 110 s. **Flag:** the forearm is now about 2.2–2.5× human length at S to HD.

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

Assumptions: 110 mm upper arm and forearm (same section as the femur; the table is for the old 110 mm forearm: with the lengthened forearm of Craig's 2:53 AM PT 2026-12-10 the S shoulder-pitch margin is 2.36× → 2.00× and the elbow 2.38× → 1.77×, `docs/mechanical/ARM_WRIST.md` section 2), resin 1.20 g/cm³, palm 20 g (guess; the drawn palm is 23 g and the hand 56 g against the 53 g assumed, a change under 1 % of shoulder torque, not recomputed), arm held horizontal. Arm ≈ 322 g: upper arm with elbow servo 104 g, forearm structure + roll servo 69 g, wrist servos 40 g, hand 53 g, sheaths 51 g (30 × 0.33 m × 5.2 g/m; PTFE 2.2 g/cm³, a general value), lines 5 g. Shoulder roll and yaw servos (2 × 74.5 g) are carried by the pitch servo at an assumed 3 cm.

| Joint | Static torque | Servo | Rated / continuous | Margin |
| :--- | :--- | :--- | :--- | :--- |
| Shoulder pitch, arm horizontal | 4.7 + 0.58 carried = 5.3 kg·cm | MX-64AT @ 12 V | 12.2 kg·cm (20 % of stall; stall 61.2) | **2.3×** (11.5× stall) |
| Shoulder yaw, elbow bent 90°, forearm horizontal | 1.8 kg·cm | XL430 @ 12 V | 2.9 kg·cm (stall 15.3) | 1.6× (8.5× stall) |
| Elbow, forearm horizontal | 1.8 kg·cm | STS3215 @ 6 V | 4 kg·cm | 2.2× |

- Carried mass at the pitch servo: roll MX-64 (135 g) + yaw XL430 (57.2 g) at an assumed 3 cm = 0.58 kg·cm (was 0.45 with two STS3250).
- The previous shoulder figure of 8.9 kg·cm assumed 15 servos per hand in the forearm; with them in the torso the pose is 5.3 kg·cm.
- Peak and dynamic loads (arm swing, carried payload) are not included. No payload claim.
- The old STS3250 / C018 yaw-mass option is moot (STS3250 dropped).

### Channel and wiring budget (estimates)

- **Serial bus (default).** Feetech serial servos take IDs 0–253 (datasheets above). Legs already use IDs 1–12. Allocation (IDs are by joint, not by where the servo sits; firmware not written): left toes 13–17, right toes 18–22, left hand 23–37, right hand 38–52, head yaw 53, left arm 54–60, right arm 61–67 (per arm in order: shoulder pitch, roll, yaw, elbow, forearm roll, wrist flex, wrist deviation). The 14 Dynamixel servos (hips, shoulders, knees) are **not** on the STS bus: they form a third line, a Dynamixel TTL half-duplex chain carrying data only, powered from the 12 V rail (Craig-decided, t323u). The Dynamixel IDs and the bus of every servo are assigned in `docs/electrical/pinout.md` (documentation only, for review); the 4 C018 ankles, 2 STS3215 elbows and all STS3032 stay on the STS bus, and the 12 V C018 ankles share the STS signal with V+ on the 12 V rail. The mapping of IDs 1–12 (legs) above is superseded for the hip and knee joints, which move to the Dynamixel chain (firmware not written).
- **Bus time at 100 Hz (estimate).** A Feetech-style SYNC WRITE of position + time + speed (6 data bytes) is about 8 + 7N bytes at 10 bits per byte, 1 Mbps. N = 53: 379 bytes = 3.8 ms. N = 67 (with arms): 8 + 7 × 67 = 477 bytes = 4.8 ms, 48 % of the 10 ms loop (`LOOP_PERIOD_MS = 10`) with no read-back.
- **Recommendation:** split into two bus branches. Branch 1, legs + toes: 14 STS IDs now that the hips and knees are Dynamixel (4 C018 ankles + 10 toes): 106 bytes = 1.1 ms (it was 22 IDs, 162 bytes = 1.6 ms, with all twelve leg joints on the STS bus). Branch 2, arms + hands + head + face: 43 STS IDs: 309 bytes = 3.1 ms (was 45 IDs, 323 bytes = 3.2 ms). The ID-to-branch table is in `docs/electrical/pinout.md`. Both fit with room for reads. The ESP32-S3 has three UART controllers ([ESP32-S3 datasheet §4.2.1.1](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf)); with the Dynamixel chain all three are used (`docs/overview/SYSTEMS_SPEC.md`). **Flag:** `config.h` defines one bus today; a second branch and the Dynamixel line need new pins and firmware.
- **PWM alternative.** With analog PWM micro servos (e.g. TowerPro SG90 class, 22.2 × 11.8 × 31 mm, 1.8 kgf·cm stall, [SG90 datasheet](https://www.picuino.com/_static/document/SG90Servo.pdf)), the 40 extremity channels need 3 × 16-channel PCA9685 boards (48 channels; [NXP PCA9685 datasheet](https://www.nxp.com/docs/en/data-sheet/PCA9685.pdf)). PWM servos give no position, load or temperature feedback.
- **Wiring.** Serial servos daisy-chain on one 3-wire lead (GND, V+, signal; 5264-3P per datasheets). The 30 hand servos sit in the torso pack, so their bus leads are short; tendons in Bowden sheaths, not wires, cross the shoulder, elbow and wrist. Toes (option B, selected): 5 servos per shin; tendons, not wires, cross the ankle. The STS bus lead runs down the leg to the ankle and the shin (toe) servos only; the hip and knee servos are on the Dynamixel chain. A common ground ties both rails. The neutral-axis tunnel in each toe and finger segment is for optional pad-sensor wiring.

### Servo rails (two; Craig-decided t319u, reconciled 2026-12-09)

| Rail | Voltage | Servos | Count | Why |
| :--- | :--- | :--- | :--- | :--- |
| 12 V | 12 V class, worst case ≤ 12.0 V (setpoint 11.5 V, Craig-approved) | Dynamixel: 10 MX-64 (hip pitch/roll, shoulder pitch/roll, knees) + 4 XL430 (hip/shoulder yaw); Feetech ST-3215-C018 ×4 ankles | 18 | MX-64 10–14.8 V; XL430 6.5–12.0 V; C018 12 V rated |
| 6 V | regulated 6.0 V | Feetech STS3032: 10 toes, 30 fingers, 2 × 3 forearm roll + wrist, 1 head; STS3215 ×2 elbows | 49 | STS3032 4.8–6 V (product page) / 4–7.4 V (spec); STS3215 6–7.4 V |

- The earlier 6.0–7.4 V "main" rail is removed (Craig-decided). Hips, ankles and elbows are placed per joint in `docs/overview/SYSTEMS_SPEC.md` section 10.
- Both rails are fused and downstream of the **hardware kill switch on the battery main feed**, which cuts all power independent of firmware and all three controller lines (Craig's spec item 8; meets `docs/overview/LOCKS.md` frozen item 5). Common ground. Fuse and wire sizes, from the sourced stall currents, are in `docs/overview/SYSTEMS_SPEC.md` section 11.
- 12 V source: four adjustable converters from a 4S (or larger) pack, one per branch (left leg, right leg, left arm, right arm), none paralleled, each trimmed to 11.5 V with a worst case of 11.96 V; a 3S pack (12.6 V maximum) cannot hold 12 V. The 6 V rail is five independent converter branches and the SBC has its own 12.0 V branch (`docs/overview/SYSTEMS_SPEC.md` sections 5 and 11; Craig-approved, voice call 2026-12-09).
- The firmware sets no voltage (`config.h` has none). Earlier wrong figures, fixed: `README.md` / `docs/electrical/pinout.md` 7.4–12 V and `docs/overview/DESIGN.md` 6–8.4 V.
- **Flag:** `retired/superseded/docs/FRAME.md` (archived 160 cm coupon) has a locked "Bus | 6–8.4 V servo rail and/or 12 V" row. Not changed; coupon text.

### Power impact (estimates from datasheet currents; upper-bound sums, not a duty cycle)

| Case | 12 V rail: 10 MX-64 + 4 XL430 + 4 C018 | 6 V rail: 47 STS3032 + 2 STS3215 (eye/jaw +4 STS3032 not counted) |
| :--- | :--- | :--- |
| Standby / idle | 1.21 A Dynamixel (100 / 52 mA each); C018 idle 0.120 A (4 x 30 mA, Feetech ST-3215-C018 specification; `docs/parts/COMPONENT_DATA.md` section 3) | 0.29 A (6 mA each) |
| All moving, no load | TBD for Dynamixel (not in the e-Manual extract); C018 0.720 A (4 x 180 mA, same specification; `docs/parts/COMPONENT_DATA.md` section 3) | 7.35 A (150 mA each) |
| All stalled | **57.4 A** (41.0 + 5.6 + 10.8) | 61.4 A (47 × 1.2 + 2 × 2.5); 67.5 A with the face servos (2 eyes + jaw STS3032, neck tilt STS3215) |

- Servo count 14 + 4 + 2 + 47 = 67 (frame). Sources: ROBOTIS e-Manuals (stall currents), Feetech specs linked above.
- Real draw depends on how many joints move at once; measure it.
- **Gate:** `docs/overview/LOCKS.md` gate 6 says one new actuator class at a time until fuse / stall A is on the card. Dynamixel is a new class. Bring-up order (Craig-approved, t331u): STS3215 / C018 legs, STS3032 extremities, XL430, then MX-64. Each waits for the previous class's fuse and stall current on the card.
- Battery, harness gauge and E-stop current: `docs/overview/SYSTEMS_SPEC.md` sections 5 and 11. All-stalled battery current bound 92.4 A (102.7 A at an assumed 90 % converter efficiency, face servos included); main feed 2 AWG, fuse 100 A; every branch fuse is a standard rating ≤ 20 A (`docs/overview/SYSTEMS_SPEC.md` section 11).

### Mass (ESTIMATE — not measured)

**Limit: ≤ 40.82 kg (90 lb), all sizes. Craig, 2026-12-10 3:02 PM PT.** It replaces ≤ 27.2 kg (60 lb) (Craig, 2026-12-09 10:22 PM PT), which replaced ≤ 15 kg (t320u, earlier the same day), which replaced ≤ 3.5 kg (t310u), which replaced 1.2–1.8 kg. The limit is a cap. The frame-and-servo table below is the structure and actuators only; the **full skin-on budget** (battery, SBC, PCM, speakers, eyes, jaw, fan, dock magnets, harness, converters, skin) is in `docs/overview/SYSTEMS_SPEC.md` section 12 and comes to **7.25–8.95 kg**. The measurement card number replaces both. All figures are estimates.

| Item | Basis | Mass |
| :--- | :--- | :--- |
| Servos, Dynamixel MX-64AT × 10 (hip pitch/roll, shoulder pitch/roll, knees) | 135 g each (ROBOTIS e-Manual) | 1,350 g |
| Servos, Dynamixel XL430 × 4 (hip yaw, shoulder yaw) | 57.2 g each (ROBOTIS e-Manual) | 229 g |
| Servos, Feetech ST-3215-C018 × 4 (ankles) + STS3215 × 2 (elbows) | 55 g each (Feetech spec) | 330 g |
| Servos, STS3032 × 47 (10 toes + 30 fingers + 6 forearm/wrist + 1 head) | 20 g each (Feetech spec) | 940 g |
| Femur × 2 | 47.68 cm³ each (MX-64 pocket), from `cad/femur_knee.scad` STL × 1.20 g/cm³ | 114 g |
| Hip blocks × 2 and shoulder blocks × 2 | 120.57 cm³ each (stacked layout), `cad/hip_block.scad` / `cad/shoulder_block.scad` STL × 1.20 g/cm³ | 579 g |
| Tibia × 2, upper arm × 2, forearm × 2 | assumed equal to the previous femur, 40.53 cm³ (no CAD yet) | 292 g |
| Toes, 2 feet | 3.75 cm³ per foot, `cad/toe_joint.scad` STL × 1.20 g/cm³ | 9 g |
| Fingers + thumbs, 2 hands | 27.26 cm³ per hand (4 × 4.57 + 8.98), `cad/finger_joint.scad` STL × 1.20 g/cm³ | 65 g |
| Palms × 2 | 19.13 cm³ each, `cad/palm.scad` STL × 1.20 g/cm³ | 46 g |
| Forefeet × 2 | 10.78 cm³ each, `cad/forefoot.scad` STL × 1.20 g/cm³ | 26 g |
| Undrawn structure: pelvis, torso, heels and ankles | guess, unchanged: 4–8 femur equivalents (195–390 g) minus the 72 g of palms and forefeet; the hip and shoulder brackets are now drawn as blocks above and the guess was **not** reduced | 123–318 g |
| Torso servo pack: bracket, 30 spools, tendon anchors | guess | 100–200 g |
| Bowden sheaths | 60 sheaths × 0.33 m × 5.2 g/m (PTFE 1 × 2 mm, 2.2 g/cm³ general value) | 103 g |
| Tendon lines, pins, fasteners | guess | 60–110 g |
| Electronics: ESP32-S3 board, IMU, signal wiring | guess | 120–220 g |
| **Total (frame and servos only)** | | **≈ 4.48–4.93 kg** |

- Resin density 1.20 g/cm³: Formlabs Tough 2000 (V1), post-cured ([Formlabs, Density of selected SLA resins](https://formlabs.com/support/Density-of-selected-Formlabs-SLA-resins/)). The V2 TDS gives 1.09 g/mL.
- Change from the previous frame-and-servo estimate (3.24–3.68 kg): **+1.24 kg (low), +1.25 kg (high)**. Items: Dynamixel tiers and C018 ankles +0.65 kg of servo mass (2.85 vs 2.20 kg); hip and shoulder blocks +0.58 kg; wider femurs +0.02 kg.
- Servos alone are 2.85 kg.
- **Fit against 40.82 kg:** every size fits; margins at the complete-high mass in `docs/sim/SIM_MASS.md` (S 25.15 to HD 21.53 kg). **Earlier fit against 27.2 kg:** the post-switch skin-on estimate (S 10.72–12.26 to HD 14.14–16.33 kg, `docs/overview/SYSTEMS_SPEC.md` section 12) leaves 10.87–14.94 kg of headroom at the high end (the earlier 7.25–8.95 kg estimate left 6.05–7.75 kg under 15 kg). The guessed lines still set the spread; the first measured build will settle it.
- Battery, SBC, PCM, speakers, eyes, jaw, fan, magnets, harness copper, converters and skin are in `docs/overview/SYSTEMS_SPEC.md`, not this table.

### Knee torque and knee servo (estimate; Phase 3 / 5 sim with the straighter stance and spring assist — `docs/sim/SIM_RESULTS.md`)

- **Knee servo: Dynamixel MX-64AT, 12 V (Craig-decided class, t322u), in all four size variants.** Specs in the hip/shoulder/knee section above.
- **Old stance (before t331u):** target (x = −15, y = −200 mm), hip–ankle distance 200.56 mm, knee flexion 48.5°. Below each knee: tibia 49 g + 2 ankle C018 (110 g) + 5 toe STS3032 (100 g) + foot 60 g (guess) = 319 g.
- **Corrected model (free body of the thigh and shank).** Torque on one knee = L · sin(θ/2) · (F − m_shank/2), with L = 11 cm, F = total mass (one leg) or half of it (two legs), m_shank = 0.319 kg. The model used in commit C, (m − 2 × 0.319) × L sin(θ/2), left out the shank's own moment about the knee and understated the torque (5.9 vs 6.6 kg·cm at 3.24 kg on two legs). The corrected model is used throughout.
- The full skin-on estimate (7.25–8.95 kg, `docs/overview/SYSTEMS_SPEC.md` section 12) is used for the check, as Craig directed (t320u); the 15 kg row is a stress case for the earlier limit, and a 27.2 kg row (scaled linearly from it, not re-simulated) follows it.

Old stance (48.5°), no spring, for the record (margins two legs / one leg):

| Total mass | Two legs | One leg | MX-64 vs continuous 12.2 (two / one) | MX-64 vs stall 61.2 (two / one) | XL430 vs stall 15.3 (two / one) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 3.24 kg (frame and servos only, previous estimate low) | 6.6 kg·cm | 13.9 kg·cm | 1.85× / 0.88× | 9.27× / 4.39× | 2.32× / 1.10× |
| 7.25 kg (full skin-on estimate, low) | 15.7 kg·cm | 32.1 kg·cm | 0.78× / 0.38× | 3.90× / 1.91× | 0.97× / 0.48× |
| 8.95 kg (full skin-on estimate, high) | 19.5 kg·cm | 39.7 kg·cm | 0.63× / 0.31× | 3.14× / 1.54× | 0.78× / 0.39× |
| 15 kg (the earlier limit, a cap, not an estimate) | 33.2 kg·cm | 67.1 kg·cm | 0.37× / 0.18× | 1.84× / 0.91× | 0.46× / 0.23× |
| 27.2 kg (60 lb, the limit since 10:22 PM PT; the 15 kg row scaled by 27.2 / 15 = 1.813, estimate, not re-simulated) | 60.2 kg·cm | 121.7 kg·cm | 0.20× / 0.10× | 1.01× / 0.50× | 0.25× / 0.13× |

- **Old result:** within stall (3.1–3.9× two legs, 1.5–1.9× one leg) but below the 20 %-of-stall continuous figure (0.63–0.78× on two legs): a continuous stand failed (RMS rule: hold allowed 39–61 % of the time).
- **Fix (Craig-approved, t331u), cheapest conservative path first:**
  1. **Straighter stance:** knee flexion at or below the two-leg continuous-hold limit at the high mass, capped at 30°. S: target (−15, −212) mm = 29.95°, `firmware/include/config.h`. Per size: S 30.0°, M 24.0°, L 19.0°, HD 17.0° (`docs/sim/SIM_RESULTS.md` section 7 gives the targets in mm).
  2. **Passive spring assist:** extension spring and cord over a drum on the knee pin (`cad/knee_assist.scad`), 3.06 kg·cm (25 % of continuous) at the stance flexion; assumed spring rate 0.2 N/mm, part TBD.
  3. **Result at the base size:** two-leg hold 6.8–9.2 kg·cm = 1.33–1.80× of continuous (without the spring 1.00–1.24×); one leg 17.1–21.9 kg·cm = 2.79–3.58× of stall. Per size, high mass: one-leg stall S 2.92×, M 2.85×, L 2.86×, HD 2.85×; two-leg continuous 1.36–1.40×.
  4. **MX-106T (8.4 N·m at 12 V, 40.2 × 65.1 × 46 mm, 153 g, $589.90 vs $369.90 at the ROBOTIS shop; figures from Craig) is not needed:** the one-leg knee clears 1.5× at every size with the MX-64AT. No gear reduction or second MX-64 either.
- The XL430 would not work as a knee: 0.61–0.76× of stall on one leg at the new stance (1.25–1.55× on two legs only).
- `cad/femur_knee.scad` carries the MX-64 pocket (see above). Remaining weak spots (skin-on duty unquantified, spring adds a constant flexion load, a near-straight stance leaves little knee range for balance trim) are in `docs/overview/POLISH_NOTES.md`.

### Actuator cost (estimate; unit prices sourced 2026-12-09)

Prices from the ROBOTIS web shop ([XL430-W250-T](https://en.robotis.com/shop_en/item.php?it_id=902-0135-000) $23.90, 20–40 day lead time shown; [MX-64AT](https://en.robotis.com/shop_en/item.php?it_id=902-0098-000) $369.90, listed out of stock) and ROBOTIS America ([XL430](https://robotis.us/products/dynamixel-xl430-w250-t) $27.50, sold out; [MX-64AT](https://robotis.us/products/dynamixel-mx-64at) $425.39, sold out; RobotShop also lists the MX-64AT at $425.39 in stock). Quantity × unit price, before shipping and tax:

| Option (14 Dynamixel) | ROBOTIS web shop | ROBOTIS America | Meets knee / hip torque? |
| :--- | :--- | :--- | :--- |
| XL430-only: 14 × XL430 | 14 × $23.90 = **$334.60** | 14 × $27.50 = $385.00 | No: 0.4–1.1× of stall at the knee |
| MX-64-only: 14 × MX-64AT | 14 × $369.90 = **$5,178.60** | 14 × $425.39 = $5,955.46 | Yes within stall; 4 yaw joints oversized (+4 × 77.8 g) |
| **Recommended mix:** 10 × MX-64AT + 4 × XL430 | 10 × $369.90 + 4 × $23.90 = **$3,794.60** | 10 × $425.39 + 4 × $27.50 = $4,363.90 | Yes (split Craig-approved, t327u) |

- The mix costs $1,384.00 less than MX-64-only on the ROBOTIS web shop ($1,591.56 less at ROBOTIS America) and saves 4 × 77.8 g = 311 g.
- **Not in this comparison:** the Feetech servos (ST-3215-C018 × 4, STS3215 × 3, STS3032 × 50), the Dynamixel interface board and cables (the XL430 JST and MX-64 Molex connectors differ), converters, contactor, fuses, battery, SBC, skin material and resin. `docs/parts/BOM.md` (generated by `bom/build_bom.py`) prices them as a floor estimate with per-size totals, a requirement spec for every stand-in and guidance for every row still TBD; the lines above are only the Dynamixel and ROBOTIS comparison.
- Prices are a snapshot of one day; lead times and stock differ by seller.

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
| Mounts | 4 finger MCP clevises (slot 8.8 mm, arms 1.6 mm, pitch 13 mm) and the thumb CMC clevis (slot 10.8 mm) | big toe slot 11 mm and 4 lesser-toe slots 7 mm, 6 arms 1.5 mm, toe centers at x = 7, 17.5, 26, 34.5, 43 mm |
| Axle | one 51 mm tube through the four MCP clevises; one 14 mm tube for the thumb | one 48 mm tube through all six arms and five toes |
| Sheath seats (Ø2.1 mm for the 2 mm OD sheath) | 30: 6 per digit (3 columns × 2 rows at 3.2 mm pitch), 6 mm deep, at the wrist face | 10: 2 per toe, 6 mm deep, at the heel face |
| Line channels (Ø1.2) | seat to finger channel columns (x offsets −1.7, 0, +1.7 mm, rows at 0.2 and 0.8 of depth), slanted about 4° for the fingers and about 6° for the thumb | seat to toe channel rows (z = 1.8, 7.2 mm), under 1° |
| Wire tunnel | Ø1.5 mm per digit, wrist face to slot, continues into the finger tunnel through the pin cross-hole | same, one per toe |
| Assumed lengths | wrist face to MCP axis 36 mm; wrist face to CMC axis 26 mm | heel face to MTP axis 30 mm |

- **Interference check (CGAL intersection, run once, not in CI).** Palm with the proximal phalanx from `finger_joint.scad` at 0°, 45° and ±95° of rotation about the MCP axis (the sign convention of the flex direction was not checked, so both signs were run at 95°): empty intersection. Forefoot with the big toe (0°, 75° and −50°, i.e. ROM + 5°) and a lesser toe (±45°): empty. A control with the part shifted 1 mm sideways gave a non-empty intersection, so the test can detect overlap.
- **Consistency.** `test/mechanical/test_cad_consistency.py` checks the constants repeated across palm, forefoot, finger and toe files, and that all four use the same pin stock. CAD asserts check the seat-to-tunnel, seat-to-face, seat-to-seat and pin-bore-to-channel gaps against the 0.5 mm part clearance.
- **Ankle coupling.** The toe sheaths end in the forefoot and the sheath is continuous through the ankle. A sheath fixed at both ends does not change the line length when it bends, to first order, so the ankle does not move the toes in this design. Friction and the bend limit of the sheath are Phase 3 items.
- **Not drawn:** the wrist joint and forearm interface (the palm's wrist face is flat), the ankle and heel interface, opposition of the thumb (the CMC axis is parallel to the finger axes, V1 locked DoF), and any cable clamp for the sheaths (the seats rely on the printed bore; add a set screw or glue if a bench pull test shows slip).
- **Line-channel spacing.** Adjacent line channels in the finger were 0.4 mm apart (columns 1.6 mm, channel Ø1.2 mm). `tendon_col` in `finger_joint.scad` is now 1.7 mm (0.5 mm wall, the part-clearance value, a print-wall assumption). Finger volume is unchanged to 0.01 cm³.

### Hollow pivot pins and wire path (2026-12-09)

All pivots now use stock hollow stainless pins instead of solid pins or bolts. Each pin has a diametral cross-hole at mid-length on the axis of the neutral-axis wire tunnel, so sensor wires pass straight through the pivot with no bend over a corner.

| Joint | Pin stock | OD | ID | Wall | Cross-hole | Bore in part | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Toes, fingers, thumb (all) | 304 stainless hypodermic, gauge 13 regular wall | 2.41 mm | 1.80 mm | 0.305 mm | Ø1.4 mm | running 2.56 mm; fixed 2.46 mm | [New England Small Tube, metric hypodermic chart](https://nesmalltube.com/wp-content/uploads/2025/06/Metric_Chart_Web.pdf) (13 RW: OD 2.41, wall 0.305, ID 1.80) |
| Knee (femur clevis), S and M | 304 stainless seamless tube, 5/16 in OD × 0.065 in wall, annealed | 7.9375 mm | 4.6355 mm | 1.651 mm | Ø2.4 mm | fixed 7.99 mm | [Speedy Metals item 4464](https://speedymetals.com/p-4464-516-od-x-0065-wall-tube-304-stainless-steel-annealed.aspx), [U.S. Plastic Corp item 32948](https://www.usplastic.com/catalog/item.aspx?itemid=171743) (ASTM A269 / A213) |
| Knee (femur clevis), L and HD | 304 stainless seamless tube, 3/8 in OD × 0.065 in wall, annealed | 9.525 mm | 6.223 mm | 1.651 mm | Ø2.4 mm | fixed 9.575 mm | [Speedy Metals item 4468](https://www.speedymetals.com/p-4468-38-od-x-0065-wall-tube-304-stainless-steel-annealed.aspx) (L moved from 5/16 in to 3/8 in, Craig, 2026-12-09 10:59 PM PT) |

- Same sizes appear on the Component Supply Company chart (hypodermictubes.com; page not re-opened when this was committed) and the [Connecticut Hypodermics chart](https://connhypo.com/custom-products/tubing-chart) (inch sizes). Bison lists standard hypodermic tube as T304/316 full-hard ([Bison Stainless Tube](https://bisonstainlesstube.com/standard-hypodermic-tubing/)). Supplier stock and lengths were not checked; a 1.4 mm cross-hole is drilled by the builder.
- **Fit (assumption, tune on a test print).** Pin fixed in the clevis arms: bore = OD + 0.05 mm (glued). Part that turns on the pin: bore = OD + 0.15 mm. The 0.5 mm Formlabs clearance applies between printed parts, not to a pin bore.
- **Upsized pins.** Toes and fingers go from Ø2.0 to Ø2.41 (the 2.0 mm solid pin could not carry a wire). The knee went from a 4 mm bolt to a 5.15 mm hypodermic tube (the 3.76 mm tube at the same cross-hole stressed to about 1,285 MPa (estimate) under 110 N), and then, with the heavier skin-on mass and 3 × weight, to a 7.94 mm stainless tube: the 5.15 mm tube (6 RW, the largest size on the chart) reaches about 707 MPa at the cross-hole under 259 N (3 × 8.79 kg), against a 304 yield of about 215–234 MPa. The lesser toe depth goes from 7 to 9 mm so the bigger bore keeps 0.5 mm from the tendon channels and all five toe axes sit on one line.
- **Wall check (estimate).** Wall 0.305 mm (toe/finger) and 1.65 mm (knee). With the cross-hole, a beam estimate with the load along the bone axis (the hole sits on the outer fiber) gives about 287 MPa for a 21 N tendon reaction on a 12 mm span (toes and fingers) and, for the knee, about 74 MPa for 259 N (3 × 8.79 kg, the high skin-on estimate) on 27 mm with the 7.94 mm tube; yield of 304 tube is about 34,000 psi = 234 MPa ([Metals Depot](https://www.metalsdepot.com/stainless-steel-products/stainless-steel-round-tube)), a 3.2× margin on this static estimate. Loaded across the hole (vertical) it is 128 MPa at 36 N (toe); the knee tube across the hole is lower than along it. For comparison, general-purpose annealed 304 is about 215 MPa yield; full-hard tube is higher, but I did not find a figure for this tube. **Flag:** this is thin. The numbers are a hand beam estimate, not a test. Bench-test one pin before relying on it; if it bends, use the next size up (finger/toe 12 RW 2.77/2.16 needs 0.3 mm more depth).
- **Wire (cited).** Alpha Wire 2840/7, 32 AWG 7/40 silver-plated copper, PTFE insulation, nominal OD 0.559 mm (0.022 in) ([Alpha Wire 2840/7](https://www.alphawire.com/products/wire/hook-up-wire/premium/2840_7)).
- **Conductor count: TBD.** Sensor type is not chosen. Toe and finger path sized for 4 conductors (bundle 0.559 × (1 + √2) = 1.35 mm): tunnel Ø1.5, pin ID 1.80, cross-hole Ø1.4. Knee path sized for about 12 (cross-hole Ø2.4, pin ID 4.64, tunnel Ø7). The CAD asserts the 1.35 mm bundle fits in the tunnel, pin ID and cross-hole.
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

### Size variants S / M / L / HD (Phase 4, 2026-12-09)

- **One master, one scale parameter.** `cad/unit1_master.scad` holds the variant table and draws the leg segment (femur and knee clevis) for any variant: `openscad -D 'variant="M"' -o femur_M.stl cad/unit1_master.scad`. `part="hip_block"` / `"shoulder_block"` draws the stacked servo blocks. All four variants render with `openscad --hardwarnings`; the S femur is identical to `cad/femur_knee.scad` (47.68 cm³, a test checks the constants).
- **What scales with s:** link length, bar depth, spar wall, wire tunnel, clevis slot, arms and length. **What does not:** servo pockets (MX-64AT knee pocket 41.2 × 62.1 × 18 mm in every variant), the servo blocks, servo count. Pockets step only between real servo classes; no larger sourced class than the MX-64AT is in the repo, so the knee stays on it in all four (Phase 5 sim checks the torque).
- **S = the base size** (110 mm links, H ≈ 449 mm, the bottom of the locked 450–600 mm class). M and L stay inside the class. **HD (Heavy-Duty)** is the L geometry with spar walls × 1.5, a deeper bar (× 1.25), the 3/8 × 0.065 in 304 knee pin (Speedy Metals 4468, OD 9.525 / ID 6.223 mm) and the Heavy skin class. Resin stays the material in all four; carbon-fiber spar inserts for HD are an approved option only, not drawn (`docs/overview/SYSTEMS_SPEC.md` 14 d).
- **Mass scaling (estimates, as labeled in `sim/variants.py`):** femur from each render; tibia, upper arm and forearm by the same femur ratio; toes, fingers, palms, forefeet and undrawn structure × s³ (undrawn × 1.5 for HD); sheaths, tendon lines and harness copper × s; skin by H² and class; servos, battery (4S1P 5.0 Ah), PCM (429 g), SBC, converters and the other guess lines fixed. Variant totals use the stacked block volume (120.57 cm³) and each variant's own height, so S (7.25–8.60 kg) differs from the base budget (7.25–8.95 kg, skin over 0.45–0.60 m).

<!-- VARIANTS:BEGIN (generated by sim/variants.py) -->

| Variant | Scale s | Link (mm) | Height H (mm) | Spar wall (mm) | Bar W × D (mm) | Wire tunnel (mm) | Clevis W (mm) | Knee servo pocket (mm) | Knee pin, 304 tube | Femur (cm³) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 1.00 | 110.0 | 449 | 3.40 | 48.00 × 22.00 | 7.00 | 31.00 | 41.2 × 62.1 × 18 (MX-64AT, all) | 5/16 × 0.065 in (Speedy Metals 4464) | 47.68 |
| M | 1.15 | 126.5 | 516 | 3.91 | 49.02 × 25.30 | 8.05 | 35.65 | 41.2 × 62.1 × 18 (MX-64AT, all) | 5/16 × 0.065 in (Speedy Metals 4464) | 81.26 |
| L | 1.30 | 143.0 | 584 | 4.42 | 50.04 × 28.60 | 9.10 | 40.30 | 41.2 × 62.1 × 18 (MX-64AT, all) | 3/8 × 0.065 in (Speedy Metals 4468) | 120.68 |
| HD | 1.30 | 143.0 | 584 | 6.63 | 54.46 × 35.75 | 9.10 | 45.50 | 41.2 × 62.1 × 18 (MX-64AT, all) | 3/8 × 0.065 in (Speedy Metals 4468) | 184.56 |
| HD-S | 1.075 | 118.25 | 483 | 5.48 | 52.17 × 29.56 | 7.53 | 37.63 | 41.2 × 62.1 × 18 (MX-64AT, all) | 3/8 × 0.065 in (Speedy Metals 4468) | 104.36 |
| HD-M | 1.225 | 134.75 | 550 | 6.25 | 53.70 × 33.69 | 8.58 | 42.88 | 41.2 × 62.1 × 18 (MX-64AT, all) | 3/8 × 0.065 in (Speedy Metals 4468) | 155.59 |

Skin weight classes (Dragon Skin 10, 1.07 g/cm³; area 0.122 m² at H 450 mm, scaled by H²), grams:

| Variant | Light (2.0 mm) | Standard (3 mm + 5 mm patches, 3.4 mm avg) | Heavy (5.0 mm) | Paired class |
| :--- | :--- | :--- | :--- | :--- |
| S | 260 | 442 | 650 | Standard |
| M | 343 | 583 | 858 | Standard |
| L | 440 | 747 | 1099 | Standard |
| HD | 440 | 747 | 1099 | Heavy |
| HD-S | 301 | 511 | 752 | Heavy |
| HD-M | 390 | 663 | 975 | Heavy |

Skin-on total mass per variant with its paired skin (kg, low–high; budget lines as in `docs/overview/SYSTEMS_SPEC.md` section 12, scaled as labeled in `sim/variants.py`):

| Variant | Total (kg) | Headroom to 40.82 kg (kg) | Printed frame (g) |
| :--- | :--- | :--- | :--- |
| S | 7.25–8.60 | 32.22–33.57 | 1131 |
| M | 7.97–9.48 | 31.34–32.85 | 1493 |
| L | 8.81–10.51 | 30.31–32.01 | 1928 |
| HD | 9.84–11.75 | 29.07–30.98 | 2472 |
| HD-S | 8.26–9.81 | 31.01–32.56 | 1650 |
| HD-M | 9.27–11.05 | 29.77–31.55 | 2173 |

Torso volume (gross box 0.288 H × 0.259 H × 70 s mm; torso contents after the S and M move of battery and converters to the pelvis, list below) and hip / shoulder block width (two stacked blocks 94.4 mm; stack height 129.5 mm):

| Variant | Torso gross (cm³) | Fill | Torso | Hip width 0.191 H (mm) | Hip blocks | Shoulder width 0.259 H (mm) | Shoulder blocks | Torso height 0.288 H vs stack |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 1053 | 110–115 % | FAIL | 85.8 | FAIL (+8.6 mm) | 116.3 | PASS | 129.3 vs 129.5 FAIL |
| M | 1599 | 72–76 % | PASS | 98.6 | PASS | 133.6 | PASS | 148.6 vs 129.5 PASS |
| L | 2315 | 62–70 % | PASS | 111.5 | PASS | 151.3 | PASS | 168.2 vs 129.5 PASS |
| HD | 2315 | 62–70 % | PASS | 111.5 | PASS | 151.3 | PASS | 168.2 vs 129.5 PASS |
| HD-S | 1309 | 88–92 % | PASS | 92.3 | FAIL (+2.1 mm) | 125.1 | PASS | 139.1 vs 129.5 PASS |
| HD-M | 1935 | 60–62 % | PASS | 105.0 | PASS | 142.5 | PASS | 158.4 vs 129.5 PASS |

S pelvis (battery and converters, 266–408 cm³ as guessed): footprint 0.191 H × 70 s = 6003 mm² (85.8 × 70.0 mm) needs 44–68 mm of pelvis height; the pelvis height is not drawn (TBD). Torso contents without them: 1158–1208 cm³ against 1053 cm³ gross.

M pelvis (battery and converters, 266–408 cm³ as guessed): footprint 0.191 H × 70 s = 7934 mm² (98.6 × 80.5 mm) needs 34–51 mm of pelvis height; the pelvis height is not drawn (TBD). Torso contents without them: 1158–1208 cm³ against 1599 cm³ gross.

HD-S pelvis (battery and converters, 266–408 cm³ as guessed): footprint 0.191 H × 70 s = 6942 mm² (92.3 × 75.2 mm) needs 38–59 mm of pelvis height; the pelvis height is not drawn (TBD). Torso contents without them: 1158–1208 cm³ against 1309 cm³ gross.

HD-M pelvis (battery and converters, 266–408 cm³ as guessed): footprint 0.191 H × 70 s = 9008 mm² (105.0 × 85.8 mm) needs 30–45 mm of pelvis height; the pelvis height is not drawn (TBD). Torso contents without them: 1158–1208 cm³ against 1935 cm³ gross.

With the selected parts instead of these guesses the battery and electrical set is 2,564 cm³ at S and M (2,754 with the DALY BMS, replaced by the 56 cm³ TinyBMS at 11:11 PM PT) and does not fit (contactor and fuse blocks; the TinyBMS stands in the pelvis slot; `bom/pelvis_packaging.py`, `docs/overview/SYSTEMS_SPEC.md` section 14 item i).

Torso contents (cm³, low–high): Hand servo pack (30 STS3032) 480–480 (SCALE.md, Arms); PCM brick 429 g 466–466 (429 g / 0.92 g/cm3); Battery 4S1P 5.0 Ah, 72 Wh 206–288 (estimate: 250-350 Wh/L, pack not selected); SBC (Jetson-class dev kit) 166–166 (SYSTEMS_SPEC section 6); Converters, fuses, kill switch, BMS 60–120 (guess, parts not selected); Chest speakers 30–80 (guess, parts not selected); Torso fan 40 x 40 x 10 mm 16–16 (assumed size).

<!-- VARIANTS:END -->

Phase 5 sim on all four variants: `docs/sim/SIM_RESULTS.md` section 7. Build steps, metal parts and the printable dock: `docs/build/FAB_GUIDE.md`.

#### Hip and shoulder block width (conflict k)

- The side-by-side blocks of commit G were 123.9 mm wide: two hips need 247.8 mm against a human hip width of 0.191 H = 86–112 mm. FAIL in every variant. **Replaced (Craig-approved, t331u)** by the stacked layout in `hip_block.scad`, `shoulder_block.scad` and the master (`servo_cluster.scad` is stack-only now).
- **Stacked layout:** the three pockets stack vertically, each servo slides in from the +Y end and a cover plate (not drawn) closes it. 47.2 × 65.1 × 129.5 mm, 120.57 cm³ (+6.78 cm³ per block, +32.5 g for four), render-checked with `--hardwarnings`. Two blocks need 94.4 mm: hips PASS for M, L and HD, **FAIL by 8.6 mm at S (flagged for review)**; shoulders PASS in all four. At S the 129.5 mm stack is 0.2 mm taller than the 129.3 mm shoulder-to-hip height (flagged).

#### Torso volume (conflict i)

- Torso contents are 1,424–1,616 cm³ (list below; battery, converters and speakers are estimates). **Craig-approved (t331u): at S the battery and converters (266–408 cm³) move to the pelvis.** That leaves 1,158–1,208 cm³ in the S torso against 1,053 cm³ gross: **still 110–115 % full (flagged)**. **Craig-approved 2026-12-09 10:40 PM PT: M does the same**, which brings the M torso from 89–101 % to 72–76 % (1,158–1,208 of 1,599 cm³). L and HD stay at 62–70 %.
- With these guesses the S pelvis needs 44–68 mm of height (85.8 × 70 mm footprint) and the M pelvis 34–51 mm (98.6 × 80.5 mm); the pelvis height is not drawn (TBD).
- **Flag (2026-12-09): the guesses are far too small for the selected parts.** The selected battery and electrical set was 2,754 cm³ at S and M and 2,969 cm³ at L and HD (DALY BMS 245, contactor 327, five Blue Sea 5028 blocks 1,508 cm³); after Craig's 11:11 PM PT BMS pick (TinyBMS 56 cm³, standing in the pelvis slot) it is 2,564 cm³ at S and M and 2,779 cm³ at L and HD. The DALY (176.7 mm long) fitted no torso or pelvis in any orientation; with the real parts every torso is 170–289 % full. The packaging check with part boxes is `bom/pelvis_packaging.py` (block in `docs/overview/SYSTEMS_SPEC.md` section 14 item i); the fix is a design trade-off for Craig (`docs/DECISIONS.md`).

## Archived envelope (docs only)

`retired/superseded/docs/FRAME.md` still describes a 160–168 cm, 8–14 kg protocol-droid coupon.
That is **not** what `firmware/` compiles.
Do not mix those mass/height numbers into `config.h`.

## Not this repo

DittoBot 25 mm voxel latch lives in `Triforceninja420/DittoBot`.
Do not paste EPM / 40 N coupon numbers here.
