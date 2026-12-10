# RESERVE_BANK_ELECTRONICS.md — Reserve-bank electronics, 6S bus, one 10S supercap string

**Status.** Design proposal with a generated KiCad schematic, 2026-12-10 (Jade). Basis: `docs/mechanical/GAIT_GAP_PROPOSAL.md` sections 14.4 and 14.7, `docs/electrical/POWER_6S.md` section 7, `docs/electrical/ELECTRONICS.md` section 2 (node names +B, +NL, +L, +LEG; K1 GV200, K2 non-leg EV100, K3 leg EV100; safety board), bench B30. **Bank (final for this design):** one 10S string of 350 F supercapacitors, 35 F, 27 V rating, 0.60 kg, 536 cm³ bare (about 590–640 cm³ mounted), in the rear pod. Craig decided at 12:37 AM PT on 2026-12-10 that the rear pod grows to fit it, so the envelope is no longer open. Parts are specified by characteristics; specific part numbers are under "For the fabricator". Numbers marked estimate are estimates.

## 1. Files

| File | What it is |
| :--- | :--- |
| `hardware/reserve_bank/reserve_bank.kicad_sch` | Functional schematic: power path and bank-feed fuse, sense and 15 s watchdog, K3 coil loop, discharge, service disconnect, indicator |
| `hardware/reserve_bank/reserve_bank.kicad_pro` | KiCad project |
| `hardware/reserve_bank/gen_reserve_sch.py`, `hardware/reserve_bank/ksym.py` | Generator and minimal KiCad schematic writer |

The symbols are generic stand-ins (diode symbol for an ideal-diode MOSFET plus controller, resistor for the charge limiter, a drawn box for the cut latch). KiCad ERC: no errors; warnings are dangling labels at sheet edges, the unplaced second comparator and power units of the LM393 symbol, and library-table notices.

## 2. Power path

```
MAIN_BUS +B ──┬── K2 (EV100 non-leg) ───────────── NONLEG_BUS (non-leg input fuses)
              ├── Q1 ideal diode ──┐
              │                    ├── +L ── K3 (EV100 leg) ── LEG_IN_FUSE_BUS (leg input fuses, both knees, logic)
              │   Q2 ideal diode   │
BANK+ ────────┴──────────┬─────────┴── F_BANK (30 A) ──┘   (F_BANK is downstream of Q2)
   C1 10S 350 F          │
              U4 charge limiter (2 A) ── D_CHG ── from +B (charge only)
```

- **Q1** passes +B to +L and blocks the bank from back-feeding +B, the non-leg group or the pack side.
- **Q2** is the isolating diode of the bank discharge path: it passes bank power to +L. The bank is charged only through **U4 + D_CHG** (current-limited, unidirectional), so the 35 F string does not pull an uncontrolled inrush at power-up.
- **F_BANK** is the **bank feed fuse downstream of the isolating diode Q2** (requirement added as the parent's call for Craig's review, conservative safety): a short on the load side cannot be fed unprotected by the bank. Sized in section 3.
- K3 is held closed by the safety board from +L, so it stays closed after K1 opens and +B is lost; it opens at the end of the lowering, at 15 s by the watchdog, or on the service disconnect.

## 3. Bank feed fuse F_BANK (Jade's call for Craig's review: 30 A, replaces the 15 A)

**Stated rating: 30 A**, DC voltage rating ≥ 32 V, interrupt rating ≥ 1,000 A DC at ≥ 32 V. A bank-feed fuse must not open during an emergency lowering (parent, 1:12 AM PT), so it is sized above the 18.5 A worst lifted-window bus current, with margin for the fuse's temperature derating. This replaces the 15 A stated in the 1:10 AM PT DECISIONS entry.

