#!/usr/bin/env python3
"""Torso vents and fan (backlog item 132): airflow, window sizes, PCM-hold extension, skin openings. Writes docs/mechanical/TORSO_VENTS.md and feeds cad/torso_vents.scad.

  python bom/torso_vents.py           print the document
  python bom/torso_vents.py --write   rewrite docs/mechanical/TORSO_VENTS.md
  python bom/torso_vents.py --check   exit 1 if it is stale

Craig's spec (docs/overview/SYSTEMS_SPEC.md section 2): the PCM brick is the PRIMARY thermal path; vents along the back and sides are SECONDARY and must sit clear of the
skin snap seams or have skin openings; one small torso fan is TERTIARY. The back of the torso is the rear pod, so the vents are on the SIDES. The fan
is the BOM stand-in Noctua NF-A4x10 5V (40 x 40 x 10 mm): its maximum airflow 8.2 m3/h and maximum static pressure 1.78 mm H2O are the maker's figures
(noctua.at/en/nf-a4x10-5v/specification, opened 2026-12-10). The fan curve between them is ASSUMED linear (ESTIMATE); everything else labelled below."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sim"))
sys.path.insert(0, HERE)
import skin_outside_model as SO  # noqa: E402
import skin_surface_6s as S6  # noqa: E402
import torso_shell as TS  # noqa: E402

DOC = os.path.join(HERE, "..", "docs", "mechanical", "TORSO_VENTS.md")
SIZES = SO.SIZES
RHO, CP = 1.184, 1006.0                 # air at 25 C, 101.3 kPa (standard handbook values)
FAN_V_MAX_M3H, FAN_P_MAX_MMH2O = 8.2, 1.78      # Noctua NF-A4x10 5V, maker's maximum airflow and static pressure
FAN_P_MAX_PA = FAN_P_MAX_MMH2O * 9.80665
FAN_MASS_G, FAN_POWER_W, FAN_MM = 15.0, 0.22, (40.0, 40.0, 11.0)   # weight, typical input power, size without the anti-vibration pads (maker's sheet)
FAN_HOLES = 32.0                        # mounting hole spacing (maker)
FAN_BORE_MM = 37.0                      # blade circle bore: ESTIMATE (not on the maker's sheet); the fabricator reads the drawing
FAN_FREE_FRAC = 0.70                    # share of the bore open after hub and struts: ESTIMATE
CD = 0.6                                # discharge coefficient of a sharp slot or orifice: ESTIMATE (generic)
K_INT = 1.5                             # internal losses (brick, packs, SBC), in velocity heads on half the torso cross-section: ESTIMATE
SLOT_W, SLOT_PITCH, END_RIB = 2.5, 5.0, 4.0   # the slot of the speaker grilles in cad/torso_shell.scad (2.5 mm slots at 5 mm pitch) and 4 mm end ribs
OPEN_FRAC = SLOT_W / SLOT_PITCH         # 0.50
SKIN_MESH_FRAC = 0.5                    # open fraction of the skin-opening mesh: ESTIMATE (mesh part TBD)
EFF = 0.5                               # share of the ideal air heat uptake that the internals actually give the air: Jade's call (ESTIMATE; 1.0 is the upper bound)
T_EXIT_MAX = SO.CAP                     # exhaust air at most at the skin cap
RIM_X = 15.0                            # margin from a window to the torso front and back edges (mm)
INTAKE_Z = (0.10, 0.45)                 # intake band, fraction of the torso height from the floor (clear of the 0.62 chest grilles and the 0.8 shoulder slots)
FAN_Z = 0.55                            # centre of the fan window, fraction of the height


def torso(n):
    g = SO.torso_geom(n)
    return dict(W=g["w"] * 1000, Ht=g["ht"] * 1000, TD=g["d"] * 1000)


def op_point(a_in_cm2, a_out_cm2, n):
    """Flow (m3/h) where the linear fan curve meets the vent + internal loss curve. Areas are FREE (open) areas."""
    t = torso(n)
    a_in, a_out = a_in_cm2 * 1e-4, a_out_cm2 * 1e-4
    a_int = 0.5 * t["W"] * t["Ht"] * 1e-6
    k = 0.5 * RHO * ((1.0 / (CD * a_in)) ** 2 + (1.0 / (CD * a_out)) ** 2 + K_INT / a_int ** 2)   # dp = k q^2, q in m3/s
    qmax = FAN_V_MAX_M3H / 3600.0
    # FAN_P_MAX * (1 - q / qmax) = k q^2
    lo, hi = 0.0, qmax
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if FAN_P_MAX_PA * (1 - mid / qmax) > k * mid * mid:
            lo = mid
        else:
            hi = mid
    return lo * 3600.0


def fan_free_cm2():
    return FAN_FREE_FRAC * math.pi / 4 * FAN_BORE_MM ** 2 / 100.0


def intake_plan(n, a_free_total_cm2):
    """Two intake windows (left and right low side walls): window length, slot count, window height and the band check."""
    t = torso(n)
    each = a_free_total_cm2 / 2.0
    length = min(60.0, t["TD"] - 2 * RIM_X)
    slot_len = length - 2 * END_RIB
    n_slots = math.ceil(each * 100.0 / (SLOT_W * slot_len))
    height = n_slots * SLOT_PITCH - (SLOT_PITCH - SLOT_W) + 2 * END_RIB
    band = (INTAKE_Z[1] - INTAKE_Z[0]) * t["Ht"]
    return dict(length=length, slot_len=slot_len, n=n_slots, height=height, band=band, fits=height <= band, free_each=n_slots * slot_len * SLOT_W / 100.0)


def air_heat_w(flow_m3h, tamb, eff=EFF):
    return eff * RHO * CP * (flow_m3h / 3600.0) * max(T_EXIT_MAX - tamb, 0.0)


def pcm_hold_min(n, q, tamb, q_air):
    r = SO.torso_rows(n, q, tamb)
    spare = q - r["q_melt"] - q_air
    return S6.PCM_G / 1000.0 * S6.PCM_LH / spare / 60.0 if spare > 0 else float("inf")


def design(n):
    """Smallest intake free area (steps of 1 cm2) whose operating flow is at least 90 % of the flow with an unrestricted intake (the fan's own window limits the rest)."""
    a_out = fan_free_cm2()
    best = op_point(1000.0, a_out, n)
    for a in range(2, 40):
        if op_point(float(a), a_out, n) >= 0.90 * best:
            return float(a), op_point(float(a), a_out, n), best
    return 40.0, op_point(40.0, a_out, n), best


def f1(x):
    return "never" if x == float("inf") else f"{x:.1f}"


def render():
    out = []
    a = out.append
    a("# TORSO_VENTS.md \u2014 torso side vents and fan: airflow, windows, skin openings, what they buy")
    a("")
    a("Status: design envelope and estimates by Jade (2026-12-10, backlog item 132; Craig approved closing it at 3:45 AM PT). **Generated by `python bom/torso_vents.py --write`** (do not edit by hand; `test/thermal/test_thermal_paths.py` checks it). CAD: `cad/torso_vents.scad` (intake panel, fan frame, side-wall assembly check; all six sizes render with `openscad --hardwarnings`). **Nothing is built and nothing is measured.** The fan curve is a straight line between the two figures the maker publishes (an assumption); the discharge coefficient, the internal loss and the heat uptake of the air are estimates. Craig's order in `docs/overview/SYSTEMS_SPEC.md` section 2 is kept: the PCM brick is primary, these vents are secondary, the fan tertiary.")
    a("")
    a("## 1. What the vents have to do")
    a("")
    ex = [SO.torso_rows(n, 43.9, 25.0)["extra"] for n in SIZES]
    a(f"After the brick saturates, the torso has to shed {min(ex):.1f} to {max(ex):.1f} W (43.9 W case, 25 \u00b0C room, `docs/thermal/SKIN_OUTSIDE_MODEL.md` section 3) by another path to stay under 41 \u00b0C. Moving that with air at an exhaust temperature no higher than the 41 \u00b0C cap, in a 25 \u00b0C room, needs the airflow below (ideal heat uptake, ratio 1.0):")
    a("")
    a("| Room (\u00b0C) | Exhaust air at most (\u00b0C) | Flow for 35 W, ideal (m\u00b3/h) | as a share of the fan's 8.2 m\u00b3/h maximum |")
    a("| ---: | ---: | ---: | ---: |")
    for t in SO.AMBIENTS:
        q = 35.0 / (RHO * CP * (T_EXIT_MAX - t)) * 3600.0
        a(f"| {t:.0f} | {T_EXIT_MAX:.0f} | {q:.1f} | {100 * q / FAN_V_MAX_M3H:.0f} % |")
    a("")
    a("So **one 40 mm fan cannot hold the torso at the cap in steady state** (it would need most of its free-air maximum even with perfect heat transfer, and more than it has at 30 \u00b0C and above). What vents and a fan can do is **take part of the load so the brick lasts longer**; the session limit (`docs/overview/SAFETY.md` 6.6) then governs, not the brick. That is the design target here, and it is the only one the numbers support.")
    a("")
    a("## 2. Inputs")
    a("")
    a("| Input | Value | Source or label |")
    a("| :--- | :--- | :--- |")
    a(f"| Fan | Noctua NF-A4x10 5V (BOM stand-in, not selected): {FAN_MM[0]:.0f} \u00d7 {FAN_MM[1]:.0f} \u00d7 {FAN_MM[2]:.0f} mm without pads, hole spacing {FAN_HOLES:.0f} \u00d7 {FAN_HOLES:.0f} mm, {FAN_MASS_G:.0f} g, {FAN_POWER_W} W typical, 0.044 A typical | maker's sheet (noctua.at, opened 2026-12-10) |")
    a(f"| Fan maximum airflow / static pressure | {FAN_V_MAX_M3H} m\u00b3/h ({FAN_V_MAX_M3H / 1.699:.2f} CFM) / {FAN_P_MAX_MMH2O} mm H\u2082O ({FAN_P_MAX_PA:.1f} Pa) | maker's sheet |")
    a("| Fan curve | straight line between the two maxima | ASSUMED (ESTIMATE; a real curve has a dip, the fabricator measures it) |")
    a(f"| Fan bore and free share | \u00d8{FAN_BORE_MM:.0f} mm, {FAN_FREE_FRAC:.0%} free ({fan_free_cm2():.1f} cm\u00b2) | ESTIMATE (not on the maker's sheet) |")
    a(f"| Air | \u03c1 {RHO} kg/m\u00b3, c_p {CP:.0f} J/(kg\u00b7K) | handbook values at 25 \u00b0C |")
    a(f"| Discharge coefficient of a slot | {CD} | ESTIMATE (generic sharp edge) |")
    a(f"| Internal loss | {K_INT} velocity heads on half the torso cross-section | ESTIMATE |")
    a(f"| Slot | {SLOT_W} \u00d7 length mm at {SLOT_PITCH} mm pitch ({OPEN_FRAC:.0%} open), {END_RIB:.0f} mm end ribs | the speaker grille slot of `cad/torso_shell.scad` |")
    a(f"| Heat uptake of the air | {EFF:.0%} of ideal, exhaust at most {T_EXIT_MAX:.0f} \u00b0C | Jade's call (ESTIMATE) |")
    a("")
    a("## 3. Layout (Jade's calls for Craig's review)")
    a("")
    a("- **The back is the pod, so the vents are on the side walls.** Two **intake windows**, one on each side wall low down (between 0.10 and 0.45 of the torso height, clear of the 0.62 chest grilles and the 0.80 shoulder slots of `docs/mechanical/TORSO_SHELL.md`), and one **exhaust window with the fan** on the right side wall at 0.55 of the height. Air crosses the torso from the low intakes past the PCM brick, hand packs and SBC to the fan. One fan, one exhaust: the BOM carries one.")
    a("- **The fan's window is the limiting opening** (its free area is below any sensible intake), so the intakes are sized to cost at most 10 % of the flow the fan can give through an open intake.")
    a("- **Skin openings.** The skin seals the torso, so each window needs an opening in the skin of the same outline with an open mesh in it. The openings keep **at least 10 mm** from any snap magnet and its steel disc (the magnet keep-out distance is itself TBD by bench test, `docs/DECISIONS.md` S2) and sit between seams, not across them. The seam positions are not drawn: **a skin pattern job must check the three windows against them** before the skin is cast.")
    a("- **Not vented:** the pod (sealed; its heat is the 2.7 W coil estimate) and the pelvis (the converter decks are not in the torso's heat figure; not modelled here).")
    a("")
    a("## 4. Sizing, per size")
    a("")
    designs = {n: design(n) for n in SIZES}
    a("Free (open) areas. The intake is the smallest whole-cm\u00b2 total whose operating flow is at least 90 % of the flow with an unrestricted intake.")
    a("")
    a("| | " + " | ".join(SIZES) + " |")
    a("| :--- | " + " | ".join(["---:"] * 6) + " |")
    a("| Torso side wall, height \u00d7 depth (mm) | " + " | ".join(f"{torso(n)['Ht']:.1f}\u00d7{torso(n)['TD']:.1f}" for n in SIZES) + " |")
    a(f"| Exhaust (fan) free area (cm\u00b2) | " + " | ".join(f"{fan_free_cm2():.1f}" for n in SIZES) + " |")
    a("| Operating flow, unrestricted intake (m\u00b3/h) | " + " | ".join(f"{designs[n][2]:.2f}" for n in SIZES) + " |")
    a("| Intake free area total (cm\u00b2) | " + " | ".join(f"{designs[n][0]:.0f}" for n in SIZES) + " |")
    a("| Intake free area as drawn, both windows (cm\u00b2; at or above the sized area, so the flow below is conservative) | " + " | ".join(f"{2 * intake_plan(n, designs[n][0])['free_each']:.2f}" for n in SIZES) + " |")
    a("| Operating flow, as designed (m\u00b3/h) / share of the fan maximum | " + " | ".join(f"{designs[n][1]:.2f} / {100 * designs[n][1] / FAN_V_MAX_M3H:.0f} %" for n in SIZES) + " |")
    plans = {n: intake_plan(n, designs[n][0]) for n in SIZES}
    a("| Each intake window: length \u00d7 height (mm) | " + " | ".join(f"{plans[n]['length']:.0f}\u00d7{plans[n]['height']:.1f}" for n in SIZES) + " |")
    a("| Slots per intake window (length \u00d7 2.5 mm) | " + " | ".join(f"{plans[n]['n']} \u00d7 {plans[n]['slot_len']:.0f}" for n in SIZES) + " |")
    a("| Intake band available (mm) / fits | " + " | ".join(f"{plans[n]['band']:.1f} / {'yes' if plans[n]['fits'] else 'NO'}" for n in SIZES) + " |")
    a("| Skin opening per window with the mesh at 50 % open: gross intake window (cm\u00b2) | " + " | ".join(f"{plans[n]['length'] * plans[n]['height'] / 100.0:.1f}" for n in SIZES) + " |")
    a("| Skin opening at the fan window, 40 \u00d7 40 mm (cm\u00b2) | " + " | ".join("16.0" for n in SIZES) + " |")
    a("")
    a("## 5. What the fan buys (estimates)")
    a("")
    a("Heat the air carries away (W) = 50 % \u00d7 \u03c1 c_p \u00d7 flow \u00d7 (41 \u00b0C \u2212 room); the PCM then absorbs the rest after the skin has shed what it can, so the hold is the brick's 90.1 kJ divided by what is left. The skin outside stays at the melt-point value of `docs/thermal/SKIN_OUTSIDE_MODEL.md` while the brick melts.")
    a("")
    a("| Room (\u00b0C) | Quantity | " + " | ".join(SIZES) + " |")
    a("| ---: | :--- | " + " | ".join(["---:"] * 6) + " |")
    for t in SO.AMBIENTS:
        qa = {n: air_heat_w(designs[n][1], t) for n in SIZES}
        a(f"| {t:.0f} | heat carried by the air (W) | " + " | ".join(f"{qa[n]:.1f}" for n in SIZES) + " |")
        a(f"| {t:.0f} | PCM hold at 43.9 W, no fan (min) | " + " | ".join(f1(pcm_hold_min(n, 43.9, t, 0.0)) for n in SIZES) + " |")
        a(f"| {t:.0f} | PCM hold at 43.9 W, fan on (min) | " + " | ".join(f1(pcm_hold_min(n, 43.9, t, qa[n])) for n in SIZES) + " |")
        a(f"| {t:.0f} | PCM hold at 39.6 W, fan on (min) | " + " | ".join(f1(pcm_hold_min(n, 39.6, t, qa[n])) for n in SIZES) + " |")
    a("")
    a("**Mass and power:** fan 15 g (maker); the intake panels and fan frame are printed in the frame resin (1.20 g/cm\u00b3): estimates in section 7. Fan power 0.22 W typical from the 5V_AUX rail (`docs/electrical/ELECTRONICS.md`, GPIO 41 switch, GPIO 47 tach).")
    a("")
    a("## 6. How it is run (requirements for the firmware job, Jade's calls for Craig's review)")
    a("")
    a("- **Fan on** when the torso inner-skin sensor of `docs/overview/SAFETY.md` 6.6 reads 34 \u00b0C or more (the brick's melt point 36.5 \u00b0C is the other side of the layers, so the skin sits near 33.5 \u00b0C while it melts); **off** below 32 \u00b0C. The warn (38 \u00b0C), trip (39 \u00b0C or 30 min) and restart (36 \u00b0C) levels of section 6.6 are **unchanged**: the fan does not move the cut-off, it only gives the brick longer to hold the skin down.")
    a("- **Tach check:** no tach pulse for 2 s with the fan commanded on is a fault (warn and treat as fan off; the session limit already covers it).")
    a("")
    a("## 7. CAD and mass (`cad/torso_vents.scad`)")
    a("")
    a("The CAD draws, per size, the **intake panel** (a 2 mm \u00d7 wall_k plate with the slots above, one per side), the **fan frame** (a 46 \u00d7 46 mm plate with the \u00d8" + f"{FAN_BORE_MM:.0f}" + " mm bore and four 32 \u00d7 32 mm M3 holes) and the **side-wall assembly check** with the window positions. The torso shell itself (`cad/torso_shell.scad`) is not edited by this item: the three windows are to be cut with the positions below when the shell is next revised, and the panels bond into them.")
    a("")
    a("| | " + " | ".join(SIZES) + " |")
    a("| :--- | " + " | ".join(["---:"] * 6) + " |")
    a("| Intake window centre height above the shell floor (mm) | " + " | ".join(f"{(INTAKE_Z[0] * torso(n)['Ht'] + plans[n]['height'] / 2):.1f}" for n in SIZES) + " |")
    a("| Fan window centre height above the shell floor (mm) | " + " | ".join(f"{FAN_Z * torso(n)['Ht']:.1f}" for n in SIZES) + " |")
    pm = {}
    for n in SIZES:
        k = TS.geo(n)["k"]
        plate = 2.0 * k
        pm[n] = (2 * plans[n]["length"] * plans[n]["height"] - 2 * plans[n]["n"] * plans[n]["slot_len"] * SLOT_W) * plate * 1.20e-3 + 46 * 46 * 3 * k * 1.20e-3 - math.pi / 4 * FAN_BORE_MM ** 2 * 3 * k * 1.20e-3
    a("| Panels and frame, resin (g, ESTIMATE) + fan 15 g | " + " | ".join(f"{pm[n]:.1f} + 15" for n in SIZES) + " |")
    a("")
    a(f"The panel and frame masses are **not** yet in `bom/mass_budget.py` (it is another job's file): {min(pm.values()) + 15:.0f} to {max(pm.values()) + 15:.0f} g per robot with the fan, far inside the 27.2 kg cap.")
    a("")
    a("## 8. Open items")
    a("")
    a("- **Jade's calls for Craig's review:** side windows, one fan on the right, two low intakes; the 90 % rule for the intake size; the fan-on level 34 \u00b0C; the 10 mm snap keep-out.")
    a("- **Needs Craig's OK (conservative option):** none that changes a spec. The conservative reading is kept: the 30 min session limit and the 39 \u00b0C trip stay as they are; the fan only adds margin. If Craig wants a **longer session** than 30 min, the hold with the fan on (section 5) is the number to quote, and it needs the bench log below first.")
    a("- **For the fabricator (not Craig's items):** read the fan drawing for the bore and the hub; measure the fan's real flow against the three windows with a mock-up torso (the largest assumption here is the straight-line curve); choose the skin-opening mesh and its open fraction (part TBD); confirm the windows against the skin seams once drawn; a thermocouple log of the exhaust air.")
    a("- **Not modelled:** local recirculation, the heat the pod and pelvis add to the air, dust, and the skin's effect on the air path.")
    a("")
    return "\n".join(out) + "\n"


def current(text):
    return open(DOC, encoding="utf-8").read() == text if os.path.exists(DOC) else False


def main(argv):
    text = render()
    if "--check" in argv:
        if not current(text):
            print("STALE: run python bom/torso_vents.py --write")
            return 1
        print("current")
        return 0
    if "--write" in argv:
        open(DOC, "w", encoding="utf-8").write(text)
        print("wrote", DOC)
        return 0
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
