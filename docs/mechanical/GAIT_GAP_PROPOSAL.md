# GAIT_GAP_PROPOSAL.md — closing the human-gait gap at the knee (PROPOSAL; BOM change limited to the L knee pin and TBD rows)

> **Superseded in part (banner added 2026-12-12; nothing below this banner was changed).** The knee of record is the CubeMars AK45-10 V3.0 at all six sizes, decided by Craig on 2026-12-09 at 11:37 PM PT (`docs/DECISIONS.md`, entry "2026-12-09, 11:37 PM PT — Craig approved the AK45-10 V3.0 knees at all six sizes"). The XH540-W150-T knee approval in this document (option I, 2026-12-09 10:17 PM PT, kept at 11:23 PM PT) is **superseded**, and so are the parts that rest on it: the XH540-W150-T implementation spec (sections 9.1 to 9.4 and 16), the AK60-6 recommendation and fit check (sections 12 and 13, withdrawn or closed in the text) and the 4S power figures. Still in force, as far as the text and later DECISIONS entries show: the human reference values (sections 2.1.1 and 2.1.3), the raised swing-end knee speed bar and its AK45-10 check (section 2.1.2, Craig 2026-12-10 12:10 AM PT), the second assist spring for deep bends (section 9.6), the controlled lowering on power loss (section 14, with the 6S redo in 14.8a; Craig 2026-12-10 12:23 AM PT) and the stage-2 spring release (section 15). Sections 3 to 8 and 9.5 compare the XH540-W150-T case and are kept as the record of that comparison. Current knee numbers are in `docs/mechanical/AK45_KNEE_BLOCK.md`, `docs/mechanical/AK45_DEEP_KNEE_PROPOSAL.md` and `docs/electrical/POWER_6S.md`. Retirement of this banner's scope is listed in `retired/README.md`.

**Approved by Craig 2026-12-09 10:17 PM PT: option I (XH540-W150-T knees plus the re-sized spring assist).**

**Craig's design decisions, 2026-12-09 10:26 PM PT (applied in this revision):**

1. **Raised 2026-12-10, 12:10 AM PT (Craig): the swing-end knee speed bar is now the calibrated human peak, 770 / 742 / 718 / 695 / 675 / 675 °/s at S / HD-S / M / HD-M / L / HD (section 2.1.2). The 505–576 °/s figures in this paragraph are the earlier toe-off bar.** The speed target is the **size-scaled (Froude) bar, 505–576°/s**, not absolute human speed, and it is the **hard pass/fail target**. The XH540-W150-T does **not** meet it (sections 3 and 4.1). It stays as the best part available today (already approved) and the shortfall is a **known gap** against the hard target. Which actuator class could close it is a design item for Craig (section 10).
2. Deep two-leg knee bends stay at **90° on every size** (S, M, L, HD), with a **second assist spring that engages past 60°** at M and slightly earlier at L (56°) and HD (52°), where the margin at 60° is already below 1.5× (section 9.6). The physical spring is TBD, for the fabricator to source to that spec.
3. The **stance strategy is open**: the configured stance and the straighter stance are both kept as candidates (section 9.5) while the sim job compares them.
4. Craig is **not building Unit-1**; he decides design and specs. Stock, ordering, drawing downloads and choosing particular spring parts are on the fabricator's list (section 11), not questions for him. The weight cap is **60 lb (27.2 kg)**.

**Craig's decisions, 2026-12-09 10:57–10:59 PM PT (applied in this revision):**

