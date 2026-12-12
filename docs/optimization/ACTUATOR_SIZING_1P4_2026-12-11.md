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
| Hip pitch: MX-64AT (BOM) | 1.99 -> 3.29 -> **3.89** | 2.24 -> 3.58 -> **4.22** | 2.35 -> 3.65 -> **4.29** | 2.73 -> 4.10 -> **4.81** | 2.79 -> 4.06 -> **4.76** | 3.00 -> 4.36 -> **5.11** |
| Hip pitch: AK45-10 (as in the walk sim) | 0.87 -> 1.17 -> **1.38** | 0.95 -> 1.27 -> **1.50** | 1.04 -> 1.32 -> **1.55** | 1.24 -> 1.53 -> **1.80** | 1.30 -> 1.56 -> **1.83** | 1.40 -> 1.68 -> **1.97** |
| Hip roll: XM540-W270-T (BOM) | 0.85 -> 1.10 -> **1.22** | 0.82 -> 1.04 -> **1.14** | 0.79 -> 0.98 -> **1.11** | 0.82 -> 1.01 -> **1.21** | 0.87 -> 1.03 -> **1.21** | 0.92 -> 1.10 -> **1.29** |
| Hip roll: AK45-10 (as in the walk sim) | 0.79 -> 1.08 -> **1.26** | 0.92 -> 1.21 -> **1.42** | 1.01 -> 1.28 -> **1.50** | 1.20 -> 1.48 -> **1.73** | 1.27 -> 1.52 -> **1.78** | 1.36 -> 1.62 -> **1.90** |
| Knee: AK45-10 | 1.15 -> 1.94 -> **2.74** | 1.11 -> 2.00 -> **2.85** | 1.08 -> 1.96 -> **2.81** | 1.04 -> 2.10 -> **3.02** | 1.02 -> 2.00 -> **2.90** | 1.10 -> 2.13 -> **3.10** |
| Ankle pitch: STS3250 + 2.5:1 stage (interim) | 3.63 -> 9.17 -> **12.73** | 4.08 -> 9.44 -> **13.29** | 4.34 -> 9.24 -> **13.21** | 5.00 -> 9.79 -> **14.23** | 5.15 -> 9.27 -> **13.70** | 5.48 -> 9.88 -> **14.60** |
| Ankle pitch: 2 x DM-J6248P RSU (target) | 0.72 -> 0.91 -> **0.99** | 0.73 -> 0.91 -> **0.99** | 0.75 -> 0.92 -> **1.00** | 0.76 -> 0.92 -> **1.00** | 0.77 -> 0.92 -> **0.99** | 0.77 -> 0.92 -> **0.99** |
| Ankle roll: STS3250 direct (interim) | 0.72 -> 0.72 -> **0.72** | 0.88 -> 0.88 -> **0.88** | 0.94 -> 0.94 -> **0.94** | 1.13 -> 1.13 -> **1.13** | 1.16 -> 1.16 -> **1.16** | 1.26 -> 1.26 -> **1.26** |
| Ankle roll: 2 x DM-J6248P RSU (target) | 0.10 -> 0.10 -> **0.10** | 0.12 -> 0.12 -> **0.12** | 0.12 -> 0.12 -> **0.12** | 0.13 -> 0.13 -> **0.13** | 0.13 -> 0.13 -> **0.13** | 0.14 -> 0.14 -> **0.14** |

**1. Speeds.** Robot speed v, Froude number v^2/(g l), and the human-equivalent speed v/sqrt(l_robot/l_human) the gait data has to cover (human fast walk 1.75, run 3.50 m/s; the 1.2-1.4 m/s target lands between them). 'Old' is the E43 sizing speed (human 1.40 m/s scaled to the leg).

| Size | Leg mm | Skin-on kg | Old v m/s (E43) | Fr at old | v 1.2: Fr / human-equiv m/s | v 1.4: Fr / human-equiv m/s |
|---|---|---|---|---|---|---|
| S | 238 | 18.14 | 0.71 | 0.22 | 0.62 / 2.36 | 0.84 / 2.76 |
| HD-S | 256 | 19.65 | 0.74 | 0.22 | 0.57 / 2.28 | 0.78 / 2.66 |
| M | 273 | 20.23 | 0.76 | 0.22 | 0.54 / 2.20 | 0.73 / 2.57 |
| HD-M | 292 | 22.60 | 0.79 | 0.22 | 0.50 / 2.13 | 0.69 / 2.49 |
| L | 310 | 22.57 | 0.81 | 0.22 | 0.47 / 2.07 | 0.65 / 2.42 |
| HD | 310 | 24.05 | 0.81 | 0.22 | 0.47 / 2.07 | 0.65 / 2.42 |

**2. Before / after: required peak torque N m (x1.2 margin, sleeve included) / peak joint speed x1.25 rad/s / power capability W**, old E43 walk -> literal 1.2 -> literal 1.4 m/s, today's skin-on mass. Ankle pitch includes the repo's stair and sim balance terms; ankle roll has no speed requirement in the repo (TBD).

