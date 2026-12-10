"""Ankle dorsiflexion headroom beyond the 20 deg stop and the 2.5:1 stage keep-out (docs/ANKLE_JOINT.md section 13).
Run: python3 bom/ankle_dorsi_stage.py

CAD-measured figures (cad/ankle_joint.scad, OpenSCAD 2021.01, bisection at 0.5 deg) are typed in below with the command that
reproduces them; everything derived from them is computed here. Mass and inertia are ESTIMATES (docs/ANKLE_STAGE.md stage mass,
point masses at the servo axes). The stop is NOT changed by anything in this file: dorsi_deg stays 20.
"""
import math
import runpy
import os

_A = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ankle_joint.py"), run_name="ankle_joint_module")
VARIANTS, ORDER, layout, mass, com = _A["VARIANTS"], _A["ORDER"], _A["layout"], _A["mass"], _A["com"]
SV_LONG, SV_HALF, R_SP, PIN_D, BUMP_T, DORSI = _A["SV_LONG"], _A["SV_HALF"], _A["R_SP"], _A["PIN_D"], _A["BUMP_T"], _A["DORSI"]

# --- 1. dorsiflexion ---------------------------------------------------------------------------------------------------------
# CAD bisection: fork (pitch = -d, stop pocket extended to d, fork crossbar height left at its 20 deg value) against the cradle,
# P servo body + 12 mm plug keep-out (plug_zone: an ESTIMATE), heel base, forefoot block and R servo + plug. Same result at roll 0, -35 and +15.
# The first hit at every size is the fork's medial arm hull against P's plug keep-out; the P servo body alone is still clear at that angle.
# Reproduce: openscad -D variant=... -D part=check_pitch -D pitch=-D -D dorsi_deg=D -D p_corner_deg=20 cad/ankle_joint.scad (empty = clear)
DORSI_CLEAR = {"S": 27.5, "HD-S": 25.0, "M": 27.0, "HD-M": 24.5, "L": 26.5, "HD": 24.0}      # deg, last clear angle (0.5 deg steps)
DORSI_HIT = {"S": 28.0, "HD-S": 25.5, "M": 27.5, "HD-M": 25.0, "L": 27.0, "HD": 24.5}        # deg, first interference
MARGIN_DEG = 1.0          # margin under the last clear angle if the bumper-crushed (rigid) stop may reach the keep-out
WALL_MIN = 1.0            # mm, least stop-pocket end wall kept in the P plate
R_OUT = R_SP + PIN_D / 2 + 0.75          # pocket outer radius, as drawn in cad/ankle_joint.scad (sector(...))
# toe tendon (docs/TOE_TENDON_REDESIGN.md): spring 3 N/mm on an idler arm r_a = 12 mm; force at the 20 deg stop 42.98-59.81 N; design >= 72 N
KS, R_A, F_STOP_LO, F_STOP_HI, F_DESIGN = 3.0, 12.0, 42.98, 59.81, 72.0
SHEATH_R_OFF = 8.0        # mm, guided sheath offset (lost-motion model of the toe job)


def d_end():
    return math.degrees(math.asin((PIN_D / 2 + BUMP_T) / R_SP))


def rigid_offset():
    """Degrees from the bumper-contact stop to the rigid stop (bumper crushed to zero): d_end - d_pin = 4.34 deg."""
    return d_end() - math.degrees(math.asin((PIN_D / 2) / R_SP))


def safe_dorsi(n):
    """Largest bumper-contact stop whose RIGID stop is still clear of the keep-out (never below the drawn 20 deg), rounded down to 0.1 deg."""
    return max(DORSI, math.floor((DORSI_CLEAR[n] - rigid_offset()) * 10) / 10.0)


def bold_dorsi(n):
    """Contact stop with only MARGIN_DEG under the last clear angle (the rigid stop would then reach the keep-out)."""
    return DORSI_CLEAR[n] - MARGIN_DEG


def pocket_wall(theta):
    """P plate wall left past the pocket end at stop angle theta: the plate top is clipped at SV_HALF above the pitch axis."""
    return SV_HALF - R_OUT * math.sin(math.radians(theta + d_end()))


def crossbar_rise(theta):
    """Rise of the fork crossbar needed to keep the drawn 1.0 mm clearance over P's front-top corner (0 up to about 20.5 deg)."""
    pc = lambda t: SV_LONG * math.sin(math.radians(t)) + SV_HALF * math.cos(math.radians(t))
    return max(pc(theta), 24.25) - max(pc(DORSI), 24.25)


