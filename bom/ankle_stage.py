"""Ankle 2.5:1 spur stage on the Feetech STS3250 (docs/mechanical/ANKLE_STAGE.md). Run: python3 bom/ankle_stage.py

Every servo and gear figure below is a vendor figure (source in docs/mechanical/ANKLE_STAGE.md); everything marked ESTIMATE is derived here
from those numbers with the formula in the function that computes it. Nothing was measured. Units: N.m, mm, g, kg.m^2.
"""
import math

KGCM = 0.0980665
# --- Feetech STS3250 (ST-3250-C001), 12 V, vendor datasheet A/0 2024-01-16 ---
STALL_NM = 50 * KGCM           # 4.9033
RATED_NM = 16 * KGCM           # 1.5691
NOLOAD_RPM = 75.0
STALL_A = 4.2
SERVO_BACKLASH_DEG = 0.5       # "<= 0.5 deg", at the servo output shaft
SERVO_MASS_G = 74.5
# --- stage (Jade's call; docs/mechanical/ANKLE_STAGE.md section 3) ---
MODULE = 1.0
Z_IN, Z_OUT = 20, 50           # KHK SS1-20 (pinion) and SS1-50 (gear), module 1, 20 deg, face width 10 mm
FACE = 10.0
ETA = 0.95                     # ESTIMATE: spur pair + two ball bearings; bench A1 measures it
BACKLASH_MM = (0.08, 0.18)     # KHK catalogue circumferential backlash, JIS N8, SS1-20 / SS1-50
RHO = 7.85e-6                  # kg/mm^3, steel
E_MPA, NU = 206000.0, 0.30     # handbook steel constants (ESTIMATE basis for the Hertz stress)
KHK_BEND_PINION = 5.75         # N.m, KHK SS1-20 catalogue bending strength
KHK_BEND_GEAR = 19.5           # N.m, KHK SS1-50
KHK_SURF_PINION = 0.33         # N.m, KHK SS1-20 catalogue surface durability


def ratio():
    return Z_OUT / Z_IN


def center_distance():
    return MODULE * (Z_IN + Z_OUT) / 2.0


def joint_torques(eta=ETA):
    n = ratio()
    return dict(stall_ideal=STALL_NM * n, cont_ideal=RATED_NM * n, stall=STALL_NM * n * eta, cont=RATED_NM * n * eta)


def joint_speed_dps():
    return NOLOAD_RPM * 6.0 / ratio()          # deg/s, no load, 12 V


def stiffness_scale(eta=ETA):
    """Servo position-loop stiffness seen at the joint: tau_j = eta N tau_s, theta_s = N theta_j -> eta N^2 times the servo's."""
    return eta * ratio() ** 2


def lost_motion_deg():
    r_out = MODULE * Z_OUT / 2.0
    gear = [math.degrees(j / r_out) for j in BACKLASH_MM]       # circumferential play at the output gear pitch radius
    servo = SERVO_BACKLASH_DEG / ratio()
    return dict(gear_lo=gear[0], gear_hi=gear[1], servo=servo, total_lo=gear[0] + servo, total_hi=gear[1] + servo)


def tangential_force(torque_servo):
    return torque_servo / (MODULE * Z_IN / 2.0 / 1000.0)


def hertz_mpa(ft_n, b=FACE, phi=math.radians(20)):
    """Peak Hertz contact pressure of the pitch-point contact (two steel cylinders), ESTIMATE."""
    rho1 = MODULE * Z_IN / 2.0 * math.sin(phi)
    rho2 = MODULE * Z_OUT / 2.0 * math.sin(phi)
    line = ft_n / (b * math.cos(phi))
    return math.sqrt(line / math.pi * (1 / rho1 + 1 / rho2) / (2 * (1 - NU ** 2) / E_MPA))


def gear_parts():
    """Lightened output gear (ESTIMATE geometry matches cad/ankle_stage.scad): equivalent rim radius 24.5, rim 20..24.5 x 10 face,
    web 3 mm from r 8 to 20 with five 9 mm holes at r 14, hub OD 16 x 10 long with an 8 mm bore."""
    pi = math.pi
    rim = pi * (24.5 ** 2 - 20 ** 2) * FACE
    web = pi * (20 ** 2 - 8 ** 2) * 3 - 5 * pi * 4.5 ** 2 * 3
    hub = pi * (8 ** 2 - 4 ** 2) * 10
    m = [v * RHO for v in (rim, web, hub)]
    j_rim = 0.5 * m[0] * ((24.5e-3) ** 2 + (20e-3) ** 2)
    j_web = 0.5 * m[1] * ((20e-3) ** 2 + (8e-3) ** 2) - 5 * 0.5 * (RHO * pi * 4.5 ** 2 * 3) * (4.5e-3) ** 2 - 5 * (RHO * pi * 4.5 ** 2 * 3) * (14e-3) ** 2
    j_hub = 0.5 * m[2] * ((8e-3) ** 2 + (4e-3) ** 2)
    return dict(mass_kg=sum(m), inertia=j_rim + j_web + j_hub)