| Size | Joint | Old | 1.2 m/s | 1.4 m/s | 1.4 / old (torque, speed, power) |
|---|---|---|---|---|---|
| S | Hip pitch | 5.7 / 12.6 / 18 | 7.8 / 15.3 / 30 | 9.1 / 15.4 / 35 | x1.61, x1.22, x1.97 |
| S | Hip roll | 5.5 / 2.6 / 4 | 7.5 / 3.3 / 6 | 8.8 / 3.7 / 8 | x1.61, x1.43, x2.30 |
| S | Knee | 4.4 / 16.8 / 18 | 9.0 / 21.9 / 49 | 12.0 / 23.2 / 70 | x2.75, x1.38, x3.80 |
| S | Ankle pitch | 10.0 / 11.3 / 33 | 11.6 / 14.4 / 84 | 13.3 / 15.7 / 116 | x1.34, x1.39, x3.51 |
| S | Ankle roll | 3.5 / - / - | 3.5 / - / - | 3.5 / - / - | x1.00, -, - |
| HD-S | Hip pitch | 6.7 / 12.1 / 20 | 8.8 / 14.7 / 32 | 10.3 / 14.8 / 38 | x1.55, x1.22, x1.89 |
| HD-S | Hip roll | 6.4 / 2.5 / 4 | 8.5 / 3.1 / 7 | 9.9 / 3.5 / 9 | x1.55, x1.39, x2.16 |
| HD-S | Knee | 5.1 / 16.2 / 21 | 9.8 / 20.8 / 51 | 13.1 / 22.0 / 72 | x2.57, x1.36, x3.50 |
| HD-S | Ankle pitch | 11.6 / 10.9 / 37 | 13.1 / 13.6 / 86 | 15.0 / 14.8 / 122 | x1.30, x1.36, x3.26 |
| HD-S | Ankle roll | 4.3 / - / - | 4.3 / - / - | 4.3 / - / - | x1.00, -, - |
| M | Hip pitch | 7.2 / 11.7 / 21 | 9.3 / 14.2 / 33 | 10.8 / 14.3 / 39 | x1.50, x1.22, x1.82 |
| M | Hip roll | 7.0 / 2.4 / 4 | 9.0 / 3.0 / 7 | 10.5 / 3.3 / 9 | x1.49, x1.36, x2.04 |
| M | Knee | 5.6 / 15.6 / 22 | 10.0 / 19.9 / 50 | 13.6 / 21.0 / 71 | x2.42, x1.34, x3.26 |
| M | Ankle pitch | 12.8 / 10.6 / 40 | 14.0 / 13.0 / 85 | 16.0 / 14.1 / 121 | x1.26, x1.33, x3.05 |
| M | Ankle roll | 4.6 / - / - | 4.6 / - / - | 4.6 / - / - | x1.00, -, - |
| HD-M | Hip pitch | 8.7 / 11.4 / 25 | 10.7 / 13.8 / 37 | 12.6 / 13.8 / 43 | x1.45, x1.22, x1.76 |
| HD-M | Hip roll | 8.4 / 2.3 / 5 | 10.3 / 2.8 / 7 | 12.1 / 3.1 / 9 | x1.45, x1.34, x1.93 |
| HD-M | Knee | 6.7 / 15.1 / 25 | 11.2 / 19.1 / 53 | 15.3 / 20.1 / 77 | x2.28, x1.33, x3.03 |
| HD-M | Ankle pitch | 15.2 / 10.2 / 46 | 16.2 / 12.4 / 90 | 18.6 / 13.4 / 130 | x1.22, x1.31, x2.85 |
| HD-M | Ankle roll | 5.5 / - / - | 5.5 / - / - | 5.5 / - / - | x1.00, -, - |
| L | Hip pitch | 9.1 / 11.0 / 25 | 10.9 / 13.4 / 37 | 12.8 / 13.4 / 43 | x1.40, x1.21, x1.71 |
| L | Hip roll | 8.9 / 2.3 / 5 | 10.6 / 2.7 / 7 | 12.5 / 3.0 / 9 | x1.40, x1.31, x1.84 |
| L | Knee | 7.1 / 14.7 / 26 | 11.1 / 18.4 / 51 | 15.3 / 19.3 / 74 | x2.16, x1.31, x2.83 |
| L | Ankle pitch | 16.1 / 9.9 / 47 | 16.8 / 11.8 / 85 | 19.2 / 12.8 / 125 | x1.19, x1.29, x2.66 |
| L | Ankle roll | 5.7 / - / - | 5.7 / - / - | 5.7 / - / - | x1.00, -, - |
| HD | Hip pitch | 9.8 / 11.0 / 27 | 11.7 / 13.4 / 39 | 13.8 / 13.4 / 46 | x1.40, x1.21, x1.70 |
| HD | Hip roll | 9.5 / 2.3 / 5 | 11.3 / 2.7 / 8 | 13.3 / 3.0 / 10 | x1.40, x1.31, x1.84 |
| HD | Knee | 7.6 / 14.7 / 28 | 11.8 / 18.4 / 54 | 16.3 / 19.3 / 79 | x2.15, x1.31, x2.83 |
| HD | Ankle pitch | 17.2 / 9.9 / 50 | 17.9 / 11.8 / 90 | 20.4 / 12.8 / 134 | x1.19, x1.29, x2.66 |
| HD | Ankle roll | 6.2 / - / - | 6.2 / - / - | 6.2 / - / - | x1.00, -, - |

**3. Required vs available at a literal 1.4 m/s.** Each cell is required / available. **Shortfall** = the largest of the peak-torque, speed and power factors (above 1.00 the actuator cannot do it) and the metric that sets it. The RMS factor (RMS torque / continuous or rated torque) is an ESTIMATE on both sides (rated figures: AK45-10 and STS3250 rated; MX-64AT and XM540 continuous = 20 % of stall, ESTIMATE in sim/mujoco/servos.py; DM-J6248P rated x pose factor) and is reported beside the shortfall, not inside it. Old (E43) shortfall in the last column.

