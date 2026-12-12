# HIP_BLOCK_AK45.md — Hip block: AK45-10 hip pitch redraw (2026-12-11)

`cad/hip_block.scad` now holds a CubeMars AK45-10 V3.0 KV75 hip pitch in place of the Dynamixel MX-64AT pocket, at all six sizes (S, HD-S, M, HD-M, L, HD). It is the hip block part of the delegated hip pitch pick (DECISIONS 2026-12-11 9:59 PM PT, pick A; OPEN_FLAGS E114 item 2). The hip roll (XM540-W270-T) and hip yaw (XM430-W350-T) pockets are unchanged. No other drawn motor changed. Branch `hip-block-ak45-v2` (off main f453822), not merged; Craig merges.

Render: `openscad --hardwarnings -D 'variant="S"' -D 'part="block"' -o hip_block_S.stl cad/hip_block.scad` (`part`: `block` printed, `plate` 6061-T6 floor plate, `assembly` block, plate and motor envelopes for reference). All six sizes and the plate and assembly render with no warnings (`test/mechanical/test_cad_consistency.py`).

## 1. Sources (no new motor numbers)

Every AK45-10 number is a constant of `cad/ak45_knee_lib.scad`, which reads the CubeMars "AK45-10 V3.0 KV75" 2D drawing (Rev A) and specification table from https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html (downloaded 2026-12-09):

- Body diameter 53 ± 0.15 mm. Length 45.2 ± 0.3 mm including the output boss.
- Output (rotor) boss: diameter 37 mm, 1 mm proud, 3 x M2.5 x 6 deep on a 27 mm PCD.
- Rear face: 4 x M2.5 x 5 deep on a 47 mm PCD.
- Power and CAN plug XT30PW(2+2)-M on the cylinder at the rear end. Its axial position, 5.8–13.6 mm from the rear face, is **scaled off the drawing (ESTIMATE)**.
- 262 g; 7 N·m peak, 2.5 N·m rated.

The pilot bore (53.5 mm), the cup wall rule (3.4 x s x k mm), the 0.5 mm rim set-back behind the stator face, the 5 mm 6061-T6 floor plate, its radial screws and the 14 mm plug window are the knee block's rules (`docs/mechanical/AK45_KNEE_BLOCK.md`), reused unchanged. The yaw and roll pockets use the ROBOTIS e-Manual envelopes in `cad/dxl_servos.scad`, exactly as before. `test_hip_block_ak45_reuses_the_knee_motor_numbers` fails if a motor number is re-typed in the hip file.

## 2. What changed versus the previous block

The previous block was one size for all six: `servo_cluster(["xm430", "xm540", "mx"])`, 47.2 x 65.1 x 132.5 mm (W x L x D), 140.581 cm³, 168.7 g in Tough 2000 at 1.20 g/cm³ (`docs/parts/PRINT_MANIFEST.md` before this branch).

Layout of the new block (block frame as in `cad/servo_cluster.scad`: X = width = the hip pitch axis, Y = depth with the pockets open at +Y, Z = the stack):
- z 0–88.0 mm: the yaw (XM430) and roll (XM540) pockets of the previous block, at the same Z and Y positions and sizes (29.5 x 47.5 x 34.5 mm and 34.5 x 59.5 x 44.5 mm). They stay centred in X, so each moves +0.75 mm in block coordinates because the block is 1.5 mm wider.
- Above them, the hip pitch cup: a cylinder along X, bore 53.5 mm, tangent to the stack top. The 3.0 mm roof of the roll pocket is the floor under the motor. The pitch axis is 114.75 mm above the yaw end face at every size, centred in Y.
- The cup runs 48.7 mm along X (motor m 1.5–50.2 mm, the knee rule). The floor plate sits in the end of the bore (the last 5.0 mm) with 4 x M2.5 into the rear face and 3 radial countersunk M2.5 from the cup (at 30, 90 and 150 deg from +Y toward +Z, clear of the stack). The rotor boss stands 1.5 mm beyond the -X face.
- The XT30 plug window (11.8 mm axial at block x 28.1–39.9 mm, 14.0 mm tangential) points to +Y, the face where the servo cover plates and cable slots already are.

| Size | W x L x D (mm) | Change vs 47.2 x 65.1 x 132.5 | Cup wall (mm) | Cup outer radius = pitch axis to top face (mm) | Volume (cm³) | Mass, Tough 2000 (g, ESTIMATE) | Change per block (g) |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| S | 48.7 x 62.5 x 144.9 | +1.5 / −2.6 / +12.40 | 3.40 | 30.15 | 152.475 | 183.0 | +14.3 |
| HD-S | 48.7 x 64.465 x 146.983 | +1.5 / −0.635 / +14.483 | 5.4825 | 32.2325 | 170.831 | 205.0 | +36.3 |
| M | 48.7 x 62.5 x 145.41 | +1.5 / −2.6 / +12.91 | 3.91 | 30.66 | 156.075 | 187.3 | +18.6 |
| HD-M | 48.7 x 65.995 x 147.748 | +1.5 / +0.895 / +15.248 | 6.2475 | 32.9975 | 179.141 | 215.0 | +46.3 |
| L | 48.7 x 62.5 x 145.92 | +1.5 / −2.6 / +13.42 | 4.42 | 31.17 | 159.715 | 191.7 | +23.0 |
| HD | 48.7 x 66.76 x 148.13 | +1.5 / +1.66 / +15.63 | 6.63 | 33.38 | 183.328 | 220.0 | +51.3 |

