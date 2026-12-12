# BUILDERS_GUIDE.md — building Unit-1 from the documents alone

Written 2026-12-09. **Status: nobody has built Unit-1.** Nothing in this repository is a measured result; every number is a design value, a vendor figure or an estimate, and each is labeled where it matters. **Current design in one line (2026-12-10; where older text below disagrees, this wins):** six sizes (S, HD-S, M, HD-M, L, HD), mass cap 27.2 kg, one 6S pack (18.0–25.2 V), CubeMars AK45-10 knees on CAN straight from the pack (soft flexion limit 135°), stock Feetech STS3250 ankles, rear electronics pod (GV200 main contactor, a second series contactor, 2 × EV100AAANA group contactors, the custom mini-blade fuse PCB, the reserve bank of one 10S BCAP0350 string). Open items, sorted by who acts on them: `docs/OPEN_FLAGS.md`. This guide is the order in which to use the other documents. It does not repeat them: where a procedure or table already exists elsewhere it links there.

How the documents divide the work:

| Question | Document |
| :--- | :--- |
| What do I buy, what does it cost, what can I substitute? | `docs/parts/BOM.md` (generated `docs/parts/BOM.csv`, script `bom/build_bom.py`) |
| Which size, which parts to print or cut, assembly order, dock | `docs/build/FAB_GUIDE.md` |
| Power, fuses, E-stop, converters, battery, thermal, skin, dock electronics | `docs/overview/SYSTEMS_SPEC.md` (section 11 is the power architecture) |
| Dimensions, tiers, torque, size variants | `docs/overview/SCALE.md`, `docs/overview/SPEC_SHEET.md`, `docs/sim/SIM_RESULTS.md` |
| Why a choice was made, and who approved it | `docs/DECISIONS.md`, `docs/overview/LOCKS.md` |
| What is weak or unverified | `docs/overview/POLISH_NOTES.md` |
| Pins and IDs | `docs/electrical/pinout.md`, `firmware/include/config.h`, `firmware/NOTES.md` |
| Where to log your measurements | `docs/build/MEASUREMENT_CARD.md` (bring-up card at the end), `docs/build/PHASE0.md` (the frozen Phase 0 coupon) |

## 1. Before you order: choose a size

Pick S, HD-S, M, HD-M, L or HD (Heavy-Duty; HD-S and HD-M adopted 2026-12-09 11:58 PM PT) from the table in `docs/build/FAB_GUIDE.md` section 1 (S is the CAD and firmware default; the other sizes need their own stance target and scaled links, see the comment in `firmware/include/config.h`). Quantities in `docs/parts/BOM.md` are given for all six sizes in one table. The knee is the CubeMars AK45-10 V3.0 at every size (Craig 2026-12-09 11:37 PM PT; the MX-64AT, XH540-W150-T and MX-106T are superseded; section 9 below keeps that history).

Three facts to know before spending anything:

1. **Not everything is drawn.** The CAD in `cad/` covers the legs, feet, toes, hands, shoulder and hip blocks, knee assist, tendon take-up carriers and the dock. The tibia, torso and head are not drawn (`docs/build/FAB_GUIDE.md` section 5, `README.md` gallery captions), and `cad/` has no pelvis housing for the battery and converters. A builder must design those against the clearances in `docs/overview/SCALE.md`; the pelvis and torso volumes needed are in `docs/overview/SCALE.md` and `docs/overview/POLISH_NOTES.md` item 5.
2. **Many parts are stand-ins.** `docs/parts/BOM.md` marks every part the repo does not select as **STAND-IN, not selected** and states the requirement a substitute must meet (BOM section 3). Treat the named product as an example only.
3. **Some items cannot be priced from the documents.** `docs/parts/BOM.md` section 4 lists them with `TBD — guidance:` text sufficient to buy them (trim resistors, bus bar, 32 AWG sensor wire quantity, JST contacts, M2.5 inserts, eye lenses, PCM enclosure, dock pads).

## 2. What to order first (long-lead and risky items)

