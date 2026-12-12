# FAB_GUIDE.md — building Unit-1 (Phase 5, 2026-12-09)

Estimates and design values from the repo; nothing here is a measured build. Where a part is not selected it says **TBD**. **Order list and costs:** `docs/parts/BOM.md`. **Order of work, power-up and bring-up gates:** `docs/build/BUILDERS_GUIDE.md`. Numbers come from `docs/overview/SCALE.md` (Size variants), `docs/sim/SIM_RESULTS.md` (section 7) and `docs/overview/SYSTEMS_SPEC.md`.

## 1. Pick a variant

S, M and L are the three standard sizes; HD (Heavy-Duty) is the L size with 1.5× spar walls. HD-S and HD-M (adopted by Craig 2026-12-09 11:58 PM PT; `docs/overview/SIZE_LADDER_PROPOSAL.md`) are HD-class parts (spar walls × 1.5, 3/8 in knee pin, Heavy skin) at the midpoint scales s = 1.075 and 1.225. The ladder by scale is S, HD-S, M, HD-M, L, HD. The mass column is the sim model's own total (`sim/variants.py` lines, as `docs/sim/SIM_RESULTS.md` section 7 uses them); the selected-hardware budget with the rear electronics pod (`docs/overview/SYSTEMS_SPEC.md` section 12) is higher: S 10.82–12.79, M 11.82–14.00, L 13.21–15.61, HD 14.24–16.86, HD-S 12.01–14.19, HD-M 13.60–16.06 kg, all under 27.2 kg.

| Variant | Scale s | Height H | Link | Skin-on mass (est.) | Paired skin class | Stance flexion | Status from the sim (high mass) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 1.00 | 449 mm | 110.0 mm | 7.25–8.60 kg | Standard (3 mm + 5 mm patches) | 29.95° | knee one leg 2.92× of stall; torso 110–115 % full, hips 8.6 mm over width (flagged) |
| M | 1.15 | 516 mm | 126.5 mm | 7.97–9.48 kg | Standard | 24.0° | knee 2.85×; hip roll one leg 1.42× (under 1.5×, flagged); torso 89–101 % |
| L | 1.30 | 584 mm | 143.0 mm | 8.81–10.51 kg | Standard | 19.0° | knee 2.86×; hip roll 1.23×; ankle one leg 0.96× of continuous (flagged) |
| HD | 1.30 | 584 mm | 143.0 mm | 9.84–11.75 kg | Heavy (5 mm) | 17.0° | knee 2.85×; hip roll 1.06×; ankle 0.86× of continuous (flagged) |
| HD-S | 1.075 | 483 mm | 118.25 mm | 8.26–9.81 kg | Heavy (5 mm) | 25.0° | knee 2.83×; hip roll 1.39× (under 1.5×, flagged); ankle one leg 1.03× of continuous; torso 88–92 %, hip blocks 2.1 mm over the hip width (flagged); pack is the 6S1P of 6 × Molicel P50B with its own limit, 50 A sustained / 60 A max (Craig-approved) |
| HD-M | 1.225 | 550 mm | 134.75 mm | 9.27–11.05 kg | Heavy (5 mm) | 19.0° | knee 2.89×; hip roll 1.15× (flagged); ankle 0.91× of continuous (flagged); torso 60–62 % |

The knee passes stall and a continuous two-leg stand at every size with the straighter stance and the passive spring assist (`docs/sim/SIM_RESULTS.md` sections 1 and 7; Craig-approved t331u). The MX-106T is not needed.

Variant-to-skin pairings (Craig-approved (t331u)): S, M, L with Standard; HD, HD-S and HD-M with Heavy. Light (2.0 mm) is listed for weight only (S 260 g, M 343 g, L 440 g, HD-S 301 g, HD-M 390 g); it is thinner than the Craig-approved 3 mm spec.

## 2. Printers and materials

