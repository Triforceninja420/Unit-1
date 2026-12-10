# FAB_GUIDE.md — building Unit-1 (Phase 5, 2026-12-09)

Estimates and design values from the repo; nothing here is a measured build. Where a part is not selected it says **TBD**. **Order list and costs:** `docs/BOM.md`. **Order of work, power-up and bring-up gates:** `docs/BUILDERS_GUIDE.md`. Numbers come from `docs/SCALE.md` (Size variants), `docs/SIM_RESULTS.md` (section 7) and `docs/SYSTEMS_SPEC.md`.

## 1. Pick a variant

S, M and L are the three sizes; HD (Heavy-Duty) is the L size with 1.5× spar walls.

| Variant | Scale s | Height H | Link | Skin-on mass (est.) | Paired skin class | Stance flexion | Status from the sim (high mass) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 1.00 | 449 mm | 110.0 mm | 7.25–8.60 kg | Standard (3 mm + 5 mm patches) | 29.95° | knee one leg 2.92× of stall; torso 110–115 % full, hips 8.6 mm over width (flagged) |
| M | 1.15 | 516 mm | 126.5 mm | 7.97–9.48 kg | Standard | 24.0° | knee 2.85×; hip roll one leg 1.42× (under 1.5×, flagged); torso 89–101 % |
| L | 1.30 | 584 mm | 143.0 mm | 8.81–10.51 kg | Standard | 19.0° | knee 2.86×; hip roll 1.23×; ankle one leg 0.96× of continuous (flagged) |
| HD | 1.30 | 584 mm | 143.0 mm | 9.84–11.75 kg | Heavy (5 mm) | 17.0° | knee 2.85×; hip roll 1.06×; ankle 0.86× of continuous (flagged) |

The knee passes stall and a continuous two-leg stand at every size with the straighter stance and the passive spring assist (`SIM_RESULTS.md` sections 1 and 7; Craig-approved t331u). The MX-106T is not needed.

Variant-to-skin pairings (Craig-approved (t331u)): S, M, L with Standard; HD with Heavy. Light (2.0 mm) is listed for weight only (S 260 g, M 343 g, L 440 g); it is thinner than the Craig-approved 3 mm spec.

## 2. Printers and materials

| Part group | Process | Material | Notes |
| :--- | :--- | :--- | :--- |
| Frame: femur, tibia, arm bars, hip and shoulder blocks, palms, forefeet, toes, fingers | SLA (Formlabs Form 3 class; 0.5 mm part clearance is the Formlabs figure the CAD uses) | Formlabs Tough 2000, 1.20 g/cm³ post-cured | Femur per variant: `openscad -D 'variant="M"' -o femur_M.stl cad/unit1_master.scad`. The longest bar (L and HD femur, 143 mm) fits the Form 3's 185 mm build height standing up |
| Dock | FDM | PETG | Not load-critical; base, head and 2–3 column sections each fit 220 × 220 × 250 mm |
| Skin | Cast | Smooth-On Dragon Skin 10, 1.07 g/cm³ | Thickness by class; 40 snap points with 10 × 1 mm steel discs |
| Heat spreaders | Sheet, cut | Aluminum 1.5 mm | Under the 20 large servos (148 g) |

Carbon fiber is not used anywhere as drawn. Carbon-fiber spar inserts for HD are an approved option, not drawn (`SYSTEMS_SPEC.md` 14 d).

## 3. Machined and cut metal parts