Order in this sequence. Lead times are the vendor figures read on 2026-12-09 and can change; none was reserved.

| Order | Item | Why first | Source figure |
| :--- | :--- | :--- | :--- |
| 1 | Dynamixel MX-64AT × 4 (shoulder pitch and roll; the hip pitch moved to the AK45-10 on 2026-12-11 9:59 PM PT), XM540-W270-T × 2 (hip roll), XM430-W350-T × 4; **knees and hip pitch: CubeMars AK45-10 V3.0 × 4** (knees Craig-approved 2026-12-09 11:37 PM PT; the XH540-W150-T × 2 of 10:17 PM PT is superseded) | Highest cost ($5,668.52 for the 14 with the earlier XH540 knees; $4,426.74 for the 12 Dynamixel before the hip pitch moved to the AK45-10, so $3,686.94 for the current 10 (derived: $4,426.74 − 2 × $369.90 MX-64AT), plus 4 × $155.90 = $623.60 for the four AK45-10; `docs/parts/BOM.md` section 1) and stock risk: all four are listed sold out at robotis.us and en.robotis.com is offline until 2026-12-14 (`docs/overview/POLISH_NOTES.md` item 24) | ROBOTIS America lists MX-64AT $425.39 and XL430 $27.50 as **Sold out**; the ROBOTIS web shop (MX-64AT $369.90 and XL430 $23.90, snapshot) was in migration and returned HTTP 503, XL430 lead time 20–40 days shown earlier, MX-64AT out of stock; RobotShop listed the MX-64AT at $425.39 in stock (`docs/overview/SCALE.md`) |
| 2 | TDK-Lambda converters × 10 (stand-in) | Longest quoted lead time | 22 weeks (Newark) to 30 weeks (OnlineComponents, stock 0), `docs/overview/POLISH_NOTES.md` item 12. Because each branch needs one, there is no parallel fallback: if you cannot get this part, choose a part that meets the requirement in `docs/parts/BOM.md` section 3 before ordering anything else electrical |
| 3 | Pololu D36V28F5 (logic converter stand-in) | Check stock when ordering (the earlier D24V50F5 backorder note was wrong) | `docs/parts/BOM.md` section 7, `docs/overview/POLISH_NOTES.md` item 19 |
| 4 | Battery pack, BMS | Safety item; BMS is the Enepaq TinyBMS s516 150 A in contactor mode with the GV200 contactor as the disconnect and a Hall current sensor (Craig, 11:11 PM PT; EUR prices converted, ex-VAT; passive 150 mA balancing; the contactor coil driver and the ±2 % main-feed sensor are TBD parts), one 6S pack (4S retired, Craig 2026-12-09 11:37 PM PT): a 6S1P pack of 6 × Molicel P50B (5 Ah, 108 Wh) at S, HD-S and M, the Nexus 6S2P P50B (10 Ah, 216 Wh, 120 A) at HD-M, L and HD (README power row; `docs/electrical/POWER_6S.md`); configure Li-ion 6S, 4.20 V per cell charge cut, about 3.0 V per cell discharge cut | `docs/parts/BOM.md` section 7 |
| 5 | Feetech servos × 57 and cables × 57 | In stock at the vendor when read | `docs/parts/BOM.md` |
| 6 | Resin, PETG, Dragon Skin 10, magnets | Needed at print and skin steps | `docs/parts/BOM.md` |
| 7 | Fuses, wire, lugs, connectors, fasteners, inserts | Cheap, short lead | `docs/parts/BOM.md` |

Do not order the MX-106T: it is not needed (section 9).

## 3. Tools and facilities that are not in the BOM

`docs/parts/BOM.md` excludes tools, molds and printers. A builder also needs:

