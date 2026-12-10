# FAB_GUIDE.md — building Unit-1 (Phase 5, 2026-12-09)

Estimates and design values from the repo; nothing here is a measured build. Where a part is not selected it says **TBD**. Numbers come from `docs/SCALE.md` (Size variants), `docs/SIM_RESULTS.md` (section 7) and `docs/SYSTEMS_SPEC.md`.

## 1. Pick a variant

| Variant | Scale s | Height H | Link | Skin-on mass (est.) | Paired skin class | Status from the Phase 5 sim |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 1.00 | 449 mm | 110.0 mm | 7.20–8.47 kg | Standard (3 mm + 5 mm patches) | legs within stall; torso overfull (135–154 %), hips 8.6 mm over width |
| M | 1.15 | 516 mm | 126.5 mm | 7.91–9.34 kg | Standard | one-leg knee 1.28× at the high mass (under 1.5×); torso 89–101 % |
| L | 1.30 | 584 mm | 143.0 mm | 8.74–10.35 kg | Standard | one-leg knee 1.02×; ankle under continuous on one leg |
| Heavy-Duty | 1.30 | 584 mm | 143.0 mm | 9.77–11.59 kg | Heavy (5 mm) | one-leg knee 0.91× (cannot hold a one-leg stance on one MX-64AT) |

In every variant the knee fails a continuous 20–30 min stand at the locked stance target (`SIM_RESULTS.md` sections 1 and 7). The fixes are PROPOSED and need Craig's sign-off: straighter stance, knee gear reduction, or a second MX-64AT per knee (L and Heavy-Duty at least).

Variant-to-skin pairings (PROPOSED — needs Craig sign-off): S, M, L with Standard; Heavy-Duty with Heavy. Light (2.0 mm) is listed for weight only (S 260 g, M 343 g, L 440 g); it is thinner than the Craig-approved 3 mm spec.

## 2. Printers and materials

| Part group | Process | Material | Notes |
| :--- | :--- | :--- | :--- |
| Frame: femur, tibia, arm bars, hip and shoulder blocks, palms, forefeet, toes, fingers | SLA (Formlabs Form 3 class; 0.5 mm part clearance is the Formlabs figure the CAD uses) | Formlabs Tough 2000, 1.20 g/cm³ post-cured | Femur per variant: `openscad -D 'variant="M"' -o femur_M.stl cad/unit1_master.scad`. The longest bar (L and Heavy-Duty femur, 143 mm) fits the Form 3's 185 mm build height standing up |
| Dock | FDM | PETG | Not load-critical; base, head and 2–3 column sections each fit 220 × 220 × 250 mm |
| Skin | Cast | Smooth-On Dragon Skin 10, 1.07 g/cm³ | Thickness by class; 40 snap points with 10 × 1 mm steel discs |
| Heat spreaders | Sheet, cut | Aluminium 1.5 mm | Under the 20 large servos (148 g) |

Carbon fibre is not used anywhere as drawn. Carbon-fibre spar inserts for Heavy-Duty are PROPOSED only (`SYSTEMS_SPEC.md` 14 d).

## 3. Machined and cut metal parts

| Part | Stock | Qty | Operation |
| :--- | :--- | :--- | :--- |
| Knee pin, S / M / L | 304 tube 5/16 × 0.065 in (OD 7.9375, ID 4.6355 mm), Speedy Metals 4464 | 2 | cut to the clevis width (31.00 / 35.65 / 40.30 mm), deburr, Ø2.4 mm diametral cross-hole at mid-length |
| Knee pin, Heavy-Duty | 304 tube 3/8 × 0.065 in (OD 9.525, ID 6.223 mm), Speedy Metals 4468 | 2 | cut to 45.50 mm, Ø2.4 mm cross-hole at mid-length |
| Toe, finger and thumb pins | 304 hypodermic 13 RW (OD 2.41, ID 1.80 mm) | per `SCALE.md` pin table | cut to each joint width, Ø1.4 mm cross-hole |
| Heat spreaders | 1.5 mm aluminium sheet | 20 | cut to each servo footprint (MX-64 40.2 × 61.1, XL430 28.5 × 46.5, C018 45.2 × 24.7 mm) |
| Skin discs | 10 × 1 mm steel | 40 | bought or punched |
| Dock dowels | 6 mm steel or printed | 2 per column joint | — |

Pin fits: fixed +0.05 mm, running +0.15 mm on the bore diameter (assumptions; tune on a test print). Pins are glued in the clevis arms.

## 4. Servo list (all variants)

| Class | Joints | Qty | Rail | Notes |
| :--- | :--- | :--- | :--- | :--- |
| ROBOTIS MX-64AT | hip pitch and roll, shoulder pitch and roll, knees | 10 | 12 V | Craig-approved; separate load-bearing pivots (radial limit 40 N) |
| ROBOTIS XL430-W250-T | hip yaw, shoulder yaw | 4 | 12 V | Craig-approved |
| Feetech ST-3215-C018 | ankles | 4 | 12 V | Craig-approved |
| Feetech STS3215 | elbows ×2, neck tilt ×1 | 3 | 6 V | elbows Craig-approved; neck tilt PROPOSED |
| Feetech STS3032 | toes, fingers, thumbs and the remaining arm joints (47), eyes ×2, jaw ×1 | 50 | 6 V | face servos PROPOSED |

