"""Unit-1 ankle joint numbers (docs/ANKLE_JOINT.md, cad/ankle_joint.scad).

Repeats the layout formulas of cad/ankle_joint.scad (test/test_ankle_joint.py checks the constants match), carries the
part volumes and centroids rendered from that file with OpenSCAD 2021.01 (--hardwarnings, $fn 40), and derives the
per-size heights, stop angles, mass, budget delta and centre of mass. Masses are ESTIMATES (printed volume x 1.20 g/cm3
Tough 2000, steel parts from their volume); nothing was weighed. Usage: python3 bom/ankle_joint.py
"""
import math

VARIANTS = {   # name: s, wall_k, H mm  (HD-S, HD-M: PROPOSALS)
    "S": (1.00, 1.0, 449), "M": (1.15, 1.0, 516), "L": (1.30, 1.0, 584), "HD": (1.30, 1.5, 584),
    "HD-S": (1.075, 1.5, 483), "HD-M": (1.225, 1.5, 550),
}
ORDER = ["S", "HD-S", "M", "HD-M", "L", "HD"]
PROPOSALS = ("HD-S", "HD-M")

# --- constants repeated from cad/ankle_joint.scad ---
DORSI, PLANTAR, INV, EV = 30.0, 50.0, 35.0, 15.0   # dorsiflexion stop 30 deg: Craig 2026-12-10 6:31 AM PT (ankle pick A3; was 20)
SV_L, SV_W, SV_CASE, SHAFT_FROM_END, HORN_TOP = 45.22, 24.72, 31.6, 9.0, 6.0
SV_LONG, SV_HALF = SV_L - SHAFT_FROM_END, SV_W / 2
BRG_W, STUB_D, STUB_SOCK, PIN_D, BUMP_T, CLR = 5, 8, 6, 4, 1.5, 0.5
LAP_T, T_MP, R_SP = 2.0, 8.0, 20.0
EAR_Y, EAR_Z = -SHAFT_FROM_END, 17.0
FOOT_MARGIN = 1.0         # lateral foot edge past R's lateral end (= the crossbar's lateral end), mm
SERVO_G = 74.5            # STS3250 (BABSCO / Feetech datasheet)
RESIN = 1.20              # g/cm3, Formlabs Tough 2000 (sim/budget.py)
STEEL = 7.85              # g/cm3
BRG_G = 3.5               # 688ZZ, ESTIMATE from the steel volume (vendor mass not sourced)
FASTENER_G = 4.0          # 8 x M2 + 4 x M3 + horn screws per ankle, ESTIMATE

# rendered from cad/ankle_joint.scad: part -> (cm3, centroid x, y, z mm) at the neutral pose. The heel base here is the one BEFORE the
# lateral wing (4e90a06): sim/sim_mass.py reads these figures through mass() / com() and its tests pin them, so they stay until that job
# opts in; RENDERED_WING below is the heel base as now drawn (Craig 2026-12-10 12:48 AM PT, foot widened over R's overhang).
RENDERED = {
    "S":    {"fork": (20.01, 11.7, 1.1, 84.4), "cradle": (32.57, 21.8, -1.3, 50.6), "heel_base": (22.13, 9.5, 5.1, 12.6)},
    "M":    {"fork": (25.26, 13.8, 1.3, 87.3), "cradle": (37.04, 27.5, -0.6, 51.9), "heel_base": (28.26, 14.0, 3.8, 12.0)},
    "L":    {"fork": (31.20, 15.9, 1.4, 90.1), "cradle": (41.90, 33.3, -0.2, 53.3), "heel_base": (36.68, 17.6, 2.8, 11.6)},
    "HD":   {"fork": (50.69, 16.0, 1.4, 95.0), "cradle": (62.61, 30.6, 1.8, 53.5), "heel_base": (36.19, 16.3, 2.9, 11.6)},
    "HD-S": {"fork": (36.27, 12.8, 1.2, 89.9), "cradle": (50.99, 22.1, 1.1, 51.1), "heel_base": (24.89, 10.4, 4.5, 12.3)},
    "HD-M": {"fork": (45.57, 15.0, 1.3, 93.3), "cradle": (58.64, 27.7, 1.6, 52.7), "heel_base": (31.79, 14.5, 3.3, 11.8)},
}
RENDERED_WING = {   # heel base with the lateral wing (cad/ankle_joint.scad now): (cm3, centroid x, y, z mm)
    "S": (27.95, 12.0, 10.4, 11.1),
    "M": (33.71, 15.8, 8.4, 11.1),
    "L": (41.04, 18.7, 6.2, 11.1),
    "HD": (40.23, 17.3, 6.0, 11.1),
    "HD-S": (30.25, 12.4, 9.3, 11.1),
    "HD-M": (36.45, 15.8, 7.2, 11.1),
}
UNDRAWN_G = (123.0, 318.0)   # sim/variants.py undrawn structure (x s^3 x wall_k); 40 % to the feet (build_model.py)


