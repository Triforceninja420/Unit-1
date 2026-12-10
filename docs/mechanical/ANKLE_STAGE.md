# ANKLE_STAGE.md — 2.5:1 spur stage on the STS3250 ankle (CONCEPT; CRAIG'S PICK A1, 2026-12-10 6:31 AM PT: ON THE PITCH SERVO AT ALL SIX SIZES; formerly failed his condition, option only)

**Status, updated 2026-12-10, about 7:30 AM PT: Craig's call A1 at 6:31 AM PT puts this stage on the ankle PITCH servo at all six sizes; roll stays direct** (`docs/mechanical/ANKLE_REDESIGN_STUDY.md` option B; it reverses his 5:06 AM PT call that kept S, HD-S and M stock). One stage per ankle, **2 per robot** (this document's per-robot figures assume 4, one per servo: halve them, 374 g and $133.39 of sourced stock parts per robot). A2: HD's 1.17× heel-rise margin is accepted and the real stage efficiency is bench-tested first (`docs/BENCH_PROCEDURES.md` B44). The stage is in the mass model and the BOM (stock gears as the price reference; production parts for the fabricator, section 9) and is reserved as a keep-out in `cad/ankle_joint.scad` (`stage_mode="pitch"`), **not yet drawn into the joint** (`docs/mechanical/ANKLE_JOINT.md` section 14). The status paragraph below is the record of the earlier state.

**Status, updated 2026-12-10 12:30 AM PT: the stage FAILED CRAIG'S CONDITION and is an OPTION ONLY. The stock Feetech STS3250 stays at every size.** Source: the parent's relay at 11:46 PM PT, logged in the sim step 3 entry of `docs/DECISIONS.md` ("The 2.5 : 1 stage is out of scope ... it failed Craig's condition"), restated by the parent at 12:28 AM PT. Step 3 verdict: no falls with the stock servo at any size; the stage's speed check itself passed (3.14 rad/s against ≤ 1.22 rad/s peak demand); the record says only that the stage failed Craig's condition, without naming which part. Nothing below is built or ordered; the BOM rows are OPTION rows, not in totals. The design is kept as a record in case the ankle is revisited. The text below is the design as written before that result.

Written 2026-12-09, about 11:40 PM PT, against main at 4e8f991 (sim step 2) plus the work after it. Craig approved at 11:21 PM PT the **STS3250 + 2.5:1 stage** for the ankle at HD-M, L and HD, **pending the sim**: the sim speed check (180 °/s at the output) and, per the sim job's note of 11:23 PM PT, **sim step 3**, which decides whether the stage is needed at all (step 2 now shows the stock STS3250 under its rating in quiet standing at L and HD). This document designs the stage so it is ready if step 3 says yes. **No BOM total, mass budget, CAD master table or test changes**: the BOM rows (section 6) are OPTION rows marked "pending sim step 3", the STS3250 stays, and nothing is built or ordered. All masses, inertias, efficiencies and stresses are **estimates** (labeled) from vendor figures and the formulas in `bom/ankle_stage.py`; nothing was measured. Sources are in section 5.

## 1. Requirement (as written before sim step 3; the stage later failed Craig's condition)

**Why a stage was asked for** (`docs/overview/SIZE_LADDER_PROPOSAL.md` section 6 and 10.3): the ankle is the weakest joint at the heavy sizes. Numbers below: old = the earlier Basic-tier standing check (before the balance controller); step 2 = `sim/mujoco/results/standing_check.md` at 4e8f991 (balance controller `sim/mujoco/balance.py`, 30 s, realistic sensing, seeds 0–2, active toes). STS3250 rating: continuous (rated) 1.569 N·m, stall 4.903 N·m.

