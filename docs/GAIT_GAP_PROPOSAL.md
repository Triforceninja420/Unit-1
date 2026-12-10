# GAIT_GAP_PROPOSAL.md — closing the human-gait gap at the knee (PROPOSAL, no hardware change)

**Approved by Craig 2026-12-09 10:17 PM PT: option I (XH540-W150-T knees plus the re-sized spring assist). Implementation is a separate change; this document changes no hardware file.**

Written 2026-12-09 against main at commit 2cbcdf1 (after the optimized switch and the 9:55 PM follow-up). The torque numbers use the **current** high-end masses, S 12.26, M 13.47, L 14.81 and HD 16.33 kg (`docs/SYSTEMS_SPEC.md` section 12); the HD figure is already over the 15 kg cap, which is a separate open item, not changed here. Craig's approval above was given on the earlier, lower masses (10.21 to 14.19 kg); at the current masses the knee has less margin, and the two places that changed are the stance trim (section 9.5) and the deep-bend cap (section 6). Nothing in `cad/`, `bom/`, `docs/BOM.md`, `sim/`, `firmware/` or the power files is changed by this document. The knee in main is still the Dynamixel XM540-W270-T and the stance geometry is still as drawn (the deferral in `docs/DECISIONS.md`, "Known limitations and deferred items").

Everything below is an estimate from datasheets, published gait papers and the repo's own static model. Nothing is measured. A value that could not be sourced is marked **TBD**. Prices are robotis.us product-page prices read on 2026-12-09; the ROBOTIS web shop is offline until 2026-12-14, and stock was not confirmed (the product data says available, the page template also carries a Sold out badge, the same ambiguity `docs/BOM.md` section 5 records).

## 1. Summary