| Size | Joint | Actuator | Peak N m | Speed rad/s | Power W | **Shortfall** (sets it) | RMS factor (ESTIMATE) | Old shortfall |
|---|---|---|---|---|---|---|---|---|
| S | Hip pitch | MX-64AT (BOM) | 9.1 / 5.7 | 15.4 / 6.3 | 35 / 9 | **x3.89** (power) | x5.63 (6.4 / 1.1) | x1.99 |
| S | Hip pitch | AK45-10 (as in the walk sim) | 9.1 / 7.0 | 15.4 / 14.5 | 35 / 25 | **x1.38** (power) | x2.58 (6.4 / 2.5) | x0.87 |
| S | Hip roll | XM540-W270-T (BOM) | 8.8 / 10.3 | 3.7 / 3.0 | 8 / 8 | **x1.22** (speed) | x2.14 (4.4 / 2.1) | x0.85 |
| S | Hip roll | AK45-10 (as in the walk sim) | 8.8 / 7.0 | 3.7 / 14.5 | 8 / 25 | **x1.26** (peak torque) | x1.76 (4.4 / 2.5) | x0.79 |
| S | Knee | AK45-10 | 12.0 / 7.0 | 23.2 / 14.5 | 70 / 25 | **x2.74** (power) | x2.39 (6.0 / 2.5) | x1.15 |
| S | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 13.3 / 11.6 | 15.7 / 3.1 | 116 / 9 | **x12.73** (power) | x1.77 (6.6 / 3.7) | x3.63 |
| S | Ankle pitch | 2 x DM-J6248P RSU (target) | 13.3 / 39.4 | 15.7 / 15.8 | 116 / 156 | **x0.99** (speed) | x0.54 (6.6 / 12.2) | x0.72 |
| S | Ankle roll | STS3250 direct (interim) | 3.5 / 4.9 | - | - | **x0.72** (peak torque) | x1.12 (1.8 / 1.6) | x0.72 |
| S | Ankle roll | 2 x DM-J6248P RSU (target) | 3.5 / 34.3 | - | - | **x0.10** (peak torque) | x0.17 (1.8 / 10.6) | x0.10 |
| HD-S | Hip pitch | MX-64AT (BOM) | 10.3 / 5.7 | 14.8 / 6.3 | 38 / 9 | **x4.22** (power) | x6.36 (7.3 / 1.1) | x2.24 |
| HD-S | Hip pitch | AK45-10 (as in the walk sim) | 10.3 / 7.0 | 14.8 / 14.5 | 38 / 25 | **x1.50** (power) | x2.91 (7.3 / 2.5) | x0.95 |
| HD-S | Hip roll | XM540-W270-T (BOM) | 9.9 / 10.3 | 3.5 / 3.0 | 9 / 8 | **x1.14** (speed) | x2.43 (5.0 / 2.1) | x0.82 |
| HD-S | Hip roll | AK45-10 (as in the walk sim) | 9.9 / 7.0 | 3.5 / 14.5 | 9 / 25 | **x1.42** (peak torque) | x2.00 (5.0 / 2.5) | x0.92 |
| HD-S | Knee | AK45-10 | 13.1 / 7.0 | 22.0 / 14.5 | 72 / 25 | **x2.85** (power) | x2.65 (6.6 / 2.5) | x1.11 |
| HD-S | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 15.0 / 11.6 | 14.8 / 3.1 | 122 / 9 | **x13.29** (power) | x2.03 (7.6 / 3.7) | x4.08 |
| HD-S | Ankle pitch | 2 x DM-J6248P RSU (target) | 15.0 / 43.5 | 14.8 / 14.9 | 122 / 162 | **x0.99** (speed) | x0.56 (7.6 / 13.4) | x0.73 |
| HD-S | Ankle roll | STS3250 direct (interim) | 4.3 / 4.9 | - | - | **x0.88** (peak torque) | x1.39 (2.2 / 1.6) | x0.88 |
| HD-S | Ankle roll | 2 x DM-J6248P RSU (target) | 4.3 / 36.8 | - | - | **x0.12** (peak torque) | x0.19 (2.2 / 11.4) | x0.12 |
| M | Hip pitch | MX-64AT (BOM) | 10.8 / 5.7 | 14.3 / 6.3 | 39 / 9 | **x4.29** (power) | x6.70 (7.7 / 1.1) | x2.35 |
| M | Hip pitch | AK45-10 (as in the walk sim) | 10.8 / 7.0 | 14.3 / 14.5 | 39 / 25 | **x1.55** (peak torque) | x3.07 (7.7 / 2.5) | x1.04 |
| M | Hip roll | XM540-W270-T (BOM) | 10.5 / 10.3 | 3.3 / 3.0 | 9 / 8 | **x1.11** (power) | x2.61 (5.4 / 2.1) | x0.79 |
| M | Hip roll | AK45-10 (as in the walk sim) | 10.5 / 7.0 | 3.3 / 14.5 | 9 / 25 | **x1.50** (peak torque) | x2.14 (5.4 / 2.5) | x1.01 |
| M | Knee | AK45-10 | 13.6 / 7.0 | 21.0 / 14.5 | 71 / 25 | **x2.81** (power) | x2.76 (6.9 / 2.5) | x1.08 |
| M | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 16.0 / 11.6 | 14.1 / 3.1 | 121 / 9 | **x13.21** (power) | x2.19 (8.2 / 3.7) | x4.34 |
| M | Ankle pitch | 2 x DM-J6248P RSU (target) | 16.0 / 47.5 | 14.1 / 14.1 | 121 / 168 | **x1.00** (speed) | x0.55 (8.2 / 14.7) | x0.75 |
| M | Ankle roll | STS3250 direct (interim) | 4.6 / 4.9 | - | - | **x0.94** (peak torque) | x1.49 (2.3 / 1.6) | x0.94 |
| M | Ankle roll | 2 x DM-J6248P RSU (target) | 4.6 / 39.3 | - | - | **x0.12** (peak torque) | x0.19 (2.3 / 12.2) | x0.12 |
| HD-M | Hip pitch | MX-64AT (BOM) | 12.6 / 5.7 | 13.8 / 6.3 | 43 / 9 | **x4.81** (power) | x7.77 (8.9 / 1.1) | x2.73 |
| HD-M | Hip pitch | AK45-10 (as in the walk sim) | 12.6 / 7.0 | 13.8 / 14.5 | 43 / 25 | **x1.80** (peak torque) | x3.56 (8.9 / 2.5) | x1.24 |
| HD-M | Hip roll | XM540-W270-T (BOM) | 12.1 / 10.3 | 3.1 / 3.0 | 9 / 8 | **x1.21** (power) | x3.03 (6.2 / 2.1) | x0.82 |
| HD-M | Hip roll | AK45-10 (as in the walk sim) | 12.1 / 7.0 | 3.1 / 14.5 | 9 / 25 | **x1.73** (peak torque) | x2.49 (6.2 / 2.5) | x1.20 |
| HD-M | Knee | AK45-10 | 15.3 / 7.0 | 20.1 / 14.5 | 77 / 25 | **x3.02** (power) | x3.14 (7.8 / 2.5) | x1.04 |
| HD-M | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 18.6 / 11.6 | 13.4 / 3.1 | 130 / 9 | **x14.23** (power) | x2.56 (9.5 / 3.7) | x5.00 |
| HD-M | Ankle pitch | 2 x DM-J6248P RSU (target) | 18.6 / 51.6 | 13.4 / 13.4 | 130 / 173 | **x1.00** (speed) | x0.60 (9.5 / 15.9) | x0.76 |
| HD-M | Ankle roll | STS3250 direct (interim) | 5.5 / 4.9 | - | - | **x1.13** (peak torque) | x1.81 (2.8 / 1.6) | x1.13 |
| HD-M | Ankle roll | 2 x DM-J6248P RSU (target) | 5.5 / 41.9 | - | - | **x0.13** (peak torque) | x0.22 (2.8 / 12.9) | x0.13 |
| L | Hip pitch | MX-64AT (BOM) | 12.8 / 5.7 | 13.4 / 6.3 | 43 / 9 | **x4.76** (power) | x7.92 (9.1 / 1.1) | x2.79 |
| L | Hip pitch | AK45-10 (as in the walk sim) | 12.8 / 7.0 | 13.4 / 14.5 | 43 / 25 | **x1.83** (peak torque) | x3.63 (9.1 / 2.5) | x1.30 |
| L | Hip roll | XM540-W270-T (BOM) | 12.5 / 10.3 | 3.0 / 3.0 | 9 / 8 | **x1.21** (peak torque) | x3.14 (6.5 / 2.1) | x0.87 |
| L | Hip roll | AK45-10 (as in the walk sim) | 12.5 / 7.0 | 3.0 / 14.5 | 9 / 25 | **x1.78** (peak torque) | x2.58 (6.5 / 2.5) | x1.27 |
| L | Knee | AK45-10 | 15.3 / 7.0 | 19.3 / 14.5 | 74 / 25 | **x2.90** (power) | x3.17 (7.9 / 2.5) | x1.02 |
| L | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 19.2 / 11.6 | 12.8 / 3.1 | 125 / 9 | **x13.70** (power) | x2.67 (9.9 / 3.7) | x5.15 |
| L | Ankle pitch | 2 x DM-J6248P RSU (target) | 19.2 / 55.2 | 12.8 / 12.8 | 125 / 177 | **x0.99** (speed) | x0.58 (9.9 / 17.1) | x0.77 |
| L | Ankle roll | STS3250 direct (interim) | 5.7 / 4.9 | - | - | **x1.16** (peak torque) | x1.87 (2.9 / 1.6) | x1.16 |
| L | Ankle roll | 2 x DM-J6248P RSU (target) | 5.7 / 44.1 | - | - | **x0.13** (peak torque) | x0.22 (2.9 / 13.6) | x0.13 |
| HD | Hip pitch | MX-64AT (BOM) | 13.8 / 5.7 | 13.4 / 6.3 | 46 / 9 | **x5.11** (power) | x8.50 (9.7 / 1.1) | x3.00 |
| HD | Hip pitch | AK45-10 (as in the walk sim) | 13.8 / 7.0 | 13.4 / 14.5 | 46 / 25 | **x1.97** (peak torque) | x3.89 (9.7 / 2.5) | x1.40 |
| HD | Hip roll | XM540-W270-T (BOM) | 13.3 / 10.3 | 3.0 / 3.0 | 10 / 8 | **x1.29** (peak torque) | x3.35 (6.9 / 2.1) | x0.92 |
| HD | Hip roll | AK45-10 (as in the walk sim) | 13.3 / 7.0 | 3.0 / 14.5 | 10 / 25 | **x1.90** (peak torque) | x2.75 (6.9 / 2.5) | x1.36 |
| HD | Knee | AK45-10 | 16.3 / 7.0 | 19.3 / 14.5 | 79 / 25 | **x3.10** (power) | x3.38 (8.5 / 2.5) | x1.10 |
| HD | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 20.4 / 11.6 | 12.8 / 3.1 | 134 / 9 | **x14.60** (power) | x2.84 (10.6 / 3.7) | x5.48 |
| HD | Ankle pitch | 2 x DM-J6248P RSU (target) | 20.4 / 55.2 | 12.8 / 12.8 | 134 / 177 | **x0.99** (speed) | x0.62 (10.6 / 17.1) | x0.77 |
| HD | Ankle roll | STS3250 direct (interim) | 6.2 / 4.9 | - | - | **x1.26** (peak torque) | x2.04 (3.2 / 1.6) | x1.26 |
| HD | Ankle roll | 2 x DM-J6248P RSU (target) | 6.2 / 44.1 | - | - | **x0.14** (peak torque) | x0.24 (3.2 / 13.6) | x0.14 |

