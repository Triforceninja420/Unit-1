# MASS_RECONCILIATION_O9.md: FS-L-male Mass Reconciliation (O9 — RESOLVED)

Design Release (Rev C), Dec 20, 2026 (modeled design estimate).

## Adopted Design Baseline
- **Adopted `FS-L-male` design build mass:** **107.64 kg** (`docs/overview/FULLSIZE_MASS_BUDGET.md` section 23, confirmed Dec 20, 2026).
- **Reconciliation ratio vs Step 3 parametric sim (`95.76 kg`):** `107.64 / 95.76 = 1.124060`.
- All 12 variants in `variant_dimensions_ESTIMATE.csv` and `fab_package_summary.json` now carry both the Step 3 sim mass (`total_mass_kg_ESTIMATE`) for simulation traceability and the reconciled build mass baseline (`design_baseline_mass_kg_ESTIMATE`) for fabrication planning.
- **For the fabricator:** Weigh as-built hardware on the bench to replace modeled mass estimates.
