# ELECTRONICS.md — Unit-1 wiring, harness and system interconnect (6S, AK45-10 knees, rear pod)

**Status (2026-12-10, Jade).** First issue of the wiring documentation; until now none existed. It covers the system one-line diagram, the power path with the controlled stop, the 6S wire gauges, the harness build spec for all six sizes (S, HD-S, M, HD-M, L, HD), the connector and labeling scheme, the AK45-10 CAN bus, the safety signals (kill sense, power sense, BMS trip, leg cut), the head and torso electronics (eye LEDs, IR receivers, speakers and amplifier, fan) and the SBC-to-ESP32 USB link. The machine-readable versions are the KiCad-format netlist `hardware/schematics/unit1_interconnect.net` and the wire list `hardware/schematics/harness_wirelist.csv`, both generated with the tables in section 11 by `hardware/schematics/gen_interconnect.py` (a test in test/electrical/test_electronics.py fails if any of them is stale).

**What this file does and does not change.** No approved spec is changed: the sizes, the 27.2 kg cap, the AK45-10 knees, the 6S packs, the rear pod (GV200 main, two EV100AAANA group contactors, the two-board mini-blade fuse PCB), the joint-stop decisions and the STS3250 ankles are taken as given. The BOM, `docs/overview/SYSTEMS_SPEC.md` section 11, `docs/electrical/POWER_6S.md` and the firmware are other jobs' files and are not edited here; where this file proposes a different value (the 6S gauges, the pins, the CAN topology), it says so, and the owner applies it once it is accepted. Pins nobody had assigned are added as rows to `docs/electrical/pinout.md`, marked as proposals; the firmware does not use them yet.

**Labels.** *Jade's call for Craig's review* = an easy call made here. *Needs Craig's OK* = a hard call; the conservative option is stated. *For the fabricator* = parts, stock, vendors and build questions, never Craig's. Every run length, current and mass is an **estimate** unless a source is named; anything unsourced is **TBD**.

