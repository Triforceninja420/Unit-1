# BENCH_PROCEDURES.md — measurements that close the open items in POLISH_NOTES

Written 2026-12-09. **Status: nobody has run any of these procedures.** Every "expected" value is a design value, a vendor figure or an estimate from this repository, labeled by source. Nothing here is a measured result until a row in section 3 is filled in.

Each procedure lists what to measure, the equipment, the conditions, the pass value and where that value comes from, and where the result is recorded. **Source tags:** `[doc]` the value is quoted from a document named in the line; `[derived]` it is computed from numbers in this repository (the computation is shown); `[none]` the repository has no source for the value, so the value given is a proposal for Craig to confirm. No procedure fixes a design value: a failed pass value is a finding for `docs/DECISIONS.md`, not a reason to edit a lock.

Run the safety gates of `docs/build/BUILDERS_GUIDE.md` section 7 first (gate 1, the E-stop test, before anything that powers a servo). Use a current-limited bench supply for every power-up.

## 1. Which item each procedure closes

| POLISH_NOTES item | Bench procedure | Section 2 |
| :--- | :--- | :--- |
| 1 knee after the fix | B1 knee hold torque and temperature; B2 spring assist rate and preload | B1, B2 |
| 2 S hips, stacked block | B3 printed block width, and a desk check of the 0.191 H source | B3 |
| 3 tendon loop errors | B4 tendon length error against joint angle | B4 |
| 4 hip roll and ankle short-duty holds | B5 single-leg hold time | B5 |
| 5 S torso fill | B6 torso fill with real parts | B6 |
| 7 knee pin load basis | B7 knee pin proof load | B7 |
| 8 MX-64 hole pattern | B8 caliper measurement of the servo | B8 |
| 11 other weak points (mass guesses), 17 harness copper | B9 weigh-in | B9 |
| 12 converter headroom and lead time | B10 converter output across input voltage and load; B14 live vendor data | B10, B14 |
| 13 12 V setpoint and OVP trip | B11 setpoint and overvoltage cut-off trip | B11 |
| 14 fuse ratings, 18 battery-side current | B12 branch stall current and main-fuse sum; B14 live vendor data | B12, B14 |
| 15 SBC supply | B13 SBC input current | B13 |
| 19 logic converter | B15 5 V rail; B14 stock check | B15, B14 |
| 20 tendon line against SHEATH_GAP_MM | B4 (gap check step) | B4 |
| 21 BMS, 29 margins (BMS, contactor, pack, E-stop) | B24 BMS, contactor, pack and E-stop switch checks; B31 BMS trip opens the contactor | B24, B31 |
| 22 ID plan and controller lines | B16 STS bus timing; B17 Dynamixel line timing, buffer and baud; B18 pins on a real board | B16, B17, B18 |
| Gait gap: power-loss lowering and the stage-2 release (`docs/mechanical/GAIT_GAP_PROPOSAL.md` sections 14 and 15; not a numbered POLISH_NOTES item) | B28 controlled lowering; B29 spring release; B30 kill switch as a controlled stop; B7 (the knee pin, 3/8 in at L and HD) | B28, B29 |
| Hands pass (`docs/mechanical/HANDS.md`; the deferred backlog line in POLISH_NOTES, not a numbered item) | B19 spool calibration; B20 free-motion load, lag, current; B21 torque cap and contact force; B22 motion timing against human data; B23 grip checks; B26 thumb opposition axis | B19, B20, B21, B22, B23, B26 |
| AK45-10 knee firmware (`docs/overview/SYSTEMS_SPEC.md` section 16; Craig-approved knees, 2026-12-09 11:37 PM PT; not a numbered POLISH_NOTES item) | B32 CAN bring-up, protocol checks, calibration, faults and the thermal fit | B32 |
| Joint stops (`docs/mechanical/JOINT_STOPS.md`; Craig-approved 2026-12-09 11:28 PM PT, not a numbered POLISH_NOTES item) | B33 stop angles; B34 stop impact and pads; B35 clearance sweep; B36 firmware soft and coupled limits | B33, B34, B35, B36 |
| Ankle pitch 2.5:1 stage (Craig 2026-12-10 6:31 AM PT, ankle picks A1 and A2; `docs/mechanical/ANKLE_JOINT.md` section 14; not a numbered POLISH_NOTES item) | B44 stage efficiency and HD heel-lift margin |

Items closed without a bench (documentation or a stand-in change): 6, 9, 16, 19 (requirement), 20 (BOM line), 21 (BMS stand-in; its bench check is B19). Item 10 (TBD parts) is a list of parts nobody has selected; it is closed by purchasing decisions, not measurements (`docs/parts/BOM.md` section 4 has the requirement for each).

## 2. Procedures

### B1. Knee hold torque and temperature (item 1)