- **SLA printer** of the Form 3 class (the CAD uses the 0.5 mm Formlabs part clearance) and post-cure; **FDM printer** with a 220 × 220 × 250 mm volume for the dock (`docs/build/FAB_GUIDE.md` section 2).
- OpenSCAD to export STL (`openscad --hardwarnings -D 'variant="M"' -o femur_M.stl cad/unit1_master.scad`; every part renders with `--hardwarnings` in CI).
- Tube cutter or saw and deburring tools for the stainless pins (`docs/build/FAB_GUIDE.md` section 3), a 2.4 mm and a 1.4 mm drill.
- Crimp tools: a hydraulic crimper rated for 1/0 AWG lugs (main feed 1/0 AWG, Craig decided G-1, 2026-12-10 1:09 AM PT; was 2 AWG), and a crimper suited to the JST SEH-001T-P0.6 contacts (see `docs/parts/BOM.md` section 4).
- Soldering station, heat gun, multimeter, and a **current-limited bench supply** that covers 0–20 V and at least the fuse rating of the branch you test (20 A for the largest branches).
- An oscilloscope is recommended to time the E-stop (no timing figure is specified in the repo; the kill-switch drop-time row of the bring-up card in `docs/build/MEASUREMENT_CARD.md` is blank).
- For the Dynamixels: a USB interface for the TTL bus and the ROBOTIS Dynamixel Wizard 2.0 software (firmware update and recovery are in its Tools menu, per the ROBOTIS e-Manual; ROBOTIS lists the U2D2 as its USB interface; price not fetched).
- For the Feetech STS servos: a bus adapter that speaks the STS protocol (`docs/electrical/pinout.md` locks the Feetech / Waveshare STS protocol). Part not selected.
- Casting equipment for the skin (Dragon Skin 10 is a two-part silicone; molds are printed or machined, not in the BOM).

## 4. Print and machine

Follow `docs/build/FAB_GUIDE.md` sections 2 and 3 exactly; they list every printed part group, the material, and every pin with its stock and cut length. Notes that are not in that guide:

1. Export each STL from the `.scad` file in `cad/`; variant parts come from `cad/unit1_master.scad` with `-D 'variant="S|M|L|HD"'`. `cad/dxl_servos.scad` and `cad/servo_cluster.scad` are library files and render empty by design.
2. Print and post-cure, then run the bare-frame clearance gauge (`docs/build/FAB_GUIDE.md` section 5, step 2) before gluing anything.
3. Pin fits (+0.05 mm fixed, +0.15 mm running on the bore) are assumptions; tune them on a test print.
4. The MX-64 hole pattern is unverified (`docs/overview/POLISH_NOTES.md` item 8): the pockets hold the servo by its envelope plus a cover plate. Check the first printed pocket against a real servo before printing the rest.
5. The tendon line in the BOM stand-in is 0.80 mm, which matches the firmware constant `SHEATH_GAP_MM = 0.2` (0.8 mm line in a 1.0 mm sheath, `docs/overview/POLISH_NOTES.md` item 20). Measure the coil and the sheath bore before cutting line (`docs/BENCH_PROCEDURES.md` B4); a thinner line needs the constant re-derived.

## 5. Assemble

The assembly order is in `docs/build/FAB_GUIDE.md` section 5; do not skip a step and do not reorder it. This guide changes only one thing: **do not connect any servo until sections 7 and 8 gates 0–3 have passed.** Do the mechanical assembly of legs, arms and torso with servos fitted but their cables unplugged where practical.

## 6. Build the harness

The branch layout, wire gauges, fuse ratings and the worst-case proof are in `docs/overview/SYSTEMS_SPEC.md` section 11; the pins are in `docs/electrical/pinout.md`. Build in this order:

