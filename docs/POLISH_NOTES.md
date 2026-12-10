# POLISH_NOTES.md — Phase 6 repo polish (2026-12-09)

## What changed in Phase 6
- `README.md`: links to the spec sheet, fab guide and sim results; height and mass rows carry the four variants; stale status text updated (XL430 / MX-64 split and MX(2.0) firmware are Craig-approved; the 4S1P 5.0 Ah pack and 11.5 V setpoint are Craig-approved; the knee result now says "within stall, continuous stand FAIL" instead of "verified"); new sections: Gallery, Size variants, Repository layout, Check it locally.
- **Gallery:** Craig's five renders (`Unit-1_Frame_Render.jpg`, `Unit-1_Upper_Torso_Render.jpg`, `Unit-1_Knee_Render.jpg`, `Unit-1_Ankle_Render.jpg`, `Unit-1_Hand_Render.jpg`, repo root) are embedded as placeholders, each captioned with the closest CAD file. No image was moved or renamed, so existing links keep working.
- `docs/SPEC_SHEET.md`: one-page summary with a status tag on every line.
- `docs/SCALE.md`: knee heading and DYNAMIXEL heading brought up to date (Phase 3 result; split Craig-approved).

## Naming conventions used across the repo
- Variants: **S, M, L, Heavy-Duty**; the short code **HD** is used in tables, SCAD (`variant="HD"`) and Python keys.
- Servos: **MX-64AT** and **XL430-W250-T** (short **XL430**) for ROBOTIS DYNAMIXEL; **ST-3215-C018** (short **C018**), **STS3215**, **STS3032** for Feetech.
- Status tags: **Craig-decided** (Craig's own decision), **Craig-approved** (Craig signed off a proposal, t327u), **PROPOSED — needs Craig sign-off**, **TBD** (part or value not selected).
- Rails: **12 V** and **6 V**. Data lines: Feetech bus, Dynamixel line, third line (three ESP32-S3 UARTs).
- Files: CAD in `cad/*.scad` (snake_case), generated docs say so in their first line (`docs/SIM_RESULTS.md`, the variant block in `docs/SCALE.md`).

## CI paths (unchanged)
- `.github/workflows` runs `pytest test/` and the SCAD sanity check on `cad/femur_knee.scad` (keys `bone_length`, `bone_width`, `bone_depth`, `outer_radius`, `servo_pocket_w`, `pivot_pin_dia`). None of these paths or keys moved.
- Generated docs are checked by tests: `python sim/run_sim.py --check`, `python sim/variants.py --check`.

## Left as is (flag, not changed)
- Older design notes in `docs/` (`BUILD.md`, `FRAME.md`, `MASTER_DESIGN.md`, `OPTIMUS_MAP.md`, `UBHP-1.md`, `INDUSTRIAL.md`, `PIPELINE.md`, `PHASE0.md`, `TORQUE.md`, `MIN_PARTS.md`, `OPTIONAL_SHELL.md`, `VISION.md`, `CONSTITUTION.md`, `FAILURES.md`, `MEASUREMENT_CARD.md`, `DIMENSION_SHEET.md`) predate the systems spec and may carry superseded numbers. Moving them to an archive folder is PROPOSED — needs Craig sign-off; nothing was deleted.
- The repo title ("Articulated Bipedal Doll Endoskeleton") is unchanged; renaming is Craig's call.
- `LOCKS.md` and `DESIGN.md` keep the t319u wording "4S or larger"; the approved 4S1P 5.0 Ah pack sits inside that lock.
