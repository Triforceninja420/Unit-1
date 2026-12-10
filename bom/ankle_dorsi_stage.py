"""Ankle dorsiflexion headroom beyond the 20 deg stop and the 2.5:1 stage keep-out (docs/mechanical/ANKLE_JOINT.md section 13).
Run: python3 bom/ankle_dorsi_stage.py

CAD-measured figures (cad/ankle_joint.scad, OpenSCAD 2021.01, bisection at 0.5 deg) are typed in below with the command that
reproduces them; everything derived from them is computed here. Mass and inertia are ESTIMATES (docs/mechanical/ANKLE_STAGE.md stage mass,
point masses at the servo axes). The stop is NOT changed by anything in this file: dorsi_deg stays 20.
"""
import math
import runpy
import os

_A = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ankle_joint.py"), run_name="ankle_joint_module")
VARIANTS, ORDER, layout, mass, com = _A["VARIANTS"], _A["ORDER"], _A["layout"], _A["mass"], _A["com"]
SV_LONG, SV_HALF, R_SP, PIN_D, BUMP_T = _A["SV_LONG"], _A["SV_HALF"], _A["R_SP"], _A["PIN_D"], _A["BUMP_T"]
# This study was measured against the 20 deg stop and its crossbar height. The drawn stop is now 30 deg (Craig 2026-12-10 6:31 AM PT,
# ankle pick A3; cad/ankle_joint.scad dorsi_deg, docs/mechanical/ANKLE_JOINT.md section 14), so the study keeps its own 20 deg reference.
DORSI = 20.0


def z_fk20(n):
    """Fork crossbar underside at the 20 deg drawing (pitch axis + max(P corner at 20 deg, plate disc 24.25) + 1.0), mm above ground."""
    pc = SV_LONG * math.sin(math.radians(DORSI)) + SV_HALF * math.cos(math.radians(DORSI))
    return layout(n)["h_p"] + max(pc, R_SP + PIN_D / 2 + 0.5 + 1.75) + 1.0

# --- 1. dorsiflexion ---------------------------------------------------------------------------------------------------------
# CAD bisection: fork (pitch = -d, stop pocket extended to d, fork crossbar height left at its 20 deg value, p_corner_deg = 20) against the
# cradle, P servo body + 12 mm plug keep-out, heel base, forefoot block and R servo + plug (0.5 deg steps; the same at roll 0, -35 and +15).
# DRAWN: the fork as first drawn. The first contact at every size was the medial arm hull against P's plug keep-out (plug_zone, an ESTIMATE).
# RELIEVED: the medial arm with P's plug keep-out swept through 45 deg plus 1.0 mm cut away (dorsi_relief_deg, built into cad/ankle_joint.scad);
# the first contact is then the crossbar (at its 20 deg height) against P's servo body and the cradle.
# FOLLOWING: relieved arm and the crossbar raised by the p_corner rule (dorsi_deg = d): no contact up to SCAN_END (the end of the scan).
# Reproduce: openscad -D variant=... -D part=check_pitch -D pitch=-D -D dorsi_deg=D -D p_corner_deg=20 cad/ankle_joint.scad (empty = clear)
DORSI_CLEAR_DRAWN = {"S": 27.5, "HD-S": 25.0, "M": 27.0, "HD-M": 24.5, "L": 26.5, "HD": 24.0}    # deg, last clear angle before the relief
DORSI_CLEAR = {"S": 33.0, "HD-S": 32.0, "M": 31.0, "HD-M": 30.5, "L": 29.5, "HD": 29.5}           # deg, as built (relieved arm, crossbar at its 20 deg height)
DORSI_HIT = {"S": 33.5, "HD-S": 32.5, "M": 31.5, "HD-M": 31.0, "L": 30.0, "HD": 30.0}             # deg, first interference as built
SCAN_END = 69.5           # deg: with the crossbar following the angle nothing touches up to here at any size (scan end, not a limit)
RELIEF_DEG = 45.0         # dorsi_relief_deg in cad/ankle_joint.scad
RELIEF_G = {"S": -0.19, "HD-S": -0.21, "M": -0.19, "HD-M": -0.22, "L": -0.20, "HD": -0.23}   # g per ankle removed by the relief (ESTIMATE, rendered volume x 1.20)
MARGIN_DEG = 1.0          # margin under the last clear angle if the bumper-crushed (rigid) stop may reach the keep-out
WALL_MIN = 1.0            # mm, least stop-pocket end wall kept in the P plate
R_OUT = R_SP + PIN_D / 2 + 0.75          # pocket outer radius, as drawn in cad/ankle_joint.scad (sector(...))
# toe tendon (docs/mechanical/TOE_TENDON_REDESIGN.md): spring 3 N/mm on an idler arm r_a = 12 mm; force at the 20 deg stop 42.98-59.81 N; design >= 72 N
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


