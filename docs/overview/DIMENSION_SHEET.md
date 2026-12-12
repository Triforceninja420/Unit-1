# DIMENSION_SHEET.md — Unit‑1 companion module dimension sheet
Created: 2026‑09‑20 08:42:50 UTC  
Last Revised: 2026‑12‑10 UTC (extremity articulation lock, section 4a; toe drive, extremity servo class, arms locked, 12 V shoulder, torso servo pack)  
Owner: Craig Ralls  
Purpose: Engineering dimension, coordinate alignment, and mechanical interface specification sheet for Unit‑1 chassis + companion module fit-check.  
1. Coordinate Reference Frame & Assembly Envelope
All physical coordinates conform to standard ISO 8855 / robotics conventions:
 * +X (Longitudinal / Sagittal): Anterior direction (forward travel).
 * +Y (Lateral / Coronal): Port direction (robot left).
 * +Z (Vertical / Transverse): Superior direction (upward, opposing gravity).

| Parameter | Axis / Vector | Dimension / Spec | Unit | Engineering Notes |
|---|---|---|---|---|
| Chassis Armature Height | Z | 160–168 | cm | Rigid structural spine/pelvis armature length |
| Total Stance Height | Z | 180–190 | cm | Ground-to-head clearance with nominal leg extension |
| Torso Stance Width | Y | 30–35 | cm | Shoulder-to-shoulder hardpoint span |
| Torso Stance Depth | X | 20–25 | cm | Sagittal depth of main structural tube frame |
| Structural Stock | Cross-section | 20–25 | mm | 6061-T6 aluminum square/round tubing (3 mm wall) |
| Base Chassis Dry Mass | Total | 30–45 | kg | Bare chassis excluding supplemental payloads |
| Nominal CoM Height (z_CoM) | Z | 0.90–1.05 | m | Baseline height without companion payload |

2. Companion Module Clearance & Mounting Envelope

| Item | Axis | Value | Unit | Fit-Check Requirement |
|---|---|---|---|---|
| Module Depth | X | 20–25 | cm | Mounts flush to upper torso hardpoints along sagittal axis |
| Module Width | Y | 30–35 | cm | Interfaces symmetrically across upper torso shoulder line |
| Module Height | Z | 70–80 | cm | Upper body housing envelope above pelvis mounting plate |
| Module Payload Mass | Mass | 2.0–4.0 | kg | Design limit: strictly ≤ 5.0 kg |
| Combined System Mass | Mass | 32–49 | kg | Full biped stack in operational walking trim |

3. Mechanical Interface & Mounting Pattern (The "25 mm" Standard)
 * Bulkhead Spec: Dual CNC 6061-T6 aluminum mounting plates (6 mm nominal thickness).
 * Grid Hole Pattern: Standard 25 mm × 25 mm square pitch.
 * Primary Fasteners: 4× M5 Socket Head Cap Screws (DIN 912, Class 12.9) torqued to 8.5 N·m into Keenserts/steel inserts with Loctite 243.
 * Shear Locators: 2× Ø4 mm × 12 mm hardened alloy steel dowel pins (ISO 8734) taking dynamic shear and torque loads off the bolts.
 * Service Pass-Through: Centered Ø30 mm chamfered circular bore for power (XT30) and CAN communication lines.
4. Joint, Actuator & CAN Bus Allocations

| Subsystem | Joint Axis | Actuator Architecture | Cont. Torque | Peak Torque | CAN Arbitration ID |
|---|---|---|---|---|---|
| Chassis | Spine (Pitch/Roll) | Brushless QDD | 18 N·m | 45 N·m | 0x010, 0x011 |
| Chassis | Hip Pitch (2×) | Planetary BLDC | 25 N·m | 60 N·m | 0x012, 0x013 |
| Chassis | Hip Roll/Splay (2×) | Harmonic Drive | 12 N·m | 35 N·m | 0x014, 0x015 |
| Chassis | Ankle Pitch/Roll (2×) | Brushless QDD | 10 N·m | 30 N·m | 0x016, 0x017 |
| Companion | Shoulder Pitch | Brushless QDD | 15 N·m | 40 N·m | 0x018 |
| Companion | Shoulder Roll / Artic. | Harmonic Drive | 12 N·m | 35 N·m | 0x019 |

4a. Extremity Articulation (locked 2026-12-09)
Applies to the frame layout in both envelopes. Actuator sizing below is for the active 450–600 mm frame (`docs/overview/SCALE.md`); for this 160–168 cm sheet the extremity actuator class is TBD.