def pinion_parts():
    """Pinion: KHK SS1-20 trimmed to a plain 10 mm wide gear with a 6 mm bore (equivalent radius 10.3 mm), ESTIMATE."""
    r = 10.3
    m = math.pi * r ** 2 * FACE * RHO - math.pi * 3 ** 2 * FACE * RHO
    return dict(mass_kg=m, inertia=0.5 * m * ((r * 1e-3) ** 2 + (3e-3) ** 2))


# non-gear parts, ESTIMATE: plates and the two tie posts 49.0 g = the CAD volume of cad/ankle_stage.scad `plates` x 2.70 g/cm3 (6061);
# shaft 8 x 30 mm steel; three 688ZZ at about 5 g each (bearing mass not sourced); fasteners and standoffs a guess
PLATES_G, SHAFT_G, N_BEARINGS, BEARING_G, FASTENERS_G = 49.0, 12.0, 3, 5.0, 8.0


def stage_mass_g():
    return (gear_parts()["mass_kg"] + pinion_parts()["mass_kg"]) * 1000 + PLATES_G + SHAFT_G + N_BEARINGS * BEARING_G + FASTENERS_G


def reflected_inertia():
    """Inertia the stage adds at the joint, plus the factor for the servo's own armature (sim armature is 0 / TBD today)."""
    n = ratio()
    g, p = gear_parts()["inertia"], pinion_parts()["inertia"]
    return dict(gear=g, pinion=p, stage_at_joint=g + n ** 2 * p, servo_factor=n ** 2)


# sourced stock-part prices (docs/mechanical/ANKLE_STAGE.md section 6); the production gear, plates, shaft, horn adapter, fasteners: TBD
PRICE = dict(pinion=19.85, gear=45.87, bearing_each=3.25 / 10)


def sourced_cost_per_stage():
    return PRICE["pinion"] + PRICE["gear"] + N_BEARINGS * PRICE["bearing_each"]


def per_robot(n_stages=4):
    return dict(cost=n_stages * sourced_cost_per_stage(), mass_g=n_stages * stage_mass_g())


def ratio_needed(target_cont_nm=None, target_stall_nm=None, eta=ETA):
    out = {}
    if target_cont_nm is not None:
        out["cont"] = target_cont_nm / (RATED_NM * eta)
    if target_stall_nm is not None:
        out["stall"] = target_stall_nm / (STALL_NM * eta)
    return out


def main():
    jt = joint_torques()
    print("ratio %.2f  center distance %.1f mm  eta %.2f" % (ratio(), center_distance(), ETA))
    print("joint torque stall %.2f (ideal %.2f)  continuous %.2f (ideal %.2f)" % (jt["stall"], jt["stall_ideal"], jt["cont"], jt["cont_ideal"]))
    print("joint speed %.0f deg/s (%.3f rad/s) no-load at 12 V" % (joint_speed_dps(), math.radians(joint_speed_dps())))
    print("stiffness scale eta N^2 = %.2f" % stiffness_scale())
    lm = lost_motion_deg()
    print("lost motion gear %.2f-%.2f deg + servo %.2f deg = %.2f-%.2f deg" % (lm["gear_lo"], lm["gear_hi"], lm["servo"], lm["total_lo"], lm["total_hi"]))
    for lab, t in (("stall", STALL_NM), ("continuous", RATED_NM)):
        ft = tangential_force(t)
        print("%s: pinion tangential force %.0f N, Hertz %.0f MPa" % (lab, ft, hertz_mpa(ft)))
    print("pinion bending rating / servo stall = %.2f ; KHK surface rating / servo continuous = %.2f" % (KHK_BEND_PINION / STALL_NM, KHK_SURF_PINION / RATED_NM))
    g, p = gear_parts(), pinion_parts()
    print("gear %.1f g J %.2e ; pinion %.1f g J %.2e" % (g["mass_kg"] * 1e3, g["inertia"], p["mass_kg"] * 1e3, p["inertia"]))
    ri = reflected_inertia()
    print("stage inertia at joint %.2e kg.m2 + %.2f x servo armature" % (ri["stage_at_joint"], ri["servo_factor"]))
    print("stage mass %.0f g each; per robot %s" % (stage_mass_g(), per_robot()))
    print("sourced cost per stage $%.2f" % sourced_cost_per_stage())
    for name, kw in (("old basic-tier target (3.65 N.m cont, 6.2 stall)", dict(target_cont_nm=3.65, target_stall_nm=6.2)),
                     ("step-2 sim, 1.5 x 1.40 RMS (L/HD high)", dict(target_cont_nm=1.5 * 1.40)),
                     ("1.5 x one-leg static 1.60", dict(target_cont_nm=1.5 * 1.60)),
                     ("1.5 x toe-edge 4.13 stall", dict(target_stall_nm=1.5 * 4.13))):
        print(name, {k: round(v, 2) for k, v in ratio_needed(**kw).items()})


if __name__ == "__main__":
    main()
