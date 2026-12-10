"""Unit-1 kinematic sim (Phase 3): toes, fingers, thumb, knee, elbow, tendon coupling, knee torque.

Planar (flex-plane) model. Geometry constants are parsed from cad/*.scad so the sim cannot
drift from the CAD. All checks are estimates from the CAD geometry and the stated
assumptions; nothing here is a measurement. Run: python sim/run_sim.py
"""
import math
import os
import re

import numpy as np

CAD = os.path.join(os.path.dirname(__file__), "..", "cad")


def scad_params(fname):
    """Top-level `name = number;` and `name = [numbers];` assignments of a SCAD file."""
    out = {}
    for line in open(os.path.join(CAD, fname), encoding="utf-8"):
        code = line.split("//")[0]
        if not re.match(r"^[A-Za-z_]", code):
            continue
        for m in re.finditer(r"([A-Za-z_]\w*)\s*=\s*(-?[\d.]+|\[[\d.,\s-]*\])\s*;", code):
            v = m.group(2)
            out[m.group(1)] = float(v) if not v.startswith("[") else [float(x) for x in v[1:-1].split(",")]
    return out


FJ = scad_params("finger_joint.scad")
TJ = scad_params("toe_joint.scad")
FK = scad_params("femur_knee.scad")

# ----- stated assumptions (not from CAD) -----
ANGLE_BUFFER_DEG = FJ["rom_margin_deg"]   # 5 deg: first contact must be at least this far beyond the ROM limit
CONTACT_TOL_MM = 0.02                      # numeric tolerance on the "just touching" design condition
LINE_DIA = 0.8                             # tendon line, assumed (channel is 1.2 mm for 0.5-0.8 mm line)
LOOP_TOL_MM = 0.5                          # assumed: loop-length error a closed loop on one spool can absorb
SHEATH_ID = 1.0                            # generic PTFE sheath 1 mm ID x 2 mm OD (docs/overview/SCALE.md)
G = 9.80665

# ---------------------------------------------------------------- geometry helpers
def knuckle_e(h, rom):
    """Same rule as finger_joint.scad."""
    return max(h + FJ["part_clearance"], h / math.tan(math.radians((180 - rom - FJ["rom_margin_deg"]) / 2)))


def rot(p, th):
    """Child rotation by theta (deg) in the (y, z) flex plane. +theta = flexion: the tip (y > 0) moves to -z."""
    t = math.radians(th)
    c, s = math.cos(t), math.sin(t)
    p = np.asarray(p, float)
    return np.stack([p[..., 0] * c + p[..., 1] * s, -p[..., 0] * s + p[..., 1] * c], axis=-1)


def rect_boundary(y0, y1, z0, z1, step=0.1):
    """Boundary points (y, z) of a rectangle, sampled every step mm."""
    pts = []
    for y in np.arange(y0, y1 + 1e-9, step):
        pts += [(y, z0), (y, z1)]
    for z in np.arange(z0, z1 + 1e-9, step):
        pts += [(y0, z), (y1, z)]
    return np.array(pts)


def sdf_stadium(p, h):
    """Signed distance to the parent: round end of radius h about the pivot, body behind (y <= 0)."""
    p = np.asarray(p, float)
    y = np.maximum(p[..., 0], 0.0)
    return np.hypot(y, p[..., 1]) - h


def sdf_rect(p, y0, y1, z0, z1):
    """Signed distance to an axis-aligned rectangle."""
    p = np.asarray(p, float)
    cy, cz = (y0 + y1) / 2, (z0 + z1) / 2
    qy = np.abs(p[..., 0] - cy) - (y1 - y0) / 2
    qz = np.abs(p[..., 1] - cz) - (z1 - z0) / 2
    return np.hypot(np.maximum(qy, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qy, qz), 0)


def sweep_gap(child_pts, sdf, th_from, th_to, step=0.25):
    """Min over the child boundary of the parent SDF at each angle. Returns (angles, gaps)."""
    ths = np.arange(th_from, th_to + 1e-9, step)
    return ths, np.array([float(np.min(sdf(rot(child_pts, t)))) for t in ths])


def first_contact(ths, gaps, direction):
    """Smallest |theta| in the given direction (+1 flex, -1 ext) with gap < -CONTACT_TOL_MM; None if none."""
    idx = [i for i, t in enumerate(ths) if t * direction >= 0 and gaps[i] < -CONTACT_TOL_MM]
    if not idx:
        return None
    return min(abs(ths[i]) for i in idx)