| Part | Stock | Qty | Operation |
| :--- | :--- | :--- | :--- |
| Knee pin, S / M | 304 tube 5/16 × 0.065 in (OD 7.9375, ID 4.6355 mm), Speedy Metals 4464 | 2 | cut to the clevis width (31.00 / 35.65 mm), deburr, Ø2.4 mm diametral cross-hole at mid-length |
| Knee pin, L / HD | 304 tube 3/8 × 0.065 in (OD 9.525, ID 6.223 mm), Speedy Metals 4468 (L moved up from 5/16 in, Craig, 2026-12-09 10:59 PM PT) | 2 | cut to the clevis width (L 40.30 mm, HD 45.50 mm), Ø2.4 mm cross-hole at mid-length |
| Toe, finger and thumb pins | 304 hypodermic 13 RW (OD 2.41, ID 1.80 mm) | per `SCALE.md` pin table | cut to each joint width, Ø1.4 mm cross-hole |
| Knee spring cord and extension springs | 1 mm cord (assumed), extension spring OD 6 mm, rate 0.2 N/mm (part TBD) | 2 | cord over the printed drum, spring in the printed anchor (`cad/knee_assist.scad`) |
| Tendon take-up springs | extension spring OD 2.4 mm, rate 0.10 N/mm (part TBD) | 40 | one in each `cad/tendon_takeup.scad` carrier |
| Heat spreaders | 1.5 mm aluminum sheet | 20 | cut to each servo footprint (MX-64 40.2 × 61.1, XM540 33.5 × 58.5, XM430 28.5 × 46.5, STS3250 45.2 × 24.7 mm) |
| Skin discs | 10 × 1 mm steel | 40 | bought or punched |
| Dock dowels | 6 mm steel or printed | 2 per column joint | — |

Pin fits: fixed +0.05 mm, running +0.15 mm on the bore diameter (assumptions; tune on a test print). Pins are glued in the clevis arms.

## 4. Servo list (all variants)

| Class | Joints | Qty | Rail | Notes |
| :--- | :--- | :--- | :--- | :--- |
| ROBOTIS MX-64AT | hip pitch, shoulder pitch and roll | 6 | 12 V | Craig-decided; separate load-bearing pivots (radial limit 40 N) |
| ROBOTIS XM540-W270-T | hip roll | 2 | 12 V | Craig-decided 2026-12-09 |
| ROBOTIS XH540-W150-T | knees | 2 | 12 V | Craig-approved 2026-12-09 10:17 PM PT; same 33.5 × 58.5 × 44 mm body as the XM540; knee pocket not fitted yet (`docs/POLISH_NOTES.md` item 23) |
| ROBOTIS XM430-W350-T | hip yaw, shoulder yaw | 4 | 12 V | Craig-decided 2026-12-09 (best parts; two arm branches) |
| Feetech STS3250 | ankles | 4 | 12 V | Craig-decided 2026-12-09 |
| Feetech STS3215 | elbows ×2, neck tilt ×1 | 3 | 6 V | elbows Craig-approved; neck tilt Craig-approved (t331u) |
| Feetech STS3032 | toes, fingers, thumbs and the remaining arm joints (47), eyes ×2, jaw ×1 | 50 | 6 V | face servos Craig-approved (t331u) |

Total 71 servos (67 frame + 4 face). Dynamixel cost for the 14: $5,668.52 (MX-64AT at the $369.90 snapshot, XM540, XH540 and XM430 at robotis.us prices; $5,392.52 with XM540 knees; previous baseline $3,794.60). The Feetech parts and every other part are priced in `docs/BOM.md` (floor estimate; stand-ins and TBD rows are labeled there). The MX-106T ($589.90) is not needed: the stance fix and spring assist clear the one-leg knee stall at every size.

## 5. Assembly order

1. **Bench-test every servo** on its rail and set IDs (IDs 68–71 are eyes, jaw, neck tilt). Flash the MX-64ATs to MX(2.0) firmware; the ID of each servo and its bus are in `docs/pinout.md`.
2. **Print and post-cure** the frame parts. Check the clearance gauge: every joint must reach its full range on the bare frame (`SCALE.md`, bare-frame clearance requirement).
3. **Cut and drill the pins**; dry-fit each joint with its pin and check the 0.5 mm gaps through the sweep before gluing.
4. **Legs first:** heat spreader under each servo with thermal paste, servos into the femur and the stacked hip blocks (slide in along Y, cover plate closes), knee pins glued, knee drum on the tibia and spring anchor on the femur (`cad/knee_assist.scad`; set the spring preload at a straight knee), tibia (not drawn yet; child setback ≥ 31.5 mm, tongue ≤ 21 mm), ankles, forefoot and toes.
5. **Torso:** power path in this order — battery main feed, **kill switch on the main feed** (independent of firmware and all three lines), 125 A main fuse, bus bar (co-located with the battery, about 0.3 m of 2 AWG), then per branch an input fuse, a converter, an output fuse (`SYSTEMS_SPEC.md` section 11: 4 × 12 V trimmed to 11.5 V, 5 × 6 V trimmed to 6.0 V, 1 × SBC at 12.0 V, one 5 V logic converter), with the OVP between each 12 V converter and its output fuse (Craig-approved, t331u and voice call 2026-12-09). Set each converter's trim resistor and measure it before connecting any load. Then the PCM brick (429 g), SBC, hand servo pack, speakers, fan. At S the battery and converters go in the pelvis (Craig-approved, t331u); the S torso is still 110–115 % full (flagged).
6. **Arms and hands:** shoulder blocks, elbows, Bowden sheaths routed outside the bars on cable guides, tendons strung through a take-up carrier per loop (`cad/tendon_takeup.scad`, Craig-approved t331u); firmware adds the elbow sheath compensation (`firmware/NOTES.md`).
7. **Head:** eye hemispheres on the shared neck tilt, jaw servo, LED pupils.
8. **Gate checks bare-frame:** kill switch cuts all power with firmware running; range-of-motion sweep; stand on two legs at the stance target (−15, −212 mm at S) and log the knee temperature before any skin goes on.
9. **Skin last:** steel discs cast in, snap onto the frame magnets; keep the skin opening over the spine contacts and the snap keep-out round the dock magnets (TBD by bench test).