**4. Required vs available at a literal 1.2 m/s.** Each cell is required / available. **Shortfall** = the largest of the peak-torque, speed and power factors (above 1.00 the actuator cannot do it) and the metric that sets it. The RMS factor (RMS torque / continuous or rated torque) is an ESTIMATE on both sides (rated figures: AK45-10 and STS3250 rated; MX-64AT and XM540 continuous = 20 % of stall, ESTIMATE in sim/mujoco/servos.py; DM-J6248P rated x pose factor) and is reported beside the shortfall, not inside it. Old (E43) shortfall in the last column.

| Size | Joint | Actuator | Peak N m | Speed rad/s | Power W | **Shortfall** (sets it) | RMS factor (ESTIMATE) | Old shortfall |
|---|---|---|---|---|---|---|---|---|
| S | Hip pitch | MX-64AT (BOM) | 7.8 / 5.7 | 15.3 / 6.3 | 30 / 9 | **x3.29** (power) | x4.81 (5.5 / 1.1) | x1.99 |
| S | Hip pitch | AK45-10 (as in the walk sim) | 7.8 / 7.0 | 15.3 / 14.5 | 30 / 25 | **x1.17** (power) | x2.20 (5.5 / 2.5) | x0.87 |
| S | Hip roll | XM540-W270-T (BOM) | 7.5 / 10.3 | 3.3 / 3.0 | 6 / 8 | **x1.10** (speed) | x1.91 (3.9 / 2.1) | x0.85 |
| S | Hip roll | AK45-10 (as in the walk sim) | 7.5 / 7.0 | 3.3 / 14.5 | 6 / 25 | **x1.08** (peak torque) | x1.57 (3.9 / 2.5) | x0.79 |
| S | Knee | AK45-10 | 9.0 / 7.0 | 21.9 / 14.5 | 49 / 25 | **x1.94** (power) | x1.88 (4.7 / 2.5) | x1.15 |
| S | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 11.6 / 11.6 | 14.4 / 3.1 | 84 / 9 | **x9.17** (power) | x1.62 (6.1 / 3.7) | x3.63 |
| S | Ankle pitch | 2 x DM-J6248P RSU (target) | 11.6 / 39.4 | 14.4 / 15.8 | 84 / 156 | **x0.91** (speed) | x0.50 (6.1 / 12.2) | x0.72 |
| S | Ankle roll | STS3250 direct (interim) | 3.5 / 4.9 | - | - | **x0.72** (peak torque) | x1.18 (1.8 / 1.6) | x0.72 |
| S | Ankle roll | 2 x DM-J6248P RSU (target) | 3.5 / 34.3 | - | - | **x0.10** (peak torque) | x0.17 (1.8 / 10.6) | x0.10 |
| HD-S | Hip pitch | MX-64AT (BOM) | 8.8 / 5.7 | 14.7 / 6.3 | 32 / 9 | **x3.58** (power) | x5.43 (6.2 / 1.1) | x2.24 |
| HD-S | Hip pitch | AK45-10 (as in the walk sim) | 8.8 / 7.0 | 14.7 / 14.5 | 32 / 25 | **x1.27** (power) | x2.49 (6.2 / 2.5) | x0.95 |
| HD-S | Hip roll | XM540-W270-T (BOM) | 8.5 / 10.3 | 3.1 / 3.0 | 7 / 8 | **x1.04** (speed) | x2.17 (4.4 / 2.1) | x0.82 |
| HD-S | Hip roll | AK45-10 (as in the walk sim) | 8.5 / 7.0 | 3.1 / 14.5 | 7 / 25 | **x1.21** (peak torque) | x1.78 (4.4 / 2.5) | x0.92 |
| HD-S | Knee | AK45-10 | 9.8 / 7.0 | 20.8 / 14.5 | 51 / 25 | **x2.00** (power) | x2.06 (5.2 / 2.5) | x1.11 |
| HD-S | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 13.1 / 11.6 | 13.6 / 3.1 | 86 / 9 | **x9.44** (power) | x1.85 (6.9 / 3.7) | x4.08 |
| HD-S | Ankle pitch | 2 x DM-J6248P RSU (target) | 13.1 / 43.5 | 13.6 / 14.9 | 86 / 162 | **x0.91** (speed) | x0.51 (6.9 / 13.4) | x0.73 |
| HD-S | Ankle roll | STS3250 direct (interim) | 4.3 / 4.9 | - | - | **x0.88** (peak torque) | x1.45 (2.3 / 1.6) | x0.88 |
| HD-S | Ankle roll | 2 x DM-J6248P RSU (target) | 4.3 / 36.8 | - | - | **x0.12** (peak torque) | x0.20 (2.3 / 11.4) | x0.12 |
| M | Hip pitch | MX-64AT (BOM) | 9.3 / 5.7 | 14.2 / 6.3 | 33 / 9 | **x3.65** (power) | x5.72 (6.5 / 1.1) | x2.35 |
| M | Hip pitch | AK45-10 (as in the walk sim) | 9.3 / 7.0 | 14.2 / 14.5 | 33 / 25 | **x1.32** (peak torque) | x2.62 (6.5 / 2.5) | x1.04 |
| M | Hip roll | XM540-W270-T (BOM) | 9.0 / 10.3 | 3.0 / 3.0 | 7 / 8 | **x0.98** (speed) | x2.32 (4.8 / 2.1) | x0.79 |
| M | Hip roll | AK45-10 (as in the walk sim) | 9.0 / 7.0 | 3.0 / 14.5 | 7 / 25 | **x1.28** (peak torque) | x1.90 (4.8 / 2.5) | x1.01 |
| M | Knee | AK45-10 | 10.0 / 7.0 | 19.9 / 14.5 | 50 / 25 | **x1.96** (power) | x2.13 (5.3 / 2.5) | x1.08 |
| M | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 14.0 / 11.6 | 13.0 / 3.1 | 85 / 9 | **x9.24** (power) | x2.00 (7.4 / 3.7) | x4.34 |
| M | Ankle pitch | 2 x DM-J6248P RSU (target) | 14.0 / 47.5 | 13.0 / 14.1 | 85 / 168 | **x0.92** (speed) | x0.51 (7.4 / 14.7) | x0.75 |
| M | Ankle roll | STS3250 direct (interim) | 4.6 / 4.9 | - | - | **x0.94** (peak torque) | x1.56 (2.4 / 1.6) | x0.94 |
| M | Ankle roll | 2 x DM-J6248P RSU (target) | 4.6 / 39.3 | - | - | **x0.12** (peak torque) | x0.20 (2.4 / 12.2) | x0.12 |
| HD-M | Hip pitch | MX-64AT (BOM) | 10.7 / 5.7 | 13.8 / 6.3 | 37 / 9 | **x4.10** (power) | x6.63 (7.6 / 1.1) | x2.73 |
| HD-M | Hip pitch | AK45-10 (as in the walk sim) | 10.7 / 7.0 | 13.8 / 14.5 | 37 / 25 | **x1.53** (peak torque) | x3.03 (7.6 / 2.5) | x1.24 |
| HD-M | Hip roll | XM540-W270-T (BOM) | 10.3 / 10.3 | 2.8 / 3.0 | 7 / 8 | **x1.01** (peak torque) | x2.69 (5.5 / 2.1) | x0.82 |
| HD-M | Hip roll | AK45-10 (as in the walk sim) | 10.3 / 7.0 | 2.8 / 14.5 | 7 / 25 | **x1.48** (peak torque) | x2.21 (5.5 / 2.5) | x1.20 |
| HD-M | Knee | AK45-10 | 11.2 / 7.0 | 19.1 / 14.5 | 53 / 25 | **x2.10** (power) | x2.39 (6.0 / 2.5) | x1.04 |
| HD-M | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 16.2 / 11.6 | 12.4 / 3.1 | 90 / 9 | **x9.79** (power) | x2.33 (8.7 / 3.7) | x5.00 |
| HD-M | Ankle pitch | 2 x DM-J6248P RSU (target) | 16.2 / 51.6 | 12.4 / 13.4 | 90 / 173 | **x0.92** (speed) | x0.54 (8.7 / 15.9) | x0.76 |
| HD-M | Ankle roll | STS3250 direct (interim) | 5.5 / 4.9 | - | - | **x1.13** (peak torque) | x1.89 (3.0 / 1.6) | x1.13 |
| HD-M | Ankle roll | 2 x DM-J6248P RSU (target) | 5.5 / 41.9 | - | - | **x0.13** (peak torque) | x0.23 (3.0 / 12.9) | x0.13 |
| L | Hip pitch | MX-64AT (BOM) | 10.9 / 5.7 | 13.4 / 6.3 | 37 / 9 | **x4.06** (power) | x6.75 (7.7 / 1.1) | x2.79 |
| L | Hip pitch | AK45-10 (as in the walk sim) | 10.9 / 7.0 | 13.4 / 14.5 | 37 / 25 | **x1.56** (peak torque) | x3.09 (7.7 / 2.5) | x1.30 |
| L | Hip roll | XM540-W270-T (BOM) | 10.6 / 10.3 | 2.7 / 3.0 | 7 / 8 | **x1.03** (peak torque) | x2.78 (5.7 / 2.1) | x0.87 |
| L | Hip roll | AK45-10 (as in the walk sim) | 10.6 / 7.0 | 2.7 / 14.5 | 7 / 25 | **x1.52** (peak torque) | x2.28 (5.7 / 2.5) | x1.27 |
| L | Knee | AK45-10 | 11.1 / 7.0 | 18.4 / 14.5 | 51 / 25 | **x2.00** (power) | x2.38 (5.9 / 2.5) | x1.02 |
| L | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 16.8 / 11.6 | 11.8 / 3.1 | 85 / 9 | **x9.27** (power) | x2.42 (9.0 / 3.7) | x5.15 |
| L | Ankle pitch | 2 x DM-J6248P RSU (target) | 16.8 / 55.2 | 11.8 / 12.8 | 85 / 177 | **x0.92** (speed) | x0.53 (9.0 / 17.1) | x0.77 |
| L | Ankle roll | STS3250 direct (interim) | 5.7 / 4.9 | - | - | **x1.16** (peak torque) | x1.95 (3.1 / 1.6) | x1.16 |
| L | Ankle roll | 2 x DM-J6248P RSU (target) | 5.7 / 44.1 | - | - | **x0.13** (peak torque) | x0.22 (3.1 / 13.6) | x0.13 |
| HD | Hip pitch | MX-64AT (BOM) | 11.7 / 5.7 | 13.4 / 6.3 | 39 / 9 | **x4.36** (power) | x7.25 (8.3 / 1.1) | x3.00 |
| HD | Hip pitch | AK45-10 (as in the walk sim) | 11.7 / 7.0 | 13.4 / 14.5 | 39 / 25 | **x1.68** (peak torque) | x3.32 (8.3 / 2.5) | x1.40 |
| HD | Hip roll | XM540-W270-T (BOM) | 11.3 / 10.3 | 2.7 / 3.0 | 8 / 8 | **x1.10** (peak torque) | x2.97 (6.1 / 2.1) | x0.92 |
| HD | Hip roll | AK45-10 (as in the walk sim) | 11.3 / 7.0 | 2.7 / 14.5 | 8 / 25 | **x1.62** (peak torque) | x2.44 (6.1 / 2.5) | x1.36 |
| HD | Knee | AK45-10 | 11.8 / 7.0 | 18.4 / 14.5 | 54 / 25 | **x2.13** (power) | x2.54 (6.4 / 2.5) | x1.10 |
| HD | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 17.9 / 11.6 | 11.8 / 3.1 | 90 / 9 | **x9.88** (power) | x2.58 (9.6 / 3.7) | x5.48 |
| HD | Ankle pitch | 2 x DM-J6248P RSU (target) | 17.9 / 55.2 | 11.8 / 12.8 | 90 / 177 | **x0.92** (speed) | x0.56 (9.6 / 17.1) | x0.77 |
| HD | Ankle roll | STS3250 direct (interim) | 6.2 / 4.9 | - | - | **x1.26** (peak torque) | x2.12 (3.3 / 1.6) | x1.26 |
| HD | Ankle roll | 2 x DM-J6248P RSU (target) | 6.2 / 44.1 | - | - | **x0.14** (peak torque) | x0.24 (3.3 / 13.6) | x0.14 |