Volumes are the rendered solids in `docs/parts/PRINT_MANIFEST.md` (regenerated on this branch).

- **Depth L** is 62.5 mm where the XM540 pocket sets it (59.5 + 3.0 wall), down from the MX-64AT's 65.1. Where the cup is larger (HD-S, HD-M, HD) it is the cup diameter.
- **Printed mass:** +28.5 / +72.6 / +37.2 / +92.5 / +45.9 / +102.6 g per robot (two blocks) at S / HD-S / M / HD-M / L / HD (ESTIMATE, 1.20 g/cm³).
- **New machined part:** two 6061-T6 floor plates with a pivot hub, 10.959 cm³ at S (10.913 at HD) = 29.6 g each (ESTIMATE, 2.70 g/cm³), +59.2 g per robot. The previous block had no metal plate.
- Both are on top of the motor's +254 g per robot (E114 item 3), which this branch does not touch.
- **BOM:** the resin quantity of `bom/build_bom.py` (`FRX_HIP`) uses the new volumes, 76.57 / 85.21 / 93.95 / 150.62 / 120.63 / 140.57 g at S / M / L / HD / HD-S / HD-M (was 48.0 at every size). Pro-rata totals go to S $10,250.33 / M $10,295.36 / L $10,590.66 / HD $10,728.38 / HD-S $10,325.52 / HD-M $10,651.63 (+$4.32 to +$15.79). The plates are not priced (TBD row, fabricator).
- **Pitch axis to the block's pitch-end face:** 23.6 mm before (`sim/joint_stops.py` `hip_drop`, MX-64 half width + wall + clearance). It is now 30.15 / 32.2325 / 30.66 / 32.9975 / 31.17 / 33.38 mm, +6.55 to +9.78 mm. **Not applied to the sim on this branch** (the sim and mass belong to the `hip-flags-2026-12-11` job). See section 5.
- **Printing:** from HD-S up the block is taller than the 145 mm plate side, so it is printed diagonally or standing (manifest note).

## 3. The toe-in table and the layout

The per-leg toe-in / toe-out table (DECISIONS 2026-12-11 9:59 PM PT, pick B; `firmware/include/joint_limits.h`, generated by `sim/hip_yaw_clearance.py --firmware`) depends on:
- the hip spacing (0.191 H);
- the thigh bar, centred on the hip joint;
- the AK45-10 knee block and the shank (ESTIMATE);
- the skin rule (3.0 mm at S, M, L; 5.0 mm at HD-S, HD-M, HD).

It does not use the hip block or the hip pitch axis drop. The redraw keeps that layout. The yaw pocket keeps its position, the pitch axis stays on the block's plan centre, and the thigh yoke is to straddle the cup like the knee yoke (cheek A on the rotor, cheek B on the plate hub), which keeps the thigh centred on the hip joint. So the table is unchanged and was not regenerated. At S, toe-in is 18.25 deg at 10 deg of flexion, 8.0 at 30 deg and 5.0 at 90 deg; the worst band is 4.75 / 5.25 / 6.75 / 6.5 / 6.75 / 6.5 deg; toe-out standing straight at S is 36.25 deg.

Block-to-block check in plan view. This is an ESTIMATE: it assumes the yaw axis passes through each block's plan centre, because the pelvis interface is not drawn, and it leaves out the yoke. Each block is 48.7 mm wide and L deep, and both legs turn by the same yaw (mirror):

| Size | Hip spacing (mm) | Gap at 0 deg yaw: old / new (mm) | At 45 deg (soft cap): old / new | At 50 deg (hard stop): old / new | Smallest gap at any yaw: old / new | Skin rule (mm) |
| :--- | ---: | :--- | :--- | :--- | :--- | ---: |
| S | 85.76 | 38.56 / 37.06 | 6.35 / 7.13 | 5.55 / 6.58 | 5.35 / 6.53 | 3.0 |
| HD-S | 92.25 | 45.05 / 43.55 | 12.84 / 12.23 | 12.04 / 11.57 | 11.84 / 11.46 | 5.0 |
| M | 98.56 | 51.36 / 49.86 | 19.15 / 19.93 | 18.35 / 19.37 | 18.15 / 19.32 | 3.0 |
| HD-M | 105.05 | 57.85 / 56.35 | 25.64 / 23.95 | 24.84 / 23.19 | 24.64 / 23.03 | 5.0 |
| L | 111.54 | 64.34 / 62.84 | 32.14 / 32.91 | 31.33 / 32.36 | 31.13 / 32.31 | 3.0 |
| HD | 111.54 | 64.34 / 62.84 | 32.14 / 29.90 | 31.33 / 29.10 | 31.13 / 28.91 | 5.0 |

