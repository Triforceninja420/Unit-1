# SPEC_SHEET.md — Unit-1 one-page spec sheet (2026-12-09)

Design values and estimates from the repo; nothing measured yet. Status tags: **Craig-decided**, **Craig-approved** (t327u or t331u), **TBD** (part or value not selected). Weak spots: `POLISH_NOTES.md`.

**Related documents:** `README.md` (overview and quick links) · `BUILDERS_GUIDE.md` (order of work and bring-up gates) · `BENCH_PROCEDURES.md` (measurements for the open items) · `FAB_GUIDE.md` (print and assembly) · `BOM.md` (parts and prices) · `SYSTEMS_SPEC.md` (power, battery, brain, thermals, skin, dock) · `SCALE.md` (sizes and servos) · `SIM_RESULTS.md` · `pinout.md` (pins and servo IDs) · `DECISIONS.md` and `LOCKS.md` (what is decided).

| Item | Value | Status / source |
| :--- | :--- | :--- |
| Class | 450–600 mm articulated biped endoskeleton, skin-on operating condition | Craig-decided (t319u) |
| Variants | S 449 mm / M 516 mm / L 584 mm / HD (Heavy-Duty) 584 mm (scale 1.00 / 1.15 / 1.30 / 1.30, walls × 1.5) | Craig-approved (t331u); `SCALE.md` |
| Mass limit | ≤ 15 kg | Craig-decided (t320u) |
| Skin-on mass (est.) | after the 2026-12-09 switch and the 9:55 PM follow-up (selected hardware counted bottom-up): S 10.72–12.26, M 11.73–13.47, L 12.83–14.81, **HD 14.14–16.33 kg (high end 1.33 kg over the cap; options awaiting Craig's OK)** (earlier post-switch figures S 8.55–10.21, M 9.53–11.44, L 10.75–12.94, HD 11.78–14.19 kg were too low; previous baseline S 7.25–8.60, M 7.97–9.48, L 8.81–10.51, HD 9.84–11.75 kg; base budget 7.25–8.95 kg) | `SYSTEMS_SPEC.md` 12, `SCALE.md` |
| Frame DoF | 66 (67 with V1.1 head yaw) + 4 face servos | locked |
| Servos | 71: 6 MX-64AT + 2 XM540-W270-T (hip roll) + 2 XH540-W150-T (knees) + 4 XM430-W350-T (12 V), 4 STS3250 ankles (12 V), 3 STS3215 (6 V), 50 STS3032 (6 V) | Craig-decided (conditional switch met and best parts, 2026-12-09); neck tilt and face servos Craig-approved (t331u) |
| Dynamixel cost | $5,392.52 (6 × $369.90 snapshot + 4 × $482.89 + 4 × $310.39 robotis.us); previous baseline $3,794.60 | MX-64AT price basis open (`POLISH_NOTES.md` item 25) |
| Bill of materials (floor estimate, 2026-12-09; excludes shipping, tax, tools, molds, printers) | S $10,594.88 / M $10,639.78 / L $10,770.44 / HD $11,063.59 (pro-rata subtotal; margin to the $15,000 sanity check at least $3,936.41; before the 10:17 PM XH540 knee change S $10,318.88 / HD $10,787.59; before the follow-up S $10,214.86 / HD $10,492.29; previous baseline S $8,202.21 / HD $8,493.03); stand-ins and TBD rows labeled | `BOM.md` (generated), `BUILDERS_GUIDE.md` |
| Power | 4S: Turnigy Rapid 5.0 Ah at S/M (74.0 Wh), Panther 6.0 Ah at L (88.8 Wh), Nexus 4S3P Molicel P50B 15 Ah at HD (216 Wh, 180 A); DALY Smart Active Balance BMS 200 A; Gigavac GV200MAB-1 contactor; Blue Sea 5028 fuse blocks; 12 V servo rail at 11.5 V (6 branches: 2 hip/knee, 2 ankle, 2 arm; worst case 11.96 V ≤ 12.0 V), 6 V rail (5 branches), 12.0 V SBC branch (Jetson dev-kit jack 9–20 V, 4.2 A max); one converter per branch, none paralleled; 30 branch fuses ≤ 20 A, 125 A main fuse; stall-sum bounds 69.2 A (12 V), 67.5 A (6 V), about 115.9 A battery side; firmware current budget ≤ 100 A battery side (requirement) | rail split Craig-approved (t327u); branch converters, fuses and SBC supply Craig-approved (voice call 2026-12-09); parts STAND-IN, not selected |
| E-stop | physical kill switch on the battery main feed, independent of firmware and all three data lines | Craig's spec item 8; implementation Craig-approved (t331u) |
| Controllers | ESP32-S3 motion controller, 100 Hz, three UARTs (two Feetech STS buses, one Dynamixel Protocol 2.0 line, star hub); BNO085 IMU (firmware driver open); Jetson-class SBC for inference (bare Orin Nano module at S, dev kit at M/L/HD; 7 W mode when not inferring; link over the S3 native USB), LOCAL / TRAVEL profiles (LOCAL at power-up) | UARTs Craig-approved; SBC stand-in (Orin Nano Super Developer Kit), Dynamixel buffer (SN74LVC2G241) and camera (Arducam IMX219) are Jade's call, for review (`DECISIONS.md`) |
| Stance | knee flexion 29.95° at S, target (−15, −212) mm (was 48.5°); M 24.0°, L 19.0°, HD 17.0° | Craig-approved (t331u) |
| Knee | XH540-W150-T in all sizes (Craig-approved 2026-12-09 10:17 PM PT: 7.1 N·m stall, 70 rpm; replaces the XM540-W270-T, 30 rpm); pocket still MX-64AT-sized (open); passive spring assist re-sized to 3.62 kg·cm (0.355 N·m) at the stance (`cad/knee_assist.scad`, `docs/GAIT_GAP_PROPOSAL.md` section 9.4; spring part TBD); 5/16 × 0.065 in 304 tube pin (3/8 in on HD), 75 MPa at 263 N vs 234 MPa yield | pin Craig-approved (t327u); assist, HD pin Craig-approved (t331u) |
| Knee sim (base size) | two legs 6.8–9.2 kg·cm servo torque = 9.00–6.65× of stall, 1.80–1.33× of continuous; one leg 2.79–3.58× of stall | Phase 3 re-run with the previous MX-64AT knee; XM540 not re-simulated |
| Knee sim (variants, one leg, high mass) | S 2.92×, M 2.85×, L 2.86×, HD 2.85× of stall; two-leg continuous 1.36–1.40× | Phase 5 re-run with the previous MX-64AT knee; XM540 one-leg margin 5.16 / 5.04 / 5.05 / 5.04× per the optimized-variant analysis; the XH540 knee has 0.67 × that stall torque (7.1 vs 10.6 N·m), see `docs/GAIT_GAP_PROPOSAL.md` section 4.3 |
| Thermal | PCM brick 429 g (PureTemp 37) primary, vents secondary, fan tertiary; 30 min scene: 34.1–37.6 min across all variants | PCM mass Craig-approved (t331u) |
| Runtime (standing, est.) | 49.0–55.9 min (base); 44.7–50.5 min (HD) | Phase 3 / 5 sim |
| Hip / shoulder blocks | stacked, 47.2 × 65.1 × 129.5 mm, 120.57 cm³; hips 8.6 mm over the hip width at S | Craig-approved (t331u); S flagged |
| Tendons | one take-up spring per closed loop (40), 16 mm stroke; elbow sheath compensation in firmware | Craig-approved (t331u) |
| Skin | Dragon Skin 10, 3 mm with 5 mm patches (Standard); Light 2.0 mm and Heavy 5.0 mm classes | Standard Craig-approved (t327u); classes and pairings Craig-approved (t331u) |
| Skin mount | 40 snap points, D42-class magnets + 10 × 1 mm steel discs | Craig-approved (t331u) |
| Dock | vertical standing dock, spine contacts, magnets, IR beacon; printable, `cad/dock.scad`; hand-placed docking | Craig's spec item 1; Craig-approved (t331u) |
| Firmware lock | open-loop stand + IMU PD trim; not a walk | locked |
| Open | S torso fill (110–115 %), tibia / forearm CAD, unselected parts, frozen-item-2 rewording | `POLISH_NOTES.md`, `DECISIONS.md` |