| Check | Value | Source / basis |
| :--- | :--- | :--- |
| Lowering current at 15.0 V, all sizes | 10.9–11.9 A | `docs/electrical/POWER_6S.md` section 7 |
| Largest bus current in the lifted window (both knees, hips, ankles, logic) at 15.0 V | **18.5 A** (M) | `docs/DECISIONS.md`, 12:23 AM PT entry; the lifted window applies to every lowering but the operator's (Craig, 12:42 AM PT) |
| Fuse rule used elsewhere (fuse ≥ 1.25 × bound) | 1.25 × 18.5 = 23.1 A | `docs/electrical/ELECTRONICS.md` section 11 |
| Littelfuse 297 MINI, max allowed current load at ambient 20 / 40 / 60 / 80 °C | 15 A: 13 / 12 / 12 / 11 A; 20 A: 17 / 16 / 15 / 14 A; 25 A: 21 / 20 / 18 / 17 A; **30 A: 26 / 24 / 22 / 20 A** | Littelfuse 297 MINI datasheet, "typical derating" table (temperature security margin 20 %) |
| Against 18.5 A | 15 A: 0.59–0.70 ×; 20 A: 0.76–0.92 ×; 25 A: 0.92–1.14 ×; **30 A: 1.08–1.41 ×** | ratio of the derated allowed current to 18.5 A |
| **Chosen rating** | **30 A** | the smallest MINI rating whose derated allowed current stays above 18.5 A up to 80 °C ambient; 25 A falls below 18.5 A from 60 °C |
| Prospective short-circuit current of the bank | 25.2 V ÷ (10 × 3.2 mΩ) = **788 A**; 844 A if the string is at its 27 V rating | Maxwell BCAP0350 datasheet (3002974-EN.3): ESRDC max 3.2 mΩ initial, typical 2.8 mΩ; its "short-circuit current, typical" for one cell is 840 A |
| End of life | ESR up to 2 × max = 64 mΩ per string, so the short-circuit current falls to about 394 A | same datasheet, EOL = 200 % of max ESR |
| Cell continuous current | 25 A RMS at ΔT 15 °C, 40 A at ΔT 40 °C | same datasheet; 18.5 A is inside |

So 30 A stays above the worst lowering draw even derated for a hot pod (20 A allowed at 80 °C, 22 A at 60 °C), and is far below the bank's short-circuit current (788–844 A), so a bolted load-side short opens it. The Keystone 3568 holder is listed at 30 A (TME), so the holder matches the fuse; its DC rating is a fabricator check. The Littelfuse 297 MINI interrupts 1 kA at 32 V DC (datasheet), which covers 788–844 A. The fabricator must confirm the chosen fuse's DC interrupt rating against the measured string ESR plus wiring.

**Bank-feed wire.** Rule (wiring job): wire power-transmission ampacity ≥ fuse. Power-transmission column (rftools.io, as in `hardware/schematics/gen_interconnect.py`): 10 AWG 15 A, 8 AWG 24 A, **6 AWG 37 A**. The wiring table has the BANK circuit as 15 A / 10 AWG. **10 AWG (15 A) and 8 AWG (24 A) are both under the 30 A fuse, so the bank-feed wire is upsized to 6 AWG (37 A ≥ 30 A).** Voltage drop on the pod-internal bank pair (75–98 mm one way, out and return) at 18.5 A: about 3.6–4.7 mV, 0.02–0.03 % of 15 V.

## 4. Sense and 15 s watchdog

