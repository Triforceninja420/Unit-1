# SIZE_LADDER_PROPOSAL.md — two new HD-class sizes, HD-S and HD-M (ADOPTED by Craig 2026-12-09 11:58 PM PT; originally a proposal)

**Status: adopted.** Craig answered "Yes Small HD and Medium HD are official sizes" at 11:58 PM PT on 2026-12-09; HD-S and HD-M are now rows of `sim/variants.py`, `cad/unit1_master.scad`, `cad/dock.scad` and the BOM (`docs/parts/BOM.md`), and the sentence below that says this document changes no file describes its state when written. Where a figure here differs from the regenerated BOM, `docs/parts/BOM.md` and `docs/overview/SPEC_SHEET.md` are authoritative.

Written 2026-12-09, about 11:04 PM PT, against main at commit 935b810 (the sim as of its step 3/3, the BOM and mass budget with the two thumb-opposition servos), at Craig's request of 10:36 PM PT. **This document is a proposal.** It changes no file in `bom/`, `cad/`, `sim/`, `firmware/` or `test/`; integration (the variant tables, the BOM columns, the mass budget, the CAD master table and the tests) comes after Craig's review. Everything is an estimate from the repo's own models (`sim/variants.py`, `bom/mass_budget.py`, `bom/build_bom.py`, `cad/unit1_master.scad`, `cad/knee_assist.scad`, `sim/unit1_sim.py`, `docs/mechanical/GAIT_GAP_PROPOSAL.md`, `sim/mujoco/`) unless a line says it came from a MuJoCo run. A value that could not be sourced is **TBD**. Craig designs and specifies and does not build Unit-1: procurement and physical sourcing are listed under **For the fabricator** (section 7.3), not as his questions.

## 1. Summary

**Correction to the request.** HD is **not** the largest robot. In `sim/variants.py` HD has the same scale as L (s = 1.30, H = 584 mm). It differs from L only in its heavy-duty parameters: spar-wall factor `wall_k` = 1.5, the 3/8 × 0.065 in knee pin (9.525 / 6.223 mm), the Heavy skin class (5.0 mm) and the Nexus 4S3P pack (L has the Nexus pack too since 10:33 PM PT). The ladder today is S 1.00, M 1.15, L 1.30 and HD 1.30, and nothing in the repo is larger than s = 1.30. The two new sizes are therefore HD-class robots at smaller scales, filling the gaps below M and below L.