def layout(n):
    s, wk, H = VARIANTS[n]
    ff_h, ff_w = 9.0 * s, 48.0 * s
    foot_l = 0.152 * H
    rear = foot_l - 14.0 * s
    x_ff, x_slot = rear - 30.0 * s, rear - 5.0 * s
    t_a, t_cb, t_fk = max(6.0, 6.0 * s * wk), 5.0 * s * wk, 6.0 * s * wk
    h_r = ff_h + LAP_T + SV_HALF
    X_F = x_slot - CLR
    x_Rb = X_F - t_a - HORN_TOP - SV_CASE
    x_ra0 = x_Rb - T_MP - CLR - t_a
    mp_top = SV_HALF + 1.0
    ev_face = SV_LONG * math.sin(math.radians(EV)) + mp_top * math.cos(math.radians(EV))
    z_cb = h_r + ev_face + BUMP_T
    h_p = z_cb + t_cb + SV_HALF
    r_pl = R_SP + PIN_D / 2 + CLR + 1.75
    p_corner = SV_LONG * math.sin(math.radians(DORSI)) + SV_HALF * math.cos(math.radians(DORSI))
    z_fk = h_p + max(p_corner, r_pl) + 1.0
    y_pi = -(SV_CASE + HORN_TOP - T_MP - CLR) / 2
    width = (y_pi + SV_CASE + HORN_TOP + t_a) - (y_pi - T_MP - CLR - t_a)
    knee_h = 0.530 * H - 110.0 * s       # knee axis above ground, straight leg (sim geometry)
    foot_lat = SV_LONG + FOOT_MARGIN
    return dict(s=s, wall_k=wk, H=H, foot_l=foot_l, ff_w=ff_w, foot_lat=foot_lat, foot_w_new=foot_lat + ff_w / 2,
                wing_w=foot_lat - ff_w / 2, covered_margin=foot_lat - SV_LONG, x_ff=x_ff, x_slot=x_slot, h_r=h_r, h_p=h_p, z_cb=z_cb,
                z_fk=z_fk, z_if=z_fk + t_fk, x_p=0.20 * foot_l, x_ra0=x_ra0, X_F=X_F, heel_overhang=max(0.0, -x_ra0),
                width=width, t_a=t_a, t_cb=t_cb, t_fk=t_fk, ankle_h_sim=0.530 * H - 220.0 * s, knee_h=knee_h,
                shank_left=knee_h - (z_fk + t_fk), r_lateral=SV_LONG - ff_w / 2, ev_face=ev_face, mp_top=mp_top, fork_half=width / 2,
                fork_med_over=max(0.0, width / 2 - ff_w / 2))


def stops(n):
    """Bumper-contact angles (the travel limits) and the rigid stop angle reached if the 1.5 mm bumper crushed to zero."""
    L = layout(n)
    d_pin = math.degrees(math.asin((PIN_D / 2) / R_SP))
    d_end = math.degrees(math.asin((PIN_D / 2 + BUMP_T) / R_SP))
    ear_r = math.hypot(EAR_Y, EAR_Z)
    # eversion: plate corner rises to the crossbar (ev_face + BUMP_T); solve r sin(a0 + th) = ev_face + BUMP_T
    r_c, a0 = math.hypot(SV_LONG, L["mp_top"]), math.atan2(L["mp_top"], SV_LONG)
    ev_rigid = math.degrees(math.asin((L["ev_face"] + BUMP_T) / r_c) - a0)
    return dict(dorsi=DORSI, plantar=PLANTAR, inv=INV, ev=EV,
                dorsi_rigid=DORSI + d_end - d_pin, plantar_rigid=PLANTAR + d_end - d_pin,
                inv_rigid=INV + math.degrees(BUMP_T / ear_r), ev_rigid=ev_rigid,
                soft=dict(dorsi=DORSI - 2, plantar=PLANTAR - 2, inv=INV - 2, ev=EV - 2))