**5. Best shortfall per size and joint at 1.4 m/s (smallest over the listed actuators), and the highest literal speed (m/s) that actuator still carries at today's mass (peak torque, speed and power all <= 1.00; bisection above the E43 speed; 'below E43' = it fails even at the old speed).**

| Size | Hip pitch | Hip roll | Knee | Ankle pitch | Ankle roll |
|---|---|---|---|---|---|
| S | x1.38 AK45-10, top 0.84 m/s | x1.22 XM540-W270-T, top 1.02 m/s | x2.74 AK45-10, top below E43 (0.71) | x0.99 2 x DM-J6248P RSU, top 1.41 m/s | x0.10 2 x DM-J6248P RSU, top >= 4.00 m/s |
| HD-S | x1.50 AK45-10, top 0.90 m/s | x1.14 XM540-W270-T, top 1.13 m/s | x2.85 AK45-10, top below E43 (0.74) | x0.99 2 x DM-J6248P RSU, top 1.41 m/s | x0.12 2 x DM-J6248P RSU, top >= 4.00 m/s |
| M | x1.55 AK45-10, top below E43 (0.76) | x1.11 XM540-W270-T, top 1.24 m/s | x2.81 AK45-10, top below E43 (0.76) | x1.00 2 x DM-J6248P RSU, top 1.41 m/s | x0.12 2 x DM-J6248P RSU, top >= 4.00 m/s |
| HD-M | x1.80 AK45-10, top below E43 (0.79) | x1.21 XM540-W270-T, top 1.19 m/s | x3.02 AK45-10, top below E43 (0.79) | x1.00 2 x DM-J6248P RSU, top 1.40 m/s | x0.13 2 x DM-J6248P RSU, top >= 4.00 m/s |
| L | x1.83 AK45-10, top below E43 (0.81) | x1.21 XM540-W270-T, top 1.16 m/s | x2.90 AK45-10, top below E43 (0.81) | x0.99 2 x DM-J6248P RSU, top 1.41 m/s | x0.13 2 x DM-J6248P RSU, top >= 4.00 m/s |
| HD | x1.97 AK45-10, top below E43 (0.81) | x1.29 XM540-W270-T, top 1.09 m/s | x3.10 AK45-10, top below E43 (0.81) | x0.99 2 x DM-J6248P RSU, top 1.41 m/s | x0.14 2 x DM-J6248P RSU, top >= 4.00 m/s |

