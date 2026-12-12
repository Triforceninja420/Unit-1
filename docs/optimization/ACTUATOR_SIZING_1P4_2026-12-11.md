# ACTUATOR_SIZING_1P4_2026-12-11.md — actuator sizing re-run at a literal 1.2 and 1.4 m/s (before / after, per size and per joint)

Written 2026-12-11, 4:20 PM PT (Jade). Craig approved the re-run at 4:06 PM PT: "Re-run the actuator sizing tables at a literal 1.4 m/s now that the walk target moved." Paper study only: every number is an ESTIMATE from the repo's own sizing machinery (`sim/walk_speed_requirements.py`, `bom/parallel_ankle_rsu.py`), human gait data and datasheet figures already in the repo. **No part, locked decision, controller or sim parameter is changed**; the walking sim was not re-run. Reproduce and check: `python3 sim/actuator_sizing_literal.py` (`--write` rewrites the tables below, `--check` fails if they are stale).

## 1. Verdict

1. **The old tables sized a slower walk than the target.** They sized the human 1.40 m/s walk scaled by √(leg length), the E43 speed of 0.71–0.81 m/s (Froude number 0.22). The target is now the literal 1.2–1.4 m/s (flag E78, commit d323d2f). On Unit-1's 0.24–0.31 m legs, 1.4 m/s is Froude 0.65–0.84 and a human-equivalent speed of 2.42–2.76 m/s, **between the human fast walk (1.75) and the run (3.50)**. No human data set covers that range as one gait, so the gait is a linear bridge between the two entries (ESTIMATE; the ankle study of `docs/mechanical/PARALLEL_ANKLE_RSU.md` already did the same). Section 6b brackets that assumption.
2. **Required vs the old walk, 1.4 m/s over E43, per joint (all sizes):** peak torque ×1.40–1.61 at the hip pitch, ×1.40–1.61 at the hip roll, ×2.15–2.75 at the knee, ×1.19–1.34 at the ankle pitch; peak joint speed ×1.21–1.22, ×1.31–1.43, ×1.31–1.38 and ×1.29–1.39; power ×1.70–1.97, ×1.84–2.30, ×2.83–3.80 and ×2.66–3.51 (table 2).
3. **The AK45-10 knee misses the target at every size:** shortfall ×2.70 (S) to ×3.07 (HD) at 1.4 m/s and ×1.91–2.11 at 1.2 m/s, set by power (19–23 rad/s needed against its 14.5 rad/s no-load speed at 22.2 V). It already missed the E43 walk by ×1.01–1.15.
4. **The hips:** the BOM parts (MX-64AT hip pitch, XM540-W270-T hip roll) fall short by ×3.83–5.05 (hip pitch, power) and ×1.09–1.28 (hip roll). The AK45-10 in the hip (what the walk sim assumes at every leg joint) falls short by ×1.36–1.95 (pitch) and ×1.24–1.88 (roll). The BOM hip pitch cannot do it at any size; this is an open design question (pick 2).
5. **The ankle:** the serial STS3250 pitch misses by ×12.5–14.4 (power: 3.14 rad/s against 12.8–15.7 rad/s) and its roll by ×1.13–1.26 at HD-M, L and HD (passes at S, HD-S, M). The two-DM-J6248P RSU target meets the pitch at ×0.99–1.00 at every size and the roll at ×0.10–0.14. For reference (table 8): the DM-J8006-2EC V1.1, Craig's conditional S / HD-S pick of 3:55 PM PT that his 4:21 PM PT call replaced with the J6248P front stack (commit 3476856), would carry ×0.72 and ×0.74 of the per-motor torque × speed the ankle needs; the J6248P ×0.48–0.54. The pitch sits at ×1.00 because its crank is sized to exactly meet the 1.4 m/s speed corner (`bom/parallel_ankle_rsu.py` `size_crank`): it has no spare speed. At 1.2 m/s it is ×0.91–0.92.
6. **Mass (repo iteration, table 7):** closing the 1.4 m/s requirement with actuator classes of record costs 29.02 kg (S) to 37.14 kg (HD) converged (today 17.88–23.79 kg), under the 40.82 kg cap by 11.80 to 3.68 kg. HD (37.14 kg) is 0.40 kg over the 90 %-of-cap sizing guide of `sim/walk_speed_requirements.py` (36.74 kg), still 3.68 kg under the cap. At 1.2 m/s: 24.08–31.07 kg.

## 2. What changed