1. **Main path:** pack → XT150-class connector → 125 A MEGA fuse (F0) → contactor K1 (GV200, contacts) → bus bar, in 1/0 AWG (Craig decided G-1, 2026-12-10 1:09 AM PT; was 2 AWG with the contactor ahead of the fuse) (about 0.3 m: battery, contactor, main fuse and bus bar are co-located, Craig-approved 2026-12-09). The kill switch operates the contactor coil only (`docs/overview/SYSTEMS_SPEC.md` section 8): no MCU, SBC or bus signal in that loop.
2. **Branches:** for each of the 4 + 5 + 1 converters, input fuse → converter → (12 V branches only) overvoltage cut-off → output fuse → load wire. Use the fuse value from the section 11 table (standard ATO ratings 3, 5, 7.5, 10, 15 or 20 A only; no fuse above 20 A in this design). Never join two converter outputs.
3. **Trim:** fit the 0.1 % trim resistor on each converter (1.95 kΩ for 11.5 V, 5.90 kΩ for 6.0 V, 1.82 kΩ for the 12.0 V SBC branch; formula and datasheet in `docs/overview/SYSTEMS_SPEC.md` section 11).
4. **Ground:** common ground, star point at the pack negative (`docs/electrical/pinout.md`).
5. **Signal and data wiring:** the servo lines are three-wire TTL. Feetech STS: 5264-style 3-pin cables (BOM). Dynamixel: MX-64 uses Molex 3-pin cables, XM540 and XM430 use JST EHR-03; the line is a star from the 3P Extension PCB hub, one spur per limb, with VDD not carried between spurs; an MX-to-XL430 hop needs a hybrid cable that the repo has not selected (`docs/overview/SYSTEMS_SPEC.md` section 10; `docs/parts/BOM.md` section 4).
6. **Label every wire and fuse** with the branch name from the section 11 table and the servo IDs behind it.
7. **Weigh the harness.** The mass budget counts both the supply and the return conductor of every run since the 2026-12-09 switch: 1,726 g at S, 1,985 g at M, 2,244 g at L and HD (bare copper, estimate), and 2,313 / 2,660 / 3,007 g with the +34 % insulation guess (`bom/mass_budget.py`, `docs/overview/SYSTEMS_SPEC.md` section 11). The old 818 g counted one conductor on shorter runs (`docs/overview/POLISH_NOTES.md` item 17, closed). The run lengths are estimates, so weigh the real harness and compare.
8. **Continuity and isolation, power off:** for every branch, ohm the output to ground with the converter fitted (no short), and confirm that no two branch outputs are connected to each other.

## 7. Safe power-up and bring-up sequence

Each gate has a pass criterion. Stop at the first failure; do not continue to the next gate. Log every reading in the bring-up card of `docs/build/MEASUREMENT_CARD.md` (a copy, not the repo original). A lithium pack stores enough current to melt wire: keep the pack disconnected until gate 1 has passed on a bench supply.

### Gate 0 — pre-power inspection (battery and bench supply off)

- Servos, ESP32-S3, SBC and IMU **unplugged**. Converters, fuses, bus bar, contactor, kill switch and OVPs fitted. Fuses **out** of the 10 branch-converter inputs (4 + 5 + 1); the 5 V logic converter's 3 A input fuse stays out until gate 3.
- Checks: polarity of the main feed; continuity of the kill switch coil loop; no short between battery positive and negative at the bus bar (ohm out, then 0 Ω = fail); wire gauge matches the branch table.

### Gate 1 — E-stop test first

1. Replace the pack with the bench supply set to 21.6 V (6S nominal; the 6S window is 18.0–25.2 V, `docs/electrical/POWER_6S.md`) and current limit 1 A. Keep all converter input fuses out. Connect nothing downstream except a meter, or a test lamp rated for 25 V or more, on the bus bar. (Was 14.8 V and a 12 V lamp, the 4S wording.)
2. Close the kill switch: the contactor must close and the bus bar must read the supply voltage.
3. Press the kill switch: the contactor must open and the bus bar must read 0 V. Record the drop time with a scope if you have one. The full-robot requirement is E1–E7 in `docs/overview/SAFETY.md` section 9.2: the non-leg group contactor opens within 25 ms and every non-leg rail is below 10 % within **50 ms** of the press (the legs are not cut: they lower from the reserve bank); B39 measures it. The 200 ms in `docs/build/PHASE0.md` is the Phase 0 heater coupon only, a different device.
4. Repeat 5 times. The switch is **normally closed, break-to-open, latching** and must stay open until manually reset; the firmware cannot re-enable it (`docs/overview/SYSTEMS_SPEC.md` section 8).
5. Pass: contactor opens every time, bus bar reads 0 V every time, nothing but the switch is in the coil loop.
6. Repeat later with the controller running (gate 3) and again with a servo moving (gate 5): the kill switch must cut all power with firmware running (`docs/build/FAB_GUIDE.md` section 5, step 8).