**6. Required torque density at 1.4 m/s** (required peak torque / mass of the actuator that is there today, N m per kg; available = datasheet peak / mass). A drop-in at the same mass needs this much; the lighter the part, the higher the density.

| Size | Joint | Actuator | Required N m/kg | Available N m/kg | Needed / available |
|---|---|---|---|---|---|
| S | Hip pitch | MX-64AT (BOM) | 67.6 | 42.4 | x1.59 |
| S | Hip pitch | AK45-10 (as in the walk sim) | 34.8 | 26.7 | x1.30 |
| S | Hip roll | XM540-W270-T (BOM) | 53.5 | 62.2 | x0.86 |
| S | Hip roll | AK45-10 (as in the walk sim) | 33.7 | 26.7 | x1.26 |
| S | Knee | AK45-10 | 45.8 | 26.7 | x1.71 |
| S | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 76.3 | 66.7 | x1.14 |
| S | Ankle pitch | 2 x DM-J6248P RSU (target) | 10.1 | 29.9 | x0.34 |
| S | Ankle roll | STS3250 direct (interim) | 47.6 | 65.8 | x0.72 |
| S | Ankle roll | 2 x DM-J6248P RSU (target) | 2.7 | 25.9 | x0.10 |
| HD-S | Hip pitch | MX-64AT (BOM) | 76.2 | 42.4 | x1.80 |
| HD-S | Hip pitch | AK45-10 (as in the walk sim) | 39.3 | 26.7 | x1.47 |
| HD-S | Hip roll | XM540-W270-T (BOM) | 60.1 | 62.2 | x0.97 |
| HD-S | Hip roll | AK45-10 (as in the walk sim) | 37.9 | 26.7 | x1.42 |
| HD-S | Knee | AK45-10 | 50.2 | 26.7 | x1.88 |
| HD-S | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 85.7 | 66.4 | x1.29 |
| HD-S | Ankle pitch | 2 x DM-J6248P RSU (target) | 11.4 | 32.9 | x0.35 |
| HD-S | Ankle roll | STS3250 direct (interim) | 58.0 | 65.8 | x0.88 |
| HD-S | Ankle roll | 2 x DM-J6248P RSU (target) | 3.3 | 27.9 | x0.12 |
| M | Hip pitch | MX-64AT (BOM) | 80.4 | 42.4 | x1.90 |
| M | Hip pitch | AK45-10 (as in the walk sim) | 41.4 | 26.7 | x1.55 |
| M | Hip roll | XM540-W270-T (BOM) | 63.8 | 62.2 | x1.03 |
| M | Hip roll | AK45-10 (as in the walk sim) | 40.2 | 26.7 | x1.50 |
| M | Knee | AK45-10 | 51.9 | 26.7 | x1.94 |
| M | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 91.8 | 66.6 | x1.38 |
| M | Ankle pitch | 2 x DM-J6248P RSU (target) | 12.2 | 36.0 | x0.34 |
| M | Ankle roll | STS3250 direct (interim) | 61.8 | 65.8 | x0.94 |
| M | Ankle roll | 2 x DM-J6248P RSU (target) | 3.5 | 29.8 | x0.12 |
| HD-M | Hip pitch | MX-64AT (BOM) | 93.1 | 42.4 | x2.20 |
| HD-M | Hip pitch | AK45-10 (as in the walk sim) | 48.0 | 26.7 | x1.80 |
| HD-M | Hip roll | XM540-W270-T (BOM) | 73.6 | 62.2 | x1.18 |
| HD-M | Hip roll | AK45-10 (as in the walk sim) | 46.3 | 26.7 | x1.73 |
| HD-M | Knee | AK45-10 | 58.4 | 26.7 | x2.18 |
| HD-M | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 105.7 | 66.3 | x1.59 |
| HD-M | Ankle pitch | 2 x DM-J6248P RSU (target) | 14.1 | 39.1 | x0.36 |
| HD-M | Ankle roll | STS3250 direct (interim) | 74.5 | 65.8 | x1.13 |
| HD-M | Ankle roll | 2 x DM-J6248P RSU (target) | 4.2 | 31.7 | x0.13 |
| L | Hip pitch | MX-64AT (BOM) | 95.0 | 42.4 | x2.24 |
| L | Hip pitch | AK45-10 (as in the walk sim) | 49.0 | 26.7 | x1.83 |
| L | Hip roll | XM540-W270-T (BOM) | 75.5 | 62.2 | x1.21 |
| L | Hip roll | AK45-10 (as in the walk sim) | 47.6 | 26.7 | x1.78 |
| L | Knee | AK45-10 | 58.4 | 26.7 | x2.18 |
| L | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 109.6 | 66.5 | x1.65 |
| L | Ankle pitch | 2 x DM-J6248P RSU (target) | 14.5 | 41.9 | x0.35 |
| L | Ankle roll | STS3250 direct (interim) | 76.1 | 65.8 | x1.16 |
| L | Ankle roll | 2 x DM-J6248P RSU (target) | 4.3 | 33.4 | x0.13 |
| HD | Hip pitch | MX-64AT (BOM) | 101.9 | 42.4 | x2.41 |
| HD | Hip pitch | AK45-10 (as in the walk sim) | 52.5 | 26.7 | x1.97 |
| HD | Hip roll | XM540-W270-T (BOM) | 80.6 | 62.2 | x1.29 |
| HD | Hip roll | AK45-10 (as in the walk sim) | 50.7 | 26.7 | x1.90 |
| HD | Knee | AK45-10 | 62.3 | 26.7 | x2.33 |
| HD | Ankle pitch | STS3250 + 2.5:1 stage (interim) | 116.3 | 66.3 | x1.76 |
| HD | Ankle pitch | 2 x DM-J6248P RSU (target) | 15.5 | 41.9 | x0.37 |
| HD | Ankle roll | STS3250 direct (interim) | 83.1 | 65.8 | x1.26 |
| HD | Ankle roll | 2 x DM-J6248P RSU (target) | 4.7 | 33.4 | x0.14 |

