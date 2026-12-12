# FULLSIZE_SIZE_LADDER.md — full-size Unit-1 target size ladder (Craig, 2026-12-12 5:04 AM PT; Medium corrected 5:05 AM PT)

Craig's decision of 2026-12-12, 5:04 AM PT (voice call): the Unit-1 target sizes going forward are a new full-size ladder. At 5:05 AM PT Craig corrected Medium to 5 ft 6 in; the table below uses that correction. This page is a sizing spec only. It adds no model files and changes no existing model, size table or approved spec.

## 1. The full-size target ladder

| Full-size target | Code | Target height (ft, in) | Target height (cm) | Target height (mm) |
| :--- | :--- | :--- | :--- | :--- |
| Small | FS-S (full-size S) | 5 ft (60 in) | 152.4 cm | 1524 mm |
| Medium | FS-M (full-size M) | 5 ft 6 in (66 in) | 167.64 cm | 1676 mm |
| Large | FS-L (full-size L) | 6 ft (72 in) | 182.88 cm (183 cm rounded) | 1830 mm (design value) |

- **Small (FS-S):** 5 ft = 60 in = 152.4 cm = 1524 mm.
- **Medium (FS-M):** 5 ft 6 in = 66 in = 167.64 cm = 1676 mm (Craig's correction, 5:05 AM PT).
- **Large (FS-L):** 6 ft = 72 in = 182.88 cm; 1830 mm is the design value used by the six-foot L full-size scaling work (scale factor 1830/584 from the small-scale L height of 584 mm).

## 2. Naming

The small-scale models in this repo already use the codes S, HD-S, M, HD-M, L and HD. To avoid clashing with those codes, the new target sizes are written **"full-size S / M / L"** or **FS-S / FS-M / FS-L** in docs, model names and tables.

## 3. Relationship to the existing small-scale models

This ladder replaces the old small-scale S/M/L millimeter ladder (S 449 mm, M 516 mm, L 584 mm) as the **target** sizes going forward.

The existing small-scale S, HD-S, M, HD-M, L and HD models remain untouched and active in the repo. They will be reviewed for porting (models, controller, ankle tuning, docs) only after the six-foot build exists. Nothing in this spec changes them.

## 4. Six-foot L full-size work

The six-foot L full-size scaling (factor 1830/584) is a parallel effort that builds the full-size design first. Its paper model entry for the six-foot target, `sim/unit1_L_fullsize_6ft.json`, was added by branch `fullsize-6ft-L-2026-12-12` (PR #40).

## 5. Standing build rule (full-size project)

**Custom-assemble-first.** Build every component custom from the start; swap in off-the-shelf stock parts only as they are found and verified to meet the scaled requirements. Custom is the default; catalog is the upgrade path. (Craig, 2026-12-12 5:06 AM PT.)

**Cost philosophy (full-size project).** Phase one: build-at-any-cost. Get a working full-size robot assembled with custom parts first, without optimizing for price. Phase two: cheapen-as-much-as-possible, which means swapping in cheaper stock parts and simplifying components, as a separate later phase. (Craig, 2026-12-12 5:06 AM PT.)

This cost philosophy applies to the full-size project. The earlier small-scale budget bands (under $15,000 fine; $15,000–20,000 sweating it but possibly proceeding; over $20,000 walk away from custom parts) were for the small-scale custom model (`retired/docs/sim/CUSTOM_MODEL.md`).
