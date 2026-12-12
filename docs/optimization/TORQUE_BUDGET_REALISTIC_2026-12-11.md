# TORQUE_BUDGET_REALISTIC_2026-12-11.md — Unit-1 torque budget with realistic actuator numbers (efficiency, torque-speed curves, reflected inertia, thermal derating, tendon losses)

Written 2026-12-11, about 5:40 PM PT (Jade), for Craig's request on the call at 5:14 PM PT: upgrade the Unit-1 torque math from ideal transmission efficiency to realistic numbers. **Paper study only.** No part, approved spec, controller or sim parameter changes, and the walking sim was not re-run (the box is loaded, so this is a calculation and research job). The requirement side is the approved 1.4 m/s sizing of `docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md` (`sim/actuator_sizing_literal.py`), unchanged. This pass changes how the **available** side is counted, and adds the **reflected rotor inertia** to the required side. Reproduce and check with `python3 sim/torque_budget_realistic.py` (`--write` rewrites section 9, `--check` fails if it is stale; run by the torque-budget test in test/sim).

**Labels.** Every number is **D** (datasheet or maker page, URL in section 2), **C** (calculated here from D numbers or from the repo's sizing model) or **E** (estimate, with the reasoning given). No datasheet value is invented. When a maker does not publish a value, the doc says so and uses a labeled E.

**Update, 2026-12-11, about 5:55 PM PT (branch `torque-picks-2026-12-11`): Craig approved all five picks of section 6 at 5:49 PM PT.** The approved method (speed under load, the rotor term added straight onto the peak for screening) is the one the tables below already use, so no ratio changes. What changes: the 2030 ankle pitch requirement is recorded (table R9, E100), the knife grip is scored as a short-duty squeeze (R6, E101), and the hand spec gets a tendon stretch limit of 5 mm or less (R6, E103). Branch deleted 2026-12-11; the picks reached main through PR #14 ("Rescue torque picks"), see `retired/README.md`.

## 1. Verdict

1. **Ankle pitch, the 2 × DM-J6248P RSU: flips from pass to FAIL at every size.** Ideal ×0.99–1.00 becomes realistic **×1.30–1.37** at 1.4 m/s, and ×1.17–1.20 at 1.2 m/s (C). The crank was sized so the pair's **no-load** speed exactly meets the 1.4 m/s speed corner, so it has no speed left once the motor carries any torque at that speed. On the DAMIAO curve (E, built from the published rated point), the speed under load sets the ratio. The reflected rotor inertia adds to that: 48:1 through a 2.2–2.7× speed-up crank puts 0.041–0.063 kg·m² at the joint, which takes 21–22 N·m at the gait's peak acceleration (C, from an E rotor inertia). That is more than the 13–20 N·m sizing torque. The verdict holds with the rotor term off (×1.11–1.13) and with half the rotor inertia (×1.20–1.23). It passes (×0.99–1.00) only if the ankle carries **no** torque at its peak speed (table R4). Continuous duty also flips: ×0.53–0.61 → **×1.14–1.31** (rotor RMS plus derating; without the rotor term it stays a pass, ×0.76–0.88).
2. **Hands: the continuous power grip drops below the knife need (pass → FAIL at every size).** HAND_DESIGN's 41–57 N becomes **19–34 N** (C). The losses: sheath capstan over 410–515° (E), the palm channel, MCP pin friction, the extensor preload, and the STS3215 derated to ×0.72 in the over-full chest pack. The knife needs 42.8 N. The **78 N short squeeze still holds** at every size, because it is capped by the MCP pin, not by the line. **Pick 4 (Craig approved 5:49 PM PT): the knife grip is a short-duty squeeze,** so the knife grip passes at every size as a squeeze, and the continuous target stays at the new 19–34 N. The tendon line stretches 7–18 mm at the continuous line tension of 131 N (E modulus), which takes 137–335° of spool turn.
3. **Hip roll, XM540-W270-T: at 1.2 m/s it flips from pass to FAIL at M (0.98 → 1.24) and HD-M (1.00 → 1.28).** At 1.4 m/s the hip roll was already failing at every size, and it gets worse: ×1.09–1.28 → **×1.43–1.63**. The ROBOTIS performance graph tops out at 8.6 N·m measured at 12 V (8.33 N·m at 11.5 V, C), not the 10.6 N·m stall rating. Near that torque the speed is close to zero.
4. **Hip pitch, MX-64AT: already failing, now much worse.** Its performance graph tops out at **2.88 N·m** at 12 V (2.75 N·m at 11.5 V), against the 6.0 N·m stall rating. ROBOTIS's own note says real-world performance is closer to the graph than to the stall figure. At 1.4 m/s the ratio is ×5.77 at S. At HD-S and up, the torque the joint carries at peak speed is already above the curve's maximum, so the hip has no speed left at all (">9.99"). The AK45-10 screening minimum moves slightly: hip pitch ×1.35–2.00 (was ×1.36–1.95), hip roll ×1.26–1.89 (was ×1.24–1.88).
5. **Knee, AK45-10: the peak ratio improves, but continuous duty gets worse.** The peak ratio goes from ×2.70–3.07 to **×2.29–2.47**, now set by speed under load. CubeMars's measured load points give the AK45-10 more real power (33 W, C) than the ideal stall × no-load / 4 (25 W). Continuous duty goes from ×2.35–3.35 to **×3.10–4.40**, because the sleeve derating and the rotor term are now counted. Section 5 has the revised 2030 knee requirement (E86).
6. **Ankle roll (J6248P pair): still a large pass,** ×0.11–0.15 peak and ×0.24–0.34 continuous. The repo derives no roll speed, so no rotor term is counted there (TBD).
7. **No part, mass or approved spec changes in this pass.** The new flags are E100–E104 in OPEN_FLAGS, and the picks are in section 6.

## 2. Data sources (fetched 2026-12-11)

| Actuator | Source (URL) | What it gives (D) | Not published, so estimated (E) |
|---|---|---|---|
| CubeMars AK45-10 V3.0 KV75 | https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html (electrical table, "Temperature Rise Curve" load points); AK series manual https://www.cubemars.com/data/cms/202602/ak-series-prodcut-manual-v3-2-0-for-ak-3-0-robotic-actuator.pdf (driver and temperature reporting only) | 24 V rated; 2.5 N·m rated at 120 rpm; 7 N·m peak; 150 rpm no-load; rated current 1.9 A; peak current 5 A; Kt 0.127 N·m/A; Kv 75 rpm/V; Ke 13.33 V/krpm; phase R 2.2 Ω; L 1330 µH; **rotor inertia 157.33 g·cm²**; 10:1; 262 g; max continuous power 39 W; ambient −20…50 °C; backlash 18 arcmin; backdrive 0.1 N·m; load points: 2 N·m 130 rpm 1.68 A, 2.5 N·m 120 rpm 1.94 A, 3 N·m 110 rpm 2.32 A (bus current) | Efficiency is not published as a curve, so it is C from the load points: 67.5 / 67.4 / 62.1 % (electrical in → shaft, driver included). The speed curve above 3 N·m is E: it extrapolates the makers' 20 rpm per N·m slope, which the C check from R and Ke supports (20.9 rpm/N·m). No-load current is not published. The winding limit is taken as 100 °C (E; insulation class C is published, the throttle temperature is not). The "5 A peak current" with Kt 0.127 × 10 cannot make 7 N·m at the output, so one of the two is a bus figure (not resolved: bench) |
| ROBOTIS MX-64AT | https://emanual.robotis.com/docs/en/dxl/mx/mx-64/ (spec table) and its performance graph https://emanual.robotis.com/assets/images/dxl/mx/mx-64_ntgraph.jpg | Stall 5.5 / 6.0 / 7.3 N·m at 11.1 / 12 / 14.8 V (3.9 / 4.1 / 5.2 A); no-load 58 / 63 / 78 rpm; 200:1; coreless (Maxon) motor; 135 g; backlash 20 arcmin; standby 100 mA; internal temperature limit 80 °C (control table). **Graph (read off, ±0.1 N·m, ±1.5 rpm):** 64.2 rpm at 0.15 N·m → 25.1 rpm at 2.88 N·m (maximum measured torque); efficiency peak about 50 % at 0.75 N·m, 24 % at 2.88 N·m; current 0.22 A at 0.15 N·m → 2.58 A at 2.88 N·m | The graph voltage is not printed; 12 V is assumed (E). Continuous torque is not published: the repo's 20 % of stall (ROBOTIS America "estimated rated torque", `sim/mujoco/servos.py`) is kept (E). Rotor inertia is not published: 1.0 g·cm² (E, the repo's coreless value) |
| ROBOTIS XM540-W270-T | https://emanual.robotis.com/docs/en/dxl/x/xm540-w270/ and https://emanual.robotis.com/assets/images/dxl/x/xm540_w270_performance_graph.jpg | Stall 10.0 / 10.6 / 12.9 N·m at 11.1 / 12 / 14.8 V (4.2 / 4.4 / 5.5 A); no-load 28 / 30 / 37 rpm; 272.5:1; coreless; 165 g; backlash 15 arcmin; temperature limit 80 °C. **Graph (read off):** 28.8 rpm at 0.4 N·m → 2.2 rpm at 8.6 N·m (maximum measured), concave; efficiency peak about 46 % at 2.2 N·m, about 5 % at 8.6 N·m; current 0.25 → 4.05 A | Same as the MX-64AT (graph voltage, continuous torque, rotor inertia) |
| DAMIAO DM-J6248P-2EC | https://aifitlab.com/products/damiao-dm-j6248p-2ec-motor; https://actuatorlist.com/actuators/damiao-dm-j6248p-2ec (quotes DAMIAO manual V1.4, https://github.com/dmBots/DM-J6248P-2EC); repo `bom/parallel_ankle_rsu.py` | 24 V nominal (24–48 V); 30 N·m rated at 40 rpm; 97 N·m peak; 60 rpm no-load (115 rpm at 48 V); phase current 11.3 A rated, 38.7 A peak; supply current 7 A rated, 16 A peak at 24 V; phase R 0.17 Ω, L 85 µH; 48:1; 14 pole pairs; 628–660 g; motor over-temperature setting "recommended not to exceed 100 °C" | Only two points of the speed curve are published (no-load, rated). The curve is E: straight between them, then the resistive slope above rated (C from R and Kt: 0.28 rpm per N·m). Efficiency is C at the rated point only: 30 N·m × 40 rpm / (24 V × 7 A) = 75 %. Rotor inertia: 665 g·cm² (E, repo: the AK45-10's scaled by (76/53)⁴, ±50 %). Voltage scaling is linear (E, as the repo) |
| DAMIAO DM-J8006-2EC V1.1 (reference) | https://aifitlab.com/products/damiao-dm-j8006-2ec-v1-1-servo-motor; https://www.mdmbot.com/index.php?c=show&id=103 | 8 N·m rated at 120 rpm; 20 N·m peak; 9 A rated, 21 A peak; 0.4 Ω; 215 µH; 6:1; 559 g; no-load "190 RPM@24V 390RPM@24V" | The second figure is read as 48 V (E, the page has a typo). Rotor inertia is not published, and the J8006 is not in the RSU sizing, so it is shown in R8 only |
| Feetech STS3215 (hand power flexor class) | Feetech spec PDF A/0 (2020-04-10): https://www.feetechrc.com/Data/feetechrc/upload/file/20260622/6391772523943436695270694.pdf (the repo's source); 12 V variant for comparison: https://www.robotshop.com/products/feetech-12v-30kgcm-magnetic-encoding-servo-sts3215 | 6 V column: 16.5 kg·cm stall at 2 A, 42 rpm no-load at **130 mA no-load current**, 4 kg·cm rated at 500 mA, terminal R 2.5 Ω, Kt 8 kg·cm/A, 1/345, backlash ≤ 0.5°, operating −20…60 °C, test room 25 ± 5 °C | Efficiency is C at the rated point: 0.39 N·m × 3.33 rad/s / (6 V × 0.5 A) = 44 %. The protection temperature is 70 °C (E, the STS register default; the PDF gives only the operating range) |

Line and sheath (hands): the repo names no line ("generic 0.5–0.8 mm braided or coated line", `docs/overview/SCALE.md`), with PTFE tube sheaths of 1 mm ID × 2 mm OD. The UHMWPE fiber modulus (about 100–130 GPa) is from the DSM Dyneema SK75 brochure (https://pelicanrope.com/content/PDFs/DyneemaSK75_Tech_Sheet.pdf). A braided line is taken at 30–60 GPa (E).

## 3. Method (what changed against the ideal tables)

| Term | Ideal (4:20 PM PT tables) | Realistic (this pass) | Label |
|---|---|---|---|
| Peak torque available | stall rating | ROBOTIS: the graph's maximum measured torque at the rail; AK45-10 and DAMIAO: the published peak. RSU: × pose factor × linkage efficiency 0.92 | D / E |
| Speed available | no-load, straight line to stall | no-load at the bus voltage (6S 22.2 V, 11.5 V Dynamixel branch, 6 V hands), **and** the speed the curve gives at the torque the joint still carries at its peak speed (25 % of peak, E: human hip and knee carry about 20–30 % of their stance peak at peak swing speed; the ankle's push-off torque falls to that by toe-off) | D / C / E |
| Power available | stall × no-load / 4 | the maximum of torque × speed along the published curve | C |
| Transmission efficiency | 1.0 (output ratings used as if ideal); RSU kinematic only | Output ratings and curves are measured at the output, so they already include the gearbox at those points (not counted twice). The RSU linkage is 0.92 (E: two rod ends and the U-joint, plain spherical bearings, about 0.97–0.98 each). The efficiency at the operating point is reported (electrical → shaft): MX-64AT 24–50 %, XM540 22–46 %, AK45-10 62–67 %, J6248P 75 % at rated, STS3215 44 % at rated | D / C / E |
| Reflected inertia | not counted | J_rotor × N² at the joint (RSU pair: 2 × J N² / v² at the worst pose), × the peak joint acceleration of the sizing trajectory: each joint sweeps its range in frac × stride with a half-sine velocity (`sim/walk_speed_requirements.py` `human_w`), so α = π × w_peak / t_move (w_peak without the 1.25 headroom). Added straight onto the peak torque (conservative: the peaks need not coincide) | C (J: D for the AK45-10, E otherwise) |
| Thermal | RMS / rating, no derating | RMS (the sizing script's E model, plus the rotor term's RMS over the joint's motion duty) / (rating × k), with k = √((T_limit − 35 °C) / (T_limit − 25 °C) / 1.5): ratings taken at 25 °C, 35 °C design ambient inside the skin or the chest pack, and the silicone sleeve or full chest pack raising thermal resistance ×1.5. k = 0.76 (100 °C limit, CubeMars and DAMIAO), 0.74 (80 °C, Dynamixel) and 0.72 (70 °C, Feetech) | C from E |
| Hands | sheath efficiency 0.5–0.7 | capstan exp(−µθ) at µ 0.05–0.10 over 410° (neutral arm) to 515° (elbow +60°, wrist +45°), × palm channel exp(−0.2 × 30°), × MCP pin friction 1 − µ_pin · 2 r_pin / r_pulley (µ_pin 0.15), minus four 2 N extensor preloads; continuous × 0.72 derating; line stretch T L / (E A) on a 0.6 mm braid at 0.6 fill | C from E |

Pass and fail: the shortfall is the largest of the four factors (peak torque, no-load speed, power, speed under load). Above 1.00 is a fail. The thermal ratio is reported as its own pass or fail, as before.

## 4. Status changes (size × joint)

**Pass → fail (FLAGGED):**
- **Ankle pitch, 2 × J6248P RSU, every size, peak at 1.4 m/s:** S 0.99 → 1.37, HD-S 0.99 → 1.35, M 1.00 → 1.33, HD-M 1.00 → 1.33, L 0.99 → 1.30, HD 0.99 → 1.31 (E100).
- **Ankle pitch, every size, continuous at 1.4 m/s:** 0.53–0.61 → 1.14–1.31 (E100; depends on the E rotor inertia: without it, 0.76–0.88, still a pass).
- **Ankle pitch, every size, peak at 1.2 m/s:** 0.91–0.92 → 1.17–1.20 (E100).
- **Hand continuous power grip vs the knife need (42.8 N), every size:** 41–57 N → 19–34 N (E101).
- **Hip roll XM540-W270-T at 1.2 m/s, M and HD-M:** 0.98 → 1.24 and 1.00 → 1.28 (E102).

**Fail → pass:** none.

**Fail, still fail (ratio moves):** hip pitch MX-64AT ×3.83–5.05 → ×5.77, and above the curve at HD-S and up. Hip roll XM540 at 1.4 m/s ×1.09–1.28 → ×1.43–1.63. Knee AK45-10 ×2.70–3.07 → ×2.29–2.47 peak and ×2.35–3.35 → ×3.10–4.40 continuous. AK45-10 screening minimum: hip pitch ×1.35–2.00, hip roll ×1.26–1.89.

**Pass, still pass:** ankle roll (J6248P pair) ×0.11–0.15 peak, ×0.24–0.34 continuous. The hand short squeeze stays 78 N, pin-capped.

## 5. Revised 2030 knee requirement (E86), at the motor output, 1.4 m/s

| Size | Peak N·m (sizing + rotor = total) | Continuous rating needed, N·m at 25 °C (RMS under the sleeve) | Speed, rad/s, **under load** at 25 % torque | Power W | AK45-10 realistic shortfall | Was (ideal) |
|---|---|---|---|---|---|---|
| S | 11.8 + 0.9 = 12.7 | 7.8 (5.9) | 23.2 at 3.2 N·m | 69 | ×2.33 (speed under load) | ×2.70 (power) |
| HD-S | 12.9 + 0.8 = 13.8 | 8.6 (6.5) | 22.0 at 3.4 N·m | 71 | ×2.34 | ×2.80 |
| M | 13.4 + 0.8 = 14.2 | 9.0 (6.8) | 21.0 at 3.5 N·m | 71 | ×2.29 | ×2.78 |
| HD-M | 15.1 + 0.7 = 15.8 | 10.2 (7.8) | 20.1 at 4.0 N·m | 76 | ×2.41 | ×2.99 |
| L | 15.1 + 0.6 = 15.8 | 10.3 (7.8) | 19.3 at 3.9 N·m | 73 | ×2.31 | ×2.87 |
| HD | 16.2 + 0.6 = 16.8 | 11.0 (8.4) | 19.3 at 4.2 N·m | 78 | ×2.47 | ×3.07 |

All values are C. The rotor term uses the AK45-10's reflected 0.0157 kg·m² (D × 10²). A 2030 knee motor with less reflected inertia needs proportionally less of it. The continuous column is new: it was not in E86 before, and against the AK45-10's 2.5 N·m rating it is ×3.1–4.4 (derated). The speed has to be met under load, not at no-load. On the AK45-10 curve that is 9.4–10.0 rad/s at the 3.2–4.2 N·m swing torque, against the 19–23 rad/s needed.

### 5a. 2030 ankle pitch requirement (E100), recorded by pick 3 (Craig approved 5:49 PM PT)

The J6248P RSU stays. The gap is recorded beside the knee as the **2030 ankle pitch requirement** at the joint, 1.4 m/s (C, table R9): pitch speed 15.7 / 14.8 / 14.1 / 13.4 / 12.8 / 12.8 rad/s (S / HD-S / M / HD-M / L / HD) while carrying 8.5 / 9.0 / 9.4 / 10.1 / 10.3 / 10.6 N·m (25 % of peak), peak 34.1 / 36.1 / 37.6 / 40.5 / 41.2 / 42.5 N·m including the actuator's own rotor term, power 115–132 W, continuous rating 14.7–18.6 N·m. The peak and the rotor term scale with the actuator's reflected inertia (0.041–0.063 kg·m² at the joint with the J6248P, E).

## 6. Picks for Craig (numbered, [recommended]) — all five approved by Craig, 5:49 PM PT

1. **Speed rule for the sizing.** Should a joint's peak speed be met **under load** (at 25 % of its peak torque, the swing torque) instead of at no-load? This rule is what flips the ankle. (a) Yes, adopt it for sizing and for the daily parts scan **[recommended]**; (b) keep the no-load rule. **APPROVED (a), Craig 5:49 PM PT.**
2. **How the rotor inertia counts.** (a) Add the reflected-rotor torque straight onto the peak, as in these tables (conservative, since the two peaks may not coincide) **[recommended for screening]**; (b) combine them as a root-sum-square, which is less conservative. **APPROVED (a), Craig 5:49 PM PT.**
3. **The ankle pitch speed gap (E100).** With realistic numbers, the approved J6248P RSU is short at 1.4 m/s (×1.30–1.37) and at 1.2 m/s (×1.17–1.20). The crank cannot close it: it trades torque for speed, and the torque factor is already 0.84–0.94. (a) Keep the J6248P RSU for now and record the gap beside the knee as a **2030 ankle requirement**: pitch speed 12.8–15.7 rad/s at the joint while carrying 8.5–10.6 N·m (25 % of peak), and 34–43 N·m peak including the actuator's own rotor term. Lower reflected inertia lowers both **[recommended]**; (b) reopen the ankle actuator class now (a lower-ratio, faster class; the part pick would be for the fabricator). **APPROVED (a), Craig 5:49 PM PT.**
4. **Knife grip vs continuous grip (E101).** (a) Treat the knife grip as a **short-duty squeeze** (the 78 N squeeze holds at every size) with a duty limit in the hand firmware, and keep the continuous target at the new 19–34 N **[recommended]**; (b) require 42.8 N continuous. That needs a stronger power-flexor class or less sheath bend, and the chest volume is already over budget (HN8). **APPROVED (a), Craig 5:49 PM PT.**
5. **Tendon line stretch (E103).** (a) Add a **stretch limit to the hand spec**: 5 mm or less at the 131 N continuous line tension, which is line stiffness EA ≥ 15–18 kN over the 0.56–0.67 m run, with the line material left to the fabricator **[recommended]**; (b) keep the generic line and compensate in firmware, giving up 137–335° of spool travel to stretch and taking ×3–9 sheath hysteresis. **APPROVED (a), Craig 5:49 PM PT.**

**Jade's calls for Craig's review (made in this pass):** the 25 % torque at peak speed, the 35 °C ambient, the ×1.5 sleeve thermal resistance, the 0.92 RSU linkage efficiency, the 12 V reading of the ROBOTIS graphs, the arm-pose wrap angles for the hand, and keeping the ROBOTIS 20 %-of-stall continuous figure.

## 7. For the fabricator (not Craig's items)

- **Bench checks the numbers need, on one unit each:** the J6248P torque-speed curve at 22.2 V (above all, the speed at 5–15 N·m), and its rotor inertia (spin-down or the maker's figure). The MX-64AT and XM540 graph voltage and their continuous torque at 35 °C. The AK45-10 peak torque against its 5 A peak current. A sheath friction test of the chosen line in the PTFE tube at 410° and 515°. A line stretch test at 131 N.
- Screening specs for the daily parts scan follow from section 5 (knee) and table R9 (the 2030 ankle pitch requirement, pick 3, approved 5:49 PM PT). The line for pick 5 needs EA of at least 14.6–17.9 kN over the 0.56–0.68 m run (R6); the line material is for the fabricator.
- No supplier, price, stock or lead time is stated here.

## 8. Follow-up edits other docs need (not made here: those files are owned elsewhere)

**Update (branch `torque-picks-2026-12-11`, picks approved 5:49 PM PT):** the first three items were applied on that branch (deleted 2026-12-11; content on main through PR #14), where they record the picks: `docs/MASTER_SPEC.md` section 9 (new item 5), `docs/mechanical/PARALLEL_ANKLE_RSU.md` section 5 (note under the crank sizing) and `docs/mechanical/HAND_DESIGN.md` sections 1 and 5 plus a note under section 12 (its Table 2 is generated by `bom/hands.py` and is not edited by hand). The other items stay open for their owners.


- `docs/MASTER_SPEC.md` section 9: add the realistic ratios and the revised E86 numbers once Craig approves picks 1–3. Note the ankle pitch flip (E100).
- `docs/mechanical/PARALLEL_ANKLE_RSU.md` section 4 (crank sizing): the "meets 1.4 m/s at ×0.99–1.00" statement holds only at no-load. Add the speed-under-load ratio ×1.30–1.37, the rotor inertia at the joint of 0.041–0.063 kg·m², and the linkage efficiency.
- `docs/mechanical/HAND_DESIGN.md` sections 1, 5 and 12 Table 2: the continuous grip becomes 19–34 N net (from 41–57 N), the knife grip at continuous becomes a fail, and the line stretch and sheath hysteresis go into the bandwidth row (TBD there now).
- WALK_SPEED_1P2_1P4 (the running walk-speed job's report, not on main yet): the speed ceilings per size should use the realistic curves (R5, R1). The ankle now limits speed below 1.2 m/s at every size, and the hip roll below 1.2 m/s at M and HD-M.
- UPHILL_FIX (the running uphill job's report, not on main yet): the uphill tuning should cap ankle pitch torque at 36–51 N·m (pair, with linkage efficiency) and hip pitch at 2.75 N·m (MX-64AT graph maximum), not at the stall ratings.
- `docs/sim/STABILIZER_ENVELOPE.md` and `docs/sim/STABILIZER_IN_GAIT.md`: torque reserves that use the MX-64AT 5.72 N·m or the XM540 10.27 N·m stall should use 2.75 / 8.33 N·m.
- `docs/sim/GETUP_SKILLS.md` and `docs/sim/FALL_RECOVERY.md`: the knee continuous rating under the sleeve is 1.90 N·m (2.5 × 0.76), and hip pitch is 2.75 N·m. Rise modes held for seconds should check against these.
- `docs/sim/STAIR_TEST.md` and `docs/sim/L_STANDING_ANALYSIS.md`: same torque caps (ankle pitch pair 36–51 N·m with linkage, hips 2.75 / 8.33 N·m).
- `sim/mujoco/servos.py`: the MuJoCo actuator limits still use the stall ratings for the Dynamixels. A realistic-limit option (graph maximum, speed droop) needs Craig's OK, because it changes sim parameters.
- `docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md`: a one-line pointer to this report (its tables stay as the ideal history).

## 9. Tables (generated; do not edit between the markers)

<!-- BEGIN GENERATED (sim/torque_budget_realistic.py --write) -->

**R0. Summary at a literal 1.4 m/s: ideal shortfall (the 4:20 PM PT tables) -> realistic shortfall, per joint, actuator and size.** Shortfall = the largest of the factors (C): peak torque (sizing torque + reflected-rotor torque) / curve maximum torque; required / no-load speed at the bus voltage; required / curve maximum power; required speed / speed the curve gives at the torque carried at peak speed (25 % of peak, E). Above 1.00 the actuator cannot do it. Bold = the status changed.

| Joint / actuator | S | HD-S | M | HD-M | L | HD |
|---|---|---|---|---|---|---|
| Hip pitch: MX-64AT (drawn) | 3.83 -> 5.77 | 4.17 -> >9.99 (over) | 4.24 -> >9.99 (over) | 4.76 -> >9.99 (over) | 4.71 -> >9.99 (over) | 5.05 -> >9.99 (over) |
| Hip pitch: AK45-10 (screening minimum) | 1.36 -> 1.36 | 1.48 -> 1.52 | 1.53 -> 1.59 | 1.78 -> 1.83 | 1.81 -> 1.87 | 1.95 -> 2.00 |
| Hip roll: XM540-W270-T (drawn) | 1.22 -> 1.54 | 1.14 -> 1.49 | 1.09 -> 1.43 | 1.20 -> 1.50 | 1.20 -> 1.53 | 1.28 -> 1.63 |
| Hip roll: AK45-10 (screening minimum) | 1.24 -> 1.26 | 1.40 -> 1.42 | 1.48 -> 1.50 | 1.71 -> 1.73 | 1.76 -> 1.77 | 1.88 -> 1.89 |
| Knee: AK45-10 | 2.70 -> 2.33 | 2.81 -> 2.34 | 2.78 -> 2.29 | 2.99 -> 2.41 | 2.87 -> 2.31 | 3.07 -> 2.47 |
| Ankle pitch: 2 x J6248P RSU | **0.99 -> 1.37** | **0.99 -> 1.35** | **1.00 -> 1.33** | **1.00 -> 1.33** | **0.99 -> 1.30** | **0.99 -> 1.31** |
| Ankle roll: 2 x J6248P RSU | 0.10 -> 0.11 | 0.12 -> 0.13 | 0.12 -> 0.13 | 0.13 -> 0.14 | 0.13 -> 0.14 | 0.14 -> 0.15 |

**R1. Per size and joint at 1.4 m/s (drawn / approved actuators).** Required: sizing torque from sim/actuator_sizing_literal.py (C) + reflected-rotor torque J x alpha (C; J is D for the AK45-10, E for the others) = total; speed and power as the sizing script (C). Available: curve maximum torque (D / E), no-load speed at the bus (D / C), curve maximum power (C); RSU rows include the pose factors and the 0.92 linkage efficiency (E). Ratio = the realistic shortfall and the factor that sets it.

| Size | Joint | Actuator | Required N m (sizing + rotor = total) | Available N m | Speed rad/s req / no-load | Power W req / max | Ratio (sets it) | Peak status | Old ratio (ideal) | What changed |
|---|---|---|---|---|---|---|---|---|---|---|
| S | Hip pitch | MX-64AT (drawn) | 9.0 + 1.2 = 10.2 | 2.7 | 15.4 / 6.6 | 35 / 7 | x5.77 (speed under load) | **FAIL** | x3.83 | unchanged (fail) |
| S | Hip roll | XM540-W270-T (drawn) | 8.7 + 0.7 = 9.4 | 8.3 | 3.7 / 3.0 | 8 / 8 | x1.54 (speed under load) | **FAIL** | x1.22 | unchanged (fail) |
| S | Knee | AK45-10 | 11.8 + 0.9 = 12.8 | 7.0 | 23.2 / 14.5 | 69 / 33 | x2.33 (speed under load) | **FAIL** | x2.70 | unchanged (fail) |
| S | Ankle pitch | 2 x J6248P RSU | 13.1 + 21.0 = 34.1 | 36.3 | 15.7 / 15.8 | 115 / 185 | x1.37 (speed under load) | **FAIL** | x0.99 | **FLAG: pass -> fail** |
| S | Ankle roll | 2 x J6248P RSU | 3.5 + 0.0 = 3.5 | 31.5 | - | - | x0.11 (peak torque) | PASS | x0.10 | unchanged (pass) |
| HD-S | Hip pitch | MX-64AT (drawn) | 10.2 + 1.2 = 11.3 | 2.7 | 14.8 / 6.6 | 38 / 7 | x>9.99 (over) (speed under load) | **FAIL** | x4.17 | unchanged (fail) |
| HD-S | Hip roll | XM540-W270-T (drawn) | 9.8 + 0.6 = 10.4 | 8.3 | 3.5 / 3.0 | 8 / 8 | x1.49 (speed under load) | **FAIL** | x1.14 | unchanged (fail) |
| HD-S | Knee | AK45-10 | 13.0 + 0.8 = 13.8 | 7.0 | 22.0 / 14.5 | 71 / 33 | x2.34 (speed under load) | **FAIL** | x2.81 | unchanged (fail) |
| HD-S | Ankle pitch | 2 x J6248P RSU | 14.8 + 21.4 = 36.2 | 40.0 | 14.8 / 14.9 | 120 / 192 | x1.35 (speed under load) | **FAIL** | x0.99 | **FLAG: pass -> fail** |
| HD-S | Ankle roll | 2 x J6248P RSU | 4.3 + 0.0 = 4.3 | 33.9 | - | - | x0.13 (peak torque) | PASS | x0.12 | unchanged (pass) |
| M | Hip pitch | MX-64AT (drawn) | 10.7 + 1.1 = 11.8 | 2.7 | 14.3 / 6.6 | 38 / 7 | x>9.99 (over) (speed under load) | **FAIL** | x4.24 | unchanged (fail) |
| M | Hip roll | XM540-W270-T (drawn) | 10.4 + 0.5 = 10.9 | 8.3 | 3.3 / 3.0 | 8 / 8 | x1.43 (speed under load) | **FAIL** | x1.09 | unchanged (fail) |
| M | Knee | AK45-10 | 13.4 + 0.8 = 14.2 | 7.0 | 21.0 / 14.5 | 71 / 33 | x2.29 (speed under load) | **FAIL** | x2.78 | unchanged (fail) |
| M | Ankle pitch | 2 x J6248P RSU | 15.8 + 21.8 = 37.6 | 43.7 | 14.1 / 14.1 | 119 / 198 | x1.33 (speed under load) | **FAIL** | x1.00 | **FLAG: pass -> fail** |
| M | Ankle roll | 2 x J6248P RSU | 4.6 + 0.0 = 4.6 | 36.2 | - | - | x0.13 (peak torque) | PASS | x0.12 | unchanged (pass) |
| HD-M | Hip pitch | MX-64AT (drawn) | 12.4 + 1.0 = 13.5 | 2.7 | 13.8 / 6.6 | 43 / 7 | x>9.99 (over) (speed under load) | **FAIL** | x4.76 | unchanged (fail) |
| HD-M | Hip roll | XM540-W270-T (drawn) | 12.0 + 0.5 = 12.5 | 8.3 | 3.1 / 3.0 | 9 / 8 | x1.50 (peak torque) | **FAIL** | x1.20 | unchanged (fail) |
| HD-M | Knee | AK45-10 | 15.1 + 0.7 = 15.8 | 7.0 | 20.1 / 14.5 | 76 / 33 | x2.41 (speed under load) | **FAIL** | x2.99 | unchanged (fail) |
| HD-M | Ankle pitch | 2 x J6248P RSU | 18.4 + 22.2 = 40.5 | 47.4 | 13.4 / 13.4 | 129 / 204 | x1.33 (speed under load) | **FAIL** | x1.00 | **FLAG: pass -> fail** |
| HD-M | Ankle roll | 2 x J6248P RSU | 5.5 + 0.0 = 5.5 | 38.5 | - | - | x0.14 (peak torque) | PASS | x0.13 | unchanged (pass) |
| L | Hip pitch | MX-64AT (drawn) | 12.7 + 1.0 = 13.7 | 2.7 | 13.4 / 6.6 | 42 / 7 | x>9.99 (over) (speed under load) | **FAIL** | x4.71 | unchanged (fail) |
| L | Hip roll | XM540-W270-T (drawn) | 12.3 + 0.4 = 12.8 | 8.3 | 3.0 / 3.0 | 9 / 8 | x1.53 (peak torque) | **FAIL** | x1.20 | unchanged (fail) |
| L | Knee | AK45-10 | 15.1 + 0.6 = 15.8 | 7.0 | 19.3 / 14.5 | 73 / 33 | x2.31 (speed under load) | **FAIL** | x2.87 | unchanged (fail) |
| L | Ankle pitch | 2 x J6248P RSU | 19.0 + 22.2 = 41.2 | 50.8 | 12.8 / 12.8 | 124 / 210 | x1.30 (speed under load) | **FAIL** | x0.99 | **FLAG: pass -> fail** |
| L | Ankle roll | 2 x J6248P RSU | 5.7 + 0.0 = 5.7 | 40.5 | - | - | x0.14 (peak torque) | PASS | x0.13 | unchanged (pass) |
| HD | Hip pitch | MX-64AT (drawn) | 13.6 + 1.0 = 14.6 | 2.7 | 13.4 / 6.6 | 46 / 7 | x>9.99 (over) (speed under load) | **FAIL** | x5.05 | unchanged (fail) |
| HD | Hip roll | XM540-W270-T (drawn) | 13.2 + 0.4 = 13.6 | 8.3 | 3.0 / 3.0 | 10 / 8 | x1.63 (peak torque) | **FAIL** | x1.28 | unchanged (fail) |
| HD | Knee | AK45-10 | 16.2 + 0.6 = 16.8 | 7.0 | 19.3 / 14.5 | 78 / 33 | x2.47 (speed under load) | **FAIL** | x3.07 | unchanged (fail) |
| HD | Ankle pitch | 2 x J6248P RSU | 20.2 + 22.2 = 42.5 | 50.8 | 12.8 / 12.8 | 132 / 210 | x1.31 (speed under load) | **FAIL** | x0.99 | **FLAG: pass -> fail** |
| HD | Ankle roll | 2 x J6248P RSU | 6.2 + 0.0 = 6.2 | 40.5 | - | - | x0.15 (peak torque) | PASS | x0.14 | unchanged (pass) |

**R2. Continuous duty at 1.4 m/s (thermal).** RMS torque over the gait (C: the sizing script's RMS model, E, plus the RMS of the rotor torque over the joint's motion duty) against the continuous rating (D for the AK45-10, J6248P; E = 20 % of stall for the Dynamixels, servos.py) x the derating k (C from E: 35 C ambient, ratings at 25 C, sleeve x1.5 thermal resistance; winding / protection limit 100 C for CubeMars and DAMIAO, 80 C for Dynamixel). Old = the 4:20 PM PT RMS factor (no derating, no rotor). Efficiency = electrical in -> shaft at the RMS torque (D / C).

| Size | Joint | Actuator | RMS N m (load, total) | Continuous N m (rating x k = derated) | Thermal ratio | Status | Old RMS ratio | Efficiency at RMS | What changed |
|---|---|---|---|---|---|---|---|---|---|
| S | Hip pitch | MX-64AT (drawn) | 6.4, 6.4 | 1.14 x 0.74 = 0.85 | x7.57 | **FAIL** | x5.56 | 24 % | unchanged (fail) |
| S | Hip roll | XM540-W270-T (drawn) | 4.3, 4.3 | 2.05 x 0.74 = 1.52 | x2.86 | **FAIL** | x2.11 | 40 % | unchanged (fail) |
| S | Knee | AK45-10 | 5.9, 5.9 | 2.50 x 0.76 = 1.90 | x3.10 | **FAIL** | x2.35 | 62 % | unchanged (fail) |
| S | Ankle pitch | 2 x J6248P RSU | 6.5, 11.2 | 11.22 x 0.76 = 8.53 | x1.31 | **FAIL** | x0.53 | 75 % | **FLAG: pass -> fail** |
| S | Ankle roll | 2 x J6248P RSU | 1.8, 1.8 | 9.75 x 0.76 = 7.41 | x0.24 | PASS | x0.17 | 75 % | unchanged (pass) |
| HD-S | Hip pitch | MX-64AT (drawn) | 7.2, 7.2 | 1.14 x 0.74 = 0.85 | x8.54 | **FAIL** | x6.28 | 24 % | unchanged (fail) |
| HD-S | Hip roll | XM540-W270-T (drawn) | 4.9, 4.9 | 2.05 x 0.74 = 1.52 | x3.25 | **FAIL** | x2.40 | 38 % | unchanged (fail) |
| HD-S | Knee | AK45-10 | 6.5, 6.5 | 2.50 x 0.76 = 1.90 | x3.44 | **FAIL** | x2.61 | 62 % | unchanged (fail) |
| HD-S | Ankle pitch | 2 x J6248P RSU | 7.5, 11.8 | 12.37 x 0.76 = 9.40 | x1.26 | **FAIL** | x0.55 | 75 % | **FLAG: pass -> fail** |
| HD-S | Ankle roll | 2 x J6248P RSU | 2.2, 2.2 | 10.47 x 0.76 = 7.96 | x0.27 | PASS | x0.19 | 75 % | unchanged (pass) |
| M | Hip pitch | MX-64AT (drawn) | 7.6, 7.6 | 1.14 x 0.74 = 0.85 | x8.99 | **FAIL** | x6.62 | 24 % | unchanged (fail) |
| M | Hip roll | XM540-W270-T (drawn) | 5.3, 5.3 | 2.05 x 0.74 = 1.52 | x3.49 | **FAIL** | x2.57 | 38 % | unchanged (fail) |
| M | Knee | AK45-10 | 6.8, 6.8 | 2.50 x 0.76 = 1.90 | x3.60 | **FAIL** | x2.73 | 62 % | unchanged (fail) |
| M | Ankle pitch | 2 x J6248P RSU | 8.1, 12.3 | 13.52 x 0.76 = 10.28 | x1.20 | **FAIL** | x0.55 | 75 % | **FLAG: pass -> fail** |
| M | Ankle roll | 2 x J6248P RSU | 2.3, 2.3 | 11.19 x 0.76 = 8.51 | x0.28 | PASS | x0.19 | 75 % | unchanged (pass) |
| HD-M | Hip pitch | MX-64AT (drawn) | 8.8, 8.8 | 1.14 x 0.74 = 0.85 | x10.43 | **FAIL** | x7.68 | 24 % | unchanged (fail) |
| HD-M | Hip roll | XM540-W270-T (drawn) | 6.2, 6.2 | 2.05 x 0.74 = 1.52 | x4.07 | **FAIL** | x3.00 | 31 % | unchanged (fail) |
| HD-M | Knee | AK45-10 | 7.8, 7.8 | 2.50 x 0.76 = 1.90 | x4.09 | **FAIL** | x3.11 | 62 % | unchanged (fail) |
| HD-M | Ankle pitch | 2 x J6248P RSU | 9.4, 13.4 | 14.67 x 0.76 = 11.15 | x1.20 | **FAIL** | x0.59 | 75 % | **FLAG: pass -> fail** |
| HD-M | Ankle roll | 2 x J6248P RSU | 2.8, 2.8 | 11.91 x 0.76 = 9.05 | x0.31 | PASS | x0.22 | 75 % | unchanged (pass) |
| L | Hip pitch | MX-64AT (drawn) | 9.0, 9.0 | 1.14 x 0.74 = 0.85 | x10.63 | **FAIL** | x7.84 | 24 % | unchanged (fail) |
| L | Hip roll | XM540-W270-T (drawn) | 6.4, 6.4 | 2.05 x 0.74 = 1.52 | x4.21 | **FAIL** | x3.11 | 28 % | unchanged (fail) |
| L | Knee | AK45-10 | 7.8, 7.8 | 2.50 x 0.76 = 1.90 | x4.12 | **FAIL** | x3.13 | 62 % | unchanged (fail) |
| L | Ankle pitch | 2 x J6248P RSU | 9.8, 13.6 | 15.72 x 0.76 = 11.95 | x1.14 | **FAIL** | x0.57 | 75 % | **FLAG: pass -> fail** |
| L | Ankle roll | 2 x J6248P RSU | 2.9, 2.9 | 12.54 x 0.76 = 9.53 | x0.31 | PASS | x0.22 | 75 % | unchanged (pass) |
| HD | Hip pitch | MX-64AT (drawn) | 9.6, 9.6 | 1.14 x 0.74 = 0.85 | x11.41 | **FAIL** | x8.42 | 24 % | unchanged (fail) |
| HD | Hip roll | XM540-W270-T (drawn) | 6.8, 6.8 | 2.05 x 0.74 = 1.52 | x4.49 | **FAIL** | x3.32 | 22 % | unchanged (fail) |
| HD | Knee | AK45-10 | 8.4, 8.4 | 2.50 x 0.76 = 1.90 | x4.40 | **FAIL** | x3.35 | 62 % | unchanged (fail) |
| HD | Ankle pitch | 2 x J6248P RSU | 10.5, 14.1 | 15.72 x 0.76 = 11.95 | x1.18 | **FAIL** | x0.61 | 75 % | **FLAG: pass -> fail** |
| HD | Ankle roll | 2 x J6248P RSU | 3.2, 3.2 | 12.54 x 0.76 = 9.53 | x0.34 | PASS | x0.24 | 75 % | unchanged (pass) |

**R3. Reflected rotor inertia and the acceleration term at 1.4 m/s (C).** alpha = pi x w_peak / t_move from the sizing trajectory (w_peak without the 1.25 headroom). Rotor inertia: AK45-10 157.33 g cm^2 (D); MX-64AT and XM540-W270-T 1.0 g cm^2 (E, coreless, not published); J6248P 665 g cm^2 (E, repo: the AK45-10's scaled by the diameter ratio^4, +-50 %), reflected through the worst-pose speed ratio of the RSU (2 x J N^2 / v^2).

| Size | Hip pitch MX-64AT: J kg m^2 / alpha rad/s^2 / N m | Hip roll XM540: J / alpha / N m | Knee AK45-10: J / alpha / N m | Ankle pitch 2 x J6248P: J / alpha / N m |
|---|---|---|---|---|
| S | 0.0040 / 311 / 1.2 | 0.0074 / 89 / 0.7 | 0.0016 / 581 / 0.9 | 0.0413 / 509 / 21.0 |
| HD-S | 0.0040 / 291 / 1.2 | 0.0074 / 79 / 0.6 | 0.0016 / 526 / 0.8 | 0.0465 / 459 / 21.4 |
| M | 0.0040 / 273 / 1.1 | 0.0074 / 72 / 0.5 | 0.0016 / 481 / 0.8 | 0.0519 / 419 / 21.8 |
| HD-M | 0.0040 / 258 / 1.0 | 0.0074 / 65 / 0.5 | 0.0016 / 442 / 0.7 | 0.0576 / 384 / 22.2 |
| L | 0.0040 / 244 / 1.0 | 0.0074 / 59 / 0.4 | 0.0016 / 409 / 0.6 | 0.0627 / 354 / 22.2 |
| HD | 0.0040 / 244 / 1.0 | 0.0074 / 59 / 0.4 | 0.0016 / 409 / 0.6 | 0.0627 / 354 / 22.2 |

**R4. Ankle pitch sensitivity (2 x J6248P RSU, 1.4 m/s): realistic shortfall with one assumption changed at a time (C).**

| Size | Base | Rotor term off | Rotor J x 0.5 | Speed-under-load check at 0 % of peak (no-load) | Linkage efficiency 1.00 | All four optimistic |
|---|---|---|---|---|---|---|
| S | x1.37 (speed under load) | x1.11 (speed under load) | x1.23 (speed under load) | x0.99 (no-load speed) | x1.33 (speed under load) | x0.99 (no-load speed) |
| HD-S | x1.35 (speed under load) | x1.12 (speed under load) | x1.22 (speed under load) | x0.99 (no-load speed) | x1.31 (speed under load) | x0.99 (no-load speed) |
| M | x1.33 (speed under load) | x1.12 (speed under load) | x1.21 (speed under load) | x1.00 (no-load speed) | x1.30 (speed under load) | x1.00 (no-load speed) |
| HD-M | x1.33 (speed under load) | x1.13 (speed under load) | x1.22 (speed under load) | x1.00 (no-load speed) | x1.30 (speed under load) | x1.00 (no-load speed) |
| L | x1.30 (speed under load) | x1.12 (speed under load) | x1.20 (speed under load) | x0.99 (no-load speed) | x1.27 (speed under load) | x0.99 (no-load speed) |
| HD | x1.31 (speed under load) | x1.13 (speed under load) | x1.21 (speed under load) | x0.99 (no-load speed) | x1.28 (speed under load) | x0.99 (no-load speed) |

**R5. Literal 1.2 m/s: ideal -> realistic shortfall (C).** Same method.

| Joint / actuator | S | HD-S | M | HD-M | L | HD |
|---|---|---|---|---|---|---|
| Hip pitch: MX-64AT (drawn) | 3.25 -> 4.72 | 3.54 -> 5.20 | 3.61 -> 5.37 | 4.06 -> >9.99 (over) | 4.02 -> >9.99 (over) | 4.32 -> >9.99 (over) |
| Hip pitch: AK45-10 (screening minimum) | 1.15 -> 1.24 | 1.26 -> 1.31 | 1.31 -> 1.37 | 1.52 -> 1.58 | 1.54 -> 1.60 | 1.66 -> 1.72 |
| Hip roll: XM540-W270-T (drawn) | 1.10 -> 1.34 | 1.04 -> 1.29 | **0.98 -> 1.24** | **1.00 -> 1.28** | 1.02 -> 1.31 | 1.09 -> 1.39 |
| Hip roll: AK45-10 (screening minimum) | 1.06 -> 1.08 | 1.19 -> 1.21 | 1.26 -> 1.28 | 1.46 -> 1.47 | 1.50 -> 1.51 | 1.60 -> 1.61 |
| Knee: AK45-10 | 1.91 -> 1.89 | 1.98 -> 1.86 | 1.94 -> 1.80 | 2.08 -> 1.82 | 1.98 -> 1.74 | 2.11 -> 1.80 |
| Ankle pitch: 2 x J6248P RSU | **0.91 -> 1.20** | **0.91 -> 1.19** | **0.92 -> 1.18** | **0.92 -> 1.18** | **0.92 -> 1.17** | **0.92 -> 1.18** |
| Ankle roll: 2 x J6248P RSU | 0.10 -> 0.11 | 0.12 -> 0.13 | 0.12 -> 0.13 | 0.13 -> 0.14 | 0.13 -> 0.14 | 0.14 -> 0.15 |

**R6. Hands: net power grip per hand with the tendon losses (STS3215-class power flexor, 3 mm spool, 4.0 s mm MCP pulley).** Line efficiency (C from E) = sheath capstan exp(-mu theta) (mu 0.05-0.10; 410 deg neutral arm, 515 deg worst pose) x palm channel (mu 0.20 over 30 deg) x MCP pin friction (mu 0.15, pin r 1.21 mm on the 4.0 s mm pulley); minus the four extensor preloads (2 N each, E). Continuous also x the chest-pack derating k = 0.72 (C from E: 70 C protection, 35 C ambient, x1.5). Old = HAND_DESIGN (sheath 0.5-0.7 only, no derating). Knife need 42.8 N (HAND_DESIGN Table 1).

| Size | Line efficiency (worst, best) | Old continuous N | New continuous N | Knife grip at continuous (before pick 4) | Short squeeze N (pin cap 78 N); knife as a short squeeze (pick 4) | Line stretch at 131 N, mm (E 60 / 30 GPa) | Spool turn taken by stretch, deg | Sheath hysteresis (back-driven / driven force) | Line EA needed for the 5 mm stretch limit, kN (pick 5) |
|---|---|---|---|---|---|---|---|---|---|
| S | 0.33, 0.57 | 41-57 | 19-33 | **FAIL**, **FLAG: pass -> fail** (was pass, marginal at the worst line) | 78-78; knife PASS | 7.2-14.4 | 137-275 | x3.0-9.0 | 14.6 |
| HD-S | 0.34, 0.58 | 41-57 | 19-33 | **FAIL**, **FLAG: pass -> fail** (was pass, marginal at the worst line) | 78-78; knife PASS | 7.6-15.2 | 145-290 | x3.0-8.9 | 15.4 |
| M | 0.34, 0.58 | 41-57 | 19-33 | **FAIL**, **FLAG: pass -> fail** (was pass, marginal at the worst line) | 78-78; knife PASS | 8.0-16.0 | 152-305 | x3.0-8.8 | 16.3 |
| HD-M | 0.34, 0.58 | 41-57 | 19-34 | **FAIL**, **FLAG: pass -> fail** (was pass, marginal at the worst line) | 78-78; knife PASS | 8.4-16.8 | 160-320 | x2.9-8.7 | 17.1 |
| L | 0.34, 0.59 | 41-57 | 19-34 | **FAIL**, **FLAG: pass -> fail** (was pass, marginal at the worst line) | 78-78; knife PASS | 8.8-17.5 | 168-335 | x2.9-8.6 | 17.9 |
| HD | 0.34, 0.59 | 41-57 | 19-34 | **FAIL**, **FLAG: pass -> fail** (was pass, marginal at the worst line) | 78-78; knife PASS | 8.8-17.5 | 168-335 | x2.9-8.6 | 17.9 |

**R7. Revised 2030 knee requirement at the motor output, 1.4 m/s (E86; C).** Peak = sizing torque + the rotor term at the AK45-10's reflected inertia (0.0157 kg m^2: a 2030 knee motor with less reflected inertia needs less); continuous = the rating needed at 25 C for the RMS torque under the sleeve at 35 C (RMS / k, k = 0.76); speed = peak joint speed with the 1.25 headroom, to be met **under load** at 25 % of the peak torque, not at no-load; power = the sizing script's power capability.

| Size | Peak N m (load + rotor = total) | Continuous rating N m (RMS) | Speed rad/s at 25 % torque | Power W | AK45-10 realistic shortfall (sets it) | Was (ideal) |
|---|---|---|---|---|---|---|
| S | 11.8 + 0.9 = 12.8 | 7.8 (5.9) | 23.2 at 3.2 N m | 69 | x2.33 (speed under load) | x2.70 |
| HD-S | 13.0 + 0.8 = 13.8 | 8.6 (6.5) | 22.0 at 3.5 N m | 71 | x2.34 (speed under load) | x2.81 |
| M | 13.4 + 0.8 = 14.2 | 9.0 (6.8) | 21.0 at 3.5 N m | 71 | x2.29 (speed under load) | x2.78 |
| HD-M | 15.1 + 0.7 = 15.8 | 10.2 (7.8) | 20.1 at 4.0 N m | 76 | x2.41 (speed under load) | x2.99 |
| L | 15.1 + 0.6 = 15.8 | 10.3 (7.8) | 19.3 at 3.9 N m | 73 | x2.31 (speed under load) | x2.87 |
| HD | 16.2 + 0.6 = 16.8 | 11.0 (8.4) | 19.3 at 4.2 N m | 78 | x2.47 (speed under load) | x3.07 |

**R8. The actuators' realistic figures used above (at the bus voltage; label per row).**

| Actuator | Bus V | Max torque N m (ideal -> realistic) | No-load rad/s | Max power W (ideal stall x no-load / 4 -> curve) | Speed at rated / max torque rad/s | Continuous N m (k) | Efficiency at the rated / RMS point |
|---|---|---|---|---|---|---|---|
| ROBOTIS MX-64AT | 11.5 | 5.72 -> 2.75 | 6.64 | 9 -> 7 | 5.00 / 2.34 | 1.14 (k 0.74) | 45 % |
| ROBOTIS XM540-W270-T | 11.5 | 10.27 -> 8.33 | 2.99 | 8 -> 8 | 2.47 / 0.11 | 2.05 (k 0.74) | 45 % |
| CubeMars AK45-10 V3.0 KV75 | 22.2 | 7.00 -> 7.00 | 14.53 | 25 -> 33 | 11.39 / 1.96 | 2.50 (k 0.76) | 67 % |
| DAMIAO DM-J6248P-2EC | 22.2 | 97.00 -> 97.00 | 5.81 | 141 -> 181 | 3.72 / 1.77 | 30.00 (k 0.76) | 75 % |
| DAMIAO DM-J8006-2EC V1.1 | 22.2 | 20.00 -> 20.00 | 18.40 | 92 -> 102 | 11.07 / 3.32 | 8.00 (k 0.76) | - |
| Feetech STS3215 (6 V) | 6.0 | 1.62 -> 1.62 | 4.40 | 2 -> 2 | 3.33 / 0.00 | 0.39 (k 0.72) | 44 % |

**R9. 2030 ankle pitch requirement at the joint, 1.4 m/s (E100; C; pick 3, Craig approved 2026-12-11 5:49 PM PT: keep the J6248P RSU and record the gap).** Peak = the sizing torque + the reflected-rotor torque at the joint (E rotor inertia of the J6248P: a 2030 ankle actuator with less reflected inertia needs less); speed = the required joint speed (peak joint speed x 1.25), to be met **under load** while carrying 25 % of that peak; power = the sizing script's power capability; continuous = the rating needed at 25 C for the ankle RMS under the sleeve at 35 C (RMS / k, k = 0.76). J6248P pair realistic shortfall from R1, for comparison.

| Size | Peak N m (sizing + rotor = total) | Speed rad/s at 25 % of peak | Power W | Continuous rating N m (RMS) | Joint rotor inertia kg m^2 | J6248P pair realistic shortfall (was ideal) |
|---|---|---|---|---|---|---|
| S | 13.1 + 21.0 = 34.1 | 15.7 at 8.5 N m | 115 | 14.7 (11.2) | 0.041 | x1.37 (x0.99) |
| HD-S | 14.8 + 21.4 = 36.2 | 14.8 at 9.0 N m | 120 | 15.6 (11.8) | 0.046 | x1.35 (x0.99) |
| M | 15.8 + 21.8 = 37.6 | 14.1 at 9.4 N m | 119 | 16.2 (12.3) | 0.052 | x1.33 (x1.00) |
| HD-M | 18.4 + 22.2 = 40.5 | 13.4 at 10.1 N m | 129 | 17.6 (13.4) | 0.058 | x1.33 (x1.00) |
| L | 19.0 + 22.2 = 41.2 | 12.8 at 10.3 N m | 124 | 17.9 (13.6) | 0.063 | x1.30 (x0.99) |
| HD | 20.2 + 22.2 = 42.5 | 12.8 at 10.6 N m | 132 | 18.6 (14.1) | 0.063 | x1.31 (x0.99) |

<!-- END GENERATED -->

## 10. Reproduce

```
python3 sim/torque_budget_realistic.py           # print the tables
python3 sim/torque_budget_realistic.py --write   # rewrite section 9
python3 sim/torque_budget_realistic.py --check   # fails if section 9 is stale (run by the torque-budget test in test/sim)
```