- **The gap is speed, not range of motion.** The knee ROM in CAD is 135° (`docs/SIM_RESULTS.md` section 4) against a human walking peak of about 54–68°. The XM540-W270-T knee reaches **173°/s no-load at the 11.5 V branch** (28.9 rpm, interpolated), against a published human knee flexion velocity at toe-off of **292.7°/s** at normal walking speed. That is **59 % of the human mean** (a 41 % shortfall), before any load.
- **If "human" is read dynamically (scaled to the robot's size, section 3), the bar is 505–576°/s** and the XM540-W270-T reaches 30–34 % of it.
- **The straighter stance is not what limits knee bend while walking.** The stance flexion (17–30°, `firmware/include/config.h`) is a static ready pose. Walking uses the full 135° ROM. The stance matters for the continuous-hold rating only (section 4.3).
- **Torque is adequate for walking; deep bends and continuous holds lose margin once speed is bought with torque.** The faster single-servo options give up 31–43 % of the XM540-W270-T stall torque, and at the current masses the XH540-W150-T two-leg stance hold is 0.84–0.86× of its continuous rating without help.
- **Recommendation, approved by Craig: option I** (section 6): XH540-W150-T on both knees (+$276.00 per robot, same envelope and mass, +0.5 A per knee), the knee spring assist re-sized for it, and a straighter stance at every size (flexion S 25.0°, M 20.0°, L 16.0°, HD 14.5°). It meets the absolute human speed bar with 1.25–1.27× margin under load (1.39× no-load). It does **not** meet the dynamically scaled bar; no single X-series servo does.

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

## 3. How "human speed" is read (a decision for Craig)

The criterion does not say whether a 1/4-scale robot must match human joint speeds in absolute terms or at dynamically similar walking.

- **Absolute reading.** The knee must reach the human angular velocity, 292.7°/s. This is the literal wording and the one used for the pass/fail numbers below.
- **Dynamic-similarity (Froude) reading.** Joint angular velocity scales with the square root of body size, so the target is 292.7 × √(1740 mm ÷ robot height): **S 576°/s (96 rpm), M 537°/s (90 rpm), L and HD 505°/s (84 rpm)**. Fukuchi et al. (PeerJ 2018) normalise walking speed by Froude number for the same reason.
- **Why it matters.** At an absolute 1.3 m/s the robot's Froude number (using the stance height, 212–282 mm) is 0.61–0.81. A human with a hip height of about 0.9 m (assumption, TBD) is near 0.2. Matching absolute human walking speed with 220 mm legs is dynamically closer to a run than a walk.

## 4. The gap, quantified

### 4.1 Speed (swing phase is nearly torque-free)

The swing load on the knee is the shank's weight and inertia plus the passive spring assist. Shank 0.319 kg (repo value, `sim/unit1_sim.py`; the heavier STS3250 ankles add about 39 g, not applied), link 110 mm × s, inertia m·L²/3 = 1.29–2.17 × 10⁻³ kg·m², gravity at a horizontal shank 0.17–0.22 N·m, plus an **illustrative** acceleration to 292.7°/s in 0.1 s (assumption, TBD against the sim). The spring assist opposes flexion; it is counted at 68° of flexion (worst case): 0.30 N·m for the existing assist (sized for the MX-64AT) on the XM540-W270-T and MX-64AT rows, and 25 % of the servo's own continuous rating (20 % of stall) for the other two. Loaded speed uses a first-order linear torque-speed model, not a ROBOTIS curve.

| Knee servo | No-load at 11.5 V | Loaded in swing (S / HD) | × human mean 292.7 | × human mean + 1 SD 330.4 | × dynamic bar S / M / L, HD (no-load) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| XM540-W270-T (current) | 173°/s (28.9 rpm) | 164 / 162°/s | **0.55–0.56** | 0.49–0.50 | 0.30 / 0.32 / 0.34 |
| XM540-W150-T | 308°/s (51.3 rpm) | 282 / 277°/s | 0.95–0.96 | 0.84–0.85 | 0.53 / 0.57 / 0.61 |
| XH540-W150-T | 407°/s (67.8 rpm) | 372 / 365°/s | **1.25–1.27** | 1.10–1.13 | 0.71 / 0.76 / 0.80 |
| MX-64AT | 361°/s (60.2 rpm) | 328 / 321°/s | 1.10–1.12 | 0.97–0.99 | 0.63 / 0.67 / 0.72 |

The 2026-12-09 switch from the MX-64AT to the XM540-W270-T cut knee speed from 361°/s to 173°/s; the MX-64AT knee would have cleared the absolute mean (not mean + 1 SD).

### 4.2 Range of motion

| Item | Human | Robot | Result |
| :--- | :--- | :--- | :--- |
| Knee flexion in swing | 54–68° | 135° ROM in the CAD geometry check (`docs/SIM_RESULTS.md` section 4, `cad/femur_knee.scad`) | passes by CAD; unverified on hardware |
| Loading-response flexion | about 15° | reachable (static stance is 17–30°) | passes |
| Maximum human knee flexion | **TBD** | 135° | open |

So the "straighter stance misses knee bend" worry in `docs/DECISIONS.md` is not supported for walking: the stance is a hold pose, and the dynamic bend range is the CAD ROM. What remains is the torque to hold deep bends (4.3).

### 4.3 Torque and holds, per size (high-end mass; repo static model)

Model: the repo's `knee_torque` (`sim/unit1_sim.py`): CoM over the ankle, knee offset L·sin(θ/2), shank weight at mid-shank. Masses are the current high ends (S 12.26, M 13.47, L 14.81, HD 16.33 kg, `docs/SYSTEMS_SPEC.md` section 12). Stall margins use the 12 V stall torque; the repo's pass line is 1.5×.

| Case (N·m) | S | M | L | HD |
| :--- | :--- | :--- | :--- | :--- |
| Loading response: one leg, 15°, 1.2 body weight | 2.05 | 2.59 | 3.22 | 3.56 |
| Stance hold, one leg, configured stance flexion (29.95° / 24° / 19° / 17°) | 3.37 | 3.43 | 3.39 | 3.35 |
| Stance hold, two legs | 1.66 | 1.70 | 1.68 | 1.66 |
| Bend to 60°, two legs | 3.22 | 4.08 | 5.08 | 5.61 |
| Bend to 90°, two legs | 4.55 | 5.77 | 7.18 | 7.94 |

Stall margin on the **90° two-leg bend** (the binding case; bending to the floor and sit-to-stand are Intermediate-tier movements):

| Knee servo | S | M | L | HD |
| :--- | :--- | :--- | :--- | :--- |
| XM540-W270-T (current) | 2.33× | 1.84× | 1.48× | 1.34× |
| XM540-W150-T | 1.60× | 1.27× | 1.02× | 0.92× |
| XH540-W150-T, no assist | 1.56× | 1.23× | 0.99× | 0.89× |
| XH540-W150-T, with the re-sized soft assist (section 9.4) | 1.70× | 1.32× | 1.04× | 0.94× |
| MX-64AT | 1.32× | 1.04× | 0.84× | 0.76× |

For the XH540-W150-T with the re-sized assist, the 60° two-leg bend margin is 2.48× / 1.91× / 1.51× / 1.36×; the deepest two-leg bend that keeps 1.5× is 60° at L and 54° at HD (S and M pass 60° with room). Loading response and one-leg stance holds pass with at least 2.0× stall margin at every size (XH540-W150-T: 3.47× / 2.74× / 2.20× / 2.00× in loading response). A one-leg bend to 90° (not in the test plan) needs 9.2–16.0 N·m and fails for every single-servo option at every size.

**Continuous hold (two legs).** The repo's rule is continuous = 20 % of stall (ROBOTIS America estimate; open-air). At the configured stance, no spring:

| Knee servo | Continuous | S | M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- |
| XM540-W270-T | 2.12 N·m | 1.27× | 1.25× | 1.26× | 1.28× |
| XH540-W150-T | 1.42 N·m | 0.85× | 0.84× | 0.85× | 0.86× |

The stance flexion at which the XH540-W150-T two-leg hold equals the continuous rating without a spring is **S 25.4°, M 20.0°, L 16.0°, HD 14.5°** (configured 29.95° / 24° / 19° / 17°). With the re-sized assist carrying 0.355 N·m at the stance flexion, the hold at the configured stance is only 1.08× / 1.06× / 1.07× / 1.09× of continuous (the one-leg stall margin is 2.4× / 2.3× / 2.3× / 2.4×), and at the trimmed stance (S 25.0°, M 20.0°, L 16.0°, HD 14.5°) it is 1.37× / 1.34× / 1.34× / 1.34× with the assist and 1.00–1.02× without. That is why the stance trim is part of option I.

## 5. Options

Cost deltas are per robot (two knees) against the totals in main at 2cbcdf1 (S $10,318.88, M $10,363.78, L $10,494.44, HD $10,787.59; ceiling $15,000). Mass is against the current high ends (cap 15 kg). Branch figures are the stall-sum bounds of `docs/SYSTEMS_SPEC.md` section 11: hip/knee branch 15.2 A on a 20 A converter and 20 A fuse; 12 V rail 68.2 A; battery side 114.79 A against the 125 A main fuse.

| # | Option | Knee speed, 11.5 V no-load | Stall torque | 90° bend margin S / M / L / HD | Mass Δ | Cost Δ and new totals | Hip/knee branch; battery side | CAD | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| A | Keep XM540-W270-T | 173°/s (0.59×) | 10.6 N·m | 2.33 / 1.84 / 1.48 / 1.34× | 0 | $0 | 15.2 A; 114.8 A | none | fails the speed bar |
| B | Back to MX-64AT knees | 361°/s (1.23×) | 6.0 N·m | 1.32 / 1.04 / 0.84 / 0.76× | −60 g | −$115.00 (robotis.us price) or −$225.98 (repo snapshot); S $10,203.88 / M $10,248.78 / L $10,379.44 / HD $10,672.59 on the first basis | 14.9 A; 114.2 A | pocket already sized to it | speed passes the mean only; torque and hold worse than D; stock listed sold out |
| C | XM540-W150-T | 308°/s (1.05×) | 7.3 N·m | 1.60 / 1.27 / 1.02 / 0.92× | 0 | $0 | 15.2 A; 114.8 A | none (same envelope) | misses the mean once loaded (0.95–0.96×) |
| D | XH540-W150-T | 407°/s (1.39×) | 7.1 N·m | 1.56 / 1.23 / 0.99 / 0.89× | 0 | +$276.00; S $10,594.88 / M $10,639.78 / L $10,770.44 / HD $11,063.59 | 15.7 A; 115.85 A (7.3 % under the fuse) | none beyond the open knee-pocket item | meets the absolute speed bar; deep-bend margin falls at L and HD |
| E | Two XH540-W150-T per knee in Dynamixel Dual Mode | 407°/s | 14.2 N·m (ideal) | 3.12 / 2.46 / 1.98 / 1.79× | +330 g; high ends S 12.59, M 13.80, L 15.14, HD 16.66 kg (L and HD over the cap) | +$1,517.78, plus a converter ($43.89 BOM stand-in) and a sync cable (TBD); S $11,836.66 to HD $12,305.37 before those | 20.6 A, **over the 20 A converter and fuse**; 126.3 A, **over the 125 A fuse** | second pocket per knee, femur redesign | solves speed and torque; breaks the power architecture and the HD mass margin |
| F | 2:1 step-up belt on the XM540-W270-T (goBILDA 5 mm HTD 48T and 24T pulleys, $12.99 each; belts $4.79–$10.29) | 347°/s (1.18×) | 5.3 N·m ideal | 1.16 / 0.92 / 0.74 / 0.67× | TBD | about +$62 to +$73 for pulleys and belts, plus bearing blocks (TBD) | 15.2 A; 114.8 A | major: 76.4 mm pulley against a 22 mm bone; the 40 N radial load rating at the horn is exceeded at 90° bends (49–90 N on a 38.2 mm radius) | rejected |
| G | Parallel spring assist (extend `cad/knee_assist.scad`) | none | adds torque only | adds the assist torque | TBD | spring TBD (not in `docs/BOM.md`) | none | assist drum and anchor | complement only |
| H | Stance geometry change | none | none | none | 0 | $0 | none | firmware target only | cannot close a speed gap; sets only the hold margin |
| I | **D + re-sized spring assist (G) + straighter stance (25.0° / 20.0° / 16.0° / 14.5°)** | 407°/s (1.39×), 365–372°/s loaded (1.25–1.27×) | 7.1 N·m | 1.70 / 1.32 / 1.04 / 0.94× (60°: 2.48 / 1.91 / 1.51 / 1.36×) | 0 | +$276.00 plus spring TBD; S $10,594.88 / M $10,639.78 / L $10,770.44 / HD $11,063.59 | 15.7 A; 115.85 A | assist parts only | **recommended, approved by Craig** |

Notes.

- D replaces two $482.89 servos with two $620.89 servos: $138.00 each. Battery-side bound, using the repo formula (12 V rail × 11.5 V + 6 V rail × 6.0 V + SBC) ÷ 0.9 ÷ 12 V: 114.79 A now, 115.85 A with D (the 100 A firmware limit and the 135 A board requirement are not affected).
- A stiff spring that would also rescue deep bends (the 90° bend at L and HD needs on the order of 2–3 N·m of assist, a rate of roughly 10 N/mm or more; not sized here) would put well over 1 N·m against knee flexion at 68° and cut swing speed to about the human mean, so it is **not** recommended. Cap the deep-bend test (60° at L, 54° at HD) or design an assist that engages only beyond 60° (a lost-motion cord; design TBD).
- E uses the ROBOTIS Dual Mode described in the e-Manual (two servos on one joint, the slave driven by the master's PWM over a sync cable). Its stall torque is the ideal doubling.
- F pulley diameters are 5 mm × teeth ÷ π. The belt-tension figure uses the tangential force on the 38.2 mm servo pulley.
- For the dynamic bar (505–576°/s) **no option in this table passes**. At 14.8 V the XH540-W150-T reaches 86 rpm (516°/s), which would clear L and HD only, but the 4S pack and a buck converter cannot hold 14.8 V across the pack's 12.5–16.8 V range, and the OVP is set at 12.0 V. A higher actuator class (a 24 V Dynamixel, or a field-oriented quasi-direct-drive joint) is outside this repo's power and bus architecture and is **not priced here (TBD)**.

## 6. Recommendation (approved by Craig 2026-12-09 10:17 PM PT)

**Option I: XH540-W150-T on both knees, the knee spring assist re-sized for it, and a straighter stance at every size (flexion 25.0° / 20.0° / 16.0° / 14.5°).**

1. It is the only single-servo option that clears the absolute human speed mean with margin under load (1.25–1.27× the mean, 1.10–1.13× mean plus 1 SD). The XM540-W150-T misses the mean once the assist is counted; the MX-64AT is slower and weaker.
2. It is a drop-in: the same 33.5 × 58.5 × 44 mm envelope and 165 g as the XM540-W270-T (section 9), so mass, HD margin and CAD are unchanged apart from the knee-pocket item already open.
3. It costs $276.00 per robot, leaving at least $3,936.41 under the $15,000 ceiling, and adds 0.5 A per knee: the hip/knee branch goes from 15.2 A to 15.7 A on its 20 A converter.
4. The torque it gives up is covered where it matters for walking (at least 2.0× stall in loading response and stance). Deep two-leg bends keep 1.5× to 90° at no size (S 1.70×, M 1.32×, L 1.04×, HD 0.94×); they keep it to 60° at S, M and L (2.48×, 1.91×, 1.51×) and to 54° at HD.

Still open for Craig:

1. **Which reading of "human speed"** (section 3): absolute (option I passes) or dynamically scaled (nothing here passes; a different actuator class is a separate decision).
2. **Deep-bend limit:** accept a two-leg bend cap of 60° (L) and 54° (HD) and a 90° bend only at S, or ask for the engaged-beyond-60° assist design. The XM540-W270-T would have allowed 90° at S and M (2.33×, 1.84×) only.
3. **Order timing:** XH540-W150-T stock and lead time are unconfirmed and the ROBOTIS shop is offline until 2026-12-14.

## 7. Before purchase and in the sim

1. Bench-measure speed against load on one XH540-W150-T and one XM540-W270-T at 11.5 V (the no-load figures here are interpolated datasheet values; the procedure is **TBD** and belongs in `docs/BENCH_PROCEDURES.md`).
2. Feed these torque-speed lines into the human-motion simulation tiers (Basic, Intermediate, Challenging) and replace the illustrative 0.1 s swing acceleration with the simulated value.
3. Fetch the three missing human numbers (peak terminal-swing extension velocity, stride and stance time, deep-bend maximum flexion) from the public datasets.
4. Read the XH540 mounting pattern from the ROBOTIS drawing once the download works (section 9).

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

**Hole pattern:** ROBOTIS publishes one shared drawing file for the XM540, XH540 and XD540 families (`XM,H,D-540.N101.I101`, the same download for both e-Manual pages) and one shared moment-of-inertia file, so the housing and mounting points are the same family. The drawing download returned HTTP 500 on 2026-12-09 (the same failure as the MX-64 drawing in `docs/BOM.md` section 7), so the **hole coordinates are TBD**: not read. Mount the XH540 wherever the XM540 pocket and adapter plate are finalised (`docs/POLISH_NOTES.md` knee-pocket item).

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

### 9.5 Stance trim (firmware target, `firmware/include/config.h`; a firmware change, not made here)

At the current masses the XH540-W150-T two-leg hold equals its continuous rating (no spring) at 25.4° / 20.0° / 16.0° / 14.5° (S / M / L / HD). Floored to 0.5° as the repo's `stance_flex_for` does, the trimmed stance targets are:

| Size | Configured flexion, STANCE_Y | Trimmed flexion | Trimmed STANCE_Y (x = −15 mm × s) | Two-leg hold, ÷ continuous (no assist / with assist) |
| :--- | :--- | :--- | :--- | :--- |
| S | 29.95°, −212.0 mm | 25.0° | −214.3 mm | 1.02× / 1.37× |
| M | 24.0°, −246.9 mm | 20.0° | −248.6 mm | 1.00× / 1.34× |
| L | 19.0°, −281.4 mm | 16.0° | −282.5 mm | 1.00× / 1.34× |
| HD | 17.0°, −282.2 mm | 14.5° | −283.0 mm | 1.00× / 1.34× |

The link lengths do not change; only the target height does (+2.3, +1.7, +1.1 and +0.8 mm). Without the trim the hold is 1.06–1.09× of continuous even with the assist, so the trim is recommended, not optional, at the current masses. The Y values are computed from the two-link geometry in `firmware/include/config.h` (links 110 mm × s) and are not checked on hardware.