- **New:** `sim/actuator_sizing_literal.py` (this report's tables), this report. **Unchanged:** every approved spec, part, controller and sim parameter; `sim/walk_speed_requirements.py` and its JSON still size the E43 gait (kept as history, and they are the "old" column here).
- **Mass budget and torque budget:** design-of-record masses and the BOM do not change (no part changes). The mass cost of the new requirement is table 7; the torque, speed and power requirements are tables 2–4. The ankle numbers equal `docs/mechanical/PARALLEL_ANKLE_RSU.md` section 4 (S 13.1 N·m, 15.7 rad/s at 1.4 m/s), so that doc needs no edit.
- **Dependent specs updated:** `docs/MASTER_SPEC.md` section 2 (the open sizing note), `docs/sim/WALK_MODE_PASS8.md` sections 6 and 7 (open item closed), OPEN_FLAGS B23(g) (closed) and E86 (new, below), DECISIONS (both picks).
- **The companion pick:** the HD turn stays recorded as **not passed** until a turn fix lands. Already recorded in commit ec78a4e; nothing re-done here.

## 3. Method and sources

- **Requirement:** `W.need()` of `sim/walk_speed_requirements.py`: human peak moment (N·m/kg) × robot mass × leg ratio + the full-silicone sleeve torque, × 1.2 margin; peak joint speed from the stride and range of motion, × 1.25 swing headroom; power capability = max(T × 1.25 w / 4, measured human peak power scaled). Today's skin-on mass (`bom/mass_gaps.py`): 17.88, 19.34, 19.97, 22.34, 22.32, 23.79 kg. The ankle pitch adds the stair and sim-balance terms of `bom/parallel_ankle_rsu.py` `requirement()`; the ankle roll is that function's roll requirement (no roll speed is derived in the repo: TBD).
- **Gait:** human-equivalent speed v / √(l_robot / 0.530 × 1740 mm). ≤ 1.40: the normal walk; 1.40–1.75: the walk interpolation; 1.75–3.50: the linear bridge of fast walk to run, all four joints (ESTIMATE).
- **RMS torque (not in the repo's tables before; ESTIMATE):** peak × √(stance duty / 2) (half-sine over the stance; duty 0.62 for a walk falling to 0.40 for a run along the bridge) and peak / √2 at the hip pitch. Against the continuous or rated torque of the part. RMS is reported beside the shortfall, not inside it, because its basis is an estimate on both sides (the MX-64AT and XM540 continuous torque is 20 % of stall, itself an ESTIMATE in `sim/mujoco/servos.py`).
- **Available (datasheet figures already in the repo):** AK45-10 7.0 N·m peak, 2.5 N·m rated, 138.75 rpm (14.5 rad/s) at 22.2 V, 262 g (`sim/mujoco/servos.py`, `bom/ak45_study.py`). MX-64AT and XM540-W270-T at the 11.5 V rail (`sim/mujoco/servos.py`). STS3250: 4.903 N·m, 75 rpm; pitch through the 2.5:1 stage 11.645 N·m, 3.14 rad/s. DM-J6248P: 97 N·m peak, 30 N·m rated, 60 rpm at 24 V scaled to 22.2 V (5.81 rad/s), 660 g; the pair's pitch and roll capability and speed ratios are the worst pose of the ±25° × ±25° grid (`sweep()`), at the crank radius sized for 1.4 m/s.
- **Shortfall factor** = max(required peak torque / available, required speed / no-load speed, required power / (stall × no-load / 4)); above 1.00 the part cannot do it. **Required torque density** = required peak torque / mass of the part there today (table 6).

## 4. Picks for Craig (numbered, [recommended])

1. **What does the AK45-10 knee do about the 1.2–1.4 m/s target?** It is short at every size by ×1.9–3.1 even at the fast-walk-moment lower bound (×1.34–1.60, table 6b). (a) Keep the AK45-10 and the target, record the gap as the 2030 actuator requirement (no part change now) **[recommended]**; (b) lower the target at the small sizes to what the knee carries; (c) ask the daily parts scan to screen candidates against table 3's knee row. The knee row in table 3 is the spec sheet for the fabricator.
2. **The hips of record fall short.** The BOM hip pitch (MX-64AT) is short by ×3.83–5.05 and the hip roll (XM540-W270-T) by ×1.09–1.28 at 1.4 m/s. Should the spec say that the hips move to the AK45-10 class (as the walk sim already assumes at every leg joint), with the part pick for the fabricator? **[recommended: yes; it is still short, ×1.36–1.95, so it is a class floor, not an answer]**
3. **Sizing basis for the unknown gait between fast walk and run.** Use the linear bridge for sizing (as in these tables) and the fast-walk-moment bound (6b, u = 0) as the pass/fail floor for part screening. **[recommended: yes]**
4. **HD mass: 37.14 kg converged at 1.4 m/s is 0.40 kg over the 90 % sizing guide, 3.68 kg under the cap.** Accept it, or hold HD to the guide? **[recommended: accept; keep the cap as the hard limit]**

## 5. For the fabricator (not Craig's items)

- Per joint and size, the required minimum peak torque, no-load speed and power are tables 2 to 4 (required peak N·m, required rad/s at the joint, required W); the class floor for the whole leg is table 7 (smallest specific power, W/kg, that still closes under the cap, 46–55 W/kg at 1.4 m/s).
- Ankle: the DM-J6248P pair has no speed spare at 1.4 m/s; a bench check of the speed corner at 22.2 V (J6248P speed is an ESTIMATE: linear from the 24 V datasheet figure) is needed.
- No supplier, price or lead time is stated in this report.

## 6. Tables (generated; do not edit between the markers)

<!-- BEGIN GENERATED (sim/actuator_sizing_literal.py --write) -->

**0. Summary: shortfall factor (old E43 walk -> literal 1.2 -> literal 1.4 m/s) per joint, actuator and size.** Shortfall = the largest of the required / available factors for peak torque, speed and power; above 1.00 the actuator cannot do it. RMS and the detail are in tables 3 and 4.

| Joint / actuator | S | HD-S | M | HD-M | L | HD |
|---|---|---|---|---|---|---|
| Hip pitch: MX-64AT (BOM) | 1.99 -> 3.25 -> **3.83** | 2.21 -> 3.54 -> **4.16** | 2.33 -> 3.61 -> **4.24** | 2.71 -> 4.06 -> **4.76** | 2.76 -> 4.02 -> **4.71** | 2.97 -> 4.32 -> **5.05** |
| Hip pitch: AK45-10 (as in the walk sim) | 0.87 -> 1.15 -> **1.36** | 0.94 -> 1.26 -> **1.48** | 1.02 -> 1.31 -> **1.53** | 1.23 -> 1.52 -> **1.78** | 1.29 -> 1.54 -> **1.81** | 1.39 -> 1.66 -> **1.95** |
| Hip roll: XM540-W270-T (BOM) | 0.85 -> 1.10 -> **1.22** | 0.82 -> 1.04 -> **1.14** | 0.79 -> 0.98 -> **1.09** | 0.81 -> 1.00 -> **1.20** | 0.86 -> 1.02 -> **1.20** | 0.91 -> 1.09 -> **1.28** |
| Hip roll: AK45-10 (as in the walk sim) | 0.77 -> 1.06 -> **1.24** | 0.90 -> 1.19 -> **1.40** | 0.99 -> 1.26 -> **1.48** | 1.19 -> 1.46 -> **1.71** | 1.26 -> 1.50 -> **1.76** | 1.34 -> 1.60 -> **1.88** |
| Knee: AK45-10 | 1.15 -> 1.91 -> **2.70** | 1.11 -> 1.98 -> **2.81** | 1.08 -> 1.94 -> **2.78** | 1.04 -> 2.08 -> **2.99** | 1.01 -> 1.98 -> **2.87** | 1.08 -> 2.11 -> **3.07** |
| Ankle pitch: STS3250 + 2.5:1 stage (interim) | 3.61 -> 9.03 -> **12.54** | 4.02 -> 9.31 -> **13.12** | 4.28 -> 9.12 -> **13.04** | 4.94 -> 9.68 -> **14.07** | 5.09 -> 9.17 -> **13.55** | 5.43 -> 9.77 -> **14.44** |
| Ankle pitch: 2 x DM-J6248P RSU (target) | 0.72 -> 0.91 -> **0.99** | 0.73 -> 0.91 -> **0.99** | 0.75 -> 0.92 -> **1.00** | 0.76 -> 0.92 -> **1.00** | 0.77 -> 0.92 -> **0.99** | 0.77 -> 0.92 -> **0.99** |
| Ankle roll: STS3250 direct (interim) | 0.72 -> 0.72 -> **0.72** | 0.88 -> 0.88 -> **0.88** | 0.94 -> 0.94 -> **0.94** | 1.13 -> 1.13 -> **1.13** | 1.16 -> 1.16 -> **1.16** | 1.26 -> 1.26 -> **1.26** |
| Ankle roll: 2 x DM-J6248P RSU (target) | 0.10 -> 0.10 -> **0.10** | 0.12 -> 0.12 -> **0.12** | 0.12 -> 0.12 -> **0.12** | 0.13 -> 0.13 -> **0.13** | 0.13 -> 0.13 -> **0.13** | 0.14 -> 0.14 -> **0.14** |

**1. Speeds.** Robot speed v, Froude number v^2/(g l), and the human-equivalent speed v/sqrt(l_robot/l_human) the gait data has to cover (human fast walk 1.75, run 3.50 m/s; the 1.2-1.4 m/s target lands between them). 'Old' is the E43 sizing speed (human 1.40 m/s scaled to the leg).

| Size | Leg mm | Skin-on kg | Old v m/s (E43) | Fr at old | v 1.2: Fr / human-equiv m/s | v 1.4: Fr / human-equiv m/s |
|---|---|---|---|---|---|---|
| S | 238 | 17.88 | 0.71 | 0.22 | 0.62 / 2.36 | 0.84 / 2.76 |
| HD-S | 256 | 19.39 | 0.74 | 0.22 | 0.57 / 2.28 | 0.78 / 2.66 |
| M | 273 | 19.97 | 0.76 | 0.22 | 0.54 / 2.20 | 0.73 / 2.57 |
| HD-M | 292 | 22.34 | 0.79 | 0.22 | 0.50 / 2.13 | 0.69 / 2.49 |
| L | 310 | 22.32 | 0.81 | 0.22 | 0.47 / 2.07 | 0.65 / 2.42 |
| HD | 310 | 23.79 | 0.81 | 0.22 | 0.47 / 2.07 | 0.65 / 2.42 |

**2. Before / after: required peak torque N m (x1.2 margin, sleeve included) / peak joint speed x1.25 rad/s / power capability W**, old E43 walk -> literal 1.2 -> literal 1.4 m/s, today's skin-on mass. Ankle pitch includes the repo's stair and sim balance terms; ankle roll has no speed requirement in the repo (TBD).

| Size | Joint | Old | 1.2 m/s | 1.4 m/s | 1.4 / old (torque, speed, power) |
|---|---|---|---|---|---|
| S | Hip pitch | 5.6 / 12.6 / 18 | 7.7 / 15.3 / 29 | 9.0 / 15.4 / 35 | x1.61, x1.22, x1.97 |
| S | Hip roll | 5.4 / 2.6 / 3 | 7.4 / 3.3 / 6 | 8.7 / 3.7 / 8 | x1.61, x1.43, x2.30 |
| S | Knee | 4.3 / 16.8 / 18 | 8.9 / 21.9 / 49 | 11.8 / 23.2 / 69 | x2.75, x1.38, x3.80 |
| S | Ankle pitch | 9.8 / 11.3 / 33 | 11.5 / 14.4 / 83 | 13.1 / 15.7 / 115 | x1.34, x1.39, x3.51 |
| S | Ankle roll | 3.5 / - / - | 3.5 / - / - | 3.5 / - / - | x1.00, -, - |
| HD-S | Hip pitch | 6.6 / 12.1 / 20 | 8.7 / 14.7 / 32 | 10.2 / 14.8 / 38 | x1.55, x1.22, x1.89 |
| HD-S | Hip roll | 6.3 / 2.5 / 4 | 8.3 / 3.1 / 7 | 9.8 / 3.5 / 8 | x1.55, x1.39, x2.16 |
| HD-S | Knee | 5.1 / 16.2 / 20 | 9.7 / 20.8 / 50 | 13.0 / 22.0 / 71 | x2.57, x1.36, x3.50 |
| HD-S | Ankle pitch | 11.4 / 10.9 / 37 | 12.9 / 13.6 / 85 | 14.8 / 14.8 / 120 | x1.30, x1.36, x3.26 |
| HD-S | Ankle roll | 4.3 / - / - | 4.3 / - / - | 4.3 / - / - | x1.00, -, - |
| M | Hip pitch | 7.2 / 11.7 / 21 | 9.1 / 14.2 / 33 | 10.7 / 14.3 / 38 | x1.50, x1.22, x1.82 |
| M | Hip roll | 7.0 / 2.4 / 4 | 8.9 / 3.0 / 7 | 10.4 / 3.3 / 8 | x1.49, x1.36, x2.04 |
| M | Knee | 5.5 / 15.6 / 22 | 9.9 / 19.9 / 49 | 13.4 / 21.0 / 71 | x2.42, x1.34, x3.26 |
| M | Ankle pitch | 12.6 / 10.6 / 39 | 13.8 / 13.0 / 83 | 15.8 / 14.1 / 119 | x1.26, x1.33, x3.05 |
| M | Ankle roll | 4.6 / - / - | 4.6 / - / - | 4.6 / - / - | x1.00, -, - |
| HD-M | Hip pitch | 8.6 / 11.4 / 24 | 10.6 / 13.8 / 37 | 12.4 / 13.8 / 43 | x1.45, x1.22, x1.76 |
| HD-M | Hip roll | 8.3 / 2.3 / 5 | 10.2 / 2.8 / 7 | 12.0 / 3.1 / 9 | x1.45, x1.34, x1.93 |
| HD-M | Knee | 6.6 / 15.1 / 25 | 11.1 / 19.1 / 53 | 15.1 / 20.1 / 76 | x2.28, x1.33, x3.03 |
| HD-M | Ankle pitch | 15.0 / 10.2 / 45 | 16.1 / 12.4 / 89 | 18.4 / 13.4 / 129 | x1.22, x1.31, x2.85 |
| HD-M | Ankle roll | 5.5 / - / - | 5.5 / - / - | 5.5 / - / - | x1.00, -, - |
| L | Hip pitch | 9.0 / 11.0 / 25 | 10.8 / 13.4 / 36 | 12.7 / 13.4 / 42 | x1.40, x1.21, x1.71 |
| L | Hip roll | 8.8 / 2.3 / 5 | 10.5 / 2.7 / 7 | 12.3 / 3.0 / 9 | x1.40, x1.31, x1.84 |
| L | Knee | 7.0 / 14.7 / 26 | 10.9 / 18.4 / 50 | 15.1 / 19.3 / 73 | x2.16, x1.31, x2.83 |
| L | Ankle pitch | 15.9 / 9.9 / 47 | 16.6 / 11.8 / 84 | 19.0 / 12.8 / 124 | x1.19, x1.29, x2.66 |
| L | Ankle roll | 5.7 / - / - | 5.7 / - / - | 5.7 / - / - | x1.00, -, - |
| HD | Hip pitch | 9.7 / 11.0 / 27 | 11.6 / 13.4 / 39 | 13.6 / 13.4 / 46 | x1.40, x1.21, x1.70 |
| HD | Hip roll | 9.4 / 2.3 / 5 | 11.2 / 2.7 / 8 | 13.2 / 3.0 / 10 | x1.40, x1.31, x1.84 |
| HD | Knee | 7.5 / 14.7 / 28 | 11.7 / 18.4 / 54 | 16.2 / 19.3 / 78 | x2.15, x1.31, x2.83 |
| HD | Ankle pitch | 17.0 / 9.9 / 50 | 17.7 / 11.8 / 89 | 20.2 / 12.8 / 132 | x1.19, x1.29, x2.66 |
| HD | Ankle roll | 6.2 / - / - | 6.2 / - / - | 6.2 / - / - | x1.00, -, - |

**3. Required vs available at a literal 1.4 m/s.** Each cell is required / available. **Shortfall** = the largest of the peak-torque, speed and power factors (above 1.00 the actuator cannot do it) and the metric that sets it. The RMS factor (RMS torque / continuous or rated torque) is an ESTIMATE on both sides (rated figures: AK45-10 and STS3250 rated; MX-64AT and XM540 continuous = 20 % of stall, ESTIMATE in sim/mujoco/servos.py; DM-J6248P rated x pose factor) and is reported beside the shortfall, not inside it. Old (E43) shortfall in the last column.

| Size | Joint | Actuator | Peak N m | Speed rad/s | Power W | **Shortfall** (sets it) | RMS factor (ESTIMATE) | Old shortfall |
|---|---|---|---|---|---|---|---|---|
| S | Hip pitch | MX-64AT (BOM) | 9.0 / 5.7 | 15.4 / 6.3 | 35 / 9 | **x3.83** (power) | x5.56 (6.4 / 1.1) | x1.99 |
| S | Hip pitch | AK45-10 (as in the walk sim) | 9.0 / 7.0 | 15.4 / 14.5 | 35 / 25 | **x1.36** (power) | x2.54 (6.4 / 2.5) | x0.87 |
| S | Hip roll | XM540-W270-T (BOM) | 8.7 / 10.3 | 3.7 / 3.0 | 8 / 8 | **x1.22** (speed) | x2.11 (4.3 / 2.1) | x0.85 |
| S | Hip roll | AK45-10 (as in the walk sim) | 8.7 / 7.0 | 3.7 / 14.5 | 8 / 25 | **x1.24** (peak torque) | x1.73 (4.3 / 2.5) | x0.77 |
| S | Knee | AK45-10 | 11.8 / 7.0 | 23.2 / 14.5 | 69 / 25 | **x2.70** (power) | x2.35 (5.9 / 2.5) | x1.15 |
| S | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 13.1 / 11.6 | 15.7 / 3.1 | 115 / 9 | **x12.54** (power) | x1.75 (6.5 / 3.7) | x3.61 |
| S | Ankle pitch | 2 x DM-J6248P RSU (target) | 13.1 / 39.4 | 15.7 / 15.8 | 115 / 156 | **x0.99** (speed) | x0.53 (6.5 / 12.2) | x0.72 |
| S | Ankle roll | STS3250 direct (interim) | 3.5 / 4.9 | - | - | **x0.72** (peak torque) | x1.12 (1.8 / 1.6) | x0.72 |
| S | Ankle roll | 2 x DM-J6248P RSU (target) | 3.5 / 34.3 | - | - | **x0.10** (peak torque) | x0.17 (1.8 / 10.6) | x0.10 |
| HD-S | Hip pitch | MX-64AT (BOM) | 10.2 / 5.7 | 14.8 / 6.3 | 38 / 9 | **x4.16** (power) | x6.28 (7.2 / 1.1) | x2.21 |
| HD-S | Hip pitch | AK45-10 (as in the walk sim) | 10.2 / 7.0 | 14.8 / 14.5 | 38 / 25 | **x1.48** (power) | x2.87 (7.2 / 2.5) | x0.94 |
| HD-S | Hip roll | XM540-W270-T (BOM) | 9.8 / 10.3 | 3.5 / 3.0 | 8 / 8 | **x1.14** (speed) | x2.40 (4.9 / 2.1) | x0.82 |
| HD-S | Hip roll | AK45-10 (as in the walk sim) | 9.8 / 7.0 | 3.5 / 14.5 | 8 / 25 | **x1.40** (peak torque) | x1.97 (4.9 / 2.5) | x0.90 |
| HD-S | Knee | AK45-10 | 13.0 / 7.0 | 22.0 / 14.5 | 71 / 25 | **x2.81** (power) | x2.61 (6.5 / 2.5) | x1.11 |
| HD-S | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 14.8 / 11.6 | 14.8 / 3.1 | 120 / 9 | **x13.12** (power) | x2.00 (7.5 / 3.7) | x4.02 |
| HD-S | Ankle pitch | 2 x DM-J6248P RSU (target) | 14.8 / 43.5 | 14.8 / 14.9 | 120 / 162 | **x0.99** (speed) | x0.55 (7.5 / 13.4) | x0.73 |
| HD-S | Ankle roll | STS3250 direct (interim) | 4.3 / 4.9 | - | - | **x0.88** (peak torque) | x1.39 (2.2 / 1.6) | x0.88 |
| HD-S | Ankle roll | 2 x DM-J6248P RSU (target) | 4.3 / 36.8 | - | - | **x0.12** (peak torque) | x0.19 (2.2 / 11.4) | x0.12 |
| M | Hip pitch | MX-64AT (BOM) | 10.7 / 5.7 | 14.3 / 6.3 | 38 / 9 | **x4.24** (power) | x6.62 (7.6 / 1.1) | x2.33 |
| M | Hip pitch | AK45-10 (as in the walk sim) | 10.7 / 7.0 | 14.3 / 14.5 | 38 / 25 | **x1.53** (peak torque) | x3.03 (7.6 / 2.5) | x1.02 |
| M | Hip roll | XM540-W270-T (BOM) | 10.4 / 10.3 | 3.3 / 3.0 | 8 / 8 | **x1.09** (power) | x2.57 (5.3 / 2.1) | x0.79 |
| M | Hip roll | AK45-10 (as in the walk sim) | 10.4 / 7.0 | 3.3 / 14.5 | 8 / 25 | **x1.48** (peak torque) | x2.11 (5.3 / 2.5) | x0.99 |
| M | Knee | AK45-10 | 13.4 / 7.0 | 21.0 / 14.5 | 71 / 25 | **x2.78** (power) | x2.73 (6.8 / 2.5) | x1.08 |
| M | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 15.8 / 11.6 | 14.1 / 3.1 | 119 / 9 | **x13.04** (power) | x2.16 (8.1 / 3.7) | x4.28 |
| M | Ankle pitch | 2 x DM-J6248P RSU (target) | 15.8 / 47.5 | 14.1 / 14.1 | 119 / 168 | **x1.00** (speed) | x0.55 (8.1 / 14.7) | x0.75 |
| M | Ankle roll | STS3250 direct (interim) | 4.6 / 4.9 | - | - | **x0.94** (peak torque) | x1.49 (2.3 / 1.6) | x0.94 |
| M | Ankle roll | 2 x DM-J6248P RSU (target) | 4.6 / 39.3 | - | - | **x0.12** (peak torque) | x0.19 (2.3 / 12.2) | x0.12 |
| HD-M | Hip pitch | MX-64AT (BOM) | 12.4 / 5.7 | 13.8 / 6.3 | 43 / 9 | **x4.76** (power) | x7.68 (8.8 / 1.1) | x2.71 |
| HD-M | Hip pitch | AK45-10 (as in the walk sim) | 12.4 / 7.0 | 13.8 / 14.5 | 43 / 25 | **x1.78** (peak torque) | x3.52 (8.8 / 2.5) | x1.23 |
| HD-M | Hip roll | XM540-W270-T (BOM) | 12.0 / 10.3 | 3.1 / 3.0 | 9 / 8 | **x1.20** (power) | x3.00 (6.2 / 2.1) | x0.81 |
| HD-M | Hip roll | AK45-10 (as in the walk sim) | 12.0 / 7.0 | 3.1 / 14.5 | 9 / 25 | **x1.71** (peak torque) | x2.46 (6.2 / 2.5) | x1.19 |
| HD-M | Knee | AK45-10 | 15.1 / 7.0 | 20.1 / 14.5 | 76 / 25 | **x2.99** (power) | x3.11 (7.8 / 2.5) | x1.04 |
| HD-M | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 18.4 / 11.6 | 13.4 / 3.1 | 129 / 9 | **x14.07** (power) | x2.53 (9.4 / 3.7) | x4.94 |
| HD-M | Ankle pitch | 2 x DM-J6248P RSU (target) | 18.4 / 51.6 | 13.4 / 13.4 | 129 / 173 | **x1.00** (speed) | x0.59 (9.4 / 15.9) | x0.76 |
| HD-M | Ankle roll | STS3250 direct (interim) | 5.5 / 4.9 | - | - | **x1.13** (peak torque) | x1.81 (2.8 / 1.6) | x1.13 |
| HD-M | Ankle roll | 2 x DM-J6248P RSU (target) | 5.5 / 41.9 | - | - | **x0.13** (peak torque) | x0.22 (2.8 / 12.9) | x0.13 |
| L | Hip pitch | MX-64AT (BOM) | 12.7 / 5.7 | 13.4 / 6.3 | 42 / 9 | **x4.71** (power) | x7.84 (9.0 / 1.1) | x2.76 |
| L | Hip pitch | AK45-10 (as in the walk sim) | 12.7 / 7.0 | 13.4 / 14.5 | 42 / 25 | **x1.81** (peak torque) | x3.59 (9.0 / 2.5) | x1.29 |
| L | Hip roll | XM540-W270-T (BOM) | 12.3 / 10.3 | 3.0 / 3.0 | 9 / 8 | **x1.20** (peak torque) | x3.11 (6.4 / 2.1) | x0.86 |
| L | Hip roll | AK45-10 (as in the walk sim) | 12.3 / 7.0 | 3.0 / 14.5 | 9 / 25 | **x1.76** (peak torque) | x2.55 (6.4 / 2.5) | x1.26 |
| L | Knee | AK45-10 | 15.1 / 7.0 | 19.3 / 14.5 | 73 / 25 | **x2.87** (power) | x3.13 (7.8 / 2.5) | x1.01 |
| L | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 19.0 / 11.6 | 12.8 / 3.1 | 124 / 9 | **x13.55** (power) | x2.64 (9.8 / 3.7) | x5.09 |
| L | Ankle pitch | 2 x DM-J6248P RSU (target) | 19.0 / 55.2 | 12.8 / 12.8 | 124 / 177 | **x0.99** (speed) | x0.57 (9.8 / 17.1) | x0.77 |
| L | Ankle roll | STS3250 direct (interim) | 5.7 / 4.9 | - | - | **x1.16** (peak torque) | x1.87 (2.9 / 1.6) | x1.16 |
| L | Ankle roll | 2 x DM-J6248P RSU (target) | 5.7 / 44.1 | - | - | **x0.13** (peak torque) | x0.22 (2.9 / 13.6) | x0.13 |
| HD | Hip pitch | MX-64AT (BOM) | 13.6 / 5.7 | 13.4 / 6.3 | 46 / 9 | **x5.05** (power) | x8.42 (9.6 / 1.1) | x2.97 |
| HD | Hip pitch | AK45-10 (as in the walk sim) | 13.6 / 7.0 | 13.4 / 14.5 | 46 / 25 | **x1.95** (peak torque) | x3.85 (9.6 / 2.5) | x1.39 |
| HD | Hip roll | XM540-W270-T (BOM) | 13.2 / 10.3 | 3.0 / 3.0 | 10 / 8 | **x1.28** (peak torque) | x3.32 (6.8 / 2.1) | x0.91 |
| HD | Hip roll | AK45-10 (as in the walk sim) | 13.2 / 7.0 | 3.0 / 14.5 | 10 / 25 | **x1.88** (peak torque) | x2.72 (6.8 / 2.5) | x1.34 |
| HD | Knee | AK45-10 | 16.2 / 7.0 | 19.3 / 14.5 | 78 / 25 | **x3.07** (power) | x3.35 (8.4 / 2.5) | x1.08 |
| HD | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 20.2 / 11.6 | 12.8 / 3.1 | 132 / 9 | **x14.44** (power) | x2.81 (10.5 / 3.7) | x5.43 |
| HD | Ankle pitch | 2 x DM-J6248P RSU (target) | 20.2 / 55.2 | 12.8 / 12.8 | 132 / 177 | **x0.99** (speed) | x0.61 (10.5 / 17.1) | x0.77 |
| HD | Ankle roll | STS3250 direct (interim) | 6.2 / 4.9 | - | - | **x1.26** (peak torque) | x2.04 (3.2 / 1.6) | x1.26 |
| HD | Ankle roll | 2 x DM-J6248P RSU (target) | 6.2 / 44.1 | - | - | **x0.14** (peak torque) | x0.24 (3.2 / 13.6) | x0.14 |

**4. Required vs available at a literal 1.2 m/s.** Each cell is required / available. **Shortfall** = the largest of the peak-torque, speed and power factors (above 1.00 the actuator cannot do it) and the metric that sets it. The RMS factor (RMS torque / continuous or rated torque) is an ESTIMATE on both sides (rated figures: AK45-10 and STS3250 rated; MX-64AT and XM540 continuous = 20 % of stall, ESTIMATE in sim/mujoco/servos.py; DM-J6248P rated x pose factor) and is reported beside the shortfall, not inside it. Old (E43) shortfall in the last column.

| Size | Joint | Actuator | Peak N m | Speed rad/s | Power W | **Shortfall** (sets it) | RMS factor (ESTIMATE) | Old shortfall |
|---|---|---|---|---|---|---|---|---|
| S | Hip pitch | MX-64AT (BOM) | 7.7 / 5.7 | 15.3 / 6.3 | 29 / 9 | **x3.25** (power) | x4.74 (5.4 / 1.1) | x1.99 |
| S | Hip pitch | AK45-10 (as in the walk sim) | 7.7 / 7.0 | 15.3 / 14.5 | 29 / 25 | **x1.15** (power) | x2.17 (5.4 / 2.5) | x0.87 |
| S | Hip roll | XM540-W270-T (BOM) | 7.4 / 10.3 | 3.3 / 3.0 | 6 / 8 | **x1.10** (speed) | x1.88 (3.9 / 2.1) | x0.85 |
| S | Hip roll | AK45-10 (as in the walk sim) | 7.4 / 7.0 | 3.3 / 14.5 | 6 / 25 | **x1.06** (peak torque) | x1.55 (3.9 / 2.5) | x0.77 |
| S | Knee | AK45-10 | 8.9 / 7.0 | 21.9 / 14.5 | 49 / 25 | **x1.91** (power) | x1.85 (4.6 / 2.5) | x1.15 |
| S | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 11.5 / 11.6 | 14.4 / 3.1 | 83 / 9 | **x9.03** (power) | x1.60 (6.0 / 3.7) | x3.61 |
| S | Ankle pitch | 2 x DM-J6248P RSU (target) | 11.5 / 39.4 | 14.4 / 15.8 | 83 / 156 | **x0.91** (speed) | x0.49 (6.0 / 12.2) | x0.72 |
| S | Ankle roll | STS3250 direct (interim) | 3.5 / 4.9 | - | - | **x0.72** (peak torque) | x1.18 (1.8 / 1.6) | x0.72 |
| S | Ankle roll | 2 x DM-J6248P RSU (target) | 3.5 / 34.3 | - | - | **x0.10** (peak torque) | x0.17 (1.8 / 10.6) | x0.10 |
| HD-S | Hip pitch | MX-64AT (BOM) | 8.7 / 5.7 | 14.7 / 6.3 | 32 / 9 | **x3.54** (power) | x5.36 (6.1 / 1.1) | x2.21 |
| HD-S | Hip pitch | AK45-10 (as in the walk sim) | 8.7 / 7.0 | 14.7 / 14.5 | 32 / 25 | **x1.26** (power) | x2.45 (6.1 / 2.5) | x0.94 |
| HD-S | Hip roll | XM540-W270-T (BOM) | 8.3 / 10.3 | 3.1 / 3.0 | 7 / 8 | **x1.04** (speed) | x2.14 (4.4 / 2.1) | x0.82 |
| HD-S | Hip roll | AK45-10 (as in the walk sim) | 8.3 / 7.0 | 3.1 / 14.5 | 7 / 25 | **x1.19** (peak torque) | x1.76 (4.4 / 2.5) | x0.90 |
| HD-S | Knee | AK45-10 | 9.7 / 7.0 | 20.8 / 14.5 | 50 / 25 | **x1.98** (power) | x2.03 (5.1 / 2.5) | x1.11 |
| HD-S | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 12.9 / 11.6 | 13.6 / 3.1 | 85 / 9 | **x9.31** (power) | x1.83 (6.8 / 3.7) | x4.02 |
| HD-S | Ankle pitch | 2 x DM-J6248P RSU (target) | 12.9 / 43.5 | 13.6 / 14.9 | 85 / 162 | **x0.91** (speed) | x0.51 (6.8 / 13.4) | x0.73 |
| HD-S | Ankle roll | STS3250 direct (interim) | 4.3 / 4.9 | - | - | **x0.88** (peak torque) | x1.45 (2.3 / 1.6) | x0.88 |
| HD-S | Ankle roll | 2 x DM-J6248P RSU (target) | 4.3 / 36.8 | - | - | **x0.12** (peak torque) | x0.20 (2.3 / 11.4) | x0.12 |
| M | Hip pitch | MX-64AT (BOM) | 9.1 / 5.7 | 14.2 / 6.3 | 33 / 9 | **x3.61** (power) | x5.65 (6.5 / 1.1) | x2.33 |
| M | Hip pitch | AK45-10 (as in the walk sim) | 9.1 / 7.0 | 14.2 / 14.5 | 33 / 25 | **x1.31** (peak torque) | x2.59 (6.5 / 2.5) | x1.02 |
| M | Hip roll | XM540-W270-T (BOM) | 8.9 / 10.3 | 3.0 / 3.0 | 7 / 8 | **x0.98** (speed) | x2.29 (4.7 / 2.1) | x0.79 |
| M | Hip roll | AK45-10 (as in the walk sim) | 8.9 / 7.0 | 3.0 / 14.5 | 7 / 25 | **x1.26** (peak torque) | x1.88 (4.7 / 2.5) | x0.99 |
| M | Knee | AK45-10 | 9.9 / 7.0 | 19.9 / 14.5 | 49 / 25 | **x1.94** (power) | x2.10 (5.3 / 2.5) | x1.08 |
| M | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 13.8 / 11.6 | 13.0 / 3.1 | 83 / 9 | **x9.12** (power) | x1.97 (7.3 / 3.7) | x4.28 |
| M | Ankle pitch | 2 x DM-J6248P RSU (target) | 13.8 / 47.5 | 13.0 / 14.1 | 83 / 168 | **x0.92** (speed) | x0.50 (7.3 / 14.7) | x0.75 |
| M | Ankle roll | STS3250 direct (interim) | 4.6 / 4.9 | - | - | **x0.94** (peak torque) | x1.56 (2.4 / 1.6) | x0.94 |
| M | Ankle roll | 2 x DM-J6248P RSU (target) | 4.6 / 39.3 | - | - | **x0.12** (peak torque) | x0.20 (2.4 / 12.2) | x0.12 |
| HD-M | Hip pitch | MX-64AT (BOM) | 10.6 / 5.7 | 13.8 / 6.3 | 37 / 9 | **x4.06** (power) | x6.56 (7.5 / 1.1) | x2.71 |
| HD-M | Hip pitch | AK45-10 (as in the walk sim) | 10.6 / 7.0 | 13.8 / 14.5 | 37 / 25 | **x1.52** (peak torque) | x3.00 (7.5 / 2.5) | x1.23 |
| HD-M | Hip roll | XM540-W270-T (BOM) | 10.2 / 10.3 | 2.8 / 3.0 | 7 / 8 | **x1.00** (peak torque) | x2.66 (5.5 / 2.1) | x0.81 |
| HD-M | Hip roll | AK45-10 (as in the walk sim) | 10.2 / 7.0 | 2.8 / 14.5 | 7 / 25 | **x1.46** (peak torque) | x2.19 (5.5 / 2.5) | x1.19 |
| HD-M | Knee | AK45-10 | 11.1 / 7.0 | 19.1 / 14.5 | 53 / 25 | **x2.08** (power) | x2.36 (5.9 / 2.5) | x1.04 |
| HD-M | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 16.1 / 11.6 | 12.4 / 3.1 | 89 / 9 | **x9.68** (power) | x2.30 (8.6 / 3.7) | x4.94 |
| HD-M | Ankle pitch | 2 x DM-J6248P RSU (target) | 16.1 / 51.6 | 12.4 / 13.4 | 89 / 173 | **x0.92** (speed) | x0.54 (8.6 / 15.9) | x0.76 |
| HD-M | Ankle roll | STS3250 direct (interim) | 5.5 / 4.9 | - | - | **x1.13** (peak torque) | x1.89 (3.0 / 1.6) | x1.13 |
| HD-M | Ankle roll | 2 x DM-J6248P RSU (target) | 5.5 / 41.9 | - | - | **x0.13** (peak torque) | x0.23 (3.0 / 12.9) | x0.13 |
| L | Hip pitch | MX-64AT (BOM) | 10.8 / 5.7 | 13.4 / 6.3 | 36 / 9 | **x4.02** (power) | x6.68 (7.6 / 1.1) | x2.76 |
| L | Hip pitch | AK45-10 (as in the walk sim) | 10.8 / 7.0 | 13.4 / 14.5 | 36 / 25 | **x1.54** (peak torque) | x3.06 (7.6 / 2.5) | x1.29 |
| L | Hip roll | XM540-W270-T (BOM) | 10.5 / 10.3 | 2.7 / 3.0 | 7 / 8 | **x1.02** (peak torque) | x2.75 (5.6 / 2.1) | x0.86 |
| L | Hip roll | AK45-10 (as in the walk sim) | 10.5 / 7.0 | 2.7 / 14.5 | 7 / 25 | **x1.50** (peak torque) | x2.26 (5.6 / 2.5) | x1.26 |
| L | Knee | AK45-10 | 10.9 / 7.0 | 18.4 / 14.5 | 50 / 25 | **x1.98** (power) | x2.35 (5.9 / 2.5) | x1.01 |
| L | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 16.6 / 11.6 | 11.8 / 3.1 | 84 / 9 | **x9.17** (power) | x2.40 (8.9 / 3.7) | x5.09 |
| L | Ankle pitch | 2 x DM-J6248P RSU (target) | 16.6 / 55.2 | 11.8 / 12.8 | 84 / 177 | **x0.92** (speed) | x0.52 (8.9 / 17.1) | x0.77 |
| L | Ankle roll | STS3250 direct (interim) | 5.7 / 4.9 | - | - | **x1.16** (peak torque) | x1.95 (3.1 / 1.6) | x1.16 |
| L | Ankle roll | 2 x DM-J6248P RSU (target) | 5.7 / 44.1 | - | - | **x0.13** (peak torque) | x0.22 (3.1 / 13.6) | x0.13 |
| HD | Hip pitch | MX-64AT (BOM) | 11.6 / 5.7 | 13.4 / 6.3 | 39 / 9 | **x4.32** (power) | x7.18 (8.2 / 1.1) | x2.97 |
| HD | Hip pitch | AK45-10 (as in the walk sim) | 11.6 / 7.0 | 13.4 / 14.5 | 39 / 25 | **x1.66** (peak torque) | x3.29 (8.2 / 2.5) | x1.39 |
| HD | Hip roll | XM540-W270-T (BOM) | 11.2 / 10.3 | 2.7 / 3.0 | 8 / 8 | **x1.09** (peak torque) | x2.94 (6.0 / 2.1) | x0.91 |
| HD | Hip roll | AK45-10 (as in the walk sim) | 11.2 / 7.0 | 2.7 / 14.5 | 8 / 25 | **x1.60** (peak torque) | x2.41 (6.0 / 2.5) | x1.34 |
| HD | Knee | AK45-10 | 11.7 / 7.0 | 18.4 / 14.5 | 54 / 25 | **x2.11** (power) | x2.52 (6.3 / 2.5) | x1.08 |
| HD | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 17.7 / 11.6 | 11.8 / 3.1 | 89 / 9 | **x9.77** (power) | x2.56 (9.5 / 3.7) | x5.43 |
| HD | Ankle pitch | 2 x DM-J6248P RSU (target) | 17.7 / 55.2 | 11.8 / 12.8 | 89 / 177 | **x0.92** (speed) | x0.56 (9.5 / 17.1) | x0.77 |
| HD | Ankle roll | STS3250 direct (interim) | 6.2 / 4.9 | - | - | **x1.26** (peak torque) | x2.12 (3.3 / 1.6) | x1.26 |
| HD | Ankle roll | 2 x DM-J6248P RSU (target) | 6.2 / 44.1 | - | - | **x0.14** (peak torque) | x0.24 (3.3 / 13.6) | x0.14 |

**5. Best shortfall per size and joint at 1.4 m/s (smallest over the listed actuators), and the highest literal speed (m/s) that actuator still carries at today's mass (peak torque, speed and power all <= 1.00; bisection above the E43 speed; 'below E43' = it fails even at the old speed).**

| Size | Hip pitch | Hip roll | Knee | Ankle pitch | Ankle roll |
|---|---|---|---|---|---|
| S | x1.36 AK45-10, top 0.84 m/s | x1.22 XM540-W270-T, top 1.02 m/s | x2.70 AK45-10, top below E43 (0.71) | x0.99 2 x DM-J6248P RSU, top 1.41 m/s | x0.10 2 x DM-J6248P RSU, top >= 4.00 m/s |
| HD-S | x1.48 AK45-10, top 0.90 m/s | x1.14 XM540-W270-T, top 1.13 m/s | x2.81 AK45-10, top below E43 (0.74) | x0.99 2 x DM-J6248P RSU, top 1.41 m/s | x0.12 2 x DM-J6248P RSU, top >= 4.00 m/s |
| M | x1.53 AK45-10, top below E43 (0.76) | x1.09 XM540-W270-T, top 1.24 m/s | x2.78 AK45-10, top below E43 (0.76) | x1.00 2 x DM-J6248P RSU, top 1.41 m/s | x0.12 2 x DM-J6248P RSU, top >= 4.00 m/s |
| HD-M | x1.78 AK45-10, top below E43 (0.79) | x1.20 XM540-W270-T, top 1.20 m/s | x2.99 AK45-10, top below E43 (0.79) | x1.00 2 x DM-J6248P RSU, top 1.40 m/s | x0.13 2 x DM-J6248P RSU, top >= 4.00 m/s |
| L | x1.81 AK45-10, top below E43 (0.81) | x1.20 XM540-W270-T, top 1.18 m/s | x2.87 AK45-10, top below E43 (0.81) | x0.99 2 x DM-J6248P RSU, top 1.41 m/s | x0.13 2 x DM-J6248P RSU, top >= 4.00 m/s |
| HD | x1.95 AK45-10, top below E43 (0.81) | x1.28 XM540-W270-T, top 1.10 m/s | x3.07 AK45-10, top below E43 (0.81) | x0.99 2 x DM-J6248P RSU, top 1.41 m/s | x0.14 2 x DM-J6248P RSU, top >= 4.00 m/s |

**6. Required torque density at 1.4 m/s** (required peak torque / mass of the actuator that is there today, N m per kg; available = datasheet peak / mass). A drop-in at the same mass needs this much; the lighter the part, the higher the density.

| Size | Joint | Actuator | Required N m/kg | Available N m/kg | Needed / available |
|---|---|---|---|---|---|
| S | Hip pitch | MX-64AT (BOM) | 66.6 | 42.4 | x1.57 |
| S | Hip pitch | AK45-10 (as in the walk sim) | 34.3 | 26.7 | x1.28 |
| S | Hip roll | XM540-W270-T (BOM) | 52.8 | 62.2 | x0.85 |
| S | Hip roll | AK45-10 (as in the walk sim) | 33.2 | 26.7 | x1.24 |
| S | Knee | AK45-10 | 45.2 | 26.7 | x1.69 |
| S | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 75.2 | 66.7 | x1.13 |
| S | Ankle pitch | 2 x DM-J6248P RSU (target) | 9.9 | 29.9 | x0.33 |
| S | Ankle roll | STS3250 direct (interim) | 47.6 | 65.8 | x0.72 |
| S | Ankle roll | 2 x DM-J6248P RSU (target) | 2.7 | 25.9 | x0.10 |
| HD-S | Hip pitch | MX-64AT (BOM) | 75.3 | 42.4 | x1.78 |
| HD-S | Hip pitch | AK45-10 (as in the walk sim) | 38.8 | 26.7 | x1.45 |
| HD-S | Hip roll | XM540-W270-T (BOM) | 59.4 | 62.2 | x0.95 |
| HD-S | Hip roll | AK45-10 (as in the walk sim) | 37.4 | 26.7 | x1.40 |
| HD-S | Knee | AK45-10 | 49.5 | 26.7 | x1.85 |
| HD-S | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 84.5 | 66.4 | x1.27 |
| HD-S | Ankle pitch | 2 x DM-J6248P RSU (target) | 11.2 | 32.9 | x0.34 |
| HD-S | Ankle roll | STS3250 direct (interim) | 58.0 | 65.8 | x0.88 |
| HD-S | Ankle roll | 2 x DM-J6248P RSU (target) | 3.3 | 27.9 | x0.12 |
| M | Hip pitch | MX-64AT (BOM) | 79.4 | 42.4 | x1.87 |
| M | Hip pitch | AK45-10 (as in the walk sim) | 40.9 | 26.7 | x1.53 |
| M | Hip roll | XM540-W270-T (BOM) | 63.0 | 62.2 | x1.01 |
| M | Hip roll | AK45-10 (as in the walk sim) | 39.7 | 26.7 | x1.48 |
| M | Knee | AK45-10 | 51.2 | 26.7 | x1.92 |
| M | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 90.6 | 66.6 | x1.36 |
| M | Ankle pitch | 2 x DM-J6248P RSU (target) | 12.0 | 36.0 | x0.33 |
| M | Ankle roll | STS3250 direct (interim) | 61.8 | 65.8 | x0.94 |
| M | Ankle roll | 2 x DM-J6248P RSU (target) | 3.5 | 29.8 | x0.12 |
| HD-M | Hip pitch | MX-64AT (BOM) | 92.1 | 42.4 | x2.17 |
| HD-M | Hip pitch | AK45-10 (as in the walk sim) | 47.5 | 26.7 | x1.78 |
| HD-M | Hip roll | XM540-W270-T (BOM) | 72.8 | 62.2 | x1.17 |
| HD-M | Hip roll | AK45-10 (as in the walk sim) | 45.8 | 26.7 | x1.71 |
| HD-M | Knee | AK45-10 | 57.7 | 26.7 | x2.16 |
| HD-M | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 104.6 | 66.3 | x1.58 |
| HD-M | Ankle pitch | 2 x DM-J6248P RSU (target) | 13.9 | 39.1 | x0.36 |
| HD-M | Ankle roll | STS3250 direct (interim) | 74.5 | 65.8 | x1.13 |
| HD-M | Ankle roll | 2 x DM-J6248P RSU (target) | 4.2 | 31.7 | x0.13 |
| L | Hip pitch | MX-64AT (BOM) | 94.0 | 42.4 | x2.22 |
| L | Hip pitch | AK45-10 (as in the walk sim) | 48.4 | 26.7 | x1.81 |
| L | Hip roll | XM540-W270-T (BOM) | 74.7 | 62.2 | x1.20 |
| L | Hip roll | AK45-10 (as in the walk sim) | 47.0 | 26.7 | x1.76 |
| L | Knee | AK45-10 | 57.7 | 26.7 | x2.16 |
| L | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 108.4 | 66.5 | x1.63 |
| L | Ankle pitch | 2 x DM-J6248P RSU (target) | 14.4 | 41.9 | x0.34 |
| L | Ankle roll | STS3250 direct (interim) | 76.1 | 65.8 | x1.16 |
| L | Ankle roll | 2 x DM-J6248P RSU (target) | 4.3 | 33.4 | x0.13 |
| HD | Hip pitch | MX-64AT (BOM) | 100.9 | 42.4 | x2.38 |
| HD | Hip pitch | AK45-10 (as in the walk sim) | 52.0 | 26.7 | x1.95 |
| HD | Hip roll | XM540-W270-T (BOM) | 79.7 | 62.2 | x1.28 |
| HD | Hip roll | AK45-10 (as in the walk sim) | 50.2 | 26.7 | x1.88 |
| HD | Knee | AK45-10 | 61.7 | 26.7 | x2.31 |
| HD | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 115.1 | 66.3 | x1.74 |
| HD | Ankle pitch | 2 x DM-J6248P RSU (target) | 15.3 | 41.9 | x0.37 |
| HD | Ankle roll | STS3250 direct (interim) | 83.1 | 65.8 | x1.26 |
| HD | Ankle roll | 2 x DM-J6248P RSU (target) | 4.7 | 33.4 | x0.14 |

**6b. Sensitivity to the gait bridge at 1.4 m/s (ESTIMATE).** The human data has no gait between the fast walk (1.75) and the run (3.50 m/s). Required peak torque N m and the AK45-10 shortfall (peak torque, speed, power) with the human moments and powers of the fast walk (u = 0, lower bound), of the linear bridge (used above) and of the run (u = 1, upper bound); stride, range of motion and speeds are the bridge's in all three.

| Size | Joint | u = 0 (fast-walk moments) | Bridge (used) | u = 1 (run moments) |
|---|---|---|---|---|
| S | Hip pitch | 5.6 N m, x1.06 (speed) | 9.0 N m, x1.36 (power) | 11.5 N m, x1.73 (power) |
| S | Hip roll | 5.4 N m, x0.78 (peak torque) | 8.7 N m, x1.24 (peak torque) | 11.1 N m, x1.59 (peak torque) |
| S | Knee | 4.3 N m, x1.60 (speed) | 11.8 N m, x2.70 (power) | 17.4 N m, x3.96 (power) |
| HD-S | Hip pitch | 6.6 N m, x1.02 (speed) | 10.2 N m, x1.48 (power) | 13.4 N m, x1.95 (power) |
| HD-S | Hip roll | 6.3 N m, x0.91 (peak torque) | 9.8 N m, x1.40 (peak torque) | 13.0 N m, x1.86 (peak torque) |
| HD-S | Knee | 5.1 N m, x1.52 (speed) | 13.0 N m, x2.81 (power) | 20.3 N m, x4.40 (power) |
| M | Hip pitch | 7.2 N m, x1.03 (peak torque) | 10.7 N m, x1.53 (peak torque) | 14.7 N m, x2.10 (peak torque) |
| M | Hip roll | 7.0 N m, x0.99 (peak torque) | 10.4 N m, x1.48 (peak torque) | 14.3 N m, x2.04 (peak torque) |
| M | Knee | 5.6 N m, x1.45 (speed) | 13.4 N m, x2.78 (power) | 22.3 N m, x4.62 (power) |
| HD-M | Hip pitch | 8.7 N m, x1.24 (peak torque) | 12.4 N m, x1.78 (peak torque) | 17.6 N m, x2.51 (peak torque) |
| HD-M | Hip roll | 8.3 N m, x1.19 (peak torque) | 12.0 N m, x1.71 (peak torque) | 17.0 N m, x2.43 (peak torque) |
| HD-M | Knee | 6.7 N m, x1.38 (speed) | 15.1 N m, x2.99 (power) | 26.7 N m, x5.27 (power) |
| L | Hip pitch | 9.1 N m, x1.30 (peak torque) | 12.7 N m, x1.81 (peak torque) | 18.5 N m, x2.65 (peak torque) |
| L | Hip roll | 8.8 N m, x1.26 (peak torque) | 12.3 N m, x1.76 (peak torque) | 18.1 N m, x2.58 (peak torque) |
| L | Knee | 7.0 N m, x1.34 (power) | 15.1 N m, x2.87 (power) | 28.3 N m, x5.36 (power) |
| HD | Hip pitch | 9.8 N m, x1.40 (peak torque) | 13.6 N m, x1.95 (peak torque) | 19.9 N m, x2.84 (peak torque) |
| HD | Hip roll | 9.4 N m, x1.34 (peak torque) | 13.2 N m, x1.88 (peak torque) | 19.3 N m, x2.75 (peak torque) |
| HD | Knee | 7.5 N m, x1.43 (power) | 16.2 N m, x3.07 (power) | 30.2 N m, x5.73 (power) |

**7. Mass budget with the repo's own iteration** (W.iterate: grow the leg actuators of record, frame and pack until the mass converges; class of record = each joint's stall x no-load / 4 per kg; minimum class = the smallest actuator class specific power W/kg, all four joints, that converges under the 40.82 kg cap). Design-of-record masses do not change in this pass; this is the mass the requirement would cost.

| Size | Skin-on kg today | Old: converged kg | 1.2 m/s: converged kg (margin to cap) / min class W/kg | 1.4 m/s: converged kg (margin to cap) / min class W/kg |
|---|---|---|---|---|
| S | 17.88 | 19.15 (+21.67) | 24.08 (+16.74) / 34 | 29.02 (+11.80) / 46 |
| HD-S | 19.39 | 21.07 (+19.75) | 26.08 (+14.74) / 35 | 31.47 (+9.35) / 48 |
| M | 19.97 | 21.82 (+19.00) | 26.30 (+14.52) / 34 | 31.44 (+9.38) / 48 |
| HD-M | 22.34 | 24.80 (+16.02) | 29.46 (+11.36) / 38 | 35.31 (+5.51) / 53 |
| L | 22.32 | 24.84 (+15.98) | 28.78 (+12.04) / 36 | 34.21 (+6.61) / 50 |
| HD | 23.79 | 26.57 (+14.25) | 31.07 (+9.75) / 39 | 37.14 (+3.68) / 55 |

**8. Parallel ankle: per-motor peak torque x no-load speed at 22.2 V (N m rad/s), needed at 1.4 m/s vs available.** Needed = `need_product()` of bom/parallel_ankle_rsu.py (the J6248P solution meets the speed corner exactly, so it is the product that solution uses; ESTIMATE). Available = datasheet peak x no-load speed (DAMIAO 24 V figures scaled linearly to 22.2 V, ESTIMATE; DM-J8006-2EC V1.1 is the conditional S / HD-S pick of 3:55 PM PT, replaced by the J6248P front stack on Craig's 4:21 PM PT call (commit 3476856); shown for reference). Ratio = needed / available (above 1.00 it falls short).

| Size | Needed | DM-J6248P-2EC: avail. (needed / avail.) | DM-J8006-2EC V1.1: avail. (needed / avail.) | AK45-10: avail. (needed / avail.) |
|---|---|---|---|---|
| S | 270 | 564 (x0.48) | 376 (x0.72) | 102 (x2.65) |
| HD-S | 281 | 564 (x0.50) | 376 (x0.75) | 102 (x2.76) |
| M | 275 | 564 (x0.49) | 376 (x0.73) | 102 (x2.71) |
| HD-M | 295 | 564 (x0.52) | 376 (x0.78) | 102 (x2.90) |
| L | 286 | 564 (x0.51) | 376 (x0.76) | 102 (x2.81) |
| HD | 305 | 564 (x0.54) | 376 (x0.81) | 102 (x2.99) |

Class specific power of the actuators of record, W/kg: Hip pitch 67, Hip roll 47, Knee 97, Ankle pitch 52.

<!-- END GENERATED -->

## 8. Craig's approval of the four picks (2026-12-11, 4:41 PM PT)

Craig approved all four bracketed picks of section 4: (1a) keep the AK45-10 knee and the 1.2–1.4 m/s target, the gap recorded as the 2030 knee motor requirement; (2) the hip class of record moves to the AK45-10 class as a minimum class, still ×1.36–1.95 short at the hip pitch; (3) size with the linear bridge and screen parts against the fast-walk-moment bound; (4a) accept the fully sized HD mass of 37.14 kg, 3.68 kg under the 40.82 kg cap. Recorded in `docs/MASTER_SPEC.md` section 9, `docs/articulation/LEGS.md` section 7, `docs/parts/MASS_GAPS.md`, OPEN_FLAGS E86–E88 and `docs/DECISIONS.md` (entry of 4:41 PM PT). The tables of section 6 are unchanged.

## 7. Reproduce

```
python3 sim/actuator_sizing_literal.py           # print the tables
python3 sim/actuator_sizing_literal.py --write   # rewrite section 6
python3 sim/actuator_sizing_literal.py --check   # fails if section 6 is stale (run by test/sim/test_walk_speed_requirements.py)
```