def hardware_g(n):
    t_a = layout(n)["t_a"]
    stub = STEEL * math.pi * (STUB_D / 2) ** 2 * (STUB_SOCK + CLR + t_a) / 1000
    pin = STEEL * math.pi * (PIN_D / 2) ** 2 * 9.0 / 1000
    return 2 * BRG_G + 2 * stub + pin + FASTENER_G


def _rendered(n, wing):
    R = dict(RENDERED[n])
    if wing:
        R["heel_base"] = RENDERED_WING[n]
    return R


def mass(n, wing=False):
    """Per ankle (one leg), grams. Servos are already in the budget; the delta compares new structure + hardware with
    the 40 % feet share of the undrawn-structure guess (split over two feet)."""
    s, wk, _ = VARIANTS[n]
    printed = {k: v[0] * RESIN for k, v in _rendered(n, wing).items()}
    new = sum(printed.values()) + hardware_g(n)
    budget = tuple(0.4 * g * s ** 3 * wk / 2 for g in UNDRAWN_G)
    return dict(printed=printed, printed_total=sum(printed.values()), hardware=hardware_g(n), new=new, budget=budget,
                delta=(new - budget[1], new - budget[0]), robot_delta=(2 * (new - budget[1]), 2 * (new - budget[0])))


def com(n, wing=False):
    """Centre of mass of the drawn ankle (structure + 2 servos + hardware) against the sim's lumping."""
    L, R, m = layout(n), _rendered(n, wing), mass(n, wing)
    items = [(v[0] * RESIN, v[3]) for v in R.values()]
    items += [(SERVO_G, L["h_p"]), (SERVO_G, L["h_r"]), (hardware_g(n), 0.5 * (L["h_p"] + L["h_r"]))]
    tot = sum(g for g, _ in items)
    z = sum(g * zz for g, zz in items) / tot
    lump = 0.5 * (m["budget"][0] + m["budget"][1])
    sim_items = [(2 * SERVO_G, L["ankle_h_sim"]), (lump, L["ankle_h_sim"] / 2)]
    sim_tot = sum(g for g, _ in sim_items)
    z_sim = sum(g * zz for g, zz in sim_items) / sim_tot
    above = sum(v[0] * RESIN for k, v in R.items() if k != "heel_base") + SERVO_G   # fork + cradle + P: rides on the pitch joint
    return dict(mass=tot, z=z, sim_mass=sim_tot, z_sim=z_sim, dz=z - z_sim, above_roll_g=above)


# stance targets of firmware/include/config.h (hip to ankle point, mm): x = -15 mm x s, y at the old 110 x s links, and the knee flexion
STANCE = {"S": (-214.3, 25.0), "M": (-248.6, 20.0), "L": (-282.7, 15.5), "HD": (-283.0, 14.5), "HD-S": (-232.3, 20.0), "HD-M": (-266.2, 16.0)}


def foot_widening(n):
    """The lateral wing added to the heel base (Craig 2026-12-10 12:48 AM PT): widths and the printed-mass change per ankle (ESTIMATE)."""
    L = layout(n)
    dv = RENDERED_WING[n][0] - RENDERED[n]["heel_base"][0]
    return dict(w_old=L["ff_w"], w_new=L["foot_w_new"], lat=L["foot_lat"], med=L["ff_w"] / 2, wing=L["wing_w"], margin=L["covered_margin"],
                dvol=dv, dmass=dv * RESIN, dmass_robot=2 * dv * RESIN)


