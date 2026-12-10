"""Thigh mount of the toe spring line (docs/mechanical/TOE_TENDON_REDESIGN.md section 12): where the spring goes, what it must be, and what the
line does at the knee. All numbers are ESTIMATES unless a source is named; geometry is read from the CAD (see MEASURED).

    python3 sim/toe_thigh_mount.py spec        # per-size table as JSON
    python3 sim/toe_thigh_mount.py measure     # re-measure MEASURED from the CAD (needs openscad and trimesh; slow, opt-in)

Layout (knee frame of cad/ak45_knee_lib.scad: x = knee axis, + lateral; y distal; z front; leg centre line at the femur bar centre):
  * The spring axis lies in the MEDIAL plane x = x_E, on the front-back centre line (z = 0), on the femur's medial face side, above the knee.
  * The line runs straight down that plane to the EYELET POST on the knee axis, POST mm outboard (medial) of cheek A's medial face.
    A line through the knee axis has no moment arm about it and its length does not change with knee flexion. The real eyelet has a
    contact radius r_k, which is what section 12 of the doc quantifies.
  * Below the knee the line runs in free space on the medial side of the shank, in a straight line to the tangent point on the ankle
    idler (coaxial with the pitch axis, medial, 12 mm line radius). Nothing drawn is in that space; the knee yoke's medial face and the
    ankle fork's medial arm are the nearest drawn parts.
  * The preload adjuster (miniature turnbuckle or line clamp, 4 mm x 30 mm envelope, part TBD) sits in that free span.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import toe_tendon_study as T  # noqa: E402

SIZES = T.SIZES
S_OF = T.S_OF

# ---- measured from the CAD (cad/ak45_knee.scad parts and the femur at knee = 0; cad/ankle_joint.scad echo), commit 0d2d623, mm ----
# fx0: femur bar medial face (the bar spans fx0 .. 50.2); yoke_xmin: yoke's medial-most face (cheek A); cheek_r: cheek A radius about the
# axis (yoke y minimum on the medial side); yoke_dist: yoke's distal end below the axis; y_fi0: ankle fork medial arm's outer face (ankle frame y,
# y = 0 on the leg centre line); h_p: ankle pitch axis height above ground; ankle_h: the sim's ankle height.
MEASURED = {
    "S":    dict(fx0=2.2,  yoke_xmin=-4.00, cheek_r=18.50, yoke_dist=47.15, y_fi0=-29.050, h_p=64.50, ankle_h=17.97),
    "HD-S": dict(fx0=-1.97, yoke_xmin=-6.45, cheek_r=18.50, yoke_dist=50.43, y_fi0=-32.725, h_p=68.24, ankle_h=19.49),
    "M":    dict(fx0=1.18, yoke_xmin=-4.60, cheek_r=18.50, yoke_dist=50.06, y_fi0=-29.950, h_p=66.60, ankle_h=20.48),
    "HD-M": dict(fx0=-3.5, yoke_xmin=-7.35, cheek_r=18.84, yoke_dist=53.60, y_fi0=-34.075, h_p=70.71, ankle_h=22.00),
    "L":    dict(fx0=0.16, yoke_xmin=-5.20, cheek_r=18.50, yoke_dist=52.97, y_fi0=-30.850, h_p=68.70, ankle_h=23.52),
    "HD":   dict(fx0=-4.26, yoke_xmin=-7.80, cheek_r=19.88, yoke_dist=55.18, y_fi0=-34.750, h_p=71.95, ankle_h=23.52),
}
FX1 = 50.2                    # femur bar lateral face (all sizes)
HIP_WIDTH = {"S": 85.8, "HD-S": 92.3, "M": 98.6, "HD-M": 105.0, "L": 111.5, "HD": 111.5}   # 0.191 H, docs/overview/SIZE_LADDER_PROPOSAL.md (value not re-checked)

# ---- layout rules (Jade's calls; the clearances are choices, not sourced) ----
POST = 4.0            # eyelet axis outboard of cheek A's medial face (default; S is shorter, POST_SIZE)
# S: the legs are 4.0 mm apart at the spring with POST 4.0, and the skin (3 mm Standard on each facing surface) needs 6.0 mm + the 0.5 mm clearance rule = 6.5 mm.
# POST 2.75 mm moves the S spring axis 1.25 mm toward the leg centre on each leg: gap 6.5 mm, skin-on 0.5 mm (Jade's call, docs/mechanical/TOE_TENDON_REDESIGN.md 12.8).
POST_SIZE = {"S": 2.75}
SKIN_MM = {"S": 3.0, "M": 3.0, "L": 3.0, "HD-S": 5.0, "HD-M": 5.0, "HD": 5.0}   # docs/overview/SPEC_SHEET.md: Standard 3 mm at S, M, L; Heavy 5 mm at the HD family
SKIN_CLEAR = 0.5      # mm, the repo's bare clearance rule (docs/mechanical/JOINT_STOPS.md)


def post(size):
    """Eyelet axis distance from cheek A's medial face, mm."""
    return POST_SIZE.get(size, POST)