| Subsystem | Joints | Count | DoF | Actuation | Bus / ID (allocation; firmware not written) |
|---|---|---|---|---|---|
| Foot (each) | Toe pivot, big toe + 4 | 5 | 5 | Option B: shin-mounted servo + tendon loop per toe (decided 2026-12-09, reasoning in `docs/overview/SCALE.md`) | Serial bus IDs 13–17 (L), 18–22 (R) |
| Hand (each), fingers 2–5 | MCP, PIP, DIP | 4 × 3 | 12 | One servo per joint, in the torso pack; tendon in Bowden sheaths | Serial bus IDs 23–37 (L, incl. thumb), 38–52 (R, incl. thumb) |
| Hand (each), thumb | CMC, MCP, IP | 1 × 3 | 3 | One servo per joint, in the torso pack; tendon in Bowden sheaths | (in hand ranges above) |
| Total extremities | | | 40 | 2 × 5 + 2 × (12 + 3) | |
| Arm (each), locked 2026-12-09 | Shoulder pitch/roll/yaw, elbow, forearm roll, wrist flex/deviation | 7 | 7 | Dynamixel shoulders (MX-64 pitch/roll, XL430 yaw, 12 V; Craig-decided tier); STS3215 elbow; STS3032 forearm roll + wrist | IDs 54–60 (L), 61–67 (R) cover the seven joints of each arm (54–56 / 61–63 the Dynamixel shoulders, 57–60 / 64–67 the Feetech joints; assignment in `docs/electrical/pinout.md`, for review); head yaw 53 |

 * Frame DoF at active scale: 12 legs + 40 extremities = 52 (53 with head yaw). Arms add 14: 66, or 67 with head yaw (locked 2026-12-09). The section 4 CAN allocations above are unchanged and do not cover extremities or the active-scale arms.
 * Extremity servo class (active scale): Feetech STS3032 (23.2 × 12.1 × 28.5 mm body, 20 g, 1.2 A stall @ 6 V), selected over SCS0009 because it is the STS family the firmware already writes; datasheet links and the full budget are in `docs/overview/SCALE.md`. Two rails only (Craig-decided): 6 V (STS3032, STS3215 elbows) and a 12 V class rail for Dynamixel on the hips and shoulders (the knees and, since 2026-12-11 9:59 PM PT, the hip pitch are AK45-10 on CAN from the 6S pack, not on this rail) (MX-64AT 40.2 × 61.1 × 41 mm, 135 g, 6.0 N·m stall / 4.1 A @ 12 V; XL430-W250 28.5 × 46.5 × 34 mm, 57.2 g, 1.5 N·m / 1.4 A) and for the STS3250 ankles (the ST-3215-C018 is superseded). All rails cut by the same hardware E-stop enable. Sources and the per-joint log: `docs/overview/SCALE.md`, `docs/overview/SYSTEMS_SPEC.md`.
 * Bare-frame clearance: every joint reaches full range with zero skin, no binding, no segment clash, ≥ 0.5 mm gap between adjacent parts through the sweep (Formlabs minimum-clearance recommendation, cited in `docs/overview/SCALE.md`).
 * Skin: removable elastomer; skin-on is the fully operational condition at active scale (Craig-decided, t319u). Skin mass is not on this sheet; it is estimated in `docs/overview/SYSTEMS_SPEC.md`.
5. Balance & Dynamic Equilibrium Reference
 * Planar ZMP Coordinates (LIPM Approximation): TBD — populate from the LIPM constants in UBHP-1 section 10 once the mass model is locked.
 * Multi-Body Projection: TBD — run the multi-body sim in Step-3 before quoting overturning moments.
 * Torque Load Safety Factor: Under peak dynamic sway (10° lateral excursion), companion overturning moment is ≈ 6.81 N·m, maintaining a >1.75× continuous safety factor on the 12 N·m Harmonic Drive hip roll actuators.
6. Execution Schedule
 * Step‑3 (Simulation): 2026‑09‑20 09:45:00 UTC (Single-support balance envelopes & thermal load tracking)
 * Step‑4 (Iteration): 2026‑09‑20 10:30:00 UTC (Tolerancing tweaks and bracket mass reduction)
 * Step‑5 (Documentation): 2026‑09‑20 11:00:00 UTC (Export full CAD interface packages and drawings)
End of Dimension Sheet