# ---------------------------------------------------------------- joint list from the CAD
def finger_joints():
    """The finger and thumb joint list (parent depth, child depth, ROM) from the CAD constants."""
    d, ln = FJ["finger_d"], FJ["finger_len"]
    td = FJ["thumb_d"]
    return [
        # name, parent depth, child depth, ROM flex, ROM ext, own-line column group
        ("Finger MCP", FJ["palm_d"], d[0], FJ["finger_mcp_flex"], FJ["finger_mcp_ext"]),
        ("Finger PIP", d[0], d[1], FJ["finger_pip_flex"], FJ["finger_pip_ext"]),
        ("Finger DIP", d[1], d[2], FJ["finger_dip_flex"], FJ["finger_dip_ext"]),
        ("Thumb CMC", FJ["thumb_base_d"], td[0], FJ["thumb_cmc_flex"], FJ["thumb_cmc_ext"]),
        ("Thumb MCP", td[0], td[1], FJ["thumb_mcp_flex"], FJ["thumb_mcp_ext"]),
        ("Thumb IP", td[1], td[2], FJ["thumb_ip_flex"], FJ["thumb_ip_ext"]),
    ]


def segment_rows():
    """ROM sweep and adjacent-segment collision for every drawn joint. One row per joint."""
    rows = []
    for name, dp, dc, flex, ext in finger_joints():
        hp, hc = dp / 2, dc / 2
        e = knuckle_e(max(hc, hp), max(flex, ext))
        body_len = 40.0
        child = rect_boundary(e, e + body_len, -hc, hc)             # full-width body in the flex plane
        sdf = lambda p, hp=hp: sdf_stadium(p, hp)
        lim = max(flex, ext) + ANGLE_BUFFER_DEG + 20
        ths, gaps = sweep_gap(child, sdf, -lim, lim)
        c_flex = first_contact(ths, gaps, +1)
        c_ext = first_contact(ths, gaps, -1)
        gap_rom = float(np.min(sdf(rot(child, flex))))
        gap_buf = float(np.min(sdf(rot(child, flex + ANGLE_BUFFER_DEG))))
        # tongue (round, radius hc about the pivot) against the slot floor f from the pivot
        floor_gap = (hc + FJ["part_clearance"]) - hc
        need = flex + ANGLE_BUFFER_DEG
        need_ext = ext + ANGLE_BUFFER_DEG
        gap_buf = min(gap_buf, float(np.min(sdf(rot(child, -(ext + ANGLE_BUFFER_DEG))))))
        ok = (c_flex is None or c_flex >= need - 0.5) and (c_ext is None or c_ext >= need_ext - 0.5) and gap_buf >= -CONTACT_TOL_MM
        rows.append(dict(joint=name, rom=f"{flex:g} flex / {ext:g} ext", e=e, contact=None if c_flex is None else float(c_flex), contact_ext=None if c_ext is None else float(c_ext), gap_rom=gap_rom,
                         gap_buf=gap_buf, floor_gap=floor_gap, need=need, ok=ok))
    # toes: round knuckle, whole toe is the child; parent = slot floor half-plane at -(h + clearance)
    for name, dtoe, flex, ext, wkey in [
        ("Big toe MTP", TJ["big_toe_d"], TJ["big_toe_mtp_flex"], TJ["big_toe_mtp_ext"], "big_toe_len"),
        ("Lesser toe MTP", TJ["lesser_toe_d"], TJ["lesser_toe_mtp_flex"], TJ["lesser_toe_mtp_ext"], "lesser_toe_len"),
    ]:
        h = dtoe / 2
        f = h + TJ["part_clearance"]
        # toe profile: round knuckle (radius h about the pivot) + body to the round tip
        ln = TJ[wkey]
        body = np.vstack([rect_boundary(0.0, ln - h, -h, h),
                          np.array([(h * math.cos(a), h * math.sin(a)) for a in np.linspace(math.pi / 2, 3 * math.pi / 2, 91)])])
        sdf = lambda p, f=f: np.asarray(p, float)[..., 0] + f   # gap to the slot floor plane y = -f (positive = clear)
        lim = max(flex, ext) + ANGLE_BUFFER_DEG
        ths, gaps = sweep_gap(body, sdf, -lim, lim)
        rows.append(dict(joint=name, rom=f"{flex:g} flex / {ext:g} ext", e=0.0, contact=None, contact_ext=None,
                         gap_rom=float(min(gaps[np.argmin(abs(ths - flex))], gaps[np.argmin(abs(ths + ext))])),
                         gap_buf=float(gaps.min()), floor_gap=TJ["part_clearance"], need=max(flex, ext) + ANGLE_BUFFER_DEG,
                         ok=bool(gaps.min() >= -CONTACT_TOL_MM)))
    return rows


