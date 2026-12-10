# AK45_DEEP_KNEE_PROPOSAL.md — CubeMars AK45-10 V3.0 knees in a deeper knee block, on a 6S pack (design study; approved by Craig pending these checks)

**Status.** Craig greenlit this design study at 11:33 PM PT on 2026-12-09, after deciding at 11:23 PM PT to keep the XH540-W150-T and accept the speed gap. At **11:37 PM PT he approved the AK45-10 V3.0 for the knees at all six sizes, with a stiffer stage-1 knee spring plus firmware heat throttling as the continuous-torque fix, pending the fit, mass and thermal checks below** (logged in `docs/DECISIONS.md`). This document is those checks plus the adoption checklist (section 10). **Nothing adopted is changed here:** `bom/`, `docs/parts/BOM.md`, the `VARIANTS` table in `cad/unit1_master.scad`, `cad/femur_knee.scad`, `cad/knee_assist.scad`, the firmware and the sim still describe the XH540-W150-T knee on the 4S pack. New files: this document, `cad/knee_block_ak45.scad` (the knee block, all six sizes), `bom/ak45_study.py` (every number in the generated block) and `test/mechanical/test_ak45_study.py`.

> **Superseded (Craig, 12:47 AM PT, 2026-12-10): the stage-1 spring is S 0.95, HD-S 0.95, M 1.15, HD-M 1.15, L 1.15, HD 1.15 N·m** (`docs/mechanical/AK45_KNEE_BLOCK.md` section 3). The 1.25 N·m stage-1 spring recommended below (sections 1, 5 and the recommendation list) is the study's proposal and is superseded; its numbers are kept as a record.

Written against main at e48179d. HD-S already carries Craig's 6S1P pack (11:43 PM PT, `docs/electrical/POWER_6S.md`), and another job is writing the AK45 knee firmware (`firmware/include/knee_ak45_config.h`). Where this document and `docs/electrical/POWER_6S.md` overlap on the power chain, `docs/electrical/POWER_6S.md` is the owner and its numbers govern; the differences are listed in section 4.3. Sizes are ordered by height: S (s 1.00, H 449), HD-S (s 1.075, H 483), M (s 1.15, H 516), HD-M (s 1.225, H 550), L (s 1.30, H 584), HD (s 1.30, wall factor 1.5, H 584). HD-S and HD-M are the size-ladder proposal (`docs/overview/SIZE_LADDER_PROPOSAL.md`), not `VARIANTS` rows. **Every figure is an estimate** from vendor pages, the repo's own static models and the CAD renders; nothing is measured. A value that could not be sourced is **TBD**. Prices are vendor-page prices read 2026-12-09.

## 1. Verdict

**Yes: the AK45-10 V3.0 closes the knee speed gap at all six sizes, even at the 6S low-battery cut (18.0 V) with the stiffer stage-1 spring.** Loaded swing speed against the scaled target, with the proposed 1.25 N·m stage-1 spring:

| Size | Target | XH540-W150-T today (accepted gap) | AK45-10 at 25.2 V (full) | at 21.6 V (nominal) | at 18.0 V (cut) | Closes the gap? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 576°/s | 0.64 | 1.48 | 1.25 | **1.01** | yes (thin at the cut) |
| HD-S | 556°/s | 0.67 | 1.53 | 1.29 | **1.05** | yes |
| M | 537°/s | 0.69 | 1.58 | 1.33 | **1.08** | yes |
| HD-M | 521°/s | 0.71 | 1.63 | 1.37 | **1.11** | yes |
| L | 505°/s | 0.72 | 1.68 | 1.41 | **1.14** | yes |
| HD | 505°/s | 0.72 | 1.68 | 1.41 | **1.14** | yes |

**What passes and what does not (reported, not hidden):**