### Gate 2 — rails unloaded, before any servo is connected

Still on the bench supply with a current limit of 2 A. Install **one** converter input fuse at a time, measure the converter output with no load, then remove the fuse again.

| Branch type | Trim | Expected unloaded output | Hard limit |
| :--- | :--- | :--- | :--- |
| 12 V servo branch × 4 | 1.95 kΩ | 11.489 V computed from the datasheet formula (11.5 V nominal) | ≤ 12.0 V; worst-case 11.956 V (`docs/overview/SYSTEMS_SPEC.md` section 11) |
| 6 V servo branch × 5 | 5.90 kΩ | 6.006 V computed | worst-case 6.25 V; servos are 4–7.4 V parts |
| SBC branch × 1 | 1.82 kΩ | 11.985 V computed | worst-case 12.47 V; the dev-kit jack accepts 9–20 V |

At each branch, repeat the reading with the supply at ~~12.5 V and at 16.8 V~~ **18.0 V and at 25.2 V** (the 6S pack cutoff and full charge, `docs/electrical/POWER_6S.md`). **Stop if any 12 V branch reads above 12.0 V at any supply voltage**: the XL430 is rated 12.0 V maximum. Then set each 12 V branch's overvoltage cut-off by measurement to trip between 11.9 V and 12.0 V (the band is tight, `docs/overview/POLISH_NOTES.md` item 13), by feeding the cut-off from the bench supply and raising the voltage slowly. Check the 5 V logic converter output (5 V) and the 3.3 V rail.

The headroom of the 12 V branches at ~~12.5 V~~ **18.0 V** in and full branch load (~~15.7 A hip/knee with the XH540 knees~~; the knees now run from the pack, so the 15.7 A figure is a conservative upper bound for the hip branch) is **unverified** (`docs/overview/POLISH_NOTES.md` item 12). If you have an electronic load, test one hip/knee branch at 12.5 V in, 15.7 A out, with a fuse and a thermal probe on the converter; otherwise leave this as an open item and record that it was not tested.