| Part group | Process | Material | Notes |
| :--- | :--- | :--- | :--- |
| Frame: femur, tibia, arm bars, hip and shoulder blocks, palms, forefeet, toes, fingers | SLA (Formlabs Form 3 class; 0.5 mm part clearance is the Formlabs figure the CAD uses) | Formlabs Tough 2000, 1.20 g/cm³ post-cured | Femur per variant: `openscad -D 'variant="M"' -o femur_M.stl cad/unit1_master.scad`. The longest bar (L and HD femur, 143 mm) fits the Form 3's 185 mm build height standing up |
| Dock | FDM | PETG | Not load-critical; base, head and 2–3 column sections each fit 220 × 220 × 250 mm |
| Skin | Cast | Smooth-On Dragon Skin 10, 1.07 g/cm³ | Thickness by class; 40 snap points with 10 × 1 mm steel discs |
| Heat spreaders | Sheet, cut | Aluminum 1.5 mm | Under the 20 large servos (148 g) |

Carbon fiber is not used anywhere as drawn. Carbon-fiber spar inserts for HD are an approved option, not drawn (`docs/overview/SYSTEMS_SPEC.md` 14 d).

## 3. Machined and cut metal parts

| Part | Stock | Qty | Operation |
| :--- | :--- | :--- | :--- |
| Knee pin, S / M | 304 tube 5/16 × 0.065 in (OD 7.9375, ID 4.6355 mm), Speedy Metals 4464 | 2 | cut to the clevis width (31.00 / 35.65 mm), deburr, Ø2.4 mm diametral cross-hole at mid-length |
| Knee pin, L / HD / HD-S / HD-M | 304 tube 3/8 × 0.065 in (OD 9.525, ID 6.223 mm), Speedy Metals 4468 (L moved up from 5/16 in, Craig, 2026-12-09 10:59 PM PT) | 2 | cut to the clevis width (L 40.30 mm, HD 45.50 mm, HD-S 37.63 mm, HD-M 42.88 mm), Ø2.4 mm cross-hole at mid-length |
| Toe, finger and thumb pins | 304 hypodermic 13 RW (OD 2.41, ID 1.80 mm) | per `docs/overview/SCALE.md` pin table | cut to each joint width, Ø1.4 mm cross-hole |
| Knee spring cord and extension springs | 1 mm cord (assumed), extension spring OD 6 mm, rate 0.2 N/mm (part TBD) | 2 | cord over the printed drum, spring in the printed anchor (`cad/knee_assist.scad`) |
| Tendon take-up springs | extension spring OD 2.4 mm, rate 0.10 N/mm (part TBD) | 40 | one in each `cad/tendon_takeup.scad` carrier |
| Heat spreaders | 1.5 mm aluminum sheet | 20 | cut to each servo footprint (MX-64 40.2 × 61.1, XM540 33.5 × 58.5, XM430 28.5 × 46.5, STS3250 45.2 × 24.7 mm) |
| Skin discs | 10 × 1 mm steel | 40 | bought or punched |
| Dock dowels | 6 mm steel or printed | 2 per column joint | — |

Pin fits: fixed +0.05 mm, running +0.15 mm on the bore diameter (assumptions; tune on a test print). Pins are glued in the clevis arms.

## 4. Servo list (all variants)