| Need | HD-M | L | HD | Source |
| :--- | :--- | :--- | :--- | :--- |
| Static one-leg stance, CoM 10 mm off the ankle axis | 1.52 N·m (0.97 × rated) | 1.48 N·m (0.94 ×) | 1.60 N·m (1.02 ×) | `docs/overview/SIZE_LADDER_PROPOSAL.md` section 6 (static, not sim) |
| Two legs, CoM at the toe edge (stall demand) | 3.71 N·m | 3.82 N·m | 4.13 N·m | same |
| **Old** Basic-tier standing, ankle RMS ÷ rated (non-fallen rows) | 1.01–1.49 | 0.68–1.31 | 0.73–1.55 (one row fell at 2.59) | sim copy, before step 2; peaks reached 100 % of stall |
| **Step 2** quiet standing, realistic sensing, RMS ÷ rated | **not run** (HD-M is not in `VARIANTS`); between M 0.57–0.68 and L 0.87–0.89 (ESTIMATE, interpolated, 0.75–0.89) | **0.87–0.89** (RMS 1.36–1.40 N·m) | **0.88–0.89** (RMS 1.38–1.40 N·m) | `sim/mujoco/results/standing_check.md`, L mid 14.14 kg / high 15.13 kg, HD mid 15.28 kg / high 16.37 kg |
| Step 2, ideal sensing (seed "-") | — | 0.98 | 0.96–0.97 | same |
| Step 2 ankle-pitch peak | — | 31–32 % of stall (1.50–1.56 N·m) | 30–34 % (1.48–1.68 N·m) | same |

**What changes and what does not.** Step 2 removed the old failure: with the controller the stock STS3250 stands at L and HD with RMS 0.87–0.89 × its continuous rating and peaks of about 1.5–1.7 N·m (31–34 % of stall). It still has only **1.12 ×** margin on RMS (1 ÷ 0.89) and no margin at all in the static one-leg case at HD (1.02 ×). Step 2 is **quiet two-leg standing**; it does not include one-leg stance, walking, a step down, large pushes or the toe offload. Step 3 is where those are quantified.