C_HIP = 5.0           # clearance from the femur's hip end to the anchor (the hip block is NOT drawn at the femur's end: unverified)
ANCHOR_LEN = 4.0      # anchor bracket's hook pin to the spring's upper hook
C_KNEE = 4.0          # clearance from cheek A's swept circle to the spring's lower end
MARGIN = 2.0          # spare length kept on the spring envelope
POCKET_EXTRA = 1.0    # pocket diameter = spring OD + this
IDLER_Y = 4.0         # medial idler's groove centre, outboard of the fork arm's outer face (idler 6 mm wide, 1 mm gap)
IDLER_OUT = 7.5       # medial-most point of the idler/stub, outboard of the fork arm's outer face
ADJ_D, ADJ_L = 4.0, 30.0
LINE_D = 0.8
TRIM_MM = 5.0         # +-5 mm of preload trim (the section 4.2 +-15 N at 3 N/mm)
KNEE_HARD_STOP = 140.0
STANCE_KNEE_DEG = 24.91   # docs/sim/SIM_RESULTS.md: the sim's stance knee flexion
MU = 0.2              # ESTIMATE: sliding friction of the line in the eyelet bell mouth (unsourced; bench TT8)
RK_BOUND = 2.0        # mm, bound on the line's effective offset from the knee axis (bell radius 1.0 + 1.0 placement tolerance), used for sizing
RK_DESIGN = (-0.5, 1.5)   # expected range: placement tolerance 0.5 mm behind to bell radius 1.0 + 0.5 in front (ESTIMATE)

# ---- generic extension spring (music wire A228) ----
G_MPA = 79300.0
D_WIRE = 1.4
ALLOW_FRAC = 0.45     # static allowable shear as a fraction of UTS (Shigley); hooks are the fabricator's check
RHO = 7.85e-3         # g/mm3
F_REF = 72.0          # N, section 4.2 design force


def uts(d):
    return 2211.0 / d ** 0.145      # MPa, A228 music wire (Shigley, d in mm)


rate_for = T.rate_for


def extension(size, k):
    m = T.MODEL[size]
    p = T.spring(size, ks=k)
    x0 = p["x0_mm"]
    dorsi = T.RA_MM * math.radians(m["stance_deg"] + 20.0)
    knee = RK_BOUND * math.radians(KNEE_HARD_STOP)
    return dict(x0=x0, dorsi=dorsi, trim=TRIM_MM, knee=knee, x_max=x0 + dorsi + TRIM_MM + knee, f_max=k * (x0 + dorsi + TRIM_MM + knee),
                spring=p)


def layout(size):
    c = MEASURED[size]
    hip = 100.0 * S_OF[size]
    xc = (c["fx0"] + FX1) / 2
    x_e = c["yoke_xmin"] - post(size)
    knee_ankle = 110.0 * S_OF[size]
    l2 = c["ankle_h"] + knee_ankle - c["h_p"]            # knee axis to pitch axis
    x_i = xc + c["y_fi0"] - IDLER_Y
    y_bot = -(c["cheek_r"] + C_KNEE)
    y_top = -(hip - C_HIP - ANCHOR_LEN)
    return dict(hip=hip, xc=xc, x_e=x_e, l2=l2, x_i=x_i, drift=x_i - x_e, y_bot=y_bot, y_top=y_top, l_avail=y_bot - y_top,
                alpha_deg=math.degrees(math.asin(T.RA_MM / l2)), t_tan=math.sqrt(l2 ** 2 - T.RA_MM ** 2))


