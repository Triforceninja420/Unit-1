# HANDS.md — basic grips and human-like finger motion (firmware module, no hardware change)

Written 2026-12-09 (Jade, for Craig). **Status: the firmware module and its host tests exist; nothing has run on a servo.** Every number is tagged like `docs/BENCH_PROCEDURES.md`: `[doc]` quoted from a document or datasheet named on the line, `[derived]` computed from numbers in this repository (the computation is shown), `[none]` no source exists, so the value is a design proposal that a bench procedure (B19 to B23) replaces. A `[none]` value is not a claim.

> **Hand baseline update (Craig's hand picks, 2026-12-11, 4:30 PM PT; `docs/mechanical/HAND_DESIGN.md` section 11).** The mechanical baseline is now tendon drive with 3 mm spools and 4.0 s / 3.5 s mm MCP / PIP tendon pulleys on the long fingers (pick 4a), and a power-flexor class (STS3215 class; the exact part is for the fabricator) on each long finger's MCP, 4 per hand, torque-capped at 0.536 N·m (pick 3a). This page describes the V1 firmware module as written for the hand as drawn (STS3032 on every finger joint, 5 mm spool, `k` from the 5 mm spool). Its firmware constants (`k_j`, the sheath lost motion in spool degrees, the speed limits) assume that hardware and must be recalibrated for the baseline (B19) before it is driven; the firmware itself is not changed here.

**Scope (Craig's rule for this pass):** the existing 30 Feetech STS3032 finger servos (15 per hand, thumbs included), the tendons and the stepped spools stay as designed. No gripper, sensor or servo is added or swapped. The module only commands what exists: goal position, speed, acceleration and torque limit of each STS3032, and reads back what the servo already reports.

## 1. What the hand is (as designed)

- **Joints and servos.** Per hand: index, middle, ring, little (MCP, PIP, DIP each) and thumb (CMC, MCP, IP), one STS3032 per joint, 15 per hand, in the torso pack, tendons in Bowden sheaths (`docs/overview/DIMENSION_SHEET.md` section 4a, `docs/overview/SCALE.md`). IDs 23 to 37 (left) and 38 to 52 (right), STS bus B on GPIO 4 (TX), 6 (RX), 7 (DIR), 1 Mbps (`docs/electrical/pinout.md`).
- **Ranges.** Flexion 0 to 90 / 100 / 90 deg (finger MCP / PIP / DIP), thumb CMC 0 to 15, MCP 0 to 50, IP 0 to 80 deg; extension stops at 0 (`cad/finger_joint.scad`, AAOS normative flexion). The thumb CMC has one axis, parallel to the finger axes (`cad/palm.scad`).
- **Drive.** Each joint is a closed tendon loop (flexor and extensor line on one spool). `docs/overview/SCALE.md` assumes a 5 mm spool. Lock 4 replaces the take-up springs with stepped printed spools; their CAD is not drawn and the thumb does not fit one ratio (`docs/DECISIONS.md`).
- **STS3032 limits** (STS3032-C001 spec sheet, feetech.cn, 6 V) `[doc]`: peak stall torque 4.5 kg·cm, stall current 1.2 A, no-load speed 0.09 s per 60 deg, operating temperature -15 to 70 deg C, 4096 counts per turn, feedback listed: position, temperature, speed, voltage, load. `docs/overview/SCALE.md` rates 1.5 kg·cm continuous. Register map: FEETECH wiki, STS Memory Table (ftservo.github.io/ftservo-wiki/en/reference/parameter/memory-sts/) and Bus Protocol pages, fetched 2026-12-09. Present current (0x45) is in the memory table but **not** in the spec sheet's feedback list, and the table's phase BIT5 describes a variant with "no current feedback", so whether this servo reports current is unverified (B20). The module decides contact from load and position error and reads current only when `setUseCurrent(true)`.

## 2. Files

| File | What it holds |
| :--- | :--- |
| `firmware/include/hand_config.h` | IDs, pins, STS registers, joint ranges, design spool ratios, torque and contact constants, each with its source tag |
| `firmware/include/hand_math.h` | min-jerk quintic trajectory, speed-limited duration, synergy timing, rest posture |
| `firmware/include/hand_grip.h` | grip targets (open, rest, power, pinch, hook), grasp rule, contact detector |
| `firmware/include/hand_sts.h` | STS frame building and parsing, load and current decoding |
| `firmware/include/hand.h`, `firmware/src/hand.cpp` | `HandController`: calibration, planner, feedback polling, stop on contact, torque caps, faults |
| `firmware/include/hand_bus_sts.h`, `firmware/src/hand_bus_sts.cpp` | `HandBus` on a `HardwareSerial` (STS bus B) |
| `test/firmware/test_hand.py`, `test/firmware/hand_harness.cpp`, `test/firmware/arduino_stub/Arduino.h` | host tests (section 9) |

`firmware/src/main.cpp` is not changed: the hand is not wired into the stand loop. To use it (one hand shown):

```cpp
HandBusSts busB(Serial2, HandConfig::PIN_STS_B_DIR);
HandController leftHand(busB, HandConfig::LEFT_FIRST_ID);
// setup(): busB.begin(HandConfig::STS_B_BAUD, HandConfig::PIN_STS_B_RX, HandConfig::PIN_STS_B_TX);
//          leftHand.setCalibration(measuredCalibration);   // valid = true only after B19
//          leftHand.enable(millis());
// loop() every HandConfig::LOOP_PERIOD_MS: leftHand.update(millis());
//          leftHand.commandGrip(HandGrip::GripType::POWER, millis());
```

The module never writes servo EEPROM (no ID, limit, mode or protection-current change), so no persistent servo setting is touched.

## 3. Joint model and calibration

Joint angle (deg, flexion positive) to servo count: `spool_deg = k_j × (θ − coupling) + sheath`, `count = zero_j + dir_j × spool_deg / 0.0879`. `k_j` is the spool-degrees per joint-degree of that joint's stepped spool.

- **Design defaults** `[derived]`: `k = degrees(flexor ΔL / 5 mm) / ROM`, with the flexor line-length change over the ROM from `docs/sim/SIM_RESULTS.md` section 5: MCP 6.17 mm / 90 deg gives 0.7856, PIP 6.56 / 100 gives 0.7517, DIP 5.12 / 90 gives 0.6519, thumb MCP 3.26 / 50 gives 0.7471, thumb IP 5.57 / 80 gives 0.7978. The thumb CMC flexor shows -0.05 mm, so the extensor's 1.31 mm / 15 deg is used: 1.0008. These are linear estimates for a plain 5 mm spool. The stepped spools change them, so `HandCalibration::designDefaults()` returns `valid = false` and **`enable()` refuses to run until B19 fills the real values in**.
- **Distal coupling** `[derived]`: `docs/sim/SIM_RESULTS.md` section 5 gives the distal motion if a proximal joint is not compensated (PIP through MCP 15.3 deg, DIP through MCP 17.2, DIP through PIP 11.1; thumb MCP through CMC 13.1, IP through CMC 14.5, IP through MCP 10.8). The module can subtract `coefficient × proximal angle` (coefficient = that motion / the proximal ROM, a linear approximation). The sign is not known (`firmware/NOTES.md` says to fix it on the bench), so `coupling_sign = 0` (off) until B19.
- **Sheath lost motion** `[doc]` `firmware/NOTES.md`: add `SHEATH_GAP_MM × bend (rad)` (0.2 mm per rad) to the spool command; at the 410 deg torso-to-palm path that is 1.431 mm, 16.4 spool degrees on a 5 mm spool. `setSheathBendDeg()` takes the arm's total bend; `sheath_sign = 0` (off) until B4 fixes the sign.

**Calibration steps** (B19 has the equipment and pass values; run the safety gates of `docs/build/BUILDERS_GUIDE.md` section 7 first, bench supply at 6.0 V with a current limit):

1. Ping each of the 15 IDs of a hand on bus B and read the ID register (0x05); fix any mismatch with `docs/electrical/pinout.md`.
2. With torque off and the finger hand-extended against its stop, read the present position: that is `zero_count` (joint 0 deg).
3. Flex the joint by hand to three measured angles (goniometer or a photographed protractor); read the counts. The sign of the change is `dir`, the slope is `k = Δspool deg / Δjoint deg`; the three points check linearity.
4. Coupling sign: hold a distal servo at a fixed count, move the proximal joint through its ROM, read the distal joint angle change; compare with the table above; set `coupling_sign` to the sign that cancels it.
5. Sheath sign: B4 (gap check), then set `sheath_sign`.
6. Load the values into a `HandCalibration`, set `valid = true`, run B20 to B23.

## 4. Grips

All targets are joint angles inside the ranges above. A closing grip stops each joint on its own contact (section 6), so fingers wrap an object joint by joint.

| Grip | Target | Counts as a grasp when | Basis |
| :--- | :--- | :--- | :--- |
| `OPEN` | all joints 0 deg | n/a | extension stops |
| `REST` | published resting posture (section 5), clamped to the ranges | n/a | Lee and Jung 2014 |
| `POWER` | the 15 base joints to the range limit, opposition joint stays 0, stop on contact | at least 2 digits in contact | `[none]` the count of 2 |
| `PINCH` | thumb and index to the range limit, other digits at rest curl, stop on contact | thumb **and** index in contact | `[none]`; the opposition joint is commanded to 70 deg (section 10); whether the pads meet is a B26 finding |
| `HOOK` | finger MCP 0, PIP and DIP to the range limit, thumb open, stop on contact | at least 2 fingers in contact | `[none]` |

The state machine: `TORQUE_OFF` (torque off; named `DISABLED` in the first version, renamed because the Arduino core defines a `DISABLED` macro), `IDLE`, `CLOSING`, `HOLDING` (required digits in contact), `CLOSED_EMPTY` (the closing finished and the required contacts are missing: closed on nothing), `OPENING`, `FAULT`. A new command releases every contact and re-plans from the present state, with no jump in position, speed or acceleration (the quintic starts from the present position, speed and acceleration).

**Lateral (key) grip is not implemented.** It squeezes the thumb pad against the side of the index finger, which needs thumb adduction or opposition and finger-to-finger force across the palm; every joint here is a flexion joint in the same plane, so no joint can produce that force (`cad/palm.scad`: "this hand cannot oppose").

## 5. Synergies and human-like motion

- **Trajectory.** Each joint moves on a minimum-jerk profile (Flash and Hogan 1985, J. Neurosci. 5(7):1688 to 1703): peak speed 1.875 × distance / T, peak acceleration 5.7735 × distance / T², peak jerk 60 × distance / T³ (closed-form properties of the profile, checked numerically in the tests).
- **Speed limits.** The servo-side speed register is written with 50 % of the spec-sheet no-load speed (333 deg/s at the spool, `[none]` for the 50 %, 667 deg/s `[derived]` from 0.09 s per 60 deg) and the planner lengthens a move until its peak speed is under that limit. Through the design ratios that is 424 / 443 / 511 deg/s at the finger MCP / PIP / DIP `[derived]`.
- **Closing duration.** 0.5 s by default: human aperture closure took 480 to 654 ms from peak aperture to end of grasp (Table 1, "Role of vision in aperture closure control during reach-to-grasp movements", PMC2093960, 10 subjects) `[doc]`.
- **Proximal-to-distal timing.** Li et al., "Finger Kinematics during Human Hand Grip and Release", Biomimetics 2023, 8(2):244 (22 healthy adults, sensory glove) `[doc]` report: in flexion the PIP joint moves before the DIP and MCP in most cases (the DIP-MCP order varies); in extension the DIP and MCP move before the PIP; the thumb moves first at the start of a grip and the little finger last, with the four long fingers highly synchronized; thumb MCP before IP is the most frequent flexion order. The module follows that order. **The sizes of the delays** (12 % of the plan between PIP and MCP / DIP, 6 % between the thumb and the long fingers, 12 % for the little finger) **are `[none]`**: the paper's lags are in its supplementary tables, which this repository does not hold. They are tuned in B22. DIP-follows-PIP is carried by this timing; the exact PIP-DIP angle ratio is not in a source this repository holds, so no ratio is coded.
- **Natural rest curl** `[doc]`: Lee and Jung 2014, Int. J. Occup. Saf. Ergon. 20(1):91 to 101, doi 10.1080/10803548.2014.11077038 (40 adults, Vicon; means over forearm and shoulder postures, Tables 3 to 7), flexion in degrees MCP / PIP / DIP: index 28 / 30 / 11, middle 33 / 32 / 12, ring 25 / 36 / 10, little 31 / 39 / 13; thumb CMC / MCP / IP 47 / 39 / 11. The thumb CMC value is in that study's marker convention and above the 15 deg CMC range, so the rest pose clamps it to 15.

Human data used or still TBD for the later human-baseline test (Craig's hard criterion: meet or exceed human numbers):

| Quantity | Human value | Source | This hand |
| :--- | :--- | :--- | :--- |
| Finger ROM, flexion MCP / PIP / DIP | 90 / 100 / 90 deg (AAOS) | `cad/finger_joint.scad` | design equals it `[derived]`; not measured |
| Thumb MCP / IP flexion | 50 / 80 deg (AAOS); 60 / 88 (Barakat et al. 2013) | `cad/finger_joint.scad` | 50 / 80 by design |
| Thumb CMC | flexion 15, extension 20, abduction 70 (AAOS) | `cad/finger_joint.scad` | 0 to 15 only; no abduction, no opposition |
| Functional flexion in daily tasks MCP / PIP / DIP | 61 / 60 / 39 deg | Hume et al., J Hand Surg 1990;15A:240 | inside the ROM |
| Peak joint speed in a fast grip, flexion | long fingers DIP 1110, PIP 1394, MCP 1260 deg/s; thumb IP 738, MCP 375 | Li et al. 2023, Table 3 | below it (section 8) |
| Closing time | 480 to 654 ms | PMC2093960 | 0.5 s default, speed-limited |
| Joint lag sizes, dynamic ROM in rapid grip | **TBD, tried 2026-12-10**: Li et al. 2023 give the lags only as time-normalised feature points in Figure 4 and supplementary Tables S5 to S12; the article page and PDF were read, the supplement could not be fetched (the publisher returned a 500), and no other public source with joint-lag numbers was found | Li et al. 2023 supplementary tables | TBD |
| Grip force (power), adults 20–29, right hand | men 120.9 ± 21.8 lbf = **538 ± 97 N** (54.8 kgf); women 72.5 ± 14.4 lbf = **322 ± 64 N** | Mathiowetz et al., Arch Phys Med Rehabil 1985;66:69-74 (638 adults), values as compiled at websites.umich.edu/~tja/strength/gripStrn.html | not measurable (no force sensor); design claim is about 1.5 to 2.1 kgf per finger (section 6) |
| Pinch force, adults 20–29, right hand | tip 18.2 ± 3.8 lbf = **81 ± 17 N** (women 11.5 ± 2.0 = 51 ± 9 N); key (lateral) 26.4 ± 4.3 = **117 ± 19 N** (women 17.7 ± 2.1 = 79 ± 9 N); palmar 26.3 ± 4.8 = **117 ± 21 N** (women 17.5 ± 2.8 = 78 ± 12 N) | same, pinch pages pinchTipStrn, pinchLateralStrn, pinchPalmarStrn | tip pinch needs thumb opposition (second thumb servo, Craig 2026-12-09); not measurable; no force sensor exists |

## 6. Force limits

- **Torque cap per servo.** Register 0x30 (torque limit, 0.1 % of maximum torque) is written for every servo. Default cap 333 (33.3 %) `[derived]` = rated 1.5 kg·cm / stall 4.5 kg·cm: a stalled finger cannot exceed the servo's rated torque. Hold torque after contact 250 `[none]`. The setter clamps any per-joint cap to 500 `[none]` (half of stall).
- **Stop on contact.** A joint is in contact when its present load (0x3C, duty in 0.1 %) is at least 266 (80 % of the cap) **and** it lags its commanded position by at least 40 counts (3.5 deg at the spool) for 3 consecutive samples, after a 120 ms blanking time at the start of each move. All four numbers are `[none]` and are replaced by B20 (free-motion load and lag). On contact the command freezes 30 counts past the contact position (the squeeze that holds the object), the torque drops to the hold torque, the trajectory stops, and the other joints of the finger keep closing.
- **Feedback rate.** 5 servos are read per 10 ms tick, so each joint is sampled every 30 ms `[none]`; at the speed limit a joint moves up to 10 deg in that time. The torque cap, not the detection, bounds the force during that delay. Bus time per tick `[derived]`: one SYNC WRITE of 15 servos is 128 bytes (1.28 ms at 1 Mbps, 10 bits per byte), each READ is 8 + 17 bytes (0.25 ms) plus the servo's reply delay, which B16 measures. The hand writes 7 data bytes per servo (acceleration, position, time, speed), one more than the 6 that B16's 309-byte bus B estimate assumes: 43 servos in one SYNC WRITE would be 352 bytes, 3.52 ms against B16's 3.7 ms limit `[derived]`, so B16 must be re-run with the real frame.
- **Bus per hand (Craig 2026-12-10, 5:04 PM PT, articulation pick 7).** With the splay servos the hands would put 53 servos on STS bus B (432 bytes, 4.32 ms per SYNC WRITE, over B16's 3.7 ms). Each hand therefore gets its **own STS bus, run by a hand node**: a small microcontroller with its own UART beside that hand's servos (part for the fabricator), because the ESP32-S3's three UARTs are already STS A, STS B and the Dynamixel line (`docs/electrical/pinout.md`). The node masters its hand bus (15 joint servos, the opposition servo and 4 splay servos: 20 servos, plus the palm sensor hub), runs this module's `HandController` with its torque caps and contact rule locally (the same sources: `HandBus` already abstracts the bus), and appears on STS bus B as one device per hand (IDs 82 left, 83 right, proposed) that takes grip commands and reports state. Budgets `[derived]`, at the 7 data bytes per servo above: hand bus SYNC WRITE 8 + 20 × 8 = 168 bytes = 1.68 ms, plus 5 reads per 10 ms tick (1.25 ms plus reply delays), under 3.7 ms; bus B drops to the 13 servos that are not hand servos (99 bytes at B16's 6 data bytes) plus the two node exchanges (about 128 bytes, ESTIMATE), about 2.3 ms. Bench: B70 in `docs/articulation/ARTICULATION_BENCH.md`.
- **Faults.** Temperature 60 deg C derates to the hold torque, 65 deg C (the spec limit is 70) cuts that servo's torque; supply outside 4.8 to 7.4 V (the product-page minimum and the spec-sheet maximum, `docs/overview/SCALE.md` flags the conflict; design is 6.0 V); any servo status error bit; 5 failed reads in a row. A fault cuts torque on that joint only, puts the hand in `FAULT` and refuses new grips until `clearFaults()` finds the joint normal.
- **Not limited:** battery-side current. The module caps torque, not current; summing the hand into the firmware current budget (`firmware/NOTES.md`) is still open.

## 7. Bench procedures

`docs/BENCH_PROCEDURES.md` B19 spool calibration, B20 free-motion load, lag and current availability, B21 torque cap and stop-on-contact force, B22 motion timing against the human data, B23 grip checks. Nobody has run them.

## 8. Known limits: what this tendon hand cannot do against a human hand

1. **Opposition: added as a design (Craig-decided 2026-12-09), not verified.** The V1 thumb CMC axis is parallel to the finger axes (`cad/palm.scad`). A second thumb axis per hand (joint 15, STS3032, IDs 72 left and 73 right) turns the thumb about an axis normal to the palm, so it swings across the palm; see section 10. Whether the thumb pad meets the index pad (true fingertip pinch) is not simulated and is a B26 finding. The lateral (key) grip is still not implemented.
2. **No finger spread.** Every finger joint flexes; none abducts, so a hand cannot spread to span a large object or hold two objects between fingers.
3. **Force is small and not measured.** `docs/overview/SCALE.md`: about 3 kgf at the spool, 1.5 to 2.1 kgf at the finger after an assumed (unsourced) sheath friction, 0.4 to 0.8 kg·cm at the joint, "Grip force and toe push-off are not V1 claims". The hand holds light objects at best. Sheath friction and hysteresis are not modeled (`firmware/NOTES.md`).
4. **Speed.** Human peak flexion speeds in a fast grip are 1110 to 1394 deg/s for long-finger joints (Li et al. 2023). With the 50 % servo derating the finger joints reach 424 to 511 deg/s, 2.2 to 3.1 times slower `[derived]` (thumb IP 418 against 738, 1.8 times; thumb MCP 446 against 375 is not limited). Even at the full no-load servo speed the joints reach 849 to 1023 deg/s (before sheath and spool losses). Rapid grip-and-release (10 cycles in 5 s) will fail the human-baseline speed criterion. **Craig-decided 2026-12-09 (10:19 PM PT):** in the human-baseline tests the hand's speed and grip-force gaps are documented known limits, not failures, and are still tracked as metrics.
5. **No touch (V1 as drawn).** V1 has no fingertip force, pressure or slip sensors. **Changed 2026-12-10, 5:04 PM PT (Craig, pick 5 of `docs/articulation/ARTICULATION_OVERVIEW.md`):** the chore roadmap (E31, touch and force sensing) overrides the earlier "none may be added" line; MEMS-barometer pad sensors in the five fingertips and the palm heel are added by `docs/articulation/HANDS_WRISTS.md` section 3. Until they are built, the rest of this item describes the hand: Contact is inferred from motor duty and position lag. Load is duty cycle, not newtons (`[doc]` memory table), so object weight, grip force and slip are not measurable; the module cannot tell a finger on an object from a snag in a sheath. Object size is known only from where the joints stop.
6. **Latency.** 30 ms between samples of each joint means the finger presses on (up to the torque cap) for a few samples before it stops.
7. **Each joint is independent.** There is no mechanically adaptive underactuation: wrapping an object depends on the per-joint stop, and the stepped spools' residual loop error (Lock 4) is not re-simulated (`docs/overview/POLISH_NOTES.md` item 27).
8. **Ranges.** Extension stops are 0 (no hyperextension), against a human finger that extends past neutral; thumb CMC has 15 deg of flexion and no abduction (AAOS 70).
9. **Unverified servo facts.** Present-current feedback (B20), the load behavior at the torque limit (does the duty saturate at the cap?), the STS bus reply delay and the thermal limit of holding at 250 (B21).
10. **Build status.** The mismatched bracket in `firmware/src/main.cpp` (`BalanceOffsets trim = {0.0f, 0.0f);`) is fixed, and CI now runs the PlatformIO build of the firmware (see `docs/DECISIONS.md`, follow-up section). The hand sources also compile on their own with `-std=c++11 -Wall -Wextra -Werror` (the host tests). `main.cpp` does not call the hand module yet.

## 9. Tests

`pytest test/firmware/test_hand.py` compiles `firmware/src/hand.cpp` and `firmware/src/hand_bus_sts.cpp` (the real firmware sources) with `test/firmware/hand_harness.cpp` and a stand-in `test/firmware/arduino_stub/Arduino.h`, then drives them through ctypes. A C++ compiler is required (`g++`, `clang++` or `c++`, or the command in `HAND_CXX`); CI has `g++`. The tests cover the quintic and speed-limit math, the synergy order, the STS frames against the existing `main.cpp` packet, the contact detector, every grip and the grasp rule, and the controller on a simulated servo bus (stop on contact, torque cap never exceeded, staggered closing, smoothness, retargeting, faults, calibration signs). The simulated servo is a first-order follower with a load proportional to position error, so the tests check the module's logic, not how a real STS3032 behaves; B20 to B23 do that.

## 10. Second thumb axis: opposition (Craig-decided 2026-12-09)

Craig approved adding one more thumb servo per hand (thumb opposition/rotation across the palm) to enable a true fingertip pinch. This section is the design; nothing is built or measured.

### Servo
- **Choice: Feetech STS3032, the same servo as the other finger joints.** Same STS family and bus B, 6 V, body 23.2 x 12.1 x 28.5 mm, 20 g, stall 4.5 kg-cm and rated 1.5 kg-cm at 6 V, stall 1.2 A `[doc]` (`docs/overview/SCALE.md` servo table). No alternative is needed: the opposition joint turns the thumb about its base and carries no more load than the existing thumb CMC joint, which is an STS3032. Price and mass are the BOM line for the STS3032 (`docs/parts/BOM.md`).
- **Where it sits:** in the torso servo pack with the other hand servos (`docs/overview/SCALE.md`: the pack is one torso pack, tight but fits on volume). Two more servos add 2 x 8.0 cm3 = 16 cm3 of servo body `[derived]` (23.2 x 12.1 x 28.5 mm). Whether the pack bracket has room is for the fabricator (TBD).
- **IDs:** 72 (left) and 73 (right), the next free IDs after 71 (`docs/electrical/pinout.md`). They are not contiguous with the hand IDs 23-37 and 38-52, so `HandController::id()` maps joint 15 to `opp_id_`.

### Joint and CAD
- **Axis:** Z, normal to the palm plane, through the thumb CMC axis of the palm (x = -8, y = -10). Rotation about Z swings the thumb across the palm in a plane parallel to the palm. 0 deg = thumb beside the palm, as drawn today; positive = toward the fingers.
- **Range:** 0 to 70 deg, the AAOS thumb CMC abduction value (`cad/finger_joint.scad` `thumb_cmc_abd`) `[doc]`.
- **Lift:** in the palm plane the thumb overlaps the straight fingers from about 25 deg (OpenSCAD pose renders, this pass). The thumb is therefore carried on a riser that lifts it 12 mm above the palm top (palm depth 10 mm plus a 2 mm gap `[none]`), so it passes over the palm and the straight fingers. Renders at 0 and 70 deg with `--hardwarnings`: `cad/thumb_opposition.scad`.
- **Turret:** a vertical 13 RW hypodermic pin (OD 2.41 mm, the stock pivot pin) is the opposition axis; a drum of radius 6 mm `[none]` on the moving part is the tendon pulley. Tendon routing from the drum to the wrist face, the two extra sheath seats, the bearing and the strength are **not drawn: TBD for the fabricator**.
- **Thumb pad orientation.** Swinging across the palm does not turn the thumb pad to face the finger pads. Whether the pad meets the index pad depends on the turret lift and on thumb and index flexion; this is not simulated. B26 checks it.

### Firmware
- Joint index 15 (`HandConfig::OPPOSITION_JOINT`), 16 joints per hand. The 15 base joints keep their indices and IDs.
- `PINCH` commands the opposition joint to `PINCH_OPPOSITION_DEG` = 70 deg `[none]`, moves with the thumb in the synergy (no extra lag `[none]`), and stops on contact like the other joints. `POWER`, `HOOK`, `OPEN` and `REST` leave it at 0 `[none]`.
- A contact on the opposition joint counts as thumb contact for the grasp rule.
- Torque caps are unchanged: 333 closing, 250 hold (`docs/DECISIONS.md`).
- Spool ratio: drum radius 6 mm / spool radius 5 mm = 1.2 `[none]`; the calibration gate (`valid`) still applies, and no uncalibrated bench mode is added.

### Bus timing (B16 recheck)
SYNC WRITE frame = 8 + count x (1 + n) bytes, n = data bytes per servo. Bus B had 43 servos; with 2 opposition servos it has 45.
- V0.8-style frame, n = 6: 8 + 7 x 45 = 323 bytes = 3.23 ms at 1 Mbps; with the 1.2 margin 3.88 ms `[derived]`.
- Hand-module frame, n = 7: 8 + 8 x 45 = 368 bytes = 3.68 ms; with the 1.2 margin 4.42 ms `[derived]`.
- The loop is 10 ms, so both fit, but the margined hand-module frame (4.42 ms) is above the 3.7 ms limit written in B16, which assumed 309 bytes. B16's limit and byte count need updating when B16 is run.
