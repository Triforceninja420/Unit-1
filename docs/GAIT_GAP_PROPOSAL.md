# GAIT_GAP_PROPOSAL.md — closing the human-gait gap at the knee (PROPOSAL, no BOM change)

**Approved by Craig 2026-12-09 10:17 PM PT: option I (XH540-W150-T knees plus the re-sized spring assist).**

**Craig's design decisions, 2026-12-09 10:26 PM PT (applied in this revision):**

1. The speed target is the **size-scaled (Froude) bar, 505–576°/s**, not absolute human speed, and it is the **hard pass/fail target**. The XH540-W150-T does **not** meet it (sections 3 and 4.1). It stays as the best part available today (already approved) and the shortfall is a **known gap** against the hard target. Which actuator class could close it is a design item for Craig (section 10).
2. Deep two-leg knee bends stay at **90° on every size** (S, M, L, HD), with a **second assist spring that engages past 60°** at M and slightly earlier at L (56°) and HD (52°), where the margin at 60° is already below 1.5× (section 9.6). The physical spring is TBD, for the fabricator to source to that spec.
3. The **stance strategy is open**: the configured stance and the straighter stance are both kept as candidates (section 9.5) while the sim job compares them.
4. Craig is **not building Unit-1**; he decides design and specs. Stock, ordering, drawing downloads and choosing particular spring parts are on the fabricator's list (section 11), not questions for him. The weight cap is **60 lb (27.2 kg)**.

Written 2026-12-09 against main at commit ebd3993, where a separate change has already applied the XH540-W150-T knee swap (BOM, spec pages, tests); the first version of this document was written against 2cbcdf1, before that swap. The torque numbers use the **current** high-end masses, S 12.26, M 13.47, L 15.09 and HD 16.33 kg (`docs/SYSTEMS_SPEC.md` section 12; L is 15.09 kg since the Nexus 4S3P pack at L was approved at 10:33 PM PT, up from 14.81 kg when this document was first written, so every L figure below was re-run), all under the 27.2 kg cap; the 15 kg figures still printed in other pages are a separate update, not made here. The only file changed beside this document and `docs/DECISIONS.md` is `cad/knee_assist.scad`, which gains the second-stage parts of section 9.6 (the existing parts render as before). Nothing in `bom/`, `docs/BOM.md`, `sim/`, `firmware/` or the power files is changed.

Everything below is an estimate from datasheets, published gait papers and the repo's own static model. Nothing is measured. A value that could not be sourced is marked **TBD**. Prices are robotis.us product-page prices read on 2026-12-09; the ROBOTIS web shop is offline until 2026-12-14, and stock was not confirmed (the product data says available, the page template also carries a Sold out badge, the same ambiguity `docs/BOM.md` section 5 records).

## 1. Summary

- **The gap is speed, not range of motion.** The knee ROM in CAD is 135° (`docs/SIM_RESULTS.md` section 4) against a human walking peak of about 54–68°. The XM540-W270-T knee reaches **173°/s no-load at the 11.5 V branch** (28.9 rpm, interpolated), against a published human knee flexion velocity at toe-off of **292.7°/s** at normal walking speed: 59 % of the human mean, before any load.
- **The hard target is the size-scaled bar: 576 / 537 / 505 / 505°/s (S / M / L / HD)** (Craig, 10:26 PM PT). **The XH540-W150-T does not meet it.** Loaded in swing it reaches 372 / 369 / 366 / 365°/s, which is **0.65 / 0.69 / 0.72 / 0.72** of the bar (no-load, 407°/s: 0.71 / 0.76 / 0.81 / 0.81). It does clear the *absolute* human mean, by 1.25–1.27×, but that is no longer the pass/fail line. It is kept as the best available part and the 28–35 % shortfall is logged as a known gap. No X-series Dynamixel at 11.5 V reaches the bar. **Section 12 designs the fix** (CubeMars AK60-6 V1.1 KV140 knees on a 6S pack) as a recommendation for Craig's OK; it changes the BOM and the power architecture, so nothing in `bom/` is edited.
- **The straighter stance is not what limits knee bend while walking.** The stance flexion (17–30°, `firmware/include/config.h`) is a static ready pose. Walking uses the full 135° ROM. The stance matters for the continuous-hold rating only (section 4.3). Which stance to use is **open** (section 9.5).
- **Deep bends to 90° at every size need a second spring.** With the XH540-W150-T and the first assist, the two-leg 90° bend margin is 1.70 / 1.32 / 1.02 / 0.94× (S / M / L / HD). A second spring stage that engages only past 60° (M), 56° (L) or 52° (HD) restores 1.5× to 90° at M, L and HD (S already passes) and adds nothing to the swing below the engagement angle (section 9.6). The physical spring is TBD, for the fabricator.
- **Option I is approved and unchanged:** XH540-W150-T on both knees (+$276.00 per robot, same envelope and mass, +0.5 A per knee), the knee spring assist re-sized for it, now with the second spring stage. The BOM is not changed here.

## 2. What is being compared

Craig's acceptance criterion (`docs/DECISIONS.md`): meet or exceed published human baselines for joint ROM, gait timing, arm swing and balance during transitions. This document covers the knee.

### 2.1 Human baseline (published)

| Quantity | Value | Source |
| :--- | :--- | :--- |
| Knee flexion velocity at toe-off, normal speed 1.0–1.49 m/s | **292.7 ± 37.7 °/s** (n = 50 dataset); slow 0.5–0.99 m/s: 201.4 ± 52.1; fast 1.5–1.99 m/s: 365.6 ± 35.5 | Hameau et al., The Knee, 2025 (Table 1, KAV3), on the Schreiber and Moissenet public dataset |
| Knee flexion velocity at toe-off, healthy controls, another protocol | 382.8 °/s (SE 13.4) | Sci Rep 2024, "Altered muscle synergy structure in patients with poststroke stiff knee gait", Table 3 |
| Peak knee extension velocity (terminal swing) | larger than the toe-off value (stated by the authors); the number was not retrievable: **TBD** | Mentiplay et al., Gait Posture 2018;65:190–196 (abstract) |
| Stance-phase knee velocity (minimum, extending) | −65.5 ± 24.1 °/s at normal speed | Hameau 2025, KAV2 |
| Peak knee flexion in swing | 54.3 ± 6.8° (normal speed, n = 40); 61 ± 5° (self-selected) and 61 ± 4° (1.2 m/s) (n = 20); 67.9° (SE 1.2) | J Phys Ther Sci 2015 (PMC4339165); Radboud stiff-knee paper; Sci Rep 2024 Table 3 |
| Knee flexion in loading response | about 15° | AAPMR KnowledgeNow, "Biomechanics of Normal Gait", 2025 |
| Comfortable walking speed | 127.2–146.2 cm/s across age and sex groups; 1.42 ± 0.24 m/s in the Radboud controls | Bohannon, Age Ageing 1997;26:15–19; Radboud paper |
| Peak vertical ground force in walking | about 1.2 body weight (the slowest speed studied, 1.5 m/s) | PubMed 11415629 |
| Human height in the dataset | 1.74 ± 0.09 m | Hameau 2025 |
| Stride time, stance time, human maximum flexion (deep squat), human knee torque per kg | **TBD** (in the public datasets, not extracted here) | Schreiber and Moissenet; Fukuchi et al., PeerJ 2018 |

The toe-off figure is a floor, not the peak: the 2018 paper reports the largest knee velocity in terminal swing. The peak number is TBD and would raise the bar.

### 2.2 Actuator data (ROBOTIS e-Manual, fetched 2026-12-09)

| Servo | Stall torque at 12 V | No-load speed at 11.1 V / 12.0 V | Stall current at 12 V | Mass | Envelope (mm) | Price (robotis.us) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| XM540-W270-T (current knee) | 10.6 N·m | 28 / 30 rpm | 4.4 A | 165 g | 33.5 × 58.5 × 44 | $482.89 |
| XM540-W150-T | 7.3 N·m | 50 / 53 rpm | 4.4 A | 165 g | 33.5 × 58.5 × 44 | $482.89 |
| XH540-W150-T | 7.1 N·m | 66 / 70 rpm | 4.9 A | 165 g | 33.5 × 58.5 × 44 | $620.89 |
| MX-64AT (previous knee) | 6.0 N·m | 58 / 63 rpm | 4.1 A | 135 g | 40.2 × 61.1 × 41 | $425.39 (repo snapshot $369.90) |