**Working targets (Jade's proposal from the earlier turn, not yet approved by Craig as targets).** Continuous ≥ 1.5 × the largest non-fallen RMS and stall ≥ 1.5 × the toe-edge torque. What that gives with each set of numbers, and the ratio each needs with the stage efficiency η = 0.95 (ESTIMATE):

| Basis | Continuous needed | Stall needed | Ratio needed (continuous / stall) |
| :--- | :--- | :--- | :--- |
| Old (basic tier, 1.55 × 1.569 N·m = 2.43 N·m RMS; HD toe edge 4.13 N·m) | 3.65 N·m | 6.2 N·m | **2.45 : 1** / 1.33 : 1 |
| Step 2 (RMS 1.40 N·m at L high / HD high) | 2.10 N·m | 6.2 N·m | 1.41 : 1 / 1.33 : 1 |
| Static one-leg at HD (1.60 N·m) | 2.40 N·m | — | 1.61 : 1 |

**Reading:** the 2.5:1 choice is sized to the old numbers. If sim step 3 comes back like step 2, **about 1.6 : 1 to 2 : 1 is enough** and costs less speed (2 : 1 gives 225 °/s, 25 : 50 teeth, centre distance 37.5 mm; 1.6 : 1 is not a stock ratio at module 1 with the same pinion). Ratio sensitivity (η = 0.95, `bom/ankle_stage.py`):

| Ratio | Output continuous | Output stall | No-load speed at 12 V | Teeth (module 1) |
| :--- | :--- | :--- | :--- | :--- |
| 1 : 1 (stock STS3250) | 1.57 N·m | 4.90 N·m | 450 °/s | — |
| 2.0 : 1 | 2.98 N·m | 9.32 N·m | 225 °/s | 25 : 50 |
| **2.5 : 1 (was approved pending the sim; failed, option only)** | **3.73 N·m** | **11.65 N·m** | **180 °/s** | **20 : 50** |

**Decision rule for sim step 3 (proposal):** build the stage at a size if, for that size, **any** step-3 case (one-leg, walking, push recovery, toes on) has ankle RMS above **0.67 × the STS3250 continuous rating (1.05 N·m)**, or a peak above **67 % of stall (3.3 N·m)** held for more than about 2 s; otherwise keep the stock STS3250 and leave the BOM as it is. The old rows and step 2 L / HD (RMS 1.36–1.40 N·m) are both above the RMS line, so on the numbers in hand the stage is justified at L and HD by the 1.5 × rule and the question for step 3 is whether Craig keeps that rule.

## 2. Exact numbers for the sim job

Ratio N = z_out ÷ z_in = 50 ÷ 20 = **2.5**; efficiency η = **0.95** (ESTIMATE, spur pair plus three ball bearings; bench A1 measures it; use 0.92–0.97 for sensitivity). Servo figures are the Feetech 12 V values the sim already uses (`sim/mujoco/servos.py` `STS3250`, "used at the published 12 V figure although the rail is 11.5 V").

| Quantity at the joint (output shaft) | Value | Derivation |
| :--- | :--- | :--- |
| Ratio N | 2.5 | 50 ÷ 20 teeth |
| Output stall torque | **11.65 N·m** (ideal 12.26) | 4.903 × N × η |
| Output continuous (rated) torque | **3.73 N·m** (ideal 3.92) | 1.569 × N × η |
| No-load output speed | **180 °/s = 3.142 rad/s** (30 rpm) | 75 rpm × 6 ÷ N; torque-speed line from the servo, linear: τ(ω) = 11.65 × (1 − ω ÷ 3.142) N·m |
| Position-loop stiffness at the joint | **η·N² = 5.94 ×** the servo's | τ_j = η N τ_s and θ_s = N θ_j. **The same register P gain gives 5.94 × the joint stiffness**: divide `kp` (and the joint damping `kv`) by 5.94 to keep the step-2 gain set, or retune |
| Stage inertia added at the joint | **3.6 × 10⁻⁵ kg·m²** | output gear 2.77 × 10⁻⁵ (78.6 g lightened gear, ESTIMATE) + N² × pinion 1.38 × 10⁻⁶ (23.9 g) |
| Servo armature | **N² = 6.25 ×** its servo-side value | the sim's `armature` is 0 today (TBD, rotor inertia not published; `sim/mujoco/build_model.py`). With the stage set `armature_joint` = 6.25 × (servo-side armature) + 3.6 × 10⁻⁵ |
| Backlash (lost motion at the joint, peak to peak) | **0.38–0.61°** (nominal 0.5°) | gear 0.08–0.18 mm at the 25 mm pitch radius = 0.18–0.41° (KHK catalogue) + servo ≤ 0.5° ÷ N = 0.20° (Feetech) |
| Stage mass per ankle servo | **187 g** (ESTIMATE; 4 per robot = 746 g) | gear 78.6 + pinion 23.9 + plates and two tie posts 49.0 + shaft 12 + three 688ZZ 15 + fasteners 8 |
| Where the mass sits | at the ankle, beside the servo (shin side of the ankle joint) | **flag:** the gait-gap swing model keeps the shank at 0.319 kg per leg (`docs/mechanical/GAIT_GAP_PROPOSAL.md`); two stages add 0.37 kg per leg, more than doubling the distal mass. Knee swing load and shank inertia need re-running with the stage |
| Servo current and battery-side bound | unchanged for a 4S pack (the servo is the same: 4.2 A stall, 117.2 A bound); the amp figures will change if the pack moves to 6S for the AK45-10 knees (Craig, 11:37 PM PT; study pending), but the stage does not change the servo's 12 V draw | the servo is the same: 4.2 A stall, 117.2 A bound |
| Joint range | the servo turns 360° so the joint can turn 144°; usable ankle range is set by structure (not drawn) | |

Joint-referred margins with the stage against the step-2 and static numbers: step-2 RMS 1.40 N·m ÷ 3.73 = **0.38 ×** continuous (stock 0.89); static one-leg at HD 1.60 ÷ 3.73 = 0.43 ×; toe-edge 4.13 ÷ 11.65 = 0.35 × stall. Speed check (needed by Craig's condition): step 2 caps ankle pitch at about 1 rad/s by its gain set (`sim/mujoco/README.md` standing gain set), well inside 3.142 rad/s; the speed need for walking is **TBD** (step 3).

## 3. Mechanism type (Jade's call, for Craig's review)

**Call: a single-stage spur gear pair** (pinion 20 T on the servo, output gear 50 T, module 1, 10 mm face, steel), in a two-plate cage with ball bearings on both gear shafts.

| Option | Backlash and stiffness | Torque path | Size and mass | Why not / why |
| :--- | :--- | :--- | :--- | :--- |
| **Spur gear pair (chosen)** | 0.18–0.41° gear + 0.20° servo; stiff (steel teeth); adjustable by an eccentric bearing cup (±0.5 mm) | 490 N tangential at servo stall on the 10 mm pinion radius | 35 mm centre distance; 187 g per stage | stock catalogue parts exist; ratio is exact and constant over the ankle range; the servo's 25T horn takes the pinion on an adapter |
| Toothed belt (HTD 3M / 5M) | no backlash with preload; softer (belt stretch), lower balance bandwidth | a 5M 16 T pulley sees about 385 N of belt tension difference at stall; the belt's rated tension is not sourced (TBD) | wider pulleys; preload loads the servo output bearing | preload on the servo bearing, stretch and creep under a sustained hold, rating unsourced; the fallback if the bench shows the gears' backlash is too large |
| Linkage (crank-slider or four-bar) | no backlash if pinned well | ratio changes with angle | compact for small angles | a constant 2.5 : 1 over ±25–30° cannot be had; the sim would need a variable ratio; rejected |
| Tendon capstan (drum ratio 2.5) | zero backlash | cable tension 613 N at an 8 mm drum | light | steel or synthetic cable holding a sustained ankle load creeps and fatigues; the repo already uses small Bowden tendons only for the toes; rejected for the main ankle |

## 4. Design

Concept CAD: `cad/ankle_stage.scad` (renders with `openscad --hardwarnings`; parts "assembly", "gear", "pinion", "plates", "envelope"). Tooth form is a trapezoid envelope, not involute. Coordinates: the servo output axis is Z through the origin; the output gear is at x = −35 mm, over the servo body; the shaft is 9.0 mm from one end of the 45.22 mm body (read from the Feetech wiki drawing, ± 0.5 mm; to confirm on a sample).

| Item | Detail |
| :--- | :--- |
| Pinion | KHK SS1-20 (module 1, 20 T, S45C, face 10 mm), trimmed to a plain gear and bored 6 mm; a 12 mm adapter carries it from the servo's 25T horn (the Feetech aluminium disc horn that ships with the servo) to the gear plane; an 8 mm stub runs in the outer plate's 688ZZ |
| Output gear | 50 T module 1, lightened: rim 20–24.5 mm, 3 mm web with five 9 mm holes, 16 mm hub, 8 mm bore (stock reference KHK SS1-50, 220 g, bored and turned down). Production gear: **hardened (≥ 50 HRC), custom, TBD** (section 5) |
| Output shaft | 8 mm steel, in two 688ZZ (8 × 16 × 5 mm), one in each plate; the shaft end at z = 35 mm carries the joint (interface TBD: the ankle is not drawn) |
| Plates | two 6061 plates, 5 mm thick, joined by two M3 tie rods on 6 mm posts at (−14, ±23); the inner plate stands 4 mm off the servo face on the four M2 ear holes (positions read from the drawing, TBD on a sample) |
| Backlash set | eccentric 688 cups (±0.5 mm centre distance) on the gear shaft; spring preload or a split gear are the alternatives (TBD) |
| Stack and envelope | stage adds **25 mm** beyond the servo front face (plates to z = 25, shaft to 35). Bounding box of servo + stage: **73 × 55 × 66.6 mm** (x −61…+12, y ±27.5, z −31.6…35) against the servo's 45.22 × 24.72 × 35 mm |

**The stage does not fit inside the servo-pocket envelope (45.22 × 24.72 × 35 mm), and cannot:** the output gear alone is 52 mm across. The ankle is **not drawn** (`cad/forefoot.scad`: "NOT DRAWN: the ankle / heel interface"), so no fit can be verified. The ankle CAD must provide the 73 × 55 mm footprint (in the plane normal to the servo axis) and the 25 mm added depth along it; on the pitch axis that is lateral, so the pitch servo grows by 25 mm sideways, and the roll servo's layout depends on how the two servos are arranged (undrawn). For scale: the forefoot block is 48 mm wide (`docs/overview/SCALE.md`). Open item for the ankle CAD (section 9).

**Load checks (ESTIMATES; handbook elastic constants, `bom/ankle_stage.py`):**

| Check | At servo stall (4.903 N·m) | At continuous (1.569 N·m) | Limit |
| :--- | :--- | :--- | :--- |
| Pinion tangential force (10 mm radius) | 490 N (resultant 522 N at 20°) | 157 N | — |
| Pinion bending: KHK catalogue 5.75 N·m | 0.85 × of the rating (rating ÷ stall = **1.17**) | well under | passes with 17 % margin at stall; the servo's torque limit register can cap it |
| Gear bending: KHK catalogue 19.5 N·m | 0.60 × (11.65 N·m output ÷ 19.5) | — | passes |
| Hertz contact pressure at the pitch point | **877 MPa** | **496 MPa** | unhardened S45C (≤ 194 HB): a handbook grade-1 allowable of 2.41 × HB + 237 ≈ 695 MPa at 190 HB (ESTIMATE, not a KHK figure) is exceeded at stall and approached at continuous: a stall event is a short-life load |
| KHK "surface durability" 0.33 N·m (pinion) | — | the continuous torque is **4.8 ×** the catalogue figure | **FLAG:** the catalogue figure is a rated-life value for the standard 100 rpm class; the ankle holds at near-zero speed, but stock unhardened gears are a prototype choice only. Production pinion and gear: hardened |
| 688ZZ ball bearings: Cr 1,600 N, C0r 710 N (VXB page) | gear-shaft bearings about 261 N each; pinion outer bearing about 334 N | — | 2.1–2.7 × margin on C0r |
| Servo output bearing | about 188 N radial from the pinion (36 % of 522 N) | — | Feetech publishes **no radial-load limit**: TBD, bench A5 |

## 5. Sourced parts and prices (fetched 2026-12-09)

| Part | Source and figures | Price |
| :--- | :--- | :--- |
| Feetech STS3250 (existing) | [BABSCO](https://shop.babsco.com/products/feetech-sts3250-50kg-heavy-duty-double-shaft-smart-servo-12v) and the Feetech datasheet: 45.22 × 24.72 × 35 mm, 74.5 g, steel gears 1:345, backlash ≤ 0.5°, double shaft, 25T / OD 5.9 mm spline, M3 × 6 horn screw, stall 50 kg·cm, rated 16 kg·cm, 75 rpm, 4.2 A; drawing at the [Feetech wiki](https://ftservo.github.io/ftservo-wiki/en/products/models/st-3250-c001/mechanical/) | $74.99 (unchanged) |
| Pinion, KHK SS1-20 (module 1, 20 T, S45C, face 10, bending 5.75 N·m, surface 0.33 N·m, backlash 0.08–0.18 mm, 33 g) | [KHK USA catalogue page](https://www.khkgears.us/catalog/product/SS1-20) (specs); price: SS1-20A (5 mm bore, set screw) at [Zoro](https://www.zoro.com/khk-usa-steel-spur-gears-ss1-20a/i/G604669976/); IMS Supply lists SS1-20 "starting at" $19.00 | **$19.85** |
| Output gear, KHK SS1-50 (module 1, 50 T, S45C, face 10, bending 19.5 N·m, surface 2.32 N·m, 220 g, 8 or 10 mm bore) | [KHK USA catalogue page](https://www.khkgears.us/catalog/product/SS1-50) (specs); price: SS1-50A (8 mm bore) at [Raptor Supplies](https://www.raptorsupplies.com/pd/khk-gears/ss1-50a), ex-VAT | **$45.87** |
| 688ZZ bearing 8 × 16 × 5 mm, 3 per stage | [bearingist.com](https://bearingist.com/product/10pcs-688zz-miniature-bearing-8x16x5-mm) 10 pcs $3.25; Cr 1,600 N, C0r 710 N from the [VXB listing](https://vxb.com/products/lot-of-50-bearing-688zz-shielded-8x16x5-minia) | $0.325 each ($0.975 per stage) |
| Plates, tie posts, shaft, horn adapter, fasteners, eccentric cups, production gear and pinion (hardened, lightened), machining | not sourced | **TBD** |

Sourced stock parts per stage: $19.85 + $45.87 + 3 × $0.325 = $66.695; **per robot (4 stages) $266.78**. The stock KHK SS1-50 weighs 220 g (not 78.6 g): the 187 g stage assumes a lightened custom gear. Stock KHK gears for a prototype make the stage about 150 g heavier (220 g vs 78.6 g gear, 33 g vs 23.9 g pinion).

## 6. Cost and mass deltas per size (stock parts only; custom parts TBD)

| Size | Parts cost now (pro-rata, with the TinyBMS) | With the stage (sourced parts only, + TBD) | Skin-on mass now, kg (low–high) | With the stage (estimate) | Battery-side current bound |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HD-M (proposal) | $11,439.67 | $11,706.45 + TBD (+$266.78) | 13.39–15.50 | 14.14–16.25 (+0.746) | unchanged |
| L | $11,405.51 | $11,672.29 + TBD | 12.99–15.05 | 13.74–15.80 | unchanged |
| HD | $11,507.72 | $11,774.50 + TBD | 14.03–16.30 | 14.77–17.04 | unchanged |

All three stay far under the 27.2 kg (60 lb) cap and the $15,000 sanity check. **BOM:** `bom/build_bom.py` carries the rows as OPTION rows (not in totals) with quantities for L and HD; HD-M has no BOM column yet (the integration job adds it), so its quantity is stated in the row text. S, M and HD-S are not changed.

## 7. Backlash, stiffness and risks

- **Backlash 0.38–0.61° at the joint** (section 2). The servo's encoder sits on the servo output, **before** the stage, so the controller cannot see the gear lost motion: it is a dead band in the joint. At the 0.5° nominal it is 0.0087 rad. Set the mesh by the eccentric cups to the low end (0.08 mm); bench A2 measures it.
- **Stiffness.** The servo's own loop stiffness reaches the joint multiplied by 5.94 (section 2). The mesh and plate compliance in series is **TBD** (bench A3); estimated high against the servo's, which is a soft digital position loop, but not measured.
- **Gear life.** Stock unhardened gears are a prototype only (section 4 flag).
- **Servo output bearing.** The pinion puts about 188 N at stall on a bearing with no published limit (A5).
- **Distal mass** +0.37 kg per leg (section 2): re-run the knee swing and speed models.
- **Speed** 180 °/s is the no-load figure at 12 V; the rail is 11.5 V and Feetech publishes no second voltage point (TBD).
- **Fit.** The ankle is undrawn; section 4.
- **Slower ankle.** 2.5 × slower recovery stepping at the ankle than stock; sim step 3 and the speed check decide.

## 8. Bench tests (the fabricator runs them; nobody has)

Run the safety gates of `docs/build/BUILDERS_GUIDE.md` section 7 first; use a current-limited bench supply; do not exceed the servo's rated torque limit setting without a torque-limit register set.

| # | Test | Method | Pass value (source) |
| :--- | :--- | :--- | :--- |
| A1 | Stage efficiency | Servo with the stage driving a lever against a spring scale or a calibrated torque arm; compare servo load register and current to output torque at 25, 50 and 100 % of the rated output | η ≥ 0.92 (design 0.95, ESTIMATE) |
| A2 | Lost motion | Lock the servo, apply ± 0.5 N·m at the output through a lever, read the output angle with a dial indicator or encoder | ≤ 0.61° peak to peak (design, section 2); target ≤ 0.4° after setting the eccentric cups |
| A3 | Torsional stiffness | Same rig, ramp ± 3 N·m with the servo torque enabled at the step-2 gain set divided by 5.94, record deflection | value is TBD: record it for the sim's joint stiffness |
| A4 | Output torque and speed | Stall the output with a load arm at 12.0 V and 11.5 V; free speed with no load | brief stall (≤ 1 s, with the torque-limit register set so the pinion stays under 5.75 N·m) ≥ 10 N·m at the output; no-load ≥ 160 °/s at 11.5 V (design 180 °/s at 12 V) |
| A5 | Gear and bearing life and play | 10,000 cycles of ±15° at 60 % of rated output torque, then re-run A2; then the servo output shaft radial play | A2 grows by ≤ 0.1°; no measurable change in servo shaft play; gear tooth wear marks recorded |
| A6 | Temperature | Hold 3.7 N·m at the output for 10 min | servo case ≤ 60 °C (Feetech operating limit), record the rate |

## 9. For the fabricator, open items and what the sim job needs

**For the fabricator (not Craig's items):** machine or order the hardened pinion and the lightened output gear (production, TBD price); bore the horn adapter and check the Feetech horn bolt pattern; the M2 ear hole positions on a physical sample; plates, tie rods, eccentric cups, shaft and fasteners (TBD); weigh a built stage; bench tests A1–A6.

**Open items:** the ankle CAD must provide the 73 × 55 × 66.6 mm space (section 4); the joint interface on the output shaft; sim step 3 results (section 1 decision rule); the knee swing re-run for +0.37 kg per leg; HD-M's step-2 run (HD-M is not in `VARIANTS`); a Craig decision whether to keep the 1.5 × rule (it decides whether the ratio could be 2 : 1 instead of 2.5 : 1).

**Numbers for the sim job:** section 2, in full. To implement: scale the joint torque limits by N·η, the speed by 1 ÷ N, the register gains by 1 ÷ (η N²), the armature by N² plus the stage inertia, add a ±0.25° backlash dead band, add 0.37 kg per leg at the ankle.

## 10. Reproducibility

`python3 bom/ankle_stage.py` prints every derived figure above. `test/mechanical/test_ankle_stage.py` checks that the figures in this document match it. Gear, bearing and servo figures come from the pages in section 5; nothing was measured.
