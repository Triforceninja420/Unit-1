# SPEC_SHEET.md — Unit-1 one-page spec sheet (2026-12-09)

Design values and estimates from the repo; nothing measured yet. Status tags: **Craig-decided**, **Craig-approved** (t327u or t331u), **TBD** (part or value not selected). Weak spots: `POLISH_NOTES.md`.

**Related documents:** `README.md` (overview and quick links) · `BUILDERS_GUIDE.md` (order of work and bring-up gates) · `BENCH_PROCEDURES.md` (measurements for the open items) · `FAB_GUIDE.md` (print and assembly) · `BOM.md` (parts and prices) · `SYSTEMS_SPEC.md` (power, battery, brain, thermals, skin, dock) · `SCALE.md` (sizes and servos) · `SIM_RESULTS.md` · `pinout.md` (pins and servo IDs) · `DECISIONS.md` and `LOCKS.md` (what is decided).

| Item | Value | Status / source |
| :--- | :--- | :--- |
| Class | 450–600 mm articulated biped endoskeleton, skin-on operating condition | Craig-decided (t319u) |
| Variants | S 449 mm / M 516 mm / L 584 mm / HD (Heavy-Duty) 584 mm (scale 1.00 / 1.15 / 1.30 / 1.30, walls × 1.5) | Craig-approved (t331u); `SCALE.md` |
| Mass limit | ≤ 15 kg | Craig-decided (t320u) |
| Skin-on mass (est.) | base budget 7.25–8.95 kg; S 7.25–8.60, M 7.97–9.48, L 8.81–10.51, HD 9.84–11.75 kg | `SYSTEMS_SPEC.md` 12, `SCALE.md` |
| Frame DoF | 66 (67 with V1.1 head yaw) + 4 face servos | locked |
| Servos | 71: 10 MX-64AT + 4 XL430 (12 V), 4 ST-3215-C018 ankles (12 V), 3 STS3215 (6 V), 50 STS3032 (6 V) | tiers Craig-approved (t327u); neck tilt and face servos Craig-approved (t331u) |
| Dynamixel cost | $3,794.60 (ROBOTIS web shop snapshot) | Craig-approved (t327u) |
| Bill of materials (floor estimate, 2026-12-09; excludes shipping, tax, tools, molds, printers) | S $8,202.21 / M $8,290.79 / L $8,391.16 / HD $8,493.03 (pro-rata subtotal); stand-ins and TBD rows labeled | `BOM.md` (generated), `BUILDERS_GUIDE.md` |
| Power | 4S1P 5.0 Ah LiPo, 72 Wh; 12 V servo rail at 11.5 V (4 branches, worst case 11.96 V ≤ 12.0 V), 6 V rail (5 branches), 12.0 V SBC branch (Jetson dev-kit jack 9–20 V, 4.2 A max); one converter per branch, none paralleled; every fuse a standard rating ≤ 20 A, stall-sum bounds 57.4 A (12 V), 67.5 A (6 V) | rail split Craig-approved (t327u); branch converters, fuses and SBC supply Craig-approved (voice call 2026-12-09); parts STAND-IN, not selected |
| E-stop | physical kill switch on the battery main feed, independent of firmware and all three data lines | Craig's spec item 8; implementation Craig-approved (t331u) |
| Controllers | ESP32-S3 motion controller, 100 Hz, three UARTs (two Feetech STS buses, one Dynamixel MX(2.0) line); Jetson-class SBC for inference, LOCAL / TRAVEL profiles (LOCAL at power-up) | UARTs Craig-approved; SBC stand-in (Orin Nano Super Developer Kit), Dynamixel buffer (SN74LVC2G241) and camera (Arducam IMX219) are Jade's call, for review (`DECISIONS.md`) |
| Stance | knee flexion 29.95° at S, target (−15, −212) mm (was 48.5°); M 24.0°, L 19.0°, HD 17.0° | Craig-approved (t331u) |
| Knee | MX-64AT in all sizes; passive spring assist 3.06 kg·cm at the stance (`cad/knee_assist.scad`); 5/16 × 0.065 in 304 tube pin (3/8 in on HD), 75 MPa at 263 N vs 234 MPa yield | pin Craig-approved (t327u); assist, HD pin Craig-approved (t331u) |
| Knee sim (base size) | two legs 6.8–9.2 kg·cm servo torque = 9.00–6.65× of stall, 1.80–1.33× of continuous; one leg 2.79–3.58× of stall | Phase 3 re-run |
| Knee sim (variants, one leg, high mass) | S 2.92×, M 2.85×, L 2.86×, HD 2.85× of stall; two-leg continuous 1.36–1.40× | Phase 5 re-run; MX-106T not needed |
| Thermal | PCM brick 429 g (PureTemp 37) primary, vents secondary, fan tertiary; 30 min scene: 34.1–37.6 min across all variants | PCM mass Craig-approved (t331u) |
| Runtime (standing, est.) | 49.0–55.9 min (base); 44.7–50.5 min (HD) | Phase 3 / 5 sim |
| Hip / shoulder blocks | stacked, 47.2 × 65.1 × 129.5 mm, 120.57 cm³; hips 8.6 mm over the hip width at S | Craig-approved (t331u); S flagged |
| Tendons | one take-up spring per closed loop (40), 16 mm stroke; elbow sheath compensation in firmware | Craig-approved (t331u) |
| Skin | Dragon Skin 10, 3 mm with 5 mm patches (Standard); Light 2.0 mm and Heavy 5.0 mm classes | Standard Craig-approved (t327u); classes and pairings Craig-approved (t331u) |
| Skin mount | 40 snap points, D42-class magnets + 10 × 1 mm steel discs | Craig-approved (t331u) |
| Dock | vertical standing dock, spine contacts, magnets, IR beacon; printable, `cad/dock.scad`; hand-placed docking | Craig's spec item 1; Craig-approved (t331u) |
| Firmware lock | open-loop stand + IMU PD trim; not a walk | locked |
| Open | S torso fill (110–115 %), tibia / forearm CAD, unselected parts, frozen-item-2 rewording | `POLISH_NOTES.md`, `DECISIONS.md` |
