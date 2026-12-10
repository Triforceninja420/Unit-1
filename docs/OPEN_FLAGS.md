# OPEN_FLAGS.md — every open flag in the repository, sorted by who acts on it

Written 2026-12-10, 2:40 AM PT (Jade, open-flag sweep). **Status: a snapshot.** It was built by searching the repository for "needs Craig", "Craig's OK", "TBD", "open", "provisional", "stale", "conflict", "unverified", "for review" and similar, in `docs/`, `sim/`, `firmware/`, `bom/` and `test/`, and by checking key values across documents. Nothing here changes an approved spec (sizes, mass cap 27.2 kg, AK45-10 knees, 6S packs, the rear pod, the joint-stop decisions, the stock STS3250 ankle, the 135° knee soft limit). Every number is quoted from the document named; estimates are labeled there.

Five tables:

- **A. Fixed in this sweep** (stale text or a contradiction with a clear source of truth; each fix is a Jade's call for Craig's review, logged in `docs/DECISIONS.md`).
- **B. Owned by a running job** (left alone here).
- **C. For the fabricator** (ordering, stock, vendor data, part picks, bench tests; never Craig's).
- **D. Needs Craig** (a real design choice, with options and the recommended conservative pick): none open since 2:53 AM PT.
- **E. Resolved by Craig** (the five D items at 2:53 AM PT and two joint-stop items at 2:55 AM PT; each applied and logged in `docs/DECISIONS.md`).

## A. Fixed in this sweep

| # | Flag | Fix | Commit |
| :--- | :--- | :--- | :--- |
| A1 | `README.md` Power row said one **4S** pack (Turnigy Rapid / Nexus 4S3P) and the Joints row said Dynamixel **XH540-W150-T** knees | Rows now say one 6S pack (6S1P P50B at S, HD-S, M; Nexus 6S2P at HD-M, L, HD), AK45-10 knees on CAN (Craig 2026-12-09 11:37 PM PT), 125 A MEGA on 1/0 AWG, the 10S BCAP0350 reserve bank | 6936d32 |
| A2 | `README.md` size table (MX-64AT era, four sizes, 7.25–11.75 kg) presented as current | Kept as history with a note giving the six sizes and the current masses from `docs/SIM_MASS.md` and `docs/MASS_GAPS.md` | 6936d32 |
| A3 | `docs/DESIGN.md` servo-rail line: MX-64 / XL430 knees, ST-3215-C018 ankles, "4S or larger" | Struck through; current hip and shoulder Dynamixel, STS3250 ankles, 6S pack, AK45-10 knees on CAN | 6936d32 |
| A4 | `docs/FAB_GUIDE.md` servo table: XH540-W150-T knees, "Dynamixel cost for the 14" | Knee row is the AK45-10 ($155.90 each, `docs/BOM.md`); 12 Dynamixel at $4,426.74 (derived: $5,668.52 − 2 × $620.89) | 6936d32 |
| A5 | `docs/BUILDERS_GUIDE.md`: XH540 knees in the order list and the ID section, gate 2 at 12.5 / 16.8 V (4S) | Current-design line at the top; knees AK45-10; gate 2 at 18.0 / 25.2 V (6S, `docs/POWER_6S.md`); knee section marked superseded | 6936d32 |
| A6 | Reserve bank "chemistry TBD", 375 cm³ / 7S text in `docs/SAFETY.md` (table row and open list), `docs/POWER_DIST_FIT_OPTIONS.md` | Now one 10S string of Maxwell BCAP0350 (35 F, 27 V, 0.60 kg, 536 cm³ before mounting), as `docs/POWER_6S.md` section 7 and the DECISIONS entry of about 2:20 AM PT item 3 | 65d2f19 |
| A7 | `docs/SYSTEMS_SPEC.md` section 6: "Cloud provider, timeouts and cancellation: TBD" | Points to the failover-timeouts entry (DECISIONS about 2:20 AM PT, item 4); the provider stays Craig's (D1: resolved 2:53 AM PT, local-only until he names one; section E) | 65d2f19 |
| A8 | `docs/BENCH_PROCEDURES.md` B5 equipment: MX-64AT hip roll and ST-3215-C018 ankle | Struck through; XM540-W270-T and STS3250 (the fitted parts) | 65d2f19 |
| A9 | `docs/POWER_DIST_FIT_OPTIONS.md` "The three options (each needs Craig's OK; none is applied)" | Marked closed: option A, Craig 2026-12-09 11:56 PM PT | 65d2f19 |
| A10 | `docs/KNEE_ROM_155_STUDY.md` section 5 still asked Craig about 155° | Closed: Craig kept 135° (2026-12-10) | 8e18b04 |
| A11 | `docs/SKIN_SURFACE_MODEL.md` "Needs Craig's OK: the cap applies over the torso and the pod" | Closed by the torso and pod cut-off (SAFETY 6.6, SYSTEMS_SPEC 17, FR-1: warn 38 °C, trip 39 °C or 30 min, restart below 36 °C) | 8e18b04 |
| A12 | `sim/mujoco/basic_tier.py` arm swing at a fixed 0.9 Hz while `sim/mujoco/basic_report.py` scales the bar with size (fails S, HD-S, M by test definition; `docs/GEARED_ANKLE_STUDY.md` 4c) | Default frequency is now Froude-scaled, 0.9 Hz × sqrt(1740 / H); the saved Basic verdict files still hold the fixed-frequency run until the sim job re-runs them (B) | 8e18b04 |
| A13 | Gate wording of `sim/mujoco/tier_revalidation.py` (`docs/GEARED_ANKLE_STUDY.md` section 9) | Logged as a Jade's call for Craig's review: Basic passes only when all five scored movements and the swing-end bar pass; weight shift and stairs are not counted until they have a baseline / geometry | 8e18b04 |

## B. Owned by a running job (not edited here)

| # | Flag | Owner area |
| :--- | :--- | :--- |
| B0 | **Top item for the fine-tuning phase (after all 72 jobs):** Basic is blocked by the walking gait and balance controller, not by an actuator (`docs/GEARED_ANKLE_STUDY.md`: with the ankle torque raised tenfold the faster gaits still fall; walking 0.054–0.099 m/s against bars of 0.48–0.55). Needs a new walking controller: faster steps with lateral and sagittal balance, a 90° turn in one or two steps, a reach that moves the pelvis back as the trunk leans | next phase, walking-controller work |
| B1 | Ankle per size, stock STS3250 or the 2.5:1 stage (+0.748 kg, 180 against 450 °/s, 99 mm envelope): **decided by Craig 2:36 AM PT: each size uses whichever ankle works best with the new walking controller**, picked by the walking-controller job; the stage keep-out is drawn at all six sizes (`docs/ANKLE_JOINT.md` section 13, default off). The ANKLE_STAGE "keep the 1.5× rule" question goes with it | walking controller, ankle CAD |
| B2 | Saved Basic verdicts (`sim/mujoco/basic_verdicts_*.json`, `docs/SIM_STEP5.md`) were run at the fixed 0.9 Hz arm swing; re-run with A12 | sim tiers |
| B3 | Joint-stop questions 1–3 of `docs/JOINT_STOPS.md` were decided by Craig at 12:15 AM PT (shoulder pivots moved out, pelvis-bay hip relief, neck rise from the bay height) and are being applied (dc0aa14, f76f194, bd3a7ed: hip-pitch flexion 103 / 96 / 101 / 92.5 / 98 / 91°, neck tilt 45°, shoulder minimum abduction 0); the doc, stop CAD and the docs/img render links in section 4 follow from that job | joint stops |
| B4 | Toe spring: no fit in the heel; HD-S to HD on the side of the thigh, S its own smaller spring on the about 70 mm thigh run (Craig 2026-12-10); `test/test_toe_tendon.py` | toe tendon |
| B5 | `docs/ELECTRONICS.md`: G-1 main feed still shown as "Needs Craig's OK" (Craig chose 1/0 AWG, 1:09 AM PT), the 375 cm³ / "chemistry TBD" bank node and "Bank chemistry (Craig's pending pick)"; MEGA fuse location at S and M (pod at the pack terminals or the pelvis, 0.2–0.4 m unfused run) — **resolved: Craig's call 4:43 AM PT, F0 in the pod at the pack terminals on S and M, HD-S keeps F0 in the pelvis** (`docs/DECISIONS.md`); harness and fuses | electronics |
| B6 | Second series contactor deepens the pod 10–16 mm (S 116 mm against the 100.1 mm torso; HD-S 87.5 against 75.2; M 93.3 against 80.5): deepen, smaller contactor, or let the pod stand out (DECISIONS, BOM entry); the contactor job picked (b), the torso follows the pod (S 116.0, HD-S 87.5, M 93.3 mm, `docs/CONTACTOR_FIT.md`, ba43a06) | backlog wave / contactor |
| B7 | ~~S pod position and CoM (−3.9 mm behind the ankle if the pod moves, −1.2 mm if not; `POD_X` 137.0 mm in `cad/dock.scad`)~~ Closed 3:27 AM PT, see E8 (CoM +0.0 mm, `POD_X` 138.0 mm unchanged); the S torso fill and the S torso shell stay with the backlog wave | backlog wave |
| B8 | `docs/SPEC_SHEET.md` stale rows (Power, Stance and knee rows made current in ba43a06; re-check the rest); BOM resin row; S tibia / yoke overlap | backlog wave |
| B9 | Dock base 255–275 mm against a 220 mm printer bed; dock PETG 0.892–1.072 kg in `docs/BOM.md` / `docs/FAB_GUIDE.md` against 1.12–1.31 kg measured by the print manifest | backlog wave (BOM), renders and manifest |
| B10 | `docs/AK45_KNEE_BLOCK.md` section 7 still says the sim models the XH540 knee (the sim now builds the AK45-10 block, `sim/mujoco/build_model.py` `KNEE_SERVO`); cord basis | open-flags / knee-block job (JAD-55) |
| B11 | `sim/mujoco/build_model.py` torso depth 70 s at S (should read the 100.1 mm S torso), the sim torso box width (0.191 H against the 0.259 H shoulder span), `pod_geometry()` from the 375 cm³ envelope (`docs/SIM_MASS.md`) | sim / backlog wave |
| B12 | Firmware FR-1 to FR-4 (torso and pod cut-off, session timer, second contactor, weld check) are stubs in `torso_session.*` and `contactor_weld.*`, not wired into `main.cpp` | firmware |
| B15 | HD-S SBC (`docs/TORSO_SHELL.md` needs-OK 1, dev kit needs a torso at least 78.5 mm deep) and the S fill (needs-OK 2, 83–86 % at 100.1 mm, or 114.7 mm): the torsos now follow the pod with the second contactor (S 116.0, HD-S 87.5, M 93.3 mm, 46bb46e), which clears both on the numbers; TORSO_SHELL text to be updated by its owner | contactor / backlog wave |
| B14 | `docs/SYSTEMS_SPEC.md` mass block row "Rear pod: backup bank, 375 cm3 envelope, one 7S string ... chemistry TBD" is generated by `bom/mass_budget.py` (`test/test_mass.py` pins it), so the text must change in the generator; the 420 g + 180 g (row 10) mass is right | BOM / mass |
| B13 | Renders and the print manifest (docs/img PNGs come from the manual CI workflow) | renders and manifest |

## C. For the fabricator (never Craig's)

| # | Item | Where |
| :--- | :--- | :--- |
| C1 | 41 TBD rows of 127 in the BOM (second contactor part, F_BANK fuse, 1/0 lugs, skin temperature sensors, ankle stubs, dowels and bumpers, knee floor plate, drum 2, knee CAN bus, toe crimp sleeves, pack build materials, the knee spring and cord parts) | `docs/BOM.md` |
| C2 | Vendor ratings not yet read: GV200 and the second contactor's DC break at 17–25 V; F_BANK DC interrupt rating (at least 1 kA); PN Labs OVP input rating at 25.2 V; Keystone 3568 DC rating; MEGA fuse rerating at the bay temperature | `docs/POWER_DIST_FIT_OPTIONS.md`, `docs/AK45_DEEP_KNEE_PROPOSAL.md`, `docs/CURRENT_LIMIT_STUDY.md` |
| C3 | Pack builds (6S1P of 6 × P50B at S, HD-S, M; Nexus 6S2P at HD-M, L, HD), the charger program check, the CAN transceiver, terminators, opto inputs, safety board, coil driver, ideal diodes, bank charge limiter, bleed and discharge resistors, service disconnect, BCAP0350 cell price and balancing | `docs/ELECTRONICS.md`, `docs/POWER_6S.md`, `docs/RESERVE_BANK_ELECTRONICS.md` |
| C4 | Drawings to read before CAD details: Feetech STS3032 / STS3215 / STS3250 horn and case, the camera module, the AK45-10 STEP | `docs/HEAD_DESIGN.md`, `docs/ARM_WRIST.md`, `docs/AK45_KNEE_BLOCK.md` |
| C5 | Ankle 2.5:1 stage parts (pinion, output gear, plates, tie rods), if a size adopts it | `docs/ANKLE_STAGE.md` |
| C6 | **The hardware bench-testing gap:** none of the 44 bench procedures (B1–B43 and the addenda) has been run; every pass value is a design value or estimate until section 3 of `docs/BENCH_PROCEDURES.md` is filled in | `docs/BENCH_PROCEDURES.md` |
| C7 | Material data with no published number: skin fatigue life, steel-disc pull-out, Dragon Skin 10 conductivity, lip-patch cycle life and peel strength | `docs/COMPONENT_DATA.md` section 6 |

## D. Needs Craig (design choices only)

**N Jade's calls awaiting review: none.** Craig approved all earlier "Jade's call for Craig's review" items (81 paragraphs in 60 entries) at 4:05 AM PT; the list by date and title is the last entry of `docs/DECISIONS.md` ("Craig approved all earlier ..."). New ones start a new batch. Not blocking, for his eye: the arm-swing frequency now scales with size (A12) and the tier gate wording (A13).

| # | Question | Options (numbers from the document named) | Recommended conservative pick |
| :--- | :--- | :--- | :--- |
| (none) | All five items of this table were resolved by Craig at 2:53 AM PT 2026-12-10 ("do all the bracket fixes"); see section E. | | |

## E. Resolved by Craig (moved here from D)

All applied in the commits of the last column; the DECISIONS entry is "Craig's five bracket picks (2:53 AM PT) and two joint-stop picks (2:55 AM PT)". Craig's wording at 2:53 AM PT: "do all the bracket fixes" (each pick was the recommended conservative one).

| # | Was | Resolved as | Commits |
| :--- | :--- | :--- | :--- |
| D1 | Cloud provider for TRAVEL mode | **Local-only until Craig names a provider** (Craig, 2:53 AM PT). `docs/SYSTEMS_SPEC.md` section 6 and its open list, `docs/SAFETY.md` H14. | d3e8821 |
| D2 | Companion app (scope and platform) | **Deferred** (Craig, 2:53 AM PT); marked deferred in `docs/SYSTEMS_SPEC.md` and `docs/SAFETY.md` H14; the bench keeps its own tools. | d3e8821 |
| D3 | Ankle dorsiflexion stop above 20° | **Stays at 20°** until the walking controller shows the squat is the failing step (Craig, 2:53 AM PT). Logged only; no ankle file touched. | d3e8821 |
| D4 | Forearm and elbow: three STS3032 need 89.5 mm | **Forearm lengthened, 150° elbow kept** (Craig, 2:53 AM PT): forearm link S 146.25, HD-S 154.75, M 153.75, HD-M 162.25, L 161.25, HD 166.00 mm (+18.25 to +36.50 mm, +12.8 to +33.0 %); `cad/forearm.scad`, `bom/arm_wrist.py`, `docs/ARM_WRIST.md`, sim model, tests. Mass +58.6 to +137.2 g per robot (ESTIMATE; now inside `final()`). | 50a6658, 0422cff |
| D5 | Head face style and the S / HD-S eyes | **Drawn envelope stays, the look (bare skull face or fully skinned) stays open, eye size kept at 0.35 × head width** (Craig, 2:53 AM PT); S and HD-S eye walls are 2.4 and 1.8 mm. `docs/HEAD_DESIGN.md` section 3. | d3e8821 |
| E6 | Hip flexion above the 91–103° the bay relief gives (`docs/JOINT_STOPS.md`, the 120° option) | **Stays at the current soft limits S 103, HD-S 96, M 101, HD-M 92.5, L 98, HD 91°** (Craig, 2:55 AM PT); no cut into the bay now; revisit after the walking-controller tests. Logged only. | d3e8821 |
| E7 | S standing height 491 mm (42 mm neck rise from the Rapid pack on end) | **Accepted for now** (Craig, 2:55 AM PT); then **fixed at 3:27 AM PT** (E8 below): the 6S core-set bay heights are in `cad/pelvis_bay.scad`, S rise 0.0 mm, S stands 449.0 mm. | d3e8821, see E8 |
| E8 | Craig 3:27 AM PT approved the five recommended picks of the toe-spring job's steering. **(1) S height data fix: applied** (bay heights S 106.0, M 106.0, L 145.0, HD 145.0 mm in `cad/pelvis_bay.scad`, HD-M 145.0 mm in `sim/joint_stops.py`; neck rises S 0 / HD-S 9.5 / M 0 / HD-M 14.5 / L 3.5 / HD 6.5 mm; standing heights 449.0 / 492.5 / 516.0 / 564.5 / 587.5 / 590.5 mm; hip flexion and neck soft limits unchanged). **(2) S balance: applied as a 7.5 mm forward shift of the pod's contents centroid by layout** (S CoM −1.2 → +0.0 mm from the ankle axis); a rigid move of the pod envelope collides, so the envelope, `POD_X` and the dock contacts do not move. **Craig approved that reading at 4:01 AM PT (see E12)** (`docs/CONTACTOR_FIT.md` section C2). | this sweep |
| E9 | S torso depth 116 mm (46 mm deeper than the 70 mm rule, where Craig said about 30) | **Accepted for now** (Craig, 3:27 AM PT). Logged only. | this sweep |
| E10 | Yoke runs past the ankle interface plane (S 14.93, HD-S 15.85, M 1.83, HD-M 3.84 mm) | **Left as is until the walking results are in** (Craig, 3:27 AM PT). Logged only; no yoke, knee or toe file touched. | this sweep |
| E11 | S skin-on gap at the thigh spring is exactly the 0.5 mm rule | **Accepted** (Craig, 3:27 AM PT). Logged only. | this sweep |
| E12 | S pod layout: contents centroid 7.5 mm forward inside the unchanged envelope (POD_X 138.0, S CoM +0.007 mm), marked "Needs Craig's OK" in the 3:45 AM PT entry | **Approved** (Craig, 4:01 AM PT, voice). Centred contents (CoM -1.2 mm) rejected. | `docs/DECISIONS.md` 4:01 AM PT entry |
| E13 | Later-phase articulation (hip 120°, head ±80°, neck bend ±30°, swiveling ankle, knee twist ±15°, finger splay, spine bend, spine rotation, shoulder girdle, masculine and feminine variants) | **Approved and parked, no design work yet** (Craig, 4:05 AM PT). Ranking is in the entry. | `docs/DECISIONS.md` 4:05 AM PT entry |
| E14 | Leftover backlog items 39, 131, 132, 134, 141, 145 | **Closed** (Craig, 3:45 AM PT approval; conservative picks). Still-stale generators listed in the DECISIONS entry "The six leftover backlog items closed" (section B-style, owned by other jobs). | `docs/DECISIONS.md` 4:15 AM PT entry |
| E15 | Dance routine (side-step groove, arm waves, head bob, spins later) | **Parked as a later-phase motion goal, no design work yet** (Craig, 5:33 AM PT); starts after Basic walking passes. | `docs/DECISIONS.md` 5:33 AM PT entry |