Total 71 servos (67 frame + 4 face). Dynamixel cost for the 14 MX-64AT/XL430: $3,794.60 (ROBOTIS web shop snapshot, Craig-approved). The Feetech parts are unpriced (TBD). If the second-knee-servo fix is signed off, add 2 MX-64AT ($739.80 at the same price) and re-run the budget.

## 5. Assembly order

1. **Bench-test every servo** on its rail and set IDs (IDs 68–71 are eyes, jaw, neck tilt). Program the Dynamixels for MX(2.0) firmware on the three ESP32-S3 UARTs.
2. **Print and post-cure** the frame parts. Check the clearance gauge: every joint must reach its full range on the bare frame (`SCALE.md`, bare-frame clearance requirement).
3. **Cut and drill the pins**; dry-fit each joint with its pin and check the 0.5 mm gaps through the sweep before gluing.
4. **Legs first:** heat spreader under each servo with thermal paste, servos into the femur and hip blocks, knee pins glued, tibia (not drawn yet; child setback ≥ 31.5 mm, tongue ≤ 21 mm), ankles, forefoot and toes.
5. **Torso:** power path in this order — battery main feed, **kill switch on the main feed** (independent of firmware and all three lines), fuses, 12 V buck (11.5 V setpoint) and 6 V buck, OVP on the 12 V rail (PROPOSED). Then the PCM brick (429 g), SBC, hand servo pack, speakers, fan. At S the torso is overfull: battery and converters go in the pelvis (PROPOSED).
6. **Arms and hands:** shoulder blocks, elbows, Bowden sheaths routed outside the bars on cable guides, tendons strung with a take-up spring per loop (PROPOSED fix for the loop-length error).
7. **Head:** eye hemispheres on the shared neck tilt, jaw servo, LED pupils.
8. **Gate checks bare-frame:** kill switch cuts all power with firmware running; range-of-motion sweep; stand on two legs for the measured knee temperature before any skin goes on.
9. **Skin last:** steel discs cast in, snap onto the frame magnets; keep the skin opening over the spine contacts and the snap keep-out round the dock magnets (TBD by bench test).

## 6. Skin-on thermals (estimates, standing on two legs)

| Variant | Torso heat (W) | Limb heat (W) | PCM 429 g lasts | PCM needed for 30 min | Runtime on 72 Wh |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S | 41.4–43.4 | 43.5–50.9 | 34.6–36.2 min | 355–372 g | 41.2–45.8 min |
| M | 42.4–44.7 | 51.8–60.9 | 33.6–35.4 min | 363–383 g | 36.8–41.3 min |
| L | 43.4–46.1 | 61.7–72.8 | 32.6–34.6 min | 372–395 g | 32.7–37.0 min |
| Heavy-Duty | 45.1–48.2 | 68.8–81.3 | 31.2–33.3 min | 387–413 g | 30.0–34.1 min |

The PCM brick covers a 30 min scene in all four. Limb heat (knee and ankle holds) goes into the skin; skin thermal conductivity is not sourced, so limb surface temperature is **TBD**. The PCM melt window (34.5–38.5 °C) is below the 41 °C skin cap. Vents are secondary, the torso fan tertiary.

## 7. Printable charging dock (`cad/dock.scad`)

Vertical standing dock for SYSTEMS_SPEC section 1: Unit-1 stands with its feet in two locating recesses and its back against the contact head.

- **Parts:** base plate (feet recesses 2 mm deep, column socket, cable exit), column (cable channel, IR beacon bores at the top, split into 150–180 mm sections on two 6 mm dowels each), contact head (chamfered lead-in, four 8 × 8 × 0.6 mm pad recesses at 12 mm pitch — two per polarity — and two Ø6.6 × 3.3 mm magnet pockets for D42-class magnets of opposite polarity). The spring (pogo) contacts are on the robot's spine; the dock carries the flat target pads.
- **Sizes:** the head sits at mid-torso, (0.530 + 0.818) / 2 × H; feet recesses at the hip width 0.191 H, foot 0.152 H × 0.055 H (Drillis & Contini via Winter).

| Variant | Contact height (mm) | Column (mm) | Sections | Base plate (mm) | Solid volume (cm³) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S | 302.6 | 359.6 | 2 × 179.8 | 170.5 × 160 | 702.38 |
| M | 347.8 | 404.8 | 3 × 134.9 | 186.9 × 160 | 772.91 |
| L / Heavy-Duty | 393.6 | 450.6 | 3 × 150.2 | 203.7 × 160 | 844.18 |

- **Render check:** all four variants (`-D 'variant="S|M|L|HD"'`) and every part (`-D 'part="base|head|column"' -D 'seg=N'`) render with `openscad --hardwarnings`, no warnings.
- **Print:** PETG, 3 perimeters, 20–30 % infill (assumed settings); glue the head to the column; magnets glued polarity-marked.
- **TBD:** contact pad part, IR LEDs and beacon driver, charger and its current limit, contact count against the 2 A per contact figure, walk-in docking (hand-placed until a walk is on the measurement card, PROPOSED).
