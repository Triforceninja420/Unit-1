# Unit-1 — spec sheet (one page, 2026-12-09)

Design values and estimates from the repo; nothing measured yet. Status tags: **Craig-decided**, **Craig-approved**, **PROPOSED** (needs Craig sign-off), **TBD**.

| Item | Value | Status / source |
| :--- | :--- | :--- |
| Class | 450–600 mm articulated biped endoskeleton, skin-on operating condition | Craig-decided (t319u) |
| Variants | S 449 mm / M 516 mm / L 584 mm / Heavy-Duty 584 mm (scale 1.00 / 1.15 / 1.30 / 1.30, walls × 1.5) | variant split PROPOSED; `SCALE.md` |
| Mass limit | ≤ 15 kg | Craig-decided (t320u) |
| Skin-on mass (est.) | base budget 7.17–8.79 kg; S 7.20–8.47, M 7.91–9.34, L 8.74–10.35, HD 9.77–11.59 kg | `SYSTEMS_SPEC.md` 12, `SCALE.md` |
| Frame DoF | 66 (67 with V1.1 head yaw) + 4 face servos | locked |
| Servos | 71: 10 MX-64AT + 4 XL430 (12 V), 4 ST-3215-C018 ankles (12 V), 3 STS3215 (6 V), 50 STS3032 (6 V) | tiers Craig-approved (t327u); neck tilt and face servos PROPOSED |
| Dynamixel cost | $3,794.60 (ROBOTIS web shop snapshot) | Craig-approved |
| Power | 4S1P 5.0 Ah LiPo, 72 Wh; 12 V rail at 11.5 V, 6 V rail; stall-sum bounds 57.4 A (12 V), 67.5 A (6 V) | Craig-approved |
| E-stop | physical kill switch on the battery main feed, independent of firmware and all three data lines | Craig's spec item 8 |
| Controllers | ESP32-S3 motion controller, 100 Hz, three UARTs (Feetech bus, Dynamixel MX(2.0), third line); Jetson-class SBC for inference, LOCAL / TRAVEL profiles | UARTs Craig-approved; SBC part TBD |
| Knee | MX-64AT; 5/16 × 0.065 in 304 tube pin (3/8 in on HD), 74 MPa at 259 N vs 234 MPa yield | pin Craig-approved; HD pin PROPOSED |
| Knee sim (base size) | two legs 15.5–19.1 kg·cm = 3.95–3.20× of stall, 0.79–0.64× of continuous; **continuous stand FAIL** | Phase 3; fixes PROPOSED |
| Knee sim (variants, one leg, high mass) | S 1.63×, M 1.28×, L 1.02×, HD 0.91× of stall | Phase 5; second knee servo PROPOSED for L / HD |
| Thermal | PCM brick 429 g (PureTemp 37) primary, vents secondary, fan tertiary; 30 min scene: 31.2–36.3 min across all variants | PCM mass PROPOSED |
| Runtime (standing, est.) | 40.2–45.9 min (base); 30.0–34.1 min (HD) | Phase 3 / 5 sim |
| Skin | Dragon Skin 10, 3 mm with 5 mm patches (Standard); Light 2.0 mm and Heavy 5.0 mm classes | Standard Craig-approved; classes and pairings PROPOSED |
| Skin mount | 40 snap points, D42-class magnets + 10 × 1 mm steel discs | PROPOSED |
| Dock | vertical standing dock, spine contacts, magnets, IR beacon; printable, `cad/dock.scad` | Craig's spec item 1; PETG print PROPOSED |
| Firmware lock | open-loop stand + IMU PD trim; not a walk | locked |
| Open | hip / shoulder block width (stacked layout PROPOSED), torso volume at S, tendon loop take-up, elbow sheath lost motion, tibia / forearm CAD, unselected parts | `DECISIONS.md` |