Sources read: `docs/overview/SYSTEMS_SPEC.md` sections 4, 6–9, 11 and 16, `docs/electrical/pinout.md`, `docs/parts/BOM.md`, `docs/overview/SCALE.md`, `docs/electrical/POWER_6S.md`, `docs/electrical/POWER_DIST_FIT_OPTIONS.md`, `docs/mechanical/GAIT_GAP_PROPOSAL.md` section 14, `firmware/include/knee_ak45_config.h`; the [rftools.io AWG chart](https://rftools.io/reference/values/awg-wire-gauge/) and the [Telewire AWG guide](https://www.telewiretech.com/blogs/technical-resources/a-guide-to-awg-american-wire-gauge-for-custom-cable-wire-harness-assemblies) (both fetched 2026-12-10); the [ESP32-S3-DevKitC-1 v1.1 user guide](https://documentation.espressif.com/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html) header tables (fetched 2026-12-10); the [ESP-IDF TWAI page for the ESP32-S3](https://docs.espressif.com/projects/esp-idf/en/v5.2/esp32s3/api-reference/peripherals/twai.html) ("The ESP32-S3 contains 1 TWAI controller").

## 1. System one-line diagram

```mermaid
flowchart LR
  subgraph PACK["6S pack, 18.0-25.2 V (XT150)"]
    BT1[BT1 pack]
    BMS[U1 TinyBMS + LEM sensor]
  end
  subgraph POD["Rear electronics pod"]
    K1[K1 GV200 main]
    F0[F0 MEGA 125 A]
    BB["+B bus bar"]
    K2[K2 EV100 non-leg]
    D1[D1 ideal diode]
    BANK["C1 reserve bank: one 10S Maxwell BCAP0350 string, 35 F, 27 V, 536 cm3 bare"]
    K3[K3 EV100 leg]
    FB1N["FB1 input board, non-leg section (8)"]
    FB1L["FB1 input board, leg section (5 + 2 knee)"]
    SAFE["U3 safety board: 15 s watchdog, cut latch, K3 driver"]
  end
  subgraph PELVIS["Pelvis bay (torso at L, HD)"]
    CONVL["Leg converters: hip L/R, ankle L/R (11.5 V), logic 5 V"]
    CONVN["Non-leg converters: arm L/R (11.5 V), hand L/R, toes+arm L/R, head (6.0 V), SBC (12.0 V)"]
    FB2["FB2 output board (17)"]
    CTRL["Controller board: ESP32-S3 DevKitC-1, isolated CAN transceiver, opto inputs, bus buffers"]
  end
  BT1 --> F0 --> K1 --> BB
  BMS -. contactor output .-> K1
  BB --> K2 --> FB1N --> CONVN --> FB2
  BB --> D1 --> BANK
  D1 --> K3 --> FB1L --> CONVL --> FB2
  FB1L -->|"15 A, 10 AWG"| KNEEL[AK45-10 left knee]
  FB1L -->|"15 A, 10 AWG"| KNEER[AK45-10 right knee]
  FB2 --> LOADS["Limb hubs: hips, ankles, shoulders, hands, toes, elbows+forearms, head; SBC jack; controller 5 V"]
  SAFE -. holds .-> K3
  CTRL -->|"CAN 1 Mbps, GPIO 13/14"| KNEEL
  CTRL --> KNEER
  CTRL -->|"LEG_CUT GPIO 1"| SAFE
  BB -. "KILL_SENSE GPIO 15" .-> CTRL
  BT1 -. "POWER_SENSE GPIO 21" .-> CTRL
  SBC[Jetson SBC] <-->|"USB, VBUS cut"| CTRL
  BMS -. "isolated USB-UART" .-> SBC
  SBC -->|"I2S + 5V_AUX"| AMP[Amplifier + 2 chest drivers]
  DOCK["Pod rear-face pogo contacts"] -->|"7.5 A fuse + ideal diode"| BB
```

Ground: one star at the pack negative (`docs/electrical/pinout.md`); every converter in the repo is non-isolated, so all returns, the logic ground and the USB ground are the same net (`-B` in the netlist). The only isolation barrier is inside the CAN transceiver (section 5).

## 2. Power path and the controlled stop

The structure is the approved one (Craig, 2026-12-09 11:23 PM PT controlled stop, `docs/mechanical/GAIT_GAP_PROPOSAL.md` sections 14.4 and 14.7; rear pod option A, 11:56 PM PT). This section fixes where each contactor, coil and sense point sits so the harness can be built; the wiring choices are Jade's calls for Craig's review.

**S pod layout (Craig approved the 7.5 mm shift at 3:27 AM PT and the in-pod contents layout at 4:01 AM PT, d5278be; `docs/DECISIONS.md`).** The S pod keeps its envelope and the dock `POD_X` (S 138.0 mm), but its contents centroid sits **7.5 mm forward** of the envelope centre, **50.5 mm from the front face**, which puts the pack (450 g), the reserve bank and the second contactor (380 g) in the front half of the pod (`bom/power_dist_study.py` `POD_FWD_MM`). The S CoM is then +0.007 mm from the ankle axis (+0.0 mm rounded; ESTIMATE). The 125 A MEGA at the S pack terminals (Jade's call above) sits in that front half too.

| Node | What it is | Fed from | Dies when |
| :--- | :--- | :--- | :--- |
| PACK+ | pack side of K1 | pack via XT150 | pack or its connector fails |
| +B | main bus bar, load side of K1 and the 125 A MEGA | K1, F0 | K1 opens (E-stop, service disconnect, BMS trip) or F0 opens |
| +NL | non-leg input-fuse bus | +B via K2 | +B dies (K2's coil is on +B, so it drops with it: no extra E-stop pole needed) |
| +L | leg bus and reserve bank | +B via the ideal diode D1; the bank C1 | the bank is exhausted |
| +LEG | leg input-fuse bus (hips, ankles, logic, both knees) | +L via K3 | LEG_CUT, the 15 s watchdog, or the service disconnect |

- **K1 coil loop (no firmware in it):** PACK+ → 5 A coil fuse at the tap → service disconnect pole A → E-stop NC pole → coil driver U2 (enabled by the TinyBMS contactor output, 250 mA, which cannot drive the coil directly) → GV200 coil. Pressing the E-stop or tripping the BMS opens K1; +B collapses; K2 drops at once (non-leg loads cut); the legs and logic run on, from the bank through K3.
- **K3 coil loop:** +L → 3 A coil fuse → service disconnect pole B → safety board U3 → EV100 coil. U3 holds K3 closed until (a) LEG_CUT goes HIGH (firmware, end of the lowering), (b) its hardware timer reaches **15 s** after +B was lost (Craig's watchdog, `docs/mechanical/GAIT_GAP_PROPOSAL.md` 14.4), or (c) the service disconnect opens. The cut is latched; the latch resets only when +B returns.
- **Service disconnect (3 poles):** A opens the K1 coil loop, B opens the K3 coil loop (robot limp at once), C closes the bank discharge resistor (about 1.06 Ω, below 5 V in 60 s at 6S, `docs/electrical/POWER_6S.md` section 7). The switched bleeder (about 10.6 Ω) is on the same pole or a relay (fabricator).
- **Bank placement:** load side of K1 (14.7), on +L through a **charge limiter** in series with the bank, bypassed by a diode for discharge (Jade's call for Craig's review). Without the limiter the 35 F string would pull an uncontrolled inrush through D1 at every power-up. With a 5 A limit (estimate), the 10S supercap option charges to 18.3 V in about 35 × 18.3 ÷ 5 = **128 s** after power-up; the real wait depends on the bank chemistry Craig has not picked yet. The firmware must not stand the robot before the bank is charged: that is folded into POWER_SENSE (section 6).
- **Bank fuse:** **30 A on 6 AWG** between the bank and +L (Jade's call for Craig's review; replaces the 15 A). A bank-feed fuse must not open during an emergency lowering, so it is sized above the 18.5 A worst lifted-window bus current with margin for the MINI derating (30 A: 24 A allowed at 40 °C, 22 A at 60 °C, 20 A at 80 °C). The bank feed wire is 6 AWG (power-transmission ampacity 37 A ≥ 30 A; 10 AWG at 15 A was short). The bank-feed fuse requirement itself is settled as Jade's call (row 23 of the 12:35 AM PT review in `docs/DECISIONS.md`; `docs/electrical/RESERVE_BANK_ELECTRONICS.md` section 3). **Its interrupt rating must exceed the bank's prospective short-circuit current** (bank ESR TBD; the Littelfuse 297 interrupts 1 kA at 32 V), fabricator check.
- **Charge path:** the 3 + 3 pogo contacts (Craig-approved t327u; **moved from the spine to the pod's rear face, Jade's call for Craig's review, 2026-12-10**) feed +B through a 7.5 A fuse, a 7th PN Labs Protect module (over-voltage trip 26.2 V; the TinyBMS in contactor mode does not open the contactor on an over-voltage fault) and an ideal diode, so the exposed contacts are dead when the robot is off the dock. The dock cable carries its own 7.5 A fuse (`docs/electrical/CHARGING_DOCK.md`). Charging current then flows +B → F0 → K1 → pack, so a BMS charge fault (K1 open) stops it. 5 A is the 1C charge of the 5 Ah packs (`docs/electrical/POWER_6S.md` section 5); 3 contacts × 2 A = 6 A covers it (`docs/overview/SYSTEMS_SPEC.md` section 1).

## 3. Wire gauges for 6S

The generated gauge table is in section 11. Findings:

- **G-1, decided by Craig (2026-12-10, 1:09 AM PT): 1/0 AWG main feed, 125 A MEGA kept.** Before the decision: `docs/overview/SYSTEMS_SPEC.md` section 11 cited the rftools/Telewire "bundled power-transmission column" with **2 AWG 130 A**. The rftools table gives **94 A** for 2 AWG in that column; 130 A is the NEC 310.16 **90 °C** column for no more than three conductors (Telewire), not the power-transmission column. At 94 A the fuse rule (fuse ≤ wire ampacity) failed: 125 A > 94 A. On the 90 °C column it passed (125 ≤ 130), but with the 40 °C inside-the-skin ambient that column derates by 0.91 (Telewire, NEC 310.15(B)) to 118 A, which fails again. The 6S bound (91.6 A) itself is under 94 A, so this was a protection-coordination error, not an overload. **Applied:** MAIN-FEED is **1/0 AWG**, power-transmission ampacity **150 A**; 91.6 A ≤ 125 A ≤ 150 A, so the fuse rule holds. Copper: about +0.3 m × 2 × (53.49 − 33.63) mm² = 11.9 cm³ ≈ **+107 g at S** (HD-S +115, M +123, HD-M +131, L and HD +139 g, scaled by s). Option (b), 1 AWG with a 100 A MEGA (about +47 g at S), was not chosen. The harness table (section 11) and the wire list now carry 1/0 AWG. Lugs, crimp tool and terminals for 1/0 AWG: for the fabricator.
- **MEGA position, S and M (Craig's call, 4:43 AM PT; was Jade's call for Craig's review, now resolved):** on S and M the pack now sits in the rear pod (Craig 12:36 AM PT, commit 53a38ac), so the **125 A MEGA fuse F0 goes in the pod at the pack terminals**, ahead of K1. The unfused 1/0 run (pack terminals → F0) is then **a few cm** (50 mm used in the wire list, ESTIMATE) instead of the about 0.2–0.4 m co-located main feed. The rest of that main feed (F0 → K1 → bus bars) is fused. **HD-S keeps its pack in the pelvis**, so its unfused run stays about 0.3 m × s (322 mm); HD-M, L and HD are not changed by this call (their packs are not in the pod). The wire list splits MAIN-FEED into **MAIN-UNFUSED** (pack → F0) and **MAIN-FUSED** (F0 → K1 → bus bars); for the sizes with the pack in the pelvis the fused part is not separated (0 mm listed, TBD). Total 1/0 length is unchanged, so the copper mass is unchanged.
- **Unfused run in the S and M pods (regen and dock job note, main 0d2d623): fused by the MEGA position above; no separate justification needed.** The note calls it a "2 AWG" run; since Craig's G-1 decision (1:09 AM PT) the main feed is **1/0 AWG**, so the run is 1/0. With F0 in the pod at the pack terminals, the only unfused conductor between the pack + terminal and F0 is **50 mm** (a few cm, ESTIMATE) on S and M, against **about 0.2–0.4 m** if F0 stayed in the pelvis (POWER_6S section 10). Numbers (supply + return loop, copper 1.724e-8 Ω·m, 1/0 AWG 53.49 mm²): the 50 mm loop is **32 µΩ**, so **3.0 mV and 0.27 W** at the 91.6 A battery-side bound; the 0.3 m loop would be 193 µΩ, 17.7 mV and 1.62 W. A bolted fault anywhere past F0 is cleared by F0 (125 A MEGA; 91.6 A bound ≤ 125 A ≤ 150 A wire). A fault inside the 50 mm unfused stub is not cleared by F0; it is left to the pack BMS discharge/short-circuit cut-off, whose trip level and the packs' prospective short-circuit current are **TBD** (`docs/overview/SAFETY.md` H5). The shorter stub lowers that exposure: 50 mm of cable and two terminations instead of 0.2–0.4 m running through the pod wall. The BOM's "Main-feed extension at S and M" row (1/0 AWG) is the length past F0, so it is fused. For the fabricator: route F0 within a few cm of the pack terminals in the S and M pods.
- **Where the 125 A MEGA sits at S and M: in the pod, at the pack terminals (Craig's call, 4:43 AM PT, upgrading the Jade's call of 2:25 AM PT; resolved).** Comparison of the two places, S and M (HD-S keeps its pack and F0 in the pelvis):

| | F0 in the pod at the pack terminals (chosen) | F0 in the pelvis |
| :--- | :--- | :--- |
| Unfused 1/0 run, pack terminals → F0 | **50 mm** (few cm, ESTIMATE) | **about 0.2–0.4 m** through the pod wall (POWER_6S section 10) |
| Loop resistance, supply + return (1/0 AWG 53.49 mm², 1.724e-8 Ω·m) | 32 µΩ | 129–258 µΩ |
| Drop / loss at the 91.6 A bound | 3.0 mV / 0.27 W | 11.8–23.6 mV / 1.1–2.2 W |
| Fault in the unfused stub (pack short-circuit current not in the repo, TBD) | 50 mm of cable and two terminations exposed | 0.2–0.4 m exposed, through the pod wall |
| Space | MEGA + holder 70 × 40 × 35 mm = 98 cm³ (GUESS, holder not selected): **+4.8 mm pod depth at S, +3.8 mm at M** if it is not already in the pod demand (the pod model counts contactors, fuse boards, sensors and bank; the MEGA is in the pelvis core set) | no pod depth; takes 98 cm³ of the S/M pelvis core bay, which lost the pack to the pod |

  Space with the second series contactor: the backlog second-contactor study (`docs/electrical/CONTACTOR_FIT.md`, on main) decided as a Jade's call that **the second contactor stays in the pod** and **the torso follows the pod**: torso S 116.0 mm, M 93.3 mm (pod depth with the contactor). The grown pod with the contactor is S 116.0 / M 93.3 mm, so it is flush with that torso. Adding the MEGA + holder (98 cm³) on top gives **S 120.7 mm (+4.8) and M 97.1 mm (+3.8)**, i.e. about 4.8 / 3.8 mm beyond the torso that follows the contactor pod, unless the MEGA is already inside the pod demand (it is in the pelvis core set of `bom/pelvis_packaging.py`). The unfused-length gain (50 mm against 0.2–0.4 m) does not depend on this, so the pod position stands; the extra 4–5 mm of pod/torso depth is for the fabricator and the contactor-fit job to absorb. For the fabricator: an in-pod MEGA holder position at the pack terminals on S and M.
- **Knee feeds: 15 A on 10 AWG checks out** (the 6S job's proposal): bound 10 A (the AK48-2405's maximum output, DRV 1.1; the DC input is at most the phase current), fuse 15 A ≥ 1.25 × 10 A, ampacity 15 A ≥ fuse, 0.15 % drop at L and HD. 12 AWG would cap the fuse at 7.5 A, under the 10 A bound, so 10 AWG is the minimum. **Connector caveat:** the driver's XT30(2+2) may not take a 10 AWG conductor (its accepted size is TBD, fabricator). If it does not, the reduction is a pigtail of at most **100 mm** rated by the chassis-wiring column (16 AWG 22 A ≥ the 15 A fuse), Jade's call for Craig's review; the XT30's own current rating against the 15 A fuse is TBD.
- **Converter inputs resized for 6S (Jade's call for Craig's review).** The input currents fell by about a third at 18.0 V, so every input fuse and wire is re-picked with the rule in section 11 (fuse ≥ 1.25 × bound, wire ampacity ≥ fuse): hips 20 A / 8 AWG → **10 A / 10 AWG**, ankles 10 / 10 → **7.5 / 12**, arms and hand packs 15 / 10 → **10 / 10**, head 5 / 12 → **5 / 14**, SBC 7.5 / 12 → **5 / 14**, logic 3 / 12 → **3 / 16**; toes+arm unchanged. Tighter fuses clear a converter-input fault faster, which the 6S job noted the kept values did not. This replaces the 6S job's "keep every fuse value" call only if accepted; the BOM and `docs/overview/SYSTEMS_SPEC.md` section 11 still carry the 4S values.
- **Hip outputs:** the hip branch bound fell from 15.7 A to 10.8 A when the knee left it, so **15 A / 10 AWG** replaces 20 A / 8 AWG (Jade's call for Craig's review). All other outputs are unchanged by 6S and keep their approved values.
- **Copper:** about 54–70 g **more** power copper per robot than the same runs at the 4S gauges (section 11), because the main feed is now 1/0 AWG and counted in that table (branch copper alone is still about 53–69 g less). **Flag for the BOM and mass job:** the geometric runs here give about **0.60–0.78 kg** of branch copper (plus about 0.29 kg for the 1/0 AWG main feed at S, 0.18 kg as 2 AWG), against the BOM's 3.6 m / 8.4 m / 3.6 m run model behind the "about 1.73 kg at S" in `docs/overview/SYSTEMS_SPEC.md` section 11. Both are estimates; the BOM figure is the conservative one and is not changed here.
- **Fuse positions:** 15 input + 17 output on the two fuse boards (32, as the 6S job found), plus 4 on the safety board (bank and the three coil circuits) and 1 charge fuse at the pod rear-face contacts: **37** against the 30 Keystone 3568 holders in the BOM. The input board needs **two separate bus sections** (non-leg after K2, leg after K3); the original single bar-fed input bus does not work with the controlled stop. For the fabricator: the board layout and 7 more holders.

## 4. Harness build spec

**Run lengths** are in section 11 per size (one-way, mm). Order wire as 2 × run for each pair, × 2 for left/right circuits, plus **15 % cutting allowance** (Jade's call). Run lengths are estimates from the body proportions of `sim/variants.py` (link 110 mm × s, torso 0.288 H, shoulder width 0.259 H); measure on the first printed frame of each size before cutting a production set.

**Segments and disconnects (Jade's calls for Craig's review).**

| Segment | Content | Disconnect |
| :--- | :--- | :--- |
| Pod internal | K1, F0, bus bars, K2, D1, bank, K3, fuse boards, safety board | ring lugs on studs (bus bar, contactors); MINI fuses in holders |
| Pod → pelvis bay | converter input pairs, coil and sense pairs | ring lugs at the fuse board studs, crimped at the converter end; no in-line connector (short, fixed) |
| Leg harness (per leg) | hip output pair, ankle output pair, toe sub-branch pair, knee feed pair, CAN pair + CAN_GND, Dynamixel and STS A data pairs | **one keyed, polarized power connector and one signal connector at the hip** so a leg can be removed; power contacts ≥ 15 A at 25.2 V DC each (≥ the largest fuse in the leg, the 15 A knee and hip fuses); part TBD (fabricator) |
| Arm harness (per arm) | arm output pair, elbow+forearm sub-branch pair, Dynamixel and STS B data pairs | one keyed power and one signal connector at the shoulder; power contacts ≥ 15 A; part TBD |
| Head harness | head output pair, STS B data, eye LED pair | one keyed connector at the neck base; part TBD |
| Torso | hand-pack output pairs, SBC jack lead, USB link, I2S, speakers, fan | ring lug or fork at the converter end; the vendor connectors at the loads |

- **Through the joints:** the 7 mm neutral-axis wire tunnel (`docs/overview/SCALE.md`, sized for about twelve 32 AWG sensor conductors) **cannot carry 10–12 AWG power pairs**. Power and bus pairs run along the outside of each bone, under the skin, with one **service loop per joint group** (50 mm at S, × s; included in the run lengths) at the hip, knee, shoulder, elbow and neck, lying in the plane of the joint's main axis so it rolls rather than kinks. Minimum bend radius TBD (silicone wire OD and the vendor's bend radius are for the fabricator). Sheaths and tendons share the route at the shoulder and wrist (`docs/overview/SCALE.md`); keep power pairs on the opposite side of the bone from the Bowden sheaths.
- **Strain relief:** a printed P-clip or cable-tie anchor within 30 mm of each side of every service loop and at every connector; no load on a crimp.
- **Twisting:** every power pair (+ and return) is twisted, about one twist per 25 mm (Jade's call; reduces the loop area of the 10–19 A pairs next to the data lines). The CAN pair is twisted-pair cable; data pairs are twisted.
- **Servo power fan-out (limb hubs).** A Dynamixel or Feetech 3-pin cable must not carry more than one servo's stall current: each limb's branch pair lands on a **limb hub** (a passive board with one 3-pin socket per servo, all sockets paralleled: GND, VDD, DATA), and each servo takes its own vendor cable from the hub. The **Dynamixel star hub** (ROBOTIS 3P Extension PCB) carries DATA and GND only, no VDD between spurs (Craig-approved, `docs/overview/SYSTEMS_SPEC.md` section 10). The limb hubs carry up to 10.8 A (hip), 10.5 A (shoulder) and 19.2 A (hand pack): the ROBOTIS 3P Extension PCB's current rating is TBD, so a custom limb hub is the default where it is not rated (fabricator).
- **Voltage-class protection on STS A (Jade's call for Craig's review).** STS A carries both the 11.5 V STS3250 ankles and the 6 V STS3032 toes on one data line. A 6 V servo plugged into the 11.5 V hub is over its 7.4 V maximum. Rule: the ankle hub sits on the ankle stage with **exactly two sockets**, the toe hub on the shin with **exactly five**, no spare sockets, each hub labeled with its voltage band color (below), and the data line between them carries DATA and GND only (no VDD). The same rule applies on STS B between the 6 V arm and hand hubs and the head hub (all 6 V, so no class conflict there).

**Labeling scheme (Jade's call for Craig's review).** Every conductor carries a printed heat-shrink label at both ends, 20–30 mm from the termination, with the circuit ID from the wire list (`hardware/schematics/harness_wirelist.csv`), the side and the polarity, for example `KNEE-L +`, `KNEE-L -`, `OUT-HIP-R +`, `CAN-L H`. Voltage band: a 10 mm colored heat-shrink band next to the label on every positive conductor and on every hub:

| Band | Net | Voltage |
| :--- | :--- | :--- |
| orange | PACK+, +B, +NL, +L, +LEG, knee feeds, converter inputs, coil and charge circuits | 18.0–25.2 V |
| yellow | 11.5 V branches (hips, ankles, arms) | 11.5 V (worst case 11.96 V) |
| blue | 6.0 V branches (hands, toes, elbows+forearms, head) | 6.0 V (worst case 6.25 V) |
| white | SBC branch | 12.0 V |
| green | logic 5 V and 5V_AUX | 5 V |
| grey | 3.3 V signals, data pairs, CAN | logic |

Insulation colors: red for positive, black for every return, the signal colors free. The bands, not the insulation, carry the voltage class, because one red wire color is easy to stock.

## 5. AK45-10 knee CAN bus

- **Controller:** ESP32-S3 TWAI on **GPIO 13 (TX) / 14 (RX)** (Jade's call, `docs/overview/SYSTEMS_SPEC.md` 16.2; in `firmware/include/knee_ak45_config.h`). The ESP32-S3 has **one** TWAI controller (ESP-IDF TWAI page), so there is no "second CAN bus" on the MCU.
- **Topology (Jade's call for Craig's review; changes 16.2's end-fed layout, which was also a Jade's call):** a linear bus **left knee ↔ pelvis ↔ right knee**, with the transceiver tapped in the middle on a stub of at most **100 mm** and a **120 Ω terminator at each knee end**. Bus length = left run + right run: **624 mm at S, 812 mm at L and HD** (section 11). The end-fed layout of 16.2 (S3 → left knee → right knee) runs down one leg and back up, about 1.5 × as long, and crosses the left hip twice. Each AK48-2405 joins through its own 30 AWG, 100 mm CAN pigtail (DRV 1.5); that pigtail is a stub, so the terminator sits at the end of the harness **just past the knee's XT30 tap**, not inside the driver. The 16.2 text is the firmware job's to update if this is accepted; the firmware is not affected (same pins, same IDs 4 and 10).
- **Termination decision (B32 step a, power off, terminators out):** CAN_H–CAN_L about 60 Ω → both drivers already terminate: fit none; about 120 Ω → one driver terminates: fit one 120 Ω at the other end; open → fit both. With the mid-bus tap the transceiver end is not a bus end and is never terminated.
- **Transceiver (requirement, part for the fabricator):** ISO 11898-2 high speed, ≥ 1 Mbps, 3.3 V logic I/O, bus pins surviving a short to 25.2 V; **isolated, with its own isolated bus-side supply** (Jade's call already in 16.2). The bus-side reference (`CAN_GND`) is a third conductor in the CAN cable, tied to `-B` at one point only: the knee-feed return lug on the leg-section input board. Do not also tie it at the drivers' end (each driver's CAN reference is already its power negative, DRV 1.4.2).
- **Cable:** 120 Ω characteristic-impedance shielded twisted pair, 22–24 AWG, plus the CAN_GND conductor; shield drained at the controller end only (Jade's call). Part TBD (fabricator).
- **TinyBMS: not on the knee bus (Jade's call for Craig's review).** Sharing would need the BMS at 1 Mbps (its CAN bit rate and frame IDs are not sourced: TBD) and would add frames to a bus already at 16–19 % load (16.2) that the knee safety timeout (50 ms) depends on. Instead the TinyBMS's **isolated USB-UART cable** (already in the BOM set) goes to an SBC USB host port; the SBC reads pack current, cell voltages and state of charge (the dock speech needs it, `docs/overview/SYSTEMS_SPEC.md` section 1) and forwards the pack current over the USB link for the current-limit cross-check. The BMS stays out of every safety path (it acts only through K1, section 2), which is what `docs/electrical/pinout.md` already says.

## 6. Safety signals

| Signal | GPIO | Direction | Circuit (Jade's call for Craig's review) | Healthy / trip | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| KILL_SENSE | 15 | in | +B (load side of K1 and F0) → **4.7 kΩ at the bus-bar end** → about 10 V zener → opto LED → return. Opto transistor: collector 3.3 V, emitter to the GPIO with a 10 kΩ pull-down | HIGH = +B present; LOW = E-stop, BMS trip, service disconnect, main fuse, or a broken wire | pin in firmware (16.7) |
| POWER_SENSE | 21 | in | comparator board on PACK+ (tap with its own resistor at the tap end): output true when **PACK+ ≥ 18.3 V falling threshold (±1 %, hysteresis ≥ 0.5 V) AND bank ≥ 18.3 V**; drives a second opto as above | HIGH = pack present above the lowering trigger and the reserve charged; LOW = pack or connector lost, pack below 18.3 V, or reserve not ready | pin in firmware (16.7); the bank-ready AND is new |
| BMS trip | — | — | no separate wire: a BMS trip opens K1, which KILL_SENSE sees (+B collapses within milliseconds: the only load left on +B is the sense divider and the K2 coil) | — | `readBmsTrip()` may stay false |
| LEG_CUT | **1** (proposed) | out | GPIO → 1 kΩ → 100 nF to ground (about 0.1 ms) → safety board latch input with a ≥ 20 ms qualification; external **10 kΩ pull-down** at the pin | LOW = run; HIGH ≥ 20 ms = cut K3 (latched) | new; firmware `cutRequested()` exists, pin constant not yet in firmware |
| SERVO_ENABLE | 5 | out | existing pin; buffered to the ON/OFF inputs of the 11 servo converters (not the SBC or logic converters); 10 kΩ pull-down (`docs/electrical/pinout.md`). ON/OFF polarity and threshold of the TDK part TBD (fabricator) | HIGH = servo rails on | existing; the converter fan-out is new |

- **Why LEG_CUT is active-high with a pull-down (not fail-safe to cut):** a reset or a dead MCU must not drop the legs of a standing robot (the AK45-10 back-drives at only 0.1 N·m, 16.7), and the hardware watchdog already forces the cut 15 s after +B is lost. The ≥ 20 ms qualification at the latch keeps reset glitches out.
- **Watchdog trigger:** U3 starts its 15 s timer on +B loss (its own comparator, independent of the MCU). A lowering started by POWER_SENSE alone (pack sagging below 18.3 V with K1 still closed) is cut by the firmware's LEG_CUT; if the BMS then cuts at 18.0 V, +B is lost and the watchdog starts too.
- **Corrections for the firmware job (not edited here):** (1) `docs/overview/SYSTEMS_SPEC.md` 16.7 says "a BMS trip removes the pack, which the power sense sees". In contactor mode the BMS trip opens K1 and the pack stays connected on the pack side, so **KILL_SENSE** sees it, not POWER_SENSE; the firmware result is the same (both start the lowering). (2) Propose `PIN_LEG_CUT = 1` in `firmware/include/knee_ak45_config.h` and drive it HIGH on `cutRequested()`. (3) With the bank-ready AND, the knees stay disabled after power-up until the bank is charged (about 2 min with the 10S supercap option at a 5 A charge limit, section 2).
- **Load sag (bench):** at a nearly empty pack the 51.6 A worst real peak may pull PACK+ under 18.3 V for up to 3 s; the 30 ms debounce does not filter that, so the robot would lower. That is acceptable (the BMS cut is close) but must be recorded (B38).
- **Level checks:** each opto must give ≥ 3.0 V at the GPIO at the minimum LED current (about 1.45 mA at 18.0 V through 4.7 kΩ and a 10 V zener with a 1.2 V LED, my estimate), which needs a current transfer ratio of about 20 % or better into the 10 kΩ pull-down; specify ≥ 50 % at 1 mA (part TBD, fabricator). Tap resistor dissipation at 25.2 V: about 0.04 W.

## 7. Head and torso electronics (`docs/overview/SYSTEMS_SPEC.md` sections 1, 2, 4, 9)

- **Power for the non-motion extras (Jade's call for Craig's review): the SBC's 5 V auxiliary output** (dev kit 40-pin header 5 V pins; on the S compact carrier, a 5 V auxiliary output is added to its requirement). They then fall inside the SBC branch's 4.2 A jack bound, are cut with the non-leg group at a kill press, and never drain the reserve bank during a lowering. The logic converter keeps only the controller, IMU, transceiver, buffers and opto outputs. The header pin's current limit is TBD (bench and fabricator); the estimated total below is about 0.7 A.
- **Eye pupil LEDs:** one LED per eye behind the clear lens (`docs/overview/SYSTEMS_SPEC.md` section 4), both on one PWM so they pulse together on the beat. **Driver:** a logic-level N-MOSFET low-side switch on the controller board, gate on **GPIO 40** (LEDC PWM, ≥ 1 kHz so the pulse has no visible flicker; Jade's call), each LED with its own series resistor at the head. Harness: 2-core 24 AWG, 5V_AUX and the switched return, through the neck connector. LED part, color, current (about 20 mA each assumed) and resistor values TBD (fabricator). The beat comes from the SBC's audio analysis over the USB link, the same path as the jaw targets (`docs/overview/SYSTEMS_SPEC.md` section 7), so the ESP32 keeps the timing.
- **IR receivers (dock beacon):** two demodulating IR receivers on the back of the pelvis, left and right of the pod rear-face contacts (the robot stands back to the dock, `docs/overview/SYSTEMS_SPEC.md` section 1), outputs on **GPIO 39** (left) and **GPIO 42** (right), 3.3 V supply, 3-core 26–28 AWG; two receivers give a left/right bearing for the walk-in (Jade's call). Carrier frequency and parts TBD; the dock's emitter needs its own modulator powered from the dock supply (dock-side electronics TBD). The walk-in itself is beyond the current firmware lock (`docs/overview/SYSTEMS_SPEC.md` section 1), so docking is by hand until then; the pins only reserve the hardware.
- **Speakers and amplifier:** two small full-range chest drivers (Craig-approved t331u). **Amplifier: a 2-channel I2S-input class-D amplifier on the SBC's I2S pins**, powered from 5V_AUX (Jade's call; the dev kit has no analog audio jack in the repo's sources, and I2S keeps the audio digital up to the amplifier). Requirement: I2S input, 5 V supply, ≥ 1 W per channel into the driver impedance (driver TBD), a shutdown pin held by the SBC; part TBD (fabricator). On the S carrier, I2S availability is a carrier requirement; a USB audio adapter is the fallback. Speaker pairs 22 AWG.
- **Torso fan:** the 40 × 40 × 10 mm 5 V fan of the BOM (stand-in Noctua NF-A4x10 5V, ≤ 0.1 A) on 5V_AUX through a logic-level MOSFET low-side switch on **GPIO 41** (on/off or slow PWM; a 4-wire PWM fan would take the GPIO directly), tach on **GPIO 47** with a pull-up to 3.3 V. GPIO 47 runs at 3.3 V on the N8R8 stand-in (ESP32-S3R8, 3.3 V VDD_SPI) but at **1.8 V on R16V / R8V modules** (ESP32-S3 datasheet note on VDD_SPI), so a controller-board change to such a module must move the tach.
- **5V_AUX budget (estimate):** amplifier about 0.5 A at full output (two 1 W channels at an assumed 85 % efficiency: 2 W ÷ 0.85 ÷ 5 V = 0.47 A; driver and amplifier TBD), fan ≤ 0.1 A (BOM), eye LEDs about 0.04 A (20 mA each assumed): about **0.7 A**.

## 8. SBC-to-ESP32 USB link (`docs/overview/SYSTEMS_SPEC.md` section 6)

- **Cable (Jade's call for Craig's review): a made-up USB 2.0 cable with the VBUS conductor not connected**, SBC USB-A host port to the DevKitC-1's native USB port (GPIO 19 / 20, Micro-B on v1.1). Data pair D+/D− as 90 Ω twisted pair, GND, shield drained at the SBC end only. Of the two options in section 6 (no-VBUS cable or a VBUS isolation diode), the cable has no part to fail and leaves the DevKitC-1's 5 V net fed only by the logic converter. Label the cable **"USB DATA ONLY – NO VBUS"** at both ends so it is never swapped for a stock cable.
- **Ground:** the USB GND joins the SBC and controller grounds, which are already the same star-grounded net (section 1), so the cable adds a parallel return; keep it to the run length of section 11 (250 mm at S) and do not use it as a power return.
- **Enumeration without VBUS** is assumed (the S3's USB Serial/JTAG has no VBUS sense pin in the repo's sources): bench check in B38. If the S3 does need VBUS to enumerate, the fallback is section 6's isolation diode, oriented so the SBC's VBUS cannot reach the DevKitC-1 5 V net.
- **Second SBC USB port:** the TinyBMS isolated USB-UART cable (section 5).

## 9. Pin assignments added (all Jade's calls for Craig's review; documentation only, firmware unchanged)

From the free list of `docs/electrical/pinout.md` (GPIO 1, 39, 40, 41, 42, 47; 48 is the RGB LED on DevKitC-1 v1.0 boards and stays unused). Header positions from the DevKitC-1 v1.1 user guide.

| Function | GPIO | Header | Dir | Notes |
| :--- | :--- | :--- | :--- | :--- |
| LEG_CUT | 1 | J3 pin 4 | out | active HIGH cut, external 10 kΩ pull-down, RC + 20 ms qualification at the latch (section 6) |
| IR_RX_L | 39 | J3 pin 9 | in | dock IR receiver, left (MTCK: pad JTAG is given up; JTAG stays available over USB) |
| EYE_LED_PWM | 40 | J3 pin 8 | out | LEDC PWM to the eye LED MOSFET (MTDO) |
| FAN_PWM | 41 | J3 pin 7 | out | fan MOSFET (MTDI) |
| IR_RX_R | 42 | J3 pin 6 | in | dock IR receiver, right (MTMS) |
| FAN_TACH | 47 | J3 pin 17 | in | 3.3 V on the N8R8 stand-in only (section 7) |

After these, only GPIO 48 is free (v1.1 boards only). **No ADC1 pin is left** (GPIO 1–10 are all used; ADC2 pins conflict with Wi-Fi), so the main-feed current sensor (`docs/overview/SYSTEMS_SPEC.md` section 11, part TBD) must have a **digital output** (I2C on the IMU bus, GPIO 8 / 9), requirement for the fabricator. The dock's two sense contacts go to the SBC (pins TBD on the carrier).

**Stale rows seen in `docs/electrical/pinout.md` (not edited here; the pinout and firmware owners' call):** the servo-ID table still lists IDs 4 and 10 as XH540-W150-T knees on the Dynamixel line; since the AK45-10 adoption they are the knee **CAN driver IDs** 4 and 10, so the Dynamixel line has 12 servos, not 14. The Power section still names the MX-64/XL430 and C018 servo set of an earlier baseline.

## 10. Open items

**Decided by Craig**

1. **G-1, decided by Craig (2026-12-10, 1:09 AM PT):** 1/0 AWG main feed, 125 A MEGA kept (option (a)). Nothing about the main feed waits for Craig now.

**Jade's calls for Craig's review (made here)**

- The 6S gauge and fuse resize of section 3 (1.25 × headroom), including the hip output 15 A / 10 AWG.
- The mid-bus CAN topology, terminator placement by B32 step (a), CAN_GND single-point reference, shield at one end; TinyBMS on the SBC over USB-UART, not on the knee bus.
- The node layout of section 2 (K2 coil on +B; K3 held by the safety board; 3-pole service disconnect; bank charge limiter; bank fuse 30 A on 6 AWG; charge path through an ideal diode to +B).
- The sense circuits of section 6, the bank-ready AND in POWER_SENSE, LEG_CUT active HIGH on GPIO 1.
- The extras (eye LEDs, fan, amplifier) on the SBC's 5V_AUX; eye PWM ≥ 1 kHz; I2S amplifier; two back-mounted IR receivers.
- Pins 1, 39, 40, 41, 42, 47 (section 9); the main-feed current sensor must be digital.
- The no-VBUS USB cable.
- Harness segmentation, service loops outside the tunnel, twist rate, labels and color bands, limb hubs with exactly as many sockets as servos.

**For the fabricator (never Craig's)**

Parts and checks: the isolated CAN transceiver and its supply; the two 120 Ω terminators (after B32 a); the CAN cable; the opto inputs (CTR ≥ 50 % at 1 mA), zeners, the 18.3 V comparator or supervisor and its supply; the safety board (comparator, 15 s timer, latch, EV100 high-side driver ≥ 2.5 A); the GV200 coil driver (18.0–25.2 V, 3.6 A pick-up); the 50 A leg ideal diode and the charge ideal diode; the bank charge limiter, bank fuse (interrupt rating vs the bank's short-circuit current), discharge and bleed resistors and the 3-pole service disconnect; 37 fuse positions (7 more holders) with the two-section input bus; the leg, arm and head disconnect connectors (≥ 15 A per power contact at 25.2 V DC); the XT30(2+2) conductor size and current rating; the XT150 rating; custom limb hubs where the ROBOTIS 3P Extension PCB is not rated for the limb current; the MOSFETs, IR receivers, eye LEDs and resistors, the I2S amplifier; silicone wire ODs and bend radii; heat-shrink labels and bands; the no-VBUS USB cable; a digital-output main-feed current sensor; the TDK ON/OFF polarity for SERVO_ENABLE; the 5V_AUX current available at the dev kit header and on the S carrier.
- **Main feed 1/0 AWG (Craig decided G-1, 2026-12-10, 1:09 AM PT):** the 1/0 AWG silicone wire itself (price TBD, no sourced 1/0 listing yet), tinned-copper 1/0 AWG ring lugs for the XT150 pigtail, K1 GV200, F0 MEGA holder and bus-bar studs (stud size to match those posts), a hydraulic crimper rated for 1/0 AWG, and adhesive-lined heat-shrink for 1/0 AWG. The Nilight 2–10 AWG lug kit in the BOM does not cover 1/0 AWG. Whether the XT150 and the MEGA holder accept 1/0 AWG conductors is TBD.

**TBD (not decisions)**

Reserve bank: one 10S Maxwell BCAP0350 string (35 F, 27 V; Jade's call, DECISIONS about 2:20 AM PT), so only its charge time and ESR stay TBD; the TinyBMS CAN bit rate and IDs (not needed with the USB-UART route); the AK48-2405 on-board terminator (B32 a); speaker driver, impedance and amplifier power; IR carrier frequency and the dock emitter circuit; eye LED current; dock sense-contact use; the first-article run lengths.

**Bench:** B38 in `docs/BENCH_PROCEDURES.md` (harness and interconnect checks).

## 11. Generated tables

<!-- gen_interconnect.py BEGIN (generated by hardware/schematics/gen_interconnect.py; do not edit by hand) -->

**Gauge table (6S).** Bound = the circuit's worst-case current at the 18.0 V pack cut (converter inputs at the assumed 90 % efficiency, `docs/electrical/POWER_6S.md`). Rule for the circuits resized here (Jade's call for Craig's review): fuse = the smallest Littelfuse 297 MINI rating at or above 1.25 × the bound; wire = the thinnest gauge whose power-transmission ampacity is at or above the fuse (so the approved fuse rule, bound ≤ fuse ≤ ampacity ≤ 30 A circuit, holds). Circuits marked *unchanged* keep the approved value. Voltage drop is for the bound over the out-and-return run at L and HD (the longest), against the circuit's supply voltage.

| Circuit | × | From → to | Bound (A) | 4S fuse / wire (BOM, §11) | **6S fuse / wire** | Ampacity (A) | Fuse ÷ bound | Drop at L/HD | Basis |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| MAIN-UNFUSED | 1 | pack + and - terminals → F0 MEGA 125 A (S, M: in the pod at the pack terminals) | 91.6 | 125 A / 2 AWG | **125 A / 1/0 AWG** | 150 | 1.36 | 0.13 % | unfused 1/0 run ahead of F0; S, M 50 mm (few cm, ESTIMATE, fuse at the pack terminals in the pod); HD-S, HD-M, L, HD about 0.3 m x s |
| MAIN-FUSED | 1 | F0 MEGA 125 A → K1 GV200, +B / -B bus bars | 91.6 | 125 A / 2 AWG | **125 A / 1/0 AWG** | 150 | 1.36 | 0.00 % | fused 1/0 run after F0; S, M: the rest of the about 0.3 m x s main feed; other sizes: pod-internal, bus bar or short 1/0 (0 mm listed, TBD) |
| IN-HIP | 2 | F-board (leg) → hip converter | 7.1 | 20 A / 8 AWG | **10 A / 10 AWG** | 15 | 1.41 | 0.05 % | 6S input at 18.0 V |
| IN-ANK | 2 | F-board (leg) → ankle converter | 5.5 | 10 A / 10 AWG | **7.5 A / 12 AWG** | 9.3 | 1.36 | 0.06 % | 6S input at 18.0 V |
| IN-ARM | 2 | F-board (non-leg) → arm converter | 6.9 | 15 A / 10 AWG | **10 A / 10 AWG** | 15 | 1.45 | 0.05 % | 6S input at 18.0 V |
| IN-HAND | 2 | F-board (non-leg) → hand-pack converter | 7.1 | 15 A / 10 AWG | **10 A / 10 AWG** | 15 | 1.41 | 0.05 % | 6S input at 18.0 V |
| IN-TOEARM | 2 | F-board (non-leg) → toes+arm converter | 4.5 | 7.5 A / 12 AWG | **7.5 A / 12 AWG** | 9.3 | 1.67 | 0.05 % | 6S input at 18.0 V |
| IN-HEAD | 1 | F-board (non-leg) → head converter | 2.7 | 5 A / 12 AWG | **5 A / 14 AWG** | 5.9 | 1.85 | 0.05 % | 6S input at 18.0 V |
| IN-SBC | 1 | F-board (non-leg) → SBC converter | 3.1 | 7.5 A / 12 AWG | **5 A / 14 AWG** | 5.9 | 1.61 | 0.06 % | 6S input at 18.0 V |
| IN-LOGIC | 1 | F-board (leg) → logic converter | 0.31 | 3 A / 12 AWG | **3 A / 16 AWG** | 3.7 | 9.68 | 0.01 % | 5 W logic (about 1 A at 5 V, estimate) / 0.9 / 18.0 V |
| OUT-HIP | 2 | hip converter + OVP → hip limb hub (3 Dynamixel) | 10.8 | 20 A / 8 AWG | **15 A / 10 AWG** | 15 | 1.39 | 0.10 % | 6S hip bound (knee removed) |
| OUT-ANK | 2 | ankle converter + OVP → ankle hub (2 STS3250) | 8.4 | 10 A / 10 AWG | **10 A / 10 AWG** | 15 | 1.19 | 0.31 % | unchanged |
| OUT-ARM | 2 | arm converter + OVP → shoulder limb hub (3 Dynamixel) | 10.5 | 15 A / 10 AWG | **15 A / 10 AWG** | 15 | 1.43 | 0.18 % | unchanged |
| OUT-HAND | 2 | hand-pack converter → hand pack (16 STS3032) | 19.2 | 20 A / 8 AWG | **20 A / 8 AWG** | 24 | 1.04 | 0.21 % | unchanged |
| OUT-TOEARM | 2 | toes+arm converter → F-board sub-branch split | 12.1 | 15 A / 10 AWG | **15 A / 10 AWG** | 15 | 1.24 | 0.26 % | unchanged |
| SUB-TOES | 2 | F-board sub-branch → toe hub (5 STS3032, shin) | 6 | 7.5 A / 12 AWG | **7.5 A / 12 AWG** | 9.3 | 1.25 | 0.58 % | unchanged |
| SUB-ARM6 | 2 | F-board sub-branch → elbow + forearm hub (STS3215 + 3 STS3032) | 6.1 | 7.5 A / 12 AWG | **7.5 A / 12 AWG** | 9.3 | 1.23 | 0.74 % | unchanged |
| OUT-HEAD | 1 | head converter → head hub (yaw, eyes, jaw, neck tilt) | 7.3 | 10 A / 10 AWG | **10 A / 10 AWG** | 15 | 1.37 | 0.29 % | unchanged |
| OUT-SBC | 1 | SBC converter → SBC DC jack | 4.2 | 5 A / 12 AWG | **5 A / 12 AWG** | 9.3 | 1.19 | 0.06 % | unchanged |
| OUT-LOGIC | 1 | logic converter → controller board 5 V | 1 | 3 A / 12 AWG | **3 A / 12 AWG** | 9.3 | 3.00 | 0.03 % | unchanged |
| KNEE | 2 | F-board (leg) → AK45-10 driver XT30(2+2) | 10 | new | **15 A / 10 AWG** | 15 | 1.50 | 0.15 % | AK48-2405 10 A maximum output (DRV 1.1); 6S job proposed 15 A on 10 AWG |
| BANK | 1 | reserve bank + → leg bus +L | 11.9 | new | **30 A / 6 AWG** | 37 | 2.52 | 0.02 % | sized above the 18.5 A worst lifted-window bus current incl. fuse derating (DECISIONS, bank fuse 30 A) |
| COIL-K1 | 1 | pack side of K1 (tap) → GV200 coil driver | 3.6 | new | **5 A / 14 AWG** | 5.9 | 1.39 | 0.03 % | GV200 'M' coil pick-up 3.6 A for 75 ms (POWER_DIST_FIT_OPTIONS) |
| COIL-K2 | 1 | +B bus bar → EV100 non-leg coil | 1.5 | new | **3 A / 16 AWG** | 3.7 | 2.00 | 0.02 % | EV100 pick-up 1.5 A up to 100 ms |
| COIL-K3 | 1 | +L leg bus → EV100 leg coil (via latch) | 1.5 | new | **3 A / 16 AWG** | 3.7 | 2.00 | 0.02 % | EV100 pick-up 1.5 A up to 100 ms |
| CHARGE | 1 | pod rear-face pogo contacts (3 + 3 power) → +B via charge ideal diode | 5 | new | **7.5 A / 12 AWG** | 9.3 | 1.50 | 0.05 % | 5 A charge (1C of a 5 Ah pack; SkyRC B6neo, POWER_6S s5) |

- Group feed **non-leg (K2)**: 42.8 A at 18.0 V (sum of the member bounds; bus bar inside the pod, not wire).
- Group feed **leg (diode + K3)**: 45.5 A at 18.0 V (sum of the member bounds; bus bar inside the pod, not wire).
- Fuse positions: input board **15** (8 non-leg + 5 leg converter inputs + 2 knee feeds), output board **17**, safety board **4** (bank, three coils), plus the charge fuse at the pod rear-face contacts: 37 in total against the 30 holders in the BOM.

**Run lengths per size (one-way, mm, ESTIMATE).** Straight path from the body landmarks × 1.25 routing factor + 50 mm service loop per joint group crossed (both scaled by s). Power runs are a pair (+ and return), so the conductor length is twice the run, and × 2 again for left and right circuits.

| Run | Gauge / cable | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| MAIN-UNFUSED | 1/0 AWG pair | 50 | 322 | 50 | 368 | 390 | 390 |
| MAIN-FUSED | 1/0 AWG pair | 250 | 0 | 295 | 0 | 0 | 0 |
| IN-HIP (L and R) | 10 AWG pair | 150 | 161 | 172 | 184 | 195 | 195 |
| IN-ANK (L and R) | 12 AWG pair | 150 | 161 | 172 | 184 | 195 | 195 |
| IN-ARM (L and R) | 10 AWG pair | 150 | 161 | 172 | 184 | 195 | 195 |
| IN-HAND (L and R) | 10 AWG pair | 150 | 161 | 172 | 184 | 195 | 195 |
| IN-TOEARM (L and R) | 12 AWG pair | 150 | 161 | 172 | 184 | 195 | 195 |
| IN-HEAD | 14 AWG pair | 150 | 161 | 172 | 184 | 195 | 195 |
| IN-SBC | 14 AWG pair | 150 | 161 | 172 | 184 | 195 | 195 |
| IN-LOGIC | 16 AWG pair | 150 | 161 | 172 | 184 | 195 | 195 |
| OUT-HIP (L and R) | 10 AWG pair | 125 | 134 | 144 | 153 | 162 | 162 |
| OUT-ANK (L and R) | 10 AWG pair | 500 | 538 | 575 | 612 | 650 | 650 |
| OUT-ARM (L and R) | 10 AWG pair | 234 | 252 | 269 | 287 | 305 | 305 |
| OUT-HAND (L and R) | 8 AWG pair | 125 | 134 | 144 | 153 | 162 | 162 |
| OUT-TOEARM (L and R) | 10 AWG pair | 150 | 161 | 172 | 184 | 195 | 195 |
| SUB-TOES (L and R) | 12 AWG pair | 431 | 464 | 496 | 528 | 561 | 561 |
| SUB-ARM6 (L and R) | 12 AWG pair | 541 | 581 | 621 | 662 | 703 | 703 |
| OUT-HEAD | 10 AWG pair | 280 | 302 | 322 | 343 | 365 | 365 |
| OUT-SBC | 12 AWG pair | 125 | 134 | 144 | 153 | 162 | 162 |
| OUT-LOGIC | 12 AWG pair | 100 | 108 | 115 | 122 | 130 | 130 |
| KNEE (L and R) | 10 AWG pair | 312 | 336 | 359 | 383 | 406 | 406 |
| BANK | 6 AWG pair | 75 | 81 | 86 | 92 | 98 | 98 |
| COIL-K1 | 14 AWG pair | 75 | 81 | 86 | 92 | 98 | 98 |
| COIL-K2 | 16 AWG pair | 75 | 81 | 86 | 92 | 98 | 98 |
| COIL-K3 | 16 AWG pair | 75 | 81 | 86 | 92 | 98 | 98 |
| CHARGE | 12 AWG pair | 125 | 134 | 144 | 153 | 162 | 162 |
| CAN-L | 120 ohm shielded twisted pair | 312 | 336 | 359 | 383 | 406 | 406 |
| CAN-R | as CAN-L | 312 | 336 | 359 | 383 | 406 | 406 |
| DXL-LEG-L | 24 AWG pair (no VDD through the star hub) | 125 | 134 | 144 | 153 | 162 | 162 |
| DXL-LEG-R | as DXL-LEG-L | 125 | 134 | 144 | 153 | 162 | 162 |
| DXL-ARM-L | as DXL-LEG-L | 234 | 252 | 269 | 287 | 305 | 305 |
| DXL-ARM-R | as DXL-LEG-L | 234 | 252 | 269 | 287 | 305 | 305 |
| STSA-L | 24 AWG pair | 500 | 538 | 575 | 612 | 650 | 650 |
| STSA-R | 24 AWG pair | 500 | 538 | 575 | 612 | 650 | 650 |
| STSB-HAND-L | 24 AWG pair | 125 | 134 | 144 | 153 | 162 | 162 |
| STSB-HAND-R | 24 AWG pair | 125 | 134 | 144 | 153 | 162 | 162 |
| STSB-ARM-L | 24 AWG pair | 541 | 581 | 621 | 662 | 703 | 703 |
| STSB-ARM-R | 24 AWG pair | 541 | 581 | 621 | 662 | 703 | 703 |
| STSB-HEAD | 24 AWG pair | 280 | 302 | 322 | 343 | 365 | 365 |
| SENSE-KILL | 24 AWG pair | 150 | 161 | 172 | 184 | 195 | 195 |
| SENSE-PWR | 24 AWG pair | 150 | 161 | 172 | 184 | 195 | 195 |
| LEG-CUT | 24 AWG pair | 150 | 161 | 172 | 184 | 195 | 195 |
| SERVO-EN | 24 AWG pair | 150 | 161 | 172 | 184 | 195 | 195 |
| USB-LINK | USB 2.0 cable | 250 | 269 | 287 | 306 | 325 | 325 |
| BMS-UART | vendor cable | 250 | 269 | 287 | 306 | 325 | 325 |
| IMU-I2C | 4-core 26-28 AWG | 100 | 108 | 115 | 122 | 130 | 130 |
| IR-L | 3-core 26-28 AWG | 125 | 134 | 144 | 153 | 162 | 162 |
| IR-R | 3-core 26-28 AWG | 125 | 134 | 144 | 153 | 162 | 162 |
| EYE | 2-core 24 AWG | 280 | 302 | 322 | 343 | 365 | 365 |
| FAN | 3-core 26 AWG | 150 | 161 | 172 | 184 | 195 | 195 |
| AUDIO-I2S | 5-core 26 AWG | 150 | 161 | 172 | 184 | 195 | 195 |
| SPK-L | 2-core 22 AWG | 150 | 161 | 172 | 184 | 195 | 195 |
| SPK-R | 2-core 22 AWG | 150 | 161 | 172 | 184 | 195 | 195 |
| DOCK-SENSE | 2-core 26 AWG | 125 | 134 | 144 | 153 | 162 | 162 |

**Power copper per size (pairs above, main feed included since Craig's G-1 decision (1/0 AWG); the pod bus bars excluded; ESTIMATE, conductor only, insulation TBD).**

| Size | 6S gauges (cm³ / g) | Same runs at the 4S gauges (cm³ / g) | Change (g) |
| :--- | :--- | :--- | :--- |
| S | 100.0 / 896 | 94.0 / 842 | +54 |
| HD-S | 107.4 / 963 | 101.0 / 905 | +58 |
| M | 114.9 / 1030 | 108.0 / 968 | +62 |
| HD-M | 122.6 / 1098 | 115.2 / 1032 | +66 |
| L | 130.0 / 1165 | 122.2 / 1095 | +70 |
| HD | 130.0 / 1165 | 122.2 / 1095 | +70 |

<!-- gen_interconnect.py END -->