| Class | Joints | Qty | Rail | Notes |
| :--- | :--- | :--- | :--- | :--- |
| ROBOTIS MX-64AT | shoulder pitch and roll | 4 | 12 V | Craig-decided; separate load-bearing pivots (radial limit 40 N). The hip pitch left this row at 9:59 PM PT on 2026-12-11 (next row) |
| CubeMars AK45-10 V3.0 | hip pitch | 2 | 6S pack direct (CAN) | **Hip pitch of record at all six sizes** (Jade's delegated pick, Craig delegated 2026-12-11 9:59 PM PT; DECISIONS 9:59 PM PT pick A; replaces the MX-64AT). $155.90 each (`docs/parts/BOM.md`). The hip block still draws the MX-64AT pocket until the redraw (OPEN_FLAGS E114) |
| ROBOTIS XM540-W270-T | hip roll | 2 | 12 V | Craig-decided 2026-12-09 |
| ~~ROBOTIS XH540-W150-T~~ **CubeMars AK45-10 V3.0 KV75** | knees | 2 | 6S pack direct (CAN) | **Current: AK45-10, Craig-approved 2026-12-09 11:37 PM PT** ($155.90 each, `docs/parts/BOM.md`; block in `docs/mechanical/AK45_KNEE_BLOCK.md`). The XH540-W150-T of 10:17 PM PT is an option row only, not in the totals |
| ROBOTIS XM430-W350-T | hip yaw, shoulder yaw | 4 | 12 V | Craig-decided 2026-12-09 (best parts; two arm branches) |
| Feetech STS3250 | ankles | 4 | 12 V | Craig-decided 2026-12-09 |
| Feetech STS3215 | elbows ×2, neck tilt ×1 | 3 | 6 V | elbows Craig-approved; neck tilt Craig-approved (t331u) |
| Feetech STS3032 | toes, fingers, thumbs and the remaining arm joints (47), eyes ×2, jaw ×1 | 50 | 6 V | face servos Craig-approved (t331u) |

Total 71 servos and actuators (67 frame + 4 face; the two knees and the two hip pitch actuators are now AK45-10, not Dynamixel). Dynamixel cost for the 14 with the earlier XH540 knees: $5,668.52 (MX-64AT at the $369.90 snapshot, XM540, XH540 and XM430 at robotis.us prices; $5,392.52 with XM540 knees; previous baseline $3,794.60). **Current: 10 Dynamixel, $3,686.94 (derived: $5,668.52 − 2 × $620.89 XH540 − 2 × $369.90 MX-64AT), plus 4 × $155.90 AK45-10 = $623.60; `docs/parts/BOM.md` holds the priced totals.** The Feetech parts and every other part are priced in `docs/parts/BOM.md` (floor estimate; stand-ins and TBD rows are labeled there). The MX-106T ($589.90) is not needed: the stance fix and spring assist clear the one-leg knee stall at every size.

## 5. Assembly order

1. **Bench-test every servo** on its rail and set IDs (IDs 68–71 are eyes, jaw, neck tilt). Flash the MX-64ATs to MX(2.0) firmware; the ID of each servo and its bus are in `docs/electrical/pinout.md`.
2. **Print and post-cure** the frame parts. Check the clearance gauge: every joint must reach its full range on the bare frame (`docs/overview/SCALE.md`, bare-frame clearance requirement).
3. **Cut and drill the pins**; dry-fit each joint with its pin and check the 0.5 mm gaps through the sweep before gluing.
4. **Legs first:** heat spreader under each servo with thermal paste, servos into the femur and the stacked hip blocks (slide in along Y, cover plate closes), knee pins glued, knee drum on the tibia and spring anchor on the femur (`cad/knee_assist.scad`; set the spring preload at a straight knee), tibia (not drawn yet; child setback ≥ 31.5 mm, tongue ≤ 21 mm), ankles, forefoot and toes.
5. **Torso:** power path in this order — battery main feed, **kill switch on the main feed** (independent of firmware and all three lines), 125 A main fuse, bus bar (co-located with the battery, about 0.3 m of 1/0 AWG, Craig decided G-1, 2026-12-10 1:09 AM PT, was 2 AWG; order from the pack: pack → F0 125 A MEGA → K1 GV200 → bus bar), then per branch an input fuse, a converter, an output fuse (`docs/overview/SYSTEMS_SPEC.md` section 11: 4 × 12 V trimmed to 11.5 V, 5 × 6 V trimmed to 6.0 V, 1 × SBC at 12.0 V, one 5 V logic converter), with the OVP between each 12 V converter and its output fuse (Craig-approved, t331u and voice call 2026-12-09). Set each converter's trim resistor and measure it before connecting any load. Then the PCM brick (429 g), SBC, hand servo pack, speakers, fan. **Current placement (4:05 AM PT, 2026-12-10; the old text here said the S battery and converters go in the pelvis and the S torso is 110–115 % full):** the 12 converters, the TinyBMS and the MEGA fuse go in the **pelvis bay** (HD-S, HD-M, L, HD; on **S and M the 125 A MEGA F0 sits in the pod at the pack terminals**, Craig's call 4:43 AM PT, `docs/DECISIONS.md`); the pack is in the **rear pod** at S and M (6S1P) and **in the pelvis bay on end** at L and HD (Nexus 6S2P); the contactor and bank are in the pod (`docs/mechanical/PELVIS_HOUSING.md`, `docs/electrical/CONTACTOR_FIT.md`). The S torso is deepened to 116 mm and about 69 % full (accepted by Craig, 3:27 AM PT). Module order: `retired/docs/build/ASSEMBLY_OUTLINE.md`.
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
| HD-S | 40.8–42.9 | 32.3–38.8 | 35.0–36.8 min | 350–368 g | 47.6–53.2 min |
| HD-M | 41.3–43.6 | 34.1–41.1 | 34.4–36.4 min | 354–374 g | 45.9–51.6 min |