Pass: every branch reads within its limit across ~~12.5–16.8 V~~ **18.0–25.2 V** in, the OVPs trip at 11.9–12.0 V, no converter above 60 °C after 10 minutes unloaded (the 60 °C figure is a builder's precaution, not a repo number).

### Gate 3 — controller lines

1. Flash the ESP32-S3 from `firmware/` with PlatformIO. Boot default: `SERVO_ENABLE` low, status LED heartbeat when the loop is alive.
2. Power the ESP32-S3 (5 V from the logic converter) and the IMU only. Pass: the IMU initialises; on an IMU failure the firmware prints `[ERROR]` and keeps the enable pin low (`README.md` bench bar).
3. Verify each controller line with a scope or logic analyzer **before** connecting servos: the STS bus (TX 17, RX 16, DIR 18 in `firmware/include/config.h`, 1 Mbps) is implemented. The second STS branch (TX 4, RX 6, DIR 7) and the Dynamixel TTL line (TX 10, RX 11, DIR 12) have pins **assigned in `docs/electrical/pinout.md`** (documentation only: `firmware/include/config.h` and the firmware do not drive them yet, and no hardware has checked the choice; the Dynamixel line uses a TI SN74LVC2G241 buffer at 3.3 V whose drive of the servo data line is unverified, `docs/BENCH_PROCEDURES.md` B17). The pins were checked against the Espressif documents on paper (`docs/electrical/pinout.md` "Pin verification", which also requires 10 kΩ pull-downs to ground on GPIO 5, 7, 12 and 18); check them on the real board (`docs/BENCH_PROCEDURES.md` B18) and record any change in `docs/electrical/pinout.md`.
4. Repeat gate 1 with the controller running.

### Gate 4 — servo IDs, one servo at a time, on the bench

Power a single servo from the bench supply at the voltage for its class (never above 11.5 V for the 12 V class, 12.0 V being the XL430 limit; 6.0 V for the STS3032/3215). Connect only that servo to its adapter.

- **Dynamixel MX-64AT (4, shoulder pitch and roll):** flash each to **MX(2.0) firmware** with Dynamixel Wizard 2.0 so one Protocol 2.0 driver covers the chain (`docs/overview/SYSTEMS_SPEC.md` section 10); then set ID and baud rate (1,000,000 bps, `docs/electrical/pinout.md`). Do **not** put two unflashed servos on the bus.
- **Dynamixel XM540-W270-T (2, hip roll) and XM430-W350-T (4)** (the knees are AK45-10 on CAN: bring them up with `docs/build/BRINGUP_GUIDE.md` and B32, not on the Dynamixel line)**:** Protocol 2.0 natively; set ID and baud rate (1,000,000 bps, value 3 in its Baud Rate table).
- **Feetech STS3032 / STS3215 / STS3250:** new servos share one factory ID (check the servo datasheet), so connect one at a time and set its ID.
- **ID plan:** all 71 IDs are assigned in `docs/electrical/pinout.md` (unique across both buses; 14 on the Dynamixel line, 14 on STS A, 43 on STS B). The assignment is a documentation-only proposal that no hardware has checked, and the V0.8 firmware does not use it yet (it sends the twelve leg IDs on one STS bus). Set each servo to the ID in that table and label it; if you change an ID, change the table.
- Label each servo with its ID and bus.
- Pass: each servo answers a ping at its new ID and its goal-position register moves it by a small, measured angle.

### Gate 5 — first motion at limited torque

Order (from `docs/overview/SYSTEMS_SPEC.md` section 10): the Feetech STS3215 / C018 leg servos, then the STS3032 extremities, then the XL430, then the MX-64, each class only after the previous class's **fuse and stall current are logged**.

- Power each branch from the bench supply with current limit **at or just below that branch's fuse rating**, one branch at a time, fuse installed.
- Limit torque in the servo registers before the first command (Dynamixel PWM Limit and Current Limit in the control table; Feetech torque-limit register). The repo specifies no limit value: start low (a builder's suggestion is about 20 % of rated) and record what you use.
- Move one joint a few degrees; check direction, zero position and bare-frame range (`docs/build/FAB_GUIDE.md` section 5, step 8; zero clearance for toes and fingers). Fix cable routing before proceeding; tendons must not pinch.
- Log stall current for each servo class against the budget in `docs/overview/SYSTEMS_SPEC.md` section 5 (MX-64 4.1 A, XM540 4.4 A, XH540 4.9 A (no longer fitted: the knees are AK45-10), XM430 2.3 A, STS3250 4.2 A, STS3215 2.5 A, STS3032 1.2 A).
- Do not walk. The firmware lock is open-loop stand plus IMU PD trim; a walk is not built (`README.md`). Stand on a gantry or support harness first, then on the floor only at the stance target (−15, −212 mm at S).
- Log the knee temperature standing on two legs before any skin goes on (`docs/build/FAB_GUIDE.md` section 5, step 8).

### Gate 6 — docking test

Auto walk-in docking is not built (`docs/overview/POLISH_NOTES.md` item 6): the dock is a stand and the robot is placed by hand.

1. With the charger **off and disconnected from the pack**, place the robot in the dock; the magnets must seat it and the 3 + 3 power pogo contacts and 2 sense contacts must touch their pads. Check each contact with a meter.
2. Check polarity from the dock supply to the robot's charge input with the multimeter before connecting.
3. Set the charger to 6S (25.2 V charge cut, 4.20 V per cell), with a current limit at or below 0.5C (2.5 A; two contacts per polarity suffice at 2.5 A, three at 5 A, `docs/overview/SYSTEMS_SPEC.md` section 1). The pack's own charge limit is **TBD** (cell datasheet).
4. Watch the first charge (dock charge limit at most 5 A; Li-ion 4.2 V per cell mode; charge through the BMS common port P−, never at B−): pack temperature, balance, contact temperature, supply current. Stop at the first anomaly. The BMS is the last-resort protection, not the working cutoff.
5. The IR beacon and receivers (carrier frequency and parts TBD in the repo) are tested only after the power contacts pass.

### Gate 7 — skin last

Only after the bare frame passes gates 1–6 and the knee temperature log: cast the skin (Dragon Skin 10, 40 steel discs), snap it onto the frame magnets, keep the opening over the spine contacts. Re-log temperatures with the skin on, with the PCM installed (`docs/build/FAB_GUIDE.md` section 6).

### Bench procedures that close the open items

`docs/BENCH_PROCEDURES.md` gives the measurement, equipment, conditions, pass value and place to record the result for every open item. Use them at these gates: gate 2 (rails unloaded): B10 converter output across input voltage and load, B11 setpoint and overvoltage cut-off trip; gate 3 (controller lines): B15 5 V logic rail, B18 pins on a real board; gate 4 (servo IDs): B8 MX-64AT mounting holes, B16 STS bus timing, B17 Dynamixel line; gate 5 (first motion): B1 and B2 knee, B5 single-leg holds, B12 branch stall currents, B13 SBC current. Print and fit checks before assembly: B3, B4, B6, B7. Weigh-in at any time: B9. Vendor checks before ordering: B14.

## 8. Known gaps a builder must close

1. The tibia, torso and head are not drawn and there is no pelvis housing in `cad/` (section 1).
2. The servo IDs and the pins for the second STS branch and the Dynamixel line are assigned only on paper (`docs/electrical/pinout.md`): the firmware does not drive them and no hardware has checked them (gates 3 and 4; `docs/overview/POLISH_NOTES.md` item 22).
3. The SBC-to-ESP32 interface is TBD because all three UARTs are used: the link would share the S3's native USB with the console, a firmware change not made (`docs/overview/SYSTEMS_SPEC.md` section 6, `docs/electrical/pinout.md`). The companion app is not in the repo.
4. The camera (Arducam IMX219 B0191) is a stand-in pick; its mount in the head is TBD because the head is not drawn, and its 15-pin ribbon needs the Arducam CB014 cable to the dev kit's 22-pin connector (price TBD; `docs/parts/BOM.md` section 4, `docs/electrical/pinout.md`).
5. The unpriced rows in `docs/parts/BOM.md` section 4.
6. No simulation result is a measurement; the measurement card is blank.

## 9. Open decisions

### Knee: XH540-W150-T (2026-12-09); earlier XM540-W270-T, MX-64AT versus MX-106T

**Superseded (Craig, 2026-12-09 11:37 PM PT): the knee is the CubeMars AK45-10 V3.0 on 6S, CAN IDs 4 and 10, soft flexion 0–135° (Craig kept 135° on 2026-12-10), stage-1 springs S 0.95, HD-S 0.95, M / HD-M / L / HD 1.15 N·m (Craig 12:47 AM PT). Current design: `docs/mechanical/AK45_KNEE_BLOCK.md`, `docs/overview/SYSTEMS_SPEC.md` section 16, `docs/thermal/KNEE_THERMAL.md`. The text below is the history.**

Since 10:17 PM PT on 2026-12-09 (Craig-approved, `docs/mechanical/GAIT_GAP_PROPOSAL.md`) the knee is the XH540-W150-T (7.1 N·m, 70 rpm, same body and 165 g as the XM540-W270-T it replaced, which was the knee from the 9:37 PM switch to then), with a re-sized spring assist (0.355 N·m; spring part TBD). Its CAD pocket is not fitted yet (`docs/overview/POLISH_NOTES.md` item 23) and the sim has not been re-run with it. The rest of this subsection records the earlier MX-64AT decision.

Decided (Craig-approved, t331u): **MX-64AT at every size**, with a straighter stance and a passive spring assist. The re-run (`docs/sim/SIM_RESULTS.md` sections 1 and 7) showed:

| Size | Stance flexion | One-leg knee, high mass, margin of stall |
| :--- | :--- | :--- |
| S | 30.0° (29.95° at the target −15, −212 mm) | 2.92× |
| M | 24.0° | 2.85× |
| L | 19.0° | 2.86× |
| HD | 17.0° | 2.85× |

The base two-leg hold at the stance is 1.33–1.80× of the MX-64AT continuous rating (1.00–1.24× without the spring assist), and the spring gives 3.06 kg·cm at the stance. The MX-106T is not needed and not in the totals. It would be reconsidered only if the bench test shows the one-leg knee failing: the stance flexion is the main lever (below it the knee hold exceeds the continuous rating; `firmware/NOTES.md`).

### Dynamixel lead time and stock risk

- ROBOTIS America lists the MX-64AT ($425.39) and the XL430-W250-T ($27.50) as **Sold out**; the Robot Cable-3P 100 mm 10-pack is also sold out.
- The ROBOTIS web shop was in a migration window (offline 2026-12-10 00:00 KST to 2026-12-14 09:00 KST) and returned HTTP 503 when re-checked, so web-shop prices in the BOM are a snapshot that could not be refreshed.
- The 14 Dynamixels cost $3,794.60 at the web-shop snapshot prices (10 × $369.90 + 4 × $23.90). At the ROBOTIS America prices (not in stock) the same set would cost 10 × $425.39 + 4 × $27.50 = $4,363.90.
- If the MX-64AT cannot be obtained, the mechanical design assumes its 40 N radial limit and its footprint; any substitute needs the same stall torque (6.0 N·m at 12 V) and a new pocket.

### Remaining flagged items

All items are in `docs/overview/POLISH_NOTES.md` (1–22). The ones that change what you do while building:

| Item | What it means for a builder |
| :--- | :--- |
| 2 | S hip stacked blocks are 8.6 mm wider than the width target |
| 3 | Tendon loop errors pass only with the take-up springs, whose part is not selected |
| 4 | Hip roll and ankle holds are short-duty at higher masses; watch temperature |
| 5 | The S torso is 110–115 % full |
| 6 | Docking is by hand |
| 8 | MX-64 hole pattern unverified (B8; the ROBOTIS drawing download returned HTTP 500) |
| 12, 13 | The converter is a stand-in with a 22–30 week lead time; the 12 V OVP band (11.9–12.0 V) is tight |
| 17 | Closed: harness copper now counts supply and return (1,726 g at S, scaled by s; the old 818 g was one conductor); the run lengths are estimates, B9 weighs the real harness |
| 18 | The battery-side current bound (about 115.9 A at 90 % since the 2026-12-09 XH540 knee change, 114.7 A before it; 102.7 A before) is an estimate against the 125 A main fuse; firmware current budget ≤ 100 A is a requirement, not implemented |
| 19 | Resolved on paper: the logic converter stand-in is now the Pololu D36V28F5; check its stock when ordering |
| 20 | Resolved: the BOM tendon line is now 0.80 mm, matching the firmware constant; its USD price is unverified |
| 21 | Changed 11:11 PM PT: the Enepaq TinyBMS s516 in contactor mode (56 cm³, stands in the pelvis slot); bench checks B24 (voltage drop at 100 A) and B31 (BMS trip opens the contactor) open |
| 22 | Servo IDs and pins are assigned on paper and the pins were checked against the Espressif documents (`docs/electrical/pinout.md`); bus timing, the Dynamixel buffer and a real-board check are open (B16–B18); the firmware does not use the pins yet |

## 10. If you change the BOM

Edit the rows in `bom/build_bom.py`, then run `python3 bom/build_bom.py` to regenerate `docs/parts/BOM.csv` and `docs/parts/BOM.md`. The tests check that every STAND-IN row has a requirement and every TBD row has guidance.