**6b. Sensitivity to the gait bridge at 1.4 m/s (ESTIMATE).** The human data has no gait between the fast walk (1.75) and the run (3.50 m/s). Required peak torque N m and the AK45-10 shortfall (peak torque, speed, power) with the human moments and powers of the fast walk (u = 0, lower bound), of the linear bridge (used above) and of the run (u = 1, upper bound); stride, range of motion and speeds are the bridge's in all three.

| Size | Joint | u = 0 (fast-walk moments) | Bridge (used) | u = 1 (run moments) |
|---|---|---|---|---|
| S | Hip pitch | 5.7 N m, x1.06 (speed) | 9.1 N m, x1.38 (power) | 11.6 N m, x1.76 (power) |
| S | Hip roll | 5.5 N m, x0.79 (peak torque) | 8.8 N m, x1.26 (peak torque) | 11.3 N m, x1.61 (peak torque) |
| S | Knee | 4.4 N m, x1.60 (speed) | 12.0 N m, x2.74 (power) | 17.6 N m, x4.02 (power) |
| HD-S | Hip pitch | 6.7 N m, x1.02 (speed) | 10.3 N m, x1.50 (power) | 13.6 N m, x1.98 (power) |
| HD-S | Hip roll | 6.4 N m, x0.92 (peak torque) | 9.9 N m, x1.42 (peak torque) | 13.2 N m, x1.88 (peak torque) |
| HD-S | Knee | 5.1 N m, x1.52 (speed) | 13.1 N m, x2.85 (power) | 20.6 N m, x4.46 (power) |
| M | Hip pitch | 7.3 N m, x1.04 (peak torque) | 10.8 N m, x1.55 (peak torque) | 14.9 N m, x2.12 (peak torque) |
| M | Hip roll | 7.0 N m, x1.01 (peak torque) | 10.5 N m, x1.50 (peak torque) | 14.5 N m, x2.07 (peak torque) |
| M | Knee | 5.6 N m, x1.45 (speed) | 13.6 N m, x2.81 (power) | 22.6 N m, x4.67 (power) |
| HD-M | Hip pitch | 8.8 N m, x1.25 (peak torque) | 12.6 N m, x1.80 (peak torque) | 17.8 N m, x2.54 (peak torque) |
| HD-M | Hip roll | 8.4 N m, x1.20 (peak torque) | 12.1 N m, x1.73 (peak torque) | 17.2 N m, x2.46 (peak torque) |
| HD-M | Knee | 6.7 N m, x1.38 (speed) | 15.3 N m, x3.02 (power) | 27.0 N m, x5.33 (power) |
| L | Hip pitch | 9.2 N m, x1.31 (peak torque) | 12.8 N m, x1.83 (peak torque) | 18.7 N m, x2.68 (peak torque) |
| L | Hip roll | 8.9 N m, x1.27 (peak torque) | 12.5 N m, x1.78 (peak torque) | 18.3 N m, x2.61 (peak torque) |
| L | Knee | 7.1 N m, x1.35 (power) | 15.3 N m, x2.90 (power) | 28.6 N m, x5.42 (power) |
| HD | Hip pitch | 9.9 N m, x1.41 (peak torque) | 13.8 N m, x1.97 (peak torque) | 20.1 N m, x2.87 (peak torque) |
| HD | Hip roll | 9.5 N m, x1.36 (peak torque) | 13.3 N m, x1.90 (peak torque) | 19.5 N m, x2.78 (peak torque) |
| HD | Knee | 7.6 N m, x1.45 (power) | 16.3 N m, x3.10 (power) | 30.5 N m, x5.79 (power) |