The two hip blocks clear each other by more than the skin rule at every yaw and every size, so the table's limits (at most 45 deg) are not reduced by the blocks. `test_hip_block_ak45_reuses_the_knee_motor_numbers` keeps the smallest gap at 5.0 mm or more. The bench check of E113 (flex both hips, turn in until contact) still applies.

## 4. For the fabricator: confirm before cutting

None of these go to Craig.

1. **Motor dimensions:** confirm on the part or the CubeMars STEP model: body Ø53 ± 0.15, length 45.2 ± 0.3, boss Ø37 x 1.0, and the face roles (rotor or stator), which are read from the first-angle projection. Tune the 53.5 mm pilot bore on a test print (the knee rule).
2. **Bolt patterns and threads:**
   - Rear face 4 x M2.5 x 5 deep on a 47 PCD. Its clocking against the plug is **not in the drawing (TBD)**; the plate holes are drawn at 45 / 135 / 225 / 315 deg.
   - Output 3 x M2.5 x 6 deep on a 27 PCD, for the thigh yoke's cheek A (not drawn).
   - Undimensioned extra holes on both faces (dowels?) and the central bore: TBD.
   - Screw lengths: at most 5 mm of thread into the rear face through the 5.0 mm plate with its 2.6 mm counterbore. The radial screws go into 2.05 mm tap holes, 6 mm deep, in the plate rim.
3. **CAN and power connector clearance:**
   - The XT30PW(2+2)-M axial position (5.8–13.6 mm from the rear face) is an ESTIMATE, scaled.
   - The window is 11.8 mm axial x 14.0 mm, toward +Y. The mating plug's protrusion (the assembly render assumes 12 mm, ASSUMED) and the cable bend radius are TBD.
   - The UART connector (A1257WR-S-3P, spec table) position is not in the views read: TBD.
   - Route the two hip pitch nodes onto the knee CAN bus, with terminators at the bus ends (E114).
4. **Bearings and pivot:**
   - The thigh load enters through the AK45-10's own output bearing (2810 / 2760 N basic dynamic / static rating) on the rotor side.
   - The plate hub (OD = tube + 4.0 mm, 6.5 mm long, the knee S hub) carries cheek B on the 304 tube of the size's `AK_V` row. Use the printed running fit +0.15 or a bushing.
   - The yaw and roll axle bearings, horns, links and the pelvis interface are not drawn (as before).
5. **Fasteners:** 3 x M2.5 countersunk radial, 4 x M2.5 socket head in counterbores (Ø5.0 x 2.6), and the cover-plate screws (TBD, as before). Grade, length and threadlocker are the fabricator's call.
6. **Material and process:**
   - Block: SLA Tough 2000. The cup wall is 3.40 mm at S, the knee minimum. Check the clamp and creep of the stator in resin on a test print.
   - Plate: 6061-T6, machined.
   - HD-S, HD-M and HD do not fit flat on a 145 mm plate side: print diagonally or standing.
7. **Not drawn yet:**
   - The thigh yoke (cheek A on the rotor, cheek B on the hub, bridge) and its hard stops.
   - The tube length and retention.
   - The cover plates for the yaw and roll pockets.
8. **Bench tests (still open, E114):** AK45-10 hip pitch torque at speed under the sleeve, and the E113 toe-in contact check on a built leg pair.

## 5. Not changed on this branch (left to the jobs that own them)

- `cad/unit1_master.scad` `part="hip_block"` still renders the MX-64AT stack. `sim/mujoco/build_model.py` renders it for the sim mass, and `bom/mass_budget.py` keeps `HIP_BLOCK_CM3 = 140.58`. Moving either to the new volumes (section 2) is part of the mass and sim update (E114 item 3, branch `hip-flags-2026-12-11`).
- `sim/joint_stops.py` `hip_drop` (23.6 mm) becomes the cup radius (30.15–33.38 mm). That moves the hip-pitch stop sweep against the pelvis bay. It does not move the hip-yaw table (section 3).
- Firmware, the sim and the mass model are not touched.

## 6. For Craig's review (Jade's calls, not approved)

1. **Cup wall scales with the size (knee rule 3.4 x s x k)** [recommended]. The hip pitch floor grows from 5.7 to 9.8 N·m from S to HD and the knee block already uses this rule. The alternative is one block for all six sizes at the HD wall (220.0 g each, +37.0 g per block at S).
2. **Motor cup stacked above the roll pocket, axis 114.75 mm up** [recommended]. It keeps the block 48.7 mm wide, so the plan view and the toe-in table hold. The block is 12.40–15.63 mm taller. The alternative is a cup beside the stack: about 49 mm wider (the Ø53 motor), which shrinks the leg-to-leg gap.
3. **Thigh yoke straddles the cup (knee-yoke pattern), rotor and cheek A on the lateral side** [recommended]. This keeps the thigh centred on the hip joint, as the toe-in table assumes. A one-sided rotor mount would move the thigh about 24 mm off-centre (half the cup length, ESTIMATE) and the table would need a re-run.
4. **Plug window toward +Y** [recommended], the face where the yaw and roll cables already exit, so all hip cables leave one face.