The PCM brick covers a 30 min scene in all six. Limb heat (knee and ankle holds) goes into the skin; skin thermal conductivity is not sourced, so limb surface temperature is **TBD** (the knee housing temperature under the skin is estimated, with a labeled skin factor, in `docs/thermal/KNEE_THERMAL.md`; the outside skin temperature is still TBD). The PCM melt window (34.5–38.5 °C) is below the 41 °C skin cap. Vents are secondary, the torso fan tertiary.

## 7. Printable charging dock (`cad/dock.scad`)

Vertical standing dock for SYSTEMS_SPEC section 1 and `docs/electrical/CHARGING_DOCK.md`: Unit-1 stands with its feet in two locating recesses and the **rear face of its electronics pod** against the contact head (the contacts moved from the spine to the pod's rear face, Jade's call for Craig's review, 2026-12-10).

- **Parts:** base plate in **two dowelled sections** (front with the foot recesses 2 mm deep, rear with the column socket and cable exit; seam at 130 mm, three Ø6 dowels; the plate is 255–275 mm deep against the 219 mm bed), column (cable channel, IR beacon bores at the top, split into 135–190 mm sections on two 6 mm dowels each), contact head (two 16 × 12 × 0.6 mm power pad recesses and two 10 × 12 × 0.6 mm sense pad recesses in a 64 mm row with 4 mm gaps, two Ø6.6 × 3.3 mm magnet pockets for D42-class magnets of opposite polarity at ±37.5 mm, and two tapered Ø5 mm guide pins at ±40 mm, 16 mm above the pad row, entering 9 mm sockets in the pod face). The spring (pogo) contacts, three per power pad and one per sense pad, are in the pod's rear face; the dock carries the flat target pads.
- **Sizes:** the head sits at 0.144 H above the hip axis, (0.530 + 0.818) / 2 × H, behind the ankle axis by `POD_X` (pelvis bay back wall plus the grown pod's depth, `bom/dock_study.py`; ESTIMATE, the pod has no CAD); feet recesses at the hip width 0.191 H, foot 0.152 H × 0.055 H (Drillis & Contini via Winter).

| Variant | Contact height (mm) | Column (mm) | Sections | Pod face behind ankle (mm) | Base plate (mm) | Solid volume (cm³) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 302.6 | 359.6 | 2 × 179.8 | 137.0 | 170.5 × 274.6 | 882.81 |
| M | 347.8 | 404.8 | 3 × 134.9 | 122.7 | 186.9 × 268.4 | 959.25 |
| L | 393.6 | 450.6 | 3 × 150.2 | 107.2 | 203.7 × 261.2 | 1033.25 |
| HD | 393.6 | 450.6 | 3 × 150.2 | 108.2 | 203.7 × 262.2 | 1034.88 |
| HD-S | 325.5 | 382.5 | 2 × 191.3 | 114.8 | 178.8 × 256.5 | 900.46 |
| HD-M | 370.7 | 427.7 | 3 × 142.6 | 105.4 | 195.3 × 255.3 | 981.61 |

- **Render check:** all six variants (`-D 'variant="S|M|L|HD|HD-S|HD-M"'`) and every part (`-D 'part="base|base_front|base_rear|head|column"' -D 'seg=N'`) render with `openscad --hardwarnings`, no warnings.
- **Print:** PETG, 3 perimeters, 20–30 % infill (assumed settings); glue the head to the column; magnets glued polarity-marked; dowel and glue the two base sections.
- **TBD:** contact pad part, IR LEDs and beacon driver (the charger program and 5 A limit are set in `docs/electrical/CHARGING_DOCK.md`), contact thermal rise at 5 A (B43), walk-in docking (hand-placed until a walk is on the measurement card, Craig-approved t331u).
