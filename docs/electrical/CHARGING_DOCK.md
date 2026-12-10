# CHARGING_DOCK.md — Charging dock on the 6S system (contacts on the pod's rear face)

**Status.** Design, 2026-12-10 (Jade; Craig's 1:21 AM PT job). Generator `bom/dock_study.py` (the tables between the markers are written by `python bom/dock_study.py --write` and checked by `test/electrical/test_dock.py`); CAD `cad/dock.scad`; BOM rows in `bom/build_bom.py`; dock section of `docs/build/FAB_GUIDE.md` section 7. Every number is an ESTIMATE from the repo's own models unless a datasheet is named. No firmware is changed. No approved spec is changed (sizes, 27.2 kg cap, AK45-10 knees on 6S, the pod, joint-stop decisions, stock STS3250 ankle).

## 1. Decisions

**Jade's calls for Craig's review**
1. **Dock contacts move from the spine to the pod's rear face.** The pod now covers the back (Craig 12:36 and 12:37 AM PT), so the spine is no longer the rearmost surface. Contact height stays where it was, 0.144 H above the hip axis (mid-torso, `cad/dock.scad` `contact_z`), which is inside the pod's rear face at all six sizes (section 3 table C). The skin keeps a framed opening over the contacts, as in SYSTEMS_SPEC section 14 item e.
2. **Charge limit stays 5 A**: 1.0C on the 6S1P packs (S, HD-S, M), 0.5C on the 6S2P packs (HD-M, L, HD). Section 3 table A shows the limit as the smallest of the five constraints. A faster charge of the 6S2P (up to 1.0C, 10 A, 250 W) would need a different charger and 4 + 4 power contacts; it is **an option, not applied**.
3. **Contact layout is the 3 + 3 power + 2 sense Craig approved (t327u)**, now drawn as two 16 × 12 mm power pads (three 2.54 mm pitch contacts land on each) and two 10 × 12 mm sense pads, 4 mm gaps, a 64 mm row; head 90 mm wide; magnets at +-37.5 mm (opposite polarity).
4. **Two tapered Ø5 mm guide pins** on the dock head at +-40 mm and 16 mm above the pad row, entering 9 mm sockets in the pod face, because the foot recesses alone do not hold the pads (section 3 table D: yaw allowance gives +-7 to +-12 mm at the pod face against +-4 mm for a 10 mm sense pad).
5. **The dock base splits into two dowelled sections** (front with the foot recesses, rear with the column; three Ø6 dowels, seam at 130 mm) because the pod pushes the head 187–216 mm behind the front edge and the base is 247–276 mm deep against the 219 mm bed.
6. **A 7th PN Labs Protect OVP module on the charge path**, trip **26.2 V**. The TinyBMS in contactor mode does not open the contactor on an over-voltage fault (it only switches its own charger output), so a charger fault would otherwise put the dock supply voltage on the pack. 26.2 V is 1.0 V above the full-charge 25.2 V; with the module's 3 % accuracy the real trip is 25.4–27.0 V (above full charge, below the AK48 driver's 28 V). Cost $24.99, 28 g (inside the pod's controlled-stop-electronics guess; not added to the mass ladder). The six existing modules stay where they are; this one is not in series with a knee.
7. **Dock-side 7.5 A fuse** in the dock cable, and the robot-side 7.5 A fuse stays. The dock supply or charger cable can then be shorted without relying on the robot.
8. **Charger: the SkyRC B6neo in LiPo "Charge" mode** (4.20 V per cell, no balance lead; its Li-ion program stops at 4.1 V). Set 5 A, 6 cells.

**Needs Craig:** nothing blocks this. For his review: the contact move (call 1), the 4 + 4 option (call 2), the guide pins and split base (calls 4–5), the 7th module (call 6).

**Craig's decision recorded.** The S pod stays 100.0 mm deep against the 70 mm torso with the 536 cm³ bank (Craig 1:23 AM PT). **Craig decided at 1:40 AM PT to deepen the S torso shell by about 30 mm so the pod sits flush**; that deepening, not the bank cap, gives the flush fit. The dock contacts stay reachable on the pod's rear face with the deeper torso: the pod's rear face is the rearmost surface at every size, the torso grows around the pod's sides to meet it, and the skin opening is cut over the contacts. `cad/dock.scad` `POD_X` for S assumes the pod does not move with the torso.

**Updated 3:27 AM PT (Craig's S balance move, applied as a layout inside the pod).** The S pod's contents centroid sits 7.5 mm forward of the envelope centre (`bom/power_dist_study.py` `POD_FWD_MM`), so the S CoM is +0.0 mm from the ankle axis. **The pod envelope does not move, so `POD_X` (S 138.0 mm), the dock contacts and the hip-extension clearance (S 16.9 mm skin-on) are unchanged;** a rigid 7.5 mm move would put the pod front through the bay back wall and the converter decks and cut the clearance to about 9.4 mm (`docs/electrical/CONTACTOR_FIT.md` section C2).

**Updated 2:40 AM PT (Jade's call for Craig's review; `docs/electrical/CONTACTOR_FIT.md`).** One source of truth for the pod's position: **the pod's front face is the pelvis-bay back wall** (`bay_x`, from the hip axis), and the torso grows forward of that plane (`docs/mechanical/TORSO_SHELL.md`), so the torso job no longer moves the pod. Two corrections to the numbers: (1) the pod now carries the second series contactor (`docs/overview/SAFETY.md` 9.3), 327 cm³, which deepens it to **116.0 mm at S, 87.5 HD-S, 93.3 M, 69.6 HD-M, 69.8 L and HD** (the earlier 100.0 / 74.2 / 80.4 / 59.5 / 59.7 are the pod without it); (2) the table below counts from the **ankle axis**, but the old values counted from the hip axis. In the sim stance the ankle axis stands 15 s behind the hip axis (`sim/mujoco/results/mass_com.json`, 15.0 mm at S), so the pod rear face is `bay_x + pod depth − 15 s` behind the ankle: **S 138.0 mm** (it was 137.0, the two corrections nearly cancel at S), HD-S 112.0 (was 114.8), M 118.3 (122.7), HD-M 97.1 (105.4), L 97.8 (107.2), HD 98.8 (108.2). `POD_X` in `cad/dock.scad` and `test/electrical/test_dock.py` carry the same numbers. The hip-extension clearance below is unchanged, because the pod grows backward, not downward. The dock's head still needs the sim stance (ankle 15 s behind the hip) to hold when standing in the recesses: bench check B43.

## 2. Charge path and fuse

Dock supply -> dock-side 7.5 A fuse -> cable -> pads -> pod-face contacts -> robot 7.5 A blade fuse -> Protect module (7th, ideal diode, trip 26.2 V) -> +B -> F0 (125 A MEGA) -> K1 (GV200, closed to charge) -> pack through the BMS common port (P-; never at B-). The wire is 12 AWG (9.3 A). The charge path is **not** the bank's U4 + D_CHG (2 A), which feeds only the reserve bank.

- 5 A charge < 7.5 A fuse < 9.3 A wire; the fuse is at or above the 5 A bound and at or below the wire (the repo's fuse rule).
- Contacts: Mill-Max 811/813, 2 A continuous, 3 A peak each (the lower figure is used). Three per polarity: 6 A continuous, 9 A peak. 5 A is 1.67 A per contact. The 7.5 A fuse rating is above the 6 A continuous figure, so a sustained fault between 6 and 7.5 A is not cleared by the fuse; the charger limit (5 A set, 10 A maximum) is the first line, and the contact thermal check is bench item B43. Conservative choice kept: no change to 3 + 3.
- The dock-side fuse protects the cable and the pads; the robot-side fuse protects the robot's wire. Neither is sized to protect a contact from a mid-range overcurrent, and that is not claimed.

## 3. Generated tables

<!-- dock_study.py BEGIN (generated by bom/dock_study.py; do not edit by hand) -->

**A. Charge current per pack (dock limit 5 A; P50B standard charge 5.0 A per cell, maximum 25 A, 4.20 V)**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Pack | 6S1P (5 Ah, 108 Wh) | 6S1P (5 Ah, 108 Wh) | 6S1P (5 Ah, 108 Wh) | 6S2P (10 Ah, 216 Wh) | 6S2P (10 Ah, 216 Wh) | 6S2P (10 Ah, 216 Wh) |
| Cell standard charge, pack equivalent (A) | 5.0 | 5.0 | 5.0 | 10.0 | 10.0 | 10.0 |
| **Dock charge limit (A) = min(5 A set, 3 × 2 A contacts, 9.3 A wire, 10 A charger, 200 W ÷ 25.2 V)** | **5.0** | **5.0** | **5.0** | **5.0** | **5.0** | **5.0** |
| C-rate / per-cell current (A) | 1.00C / 5.0 | 1.00C / 5.0 | 1.00C / 5.0 | 0.50C / 2.5 | 0.50C / 2.5 | 0.50C / 2.5 |
| Share of the cell's standard rate | 100 % | 100 % | 100 % | 50 % | 50 % | 50 % |
| Charge power, 18.0 V → 25.2 V (W) | 90 → 126 | 90 → 126 | 90 → 126 | 90 → 126 | 90 → 126 | 90 → 126 |
| Pack current with the robot parked on the dock (12.7 W load, ESTIMATE) (A) | 4.50 | 4.50 | 4.50 | 4.50 | 4.50 | 4.50 |
| Charge time, CC phase at the dock limit, 18.0 V to 4.20 V (h, ESTIMATE: capacity ÷ current × 0.85) | 0.8 | 0.8 | 0.8 | 1.7 | 1.7 | 1.7 |

**B. Dock supply**

| Item | Value |
| :--- | :--- |
| Charger output at the limit | 5 A × 25.2 V = **126 W** (the B6neo's 200 W cap would allow 7.9 A) |
| Charger input at 90 % (GUESS) | **140 W**, 5.8 A at 24 V (the charger's DC input is 10–28 V, 12 A) |
| Mean Well LRS-150-24 (24 V, 6.5 A, 156 W) | margin **1.11 ×** on power, 1.11 × on current; trim 21.6–26.4 V stays inside the charger window |
| Supply spec (any substitute) | 24 V nominal, **at least 154 W** (110 % of the charger input), output inside 10–28 V including trim, current limit or hiccup short-circuit protection, fused 7.5 A in the dock cable |

**C. Contacts on the pod's rear face against the grown pod (bank envelope 536 cm³ at S, HD-S and M; 536–640 at the others, the deeper 640 used)**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Pod rear face W × H (mm) | 116 × 235 | 125 × 262 | 134 × 255 | 142 × 303 | 151 × 285 | 151 × 285 |
| Pod depth behind the torso back, grown pod (mm) | 116.0 | 87.5 | 93.3 | 69.6 | 69.8 | 69.8 |
| Pod rear face behind the ankle axis (mm) | 138.0 | 112.0 | 118.3 | 97.1 | 97.8 | 98.8 |
| Contact row 64 mm wide, head 90 mm wide: margin to the pod face width, each side (mm) | 13.1 | 17.5 | 21.8 | 26.2 | 30.6 | 30.6 |
| Contact height above the hip axis, 0.144 H (mm) | 64.7 | 69.6 | 74.3 | 79.2 | 84.1 | 84.1 |
| Pod bottom / top above the hip axis (mm) | 23.6 / 259 | 23.6 / 286 | 23.6 / 278 | 23.6 / 327 | 23.6 / 308 | 23.6 / 308 |
| **Head (50 mm tall) clear of the pod bottom edge (mm)** | **16.1** | **21.0** | **25.7** | **30.6** | **35.5** | **35.5** |
| Head clear of the pod top (mm) | 169 | 191 | 179 | 223 | 199 | 199 |
| Hip-extension stop (35°) clearance to the pod, skin on (mm; unchanged by the contacts) | 16.9 | 14.6 | 19.0 | 18.0 | 21.1 | 15.1 |

**D. Dock geometry that follows (dock base, mm)**

| Quantity | S | HD-S | M | HD-M | L | HD |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Head face behind the front edge of the base | 215.6 | 193.7 | 204.0 | 187.0 | 191.8 | 192.8 |
| Base depth (head face + head + column + 5 mm) | 275.6 | 253.7 | 264.0 | 247.0 | 251.8 | 252.8 |
| Fits the 219 mm print bed as one piece | **no: split, two dowelled sections** | **no: split, two dowelled sections** | **no: split, two dowelled sections** | **no: split, two dowelled sections** | **no: split, two dowelled sections** | **no: split, two dowelled sections** |
| Foot recess yaw allowance, ±° (2 × 3 mm clearance ÷ foot length) | 5.0 | 4.7 | 4.4 | 4.1 | 3.9 | 3.9 |
| Contact offset from that yaw at the pod face, ± mm (recess alone) | 12 | 9 | 9 | 7 | 7 | 7 |
| Sense-pad tolerance, ± mm (10 mm pad, 2 mm tip) | 4 | 4 | 4 | 4 | 4 | 4 |
| Recess alone meets the pad tolerance | **no: guide pins needed** | **no: guide pins needed** | **no: guide pins needed** | **no: guide pins needed** | **no: guide pins needed** | **no: guide pins needed** |

<!-- dock_study.py END -->

Pod rear-face position follows `bom/power_dist_study.py` `grown_pod` (75 % packing, ESTIMATE: there is no pod CAD) plus `sim/joint_stops.py` `layout()` for the pelvis bay back wall. HD-S and HD-M are not in `pelvis_bay_rows`; `dock_study.py` adds their bay heights.

## 4. Contacts against the grown pod, all six sizes

The 90 mm head and 64 mm row fit inside the pod's rear face at every size (smallest margin 13.1 mm each side at S). The 50 mm tall head clears the pod's bottom edge by 16.1 mm at S, the tightest size: the pod face must be at least 66 mm tall above its bottom edge at the contact height, and it is 235 mm tall at S. The hip-extension stop clearance (skin on) is unchanged by the contacts, minimum 14.6 mm at HD-S; the contacts are 2–3 mm proud of the pod face and sit above the stop's swept zone.

## 5. Alignment

Three stages: foot recesses (2 mm deep, 3 mm clearance per side; they set position to the yaw allowance in table D), the tapered guide pins into the pod's 9 mm sockets (+-4 mm capture, sets yaw and height), then the opposite-polarity magnets seat the face and set contact pressure. IR beacon on the column top for the approach. Walk-in docking stays hand placement until a walk is on the measurement card (Craig-approved t331u).

## 6. Dock power supply

Charger output at the limit is 5 A x 25.2 V = 126 W; the charger input is about 140 W (90 % efficiency, GUESS), 5.8 A at 24 V. The Mean Well LRS-150-24 (156 W) covers it with 1.11x margin; a substitute must be 24 V nominal, at least 154 W, with its trimmed output inside the B6neo's 10–28 V input and a current limit or hiccup short-circuit mode. The earlier text in SYSTEMS_SPEC and the BOM (84 W = 5 A x 16.8 V) was the 4S figure and is corrected.

## 7. Open items

- The unfused 2 AWG run in the pod for S and M (POWER_6S section 10) is not changed here.
- The pod has no CAD: `POD_X` is an estimate; re-check when the pod is drawn.
- Contact thermal rise at 5 A on the real parts, pin and magnet seating, the OVP trip, the charger program: B43.
- B6neo LiPo "Charge" mode accepted by the P50B pack at 4.20 V: bench, with a calibrated meter (the manual lists the LiPo program at 4.2 V per cell; the cell datasheet charge voltage is 4.20 V).
- Charge-complete criterion and state-of-charge method stay TBD (unchanged).

## 8. For the fabricator

Pod rear-face contact plate and the pod's guide sockets; the contact part (Mill-Max 811/813 family, pad material TBD); the skin's framed opening; the 7th Protect module's mounting and trim to 26.2 V; the 7.5 A fuse holder in the dock cable; the Mean Well or equivalent supply; dowels (Ø6 x 20 mm, quantity per seam 3) and glue; print the sections in PETG; print orientation and the cable gland are the fabricator's choice. Prices not listed in `bom/build_bom.py` stay TBD.
