# FEMALE_FRAME_AUDIT_ESTIMATE.md: Standard & HD Female Frame Geometric Audit (O3 — RESOLVED)

Design Release (Rev C), Dec 20, 2026 (modeled design estimate). Audits the 12 female-specific frame STEP files (`DK-HIP-01`, `DK-SHO-01`, `FP-PLT-01-L/R`, `AK-LUG-01-L/R`, `GR-CLV-01-L/R`, `GR-EMT-01-L/R`, `GR-EYK-01-L/R`) across all 6 female variants (`FS-S/M/L-female` and `FS-HD-S/M/L-female`).

## 1. Solid & Hole Roundness Checks (PASS)
- All female rebuilt/translated STEP files across all 6 female variants pass CadQuery/OCCT B-Rep validation (`isValid() == True`, single solid per file).
- All cylindrical hole and bore radii stay round (no elliptical distortion) and match the male counterpart diameters.
- Zero hole breakouts across all 6 female variants.

## 2. O3 Resolution: `AK-LUG-01` M5C Bolt Edge Ligament Fix
- **Prior issue:** On the narrowed female foot plate (`y = ±92.61 mm` at 6-ft L scale), keeping the male `AK-LUG-01` M5C bolt row at `y = 86.0 mm` left only a `3.86 mm` edge ligament (`3.21 mm` at `FS-S-female`).
- **Adopted fix (Rev C):** Shifted `AK-LUG-01` M5C bolts inboard from `y = 86.0` to `y = 80.0 mm` on both female `FP-PLT-01` and female `AK-LUG-01`, and extended the `AK-LUG-01` base inner edge from `y = 75.0` to `y = 69.0 mm` while keeping the roll-rod pin axis at `LY = 125.0 mm` (preserving roll-rod kinematics and skew).
- **Verified ligaments after fix:**
  - `FS-L-female` / `FS-HD-L-female` (`k=1.000`): center-to-edge `12.61 mm` (`2.29D`), ligament **`9.86 mm`** (base overlap `23.61 mm` vs male `22.80 mm`).
  - `FS-M-female` / `FS-HD-M-female` (`k=0.91585`): center-to-edge `11.55 mm` (`2.29D`), ligament **`9.03 mm`**.
  - `FS-S-female` / `FS-HD-S-female` (`k=0.83279`): center-to-edge `10.50 mm` (`2.29D`), ligament **`8.21 mm`** (`>= 1.5D` on every female size).
