# CUSTOM_MODEL.md — Unit-1 custom model (custom 2035-spec leg motors)

> **RETIRED 2026-12-12 (Craig, 5:36 AM PT; moved from `docs/sim/CUSTOM_MODEL.md`).** This is the small-scale custom model (449–584 mm era). Its $15,000 / $20,000 budget bands and the $30,000 reference cost were for that small model; the full-size project uses the two-phase cost philosophy and the $18,010 trimmed actuator config B (`docs/overview/FULLSIZE_SIZE_LADDER.md`). Content below is unchanged. `sim/custom_model.json`, its test and `docs/sim/CUSTOM_MODEL_SOFTWARE_TRACK.md` stay in place (see retired/README.md, retire-when table).

*Jade, 2026-12-12. Asked by Craig Ralls at about 4:37 AM PT; placement and cost-note picks at about 4:38 AM PT. PAPER MODEL: nothing is built, quoted or measured, and no simulation was run for it. Every number is a requirement line or a rough guess. **Craig ruling 2026-12-12 4:48 AM: custom motors treated as orderable now; buildable today.***

The "custom model" is its own model entry, not a size and not a branch. Its data is in `sim/custom_model.json` and its check is `test/sim/test_custom_model.py`. It is deliberately **not** in `sim/variants.py` `VARIANTS`, so nothing that loops over the six sizes picks it up.

## What it is

Unit-1 with a custom 2035-spec motor at every leg joint: the knee, the ankle actuator pair, the hip pitch and the hip roll. Everything else is the same as the main model, by reference: the six sizes (`sim/variants.py`), the morphology (`cad/unit1_master.scad`), the full silicone skin, the walking controller, and the model of record for the joints it does not lift (hip yaw, arms).

## Values and sources

All per size S / HD-S / M / HD-M / L / HD. The numbers match the 2035-spec definition used in the 2035-spec simulation (the file ihw.py in the idealized-hardware job folder on the box, unit1_ideal_hw/work, read only). Estimates.

| Joint | Peak N·m | Speed under load, rad/s | Source |
| :--- | :--- | :--- | :--- |
| Knee (2 per robot) | 12.7 / 13.8 / 14.2 / 15.8 / 15.8 / 16.8 | 23.2 / 22.0 / 21.0 / 20.1 / 19.3 / 19.3 (at 25 % of peak) | ROADMAP "Parts upgrades required for the 2035 goal", E86 |
| Ankle pitch (4 per robot, a pair per ankle) | 34.1 / 36.1 / 37.6 / 40.5 / 41.2 / 42.5 (incl. rotor term) | 15.7 / 14.8 / 14.1 / 13.4 / 12.8 / 12.8 at 8.5 / 9.0 / 9.4 / 10.1 / 10.3 / 10.6 N·m | ROADMAP Ankle actuator row, E100 |
| Hip pitch (2 per robot) | 9.1 / 10.3 / 10.8 / 12.6 / 12.8 / 13.8 | 15.4 / 14.8 / 14.3 / 13.8 / 13.4 / 13.4 | ACTUATOR_SIZING_1P4 section 6 table 2 (1.4 m/s), E114 |
| Hip roll (2 per robot) | 8.8 / 9.9 / 10.5 / 12.1 / 12.5 / 13.3 | 3.7 / 3.5 / 3.3 / 3.1 / 3.0 / 3.0 | same table, E102, E105 |
| Ankle roll | 3.5 / 4.3 / 4.6 / 5.5 / 5.7 / 6.2 | TBD (no repo number) | same table |

The no-load speeds in the JSON are derived with the what-if formula and labeled so. The ankle pitch spec also carries Craig's 4:10 AM PT pick of an 18 V minimum with firmware derating (E83).

## Wording that was interpreted

- "AK45-10-class knee": the AK45-10 is the current knee. It is read as the 2035-spec knee (E86). The gap it closes is x2.29–2.47 on peak and x3.10–4.40 on continuous duty.
- Hip roll "1.4× spec": the repo gap is x1.09–1.28 (E102, E105). No multiplier was applied; the values are the 1.4 m/s lines, the same as the what-if. Craig to confirm if he meant something else.

## Build cost (ROUGH GUESS, NOT A QUOTE)

**$30,000 per robot (ROUGH GUESS; no vendor quote exists).** Provenance: Craig ruling 2026-12-12 4:51 AM: $30,000 reference price. It is Craig's reference price, not a supplier quote and not computed from a vendor page.

**Craig ruling 2026-12-12 4:48 AM: custom motors treated as orderable now; buildable today.** This replaces Craig's 4:38 AM pick wording ("buildable once vendor quotes confirm the custom motors"). It is his ruling, not a vendor statement: no real vendor quote exists. 10 motors per robot (2 knee, 2 hip pitch, 2 hip roll, 4 ankle).

**Craig's budget bands (total custom-parts cost):** under $15,000 is fine; $15,000–20,000 means sweating it but possibly proceeding; over $20,000 means walking away from custom parts and sticking with stock motors plus better software. The $30,000 reference price is over $20,000 (a rough guess, so unconfirmed).

Vendor quotes, prototype fees and the engineering fee are for the fabricator.

### Source estimate (provenance only; NOT the displayed cost)

Before Craig's 4:51 AM ruling the cost was estimated from the authored example page of customhumanoidactuator.com (its prices are authored examples, not supplier data). That estimate is kept in the JSON field `build_cost.source_estimate_note` so the record stays honest. It is not the cost of this model. The page's formula: unit total = round((direct unit assumption + base lot NRE ÷ quantity) × 1.28), direct 2,464.65, NRE 1,620; each motor type is its own lot (2N units for knee, hip pitch and hip roll, 4N for the ankle, for N robots).

| Case | Page-rounded unit prices | Unrounded arithmetic |
| :--- | :--- | :--- |
| One robot, prototype set | $39,844 | $39,841.92 |
| Per robot, 5-robot batch | $33,204 | $33,206.40 |
| Per robot, 10-robot batch | $32,376 | $32,376.96 |

The page cannot give one exact number (it prices only its default ankle target, covers 1–12 units and does not forecast volume savings), so the range endpoints are stored there with the reasons.

## Companion software track

Better software is a parallel workstream, not a blocker (Craig, 4:48 AM PT). The plan is in `docs/sim/CUSTOM_MODEL_SOFTWARE_TRACK.md`, marked CONTINGENT; no implementation has been done. The custom model's morphology, skin and controller stay the same as main, and no other model was changed.