def xf_half(n):
    """Fork crossbar half length, as in cad/ankle_joint.scad: max(16, 11 s + 5)."""
    return max(16.0, 11.0 * VARIANTS[n][0] + 5.0)


def crossbar_rise(theta, n):
    """Rise of the fork crossbar over its drawn 20 deg height to keep 1.0 mm over P's top face at theta: the crossbar's front-bottom corner
    (xf, zc) turns to z = zc cos(theta) - xf sin(theta) relative to P, which must stay >= SV_HALF + 1.0 while it is still over P (x < SV_LONG).
    The CAD rule p_corner (cad/ankle_joint.scad, used when dorsi_deg is raised) is a little more generous than this."""
    t = math.radians(theta)
    need = (SV_HALF + 1.0 + xf_half(n) * math.sin(t)) / math.cos(t)
    return max(0.0, need - (z_fk20(n) - layout(n)["h_p"]))


def dorsi_costs(n):
    th = safe_dorsi(n)
    extra = th - DORSI
    ra = math.radians(1.0)
    return dict(size=n, clear=DORSI_CLEAR[n], hit=DORSI_HIT[n], safe=th, extra=extra, bold=bold_dorsi(n), rigid_at_safe=th + rigid_offset(),
                pocket_arc_mm=R_SP * math.radians(extra), wall_at_stop=pocket_wall(th), plate_raise=max(0.0, min(WALL_MIN, pocket_wall(DORSI)) - pocket_wall(th)),
                wall_at_20=pocket_wall(DORSI), crossbar_rise=crossbar_rise(th, n), bold_extra=bold_dorsi(n) - DORSI, bold_plate_raise=max(0.0, min(WALL_MIN, pocket_wall(DORSI)) - pocket_wall(bold_dorsi(n))), bold_crossbar_rise=crossbar_rise(bold_dorsi(n), n),
                line_mm=R_A * math.radians(extra), sheath_mm=SHEATH_R_OFF * math.radians(extra),
                force_add=KS * R_A * ra * extra, force_hi=F_STOP_HI + KS * R_A * ra * extra, rate_n_per_deg=KS * R_A * ra,
                moment_mnm_per_deg=KS * R_A * ra * R_A)


# --- 2. the 2.5:1 stage keep-out ---------------------------------------------------------------------------------------------
STAGE_BOX = (73.0, 55.0, 66.6)      # docs/mechanical/ANKLE_STAGE.md section 4, per servo
STAGE_G = 187.0                     # g per stage, ESTIMATE (lightened custom gear); stock KHK gears add 150 g per stage
STOCK_GEAR_EXTRA_G = 150.0
# CAD measured (cad/ankle_joint.scad, stage_p_flip = stage_r_flip = false, the least-overlap combination; openscad -D part=stage_env etc.)
# at all six sizes (Craig 2:04 AM PT), per size: envelope bounding box ((x0, y0, z0), (x1, y1, z1)), cm3 of envelope below the sole plane, in the forefoot block + toe sweep,
# P box with R box (roll 0 / -35 / +15), P box with the heel base, R box with the cradle
STAGE_CAD = {
    "S":    dict(bbox=((-33.4, -47.0, -4.1), (71.7, 52.0, 92.0)), ground=20.1, foot=28.3, pr=(19.4, 22.4, 19.0), heel=0.1, cradle=12.0),
    "HD-S": dict(bbox=((-32.3, -47.0, -3.5), (71.8, 52.0, 95.7)), ground=16.8, foot=33.5, pr=(15.5, 18.5, 15.4), heel=0.0, cradle=15.4),
    "M":    dict(bbox=((-31.3, -47.0, -2.8), (78.2, 52.0, 94.1)), ground=13.6, foot=41.5, pr=(16.0, 18.5, 15.7), heel=0.1, cradle=12.8),
    "HD-M": dict(bbox=((-30.3, -47.0, -2.1), (77.8, 52.0, 98.2)), ground=10.3, foot=41.5, pr=(12.4, 15.1, 12.4), heel=0.0, cradle=16.6),
    "L":    dict(bbox=((-29.2, -47.0, -1.4), (84.8, 52.0, 96.2)), ground=7.0, foot=51.3, pr=(12.8, 15.0, 12.6), heel=0.1, cradle=13.6),
    "HD":   dict(bbox=((-29.2, -47.0, -1.4), (80.9, 52.0, 99.4)), ground=7.0, foot=45.7, pr=(10.9, 13.6, 11.0), heel=0.0, cradle=17.2),
}