def design_spring(size, k=None, d=D_WIRE):
    """Smallest mean coil diameter (0.25 mm steps) whose spring fits the available length with MARGIN to spare and stays under
    ALLOW_FRAC of UTS at the largest working force; returns the spec (hook length taken as D each end, ESTIMATE)."""
    k = rate_for(size) if k is None else k
    lay, ex = layout(size), extension(size, k)
    out = None
    D = 6.0
    while D <= 16.0 + 1e-9:
        n = G_MPA * d ** 4 / (8 * D ** 3 * k)
        body = (n + 1) * d
        l0 = body + 2 * D
        l_max = l0 + ex["x_max"]
        c = D / d
        kw = (4 * c - 1) / (4 * c - 4) + 0.615 / c
        tau = 8 * kw * ex["f_max"] * D / (math.pi * d ** 3)
        ok_len = l_max + MARGIN <= lay["l_avail"]
        ok_str = tau <= ALLOW_FRAC * uts(d)
        cand = dict(k=k, d=d, D=D, N=n, od=D + d, body=body, l0=l0, l_max=l_max, spare=lay["l_avail"] - l_max, tau=tau, tau_frac=tau / uts(d),
                    index=c, mass_g=RHO * math.pi / 4 * d * d * math.pi * D * (n + 2), fits=ok_len and ok_str, ok_len=ok_len, ok_str=ok_str)
        if cand["fits"]:
            out = cand
            break
        out = out or cand
        D += 0.25
    out["fits"] = out["ok_len"] and out["ok_str"]
    return dict(out, **{"x_max": ex["x_max"], "f_max": ex["f_max"]})


def clearances(size, sp=None):
    c, lay = MEASURED[size], layout(size)
    sp = sp or design_spring(size)
    pr = (sp["od"] + POCKET_EXTRA) / 2
    x_s = lay["x_e"]
    xl = lambda y: lay["x_e"] + (lay["x_i"] - lay["x_e"]) * y / lay["l2"]
    fork_face = lay["xc"] + c["y_fi0"]
    edge = x_s - pr
    return dict(
        line_to_yoke_mm=post(size) - LINE_D / 2,
        pocket_to_bar_mm=c["fx0"] - (x_s + pr),
        pocket_medial_x=edge,
        pocket_from_centre=lay["xc"] - edge,
        knee_medial_from_centre=lay["xc"] - c["yoke_xmin"],
        ankle_medial_from_centre=lay["xc"] - (fork_face - IDLER_OUT),
        inner_gap_spring=HIP_WIDTH[size] - 2 * (lay["xc"] - edge),
        skin_on_gap_spring=HIP_WIDTH[size] - 2 * (lay["xc"] - edge) - 2 * SKIN_MM[size],
        inner_gap_knee=HIP_WIDTH[size] - 2 * (lay["xc"] - c["yoke_xmin"]),
        inner_gap_ankle=HIP_WIDTH[size] - 2 * (lay["xc"] - (fork_face - IDLER_OUT)),
        adj_to_yoke_mm=c["yoke_xmin"] - (xl(c["yoke_dist"]) + ADJ_D / 2),
        adj_to_fork_mm=fork_face - (lay["x_i"] + ADJ_D / 2),
        free_span_mm=lay["l2"] - c["yoke_dist"],
    )


def _seg_rect_dist(p0, p1, rect, n=400):
    (y0, y1), (z0, z1) = rect
    best = 1e9
    for i in range(n + 1):
        t = i / n
        y, z = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        dy = max(y0 - y, 0, y - y1)
        dz = max(z0 - z, 0, z - z1)
        best = min(best, math.hypot(dy, dz))
    return best


