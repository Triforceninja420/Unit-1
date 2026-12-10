#!/usr/bin/env python3
"""Parallel-linkage ankle study (docs/mechanical/ANKLE_LINKAGE_STUDY.md): kinematics, torque, speed, backlash, mass, inertia, part count.

CONCEPT only. The drawn design of record is the direct-drive ankle (cad/ankle_joint.scad, bom/ankle_joint.py).
Concept: a universal joint (two intersecting axes, pitch over roll, same order as the drawn ankle) at height h_u above the
ground, and two STS3250 in the shank, shafts along X side by side. Each servo turns a crank; a rod runs from the crank pin to
an attach point on the foot, forward of the joint. Equal crank motion = pitch, opposite crank motion = roll.
Everything marked ESTIMATE is a formula-level figure, not a CAD or vendor number. No parts are sourced, no prices.
Run: python3 bom/ankle_linkage_study.py
"""
import math
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
A = runpy.run_path(os.path.join(HERE, "ankle_joint.py"), run_name="ankle_joint_for_study")
ORDER, VARIANTS = A["ORDER"], A["VARIANTS"]

T_STALL, T_RATED, SPEED = 4.903, 1.57, 450.0    # N m, N m, deg/s: stock STS3250 (docs/mechanical/ANKLE_STAGE.md)
SERVO_BACKLASH = 0.5                             # deg, datasheet limit (Feetech spec), inside the servo's position loop
GRID_PITCH = list(range(-20, 51, 5))             # deg, dorsiflexion -20 .. plantarflexion +50 (the drawn stops)
GRID_ROLL = list(range(-35, 16, 5))              # deg, inversion -35 .. eversion +15
MU_MIN, MU_MAX = 20.0, 160.0                     # deg, rod-to-crank transmission angle window (design rule, ESTIMATE)
ALPHA_MAX = 80.0                                 # deg, crank swing limit from neutral (design rule, ESTIMATE)

# concept geometry (mm); the lengths scale with s, the servo packaging does not
H_U_ABOVE_DECK = 10.5        # universal-joint centre above the deck top: 688ZZ boss 9.5 + 1.0 (ESTIMATE)
ATT_BELOW_U = 9.5            # rod attach point below the joint centre = 1.0 mm above the deck
A_K, B_K, RC_K = 15.0, 15.0, 18.0   # attach point forward of U, attach half-spread, crank radius, all x s (Jade's call, section 3)
Y_S, Z_S = 13.4, 30.0        # servo shaft offset from the centre plane (half of 24.72 + 0.7 + 0.34 gap), shaft height above U
CAGE_WALL = 3.0              # mm, printed cage wall at wall_k 1.0 (ESTIMATE)
PLAY_PIN = 0.05              # mm, ball-joint end play (ESTIMATE, generic rod end, not sourced)
PLAY_BRG, PLAY_SPAN = 0.02, 20.0   # mm, 688ZZ and stub play over the span between the two bearings of one axis (ESTIMATE)


def _rot_y(t):
    c, s = math.cos(t), math.sin(t)
    return ((c, 0, s), (0, 1, 0), (-s, 0, c))


def _rot_x(t):
    c, s = math.cos(t), math.sin(t)
    return ((1, 0, 0), (0, c, -s), (0, s, c))