def beyond(theta, n="S"):
    """What a contact stop at theta costs beyond the as-built range, at size n (the toe force uses the worst-case 59.81 N at 20 deg)."""
    return dict(theta=theta, plate_raise=max(0.0, min(WALL_MIN, pocket_wall(DORSI)) - pocket_wall(theta)), crossbar_rise=crossbar_rise(theta, n),
                line_mm=R_A * math.radians(theta - DORSI), force_hi=F_STOP_HI + KS * R_A * math.radians(1.0) * (theta - DORSI),
                rigid=theta + rigid_offset())


def stage_effect(n, stock_gears=False):
    L, c = layout(n), com(n, True)
    g = STAGE_G + (STOCK_GEAR_EXTRA_G if stock_gears else 0.0)
    knee = L["knee_h"]
    i0 = c["mass"] * 1e-3 * ((knee - c["z"]) / 1000.0) ** 2           # kg m^2 about the knee axis, drawn ankle as a point mass
    di = 1e-3 * g * (((knee - L["h_p"]) / 1000.0) ** 2 + ((knee - L["h_r"]) / 1000.0) ** 2)
    box = STAGE_CAD[n]["bbox"]
    return dict(size=n, g_ankle=2 * g, g_robot=4 * g, ankle_g=c["mass"], mass_ratio=(c["mass"] + 2 * g) / c["mass"], i0=i0, di=di,
                inertia_ratio=(i0 + di) / i0, width=box[1][1] - box[0][1], foot_w=L["foot_w_new"], ground_dip=-box[0][2],
                crossbar_lift=box[1][2] - z_fk20(n))


def main():
    print("dorsiflexion beyond the 20 deg stop (stop NOT changed)")
    print("size  clear  hit  safe(rigid clear)  extra  arc_mm  wall@20  wall@safe  plate_raise  crossbar_rise  line_mm  sheath_mm  +N   F_hi")
    for n in ORDER:
        d = dorsi_costs(n)
        print(f"{n:5s} {d['clear']:5.1f} {d['hit']:5.1f} {d['safe']:5.1f} {d['extra']:5.1f} {d['pocket_arc_mm']:6.2f} {d['wall_at_20']:7.2f} "
              f"{d['wall_at_stop']:9.2f} {d['plate_raise']:11.2f} {d['crossbar_rise']:13.2f} {d['line_mm']:7.2f} {d['sheath_mm']:9.2f} "
              f"{d['force_add']:4.1f} {d['force_hi']:5.1f}")
    print("stage keep-out (default off; all six sizes)")
    for n in ORDER:
        e, k = stage_effect(n), stage_effect(n, True)
        print(f"{n:5s} +{e['g_ankle']:.0f} g/ankle (+{e['g_robot']:.0f} g/robot; stock gears +{k['g_ankle']:.0f}/{k['g_robot']:.0f}) mass x{e['mass_ratio']:.2f}, "
              f"swing inertia about the knee x{e['inertia_ratio']:.2f} (stock gears x{k['inertia_ratio']:.2f}), width {e['width']:.1f} vs foot {e['foot_w']:.1f}, "
              f"ground dip {e['ground_dip']:.1f} mm, fork crossbar must rise {e['crossbar_lift']:.1f} mm")


if __name__ == "__main__":
    main()