All four accept 10.0–14.8 V. The knee branch runs at **11.5 V** (`docs/SYSTEMS_SPEC.md` section 11), so the speeds below are **interpolated linearly between the 11.1 V and 12.0 V datasheet points** (an estimate; the ROBOTIS performance graph itself was not read: **TBD**, bench check). ROBOTIS notes that real performance tracks its performance graph more closely than the stall rating, so the stall figures are upper bounds.

## 3. How "human speed" is read (decided by Craig, 10:26 PM PT)

The criterion did not say whether a 1/4-scale robot must match human joint speeds in absolute terms or at dynamically similar walking. Craig has chosen the scaled reading.

- **Dynamic-similarity (Froude) reading: the hard pass/fail target.** Joint angular velocity scales with the square root of body size, so the target is 292.7 × √(1740 mm ÷ robot height), with heights from `docs/SPEC_SHEET.md` (S 449, M 516, L and HD 584 mm): **S 576°/s (96 rpm), M 537°/s (90 rpm), L and HD 505°/s (84 rpm)**. Fukuchi et al. (PeerJ 2018) normalise walking speed by Froude number for the same reason. The 1,740 mm is the mean height of the dataset (1.74 ± 0.09 m); the robot's own gait speed target is not set (TBD).
- **Absolute reading: context only.** The knee reaching the literal human angular velocity, 292.7°/s. The XH540-W150-T clears it (1.25–1.27× loaded). It is no longer the pass/fail line.
- **Why the scaled reading is the right one.** At an absolute 1.3 m/s the robot's Froude number (using the stance height, 212–282 mm) is 0.61–0.81. A human with a hip height of about 0.9 m (assumption, TBD) is near 0.2. Matching absolute human walking speed with 220 mm legs is dynamically closer to a run than a walk.

## 4. The gap, quantified

### 4.1 Speed (swing phase is nearly torque-free)

The swing load on the knee is the shank's weight and inertia plus the passive spring assist. Shank 0.319 kg (repo value, `sim/unit1_sim.py`; the heavier STS3250 ankles add about 39 g, not applied), link 110 mm × s, inertia m·L²/3 = 1.29–2.17 × 10⁻³ kg·m², gravity at a horizontal shank 0.17–0.22 N·m, plus an **illustrative** acceleration to 292.7°/s in 0.1 s (assumption, TBD against the sim). The spring assist opposes flexion; it is counted at 68° of flexion (worst case): 0.30 N·m for the existing assist (sized for the MX-64AT) on the XM540-W270-T and MX-64AT rows, and 25 % of the servo's own continuous rating (20 % of stall) for the other two. Loaded speed uses a first-order linear torque-speed model, not a ROBOTIS curve.

| Knee servo | No-load at 11.5 V | Loaded in swing (S / HD) | × human mean 292.7 | × human mean + 1 SD 330.4 | × dynamic bar S / M / L, HD (no-load) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| XM540-W270-T (current) | 173°/s (28.9 rpm) | 164 / 162°/s | **0.55–0.56** | 0.49–0.50 | 0.30 / 0.32 / 0.34 |
| XM540-W150-T | 308°/s (51.3 rpm) | 282 / 277°/s | 0.95–0.96 | 0.84–0.85 | 0.53 / 0.57 / 0.61 |
| XH540-W150-T | 407°/s (67.8 rpm) | 372 / 365°/s | **1.25–1.27** | 1.10–1.13 | 0.71 / 0.76 / 0.80 |
| MX-64AT | 361°/s (60.2 rpm) | 328 / 321°/s | 1.10–1.12 | 0.97–0.99 | 0.63 / 0.67 / 0.72 |

**Against the hard (scaled) target, per size.** Loaded speed is the first-order estimate above, with the first assist counted at 68° (0.365 / 0.371 / 0.377 / 0.391 N·m; total swing load 0.60 / 0.66 / 0.71 / 0.73 N·m). The second spring of section 9.6 adds nothing below its engagement angle, so these swing figures do not change (toe-off is at about 47.6°).

| Quantity | S | M | L | HD |
| :--- | :--- | :--- | :--- | :--- |
| Robot height | 449 mm | 516 mm | 584 mm | 584 mm |
| **Scaled target** (292.7 × √(1740 ÷ height)) | **576°/s** (96.0 rpm) | **537°/s** (89.6 rpm) | **505°/s** (84.2 rpm) | **505°/s** (84.2 rpm) |
| XH540-W150-T no-load at 11.5 V | 407°/s | 407°/s | 407°/s | 407°/s |
| XH540-W150-T loaded in swing | 372°/s | 369°/s | 366°/s | 365°/s |
| **Ratio to target, loaded** | **0.65** | **0.69** | **0.72** | **0.72** |
| Ratio to target, no-load | 0.71 | 0.76 | 0.81 | 0.81 |
| Shortfall, loaded | 35 % | 31 % | 28 % | 28 % |
| Ratio to the absolute mean (context), loaded | 1.27 | 1.26 | 1.25 | 1.25 |
| No-load speed an actuator would need to reach the target at this swing load, with at least 7.1 N·m stall (first-order) | 630°/s (105 rpm) | 592°/s (98.7 rpm) | 562°/s (93.6 rpm) | 563°/s (93.8 rpm) |

**Statement of result: the XH540-W150-T does not meet the scaled speed target at any size.** The best size is L and HD at 0.72 of the bar. The XH540-W150-T at 14.8 V (86 rpm, 8.5 N·m) would reach 479 / 476 / 473 / 472°/s loaded, 0.83 / 0.89 / 0.94 / 0.93 of the bar: still short, and the 4S pack cannot hold 14.8 V (section 5 notes).

The 2026-12-09 switch from the MX-64AT to the XM540-W270-T cut knee speed from 361°/s to 173°/s; the MX-64AT knee would have cleared the absolute mean (not mean + 1 SD).

### 4.2 Range of motion

| Item | Human | Robot | Result |
| :--- | :--- | :--- | :--- |
| Knee flexion in swing | 54–68° | 135° ROM in the CAD geometry check (`docs/SIM_RESULTS.md` section 4, `cad/femur_knee.scad`) | passes by CAD; unverified on hardware |
| Loading-response flexion | about 15° | reachable (static stance is 17–30°) | passes |
| Maximum human knee flexion | **TBD** | 135° | open |

So the "straighter stance misses knee bend" worry in `docs/DECISIONS.md` is not supported for walking: the stance is a hold pose, and the dynamic bend range is the CAD ROM. What remains is the torque to hold deep bends (4.3).

### 4.3 Torque and holds, per size (high-end mass; repo static model)

Model: the repo's `knee_torque` (`sim/unit1_sim.py`): CoM over the ankle, knee offset L·sin(θ/2), shank weight at mid-shank. Masses are the current high ends (S 12.26, M 13.47, L 15.09, HD 16.33 kg, `docs/SYSTEMS_SPEC.md` section 12). Stall margins use the 12 V stall torque; the repo's pass line is 1.5×.

| Case (N·m) | S | M | L | HD |
| :--- | :--- | :--- | :--- | :--- |
| Loading response: one leg, 15°, 1.2 body weight | 2.05 | 2.59 | 3.29 | 3.56 |
| Stance hold, one leg, configured stance flexion (29.95° / 24° / 19° / 17°) | 3.37 | 3.43 | 3.46 | 3.35 |
| Stance hold, two legs | 1.66 | 1.70 | 1.71 | 1.66 |
| Bend to 60°, two legs | 3.22 | 4.08 | 5.18 | 5.61 |
| Bend to 90°, two legs | 4.55 | 5.77 | 7.32 | 7.94 |

Stall margin on the **90° two-leg bend** (the binding case; bending to the floor and sit-to-stand are Intermediate-tier movements):

| Knee servo | S | M | L | HD |
| :--- | :--- | :--- | :--- | :--- |
| XM540-W270-T (current) | 2.33× | 1.84× | 1.45× | 1.34× |
| XM540-W150-T | 1.60× | 1.27× | 1.00× | 0.92× |
| XH540-W150-T, no assist | 1.56× | 1.23× | 0.97× | 0.89× |
| XH540-W150-T, with the re-sized soft assist (section 9.4) | 1.70× | 1.32× | 1.02× | 0.94× |
| MX-64AT | 1.32× | 1.04× | 0.82× | 0.76× |