- **Measure:** MX-64AT temperature and current while holding the knee at the S stance with the hold torque the sim predicts.
- **Equipment:** one MX-64AT on a printed S femur with the knee clevis (`cad/femur_knee.scad`) and a rigid tibia stub; a torque arm of known length with a load cell (accuracy 0.5 % of full scale or better, full scale at least 100 N); bench supply at 11.5 V with a current meter; K-type thermocouple taped to the servo case; Dynamixel Wizard 2.0 or the control table (Present Temperature).
- **Conditions:** 11.5 V; knee flexion 29.95° (S stance, `docs/sim/SIM_RESULTS.md` section 1); servo torque 6.8 kg·cm, then 9.2 kg·cm (the two-leg base range at 7.25–8.95 kg; the sim's servo torque already includes the spring assist, so the assist is installed and its rate checked in B2), 30 minutes each. Room temperature recorded.
- **Pass:** the servo holds the arm at both torques for 30 minutes; thermocouple temperature at most 70 °C `[none]` (ROBOTIS lists -5 to +80 °C operating temperature for the MX-64, docs.robotis.com MX-64 page; the 10 °C margin is proposed here; the XL430 is lower, -5 to +72 °C, e-Manual XL430-W250). Compare the measured hold current with the sim's hold current column (`docs/sim/SIM_RESULTS.md` section 1); the two-leg continuous margin to confirm is 1.33–1.80× `[doc]`.
- **Record:** section 3 row B1; then edit `docs/overview/POLISH_NOTES.md` item 1 and, if the result differs from the sim, add a row to `docs/DECISIONS.md`.

### B2. Knee spring assist rate and preload (item 1, points b and g)

- **Measure:** force against extension of the spring and cord, and the assist torque at the drum.
- **Equipment:** the spring part once chosen (TBD, `docs/parts/BOM.md` section 4); a force gauge with 0.1 N resolution; a ruler or caliper (0.1 mm); the printed drum and anchor (`cad/knee_assist.scad`).
- **Conditions:** spring installed in the anchor, cord over the drum, tibia stub clamped; take force at five extensions from the installed length to 135° of knee flexion.
- **Pass:** spring rate 0.2 N/mm and preload 33.2 N at a straight knee at S `[doc]` (`docs/sim/SIM_RESULTS.md` section 1); a tolerance of ±10 % is proposed `[none]`. Assist torque at the stance flexion 3.06 kg·cm (`docs/overview/SPEC_SHEET.md`) within the same ±10 %.
- **Record:** section 3 row B2; then `docs/overview/POLISH_NOTES.md` item 1 and `docs/parts/BOM.md` (spring row, section 4).

### B3. S hip stacked-block width (item 2)

- **Measure:** the width of two printed stacked hip blocks side by side at the S hip spacing, and the human hip-width ratio the check is based on.
- **Equipment:** printed `cad/hip_block.scad` ×2; digital caliper (0.02 mm); the book Winter, *Biomechanics and Motor Control of Human Movement*, 4th ed., Fig. 4.1.
- **Conditions:** blocks printed at S scale in the repository resin or any SLA resin; measure after post-cure.
- **Pass:** measured overall width 94.4 mm `[derived]` (2 × 47.2 mm, `docs/overview/SYSTEMS_SPEC.md` section 14 item k), within ± 0.5 mm `[none]` (print tolerance proposed here); the width is then compared with the hip width at S, 0.191 H = 85.8 mm `[doc]`. The 0.191 H value appears in two reproductions of Winter's figure found on 2026-12-09, but their text did not show which body width carries it; confirm in the book that 0.191 H is the hip width. The expected result is the documented 8.6 mm excess, which is a design finding to take to Craig, not a pass.
- **Record:** section 3 row B3; then `docs/overview/POLISH_NOTES.md` item 2.

### B4. Tendon length error against joint angle, and the sheath-gap check (items 3 and 20)

- **Measure:** the tendon displacement at the spool end against the commanded joint angle for the printed finger and toe joints, and the gap between line and sheath.
- **Equipment:** printed `cad/finger_joint.scad` and `cad/palm.scad` (and `cad/toe_joint.scad`, `cad/forefoot.scad`), the 0.80 mm line and 1.0 mm bore PTFE sheath of `docs/parts/BOM.md`, the take-up carrier (`cad/tendon_takeup.scad`), a dial indicator or linear encoder (0.01 mm), a protractor or an angle encoder, a drill-bit or pin gauge set for the sheath bore.
- **Conditions:** sheath bent through the elbow and wrist angles used in `docs/sim/SIM_RESULTS.md` section 5; take readings every 10° over the joint range; line tension 2.0 N (the preload in `docs/overview/POLISH_NOTES.md` item 3).
- **Pass:** line-length error at most 0.5 mm per joint `[doc]` (`docs/sim/SIM_RESULTS.md`, the tendon-loop criterion); the sim predicts 2.13–14.06 mm before the take-up spring, so the passing result is a take-up spring that brings every loop under 0.5 mm. Sheath gap: a 1.0 mm gauge pin passes the sheath bore and the line measures 0.80 mm (± 0.02 mm proposed `[none]`) so the gap is 0.2 mm, the value `SHEATH_GAP_MM = 0.2` assumes `[doc]` (`firmware/include/config.h`).
- **Record:** section 3 row B4; then `docs/overview/POLISH_NOTES.md` items 3 and 20, and `firmware/NOTES.md` if the compensation constant has to change.

### B5. Single-leg hold time at hip roll and ankle (item 4)

- **Measure:** how long a servo holds the single-leg load before its temperature reaches the limit.
- **Equipment:** one ~~MX-64AT~~ **XM540-W270-T** (hip roll) and one ~~ST-3215-C018~~ **STS3250** (ankle; the fitted parts, B5 addendum in section 4) on a torque arm with a load cell as in B1; thermocouples; stopwatch.
- **Conditions:** hip roll 29.8–38.3 kg·cm and ankle (pitch) at the base-size single-leg torque `[doc]` (`docs/sim/SIM_RESULTS.md` section 2); each held until the case reaches 70 °C or 5 minutes, whichever comes first.
- **Pass:** hold time at least the duty the sim allows: hip roll 16.9–10.2 % duty `[doc]`; the minimum single-leg hold time a walk needs is not stated in the repository `[none]`, so record the time to 70 °C and give it to Craig.
- **Record:** section 3 row B5; then `docs/overview/POLISH_NOTES.md` item 4 and the `docs/sim/SIM_RESULTS.md` flags.

### B6. S torso fill with real parts (item 5)

- **Measure:** the volume the real parts occupy in a printed torso mock-up at S.
- **Equipment:** printed S torso shell to the internal dimensions in `docs/overview/SCALE.md` (the torso is not drawn, so the shell is built from the stated 1,053 cm³ gross volume); the real hand packs, PCM brick, SBC dev kit, speakers and fan; water-fill or caliper volume.
- **Conditions:** parts laid out with cable bend radius allowed; battery and converters in the pelvis as in `docs/overview/SYSTEMS_SPEC.md` section 14 item i.
- **Pass:** total part volume fits inside 1,053 cm³ gross `[doc]`; the sim estimate to confirm is 1,158–1,208 cm³ (110–115 %), so a fit is a better result than the paper figure.
- **Record:** section 3 row B6; then `docs/overview/POLISH_NOTES.md` item 5 and `docs/overview/SCALE.md` torso section.

### B7. Knee pin proof load (item 7)

- **Measure:** permanent deflection of the 5/16 in × 0.065 in 304 tube knee pin (S, M; at L and HD the 3/8 in × 0.065 in pin, same fixture, load scaled to the size) under the design load.
- **Equipment:** a pin from the BOM, a three-point bend fixture on the 27 mm span (`docs/overview/SCALE.md`), a dial indicator (0.01 mm), a load cell or calibrated weights.
- **Conditions:** load 263 N (3 × 8.95 kg) applied and released ten times.
- **Pass:** no permanent deflection above 0.05 mm `[none]`; the predicted stress is 75 MPa against 234 MPa yield `[doc]` (`docs/overview/SYSTEMS_SPEC.md` section 14 item m). Then increase the load until permanent set appears and record that load; for the S pin it should be at least 3.1× 263 N `[derived]` (234 MPa yield ÷ 75 MPa; the least factor among the sizes is 2.04×, L, `docs/overview/POLISH_NOTES.md` item 7).
- **Record:** section 3 row B7; then `docs/overview/POLISH_NOTES.md` item 7.

### B8. MX-64AT mounting pattern (item 8)

- **Measure:** the screw-hole positions and thread size on the servo case.
- **Equipment:** a real MX-64AT, digital caliper (0.02 mm), M2.5 and M3 thread gauges or screws.
- **Conditions:** none beyond a clean servo. The ROBOTIS drawing download (`http://en.robotis.com/service/download.php?no=139`) returned HTTP 500 on 2026-12-09, so the drawing could not be read; if it opens in a browser, use it and still check one servo.
- **Pass:** every hole position within 0.1 mm of the drawing `[none]` (no tolerance is published in the repository); the pockets in `cad/dxl_servos.scad` then get the screw positions.
- **Record:** section 3 row B8; then `docs/overview/POLISH_NOTES.md` item 8 and `cad/dxl_servos.scad` header.

### B9. Weigh-in (items 11 and 17)

- **Measure:** the mass of every line of the mass budget and of the harness.
- **Equipment:** a scale with 0.1 g resolution for parts and 1 g for assemblies.
- **Conditions:** weigh each part as built: springs, take-up carriers, converters, fuses, kill switch or contactor, BMS, harness with insulation and with all return conductors.
- **Pass:** each line inside the low–high range of `docs/overview/SYSTEMS_SPEC.md` section 12 `[doc]`; the harness copper against the budget's 1,726 g at S, 1,985 g at M and 2,244 g at L and HD with supply and return conductors, bare copper, and 2,313 / 2,660 / 3,007 g with the +34 % insulation guess (`bom/mass_budget.py`, estimates; the earlier 818 g was one conductor and is superseded) `[derived]`; total inside 7.25–8.95 kg for the previous baseline, and below 27.2 kg `[doc]`; after the 2026-12-09 follow-up compare each line with the post-switch table of `docs/overview/SYSTEMS_SPEC.md` section 12 (`bom/mass_budget.py`; HD estimate 14.14–16.33 kg, the limit is 27.2 kg, so the weigh-in checks the estimate, not the cap) `[derived]`. Weigh the five Blue Sea 5028 blocks (0.19 kg each on the manufacturer page, about 90 g at some sellers), the DALY BMS (275 g to 375 g in the sources) and the Nexus pack (900 g). Item 17 sensitivity already computed from the sim: if the total were 0.818 kg higher (9.77 kg at the high end, base size), the one-leg knee stall margin is 2.52× (≥ 1.5× holds), the two-leg knee continuous margin 1.18× (≥ 1× holds), the ankle one-leg continuous margin 1.03×, and the one-leg hip roll stall margin falls to 1.44×, below the 1.5× criterion `[derived]` from `sim/unit1_sim.py`.
- **Record:** section 3 row B9; then `docs/overview/SYSTEMS_SPEC.md` section 12 table and `docs/overview/POLISH_NOTES.md` items 11 and 17.

### B10. Converter output across input voltage and load (item 12)

- **Measure:** converter output voltage at the pack cutoff and at full charge, at no load and at branch load.
- **Equipment:** adjustable bench supply 0–20 V with a current limit above the branch current; electronic load or a resistor bank for the branch current; 4.5-digit multimeter; oscilloscope for ripple.
- **Conditions:** one converter at a time, trimmed per `docs/parts/BOM.md` (1.95 kΩ for 11.5 V); input at 12.5 V, 14.4 V and 16.8 V; load at 0 A and at the branch bound (15.7 A hip/knee (XH540 knees), 8.4 A ankle, 10.5 A arm; previously 19.1 A legs, 9.6 A arms) `[doc]` (`docs/overview/SYSTEMS_SPEC.md` section 11); 5 minutes at load, converter case temperature recorded. The same sweep for the 6 V and 12.0 V (SBC) converters at their bounds.
- **Pass:** output never above 12.0 V at any input or load `[doc]` (STS3250 rating on the ankle branches; kept for every 12 V branch); at 12.5 V in and full load the output stays regulated, 11.04–11.96 V `[derived]` (11.5 V ± 4 %, the datasheet output tolerance); at least 10.0 V in every condition `[doc]` (MX-64 lower input limit, docs.robotis.com MX-64 page). A 12.5 V input that does not hold regulation at 19.1 A is the headroom failure that item 12 flags.
- **Record:** section 3 row B10; then `docs/overview/POLISH_NOTES.md` items 12 and 13 and `docs/overview/SYSTEMS_SPEC.md` section 11 "Not verified".

### B11. 12 V setpoint and overvoltage cut-off trip (item 13)

- **Measure:** the trimmed output of each 12 V converter, and the voltage at which each cut-off trips.
- **Equipment:** 4.5-digit multimeter; bench supply with 0.01 V resolution for the cut-off test; a resistive load of 1 A.
- **Conditions:** converter input 14.4 V, no servo connected; for the cut-off, ramp the voltage at its input from 11.5 V in 0.01 V steps with the load connected.
- **Pass:** converter output 11.482–11.496 V at the 1.95 kΩ trim `[derived]` (the datasheet trim formula over the 0.1 % resistor tolerance) (`docs/overview/SYSTEMS_SPEC.md` section 11), and in any case below 11.96 V; cut-off trips between 11.9 V and 12.0 V and not at 11.7 V `[doc]` (`docs/overview/POLISH_NOTES.md` item 13). Do this before any XL430 is connected.
- **Record:** section 3 row B11, one line per branch; then `docs/overview/POLISH_NOTES.md` item 13 and `docs/build/BUILDERS_GUIDE.md` gate 2.

### B12. Branch stall current and the sum against the main fuse (items 14 and 18)

- **Measure:** the stall current of each branch and the input current of each converter at that load.
- **Equipment:** bench supply with a current limit set at or just below the branch fuse rating (as in `docs/build/BUILDERS_GUIDE.md` gate 5); DC clamp meter or a shunt with 0.1 A resolution; the servos of one branch.
- **Conditions:** one branch at a time, fuses installed; command every servo of the branch against a hard stop for under 1 second; read the peak output and input current. Then log the peak input current of all ten converters.
- **Pass:** each branch's measured stall current at or below its bound: 15.7 A hip/knee, 8.4 A ankle, 10.5 A arms, 18.0 A hand packs, 12.1 A toes + arm, 7.3 A head and face `[doc]`; no fuse opens at that load, so each fuse sits above the true stall draw; the sum of the measured converter input currents at most 100 A `[doc]` (the main fuse) with the estimates being 18.1, 9.1, 9.6, 6.5, 3.9 and 4.5 A per branch type (`docs/overview/POLISH_NOTES.md` item 18). An all-branch stall at once is not run; the sum is made from the single-branch results.
- **Record:** section 3 row B12; then `docs/overview/SYSTEMS_SPEC.md` section 11 and `docs/overview/POLISH_NOTES.md` items 14 and 18.

### B13. SBC input current (item 15)

- **Measure:** the current the Jetson dev kit draws at its DC jack.
- **Equipment:** bench supply at 12.0 V with a current meter; the dev kit; a CPU and GPU stress load.
- **Conditions:** 25 W power mode, stress load for 10 minutes, 12.0 V at the jack.
- **Pass:** at most 4.2 A `[doc]` (the jack maximum, NVIDIA carrier-board specification as quoted on the NVIDIA forum, `docs/overview/SYSTEMS_SPEC.md` section 6); the figure to expect is about 2.1 A `[derived]` (25 W ÷ 12 V). The output fuse is 5 A, so a draw between 4.2 A and 5 A is a fail.
- **Record:** section 3 row B13; then `docs/overview/POLISH_NOTES.md` item 15.

### B14. Live vendor data: converter lead time, fuse prices, logic converter stock (items 12, 14 and 19)

- **Measure:** what the vendors list today. Nothing in this repository fetches vendor pages; a person reads each page and appends a row to the price verification log (`docs/parts/BOM.md` section 7, from `PRICE_LOG` in `bom/build_bom.py`).
- **Equipment:** a web browser.
- **Conditions:** TDK-Lambda i6A4W020A033V-001-R at Newark and OnlineComponents (lead time in weeks, stock); the Littelfuse ATO 3 A, 5 A and 15 A listings (the BOM carries "from" prices); the Pololu D36V28F5 page (product 3782) and the D24V50F5 page (product 2851) stock status, and the TI SN74LVC2G241 price and stock.
- **Pass:** there is no pass value; record the date, URL, outcome and price. A lead time above the 22–30 weeks in `docs/overview/POLISH_NOTES.md` item 12 is a schedule finding.
- **Record:** `docs/parts/BOM.md` section 7 (`PRICE_LOG` in `bom/build_bom.py`), then `docs/overview/POLISH_NOTES.md` items 12, 14 and 19.

### B15. 5 V logic rail (item 19)

- **Measure:** the logic converter output at the ESP32-S3 DevKitC-1 5 V pin.
- **Equipment:** multimeter; bench supply; a 1 A load or the DevKit with Wi-Fi on.
- **Conditions:** input 12.5 V, 14.4 V and 16.8 V; load 0 A and 1 A.
- **Pass:** 4.75–5.25 V `[derived]` (the 5 V ± 5 % in the BOM requirement, `docs/parts/BOM.md` section 3); the stand-in's own fixed ± 4 % tolerance is acceptable only for this pin (`docs/overview/POLISH_NOTES.md` item 19).
- **Record:** section 3 row B15; then `docs/overview/POLISH_NOTES.md` item 19.

### B16. STS bus A and B frame timing (item 22)

- **Measure:** the time on the wire of one SYNC WRITE on each Feetech bus.
- **Equipment:** logic analyzer (at least 8 MS/s) on the STS A and STS B TX pins (GPIO 17 and GPIO 4).
- **Conditions:** firmware writing goal positions to all IDs of each bus at 1 Mbps (the V0.8 write is TX-only).
- **Pass:** frame time at most 1.2 × the byte count × 10 bits ÷ 1 Mbps `[derived]`: bus A 106 bytes = 1.06 ms (limit 1.3 ms), bus B 309 bytes = 3.09 ms (limit 3.7 ms); one loop is 10 ms (`LOOP_PERIOD_MS = 10`), so each bus finishes inside the loop. The 1.2 factor is a proposed margin `[none]`.
- **Record:** section 3 row B16; then `docs/electrical/pinout.md` totals line and `docs/overview/POLISH_NOTES.md` item 22.

### B17. Dynamixel line: buffer, baud rate and cycle time (item 22)

- **Measure:** signal levels at the servo end of the data line, and the time of a write plus a read cycle for all 14 servos.
- **Equipment:** oscilloscope (at least 100 MHz) and logic analyzer on DXL_TX, DXL_RX, DXL_DIR and the servo data line; the half-duplex bus buffer (TI SN74LVC2G241 at 3.3 V, `docs/electrical/pinout.md` "Dynamixel line buffer") and a 3.3 V-to-5 V level shifter in case the buffer fails.
- **Conditions:** 1,000,000 baud (the call logged in `docs/DECISIONS.md`); Protocol 2.0 on all 14 servos (the MX-64AT flashed to MX(2.0) firmware); a sync write of goal position and a sync read of present position, with the Return Delay Time set to 0 and then left at its default.
- **Pass:** with the buffer at 3.3 V the data line high level is about 3.3 V `[derived]` (ROBOTIS states 5 V logic for the XL430 and says its circuit is for 5 V or 5 V-tolerant MCUs, e-Manual XL430-W250, but gives no numeric thresholds in the pages read, so there is no source for the servo's high threshold): record the high level at the servo end; pass is 1,000 consecutive pings answered without error at 1,000,000 baud and a rise time at most 100 ns, 10 % of the 1 µs bit `[none]`; if either fails, fit the level shifter and require a high level of at least 4.5 V `[none]`; DXL_DIR low (receive) during reset; write frame 84 bytes = 0.84 ms and read 238 bytes (request 28 plus 14 replies of 15) = 2.38 ms, so write plus read is 3.22 ms with return delay 0 `[derived]` (estimate); with the default return delay of 250 (500 µs per reply, ROBOTIS control table) the 14 replies add 7 ms and the cycle is 10.22 ms, over the 10 ms loop; the measured write-plus-read cycle must be at most 10 ms, which in practice needs return delay 0.
- **Record:** section 3 row B17; then `docs/electrical/pinout.md` protocol-locks paragraph, `docs/build/BUILDERS_GUIDE.md` gate 4, `docs/overview/POLISH_NOTES.md` item 22.

### B18. Pins on a real DevKitC-1 N8R8 (item 22)

- **Measure:** the pin states from reset release through firmware start, and a boot with every line connected.
- **Equipment:** ESP32-S3-DevKitC-1-N8R8, oscilloscope or logic analyzer on GPIO 5, 7, 12 and 18, the three UARTs wired as in `docs/electrical/pinout.md`, 10 kΩ pull-down resistors to ground on those four pins.
- **Conditions:** power the board from the 5 V pin; press reset; record 2 seconds.
- **Pass:** the board boots and starts the firmware with all 13 pin rows wired; GPIO 5 (SERVO_ENABLE) at most 0.3 V `[none]` from reset until the firmware raises it; GPIO 7, 12 and 18 (direction pins) low until the first packet. The datasheet lists no pull-up or pull-down on these pins at reset (`ESP32-S3 Series Datasheet v2.2`, Table 2-1 Pin Overview, "At Reset" column), so the external pull-downs are what hold them low `[doc]`. After the console move to native USB (`docs/overview/SYSTEMS_SPEC.md` section 14 item o, a firmware change not yet made) the console is on GPIO 19 and 20 and GPIO 43 and 44 are not used for it.
- **Record:** section 3 row B18; then `docs/electrical/pinout.md` verification section and `docs/overview/POLISH_NOTES.md` item 22.

### B19. Hand spool calibration: zero, direction, spool ratio, coupling and sheath signs (hands, `docs/mechanical/HANDS.md`)

- **Measure:** for each of the 15 finger servos of one hand, the servo count at joint 0° (`zero_count`), the count direction of flexion (`dir`), the spool degrees per joint degree (`k`), the sign of the distal-joint coupling and the sign of the sheath compensation.
- **Equipment:** one printed hand (`cad/finger_joint.scad`, `cad/palm.scad`) with its tendon loops and stepped spools fitted, the 15 STS3032 on a 6.0 V bench supply with a current limit, a serial adapter or the module's own feedback read for present position, a goniometer or a photographed protractor (1° resolution), a ruler for the sheath bend.
- **Conditions:** 6.0 V; torque off for the zero and direction readings; each joint moved by hand to 0°, then to three angles inside its ROM; for coupling, one distal servo held at a fixed count while the proximal joint moves through its ROM; for the sheath sign, the B4 setup with the sheath bent through the elbow and wrist angles.
- **Pass:** every joint repeats its zero within 8 counts (0.7°) `[none]` over five trials; three-point linearity of count against joint angle within 2° `[none]`; `k` within 15 % of the design ratio `[derived]` (finger MCP 0.7856, PIP 0.7517, DIP 0.6519, thumb CMC 1.0008, MCP 0.7471, IP 0.7978, from `docs/sim/SIM_RESULTS.md` section 5 on a 5 mm spool; a result outside 15 % means the stepped-spool ratio differs and the measured value is used); the measured distal drag matches the magnitude in `docs/mechanical/HANDS.md` section 3 within 30 % `[none]` and gives a sign for `coupling_sign`. The sheath sign is the one that reduces the B4 lost motion `[doc]` (`firmware/NOTES.md`).
- **Record:** section 3 row B19; then the values into a `HandCalibration` with `valid = true`, `docs/mechanical/HANDS.md` and `docs/overview/POLISH_NOTES.md` item 27 (stepped spool ratios).

### B20. Hand free-motion load, lag and current availability (hands, `docs/mechanical/HANDS.md`)

- **Measure:** during unloaded closing and opening at the planned speeds, each joint's present load (0x3C), lag between commanded and present position, and whether present current (0x45) reads a plausible value; then the same with a joint blocked by a fixed stop.
- **Equipment:** the calibrated hand of B19, the firmware logging `HandJointFeedback` at 10 ms, a fixed stop (a rigid peg) that blocks one joint at a known angle.
- **Conditions:** 6.0 V; `POWER` and `OPEN` grips at the default 0.5 s and at 1.0 s; ten repeats; torque limit 333; then the same grip against the stop; current read with `setUseCurrent(true)` for one servo.
- **Pass:** a contact threshold exists: `CONTACT_LOAD_PERMILLE` and `CONTACT_ERROR_COUNTS` can be set at least 1.5× above the largest free-motion load and lag measured and at least 2 samples below the blocked-joint values `[none]`; zero false contacts in the ten free repeats; present current, if used, reads within 25 % of the bench supply's current for the same servo `[none]` (else it stays off, `CURRENT_FEEDBACK_VERIFIED` stays false). The spec sheet gives 150 mA no-load running and 1.2 A stall at 6 V `[doc]` (STS3032-C001) as plausibility bounds. Also record whether the load saturates at the torque limit.
- **Record:** section 3 row B20; then `firmware/include/hand_config.h` contact constants and `docs/mechanical/HANDS.md` section 6.

### B21. Hand torque cap, stop-on-contact force and hold temperature (hands, `docs/mechanical/HANDS.md`)

- **Measure:** the fingertip force each digit produces at torque limits 100, 200, 333 and 500 (0.1 % units), the distance a finger travels into an object after first touch, and the servo temperature after 30 minutes of holding at the hold torque.
- **Equipment:** a force gauge or small load cell (0.05 N resolution, at least 20 N) on a fixture against the fingertip, a ruler or video for travel, K-type thermocouple taped to a servo case.
- **Conditions:** 6.0 V; fingertip force with the finger stalled against the cell; stop-on-contact with a 20 mm rigid cylinder at the `POWER` grip, ten repeats; 30 minutes holding at 250, room temperature recorded.
- **Pass:** force rises monotonically with the torque limit and at limit 333 stays at or below the force implied by the rated torque: 1.5 kg·cm through the joint's tendon offset `[derived]` (`docs/overview/SCALE.md`: 0.4 to 0.8 kg·cm at the joint after sheath loss); the finger stops within 3 samples (30 ms) of first touch and the extra travel is at most 10° at the joint `[none]`; temperature after 30 minutes at 250 at most 60 °C (the derate point `[none]`, the spec limit is 70 °C `[doc]`).
- **Record:** section 3 row B21; then `docs/mechanical/HANDS.md` section 6 and the torque constants in `firmware/include/hand_config.h`. A higher cap is Craig's decision (`docs/DECISIONS.md`).

### B22. Hand motion timing against the human data (hands, `docs/mechanical/HANDS.md`)

- **Measure:** the joint-angle traces of a free closing and opening (feedback at 10 ms), the start order of the joints and fingers, the peak joint speed and the closing time.
- **Equipment:** the calibrated hand; the firmware log of present position; Li et al., "Finger Kinematics during Human Hand Grip and Release", Biomimetics 2023, 8(2):244, its supplementary Tables S5 to S12 (joint and finger sequences) and S3 to S4 (peak velocities).
- **Conditions:** `POWER` and `OPEN` at the default duration and at the fastest the speed limit allows; ten repeats.
- **Pass:** the order of motion matches the paper: closing PIP before DIP and MCP, thumb first and little finger last, opening DIP and MCP before PIP `[doc]`; the delay sizes of `HandMath::defaultSynergy()` are then tuned to the paper's table values (TBD until the tables are read; the current sizes are `[none]`); closing time in the human range 0.48 to 0.65 s `[doc]` (PMC2093960); the peak joint speeds are recorded against the human fast-grip values (long fingers 1110, 1394, 1260 deg/s for DIP, PIP, MCP) `[doc]`. The hand is expected to be 2 to 3 times slower than those (`docs/mechanical/HANDS.md` section 8); that is a finding for the human-baseline test, not a reason to raise the servo speed limit.
- **Record:** section 3 row B22; then `docs/mechanical/HANDS.md` section 5 and `firmware/include/hand_math.h`.

### B23. Hand grip checks: power, hook, pinch and hold (hands, `docs/mechanical/HANDS.md`)

- **Measure:** for each grip, whether the grasp is reported (`HOLDING`), whether the object is held for 60 s, and the lightest and heaviest test object held.
- **Equipment:** rigid cylinders of 15, 25 and 40 mm diameter, a 30 mm cube, a rigid hook handle, a thin card, a set of weights on a bag handle for the hook grip, a stopwatch.
- **Conditions:** 6.0 V; calibrated hand, B20 thresholds set; ten attempts per grip and object; hold 60 s each.
- **Pass:** `POWER` reports `HOLDING` and holds a 25 mm cylinder for 60 s in at least 9 of 10 attempts, `CLOSED_EMPTY` in free air in 10 of 10 `[none]`; `HOOK` holds a handle load of at least the weight the B21 force allows; `PINCH` is recorded as passed or failed on a 10 mm object between thumb and index, and the expected result is a failure because the thumb cannot oppose (`cad/palm.scad`, `docs/mechanical/HANDS.md` section 8); the failure is a known limit, not a defect. No object-weight pass value is invented: the held weights are recorded.
- **Record:** section 3 row B23; then `docs/mechanical/HANDS.md` section 8.

### B24. BMS, contactor, pack and E-stop switch (items 21 and 29)

- **6S update (2026-12-09, `docs/electrical/POWER_6S.md` section 8):** the packs are 6S (25.2 V full, 18.0 V cut): bench supply at 25.2 V instead of 16.8 V; pack voltage drop at the worst real 51.6 A and, on the 6S2P packs, at the 91.6 A bound for 2 s (on the 6S1P packs at 60 A only); the GV200 coil driver at 18.0–25.2 V; the E-stop switch DC rating at 25.2 V.

- **Measure:** (a) the voltage drop across the main path, battery B− through the main-feed sensor to the load side of the GV200 contactor (TinyBMS in contactor mode since 11:11 PM PT; its own switches are not in the path), at 20 A, 60 A and 100 A DC; (b) the TinyBMS protection thresholds as configured (charge cut, discharge cut, discharge overcurrent trip, short circuit) against the settings; (c) the contactor coil pick-up and hold current and the E-stop switch contact voltage drop and temperature at the 3.6 A pick-up; (d) the Nexus (L, HD) or Rapid pack (Panther if the L fallback is used) voltage sag and surface temperature at a held 100 A for 60 s; (e) the temperature of the XT150 re-termination of the Nexus QS8 lead at 100 A.
- **Equipment:** DC electronic load rated at least 120 A at 20 V (or a resistor bank), shunt or clamp meter with 0.1 A resolution, 4.5-digit multimeter, thermocouple or infrared thermometer, bench supply for the coil check, the TinyBMS configuration tool (Enepaq UART or Bluetooth).
- **Conditions:** the real pack, BMS, contactor, 125 A MEGA fuse (F0, ahead of K1) and 1/0 AWG main feed (Craig decided G-1, 2026-12-10 1:09 AM PT; was 2 AWG) in the final layout, a current-limited start (gate 1, E-stop test first); stop at 60 °C on any surface; never discharge below 12.0 V pack.
- **Pass:** (a) drop at 100 A of at most 0.25 V (2.5 mΩ, about 25 W) `[none]`: the contactor is 0.4 mΩ maximum `[doc]` Sensata GV200 datasheet, so the rest is the sensor, lugs and bus bars (a proposal figure); (b) the thresholds read back as set, with the overcurrent trip above the 120 A firmware fault bin `[none]` (TinyBMS factory values not read); (c) coil hold current 0.13 A at 12 V and 3.6 A for at most 75 ms at pick-up `[doc]` Sensata GV200 datasheet, switch drop at most 0.1 V and at most 20 °C rise `[none]`; (d) pack stays inside 12.5–16.8 V in use and below 60 °C at the surface `[none]`, current at least 137.6 A capability is a vendor claim for the hobby LiPo packs (180 A for the Nexus `[doc]` maker page); (e) at most 30 °C rise over ambient at 100 A `[none]`.
- **Record:** section 3 row B24; then `docs/overview/POLISH_NOTES.md` items 21 and 29, `docs/parts/BOM.md` notes for the BMS, contactor and pack rows, and `docs/overview/SYSTEMS_SPEC.md` section 5.

### B25. Leg pitch-chain sign and zero check: is the stance foot flat? (firmware `solveLegIK` ankle line; finding in `sim/mujoco/README.md`)

- **Why:** `firmware/src/main.cpp` `solveLegIK` sets `ankle = -(hip + knee)`. In its own math frame (alpha = atan2(x, -y); for x < 0, hip = alpha + beta, so hip is forward-positive; knee = acos(...) >= 0 is flexion, the opposite sense), the sole is level only for `ankle = hip - knee` (plantarflexion negative). The two differ by 2 x hip: at the S stance (-15, -212) mm the firmware commands -40.9° against -19.0° for a level sole (21.9° off); at M (-17.25, -246.9) mm it commands -31.9° against -16.0°. A per-servo sign or zero offset cannot absorb a 2 x hip term that changes with the target (it could only hide it at the one pose where the zeros were set). `degToCounts` applies no per-joint sign or offset, and the right leg receives the left leg's commands. This is a desk analysis; it needs this physical check.
- **Measure:** one leg on a jig (pelvis clamped, foot unloaded). Command the S stance (`STANCE_X_MM`, `STANCE_Y_MM`), then (-15, -200) mm and (-30, -212) mm. At each target measure with a digital inclinometer (a) the thigh angle from vertical, (b) the shank angle from vertical and (c) the sole angle from horizontal, and read back the present position of the hip pitch, knee and ankle pitch servos. Repeat on the other leg with the same commands. Then command (+5, -212) mm and note which way the knee bends.
- **Equipment:** leg jig or bench vise with a level reference, digital inclinometer (0.1°), Dynamixel Wizard or the Feetech debug tool for the position read-back, the V0.8 firmware or a test sketch that calls `solveLegIK` and `degToCounts`.
- **Conditions:** servo torque limited to 20 % of stall, one leg at a time, foot unloaded, horns mounted at their marked zero.
- **Pass:** (a) thigh within 1° of the IK hip angle and (b) shank within 1° of hip − knee (forward positive) `[none]`; (c) sole within 2° of horizontal at all three targets `[none]` (proposal: a level sole is the IK's stated intent; a sole error that grows with the hip angle, about 2 x hip, confirms the formula bug, a constant error is a zero offset); both legs move the same way in the sagittal plane (if the shared command moves the right leg the opposite way, a per-side sign is missing); the knee bends forward at x = +5 mm as at x = −5 mm (the `side` term in `solveLegIK` selects the backward-knee solution for x >= 0: a second finding).
- **Record:** section 3 row B25; then `sim/mujoco/README.md` (firmware finding) and the `firmware/src/main.cpp` owner. Proposed fix if confirmed (not applied): `ankle_rad = hip_rad - knee_rad` in this frame (equivalently `-(hip_rad + (-knee_rad))`), per-joint sign and zero constants for each servo, and no `side` flip of the knee solution.

### B26. Thumb opposition axis: range, clearance and true fingertip pinch (hands, `docs/mechanical/HANDS.md` section 10)

- **Measure:** the opposition angle at which the thumb first touches the palm or a straight finger, the angle at which the thumb pad meets the index pad, and whether the pinch holds a thin object between the thumb and index pads.
- **Equipment:** the printed palm with the opposition turret (`cad/thumb_opposition.scad`, turret and tendon routing TBD for the fabricator), the opposition STS3032 (ID 72 left, 73 right) on a 6.0 V bench supply with a current limit, a goniometer or photographed protractor (1 deg), a thin card and a 10 mm object.
- **Conditions:** 6.0 V; opposition moved slowly by hand with torque off, then by the servo through the hand module `PINCH` grip; fingers straight and fingers curled; five repeats.
- **Pass:** the servo reaches the commanded opposition angle within 3 deg `[none]` without touching the palm or a straight finger over the range used for `PINCH`; the thumb pad meets the index pad and holds the thin card in at least 9 of 10 attempts `[none]`. The AAOS abduction range of 70 deg `[doc]` (`cad/finger_joint.scad`) is the design range; if contact happens earlier, the measured angle replaces `PINCH_OPPOSITION_DEG`.
- **Record:** section 3 row B26; then `docs/mechanical/HANDS.md` section 10 and `firmware/include/hand_config.h` (`PINCH_OPPOSITION_DEG`).

### B27. Two-level battery current limit (Craig-decided 2026-12-09 11:00 PM PT; `docs/overview/SYSTEMS_SPEC.md` section 11)

- **6S update (2026-12-09, `docs/electrical/POWER_6S.md` section 8):** 6S thresholds: HD-S (Craig-approved 11:55 PM PT; S and M if their 6S1P packs are approved) 50 A sustained, never above 60 A, all steps at once above 60 A, latch if still above 60 A after step 3; HD-M, L, HD 1,200 W sustained computed from bus voltage × current (check at 18.0, 21.6 and 25.2 V), latch on a 100 ms bin above 95 A.

- **Measure:** time from overload to each shedding step, the per-servo limits written at each level, recovery timing, the fault latch, and the main-feed sensor reading against a reference shunt.
- **Equipment:** DC electronic load rated at least 130 A at 20 V on the bus bar (to add a known current beside the servos), reference shunt with 0.1 A resolution, the main-feed current sensor (part TBD), logging over USB, the real pack or a bench supply rated at least 130 A.
- **Conditions:** firmware with the limit implemented; the robot on a stand with the servos powered and holding a pose (about 37 A quiet-standing estimate); the load steps add current on top; stop at 60 °C on any surface; E-stop test first (gate 1).
- **Pass:** `[none]` (Craig's numbers, no datasheet basis): (a) sensor within ±2 % of the shunt from 10 to 120 A; (b) 90 A total for 60 s: no shedding; (c) 110 A for 1.5 s, then 40 A: no shedding; (d) 110 A held: level 1 at 2.0 ± 0.1 s, level 2 at 2.5 ± 0.1 s, level 3 at 3.0 ± 0.1 s if still over, limits read back at 50 / 30 / 70 / 85 % as specified, legs never below 85 %; (e) 102 A steady: shedding starts when the 10 s average reaches 100 A (about 9.7 s after the step from the 37 A standing draw), not before; (f) two 1.9 s peaks at 110 A separated by 0.5 s: the second triggers shedding (allowance not re-armed); (g) recovery: levels drop one per 2 s, legs first, after the average falls below 90 A and the bin below 95 A for 2 s; (h) a 125 A step for 150 ms: level 3 at once and the fault latched until the operator clears it (the 125 A fuse must not open: under 100 % of rating).
- **Record:** section 3 row B27; then `docs/overview/SYSTEMS_SPEC.md` section 11 and `firmware/NOTES.md`.

### B28. Knee controlled lowering on power loss (Craig 2026-12-09 10:57 PM PT; revised for the parent answers on the hip and ankle holds and the slow continuation to 135°; `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 14)

- **6S update (2026-12-09, `docs/electrical/POWER_6S.md` section 8):** 6S window: trigger 18.3 V, the bank must stay at or above 15.0 V (AK48 driver minimum) to the end of the lowering; log the AK45-10 DC current per phase to replace the torque ÷ 1.4 N·m/A upper estimate (`docs/mechanical/GAIT_GAP_PROPOSAL.md` 14.8a).

- **Measure:** time from the trigger to 90°, the 2 s hold, and from 90° to the 135° flexion stop; the knee angle against time (descent rates 30°/s and 10°/s); the reserve bank voltage at the trigger, at 90°, and at 135°; the knee current at 90° and at 135°; the hip and ankle servo currents during the lowering; whether the XH540-W150-T gearbox holds with torque off (back-driving torque); whether there is any free drop after the hold.
- **Equipment:** one robot or a leg test rig with the real leg branches (two hip/knee, two ankle) and the reserve bank (parts TBD), a bench supply with a switch to cut the bus, the angle and current read-back over the Dynamixel and STS lines, a logging oscilloscope on the bank, a spring scale or torque wrench for the torque-off back-drive test.
- **Conditions:** pack replaced by the bench supply at 12.8 to 16.8 V; legs loaded with the size's mass on a stand; bus cut by the switch (unplanned loss); stop at any servo temperature over 60 °C.
- **Pass:** phase 1 at 30 ± 5°/s and phase 2 at 10 ± 2°/s `[none]` (design choices, section 14.2); 90° reached in the section 14.3 phase-1 time per size (S 2.17, M 2.33, L 2.48, HD 2.52, HD-S 2.33, HD-M 2.47 s, ± 0.3 s) and 135° reached 6.5 s after 90° (± 0.5 s: 2 s hold + 4.5 s) `[derived]`; no drop of more than 2° in knee angle within 0.5 s after the hold ends `[none]`; the bank still above 11.5 V (or 10.0 V if the converters and servos are proven to it) when the knees reach 135° `[derived]`; knee current at 90° at most 3.4 A `[derived]` (4.73 N·m ÷ 1.449 N·m/A plus 40 mA). The hip and ankle currents and the torque-off back-drive torque are recorded and compared with the section 14.3 hold currents (4.17–5.26 A for the hips and ankles together).
- **Record:** section 3 row B28; then `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 14.3 (bank size) and the descent-rate limits.

### B29. Stage-2 spring release and re-arm (Craig 2026-12-09 10:59 PM PT; `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 15, `cad/knee_assist.scad`)

- **Measure:** the actuator force to open the gate under the stage-2 cord tension at the 100° release point, the release and re-arm angles, the knee torque before and after the release (the step), the seat-sensor reading, and the unpowered hold of the latched gate.
- **Equipment:** the printed keeper and gate, a cord with the real ferrule on the stage-2 spring, a spring scale or load cell on the gate (0.5 N resolution), the push actuator (part TBD), an angle read-out, a servo-side torque read-out.
- **Conditions:** M, L and HD in turn (HD-S and HD-M when built), the leg unloaded; release at 98° at no more than 10°/s; 1,000 release and re-arm cycles; the actuator disconnected for the unpowered hold.
- **Pass:** gate force at most the section 15.3 value for the size (M 17 N, L 50 N, HD 49 N, HD-S 12 N, HD-M 38 N, at an assumed μ of 0.2) `[derived]`; the latched gate carries the stage-2 tension with the actuator disconnected `[derived]`; release and re-arm both complete in all 1,000 cycles `[none]`; the unloaded hold at 135° is at most the stage-1 torque, 0.43 N·m `[doc]` (`docs/mechanical/GAIT_GAP_PROPOSAL.md` section 9.4 and the size-ladder table).
- **Supported-posture gate (Craig: the release is allowed only in supported postures):** with the firmware's stage-2 gate (`docs/overview/SYSTEMS_SPEC.md` 16.7a), send a release request (m) with the leg unsupported (standing free), (n) supported (kneeling / sitting, weight on the ground or seat) below 98°, (o) supported at 98°, and (p) supported during a controlled lowering; then (q) remove the support while RELEASED.
- **Pass (supported-posture gate):** (m), (n), (p) refused, gate stays ARMED, commanded flexion at most 100° `[derived]`; (o) RELEASING, then RELEASED on the gate-open confirmation; (q) re-armed, command limit 100° `[derived]`.
- **Record:** section 3 row B29; then `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 15.
### B30. Kill switch as a controlled stop, watchdog, service disconnect and bank discharge (Craig 2026-12-09 11:23 PM PT; `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 14.4, `docs/overview/SYSTEMS_SPEC.md` section 8)

- **6S update (2026-12-09, `docs/electrical/POWER_6S.md` section 8):** 6S bank discharge from 25.2 V (10S string about 11.1 kJ): bleed about 10.6 Ω for 10 min, service discharge about 1.06 Ω for 60 s (about 600 W peak); below 5 V in both.

- **Measure:** on a kill-switch press, the time until the non-leg branches (SBC, arms, hands, head, 6 V toe/arm) are dead and the time until the leg branches are dead; whether the legs run the lowering (angle against time as in B28); the time of the watchdog full cut; on the service disconnect, the time until every branch and the reserve bank are dead; the bank voltage against time while it discharges.
- **Equipment:** the robot or a power-distribution rig with the kill switch, the non-leg and leg contactors, the watchdog timer, the service disconnect and the discharge resistors (parts TBD), voltage probes on each branch and on the bank, a timer or oscilloscope.
- **Conditions:** bench supply in place of the pack, 12.8–16.8 V; legs loaded with the size's mass on a stand; three repeats of each action; the bank charged to 16.8 V before the discharge checks.
- **Pass:** every non-leg rail below 10 % of its nominal voltage within **50 ms** of the press `[derived]` (E2 of `docs/overview/SAFETY.md` section 9.2: the wrist travel at no-load speed stays under one link length; was 0.1 s); the legs lower as in B28 and are dead after reaching 135° `[derived]`; the watchdog forces the full cut at 15 ± 1 s from the press even if the lowering firmware is stopped on purpose `[none]` (15 s is Jade's call, section 14.4); the service disconnect removes all power, bank included, within **50 ms** `[derived]` (E6 of `docs/overview/SAFETY.md` section 9.2; was 0.1 s); the bank falls below 5 V within 60 s with the switched discharge resistor and within 10 min with the permanent bleeder `[derived]` (section 14.4 discharge spec).
- **Record:** section 3 row B30; then `docs/overview/SYSTEMS_SPEC.md` section 8 and `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 14.4.

### B31. BMS trip opens the contactor: coil driver, clamp and balancing (Craig-decided 2026-12-09 11:11 PM PT; `docs/overview/SYSTEMS_SPEC.md` section 5, "BMS change")

- **6S update (2026-12-09, `docs/electrical/POWER_6S.md` section 8):** TinyBMS at 6 cells: charge cut 4.20 V per cell (25.2 V), discharge cut 3.0 V per cell (18.0 V, not lower: 15.0 V is the AK48 minimum), overcurrent trip above 95 A (above 60 A at HD-S, S and M); also check the converters at 18.0 and 25.2 V in, the knee-feed 15 A fuses, the AK45-10 input voltage during a hard deceleration at full charge (regeneration against the 28 V driver maximum), and the B6neo LiPo program (4.20 V per cell) on the P50B packs.

- **Measure:** for each trip condition, the time from the event to the GV200 contactor opening and the load current at that moment; the coil driver's drive, hold current and turn-off voltage spike; the E-stop independence; the cell-balancing result at the end of a charge.
- **Equipment:** bench supply and cell simulator (or four bench supplies) for the TinyBMS cell inputs, decade resistor for the temperature inputs, DC electronic load rated at least 130 A at 20 V, oscilloscope with a current probe on the coil and a differential probe across the driver, auxiliary contact or continuity logger on the contactor, the TinyBMS configuration tool, the real coil driver (part TBD) and E-stop switch.
- **Conditions:** the real pack or a bench supply at 16.8 V, TinyBMS configured as in section 5, GV200 contactor and coil driver in the final wiring, 125 A MEGA fuse in series, robot unpowered (no servos); stop at 60 °C on any surface; E-stop test first (gate 1).
- **Pass:** `[none]` (no datasheet basis for the times; Craig has set none): (a) cell overvoltage (4.20 V plus the set margin on one cell) on charge opens the contactor within 1 s of the configured delay; (b) a cell below 3.0 V opens it within 1 s of its delay; (c) over-temperature (decade box at the set NTC value) and under-temperature on charge open it; (d) load current stepped to the set overcurrent trip (above 120 A) opens it at that current plus the set delay, and the 125 A fuse does not open first at the trip setting; (e) BMS powered off or its output released: contactor open within 100 ms `[doc]` coil drop-out near 6.5 V, Sensata GV200 datasheet; (f) with the BMS still asserting, the kill-switch full cut (at the end of the lowering or at the 15 s watchdog, B30) and the service disconnect each open the contactor within 100 ms of the cut command; (g) coil driver: pick-up 3.6 A for at most 75 ms and hold current 0.13 A at 12 V `[doc]` Sensata GV200 datasheet, turn-off spike across the driver at most the driver's rating and at most 36 V on the coil `[doc]`; (h) after a full 5 A charge, cell spread at the end of charge and the balancing time at 150 mA, logged to replace the estimate in section 5.
- **Record:** section 3 row B31; then `docs/overview/SYSTEMS_SPEC.md` section 5 and `docs/parts/BOM.md` notes for the TinyBMS and coil driver rows.

### B32. AK45-10 knee CAN bring-up and thermal fit (Craig-approved AK45-10 knees, 2026-12-09 11:37 PM PT; `docs/overview/SYSTEMS_SPEC.md` section 16, `firmware/include/knee_ak45_config.h`)

- **Measure:** (a) CAN_H to CAN_L resistance with the power off, with and without the external terminators (does the AK48-2405 carry one?); (b) with the drivers set to periodic feedback at 500 Hz in CubeMars Tool, whether 0x29 frames arrive in MIT mode and at what rate, and the bus load on a CAN-decoding oscilloscope; (c) the MIT decode: command known positions, speeds, Kp, Kd and torques and compare the motion and read-back, to confirm the AK45-10 position range (±12.56 rad from the SW manual's parameter table), Kp 0–500 and Kd 0–5, whether the 0x29 position is output-shaft degrees, and the torque per amp at the output with a torque arm (SW 1.1286 N·m/A against PP 0.127 × 10); (d) which sensor the 0x29 temperature byte reports (compare it with the tool's MOSFET and motor temperatures and a thermocouple on the motor can); (e) what a driver does when the commands stop (hold, coast or fault, and after how long); (f) the calibration: the read-back at knee flexion 0 and the sign per knee, written into the calibration the firmware loads; (g) the fault paths: unplug the bus, unpower one driver, force bus-off (short CAN_H to CAN_L briefly through a resistor), and the driver error codes at 15 V under-voltage; (h) the thermal fit: hold the rated 2.5 N·m and then the 5 A peak against a torque arm, logging the 0x29 temperature, Iq and a stator thermocouple at 1 Hz until steady, then cooling with no current; fit ΔT_rated and τ of the model; (i) the operator-requested controlled lowering of B28 (it keeps the caps; the other triggers are lifted, step (l)) on the AK45 knees with the size's mass on a stand, to the 135° end (Craig, 2026-12-10 12:13 AM PT), with the heat throttle and shed cap active: once cool, once with the winding estimate held above 85 °C, and once at shed level 3, recording where the knee stops following the profile; (j) the kill sense (GPIO 15) and power sense (GPIO 21): pull each LOW, and unplug each sense wire, with the knees running; (k) the driver command timeout (Craig, 2026-12-10 12:23 AM PT: a CAN loss of one knee lowered only that knee; **Craig's decision 2026-12-10 1:46 AM PT: both knees lower, in sync**, so also log the healthy knee's angle against the silent knee's and the side-to-side difference through the lowering): with the knee holding a load on the torque arm in MIT mode, stop sending MIT frames and log the output torque and angle against time until the driver changes state, and read any timeout setting in CubeMars Tool; repeat with the CAN_H/CAN_L pair of one driver disconnected; (l) the lifted window (Craig, 2026-12-10 12:23 AM PT for power loss; extended at 12:42 AM PT to kill, BMS-trip, over-temperature and one-knee CAN-loss lowerings): repeat for each of those triggers (and confirm an operator-requested lowering stays capped): a lowering on the leg rig at shed level 3 with the winding estimate held above 90 °C, logging the torque cap telemetry, the knee angle against the profile, the knee DC current and the 0x29 temperature through the window (30° to 135°).
- **Equipment:** two AK45-10 V3.0 with AK48-2405-2D-A2 drivers, an R-link and CubeMars Tool, an ESP32-S3-DevKitC-1 with the CAN transceiver (part TBD, fabricator) on GPIO 13 / 14, two 120 Ω terminators, a 6S bench supply 18.0–25.2 V with a current limit, a multimeter, an oscilloscope with CAN decoding, a torque arm and spring scale (0.05 N·m resolution), a K-type thermocouple logger, a leg test rig for step (i).
- **Conditions:** actuators clamped to the bench, unloaded for (a)–(g), then loaded for (h) and (i); 25.2 V and 18.0 V supply; room ambient recorded; stop at a driver temperature of 90 °C or a thermocouple reading of 90 °C; E-stop test first (gate 1).
- **Pass:** (a) about 60 Ω with both terminators in place `[derived]` (two 120 Ω in parallel), within ±10 % `[none]`; (b) 0x29 frames in MIT mode at 500 ± 50 Hz `[none]` and bus load under 25 % `[derived]` (16–19 % estimate, section 16.2); (c) decoded positions within 0.5° and torques within 10 % of the command `[none]`; (d), (e) recorded, no pass value `[none]`; (f) read-back at the 0° and 135° hard stops within 1° of the calibration `[none]`; (g) the lowering starts within 60 ms of the last feedback frame `[derived]` (the 50 ms timeout plus one 10 ms period), the error codes match PM 4.3.1 `[doc]`; (h) the fitted model tracks the measured stator temperature within 3 K over the whole log `[none]`, the fast part's gain and time constant are within 30 % of the 22.8 K and 70.5 s taken from `docs/thermal/KNEE_THERMAL.md` `[none]` (else refit them and record the new values in `docs/thermal/KNEE_THERMAL.md` section 4); the rated 2.5 N·m hold is recorded up to the 90 °C stop, no pass value (CubeMars's own 2.5 N·m curve reaches 100.3 °C at 22.4 min, `docs/thermal/KNEE_THERMAL.md`); (i) the cool run as B28, with the profile times of section 16.7 ± 0.3 s `[derived]` and the cut within 0.5 s of the profile end `[none]`; the hot and shed-level-3 runs recorded, no pass value (kill, BMS and operator lowerings keep the caps); (j) the lowering starts within 50 ms of the LOW level or the unplugged wire `[derived]` (30 ms debounce plus two 10 ms periods); (k) recorded, no pass value `[none]` (the timeout behaviour decides the one-knee CAN-loss risk in `docs/overview/SYSTEMS_SPEC.md` 16.4); (l) the logged cap equals 7.0 N·m from the 30° profile setpoint to the cut `[derived]` (the lifted window, section 16.7), and the knee follows the profile to 135° within 3° `[none]`. The same for the kill, BMS-trip, over-temperature and one-knee CAN-loss triggers, and the cap stays at the throttle and shed values in the operator-requested lowering `[derived]`.
- **Added 2026-12-10, 12:42 AM PT (Craig's decision; same equipment and conditions as above):** **(q)** rest-before-fault ordering: hold one knee at a one-leg-stance load (about 3.0 N·m and about 1.9 N·m) until the NTC reaches 80 °C and log the time from the rest request to the NTC reaching 83 °C and the torque after the rest hand-off (10°/s to the stage-1 spring stance). **Pass `[derived]`:** the knee is in the rest window before 83 °C every time; with the 3.0 N·m load the gap is at least 20 s (the model says 21–32 s); the hand-off ends under the fault trigger. **(r)** hot-start lowering end temperature: with the knee heated to an NTC of 83 °C (heater or a held load; for this step the 90 °C stop condition above is replaced by an abort at an NTC or driver-board reading of 100 °C), trigger each lowering (the 83 °C over-temperature fault, then kill, BMS trip and power loss) on the leg rig at the size's mass, with shed level 3, and log the NTC, the housing temperature and the driver's own error codes through the whole profile to 135°. Also read the driver's own over-temperature thresholds (error codes 1 and 6) from the CubeMars Tool or the manual. **Pass `[derived]`:** the end NTC is at most 97 °C at every trigger (the model's worst case is 95.5 °C at M; 96.6 °C in its upper bound), the knee follows the profile to 135° within 3° `[none]`, and no driver error code appears before the end.
- **Record:** section 3 row B32; then `firmware/include/knee_ak45_config.h` (MIT ranges, the thresholds of section 16.5, `PIN_KILL_SENSE` / `PIN_POWER_SENSE`, the lifted-window bounds `LIFT_START_DEG` / `LIFT_MAX_NM` / `LIFT_TIME_CAP_MS`, `KT_MIT_NM_PER_A`, `TH_DT_RATED_K`, `TH_TAU_S`, gains, `OUTPUT_PER_KNEE_DEG`), the calibration, and `docs/overview/SYSTEMS_SPEC.md` section 16.

### B33. Joint stop angles: bumper and rigid contact (`docs/mechanical/JOINT_STOPS.md` sections 3.1 and 4)

- **Measure:** at each of the 12 joints, both directions, the joint angle at first pad contact and at rigid contact (dowel on the fence face), and the bare-frame and skin-on gap at the rigid stop.
- **Equipment:** the assembled limb with `cad/joint_stops.scad` ring, plate and pads fitted; digital protractor or the servo's own encoder read at 0.1°; feeler gauges 0.5 mm and up; the skin fitted for the skin-on check.
- **Conditions:** servo torque off, joint moved by hand slowly; the other joints at zero; at the size built.
- **Pass:** `[none]` (no basis beyond this document's estimates; Craig has set none): bumper contact within ±1° of the section 3.1 bumper value and rigid contact within ±1° of the hard value; bare gap at least 0.5 mm at the rigid stop (`docs/overview/DIMENSION_SHEET.md` section 4a); skins compressed no more than half at the soft limit.
- **Record:** section 3 row B33; then the measured angles into `docs/mechanical/joint_stops/joint_stops_<size>.json` (regenerate the tables with `python3 sim/joint_stops.py --doc`).

### B34. Joint stop impact and pad durability (`docs/mechanical/JOINT_STOPS.md` section 3.3)

- **Measure:** peak dowel force into the fence (or joint torque from the servo current) when the joint is driven into its rigid stop (a) at stall torque and slow speed and (b) at the capped approach speed (30 % of no-load) from 10° before the soft limit; pad thickness and compression set after 1000 such hits; any crack or creep in the ring and plate.
- **Equipment:** the limb on a bench fixture, a load cell or force sensor behind the fence (or current logging at 1 kHz with the servo torque constant), caliper, the firmware with the soft limits disabled for the test only.
- **Conditions:** hip pitch, shoulder pitch and shoulder roll first (largest run-away loads in section 3.3), then the others; room temperature; a guard around the limb.
- **Pass:** `[none]` for the force values (estimates only): no fracture, no permanent fence or dowel deformation, pad compression set at most 10 % of its thickness after 1000 hits `[none]`, stop angle moved by at most 1° after the run. Record the measured peak force against the section 3.3 estimate.
- **Record:** section 3 row B34; then section 3.3 and the "For the fabricator" pad pick.

### B35. Clearance sweep with skin, including the squat and the coupled poses (`docs/mechanical/JOINT_STOPS.md` sections 2 and 3.2)

- **Measure:** the angle of first bare contact and first skin contact for hip flexion (straight leg, knee 90°, knee 135°; thigh against the relieved front-bottom edge of the pelvis bay), hip adduction against the other leg (AK45-10 knee blocks), shoulder adduction against the torso at shoulder pitch 0, elbow flexion, wrist flexion and deviation, neck flexion and extension (head against the bay top and the shoulder line with the raised neck); the gap at roll 0 of the hanging upper arm (moved-out shoulder pivot); the gap between the two knee blocks at hip roll 0 and with both hips yawed to their hard stops; the hip relief size and the clearance between its inner face and the bay contents.
- **Equipment:** assembled robot with skin, feeler gauges, protractor or encoders, camera.
- **Conditions:** servo torque off, joints moved by hand; at the size built.
- **Pass:** `[none]`: each contact angle within ±3° of the section 3.1 or 3.2 estimate; any larger difference reopens the layout ESTIMATES in section 2. Hanging-arm gap at roll 0 at least 2 × skin + 1.0 mm bare (7.0 / 11.0 mm, Craig's 2026-12-10 decision with Jade's 1.0 mm); hip relief inner face at least 0.5 mm from every content box; neck flexion and extension reach 45° without the skins passing half compression (Craig's 2026-12-10 decisions, `docs/mechanical/JOINT_STOPS.md` section 2a).
- **Record:** section 3 row B35; then `docs/mechanical/joint_stops/joint_stops_<size>.json` and the design questions in `docs/mechanical/JOINT_STOPS.md` section 5.

### B36. Firmware soft limits, approach cap and coupled limits (`docs/mechanical/JOINT_STOPS.md` section 3.4)

- **Measure:** the angle at which each joint stops when commanded past its soft limit; the joint speed in the last 10° before it; whether the coupled limits (hip adduction against the other leg, shoulder roll against the torso) hold in the poses of section 3.2.
- **Equipment:** the robot on its stand, the firmware with the section 3.4 table, encoder logging at 100 Hz or more.
- **Conditions:** each joint commanded to its soft limit plus 10° at full speed; other joints at zero, then in the coupled poses.
- **Pass:** `[none]`: stops within 0.5° of the soft limit and never touches the pad; speed at most 30 % of no-load in the approach zone; no coupled-limit pose makes contact.
- **Record:** section 3 row B36; then `firmware/include/joint_limits.h` (regenerate with `python3 sim/joint_stops.py --firmware` after updating the JSON) once the firmware includes and enforces it.

### B37. K1: knee skin surface against Craig's 41 °C cap (Craig 2026-12-10 12:10 AM PT; `docs/thermal/KNEE_THERMAL.md` section 7, `docs/thermal/SKIN_SURFACE_MODEL.md`)

- **Measure:** the outside skin surface temperature over one AK45-10 knee, the air inside the skin, the housing and the driver's NTC (read over CAN, 0x29), against time and holding torque. (a) **K3, first:** the thermal conductivity of a cast 3 mm Dragon Skin 10 slab (heat flux and temperature drop across it; the 0.2 W/(m·K) of the model is generic and unsourced). (b) **K1:** the standing hold, from a 25 °C soak, at the stance torques of the decided springs (0.30–0.32 N·m at M, HD-M, L and HD with a 1.15 N·m stage 1, 0.45–0.49 N·m at HD-S and S with 0.95 N·m) and at Craig's heavier readings of 0.56 and 0.76 N·m, and the no-spring 1.7 N·m, until flat or until the skin surface reaches 41 °C. (c) **Walking duty:** the walking RMS torque of `docs/thermal/KNEE_THERMAL.md` table E (2.4–2.5 N·m) until the skin surface reaches 41 °C; the minutes taken and the NTC reading at that moment. (d) **One-leg stance:** 1.8–2.0 N·m (the knee block's 1.77–1.97) until 41 °C, then 10 minutes of rest with the log running. (e) **K2:** repeat (b) to (d) in a 30 °C room with the O2 aluminium rear plate and sleeve fitted and not fitted. (f) **K5:** both knees under the skin in a 30 minute scene.
- **Equipment:** one AK45-10 V3.0 with its AK48-2405-2D-A2 driver in a real printed cup, plate and a skin sample at the real thickness, a CAN reader for the NTC, K-type thermocouples (housing, in-skin air, outside surface at the end, the side and near a seam, room), a logger at 1 Hz or faster, a torque arm or a dummy load that holds the torque, a conductivity rig for (a) (hot plate, heat-flux sensor, two thermocouples), a 30 °C enclosure for (e).
- **Conditions:** 25 °C soak, still room air, skin as worn, stop at a surface reading of 41 °C, a driver temperature of 90 °C or a thermocouple reading of 90 °C, whichever first; 21.6 V supply for the knee; room temperature logged.
- **Pass:** (a) recorded, no pass value `[none]`; (b) the surface stays at or below 41 °C at every size's standing hold `[doc]` (Craig, 41 °C), and the fitted skin factor is within 3.3 ± 1.0 `[derived]` (`docs/thermal/KNEE_THERMAL.md` section 7); (c) the time to 41 °C is at least 4.5 min `[derived]` (the model's 4.5–10 min) and the NTC reading at that moment is recorded to replace the 45 / 50 °C tiers `[none]`; (d) the surface is at most 41 °C 10 minutes after the hold ends `[doc]`; (e) the plate's worth is recorded against the model's 0.8–1.2 W `[none]`; (f) the surface stays at or below 41 °C for the whole scene `[doc]` or the walking-time limit is recorded `[none]`.
- **Record:** section 3 row B37; then `docs/thermal/KNEE_THERMAL.md` (skin factor, conductivity, the real NTC tiers, the walking-time limit) and the firmware job's thresholds (`firmware/`, owned by that job; not edited here).

### B38. Harness and interconnect checks (`docs/electrical/ELECTRONICS.md`; wire list `hardware/schematics/harness_wirelist.csv`)

- **Measure:** (a) continuity and isolation of every conductor in the wire list, both ends, against its label, with the harness out of the robot (insulation resistance at 50 V between every positive net and `-B`); (b) each limb hub powered alone with no servo fitted: the voltage at every socket and the hub's voltage band (the ankle hub at 11.5 V, the toe, arm, hand and head hubs at 6.0 V); (c) the USB link: SBC powered, logic converter off, the DevKitC-1 5 V net voltage; then whether the S3 enumerates over the no-VBUS cable; (d) KILL_SENSE and POWER_SENSE: ramp a bench supply on +B and on PACK+ from 25.2 V down to 0 V and back, recording the falling and rising switch points and the GPIO level (3.3 V scope probe), then unplug each sense pair with the input HIGH; (e) POWER_SENSE with the bank below and above 18.3 V; (f) LEG_CUT: reset the ESP32 100 times and power-cycle it 20 times with K3 closed, logging K3's coil current; then drive LEG_CUT HIGH for 10 ms and for 30 ms; (g) the safety-board watchdog: open K1 and time K3's drop-out; (h) the voltage drop on the longest branch at its bound (one hand-pack pair at 19.2 A, one ankle pair at 8.4 A) at the largest size's run length; (i) the pack-voltage dip under the 51.6 A worst real peak at a nearly empty pack (18.5 V rest), and whether POWER_SENSE drops; (j) eye LED PWM, fan switch and tach, and both IR receivers against a modulated bench emitter.
- **Equipment:** the built harness of one size and its wire list, a multimeter, an insulation tester with a 50 V range, a 0–30 V bench supply with a current limit, a 20 A electronic load, an oscilloscope, a USB host (the SBC), a stopwatch or logger for (g), an IR emitter at the dock carrier (TBD).
- **Conditions:** no servos, knees or pack connected for (a)–(h) except as stated; (i) on the real pack in the robot, knees on the bench stand; room ambient recorded.
- **Pass:** (a) every conductor continuous end to end with matching labels and ≥ 10 MΩ to `-B` `[none]`; (b) every socket within the hub's band (11.5 V ± 4 % or 6.0 V ± 4 % `[doc]`, the stand-in converter's ±4 % output tolerance in `docs/overview/SYSTEMS_SPEC.md` section 11) and the voltage band label matching `[none]`; (c) the 5 V net stays below 0.5 V with the logic converter off `[none]` and the S3 enumerates (else fit the isolation diode, `docs/electrical/ELECTRONICS.md` section 8); (d) KILL_SENSE LOW below 12 V and HIGH above 15 V on +B, POWER_SENSE switching at 18.3 V ± 1 % falling with ≥ 0.5 V hysteresis `[derived]` (`docs/electrical/ELECTRONICS.md` section 6), each GPIO ≥ 3.0 V when HIGH `[none]`, and LOW when its pair is unplugged `[derived]`; (e) POWER_SENSE LOW whenever the bank is below 18.3 V `[derived]`; (f) K3 never drops in the 120 resets and power cycles, does not latch at 10 ms and does latch at 30 ms `[derived]` (the 20 ms qualification); (g) K3 drops at 15 ± 1 s `[doc]` (the 15 s watchdog, `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 14.4, a Jade's call for Craig's review; the ± 1 s is `[none]`); (h) the drop within the section 11 table value + 50 % `[none]`; (i) recorded, no pass value `[none]`; (j) each output works and each receiver reports the emitter, recorded `[none]`.
- **Record:** section 3 row B38; then `docs/electrical/ELECTRONICS.md` (measured run lengths per size, thresholds, the USB result) and `hardware/schematics/gen_interconnect.py` (run lengths, so the tables regenerate).

### B39. Full-robot E-stop: contactor timing, rail decay, leg hold-up, lowering and the watchdog (`docs/overview/SAFETY.md` section 9; Jade's call for Craig's review, 2026-12-10)

- **Measure:** with time zero at the instant the kill-switch contact begins to open (scope probe on the switch contacts): (E1) the time until the main contacts of the non-leg group contactor open; (E2) the time until every non-leg servo rail (the arm 12 V branches, the hand, toes-and-arm and head 6 V branches, the SBC branch) is below 10 % of its nominal voltage; (E3) the leg-branch voltages from time zero to the end of the lowering: the longest gap in leg supply, the lowest knee-driver input voltage and the lowest leg-converter input voltage; (E4) the time to the first lowering frame on the CAN bus; (E5) the time until both knees read 135° ± 3° and the leg-branch contactor opens, and whether that was the knees reaching 135° or the 15 s watchdog; (E6) on the service disconnect: the time until every branch and the reserve bank are dead, and the bank voltage against time; (E7) all of the above again with the MCU and SBC powered but stopped on purpose, and with them unpowered.
- **Equipment:** the robot on the gantry or the power-distribution rig of B30 with the legs loaded (the size's mass on a stand), the kill switch, the non-leg and leg contactors, the reserve bank, the watchdog timer and the service disconnect (parts TBD), a 4-channel scope or logger at 1 kHz or faster with isolated probes (one on the switch, one on a non-leg rail, one on a leg-converter input, one on the bank or a knee-driver input), a CAN sniffer on the knee bus, an encoder or the knee read-back log, a stopwatch for the watchdog.
- **Conditions:** bench supply or the pack at 18.0 V and again at 25.2 V; the knees holding the stance; arms and hands commanded to move at full speed at time zero (so E2 is measured with the servos running); 5 presses per condition at each of S, M and HD where the robot exists (every size at the end); the gantry slack set to 25 mm (`docs/overview/SAFETY.md` section 7); the clear zone kept. Run this test only after B28, B30 and B32 pass.
- **Pass:** E1: at most 25 ms `[derived]` (the EV100 group contactor's 10 ms release time, `docs/overview/SAFETY.md` section 9.2) and the GV200 main contacts open at most 12 ms after their coil drops `[doc]` (Sensata sheet; the PWM "M" coil is measured here). E2: every non-leg rail below 10 % within 50 ms `[derived]` (the wrist travel at no-load speed stays under one link length, 69–90 mm against 110–143 mm). E3: the leg supply never interrupted for more than 10 ms `[derived]` (0.49 mm of free fall), the knee driver input never below 15.0 V `[doc]` and the leg converter input never below 10 V `[doc]`. E4: first lowering frame at most 50 ms after time zero `[derived]` (30 ms debounce + 10 ms loop + 10 ms CAN). E5: both knees at 135° ± 3° with torque off and the leg contactor open within the planned lowering time plus 0.55 s `[derived]` (S 9.22, HD-S 9.38, M 9.38, HD-M 9.52, L 9.53, HD 9.57 s), **ended by the knees reaching 135°, not by the watchdog**; the watchdog itself, with the lowering firmware stopped on purpose, cuts at 15 ± 1 s `[none]`. E6: every branch and the bank dead within 50 ms `[derived]` and the bank below 5 V within 60 s `[derived]`. E7: E1 to E5 hold with the firmware stopped and with it unpowered, except E4 and the lowering, which need it: with it unpowered the legs go to the watchdog cut and the lowering is replaced by the hardware sequence of `docs/overview/SYSTEMS_SPEC.md` section 8 `[none]`. A failed figure is a finding for `docs/DECISIONS.md`, not a reason to edit the requirement here.
- **Record:** section 3 row B39; then `docs/overview/SAFETY.md` section 9.2 (the requirement) and `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 14.4.

### B40. Torso and pod skin temperature: 30 min session limit and cut-off, and the second series contactor (`docs/overview/SAFETY.md` sections 6.6 and 9.3; Jade's call for Craig's review, parent relay 2026-12-10 1:21 AM PT)

- **Measure:** (a) the temperature of the inner face of the torso skin (back panel centre) and of the inner face of the skin on the pod's back face (centre), and the outside skin surface at the same two places, against time in a 30 min powered session from a 25 °C soak; (b) the time and reading at which the firmware warns (38 °C) and trips (39 °C or 30 min) and whether it starts the controlled lowering to 135°; (c) the state reported by the auxiliary contacts of the two series main contactors, with one contactor's contacts held closed on purpose (a simulated weld) and the kill switch and service disconnect pressed.
- **Equipment:** the robot or a torso and pod mock-up with the PCM brick fitted and the skin as worn, the two sensors (type TBD, fabricator) and K-type thermocouples on the outside surfaces, a logger at 1 Hz or faster, a clock, the two series contactors with auxiliary contacts, the kill switch and the service disconnect, a CAN or serial log of the firmware.
- **Conditions:** 25 °C soak, still room air, skin on, the standing and quiet-electronics loads of the session; (b) a second run with a heat source that raises the torso sensor to 39 °C before 30 min; (c) the bench supply at 25.2 V, the simulated weld made by bridging or clamping one contactor's contacts (the fabricator's method), gantry or rig only.
- **Pass:** (a) the outside surface at both places stays at or below 41 °C for the whole 30 min `[doc]` (Craig's cap) and the inner-face reading is at or above the outside reading at the same place `[none]`; (b) the warning comes at 38 ± 1 °C, the trip at 39 ± 1 °C or at 30 min ± 10 s, and the lowering starts within 1 s of the trip `[none]` (Jade's call), ending at 135°; (c) with one contactor welded the other opens and the pack is disconnected from the bus while the reserve bank still feeds the legs, and the auxiliary contact reports the weld `[none]`. A failed figure is a finding for `docs/DECISIONS.md`.
- **Record:** section 3 row B40; then `docs/overview/SAFETY.md` sections 6.6 and 9.3 and the firmware job's thresholds.

## 3. Results (blank until measured)

| Procedure | Date | Who | Measured | Pass or fail | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| B1 | | | | | |
| B2 | | | | | |
| B3 | | | | | |
| B4 | | | | | |
| B5 | | | | | |
| B6 | | | | | |
| B7 | | | | | |
| B8 | | | | | |
| B9 | | | | | |
| B10 | | | | | |
| B11 | | | | | |
| B12 | | | | | |
| B13 | | | | | |
| B14 | | | | | |
| B15 | | | | | |
| B16 | | | | | |
| B17 | | | | | |
| B18 | | | | | |
| B19 | | | | | |
| B20 | | | | | |
| B21 | | | | | |
| B22 | | | | | |
| B23 | | | | | |
| B24 | | | | | |
| B25 | | | | | |
| B26 | | | | | |
| B27 | | | | | |
| B28 | | | | | |
| B29 | | | | | |
| B30 | | | | | |
| B31 | | | | | |
| B32 | | | | | |
| B33 | | | | | |
| B34 | | | | | |
| B35 | | | | | |
| B36 | | | | | |
| B37 | | | | | |
| B38 | | | | | |
| B39 | | | | | |
| B40 | | | | | |
| B41 | | | | | |
| B42 | | | | | |
| B43 | | | | | |
| B44 | | | | | |
| B45 | | | | | |
| B46 | | | | | |
| B47 | | | | | |

## 4. Added procedures (appended)

### B41. Ecoflex 00-30 lip patch: cycling and bond peel (`docs/parts/COMPONENT_DATA.md` section 8; Craig's decision 2026-12-10 1:43 AM PT)

- **Measure:** (a) **cycling:** on a cast coupon of the patch (Ecoflex 00-30, 3 mm thick, the size's free span: 23.1 mm at S to 30.0 mm at L and HD, width the jaw width) and on a coupon that includes the scarf joint to Dragon Skin 10: the peak force at the design strain, the change of that force and of the permanent set from the first cycle to the last, and any crack, whitening, softening or lifting of the bond edge, at 0, 10^4, 10^5 and 10^6 cycles (Jade's call for the checkpoints); (b) **bond peel:** the 180 deg peel force per unit width of the scarf joint, Dragon Skin 10 to Ecoflex 00-30, for the two bond routes (cast against freshly cured Dragon Skin 10; Sil-Poxy on cured silicone), and where the joint fails (in the bond or in the Ecoflex).
- **Equipment:** a cyclic tensile rig or a crank-driven jaw dummy with a load cell (range 10 N or less, 0.01 N resolution) and a displacement sensor, a camera, coupons cast from the same batches and cure schedule as the skin, a 180 deg peel fixture and a tensile tester at 50 mm/min or the tester's lowest standard speed.
- **Conditions:** room 23 +/- 2 C; strain from 0 to 20 % (the design strain at the largest speech gape) at 7.84 Hz (the fastest published mean syllable rate) and also at 3 Hz; 3 coupons per case and bond route; the coupon is unstretched at the closed-mouth position.
- **Pass:** (proposed, Jade's call for Craig's review; no fatigue or peel figure is published for these materials) (a) no visible crack, whitening or bond-edge lifting after 10^6 cycles, the peak force at 20 % strain falls by no more than 30 % from the first cycle, and the permanent set is at most 5 % of the free span; (b) the peel force per unit width is at least 0.083 N/mm, the estimated peel demand at the design strain (`docs/parts/COMPONENT_DATA.md` section 8.2), with a margin to be set once the spread is known; a joint that fails in the Ecoflex rather than in the bond is acceptable. All pass values are proposals `[none]`; the 0.083 N/mm peel demand is `[derived]` (`docs/parts/COMPONENT_DATA.md` section 8.2).
- **Record:** section 3 row B41; then `docs/parts/COMPONENT_DATA.md` section 8 and `docs/overview/SYSTEMS_SPEC.md` section 13.

### B42. Knee and servo-hub regeneration, bus rise and the brake clamp (`docs/electrical/REGEN_BRAKING.md`; Jade's call for Craig's review, 2026-12-10)

- **Measure:** (a) the +LEG bus voltage against time at the AK48 input while one knee, then both, decelerate a known load (gantry or rig only) from the no-load speed region down to zero: peak voltage, time above 26.0 V, clamp turn-on and turn-off voltages, clamp resistor current; (b) the same with the legs idle (hip and ankle servos powered, no motion) and with the legs holding a standing pose; (c) the bus capacitance on +LEG (LCR meter, contactor open, bank disconnected); (d) the voltage at each hip, arm and ankle servo hub while a servo is back-driven by hand to its no-load speed and released; (e) that D1 blocks: a bench supply on +L at 26 V with +B at 25.2 V, current into +B.
- **Equipment:** bench supply at 25.2 V with a current limit, an oscilloscope at 1 MS/s or better on +LEG and a hub, a current probe on the clamp resistor, LCR meter, a rig that can drive a knee as a generator.
- **Conditions:** pack replaced by the bench supply (cannot sink) so any regeneration shows on the bus; 25.2 V full-charge setting; clamp fitted.
- **Pass:** peak +LEG bus voltage at or below 26.8 V `[doc]` (clamp 26.3 V on, 28 V driver limit); the clamp turns on at 26.3 ± 0.3 V and off at 26.0 ± 0.3 V `[none]`; D1 passes under 10 mA reverse `[none]`; each hub stays inside its servo limit (hip, arm 14.8 V; ankle STS3250 12.0 V) `[doc]`. A failure at an ankle hub goes to the firmware braking limit, a bulk capacitor or TVS (finding, not a spec change).
- **Record:** section 3 row B42; then `docs/electrical/REGEN_BRAKING.md` sections 2 and 3.

### B43. Charging dock: contacts, guide pins, charger program and the charge-path OVP (`docs/electrical/CHARGING_DOCK.md`; Jade's call for Craig's review, 2026-12-10)

- **Measure:** (a) contact temperature rise at the 3 + 3 power contacts at 5 A for 1 h (thermocouple on the pod-face plate and the dock head); (b) the lateral and yaw capture of the guide pins into the pod sockets and whether the sense pads (10 mm) are touched at the worst foot placement in the recesses; (c) the trip voltage of the 7th Protect module with a bench supply (set 26.2 V); (d) the B6neo in LiPo Charge mode, 6 cells, 5 A: pack voltage at the end of charge, the cell voltages, the time to 4.20 V and the current at the end; (e) the fuse: the dock-side 7.5 A fuse opens with a short at the dock cable; (f) the magnet pull and whether the skin's steel discs are attracted.
- **Equipment:** the printed dock (all sections dowelled), a pod rear-face mock-up with the contacts, thermocouples, bench supply, calibrated meter, a pack or a set of cells, the B6neo and its 24 V supply.
- **Conditions:** pod-face mock-up at the six pod_x values of `cad/dock.scad`; 25 °C room.
- **Pass:** contact rise at or below 30 K at 5 A `[none]` (Jade's call); the pins capture a ±4 mm offset and ±3° yaw and the sense pads make contact `[none]`; the 7th module trips at 26.2 V -3 % / +3 % `[doc]`; the charge ends at 25.2 ± 0.1 V with every cell at or below 4.20 V `[doc]`; the fuse opens `[doc]`.
- **Record:** section 3 row B43; then `docs/electrical/CHARGING_DOCK.md` sections 2 and 5.

### B5 addendum. Pass bar for the single-leg hold time (Jade's call for Craig's review, 2026-12-10; `docs/DECISIONS.md` entry of 2:20 AM PT)

- **Pass:** at least **45 s** at the full base-size single-leg torque with the case under 70 °C at 45 s `[doc]` (the human one-leg stance, eyes open, ages 18-39: mean 43.3 ± 5.1 s, test stopped at 45 s, Springer et al. 2007, J Geriatr Phys Ther 30(1):8-15). A walk needs only 0.20 to 0.23 s per step `[derived]`, so this bar is stricter than walking and is there for the "meet or exceed human numbers" rule. Keep the 5-minute run to 70 °C and record the time to 70 °C either way.
- **Parts:** use the fitted parts, XM540-W270-T for the hip roll and the stock STS3250 for the ankle, not the MX-64AT and ST-3215-C018 named in B5 above.
- **If it fails:** the result is a firmware one-leg stand time limit with a rest rule, reported to Craig; no hardware change.
- **Record:** section 3 row B5, with the time to 70 °C.

### B44. Ankle pitch stage: real efficiency and the HD heel-lift margin (Craig 2026-12-10 6:31 AM PT, ankle pick A2; `docs/mechanical/ANKLE_JOINT.md` section 14)

Craig accepted HD at 1.17 × the heel-rise torque against the 1.20 target **on condition that the stage's real efficiency is bench-tested first** (A2). This runs before the stage is built into a robot. It is `docs/mechanical/ANKLE_STAGE.md` bench A1 with the HD heel-lift check added.

- **Measure:** (a) stage efficiency η = output torque ÷ (2.5 × servo torque) at 25, 50 and 100 % of the rated output, servo torque from the STS3250 load register and current against a calibrated torque arm on the servo alone; (b) the output stall torque of the STS3250 with the stage at 11.5 V; (c) an HD heel lift: one stage-driven ankle lifting a dummy load of the HD complete high mass over the toe line (single support), or the equivalent torque on a lever.
- **Equipment:** one STS3250 with a built pitch stage (stock or production gears, record which), a torque arm or lever with a calibrated spring scale or load cell, the 12 V bench supply at 11.5 V, a current meter, an HD-size foot and ankle mock-up or a lever rig at HD's MTP-to-ankle offset (`docs/mechanical/ANKLE_REDESIGN_STUDY.md` section 1).
- **Conditions:** 25 °C room; gears greased as built; servo case below 50 °C at the start; three runs per load point.
- **Pass:** η ≥ 0.92 at every load point `[doc]` (`docs/mechanical/ANKLE_STAGE.md` section 9, A1; design 0.95, ESTIMATE); output stall ≥ 9.99 N·m, the HD heel-rise need at the high mass with the foot skin and the stage `[derived]` (`docs/mechanical/ANKLE_REDESIGN_STUDY.md`, option B); η ≥ 0.92 gives about 1.13 × at HD and the break-even is η ≈ 0.815 `[derived]`; the HD heel lift holds for 5 s without the servo's overload protection tripping `[none]` (Jade's call).
- **If it fails:** report to Craig with the measured η and margin; the options in the study (a higher ratio at HD, a different actuator class) are his.
- **Record:** section 3 row B44; then `docs/mechanical/ANKLE_JOINT.md` section 14 and `docs/OPEN_FLAGS.md`.

### B45. Full-body sleeves: torque against joint angle and pleat travel at the hip, knee and ankle (walk pass 3, retired/docs/sim/WALK_MODE_PASS3.md section 6.3; Jade's call for Craig's review, 2026-12-10)

The full silicone body is the primary walking configuration (Craig 3:29 PM PT). The sim models each joint sleeve as a linear spring and damper (pleated: 10 % of the tight tube; ankle slack), with no limit on pleat travel. If a pleat runs out of travel, the sleeve acts as the tight tube: 1.9–3.4 N·m at the hip pitch at the normal walk and 2.5–4.6 N·m in the run (ESTIMATE), a third to over half of the hip pitch servo's stall.

- **Measure:** the sleeve's restoring torque against the joint angle at the hip pitch, hip roll, knee and ankle pitch, through the gait range and the joint-stop range, loading and unloading. Record the angle where the torque curve turns steep (the pleat runs out of travel) and the hysteresis loop at 1 Hz and 3 Hz.
- **Equipment:** one leg of the size under test with the full-body skin and sleeves fitted, unpowered and with the servos back-driven or removed; a torque arm with a load cell or a calibrated spring scale; a protractor or encoder on the joint; a camera for the pleats.
- **Conditions:** 20–25 °C; skin at room temperature for at least 1 h; joints at the stance angles at the start; three runs per joint.
- **Pass:** (a) no pleat runs out of travel within 60° of hip pitch, 15° of hip roll, 90° of knee flexion and the full ankle range (the run's excursions in section 6.1 plus margin, `[derived]`); (b) torque within the gait range at most 2 × the pleated estimate for the size in the JSON's `sleeves` block `[none]` (Jade's call); (c) no fill bunching that stops the knee short of the 135° soft limit.
- **If it fails:** report to Craig with the measured curve; the sleeve pattern, fill share and pleat depth are design choices for him; the sim then uses the measured curve.
- **Record:** append the result to section 3 of this file as B45, then retired/docs/sim/WALK_MODE_PASS3.md section 6.3 and `docs/OPEN_FLAGS.md`.

### B46. Ankle stage clearance in a 90° turn on the gantry (walk pass 3, Craig 2:51 PM PT pick 1: 20 mm hard rule)

- **Measure:** the closest approach of each ankle pitch stage (output gear and plates) to the other leg (foot, toes, shank, its stage) and to the floor, through the size's pass-3 90° turn and 10 steps of the walk. Use high-speed video from two angles against a scale, or contact tape at the gear and plate edges.
- **Equipment:** the robot on the gantry (rated at least 3 kN, `docs/overview/SAFETY.md` section 7) with the full-body skin fitted, the turn and walk settings of `sim/mujoco/results/walk_mode_pass3_results.json`, two cameras at 240 fps or more, a 5 mm grid board.
- **Conditions:** flat, dry, hard floor; harness slack 25 mm; five turns each way.
- **Pass:** minimum clearance ≥ 20 mm in every run `[doc]` (the pass-3 search rule; sim minimum 39.5–50.2 mm on the baseline-skin turns, ESTIMATE).
- **If it fails:** no run is counted; the turn settings are re-searched with the measured envelope.
- **Record:** append the result to section 3 of this file as B46; retired/docs/sim/WALK_MODE_PASS3.md section 2.

### Uphill slope estimate: startup level-floor IMU calibration (hard requirement; Craig 6:42 PM PT Dec 11; JAD-99, branch uphill-diagnosis-2026-12-11; OPEN_FLAGS E108)

- **Requirement:** before any slope-aware walking (docs/sim/UPHILL_FIX.md), the IMU attitude is calibrated on a level floor at startup so that the residual bias is within +-0.25 deg per axis (ESTIMATE; the sensor model's static bias is 1.5 deg, larger than the 1 deg slope).
- **Status:** requirement recorded; procedure not written. **For the fabricator:** the physical calibration procedure and the bench ramp test (toe stub on a real incline, E110). No measurement yet.
### B47. Hanging arm against the knee block, 4 mm crank plate and the longer S knee tube (Craig picked option 1 at 6:50 PM PT, 2026-12-11; OPEN_FLAGS E111; branch `s-knee-block-2026-12-11`)

- **For the fabricator:** fit check on the built robot, all six sizes.
- **Measure:** with the robot standing, arms hanging at rest (shoulder roll 0, elbow straight, legs straight, hip yaw 0), the lateral gap or overlap between the hanging forearm and hand and the lateral side of the knee block (knee tube end and yoke cheek B), left and right, bare and with skin. Also sweep shoulder pitch and elbow flexion through the ranges the arm uses when walking past the knee, and note any contact. Layout estimate (ESTIMATE): S forearm overlap 8.30 mm at the tube end and 6.30 mm at the cheeks after the S knee block was widened to 78.50 mm; S hand clearance 1.70 mm (tube) and 3.70 mm (cheeks); forearm overlap at the tube end at the other sizes HD-S 6.46, M 5.71, HD-M 3.47, L 2.17, HD 1.98 mm. Also check the 4 mm crank plate of the J6248P front stack for stress and deflection at the crank loads (`docs/mechanical/PARALLEL_ANKLE_RSU.md` section 18, pick C), and the longer S knee tube (tube lever 8.5 -> 13.8 mm, bending stress 36.6 -> 59.3 MPa, margin 3.9x to 234 MPa yield, ESTIMATE) for fit, retention and deflection under load.
- **Equipment:** feeler gauges or a depth gauge, contact tape or marking dye on the knee block lateral face, a dial indicator for deflection.
- **Conditions:** robot powered off and supported, skin off then skin on; room temperature.
- **Pass:** record the measured gaps and overlaps at every size `[none]`; any contact, rub mark or deflection beyond the estimate is reported. Craig accepted the overlap for now (option 1, 6:50 PM PT); any design change after the check is his call.
- **If it fails:** report the measured gaps to Craig; no change is made without his pick.
- **Record:** append the result to section 3 of this file as B47 and update OPEN_FLAGS E111.