**7. Mass budget with the repo's own iteration** (W.iterate: grow the leg actuators of record, frame and pack until the mass converges; class of record = each joint's stall x no-load / 4 per kg; minimum class = the smallest actuator class specific power W/kg, all four joints, that converges under the 40.82 kg cap). Design-of-record masses do not change in this pass; this is the mass the requirement would cost.

| Size | Skin-on kg today | Old: converged kg | 1.2 m/s: converged kg (margin to cap) / min class W/kg | 1.4 m/s: converged kg (margin to cap) / min class W/kg |
|---|---|---|---|---|
| S | 18.14 | 19.45 (+21.37) | 24.45 (+16.37) / 34 | 29.45 (+11.37) / 46 |
| HD-S | 19.65 | 21.36 (+19.46) | 26.44 (+14.38) / 36 | 31.89 (+8.93) / 49 |
| M | 20.23 | 22.11 (+18.71) | 26.65 (+14.17) / 35 | 31.85 (+8.97) / 48 |
| HD-M | 22.60 | 25.09 (+15.73) | 29.81 (+11.01) / 38 | 35.70 (+5.12) / 53 |
| L | 22.57 | 25.14 (+15.68) | 29.12 (+11.70) / 36 | 34.60 (+6.22) / 51 |
| HD | 24.05 | 26.86 (+13.96) | 31.41 (+9.41) / 40 | 37.53 (+3.29) / 56 |

**8. Parallel ankle: per-motor peak torque x no-load speed at 22.2 V (N m rad/s), needed at 1.4 m/s vs available.** Needed = `need_product()` of bom/parallel_ankle_rsu.py (the J6248P solution meets the speed corner exactly, so it is the product that solution uses; ESTIMATE). Available = datasheet peak x no-load speed (DAMIAO 24 V figures scaled linearly to 22.2 V, ESTIMATE; DM-J8006-2EC V1.1 is the conditional S / HD-S pick of 3:55 PM PT, replaced by the J6248P front stack on Craig's 4:21 PM PT call (commit 3476856); shown for reference). Ratio = needed / available (above 1.00 it falls short).

| Size | Needed | DM-J6248P-2EC: avail. (needed / avail.) | DM-J8006-2EC V1.1: avail. (needed / avail.) | AK45-10: avail. (needed / avail.) |
|---|---|---|---|---|
| S | 273 | 564 (x0.48) | 376 (x0.72) | 102 (x2.68) |
| HD-S | 283 | 564 (x0.50) | 376 (x0.75) | 102 (x2.78) |
| M | 278 | 564 (x0.49) | 376 (x0.74) | 102 (x2.73) |
| HD-M | 298 | 564 (x0.53) | 376 (x0.79) | 102 (x2.93) |
| L | 288 | 564 (x0.51) | 376 (x0.77) | 102 (x2.83) |
| HD | 307 | 564 (x0.54) | 376 (x0.82) | 102 (x3.02) |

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