- **U5 comparator**, +B through divider R1/R2 to its non-inverting input, reference VREF to its inverting input, set so the trip is **18.3 V at +B** (the 6S lowering trigger, `docs/electrical/POWER_6S.md` section 7). Its open-collector output WDG_START goes low when +B falls below 18.3 V. Requirements: input common-mode range includes ground (the divider is referred to ground), output open collector, supply from VLOG, hysteresis ≥ 0.5 V (as the wiring job's POWER_SENSE), threshold accuracy ±1 %.
- **U6 timer**, 555-type monostable (stand-in), triggered by the low-going WDG_START. t = 1.1 × R3 × C_T = 1.1 × 1.36 MΩ × 10 µF = **15.0 s**. B30 asks for 15 ± 1 s, so 1 % parts and a low-leakage timing capacitor; set on the bench. A CMOS 555-type timer is preferred for the 1.36 MΩ timing resistor (bipolar 555 input current is too large; TBD, fabricator).
- **U7 cut latch** (set-reset): set by WDG_15S or by the firmware's LEG_CUT (end of lowering); reset only when +B returns. Its output drives **Q3**, the low-side driver of the K3 coil.
- **K3 coil loop:** +L → F_K3 (3 A) → S1B (service disconnect pole B) → K3 coil → Q3 → ground. K3 coil: EV100, 9–36 V coil, pick-up 1.5 A up to 100 ms (`docs/electrical/ELECTRONICS.md` section 11), so Q3 must carry at least 2.5 A with margin.
- **Logic supply VLOG:** 12 V from BANK+ through F_LOG, so the comparator, timer and latch keep working while +B is lost. Requirement: regulator input 5–27 V (bank falls to 15 V in the lowering and toward 0 V in discharge; below its input minimum the latch must stay in its last state, i.e. cut).

## 5. Discharge, service disconnect, indicator

Bank energy at 25.2 V: 0.5 × 35 × 25.2² = **11.1 kJ**. Spec (`docs/mechanical/GAIT_GAP_PROPOSAL.md` 14.4, `docs/electrical/POWER_6S.md` 7): bleeder brings the bank below 5 V in at most 10 min; service discharge in 60 s.

| Item | Value | Time 25.2 → 5 V | Peak power | Peak current |
| :--- | :--- | :--- | :--- | :--- |
| R_BLEED, switched bleeder | about **10.6 Ω** | 600 s | 60 W | 2.4 A |
| R_DIS, service discharge | about **1.06 Ω** | 60 s | 600 W | 23.8 A |

- Both resistors are **off-board** power resistors (600 W peak, 10.7 kJ per discharge).
- **K_BL bleeder relay:** normally closed, coil powered from the +B side, so the bleeder is open while the pack feeds the bus and closes when the battery is disconnected. F_BL 5 A protects its branch.
- **S1 service disconnect**, manual, 3 poles mechanically linked, latching (one-way until reset): pole **A** opens the K1 (GV200) coil loop, pole **B** opens the K3 coil loop, pole **C (S1C)** closes R_DIS across the bank. F_DIS 30 A protects the discharge branch (peak 23.8 A). Contact requirements: poles A and B carry the coil currents (K1 pick-up 3.6 A at 25.2 V; K3 1.5 A); pole C carries 23.8 A at 25.2 V DC, make and break.
- **Indicator D_IND "BANK NOT SAFE":** U8 comparator compares the bank divider R4/R5 with VREF_5V. Its open-collector output sinks the LED current (VLOG → R6 → LED → U8 output), so the LED is **lit while the bank is above 5 V**. If VLOG itself dies with the bank, the LED goes out, which reads as safe; the wiring job or fabricator may add a passive indicator across the bank as a second, supply-independent sign (TBD).

## 6. Charge path

U4 limits the charge current to **2 A** (estimate, Jade's call), charging the 35 F string from 0 to 18.3 V in 35 × 18.3 ÷ 2 = **320 s**, to 25.2 V in 441 s. The wiring job uses 5 A (128 s to 18.3 V). Either works; 2 A lowers the dissipation in the limiter. It must stop charging at 25.2 V or below (the string is rated 27 V, 1.8 V margin). The firmware must not stand the robot before the bank is charged (POWER_SENSE bank-ready AND, `docs/electrical/ELECTRONICS.md` section 6).

## 7. Cell balancing

Each of the 10 cells sees at most 2.52 V at 25.2 V (27 V rating ÷ 10 = 2.7 V). Balancing (passive or active) across the 10 cells is required for supercap strings; method and parts TBD, for the fabricator.

## 8. Jade's calls for Craig's review, and the parent's call

1. **Bank feed fuse, Jade's call for Craig's review:** F_BANK in the reserve bank feed downstream of the isolating diode is **30 A** (≥ 32 V DC, interrupt ≥ 1 kA DC), so it cannot open during an emergency lowering; it replaces the 15 A. Bank-feed wire upsized to **6 AWG**. Section 3.
2. Ideal-diode OR-ing with a separate current-limited charge path (2 A), matching the wiring job's structure.
3. K_BL bleeder relay normally closed, opened while +B is present.

## For the fabricator (not Craig's items)

- **F_BANK part:** 30 A, ≥ 32 V DC, DC interrupt rating above the bank's prospective short-circuit current (788–844 A); check against the measured string ESR plus wiring.
- Bank feed conductor: **6 AWG** (power-transmission ampacity 37 A ≥ the 30 A fuse).
- Ideal-diode controllers and MOSFETs for Q1 and Q2: ≥ 40 V, ≥ 50 A continuous, low reverse leakage; Q1 in the main path carries the leg group (45.5 A bound).
- Charge limiter U4 (2 A, stops at ≤ 25.2 V) and D_CHG.
- Comparators U5, U8 (input common-mode to ground, open collector), references, dividers (1 % resistors).
- 15 s timer U6 (CMOS 555-type), timing parts 1 %; cut latch U7; Q3 (≥ 2.5 A, ≥ 40 V).
- Discharge resistors R_BLEED about 10.6 Ω (60 W peak, 10.7 kJ) and R_DIS about 1.06 Ω (600 W peak, 10.7 kJ), off-board; bleeder relay K_BL (NC); 3-pole latching service disconnect S1 (pole C 23.8 A at 25.2 V DC).
- VLOG 12 V regulator from BANK+ (input 5–27 V) and F_LOG.
- Cell balancing for the 10S string.