1. **Conditional knee swap (AK60-6 V1.1 KV140 plus a 6S pack) after a fit check: the AK60-6 does NOT fit** the 110 mm leg link at any of the six sizes (shortfall 21.6–28.5 mm per side in front-to-back depth; section 13). The swap is not approved and the BOM is untouched. Options with numbers and a recommendation (carry the XH540 gap, needs Craig's OK) are in section 13.
2. **Power loss: the knees do a controlled lowering to a safe crouch, no brake**, at all six sizes and for whichever motor is in the spec (section 14).
3. **Second spring:** engages at **56° at L and 52° at HD**; M stays at 60°; S has none; HD-S 60° and HD-M 56° are Jade's calls for Craig's review (sections 9.6 and 16).
4. **Spring release** for kneeling and sitting beyond 100°: designed, with CAD (section 15).
5. **L knee pin 5/16 in to 3/8 in** (9.525 mm, as HD): applied in CAD, BOM, simulation tables and tests (section 16).

**Craig's decisions, 2026-12-09 11:23 PM PT, and the parent answers (applied in this revision):**

1. **Q1 (Craig): keep the XH540-W150-T and accept the speed gap.** The AK60-6 and AK45-10 options are not adopted; the 0.65–0.72 loaded ratios stay documented as an accepted gap (sections 6 and 13.6).
2. **Q2 (Craig): the kill switch triggers the controlled lowering**, not an instant total cut: non-leg loads are cut at once, the legs, hips and ankles run the lowering on the reserve, then a full cut at the end, with a 15 s max-time watchdog. A separate manual service disconnect cuts everything instantly (Jade's call for review). Section 14.4.
3. **Q3 and Q4 (parent, Jade's call for Craig's review):** hip and ankle holds are in the reserve; no free drop after the 2 s hold, the descent continues at 10°/s to the flexion stop. The bank grows to 1,133–1,320 J (71.7–83.6 F on the 12.8 → 11.5 V window). Section 14.3.

Written 2026-12-09 against main at commit ebd3993, where a separate change has already applied the XH540-W150-T knee swap (BOM, spec pages, tests); the first version of this document was written against 2cbcdf1, before that swap. The torque numbers use the **current** high-end masses, S 12.26, M 13.47, L 15.09 and HD 16.33 kg (`docs/overview/SYSTEMS_SPEC.md` section 12; L is 15.09 kg since the Nexus 4S3P pack at L was approved at 10:33 PM PT, up from 14.81 kg when this document was first written, so every L figure below was re-run), all under the 27.2 kg cap; the 15 kg figures still printed in other pages are a separate update, not made here. The only file changed beside this document and `docs/DECISIONS.md` is `cad/knee_assist.scad`, which gains the second-stage parts of section 9.6 (the existing parts render as before). Nothing in `bom/`, `docs/parts/BOM.md`, `sim/`, `firmware/` or the power files is changed.

Everything below is an estimate from datasheets, published gait papers and the repo's own static model. Nothing is measured. A value that could not be sourced is marked **TBD**. Prices are robotis.us product-page prices read on 2026-12-09; the ROBOTIS web shop is offline until 2026-12-14, and stock was not confirmed (the product data says available, the page template also carries a Sold out badge, the same ambiguity `docs/parts/BOM.md` section 5 records).

## 1. Summary

- **The gap is speed, not range of motion.** The knee ROM in CAD is 135° (`docs/sim/SIM_RESULTS.md` section 4) against a human walking peak of about 54–68°. The XM540-W270-T knee reaches **173°/s no-load at the 11.5 V branch** (28.9 rpm, interpolated), against a published human knee flexion velocity at toe-off of **292.7°/s** at normal walking speed: 59 % of the human mean, before any load.
- **Raised 2026-12-10, 12:10 AM PT (Craig): the swing-end knee speed bar is now the calibrated human peak, 770 / 742 / 718 / 695 / 675 / 675 °/s at S / HD-S / M / HD-M / L / HD (section 2.1.2). The 505–576 °/s figures in this paragraph are the earlier toe-off bar.** **The hard target was the size-scaled bar: 576 / 537 / 505 / 505°/s (S / M / L / HD)** (Craig, 10:26 PM PT). **The XH540-W150-T does not meet it.** Loaded in swing it reaches 372 / 369 / 366 / 365°/s, which is **0.65 / 0.69 / 0.72 / 0.72** of the bar (no-load, 407°/s: 0.71 / 0.76 / 0.81 / 0.81). It does clear the *absolute* human mean, by 1.25–1.27×, but that is no longer the pass/fail line. It is kept as the best available part and the 28–35 % shortfall is logged as a known gap. No X-series Dynamixel at 11.5 V reaches the bar. **Section 12 designs the fix** (CubeMars AK60-6 V1.1 KV140 knees on a 6S pack) as a recommendation for Craig's OK; it changes the BOM and the power architecture, so nothing in `bom/` is edited.
- **The straighter stance is not what limits knee bend while walking.** The stance flexion (17–30°, `firmware/include/config.h`) is a static ready pose. Walking uses the full 135° ROM. The stance matters for the continuous-hold rating only (section 4.3). Which stance to use is **open** (section 9.5).
- **Deep bends to 90° at every size need a second spring.** With the XH540-W150-T and the first assist, the two-leg 90° bend margin is 1.70 / 1.32 / 1.02 / 0.94× (S / M / L / HD). A second spring stage that engages only past 60° (M), 56° (L) or 52° (HD) restores 1.5× to 90° at M, L and HD (S already passes) and adds nothing to the swing below the engagement angle (section 9.6). The physical spring is TBD, for the fabricator.
- **Fit check (10:57 PM PT): the AK60-6 does not fit at any size** (section 13); the XH540-W150-T stays. Power-loss behaviour, the stage-2 release and the L 3/8 in pin are in sections 14, 15 and 16.
- **Option I is approved and unchanged:** XH540-W150-T on both knees (+$276.00 per robot, same envelope and mass, +0.5 A per knee), the knee spring assist re-sized for it, now with the second spring stage. The BOM is not changed here.

## 2. What is being compared

Craig's acceptance criterion (`docs/DECISIONS.md`): meet or exceed published human baselines for joint ROM, gait timing, arm swing and balance during transitions. This document covers the knee.

### 2.1 Human baseline (published)

| Quantity | Value | Source |
| :--- | :--- | :--- |
| Knee flexion velocity at toe-off, normal speed 1.0–1.49 m/s | **292.7 ± 37.7 °/s** (n = 50 dataset); slow 0.5–0.99 m/s: 201.4 ± 52.1; fast 1.5–1.99 m/s: 365.6 ± 35.5 | Hameau et al., The Knee, 2025 (Table 1, KAV3), on the Schreiber and Moissenet public dataset |
| Knee flexion velocity at toe-off, healthy controls, another protocol | 382.8 °/s (SE 13.4) | Sci Rep 2024, "Altered muscle synergy structure in patients with poststroke stiff knee gait", Table 3 |
| Peak knee extension velocity (terminal swing, "swing-end knee speed") | **−372 ± 53 °/s** as computed from the public dataset at 1.0–1.5 m/s (n = 700 leg cycles, 48 adults), about **−391 °/s** once scaled by the 1.050 ratio that matches the same pipeline to Hameau's published toe-off value; fast 1.5–2.0 m/s: −419 ± 39 computed, about −456 scaled. **Derived estimate, not a published figure**: Mentiplay et al. (Gait Posture 2018;65:190–196) state that the largest lower-limb velocity is the knee extending in terminal swing but give no number in the abstract. Method, validation and limits in section 2.1.1 | Schreiber and Moissenet, Sci Data 2019 (CC BY 4.0), computed by `bom/human_gait_reference.py`; Mentiplay 2018 for the qualitative statement |
| Stance-phase knee velocity (minimum, extending) | −65.5 ± 24.1 °/s at normal speed | Hameau 2025, KAV2 |
| Peak knee flexion in swing | 54.3 ± 6.8° (normal speed, n = 40); 61 ± 5° (self-selected) and 61 ± 4° (1.2 m/s) (n = 20); 67.9° (SE 1.2) | J Phys Ther Sci 2015 (PMC4339165); Radboud stiff-knee paper; Sci Rep 2024 Table 3 |
| Knee flexion in loading response | about 15° | AAPMR KnowledgeNow, "Biomechanics of Normal Gait", 2025 |
| Comfortable walking speed | 127.2–146.2 cm/s across age and sex groups; 1.42 ± 0.24 m/s in the Radboud controls | Bohannon, Age Ageing 1997;26:15–19; Radboud paper |
| Peak vertical ground force in walking | about 1.2 body weight (the slowest speed studied, 1.5 m/s) | PubMed 11415629 |
| Human height in the dataset | 1.74 ± 0.09 m | Hameau 2025 |
| Stride time, normal speed 1.0–1.5 m/s (mean 1.21 m/s) | **1.096 ± 0.096 s** (n = 700 leg cycles, 48 adults, mean height 1.74 m); fast 1.5–2.0 m/s: 0.935 ± 0.075 s. Cross-check from published cadence, adults 20–59 at a comfortable pace: 112.5 steps/min (men) and 119.4 (women) give 1.067 s and 1.005 s | Schreiber and Moissenet, Sci Data 2019, events by its authors, computed by `bom/human_gait_reference.py`; McKay et al., Gait Posture 2017;58:78–87 (Table, 1000 Norms Project; stride time = 2 × 60 ÷ cadence, derived) |
| Stance time, normal speed 1.0–1.5 m/s | **0.696 ± 0.068 s = 63.4 ± 1.7 % of the stride**; fast 1.5–2.0 m/s: 0.572 ± 0.048 s = 61.3 ± 1.5 % | same dataset and script |
| Maximum knee flexion, deep squat | **157 ± 6°** heels up and **153.7 ± 10.4°** heels down (30 healthy Indian adults, mean age 48.2 ± 7.6 y, electromagnetic tracking; the heels-up value is the paper's abstract, the heels-down value is its table as quoted by a secondary source; n = 26 for each squat) | Hemmerich et al., J Orthop Res 2006;24:770–781, [PubMed 16514664](https://pubmed.ncbi.nlm.nih.gov/16514664/), DOI 10.1002/jor.20114 |
| Human knee torque per kg | **0.55 N·m/kg** median of 10 studies' mean first-peak knee extension moment in level walking (range 0.13–0.94; second peak 0.19); stair ascent 0.91, stair descent 1.06, sit-to-stand 1.13, running at 2.0–3.5 m/s 1.80 (section 2.1.3) | Zhang et al., Appl Bionics Biomech 2020, doi 10.1155/2020/7451683 (open access, PMC7160724), Tables 2, 5, 8, 11 |

The toe-off figure is a floor, not the peak: the 2018 paper reports the largest knee velocity in terminal swing, and the derived peak extension velocity above (−391 °/s, an estimate) is 34 % higher than the 292.7 °/s toe-off figure the accepted-gap numbers were written against, so the bar rises (scaled values in section 2.1.1).

### 2.1.1 Derivation of the stride time, stance time, deep-squat flexion and swing-end knee speed (added 2026-12-09, 11:45 PM PT, Craig approved; replaces three TBDs)

**What is published and what is derived.** The deep-squat flexion is a published figure (Hemmerich 2006). Stride and stance time at normal speed are not tabulated in Hameau 2025, so they are computed from the public Rehazenter dataset (Schreiber and Moissenet 2019: 50 adults, 100 Hz markers, one gait cycle per trial with the authors' own foot-strike and foot-off events; [data](https://doi.org/10.6084/m9.figshare.7734767), [paper](https://www.nature.com/articles/s41597-019-0124-4), CC BY 4.0) and cross-checked against the cadence of the 1000 Norms Project. The peak knee extension velocity in terminal swing is **not published as a number that could be retrieved**, so it is computed from the same dataset; it is a **derived estimate** and is labeled that way everywhere.

**Method** (`python bom/human_gait_reference.py <folder> 10`, needs numpy, scipy and ezc3d; not run in CI): per leg and trial, stride time = second minus first foot strike of that leg, stance time = foot off minus first strike, speed = pelvis-marker centroid displacement over the stride; knee flexion = sagittal angle between the thigh (greater trochanter to the midpoint of the femoral epicondyles) and the shank (that midpoint to the midpoint of the malleoli), low-pass filtered at 10 Hz with a zero-lag second-order Butterworth filter, then differentiated; peak extension velocity = the most negative knee velocity between peak swing flexion and the next foot strike. Cycles are grouped by their own speed in the five groups of Hameau et al. 2026 (The Knee 58:104293, the paper this document already cites as "2025"). 2,210 leg cycles from 48–49 adults; 88 files were skipped (missing markers or gaps).

| Speed group (m/s) | Leg cycles (adults) | Stride time (s) | Stance time (s) | Stance (% of stride) | Knee velocity at toe-off (°/s) | Peak swing-end extension velocity (°/s) | Peak swing flexion (°) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0.0–0.5 | 508 (49) | 2.825 ± 0.353 | 2.100 ± 0.308 | 74.3 ± 5.4 | 100.7 ± 37.4 | −151.9 ± 42.1 | 52.6 ± 6.9 |
| 0.5–1.0 | 731 (49) | 1.473 ± 0.239 | 0.989 ± 0.182 | 66.9 ± 2.7 | 192.0 ± 52.9 | −261.9 ± 67.1 | 57.9 ± 4.9 |
| **1.0–1.5 (normal)** | **700 (48)** | **1.096 ± 0.096** | **0.696 ± 0.068** | **63.4 ± 1.7** | **278.8 ± 36.1** | **−372.4 ± 53.3** | **62.9 ± 3.6** |
| 1.5–2.0 (fast) | 244 (37) | 0.935 ± 0.075 | 0.572 ± 0.048 | 61.3 ± 1.5 | 336.1 ± 32.8 | −418.7 ± 39.5 | 64.8 ± 3.3 |
| 2.0 and up | 27 (7) | 0.795 ± 0.059 | 0.475 ± 0.034 | 59.7 ± 1.6 | 397.8 ± 36.3 | −458.3 ± 60.2 | 65.2 ± 4.3 |

**Validation against the published numbers.** The toe-off knee velocity (the one quantity Hameau et al. publish from this same dataset) comes out 4.7 % low at normal speed (278.8 against 292.7 ± 37.7 °/s) and 8.1 % low at fast speed (336.1 against 365.6 ± 35.5 °/s); the pipeline is trochanter-based and differs from theirs in model and filter, and raising the cutoff from 6 to 10 to 15 Hz moves the normal-speed peak extension velocity only from −363 to −372 to −374 °/s. The peak extension velocity is therefore reported two ways: as computed (−372 ± 53 °/s) and **scaled by the toe-off ratio 292.7 ÷ 278.8 = 1.050 to −391 ± 56 °/s** (fast group: ratio 1.088, −456 °/s). The scaled value is the conservative design bar (the higher). The 5–95 % range of single cycles at normal speed is −456 to −281 °/s as computed. The stride and stance times need no such scaling: they come from the dataset's own event times (10 ms resolution). Peak swing flexion (62.9 ± 3.6° as computed) is 8.4° (12 %) below Hameau's 71.3 ± 3.5° for the same speed group, so the pipeline also under-reads flexion angle; only the velocity is calibrated (by the toe-off ratio), the angles above are not corrected.

**Scaled to the robot sizes** (Froude factor √(H ÷ 1,740 mm); times × factor, angular velocities ÷ factor; angles unchanged; the toe-off column reproduces the existing 576 / 556 / 537 / 521 / 505 / 505 °/s targets; all estimates):

| Size | H (mm) | Factor | Stride time (s) | Stance time (s) | Toe-off knee speed bar (°/s) | Peak extension speed, as computed (°/s) | Peak extension speed, scaled (°/s) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 449 | 0.508 | 0.557 | 0.353 | 576 | 733 | 770 |
| HD-S | 483 | 0.527 | 0.577 | 0.366 | 556 | 707 | 742 |
| M | 516 | 0.545 | 0.597 | 0.379 | 537 | 684 | 718 |
| HD-M | 550 | 0.562 | 0.616 | 0.391 | 521 | 662 | 695 |
| L | 584 | 0.579 | 0.635 | 0.403 | 505 | 643 | 675 |
| HD | 584 | 0.579 | 0.635 | 0.403 | 505 | 643 | 675 |

**Deep squat and the 135° knee.** The sim and the firmware limit the knee to 0–135° (the AAOS-style placeholder range, `sim/mujoco/build_model.py`; `firmware/include/knee_ak45_config.h`). The published deep-squat maximum is 154–157°, **19–22° more** than 135°. If "meet or exceed published human ROM" is read at the deep-squat extreme the knee falls short; if it is read at the usual 135° it does not. This is a design question for the joint stops (the AK45-10 knee block stops are being redrawn), **flagged for Craig's OK** below. The population caveat: Hemmerich studied 30 Indian adults of mean age 48 y who squat daily; a Western or younger group would likely flex less (no sourced figure here).

**Limits.** One dataset (50 adults, walkway, no treadmill); markers rather than a musculoskeletal model; trochanter instead of a regression hip centre; the toe-off ratio is a single-quantity calibration; Hameau et al. use the same dataset, so the validation is not independent of the data, only of the pipeline. The cadence cross-check (1.005–1.067 s) is 3–8 % under the dataset's 1.096 s because the 1000 Norms walkers moved at a comfortable pace and the dataset group spans 1.0–1.5 m/s (mean 1.21 m/s).

**Jade's calls for Craig's review.** (1) Computed the stride, stance and extension values from the open dataset instead of leaving them TBD; (2) reported the extension speed both as computed and calibrated, and take the calibrated (higher) one as the bar; (3) used the 1.0–1.5 m/s group as "normal", the group the existing toe-off figure uses.

**Decided (Craig, 2026-12-10 12:10 AM PT).** (a) The swing-end knee speed bar is raised to the calibrated human peak, 770 / 742 / 718 / 695 / 675 / 675 °/s (section 2.1.2 has the per-size check of the AK45-10). (b) The knee range of motion past 135° toward the deep-squat 154–157° is to be studied, not built: the 155° knee study (`docs/mechanical/KNEE_ROM_155_STUDY.md`: verdict no to 155°, the calf meets the thigh at 142–148° with skin). (c) The 41 °C skin cap applies over the knees: `docs/thermal/KNEE_THERMAL.md` section 7.

**For the fabricator.** Nothing: no part, order or drawing is involved.

### 2.1.2 The raised swing-end speed bar and the AK45-10 knee (Craig, 2026-12-10 12:10 AM PT)

**Decision.** The pass/fail bar for knee speed in swing is the calibrated human peak knee extension speed of terminal swing, **390.9 °/s** (section 2.1.1: −372.36 °/s computed × the 1.050 toe-off calibration; a derived estimate, not a published number), scaled by the Froude factor √(H ÷ 1,740 mm): **770 / 742 / 718 / 695 / 675 / 675 °/s at S / HD-S / M / HD-M / L / HD** (it replaces the toe-off bar of 576 / 556 / 537 / 521 / 505 / 505 °/s).

**Check of the adopted AK45-10 V3.0 knee against it** (`python bom/swing_speed_bar.py`; every figure is an estimate). The speed model is the one in `docs/mechanical/AK45_DEEP_KNEE_PROPOSAL.md` (150 rpm no-load at 24 V scaled by V ÷ 24, droop 10 rpm per N·m up to 2 N·m, read from the vendor's operating points; the vendor speed graph was not read: TBD, bench). The swing load is rebuilt for the raised bar: shank weight at a horizontal shank, plus the shank inertia accelerated to the new bar in 0.1 s (which raises the load from 0.238–0.335 N·m to 0.345–0.480 N·m before the assist), plus the 0.355 N·m stage-1 assist at 68° (the value when the bar was raised; the applied picks of `docs/mechanical/AK45_KNEE_BLOCK.md` are checked in `docs/thermal/KNEE_THERMAL.md` section 7), plus the reflected rotor, yoke and drum 1 of the applied knee block (about 0.22 N·m, `sim/ak45_knee.py`). The first version of this section left that last 0.22 N·m out and read 1.5–2 % high; the pass and miss verdicts did not change.

<!-- swing_speed_bar.py BEGIN (generated by bom/swing_speed_bar.py; do not edit by hand) -->

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Height H (mm) | 449 | 483 | 516 | 550 | 584 | 584 |
| Froude factor sqrt(H / 1740) | 0.508 | 0.527 | 0.545 | 0.562 | 0.579 | 0.579 |
| Old bar, toe-off 292.7 / factor (deg/s) | 576 | 556 | 537 | 521 | 505 | 505 |
| **New bar, peak 390.9 / factor (deg/s)** | **770** | **742** | **718** | **695** | **675** | **675** |
| Swing load at 68 deg: shank + inertia to the new bar in 0.1 s + 0.355 N.m assist (N.m) | 0.947 | 1.000 | 1.013 | 1.078 | 1.087 | 1.120 |
| AK45-10 loaded at 18.0 V (6S cut, 3.0 V/cell): deg/s = ratio to the new bar | 618 = **0.803** | 615 = **0.829** | 614 = **0.856** | 610 = **0.878** | 610 = **0.904** | 608 = **0.901** |
| AK45-10 loaded at 21.0 V: deg/s = ratio to the new bar | 731 = **0.950** | 728 = **0.981** | 727 = **1.012** | 723 = **1.040** | 722 = **1.070** | 720 = **1.068** |
| AK45-10 loaded at 21.6 V (3.6 V/cell nominal): deg/s = ratio to the new bar | 753 = **0.979** | 750 = **1.011** | 749 = **1.044** | 745 = **1.072** | 745 = **1.104** | 743 = **1.101** |
| AK45-10 loaded at 22.2 V (3.7 V/cell nominal): deg/s = ratio to the new bar | 776 = **1.008** | 773 = **1.041** | 772 = **1.075** | 768 = **1.104** | 767 = **1.137** | 765 = **1.134** |
| AK45-10 loaded at 25.2 V (full): deg/s = ratio to the new bar | 888 = **1.154** | 885 = **1.193** | 884 = **1.232** | 880 = **1.266** | 880 = **1.304** | 878 = **1.301** |
| Bus voltage at which the loaded AK45-10 reaches the new bar (V) | 22.0 | 21.4 | 20.8 | 20.3 | 19.7 | 19.8 |
| XH540-W150-T loaded at 11.5 V (deg/s) = ratio to the new bar (not adopted; for the record) | 350 = 0.455 | 347 = 0.468 | 346 = 0.482 | 342 = 0.493 | 342 = 0.507 | 340 = 0.504 |

- **At 21.0 V:** meets the new bar at M, HD-M, L, HD; misses at S, HD-S (S 95.0 %, HD-S 98.1 % of the bar).
- **At 22.2 V (3.7 V/cell nominal):** meets the new bar at S, HD-S, M, HD-M, L, HD; misses at no size.
- **At the 18.0 V cut:** meets at no size; the ratio is 0.80-0.90.

<!-- swing_speed_bar.py END -->

**Plain statement of pass and miss (loaded, estimate):**
- **At 22.2 V nominal (3.7 V per cell): the AK45-10 meets the raised bar at all six sizes**, by 0.8 % (S) to 13.7 % (L).
- **At 21.0 V: it meets M, HD-M, L and HD (1.2–7.0 % over) and misses S (95.0 % of the bar, 38 °/s short) and HD-S (98.1 %).**
- **At 21.6 V (the repo's 3.6 V per cell nominal): S is at 97.9 % and misses by 2.1 %; the other five meet it (HD-S by 1.1 %).**
- **At the 18.0 V cut (3.0 V per cell): no size meets it (80–90 % of the bar).**
- **Where the bar is lost.** The loaded AK45-10 reaches the bar only above a bus voltage of 22.0 / 21.4 / 20.8 / 20.3 / 19.7 / 19.8 V (S / HD-S / M / HD-M / L / HD), which is 3.67 / 3.56 / 3.46 / 3.38 / 3.29 / 3.30 V per cell on a 6S pack. On the lower part of the discharge (and with pack sag under load, not modelled) the knee falls under the bar even though it passes at nominal. The estimate of 94–105 % at 21 V made when the bar was raised is close to the table above (95.0–107.0 %).
- The XH540-W150-T would reach only 0.46–0.51 of the raised bar, so the AK45-10 decision is not weakened by the new bar.

**What the raised bar changes elsewhere (not edited here; other jobs own these).**
1. **Firmware slew limit.** `firmware/include/knee_ak45_config.h` clamps each knee command to a slew of **600 °/s** (`CMD_SLEW_DPS`), written as "above the 505–576 °/s human target". It is **below the new bar at every size (675–770 °/s)**, so it would cap the gait. The firmware job needs a slew limit above 770 °/s; a value that keeps 20 % over the largest bar is 925 °/s (**estimate, Jade's call for Craig's review**), which is still under the AK45-10's no-load 945 °/s at 25.2 V and the driver's 1,146 °/s (20 rad/s) MIT speed range.
2. **Sim.** `sim/mujoco/basic_report.py` reports the peak knee speed against the absolute 292.7 °/s as information; sim step 5 should read it against the scaled bar of this section.
3. **`docs/mechanical/AK45_DEEP_KNEE_PROPOSAL.md`** (generated by `bom/ak45_study.py`) still uses the toe-off bar for its section C and its "closes the gap" line; its loaded speeds are unchanged, only the ratios move. The generator's owner should switch `HUMAN_TOEOFF` and the swing-load acceleration to this section's values.

**Needs Craig's OK: none new** (the bar is his decision). **Jade's calls for Craig's review:** the acceleration-to-the-bar load assumption (0.1 s), counting HD-S at 21.0 V as a miss, and the 925 °/s slew value. **For the fabricator:** bench the knee speed against load at 21.0, 22.2 and 25.2 V on one AK45-10 (the vendor speed graph was not read), and log the pack voltage under a walking load.

### 2.1.3 Human knee moment per kg, from the published studies (added 2026-12-10, checklist item 123; Jade's calls for Craig's review)

**What is published.** Zhang et al. 2020 (open-access systematic review, PMC7160724) tabulate the peak sagittal knee moment in N·m per kg of body mass that each cited study measured, for four tasks. `bom/human_reference_values.py` holds every typed value with its table, and the human-reference value tests recompute the medians below. Each row of the source tables is one study's group mean (1 to 33 subjects), so a median is a median of study means, not of subjects. The Bournemouth treadmill dataset (Bahadori 2020, PMC7773874) and the Moissenet stairs dataset (PMC6897988, figshare) also hold curves but were not extracted: the tables are images in one and the files were refused to this box (403) in the other.

| Task | Studies | Median | Mean | Range (study means) |
| :--- | ---: | ---: | ---: | :--- |
| Level walking, first peak (early-stance extension), 1.0–1.4 m/s | 10 | 0.545 | 0.539 | 0.129–0.945 N·m/kg |
| Level walking, second peak (late-stance extension) | 10 | 0.190 | 0.199 | 0.101–0.466 N·m/kg |
| Stair ascent, peak extension | 6 | 0.910 | 0.894 | 0.454–1.409 N·m/kg |
| Stair descent, peak extension (late stance) | 6 | 1.059 | 1.076 | 0.365–1.620 N·m/kg |
| Sit-to-stand, peak extension | 9 | 1.126 | 1.129 | 0.619–2.187 N·m/kg |
| Running 2.0–3.5 m/s, peak extension | 7 | 1.798 | 1.886 | 1.157–2.574 N·m/kg |
| Running 2.0–5.0 m/s, peak extension | 9 | 2.159 | 2.004 | 1.157–2.574 N·m/kg |

Other published points: sit-to-stand minimum peak knee moment over 5 million computed rises 0.51–1.97 N·m/kg, with hip plus knee at least 1.53 N·m/kg (Yoshioka et al. 2007, PMC1929086); squat net joint torque at the knee 0.78 ± 0.17 N·m/kg (PMC8512761, read in a search summary, not the full text).

**Scaled to the robot (Froude rule, estimate).** Torque per kg follows g × length, so the human value is multiplied by H / 1740 mm (the rule of `sim/mujoco/basic_report.py`). The N·m per knee column multiplies by the high-end mass of `docs/sim/SIM_MASS.md`; the robot's knee peak is 7 N·m (AK45-10).

| Size | H (mm) | Factor H / 1740 | High-end mass (kg) | 7 N·m peak per kg | walking: N·m/kg (N·m per knee) | stair ascent: N·m/kg (N·m per knee) | stair descent: N·m/kg (N·m per knee) | sit-to-stand: N·m/kg (N·m per knee) | running: N·m/kg (N·m per knee) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 449 | 0.258 | 13.44 | 0.521 | 0.141 (1.9) | 0.235 (3.2) | 0.273 (3.7) | 0.291 (3.9) | 0.464 (6.2) |
| HD-S | 483 | 0.278 | 14.98 | 0.467 | 0.151 (2.3) | 0.253 (3.8) | 0.294 (4.4) | 0.313 (4.7) | 0.499 (7.5) |
| M | 516 | 0.297 | 14.70 | 0.476 | 0.162 (2.4) | 0.270 (4.0) | 0.314 (4.6) | 0.334 (4.9) | 0.533 (7.8) |
| HD-M | 550 | 0.316 | 16.90 | 0.414 | 0.172 (2.9) | 0.288 (4.9) | 0.335 (5.7) | 0.356 (6.0) | 0.568 (9.6) |
| L | 584 | 0.336 | 16.40 | 0.427 | 0.183 (3.0) | 0.305 (5.0) | 0.355 (5.8) | 0.378 (6.2) | 0.603 (9.9) |
| HD | 584 | 0.336 | 17.72 | 0.395 | 0.183 (3.2) | 0.305 (5.4) | 0.355 (6.3) | 0.378 (6.7) | 0.603 (10.7) |

**Reading.** Walking, stairs and sit-to-stand are inside the 7 N·m peak at every size on the median bar (largest 6.7 N·m for HD sit-to-stand, 96 % of the peak, which is thin). **Running at 2.0–3.5 m/s needs 7.5 to 10.7 N·m per knee from HD-S upward (6.2 N·m at S) against the 7 N·m peak**, so the Challenging tier's running test would be torque-limited at HD-S, M, HD-M, L and HD by the knee alone; this is a figure for the Challenging tier, not a change to the knee. The values are single-study-mean medians with a wide spread (walking 0.13–0.95 N·m/kg); the bar is not a pass/fail until Craig accepts the median as the target. Hip and ankle moments are not extracted.

### 2.2 Actuator data (ROBOTIS e-Manual, fetched 2026-12-09)

| Servo | Stall torque at 12 V | No-load speed at 11.1 V / 12.0 V | Stall current at 12 V | Mass | Envelope (mm) | Price (robotis.us) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| XM540-W270-T (current knee) | 10.6 N·m | 28 / 30 rpm | 4.4 A | 165 g | 33.5 × 58.5 × 44 | $482.89 |
| XM540-W150-T | 7.3 N·m | 50 / 53 rpm | 4.4 A | 165 g | 33.5 × 58.5 × 44 | $482.89 |
| XH540-W150-T | 7.1 N·m | 66 / 70 rpm | 4.9 A | 165 g | 33.5 × 58.5 × 44 | $620.89 |
| MX-64AT (previous knee) | 6.0 N·m | 58 / 63 rpm | 4.1 A | 135 g | 40.2 × 61.1 × 41 | $425.39 (repo snapshot $369.90) |

All four accept 10.0–14.8 V. The knee branch runs at **11.5 V** (`docs/overview/SYSTEMS_SPEC.md` section 11), so the speeds below are **interpolated linearly between the 11.1 V and 12.0 V datasheet points** (an estimate; the ROBOTIS performance graph itself was not read: **TBD**, bench check). ROBOTIS notes that real performance tracks its performance graph more closely than the stall rating, so the stall figures are upper bounds.

## 3. How "human speed" is read (decided by Craig, 10:26 PM PT)

The criterion did not say whether a 1/4-scale robot must match human joint speeds in absolute terms or at dynamically similar walking. Craig has chosen the scaled reading.

- **Dynamic-similarity (Froude) reading: the hard pass/fail target** (raised 2026-12-10 12:10 AM PT to the calibrated peak, section 2.1.2; the toe-off numbers here are the earlier bar)**.** Joint angular velocity scales with the square root of body size, so the target is 292.7 × √(1740 mm ÷ robot height), with heights from `docs/overview/SPEC_SHEET.md` (S 449, M 516, L and HD 584 mm): **S 576°/s (96 rpm), M 537°/s (90 rpm), L and HD 505°/s (84 rpm)**. Fukuchi et al. (PeerJ 2018) normalise walking speed by Froude number for the same reason. The 1,740 mm is the mean height of the dataset (1.74 ± 0.09 m); the robot's own gait speed target is not set (TBD).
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
| Knee flexion in swing | 54–68° | 135° ROM in the CAD geometry check (`docs/sim/SIM_RESULTS.md` section 4, `cad/femur_knee.scad`) | passes by CAD; unverified on hardware |
| Loading-response flexion | about 15° | reachable (static stance is 17–30°) | passes |
| Maximum human knee flexion (deep squat) | **157 ± 6° heels up, 153.7 ± 10.4° heels down** (Hemmerich 2006, section 2.1.1) | 135° ROM | walking passes; **the deep-squat extreme is 19–22° beyond the 135° stop: open, needs Craig's OK** (section 2.1.1) |

So the "straighter stance misses knee bend" worry in `docs/DECISIONS.md` is not supported for walking: the stance is a hold pose, and the dynamic bend range is the CAD ROM. What remains is the torque to hold deep bends (4.3).

### 4.3 Torque and holds, per size (high-end mass; repo static model)

Model: the repo's `knee_torque` (`sim/unit1_sim.py`): CoM over the ankle, knee offset L·sin(θ/2), shank weight at mid-shank. Masses are the current high ends (S 12.26, M 13.47, L 15.09, HD 16.33 kg, `docs/overview/SYSTEMS_SPEC.md` section 12). Stall margins use the 12 V stall torque; the repo's pass line is 1.5×.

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

Cost deltas are per robot (two knees) against the totals in main at 2cbcdf1, before the swap (main at ebd3993 now carries option D's totals) (S $10,318.88, M $10,363.78, L $10,494.44, HD $10,787.59; ceiling $15,000). Mass is against the current high ends (cap 60 lb, 27.2 kg). Branch figures are the stall-sum bounds of `docs/overview/SYSTEMS_SPEC.md` section 11: hip/knee branch 15.2 A on a 20 A converter and 20 A fuse; 12 V rail 68.2 A; battery side 114.79 A against the 125 A main fuse.

| # | Option | Knee speed, 11.5 V no-load | Stall torque | 90° bend margin S / M / L / HD | Mass Δ | Cost Δ and new totals | Hip/knee branch; battery side | CAD | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| A | Keep XM540-W270-T | 173°/s (0.59×) | 10.6 N·m | 2.33 / 1.84 / 1.45 / 1.34× | 0 | $0 | 15.2 A; 114.8 A | none | fails the speed bar |
| B | Back to MX-64AT knees | 361°/s (1.23×) | 6.0 N·m | 1.32 / 1.04 / 0.82 / 0.76× | −60 g | −$115.00 (robotis.us price) or −$225.98 (repo snapshot); S $10,203.88 / M $10,248.78 / L $10,379.44 / HD $10,672.59 on the first basis | 14.9 A; 114.2 A | pocket already sized to it | speed passes the mean only; torque and hold worse than D; stock listed sold out |
| C | XM540-W150-T | 308°/s (1.05×) | 7.3 N·m | 1.60 / 1.27 / 1.00 / 0.92× | 0 | $0 | 15.2 A; 114.8 A | none (same envelope) | misses the mean once loaded (0.95–0.96×) |
| D | XH540-W150-T | 407°/s (1.39×) | 7.1 N·m | 1.56 / 1.23 / 0.97 / 0.89× | 0 | +$276.00; S $10,594.88 / M $10,639.78 / L $10,770.44 / HD $11,063.59 | 15.7 A; 115.85 A (7.3 % under the fuse) | none beyond the open knee-pocket item | meets the absolute speed bar (now context only); **0.65–0.72 of the scaled hard target**; deep-bend margin falls at L and HD |
| E | Two XH540-W150-T per knee in Dynamixel Dual Mode | 407°/s | 14.2 N·m (ideal) | 3.12 / 2.46 / 1.94 / 1.79× | +330 g; high ends S 12.59, M 13.80, L 15.42, HD 16.66 kg (all under the 27.2 kg cap) | +$1,517.78, plus a converter ($43.89 BOM stand-in) and a sync cable (TBD); S $11,836.66 to HD $12,305.37 before those | 20.6 A, **over the 20 A converter and fuse**; 126.3 A, **over the 125 A fuse** | second pocket per knee, femur redesign | solves torque and the absolute speed bar; breaks the power architecture (20 A branch and 125 A fuse); does not reach the scaled bar either |
| F | 2:1 step-up belt on the XM540-W270-T (goBILDA 5 mm HTD 48T and 24T pulleys, $12.99 each; belts $4.79–$10.29) | 347°/s (1.18×) | 5.3 N·m ideal | 1.16 / 0.92 / 0.72 / 0.67× | TBD | about +$62 to +$73 for pulleys and belts, plus bearing blocks (TBD) | 15.2 A; 114.8 A | major: 76.4 mm pulley against a 22 mm bone; the 40 N radial load rating at the horn is exceeded at 90° bends (49–90 N on a 38.2 mm radius) | rejected |
| G | Parallel spring assist (extend `cad/knee_assist.scad`) | none | adds torque only | adds the assist torque | TBD | spring TBD (not in `docs/parts/BOM.md`) | none | assist drum and anchor | complement only |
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

**Accepted gap (Craig, 2026-12-09 11:23 PM PT: keep the XH540-W150-T and accept the speed gap; the AK60-6 and AK45-10 options are not adopted):** knee speed is 0.65 / 0.69 / 0.72 / 0.72 of the scaled bar at S / M / L / HD (loaded, estimate). Closing it takes a different actuator class (section 10); until that decision, tests should score knee speed against the scaled bar and report this gap rather than pass it.

### Needs Craig's OK (design decisions only)

1. **DECIDED (Craig, 11:23 PM PT): keep the XH540-W150-T and accept the speed gap.** Earlier text: the knee speed fix (section 12 recommends one option; section 10 lists the classes). Three sourced classes reach 505–576°/s at the needed torque (ROBOTIS Dynamixel Y-series YM070-210-R051-RH; CubeMars AK60-6 V1.1 KV140; CubeMars AK70-10 KV100), but all need 24 V (or 24/48 V), a new femur pocket and, for the CubeMars parts, a CAN bus. Whether to take that departure from the 12 V Dynamixel architecture, and when, is Craig's call. Prices not read are TBD.
2. **DECIDED (Craig, 10:59 PM PT): second-spring engagement 60° (M), 56° (L), 52° (HD); S has none.** Craig also said "keep 60° on S and M"; S has no second stage because it needs none. HD-S 60° and HD-M 56° are Jade's calls for review (section 16).
3. **DECIDED (Craig, 10:59 PM PT): a release for the second stage beyond 100°** is designed (section 15); the 100° cap applies only while it is latched.
4. **DECIDED (Craig, 10:59 PM PT): L knee pin 3/8 in** (section 16).
5. **DECIDED (Craig, 10:40 PM PT): the straighter stance is the default** (adjusted as needed); the stance question is closed.
6. **DECIDED (Craig, 11:23 PM PT): carry the XH540-W150-T speed gap** (section 13.6). The AK60-6 and AK45-10 options are closed as not adopted.
7. **DECIDED (Craig, 11:23 PM PT): the kill switch triggers the controlled lowering** (a controlled stop, section 14.4). A separate manual service disconnect cuts everything instantly (Jade's call for review).
8. **Answered by the parent for Craig's review (Jade's call for Craig's review):** the hip and ankle holds are included in the reserve (section 14.3), and there is no free drop after the 2 s hold: the knees continue at 10°/s to the flexion stop, then go limp (section 14.2).
9. **Kept as logged (Jade's call for Craig's review):** HD-S 60° and HD-M 56° engagement.

### For the fabricator (not Craig's items)

See section 11: XH540-W150-T stock and ordering, the hole-drawing download, both springs (including the **second spring, TBD, for the fabricator to source to the section 9.6 spec**), the dowel and drum 2 material, the controlled-lowering reserve and release-keeper parts (section 11, items 8–12), and the bench measurements.

## 7. Before purchase and in the sim

1. Bench-measure speed against load on one XH540-W150-T and one XM540-W270-T at 11.5 V (the no-load figures here are interpolated datasheet values; the procedure is **TBD** and belongs in `docs/BENCH_PROCEDURES.md`).
2. Feed these torque-speed lines into the human-motion simulation tiers (Basic, Intermediate, Challenging) and replace the illustrative 0.1 s swing acceleration with the simulated value.
3. ~~Fetch the three missing human numbers~~ Done 2026-12-09, 11:45 PM PT (section 2.1.1): stride and stance time and the peak terminal-swing extension velocity computed from the public dataset (the last is a derived estimate), deep-squat flexion from Hemmerich 2006. The human knee torque per kg remains TBD.
4. Re-run the knee-pin check with the second-spring cord load (section 9.6) and the sim's deep-bend case at the final spring rates.
5. Procurement and drawing items (XH540 mounting pattern, springs) are the fabricator's: section 11.

## 8. Method and sources

- Speed at 11.5 V: v = v₁₁.₁ + (v₁₂ − v₁₁.₁) × (11.5 − 11.1) ÷ 0.9. Loaded speed: v × (1 − load torque ÷ stall torque).
- Static knee torque: x = L·sin(θ/2) with L = 110 mm × s; torque = x × (F − m_shank ÷ 2); F = m·g (one leg) or m·g ÷ 2 (two legs), times 1.2 in loading response. Checked against `knee_torque` in `sim/unit1_sim.py` (2.80 N·m at S, 29.95°, one leg).
- Branch bound: 15.2 A = 2.3 + 4.4 + 4.1 + 4.4 A (`docs/overview/SYSTEMS_SPEC.md` section 11); D changes the last term to 4.9 A.
- ROBOTIS e-Manual: emanual.robotis.com/docs/en/dxl/x/xm540-w270/, xm540-w150/, xh540-w150/, and dxl/mx/mx-64/. Prices: robotis.us/products/dynamixel-xm540-w150-t, dynamixel-xh540-w150-t, dynamixel-xm540-w270-t, dynamixel-mx-64at (product data, 2026-12-09). Pulleys and belts: goBILDA 5mm HTD Timing Pulleys and ServoCity 5mm HTD Timing Belts pages (2026-12-09).
- Gait data: Hameau S. et al., The Knee 2025 (S0968-0160(25)00315-1); Mentiplay B.F. et al., Gait Posture 2018, PMID 30558929; Bohannon R.W., Age Ageing 1997, PMID 9143432; J Phys Ther Sci 2015, PMC4339165; Sci Rep 2024 (s41598-024-71083-1) Table 3; Radboud University repository paper "Towards a precision rehabilitation approach for post-stroke stiff knee gait"; AAPMR KnowledgeNow "Biomechanics of Normal Gait"; PubMed 11415629; Fukuchi C.A., Fukuchi R.K., Duarte M., PeerJ 2018 (PMC5922232); Schreiber C., Moissenet F., Sci Data 2019;6:111 (doi 10.1038/s41597-019-0124-4; data doi 10.6084/m9.figshare.7734767); Hemmerich A. et al., J Orthop Res 2006;24:770–781 (PMID 16514664); McKay M.J. et al., Gait Posture 2017;58:78–87 (doi 10.1016/j.gaitpost.2017.07.004); Hameau S. et al., The Knee 2026;58:104293 (doi 10.1016/j.knee.2025.104293). Perry and Winter textbooks were not available this run; the numbers above come from the papers listed.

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

**Hole pattern:** ROBOTIS publishes one shared drawing file for the XM540, XH540 and XD540 families (`XM,H,D-540.N101.I101`, the same download for both e-Manual pages) and one shared moment-of-inertia file, so the housing and mounting points are the same family. The drawing download returned HTTP 500 on 2026-12-09 (the same failure as the MX-64 drawing in `docs/parts/BOM.md` section 7), so the **hole coordinates are TBD, for the fabricator** (download the drawing when the ROBOTIS site is back): not read here. Mount the XH540 wherever the XM540 pocket and adapter plate are finalised (`docs/overview/POLISH_NOTES.md` knee-pocket item).

### 9.3 Currents

| Quantity | Now | With two XH540-W150-T knees |
| :--- | :--- | :--- |
| Each hip/knee branch stall-sum bound | 15.2 A (2.3 + 4.4 + 4.1 + 4.4) | **15.7 A** (2.3 + 4.4 + 4.1 + 4.9), on a 20 A converter and 20 A fuse (4.3 A headroom) |
| 12 V rail bound | 68.2 A | **69.2 A** |
| Battery-side bound (12 V × 11.5 V + 6 V rail × 6.0 V + SBC 4.2 A × 12 V, ÷ 0.9 ÷ 12 V) | 114.79 A | **115.85 A**, 7.3 % under the 125 A main fuse; under the 135 A board requirement |
| Wire and fuses | 8 AWG, 20 A | unchanged |

### 9.4 Spring-assist sizing (replaces the MX-64AT sizing in `cad/knee_assist.scad`)

Rule (unchanged from `docs/sim/SIM_RESULTS.md` section 1): the assist carries 25 % of the servo's continuous rating at the stance flexion, on a constant-radius cord drum (radius 0.4 × bone depth), extension spring in series with the cord. Continuous = 20 % of stall (repo rule): 0.2 × 7.1 = 1.42 N·m, so the assist is **0.355 N·m = 3.62 kg·cm** (was 3.06 kg·cm for the MX-64AT). Spring rate stays the repo's assumption of 0.2 N/mm (**spring part TBD**; none is sourced or in the BOM).

| Size | Drum radius | Stance flexion | Cord tension at stance | Preload, straight knee | Torque at 0° / 68° / 90° / 135° | Stretch at 135° | Cord tension at 135° |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| S | 8.8 mm | 29.95° | 40.3 N | 39.4 N | 0.347 / 0.365 / 0.371 / 0.383 N·m | 20.7 mm | 43.6 N |
| M | 10.1 mm | 24.0° | 35.1 N | 34.2 N | 0.346 / 0.371 / 0.379 / 0.395 N·m | 23.8 mm | 39.0 N |
| L | 11.4 mm | 19.0° | 31.0 N | 30.3 N | 0.346 / 0.377 / 0.387 / 0.408 N·m | 27.0 mm | 35.7 N |
| HD | 14.3 mm | 17.0° | 24.8 N | 24.0 N | 0.343 / 0.391 / 0.407 / 0.439 N·m | 33.7 mm | 30.7 N |

Spring requirement for each size: rate about 0.2 N/mm (assumed), initial tension at or above the preload shown, working load up to the 135° tension shown, travel at least the stretch shown. The drum radii are the values in `cad/knee_assist.scad` (HD uses the 1.25 bar-depth factor). The assist also loads the servo in flexed holds by 0.34–0.44 N·m (flagged in `docs/sim/SIM_RESULTS.md` section 1 for the MX-64AT) and opposes flexion in swing, which is already counted in section 4.1.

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
| **Engagement angle** | n/a | **60°** | **56°** (60° leaves 1.48× at 59–60°) | **52°** (60° leaves 1.36× at 54–60°; Craig-approved 10:59 PM PT) |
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
- **Knee pin.** The cord pulls on the pin at up to the stop load. Added arithmetically to the 3 × weight pin load, the 5/16 in L pin fell from 1.42× to 0.91× yield margin (M 1.80× to 1.48×, HD 2.25× to 1.49×, S 2.28× unchanged; these use the 100° stop loads). **Decided (Craig, 10:59 PM PT): L moves to the 3/8 in pin, 2.61× alone and 1.67× with the stage-2 cord load added** (section 16).
- **Drum screws and cord.** The two M2 screws on the tibia tongue and the cord are loaded by stage 1 only; stage 2 loads the dowel, drum 2 and its cord. Cord rating TBD.
- **Hold at depth.** With no stop, the spring torque at 135° on an unloaded leg is 1.57 / 5.04 / 6.05 N·m (M / L / HD) plus 0.40–0.44 N·m from stage 1, against a stall of 7.1 N·m (stall margin 3.6× / 1.30× / 1.09×). The spec therefore limits spring-assisted flexion to 100° while the stage-2 cord keeper is latched; the **commanded release of section 15** lets the knee kneel and sit beyond it.

## 10. Actuator classes that could reach the scaled speed target (design item for Craig)

Target (earlier toe-off bar; raised to 675–770°/s on 2026-12-10, section 2.1.2): 505–576°/s (84–96 rpm loaded; about 94–105 rpm no-load, section 4.1), with the torque the knee needs: at least 7.1 N·m stall-equivalent so the springs of section 9.6 stay valid, and the two-leg stance hold of about 1.0–1.1 N·m continuous. Specs below are the vendors' published figures read 2026-12-09; "peak" and "maximum" torques are short-duration ratings, not stall ratings on the repo's rule. Anything not read is TBD. Nothing here is a BOM change.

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
8. **Controlled lowering, reserve:** the capacitor (supercapacitor) bank, **71.7–83.6 F usable at S–HD on the 12.8 → 11.5 V window (35.5–41.3 F on the 12.8 → 10.0 V window)**, revised upward because the hip and ankle holds and the slow continuation to 135° are included (voltage rating above 16.8 V, ESR, charge circuit, diode or ideal diode), the bus-voltage comparator, the non-leg and leg contactors, the 15 s watchdog timer, the manual service disconnect and the bank discharge resistors and indicator (all part picks, TBD).
9. **Release keeper hardware:** the push actuator (solenoid or micro servo, 10 × 12 × 16 mm envelope), the steel gate shim, the ferrule crimp and cord rating, the take-up tether, the seat sensor (all TBD).
10. **Second spring (stage 2) at M, L and HD** (and at HD-S and HD-M when they are BOM columns): to the section 9.6 and 16 specs; drum 2, lug and dowel.
11. **Seated-crouch contact at the 135° flexion limit** (thigh on calf, shanks on the ground; padding) (section 14.2 item 6): TBD.
12. **Bench:** B28 (controlled lowering), B29 (release) and B30 (kill switch as a controlled stop, watchdog, service disconnect, bank discharge), `docs/BENCH_PROCEDURES.md`.

## 12. Closing the speed gap: recommended knee actuator change (recommendation for Craig's OK)

Craig's 10:37 PM PT scope: fix the knee speed gap against the scaled target at every size, including the two new sizes HD-S (s ≈ 1.075) and HD-M (s ≈ 1.225), meeting 505–576°/s **loaded** while keeping the torque margins (stance hold, 90° bend with the second spring) and the power-branch bounds. **Superseded by section 13 (the fit check): the AK60-6 does not fit at any size, so the recommendation below is withdrawn and kept only as the reference for the 24 V / 6S electrical numbers.** This section was a recommendation: it changes the BOM and the power architecture, so **nothing in `bom/` or `docs/parts/BOM.md` is edited**, and option I (section 6) stays the standing design until Craig decides.

**Size-ladder inputs.** `docs/overview/SIZE_LADDER_PROPOSAL.md` landed (0de5f81): HD-S is s = 1.075, H = 483 mm, 12.40–14.16 kg; HD-M is s = 1.225, H = 550 mm, 13.55–15.58 kg. The HD-S and HD-M columns use those high-end masses, replacing the earlier interpolated 14.10 / 15.52 kg placeholders (the speed rows move by under 0.1 %; the second-spring rows are re-solved in section 16).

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

**Per-size specification** (two-leg 90° bend, one-leg stance and the swing load as in sections 4.1 and 4.3; HD-S and HD-M from the size ladder):

| Item | S | M | L | HD | HD-S | HD-M |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Robot height (449 mm × s) | 449 mm | 516 mm | 584 mm | 584 mm | 483 mm | 550 mm |
| **Scaled target** | **576°/s** | **537°/s** | **505°/s** | **505°/s** | **556°/s** | **521°/s** |
| XH540-W150-T loaded, ratio (known gap) | 0.65 | 0.69 | 0.72 | 0.72 | 0.67 | 0.71 |
| Swing load incl. first assist at 68° | 0.60 N·m | 0.66 | 0.71 | 0.73 | 0.64 | 0.70 |
| **AK60-6 loaded, linear model at 24 V** (560 rpm no-load, 420 rpm at 3 N·m) | 3,191°/s | 3,176 | 3,161 | 3,157 | 3,182 | 3,165 |
| **AK60-6 loaded at the 6S cutoff, 18.75 V** (speed scales with voltage) | 2,493°/s = **4.3×** | 2,482 = **4.6×** | 2,469 = **4.9×** | 2,466 = **4.9×** | 2,486 = **4.5×** | 2,473 = **4.8×** |
| Ratio if the driver's speed field is capped at 30 rad/s (1,719°/s, the range in the manual's example code) | 3.0× | 3.2× | 3.4× | 3.4× | 3.1× | 3.3× |
| 90° bend, two legs: load torque (N·m) | 4.55 | 5.77 | 7.32 | 7.94 | 5.67 | 7.13 |
| Driver torque limit | about 7.1 N·m (phase-current limit about 18 A, estimate: 9 N·m ÷ 22.7 A = 0.396 N·m/A) | same | same | same | same | same |
| Second spring (section 9.6) needed at 90° for 1.5× | none (1.70×) | 0.66 N·m, 60° | 2.20 N·m, 56° | 2.81 N·m, 52° | 0.53 N·m, 60° (Jade's call) | 1.97 N·m, 56° (Jade's call) |
| Second spring rate / preload / travel to 90° / load at 90° | n/a | 11.3 N/mm, 5 N, 5.3 mm, 65 N | 27.6 N/mm, 5 N, 6.8 mm, 193 N | 20.2 N/mm, 5 N, 9.5 mm, 196 N | 6.5 N/mm, 5 N, 6.2 mm, 45 N | 17.6 N/mm, 5 N, 8.0 mm, 146 N |
| Continuous rating (3.0 N·m rated) ÷ two-leg hold at the configured stance, with the first assist | 2.29× | 2.24× | 2.21× | 2.30× | 2.18× | 2.23× |
| Same ratio for the XH540-W150-T (for comparison) | 1.08× | 1.06× | 1.05× | 1.09× | 1.03× | 1.06× |
| Loading response and one-leg stance | stall-margin figures of section 4.3 carry over (at least 2.0×) at the 7.1 N·m limit | | | | | |

Results: the speed gap closes at every size with at least 3× in hand even on the most conservative speed assumption; the 90° bend keeps 1.5× at the 7.1 N·m limit exactly as in section 9.6 (the second spring is still needed at M, L, HD, HD-S and HD-M, with HD-S and HD-M specs re-solved at the size-ladder inputs); and the **stance question resolves**: with the rated 3 N·m the configured stance already holds 2.2–2.3× the hold torque, so the straighter-stance candidate (section 9.5) is no longer needed. If the driver limit is raised toward the 9 N·m peak the bend margin rises by up to 1.27× (limited by the power numbers below). The 0.2 N·m back-drive torque and 6:1 ratio mean the knee has **no holding torque with power off**: an emergency stop collapses the knee (the XH540's 152:1 gearbox resists back-driving). That needs a decision (a brake, or a controlled-lowering stop) and is open item 3 below.

**Electrical (estimates; repo bound method).** The AK60-6 needs a 24 V class supply, so the recommendation moves the whole robot to a **6S pack** (25.2 V full, 18.75 V at the 3.125 V/cell cutoff the repo uses for 4S). The existing 12 V and 6 V converters (TDK-Lambda i6A4W020A033V-001-R, 9–53 V input, `docs/parts/BOM.md`) and the DALY 4S–8S BMS (`docs/overview/SYSTEMS_SPEC.md`) accept 6S; the pack, charger and dock do not and are new. The knees run directly from the pack on their own fused branch, off the 12 V converters.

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
| Totals now in main (`docs/parts/BOM.md`) → with the knee change only | $10,594.88 → $9,950.90 | $10,639.78 → $9,995.80 | $10,770.44 → $10,126.46 | $11,063.59 → $10,419.61 |
| Mass: 2 × (368 − 165) g | +406 g | +406 g | +406 g | +406 g |
| High-end mass, to the 27.2 kg (60 lb) cap | 12.67 kg | 13.88 kg | 15.50 kg | 16.74 kg |
| **TBD, not priced:** 6S packs for each size, 6S charger and dock input, knee branch fuse and wire, CAN transceivers and cable, any brake | TBD | TBD | TBD | TBD |

HD-S and HD-M costs and totals are in `docs/overview/SIZE_LADDER_PROPOSAL.md` (not BOM columns); the knee delta is the same −$643.98.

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

**Withdrawn (section 13: does not fit).** The recommendation here was AK60-6 V1.1 KV140 knees and a 6S pack (Craig's OK was required because it changes the BOM and the power architecture). The alternative that keeps the current architecture is to stay with the XH540-W150-T and carry the known gap (0.65–0.72 of the bar). Questions for Craig: (1) approve the 6S/AK60-6 change; (2) the power-off knee behaviour: **decided, controlled lowering, no brake (section 14)**; (3) the HD-S and HD-M numbers: **the size ladder landed (see above)**.

**For the fabricator (withdrawn with the recommendation; do not buy the AK60-6):** the original list was: buy two AK60-6 V1.1 KV140 (stock TBD) and hold the XH540-W150-T order until Craig decides; source the 6S pack, charger and CAN transceiver; measure the items in 12.4; redraw the knee pocket.

## 13. Fit check: does the AK60-6 V1.1 KV140 fit the 110 mm leg link at the knee? (Craig's conditional decision, 2026-12-09 10:57 PM PT)

**Result: it does NOT fit, at any of the six sizes, in any orientation. The swap is not approved, and nothing in `bom/`, `docs/parts/BOM.md`, the parts list or the power documents was changed for it.** Option I (XH540-W150-T, section 9) stays the standing design. Craig's approval was for all sizes together and was conditional on a fit; it does not take effect.

### 13.1 Sources

- **Actuator:** CubeMars AK60-6 V1.1 KV140 product page https://www.cubemars.com/product/ak60-6-v1-1-kv140-robotic-actuator.html (2D dimensional drawing and 3D STEP model downloaded from that page's download list on 2026-12-09; the drawing governs). From the drawing: body **Ø79 mm × 39.5 mm** overall (29 mm main body; the 10.5 mm remainder is the rear cap with the driver board and encoder, so the 39.5 mm already includes the driver and encoder), a 0.5 + 1.5 mm stepped flange on the output face, output pilots Ø49 and Ø25 mm, six M3 × 6 mm holes on a Ø68 mm circle and six on a Ø20 mm circle, two Ø3 mm dowel holes, a Ø9 (+0.02/0) mm output bore. **Connector position and cable-exit clearance are not dimensioned in the views read: TBD** (the STEP model shows an unexplained on-axis feature at 41.5 mm against the 39.5 mm drawing length; the drawing is used and the 2 mm is flagged TBD).
- **Repo CAD (main at 8a4448e):** `cad/femur_knee.scad` (pocket 41.2 × 62.1 × 18 mm, S base), `cad/unit1_master.scad` (VARIANTS table; spar wall 3.4 s k, clevis slot 23 s, clevis arm 4 s k, bone depth 22 s (1 + (k − 1)/2), pin at 10 s from the bone end), `cad/knee_assist.scad` (drum stack 15 mm), `docs/overview/SIZE_LADDER_PROPOSAL.md` (HD-S s = 1.075, H 483 mm, 12.40–14.16 kg; HD-M s = 1.225, H 550 mm, 13.55–15.58 kg).
- **Inner clear dimensions after walls.** Bar width W = 41.2 + 2 × wall; bar depth D = 22 s (1 + (k − 1)/2); the actuator-sized pocket is 41.2 × 62.1 × 18 mm at every size (the MX-64AT-sized pocket, still open, section 9).

| Item | S | M | L | HD | HD-S | HD-M |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Scale s / spar wall factor k | 1.000 / 1 | 1.15 / 1 | 1.30 / 1 | 1.30 / 1.5 | 1.075 / 1.5 | 1.225 / 1.5 |
| Spar wall | 3.40 mm | 3.91 | 4.42 | 6.63 | 5.48 | 6.25 |
| Bar width W (x, across the leg) | 48.00 mm | 49.02 | 50.04 | 54.46 | 52.17 | 53.70 |
| Bar depth D (z, front to back) | 22.00 mm | 25.30 | 28.60 | 35.75 | 29.56 | 33.69 |
| Clevis slot (inner, x) | 23.00 mm | 26.45 | 29.90 | 29.90 | 24.72 | 28.18 |
| Bone end beyond the knee axis (y, distal) | 10.00 mm | 11.50 | 13.00 | 13.00 | 10.75 | 12.25 |
| Knee pin (tube OD) | 7.9375 | 7.9375 | **9.525** (3/8 in, Craig 10:59 PM PT) | 9.525 | 9.525 | 9.525 |

### 13.2 Clearance, per side, per axis (negative = shortfall, mm)

**Orientation A, the only one with the 6:1 output on the knee axis (motor axis along x, the knee pin axis).** The Ø79 disc then lies in the y–z plane of the leg, centred on the knee axis, 39.5 mm along x.

| Axis, per side | S | M | L | HD | HD-S | HD-M |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **z, front and back: (D − 79) / 2** | **−28.50** | **−26.85** | **−25.20** | **−21.62** | **−24.72** | **−22.66** |
| **y, distal (bone end 10 s beyond the axis, minus 39.5)** | **−29.50** | **−28.00** | **−26.50** | **−26.50** | **−28.75** | **−27.25** |
| y, proximal | the bar continues (no limit of its own), but the disc is still the 79 mm in z above | | | | | |
| x, along the axis, against the 41.2 mm pocket: (41.2 − 39.5) / 2 | +0.85 | +0.85 | +0.85 | +0.85 | +0.85 | +0.85 |
| x, against the clevis slot with the 39.5 mm body alone: (slot − 39.5) / 2 | −8.25 | −6.53 | −4.80 | −4.80 | −7.39 | −5.66 |
| x, slot left for the two drums and the tibia tongue after the 39.5 mm body | −16.50 total | −13.05 | −9.60 | −9.60 | −14.78 | −11.32 |

**Orientation B: motor axis along the bone (y).** The disc lies in the x–z plane: x per side (W − 79) / 2 = **−15.50 / −14.99 / −14.48 / −12.27 / −13.42 / −12.65** (S / M / L / HD / HD-S / HD-M); z per side as the first row of the table above. It has no output on the knee axis and would need a right-angle drive (not sourced).

**Orientation C: motor axis through the bar depth (z), sunk into the pocket like the servo it replaces.** x per side against the pocket (41.2 − 79) / 2 = **−18.90** (all sizes); against the whole bar width, (W − 79) / 2 as in B; y per side against the 62.1 mm pocket (62.1 − 79) / 2 = **−8.45**; z: the 39.5 mm body against the 18 mm pocket is 21.5 mm proud, against the bar depth (D − 39.5) / 2 = −8.75 / −7.10 / −5.45 / −1.88 / −4.97 / −2.91 per side. It also has its output axis perpendicular to the knee axis, so it too needs a right-angle drive.

### 13.3 The other items asked for

| Item | Result |
| :--- | :--- |
| Knee pin and bearing (L: 3/8 in, 9.525 mm) | With the actuator on the axis there is no pin through the leg at the knee. The existing pin and its bearing/bushing keep their own room: bar wall above and below the bore (D / 2 − (OD + 0.05) / 2) is 7.01 / 8.66 / **9.51 (L)** / 13.09 / 9.99 / 12.06 mm for S / M / L / HD / HD-S / HD-M (the repo rule is at least 3 mm). **The AK60-6's Ø9 (+0.02) mm output bore is smaller than the 9.525 mm L and HD pin by 0.525 mm**, so the pin could not thread through the actuator at L, HD, HD-S or HD-M (it would at S and M, 7.9375 mm with 1.06 mm to spare). A separate bushing is not in the repo CAD (the printed bore is the pin plus 0.15 mm): TBD. |
| Drums (stage 1, stage 2 and the dog) | The stack is 15 mm (6 + 3 + 6), or 19 mm with the commanded-release gate hardware beside it (section 15). Against the slot it leaves 8.0 / 11.45 / 14.9 / 14.9 / 9.72 / 13.18 mm (S / M / L / HD / HD-S / HD-M) for the tongue, with no actuator. With the 39.5 mm body the slot is short at every size by 9.6–16.5 mm (last row above). The drums do not fit beside the actuator. |
| Driver and encoder | Inside the 39.5 mm (the rear cap). Their connector position and cable-exit clearance are **TBD** (not dimensioned in the views read). |
| Mounting flange | Six M3 on Ø68 and six M3 on Ø20, Ø49 and Ø25 pilots: no flange hole pattern exists in the printed femur; the femur block would have to be redrawn around a 79 mm disc. |

### 13.4 Outcome and shortfall

The **limiting axis is z (front to back)**: the 79 mm disc against a 22.0–35.8 mm bar leaves **−21.6 to −28.5 mm per side**, and the distal side of the knee has only 10 s mm of bone beyond the axis against the 39.5 mm radius, **−26.5 to −29.5 mm**. No size gets within 21 mm of fitting.

### 13.5 Next options (numbers; all estimates)

**Option R: resize the knee block for the AK60-6.** A knee block deep enough to hold the Ø79 disc and a spar wall on each side: z = 79 + 2 × wall, and the bone must extend 39.5 + wall past the knee axis. x stays within the existing bar width (needs 39.5 + 1.0 + 2 wall, 0.7 mm under W at every size).

| Size | z needed (now) | Distal extension needed (now) | Printed frame change per femur (estimate) | Actuators, two knees |
| :--- | :--- | :--- | :--- | :--- |
| S | 85.8 mm (22.0), +63.8 | 42.9 mm (10.0), +32.9 | +60 g, +$9.31 | +406 g, −$643.98 (2 × $298.90 against 2 × $620.89) |
| M | 86.8 (25.3), +61.5 | 43.4 (11.5), +31.9 | +71 g, +$11.02 | +406 g, −$643.98 |
| L | 87.8 (28.6), +59.2 | 43.9 (13.0), +30.9 | +82 g, +$12.73 | +406 g, −$643.98 |
| HD | 92.3 (35.8), +56.5 | 46.1 (13.0), +33.1 | +135 g, +$20.95 | +406 g, −$643.98 |
| HD-S | 90.0 (29.6), +60.4 | 45.0 (10.8), +34.2 | +106 g, +$16.45 | +406 g, −$643.98 |
| HD-M | 91.5 (33.7), +57.8 | 45.7 (12.2), +33.5 | +125 g, +$19.40 | +406 g, −$643.98 |

The printed change replaces two cheek plates of one wall thickness over the block (z needed × twice the distal extension needed) for the existing bar section at the printed fill of the femur (47.68 cm³ over its 48 × 22 × 110 mm envelope), at 1.20 g/cm³ and $0.155 per printed gram (Tough 2000 at $149 per litre with the +25 % allowance of `bom/build_bom.py`); it is a rough estimate, not a re-render. The block would be 0.61–0.78 of the 110 s mm link long in z, a knee roughly four times as thick as the thigh, plus a 6S power change (section 12.2) with the pack, charger, dock and CAN items TBD. Per robot, add about **+0.53 to +0.68 kg** (actuators + two femurs). **Not recommended.**

**Option M: a different motor (sourced candidates only; every figure from the vendor page).** None is small enough for the existing 22–36 mm bar; all are 24 V class (6S).

| Candidate | Size (Ø × length) | Mass | Torque (rated / peak) | Speed (no-load) | Price | Driver | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| AK60-6 V1.1 KV140 (checked above) | Ø79 × 39.5 mm | 368 g | 3 / 9 N·m | 560 rpm = 3,360°/s | $298.90 | integrated V2.2, CAN | https://www.cubemars.com/product/ak60-6-v1-1-kv140-robotic-actuator.html |
| AKE60-8 KV80 | Ø69 × 25 mm | 260 g | 5 / 12.5 N·m | 240 rpm = 1,440°/s | $218.90 | **none (driver board "No"): separate driver TBD** | https://www.cubemars.com/product/ake60-8-kv80-quasi-direct-drive-actuator.html |
| AK45-10 V3.0 KV75 | Ø53 × 45.2 mm | 262 g | 2.5 / 7 N·m | 150 rpm = 900°/s | $155.90 | integrated, dual encoder, CAN FD | https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html |

Fit of the two smaller candidates, orientation A, per side (z: (D − Ø) / 2; y distal: 10 s − Ø / 2), and the knee block each would need:

| Size | AKE60-8 z / y (per side) | AKE60-8 block z needed, distal needed | AK45-10 z / y (per side) | AK45-10 block z needed, distal needed |
| :--- | :--- | :--- | :--- | :--- |
| S | −23.50 / −24.50 | 75.8 mm, 37.9 mm | −15.50 / −16.50 | 59.8 mm, 29.9 mm |
| M | −21.85 / −23.00 | 76.8, 38.4 | −13.85 / −15.00 | 60.8, 30.4 |
| L | −20.20 / −21.50 | 77.8, 38.9 | −12.20 / −13.50 | 61.8, 30.9 |
| HD | −16.62 / −21.50 | 82.3, 41.1 | −8.62 / −13.50 | 66.3, 33.1 |
| HD-S | −19.72 / −23.75 | 80.0, 40.0 | −11.72 / −15.75 | 64.0, 32.0 |
| HD-M | −17.66 / −22.25 | 81.5, 40.7 | −9.66 / −14.25 | 65.5, 32.7 |

The AK45-10 V3.0 is the smallest of the three in diameter and the nearest to the existing bar (still 8.6–15.5 mm short per side in z and a 59.8–66.3 mm deep block). Its 7 N·m peak is about the XH540's 7.1 N·m stall, its 2.5 N·m rated torque is above the XH540's 1.42 N·m continuous, and its estimated loaded speed (linear between 150 rpm no-load and 120 rpm at 2.5 N·m, at the swing load of section 12) is about **1.49 / 1.59 / 1.68 / 1.68 / 1.54 / 1.63 of the scaled bar** (estimate; vendor speed graph not read). Printed block change +29 / 35 / 41 / 70 / 54 / 64 g per femur (S / M / L / HD / HD-S / HD-M) by the same method, actuator mass +97 g per knee, cost 2 × $155.90 against 2 × $620.89 = −$929.98 per robot, before the 6S pack, charger, dock and CAN items (TBD). The AKE60-8 is 25 mm long (its length fits the slot nearly), cheaper and lighter than the AK60-6 with 12.5 N·m peak, but it has no driver board, so a separate 24 V CAN driver is a new, unsourced part (TBD). Smaller CubeMars parts (for example the AKE series below 60 mm) were not priced or fully read here: TBD.

**Option G: carry the XH540 gap.** Keep Option I as approved: 0.65 / 0.69 / 0.72 / 0.72 / 0.67 / 0.71 of the scaled bar at S / M / L / HD / HD-S / HD-M (sections 4.1 and 12), no BOM, power or CAD change.

### 13.6 Recommendation, now decided by Craig (11:23 PM PT)

**Decided (Craig, 2026-12-09 11:23 PM PT): keep the XH540-W150-T and accept the speed gap (Option G).** The AK60-6 and AK45-10 options are **not adopted** (closed). The loaded ratios **0.65 / 0.69 / 0.72 / 0.72 / 0.67 / 0.71 of the scaled bar (S / M / L / HD / HD-S / HD-M)** stay documented as an **accepted gap**; tests score knee speed against the scaled bar and report the gap rather than pass it. The earlier recommendation (carry the gap for now, needs Craig's OK) is superseded by this decision. The fit-check result (section 13.4) stands: the AK60-6 does not fit at any size. The alternatives with their numbers (resized knee block, AK45-10 V3.0, AKE60-8) stay in section 13.5 for reference only.

## 14. Power loss: controlled lowering of the knees to a crouch (Craig's decision, 2026-12-09 10:57 PM PT; spec, estimates)

**Decision (Craig):** on power loss the knees do a **controlled lowering to a safe crouch. No brake.** It applies at all six sizes (S, M, L, HD, HD-S, HD-M) and holds for whichever knee motor is in the spec. The standing motor is the XH540-W150-T (section 13: the AK60-6 does not fit), so the numbers below are for it; the AK60-6 note is at the end. Everything is an estimate; unsourced items are TBD and part picks are on the fabricator list (section 11).

### 14.1 Why it needs stored energy

Without power the springs cannot hold the legs: at 90° the knee still has to carry **4.18 N·m (S) to 4.73 N·m (M, L, HD, HD-S, HD-M) per knee** after both springs (that is the 1.5× design limit of section 9.6, 4.73 = 7.1 / 1.5), and at the stance a hold close to the XH540's 1.42 N·m continuous rating (section 9.5). The stage-1 and stage-2 springs reduce the load; they do not replace the servo. How much the 152.3:1 gearbox resists back-driving with the torque off is **not sourced (TBD, bench B28)**, so it is not relied on. With no brake, the lowering therefore has to be *driven*: the servos stay powered long enough to walk the knees down at a limited rate, and the spring assist stays engaged (it is mechanical and always on below the release angle).

### 14.2 Mechanism: hold-up reserve on the knee branch, scripted descent

1. **Reserve.** A capacitor (supercapacitor) bank behind an ideal-diode or blocking diode from the main bus, so that when the bus collapses the bank, not the bus, feeds the **leg loads**: the two 12 V hip/knee branches (hips and knees), the two 12 V ankle branches and the logic converter (ESP32-S3 and IMU). The hip and ankle holds are included since the parent answered Q3 yes (Jade's call for Craig's review; section 14.3). The SBC, arms, hands, head and the 6 V branches are **not** on the reserve. The legs' toe servos share the 6 V "toes + arm" branch with the arm (`docs/overview/SYSTEMS_SPEC.md` section 11); they are not on the reserve, so they go limp with the arms (toes are passive-compliant in the standing controller).
2. **Trigger.** (a) Knee-converter input voltage on the bus side of the diode below **12.8 V** for more than a debounce time (TBD, bench; 12.8 V is 0.3 V above the repo's 12.5 V converter working cutoff, `docs/overview/SYSTEMS_SPEC.md`, the "Converter cutoff" row), sensed by an ESP32-S3 ADC channel and, as the hardware path, a comparator (part TBD); or (b) the main contactor's auxiliary contact opening (part TBD). A bus collapse faster than the firmware loop triggers on (b) or the comparator.
3. **Action.** The firmware freezes the gait, keeps the Dynamixel torque on, and ramps the two knee goal positions from the present angle to **90°** at the descent-rate limit, by setting the Profile Velocity register to the equivalent of 30°/s (about 5 rpm; the register unit is given in the e-Manual, https://emanual.robotis.com/docs/en/dxl/x/xh540-w150/, and is to be confirmed on the bench), then **holds 2 s** at 90° (a choice), **continues the descent at 10°/s from 90° to the 135° flexion stop (the seated crouch)**, and only then sets torque off. There is no free drop (answered by the parent for Craig's review, Q4).
4. **Descent-rate limits: 30°/s per knee from the start to 90°, and 10°/s from 90° to 135°** (choices, not sourced). It is 5–6 % of the scaled speed bar (505–576°/s) and sets the time and the energy below; a faster descent needs a smaller reserve but lands harder.
5. **Crouch angle: 90°** on every size. It is inside the 100° spring-assisted cap, it is the bend every torque table in this document supports at 1.5× margin, and it never reaches the stage-2 release angle (section 15), so the release hardware cannot interfere.
6. **After the 2 s hold at 90°: no free drop.** The knees continue at 10°/s to the 135° flexion stop (the seated crouch), then go limp. The earlier text said the knees went limp after the hold, which let the centre of mass drop 71 / 82 / 93 / 93 / 77 / 87 mm (S / M / L / HD / HD-S / HD-M; 2 × 110 s × (cos 45° − cos 67.5°)), losing 8.6 / 10.9 / 13.7 / 14.9 / 10.7 / 13.4 J (estimate, at the high-end masses). The slow continuation removes that drop. The stage-2 keeper stays latched, so the stage-2 spring stays engaged; at 135° the knee's net torque after both springs is 5.57 / 5.58 / 4.12 / 3.88 / 5.71 / 4.34 N·m, a stall margin of 1.28 / 1.27 / 1.72 / 1.83 / 1.24 / 1.64× (below the 1.5× design line at S, M and HD-S, but inside stall: the XH540 can still drive it, for a few seconds only). The seated pose rests the thigh on the calf and the shanks on the ground; the contact and any padding are TBD (fabricator).

### 14.3 Time to the seated crouch and reserve energy (per size)

**Revised for the parent answers (Jade's call for Craig's review): the hip and ankle holds are in the reserve (Q3), and the descent continues past 90° at 10°/s to the 135° flexion stop (Q4).**

Method, knees: net knee torque (two legs, per knee) is the static load torque of section 4.3 less the stage-1 assist and, above its engagement angle, the stage-2 spring (section 9.6). Current = torque ÷ 1.449 N·m/A (7.1 N·m ÷ 4.9 A, from the XH540 datasheet) plus 40 mA standby (e-Manual); electrical power = 11.5 V × current per knee, integrated over each phase; 0.9 converter efficiency (the repo's bound). Back-driving energy returned to the bus is ignored (conservative). Start angles are the straighter stances that are the default since Craig's 10:40 PM PT decision (S 25.0°, M 20.0°, L 15.5°, HD 14.5°; HD-S 20.0°, HD-M 16.0° from the size ladder).

Method, hips and ankles (the repo's static leg-joint model, `sim/unit1_sim.py` `leg_rows`): each hip joint (pitch MX-64AT, roll XM540-W270-T, yaw XM430-W350-T; 2 of each) holds the upper-body mass with the CoM 10 mm off the axis (the repo's assumption), two-leg share; each ankle joint (pitch and roll, STS3250; 4) holds the mass less 0.06 kg at the same 10 mm offset. Current = stall current × torque ÷ stall torque plus standby (Dynamixel 40 mA; STS3250 idle 24 mA, Feetech specification). The hip yaw and the ankle roll are included at the same torque, which is conservative. Logic 2 W (placeholder, TBD).

| Item | S | M | L | HD | HD-S | HD-M |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Phase 1: stance to 90° at 30°/s | 2.17 s | 2.33 s | 2.48 s | 2.52 s | 2.33 s | 2.47 s |
| Hold at 90° | 2.00 s | 2.00 s | 2.00 s | 2.00 s | 2.00 s | 2.00 s |
| Phase 2: 90° to 135° at 10°/s | 4.50 s | 4.50 s | 4.50 s | 4.50 s | 4.50 s | 4.50 s |
| **Total powered time** | **8.67 s** | **8.83 s** | **8.98 s** | **9.02 s** | **8.83 s** | **8.97 s** |
| Knees, both: phase 1 / hold / phase 2 | 95 / 135 / 357 J | 120 / 152 / 379 J | 146 / 152 / 328 J | 152 / 152 / 320 J | 119 / 152 / 383 J | 142 / 152 / 336 J |
| Hip and ankle hold current (10 mm CoM offset) | 4.17 A | 4.46 A | 4.85 A | 5.26 A | 4.75 A | 5.09 A |
| Hip and ankle hold energy, total powered time | 416 J | 453 J | 502 J | 546 J | 482 J | 525 J |
| Controller and logic, 2 W | 17 J | 18 J | 18 J | 18 J | 18 J | 18 J |
| **Reserve energy at the bank (÷ 0.9)** | **1,133 J** | **1,246 J** | **1,273 J** | **1,320 J** | **1,282 J** | **1,303 J** |
| **Bank capacitance, usable window 12.8 V → 11.5 V** (the i6A4W needs Vin > Vo) | **71.7 F** | **78.9 F** | **80.6 F** | **83.6 F** | **81.2 F** | **82.5 F** |
| **Bank capacitance if the converters and servos are proven to 10.0 V** (their stated minimum) | **35.5 F** | **39.0 F** | **39.9 F** | **41.3 F** | **40.2 F** | **40.8 F** |
| For comparison, the earlier bank (knees only, to 90° plus the 2 s hold, then limp) | 264 J / 16.7 F / 8.3 F | 312 J / 19.8 F / 9.8 F | 341 J / 21.6 F / 10.7 F | 348 J / 22.0 F / 10.9 F | 311 J / 19.7 F / 9.7 F | 337 J / 21.3 F / 10.6 F |
| Sensitivity: CoM offset 50 mm instead of 10 mm (hips and ankles) | 2,831 J / 179 F / 89 F | 3,109 J / 197 F / 97 F | 3,347 J / 212 F / 105 F | 3,591 J / 227 F / 113 F | 3,274 J / 207 F / 103 F | 3,483 J / 221 F / 109 F |

Capacitance = 2 E / (V_high² − V_low²): the denominator is 31.59 V² for 12.8 → 11.5 V and 63.84 V² for 12.8 → 10.0 V. The reserve is about **4× the earlier knee-only bank** in energy and capacitance, because the second descent phase (4.5 s at the deepest, most loaded flexion) and the hip and ankle holds are now in it. The 10 mm CoM offset is the repo's assumption for a balanced stance; if the lowering lets the CoM move further off the hip and ankle axes (a crouch is not a balanced stance), the sensitivity row shows the bank grows by about 2.5×. The bank's working voltage rating, ESR, charge circuit and part picks are TBD (fabricator); the bank must be rated above the 16.8 V pack maximum. **Without the 2 s hold** at 90° the bank would be 872 / 959 / 975 / 1,012 / 987 / 1,000 J (55.2 / 60.7 / 61.7 / 64.1 / 62.5 / 63.3 F on the 12.8 → 11.5 V window).

### 14.4 Kill switch: a controlled stop (Craig's decision, 2026-12-09 11:23 PM PT)

**Decision (Craig):** the kill switch **triggers the controlled lowering**; it is not an instant total cut. This revises the requirement in `docs/overview/SYSTEMS_SPEC.md` section 8 ("cuts all power instantly"). **The kill switch is now a controlled stop, like stop category 1 of IEC 60204-1 (power removed after the controlled stop), rather than an instant cut like category 0.** The standard itself was not read; the category names are used by analogy only.

**Sequence on a kill-switch press:**

1. **At once:** the non-leg loads are cut: SBC branch, both arm branches, both hand packs, head and face, and the 6 V toe/arm branches. Implemented by a contactor (or contactors) in the feeds of those branches, opened by the kill switch with no firmware involved (part TBD, fabricator).
2. **Legs:** the leg branches (two hip/knee, two ankle) and the logic converter stay powered from the reserve bank, which is isolated from the main bus by its diode. The firmware (ESP32-S3, on the reserve) runs the lowering: stance to 90° at 30°/s, 2 s hold, 90° to 135° at 10°/s, then torque off.
3. **Full cut at the end:** when the knees reach 135° (position read-back) the leg-branch contactor opens and the bank is disconnected from the legs. 
4. **Max-time watchdog:** a hardware timer (independent of the firmware; part TBD) starts at the kill-switch press and **forces the full cut at 15 s** (Jade's call for Craig's review). The longest lowering is 9.02 s (HD), so 15 s leaves about 6 s of margin; if the firmware hangs, the legs are still cut at 15 s.
5. **Unplanned power loss** (pack or BMS cut-off, a blown fuse, a connector failure) runs the same lowering on the reserve; the end-of-lowering full cut and the watchdog apply as well.

**Manual service disconnect (Jade's call for Craig's review).** A separate, clearly marked manual disconnect, for maintenance and fire, cuts **everything instantly, including the reserve bank**: it opens the battery main feed (the existing kill-switch/contactor path of `docs/overview/SYSTEMS_SPEC.md` section 8, Gigavac GV200MAB-1) and disconnects the bank from the leg branches, so the robot goes limp at once. It is one-way until manually reset.

**Discharging the bank.** The bank stores 0.5 × C × V² at the 16.8 V pack maximum: **10.1 / 11.1 / 11.4 / 11.8 / 11.5 / 11.6 kJ** at S / M / L / HD / HD-S / HD-M (C = 71.7–83.6 F), so it must be discharged before anyone works on it. Spec: (a) a **permanent bleed resistor** across the bank that brings it from 16.8 V to below 5 V in at most 10 min after the battery is disconnected (about 5.9–6.9 Ω, dissipating about 41–48 W continuously at 16.8 V while the robot runs, which is a large standing loss, so it should be a **switched** bleeder, closed only when the battery is disconnected or the service disconnect is used: TBD, fabricator); (b) a **discharge resistor switched in by the service disconnect** that brings the bank below 5 V in **60 s** (R ≈ 0.6–0.7 Ω, peak power 410–480 W, 9–11 kJ in total, average about 150–180 W over the minute); (c) an indicator (LED or meter across the bank) that shows the bank is below 5 V. The resistor power ratings, the switching contact and the indicator are TBD, for the fabricator. A 10 s discharge would need about 2.5 kW peak, so 60 s is used.

### 14.7 Where the reserve bank sits: load side of the contactor (Jade's call for Craig's review; from the TinyBMS job, 554884c)

**Placement.** The TinyBMS job found that a BMS trip opens the GV200 contactor instantly, which would bypass the controlled lowering. The reserve bank is therefore specified **on the load side of the GV200 contactor**, charged from the bus through its blocking or ideal diode. Then a BMS trip, a kill-switch press, a main-fuse opening or a pack connector failure all remove the pack from the bus but leave the bank feeding the leg branches, and the lowering runs. The bank must not be on the battery side of the contactor, and it must not be able to back-feed the pack through the diode. Where the bank physically sits depends on the layout that needs-OK 1a leaves open (section 14.8).

**Cases where keeping the bank connected is not safe, and how to tell them apart.** The bank is a second energy source on the load side. If the fault is on the load side, feeding it from the bank keeps the fault alive.

| Case | Lowering from the bank? | How it is told apart (spec level) |
| :--- | :--- | :--- |
| Pack or BMS cut-off for a cell fault that is not a short (cell undervoltage, overtemperature), connector failure, main fuse open | **Yes**: the load side is intact | Bus voltage collapses while the load-side current is normal |
| BMS trip for pack overcurrent or a short on the load side (a shorted branch, a shorted converter input) | **No**: the bank would feed the short | Load-side current above the trip level, or the bus voltage collapses and stays at zero while the bank feeds it; a bank-side fuse or the bank's own current limit must open |
| BMS trip for a cell overvoltage or charge fault | Yes, harmless (no load-side fault) | No overcurrent |
| Kill-switch press (controlled stop) | **Yes**, by Craig's decision | The kill-switch contact is a deliberate signal |
| Service disconnect (maintenance, fire) | **No**: it isolates the bank too | Manual |

**Spec.** A bank-side fuse or current limit (part TBD, fabricator) between the bank and the leg branches, rated above the lowering current (about 11–13 A at 11.5 V, section 14.8) and below the level that would sustain a load-side short; the value is TBD until the short-circuit behaviour of the branches is known. A load-side fault detector (current sensor on the load side, the Hall sensor of the TinyBMS set is on the pack side) is TBD. Until that is settled, the safe default is that the bank stays connected for the lowering and the bank-side fuse is the only protection.

### 14.5 Bench test entry

**B28** in `docs/BENCH_PROCEDURES.md`: lowering time and angle against the table through both phases (to 90°, hold, to 135°), reserve voltage at the end, hip and ankle hold current, gear back-driving with torque off. **B30** (new): the kill switch as a controlled stop, the watchdog full cut at 15 s, the service disconnect, and the bank discharge.

### 14.6 If the AK60-6 is ever adopted

The same reserve concept applies on the 24 V knee supply (6S: sag to 18.75 V, driver minimum from section 12). **6S note (2026-12-09):** the AK45-10 knees were adopted instead (11:37 PM PT) and the whole bus went to 6S; the reserve redo is section 14.8a. Passive damping by shorted motor phases is the one extra option the actuator would give (a phase-short circuit that the V2.2 driver does not document: TBD); it cannot hold the stance, which still needs current, so the reserve stays.

### 14.8 Mass and volume reality check of the reserve (estimate, design level, no part pick)

**Basis.** Required capacitance C = 2 E / (V_high² − V_low²) from the 12.8 V bus start, for window A (to 11.5 V) and window B (to 10.0 V, only if the converters and servos are proven to 10 V). Three energy cases: the full lowering (1,133–1,320 J, section 14.3), without the 2 s hold (872–1,012 J), and powered descent only to 90° (225–344 J, computed with the same model: phase 1 knees plus hip and ankle hold plus logic over phase 1, ÷ 0.9). Published hardware classes used for the estimate:

- **Maxwell BMOD0058 E016 module, 16 V 58 F:** 0.63 kg, 226.5 × 49.5 × 76 mm = 852 cm³ ([Maxwell datasheet](https://maxwell.com/wp-content/uploads/2021/08/3003212.2_Datasheet_BMOD0058-E016-C02.pdf); [TME listing](https://www.tme.com/us/en-us/details/bmod0058e016b02/supercapacitors/maxwell-technologies/bmod0058-e016-b02/)). Rated 16 V; the absolute maximum is 17 V and the surge 16.8 V in one datasheet revision, so charging it from a 16.8 V pack leaves no margin: a charge limiter is TBD.
- **Maxwell BCAP0350 cell, 2.7 V 350 F:** 60 g, Ø33.3 × 61.5 mm = 53.6 cm³ ([Maxwell product matrix](https://maxwell.com/wp-content/uploads/2021/08/ProductMatrix.pdf); [datasheet](https://maxwell.com/wp-content/uploads/2021/08/2.7V-350F_ds_3002974-EN.3_20200908.pdf)). 6S is 58.3 F and 16.2 V, **below the 16.8 V pack maximum, so 6S is not voltage-safe** unless the charge is limited. 7S is 50 F and 18.9 V, safe. Balancing and mounting hardware are not included (add about 10–20 %, a guess).
- **Small LiFePO4 hold-up pack class, Bioenno 12 V 4.5 Ah** (BLF-12045W, 76 × 57 × 71 mm = 308 cm³, 0.5 kg, 9 A continuous) and **12 V 6 Ah** (BLF-1206, about 108 × 67 × 54 mm = 391 cm³, 0.79 kg, 12 A continuous) ([Bioenno energy storage table](https://www.bioennopower.com/pages/energy-storage); [BLF-12045W page](https://www.bioennopower.com/products/12v-4-5ah-lfp-battery-pvc-pack)).

**Current during the lowering** (at 11.5 V, both knees at the 135° deepest load, plus hip and ankle holds and logic): about **12.1 / 12.4 / 10.8 / 10.9 / 12.9 / 11.3 A** at S / M / L / HD / HD-S / HD-M, about 138–165 W on the battery side. A hold-up pack must supply that current for up to 9 s, not just the energy (1,320 J is only 0.37 Wh).

| Reserve option (estimate) | S | M | L | HD | HD-S | HD-M |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Full lowering, window A (12.8 → 11.5 V), C | 71.7 F | 78.9 F | 80.6 F | 83.6 F | 81.2 F | 82.5 F |
| &nbsp;&nbsp;16 V 58 F modules | 2: **1.26 kg, 1,704 cm³** | 2: 1.26 kg, 1,704 cm³ | 2 | 2 | 2 | 2 |
| &nbsp;&nbsp;350 F cells, 7S strings (18.9 V) | 2 strings, 14 cells: **0.84 kg, 750 cm³** | 2 strings: 0.84 kg, 750 cm³ | 2 | 2 | 2 | 2 |
| &nbsp;&nbsp;350 F cells, 6S strings (16.2 V, not voltage-safe) | 2 strings, 12 cells: 0.72 kg, 643 cm³ | same | same | same | same | same |
| Full lowering, window B (12.8 → 10.0 V), C | 35.5 F | 39.0 F | 39.9 F | 41.3 F | 40.2 F | 40.8 F |
| &nbsp;&nbsp;16 V 58 F modules | 1: **0.63 kg, 852 cm³** | 1 | 1 | 1 | 1 | 1 |
| &nbsp;&nbsp;350 F cells, 7S | 1 string, 7 cells: **0.42 kg, 375 cm³** | 1 | 1 | 1 | 1 | 1 |
| No 2 s hold, window A, C | 55.2 F | 60.7 F | 61.7 F | 64.1 F | 62.5 F | 63.3 F |
| &nbsp;&nbsp;16 V 58 F modules | 1: 0.63 kg, 852 cm³ | 2: 1.26 kg, 1,704 cm³ | 2 | 2 | 2 | 2 |
| &nbsp;&nbsp;350 F cells, 7S | 2 strings: 0.84 kg, 750 cm³ | 2 | 2 | 2 | 2 | 2 |
| Powered to 90° only, window A, C | 14.2 F | 17.2 F | 20.3 F | 21.8 F | 17.7 F | 20.5 F |
| &nbsp;&nbsp;16 V 58 F module / 7S cells | 1 module 0.63 kg, 852 cm³ / 1 string 0.42 kg, 375 cm³ | same | same | same | same | same |
| **Small LiFePO4 hold-up pack** (any energy case) | **0.5–0.8 kg, 308–391 cm³** | same | same | same | same | same |

**Does it fit, and what does it do to the mass cap?** Mass is not the problem: the headroom to the 27.2 kg cap at the high end is 14.97 / 13.77 / 12.15 / 10.90 / 13.12 / 11.70 kg at S / M / L / HD / HD-S / HD-M, so even the heaviest option (two modules, 1.26 kg) leaves 9.6 kg or more. **Volume is the problem:** the contactor and the five Blue Sea 5028 fuse blocks (1,508 cm³ together, the contactor 327 cm³) already have no home (needs-OK 1a), and every torso is 170–289 % full with the real parts. Two modules add 1,704 cm³, more than that homeless set; two 7S cell strings add 750 cm³; the smallest LiFePO4 pack adds 308 cm³. None of these has a home, and the reserve would make needs-OK 1a harder. The diode, fuse, charge limiter and discharge parts of sections 14.4 and 14.7 are extra and not counted.

**Options for Craig (not applied; each needs Craig's OK):**

1. **Drop the 2 s hold at 90°** (872–1,012 J): does not shrink the hardware at window A except at S (two modules become one, 1.26 → 0.63 kg), the phase 2 descent to 135° stays powered, so it keeps the parent's no-free-drop answer (Q4).
2. **Powered descent only to 90°, then let the springs and damping finish** (225–344 J): one module or one 7S string at window A, but it is a free drop from 90°, which Craig's Q4 answer ruled out.
3. **Use the 12.8 → 10.0 V window** (35.5–41.4 F): halves the supercap hardware (one module 0.63 kg / 852 cm³, or one 7S string 0.42 kg / 375 cm³), **if** the i6A4W-type converter and the servos are proven down to 10 V on the bench. The knee torque margin at 10 V is not checked here.
4. **Small LiFePO4 (or Li-ion) hold-up pack on the load side of the contactor** (section 14.7): 0.5–0.8 kg, 308–391 cm³, far more energy than needed; it must supply 11–13 A for 9 s (the 4.5 Ah class is rated 9 A continuous, the 6 Ah class 12 A, so the current rating decides, not the capacity), and it adds a second lithium source with its own protection.

**Recommendation (Jade's call, needs Craig's OK):** option 4, the small LiFePO4 hold-up pack on the load side, because it is the smallest and lightest of the options that keep Craig's Q4 decision (no free drop, continue to 135°) and it does not depend on proving a 10 V floor. Option 3 is the fallback if Craig prefers no second lithium source. Nothing is applied.

### 14.8a Redo of 14.8 for the 6S bus with AK45-10 knees (estimate, design level, no part pick; `docs/electrical/POWER_6S.md` section 7, `bom/power_6s.py`)

**What changed.** Craig approved the CubeMars AK45-10 knees at every size (11:37 PM PT), so the main pack goes to 6S (25.2 V full, 18.0 V BMS cut) and the knees run from the bus. **Window: 18.3 → 15.0 V** (trigger 0.3 V above the pack cut as on 4S; the floor is the AK48 driver's 15 V allowable minimum, a datasheet limit). **Energy:** same lowering profile, hold, 135° phase, hip and ankle holds and logic as 14.3; the AK45-10 draws torque ÷ 1.4 N·m/A + 0.05 A from the bus (an upper estimate). The 4S numbers of 14.8 stay above as the 4S record.

**Current during the lowering** (at 15.0 V): 6S **10.9 / 11.5 / 11.1 / 11.5 / 11.9 / 11.3 A** at S / M / L / HD / HD-S / HD-M (4S at 11.5 V: 12.1 / 12.4 / 10.8 / 10.9 / 12.9 / 11.3 A).

| Reserve option (estimate) | S | M | L | HD | HD-S | HD-M |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Full lowering, energy: **6S** (4S) | **1,363 J** (1,133 J) | **1,501 J** (1,246 J) | **1,518 J** (1,273 J) | **1,564 J** (1,320 J) | **1,538 J** (1,282 J) | **1,550 J** (1,303 J) |
| Full lowering, C: **6S, 18.3 → 15.0 V** (4S window A) | **24.8 F** (71.7 F) | **27.3 F** (78.9 F) | **27.6 F** (80.6 F) | **28.5 F** (83.6 F) | **28.0 F** (81.2 F) | **28.2 F** (82.5 F) |
| &nbsp;&nbsp;350 F cells, one **10S** string (35 F, 27 V) | 1 string: **0.60 kg, 536 cm³** (4S: 2 × 7S, 0.84 kg, 750 cm³) | 1 | 1 | 1 | 1 | 1 |
| &nbsp;&nbsp;16 V 58 F modules, **2 in series** (29 F, 32 V) | 2: 1.26 kg, 1,704 cm³ (4S: 2 in parallel, same mass and volume) | 2 (1.06 ×) | 2 (1.05 ×) | 2 (**1.02 ×**) | 2 (1.04 ×) | 2 (1.03 ×) |
| &nbsp;&nbsp;350 F cells, 7S strings (18.9 V) | **not voltage-safe on 6S** (25.2 V full) | same | same | same | same | same |
| No 2 s hold, **6S** energy / C (4S window A C) | 1,049 J / 19.1 F (55.2 F) | 1,154 J / 21.0 F (60.7 F) | 1,161 J / 21.1 F (61.7 F) | 1,197 J / 21.8 F (64.1 F) | 1,184 J / 21.5 F (62.5 F) | 1,187 J / 21.6 F (63.3 F) |
| Powered to 90° only, **6S** energy / C (4S window A C) | 263 J / 4.8 F (14.2 F) | 319 J / 5.8 F (17.2 F) | 379 J / 6.9 F (20.3 F) | 404 J / 7.3 F (21.8 F) | 326 J / 5.9 F (17.7 F) | 380 J / 6.9 F (20.5 F) |
| &nbsp;&nbsp;hardware for either smaller case | the same one 10S string or two modules: at 6S the **voltage**, not the energy, sets the minimum (a smaller-cell 10S string is possible but not sourced: TBD) | same | same | same | same | same |
| Window B (to 10.0 V) | **does not exist on 6S** (AK48 minimum 15 V) | | | | | |
| **Small LiFePO4 hold-up pack** | **7S LiFePO4** (about 25.5 V full, under the 28 V driver maximum; 8S at 29.2 V is over it): **part, mass and volume TBD** (4S: Bioenno 12 V, 0.5–0.8 kg, 308–391 cm³; these cannot hold a 15 V floor) | same | same | same | same | same |

**Mass cap.** Headroom at the high end after the 6S power changes (before the AK45-10 knee mass, which the knee job adds): 14.26 / 13.03 / 11.35 / 10.11 / 12.81 / 10.91 kg (with the rear pod of Craig's 11:56 PM PT decision) at S / M / L / HD / HD-S / HD-M. Mass is still not the problem. **Volume:** the 10S string (536 cm³ before mounting, about 590–640 cm³ with it) is smaller than the 4S full-lowering answer (750 cm³) but larger than the 375 cm³ bank envelope of the rear electronics pod (Craig 11:56 PM PT), whose placeholder is one 7S string (0.42 kg), and a 7S string is not voltage-safe on 6S. So the pod's bank line needs either a bigger envelope (about 536–640 cm³, 0.60 kg, +0.18 kg) or another part; reported, not changed here.

**Options for Craig (same set as 14.8; not applied; each needs Craig's OK):**

1. **Drop the 2 s hold at 90°** (6S 1,049–1,197 J; 4S 872–1,012 J): at 6S it **does not shrink the hardware** (one 10S string covers the full lowering already).
2. **Powered descent only to 90°** (6S 263–404 J; 4S 225–344 J): no hardware saving with the sourced parts either, and it is the free drop Craig's Q4 answer ruled out.
3. **Wider voltage window:** **not available on 6S**. On 4S it was 12.8 → 10.0 V if the converters and servos were proven to 10 V; on 6S the floor is the AK45-10 driver's 15 V datasheet minimum.
4. **Small lithium hold-up pack on the load side** (14.7): must be a **7S LiFePO4** on 6S; part, mass and volume TBD (not sourced in this pass); it must supply about 11–12 A for 9 s, and it is still a second lithium source with its own protection.
5. **Supercap strings (the hardware rows above):** one 10S string of 350 F cells, 0.60 kg, 536 cm³ before mounting, covers the full lowering at every size (1.23–1.41 ×); two 16 V 58 F modules in series cover it only just (1.02–1.17 ×) at 1.26 kg and 1,704 cm³.

**Recommendation format (Jade's call, needs Craig's OK; no pick, Craig decides):** the 4S recommendation (option 4) rested on the LiFePO4 pack being the smallest sourced part. At 6S that pack is not sourced (7S), while the 10S supercap string is sourced, covers every size with margin and keeps Q4 (no free drop, continue to 135°). Both are listed for Craig; nothing is applied. The discharge spec of 14.4 at 25.2 V: about 11.1 kJ in the 10S string; bleed about 10.6 Ω (10 min), service discharge about 1.06 Ω (60 s, about 600 W peak) (`docs/electrical/POWER_6S.md` section 7).

## 15. Stage-2 spring release: kneeling and sitting beyond the 100° spring-assisted cap (Craig's decision, 2026-12-09 10:59 PM PT; design, estimates)

**Decision (Craig, step 4):** design a release so the knee can fully kneel and sit beyond the 100° cap, a mechanism that disengages the assist springs past about 100° or on command. Delivered here: the mechanism, its CAD (`cad/knee_assist.scad`, parts `keeper`, `gate`, `assembly_release`), parts, mass and cost, the controller behaviour as a spec only (no firmware change), and a bench test (B29). It stays compatible with the controlled lowering of section 14 (the crouch is 90°, below the release angle, and the keeper is fail-engaged).

### 15.1 What has to be released, and what does not

Stage 1 (0.355 N·m class) needs no release: its torque at 135° is 0.40–0.43 N·m (section 9.4; HD-S and HD-M 0.411 / 0.430), 16–17× below the servo stall, so it can stay engaged to the 135° stop. **Only stage 2 is released.** It is the stage that reaches 5.5–7.0 N·m at 135° (section 9.6) if driven there.

### 15.2 Mechanism: commanded cord keeper (fail-engaged)

- The stage-2 dog and drum 2 are **unchanged**: the dowel keeps pushing the lug through the whole 0–135° range and the lug never passes the dowel, so drum 2 stays coupled to the knee and no part has to be re-timed.
- What is switched is the **cord tension**. The stage-2 cord ends in a crimped ferrule seated in a **keeper** on the second spring's slider (CAD: `keeper`). A sliding **gate** plate with a keyhole retains it: the narrow slot (1.5 mm, against the 3.4 mm ferrule) is latched and carries the cord tension; the round hole (3.9 mm) lets the ferrule pass (released). A return spring holds the gate latched; a small push actuator (solenoid or micro servo, **part TBD**, envelope 10 × 12 × 16 mm in the CAD) moves it 4.0 mm to release. **Unpowered means latched**, so a power loss never releases the spring.
- When released the spring slider returns to its stop and drum 2 turns freely, dragged by the dowel; the free cord winds onto drum 2 and carries the ferrule toward the drum. A light **take-up tether** (an elastic of about 2 N, at least 10 mm of stretch; **TBD, not drawn**) draws the ferrule back to its seat as the knee comes back, and the lug follows the dowel back down.
- **Re-arm.** When the knee is back below the release angle and a seat sensor (microswitch or Hall switch, **part TBD**) shows the ferrule seated, the actuator is de-energised and the gate latches behind it. Until then the knee is limited to 100° of flexion.
- **Rejected alternatives (numbers).** (a) *Passive trip pawl* (the lug on a spring-loaded sliding pawl that retracts at the cap): it must hold the dowel force at the 100° stop, 113 N (M), 330 N (L), 329 N (HD), 77 N (HD-S) and 251 N (HD-M); with a lead face tilted 20° from the axis (tan 20° = 0.36, steeper than the friction angle for an assumed μ of 0.2) the plunger preload is at least 41 / 120 / 120 / 28 / 91 N, which cannot be packaged in a 17–29 mm drum. (b) *Cam-driven dowel* acting through the gap between the drums: the 3 mm gap is swept by the dowel and the lug, so no fixed cam surface can sit in it. (c) *Axially shifting drum 2*: the fork needs at least μ × load (66 N at L, assumed μ of 0.2) under the full cord load and loses the lug re-engagement timing. The cord keeper acts on a 1 mm cord, away from the drums.

### 15.3 Loads at the release point (estimates; stage-2 rule of section 9.6, engagement 60° M, 56° L, 52° HD)

| Item | M | L | HD | HD-S (60°) | HD-M (56°) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Cord tension at the 100° release point | 85 N | 248 N | 247 N | 58 N | 188 N |
| Stage-2 torque there | 0.86 N·m | 2.83 | 3.53 | 0.69 | 2.53 |
| Gate friction to slide it (0.2 × tension, assumed μ) | 17 N | 50 N | 49 N | 12 N | 38 N |
| Force needed at the push actuator through a 4:1 lever (estimate) | 4 N | 12 N | 12 N | 3 N | 9 N |
| Cord and ferrule rating needed (at least 2×) | 170 N | 496 N | 494 N | 116 N | 376 N |

S has no second spring and no release. The cord rating and the crimp rating are **TBD** (not sourced). When released, the servo no longer has the spring: the unloaded hold at 135° is only the stage-1 torque (0.40–0.43 N·m).

### 15.4 Controller and firmware behaviour (spec only; `firmware/` is not changed)

1. **States:** ARMED (latched, flexion limited to 100°) and RELEASED (flexion allowed to 135°).
2. **Release request:** only from the sit or kneel behaviour (never from walking, never from the controlled lowering), and only with the leg unloaded: the weight load is carried by the ground or the seat. At the moment of release the net load torque the knee must absorb steps up by the stage-2 torque (table above), so the servo torque limit is raised to its allowed ceiling for the step and the descent through 98–102° is slowed to at most 10°/s (estimates, to be set on the bench).
3. **Sequence:** reach 98° → hold → pulse the actuator → wait for the gate-open confirmation (sensor TBD) → continue to the goal (up to 135°).
4. **Return:** extend to 98°, wait for the seat sensor, de-energise the actuator, confirm latched, then allow normal walking range again.
5. **Faults:** if the gate does not confirm open, stay at 100°; if the seat is not confirmed on return, keep the flexion limited to 100° and the walking gait disabled, and report it.
6. **Power loss or controlled lowering (section 14):** the keeper stays latched; the lowering goes to 90° only.

### 15.5 Parts, mass and cost (per knee, M, L, HD, HD-S, HD-M; S none)

| Part | Mass | Cost |
| :--- | :--- | :--- |
| Keeper, printed in the frame resin (CAD `keeper`, 1.895 cm³) | 2.3 g | $0.35 (resin at $0.155 per printed gram) |
| Gate plate, steel shim 1.6 mm (CAD `gate`, about 0.17 cm³ at 7.85 g/cm³; material TBD) | 1.3 g | TBD |
| Ferrule on the stage-2 cord, return spring for the gate, take-up tether, seat sensor | about 0.8 g | TBD |
| Push actuator (solenoid or micro servo, envelope 10 × 12 × 16 mm) | TBD | TBD |
| **Per knee, without the actuator** | **about 4.4 g** | **$0.35 priced; the rest TBD** |
| **Per robot (two knees), without the actuators** | **about 8.8 g** | **$0.70 priced; the rest TBD** |

These are rows in the BOM as unpriced TBD items (for the fabricator to source), together with the second spring itself and drum 2, lug and dowel. The 8.8 g is not added to the mass budget (the budget's fasteners line is a guess and already carries about 78 g at L); the actuators are unpriced and unweighed until a part is picked.

### 15.6 Bench test

**B29** in `docs/BENCH_PROCEDURES.md`: release and re-arm under the stage-2 tension at each size, the actuator force against the gate friction, 1,000 release cycles, the seat sensor, and the unpowered hold (the gate stays latched with the actuator disconnected).

## 16. Craig's 10:59 PM PT decisions, steps 3 to 5: what changed (applied to the XH540-W150-T design)

The AK60-6 failed the fit check (section 13), so steps 3 to 5 are applied to the standing XH540-W150-T design.

**Step 3: second-spring engagement angles (Craig).** **L 56° and HD 52°; M stays at 60°.** **S has no second spring** (the spec of section 9.6 needs none: 1.70× at 90° without it). Craig also said "keep 60° on S and M"; S is left without a second stage because it does not need one, and that is noted for him. **HD-S and HD-M are Jade's calls, for Craig's review** (the size ladder, `docs/overview/SIZE_LADDER_PROPOSAL.md`, landed at 0de5f81 and assumed 60° at both): interpolating the engagement in scale between M (60° at s = 1.15) and HD (52° at s = 1.30) gives **HD-M (s = 1.225) 56°**; **HD-S (s = 1.075) is below M's scale, so it is held at 60°** (its stage 1 alone is 1.99× at 60°, no earlier engagement is needed). The CAD `engage_deg` has rows for M, L and HD; HD-S and HD-M have no CAD row yet (`variant` table), as the size ladder notes.

| Item | M | L | HD | HD-S | HD-M |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Engagement | 60° | 56° | 52° | 60° (Jade's call) | 56° (Jade's call, interpolated) |
| Rate at the cord / preload | 11.3 N/mm / 5 N | 27.6 / 5 | 20.2 / 5 | 6.5 / 5 | 17.6 / 5 |
| Stage-2 torque at 90° / at 100° | 0.66 / 0.86 N·m | 2.20 / 2.83 | 2.81 / 3.53 | 0.53 / 0.69 | 1.97 / 2.53 |
| Working load at 90° / 100° | 65 / 85 N | 193 / 248 | 196 / 247 | 45 / 58 | 146 / 188 |
| Travel, engagement to 90° / 100° | 5.3 / 7.1 mm | 6.8 / 8.8 | 9.5 / 12.0 | 6.2 / 8.3 | 8.0 / 10.3 |
| Stage-1 margin just below engagement | 1.95× | 1.61× | 1.59× | 1.99× | 1.67× |
| Minimum two-leg margin, engagement to 90° | 1.50× | 1.50× | 1.50× | 1.50× | 1.50× |

HD-S and HD-M use the size-ladder masses, 14.16 and 15.58 kg high end (replacing the 14.10 and 15.52 kg placeholders of an earlier draft), and the same solver as the M, L and HD columns. The size ladder's own figures at 60° (HD-S 6.8 N/mm, 0.55 N·m, 47 N; HD-M 20.4 N/mm, 2.01 N·m, 149 N) are about 2–4 % higher because it solved on a slightly higher load basis (its M column is 5.79 N·m at 90°, mine 5.77); the two bases need one common mass table, an open item. **The physical second spring remains TBD for the fabricator**, now as a row in the BOM (all sizes M, L, HD; HD-S and HD-M are not BOM columns yet).

**Step 4: spring release.** Section 15 (CAD in `cad/knee_assist.scad`, parts `keeper`, `gate`, `assembly_release`; about 4.4 g per knee and $0.35 priced, the rest TBD).

**Step 5: L knee pin 5/16 in to 3/8 in (9.525 / 6.223 mm, as HD).** Changed in `cad/unit1_master.scad`, `cad/knee_assist.scad`, `sim/variants.py`, `bom/build_bom.py`, the generated SCALE variant table, `docs/sim/SIM_RESULTS.md`, `docs/build/FAB_GUIDE.md`, `docs/overview/SCALE.md` pin table, `docs/BENCH_PROCEDURES.md` B7 and a new test `test_l_knee_pin_is_three_eighths_inch`. **Mass:** the tube is 40.8 mm² against 32.6 mm², +2.6 g per pin, **+5.2 g per robot at L** (absorbed in the budget's fasteners line, 78 g at L). **Cost:** L's pin row moves to Speedy Metals 4468 at $0.73 per inch (from $0.83 for 4464): **−$0.34 at L** ($11,040.68 → $11,040.34 pro-rata; $11,304.11 → $11,303.77 whole packs). **Pin margin at L:** 62.3 MPa at the simulation's load (3.76×, was 2.04×), and at 3 × the 15.09 kg weight 89.5 MPa (**2.61×, was 1.42×**); with the stage-2 cord load at the 100° stop added arithmetically, **1.67× (was 0.91×)**. The bar wall above and below the 9.575 mm bore at L is 9.51 mm (the repo rule is 3 mm). **Pin load basis, explained (gap, not changed):** the simulation table (`docs/sim/SIM_RESULTS.md` section 7) computes the pin load as 3 × the variant mass in `sim/variants.py` (`total_kg`), L 10.51 kg, giving **309 N**; the figures above use 3 × the current high-end mass of 15.09 kg (`docs/overview/SYSTEMS_SPEC.md` section 12, which adds the selected pack, the dev kit and the skin), giving **444 N**. The two are the same 3× rule on two different mass tables, so the simulation table overstates the pin margin. At the high-end masses the pin margins are S 2.28× (5/16 in), M 1.80× (5/16 in), L 2.62× (3/8 in) and HD 2.25× (3/8 in), against 3.24× / 2.56× / 3.76× / 3.13× in the simulation table. This is not a quick fix: changing the simulation's mass input would move every row of that table and the generated text, and the mass tables themselves differ by the pack, dev-kit and skin items. **Listed as a gap** for the sim job: one common mass basis for the pin check.

### Remaining questions for Craig (design only)

**Closed:**
- **Speed gap (Q1): decided by Craig, 11:23 PM PT:** keep the XH540-W150-T and accept the speed gap; the AK60-6 and AK45-10 options are not adopted (section 13.6).
- **Kill switch and the lowering (Q2): decided by Craig, 11:23 PM PT:** the kill switch triggers the controlled lowering (section 14.4).
- **Stance (Q6):** already decided by Craig at 10:40 PM PT (the straighter stance is the default).

**Answered by the parent, logged as Jade's call for Craig's review:**
- **Hip and ankle holds in the reserve (Q3):** yes, included; the bank is resized (section 14.3).
- **After the 2 s hold (Q4):** no free drop; continue at 10°/s to the 135° flexion stop, then go limp (section 14.2).
- **HD-S and HD-M engagement (Q5):** kept as logged, 60° and 56°.
- **Service disconnect and watchdog:** a separate manual service disconnect that cuts everything instantly, and a 15 s watchdog (section 14.4).

**Still open for Craig:** none from this list. The reserve-bank parts, the watchdog timer, the non-leg and leg contactors, the discharge resistors and the seated-crouch contact are fabricator items (section 11).