| Size | Scale s | Height H | Skin-on mass, kg (low–high) | Headroom to 27.2 kg (high – low end) | Parts cost, pro-rata |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S | 1.00 | 449 mm | 12.23–14.23 | 12.97–14.97 kg | $10,674.01 |
| **HD-S** (with Craig's 6S1P pack, 11:43 PM PT; section 11.3) | 1.075 | 483 mm | 13.68–15.83 | 11.37–13.52 kg | $10,738.19 (regenerated BOM, after the pod swap) + pack build materials (TBD) |
| M | 1.15 | 516 mm | 13.30–15.47 | 11.73–13.90 kg | $10,717.55 |
| **HD-M** | 1.225 | 550 mm | 15.32–17.70 | 9.50–11.88 kg | $11,065.33 |
| L | 1.30 | 584 mm | 14.75–17.12 | 10.08–12.45 kg | $11,011.51 |
| HD | 1.30 | 584 mm | 15.98–18.47 | 8.73–11.22 kg | $11,140.59 |

Masses are `bom/mass_budget.py` final() with the 6S power system and the rear pod (`docs/electrical/POWER_6S.md`: S, HD-S and M 6S1P 450 g, HD-M, L and HD Nexus 6S2P 900 g, knee feeds and fuses); the AK45-10 knee actuator mass is added by the knee job and is not in these figures.

*Update, Craig 2026-12-09 11:56 PM PT (rear electronics pod, option A, with the 375 cm³ backup-bank envelope; needs-OK 1a closed): every mass above includes the pod estimate (+0.21 to +0.56 kg: two EV100 contactors 260 g + mini-blade PCB 231 g − five Blue Sea 5028 blocks 950 g + bank 420 g + pod shell 150–300 g + stop electronics 100–300 g), and every cost includes the BOM swap (+$286.04 per robot: −$164.95 for the five 5028 blocks, +$425.40 for two EV100s, +$25.59 for 30 Keystone holders; boards and pod shell TBD).*

- **Craig's decisions, 11:09 PM PT (section 10):** HD-M's core set moves to the pelvis (applied; bay 131.5 mm vs 158.4 mm, model torso fill 60–62 %, CoM 1.3–1.5 mm lower); HD-S gets a smaller 4S pack (recommended: a 4S2P Molicel P50B build, 136.7 mm core set, fits; needs Craig's pick); a stronger ankle at HD-M, L and HD (recommended: STS3250 with a 2.5:1 stage; needs Craig's OK).
- **Craig's picks, 11:21 PM PT (section 11):** the HD-S pack is the **custom 4S2P built from 8 × Molicel P50B** (option B of 10.2; core set 136.7 mm against the 139.1 mm torso, fits; about 600 g; cells $79.92, build materials TBD; applied to the HD-S row above and to the model's HD-S slot data); the ankle at HD-M, L and HD is the **STS3250 with a 2.5 : 1 stage, approved pending the sim** (design in `docs/mechanical/ANKLE_STAGE.md`; BOM option rows, not in totals). **(Update 2026-12-10: FAILED Craig's condition, option only; the stock STS3250 stays, `docs/mechanical/ANKLE_STAGE.md` status.)** Numbers in sections 2–6 and 10 below that name the Nexus pack at HD-S (cost, mass, the 171 mm bay, the 148–156 % torso fill) are the **before** state; section 11 gives HD-S with the picked pack.
- **Craig's decision, 11:43 PM PT (section 11.3):** the HD-S pack is a **6S1P of 6 × Molicel P50B** (for the AK45-10 knees' 6S bus), replacing the 4S2P: 108 Wh, about 450 g, core set **123.1 mm against the 139.1 mm torso (16.0 mm spare)**, runtime about 83–96 min. It fails the cell-current checks at the carried-over 1,200 W limit and at the all-stall bound, so HD-S has its own lower current limit: **50 A sustained, never above 60 A, all shedding at once above 60 A, latched stop if still over after step 3 (Craig-approved, 11:55 PM PT;** `docs/electrical/POWER_6S.md` sections 1 and 6).
- **Mass:** both new sizes are under the 27.2 kg (60 lb) cap: high ends 14.08 kg (HD-S) and 15.50 kg (HD-M), 13.1 and 11.7 kg of headroom at the high end (after the 11:11 PM PT BMS change, −76 to −156 g; were 14.16 and 15.58 kg).
- **Cost** (floor estimates, pro-rata, same method as the existing totals, **including the two thumb-opposition servos that are now on main**, +$78.96 per robot at every size): HD-S $11,316.30, HD-M $11,439.67 (with Craig's 11:11 PM PT BMS change, +$365.17 ex-VAT at every size: TinyBMS set and sensor replace the DALY; they were $10,951.13 and $11,074.50 with the DALY), which is $3,683.70 and $3,560.33 under the $15,000 sanity check.
- **Packaging is the hard problem, and HD-S is where it fails** (section 6.6). The Nexus pack (475 cm³) does not fit the HD-S torso (148–156 % full) and only just fits the HD-S pelvis footprint (the pelvis core set would need 171 mm of bay height against a 139.1 mm torso); the HD-S hip blocks are already 2.1 mm wider than the hip. HD-M's torso is 100–106 % full with the pack in it (marginal fail) and, like M, takes the pack in the pelvis. With the selected parts every size fails on main's new check, HD-S and HD-M included (section 6.6).
- **Knee:** the XH540-W150-T keeps 1.5× stall margin in the two-leg bend only to 79.2° (HD-S) and 60.9° (HD-M) without the second spring. The second spring (engaging past 60°) must supply 0.55 N·m (HD-S) and 2.01 N·m (HD-M) at 90° (section 6.2).
- **Speed gap:** loaded XH540 knee speed is 0.666 (HD-S) and 0.705 (HD-M) of Craig's size-scaled target, so the gap is **larger at the smaller sizes** (section 6.4); it never closes.
- **Ankle:** the STS3250 is the limit at HD-class sizes, as the sim found for L and HD. Required against rating, static one-leg stance with the CoM 10 mm off the ankle axis: **1.38 N·m at HD-S** (88 % of the 1.57 N·m rating) and **1.52 N·m at HD-M** (97 % of it, a 1.03× margin); stall is 4.90 N·m. In the sim's Basic-tier quiet-standing check (run here on a copy for the new sizes) the ankle RMS is 0.43–1.08× the continuous rating at HD-S and 1.01–1.49× at HD-M, with peaks at 100 % of stall at HD-M in every case and at HD-S at the high mass (section 6.3). The servo-only hold, with the integral gain now 0, shows **no stiffness threshold** between 12 and 163 N·m/rad at either size: the limit is torque and heat, not stiffness.

## 2. Where the two sizes fit

**Jade's call for Craig's review** (Craig did not name the scales): the midpoints, **HD-S s = 1.075** (between S 1.00 and M 1.15) and **HD-M s = 1.225** (between M 1.15 and L 1.30). Height is computed as the repo does it, H = 449 mm × s rounded to the nearest mm (S 449; M 516.35 → 516; L 583.7 → 584): HD-S 482.675 → **483 mm**, HD-M 550.025 → **550 mm**. Both stay inside the locked 450–600 mm class. Links are 110 mm × s = 118.25 and 134.75 mm.

**Jade's call for Craig's review: the names** are **HD-S** and **HD-M**, in the pattern of the existing S / M / L / HD. They read "HD-class parts at S-like and M-like scale". The names appear only as dictionary keys and column headings, so a rename later is cheap.

Ladder by scale (new sizes in bold): S 1.00 → **HD-S 1.075** → M 1.15 → **HD-M 1.225** → L 1.30 = HD 1.30.

**HD-class parameters applied to both new sizes** (all found in the repo, none invented):

| Parameter | Value at HD-S and HD-M | Where in the repo |
| :--- | :--- | :--- |
| Spar wall factor | `wall_k` = 1.5: spar wall 3.4 mm × s × 1.5, bar depth × 1.25, clevis arms × 1.5 | `sim/variants.py`, `cad/unit1_master.scad` |
| Knee pin | 3/8 × 0.065 in 304 tube, OD 9.525 / ID 6.223 mm (Speedy Metals 4468). **It fits the scaled bar at both sizes:** the 9.575 mm bore (pin plus the 0.05 mm fit allowance) leaves 10.0 mm (HD-S) and 12.1 mm (HD-M) of bar depth on each side, against 13.1 mm at HD; the clevis arms are 6.45 and 7.35 mm thick (HD 7.80); the 2.4 mm wire cross-hole fits the 6.223 mm bore. Pin bending stress at 3 × weight (repo rule) gives a yield margin of 3.14× (HD-S) and 2.50× (HD-M), HD 2.25× | `cad/unit1_master.scad`, `sim/unit1_sim.py` `pin_stress` |
| Skin class | Heavy, 5.0 mm average Dragon Skin 10, area scaled by H² | `sim/variants.py` `SKIN_CLASSES` |
| Pack | Nexus 4S3P Molicel P50B 15 Ah, 216 Wh, 180 A continuous, 900 g, 93 × 71 × 72 mm (475 cm³), $252.00 | `bom/mass_budget.py` `BATTERY`, `docs/overview/SYSTEMS_SPEC.md` section 6 |
| Onboard computer | NVIDIA Orin Nano Super developer kit (175 g, $399.00), as M, L and HD (S alone takes the bare module) | `bom/mass_budget.py` `DEVKIT_SIZES`, `bom/build_bom.py` |
| Undrawn structure | guess × s³ × `wall_k` | `sim/variants.py` `lines()` |
| Everything else | identical to every size: XH540-W150-T knees, XM540-W270-T hip roll, XM430-W350-T yaw, MX-64AT pitch, STS3250 ankles, Enepaq TinyBMS s516 150 A (Craig, 11:11 PM PT; was the DALY 200 A), GV200MAB-1 contactor, Blue Sea 5028 blocks, 125 A main fuse, 12 TDK converters | `bom/build_bom.py` |
| Not applied | carbon-fiber spar inserts: an approved option at HD, in no total | `docs/overview/SYSTEMS_SPEC.md` 14 d |

## 3. Geometry table (rows as in the `docs/overview/SCALE.md` variants block)

Rendered with `openscad --hardwarnings` from a scratch copy of `cad/unit1_master.scad` with two table rows added (the master itself is not edited). The existing rows reproduce exactly: femur 47.68, 81.26, 120.68 and 184.56 cm³.

| Variant | Scale s | Link (mm) | Height H (mm) | Spar wall (mm) | Bar W × D (mm) | Wire tunnel (mm) | Clevis W (mm) | Knee servo pocket (mm) | Knee pin, 304 tube | Femur (cm³) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 1.00 | 110.0 | 449 | 3.40 | 48.00 × 22.00 | 7.00 | 31.00 | 41.2 × 62.1 × 18 (MX-64AT, all) | 5/16 × 0.065 in (Speedy Metals 4464) | 47.68 |
| **HD-S** | **1.075** | 118.25 | 483 | 5.48 | 52.17 × 29.56 | 7.53 | 37.62 | 41.2 × 62.1 × 18 (MX-64AT, all) | 3/8 × 0.065 in (Speedy Metals 4468) | **104.36** |
| M | 1.15 | 126.5 | 516 | 3.91 | 49.02 × 25.30 | 8.05 | 35.65 | 41.2 × 62.1 × 18 (MX-64AT, all) | 5/16 × 0.065 in (Speedy Metals 4464) | 81.26 |
| **HD-M** | **1.225** | 134.75 | 550 | 6.25 | 53.70 × 33.69 | 8.58 | 42.88 | 41.2 × 62.1 × 18 (MX-64AT, all) | 3/8 × 0.065 in (Speedy Metals 4468) | **155.59** |
| L | 1.30 | 143.0 | 584 | 4.42 | 50.04 × 28.60 | 9.10 | 40.30 | 41.2 × 62.1 × 18 (MX-64AT, all) | 5/16 × 0.065 in (Speedy Metals 4464) | 120.68 |
| HD | 1.30 | 143.0 | 584 | 6.63 | 54.46 × 35.75 | 9.10 | 45.50 | 41.2 × 62.1 × 18 (MX-64AT, all) | 3/8 × 0.065 in (Speedy Metals 4468) | 184.56 |

The generated `docs/overview/SCALE.md` block prints the scale with two decimals, so 1.075 and 1.225 would print as 1.07 and 1.23 (a rounding artifact; the integration job should print three decimals). The knee-assist drum radius (0.4 × bar depth) is **11.83 mm (HD-S)** and **13.48 mm (HD-M)**. With the two variants added to its table, `cad/knee_assist.scad` renders every part (drum, anchor, drum 2, both assemblies) with `--hardwarnings` and passes its assertions (drum web 5.99 / 7.64 mm against the 1.5 mm minimum; drum diameter 23.65 / 26.95 mm within the 29.56 / 33.69 mm bar depth).

Skin (Dragon Skin 10, 1.07 g/cm³, H² scaling), grams: **HD-S** Light 301, Standard 511, **Heavy 752**; **HD-M** Light 390, Standard 663, **Heavy 975**.

## 4. Skin-on mass against the 27.2 kg (60 lb) cap

Method: `bom/mass_budget.py` `final()` on the `sim/variants.py` lines with the two rows added in a scratch copy (femur volumes from the renders above, Nexus pack, dev kit). The four existing sizes reproduce main exactly, including the 40 g of thumb-opposition servos (S 10.76–12.30, M 11.77–13.51, L 13.15–15.13, HD 14.18–16.37 kg).

| Variant | Printed frame (g) | Heavy skin (g) | Low (kg) | High (kg) | Headroom, high end | Headroom, low end | Over the cap? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **HD-S** | 1650 | 752 | 12.40 | 14.16 | +13.04 kg | +14.80 kg | no |
| **HD-M** | 2173 | 975 | 13.55 | 15.58 | +11.62 kg | +13.65 kg | no |

Ladder from the published budget to the final figure (kg, low–high): **HD-S** published method 9.68–11.58 → copper scaled by s 9.92–11.65 → hip blocks 9.97–11.69 → bottom-up electrical hardware 11.94–13.69 → Nexus pack 12.21–13.97 → dev kit 12.36–14.12 → **12.40–14.16** after thumb opposition. **HD-M** published method 10.95–13.17 → copper scaled by s 11.07–13.07 → hip blocks 11.11–13.12 → bottom-up electrical hardware 13.08–15.12 → Nexus pack 13.36–15.39 → dev kit 13.51–15.54 → **13.55–15.58** after thumb opposition. Against the neighbors (high ends): HD-S is 1.86 kg above S and 0.65 kg above M; HD-M is 2.07 kg above M and 0.45 kg above L; both are below HD's 16.37 kg. The budget lines labeled guess in `sim/variants.py` (undrawn structure, torso servo pack, signal wiring, take-up carriers) stay guesses; the thumb-opposition turret, tendon lines, sheaths and cables are TBD in `bom/mass_budget.py` and not weighed. **Nothing exceeds 27.2 kg, so nothing needs trimming.** Both sizes use the Nexus pack and dev kit whether or not they fit (section 6.6).

## 5. Parts cost (same method as the existing totals)

Method: `bom/build_bom.py` evaluated with its HD column at the new scale. Quantities that scale with s (wire by the foot, Bowden sheaths, tendon line) were recomputed. The quantities the BOM hard-codes per size were recomputed from the same sources: Heavy skin mass (752 / 975 g, +20 % waste), printed-frame resin (1,650 / 2,173 g of frame, ÷1.2 g/cm³ ×1.25), knee pin length (2 × clevis width, 37.625 / 42.875 mm, +0.25 in), and the printable-dock volume, **interpolated linearly in s between the S, M and L dock volumes** (737.6 / 808.6 cm³, an estimate; the PETG for it costs about $23.88 and $26.17, against $27.33 at L and HD). The HD column reproduces main exactly ($11,142.55 pro-rata, $11,405.98 whole packs), and so do S, M and L ($10,673.84, $10,718.74, $11,040.68).

| Category | HD-S | HD-M | HD (main) |
| :--- | :--- | :--- | :--- |
| servos | 7,972.93 | 7,972.93 | 7,972.93 |
| power/electrical | 1,464.79 | 1,464.79 | 1,464.79 |
| harness | 368.67 | 389.47 | 399.88 |
| brain/audio/sensors | 537.58 | 537.58 | 537.58 |
| thermal | 54.20 | 54.20 | 54.20 |
| skin+snaps | 71.56 | 82.61 | 88.75 |
| frame material | 256.13 | 337.34 | 383.68 |
| metal/pins/fasteners | 120.59 | 128.61 | 132.62 |
| dock | 104.69 | 106.98 | 108.13 |
| **Pro-rata total** | **$10,951.13** | **$11,074.50** | $11,142.55 |
| Whole-pack total (closer to one robot's spend) | $11,242.50 | $11,339.78 | $11,405.98 |
| Margin to the $15,000 sanity check (pro-rata) | $4,048.87 | $3,925.50 | $3,857.45 |

*This breakdown was computed before the 11:11 PM PT BMS change; add $365.17 to each pro-rata and whole-pack total (HD-S $11,316.30, HD-M $11,439.67, HD $11,507.72 pro-rata) and subtract $365.17 from each margin.*
| Difference from HD | −$191.42 | −$68.05 | $0.00 |

Existing sizes (pro-rata, with the DALY, before the 11:11 PM PT BMS change; add $365.17 to every size and to HD-S and HD-M alike): S $10,673.84, M $10,718.74, L $11,040.34, HD $11,142.55. HD-S costs $232.39 more than M; HD-M costs $355.76 more than M and $34.16 more than L. The ladder is nearly flat because $9,437.72 of each total (servos, protection and power hardware) is the same at every size; the step from M to HD-S is mostly the Nexus pack (+$215.24 over the Rapid pack).

**Not included, labeled so:** (1) the **second knee spring** (section 6.2), TBD, for the fabricator to source; (2) the thumb-opposition turret, tendon routing and pack space, which the BOM row itself marks TBD for the fabricator; (3) shipping, tax, tools and printers, as in the existing totals; (4) the packaging fix of section 6.6, whichever option Craig picks (it can lower the cost by up to $215.24 if the pack is swapped).

## 6. Design implications

All knee numbers use the repo's static model (`knee_torque`, CoM over the ankle, shank 0.319 kg, link 110 mm × s) at each size's **high-end mass** (HD-S 14.16, HD-M 15.58 kg), the XH540-W150-T (7.1 N·m stall, continuous = 20 % of stall = 1.42 N·m), and the same rules as `docs/mechanical/GAIT_GAP_PROPOSAL.md` sections 4.3 and 9.4–9.6. The method reproduces that document's S, M, L and HD figures to within the +0.04 kg of the thumb servos it predates (its 60° two-leg margins with the assist are 2.48× / 1.91× / 1.48× / 1.36×; this method gives 2.48× / 1.91× / 1.47× / 1.35× at today's masses).

### 6.1 Knee torque and margins (XH540-W150-T)

Stance at the **straighter candidate** (hold equals the continuous rating without a spring, floored to 0.5°): HD-S **20.0°** (limit 20.3°), HD-M **16.0°** (limit 16.1°). The "configured" candidate of section 9.5 has no definition for the new sizes (section 8, gap 4).

| Quantity (N·m unless noted) | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| High-end mass (kg) | 12.30 | 14.16 | 13.51 | 15.58 | 15.13 | 16.37 |
| Stance flexion | 25.0° | 20.0° | 19.5° | 16.0° | 15.5° | 14.0° |
| Two-leg stance hold | 1.40 | 1.39 | 1.39 | 1.40 | 1.40 | 1.37 |
| Hold ÷ continuous, no assist / with assist | 1.02× / 1.36× | 1.02× / 1.37× | 1.02× / 1.38× | 1.01× / 1.35× | 1.01× / 1.36× | 1.04× / 1.40× |
| One-leg stall margin at the stance, with assist | 2.86× | 2.88× | 2.90× | 2.86× | 2.87× | 2.94× |
| Loading response, one leg, 15°, 1.2 BW; stall margin | 2.05; 3.46× | 2.54; 2.79× | 2.59; 2.74× | 3.19; 2.22× | 3.29; 2.16× | 3.56; 1.99× |
| Two-leg bend to 60°: torque; margin without / with assist | 3.23; 2.20× / 2.48× | 4.01; 1.77× / 1.95× | 4.09; 1.74× / 1.91× | 5.04; 1.41× / 1.52× | 5.19; 1.37× / 1.47× | 5.63; 1.26× / 1.35× |
| Two-leg bend to 90°: torque | 4.57 | 5.67 | 5.79 | 7.13 | 7.34 | 7.96 |
| 90° margin: no assist / stage 1 only | 1.55× / 1.69× | 1.25× / 1.34× | 1.23× / 1.31× | 1.00× / 1.06× | 0.97× / 1.02× | 0.89× / 0.94× |
| Deepest two-leg bend with 1.5×, stage 1 only | 104.4° | 79.2° | 77.2° | 60.9° | 58.9° | 54.0° |

**Reading:** the stance hold and the loading response pass at both new sizes (hold 1.35–1.37× continuous with the assist; at least 2.2× stall in loading response). The **60° bend is 1.95× (HD-S) and 1.52× (HD-M)**, so HD-M passes 60° with almost nothing to spare (1.5× holds only to 60.9° with stage 1 alone). The **90° bend is 1.34× (HD-S) and 1.06× (HD-M) with stage 1 only; HD-M is at 0.996× with no assist at all**, i.e. the load at 90° is slightly above the servo's stall torque if it carried everything. HD-S is like M (1.31×); HD-M is between M and L (L 1.02×). A one-leg bend to 90° is not in the test plan and fails for every single-servo option, as in the proposal.

### 6.2 Knee spring assist: stage 1 and the stage-2 spring for 90° bends

**Stage 1** (the 0.355 N·m assist at the stance, rate 0.2 N/mm assumed, drum radius 0.4 × bar depth), rule of section 9.4, at the stance above:

| Size | Drum radius | Stance | Cord tension at stance | Preload, straight knee | Torque at 0° / 68° / 90° / 135° (N·m) | Stretch at 135° | Cord tension at 135° |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **HD-S** | 11.83 mm | 20.0° | 30.0 N | 29.2 N | 0.345 / 0.378 / 0.389 / 0.411 | 27.9 mm | 34.8 N |
| **HD-M** | 13.48 mm | 16.0° | 26.3 N | 25.6 N | 0.345 / 0.388 / 0.402 / 0.430 | 31.7 mm | 31.9 N |

Spring requirement: rate about 0.2 N/mm (assumed; spring part TBD, for the fabricator), initial tension at or above the preload, working load up to the 135° tension, travel at least the stretch. Stage 1 needs 27.9 and 31.7 mm of stretch at these sizes, more than M (23.8 mm) and L (27.0 mm), about the same as HD (33.7 mm).

**Stage 2** (the lost-motion spring that engages past 60°, specified for M, L and HD in section 9.6 of the gait-gap proposal). The torque it must supply at 90° for a **1.5× two-leg margin** (servo load at most 4.73 N·m) is the load torque at 90°, less 4.73 N·m, less the stage-1 torque at 90°. Solved with the proposal's rule (preload 5 N at engagement; the rate solved so the margin stays at or above 1.5× at every degree from engagement to 90°). My solve reproduced the proposal's M figures exactly at the masses it was written at (0.66 N·m, 11.3 N/mm, 5.3 / 7.1 mm, 65 / 85 N) and L (2.20 N·m, 27.6 N/mm at 56°). The M, L and HD columns below are **re-solved at today's masses** (+0.04 kg from the thumb servos), so they differ slightly from the proposal's own table.

| Item | HD-S | HD-M | M (re-solved) | L (re-solved) | HD (re-solved) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Load torque at 90°, two legs | 5.67 N·m | 7.13 N·m | 5.79 | 7.34 | 7.96 |
| Stage-1 torque at 90° | 0.389 | 0.402 | 0.380 | 0.389 | 0.409 |
| **Stage-2 torque needed at 90°** | **0.55 N·m** | **2.01 N·m** | 0.67 | 2.22 | 2.82 |
| Drum radius (as stage 1) | 11.83 mm | 13.48 mm | 10.1 mm | 11.4 mm | 14.3 mm |
| **Engagement angle** | **60°** (stage 1 alone is 1.95× at 60°) | **60°** (stage 1 alone is 1.52× at 60°) | 60° | 55° | 51° |
| **Spring rate at the cord** | **6.8 N/mm** | **20.4 N/mm** | 11.6 | 27.1 | 19.8 |
| Preload at engagement (estimate, a choice) | 5 N | 5 N | 5 N | 5 N | 5 N |
| Travel, engagement to 90° / to the 100° stop | 6.2 / 8.3 mm | 7.1 / 9.4 mm | 5.3 / 7.1 | 7.0 / 9.0 | 9.7 / 12.2 |
| Working load at 90° / at the 100° stop | 47 / 61 N | 149 / 197 N | 66 / 87 | 194 / 248 | 197 / 247 |
| Stage-2 torque at 90° / at 100° | 0.55 / 0.72 N·m | 2.01 / 2.65 N·m | 0.67 / 0.88 | 2.22 / 2.84 | 2.82 / 3.53 |
| Torque step when the dog engages (5 N × radius) | 0.059 N·m | 0.067 N·m | 0.051 | 0.057 | 0.072 |
| Minimum two-leg margin, engagement to 90° | 1.50× | 1.50× | 1.50× | 1.50× | 1.50× |
| Stage-2 torque at 68° (swing) / loaded speed there, ÷ scaled bar | 0.19 N·m / 359°/s (0.645) | 0.58 N·m / 332°/s (0.638) | 0.22 / 356 (0.66) | 0.86 / 314 (0.62) | 1.27 / 290 (0.57) |

Notes. (1) HD-S needs a gentle spring (6.8 N/mm, 47 N at 90°), the softest of any size that needs one; **HD-M needs the stiffest after L and HD: 20.4 N/mm and 149 N**, and its 60° margin (1.52×) is the thinnest of the two. If the HD-M mass rises by about 1.5 % the stage-1 margin at 60° falls below 1.5× and the engagement angle must move earlier, as the proposal does at L (55° re-solved, 56° in the proposal) and HD (51°, 52°). (2) Stage 2 at 68° costs HD-M 0.58 N·m of swing torque, about 0.07 of the scaled speed ratio (0.705 → 0.638 if the knee still had to move fast at 68°); at HD-S it costs 0.19 N·m. (3) The proposal's dog loads, the 100° stop and the knee-pin check apply unchanged: **with the stage-2 cord load at the 100° stop added arithmetically to the 3 × weight pin load, the pin yield margin is 2.74× (HD-S) and 1.75× (HD-M)** (HD 1.49×, L 0.91× with its 5/16 in pin), so the 3/8 in pin is adequate at both. (4) The stage-2 spring is **TBD, for the fabricator to source to this spec**; nothing is added to the BOM.

### 6.3 Ankle stiffness and torque (STS3250)

**Required torque against the rating.** The STS3250 is 4.90 N·m stall (50 kg·cm at 12 V, used at 11.5 V; the scaling is not published: TBD) and 1.57 N·m rated (16 kg·cm), the repo's continuous figure. Static need per ankle with the repo's assumption (CoM held within 10 mm of the ankle axis), at the high-end mass:

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| One-leg stance, 10 mm offset (N·m) | 1.20 | 1.38 | 1.32 | 1.52 | 1.48 | 1.60 |
| ÷ rated 1.57 (continuous margin; below 1.0 is over the rating) | 1.31× | 1.13× | 1.19× | 1.03× | 1.06× | 0.98× |
| Stall margin, one leg | 4.08× | 3.55× | 3.72× | 3.22× | 3.32× | 3.07× |
| Two-leg, per ankle (N·m) | 0.60 | 0.69 | 0.66 | 0.76 | 0.74 | 0.80 |
| CoM held at the toe edge of the support polygon (sim, mm from the ankle axis) | 39.6 | 42.6 | 45.5 | 48.5 | 51.5 | 51.5 |
| Two-leg ankle torque there, per ankle (N·m) / stall margin | 2.39 / 2.05× | 2.96 / 1.66× | 3.01 / 1.63× | 3.71 / 1.32× | 3.82 / 1.28× | 4.13 / 1.19× |
| Farthest CoM offset that keeps 1.5× stall, two legs (mm) / share of the polygon front | 54.2 / 100 % | 47.1 / 100 % | 49.3 / 100 % | 42.8 / 88 % | 44.1 / 86 % | 40.7 / 79 % |
| Farthest CoM offset in one-leg stance that stays within stall (mm) | 40.6 | 35.3 | 37.0 | 32.1 | 33.1 | 30.5 |

The ankle goes from comfortable at S and M to **no margin at HD-class sizes**: the one-leg stance at 10 mm offset is 1.38 N·m at HD-S (a 1.13× margin on the rating), 1.52 N·m at HD-M (**1.03×**), 1.48 N·m at L (1.06×) and 1.60 N·m at HD (**0.98×**; below 1.0× is over the rating). The stall margin at a 10 mm offset is at least 3.1× in one-leg stance and twice that with both feet down, but if the CoM leans to the front of the foot the ankle reaches 1.5× stall at 42.8 mm at HD-M (88 % of the 48.5 mm to the toe edge) against 47.1 mm at HD-S (the toe edge is at 42.6 mm, so HD-S keeps 1.5× over its whole foot) and 40.7 mm at HD (79 %). This is the same effect the sim shows as the ankle saturating at 100 % of stall at L and HD.

**Stiffness sweep (MuJoCo run, labeled).** I ran the repo's MuJoCo servo-only standing test (`sim/mujoco/build_model.py`, `sim/mujoco/stand_test.py`; MuJoCo 4.1.0) on a **copy** of main at 935b810 with the two sizes added; the original folder is untouched. Settings: 30 s hold, XH540-W150-T knees with the stage-1 assist, the straighter stance trim (20.0° / 16.0° for the new sizes, now the sim default), the servo integral gain at the sim's new value of 0, damping 0.015 kp, ankle gain swept as kp = 4.90 N·m ÷ kp_rad (kp_rad 0.03 to 0.4 is 163 to 12 N·m/rad per ankle; the repo default kp_rad 0.05 is 98). P = stood (pelvis within 10 %, no actuator at 99 % of stall for 0.5 s), . = fell. One deterministic run per cell.

| Size, mass case (kg) | 163 | 123 | 98 | 82 | 65 | 49 | 39 | 33 | 25 | 20 | 16 | 12 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S, mid (11.53) | P | P | P | P | P | P | . | P | P | P | P | . |
| **HD-S**, mid (13.28) | P | P | P | P | P | P | P | P | P | P | P | P |
| M, mid (12.64) | P | P | P | P | P | P | P | P | P | P | P | P |
| **HD-M**, mid (14.56) | P | P | P | P | P | P | P | P | P | P | P | P |
| L, mid (14.14) | P | P | P | P | P | P | P | P | P | P | P | P |
| HD, mid (15.28) | P | P | P | P | P | P | P | P | P | P | P | P |
| S, high (12.30) | P | P | P | P | P | P | P | P | P | P | P | P |
| **HD-S**, high (14.16) | P | P | P | P | P | P | P | P | P | P | P | P |
| M, high (13.51) | P | P | P | P | P | P | P | P | P | P | P | P |
| **HD-M**, high (15.58) | P | P | P | P | P | P | P | P | P | P | P | P |
| L, high (15.13) | P | P | P | P | P | P | P | P | P | P | P | P |
| HD, high (16.37) | P | P | P | P | P | P | P | P | P | P | P | P |

(Column heads are N·m/rad per ankle.) **Result: with the integral term at 0 the servo-only hold has no stiffness threshold at the new sizes or at M, L and HD in this range:** every cell of HD-S, HD-M, M, L and HD stood at the mid and high mass cases, and S fell at only 39, 12 N·m/rad at mid mass. Low mass case also run (163–33 N·m/rad): S falls at 98; HD-S falls at 82, 65; M falls at 163; HD-M stands at every gain; L stands at every gain; HD stands at every gain (isolated cells with no monotone pattern, so not a threshold). The earlier threshold (the one the committed `sim/mujoco/results/gain_study.json` and my first sweep show) came from the integral limit cycle that main now removes (`sim/mujoco/README.md`, step 1); the committed `standing_result_*.json` files are from before that change. **The brief's statement that the sim "stood at 24.5 N·m/rad and fell at 19.6" does not match anything committed**: `sim/mujoco/results/gain_study.json` is M, mid mass, XM540 / XH540, 10 s, damping 0.03 kp, and its stood/fell boundary is at 49 and 39 N·m/rad (XM540 knee) and 65 and 49 (XH540 with assist); in this sweep 24.5 (kp_rad 0.2) and 19.6 (0.25) stand at every size at both mass cases.

**Where the ankle limit shows up instead: torque and heat.** The Basic-tier quiet-standing check (`sim/mujoco/standing_check.py`, 30 s, ideal vs realistic sensing, the controller of `sim/mujoco/basic_tier.py`) run on the same copy gives the ankle pitch load directly. The S, M, L and HD rows reproduce the committed `sim/mujoco/results/standing_check.md` row for row (the M low-mass case is not repeated here).

| Size | Mass case | kg | Sensing | Result | Ankle peak, % of stall | Ankle RMS ÷ continuous | Knee peak, % of stall |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | mid | 11.53 | ideal | stood | 71 | 0.75 | 29 |
| S | mid | 11.53 | real | FELL at 1.6 s | 100 | 1.71 | 24 |
| S | high | 12.30 | ideal | stood | 56 | 0.88 | 28 |
| S | high | 12.30 | real | FELL at 1.6 s | 100 | 1.79 | 26 |
| **HD-S** | mid | 13.28 | ideal | stood | 86 | 0.43 | 29 |
| **HD-S** | mid | 13.28 | real | stood | 81 | 0.81 | 29 |
| **HD-S** | high | 14.16 | ideal | stood | 100 | 0.79 | 25 |
| **HD-S** | high | 14.16 | real | stood | 100 | 1.08 | 25 |
| M | mid | 12.64 | ideal | stood | 70 | 0.49 | 23 |
| M | mid | 12.64 | real | stood | 97 | 0.85 | 25 |
| M | high | 13.51 | ideal | stood | 62 | 0.92 | 21 |
| M | high | 13.51 | real | stood | 76 | 0.97 | 22 |
| **HD-M** | mid | 14.56 | ideal | stood | 100 | 1.03 | 25 |
| **HD-M** | mid | 14.56 | real | stood | 100 | 1.01 | 21 |
| **HD-M** | high | 15.58 | ideal | stood | 100 | 1.49 | 30 |
| **HD-M** | high | 15.58 | real | stood | 100 | 1.21 | 24 |
| L | mid | 14.14 | ideal | stood | 91 | 0.68 | 19 |
| L | mid | 14.14 | real | stood | 100 | 1.04 | 27 |
| L | high | 15.13 | ideal | stood | 100 | 1.10 | 25 |
| L | high | 15.13 | real | stood | 100 | 1.31 | 37 |
| HD | mid | 15.28 | ideal | stood | 100 | 0.73 | 31 |
| HD | mid | 15.28 | real | stood | 100 | 1.34 | 29 |
| HD | high | 16.37 | ideal | FELL at 3.2 s | 100 | 2.59 | 44 |
| HD | high | 16.37 | real | stood | 100 | 1.55 | 39 |

Ankle RMS above 1.0× the continuous rating (1.57 N·m) is a heating problem for a servo with no published thermal limit here (TBD, bench). **HD-S** is at or under it in three of four rows (0.43–1.08×) but reaches 100 % of stall at the high mass; **HD-M is at or above it in all four rows (1.01–1.49×) and at 100 % of stall in all of them**, like L (0.68–1.31×) and HD (0.73–2.59×). The ideal-sensing HD-M high row has a CoP sway of 1,912 mm/s, far above every other row, and is marked stood; the committed HD high ideal row fell at 3.2 s. Treat single rows as indicative. These runs use the sim's default ankle gain (kp_rad 0.05); the sweep above shows gain is not what limits them.

**What this means for the design.** The ankle needs more **torque and thermal headroom**, not more stiffness, at HD-M (and at L and HD, which already have this problem): the static one-leg need is 97 % of the 1.57 N·m rating at HD-M, the closed-loop RMS is 1.0–1.5× it, and the stall torque (4.90 N·m) is only 1.3× the torque of a CoM at the toe edge. HD-S sits between M and L: under the rating on average, at 100 % of stall at the high mass. The STS3250's real position-loop stiffness and its torque at 11.5 V are not published here (TBD, bench), so the sweep's gains are the model's, not a measured spec.

### 6.4 Knee speed gap against the size-scaled target

Target (Craig, 10:26 PM PT): human knee toe-off velocity 292.7°/s scaled by √(1740 mm ÷ H) (Froude). XH540-W150-T at 11.5 V: 406.7°/s no-load (67.8 rpm, interpolated), 6.82 N·m stall; loaded speed = no-load × (1 − load ÷ stall) with the proposal's swing load (shank 0.319 kg at mid-length, inertia m·L²/3, an acceleration to 292.7°/s in 0.1 s, plus the 0.355 N·m stage-1 assist at 68°). The method reproduces the proposal's 372 / 369 / 366 / 365°/s.

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Height H (mm) | 449 | 483 | 516 | 550 | 584 | 584 |
| Scaled target (°/s) | 576.2 | 555.6 | 537.5 | 520.6 | 505.2 | 505.2 |
| Swing load at 68° with stage 1 (N·m) | 0.593 | 0.616 | 0.640 | 0.664 | 0.690 | 0.690 |
| XH540 loaded speed (°/s) | 371.4 | 370.0 | 368.6 | 367.1 | 365.6 | 365.6 |
| **Loaded ÷ target** | 0.644 | **0.666** | 0.686 | **0.705** | 0.724 | 0.724 |
| No-load ÷ target | 0.706 | 0.732 | 0.757 | 0.781 | 0.805 | 0.805 |
| Shortfall, loaded (°/s) | 204.8 | 185.6 | 168.9 | 153.5 | 139.7 | 139.7 |
| Loaded ÷ absolute human 292.7°/s (the earlier reading) | 1.269 | 1.264 | 1.259 | 1.254 | 1.249 | 1.249 |

**The gap is bigger at the smaller sizes and never closes.** The target rises as the robot gets shorter (576 / 556 / 537 / 521 / 505°/s from S to L), while the servo's loaded speed barely changes (371 → 366°/s). The loaded ratio is **0.666 at HD-S** (between S 0.644 and M 0.686) and **0.705 at HD-M** (between M 0.686 and L 0.724): a shortfall of 186°/s and 154°/s. It follows H alone, so HD-class parts do not change it. Hitting the bar at HD-S would need 1.50× the XH540's loaded speed. Section 12 of the gait-gap proposal already carries HD-S and HD-M at placeholder inputs (ratios 0.67 and 0.71); these are the same within rounding. Stage 2 lowers the speed at 68° (section 6.2) but not below engagement, which is above toe-off flexion (about 47.6°).

**Raised bar (Craig, 2026-12-10 12:10 AM PT).** The target above is the toe-off bar. The pass/fail bar is now the calibrated human peak, 390.9 °/s ÷ √(H ÷ 1740): **770 / 742 / 718 / 695 / 675 / 675 °/s at S / HD-S / M / HD-M / L / HD** (`docs/mechanical/GAIT_GAP_PROPOSAL.md` section 2.1.2, `bom/swing_speed_bar.py`). The XH540-W150-T loaded would reach 0.46 / 0.47 / 0.48 / 0.49 / 0.51 / 0.50 of it (not adopted). The adopted AK45-10 knee, loaded, estimate: at **22.2 V it meets the bar at all six sizes**; at **21.0 V it meets M, HD-M, L and HD and misses S (0.950) and HD-S (0.981)**; at the 18.0 V cut it meets none (0.80–0.90) Ratios in the table above are against the toe-off bar and are kept as the record.

### 6.5 Power branches, BMS and pack

Servos, converters and the main feed are the same as at every size, so the stall-sum bounds do not change with s (they are as on main with the two thumb-opposition servos: hip/knee branch **15.7 A** on a 20 A converter and fuse; 12 V rail 69.2 A; 6 V rail 69.9 A; battery side **about 117.2 A** against the 125 A MEGA fuse (6 % under), the DALY 200 A BMS (1.71×) and the Nexus pack's 180 A continuous (1.54×); `docs/overview/SYSTEMS_SPEC.md` section 12). Harness runs scale with s, so the wire drop at HD-S and HD-M is no worse than at L and HD (shorter by 17 % and 6 %; an estimate, the repo's run lengths are assumptions). The pack's 216 Wh and the PCM hold (about 44–47 min) do not depend on size. The two-level battery current limit Craig approved at 11:00 PM PT (100 A averaged over 10 s, peaks up to the 117.2 A bound for at most 2 s; spec only) is size-independent and applies unchanged. **Nothing changes** unless the knee actuator or pack is changed under the gait-gap proposal's section 12 (a 6S pack, a different BMS limit): then the pack volume in section 6.6 grows.

### 6.6 Torso and pelvis packaging for the Nexus pack (the hardest fit)

**Update since the first draft of this section: main now has two packaging checks.** Craig approved at 10:40 PM PT that M moves its battery and electronics to the pelvis as S does, and `bom/pelvis_packaging.py` (`docs/overview/SYSTEMS_SPEC.md` section 14 item i) checks the **selected parts** instead of the model's volume guesses (pack 206–288 cm³, converters and BMS 60–120 cm³). That check says **no size fits**: the DALY BMS (176.7 mm) fits no torso or pelvis in any orientation, the five Blue Sea blocks are 1,508 cm³, and every torso is 178–312 % full (needs-OK item 1a in `docs/DECISIONS.md`). I ran both checks with the two new sizes added to a copy (a size is either "in the torso" or "core set moved to the pelvis", the S / M arrangement; the S and M rows with the move and the L and HD rows without it reproduce the generated block on main).

| Size | Torso gross (cm³) | Model fill, battery and electronics in the torso | Model fill, core set moved to the pelvis | Selected hardware, all in the torso | Selected hardware, core set moved (BMS, contactor, fuse blocks stay) | Pelvis bay for the core set vs torso height | Bay for the whole selected set |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 1,053 | 135–154 % | 110–115 % | 372–376 % | 308–312 % | 150 mm vs 129.3 mm (**taller than the torso**) | 612 mm |
| **HD-S** | 1,309 | 109–123 % | 88–92 % | 315–319 % | 247–251 % | 171 mm vs 139.1 mm (**taller than the torso**) with the Nexus; **136.7 mm (fits) with Craig's 4S2P build** (section 11) | 570 mm |
| M | 1,599 | 89–101 % | 72–76 % | 245–248 % | 203–206 % | 142 mm vs 148.6 mm (fits) | 463 mm |
| **HD-M** | 1,935 | 74–84 % | 60–62 % | 213–216 % | 167–170 % | 131 mm vs 158.4 mm (fits) | 439 mm |
| L | 2,315 | 62–70 % | 50–52 % | 178–180 % | 140–142 % | 117 mm vs 168.2 mm (fits) | 390 mm |
| HD | 2,315 | 62–70 % | 50–52 % | 178–180 % | 140–142 % | 117 mm vs 168.2 mm (fits) | 390 mm |

The core set is the pack, 12 converters, OVP modules, MEGA fuse, bus bars and the logic converter (heights at 75 % packing, an ESTIMATE; 6 mm floor). **HD-M behaves like M:** the core set with the Nexus pack needs 131 mm of bay height against a 158.4 mm torso, and the BMS, contactor and fuse blocks do not fit (item 1a again). **HD-S is worse than any other size:** its core set needs **171 mm** of bay height (the 93 mm Nexus pack on end, a 92.3 × 75.2 mm footprint) against a torso height of only 139.1 mm; with the Rapid pack instead it still needs 142 mm. Model fill with the pack left in the torso is 109–123 % (FAIL) at HD-S and 74–84 % (PASS) at HD-M, so the SCALE.md table would show HD-S as the one new FAIL.

My own check below uses the Nexus pack at its real 475 cm³ and the BMS inside the contents (the contents list the SYSTEMS_SPEC item used before 10:40 PM PT); it is stricter than the model and milder than the selected-parts check. At S and M the pack is now in the pelvis by decision, so the M column here is the comparison case only.

My check. Method: the repo's torso and pelvis checks (`sim/variants.py` `torso()`, `pelvis()`; `docs/overview/SCALE.md` conflict i, `docs/overview/SYSTEMS_SPEC.md` section 14 item i). Torso gross box = 0.288 H × 0.259 H × 70 s mm; pelvis footprint = hip width 0.191 H × depth 70 s mm. Contents are the **post-switch** ones the SYSTEMS_SPEC item uses: hand pack 480 + PCM 466 + SBC dev kit 166 + fan 16 + pack (Nexus 475; Rapid 260 at S and M) + DALY BMS 245 + other electronics 60–120 + speakers 30–80 cm³. The method reproduced the SYSTEMS_SPEC item i figures as they stood before 10:40 PM PT: S 110–115 % with the pack and electronics in the pelvis (needing 94–104 mm of pelvis height), M 108–115 % and L, HD 84–88 %. Item i on main now uses the two checks above instead.

| Check | S (moved by decision) | **HD-S** | M (moved by decision; comparison) | **HD-M** | L, HD |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Torso gross volume (cm³) | 1,053 | **1,309** | 1,599 | **1,935** | 2,315 |
| Torso contents with the pack in the torso (cm³) | 1,723–1,833 (Rapid) | **1,938–2,048** | 1,723–1,833 (Rapid) | **1,938–2,048** | 1,938–2,048 |
| Fill, pack in the torso | 164–174 % | **148–156 % FAIL** | 108–115 % FAIL | **100–106 % FAIL (marginal)** | 84–88 % PASS |
| Hip width 0.191 H; two stacked hip blocks need 94.4 mm | 85.8 mm FAIL (−8.6) | **92.3 mm FAIL (−2.1)** | 98.6 mm PASS | **105.0 mm PASS (+10.6)** | 111.5 mm PASS |
| Torso height 0.288 H against the 132.5 mm hip-block stack | 129.3 FAIL | **139.1 PASS** | 148.6 PASS | **158.4 PASS** | 168.2 PASS |
| Pelvis footprint, 0.191 H × 70 s (mm) | 85.8 × 70.0 | **92.3 × 75.3** | 98.6 × 80.5 | **105.0 × 85.8** | 111.5 × 91.0 |
| Move pack + BMS + electronics (780–840 cm³) to the pelvis: pelvis height needed | 94–104 mm (Rapid, 565–625 cm³) | **112–121 mm** | 71–79 mm | **87–93 mm** | 77–83 mm |
| Torso fill after that move | 110–115 % | **88–92 %** | 72–76 % | **60–62 %** | 50–52 % |
| Move only the pack (475 cm³): pelvis height; torso fill | 43 mm; 139–149 % (Rapid 260) | **68 mm; 112–120 % FAIL** | 33 mm; 92–98 % | **53 mm; 76–81 %** | 47 mm; 63–68 % |

**Flag, HD-S: the Nexus pack does not fit anywhere with the current architecture.**

- **In the torso:** 148–156 % full. The smallest scale at which the Nexus pack, BMS and electronics stay in the torso is s = 1.225 (low) to 1.249 (high), since the torso volume is 1,053 s³ cm³. That is exactly where HD-M sits, which is why HD-M is at 100–106 %.
- **In the pelvis, as at S:** the torso then holds (88–92 %), but the pelvis must be **112–121 mm tall** in a 92.3 × 75.3 mm footprint (S needs 94–104 mm); the pelvis height is not drawn (TBD). The pack itself is 93 × 71 × 72 mm: standing on its 71 × 72 mm end it leaves only 21 mm of the 92.3 mm width and **3.3 mm of the 75.3 mm depth** (1.6 mm per side) before any wall, and it leaves no footprint for the 176.7 × 66 × 21 mm BMS beside it (the pack's footprint is 5,112 mm², the BMS on edge 1,386 mm², together 6,498 mm² of 6,942 mm² before walls, 94 %). Treat the Nexus pack in an HD-S pelvis as **not feasible** without a redesign.
- **The hip blocks** are 2.1 mm wider than the hip at HD-S (94.4 vs 92.3 mm), the same defect S has (8.6 mm) at a smaller size. The smallest scale where two stacked blocks fit the hip is s = 1.101 (H 494 mm).

**HD-M** is a marginal fail in the torso (100–106 % with the pack, BMS and electronics) and passes if the pack alone moves to the pelvis: the pelvis then needs 53 mm of height in a 105.0 × 85.8 mm footprint (the pack's 71 × 72 mm end fits with 34 × 14 mm to spare) and the torso falls to 76–81 %. That is the same type of change that Craig approved for S (t331u), so it is an easy fit compared with HD-S, but it is a layout change and is listed under "needs Craig's OK".

**Options for HD-S (design choices; none is applied, the document keeps the Nexus pack as the request says):** (a) **drop HD-S** and keep HD-M as the smallest HD-class size; (b) keep HD-S but give it the **S and M pack** (Turnigy Rapid 4S1P 5.0 Ah, 74.0 Wh, 490 g, 260 cm³), in the pelvis as at S: that is not HD-class battery, it saves 0.41 kg and $215.24, and it still fails the S torso and hip checks by the same margins as S does today; (c) **raise the scale** of the small HD to s ≥ 1.10 (hip blocks fit) and use the pelvis for the pack, which makes it a different size than the midpoint; (d) a smaller 4S pack of similar quality, **TBD** (none is in the BOM; the repo rejected the Nexus 4S2P at 120 A, 1.05× the bound). **Conservative call (listed under "needs Craig's OK"): HD-S is carried at the Nexus pack, flagged FAIL on packaging, until Craig picks.**

Cross-impact with the knee proposal: section 12 of `docs/mechanical/GAIT_GAP_PROPOSAL.md` recommends an AK60-6 knee (Ø79 mm) and a 6S pack. The HD-S bar is 52.17 × 29.56 mm and the HD-M bar 53.70 × 33.69 mm, so a Ø79 mm knee is wider than the bar at both sizes (its own open item 1), and a 6S pack is larger than the 4S pack that already does not fit HD-S (volume not in the repo: TBD).

## 7. Decisions, calls and open items

### 7.1 Jade's calls for Craig's review (easy calls, already made)

| Call | What | Why |
| :--- | :--- | :--- |
| Scales | HD-S s = 1.075, HD-M s = 1.225 (midpoints) | The request named no scale; midpoints keep the ladder even (about 0.075 apart); H 483 and 550 mm are inside the 450–600 mm class |
| Names | `HD-S` and `HD-M` | Follows S / M / L / HD; cheap to change |
| HD-class parameters | wall_k 1.5, 3/8 in pin, Heavy skin, Nexus pack, dev kit, undrawn × `wall_k` | Every HD-specific choice found in the repo; the pin fits the scaled bar (section 2) |
| Pack at HD-S | Kept as the Nexus pack in sections 2–6 (the before state), flagged FAIL; **Craig picked the custom 4S2P P50B build at 11:21 PM PT, applied in sections 1 and 11** | The request said HD-class components; the fix was a design choice (section 6.6) |
| Stance used for the new sizes | Straighter candidate: HD-S 20.0°, HD-M 16.0° (XH540 rule) | The configured candidate has no definition for new sizes; Craig left the stance question open |
| Stage-2 engagement | 60° at both (stage 1 alone holds 1.5× at 60°) | Craig's 60°; HD-M has only 1.52× there, flagged |
| Dock volume | Interpolated linearly in s between the S, M and L dock volumes | The dock is sized in `docs/build/FAB_GUIDE.md` for S, M, L only; against using L's volume the effect is $3.45 (HD-S) and $1.15 (HD-M) |
| Cost method | Same pro-rata method as main, which now includes the two thumb-opposition servos | Keeps the new sizes comparable with the four existing totals |

### 7.2 Needs Craig's OK (design decisions only)

**Craig decided items 1–3 at 11:09 PM PT (section 10):** HD-S gets a smaller 4S pack (options in 10.2, needs his pick); HD-M puts battery and electronics in the pelvis as M does (applied, 10.1); HD-M, L and HD get a stronger ankle (proposal in 10.3, needs his OK). The text of the three items below is kept as it was asked.

1. **HD-S packaging (section 6.6) — decided at 11:21 PM PT: the 4S2P P50B build (section 11); the hip-block width and the torso-fill items below stay open.** The Nexus pack does not fit HD-S: the pelvis core set needs 171 mm of bay height against a 139.1 mm torso, the model torso is 109–123 % full with the pack in it, and the hip blocks are 2.1 mm too wide. Which option: drop HD-S; HD-S with the S/M Rapid pack in the pelvis (still 142 mm of bay); a larger small-HD scale (s ≥ 1.10); or a smaller 4S pack to be found. Until then HD-S is carried as FAIL.
2. **HD-M layout (section 6.6).** Do as M (Craig-approved at 10:40 PM PT): the pack and the core set go to the pelvis, which needs 131 mm of bay against a 158.4 mm torso (M: 142 mm against 148.6), or keep everything in the torso and accept the marginal fail of my stricter check (100–106 %). The BMS, contactor and fuse blocks do not fit at any size (item 1a on main).
3. **HD-M ankle.** At HD-M the STS3250 is at 97 % of its 1.57 N·m rating in static one-leg stance, 1.0–1.5× it in the Basic-tier standing check and at 100 % of stall (HD-S: 88 % of the rating, 0.43–1.08× in the check). Accept the STS3250 at HD-S and HD-M with a thermal watch, or ask for a stronger ankle at HD-M, L and HD together (the same limit applies there). Gain tuning does not fix it.
4. **HD-M's thin 60° margin (1.52×).** Engage stage 2 at 60° as specified, or earlier (the proposal's choice at L and HD) to leave margin for mass growth.
5. **Scales.** Whether midpoints (1.075 and 1.225) are what Craig wants; the hip-block fit argues for HD-S at s ≥ 1.10 if HD-S is kept.

### 7.3 For the fabricator (sourcing and measurement; not Craig's items)

- The stage-2 (deep-bend) spring for each new size, to the section 6.2 spec (HD-S 6.8 N/mm, 5 N preload, 6.2 mm travel to 90°, 47 N at 90°; HD-M 20.4 N/mm, 5 N, 7.1 mm, 149 N); the stage-1 spring at 0.2 N/mm with 27.9 / 31.7 mm of stretch; cords, drum 2, the lug and dowel material.
- XH540-W150-T stock and ordering (two per robot, as everywhere); the hole-drawing download; the 44 vs 45 mm depth check.
- The Nexus pack's QS8 lead re-termination; the STS3250 position-loop stiffness (bench) and its torque at 11.5 V; the actual pelvis dimensions once drawn.
- Weigh the as-built robot against the section 4 masses; bench-check the knee speed against load.

## 8. Gaps found (for the other jobs to fix; none is fixed here)

1. **`bom/build_bom.py` hard-codes four sizes.** `SIZES`, `SC`, `SK` (skin g), `FR` (frame g), `DV` (dock cm³), `cw` (clevis width), every quantity list such as `[0,0,1,1]`, `same()` (four copies) and the whole-pack and table code assume four columns. Adding two sizes means adding two columns and values for those lists; section 5 gives the values.
2. **`sim/variants.py` torso and mass blocks use volume guesses.** `TORSO_CONTENTS` still has the 4S1P battery at 206–288 cm³ and a 60–120 cm³ converters guess, so the generated `docs/overview/SCALE.md` torso table shows L and HD at 62–70 % while the selected-parts check of `bom/pelvis_packaging.py` gives 178–180 %, and the generated table would show HD-S at 109–123 % and HD-M at 74–84 %. `PELVIS_AT` covers S and M only: HD-S and HD-M need entries if they follow the M decision (the check script iterates `VARIANTS`, so the rows appear once the sizes are added). `total_kg()` there is the pre-switch total; only `bom/mass_budget.py` has the post-switch one.
3. **`cad/unit1_master.scad` and `cad/knee_assist.scad` tables** need the two rows; `knee_assist.scad` also tests `variant == "HD"` for the pin and has per-size engagement conditionals (`engage_deg`) that need entries (60° for both new sizes). `cad/hip_block.scad` is now 132.5 mm tall (XM540 hip roll), while `BLOCK_STACK_H` in `sim/variants.py` is 129.5 mm (the shoulder block) and is used for both.
4. **Stance candidates (section 9.5 of the gait-gap proposal).** Craig chose the straighter option-I stance as the sim default at 10:40 PM PT, so the configured candidate A is no longer the working stance. It is still the only one `firmware/include/config.h` carries (29.95° / 24° / 19° / 17° at S / M / L / HD), and `config.h` has no entries for HD-S and HD-M and fixes L1 = L2 = 110 mm. The straighter table in section 9.5 (25.0 / 20.0 / 15.5 / 14.5°) is one mass revision behind main: this method, at today's masses, gives 25.0° / 19.5° / 15.5° / 14.0° at S / M / L / HD (M and HD move by 0.5° with the thumb servos) and **20.0° at HD-S, 16.0° at HD-M**.
5. **`sim/mujoco/` has per-size tables with no entry for the new sizes:** `STANCE_TRIM_Y` and `KNEE_ASSIST` in `sim/mujoco/build_model.py` (the scratch run used Y −232.3 / −266.2 mm, the same rule as the existing rows: 2 L cos(flexion/2) minus about 0.6 mm; and preload 29.2 / 25.6 N, drum 11.825 / 13.475 mm), the `CASES` list in `sim/mujoco/standing_check.py`, and the `sim/mujoco/knee_stance_study.py` size loop. Its battery line still adds 134 g "Panther" at L and HD (stale; the total is reconciled to the budget afterwards), and the stage-2 spring is not modelled.
6. **Ankle limit at HD-class sizes, and stale standing results.** The STS3250 saturates at 100 % of stall in the Basic-tier standing check at HD-M, L and HD (and at HD-S at the high mass), with RMS 1.01–1.49× the continuous rating at HD-M (section 6.3). Static one-leg need is 88 % of the rating at HD-S, 97 % at HD-M, 94 % at L and 102 % at HD. The servo-only hold no longer has a stiffness threshold (integral gain 0), but `sim/mujoco/results/gain_study.json`, `standing_result_*.json` and the README lines that describe them are from before that change and still show the old threshold and falls at S, L and HD; the brief's "stood at 24.5, fell at 19.6" matches none of them. The STS3250's real position-loop stiffness, thermal limit and torque at 11.5 V are unknown (TBD, bench).
7. **HD-S hip blocks are 2.1 mm too wide** and the pelvis height is undrawn (TBD) while HD-S needs 171 mm of core-set bay (more than its 139.1 mm torso height); S has the same open items. `cad/pelvis_bay.scad` has per-size envelopes for S and M only.
8. **`docs/mechanical/GAIT_GAP_PROPOSAL.md` section 12** carries HD-S and HD-M at placeholders (14.10 and 15.52 kg, interpolated stances); this document's values at today's budget are 14.16 and 15.58 kg (high ends, with the thumb servos) and stances of 20.0° and 16.0°. Its rows should be recomputed from section 6 here. Its recommended AK60-6 knee (Ø79 mm) does not fit the bar at either new size, and a 6S pack worsens the packaging of section 6.6.
9. **Speed model inputs.** The swing-load model keeps the shank at 0.319 kg at every size (not scaled with s) and uses the absolute 292.7°/s for the 0.1 s acceleration; a scaled target would lower the loaded ratio by under 0.01. The no-load speed is interpolated, not read from the ROBOTIS graph.
10. **Tests and docs that count four sizes:** `test/sim/test_variants.py`, `test/parts/test_mass.py`, `test/parts/test_bom.py` (the README totals check), `docs/overview/SPEC_SHEET.md`, `docs/overview/SYSTEMS_SPEC.md` section 12 and the README status line will need the new rows after integration, and `docs/parts/BOM.md` needs two more columns (it will once `bom/build_bom.py` has them).
11. **Unverified in the repo for any size:** the second spring part, the XH540 mounting pattern, the stage-2 axial fit beside the tibia tongue (15 mm stack, tibia not drawn).
12. **`bom/current_study.py` and `docs/electrical/CURRENT_LIMIT_STUDY.md` have four sizes** (`SIZES = ("S", "M", "L", "HD")`; the decision log marks HD-S and HD-M pending). The servos and the battery-side bounds are the same at the new sizes and the study's standing fractions come from the M run and are used at every size, so its size-specific inputs are only the masses; it needs the two sizes added to be complete.

## 9. Method and reproducibility

All numbers come from running the repo's own code on a scratch copy with two added table rows (the originals are not edited): `sim/variants.py` `lines()` and `torso()`; `bom/mass_budget.py` `final()` and `ladder()` with `BATTERY` and `DEVKIT_SIZES` extended; `bom/build_bom.py` evaluated with the HD column at the new `SC`, `SK`, `FR`, `DV` and pin length; `cad/unit1_master.scad` and `cad/knee_assist.scad` rendered with `openscad --hardwarnings` (femur volumes by summing STL tetrahedra); `sim/unit1_sim.py` `knee_torque`, `knee_spring`, `max_flex_for` and `pin_stress`; and the MuJoCo standing test and quiet-standing check of `sim/mujoco/` (MuJoCo 4.1.0, main at 935b810) with the stance trim and the stage-1 assist for each new size. Stage 2 uses the rule of section 9.6 of the gait-gap proposal; the solved rate is the smallest 0.05 N/mm step that keeps 1.5× at every 0.1° from engagement to 90°. Reproduced checks: femur volumes (47.68 / 81.26 / 120.68 / 184.56 cm³), masses (all four sizes), the four existing pro-rata totals (S $10,673.84, M $10,718.74, L $11,040.68, HD $11,142.55), the proposal's M stage-2 values, the L stage-2 values and the HD speed and pin figures. Dates and times are America/Los_Angeles.

## 10. Follow-up to Craig's decisions of 11:09 PM PT (2026-12-09)

Written about 11:40 PM PT against main at a579d52 (BMS fit options on main; Craig picked option A, the Enepaq TinyBMS s516, at 11:12 PM PT, and another job is applying it to the BOM). Craig decided three things (logged in `docs/DECISIONS.md`): (1) HD-S gets a **smaller 4S pack** so that its pelvis core set fits; (2) **HD-M puts its battery and electronics in the pelvis, as M does**; (3) HD-M, L and HD get a **stronger ankle**. Items 1 and 3 below are **proposals that need Craig's pick**; no BOM, mass-budget, CAD or test file is changed. All masses, volumes, heights and runtimes are **estimates** unless a vendor source is given.

### 10.1 HD-M: core set in the pelvis (applied)

Applied as M was at cfc87a0: `sim/variants.py` `PELVIS_AT` now lists HD-M behind a guard (`for n in ("S", "M", "HD-M") if n in VARIANTS`), so it takes effect as soon as the integration job adds HD-M to `VARIANTS` and is a no-op until then (an unguarded key would raise a KeyError in `report()` and `bom/pelvis_packaging.py`). Numbers, from `bom/pelvis_packaging.py` run on a copy with HD-M added (estimates, 75 % packing, 6 mm floor):

| HD-M | Before (all in the torso) | After (core set in the pelvis) |
| :--- | :--- | :--- |
| Model torso fill | 74–84 % | **60–62 %** |
| Selected-hardware torso fill (DALY BMS counted, as in section 6.6) | 213–216 % | 167–170 % |
| Same, with the TinyBMS (option A) in the bay slot instead of the DALY in the torso (245 cm³ less) | — | about 155–157 % (estimate; the BOM change landed at the 11:11 PM PT commit, `bom/pelvis_packaging.py`) |
| Pelvis bay height for the core set (Nexus 4S3P) | — | **131.5 mm vs the 158.4 mm torso (fits, 26.9 mm spare)** |
| Model pelvis (pack + electronics guess, 266–408 cm³, 105.0 × 85.8 mm) | — | 30–45 mm |
| TinyBMS on edge in the bay slot (`docs/electrical/BMS_FIT_OPTIONS.md`) | — | fits, 1.1 mm spare |
| Robot CoM | — | **1.5 mm lower (low mass end) / 1.3 mm lower (high end)** |

CoM method as at M (`com_shift()`): the 1,552 g core set moves from the torso lump centre (0.5 × 158.4 = 79.2 mm) to the bay centroid (0.5 × 131.5 = 65.7 mm), Δz 13.4 mm; drop = 1,552 g × 13.4 mm ÷ 13.55 / 15.58 kg. (At M the drop was about 0.3 mm on 1,142 g and 3.3 mm.) What remains in the torso at HD-M is the M list: hand pack, PCM, SBC, fan, speakers, contactor and fuse blocks, so HD-M inherits M's open item that the selected contactor and fuse blocks do not fit (section 6.6, `docs/overview/SYSTEMS_SPEC.md` section 14 item i).

### 10.2 HD-S: smaller 4S pack options (Craig picked B at 11:21 PM PT; applied in section 11)

**Requirement.** Pelvis core set (pack + 12 TDK converters + OVP ×6 + MEGA fuse + 2 bus bars + logic converter) ≤ 139.1 mm bay height in the 92.3 × 75.2 mm HD-S footprint. The non-pack items take 413 cm³, so the pack must be at most about 311 cm³ and at most 133 mm tall in its fitting orientation. Current: the repo rule is continuous ≥ 1.20 × the 117.2 A all-stall bound (140.6 A); under Craig's approved two-level limit (100 A sustained over 10 s, peaks ≤ 2 s) the pack needs ≥ 1.20 × 100 = 120 A continuous and must carry the 117.2 A peak for 2 s. The BMS is the TinyBMS s516 (option A), which stands in the bay slot and is not in the core set, so it does not change these heights; the GV200 contactor is the disconnect.

| Pack | Cells, size, mass | Capacity, energy | Continuous / peak | Core height at HD-S | Runtime vs Nexus 4S3P / vs Rapid | Price, source | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Nexus 4S3P P50B (today, L/HD) | 12 × P50B, 93 × 71 × 72 mm, 900 g | 15.0 Ah, 216 Wh | per BOM | **170.6 mm, FAIL** | 1.00 / 2.92 | $252.00, [nexus](https://nexusbatterysystems.com/products/4s3p-p50b) | does not fit |
| Turnigy Rapid 4S 5000 100C (S, M) | LiPo, 136 × 44 × 43.5 mm, 490 g | 5.0 Ah, 74.0 Wh | per BOM | 142.0 mm, FAIL (136 mm on end) | 0.34 / 1.00 | per BOM | does not fit |
| **A. Nexus 4S2P Molicel P50B** | 8 × P50B, 93 × 48 × 72 mm, 600 g | 10.0 Ah, 144 Wh | **120 A** continuous (vendor); peak 117.2 A ≤ 120 A | **141.1 mm, 2.0 mm over** at 75 % packing; fits at ≥ 76.2 % packing or with one bus bar (about 50 cm³) outside the bay (131.4 mm) | 0.67 / 1.95 | $168.00, [nexus](https://nexusbatterysystems.com/products/4s2p-p50b) | off the shelf; marginal |
| **B. 4S2P build from 8 Molicel P50B** | 8 × Ø21.55 × 70.15 mm, about 89 × 46 × 73 mm built (estimate), about 600 g | 10.0 Ah, 144 Wh | 2 × 60 A = **120 A** continuous (cell 60 A, 80 °C cut-off; no pulse rating published) | **136.7 mm, fits (2.4 mm spare)** | 0.67 / 1.95 | cells 8 × $9.99 = $79.92, [18650batterystore](https://www.18650batterystore.com/products/molicel-21700-p50b-5000mah-50a-battery); build materials TBD | fits; custom build |
| C. CNHL G+Plus 4S 3000 70C | LiPo, 136 × 45 × 32 mm, 356 g | 3.0 Ah, 44.4 Wh | 210 A (70C, vendor) | 142.0 mm, FAIL (136 mm on end) | 0.21 / 0.60 | $36.99, chinahobbyline (listed out of stock) | rejected |
| D. 4S3P build from Molicel P30B 18650 | 12 × Ø18.6 × 65.2 mm, about 564 g | 9.0 Ah, 130 Wh | 3 × 30 A = 90 A (datasheet) to 108 A (36 A product page) | — | — | cells 12 × $5.50, [liionwholesale](https://liionwholesale.com/products/molicel-npe-inr-18650-p30b-36a-3000mah-flat-top-18650-battery-authorized-distributor) | rejected: below 120 A; 4S4P is too big |

Runtime is scaled linearly with energy from `docs/overview/SYSTEMS_SPEC.md` section 11 (same load, usable window not modeled; estimates): 144 Wh ≈ **111–128 min standing**, against 165–192 min for the Nexus 4S3P and 57–66 min for the Rapid; the PCM hold (about 44–47 min) is still the shorter limit, so the 4S2P loses no thermal-limited runtime. Neither A nor B meets the repo's 1.20 × 117.2 A rule (they are 1.02 ×); both meet the two-level limit (1.20 × the 100 A sustained bound, peak within the continuous rating). That is the same position as the Nexus 4S2P that `docs/overview/SYSTEMS_SPEC.md` rejected for L/HD only on the 1.05 × bound, before the two-level limit was approved.

**Deltas at HD-S vs the Nexus 4S3P:** A −300 g and −$84.00; B about −300 g and −$172.08 before build materials (TBD).

**Recommendation (needs Craig's pick):** **B, the 4S2P P50B build**, because it is the only candidate that fits with the repo's 75 % packing estimate; A is the off-the-shelf fallback if Craig accepts a 2 mm-over estimate or moving one bus bar out of the bay. Both depend on Craig accepting the two-level current limit as the pack criterion at HD-S.

**Combinations with `docs/electrical/BMS_FIT_OPTIONS.md` (corrected at 11:21 PM PT):** the TinyBMS (option A, picked) is 95 × 65 × 9 mm and stands on edge in the free slot beside the pack. The earlier text here assumed the pack on a 72 × 48 mm end; the pack B build goes on its **46 × 73 mm end (89 mm tall)** across the 92.3 × 75.2 mm footprint, which leaves a **17.3 mm slot, 8.3 mm spare after the 9 mm board** (`bom/pelvis_packaging.py` `slot_check()`, estimate; the bay layout is not drawn). Pack A (93 × 48 × 72 mm) would leave 42.3 mm. Options B and C of the BMS document do not change the HD-S result (the pack height was the blocker).

**Also for S and M:** a 4S2P pack fits the **M** bay better than the Rapid (123.4 mm for A, 119.6 mm for B, vs 142.0 mm, against 148.6 mm) with 1.95 × the energy, for +110 g; that is a separate design choice for Craig, not applied. It does **not** rescue **S**: 163.1 mm (A) and 158.1 mm (B) vs the 129.3 mm torso (the Rapid already fails S at 149.5 mm).

### 10.3 Stronger ankle for HD-M, L and HD (Craig approved the STS3250 + 2.5 : 1 stage at 11:21 PM PT, pending the sim; it FAILED his condition and is an option only, the stock STS3250 stays; design in `docs/mechanical/ANKLE_STAGE.md`)

**Update, 11:23 PM PT: sim step 2 (4e8f991) changes the picture.** With the balance controller the stock STS3250 stands at L and HD with ankle RMS 0.87–0.89 × its continuous rating and peaks of 31–34 % of stall (1.5–1.7 N·m) in quiet standing, against the old Basic-tier 0.68–1.55 × and 100 % of stall quoted below. Sim step 3 decides whether the stage is needed at all, so the stage's BOM rows are options marked "pending sim step 3", and the requirement section of `docs/mechanical/ANKLE_STAGE.md` carries both sets of numbers. The static one-leg need (1.52 / 1.48 / 1.60 N·m) is unchanged by the sim.

**Requirement (estimates from the repo's models and the sim).**

| Need | HD-M | L | HD | Source |
| :--- | :--- | :--- | :--- | :--- |
| Static one-leg stance, CoM 10 mm off the ankle axis | 1.52 N·m | 1.48 N·m | 1.60 N·m | section 6, this document |
| Two-leg, CoM at the toe edge | 3.71 N·m | 3.82 N·m | 4.13 N·m | same method |
| Sim Basic-tier quiet standing, ankle RMS ÷ STS3250 rated 1.569 N·m (not fallen rows) | 1.01–1.49 | 0.68–1.31 | 0.73–1.55 | sim on a copy (section 6; the HD high/ideal row fell at 2.59) |
| Sim peak | 100 % of stall (saturated, so the real peak need is above 4.90 N·m) | same | same | same |

**Target (Jade's proposal; needs Craig's OK):** continuous **≥ 3.65 N·m** (1.5 × the largest non-fallen RMS, 1.55 × 1.569 = 2.43 N·m) and stall **≥ 6.2 N·m** (1.5 × the 4.13 N·m toe-edge torque at HD). The toe offload (how much the forefoot toes take off the ankle) is being quantified in sim step 3 by another job and may lower both targets. Speed requirement: TBD (the STS3250 does 75 rpm = 450 °/s at 12 V; no ankle speed need is in the repo).

| Candidate | Stall / continuous (12 V) | Speed | Bus | Size vs the STS3250 envelope 45.22 × 24.72 × 35 mm | Mass each | Price each | Δ per robot (4 ankles) | 12 V stall current and bound effect |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| STS3250 (today) | 4.90 / 1.57 N·m | 75 rpm | STS bus A, 12 V | — | 74.5 g | $74.99 (BOM) | — | 4.2 A; 117.2 A battery-side bound |
| **1. STS3250 + 2.5:1 gear or linkage stage** | 12.26 / 3.92 N·m (ideal; stage efficiency TBD) — **meets both targets** | 30 rpm (180 °/s) | unchanged | servo unchanged; stage envelope TBD (CAD not drawn: the ankle interface is "NOT DRAWN" in `cad/forefoot.scad`) | 74.5 g + stage TBD | $74.99 + stage TBD | + stage mass and cost TBD | **unchanged** (4.2 A) |
| 1b. same at 2.0:1 | 9.81 / 3.14 N·m — stall OK, continuous 0.86 × target | 37.5 rpm (225 °/s) | unchanged | as 1 | as 1 | as 1 | as 1 | unchanged |
| 2. Feetech STS3095-C002 (direct) | 9.32 / 2.21 N·m — stall OK, continuous 0.61 × target (0.91 × the RMS need) | 31 rpm (186 °/s) | STS TTL, 12 V: same bus | 30 × 65 × 48 mm: does **not** fit (19.8 mm longer, 13 mm taller) | 194.5 g | $89.00 ([rcdrone](https://rcdrone.top/products/feetech-sts3095-servo-motor)); $79.00 at robotdoo | **+480 g, +$56.04** | 9.8 A: ankle branch 2 × 9.8 = 19.6 A on a 20 A converter (98 %); 12 V rail +22.4 A, battery side +23.9 A → **141.1 A, above the 125 A fuse** |
| 3. Dynamixel XM540-W270-T | 10.27 / 2.05 N·m at 11.5 V (repo 20 % continuous rule) — stall OK, continuous 0.56 × target | 30 rpm | **move to the Dynamixel bus** (TTL, protocol 2.0) | 33.5 × 58.5 × 44 mm: does not fit | 165 g | $482.89 ([robotis.us](https://robotis.us/products/dynamixel-xm540-w270-t), BOM) | +362 g, +$1,631.60 | 4.4 A: +0.8 A rail, +0.9 A battery side (118.1 A) |

**Recommendation (needs Craig's OK; BOM unchanged until then):** **candidate 1, keep the STS3250 and add a 2.5:1 ratio** (gear or linkage) at HD-M, L and HD. It is the only candidate that meets both targets, it keeps bus A and the current bound unchanged, and it needs no new servo. Its costs are the extra stage (mass, cost and envelope TBD, to be designed with the ankle CAD) and a 2.5 × slower ankle (180 °/s), which needs the speed check that the sim has not yet made. If sim step 3 shows that the toe offload brings the largest ankle RMS to 1.47 N·m or less (2.21 N·m ÷ 1.5), candidate 2 becomes a simpler option, but it still breaks the 125 A fuse rule and the envelope. Candidate 3 is not recommended (cost, bus move, continuous rating).

## 11. Craig's picks of 11:21 PM PT (2026-12-09)

Written about 11:50 PM PT against main at 554884c (the TinyBMS is on main). Logged in `docs/DECISIONS.md`. Two picks: (1) the HD-S pack is option B of 10.2, the **custom 4S2P from 8 × Molicel P50B**; (2) the HD-M / L / HD ankle is the **STS3250 + 2.5 : 1 stage, approved pending the sim** (design: `docs/mechanical/ANKLE_STAGE.md`). **(Update 2026-12-10: FAILED Craig's condition, option only; the stock STS3250 stays, `docs/mechanical/ANKLE_STAGE.md` status.)** 4S2P is **not** applied to M (it was only offered).

### 11.1 HD-S with the 4S2P P50B build (applied)

| HD-S | With the Nexus 4S3P (before) | With the 4S2P build (Craig, 11:21 PM PT) |
| :--- | :--- | :--- |
| Pack | 12 × P50B, 93 × 71 × 72 mm (475 cm³), 900 g, 216 Wh | **8 × Molicel P50B** (Ø21.55 × 70.15 mm, 5.0 Ah, 60 A continuous with an 80 °C cut-off, 70–71 g), 4S2P, about 89 × 46 × 73 mm built (299 cm³, ESTIMATE), **about 600 g**, 10 Ah, **144 Wh** |
| Continuous current | 180 A (vendor, BOM) | **2 × 60 A = 120 A** (cell figure; no pulse rating is published): 1.20 × the 100 A sustained limit; the 117.2 A peak is within it (the two-level limit, Craig 11:00 PM PT); 1.02 × the 117.2 A bound, **below the old 1.20 × rule** |
| Pelvis core-set height (75 % packing, 6 mm floor, ESTIMATE) | 170.6 mm against the 139.1 mm torso (fails) | **136.7 mm (fits, 2.4 mm spare)** |
| Core-set mass | 1,649 g (with the TinyBMS 97 g) | **1,349 g** |
| TinyBMS slot (pack on its 46 × 73 mm end, 89 mm tall) | 18.3 mm, 9.3 mm spare (Nexus on end) | **17.3 mm, 8.3 mm spare** (`slot_check()` true) |
| Skin-on mass, kg (low–high) | 12.24–14.08 | **11.95–13.78** (−0.300), headroom to 27.2 kg 13.42–15.25 |
| Cost, pro-rata | $11,316.30 | **$11,144.22 + build materials (TBD)** (cells 8 × $9.99 = **$79.92**, [18650batterystore](https://www.18650batterystore.com/products/molicel-21700-p50b-5000mah-50a-battery); the Nexus pack was $252.00): −$172.08 before build materials; $3,855.78 under the $15,000 check |
| Runtime, standing (ESTIMATE, linear in energy from `docs/overview/SYSTEMS_SPEC.md` section 11) | 165–192 min | **111–128 min** (0.67 × the Nexus, 1.95 × the Rapid's 57–66 min); the PCM hold, about 44–47 min, is still the shorter limit |
| CoM | core set above the bay (no move possible) | the bay centroid (68.4 mm) is 1.2 mm below the torso lump centre (69.6 mm): **0.28 mm lower robot CoM** (ESTIMATE) |
| Model torso fill with the core set in the pelvis | 88–92 % | 88–92 % (the pack leaves the torso either way) |
| Selected-hardware torso fill (contactor and fuse blocks stay) | 229–232 % (TinyBMS counted) | 229–232 % (unchanged: open item 1a) |

**What stays open at HD-S** (unchanged by the pack): the hip blocks are 2.1 mm wider than the hip (94.4 vs 92.3 mm); the selected contactor and fuse blocks do not fit the torso (`docs/DECISIONS.md` item 1a, as at S and M); the pelvis height is not drawn; on its 46 × 73 mm end the pack leaves 19.3 mm of the 92.3 mm width and 29.2 mm of the 75.2 mm depth (the Nexus on end left 3.3 mm of depth).

**Pack voltage will be revisited for the 6S switch (Craig, 11:37 PM PT).** Craig approved the CubeMars AK45-10 knees, which need a 6S battery, pending a study that is running. The 4S2P build above is therefore the **4S pack as picked at 11:21 PM PT**, not a final voltage, and no further 4S-specific optimization is done. A 6S pack from the same P50B cells is **TBD**: 6S2P is 12 cells (about 10 Ah, 216 Wh, 120 A continuous at the cell rating; the amp figures against the battery-side bound fall with the higher voltage, TBD in the study), the same cell count as the Nexus 4S3P that did not fit HD-S. Scaling the 4S2P build's 299 cm³ by 12 ÷ 8 gives about 449 cm³ (ESTIMATE) and a core-set height of about 166 mm against the 139.1 mm torso, so **a 6S pack at HD-S is likely a fit problem again**; the study decides. Mass, cost, runtime and fit above are for 4S only and will change with a 6S pack; converters, the BMS and the contactor ratings also change with the voltage (TBD).

**Superseded at 11:43 PM PT by the 6S1P (section 11.3).** **Pack build requirements of the 4S2P (history; for the fabricator list; none of this goes to Craig):** a cell holder or bracket for 8 cells in two rows of four (4S2P) that holds the 89 × 46 × 73 mm block rigid in the bay; nickel strip or busbar sized for 120 A continuous and the 117.2 A peak (cross-section and weld spots TBD); spot welding of the cells, or a bolted busbar and welded tabs; balance leads to the TinyBMS (4 taps plus the pack negative) and the XT150 main lead; insulation between cells and the bay, wrap and strap plate (`cad/pelvis_bay.scad`); a cell-matching and capacity-check procedure before assembly; thermal sensor placement for the TinyBMS's two temperature inputs; fuse or PCM: the 125 A main fuse and the GV200 contactor stay as designed, no separate pack PCM is specified (the TinyBMS supplies the cell protection, and its disconnect is the contactor); the three-point mount in the bay; the pack's own mass check (about 600 g, estimate).

**How it is applied to the model.** HD-S is not in `VARIANTS` or `bom/mass_budget.py` `BATTERY`, so the repo has no HD-S pack row to change. Done: `bom/pelvis_packaging.py` carries the pack as `PACK_4S2P_BUILD` and `EXTRA["HD-S"]["pack_w"]` = 73.0 (the 46 × 73 mm end; was the Nexus 72.0), the generated slot row in `docs/overview/SYSTEMS_SPEC.md` is regenerated (HD-S slot 17.25 mm, 8.25 mm spare), and `sim/variants.py` `PELVIS_AT` now lists HD-S behind the same `if n in VARIANTS` guard as HD-M (no effect until HD-S is added). **For the integration job when it adds HD-S** (not done here: `bom/mass_budget.py`, the variant table and the CAD master table are not mine): `BATTERY["HD-S"] = (600, 600)`; **`pack()` in `bom/pelvis_packaging.py` maps a battery under 700 g to the Rapid**, so it needs a branch that returns `PACK_4S2P_BUILD` for HD-S (add `"4S2P"` to `CORE`); a BOM pack row for HD-S (cells $79.92 plus the TBD materials); the battery volume in `sim/variants.py` for HD-S at 299 cm³ (was 475). With those the pelvis check gives the 136.7 mm above.

### 11.3 HD-S pack on 6S: 6S1P of 6 × Molicel P50B (Craig's decision, 2026-12-09 11:43 PM PT; applied)

The AK45-10 knees need a 6S bus, and the 6S2P from the same cells would need about 164 mm of core set against the 139.1 mm torso. Craig picked a single six-cell string. The full check, the current-limit proposal and the fabricator list are in **`docs/electrical/POWER_6S.md` section 1**; the numbers below come from `bom/power_6s.py`. Summary (estimates):

| HD-S | 4S2P (11:21 PM PT) | **6S1P (11:43 PM PT)** |
| :--- | :--- | :--- |
| Pack | 8 × P50B, 73.0 × 46.0 × 89.0 mm, 299 cm³, 600 g, 144 Wh | **6 × P50B**, 3 × 2 upright, 67.65 × 46.1 × 73.15 mm, 228 cm³, **450 g**, **108 Wh** (105 Wh minimum) |
| Core-set height vs the 139.1 mm torso | 136.7 mm (2.4 spare) | **123.1 mm (16.0 mm spare)** |
| TinyBMS slot | 17.25 mm, 8.25 spare | 22.60 mm, 13.60 spare |
| Skin-on mass (pack change only) | 11.95–13.78 kg | **11.80–13.63 kg** (13.57–15.40 kg under the 27.2 kg cap) |
| Cost, pro-rata | $11,144.22 + TBD | **$11,124.24** + build materials TBD (6 cells, $59.94) |
| Runtime, standing (linear in energy) | 111–128 min | **83–96 min**; the PCM hold (44–47 min) is still shorter |
| Voltage window | 12.0–16.8 V | 25.2 V to the 18.0 V cut, inside the AK45-10 driver's 15–28 V |
| Cell current (1P: cell = pack) at 18.0 V | — | standing 26.2 A, worst 10 s RMS 35.8 A, worst real peak 51.6 A (1.16 × on the 60 A rating, **1.9 A short of 1.20 ×**); the 1,200 W sustained limit, 66.7 A, is **6.7 A over**; the 91.6 A all-stall bound is **31.6 A over** (no pulse rating published) |
| CoM | 0.28 mm lower | 0.70–0.81 mm lower |

**Craig's decision, 11:55 PM PT (was needs-OK):** the HD-S-only current limit of 50 A sustained, never above 60 A, shedding at once above 60 A and a latched stop if still over after step 3 (`docs/electrical/POWER_6S.md` sections 1 and 6). With it the worst real peak (51.6 A) and the 60 A cap are inside the P50B's 60 A continuous rating (ESTIMATE, bench B27). The mass and cost here are the pack change only; the AK45-10 knees and the 6S electrical changes are added by their jobs.

**Logged as Craig's decision** (`docs/DECISIONS.md`, 11:43 PM PT entry; the limit in the 11:55 PM PT entry). **For the fabricator:** the 6-cell holder (3 × 2, upright, about 67.65 × 46.1 × 73.15 mm), nickel strip or busbar for 60 A, the 6S balance leads to the TinyBMS, the XT150 lead, cell matching and a capacity check, the temperature sensors, the mount, weighing the pack, and rechecking the cell price and stock (6 × $9.99 as sourced at 11:21 PM PT; the store page got a 403 at 11:41 PM PT).

### 11.2 Ankle: STS3250 + 2.5 : 1 stage (was approved pending the sim; FAILED Craig's condition, option only; stock STS3250 stays)

Full design, numbers for the sim job, BOM option rows, bench tests and the fabricator list are in **`docs/mechanical/ANKLE_STAGE.md`** with the concept CAD `cad/ankle_stage.scad`. Summary:

| | HD-M | L | HD |
| :--- | :--- | :--- | :--- |
| Stage (4 per robot) | single spur stage, 20 : 50 teeth, module 1, centre distance 35 mm, 2.5 : 1 | same | same |
| Output stall / continuous / speed (η 0.95, ESTIMATE) | 11.65 N·m / 3.73 N·m / 180 °/s | same | same |
| Stage mass, per robot | 187 g × 4 = **+0.746 kg** (ESTIMATE) | +0.746 kg | +0.746 kg |
| Sourced parts per robot (stock gears and bearings; custom parts TBD) | **+$266.78** | +$266.78 | +$266.78 |
| Cost with the stage (pro-rata, + TBD) | $11,706.45 | $11,672.29 | $11,774.50 |
| Battery-side current bound | unchanged | unchanged | unchanged |
| Status | **FAILED Craig's condition: option only, not built.** BOM option rows, not in totals; the stock STS3250 stays at every size | | |

Stage envelope 73 × 55 × 66.6 mm with the servo; it cannot fit the 45.22 × 24.72 × 35 mm servo pocket and the ankle is not drawn, so the fit is open (`docs/mechanical/ANKLE_STAGE.md` section 4). Distal mass rises 0.37 kg per leg: the knee swing model needs a re-run.