## 6. Skin-on thermals (estimates, standing on two legs)

| Variant | Torso heat (W) | Limb heat (W) | PCM 429 g lasts | PCM needed for 30 min | Runtime on 72 Wh |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S | 39.9–41.8 | 29.6–35.6 | 35.9–37.6 min | 342–358 g | 50.2–55.9 min |
| M | 40.2–42.2 | 31.5–37.9 | 35.5–37.4 min | 344–362 g | 48.5–54.3 min |
| L | 40.3–42.6 | 33.2–40.1 | 35.2–37.2 min | 346–365 g | 47.0–52.9 min |
| HD | 41.5–44.0 | 35.5–42.9 | 34.1–36.2 min | 356–377 g | 44.7–50.5 min |

The PCM brick covers a 30 min scene in all four. Limb heat (knee and ankle holds) goes into the skin; skin thermal conductivity is not sourced, so limb surface temperature is **TBD** (the knee housing temperature under the skin is estimated, with a labeled skin factor, in `docs/KNEE_THERMAL.md`; the outside skin temperature is still TBD). The PCM melt window (34.5–38.5 °C) is below the 41 °C skin cap. Vents are secondary, the torso fan tertiary.

## 7. Printable charging dock (`cad/dock.scad`)

Vertical standing dock for SYSTEMS_SPEC section 1: Unit-1 stands with its feet in two locating recesses and its back against the contact head.

- **Parts:** base plate (feet recesses 2 mm deep, column socket, cable exit), column (cable channel, IR beacon bores at the top, split into 150–180 mm sections on two 6 mm dowels each), contact head (chamfered lead-in, four 8 × 8 × 0.6 mm pad recesses at 12 mm pitch — two per polarity — and two Ø6.6 × 3.3 mm magnet pockets for D42-class magnets of opposite polarity). The spring (pogo) contacts are on the robot's spine; the dock carries the flat target pads.
- **Sizes:** the head sits at mid-torso, (0.530 + 0.818) / 2 × H; feet recesses at the hip width 0.191 H, foot 0.152 H × 0.055 H (Drillis & Contini via Winter).

| Variant | Contact height (mm) | Column (mm) | Sections | Base plate (mm) | Solid volume (cm³) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S | 302.6 | 359.6 | 2 × 179.8 | 170.5 × 160 | 702.38 |
| M | 347.8 | 404.8 | 3 × 134.9 | 186.9 × 160 | 772.91 |
| L / HD | 393.6 | 450.6 | 3 × 150.2 | 203.7 × 160 | 844.18 |

- **Render check:** all four variants (`-D 'variant="S|M|L|HD"'`) and every part (`-D 'part="base|head|column"' -D 'seg=N'`) render with `openscad --hardwarnings`, no warnings.
- **Print:** PETG, 3 perimeters, 20–30 % infill (assumed settings); glue the head to the column; magnets glued polarity-marked.
- **TBD:** contact pad part, IR LEDs and beacon driver, charger and its current limit, contact count against the 2 A per contact figure, walk-in docking (hand-placed until a walk is on the measurement card, Craig-approved t331u).