# ---------------------------------------------------------------- knee / elbow (femur_knee.scad)
def hinge_contact_angle(e, h_prox, p_ext, h_dist, limit=170.0):
    """First contact angle (deg) between a parent bar (rectangle |z| <= h_prox, y <= p_ext past the pivot)
    and a child bar (|z| <= h_dist) whose near face is a setback e from the pivot (flat-faced bars, no rounding)."""
    child = rect_boundary(e, e + 80.0, -h_dist, h_dist, step=0.2)
    sdf = lambda p: sdf_rect(p, -400.0, p_ext, -h_prox, h_prox)
    ths, gaps = sweep_gap(child, sdf, 0.0, limit, step=0.5)
    return first_contact(ths, gaps, +1)


def min_setback_for(rom, h_prox, p_ext, h_dist):
    """Smallest child setback e (0.5 mm steps) whose first contact is beyond rom + buffer."""
    need = rom + ANGLE_BUFFER_DEG
    for e in np.arange(p_ext + FJ["part_clearance"], 120.0, 0.5):
        c = hinge_contact_angle(float(e), h_prox, p_ext, h_dist, limit=need + 1)
        if c is None:
            return float(e)
    return None


def hinge_rows():
    """Minimum child setback and maximum tongue depth for the knee and elbow clevis over their ROM."""
    h = FK["bone_depth"] / 2
    p_ext = 10.0   # femur_knee.scad: pivot is 10 mm from the end of the bar (bone_length - 10)
    rows = []
    for name, rom in [("Knee (femur_knee.scad geometry, tibia undrawn)", 135.0),
                      ("Elbow (assumed same bar section as the femur, 22 mm deep)", 150.0)]:
        e_min = min_setback_for(rom, h, p_ext, h)
        # child tongue (round, radius h_t about the pivot) in the 22 mm clevis slot (half-length 11)
        slot_half = 11.0
        t_max = 2 * (slot_half - FJ["part_clearance"])
        rows.append(dict(joint=name, rom=rom, e_min=e_min, tongue_depth_max=t_max))
    return rows