For the XH540-W150-T with the re-sized assist, the 60° two-leg bend margin is 2.48× / 1.91× / 1.48× / 1.36×; the deepest two-leg bend that keeps 1.5× *without a second spring* is 59° at L and 54° at HD (S and M pass 60° with room). Craig's decision (10:26 PM PT) is to keep the 90° bend at every size and add a second spring instead of capping the bend (section 9.6). Loading response and one-leg stance holds pass with at least 2.0× stall margin at every size (XH540-W150-T: 3.47× / 2.74× / 2.16× / 2.00× in loading response). A one-leg bend to 90° (not in the test plan) needs 9.2–16.0 N·m and fails for every single-servo option at every size.

**Continuous hold (two legs).** The figures are the continuous rating divided by the two-leg hold torque per knee: 1.00 or more passes; below 1.00 the hold exceeds the rating. The repo's rule is continuous = 20 % of stall (ROBOTIS America estimate; open-air). At the configured stance, no spring:

| Knee servo | Continuous rating | S | M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- |
| XM540-W270-T | 2.12 N·m | 1.27× | 1.25× | 1.24× | 1.28× |
| XH540-W150-T | 1.42 N·m | 0.85× | 0.84× | 0.83× | 0.86× |

The stance flexion at which the XH540-W150-T two-leg hold equals the continuous rating without a spring is **S 25.4°, M 20.0°, L 15.7°, HD 14.5°** (configured 29.95° / 24° / 19° / 17°). With the re-sized assist carrying 0.355 N·m at the stance flexion, the continuous rating exceeds the hold at the configured stance by only 1.08× / 1.06× / 1.05× / 1.09× (the one-leg stall margin is 2.4× / 2.3× / 2.3× / 2.4×), and at the straighter stance (S 25.0°, M 20.0°, L 15.5°, HD 14.5°) the same ratio is 1.37× / 1.34× / 1.36× / 1.34× with the assist and 1.00–1.02× without. Which stance to use is open (section 9.5).

## 5. Options