def _mm(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def _mv(m, v):
    return tuple(sum(m[i][k] * v[k] for k in range(3)) for i in range(3))


def params(n):
    s, wk, H = VARIANTS[n]
    L = A["layout"](n)
    z_deck = 9 * s + 2
    return dict(n=n, s=s, wk=wk, H=H, L=L, h_u=z_deck + H_U_ABOVE_DECK, z_deck=z_deck, c=ATT_BELOW_U, a=A_K * s, b=B_K * s,
                rc=RC_K * s, ys=Y_S, zs=Z_S)


def rod_length(P):
    """Neutral: crank horizontal, pointing outward (away from the centre plane), pin to attach point."""
    B = (P["a"], P["ys"] + P["rc"], P["zs"])
    A0 = (P["a"], P["b"], -P["c"])
    return math.dist(A0, B)


def crank_angles(P, th, ph, Lr):
    """Crank angle (rad, 0 = horizontal outward) for each servo, branch nearest neutral, or None if the pose is not reachable."""
    R = _mm(_rot_y(th), _rot_x(ph))
    out = []
    for sg in (1, -1):
        Ap = _mv(R, (P["a"], sg * P["b"], -P["c"]))
        D = (Ap[1] - sg * P["ys"], Ap[2] - P["zs"])           # in the crank plane (Y, Z), plus the X offset
        dx = Ap[0] - P["a"]
        # |A - S - rc (0, sg cos al, sin al)|^2 = Lr^2
        K = (dx * dx + D[0] ** 2 + D[1] ** 2 + P["rc"] ** 2 - Lr ** 2) / (2 * P["rc"])
        r = math.hypot(D[0], D[1])
        if abs(K) > r:
            return None
        psi = math.atan2(D[1], sg * D[0])
        d = math.acos(K / r)
        c = [((x + math.pi) % (2 * math.pi)) - math.pi for x in (psi + d, psi - d)]
        out.append(min(c, key=abs))
    return out


def transmission(P, th, ph, al, Lr):
    R = _mm(_rot_y(th), _rot_x(ph))
    mus = []
    for sg, a_ in zip((1, -1), al):
        Ap = _mv(R, (P["a"], sg * P["b"], -P["c"]))
        cr = (0.0, sg * math.cos(a_) * P["rc"], math.sin(a_) * P["rc"])
        B = (P["a"], sg * P["ys"] + cr[1], P["zs"] + cr[2])
        rod = tuple(Ap[i] - B[i] for i in range(3))
        cos_m = sum(cr[i] * rod[i] for i in range(3)) / (P["rc"] * Lr)
        mus.append(math.degrees(math.acos(max(-1.0, min(1.0, cos_m)))))
    return min(mus), max(mus)


def jacobian(P, th, ph, Lr):
    e = 1e-5
    cols = []
    for dt, dp in ((e, 0.0), (0.0, e)):
        a1 = crank_angles(P, th + dt, ph + dp, Lr)
        a0 = crank_angles(P, th - dt, ph - dp, Lr)
        if a1 is None or a0 is None:
            return None
        cols.append([(a1[i] - a0[i]) / (2 * e) for i in range(2)])
    return ((cols[0][0], cols[1][0]), (cols[0][1], cols[1][1]))   # J[i][j] = d alpha_i / d q_j (q = pitch, roll)


def _inv2(M):
    d = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    return ((M[1][1] / d, -M[0][1] / d), (-M[1][0] / d, M[0][0] / d))


def capability(J):
    """Joint torque per axis that saturates the first servo, as a multiple of one servo torque, plus the joint speed."""
    Ji = _inv2(J)                    # d q / d alpha
    # servo torque t = J^-T tau  ->  t_i = sum_j Ji[j][i] tau_j  (J^-T = (J^-1)^T)
    t_per_pitch = max(abs(Ji[0][0]), abs(Ji[0][1]))      # servo torque per N m of pure pitch
    t_per_roll = max(abs(Ji[1][0]), abs(Ji[1][1]))
    both = max(abs(Ji[0][i] + Ji[1][i]) for i in range(2))   # equal pitch and roll torque together
    wp = max(abs(J[0][0]), abs(J[1][0]))                   # servo deg per joint deg, pitch
    wr = max(abs(J[0][1]), abs(J[1][1]))
    back_p = SERVO_BACKLASH * sum(abs(Ji[0][i]) for i in range(2))   # joint backlash from both servos, deg (worst case sum)
    back_r = SERVO_BACKLASH * sum(abs(Ji[1][i]) for i in range(2))
    return dict(k_pitch=1 / t_per_pitch, k_roll=1 / t_per_roll, k_both=1 / both, v_pitch=SPEED / wp, v_roll=SPEED / wr,
                back_p=back_p, back_r=back_r)


def analyse(n):
    P = params(n)
    Lr = rod_length(P)
    covered, missing = [], []
    amax = 0.0
    mu_lo, mu_hi = 180.0, 0.0
    kp_min = kr_min = kb_min = 1e9
    vp_min = vr_min = 1e9
    for th in GRID_PITCH:
        for ph in GRID_ROLL:
            t, p = math.radians(th), math.radians(ph)
            al = crank_angles(P, t, p, Lr)
            if al is None:
                missing.append((th, ph, "no solution"))
                continue
            sw = max(abs(math.degrees(x)) for x in al)
            mn, mx = transmission(P, t, p, al, Lr)
            if sw > ALPHA_MAX or mn < MU_MIN or mx > MU_MAX:
                missing.append((th, ph, "crank swing %.0f deg, transmission %.0f..%.0f deg" % (sw, mn, mx)))
                continue
            J = jacobian(P, t, p, Lr)
            c = capability(J)
            covered.append((th, ph))
            amax = max(amax, sw)
            mu_lo, mu_hi = min(mu_lo, mn), max(mu_hi, mx)
            kp_min, kr_min, kb_min = min(kp_min, c["k_pitch"]), min(kr_min, c["k_roll"]), min(kb_min, c["k_both"])
            vp_min, vr_min = min(vp_min, c["v_pitch"]), min(vr_min, c["v_roll"])
    c0 = capability(jacobian(P, 0.0, 0.0, Lr))
    # direct drive (the drawn ankle): 1:1 on each axis, one servo per axis
    return dict(P=P, Lr=Lr, covered=len(covered), total=len(GRID_PITCH) * len(GRID_ROLL), missing=missing, swing_max=amax,
                mu=(mu_lo, mu_hi), neutral=c0, k_min=(kp_min, kr_min, kb_min), v_min=(vp_min, vr_min),
                back_ball_p=math.degrees(2 * PLAY_PIN / P["a"]), back_ball_r=math.degrees(2 * PLAY_PIN / P["b"]),
                back_brg=math.degrees(PLAY_BRG / PLAY_SPAN))


# ---- part count, mass and swing inertia: formula-level ESTIMATES --------------------------------

PARTS_DIRECT = [("fork", 1, "printed"), ("cradle", 1, "printed"), ("heel base", 1, "printed"), ("STS3250", 2, "servo"),
                ("688ZZ", 2, "bearing"), ("8 mm stub", 2, "pin"), ("4 mm dowel", 1, "pin"), ("bumper pad", 4, "pad")]
PARTS_LINKAGE = [("foot base", 1, "printed"), ("cross", 1, "printed"), ("shank clevis", 1, "printed"), ("servo cage", 1, "printed"),
                 ("crank", 2, "printed"), ("STS3250", 2, "servo"), ("688ZZ", 4, "bearing"), ("8 mm stub", 4, "pin"),
                 ("rod", 2, "rod"), ("rod end", 4, "ball joint"), ("stop dowel", 2, "pin"), ("bumper pad", 4, "pad")]


def cage_wall(wk):
    """Printed cage wall, mm: 3 mm at wall_k 1.0, scaled like the drawn ankle's walls (the HD sizes print thicker)."""
    return CAGE_WALL * wk


def part_counts():
    return sum(q for _, q, _ in PARTS_DIRECT), sum(q for _, q, _ in PARTS_LINKAGE)


def linkage_mass(n):
    """Per ankle, g, with the lump height above ground (mm) for each lump. ESTIMATE, formula level."""
    P = params(n)
    s, t_a = P["s"], P["L"]["t_a"]
    resin, steel = A["RESIN"], A["STEEL"]
    ff_w, x_ff, x_slot = P["L"]["ff_w"], P["L"]["x_ff"], P["L"]["x_slot"]
    z_deck, h_u = P["z_deck"], P["h_u"]
    v_sole = x_ff * ff_w * z_deck / 1000
    v_deck = (x_slot - 1.0 - x_ff) * ff_w * 2.0 / 1000
    v_ears = 2 * t_a * 19.0 * (h_u + 9.5 - z_deck) / 1000      # joint ears on the foot, 19 mm wide
    v_lugs = 2 * 6.0 * 8.0 * 10.0 / 1000                        # rod lugs
    v_tun = 10 * math.pi * 1.05 ** 2 * x_ff / 1000              # sheath tunnels (as the drawn heel base)
    foot = (v_sole + v_deck + v_ears + v_lugs - v_tun) * resin
    cross = (22.0 ** 3 - 4 * math.pi * 8.0 ** 2 * 4.0) / 1000 * resin     # block with four bearing pockets
    clevis = 2 * t_a * 19.0 * 30.0 / 1000 * resin + 40 * 19.0 * 4.0 / 1000 * resin   # two ears plus a 4 mm bridge
    w = cage_wall(P["wk"])
    sx, sy, sz = 31.6 + 6.0 + w, 2 * 24.72 + 1.4 + 2 * w, 45.22 + 2 * w
    area = 2 * sx * sz + sy * sz + sy * sx
    cage = area * w * 0.6 / 1000 * resin                       # 0.6: cut-outs for cables, plugs, screws
    crank = 2 * (P["rc"] + 10.0) * 10.0 * 4.0 * P["wk"] / 1000 * resin
    brg = 4 * A["BRG_G"]
    stubs = 4 * steel * math.pi * (A["STUB_D"] / 2) ** 2 * (A["STUB_SOCK"] + A["CLR"] + t_a) / 1000
    rods = 2 * 2.7 * math.pi * 2.0 ** 2 * rod_length(P) / 1000     # 4 mm aluminium rod, material TBD
    ends = 4 * 1.5                                                  # generic rod end, 1.5 g each (ESTIMATE, not sourced)
    stops = 2 * steel * math.pi * 2.0 ** 2 * 9.0 / 1000
    fast = A["FASTENER_G"] + 2.0
    # lump heights (mm above ground)
    zs_c = h_u + Z_S + (45.22 / 2 - 9.0)      # servo body centre (shaft 9.0 mm from the end face, 45.22 long)
    lumps = {
        "foot base": (foot, 0.5 * z_deck + 0.3 * (h_u - z_deck)),
        "cross + bearings + stubs": (cross + brg + stubs, h_u),
        "shank clevis": (clevis, h_u + 15.0),
        "servo cage": (cage, zs_c),
        "2 x STS3250": (2 * A["SERVO_G"], zs_c),
        "cranks + rods + ends": (crank + rods + ends, h_u + 0.5 * (Z_S - ATT_BELOW_U) + 3.0),
        "stops + fasteners": (stops + fast, h_u + 10.0),
    }
    return lumps


def direct_lumps(n):
    """Same format for the drawn ankle (with the wing), from bom/ankle_joint.py: three printed parts at their rendered
    centroid heights, two servos at the axes, hardware halfway."""
    L, R = A["layout"](n), A["_rendered"](n, True)
    lumps = {k: (v[0] * A["RESIN"], v[3]) for k, v in R.items()}
    lumps["2 x STS3250"] = (2 * A["SERVO_G"], 0.5 * (L["h_p"] + L["h_r"]))
    lumps["hardware"] = (A["hardware_g"](n), 0.5 * (L["h_p"] + L["h_r"]))
    return lumps


def inertia(lumps, knee_h):
    """Point-mass swing inertia of the ankle lumps about the knee axis, straight leg, kg m^2 (ESTIMATE)."""
    return sum(m / 1000 * ((knee_h - z) / 1000) ** 2 for m, z in lumps.values())


def rod_check(n):
    """Rod axial force at one servo's stall torque in the worst transmission angle, and Euler buckling load of a 4 mm aluminium rod
    (pinned ends, E = 69 GPa; the material is TBD, so this is an ESTIMATE)."""
    an = analyse(n)
    P = an["P"]
    sin_mu = min(math.sin(math.radians(an["mu"][0])), math.sin(math.radians(an["mu"][1])))
    f = T_STALL / (P["rc"] / 1000 * sin_mu)
    i_m4 = math.pi * (2.0e-3) ** 4 / 4
    pcr = math.pi ** 2 * 69e9 * i_m4 / (an["Lr"] / 1000) ** 2
    return f, pcr


def summary(n):
    P = params(n)
    L = P["L"]
    an = analyse(n)
    ll, dl = linkage_mass(n), direct_lumps(n)
    mass_l, mass_d = sum(m for m, _ in ll.values()), sum(m for m, _ in dl.values())
    zl = sum(m * z for m, z in ll.values()) / mass_l
    zd = sum(m * z for m, z in dl.values()) / mass_d
    back_d = SERVO_BACKLASH + an["back_brg"]
    back_lp = an["neutral"]["back_p"] + an["back_ball_p"] + an["back_brg"]
    back_lr = an["neutral"]["back_r"] + an["back_ball_r"] + an["back_brg"]
    sy = 2 * 24.72 + 1.4 + 2 * cage_wall(P["wk"])
    rod_f, rod_pcr = rod_check(n)
    return dict(rod_f=rod_f, rod_pcr=rod_pcr, an=an, P=P, mass_l=mass_l, mass_d=mass_d, z_l=zl, z_d=zd, I_l=inertia(ll, L["knee_h"]), I_d=inertia(dl, L["knee_h"]),
                h_u=P["h_u"], l2_l=L["knee_h"] - P["h_u"], l2_d=L["knee_h"] - L["h_p"], width_l=sy, width_d=L["width"],
                foot_l=L["ff_w"], foot_d=L["foot_w_new"], behind_heel=(31.6 + 6.0 + cage_wall(P["wk"]) - P["a"]) - L["x_p"],
                ball=(an["back_ball_p"], an["back_ball_r"]), back_d=back_d, back_l=(back_lp, back_lr),
                dh_sim=P["h_u"] - L["ankle_h_sim"], ankle_h_sim=L["ankle_h_sim"])


def main():
    pd, pl = part_counts()
    print("part count per ankle: direct %d, linkage %d" % (pd, pl))
    for n in ORDER:
        S = summary(n)
        an, nu = S["an"], S["an"]["neutral"]
        print("\n== %s  rod %.1f mm, crank %.1f mm, a=%.1f b=%.1f, h_u %.2f (drawn pitch axis %.2f, roll axis %.2f)" % (
            n, an["Lr"], S["P"]["rc"], S["P"]["a"], S["P"]["b"], S["h_u"], S["P"]["L"]["h_p"], S["P"]["L"]["h_r"]))
        print("  ROM grid covered %d / %d, max crank swing %.0f deg, transmission %.0f..%.0f deg" % (
            an["covered"], an["total"], an["swing_max"], an["mu"][0], an["mu"][1]))
        for m in an["missing"]:
            print("    missing", m)
        print("  neutral: pitch x%.2f roll x%.2f both x%.2f of one servo; min over ROM %.2f / %.2f / %.2f" % (
            nu["k_pitch"], nu["k_roll"], nu["k_both"], *an["k_min"]))
        print("  stall pitch %.2f roll %.2f N m at neutral; min over ROM %.2f / %.2f; rated pitch %.2f roll %.2f" % (
            nu["k_pitch"] * T_STALL, nu["k_roll"] * T_STALL, an["k_min"][0] * T_STALL, an["k_min"][1] * T_STALL,
            nu["k_pitch"] * T_RATED, nu["k_roll"] * T_RATED))
        print("  speed deg/s at neutral pitch %.0f roll %.0f; min over ROM %.0f / %.0f" % (nu["v_pitch"], nu["v_roll"], *an["v_min"]))
        print("  backlash deg: servo part pitch %.2f roll %.2f; ball joint play %.2f / %.2f; total linkage %.2f / %.2f vs direct %.2f" % (
            nu["back_p"], nu["back_r"], *S["ball"], *S["back_l"], S["back_d"]))
        print("  mass linkage %.1f g, direct (wing) %.1f g; CoM %.1f vs %.1f mm; swing inertia %.3f vs %.3f g m2 x1e-3" % (
            S["mass_l"], S["mass_d"], S["z_l"], S["z_d"], S["I_l"] * 1e3, S["I_d"] * 1e3))
        print("  width cage %.1f vs fork %.1f; foot %.2f vs %.2f; L2 %.2f vs %.2f; cage behind heel %.1f; h_u - sim ankle %.2f" % (
            S["width_l"], S["width_d"], S["foot_l"], S["foot_d"], S["l2_l"], S["l2_d"], S["behind_heel"], S["dh_sim"]))


def pose(n, th, ph):
    P = params(n)
    al = crank_angles(P, math.radians(th), math.radians(ph), rod_length(P))
    return None if al is None else [math.degrees(x) for x in al]


if __name__ == "__main__":
    import sys
    if len(sys.argv) == 5 and sys.argv[1] == "--pose":
        r = pose(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))
        print("not reachable" if r is None else "al1=%.3f al2=%.3f" % tuple(r))
    else:
        main()