# ---------------------------------------------------------------- tendon path around the knuckle
def path_len(A, B, R):
    """Shortest path from A (outside the disk of radius R) to B (on the circle) staying outside the disk."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    ab = B - A
    t = float(np.clip(-A.dot(ab) / ab.dot(ab), 0, 1))
    closest = A + t * ab
    if t >= 1.0 - 1e-9 or np.hypot(*closest) >= R - 1e-9:
        return float(np.hypot(*ab)), False
    dA = np.hypot(*A)
    tl = math.sqrt(dA * dA - R * R)
    al = math.acos(R / dA)
    pa, pb = math.atan2(A[1], A[0]), math.atan2(B[1], B[0])
    ccw = tl + R * ((pb - (pa + al)) % (2 * math.pi))
    cw = tl + R * (((pa - al) - pb) % (2 * math.pi))
    return min(ccw, cw), True


def line_dL(dp, dc, side, th):
    """Change in free-span line length at a joint for a line on `side` (-1 flexor/palmar, +1 extensor/dorsal).
    Parent depth dp, child depth dc, line channel offset 0.3 d in each part (the CAD rule)."""
    hc = dc / 2
    f = hc + FJ["part_clearance"]
    a_p, a_c = FJ["tendon_row"] * dp, FJ["tendon_row"] * dc
    A = (-f, side * a_p)
    B0 = (-math.sqrt(hc * hc - a_c * a_c), side * a_c)
    L0, _ = path_len(A, B0, hc)
    L, wrapped = path_len(A, rot(np.array(B0), th), hc)
    return L - L0, wrapped


def tendon_rows():
    """Own-loop and pass-through loop errors over the ROM, per joint."""
    rows = []
    for name, dp, dc, flex, ext in finger_joints():
        ths = np.arange(-ext, flex + 1e-9, 1.0)
        e_max, trav_f, trav_e, wrap_from = 0.0, 0.0, 0.0, None
        sc_max = 0.0
        errs = []
        for th in ths:
            (df, wf), (de, we) = line_dL(dp, dc, -1, th), line_dL(dp, dc, +1, th)
            errs.append(df + de)
            e_max = max(e_max, abs(df + de))
            trav_f = min(trav_f, df)
            trav_e = max(trav_e, de)
            if (wf or we) and wrap_from is None and th > 0:
                wrap_from = th
        df, de = line_dL(dp, dc, -1, flex)[0], line_dL(dp, dc, +1, flex)[0]
        spool = (de - df) / 2          # spool travel (mm) to take up the flexor and pay out the extensor
        arm_eff = spool / math.radians(flex) if flex else 0.0
        nominal = FJ["tendon_row"] * dc
        rows.append(dict(joint=name, flex=flex, e_max=e_max, e_pp=max(errs) - min(errs), df=df, de=de, spool=spool, arm_eff=arm_eff,
                         nominal=nominal, wrap_from=wrap_from, ok=e_max <= LOOP_TOL_MM))
    # toes
    for name, dtoe, flex, ext in [("Big toe MTP", TJ["big_toe_d"], TJ["big_toe_mtp_flex"], TJ["big_toe_mtp_ext"]),
                                  ("Lesser toe MTP", TJ["lesser_toe_d"], TJ["lesser_toe_mtp_flex"], TJ["lesser_toe_mtp_ext"])]:
        ths = np.arange(-ext, flex + 1e-9, 1.0)
        e_max, wrap_from = 0.0, None
        errs = []
        for th in ths:
            (df, wf), (de, we) = line_dL(dtoe, dtoe, -1, th), line_dL(dtoe, dtoe, +1, th)
            errs.append(df + de)
            e_max = max(e_max, abs(df + de))
            if (wf or we) and wrap_from is None and th > 0:
                wrap_from = th
        df, de = line_dL(dtoe, dtoe, -1, flex)[0], line_dL(dtoe, dtoe, +1, flex)[0]
        spool = (de - df) / 2
        rows.append(dict(joint=name, flex=flex, e_max=e_max, e_pp=max(errs) - min(errs), df=df, de=de, spool=spool,
                         arm_eff=spool / math.radians(flex), nominal=TJ["tendon_row"] * dtoe, wrap_from=wrap_from,
                         ok=e_max <= LOOP_TOL_MM))
    return rows


# Tendon take-up spring (Craig-approved t331u; cad/tendon_takeup.scad): one per closed loop, in series with the loop at the spool end.
TAKEUP_STROKE_MM = 16.0     # carrier travel; covers the largest own-loop error peak-to-peak
TAKEUP_RATE_N_MM = 0.10     # ASSUMPTION: spring rate, part TBD
TAKEUP_PRELOAD_N = 2.0      # ASSUMPTION: preload at mid-stroke, keeps the loop taut
TAKEUP_MAX_SWING = 0.5      # criterion: tension swing about the mean <= 50 % of the preload


def takeup_rows():
    """Per joint type: required stroke (own-loop error, peak to peak), tension swing, and result. The error
    seen by the spring is the own-loop error only; pass-through (proximal joint) errors are compensated at the
    spool in firmware (coupling_rows)."""
    out = []
    for r in tendon_rows():
        swing = TAKEUP_RATE_N_MM * r["e_pp"] / 2
        out.append(dict(joint=r["joint"], e_max=r["e_max"], e_pp=r["e_pp"], swing=swing,
                        ok=(r["e_pp"] <= TAKEUP_STROKE_MM and swing <= TAKEUP_MAX_SWING * TAKEUP_PRELOAD_N)))
    return out


def coupling_rows():
    """Cross-coupling: a proximal joint moving drags the distal loops that pass through it."""
    d = FJ["finger_d"]
    chain = [("MCP", FJ["palm_d"], d[0], FJ["finger_mcp_flex"]),
             ("PIP", d[0], d[1], FJ["finger_pip_flex"]),
             ("DIP", d[1], d[2], FJ["finger_dip_flex"])]
    td = FJ["thumb_d"]
    tchain = [("CMC", FJ["thumb_base_d"], td[0], max(FJ["thumb_cmc_flex"], FJ["thumb_cmc_ext"])),
              ("MCP", td[0], td[1], FJ["thumb_mcp_flex"]), ("IP", td[1], td[2], FJ["thumb_ip_flex"])]
    rows = []
    for label, ch in (("Finger", chain), ("Thumb", tchain)):
        for j in range(1, 3):                 # distal loop j (PIP/DIP or MCP/IP)
            for i in range(j):                # proximal joint i it passes through
                pname, dp, dc, rom = ch[i]
                df, _ = line_dL(dp, dc, -1, rom)
                de, _ = line_dL(dp, dc, +1, rom)
                spool = (de - df) / 2           # spool travel the distal loop sees from the proximal joint at full ROM
                err = abs(df + de)
                jn, jdp, jdc, jrom = ch[j]
                nominal_arm = FJ["tendon_row"] * jdc
                induced = math.degrees(spool / nominal_arm)   # distal joint motion if the spool is not compensated
                rows.append(dict(loop=f"{label} {jn}", through=pname, spool=spool, err=err, induced=induced,
                                 ok=err <= LOOP_TOL_MM))
    return rows


# ---------------------------------------------------------------- elbow / wrist / ankle sheath coupling
def sheath_rows():
    """Line displacement induced at the spool by joints the sheath crosses (docs/overview/SCALE.md routing)."""
    gap = SHEATH_ID - LINE_DIA
    smallest_travel = FJ["tendon_row"] * FJ["finger_d"][2] * math.radians(FJ["finger_dip_flex"])   # DIP at full ROM
    limit = 0.1 * smallest_travel                      # criterion: lost motion <= 10 % of the smallest joint travel
    joints = [  # name, one-sided ROM (deg) from goniometer.io AAOS chart, assumed offset of the guided sheath from the axis (mm)
        ("Elbow flexion", 150.0, 14.0),
        ("Wrist flexion / extension", 80.0, 8.0),
        ("Ankle plantarflexion", 50.0, 8.0),
        ("Ankle dorsiflexion", 30.0, 8.0),       # the robot stop (Craig 6:31 AM PT pick A3; AAOS human 20)
    ]
    rows = []
    for name, rom, r_off in joints:
        th = math.radians(rom)
        rows.append(dict(joint=name, rom=rom, lost=gap * th,            # inner-to-outer wall shift, free-loop sheath
                         guided=r_off * th, r_off=r_off,                # sheath forced to follow a guide at r_off
                         ok=gap * th <= limit, limit=limit))
    # whole arm: sum of one-sided ROMs along the path (upper bound), friction estimate
    total = math.radians(180 + 150 + 80)    # shoulder pitch + elbow + wrist (upper bound, one plane)
    rows.append(dict(joint="Torso to palm, total bend (shoulder pitch 180, elbow 150, wrist 80)", rom=math.degrees(total),
                     lost=gap * total, guided=None, r_off=None, ok=gap * total <= limit, limit=limit))
    return rows


def friction_delivery(theta_rad, mu):
    """Fraction of line tension that survives a wrap of theta_rad at friction mu (capstan, exp(-mu theta))."""
    return math.exp(-mu * theta_rad)


# ---------------------------------------------------------------- leg torque, thermal duty, skin-on heat
# Servo figures from sim/budget.py (ROBOTIS e-Manual stall; ROBOTIS America 20 %-of-stall continuous; Feetech rated).
import budget as B  # noqa: E402

SRV = {n: dict(stall=st, cont=c, i_stall=a, v=r) for n, _, _, a, r, st, c in B.SERVOS}
LINK = 11.0            # cm, femur and tibia (EndoskeletonConfig L1 = L2 = 110 mm)
SHANK_ASSY = 0.319     # kg below each knee: tibia + 2 ankle servos + 5 toe servos + foot (docs/overview/SCALE.md, foot a guess)
LEG_BELOW_HIP_ROLL = 0.135 + 0.057 + 0.135 + SHANK_ASSY   # hip pitch MX-64 + femur + knee MX-64 + shank, kg
COM_OFFSET_CM = 1.0    # ASSUMPTION: CoM held within 10 mm of the ankle / hip axis by the PD trim (sagittal and lateral)
HIP_HALF_SPACING_CM = 5.0   # ASSUMPTION: hip joints 100 mm apart (human hip width 0.191 H is 86-115 mm)
STANCE_FLEX_OLD = 2 * math.degrees(math.acos(200.56 / (2 * 110.0)))   # old stance target (-15, -200) mm: 48.5 deg
STANCE_X, STANCE_Y = 15.0, 214.3       # mm, firmware/include/config.h (straighter stance, Craig 2026-12-09 10:40 PM PT; was 212.0, t331u)
STANCE_FLEX = 2 * math.degrees(math.acos(math.hypot(STANCE_X, STANCE_Y) / (2 * 110.0)))   # 25.0 deg at S (was 29.97)
STANCE_CAP_DEG = 30.0  # Craig t331u: stance flexion at or below this, or below the continuous-hold limit if lower
KG_CM_TO_N_MM = 98.0665


def knee_torque(mass_kg, flex_deg, stance, link=LINK, shank=SHANK_ASSY):
    """Static knee torque (kg*cm), symmetric stance, CoM over the ankle, shank free body.
    GRF on the stance foot is m*g (one leg) or m*g/2 (two legs) acting at the ankle; the shank's own weight
    acts at mid-shank. Torque about the knee = x_k * (F - m_shank/2), x_k = L sin(theta/2)."""
    xk = link * math.sin(math.radians(flex_deg) / 2)
    load = mass_kg if stance == 1 else mass_kg / 2
    return xk * (load - shank / 2)


def knee_torque_C(mass_kg, flex_deg, stance, link=LINK):
    """The model used in docs/overview/SCALE.md commit C: (mass - 2 x shank assembly) x offset, halved for two legs."""
    xk = link * math.sin(math.radians(flex_deg) / 2)
    t = (mass_kg - 2 * SHANK_ASSY) * xk
    return t if stance == 1 else t / 2


def max_flex_for(mass, stance, torque_limit, link=LINK):
    """Largest knee flexion (deg, 0.1 deg steps) whose static torque stays at or below torque_limit."""
    best = 0.0
    for f in np.arange(0, 135.01, 0.1):
        if knee_torque(mass, f, stance, link) <= torque_limit:
            best = float(f)
    return best


ASSIST_FRACTION = 0.25     # passive spring assist carries 25 % of the continuous rating at the stance flexion (Craig-approved design element)
SPRING_RATE_N_MM = 0.20    # ASSUMPTION: extension spring rate, N/mm, part TBD


def knee_spring(drum_r_mm, flex=STANCE_FLEX, cont=None):
    """Passive knee assist: an extension spring in series with a cord that wraps a drum of radius r concentric
    with the knee pin (anchored on the femur, wrapped over the drum, tied to the tibia). Constant moment arm r, so
    stretch = r * theta and torque = r * (F0 + k r theta); no over-center. Sized so the assist at the stance
    flexion is ASSIST_FRACTION of the continuous rating. Returns a dict (torques in kg*cm, forces in N)."""
    cont = SRV["MX-64AT"]["cont"] if cont is None else cont
    t_assist = ASSIST_FRACTION * cont
    th = math.radians(flex)
    f_stance = t_assist * KG_CM_TO_N_MM / drum_r_mm
    f0 = f_stance - SPRING_RATE_N_MM * drum_r_mm * th
    def torque(theta_deg):
        t = math.radians(theta_deg)
        return drum_r_mm * (f0 + SPRING_RATE_N_MM * drum_r_mm * t) / KG_CM_TO_N_MM
    return dict(r=drum_r_mm, k=SPRING_RATE_N_MM, f0=f0, f_stance=f_stance, assist=t_assist, torque=torque,
                f_135=f0 + SPRING_RATE_N_MM * drum_r_mm * math.radians(135.0), t0=torque(0.0), t135=torque(135.0),
                stretch_135=drum_r_mm * math.radians(135.0))


def stance_flex_for(mass_hi, link):
    """Stance knee flexion (deg) for a size: the lower of the 30 deg cap and the continuous-hold limit at the high
    mass on two legs (no spring credit), floored to 0.5 deg."""
    lim = max_flex_for(mass_hi, 2, SRV["MX-64AT"]["cont"], link)
    return min(STANCE_CAP_DEG, math.floor(lim * 2) / 2)


def hold_duty(torque, cont):
    """Allowed time fraction at a hold torque by the RMS-torque rule: copper loss ~ I^2 ~ torque^2,
    so mean(torque^2) <= cont^2 gives duty <= (cont / torque)^2 (capped at 1). Assumes the 20 %-of-stall
    estimate is the thermal continuous rating in open air; skin-on lowers it by an unknown amount."""
    return min(1.0, (cont / torque) ** 2)


def hold_current(torque, srv):
    """Current at a static hold, linear torque-current model through the stall point (A)."""
    return srv["i_stall"] * torque / srv["stall"]


def leg_rows(mass, link=LINK, flex=STANCE_FLEX, assist=0.0):
    """Static leg-joint checks at the given total mass (kg). Margins vs stall and vs continuous."""
    mx, c018 = SRV["MX-64AT"], SRV["ST-3215-C018"]
    upper = mass - 2 * LEG_BELOW_HIP_ROLL * (link / LINK) ** 3     # legs scale with volume
    rows = []
    for stance in (2, 1):
        share = 1.0 if stance == 1 else 0.5
        cases = [
            ("Knee (MX-64AT)", max(0.01, knee_torque(mass, flex, stance, link) - assist), mx),
            ("Hip pitch (MX-64AT), CoM 10 mm off the hip axis", upper * share * COM_OFFSET_CM, mx),
            ("Ankle pitch (C018), CoM 10 mm off the ankle axis", (mass - 0.06) * share * COM_OFFSET_CM, c018),
            ("Ankle roll (C018), CoM 10 mm off the ankle axis", (mass - 0.06) * share * COM_OFFSET_CM, c018),
        ]
        if stance == 1:
            cases.append(("Hip roll (MX-64AT), pelvis level, upper-body CoM at midline", upper * HIP_HALF_SPACING_CM * (link / LINK), mx))
        for name, t, srv in cases:
            rows.append(dict(stance=stance, joint=name, torque=t, stall_margin=srv["stall"] / t,
                             cont_margin=srv["cont"] / t, duty=hold_duty(t, srv["cont"]),
                             ok_stall=srv["stall"] / t >= 1.5, ok_cont=srv["cont"] / t >= 1.0))
    return rows


def knee_rows(masses, flex=STANCE_FLEX, link=LINK, assist=0.0):
    """Knee (MX-64AT) rows per mass and stance. torque = free-body torque; net = torque minus the spring assist."""
    rows = []
    mx = SRV["MX-64AT"]
    for mass in masses:
        for stance in (2, 1):
            raw = knee_torque(mass, flex, stance, link)
            t = max(0.01, raw - assist)
            rows.append(dict(mass=mass, stance=stance, flex=flex, raw=raw, assist=assist, torque=t,
                             torque_C=knee_torque_C(mass, flex, stance, link),
                             stall_margin=mx["stall"] / t, cont_margin=mx["cont"] / t, duty=hold_duty(t, mx["cont"]),
                             xl_margin=SRV["XL430-W250-T"]["stall"] / t,
                             flex_cont=max_flex_for(mass, stance, mx["cont"], link),
                             i_hold=hold_current(t, mx)))
    return rows


PCM_LATENT = 210e3        # J/kg, PureTemp 37
CONV_EFF = 0.90           # ASSUMPTION: converter efficiency
SBC_W = 15.0              # Jetson Orin Nano 15 W mode (upper)


def standing_heat(mass, link=LINK, flex=STANCE_FLEX, assist=0.0):
    """Heat (W) while standing on two legs, holding the stance. Every hold is electrical power to heat.
    Returns (torso W, limb W, total input W). Torso: SBC, converter loss, Dynamixel standby of the 4 shoulder
    and 6 hip servos (pelvis counted as torso), STS idle of the 30 hand-pack servos, hip pitch hold.
    Limbs: knee and ankle holds, standby of knee servos and ankle/arm STS idle."""
    mx, c018 = SRV["MX-64AT"], SRV["ST-3215-C018"]
    knee_i = hold_current(max(0.01, knee_torque(mass, flex, 2, link) - assist), mx)
    upper = mass - 2 * LEG_BELOW_HIP_ROLL * (link / LINK) ** 3
    hip_i = hold_current(upper * 0.5 * COM_OFFSET_CM, mx)
    ank_i = hold_current((mass - 0.06) * 0.5 * COM_OFFSET_CM, c018)
    standby_mx, standby_xl = 0.100, 0.052   # A, ROBOTIS e-Manual
    torso_servo = 12 * (4 * standby_mx + 4 * standby_xl + 4 * standby_mx) + 12 * 2 * hip_i + 6 * 30 * 0.006
    limb_servo = 12 * 2 * (knee_i + standby_mx) + 12 * 4 * ank_i + 6 * (17 + 3) * 0.006
    load = SBC_W + torso_servo + limb_servo
    conv_loss = load * (1 / CONV_EFF - 1)
    return SBC_W + torso_servo + conv_loss, limb_servo, load + conv_loss


def pcm_rows(mass, pcm_g=(129, 429), link=LINK, flex=STANCE_FLEX, assist=0.0):
    """Time for each PCM brick mass to melt at the standing heat load."""
    torso_w, limb_w, total_w = standing_heat(mass, link, flex, assist)
    rows = []
    for g in pcm_g:
        t_min = g / 1000 * PCM_LATENT / torso_w / 60
        rows.append(dict(pcm_g=g, torso_w=torso_w, limb_w=limb_w, total_w=total_w, minutes=t_min,
                         ok_20=t_min >= 20, ok_30=t_min >= 30))
    need_30 = torso_w * 30 * 60 / PCM_LATENT * 1000
    return rows, need_30


def runtime_min(mass, wh=72.0, usable=0.9, link=LINK, flex=STANCE_FLEX, assist=0.0):
    """Standing runtime in minutes from the usable pack energy and the standing heat load."""
    return wh * usable / standing_heat(mass, link, flex, assist)[2] * 60


# ---------------- Phase 5: size variants ----------------
YIELD_304_MPA = 234.0    # 304 tube yield, about 34,000 psi (Metals Depot listing; Online Metals lists 35 ksi)
PIN_LOAD_FACTOR = 3.0    # ASSUMPTION carried from the approved knee pin: 3 x body weight on one knee pin
PIN_XHOLE = 2.4          # mm, diametral wire cross-hole at mid-span


def pin_stress(od, idd, hole, force_n, span):
    """Bending stress (MPa) at the cross-hole of a hollow pin, simply supported, central load:
    M = F L / 4; the section is the tube minus a diametral hole along the load direction (numeric grid)."""
    r, ri = od / 2, idd / 2
    g = np.linspace(-r, r, 1201)
    d = g[1] - g[0]
    Y, Z = np.meshgrid(g, g)
    rho = np.hypot(Y, Z)
    m = (rho <= r) & (rho >= ri) & ~(np.abs(Y) < hole / 2)
    inertia = (m * Z ** 2).sum() * d * d
    return force_n * span / 4 * r / inertia


def drum_radius_mm(name):
    """Knee spring drum radius: 0.4 x bar depth of the variant (cad/unit1_master.scad bone_depth)."""
    import variants as Vr
    v = Vr.VARIANTS[name]
    return 0.4 * 22.0 * v["s"] * (1 + (v["wall_k"] - 1) / 2)


# MX-106T contingency (Craig t331u: only if the one-leg knee still fails stall at M, L or HD with the stance fix and spring).
# Figures as given by Craig: 8.4 N*m at 12 V = 85.65 kg*cm, 40.2 x 65.1 x 46 mm, 153 g, $589.90 vs $369.90 (ROBOTIS shop).
MX106 = dict(stall=8.4 * 10.19716, mass_g=153, dims=(40.2, 65.1, 46.0), price=589.90, mx64_price=369.90)


def variant_rows(name, mass_lo, mass_hi):
    """Leg, pin, PCM and runtime checks for one size variant (sim/variants.py), at the variant's stance flexion
    and with its knee spring assist."""
    import variants as Vr
    v = Vr.VARIANTS[name]
    s, k = v["s"], v["wall_k"]
    link = LINK * s
    mx = SRV["MX-64AT"]
    flex = stance_flex_for(mass_hi, link)
    spring = knee_spring(drum_radius_mm(name), flex)
    asst = spring["assist"]
    out = dict(name=name, link=link, m_lo=mass_lo, m_hi=mass_hi, flex=flex, spring=spring)
    for tag, m in (("lo", mass_lo), ("hi", mass_hi)):
        rows = {(r["stance"], r["joint"].split(" (")[0]): r for r in leg_rows(m, link, flex, asst)}
        raw = {st: knee_torque(m, flex, st, link) for st in (1, 2)}
        out[tag] = dict(
            knee2=rows[(2, "Knee")], knee1=rows[(1, "Knee")], hiproll=rows[(1, "Hip roll")],
            hippitch=rows[(1, "Hip pitch")], ankle1=rows[(1, "Ankle pitch")], raw=raw,
            knee1_nospring_stall=mx["stall"] / raw[1], knee2_nospring_cont=mx["cont"] / raw[2],
            flex_cont=max_flex_for(m, 2, mx["cont"], link),
            pcm=pcm_rows(m, (429,), link, flex, asst), runtime=runtime_min(m, link=link, flex=flex, assist=asst),
            xl_margin=SRV["XL430-W250-T"]["stall"] / raw[2])
        t1 = rows[(1, "Knee")]["torque"]
        out[tag]["mx106_needed"] = rows[(1, "Knee")]["stall_margin"] < 1.5
        out[tag]["mx106_margin"] = MX106["stall"] / t1
    span = 23.0 * s + 4.0 * s * k
    force = PIN_LOAD_FACTOR * mass_hi * G
    out["pin_mpa"] = pin_stress(v["pin"][0], v["pin"][1], PIN_XHOLE, force, span)
    out["pin_margin"] = YIELD_304_MPA / out["pin_mpa"]
    out["pin_span"], out["pin_force"] = span, force
    return out