def sweep(size, sp=None, thetas=None):
    """Distance (mm) from the shank-side line (knee eyelet to the idler tangent point, rotating about the knee axis by theta and tilted
    alpha toward the back) to the thigh spring pocket, at each knee angle; plus the first angle where it touches."""
    lay = layout(size)
    sp = sp or design_spring(size)
    pr = (sp["od"] + POCKET_EXTRA) / 2
    rect = ((lay["y_top"], lay["y_bot"]), (-pr, pr))
    thetas = thetas or list(range(0, 181, 5))
    out, touch = {}, None
    for th in thetas:
        phi = math.radians(th) + math.radians(lay["alpha_deg"])
        p1 = (lay["t_tan"] * math.cos(phi), -lay["t_tan"] * math.sin(phi))
        dmin = _seg_rect_dist((0.0, 0.0), p1, rect) - LINE_D / 2
        out[th] = dmin
        if touch is None and dmin <= 0:
            touch = th
    return out, touch


# ---- knee effects ----
def capstan(mu, theta_deg):
    return math.exp(mu * math.radians(theta_deg))


FW = dict(dt_rated_k=22.8, i_rated_a=1.9, kt_nm_per_a=1.1286)   # read-only copy of bom/knee_thermal.py FW (firmware thermal model, commit c5599b7)
HOLDS = (("two-leg hold, no spring", 1.68), ("two-leg hold, 0.355 N.m stage-1 assist", 1.35), ("one-leg hold", 2.9))   # middles of bom/knee_thermal.py LOADS


def winding_rise(tau):
    return FW["dt_rated_k"] * (tau / FW["kt_nm_per_a"] / FW["i_rated_a"]) ** 2


def knee_effect(size, rk_mm):
    k = rate_for(size)
    p = T.spring(size, ks=k)
    t0 = p["T0_n"]
    dm = t0 * rk_mm / 1000            # N.m, extends the knee when rk > 0
    dl135, dl140 = rk_mm * math.radians(135), rk_mm * math.radians(140)
    return dict(M_nm=dm, dL135=dl135, dT135=k * dl135, dM_ankle135=k * dl135 * T.RA_MM / 1000, dT140=k * dl140, T135=t0 + k * dl135,
                holds={n: (winding_rise(t - dm) - winding_rise(t)) for n, t in HOLDS})


# ---- mass and centre of mass ----
HW_G = {"688ZZ (ESTIMATE, docs/mechanical/ANKLE_JOINT.md)": 3.5, "M3 screws, bracket and eyelet stud (ESTIMATE)": 1.5, "adjuster, turnbuckle or clamp (ESTIMATE)": 3.0,
        "line 0.6 m and crimps (ESTIMATE)": 2.0}
PRINTED_CM3 = dict(idler=2.2248, anchor=0.2017, fairlead=2 * 0.1704, eyelet_post=0.2202)
THIGH_ANCHOR_CM3 = 1.9346            # cad/toe_tendon_spring.scad thigh_anchor at ARM = 12; +0.08 cm3 per mm of arm
RESIN = T.RESIN


def mass_com(size):
    m = T.MODEL[size]
    c, lay, sp = MEASURED[size], layout(size), design_spring(size)
    arm = lay["x_e"] - c["fx0"]
    anchor_g = (THIGH_ANCHOR_CM3 + 0.08 * (abs(arm) - 12.0)) * RESIN
    printed = {k: v * RESIN for k, v in PRINTED_CM3.items()}
    printed["thigh_anchor"] = anchor_g
    hw = HW_G
    per_leg = sum(printed.values()) + sum(hw.values()) + sp["mass_g"]
    l_leg = 110.0 * S_OF[size]
    knee_z = m["ankle_h"] + l_leg
    y_mid = (lay["y_top"] + ANCHOR_LEN * 0 + lay["y_bot"]) / 2
    z_thigh = knee_z - y_mid                       # y is negative above the knee axis
    t_adj = lay["t_tan"] - 3.0 - ADJ_L / 2
    z_adj = knee_z - t_adj
    parts = [(sp["mass_g"] + anchor_g + 0.5, z_thigh, "thigh"),
             (printed["eyelet_post"] + 0.5, knee_z, "knee"),
             (hw["adjuster, turnbuckle or clamp (ESTIMATE)"], z_adj, "shank"),
             (printed["idler"] + hw["688ZZ (ESTIMATE, docs/mechanical/ANKLE_JOINT.md)"] + printed["fairlead"] + hw["line 0.6 m and crimps (ESTIMATE)"], m["ankle_h"], "ankle"),
             (printed["anchor"], 3.0, "foot")]
    dz = sum(2 * g * (z - m["com_z"]) for g, z, _ in parts) / (m["mass"] * 1000 + 2 * per_leg)
    # inertia about the knee of what rides on the shank and foot (thigh parts and the knee post add none); about the hip for the thigh parts
    dI_knee = sum(g / 1000 * (((knee_z - z) if w in ("shank",) else l_leg) / 1000) ** 2 for g, z, w in parts if w in ("shank", "ankle", "foot"))
    dI_hip = (parts[0][0] / 1000) * (((lay["hip"] + y_mid) / 1000) ** 2)
    return dict(per_leg_g=per_leg, per_robot_g=2 * per_leg, dcom_z_mm=dz, dI_knee_add=dI_knee, dI_knee_add_pct=100 * dI_knee / m["I_knee"],
                dI_hip=dI_hip, spring_g=sp["mass_g"])