def dorsi_costs(n):
    th = safe_dorsi(n)
    extra = th - DORSI
    ra = math.radians(1.0)
    return dict(size=n, clear=DORSI_CLEAR[n], hit=DORSI_HIT[n], safe=th, extra=extra, bold=bold_dorsi(n), rigid_at_safe=th + rigid_offset(),
                pocket_arc_mm=R_SP * math.radians(extra), wall_at_stop=pocket_wall(th), plate_raise=max(0.0, min(WALL_MIN, pocket_wall(DORSI)) - pocket_wall(th)),
                wall_at_20=pocket_wall(DORSI), crossbar_rise=crossbar_rise(th), bold_extra=bold_dorsi(n) - DORSI, bold_plate_raise=max(0.0, min(WALL_MIN, pocket_wall(DORSI)) - pocket_wall(bold_dorsi(n))), bold_crossbar_rise=crossbar_rise(bold_dorsi(n)),
                line_mm=R_A * math.radians(extra), sheath_mm=SHEATH_R_OFF * math.radians(extra),
                force_add=KS * R_A * ra * extra, force_hi=F_STOP_HI + KS * R_A * ra * extra, rate_n_per_deg=KS * R_A * ra,
                moment_mnm_per_deg=KS * R_A * ra * R_A)


# --- 2. the 2.5:1 stage keep-out ---------------------------------------------------------------------------------------------
STAGE_BOX = (73.0, 55.0, 66.6)      # docs/ANKLE_STAGE.md section 4, per servo
STAGE_G = 187.0                     # g per stage, ESTIMATE (lightened custom gear); stock KHK gears add 150 g per stage
STOCK_GEAR_EXTRA_G = 150.0
# CAD measured (cad/ankle_joint.scad, stage_p_flip = stage_r_flip = false, the least-overlap combination; openscad -D part=stage_env etc.)
# per size: envelope bounding box ((x0, y0, z0), (x1, y1, z1)), cm3 of envelope below the sole plane, in the forefoot block + toe sweep,
# P box with R box (roll 0 / -35 / +15), P box with the heel base, R box with the cradle
STAGE_CAD = {
    "HD-M": dict(bbox=((-30.3, -47.0, -2.1), (77.8, 52.0, 98.2)), ground=10.3, foot=41.5, pr=(12.4, 15.1, 12.4), heel=0.0, cradle=16.6),
    "L":    dict(bbox=((-29.2, -47.0, -1.4), (84.8, 52.0, 96.2)), ground=7.0, foot=51.3, pr=(12.8, 15.0, 12.6), heel=0.1, cradle=13.6),
    "HD":   dict(bbox=((-29.2, -47.0, -1.4), (80.9, 52.0, 99.4)), ground=7.0, foot=45.7, pr=(10.9, 13.6, 11.0), heel=0.0, cradle=17.2),
}


def stage_effect(n, stock_gears=False):
    L, c = layout(n), com(n, True)
    g = STAGE_G + (STOCK_GEAR_EXTRA_G if stock_gears else 0.0)
    knee = L["knee_h"]
    i0 = c["mass"] * 1e-3 * ((knee - c["z"]) / 1000.0) ** 2           # kg m^2 about the knee axis, drawn ankle as a point mass
    di = 1e-3 * g * (((knee - L["h_p"]) / 1000.0) ** 2 + ((knee - L["h_r"]) / 1000.0) ** 2)
    box = STAGE_CAD[n]["bbox"]
    return dict(size=n, g_ankle=2 * g, g_robot=4 * g, ankle_g=c["mass"], mass_ratio=(c["mass"] + 2 * g) / c["mass"], i0=i0, di=di,
                inertia_ratio=(i0 + di) / i0, width=box[1][1] - box[0][1], foot_w=L["foot_w_new"], ground_dip=-box[0][2],
                crossbar_lift=box[1][2] - L["z_fk"])


def main():
    print("dorsiflexion beyond the 20 deg stop (stop NOT changed)")
    print("size  clear  hit  safe(rigid clear)  extra  arc_mm  wall@20  wall@safe  plate_raise  crossbar_rise  line_mm  sheath_mm  +N   F_hi")
    for n in ORDER:
        d = dorsi_costs(n)
        print(f"{n:5s} {d['clear']:5.1f} {d['hit']:5.1f} {d['safe']:5.1f} {d['extra']:5.1f} {d['pocket_arc_mm']:6.2f} {d['wall_at_20']:7.2f} "
              f"{d['wall_at_stop']:9.2f} {d['plate_raise']:11.2f} {d['crossbar_rise']:13.2f} {d['line_mm']:7.2f} {d['sheath_mm']:9.2f} "
              f"{d['force_add']:4.1f} {d['force_hi']:5.1f}")
    print("stage keep-out (default off; HD-M, L, HD)")
    for n in ("HD-M", "L", "HD"):
        e, k = stage_effect(n), stage_effect(n, True)
        print(f"{n:5s} +{e['g_ankle']:.0f} g/ankle (+{e['g_robot']:.0f} g/robot; stock gears +{k['g_ankle']:.0f}/{k['g_robot']:.0f}) mass x{e['mass_ratio']:.2f}, "
              f"swing inertia about the knee x{e['inertia_ratio']:.2f} (stock gears x{k['inertia_ratio']:.2f}), width {e['width']:.1f} vs foot {e['foot_w']:.1f}, "
              f"ground dip {e['ground_dip']:.1f} mm, fork crossbar must rise {e['crossbar_lift']:.1f} mm")


if __name__ == "__main__":
    main()