Cost deltas are per robot (two knees) against the totals in main at 2cbcdf1, before the swap (main at ebd3993 now carries option D's totals) (S $10,318.88, M $10,363.78, L $10,494.44, HD $10,787.59; ceiling $15,000). Mass is against the current high ends (cap 60 lb, 27.2 kg). Branch figures are the stall-sum bounds of `docs/SYSTEMS_SPEC.md` section 11: hip/knee branch 15.2 A on a 20 A converter and 20 A fuse; 12 V rail 68.2 A; battery side 114.79 A against the 125 A main fuse.

| # | Option | Knee speed, 11.5 V no-load | Stall torque | 90° bend margin S / M / L / HD | Mass Δ | Cost Δ and new totals | Hip/knee branch; battery side | CAD | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| A | Keep XM540-W270-T | 173°/s (0.59×) | 10.6 N·m | 2.33 / 1.84 / 1.45 / 1.34× | 0 | $0 | 15.2 A; 114.8 A | none | fails the speed bar |
| B | Back to MX-64AT knees | 361°/s (1.23×) | 6.0 N·m | 1.32 / 1.04 / 0.82 / 0.76× | −60 g | −$115.00 (robotis.us price) or −$225.98 (repo snapshot); S $10,203.88 / M $10,248.78 / L $10,379.44 / HD $10,672.59 on the first basis | 14.9 A; 114.2 A | pocket already sized to it | speed passes the mean only; torque and hold worse than D; stock listed sold out |
| C | XM540-W150-T | 308°/s (1.05×) | 7.3 N·m | 1.60 / 1.27 / 1.00 / 0.92× | 0 | $0 | 15.2 A; 114.8 A | none (same envelope) | misses the mean once loaded (0.95–0.96×) |
| D | XH540-W150-T | 407°/s (1.39×) | 7.1 N·m | 1.56 / 1.23 / 0.97 / 0.89× | 0 | +$276.00; S $10,594.88 / M $10,639.78 / L $10,770.44 / HD $11,063.59 | 15.7 A; 115.85 A (7.3 % under the fuse) | none beyond the open knee-pocket item | meets the absolute speed bar (now context only); **0.65–0.72 of the scaled hard target**; deep-bend margin falls at L and HD |
| E | Two XH540-W150-T per knee in Dynamixel Dual Mode | 407°/s | 14.2 N·m (ideal) | 3.12 / 2.46 / 1.94 / 1.79× | +330 g; high ends S 12.59, M 13.80, L 15.42, HD 16.66 kg (all under the 27.2 kg cap) | +$1,517.78, plus a converter ($43.89 BOM stand-in) and a sync cable (TBD); S $11,836.66 to HD $12,305.37 before those | 20.6 A, **over the 20 A converter and fuse**; 126.3 A, **over the 125 A fuse** | second pocket per knee, femur redesign | solves torque and the absolute speed bar; breaks the power architecture (20 A branch and 125 A fuse); does not reach the scaled bar either |
| F | 2:1 step-up belt on the XM540-W270-T (goBILDA 5 mm HTD 48T and 24T pulleys, $12.99 each; belts $4.79–$10.29) | 347°/s (1.18×) | 5.3 N·m ideal | 1.16 / 0.92 / 0.72 / 0.67× | TBD | about +$62 to +$73 for pulleys and belts, plus bearing blocks (TBD) | 15.2 A; 114.8 A | major: 76.4 mm pulley against a 22 mm bone; the 40 N radial load rating at the horn is exceeded at 90° bends (49–90 N on a 38.2 mm radius) | rejected |
| G | Parallel spring assist (extend `cad/knee_assist.scad`) | none | adds torque only | adds the assist torque | TBD | spring TBD (not in `docs/BOM.md`) | none | assist drum and anchor | complement only |
| H | Stance geometry change | none | none | none | 0 | $0 | none | firmware target only | cannot close a speed gap; sets only the hold margin |
| I | **D + re-sized spring assist (G) + second spring past 60° (section 9.6); stance candidate open (section 9.5)** | 407°/s (1.39× the absolute mean; 0.71–0.81 of the scaled bar), 365–372°/s loaded (0.65–0.72 of the scaled bar) | 7.1 N·m | 1.70 / 1.32 / 1.02 / 0.94× with the first assist only; 1.70 / 1.50 / 1.50 / 1.50× at 90° with the second spring (60°: 2.48 / 1.94 / 1.58 / 1.55×) | 0 | +$276.00 plus spring TBD; S $10,594.88 / M $10,639.78 / L $10,770.44 / HD $11,063.59 | 15.7 A; 115.85 A | assist parts (second stage drawn in `cad/knee_assist.scad`) | **approved by Craig; known gap against the scaled speed target** |

Notes.

- D replaces two $482.89 servos with two $620.89 servos: $138.00 each. Battery-side bound, using the repo formula (12 V rail × 11.5 V + 6 V rail × 6.0 V + SBC) ÷ 0.9 ÷ 12 V: 114.79 A now, 115.85 A with D (the 100 A firmware limit and the 135 A board requirement are not affected).
- A single stiff spring that also rescued deep bends (about 2–3 N·m of assist at 90°) would put well over 1 N·m against knee flexion at 68° and cut swing speed to about the human mean, so it was rejected. Craig's decision is a **second spring stage that engages only past 60°**, which adds no torque below that angle (section 9.6).
- E uses the ROBOTIS Dual Mode described in the e-Manual (two servos on one joint, the slave driven by the master's PWM over a sync cable). Its stall torque is the ideal doubling.
- F pulley diameters are 5 mm × teeth ÷ π. The belt-tension figure uses the tangential force on the 38.2 mm servo pulley.
- For the scaled hard target (505–576°/s) **no option in this table passes**. At 14.8 V the XH540-W150-T reaches 86 rpm (516°/s) no-load, which clears L and HD only unloaded (472°/s loaded, 0.93×); the 4S pack and a buck converter cannot hold 14.8 V across the pack's 12.5–16.8 V range, and the OVP is set at 12.0 V. The actuator classes that could reach the bar, with their sourced specs, are in section 10; none is priced into this table.

## 6. Recommendation, known gap and open items

**Option I, approved by Craig (10:17 PM PT) and kept after the 10:26 PM PT decisions: XH540-W150-T on both knees, the knee spring assist re-sized for it, plus the second spring stage of section 9.6.**

1. It is the fastest single-servo option that fits the existing envelope, power branch and bus: 407°/s no-load, 365–372°/s loaded. It clears the *absolute* human mean (1.25–1.27×) but **not the scaled hard target** (0.65–0.72×). It is kept because it is the best part available now and is already approved.
2. It is a drop-in: the same 33.5 × 58.5 × 44 mm envelope and 165 g as the XM540-W270-T (section 9), so mass and CAD are unchanged apart from the knee-pocket item already open.
3. It costs $276.00 per robot, leaving at least $3,936.41 under the $15,000 ceiling, and adds 0.5 A per knee: the hip/knee branch goes from 15.2 A to 15.7 A on its 20 A converter.
4. The torque it gives up is covered where it matters for walking (at least 2.0× stall in loading response and stance). Deep two-leg bends reach 90° at 1.5× only with the second spring (section 9.6).

**Known gap (logged against the hard target):** knee speed is 0.65 / 0.69 / 0.72 / 0.72 of the scaled bar at S / M / L / HD (loaded, estimate). Closing it takes a different actuator class (section 10); until that decision, tests should score knee speed against the scaled bar and report this gap rather than pass it.

### Needs Craig's OK (design decisions only)

1. **DESIGN: the knee speed fix (section 12 recommends one option; section 10 lists the classes).** Three sourced classes reach 505–576°/s at the needed torque (ROBOTIS Dynamixel Y-series YM070-210-R051-RH; CubeMars AK60-6 V1.1 KV140; CubeMars AK70-10 KV100), but all need 24 V (or 24/48 V), a new femur pocket and, for the CubeMars parts, a CAN bus. Whether to take that departure from the 12 V Dynamixel architecture, and when, is Craig's call. Prices not read are TBD.
2. **DESIGN: L and HD second-spring engagement angles (56° and 52°, earlier than the 60° Craig named).** HD's two-leg margin is 1.36× at 60°, so a spring that engages at 60° cannot keep 1.5× from 54°. L has the same problem to a smaller degree (1.48× at 60° with the first assist only). The spec uses **60° at M, 56° at L and 52° at HD**, so the margin stays at or above 1.5× from engagement to 90°. Alternatives for HD: engage HD at 60° and accept 1.36× between 54° and 60°, or enlarge the first assist at HD. Which?
3. **DESIGN: flexion beyond 100° with the second spring.** Without a stop, the second spring still pulls at 135° (unloaded hold 1.96 / 5.45 / 6.49 N·m at M / L / HD including the first assist, which is 1.30× stall at L and 1.09× at HD). The spec limits spring-assisted flexion to 100° (a stop or a firmware limit). Does the test plan need loaded or held flexion beyond 100° (full kneel, sit)? If so, a release for the second stage is a new design item.
4. **DESIGN: L knee pin.** The 5/16 in pin has 1.42× yield margin at the current L mass (15.09 kg) and the 3 × weight rule; adding the second-spring cord load arithmetically takes it to 0.91× (M 1.48×, HD 1.49×, S unchanged). A deep bend is not a 3 × weight landing, so the real combination is TBD, but the L pin needs a decision (3/8 in as at HD, or a sim check at the combined load).
5. **DESIGN: stance candidate** (section 9.5): configured or straighter; the sim job is comparing them.

### For the fabricator (not Craig's items)

See section 11: XH540-W150-T stock and ordering, the hole-drawing download, both springs (including the **second spring, TBD, for the fabricator to source to the section 9.6 spec**), the dowel and drum 2 material, and the bench measurements.

## 7. Before purchase and in the sim

1. Bench-measure speed against load on one XH540-W150-T and one XM540-W270-T at 11.5 V (the no-load figures here are interpolated datasheet values; the procedure is **TBD** and belongs in `docs/BENCH_PROCEDURES.md`).
2. Feed these torque-speed lines into the human-motion simulation tiers (Basic, Intermediate, Challenging) and replace the illustrative 0.1 s swing acceleration with the simulated value.
3. Fetch the three missing human numbers (peak terminal-swing extension velocity, stride and stance time, deep-bend maximum flexion) from the public datasets.
4. Re-run the knee-pin check with the second-spring cord load (section 9.6) and the sim's deep-bend case at the final spring rates.
5. Procurement and drawing items (XH540 mounting pattern, springs) are the fabricator's: section 11.

## 8. Method and sources

- Speed at 11.5 V: v = v₁₁.₁ + (v₁₂ − v₁₁.₁) × (11.5 − 11.1) ÷ 0.9. Loaded speed: v × (1 − load torque ÷ stall torque).
- Static knee torque: x = L·sin(θ/2) with L = 110 mm × s; torque = x × (F − m_shank ÷ 2); F = m·g (one leg) or m·g ÷ 2 (two legs), times 1.2 in loading response. Checked against `knee_torque` in `sim/unit1_sim.py` (2.80 N·m at S, 29.95°, one leg).
- Branch bound: 15.2 A = 2.3 + 4.4 + 4.1 + 4.4 A (`docs/SYSTEMS_SPEC.md` section 11); D changes the last term to 4.9 A.
- ROBOTIS e-Manual: emanual.robotis.com/docs/en/dxl/x/xm540-w270/, xm540-w150/, xh540-w150/, and dxl/mx/mx-64/. Prices: robotis.us/products/dynamixel-xm540-w150-t, dynamixel-xh540-w150-t, dynamixel-xm540-w270-t, dynamixel-mx-64at (product data, 2026-12-09). Pulleys and belts: goBILDA 5mm HTD Timing Pulleys and ServoCity 5mm HTD Timing Belts pages (2026-12-09).
- Gait data: Hameau S. et al., The Knee 2025 (S0968-0160(25)00315-1); Mentiplay B.F. et al., Gait Posture 2018, PMID 30558929; Bohannon R.W., Age Ageing 1997, PMID 9143432; J Phys Ther Sci 2015, PMC4339165; Sci Rep 2024 (s41598-024-71083-1) Table 3; Radboud University repository paper "Towards a precision rehabilitation approach for post-stroke stiff knee gait"; AAPMR KnowledgeNow "Biomechanics of Normal Gait"; PubMed 11415629; Fukuchi C.A., Fukuchi R.K., Duarte M., PeerJ 2018 (PMC5922232). Perry and Winter textbooks were not available this run; the numbers above come from the papers listed.

## 9. Implementation spec for the approved option

### 9.1 Part

| Item | Value | Source |
| :--- | :--- | :--- |
| Part | ROBOTIS DYNAMIXEL **XH540-W150-T** (TTL), SKU 902-0140-000, quantity 2 (both knees); hip roll stays XM540-W270-T | robotis.us product page |
| Price | $620.89 each ($138.00 above the XM540-W270-T's $482.89); +$276.00 per robot | https://robotis.us/products/dynamixel-xh540-w150-t (product data 2026-12-09; stock not confirmed) |
| e-Manual | https://emanual.robotis.com/docs/en/dxl/x/xh540-w150/ | fetched 2026-12-09 |
| Electrical | 10.0–14.8 V (12.0 V recommended); stall 7.1 N·m at 12.0 V, 4.9 A; no-load 70 rpm at 12.0 V, 66 rpm at 11.1 V; standby 40 mA; Current Limit register 38 | e-Manual |

### 9.2 Against the XM540-W270-T

| Item | XM540-W270-T | XH540-W150-T |
| :--- | :--- | :--- |
| Envelope (W × H × D) | 33.5 × 58.5 × 44 mm | 33.5 × 58.5 × 44 mm (same) |
| Mass | 165 g | 165 g (same) |
| Gear ratio | 272.5 : 1 | 152.3 : 1 |
| Stall at 12 V | 10.6 N·m, 4.4 A | 7.1 N·m, 4.9 A |
| No-load at 12 V | 30 rpm | 70 rpm |
| Housing | metal front and middle, plastic back | same; connector and bus the same TTL half-duplex |

**Hole pattern:** ROBOTIS publishes one shared drawing file for the XM540, XH540 and XD540 families (`XM,H,D-540.N101.I101`, the same download for both e-Manual pages) and one shared moment-of-inertia file, so the housing and mounting points are the same family. The drawing download returned HTTP 500 on 2026-12-09 (the same failure as the MX-64 drawing in `docs/BOM.md` section 7), so the **hole coordinates are TBD, for the fabricator** (download the drawing when the ROBOTIS site is back): not read here. Mount the XH540 wherever the XM540 pocket and adapter plate are finalised (`docs/POLISH_NOTES.md` knee-pocket item).

### 9.3 Currents

| Quantity | Now | With two XH540-W150-T knees |
| :--- | :--- | :--- |
| Each hip/knee branch stall-sum bound | 15.2 A (2.3 + 4.4 + 4.1 + 4.4) | **15.7 A** (2.3 + 4.4 + 4.1 + 4.9), on a 20 A converter and 20 A fuse (4.3 A headroom) |
| 12 V rail bound | 68.2 A | **69.2 A** |
| Battery-side bound (12 V × 11.5 V + 6 V rail × 6.0 V + SBC 4.2 A × 12 V, ÷ 0.9 ÷ 12 V) | 114.79 A | **115.85 A**, 7.3 % under the 125 A main fuse; under the 135 A board requirement |
| Wire and fuses | 8 AWG, 20 A | unchanged |

### 9.4 Spring-assist sizing (replaces the MX-64AT sizing in `cad/knee_assist.scad`)

Rule (unchanged from `docs/SIM_RESULTS.md` section 1): the assist carries 25 % of the servo's continuous rating at the stance flexion, on a constant-radius cord drum (radius 0.4 × bone depth), extension spring in series with the cord. Continuous = 20 % of stall (repo rule): 0.2 × 7.1 = 1.42 N·m, so the assist is **0.355 N·m = 3.62 kg·cm** (was 3.06 kg·cm for the MX-64AT). Spring rate stays the repo's assumption of 0.2 N/mm (**spring part TBD**; none is sourced or in the BOM).

| Size | Drum radius | Stance flexion | Cord tension at stance | Preload, straight knee | Torque at 0° / 68° / 90° / 135° | Stretch at 135° | Cord tension at 135° |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 8.8 mm | 29.95° | 40.3 N | 39.4 N | 0.347 / 0.365 / 0.371 / 0.383 N·m | 20.7 mm | 43.6 N |
| M | 10.1 mm | 24.0° | 35.1 N | 34.2 N | 0.346 / 0.371 / 0.379 / 0.395 N·m | 23.8 mm | 39.0 N |
| L | 11.4 mm | 19.0° | 31.0 N | 30.3 N | 0.346 / 0.377 / 0.387 / 0.408 N·m | 27.0 mm | 35.7 N |
| HD | 14.3 mm | 17.0° | 24.8 N | 24.0 N | 0.343 / 0.391 / 0.407 / 0.439 N·m | 33.7 mm | 30.7 N |

Spring requirement for each size: rate about 0.2 N/mm (assumed), initial tension at or above the preload shown, working load up to the 135° tension shown, travel at least the stretch shown. The drum radii are the values in `cad/knee_assist.scad` (HD uses the 1.25 bar-depth factor). The assist also loads the servo in flexed holds by 0.34–0.44 N·m (flagged in `docs/SIM_RESULTS.md` section 1 for the MX-64AT) and opposes flexion in swing, which is already counted in section 4.1.

### 9.5 Stance candidates (open; firmware target `firmware/include/config.h`, not changed here)

Craig has left the stance strategy open, and the sim job is comparing the two. Both candidates stay here so the standing test stance spec can use either. At the current masses the XH540-W150-T two-leg hold equals its continuous rating (no spring) at 25.4° / 20.0° / 15.7° / 14.5° (S / M / L / HD). Floored to 0.5° as the repo's `stance_flex_for` does, the straighter targets are:

| Size | Candidate A: configured flexion, STANCE_Y | Candidate B: straighter flexion | Candidate B STANCE_Y (x = −15 mm × s) | Continuous rating ÷ two-leg hold, A with assist | Continuous rating ÷ two-leg hold, B (no assist / with assist) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S | 29.95°, −212.0 mm | 25.0° | −214.3 mm | 1.08× | 1.02× / 1.37× |
| M | 24.0°, −246.9 mm | 20.0° | −248.6 mm | 1.06× | 1.00× / 1.34× |
| L | 19.0°, −281.4 mm | 15.5° | −282.7 mm | 1.05× | 1.02× / 1.36× |
| HD | 17.0°, −282.2 mm | 14.5° | −283.0 mm | 1.09× | 1.00× / 1.34× |

Trade-off, as estimates: candidate A has the continuous rating only 1.05–1.09× above the hold with the assist (one-leg stall margin 2.3–2.4×, so a stand is safe but thermally marginal for unlimited holds); candidate B has 1.34–1.37×, at the cost of 2.5–5° less flexion available for balance trim. The link lengths do not change in either; only the target height does (+2.3, +1.7, +1.3 and +0.8 mm). The second spring does not act at either stance (it engages at 52–60°). Candidate B at L is 15.5° rather than the 16.0° of the first version, because the L mass rose to 15.09 kg. The Y values are computed from the two-link geometry in `firmware/include/config.h` (links 110 mm × s) and are not checked on hardware.

### 9.6 Second assist spring: deep-bend stage (design spec; estimates)

**Purpose.** Keep the two-leg 90° bend at every size with at least 1.5× stall margin (stall 7.1 N·m, so the servo may carry at most 4.73 N·m) at the current high-end masses. The first assist (section 9.4) carries only 0.37–0.41 N·m at 90°, and the servo alone gives 1.70 / 1.32 / 1.04 / 0.94×.

**Mechanism: lost-motion dog on a second, free-turning drum.** Drum 2 turns freely on the knee pin beside the main (tibia-fixed) drum, with its own cord and its own spring on a second femur anchor. A steel dowel in the main drum, at 0.75 of the drum radius and at 180°, picks up a lug on drum 2 once the knee reaches the engagement angle; below it the dowel moves in free space and drum 2 rests on a femur-side stop. Torque from stage 2 is therefore zero below the engagement angle, then rises linearly with flexion (constant moment arm, same rule as stage 1, no over-center). It is drawn as `drum2` and `assembly2` in `cad/knee_assist.scad` (variant S is drawn for completeness only). The rest stop, the second cord anchor and the second spring are not drawn. The axial stack is 6 + 3 + 6 = 15 mm; whether it fits the clevis slot beside the tibia tongue is **TBD** (the tibia is not drawn). The flexion direction sign of the lug is set for the CAD convention and must be checked at assembly.

**Required stage-2 torque** (two legs, 90°): torque the servo would otherwise carry, less 4.73 N·m, less the stage-1 torque at 90°.

| Item | S | M | L | HD |
| :--- | :--- | :--- | :--- | :--- |
| Load torque at 90°, two legs | 4.55 N·m | 5.77 N·m | 7.32 N·m | 7.94 N·m |
| Stage-1 torque at 90° | 0.371 | 0.379 | 0.387 | 0.407 |
| **Stage-2 torque needed at 90°** | **none** (1.70× without) | **0.66 N·m** | **2.20 N·m** | **2.81 N·m** |
| Drum radius (as stage 1) | 8.8 mm | 10.1 mm | 11.4 mm | 14.3 mm |
| **Engagement angle** | n/a | **60°** | **56°** (60° leaves 1.48× at 59–60°) | **52°** (60° leaves 1.36× at 54–60°; section 6, item 2) |
| **Spring rate at the cord** | n/a | **11.3 N/mm** | **27.6 N/mm** | **20.2 N/mm** |
| **Preload at engagement** (cord just taut; estimate, a choice) | n/a | 5 N | 5 N | 5 N |
| **Travel**, engagement to 90° / to the 100° stop | n/a | 5.3 / 7.1 mm | 6.8 / 8.8 mm | 9.5 / 12.0 mm |
| **Working load at 90° / at the 100° stop** | n/a | 65 / 85 N | 193 / 248 N | 196 / 247 N |
| Load if the knee is driven to 135° with no stop (travel) | n/a | 155 N (13.2 mm) | 441 N (15.8 mm) | 423 N (20.7 mm) |
| Stage-2 torque at 90° / at 100° | n/a | 0.66 / 0.86 N·m | 2.20 / 2.83 N·m | 2.81 / 3.53 N·m |
| Torque step when the dog engages (5 N × radius) | n/a | 0.051 N·m | 0.057 N·m | 0.071 N·m |
| Minimum 2-leg margin from engagement to 90° | n/a | 1.50× | 1.50× | 1.50× |
| Margin just below engagement (stage 1 only) | n/a | 1.94× at 60° | 1.61× at 56° | 1.59× at 52° |

The rate and the 5 N preload are the rule "torque = radius × (preload + rate × radius × (angle − engagement))", with the rate solved so the margin stays at or above 1.5× at every degree from engagement to 90° (a linear spring on a near-linear load curve dips to 1.49× if sized only to the 90° point, so the rate is the solved one). All values are estimates from the repo's static model and the first-order assumptions of this document. **The physical spring is TBD, for the fabricator to source to this spec**; the rates are high (11–30 N/mm over 5–12 mm of travel), so an extension spring of the stage-1 type is unlikely to fit and the form (compression cartridge, stacked disc springs, or a short stiff extension spring) is the fabricator's choice. Spring and cord must be rated for at least the 100° stop load with margin; the fabricator sets the margin.

**Effect on the first assist: none.** Stage 1 keeps its cord, drum and spring, and its torque (0.35–0.41 N·m) is unchanged at every angle; the stages add. The stance (17–30°, section 9.5) is below both engagement angles, so the stance, the continuous-hold figures and the one-leg stall margins are unchanged.

**Effect on swing speed: none below the engagement angle, which is the required condition.** Toe-off flexion is about 47.6° (published, section 2.1), below 60° (M), 56° (L) and 52° (HD); the knee's peak swing speed happens there. Above engagement stage 2 does oppose flexion: at 68° it adds 0.21 / 0.81 / 1.22 N·m (M / L / HD), which would cut the loaded speed there to about 357 / 320 / 295°/s if the knee still had to move quickly at 68° (0.67 / 0.63 / 0.58 of the scaled bar). The peak swing flexion is 54–68° at low velocity, so the effect on the peak-speed figure of section 4.1 is none, but HD (52°) is the case to watch in the simulation.

**Checks left open (TBD, estimates not verified):**

- **Dog loads.** At the dowel (0.75 × drum radius) the tangential force at the 100° stop is about 113 N (M), 330 N (L) and 329 N (HD). A 3 mm steel dowel in a 1.4 mm seat reaches about 186–187 N/mm² in bending at L and HD (lever 1.5 mm, estimate), and a printed 4 × 3 mm lug sees about 27–28 N/mm² bearing. Drum 2 and its lug should be metal and the dowel seat deepened; the material and heat treatment are the fabricator's.
- **Knee pin.** The cord pulls on the pin at up to the stop load. Added arithmetically to the 3 × weight pin load, the 5/16 in L pin falls from 1.42× to 0.91× yield margin (M 1.80× to 1.48×, HD 2.25× to 1.49×, S 2.28× unchanged; these use the 100° stop loads). A deep bend is not a landing, so this is conservative, but L needs a decision (section 6, item 4).
- **Drum screws and cord.** The two M2 screws on the tibia tongue and the cord are loaded by stage 1 only; stage 2 loads the dowel, drum 2 and its cord. Cord rating TBD.
- **Hold at depth.** With no stop, the spring torque at 135° on an unloaded leg is 1.57 / 5.04 / 6.05 N·m (M / L / HD) plus 0.40–0.44 N·m from stage 1, against a stall of 7.1 N·m (stall margin 3.6× / 1.30× / 1.09×). The spec therefore limits spring-assisted flexion to 100° (a stop on drum 2 or a firmware limit); that is open item 3 in section 6.

## 10. Actuator classes that could reach the scaled speed target (design item for Craig)

Target: 505–576°/s (84–96 rpm loaded; about 94–105 rpm no-load, section 4.1), with the torque the knee needs: at least 7.1 N·m stall-equivalent so the springs of section 9.6 stay valid, and the two-leg stance hold of about 1.0–1.1 N·m continuous. Specs below are the vendors' published figures read 2026-12-09; "peak" and "maximum" torques are short-duration ratings, not stall ratings on the repo's rule. Anything not read is TBD. Nothing here is a BOM change.

| Class and part | No-load speed | Torque | Voltage, bus | Mass, size | Reaches the bar? | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **ROBOTIS DYNAMIXEL-Y YM070-210-R051-RH** | 111.3 rpm (668°/s); 106 rpm (637°/s) at 0.73 N·m by the first-order estimate | continuous 8.2 N·m at 39.2 rpm; maximum 16.3 N·m | 24 V, RS-485, Dynamixel protocol | 790 g, Ø70 × 71.1 mm, hollow shaft Ø14 mm | **Yes**, 1.11–1.26× the bar | https://emanual.robotis.com/docs/en/dxl/y/ym070-210-r051-rh/ |
| **CubeMars AK60-6 V1.1 KV140** (quasi-direct drive, 6:1) | 560 rpm at 24 V | rated 3 N·m at 420 rpm; peak 9 N·m | 24 V, CAN | 368 g, Ø79 × 39.5 mm | **Yes**, far above the bar; peak 9 N·m covers 7.1 N·m only for short bursts (thermal TBD) | https://www.cubemars.com/product/ak60-6-v1-1-kv140-robotic-actuator.html ($298.90 on that page) |
| **CubeMars AK70-10 KV100** (10:1) | 240 rpm at 24 V (480 at 48 V) | rated 8.3 N·m at 148 rpm (24 V); peak 24.8 N·m | 24/48 V, CAN | 621 g (vendor table) or 521 g (vendor page; the two sources conflict), Ø89 × 50.25 mm | **Yes**, above the bar | https://www.bldcmotorsource.com/product/robotic-actuators/cubemars-ak70-10-kv100-robotic-actuator.html; https://www.cubemars.com/product/ak70-10-kv100-r-link-cable-package.html; a third-party listing gives $399 (unverified) |
| XH540-W150-T at 14.8 V (current class) | 86 rpm (516°/s) | stall 8.5 N·m | 14.8 V | 165 g, same body | **No**: 472°/s loaded, 0.83–0.94× of the bar | https://emanual.robotis.com/docs/en/dxl/x/xh540-w150/ |
| XD540-T150 (X-series, waterproof) | 70 rpm at 12 V, 86 rpm at 14.8 V | stall 7.1 N·m at 12 V, 8.5 N·m at 14.8 V (same figures as the XH540-W150-T) | 12–14.8 V | 170 g, same body | **No** | https://emanual.robotis.com/docs/en/dxl/x/xd540-t150/ |
| YM080-230-R099-RH | 32.2 rpm | continuous 26.0 N·m; maximum 61.4 N·m | 24 V | 1,200 g, Ø80 × 78.1 mm | **No** (slow) | https://emanual.robotis.com/docs/en/dxl/y/ym080-230-r099-rh/ |
| PH42-020-S300-R | 32.7 rpm | continuous 5.1 N·m | 24 V | 340 g, 42 × 84 × 42 mm | **No** (slow) | https://emanual.robotis.com/docs/en/dxl/p/ph42-020-s300-r/ |

What the three classes that qualify change, as arithmetic from the table (not a design): a 24 V branch is needed, and the 4S pack (12.5–16.8 V) cannot supply 24 V without a boost converter or a different pack (a 6S pack was kept out earlier because it needs a new BMS, charger, fuses and trims, `docs/DECISIONS.md`); each new knee is Ø70–89 mm against the 22 mm bone, so the femur and its pocket are redesigned; knee mass rises by 203 g (AK60-6) to 625 g (YM070) per knee over the 165 g XH540-W150-T; the CubeMars parts use CAN rather than the repo's Dynamixel data lines (the YM070 stays on RS-485). The AK60-6's backlash is listed as 0.55°. Prices for the YM070 were not read (**TBD**), the AK70-10 price is a third-party listing, and no price here is in any total. The speed and torque at the bar for the CubeMars parts come from vendor tables, with no performance graph read (**TBD**, bench).

**The decision for Craig:** whether the known speed gap justifies moving the knee (and the 12 V branch it sits on) to a 24 V class, and which class; the sim job's tier results can inform it. Until then option I stands.

## 11. For the fabricator (sourcing and measurement; not Craig's items)

1. **XH540-W150-T** (SKU 902-0140-000, quantity 2): confirm stock and lead time, and order. The ROBOTIS shop is offline until 2026-12-14 and the product page is ambiguous on stock.
2. **Mounting hole drawing:** download `XM,H,D-540.N101.I101` from ROBOTIS (it returned HTTP 500 on 2026-12-09) and transcribe the hole coordinates; they are TBD here.
3. **First spring (stage 1):** rate about 0.2 N/mm (assumed), preload and travel per size in section 9.4. Spring part TBD.
4. **Second spring (stage 2), new design item:** **TBD, for the fabricator to source to the section 9.6 spec** (rate 11.3 / 27.6 / 20.2 N/mm at M / L / HD; preload about 5 N; travel to the 100° stop 7.1 / 8.8 / 12.0 mm; working load up to 85 / 248 / 247 N). Form, material and vendor are the fabricator's to choose; a second anchor and a rest stop on the femur are not drawn.
5. **Drum 2, lug and dowel material and the seat depth:** metal drum 2 and lug, hardened dowel, deeper seat (section 9.6, dog loads). Cord for both stages.
6. **Bench measurements** (belong in `docs/BENCH_PROCEDURES.md`, procedure TBD): knee speed against load at 11.5 V on one XH540-W150-T (the figures here are interpolated datasheet values); stage-2 torque against angle; the spring-2 engagement angle.
7. **Prices still unread:** the YM070-210-R051-RH and any other section 10 class if Craig takes that path.

## 12. Closing the speed gap: recommended knee actuator change (recommendation for Craig's OK)

Craig's 10:37 PM PT scope: fix the knee speed gap against the scaled target at every size, including the two new sizes HD-S (s ≈ 1.075) and HD-M (s ≈ 1.225), meeting 505–576°/s **loaded** while keeping the torque margins (stance hold, 90° bend with the second spring) and the power-branch bounds. This section is a recommendation: it changes the BOM and the power architecture, so **nothing in `bom/` or `docs/BOM.md` is edited**, and option I (section 6) stays the standing design until Craig decides.

**Placeholder warning.** The size-ladder proposal that defines HD-S and HD-M was not in main when this was written. For those two sizes only the scale factor (s) is Craig's; their masses, link lengths and stance flexion below are **placeholders**: link 110 mm × s, high-end mass interpolated between the S, M and L high ends at that s plus the L-to-HD premium of 1.24 kg (HD-S 14.10 kg, HD-M 15.52 kg), assist drum 0.4 × 1.25 × 22 mm × s, stance flexion interpolated from the configured stances. Rows marked * must be recomputed from the ladder's own numbers. The method is the same as everywhere above (repo static knee model, first-order speed model).

### 12.1 Options considered

| Option | Reaches the bar loaded? | Torque and holds | Power | Cost per robot (two knees) | Mass | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| XH540-W150-T (current, option I) | No: 0.65–0.72 | as sections 4.3 and 9.6 | 12 V, 15.7 A branch | baseline | baseline | known gap |
| X-series at higher voltage (XH540-W150-T at 14.8 V; XH540-V150-T at 24 V: 60 rpm, 6.4 N·m) | No: 0.83–0.94 at 14.8 V; V150 is slower (60 rpm) | similar | needs a 14.8 V or 24 V branch | n/a | n/a | rejected |
| 2:1 step-up belt or gear on an X-series servo | Speed yes (about 2×) | **torque halves** (7.1 to about 3.5 N·m), and the belt load of 49–90 N exceeds the 40 N radial rating at the horn (section 5, option F) | none | about +$62 to +$73 plus bearings | TBD | rejected |
| Spring storage or series elastic stage to supply toe-off speed | Not demonstrated | the swing needs only about 6 W (0.7 N·m at 9 rad/s); the limit is the servo's gear ratio, not energy, so a spring needs a latch and release control and does not raise the servo's speed limit | none | TBD | TBD | rejected: no sourced part, and it does not remove the limit |
| ROBOTIS YM070-210-R051-RH (Dynamixel-Y) | Yes (about 1.1–1.3×) | max 16.3 N·m | 24 V, RS-485 | **$2,748.39 each** (robotis.us; sold out, lead time listed as 4–6 months; robotis.com lists $2,389.90): +$4,255.00 per robot at the US price | 790 g each: +1,250 g | rejected: cost and lead time |
| CubeMars AK70-10 KV100 (10:1 QDD) | Yes | peak 24.8 N·m, rated 8.3 N·m | 24/48 V, CAN | $399 each (third-party listing, unverified): −$443.78 | 521–621 g each (sources conflict): +712 to +912 g | alternative if more than 9 N·m peak is ever needed; larger than the AK60-6 (Ø89 × 50.25 mm) |
| **CubeMars AK60-6 V1.1 KV140 (6:1 QDD, integrated driver board V2.2), 6S pack** | **Yes: 4.3–4.9× the bar** | peak 9 N·m, rated 3 N·m (limited in the driver to about 7.1 N·m so every torque table above carries over) | 24 V class, CAN | **$298.90 each: −$643.98** on the knees | 368 g each: +406 g | **recommended** |

### 12.2 Recommended option: AK60-6 V1.1 KV140 on both knees, a 6S pack, CAN to the knees

**Part.** CubeMars AK60-6 V1.1 KV140 (https://www.cubemars.com/product/ak60-6-v1-1-kv140-robotic-actuator.html; $298.90 on that page; stock TBD). Vendor specs: 6:1 planetary, 24 V, no-load 560 rpm, rated 3 N·m at 420 rpm (6.5 A), peak 9 N·m (22.7 A), Ø79 × 39.5 mm, 368 g, backlash 0.55°, back-drive torque 0.2 N·m, 14-bit single-turn encoder, CAN with MIT and servo modes. The integrated driver (Driver-board V2.2, https://store.cubemars.com/products/driver-board-v2-2): 24 V rated, 28 V maximum, 10 A DC rated, 30 A DC maximum, CAN (the manual's example runs at 1 Mbit/s), UART; a third-party listing says 4–6S supply (not confirmed by the vendor page).

**Why this one.** It is the only sourced class that reaches the bar at every size with the torque margin kept, at a lower cost than the XH540-W150-T, and in the smallest body of the qualifying classes (the AK70-10 is larger and heavier, the YM070 costs $2,748.39 each). It also removes the knee from the 12 V Dynamixel branches and the 12 V converter limit that fixed the speed.

**Per-size specification** (two-leg 90° bend, one-leg stance and the swing load as in sections 4.1 and 4.3; * = placeholder inputs, section 12 preface):

| Item | S | M | L | HD | HD-S* | HD-M* |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Robot height (449 mm × s) | 449 mm | 516 mm | 584 mm | 584 mm | 483 mm | 550 mm |
| **Scaled target** | **576°/s** | **537°/s** | **505°/s** | **505°/s** | **556°/s** | **521°/s** |
| XH540-W150-T loaded, ratio (known gap) | 0.65 | 0.69 | 0.72 | 0.72 | 0.67 | 0.71 |
| Swing load incl. first assist at 68° | 0.60 N·m | 0.66 | 0.71 | 0.73 | 0.64 | 0.70 |
| **AK60-6 loaded, linear model at 24 V** (560 rpm no-load, 420 rpm at 3 N·m) | 3,191°/s | 3,176 | 3,161 | 3,157 | 3,182 | 3,165 |
| **AK60-6 loaded at the 6S cutoff, 18.75 V** (speed scales with voltage) | 2,493°/s = **4.3×** | 2,482 = **4.6×** | 2,469 = **4.9×** | 2,466 = **4.9×** | 2,486 = **4.5×** | 2,473 = **4.8×** |
| Ratio if the driver's speed field is capped at 30 rad/s (1,719°/s, the range in the manual's example code) | 3.0× | 3.2× | 3.4× | 3.4× | 3.1× | 3.3× |
| 90° bend, two legs: load torque (N·m) | 4.55 | 5.77 | 7.32 | 7.94 | 5.65* | 7.10* |
| Driver torque limit | about 7.1 N·m (phase-current limit about 18 A, estimate: 9 N·m ÷ 22.7 A = 0.396 N·m/A) | same | same | same | same | same |
| Second spring (section 9.6) needed at 90° for 1.5× | none (1.70×) | 0.66 N·m, 60° | 2.20 N·m, 56° | 2.81 N·m, 52° | 0.53 N·m, 60° | 1.97 N·m, 60° |
| Second spring rate / preload / travel to 90° / load at 90° | n/a | 11.3 N/mm, 5 N, 5.3 mm, 65 N | 27.6 N/mm, 5 N, 6.8 mm, 193 N | 20.2 N/mm, 5 N, 9.5 mm, 196 N | 6.5 N/mm, 5 N, 6.2 mm, 45 N | 20.1 N/mm, 5 N, 7.1 mm, 146 N |
| Continuous rating (3.0 N·m rated) ÷ two-leg hold at the configured stance, with the first assist | 2.29× | 2.24× | 2.21× | 2.30× | 2.18× | 2.23× |
| Same ratio for the XH540-W150-T (for comparison) | 1.08× | 1.06× | 1.05× | 1.09× | 1.03× | 1.06× |
| Loading response and one-leg stance | stall-margin figures of section 4.3 carry over (at least 2.0×) at the 7.1 N·m limit | | | | | |

Results: the speed gap closes at every size with at least 3× in hand even on the most conservative speed assumption; the 90° bend keeps 1.5× at the 7.1 N·m limit exactly as in section 9.6 (the second spring is still needed at M, L, HD, HD-S and HD-M, with HD-S and HD-M specs re-solved at their placeholder inputs); and the **stance question resolves**: with the rated 3 N·m the configured stance already holds 2.2–2.3× the hold torque, so the straighter-stance candidate (section 9.5) is no longer needed. If the driver limit is raised toward the 9 N·m peak the bend margin rises by up to 1.27× (limited by the power numbers below). The 0.2 N·m back-drive torque and 6:1 ratio mean the knee has **no holding torque with power off**: an emergency stop collapses the knee (the XH540's 152:1 gearbox resists back-driving). That needs a decision (a brake, or a controlled-lowering stop) and is open item 3 below.

**Electrical (estimates; repo bound method).** The AK60-6 needs a 24 V class supply, so the recommendation moves the whole robot to a **6S pack** (25.2 V full, 18.75 V at the 3.125 V/cell cutoff the repo uses for 4S). The existing 12 V and 6 V converters (TDK-Lambda i6A4W020A033V-001-R, 9–53 V input, `docs/BOM.md`) and the DALY 4S–8S BMS (`docs/SYSTEMS_SPEC.md`) accept 6S; the pack, charger and dock do not and are new. The knees run directly from the pack on their own fused branch, off the 12 V converters.

| Quantity | Now (XH540-W150-T, 4S) | With AK60-6 knees, 6S |
| :--- | :--- | :--- |
| Hip branch (12 V converter) stall-sum | 15.7 A (2.3 + 4.4 + 4.1 + 4.9) | **10.8 A** (2.3 + 4.4 + 4.1), 54 % of the 20 A converter |
| 12 V rail bound | 69.2 A | **59.4 A** |
| Knee branch, each (24 V, own fuse) | n/a | rated driver current **10 A DC** (board rating); estimated stall DC current about 2–3 A (copper loss at the 7.1 N·m limit, 1.5 I²R with R = 0.101 Ω per phase, **estimate**, bench TBD); fuse and wire for at least 10 A, size TBD |
| Battery-side bound, repo method (12 V rail × 11.5 V + 6 V rail × 6.0 V + SBC 4.2 A × 12 V + knees, ÷ 0.9, at 1.5 × the repo's 12.0 V = 18.0 V) | 115.85 A at 12.0 V | **99.9 A** at 18.0 V with the 10 A knee bound ((683.1 + 405.0 + 50.4 + 480) ÷ 0.9 ÷ 18.0); 20 % headroom needs a pack of at least 119.9 A (now 139.1 A). Under the 125 A main fuse by 20 % |
| Upper bound if the vendor's 22.7 A peak were all DC | n/a | 137.5 A at 18.0 V: over the 125 A fuse and the 130 A wire. This is not physical at stall (the 22.7 A is a phase current and stall copper loss is about 78 W per knee, estimate), but the vendor does not give a DC stall current, so a bench measurement is required before the 125 A fuse is relied on |
| Peak-torque duty | n/a | rated 3 N·m, peak 9 N·m; thermal time at the 7.1 N·m limit TBD, bench |

**Cost and mass per robot** (before items that are TBD):

| Item | S | M | L | HD |
| :--- | :--- | :--- | :--- | :--- |
| Knee actuators: 2 × $298.90 against 2 × $620.89 | −$643.98 | −$643.98 | −$643.98 | −$643.98 |
| Totals now in main (`docs/BOM.md`) → with the knee change only | $10,594.88 → $9,950.90 | $10,639.78 → $9,995.80 | $10,770.44 → $10,126.46 | $11,063.59 → $10,419.61 |
| Mass: 2 × (368 − 165) g | +406 g | +406 g | +406 g | +406 g |
| High-end mass, to the 27.2 kg (60 lb) cap | 12.67 kg | 13.88 kg | 15.50 kg | 16.74 kg |
| **TBD, not priced:** 6S packs for each size, 6S charger and dock input, knee branch fuse and wire, CAN transceivers and cable, any brake | TBD | TBD | TBD | TBD |

HD-S and HD-M costs and totals depend on the size ladder and are TBD; the knee delta is the same −$643.98.

### 12.3 What changes outside the knee, and what does not

- **Changes:** pack (6S, same Wh per size, packs and discharge ratings TBD); charger and dock; a knee branch with its own fuse; a CAN link from the SBC or the ESP32-S3 to the two knees (the ESP32-S3's CAN controller needs an external transceiver; part TBD) with the existing Dynamixel data lines unchanged for every other joint; the femur: a Ø79 × 39.5 mm drum replaces the 33.5 × 58.5 × 44 mm pocket on a 110 mm link, so `cad/femur_knee.scad` is redrawn and the fit at S is **not verified** (the actuator spans about 72 % of the link length at S); the spring-assist drums (`cad/knee_assist.scad`) move to the AK60-6 output flange.
- **Unchanged:** option I's first spring, the second spring of section 9.6, the torque tables, the 6 V rail, and every joint other than the knees.
- **Firmware:** knee commands move from Dynamixel Protocol 2.0 to the CAN MIT or servo mode; the current gait and stand code is not changed here.

### 12.4 Checks before this is relied on (TBD)

1. **Fit and appearance of a Ø79 mm knee at S and HD-S** (the table above is torque and speed only).
2. **Driver DC current at the 7.1 N·m limit and at stall**, and the thermal time at 7–9 N·m (bench; the vendor gives only phase-current ratings and a 3 N·m rated torque).
3. **Power-off behaviour:** the knee collapses unpowered; decide a brake or a controlled stop (a hardware safety item, not drawn).
4. **Supply range of the driver board** at the 6S cutoff (18.75 V): the vendor page gives 24 V rated and 28 V maximum; the lower limit is not stated (TBD) and a third-party listing says 4–6S.
5. **Speed and the driver speed field:** the 560 rpm and 420 rpm figures are vendor table values; the performance graph was not read; the MIT-mode speed range (±30 rad/s) is from an example in the manual and must be checked for the V2.2 board.
6. **HD-S and HD-M inputs** and the pack discharge rating at 6S for each size (at least 119.9 A under the bound above).
7. Backlash is 0.55° at the actuator (about 1 mm at the foot for a 110 mm link, estimate).

### 12.5 Decision for Craig, and what moves to the fabricator

**Recommend: AK60-6 V1.1 KV140 knees and a 6S pack** (Craig's OK is required because it changes the BOM and the power architecture). The alternative that keeps the current architecture is to stay with the XH540-W150-T and carry the known gap (0.65–0.72 of the bar). Questions for Craig: (1) approve the 6S/AK60-6 change; (2) the power-off knee behaviour (a brake or a controlled stop); (3) the HD-S and HD-M numbers once the size ladder lands.

**For the fabricator, if approved:** buy two AK60-6 V1.1 KV140 (stock TBD) and hold the XH540-W150-T order until Craig decides; source the 6S pack, charger and CAN transceiver; measure the items in 12.4; redraw the knee pocket.