- **Knee block fit: passes at all six sizes.** Block depth 60.3 / 64.5 / 61.3 / 66.0 / 62.3 / **66.8** mm (S / HD-S / M / HD-M / L / HD). HD is 0.8 mm over the 66 mm quoted earlier because this design keeps a 0.25 mm radial fit clearance around the motor. The 0–135° knee range is kept at every size, and the stage-1 drum, the stage-2 drum and the B29 release gate all fit.
- **Mass: passes.** High ends 12.68 / 14.21 / 13.93 / 16.13 / 15.63 / 16.96 kg, at least 10.24 kg under the 27.2 kg (60 lb) cap.
- **Continuous torque: passes with the stiffer spring, but thinly in walking.** Walking RMS against the 2.5 N·m rating is 1.06 / 1.09 / 1.03 / 1.03 / 1.03 / **1.01×**, and turning in place 1.05 / 1.08 / 1.02 / 1.02 / 1.02 / **1.00×**. Standing is 11–17×. A held 90° bend is 0.54–0.73× and has to be time-limited by the thermal throttle (section 6).
- **6S pack: fails or needs a decision at three sizes.**
  - **S:** no 6S pack fits the trunk. That is the same failure S has today with the 4S Rapid.
  - **M:** the 120 A 6S2P is 1.5 mm too tall for the bay (by the 75 % packing estimate).
  - **HD-S:** only a 6S1P fits.
  - **The 6S1P problem:** a 6S1P is rated 60 A continuous, below the 80 A that the 1.2 × rule needs at the 18.0 V cut. S, M and HD-S therefore need either a lower current limit (needs Craig's OK, section 4.3) or a different pack.
- **Controlled lowering: the 135° end point is inside the peak torque but under the 1.5× line** at S 1.44×, HD-S 1.15×, M 1.09×, HD-M 1.36× and L 1.42×. Only HD passes, at 1.53×.

**The AK60-39 V3.0 (Craig's 11:34 PM PT add) is not a fit.** It needs an 86–93 mm deep block, so the 60–66 mm block cannot hold it. On 6S it is *slower* than the XH540 (0.38–0.61 of the target), and it reaches the target only near a full 48 V bus (1.02–1.22). At the 12S cut it falls to 0.76–0.87. Section 8 has the details.

## 2. Sources and actuator data

**AK45-10 V3.0 KV75**, from the CubeMars product page https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html, read 2026-12-09, $155.90:

- **Size and mass:** Ø53 × 45.2 mm, 262 g, 10:1 planetary.
- **Rating:** rated voltage 24 V. Rated 2.5 N·m at 120 rpm and 1.9 A; peak 7 N·m at 5 A. No-load 150 rpm.
- **Motor constants:** speed constant 75 rpm/V; torque constant 0.127 N·m/A; phase resistance 2,200 mΩ; maximum continuous power 39 W.
- **Mechanics:** backdrivable torque 0.1 N·m; backlash 18 arcmin.
- **Electronics:** dual 16-bit MT6835 encoders, so single-turn absolute position is kept through power-off. CAN (CAN FD on the page), with an XT30PW (2+2) power-and-CAN plug and an NTC MF51B 103F3950 temperature sensor.
- **Temperature-rise chart points:** 2 N·m / 130 rpm / 1.68 A; 2.5 N·m / 120 rpm / 1.94 A; 3 N·m / 110 rpm / 2.32 A.

The non-V3 AK45-10 KV75 in the same vendor table is also 150 rpm at 24 V (Ø53 × 43 mm, 260 g). The 180 rpm figure some listings give is KV × V ÷ ratio (75 × 24 ÷ 10), not a vendor no-load figure. Here the vendor's 150 rpm is scaled with voltage, and KV × V ÷ ratio is reported only as an upper bound.

- **Driver:** AK48-2405-2D-A2 (installation instructions PDF, same page):
  - rated input 24 V, **allowable 15–28 V** (6S runs from 25.2 V full to 18.0 V at the cut, inside that range);
  - 5 A rms rated output, 10 A peak;
  - standby at most 1 W;
  - CAN at 1 Mbit/s;
  - board temperature limit 100 °C.
- **Drawing:** 2D drawing rev A, 2026-12-07. Body Ø53 ± 0.15 mm and 45.2 ± 0.3 mm long, plus a 1 mm Ø37 output pilot. Hole patterns:
  - output: 3 × M2.5 ↧6 on Ø27;
  - front housing: 3 × M2.5 ↧5 on Ø47.5;
  - rear face: 4 × M2.5 ↧5 on Ø47.
  - The power plug is on the rear side wall. Its exact clocking is TBD from the STEP model.

**Speed model (estimate).** The no-load speed scales with voltage: 150 rpm × V ÷ 24. Load droop comes from the vendor points: 10 rpm per N·m up to 2 N·m, then 20 rpm per N·m. At 25.2 / 21.6 / 18.0 V that gives 157.5 / 135 / 112.5 rpm no-load, or 945 / 810 / 675°/s. KV × V ÷ ratio gives 189 rpm (1,134°/s) at 25.2 V: the vendor's no-load is 0.83 × that. The vendor's speed graph was not read: **TBD, bench**.

**AK60-39 V3.0 KV80**, from https://www.cubemars.com/product/ak60-39-v3-0-kv80-robotic-actuator.html, read 2026-12-09, $448.90:

- **Size and mass:** Ø79 × 67 mm, 750 g, 39:1 two-stage planetary.
- **Rating:** rated voltage 48 V. Rated 24 N·m at 70 rpm and 4.5 A; peak 72 N·m at 17 A. No-load 98 rpm (588°/s) at 48 V.
- **Constants:** KV 80; KT 0.12 N·m/A; back-drive torque 1.4 N·m.
- **Electronics:** dual encoders; driver AK54-4810-2D-A2.

**6S packs (Nexus product pages, read 2026-12-09):**

| Pack | Mass | Size | Capacity | Max continuous discharge | Price |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Nexus 6S1P Molicel P50B, https://nexusbatterysystems.com/products/6s1p-p50b | 450 g | 139 × 25 × 72 mm | 108 Wh | 60 A | $126.00 |
| Nexus 6S2P Molicel P50B, https://nexusbatterysystems.com/products/6s2p-p50b | 900 g | 139 × 48 × 72 mm | 216 Wh | 120 A | $252.00 |
| Nexus 6S3P Molicel P50B, https://nexusbatterysystems.com/products/6s3p-p50b | 1,350 g | 139 × 71 × 72 mm | 324 Wh | 180 A | $378.00 |

All three packs have the same voltage window: 25.2 V maximum, 16.2 V recommended cutoff, 15 V minimum.

**Custom-build estimates:**
- **6S1P, 3 × 2 cell block:** about 69 × 47 × 73 mm and 450 g (estimate). Cells are 6 × $9.99 = $59.94, the P50B price used for the HD-S 4S2P build in `docs/overview/SIZE_LADDER_PROPOSAL.md`; the build itself is TBD.
- **6S2P, 4 × 3 cell block:** the 93 × 71 × 72 mm shape of the 4S3P, estimate.

**Repo inputs:**
- **Masses:** high and low skin-on masses after the TinyBMS change: `bom/mass_budget.py` for S, M, L and HD; `docs/overview/SIZE_LADDER_PROPOSAL.md` for HD-S and HD-M.
- **Knee load model:** `knee_torque` in `sim/unit1_sim.py`, with the shank at 0.319 kg.
- **Swing-load method:** `docs/overview/SIZE_LADDER_PROPOSAL.md` section 6.4.
- **Springs:** stage-2 rule and engagement angles from `docs/mechanical/GAIT_GAP_PROPOSAL.md` sections 9.6 and 16; the release from its section 15.
- **Lowering sequence:** `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 14.
- **Packaging method:** `bom/pelvis_packaging.py`.
- **Current-limit method:** `docs/electrical/CURRENT_LIMIT_STUDY.md`.
- **Walking duty calibration:** `sim/mujoco/results/basic_results.json` (size M, mid mass, XH540 knees). Its slow walk **fell after 2 of 10 steps**, so the calibration comes from a failed walk, and it is the weakest input here.

## 3. Knee block redesign at 60–66 mm (`cad/knee_block_ak45.scad`)

**Layout (Jade's call for Craig's review):**
- **Actuator and cup.** The AK45-10 is coaxial with the knee axis. Its housing sits in a closed lateral cup of the femur and is held by the rear-face 4 × M2.5 on Ø47. The cup bore is Ø53.5, which leaves a 0.25 mm radial clearance at the motor's +0.15 mm tolerance. The cup wall is the size's spar wall (3.40–6.63 mm).
- **Tibia plate.** The output flange (3 × M2.5 on Ø27, Ø37 pilot) drives a 4 mm 6061-T6 aluminium tibia plate, Ø43 mm. The plate material is the fabricator's choice.
- **Medial side.** Medial of the plate sit the stage-1 drum and, at M, L, HD and HD-M, the stage-2 drum and the B29 release gate. The full stack is 19 mm; at S it is the 6 mm stage-1 drum alone. Then comes a medial femur arm carrying a stub axle, which is the existing knee-pin tube (5/16 in at S and M, 3/8 in elsewhere). So the joint has two supports, and the wiring still crosses the knee through the tube.
- **Tibia bar.** The tibia bar hangs from the plate on the medial side, so it never sweeps the actuator cup.
- **Femur bar.** The bar keeps its present section, since `VARIANTS` is unchanged. Its old servo pocket stays as a lightening recess, shortened so it stays clear of the block.
- **Every size renders with `openscad --hardwarnings`:** the femur, tibia_plate, drum1, motor and assembly parts, with the assertions passing: walls at least 3 mm, bore clearance, drum web, boss wall, and the notch deeper than the plate and drum sweep.

**Mass change** (table B): the femur grows by 94–175 g per femur. The printed cup is solid in this draft. A lattice or a hollowed cup is an open mass item, and so is a metal insert for the M2.5 threads (fabricator).

**Spring stages and release.**
- **Stage 1** is re-sized (section 5). Its drum radius is 0.5 × the bar depth, so the cord leaves the drum at the femur's front face and the anchor stays flush on that face, as now.
- **Stage 2** keeps the lost-motion dog and drum, on the same radius as stage 1. The rates are re-solved for the AK45-10's 7.0 N·m peak with the stiffer stage 1 (table D):
  - ~~S and HD-S need **no stage 2**~~ **S has no stage 2; HD-S keeps stage 2** (superseded 2026-12-10 by the parent relay resolving review row 21: HD-S keeps stage 2 and the B29 release, engaging at 60°, as `docs/parts/BOM.md`, `docs/mechanical/AK45_KNEE_BLOCK.md` and the knee job have it; S has neither);
  - M needs only the 5 N preload, so the existing part is kept (Jade's call);
  - HD-M needs 7.8 N/mm, L 12.8 N/mm and HD 10.2 N/mm at the cord, at the decided 56° / 56° / 52°.
- **The B29 release** fits in the 19 mm stack at M, L, HD and HD-M. **Jade's call for Craig's review:** ~~HD-S drops stage 2 and its release, since its 90° margin is 1.59× without them.~~ **Superseded: HD-S keeps stage 2 and its release, engaging at 60°** (parent relay 2026-12-10, resolving review row 21). The CAD keeps the 19 mm stack at HD-S. S has neither, as today.

**Which sizes fit, and the margins.** The block fits at all six sizes, with these numbers:
- the inner gap between the two knee blocks is 59.8 / 35.4 / 45.4 / 46.3 / 57.1 / 51.9 mm;
- the knee sits beyond the hip half-width by +9.5 / +8.4 / +3.6 / +2.7 / −2.4 / −0.1 mm laterally;
- the block is 30.2–33.4 mm below the knee axis, inside the shank and its skin;
- ROM 0–135° is kept, with first contact beyond 140° (table A2).

The width across the knee grows from 48.0–54.5 mm to 65.4–85.4 mm. That is the visible cost of this design: a knee about 1.6× the thigh bar's width on the lateral side.

## 4. 4S → 6S

### 4.1 Architecture (Jade's call for Craig's review): one 6S pack, knees direct, every other servo behind its existing converter

- **No split pack.** The Dynamixel XH/XM and the STS servos cannot see a 6S bus (XH/XM 10.0–14.8 V). They never do: every 12 V and 6 V servo branch already sits behind its own buck converter.
  - The converters are TDK i6A4W020A033V, rated 9–53 V in and 3.3–15 V out, 20 A (`docs/parts/BOM.md`). They take 18.0–25.2 V as they take 12.5–16.8 V today. Their output trims (11.5 V and 6.0 V) and the ≤ 12.0 V worst case are unchanged.
  - So **no new DC-DC stage is needed**, and the converter mass (180 g), volume (110 cm³) and currents are unchanged.
  - **Efficiency and heat at the higher input are TBD** (bench). The repo's 90 % bound is kept.
  - A side benefit: the 12.5 V converter dropout cutoff disappears, since 18.0 V in for 11.5 V out leaves 6.5 V of headroom.
- **Why not split (6S for the knees, 4S for the rest):** two packs, two BMSs, two chargers and two reserve paths, for no gain, because the converters already accept 6S.
- **Knees from the pack.** The two knee actuators run directly from the pack on their own fused branch (~~two 10 A ATO fuses~~ **superseded by 15 A** knee-feed fuses, `docs/electrical/POWER_6S.md` section 4; $0.25 each, rated 32 V DC), inside the AK48 driver's 15–28 V range.
- **Logic converter.** The Pololu D36V28F5 takes inputs "as high as 50 V" (Pololu product page).
- **OVP modules.** These are the PN Labs Protect modules on the branch outputs. Their input rating against a converter failure that passes 25.2 V is **TBD (fabricator)**.

### 4.2 Pack options per size and fit (table F)

| Size | Conservative pick | Why | Energy vs today | Mass vs budget |
| :--- | :--- | :--- | :--- | :--- |
| S | custom 6S1P (3 × 2) | the only block near the bay; **still FAILS the trunk (142.4 mm vs 129.3 mm)**, as the 4S pack does today | 108 vs 74 Wh | −40 g |
| HD-S | custom 6S1P (3 × 2), **Craig's pick at 11:43 PM PT, already on main** | fits (123.1 vs 139.1 mm, the same core set as main); every 6S2P fails (170.6–171.6 mm) | 108 Wh (was 144 Wh with the 4S2P) | 0 (already on main) |
| M | Nexus 6S1P off the shelf | fits (145.0 vs 148.6 mm); the 6S2P fails by 1.5 mm off the shelf and by 0.7 mm as a 4 × 3 build | 108 vs 74 Wh | −40 g |
| HD-M | Nexus 6S2P | fits (145.0 vs 158.4 mm) | 216 vs 216 Wh | 0 |
| L, HD | Nexus 6S2P | fits (145.0 vs 168.2 mm); the 4 × 3 build fits lower (116.7 mm) | 216 vs 216 Wh | 0 |

**Current.**
- The 6S2P's 120 A clears both the 1.2 × sustained rule (80.0 A at 18.0 V) and the 91.6 A all-stall bound.
- **The 6S1P's 60 A fails the 1.2 × rule.** At S, M and HD-S it works only if the sustained limit is set at 50 A at 18.0 V (900 W, so 1.2 × 50 A = 60 A) and the peak at 60 A.
- This is the same numbers `docs/electrical/POWER_6S.md` proposes for HD-S (50 A sustained over 10 s, never above 60 A, shed then latch). There the worst real 10 s RMS is 35.8 A and the worst real peak 51.6 A, both under it. The governor would shed in any all-stall event. This document extends that proposal to S and M, which carry a 6S1P for the same packaging reason.
- **Needs Craig's OK**, section 9. P50B pulse ratings are not published, so a 2 s excursion above 60 A is not allowed on a 6S1P.

### 4.3 Effects on the power chain

| Item | Effect at 6S | Status |
| :--- | :--- | :--- |
| TinyBMS s516 | Supports 4–16 cells (Enepaq datasheet Rev C, `docs/electrical/BMS_FIT_OPTIONS.md`): **yes**. Reconfigure for 6 cells: charge cut 4.20 V per cell (25.2 V), discharge cut 3.0 V per cell (18.0 V; Nexus recommends 16.2 V), overcurrent trip above the fault bin (80 A at 18.0 V). Balancing stays 150 mA. | config change only |
| GV200MAB-1 contactor | Contacts are rated 12–800 V DC: fine. Coil 'M' is 12/24 V PWM, 36 V maximum: fine at 25.2 V. The coil-driver requirement is unchanged. The DC break rating at 125 A or more is still the open Gigavac item. | unchanged |
| Fuses | The MEGA 32 V, the ATO blades (32 V DC) and the Blue Sea 5028 blocks (32 V DC) are all above 25.2 V, with 6.8 V of margin. Keep the 125 A main fuse (Jade's call): the bound falls to 91.6 A, so the fuse has more margin. Add ~~two 10 A knee-branch fuses~~ **two 15 A knee-feed fuses (supersedes the 10 A figure, `docs/electrical/POWER_6S.md` section 4)**. The 20 A hip/knee-branch fuses stay, and those branches now carry only the hips (10.8 A stall-sum, as `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 12.2). | spec change |
| Two-level current limit | Same result as `docs/electrical/POWER_6S.md` for the bound (91.6 A with the logic load). That document's worst real case, 51.6 A, governs; this study's simpler estimate, 49.9 A, converts knee power rather than knee torque at 1.4 N·m/A. The limit is carried in watts (as `docs/electrical/CURRENT_LIMIT_STUDY.md` already recommends for 6S): sustained 1,200 W, which is **66.7 A at 18.0 V**; peaks to the 91.6 A bound for at most 2 s; fault latch 1,440 W, which is **80.0 A at 18.0 V**. At S, M and HD-S, with a 6S1P, it is 50 A sustained and 60 A peak (needs Craig's OK). | firmware spec |
| Reserve bank and lowering | The knees draw straight from the bank; the hips and ankles draw through their converters. The window is ~~17.0 V~~ **18.3 V (supersedes 17.0 V; 0.3 V above the 18.0 V pack cut, `docs/electrical/POWER_6S.md`)** (trigger, Jade's call) down to 15.0 V (the AK48 driver minimum). Bank energy is 984–1,395 J and capacitance **30.7–43.6 F** (was 71.7–83.6 F on 12.8 → 11.5 V). The bank must be rated above 25.2 V, and it stores 9.8–13.9 kJ at 25.2 V, so the discharge-resistor spec of `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 14.4 is re-sized: TBD, fabricator. | spec change |
| Kill switch | Same controlled stop: non-leg loads cut at once; legs lowered from the bank (30°/s to 90°, 2 s hold, 10°/s to 135°); full cut at the end; 15 s watchdog; separate instant service disconnect. The AK45-10 keeps its absolute position through the cut (dual encoder), but with 0.1 N·m back-drive it **collapses unpowered**, so the reserve is required exactly as for the XH540. | unchanged sequence; firmware sends CAN commands |
| Charger and dock | The SkyRC B6 Neo (stand-in) is a 1–6S charger. Whether it charges 6S (25.2 V) from the 24 V dock supply is **TBD (fabricator)**. | open |

### 4.4 Mass and cost per size

See tables B and B2.
- **Mass:** +404 to +454 g (S), +534 to +584 g (HD-S; its 6S1P pack saving is already on main), +450 to +500 g (M), +583 to +633 g (HD-M), +526 to +576 g (L), +607 to +657 g (HD). Every size stays at least 10.24 kg under the cap.
- **Sourced cost delta:** −$877.25 (S), −$886.39 (HD-S), −$804.07 (M), −$878.90 (HD-M), −$887.78 (L), −$875.19 (HD). The saving is mostly the knees: 2 × $155.90 instead of 2 × $620.89.
- **Not priced (TBD):** the tibia plates, the stage-1 springs, the CAN transceiver and cable, any custom pack build, the charger/dock change and the reserve-bank parts.

## 5. Knee comparison and the stiffer stage-1 spring

**Stage-1 re-size (Jade's pick within Craig's 11:37 PM PT approval):**
- **Torque:** ~~1.25 N·m~~ **Superseded (Craig, 12:47 AM PT, 2026-12-10): the stage-1 spring is S 0.95, HD-S 0.95, M 1.15, HD-M 1.15, L 1.15, HD 1.15 N·m** (`docs/mechanical/AK45_KNEE_BLOCK.md` section 3) at the stance flexion, up from 0.355 N·m, rising to 1.30–1.38 N·m at 135°. The rate stays at 0.2 N/mm and the drum radius is 0.5 × the bar depth (11.0–17.9 mm).
- **Spring requirement for the fabricator:** cord tension at the stance 70–114 N, travel 25.9–42.1 mm from 0° to 135°.
- **Why 1.25 N·m (table C2):**
  - 1.00 N·m leaves walking below the rating at M, HD-M, L and HD (0.97–0.99×);
  - 1.50 N·m drops S below the speed target at the 18.0 V cut (0.99×);
  - 1.25 N·m is the only value in the sweep that passes both tests at every size.
- **A side effect:** a lifted leg's knee holds 1.25–1.38 N·m against the spring (0.5–0.55 of the rating), and the knee rests on its extension stop with that torque when straight.

Torque margins (table D, 7.0 N·m peak):
- **Two-leg 90° bend:** 2.04 / 1.59 / 1.52 / 1.50 / 1.50 / 1.50×.
- **Loading response:** 8.04 / 5.36 / 4.90 / 3.40 / 3.26 / 2.87×.
- **135° lowering end point:** 1.44 / 1.15 / 1.09 / 1.36 / 1.42 / 1.53×.
- **Speed:** table C. **The gap closes at every size** (section 1).

## 6. Continuous-torque fixes (Craig's 11:35 PM PT scope; fix approved 11:37 PM PT)

Rated 2.5 N·m continuous; 7 N·m is the peak.

**Checking the parent's quick read.**
- **Two-leg hold without a spring:** at the new masses the knees carry 1.40–1.47 N·m per knee. That is **1.70–1.79×** the rating, not 1.46–1.51×. The straighter-stance angles are used: S 25.0°, HD-S 20.0°, M 20.0°, HD-M 16.0°, L 15.5°, HD 14.5°.
- **With the 0.355 N·m assist:** 2.24–2.39×.
- **One-leg hold:** 2.8–3.0 N·m is confirmed, and it is above the rating.
- **Walking:** with the current spring the walking RMS is **0.82–0.87×** the rating, so walking would overheat the knee without the fix.

| Option | Standing | Walking (RMS) | Basic-tier moves | Mass | Complexity | Depth cost | Fits all six on 6S? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **(1) Stiffer stage-1 spring, ~~1.25 N·m~~ (recommended, approved; superseded by Craig 12:47 AM PT: S 0.95, HD-S 0.95, others 1.15 N·m)** | 11.3–16.8× | **1.01–1.09×** | turn 1.00–1.08×; sit-to-stand window 1.37–1.86×; 90° bend held 0.54–0.73× (time-limited) | +20 to +50 g per robot (GUESS) | low: same drum, cord and anchor concept, stronger spring | none: the drum fits the 19 mm stack and the anchor stays flush | yes; speed at the 18.0 V cut 1.01–1.14× |
| **(2) Firmware thermal management with the motor NTC (approved, alongside (1))** | enforces the limit; adds no margin | with the 0.355 spring alone, walking is allowed for 62–72 % of the time with standing rests; with (1), unlimited at these RMS figures | times the 90° bend hold and the deep-bend moves | 0 | medium: CAN reads of the NTC and current; a first-order I²t model, with R_th and τ from a bench test (TBD) | none | yes |
| (3) A second parallel AK45-10 per knee | 2× | about 2× | about 2× | +262 g + mount per knee | high: two drivers per knee, load sharing on CAN | width +47.5 mm per knee: the inner knee gap goes **negative at every size** (−35 to −60 mm), or the knee sticks out about 100 mm laterally | **no (rejected)** |
| (4) The existing second spring at 60/56/52° | no effect: it engages above the standing flexion (14.5–25°) | no effect in stance (loading response about 15°); adds load only in late swing above 52–60° | carries the deep bend, kneeling up to the 100° release, and the lowering | already in the design | — | — | **confirmed** (re-solved in table D) |
| (5a) Straighter stance | already the default; standing is already 11–17× with (1) | none (gait flexion is set by the gait) | none | 0 | — | — | no further gain |
| (5b) AK45-36 V3.0 (8 N·m rated) | 3.2× the XH540 rating class | passes | passes | 349 g, Ø55 × 56.5 mm | — | block about 62–69 mm | **no: 52 rpm = 312°/s, 0.54–0.62 of the target (too slow)** |
| (5c) Locking or ratchet hold for long standing | about 0 motor torque | none | must release before every move | TBD | high: an extra actuator and a failure mode during the lowering | small | not needed after (1) (rejected) |

**Thermal model spec (firmware; spec only, `firmware/` not changed):**
- **Inputs:** each knee's phase current and NTC temperature over CAN (servo/MIT-mode feedback; the field list is in the AK V3 driver manual, not transcribed: TBD).
- **Copper loss:** 1.5 I² R, with R = 2.2 Ω (the vendor's "phase resistance"; line or phase basis TBD). That is about 12.8 W at the 2.5 N·m rating and 10.7–12.5 W at the walking RMS (table E). The vendor's 2.5 N·m point implies about 15 W of total loss, which cross-checks it.
- **Model:** a first-order winding estimate T = T_NTC + P × R_th, with an I²t budget against 2.5 N·m. R_th and τ are bench items.
- **Derating:** the knee firmware another job is landing (`firmware/include/knee_ak45_config.h`, `firmware/src/knee_thermal.cpp`) already carries this model. Full peak torque up to a 70 °C winding estimate, down to the 2.5 N·m rating at 85 °C and to a 2.0 N·m floor at 90 °C. A rest window (hand-off to the spring stance) starts at 85 °C and ends below 70 °C after at least 60 s. At 95 °C it faults and runs the controlled lowering. All of these sit under the driver's 100 °C board limit. Its R_th and τ (25 K, 60 s) are unsourced placeholders until the bench test (B32). `docs/thermal/KNEE_THERMAL.md` (another job) fits the vendor's temperature-rise curves under the skin and gives the time to the throttle temperature. The winding insulation class was not found on the vendor page: TBD.
- **What the stiffer spring changes for that model:** the hand-off stance holds 0.15–0.22 N·m per knee (table E), so the rest windows cool the knee almost fully. With the 0.355 N·m spring the stance hold is 1.04–1.12 N·m.

## 7. Effects of the deeper block on the pelvis, ankle, leg length, CoM and balance (table H)

- **Leg length: unchanged.** The knee axis and the link lengths (110 s mm) do not move. The block hangs 30.2–33.4 mm below the axis, inside the shank envelope.
- **Pelvis layout:** the hip width (0.191 H) is unchanged. The knee blocks clear each other by 35–60 mm. The pelvis bay changes only through the pack (section 4.2).
- **Centre of mass:** the knee mass moves from mid-thigh to the knee, so the whole-robot CoM drops by **4.8–6.2 mm**. Stance stability gains a little.
- **Hip pitch:** the swing-leg gravity torque rises by 0.30–0.51 N·m per leg (thigh horizontal), against the MX-64AT's 5.8 N·m stall. Thigh inertia about the hip rises by 3.8–7.9 g·m² per leg, so hip pitch accelerations in swing need a little more torque. The sim job should rerun hip saturation.
- **Ankle loads:** these scale with mass, +3.7 % (S, M) to +4.3 % (HD-S). They do not change the ankle margin results within the precision of `docs/overview/SIZE_LADDER_PROPOSAL.md` section 6.3, but the stronger-ankle proposal (section 10.3 there) should use these masses.
- **Balance, sim step 2, qualitative:**
  - the lower CoM and the AK45-10's 10:1 backdrivable gearing (0.1 N·m back-drive) help impact tolerance and torque control;
  - the higher leg inertia and the knee width are the costs;
  - the sim model needs the new knee (section 10) before any margin can be quoted.

## 8. AK60-39 V3.0 (third column, Craig's 11:34 PM PT add)

- **Fit in the 60–66 mm block: no, at every size.** A Ø79 mm cup needs 79.5 mm + 2 walls, which is 86.3 / 90.5 / 87.3 / 92.0 / 88.3 / 92.8 mm of depth, 26.0 mm more than the AK45-10 block at each size. Its 67 mm length makes the knee about 79–90 mm wide even with no springs.
- **Hip pitch: no.** Two coaxial 67 mm actuators need at least 134 mm plus walls, against hip widths of 85.8–111.5 mm.
- **Speed:**
  - 6S full / nominal / cut: 307 / 263 / 219°/s, which is **0.38–0.61 of the target, slower than the XH540**;
  - at 48 V rated: 1.02 / 1.06 / 1.09 / 1.13 / 1.16 / 1.16;
  - at a 12S full charge (50.4 V): 1.07–1.22;
  - at the 12S cut (36.0 V): **0.76–0.87, fails**.
  - Parent's estimate: 45–52 rpm on 6S. The figures confirm it: 44.1–51.5 rpm no-load from 21.6 to 25.2 V.
- **Torque:** rated 24 N·m covers every knee case (the 90° bend is 8.25 N·m at HD), so no springs or release are needed.
- **Mass and cost:** +585 g per knee, +1.17 kg per robot before the bigger block; −$343.98 per robot (2 × $448.90 against 2 × $620.89).
- **What a 48 V (12S) bus would mean:**
  - **Pack:** 12S, 50.4 V full. A 12S1P is 12 cells with 60 A, so it packages like the 6S2P and fails at S, HD-S and M.
  - **BMS:** the TinyBMS supports 16 cells, so it can stay.
  - **Converters:** the i6A4W's 53 V maximum leaves only 2.6 V of margin.
  - **Fuses:** every fuse in the BOM is rated 32 V DC, so all of them must change.
  - **Contactor and logic converter:** the GV200 coil (36 V maximum) needs a driver from a lower rail; the Pololu logic converter (50 V maximum) must be replaced.
  - **Reserve bank:** it would store about 4× the energy at the same capacitance.
  - **Touch safety:** a 50.4 V bus approaches the commonly used extra-low-voltage limits. The standards were not read: TBD.
- **Verdict: not recommended.**

## 9. Trade-off table and recommendation

| | XH540-W150-T (adopted; gap accepted 11:23 PM PT) | **AK45-10 V3.0, deep block, 6S (approved 11:37 PM PT pending these checks)** | AK60-39 V3.0 |
| :--- | :--- | :--- | :--- |
| Speed, loaded ÷ target | 0.64–0.72 | **1.01–1.14 at the 18.0 V cut; 1.25–1.41 nominal** | 0.38–0.43 at the 6S cut; 1.02–1.16 at 48 V |
| Torque | 6.82 N·m stall (11.5 V); 1.42 N·m continuous | 7.0 N·m peak; 2.5 N·m rated | 72 N·m peak; 24 N·m rated |
| Standing / walking continuous ratio | 1.34–1.37× / not modelled here (the sim showed 1.69–1.97 × the XH540 continuous in walking at M) | 11–17× / 1.01–1.09× with the 1.25 N·m spring | very large |
| 90° bend (1.5× line) | 1.50× with stage 2 | 1.50–2.04× | far above |
| Fits the knee | yes (existing pocket) | yes, all six; block 60.3–66.8 mm deep, 65.4–85.4 mm wide | no (86.3–92.8 mm) |
| Power | 4S, 12 V branch | 6S; converters unchanged; knees direct; 6S1P at S, M and HD-S needs a lower limit | 12S; fuses, logic converter, coil drive and bank all change |
| Mass vs main (per robot) | 0 | +404 to +657 g | about +1.2 kg or more |
| Sourced cost vs main | 0 | −$804 to −$888 | −$344 before pack and fuses |
| Packaging blockers | S trunk (pre-existing) | S trunk (pre-existing); M 6S2P 1.5 mm over | S, M, HD-S pack |
| Firmware | Dynamixel | CAN/TWAI to the knees, NTC thermal model | CAN |

**Recommendation (needs Craig's OK where marked):**

1. **Adopt the AK45-10 V3.0 at all six sizes, with the ~~1.25 N·m~~ stage-1 spring and the NTC thermal throttle** (**Superseded (Craig, 12:47 AM PT, 2026-12-10): the stage-1 spring is S 0.95, HD-S 0.95, M 1.15, HD-M 1.15, L 1.15, HD 1.15 N·m** (`docs/mechanical/AK45_KNEE_BLOCK.md` section 3)). Craig approved this at 11:37 PM PT, pending these checks. The checks pass on fit, mass and speed. Continuous torque passes thinly (walking 1.01–1.09×), and the throttle is what makes it safe.
2. **Needs Craig's OK: the pack and current limit at S, M and HD-S.** The conservative option, taken in this document, is a 6S1P with the sustained limit at 50 A / 900 W and the peak at 60 A. The alternatives are:
   - (a) accept the 6S2P at M at an assumed 76 % packing, gaining 1.2× and full peaks there;
   - (b) a larger M or HD-S bay;
   - (c) drop HD-S, the size-ladder option (a).
   S stays a packaging FAIL either way, as it is today.
3. **Needs Craig's OK: the 135° end of the lowering**, under the 1.5× line at S (1.44×), HD-S (1.15×), M (1.09×), HD-M (1.36×) and L (1.42×). The conservative option is to stop the scripted descent short of 135° at those sizes, at an angle the fabricator's bench test B28 sets, and let the seat contact take the rest. The alternative is to keep 135° and accept a peak margin under 1.5× (always inside the 7.0 N·m peak) for the last part of the descent.
4. **Jade's calls for Craig's review:**
   - the layout of section 3: lateral cup, medial drums and arm, aluminium tibia plate;
   - the 0.25 mm motor fit;
   - ~~the stage-1 torque of 1.25 N·m~~ **Superseded (Craig, 12:47 AM PT, 2026-12-10): the stage-1 spring is S 0.95, HD-S 0.95, M 1.15, HD-M 1.15, L 1.15, HD 1.15 N·m** (`docs/mechanical/AK45_KNEE_BLOCK.md` section 3);
   - ~~no stage 2 and no release at HD-S~~ **HD-S keeps stage 2 and the release** (superseded 2026-12-10, review row 21);
   - M keeps a light stage 2;
   - one 6S pack, not a split;
   - the 125 A main fuse kept;
   - the ~~17.0 V~~ **18.3 V (supersedes 17.0 V)** bank trigger;
 
**For the fabricator (not Craig's items):**
- stock and lead time for the AK45-10 V3.0 (×2);
- the stage-1 spring to the section 5 spec (70–114 N at the stance, 25.9–42.1 mm of travel);
- the stage-2 springs to table D;
- the tibia-plate material and the M2.5 thread inserts;
- the 6S packs, and the custom 6S1P builds at S and HD-S;
- confirm that the charger can charge 6S from the 24 V dock supply;
- the OVP module input rating;
- the CAN transceiver part;
- the reserve-bank parts at 25.2 V or more;
- the motor power-plug clocking from the STEP model.

## 10. Adoption checklist

Effort estimates are working time for the repo change (documentation, CAD, code, tests), not hardware time.

| # | Change | Owner file(s) | Effort (estimate) | Depends on |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Craig's picks: pack and limit at S, M and HD-S; the 135° end at M and HD-S (section 9 items 2–3) | `docs/DECISIONS.md` | — (Craig) | this document |
| 2 | 6S pack per size (Nexus 6S2P at HD-M, L, HD; 6S1P at M; custom 6S1P at S; **HD-S done on main**, Craig's 11:43 PM PT pick); pack rows, requirement text, runtime | `docs/electrical/POWER_6S.md` and `bom/power_6s.py` (the 6S job, in progress), then `bom/build_bom.py`, `docs/parts/BOM.md`, `docs/parts/BOM.csv`, `docs/overview/SYSTEMS_SPEC.md` s5 | 3 h (HD-S done) | 1 |
| 3 | Rails and converters: record the 6S input on the 12 V and 6 V branches (TDK 9–53 V), the knees off the hip/knee branches (hip branches 10.8 A), the OVP input check, the Pololu 50 V check | `docs/overview/SYSTEMS_SPEC.md` s11, `docs/parts/BOM.md` requirement rows, `test/repo/test_polish.py` (power-architecture asserts) | 2 h | 2 |
| 4 | TinyBMS s516 at 6S (cells 6; cuts 25.2 / 18.0 V; trip above 80 A), contactor coil at 25.2 V, fuses (two 10 A knee-branch ATO), the 125 A main kept | `docs/overview/SYSTEMS_SPEC.md` s5 and s8, `docs/electrical/BMS_FIT_OPTIONS.md`, `bom/build_bom.py` | 1.5 h | 2 |
| 5 | Current limit recomputed in watts at 6S (1,200 W sustained = 66.7 A at 18.0 V; 91.6 A bound; 1,440 W fault latch), with the 6S1P variant (HD-S proposed in `docs/electrical/POWER_6S.md`; S and M added here) | `bom/power_6s.py`, `bom/current_study.py`, `docs/electrical/CURRENT_LIMIT_STUDY.md`, `firmware/NOTES.md`, `test/electrical/test_current_study.py` | 3 h | 1, 2 |
| 6 | Reserve bank and lowering voltages (17.0 → 15.0 V window, 30.7–43.6 F, at least 25.2 V rating, discharge resistors re-sized) | `docs/mechanical/GAIT_GAP_PROPOSAL.md` s14, `docs/overview/SYSTEMS_SPEC.md` s8, `docs/parts/BOM.md` (TBD row) | 2 h | 1, 4 |
| 7 | Bench tests: B1 and B2 (knee hold and spring with the AK45), B10 (converters at 18.0–25.2 V in), B24 (pack at 6S), B27 (limit in watts), B28 (lowering with the AK45s, CAN), B29 (release, M, L, HD, HD-M only), B30 and B31 at 6S, B32 (CAN bring-up and thermal fit, already written); new tests for the AK45 thermal R_th and τ, the speed-torque curve at 18.0 / 21.6 / 25.2 V, and the stage-1 spring | `docs/BENCH_PROCEDURES.md`, `test/repo/test_bench.py` | 3 h | 2–6, 10 |
| 8 | Knee block CAD into the master: `VARIANTS` and the femur part (the AK45 block replaces the MX-64 pocket keys the CI checks), HD-S and HD-M rows when the ladder is adopted | `cad/unit1_master.scad`, `cad/femur_knee.scad`, `cad/knee_block_ak45.scad`, `.github/workflows/ci.yml` (SCAD key check), `test/mechanical/test_cad_consistency.py`, `sim/variants.py` (femur cm³) | 5 h | 1 |
| 9 | Spring drums: the stage-1 drum at 0.5 × the bar depth and 1.25 N·m; stage-2 rates re-solved (~~none at S and HD-S~~ none at S only; HD-S keeps stage 2); the release ~~only at M, L, HD, HD-M~~ at M, L, HD, HD-M and HD-S (superseded 2026-12-10, review row 21); the joint stops (another job is drawing them) moved to the new block geometry | `cad/knee_assist.scad`, `docs/mechanical/GAIT_GAP_PROPOSAL.md` s9.4–9.6 and s15, joint-stop CAD from that job | 4 h | 8 |
| 10 | **Landed by another job (commits f307ef3, e48179d, de94ef8, 76bdc64; `docs/overview/SYSTEMS_SPEC.md` section 16, bench test B32); remaining: re-check its constants against this study's stage-1 spring and masses.** Firmware: CAN (ESP32-S3 TWAI plus an external transceiver, two free GPIOs, pins TBD; shared with the TinyBMS CAN or a second bus, TBD) to the two AK45s at 1 Mbit/s; servo or MIT mode; knee position, velocity and current limits; the NTC thermal model and throttle (section 6); the lowering sequence over CAN; the current governor in watts | `firmware/include/knee_ak45_config.h`, `firmware/include/ak_can.h`, `firmware/src/knee_ak45.cpp`, `firmware/src/knee_thermal.cpp`, `firmware/include/config.h`, `firmware/NOTES.md`, `docs/electrical/pinout.md`, PlatformIO build in CI | 2–3 days | 1, 5, 6 |
| 11 | Sim: knee actuator model (AK45-10 speed-torque by voltage, 7 N·m peak, 2.5 N·m continuous, armature from the vendor rotor inertia, TBD), the new stage-1 spring, masses and inertias (knee mass at the knee), then a Basic-tier rerun against the scaled targets and the Intermediate tier | `sim/mujoco/servos.py`, `sim/mujoco/build_model.py`, `sim/mujoco/basic_tier.py`, `docs/sim/SIM_RESULTS.md`, `sim/mujoco/results/basic_results.json` | 1 day (plus run time) | 8, 9, 13 |
| 12 | BOM, mass budget and cost: AK45 rows (2 × $155.90), XH540 knee rows out, packs, fuses, tibia plates and springs (TBD), CAN transceiver (TBD); the mass ladder step; the totals | `bom/build_bom.py`, `bom/mass_budget.py`, `docs/parts/BOM.md`, `docs/overview/SYSTEMS_SPEC.md` s12, `test/parts/test_bom.py`, `test/parts/test_mass.py` | 4 h | 2, 8, 9 |
| 13 | Pelvis layout and CoM: 6S pack heights in the packaging check; the S failure carried; the CoM figures to the sim | `bom/pelvis_packaging.py`, `cad/pelvis_bay.scad`, `docs/overview/SYSTEMS_SPEC.md` s14 item i, `test/mechanical/test_packaging.py` | 3 h | 2 |
| 14 | Spec pages and the decision trail: the knee spec lines, the gap closed, `docs/mechanical/GAIT_GAP_PROPOSAL.md` s13.6 superseded | `README.md`, `docs/overview/SPEC_SHEET.md`, `docs/overview/SCALE.md`, `docs/build/BUILDERS_GUIDE.md`, `docs/DECISIONS.md`, `docs/overview/LOCKS.md` | 2 h | 2–13 |

The critical path is 1 → 8 → 9 → 11, with the firmware (10) in parallel after 1.

## 11. Generated tables

Reproduce with `python bom/ak45_study.py`. `test/mechanical/test_ak45_study.py` fails if this block differs from the script.

<!-- ak45_study.py BEGIN (generated by bom/ak45_study.py; do not edit by hand) -->

All figures are estimates (vendor data, the repo's static models, CAD renders); nothing is measured. Mass is the high end of the skin-on budget on main after the TinyBMS change, plus the adoption deltas of table B. Order is by height.

**A. Knee block for the AK45-10 (cad/knee_block_ak45.scad, all six sizes render with --hardwarnings)**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Bar depth on main (mm) | 22.00 | 29.56 | 25.30 | 33.69 | 28.60 | 35.75 |
| **Knee block depth, front to back (mm)** | **60.30** | **64.47** | **61.32** | **66.00** | **62.34** | **66.76** |
| Block width across the knee (mm) | 65.40 | 82.93 | 79.51 | 84.60 | 80.62 | 85.43 |
| Bar width on main (mm) | 48.00 | 52.17 | 49.02 | 53.70 | 50.04 | 54.46 |
| Lateral / medial extent from the leg centre line (mm) | 52.4 / 13.0 | 54.5 / 28.4 | 52.9 / 26.6 | 55.2 / 29.4 | 53.4 / 27.2 | 55.6 / 29.8 |
| Block below the knee axis (cup radius, mm) | 30.15 | 32.23 | 30.66 | 33.00 | 31.17 | 33.38 |
| Inner gap between the two knee blocks, legs at the hip width 0.191 H (mm) | 59.8 | 35.4 | 45.4 | 46.3 | 57.1 | 51.9 |
| Knee block beyond the hip half-width, lateral (mm) | 9.5 | 8.4 | 3.6 | 2.7 | -2.4 | -0.1 |
| Drum stack beside the tibia plate (mm) | 6 | 19 | 19 | 19 | 19 | 19 |
| Stage-1 drum radius, re-sized (mm; was 0.4 x bar depth) | 11.00 | 14.78 | 12.65 | 16.84 | 14.30 | 17.88 |
| Femur volume, main -> AK45 block (cm3) | 47.68 -> 125.78 | 104.36 -> 220.19 | 81.26 -> 178.49 | 155.59 -> 291.57 | 120.68 -> 232.77 | 184.56 -> 330.50 |
| Printed femur change per femur (g, 1.20 g/cm3) | +93.7 | +139.0 | +116.7 | +163.2 | +134.5 | +175.1 |
| Tibia plate, 4 mm 6061 (g each) | 16.1 | 16.0 | 16.4 | 16.3 | 16.5 | 16.5 |

**A2. Knee range of motion 0-135 deg (repo hinge sweep, `sim/unit1_sim.py` `hinge_contact_angle`; first contact must be at least 140 deg)**

| Check | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Bar notch above the axis in the plate and drum slabs: needed for a full tibia section from the 21.5 mm plate edge / drawn (mm) | 31.0 / 31.0 | 37.0 / 37.0 | 36.0 / 36.0 | 42.5 / 42.5 | 40.5 / 40.5 | 45.0 / 45.0 |
| Medial arm boss radius (mm) | 8.0 | 8.8 | 9.2 | 9.8 | 10.4 | 10.4 |
| Tibia setback needed where the tibia overlaps the medial arm slab (mm) | 26.5 | 28.5 | 30.5 | 32.5 | 34.5 | 34.5 |
| 0-135 deg kept (first contact beyond 140 deg) | yes | yes | yes | yes | yes | yes |

**B. Mass per robot, adoption deltas (g) and totals against the 40.82 kg (90 lb) cap**

| Item | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Knee actuators 2 x (262 - 165) g | +194 | +194 | +194 | +194 | +194 | +194 |
| Two femurs with the knee block | +187 | +278 | +233 | +326 | +269 | +350 |
| Two tibia plates (aluminium) | +32 | +32 | +33 | +33 | +33 | +33 |
| Heavier stage-1 springs and anchors (GUESS) | +20 to +50 | +20 to +50 | +20 to +50 | +20 to +50 | +20 to +50 | +20 to +50 |
| CAN transceiver, cable, knee fuses and wire (GUESS) | +10 to +30 | +10 to +30 | +10 to +30 | +10 to +30 | +10 to +30 | +10 to +30 |
| Pack: budget pack -> 6S pick (table F) | -40 | +0 | -40 | +0 | +0 | +0 |
| **Total change (g)** | **+404 to +454** | **+534 to +584** | **+450 to +500** | **+583 to +633** | **+526 to +576** | **+607 to +657** |
| Skin-on mass on main (kg) | 10.61-12.23 | 11.80-13.63 | 11.61-13.43 | 13.39-15.50 | 12.99-15.05 | 14.03-16.30 |
| **With the AK45 adoption (kg)** | **11.01-12.68** | **12.33-14.21** | **12.06-13.93** | **13.97-16.13** | **13.52-15.63** | **14.64-16.96** |
| Headroom to 40.82 kg at the high end (kg) | 28.14 | 26.61 | 26.89 | 24.69 | 25.19 | 23.86 |

**B2. Parts cost per robot, sourced prices only (TBD items are not in the sum)**

| Item | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Knee actuators 2 x $155.90 against 2 x $620.89 | -929.98 | -929.98 | -929.98 | -929.98 | -929.98 | -929.98 |
| Printed femur resin, 2 x change x $0.155/g | +29.05 | +43.09 | +36.17 | +50.58 | +41.70 | +54.29 |
| Knee branch fuses, 2 x ATO 10 A ($0.25, BOM stand-in) | +0.50 | +0.50 | +0.50 | +0.50 | +0.50 | +0.50 |
| Pack: budget pack -> 6S pick | Rapid $36.76 -> custom 6S1P cells 6 x $9.99 = $59.94 + build TBD: +23.18 | custom 6S1P already on main (Craig 11:43 PM PT): 0.00 | Rapid $36.76 -> Nexus 6S1P $126.00: +89.24 | Nexus 4S3P $252.00 -> Nexus 6S2P $252.00: 0.00 | Nexus 4S3P $252.00 -> Nexus 6S2P $252.00: 0.00 | Nexus 4S3P $252.00 -> Nexus 6S2P $252.00: 0.00 |
| **Sourced delta** | **-877.25** | **-886.39** | **-804.07** | **-878.90** | **-887.78** | **-875.19** |
| Total on main (pro-rata) -> with the sourced delta | 11,039.01 -> 10,161.76 | 11,124.24 -> 10,237.85 | 11,083.91 -> 10,279.84 | 11,439.67 -> 10,560.77 | 11,405.51 -> 10,517.73 | 11,507.72 -> 10,632.53 |
| TBD, not priced | tibia plates, stage-1 springs, CAN transceiver and cable, custom pack build, charger/dock change, reserve-bank parts | tibia plates, stage-1 springs, CAN transceiver and cable, custom pack build, charger/dock change, reserve-bank parts | tibia plates, stage-1 springs, CAN transceiver and cable, custom pack build, charger/dock change, reserve-bank parts | tibia plates, stage-1 springs, CAN transceiver and cable, custom pack build, charger/dock change, reserve-bank parts | tibia plates, stage-1 springs, CAN transceiver and cable, custom pack build, charger/dock change, reserve-bank parts | tibia plates, stage-1 springs, CAN transceiver and cable, custom pack build, charger/dock change, reserve-bank parts |

**C. Knee speed in swing (SIZE_LADDER 6.4 swing-load method) against the scaled target**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Scaled target (deg/s) | 576.2 | 555.6 | 537.5 | 520.6 | 505.2 | 505.2 |
| Swing load without spring (N.m) | 0.238 | 0.261 | 0.285 | 0.309 | 0.335 | 0.335 |
| XH540 swing load with the 0.355 N.m assist at 68 deg (N.m) | 0.593 | 0.616 | 0.640 | 0.664 | 0.690 | 0.690 |
| XH540 loaded (deg/s) and ratio (accepted gap) | 371.4 = 0.644 | 370.0 = 0.666 | 368.6 = 0.686 | 367.1 = 0.705 | 365.6 = 0.724 | 365.6 = 0.724 |
| AK45 swing load with the current 0.355 N.m assist at 68 deg (N.m) | 0.611 | 0.653 | 0.667 | 0.716 | 0.727 | 0.749 |
| AK45 loaded at 25.2 V (full), current 0.355 N.m assist: deg/s = ratio | 908 = **1.58** | 906 = **1.63** | 905 = **1.68** | 902 = **1.73** | 901 = **1.78** | 900 = **1.78** |
| AK45 loaded at 21.6 V (nominal), current 0.355 N.m assist: deg/s = ratio | 773 = **1.34** | 771 = **1.39** | 770 = **1.43** | 767 = **1.47** | 766 = **1.52** | 765 = **1.51** |
| AK45 loaded at 18.0 V (cut), current 0.355 N.m assist: deg/s = ratio | 638 = **1.11** | 636 = **1.14** | 635 = **1.18** | 632 = **1.21** | 631 = **1.25** | 630 = **1.25** |
| AK45 swing load with the re-sized stage 1 as applied (S, HD-S 0.95; M, HD-M, L, HD 1.15 N.m) at 68 deg (N.m) | 1.206 | 1.248 | 1.462 | 1.511 | 1.522 | 1.544 |
| AK45 loaded at 25.2 V (full), re-sized stage 1 as applied (S, HD-S 0.95; M, HD-M, L, HD 1.15 N.m): deg/s = ratio | 873 = **1.51** | 870 = **1.57** | 857 = **1.60** | 854 = **1.64** | 854 = **1.69** | 852 = **1.69** |
| AK45 loaded at 21.6 V (nominal), re-sized stage 1 as applied (S, HD-S 0.95; M, HD-M, L, HD 1.15 N.m): deg/s = ratio | 738 = **1.28** | 735 = **1.32** | 722 = **1.34** | 719 = **1.38** | 719 = **1.42** | 717 = **1.42** |
| AK45 loaded at 18.0 V (cut), re-sized stage 1 as applied (S, HD-S 0.95; M, HD-M, L, HD 1.15 N.m): deg/s = ratio | 603 = **1.05** | 600 = **1.08** | 587 = **1.09** | 584 = **1.12** | 584 = **1.16** | 582 = **1.15** |
| AK45 no-load by KV x V / ratio at 25.2 V (upper bound; the vendor's 150 rpm at 24 V is 0.83 x KV x V / ratio) | 1,134 | 1,134 | 1,134 | 1,134 | 1,134 | 1,134 |
| **Closes the gap (loaded >= target at the 18.0 V cut, proposed spring)?** | **yes** | **yes** | **yes** | **yes** | **yes** | **yes** |
| AK60-39 V3.0 loaded at 6S 25.2 / 21.6 / 18.0 V (deg/s) | 307 / 263 / 219 | 307 / 263 / 219 | 307 / 263 / 219 | 307 / 262 / 218 | 306 / 262 / 218 | 306 / 262 / 218 |
| AK60-39 V3.0 loaded at 12S 50.4 / 43.2 / 36.0 V (deg/s) | 616 / 528 / 439 | 616 / 527 / 439 | 615 / 527 / 439 | 615 / 527 / 439 | 615 / 527 / 439 | 615 / 527 / 439 |
| AK60-39 ratio at 48 V rated / at the 12S cut 36.0 V | 1.02 / 0.76 | 1.06 / 0.79 | 1.09 / 0.82 | 1.13 / 0.84 | 1.16 / 0.87 | 1.16 / 0.87 |
| AK45-36 V3.0 (8 N.m rated) no-load 52 rpm at 24 V = 312 deg/s: ratio | 0.54 | 0.56 | 0.58 | 0.60 | 0.62 | 0.62 |

**C2. Stage-1 torque sweep (Craig's picks S and HD-S 0.95, others 1.15 N.m): speed at the 18.0 V cut vs walking RMS against the 2.5 N.m rating**

| Stage-1 torque at the stance | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0.355 N.m: speed ratio / walk 2.5 / RMS / stand 2.5 / hold | 1.11x / 0.84x / 2.3x | 1.14x / 0.87x / 2.4x | 1.18x / 0.83x / 2.3x | 1.21x / 0.83x / 2.3x | 1.25x / 0.84x / 2.3x | 1.25x / 0.82x / 2.2x |
| 0.750 N.m: speed ratio / walk 2.5 / RMS / stand 2.5 / hold | 1.07x / 0.95x / 3.6x | 1.10x / 0.98x / 3.9x | 1.14x / 0.93x / 3.5x | 1.17x / 0.93x / 3.6x | 1.20x / 0.94x / 3.6x | 1.20x / 0.92x / 3.5x |
| 0.950 N.m: speed ratio / walk 2.5 / RMS / stand 2.5 / hold | 1.05x / 1.00x / 5.1x | 1.08x / 1.03x / 5.6x | 1.11x / 0.98x / 4.8x | 1.15x / 0.98x / 5.0x | 1.18x / 0.98x / 5.0x | 1.18x / 0.96x / 4.8x |
| 1.000 N.m: speed ratio / walk 2.5 / RMS / stand 2.5 / hold | 1.04x / 1.01x / 5.6x | 1.07x / 1.04x / 6.3x | 1.11x / 0.99x / 5.4x | 1.14x / 0.99x / 5.5x | 1.17x / 0.99x / 5.6x | 1.17x / 0.97x / 5.3x |
| 1.150 N.m: speed ratio / walk 2.5 / RMS / stand 2.5 / hold | 1.03x / 1.04x / 8.5x | 1.06x / 1.07x / 10.0x | 1.09x / 1.02x / 7.9x | 1.12x / 1.02x / 8.2x | 1.16x / 1.02x / 8.4x | 1.15x / 1.00x / 7.8x |
| 1.250 N.m: speed ratio / walk 2.5 / RMS / stand 2.5 / hold | 1.01x / 1.06x / 12.9x | 1.05x / 1.09x / 16.8x | 1.08x / 1.03x / 11.6x | 1.11x / 1.03x / 12.2x | 1.14x / 1.03x / 12.7x | 1.14x / 1.01x / 11.2x |
| 1.500 N.m: speed ratio / walk 2.5 / RMS / stand 2.5 / hold | 0.99x / 1.09x / 44.2x | 1.02x / 1.11x / 24.8x | 1.05x / 1.06x / 73.6x | 1.08x / 1.06x / 54.6x | 1.11x / 1.06x / 47.5x | 1.11x / 1.03x / 90.2x |

**D. Torque margins with the AK45-10 (7.0 N.m peak, 2.5 N.m rated) and the proposed springs**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Stage-1 torque at the stance / at 90 / at 135 deg (N.m) | 0.95 / 0.98 / 1.00 | 0.95 / 1.00 / 1.04 | 1.15 / 1.19 / 1.21 | 1.15 / 1.22 / 1.27 | 1.15 / 1.20 / 1.24 | 1.15 / 1.23 / 1.28 |
| Stage-1 cord tension at the stance (N) and travel 0-135 deg (mm) | 86 / 25.9 | 64 / 34.8 | 91 / 29.8 | 68 / 39.7 | 80 / 33.7 | 64 / 42.1 |
| Two-leg 90 deg bend load (N.m) | 4.72 | 5.70 | 5.97 | 7.39 | 7.59 | 8.25 |
| Stage-2 rate needed for 1.5x on 7.0 N.m, engagement as decided (N/mm at the cord) | none | 5 N preload only (rate about 0) | 0.6 at 60 deg | 8.4 at 56 deg | 13.6 at 56 deg | 10.7 at 52 deg |
| Margin just below engagement, stage 1 only | n/a | 2.30x | 2.30x | 1.88x | 1.81x | 1.78x |
| Two-leg 90 deg bend: knee torque after springs / peak margin | 3.74 / 1.87x | 4.62 / 1.52x | 4.67 / 1.50x | 4.67 / 1.50x | 4.67 / 1.50x | 4.67 / 1.50x |
| Loading response, one leg, 15 deg, 1.2 BW: torque after stage 1 / peak margin | 1.17 / 5.98x | 1.61 / 4.36x | 1.53 / 4.58x | 2.16 / 3.24x | 2.25 / 3.11x | 2.54 / 2.76x |
| 135 deg lowering, stage 2 latched: knee torque / peak margin | 5.16 / 1.36x | 6.33 / 1.11x | 6.40 / 1.09x | 5.02 / 1.40x | 4.78 / 1.46x | 4.47 / 1.57x |

**E. Continuous duty against the 2.5 N.m rating (RMS rule; walking model calibrated on the sim, K = 1.462; ratios >= 1.00 pass)**

| Case | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Standing, two legs, straighter stance: hold per knee after stage 1, 0.355 -> proposed (N.m) | 1.09 -> 0.49 | 1.04 -> 0.45 | 1.11 -> 0.32 | 1.10 -> 0.30 | 1.09 -> 0.30 | 1.12 -> 0.32 |
| **Standing ratio, 0.355 -> proposed** | 2.30x -> **5.07x** | 2.39x -> **5.57x** | 2.25x -> **7.91x** | 2.27x -> **8.22x** | 2.29x -> **8.41x** | 2.24x -> **7.76x** |
| No spring at all (two-leg hold) ratio | 1.73x | 1.79x | 1.71x | 1.72x | 1.73x | 1.70x |
| Walking gait-cycle RMS, 0.355 -> proposed (N.m) | 2.96 -> 2.50 | 2.87 -> 2.42 | 3.02 -> 2.46 | 3.00 -> 2.46 | 2.99 -> 2.45 | 3.04 -> 2.51 |
| **Walking ratio, 0.355 -> proposed** | 0.84x -> **1.00x** | 0.87x -> **1.03x** | 0.83x -> **1.02x** | 0.83x -> **1.02x** | 0.84x -> **1.02x** | 0.82x -> **1.00x** |
| Turn in place RMS, proposed (N.m) / ratio | 2.53 / 0.99x | 2.45 / 1.02x | 2.49 / 1.00x | 2.49 / 1.00x | 2.48 / 1.01x | 2.54 / 0.98x |
| Sit-to-stand window (1.5 s at the 90 deg torque + 8.5 s standing) RMS / ratio | 1.52 / 1.65x | 1.84 / 1.36x | 1.83 / 1.37x | 1.83 / 1.37x | 1.83 / 1.37x | 1.83 / 1.36x |
| 90 deg bend held: torque / ratio (time-limited by the thermal model) | 3.74 / 0.67x | 4.62 / 0.54x | 4.67 / 0.54x | 4.67 / 0.54x | 4.67 / 0.54x | 4.67 / 0.54x |
| Walking share of time allowed with standing in between, 0.355 spring (firmware throttling alone) | 67 % | 72 % | 64 % | 65 % | 65 % | 62 % |
| Walking share of time allowed with standing in between (proposed) | unlimited | unlimited | unlimited | unlimited | unlimited | 99 % |
| Copper loss per knee at the walking RMS (W, 1.5 I^2 R, R 2.2 ohm) | 12.8 | 12.0 | 12.4 | 12.4 | 12.3 | 12.9 |

**F. 6S pack fit (core set in the bay, bom/pelvis_packaging.py method) and current**

| Pack | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Nexus 6S1P P50B (off the shelf): 450 g, 108 Wh, 60 A, 139 x 25 x 72 mm: core height vs torso | 147.3 vs 129.3 FAIL | 145.0 vs 139.1 FAIL | 145.0 vs 148.6 fits | 145.0 vs 158.4 fits | 145.0 vs 168.2 fits | 145.0 vs 168.2 fits |
| 6S1P P50B custom 3 x 2 block (estimate, bom/pelvis_packaging.py PACK_6S1P_BUILD): 450 g, 108 Wh, 60 A, 67.65 x 46.1 x 73.15 mm: core height vs torso | 142.4 vs 129.3 FAIL | 123.1 vs 139.1 fits | 107.7 vs 148.6 fits | 94.9 vs 158.4 fits | 84.2 vs 168.2 fits | 84.2 vs 168.2 fits |
| Nexus 6S2P P50B (off the shelf): 900 g, 216 Wh, 120 A, 139 x 48 x 72 mm: core height vs torso | 198.4 vs 129.3 FAIL | 171.6 vs 139.1 FAIL | 150.1 vs 148.6 FAIL | 145.0 vs 158.4 fits | 145.0 vs 168.2 fits | 145.0 vs 168.2 fits |
| 6S2P P50B custom 4 x 3 block (estimate, the 4S3P shape): 900 g, 216 Wh, 120 A, 93 x 71 x 72 mm: core height vs torso | no orientation fits the footprint, FAIL | 170.6 vs 139.1 FAIL | 149.3 vs 148.6 FAIL | 131.5 vs 158.4 fits | 116.7 vs 168.2 fits | 116.7 vs 168.2 fits |
| **Pick (conservative)** | 6S1P P50B custom 3 x 2 block | 6S1P P50B custom 3 x 2 block | Nexus 6S1P P50B | Nexus 6S2P P50B | Nexus 6S2P P50B | Nexus 6S2P P50B |

| Electrical item | 4S today | 6S with AK45 knees |
| :--- | :--- | :--- |
| Battery-side all-stall bound (repo method, knees at the 10 A driver maximum) | 117.9 A at 12.0 V | 91.6 A at 18.0 V; 79.7 A at 21.6 V |
| Sustained limit, 1,200 W (Craig's 100 A at 12.0 V, carried in watts) | 100 A | 66.7 A at 18.0 V |
| Worst real case (arms lifted with a payload, 898 W battery side) | 74.8 A | 49.9 A at 18.0 V |
| Fault latch (120 A at 12.0 V = 1,440 W) | 120 A | 80.0 A at 18.0 V |
| Pack continuous needed: 1.2 x sustained / the bound for 2 s | 120 A / 117.9 A | 80.0 A / 91.6 A |

**G. Controlled lowering on the reserve with AK45 knees (section 14 sequence; bank window 17.0 -> 15.0 V)**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Total powered time (s) | 8.68 | 8.85 | 8.85 | 8.98 | 9.00 | 9.03 |
| Knees, both, copper loss + standby (J) | 563 | 849 | 865 | 759 | 744 | 729 |
| Hips and ankles (J, section 14.3 scaled by mass) | 430 | 484 | 468 | 544 | 520 | 567 |
| **Bank energy (J)** (4S XH540 design: 1,133 / 1,282 / 1,246 / 1,303 / 1,273 / 1,320) | **1,061** | **1,406** | **1,405** | **1,383** | **1,341** | **1,379** |
| **Capacitance on 17.0 -> 15.0 V (F)** | **33.1** | **43.9** | **43.9** | **43.2** | **41.9** | **43.1** |
| Stored at 25.2 V, to discharge (kJ) | 10.5 | 14.0 | 13.9 | 13.7 | 13.3 | 13.7 |

**H. Centre of mass, hip and ankle effects (estimates; CoM height assumed at the hip axis for the added mass)**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Whole-robot CoM height change, knee mass moved down (mm) | -4.8 | -5.4 | -5.6 | -5.9 | -6.0 | -6.2 |
| Hip pitch gravity torque change, thigh horizontal, per leg (N.m; MX-64AT stall about 5.8 N.m at 11.5 V) | 0.300 | 0.374 | 0.378 | 0.462 | 0.457 | 0.509 |
| Thigh inertia about the hip, change per leg (g.m2) | 3.76 | 4.90 | 5.35 | 6.80 | 7.21 | 7.90 |
| Ankle and hip static loads (scale with mass) | +3.7 % | +4.3 % | +3.7 % | +4.1 % | +3.8 % | +4.0 % |

<!-- ak45_study.py END -->