def sim_axes(n):
    """Numbers the sim and firmware need for the offset pitch and roll axes (docs/ANKLE_JOINT.md section 9), mm, g and deg.
    The pitch axis (shank side) is d above the roll axis; the knee height and H are unchanged, so the knee-to-pitch link shortens."""
    L, R, W = layout(n), _rendered(n, True), foot_widening(n)
    s = L["s"]
    L1, L2_old = 110.0 * s, 110.0 * s
    L2 = L["knee_h"] - L["h_p"]
    d = L["h_p"] - L["h_r"]
    y_old, flex_old = STANCE[n]
    x_st = -15.0 * s
    hip_h_stance = -y_old + L["ankle_h_sim"]                  # hip height of the old stance
    # Craig-approved stances are defined by the knee flexion (config.h), so keep it: the reach with the new links and the same flexion
    r_new = math.sqrt(L1 ** 2 + L2 ** 2 + 2 * L1 * L2 * math.cos(math.radians(flex_old)))
    y_new = -math.sqrt(r_new ** 2 - x_st ** 2)
    hip_h_new = -y_new + L["h_p"]
    rear = L["foot_l"] - 14.0 * s
    c = 0.5 * (SV_LONG - SHAFT_FROM_END)                       # servo body centre from its shaft along the long side (ESTIMATE of the servo CoM)
    y_pi = -(SV_CASE + HORN_TOP - T_MP - CLR) / 2
    # bodies: shank gets the fork; ankle (pitch-to-roll) body the cradle, P servo and hardware; foot the heel base and R servo
    fork_g, cradle_g, heel_g = (R[k][0] * RESIN for k in ("fork", "cradle", "heel_base"))
    hw = hardware_g(n)
    ank_g = cradle_g + SERVO_G + hw
    ank_z = (cradle_g * R["cradle"][3] + SERVO_G * L["h_p"] + hw * 0.5 * (L["h_p"] + L["h_r"])) / ank_g
    foot_g = heel_g + SERVO_G
    foot_z = (heel_g * R["heel_base"][3] + SERVO_G * L["h_r"]) / foot_g
    return dict(L1=L1, L2_old=L2_old, L2=L2, d=d, h_p=L["h_p"], h_r=L["h_r"], x_p=L["x_p"], ankle_h_sim=L["ankle_h_sim"],
                knee_h=L["knee_h"], shank_left=L["shank_left"],
                stance_x=x_st, stance_y_old=y_old, stance_flex_old=flex_old, stance_y_new=y_new, hip_h_new=hip_h_new,
                hip_h_stance=hip_h_stance, rear=rear, foot_len=L["foot_l"], box_half=(rear / 2, W["w_new"] / 2, L["h_r"] / 2),
                box_pos=(rear / 2 - L["x_p"], (W["lat"] - W["med"]) / 2, -L["h_r"] / 2),
                p_shift_inv=d * math.sin(math.radians(INV)), p_drop_inv=d * (1 - math.cos(math.radians(INV))),
                p_shift_ev=d * math.sin(math.radians(EV)), p_drop_ev=d * (1 - math.cos(math.radians(EV))),
                shank_g=fork_g, shank_z=R["fork"][3] - L["h_p"], ankle_g=ank_g, ankle_z=ank_z - L["h_p"],
                foot_g=foot_g, foot_z=foot_z - L["h_r"], servo_dx=c, p_servo_y=y_pi + SV_CASE / 2)


def main():
    print("(drawn ankle with the foot wing; mass(n) / com(n) without the wing=True argument are the figures sim/sim_mass.py reads)")
    print("size  h_r   h_p   iface  shank_left  width  overhang  printed_g  hw_g  new_g  budget_g      delta_g/ankle   CoM_z  sim_z")
    for n in ORDER:
        L, m, c = layout(n), mass(n, True), com(n, True)
        tag = " (PROPOSAL)" if n in PROPOSALS else ""
        print(f"{n:5s} {L['h_r']:.2f} {L['h_p']:.2f} {L['z_if']:.2f} {L['shank_left']:.2f} {L['width']:.2f} {L['heel_overhang']:.2f} "
              f"{m['printed_total']:.1f} {m['hardware']:.1f} {m['new']:.1f} {m['budget'][0]:.1f}-{m['budget'][1]:.1f} "
              f"{m['delta'][0]:+.1f}..{m['delta'][1]:+.1f} {c['z']:.1f} {c['z_sim']:.1f}{tag}")
    for n in ORDER:
        W = foot_widening(n)
        print(f"foot {n:5s} width {W['w_old']:.2f} -> {W['w_new']:.2f} mm (lateral edge {W['lat']:.2f}, medial {W['med']:.2f}), wing {W['wing']:.2f}, "
              f"+{W['dvol']:.2f} cm3 = +{W['dmass']:.1f} g per ankle, +{W['dmass_robot']:.1f} g per robot")
    st = stops("S")
    print("stops (all sizes): contact dorsi %.1f / plantar %.1f / inv %.1f / ev %.1f deg; rigid %.2f / %.2f / %.2f / %.2f deg"
          % (st["dorsi"], st["plantar"], st["inv"], st["ev"], st["dorsi_rigid"], st["plantar_rigid"], st["inv_rigid"], st["ev_rigid"]))


if __name__ == "__main__":
    main()