def spec():
    out = {}
    for s in SIZES:
        sp = design_spring(s)
        sw, touch = sweep(s, sp)
        out[s] = dict(layout=layout(s), spring=sp, clear=clearances(s, sp), sweep_min_0_140=min(v for t, v in sw.items() if t <= 140),
                      sweep_touch_deg=touch, k=sp["k"], mc=mass_com(s), ext=extension(s, sp["k"]),
                      knee={rk: knee_effect(s, rk) for rk in (-2.0, 1.0, 2.0)})
    return out


# ---- doc tables ----
def tables():
    sp = spec()
    R = T.load_results()[0]
    w = []
    w.append("**Table 12.1: the spring that fits the stack, per size**")
    w.append("")
    w.append("| Size | Femur hip end to knee axis | Cheek A radius | Spring stack available (hip end to cheek A's swept circle, after 5 mm at the hip, 4 mm bracket, 4 mm at the knee) | Rate (N/mm) | Wire Ø / mean coil Ø / active coils | Spring OD | Free length, hook to hook (ESTIMATE) | Longest, at the 140° stop with trim and the eyelet bound | Spare | Max working force (N) | Shear stress at that force (A228, static) | Spring mass (g) |")
    w.append("| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for s in SIZES:
        x, L, c = sp[s], sp[s]["layout"], MEASURED[s]
        p = x["spring"]
        w.append(f"| {s} | {L['hip']:.1f} | {c['cheek_r']:.2f} | {L['l_avail']:.1f} | {p['k']:.1f} | {p['d']:.1f} / {p['D']:.2f} / {p['N']:.1f} | {p['od']:.2f} | {p['l0']:.1f} | {p['l_max']:.1f} | {p['spare']:.1f} | "
                 f"{p['f_max']:.1f} | {p['tau_frac'] * 100:.0f} % of UTS (allow {ALLOW_FRAC * 100:.0f} %) | {p['mass_g']:.1f} |")
    w.append("")
    w.append("**Table 12.2: line, spring pocket and adjuster clearances (mm)**")
    w.append("")
    w.append("| Size | Eyelet x (knee frame) | Spring pocket medial edge x | Pocket to femur bar face (mm) | Line to cheek A face (mm) | Adjuster (Ø4) to yoke face / fork arm face (mm) | Line drift, eyelet to idler (mm) | Tilt of the shank line toward the back (°) | Knee to pitch axis (mm) | Free span below the yoke end (mm) |")
    w.append("| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: |")
    for s in SIZES:
        x, L, q = sp[s], sp[s]["layout"], sp[s]["clear"]
        w.append(f"| {s} | {L['x_e']:.2f} | {q['pocket_medial_x']:.2f} | {q['pocket_to_bar_mm']:.2f} | {q['line_to_yoke_mm']:.2f} | {q['adj_to_yoke_mm']:.2f} / {q['adj_to_fork_mm']:.2f} | {L['drift']:+.2f} | {L['alpha_deg']:.1f} | {L['l2']:.2f} | {q['free_span_mm']:.1f} |")
    w.append("")
    w.append("**Table 12.3: width and knee sweep**")
    w.append("")
    w.append("| Size | Spring pocket, medial reach from the leg centre line (mm) | Knee block, same (mm) | Ankle idler, same (mm) | Inner gap between the two legs at the hip width, spring / knee block alone / ankle (mm) | Skin-on gap at the spring (gap − 2 × skin; rule ≥ 0.5 mm) | Shank line to the spring pocket: closest over 0–140° knee (mm) | First contact (° knee) |")
    w.append("| :--- | ---: | ---: | ---: | :--- | ---: | ---: | ---: |")
    for s in SIZES:
        x, q = sp[s], sp[s]["clear"]
        w.append(f"| {s} | {q['pocket_from_centre']:.1f} | {q['knee_medial_from_centre']:.1f} | {q['ankle_medial_from_centre']:.1f} | {q['inner_gap_spring']:.1f} / {q['inner_gap_knee']:.1f} / {q['inner_gap_ankle']:.1f} | {q['skin_on_gap_spring']:.1f} {'OK' if q['skin_on_gap_spring'] >= SKIN_CLEAR - 1e-9 else 'INTERFERES'} | {x['sweep_min_0_140']:.1f} | {x['sweep_touch_deg'] if x['sweep_touch_deg'] is not None else 'none to 180'} |")
    w.append("")
    # knee effect and ankle RMS per size
    w.append("**Table 12.4: knee torque, line length and AK45 thermal**")
    w.append("")
    w.append("| Size | Line tension at stance T0 (N) | Knee torque from the line per mm of offset (N·m/mm) | Offset +2 mm: knee torque (N·m, extends) / extra tension at 140° (N) / extra ankle moment (N·m) | Offset −2 mm: knee torque / tension change at 140° | Winding temperature rise change, one-leg hold (K): offset +2 / −2 mm |")
    w.append("| :--- | ---: | ---: | :--- | :--- | :--- |")
    for s in SIZES:
        x = sp[s]
        t0 = x["ext"]["spring"]["T0_n"]
        a, b = x["knee"][2.0], x["knee"][-2.0]
        w.append(f"| {s} | {t0:.2f} | {t0 / 1000:.4f} | {a['M_nm']:.3f} / +{a['dT140']:.1f} / +{a['dT140'] * T.RA_MM / 1000:.3f} | {b['M_nm']:+.3f} / {b['dT140']:.1f} | "
                 f"{a['holds']['one-leg hold']:+.1f} / {b['holds']['one-leg hold']:+.1f} |")
    w.append("")
    w.append("**Table 12.5: ankle RMS, knee RMS and friction margin (MuJoCo ESTIMATES)**")
    w.append("")
    w.append("| Size | Rate (N/mm) | Slack above (° plantar) | Tension at the 50° stop (N) | Ankle pitch continuous RMS before → after (N·m; bar 1.05) | After, offset +2 / −2 mm | Knee RMS, worst sustained case (N·m): 0 / +2 / −2 mm | Stand sway at +2 / −2 mm (mm/s; bar 4.54) | Spring moment that can be lost before the bar (% of M0) | Eyelet friction loss at the stance knee, μ 0.2 (% of T, ESTIMATE) |")
    w.append("| :--- | ---: | ---: | ---: | :--- | :--- | :--- | :--- | ---: | ---: |")
    for s in SIZES:
        x = sp[s]
        p = x["ext"]["spring"]
        row = {}
        for rk in (0.0, 2.0, -2.0):
            v = variant_for(s, rk)
            st, ol, ws = R[(s, v, "stand")], R[(s, v, "oneleg")], R[(s, v, "wshift")]
            row[rk] = (max(st["pitch_rms"], ol["hold_pitch_rms"], ws["pitch_rms"]),
                       max(R[(s, v, c)]["knee_rms_nm"] for c in ("stand", "oneleg", "wshift")), st["sway_mm_s"])
        base = T.sustained(R, s, "base")["cont"]
        w.append(f"| {s} | {x['k']:.1f} | {p['slack_above_deg']:.1f} | {p['T_plantar_stop_n']:.2f} | {base:.2f} → **{row[0.0][0]:.2f}** | {row[2.0][0]:.2f} / {row[-2.0][0]:.2f} | "
                 f"{row[0.0][1]:.2f} / {row[2.0][1]:.2f} / {row[-2.0][1]:.2f} | {row[2.0][2]:.2f} / {row[-2.0][2]:.2f} | "
                 f"{(T.BAR - row[0.0][0]) / p['M0_nm'] * 100:.0f} | {(1 - math.exp(-MU * math.radians(STANCE_KNEE_DEG + x['layout']['alpha_deg']))) * 100:.1f} |")
    return "\n".join(w)


variant_for = T.thigh_variant


def params_block():
    sp = spec()
    return {
        "_doc": "docs/mechanical/TOE_TENDON_REDESIGN.md section 12. Thigh mount: spring on the medial face of the thigh, line through an eyelet on the knee axis (medial of cheek A), free span down the medial side of the shank to the ankle idler. Spring numbers are a GENERIC spec (ESTIMATES); the part pick is the fabricator's.",
        "rule_rate": f"largest rate in 0.1 N/mm steps, cap {T.KS} N/mm, leaving {T.T_PLANT_MIN} N at the 50 deg plantar stop",
        "layout_mm": {"eyelet_post_from_yoke_face": POST, "eyelet_post_from_yoke_face_by_size": POST_SIZE, "clearance_hip_end": C_HIP, "anchor": ANCHOR_LEN, "clearance_knee_end": C_KNEE,
                      "spring_margin": MARGIN, "adjuster_envelope": [ADJ_D, ADJ_L], "trim_mm": TRIM_MM},
        "rk_mm": {"bound_for_sizing_and_sim": RK_BOUND, "expected_range": list(RK_DESIGN)},
        "sizes": {s: {"ks_N_per_mm": sp[s]["k"], "T0_N": round(sp[s]["ext"]["spring"]["T0_n"], 3),
                      "spring": {k: round(v, 3) if isinstance(v, float) else v for k, v in sp[s]["spring"].items()
                                 if k in ("d", "D", "N", "od", "l0", "l_max", "spare", "f_max", "tau_frac", "mass_g", "fits")},
                      "stack_available_mm": round(sp[s]["layout"]["l_avail"], 2), "eyelet_x_mm": round(sp[s]["layout"]["x_e"], 2),
                      "slack_above_deg": round(sp[s]["ext"]["spring"]["slack_above_deg"], 2),
                      "T_plantar_stop_N": round(sp[s]["ext"]["spring"]["T_plantar_stop_n"], 2)} for s in SIZES},
    }


# ---- opt-in CAD re-measurement ----
def measure():
    import subprocess
    import tempfile
    import trimesh
    cad = os.path.join(HERE, "..", "cad")
    out = {}
    with tempfile.TemporaryDirectory() as d:
        for s in SIZES:
            res = {}
            for part in ("yoke", "femur"):
                f = os.path.join(d, f"{part}_{s}.stl")
                subprocess.run(["openscad", "-D", f'variant="{s}"', "-D", f'part="{part}"', "-o", f, os.path.join(cad, "ak45_knee.scad")], check=True, capture_output=True)
                res[part] = trimesh.load(f).vertices
            y, fm = res["yoke"], res["femur"]
            hip = -100.0 * S_OF[s]
            seg = fm[(fm[:, 1] < -55) & (fm[:, 1] > hip + 5)]
            fx0 = float(seg[:, 0].min())
            med = y[y[:, 0] < fx0 - 0.3]
            out[s] = dict(fx0=round(fx0, 2), yoke_xmin=round(float(y[:, 0].min()), 2), cheek_r=round(float(-med[:, 1].min()), 2),
                          yoke_dist=round(float(y[:, 1].max()), 2))
    return out


def main():
    import json
    if len(sys.argv) > 1 and sys.argv[1] == "measure":
        print(json.dumps(measure(), indent=1))
    else:
        print(json.dumps(spec(), indent=1, default=float))


if __name__ == "__main__":
    main()
