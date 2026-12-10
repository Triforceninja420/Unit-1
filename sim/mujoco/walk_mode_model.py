"""Walk-mode model (Craig, 5:38 AM PT): the generated stock model plus every approved articulation item that is parked for
hardware (docs/DECISIONS.md 2026-12-10 4:05 AM PT), added on top so the stock results stay reproducible.

    python3 walk_mode_model.py --base <folder with unit1_<size>.xml> --out <folder> [--size S]

The base model is build_model.py's (masses from bom final()). Added, each switchable with --skip <item>:
  waist    waist yaw +-45 deg, XM430-W350-T (item 2), at the torso floor
  spine    spine pitch (forward / back only), AK45-10 with a spring assist (item 3); the pod split (item 4): the lower half
           (battery, heavy parts) stays in the pelvis, the upper half (lighter electronics) rides the chest
  hip120   hip flexion range to 120 deg (item 1, with the HIP_RELIEF_120 cuts)
  head80   head yaw +-80 deg (item 5)
  neckroll neck side bend +-30 deg, STS3215 (item 6)
  ankle40  ankle roll axis re-clocked to 40 deg oblique (item 7)
  kneetwist passive +-15 deg knee twist, elastomer / torsion stage (item 8)
  girdle   shoulder girdle per side: MX-64AT elevation + XM430-W350-T protraction (item 10)
Foot option (--foot hybrid, Craig 5:54 AM PT; --foot flat = the current plate): a curved keel sole (heel and forefoot
rockers as cylinders tangent to a flat mid-patch for standing), a wider forefoot, a passive windlass toe (spring hinge at the
toe line whose stiffness rises as the toe dorsiflexes: a linear spring plus a soft range stop), and a silicone skin
(softer sole contact, added thickness and mass). Every hybrid-foot number is an ESTIMATE (thickness and mass TBD).
Finger splay (item 9) is not modelled: the hands are single bodies in the base model (no fingers), so it has no effect here.

Every added mass, the waist height, the spine range, the spine spring and the knee-twist stiffness are ESTIMATES (the
4:05 AM PT entry says mass, torque and fit numbers for these items are not worked); servo torque and speed are copied
from the same servo's entry in the base model's actuator table."""
import argparse, copy, json, math, os
import xml.etree.ElementTree as ET

ITEMS = ("waist", "spine", "hip120", "head80", "neckroll", "ankle40", "kneetwist", "girdle")
# ESTIMATES (kg): servo masses from the part classes already in the repo model where available
EST = dict(
    waist_ring_kg=0.050,          # hollow bearing ring (fabricator's pick, TBD)
    xm430_kg=0.082,               # XM430-W350-T (repo hip-yaw figure, DECISIONS 9:38 PM)
    ak45_kg=0.260,                # AK45-10 motor without the knee block (ESTIMATE)
    mx64_kg=0.126,                # MX-64AT (ESTIMATE)
    sts3215_kg=0.055,             # STS3215 (the base model's neck-servo lump)
    knee_twist_kg=0.020,          # elastomer / torsion stage per knee (ESTIMATE)
    upper_pod_kg=0.398,           # upper pod half: ESP32-S3 + IMU + signal wiring 170, SBC 28, speakers 50, drivers/mounts 150 g
    waist_frac=0.40,              # waist joint at this fraction of the torso height above the hip axis (ESTIMATE)
    spine_range_deg=(-30.0, 30.0),  # forward / back (ESTIMATE; range not set in the 4:05 AM PT entry)
    spine_spring_frac=0.5,        # spring assist carries this share of the upper body's gravity moment per rad (ESTIMATE)
    knee_twist_k_nm_rad=2.0,      # passive twist stiffness (ESTIMATE)
    knee_twist_d=0.05,
    # hybrid foot (ESTIMATES)
    rocker_radius_frac=2.0,       # rocker radius / sole length (heel and forefoot cylinders)
    mid_patch_frac=0.7,           # flat mid-patch length / sole length (0.5-0.6 tipped the S walk with the flat-foot gains)
    forefoot_width_scale=1.25,    # forefoot rocker and toe contact width vs the plate
    windlass_k_nm_rad=1.0,        # toe hinge spring, per toe, at S scale (x s^3); ~9 deg toe bend at half body weight on the toe pads
    windlass_stop_deg=30.0,       # toe dorsiflexion where the soft stop starts (stiffening)
    # silicone foot skin (Jade's call for Craig's review, 6:05 AM PT: human plantar soft tissue, heel pad ~18 mm, forefoot
    # and toe sole ~10 mm, top ~4 mm, at S and x s for the other sizes; thickness TBD)
    heel_pad_mm=18.0,
    fore_pad_mm=10.0,
    top_skin_mm=4.0,
    toe_gap_mm=10.0,              # silicone gage length bridging the toe hinge, at S (ESTIMATE)
    silicone_eta=0.1,             # silicone loss factor (ESTIMATE)
    toe_silicone=True,
    prop_ankle_stop_deg=30.0,     # proposed ankle (Craig adopted 6:31 AM PT, all sizes): dorsiflexion hard stop
    prop_ankle_soft_deg=28.0,     # and the controller's soft limit
    prop_ankle_stage_kg=0.0,      # 0 since f3b18b9: the 374 g pitch stage is in sim/sim_mass.py total_kg() and every model (was 0.374)
    skin_E_mpa=0.2,               # Dragon Skin 10 in stretch (Smooth-On TDS 100 % modulus 22 psi = 0.15 MPa; ESTIMATE 0.2)
    skin_class=None,              # None = the size's paired class from sim/variants.py (S/M/L Standard 3.4 mm, HD-* Heavy 5 mm)
    sleeve="pleated",             # Craig 7:21 AM PT: pleated or slack joint sleeves at hips, knees and ankles ("tight" = plain tube)
    pleat_k_frac=0.1,             # residual stretch stiffness of a pleated / slack sleeve inside its range, share of the tight tube (ESTIMATE)
    ankle_sleeve_k_frac=0.0,      # ankle sleeve after the D9 redraw (36.67 mm wider, lateral): re-patterned slack / pleated, no tight-tube stiffness (Craig's pick)
    skin_fill_share=0.5,          # share of the fill depth that stretches with the sleeve at a joint (ESTIMATE)
    # ball of the foot (Craig 6:12 AM PT)
    ball=True,                    # Craig 7:21 AM PT: ball-of-foot pad + oblique toe hinge adopted (walk-mode default foot)
    ball_over_sole=1.2,           # ball fat pad / forefoot sole thickness: sub-metatarsal ~12 mm vs ~10 mm sole in adults (ESTIMATE)
    ball_radius_mm=8.0,           # convex pad radius at S (ESTIMATE)
    oblique_deg=28.0,             # toe break angle from transverse; human metatarsal break ~62 deg to the foot axis
                                  # (Isman & Inman 1969), i.e. ~28 deg from transverse
    pad_scale=1.0,                # thickness multiplier (the 6:06 AM PT sweep: 0, 0.5, 1, 1.5, 2)
    silicone_g_cm3=1.07,          # Dragon Skin 10, specific gravity 1.07 (Smooth-On TDS; b873720)
    silicone_E_mpa=0.4,           # effective compressive modulus of a Shore 10A pad (ESTIMATE; 100 % tensile modulus ~0.15 MPa,
                                  # confined pad stiffer)
    pad_zeta=1.0,                 # pad contact damping ratio (MuJoCo default, critical; silicone loss ESTIMATE TBD)
    pad_alpha=8.0,                # contact time constant x sqrt(N/m) (work/pad_calib.py; see hybrid_foot)
    ankle_oblique_deg=40.0,
    elbow_gap_kg=0.039,           # STS3250-class elbows: bom/mass_gaps.py gap line (+39.0 g per robot), not yet in sim/sim_mass.py's total;
                                  # added here at the elbow servos until the mass model carries it (set 0 then)
)


def _f(s):
    return [float(x) for x in s.split()]


def _s(v):
    return " ".join(f"{x:.6g}" for x in v)


def _box(name, size, pos, mass):
    return ET.Element("geom", dict(name=name, type="box", size=_s(size), pos=_s(pos), mass=f"{mass:.6g}", contype="0",
                                   conaffinity="0", group="3", rgba="0.2 0.8 0.4 0.3"))


def hybrid_foot(root, meta, added_kg):
    """Hybrid foot. The plate box stays as the controller's foot reference (no contact) and reaches down to the new sole
    plane. The sole is two silicone pads (heel, forefoot) carrying the curved keel (a flat mid-patch half and a rocker
    cylinder each). Pad compliance is a soft MuJoCo contact on the pad geoms (direct solref): stiffness K = E A / t per
    pad (E, t ESTIMATES) mapped to the contact time constant pad_alpha / sqrt(K) (pad_alpha calibrated so the standing
    sink matches the pad springs' static sink, work/pad_calib.py), damping ratio pad_zeta; a rigid inner sole 60 % of the pad thickness up
    is the bottom-out. The forefoot pad sits on a resin keel spacer (heel - forefoot thickness) so the sole stays level.
    Toes: passive windlass hinge, toe pads extended to the sole plane with the forefoot pad's softness.
    pad_scale = 0: the rigid keel, no silicone."""
    sc = meta["s"]
    f = EST["pad_scale"]
    base = FOOT_SKIN_MM[meta["size"]]
    th, tf, tt = (x / 1000.0 * f for x in base)
    rho = EST["silicone_g_cm3"] * 1000.0
    E = EST["silicone_E_mpa"] * 1e6
    alpha = EST["pad_alpha"]
    bodies = {b.get("name"): b for b in root.iter("body")}
    vol = 0.0
    pads = {}
    for s in "LR":
        fb = bodies[f"{s}_foot"]
        col = next(g for g in fb.findall("geom") if g.get("name") == f"{s}_foot_col0")
        a, w, h = _f(col.get("size"))
        ps = _f(col.get("pos"))
        cx, zb = ps[0], ps[2] - h
        col.set("contype", "0")
        col.set("conaffinity", "0")
        col.set("size", _s([a, w, h + th / 2]))
        col.set("pos", _s([ps[0], ps[1], ps[2] - th / 2]))
        L = 2 * a
        mid = EST["mid_patch_frac"] * L
        R = EST["rocker_radius_frac"] * L
        wf = w * EST["forefoot_width_scale"]
        zbot = zb - th
        sr_fore = None
        for nm, x0, x1, ww, t, sgn in (("heel", cx - a, cx, w, th, -1), ("fore", cx, cx + a, wf, tf, 1)):
            A = (x1 - x0) * 2 * ww
            xm = cx + sgn * mid / 2
            hb = max(th, 0.001) / 2
            kw = {}
            if t > 0:
                K = E * A / t
                kc = alpha / math.sqrt(K)          # MuJoCo contact time constant, s (stiffness ~ 1 / timeconst^2)
                bc = EST["pad_zeta"]               # MuJoCo contact damping ratio
                kw = dict(solref=_s([kc, bc]))
                if nm == "fore":
                    sr_fore = (kc, bc, A)
                pads[nm] = dict(K_n_per_m=round(K, 1), t_mm=round(t * 1000, 2), area_cm2=round(A * 1e4, 2), contact_timeconst_s=round(kc, 5), contact_dampratio=bc)
                vol += A * t
                fb.append(_box(f"{s}_{nm}pad_m0", [(x1 - x0) / 2, ww, t / 2], [(x0 + x1) / 2, 0, zbot + t / 2], rho * A * t))
                # bottom-out: rigid inner sole 60 % of the pad thickness above the pad's free surface
                fb.append(ET.Element("geom", dict(name=f"{s}_sole_{nm}_bottom", type="box", size=_s([(x1 - x0) / 2 * 0.9, ww * 0.9, 0.0005]),
                                                  pos=_s([(x0 + x1) / 2, 0, zbot + 0.6 * t + 0.0005]), mass="1e-6")))
            fb.append(ET.Element("geom", dict(name=f"{s}_sole_{nm}mid", type="box", size=_s([mid / 4, ww, hb]),
                                              pos=_s([cx + sgn * mid / 4, 0, zbot + hb]), mass="1e-6", **kw)))
            if nm == "fore" and EST.get("ball"):
                continue           # the ball pad below takes the forefoot contact at the toe-hinge line
            fb.append(ET.Element("geom", dict(name=f"{s}_sole_{nm}", type="cylinder", size=_s([R, ww]),
                                              pos=_s([xm, 0, zbot + R]), quat="0.707107 0.707107 0 0", mass="1e-6", **kw)))
        # oblique toe break (Craig 6:12 AM PT): hinge line angled from transverse by oblique_deg, forward on the big-toe
        # (medial) side. Medial = toward the body midline (foot frame -y on the left foot, +y on the right).
        th_ob = math.radians(EST.get("oblique_deg", 0.0))
        med = -1.0 if s == "L" else 1.0
        tys = [_f(bodies[f"{s}_toe{t_}"].get("pos"))[1] for t_ in range(1, 6)]
        y_med = max(tys, key=lambda y: med * y)
        mtp_x = _f(bodies[f"{s}_toe1"].get("pos"))[0]
        def hinge_x(y):
            return mtp_x - math.tan(th_ob) * abs(y - y_med)
        if EST.get("ball"):
            # ball of the foot: a convex metatarsal-head pad along the hinge line, its own (thicker) fat pad
            tb_ = EST["ball_over_sole"] * base[1] / 1000.0 * f
            rb = EST["ball_radius_mm"] / 1000.0 * sc
            y_lat = min(tys, key=lambda y: med * y)
            yc = 0.0
            xc_ = hinge_x(yc) - 0.5 * rb
            half = wf / math.cos(th_ob)
            ang = -med * th_ob         # rotate the capsule (axis along y) about z to follow the hinge line
            q = [math.cos(ang / 2), 0, 0, math.sin(ang / 2)]
            # capsule axis is z: first turn it to y (about x by 90 deg), then about z by ang
            qx = [0.707107, 0.707107, 0, 0]
            qq = [q[0] * qx[0] - q[3] * qx[3], q[0] * qx[1] - q[3] * qx[2], q[0] * qx[2] + q[3] * qx[1], q[0] * qx[3] + q[3] * qx[0]]
            kw = {}
            if tb_ > 0:
                Ab = 2 * rb * 2 * wf
                Kb = E * Ab / tb_
                kw = dict(solref=_s([alpha / math.sqrt(Kb), EST["pad_zeta"]]))
                pads["ball"] = dict(K_n_per_m=round(Kb, 1), t_mm=round(tb_ * 1000, 2), radius_mm=round(rb * 1000, 2))
                vol += Ab * max(tb_ - tf, 0)
                fb.append(_box(f"{s}_ballpad_m0", [rb, wf, max(tb_ - tf, 1e-4) / 2], [xc_, 0, zbot + rb], rho * Ab * max(tb_ - tf, 0)))
            fb.append(ET.Element("geom", dict(name=f"{s}_sole_ball", type="capsule", size=_s([rb, half - rb if half > rb else 1e-4]),
                                              pos=_s([xc_, 0, zbot + rb]), quat=_s(qq), mass="1e-6", **kw)))
        if th_ob:
            for t_ in range(1, 6):
                tb = bodies[f"{s}_toe{t_}"]
                pp = _f(tb.get("pos"))
                tb.set("pos", _s([hinge_x(pp[1]), pp[1], pp[2]]))
                ax = [-math.sin(th_ob), math.cos(th_ob), 0.0] if s == "L" else [math.sin(th_ob), math.cos(th_ob), 0.0]
                tb.find("joint").set("axis", _s(ax))
        if tt > 0:
            vol += L * 2 * w * tt
            fb.append(_box(f"{s}_topskin_m0", [a, w, tt / 2], [cx, 0, ps[2] + h + tt / 2], rho * L * 2 * w * tt))
        for t_ in range(1, 6):
            tb = bodies[f"{s}_toe{t_}"]
            j = tb.find("joint")
            r = _f(j.get("range"))
            j.set("range", _s([-math.radians(EST["windlass_stop_deg"]), r[1]]))
            j.set("stiffness", f"{EST['windlass_k_nm_rad'] * sc ** 3:.6g}")
            j.set("solreflimit", "0.05 1")      # soft stop: the hinge stiffens past windlass_stop_deg
            for g in tb.findall("geom"):
                if g.get("name", "").endswith("_col0"):
                    gs = _f(g.get("size"))
                    gp = _f(g.get("pos"))
                    g.set("size", _s([gs[0], gs[1] * EST["forefoot_width_scale"], gs[2] + th / 2]))
                    g.set("pos", _s([gp[0], gp[1], gp[2] - th / 2]))
                    if tf > 0 and EST.get("toe_silicone", True):
                        # toe silicone (Craig 6:11 AM PT): top layer on the toe segment, and the wrap's bending
                        # stiffness and damping on the hinge (sole and top layers stretched/compressed across the
                        # hinge: k = E w t d^2 / gap, d = layer mid from the hinge axis; damping from loss factor eta at 2 Hz)
                        wt = 2 * gs[1] * EST["forefoot_width_scale"]
                        tt_ = base[2] / 1000.0 * f
                        gap = EST["toe_gap_mm"] / 1000.0 * sc
                        ks = sum(E * wt * t_l * (gs[2] + t_l / 2) ** 2 / gap for t_l in (tf, tt_))
                        j.set("stiffness", f"{EST['windlass_k_nm_rad'] * sc ** 3 + ks:.6g}")
                        j.set("damping", f"{float(j.get('damping', '0')) + EST['silicone_eta'] * ks / (2 * math.pi * 2.0):.6g}")
                        vol += 2 * gs[0] * wt * tt_
                        tb.append(_box(f"{s}_toe{t_}_topskin_m0", [gs[0], wt / 2, tt_ / 2], [gp[0], gp[1], gp[2] + gs[2] + tt_ / 2], rho * 2 * gs[0] * wt * tt_))
                        pads["toe_silicone_k_nm_rad_per_toe"] = round(ks, 4)
                    if tf > 0 and sr_fore:
                        At = 2 * gs[0] * 2 * gs[1] * EST["forefoot_width_scale"]
                        kc = sr_fore[0] * math.sqrt(sr_fore[2] / At)
                        g.set("solref", _s([kc, sr_fore[1]]))
                        vol += At * tf
                        tb.append(_box(f"{s}_toe{t_}_pad_m0", [gs[0], gs[1] * EST["forefoot_width_scale"], tf / 2],
                                       [gp[0], gp[1], gp[2] - gs[2] - th + tf / 2], rho * At * tf))
    if vol > 0:
        added_kg["silicone foot skin x2 (ESTIMATE)"] = rho * vol
    meta["foot_pads"] = dict(ref_g_per_foot_at_1x=FOOT_SKIN_REF_G[meta["size"]], pad_scale=f, heel_mm=round(th * 1000, 2), fore_mm=round(tf * 1000, 2), top_mm=round(tt * 1000, 2),
                             skin_kg_both_feet=round(rho * vol, 4), pads=pads)
    # passive toes: no servo position control (the windlass spring and the thigh toe spring act alone)
    for a_ in (meta["actuators"] if EST.get("toe_passive", True) else []):
        if "_toe" in a_["joint"]:
            a_["kp"] = 0.0
            a_["kv"] = 0.0


# Foot skin baseline per size (heel, forefoot/toe sole, top) in mm: human plantar soft tissue (heel ~18, sole ~10, top
# 3-5 mm) x robot height / 1740 mm, from the foot-skin decision (b873720 / 10a0722). Reference mass per foot there, g:
# S 19.4, HD-S 24.2, M 29.5, HD-M 35.7, L 42.8, HD 42.8 (this model computes its own from the pad volumes).
FOOT_SKIN_MM = {"S": (4.6, 2.6, 1.0), "HD-S": (5.0, 2.8, 1.1), "M": (5.3, 3.0, 1.2), "HD-M": (5.7, 3.2, 1.3),
                "L": (6.0, 3.4, 1.3), "HD": (6.0, 3.4, 1.3)}
FOOT_SKIN_REF_G = {"S": 19.4, "HD-S": 24.2, "M": 29.5, "HD-M": 35.7, "L": 42.8, "HD": 42.8}
# Full silicone body outer layer per segment: adult subcutaneous fat + skin, mm (ESTIMATE), x robot height / 1740 mm
HUMAN_LAYER_MM = {"trunk": 25.0, "thigh": 20.0, "shank": 10.0, "upper_arm": 15.0, "forearm": 8.0, "hand": 4.0, "head": 6.0}

# full-body skin cases (Craig 6:09 AM PT). Segment map: model skin geom -> segment, human cross-section aspect
# (depth / width, ESTIMATE from adult anthropometry), and whether it gets the human-outline fill.
SKIN_SEG = {"pelvis": ("trunk", 0.70), "thigh": ("thigh", 1.0), "shank": ("shank", 0.9), "ankle": ("shank", 0.9),
            "upper_arm": ("upper_arm", 1.0), "forearm": ("forearm", 0.8), "wrist_a": ("forearm", 0.8),
            "wrist_b": ("forearm", 0.8), "hand": ("hand", 0.4), "head": ("head", 1.15), "foot": ("foot", None), "toe": ("foot", None)}
# joints wrapped by the silicone sleeve, (child segment skin geom stem, bending or torsion)
SKIN_JOINTS = {"hip_pitch": ("thigh", "bend"), "hip_roll": ("thigh", "bend"), "hip_yaw": ("thigh", "twist"),
               "knee": ("shank", "bend"), "ankle_pitch": ("ankle", "bend"), "ankle_roll": ("ankle", "bend"),
               "shoulder_pitch": ("upper_arm", "bend"), "shoulder_roll": ("upper_arm", "bend"), "elbow": ("forearm", "bend"),
               "waist_yaw": ("pelvis", "twist")}


def _skin_geoms(root):
    """The model's area-weighted skin items (build_model.py): the box mass geoms whose mass / surface area is the
    common skin areal density."""
    import collections
    c = collections.Counter()
    L = []
    for g in root.iter("geom"):
        if g.get("mass") and g.get("type") == "box" and "_m" in (g.get("name") or ""):
            sx, sy, sz = (2 * x for x in _f(g.get("size")))
            A = 2 * (sx * sy + sy * sz + sx * sz)
            q = round(float(g.get("mass")) / A, 3)
            c[q] += 1
            L.append((q, g))
    q0 = c.most_common(1)[0][0]
    return [g for q, g in L if q == q0]


PLEATED_JOINTS = ("hip_pitch", "hip_roll", "hip_yaw", "knee", "ankle_pitch", "ankle_roll")   # Craig 7:21 AM PT pick 4


def body_skin(root, meta, mode, added_kg):
    """mode 'bare': the model's skin mass removed; 'current': the model's skin (final(), Dragon Skin 10, class
    thickness) plus its stretch stiffness at the joints; 'full': current skin plus a human-outline silicone fill per
    segment (an ellipse of human depth/width aspect enclosing the segment envelope, minus the envelope) and the
    sleeve stiffness of that thicker layer. Feet: the hybrid foot's pads carry the foot silicone. ESTIMATES."""
    sk = _skin_geoms(root)
    rho = EST["silicone_g_cm3"] * 1000.0
    E = EST["skin_E_mpa"] * 1e6
    t_cls = {"Light": 2.0, "Standard": 3.4, "Heavy": 5.0}[EST.get("skin_class") or ("Heavy" if str(meta.get("size", "")).startswith("HD") else "Standard")] / 1000.0
    skin_kg = sum(float(g.get("mass")) for g in sk)
    info = dict(mode=mode, model_skin_kg=round(skin_kg, 4), layer_mm=round(t_cls * 1000, 1), segments={}, joints={})
    radius = {}
    fill_t = {}
    layer_t = {}
    for g in sk:
        nm = g.get("name")
        stem = next((k for k in SKIN_SEG if (nm.startswith(k) or f"_{k}" in nm)), None)
        seg, asp = SKIN_SEG.get(stem, (None, None))
        hx, hy, hz = _f(g.get("size"))
        d_, w_, ln = sorted([hx, hy])[0], sorted([hx, hy])[1], hz
        if stem == "pelvis":
            d_, w_, ln = hx, hy, hz
        if mode == "bare":
            g.set("mass", "1e-6")
            continue
        r0 = math.sqrt(w_ * d_)
        fill = 0.0
        if mode == "full" and asp:
            A = math.sqrt(w_ ** 2 + (d_ / asp) ** 2)
            B = asp * A
            t_h = HUMAN_LAYER_MM.get(seg, 0.0) / 1000.0 * meta["H_mm"] / 1740.0
            per = math.pi * (3 * (A + B) - math.sqrt((3 * A + B) * (A + 3 * B)))     # Ramanujan
            area = math.pi * A * B - 4 * w_ * d_ + per * t_h
            fill = rho * area * 2 * ln
            layer_t[stem] = t_h
            body = next(b for b in root.iter("body") if g in list(b))
            eq = math.sqrt(math.pi * A * B) / 2      # equal-area square half side
            body.append(_box(f"{nm}_fill", [max(B / A * eq, d_), max(A / B * eq, w_), ln] if hx < hy else [max(A / B * eq, w_), max(B / A * eq, d_), ln],
                             _f(g.get("pos")), fill))
            r0 = math.sqrt(A * B)
            fill_t[stem] = (A - w_ + B - d_) / 2
        radius.setdefault(stem, r0)
        if fill:
            info["segments"][nm] = round(fill, 4)
    if mode != "bare":
        info["fill_kg"] = round(sum(info["segments"].values()), 4)
        if info["fill_kg"]:
            added_kg["full silicone body fill (ESTIMATE)"] = info["fill_kg"]
        # sleeve stiffness across the joints: thin tube of radius r and thickness t bridging a gap of 2r:
        # bending k = E pi r^3 t / (2 r); torsion k = (E/3) 2 pi r^3 t / (2 r); damping c = eta k / (2 pi 1.5 Hz)
        st = meta.get("stance", {})
        rest = {"hip_pitch": st.get("q_hip", 0.0), "knee": st.get("q_knee", 0.0), "ankle_pitch": st.get("q_ankle", 0.0)}
        tend = root.find("tendon")
        if tend is None:
            tend = ET.SubElement(root, "tendon")
        jn = {j.get("name") for j in root.iter("joint")}
        for jj, (stem, kind) in SKIN_JOINTS.items():
            r_ = radius.get(stem)
            if r_ is None:
                continue
            t_ = (max(t_cls, layer_t.get(stem, 0.0)) + EST["skin_fill_share"] * fill_t.get(stem, 0.0)) if mode == "full" else t_cls
            k = (E * math.pi * r_ ** 2 * t_ / 2) if kind == "bend" else (E / 3 * math.pi * r_ ** 2 * t_)
            c = EST["silicone_eta"] * k / (2 * math.pi * 1.5)
            k_tight = k
            pleated = EST.get("sleeve", "tight") == "pleated" and jj in PLEATED_JOINTS
            if pleated:
                fr = EST["ankle_sleeve_k_frac"] if jj.startswith("ankle_") else EST["pleat_k_frac"]
                k, c = k * fr, c * fr
            info["joints"][jj] = dict(k_nm_rad=round(k, 4), c_nms_rad=round(c, 5), t_mm=round(t_ * 1000, 2), r_mm=round(r_ * 1000, 1),
                                      tight_k_nm_rad=round(k_tight, 4), sleeve="pleated" if pleated else "tight")
            for side in ("L_", "R_", ""):
                nmj = side + jj
                if nmj not in jn or (side == "" and jj != "waist_yaw"):
                    continue
                td = ET.SubElement(tend, "fixed", dict(name=f"{nmj}_skin", stiffness=f"{k:.6g}", damping=f"{c:.6g}",
                                                        springlength=f"{rest.get(jj, 0.0):.6g}"))
                ET.SubElement(td, "joint", dict(joint=nmj, coef="1"))
    meta["body_skin"] = info


def proposed_ankle(root, meta, added_kg, geared_xml):
    """Proposed ankle (switchable, for Craig's ankle pick): the 2.5:1 gear stage on the STS3250 (actuator limits, joint
    armature and damping copied from build_model.py --ankle geared), the stage mass set to the ankle study's +374 g per
    robot (half per ankle, at the ankle), and a 30 deg dorsiflexion hard stop with the controller's soft limit at 28 deg."""
    if meta.get("ankle") == "pitch_geared":
        # the base model already is the adopted ankle (build_model.py --ankle pitch_geared: stage in the sim total, 30 deg stop,
        # firmware 28 deg soft limit in meta): nothing to add; this stand-in is kept for older base models only
        meta["proposed_ankle"] = dict(from_base="build_model.py --ankle pitch_geared", soft_deg=-meta.get("ankle_soft_lo_deg", -28.0))
        return
    g_root = ET.parse(geared_xml).getroot()
    g_meta = json.load(open(geared_xml.replace(".xml", ".meta.json")))
    gj = {j.get("name"): j for j in g_root.iter("joint")}
    ga = {a["joint"]: a for a in g_meta["actuators"]}
    bodies = {b.get("name"): b for b in root.iter("body")}
    for j in root.iter("joint"):
        nm = j.get("name", "")
        if nm.endswith("_ankle_pitch") and nm in gj:
            for k in ("armature", "damping", "frictionloss"):
                if gj[nm].get(k) is not None:
                    j.set(k, gj[nm].get(k))
            r = _f(j.get("range"))
            j.set("range", _s([-math.radians(EST["prop_ankle_stop_deg"]), r[1]]))
    gm = {m_.get("joint"): m_ for m_ in g_root.iter("motor")}
    for m_ in root.iter("motor"):
        if (m_.get("joint") or "").endswith("_ankle_pitch") and m_.get("joint") in gm:
            m_.set("ctrlrange", gm[m_.get("joint")].get("ctrlrange"))
    for a in meta["actuators"]:
        if a["joint"].endswith("_ankle_pitch") and a["joint"] in ga:
            for k, v in ga[a["joint"]].items():
                if k != "joint":
                    a[k] = v
    for s in "LR":
        b = bodies.get(f"{s}_ankle") or bodies[f"{s}_foot"]
        b.append(_box(f"{s}_ankle_stage_m0", [0.01, 0.01, 0.01], [0, 0, 0], EST["prop_ankle_stage_kg"] / 2))
    added_kg["proposed ankle 2.5:1 stage (ankle study, per robot)"] = EST["prop_ankle_stage_kg"]
    meta["ankle_soft_lo_deg"] = -EST["prop_ankle_soft_deg"]
    meta["proposed_ankle"] = dict(stop_deg=EST["prop_ankle_stop_deg"], soft_deg=EST["prop_ankle_soft_deg"], stage_kg=EST["prop_ankle_stage_kg"],
                                  stall_nm=ga.get("L_ankle_pitch", {}).get("stall_nm"), noload_rad_s=ga.get("L_ankle_pitch", {}).get("noload_rad_s"))


def elbow_gap(root, meta, added_kg):
    """STS3250-class elbows (Craig 5:42 AM PT pick 4): build_model.py places the STS3250 servo on the upper arm, but the
    sim total stays pinned to sim/sim_mass.py, which does not yet carry the +39 g gap line of bom/mass_gaps.py. Add the
    gap at the elbow servos (half per arm) when the base model already has the STS3250 elbow actuator."""
    if not EST.get("elbow_gap_kg"):
        return
    if not any(a["joint"].endswith("_elbow") and a.get("servo") == "STS3250" for a in meta["actuators"]):
        return
    bodies = {b.get("name"): b for b in root.iter("body")}
    for s in "LR":
        ua, fa = bodies.get(f"{s}_upper_arm"), bodies.get(f"{s}_forearm")
        if ua is None or fa is None:
            continue
        ua.append(_box(f"{s}_elbow_gap_m0", [0.01, 0.01, 0.01], _f(fa.get("pos", "0 0 0")), EST["elbow_gap_kg"] / 2))
    added_kg["STS3250 elbow gap line (bom/mass_gaps.py, not in sim_mass yet)"] = EST["elbow_gap_kg"]


def build(base_xml, out_xml, skip=(), foot="flat", skin=None, ankle_xml=None):
    tree = ET.parse(base_xml)
    root = tree.getroot()
    meta = json.load(open(base_xml.replace(".xml", ".meta.json")))
    acts = meta["actuators"]
    act_of = {a["joint"]: a for a in acts}
    wb = root.find("worldbody")
    pel = wb.find("body[@name='pelvis']")
    bodies = {b.get("name"): b for b in root.iter("body")}
    joints = {j.get("name"): j for j in root.iter("joint")}
    actuator = root.find("actuator")
    added_kg = {}
    new_acts = []

    def add_act(jname, like, servo):
        a = copy.deepcopy(act_of[like])
        a["joint"] = jname
        a["servo"] = servo
        a["group"] = jname
        new_acts.append(a)
        ET.SubElement(actuator, "motor", dict(name=f"{jname}_act", joint=jname, gear="1",
                                             ctrlrange=f"{-a['stall_nm']:.6g} {a['stall_nm']:.6g}"))

    torso_h = meta["torso_height_mm"] / 1000.0
    if "waist" not in skip or "spine" not in skip:
        zw = EST["waist_frac"] * torso_h
        waist = ET.Element("body", dict(name="waist", pos=_s([0, 0, zw])))
        chest = waist
        if "waist" not in skip:
            ET.SubElement(waist, "joint", dict(name="waist_yaw", type="hinge", axis="0 0 1",
                                               range=_s([-math.pi / 4, math.pi / 4]), armature="0.0", damping=joints["L_hip_yaw"].get("damping")))
            waist.append(_box("waist_m0", [0.017, 0.014, 0.017], [0, 0, 0], EST["xm430_kg"] + EST["waist_ring_kg"]))
            added_kg["waist yaw XM430 + ring"] = EST["xm430_kg"] + EST["waist_ring_kg"]
        if "spine" not in skip:
            chest = ET.SubElement(waist, "body", dict(name="chest", pos="0 0 0"))
            sj = ET.SubElement(chest, "joint", dict(name="spine_pitch", type="hinge", axis="0 1 0",
                                                     range=_s([math.radians(v) for v in EST["spine_range_deg"]]),
                                                     armature="0.0", damping=joints["L_knee"].get("damping")))
            chest.append(_box("chest_m0", [0.0225, 0.0225, 0.010], [0, 0, 0], EST["ak45_kg"]))
            added_kg["spine pitch AK45-10"] = EST["ak45_kg"]
        # move the upper body under the chest: shoulders, neck / head, the shoulder and neck servo lumps of the pelvis
        for nm in ("L_shoulder_pitch", "R_shoulder_pitch", "neck"):
            b = bodies[nm]
            pel.remove(b)
            p = _f(b.get("pos"))
            b.set("pos", _s([p[0], p[1], p[2] - zw]))
            chest.append(b)
        for g in list(pel.findall("geom")):
            p = _f(g.get("pos", "0 0 0"))
            if g.get("name") in ("pelvis_m1", "pelvis_m3", "pelvis_m4"):
                pel.remove(g)
                g.set("pos", _s([p[0], p[1], p[2] - zw]))
                chest.append(g)
        # pod split: the upper half's electronics ride the chest, taken out of the pelvis's largest lump
        big = max((g for g in pel.findall("geom") if g.get("name", "").startswith("pelvis_m")), key=lambda g: float(g.get("mass")))
        big.set("mass", f"{float(big.get('mass')) - EST['upper_pod_kg']:.6g}")
        chest.append(_box("chest_pod_upper", [0.03, 0.04, 0.02], [0, 0, 0.5 * torso_h], EST["upper_pod_kg"]))
        pel.append(waist)
        if "waist" not in skip:
            add_act("waist_yaw", "L_hip_yaw", "XM430-W350-T")
        if "spine" not in skip:
            add_act("spine_pitch", "L_knee", "AK45-10")
    if "hip120" not in skip:
        for s in "LR":
            r = _f(joints[f"{s}_hip_pitch"].get("range"))
            joints[f"{s}_hip_pitch"].set("range", _s([-math.radians(120.0), r[1]]))
    if "head80" not in skip:
        joints["head_yaw"].set("range", _s([-math.radians(80.0), math.radians(80.0)]))
    if "neckroll" not in skip:
        neck, head = bodies["neck"], bodies["head"]
        neck.remove(head)
        nr = ET.SubElement(neck, "body", dict(name="neck_roll", pos="0 0 0"))
        ET.SubElement(nr, "joint", dict(name="neck_roll", type="hinge", axis="1 0 0", range=_s([-math.pi / 6, math.pi / 6]),
                                        armature="0.0", damping=joints["neck_tilt"].get("damping")))
        nr.append(_box("neck_roll_m0", [0.01425, 0.0116, 0.00605], [0, 0, 0], EST["sts3215_kg"]))
        nr.append(head)
        added_kg["neck roll STS3215"] = EST["sts3215_kg"]
        add_act("neck_roll", "neck_tilt", "STS3215")
    if "ankle40" not in skip:
        a = math.radians(EST["ankle_oblique_deg"])
        for s in "LR":
            joints[f"{s}_ankle_roll"].set("axis", _s([math.cos(a), 0.0, math.sin(a)]))
    if "kneetwist" not in skip:
        for s in "LR":
            sh = bodies[f"{s}_shank"]
            ank = bodies[f"{s}_ankle"]
            sh.remove(ank)
            kt = ET.SubElement(sh, "body", dict(name=f"{s}_knee_twist", pos="0 0 0"))
            ET.SubElement(kt, "joint", dict(name=f"{s}_knee_twist", type="hinge", axis="0 0 1",
                                            range=_s([-math.radians(15), math.radians(15)]), stiffness=f"{EST['knee_twist_k_nm_rad']}",
                                            damping=f"{EST['knee_twist_d']}", armature="0.0"))
            kt.append(_box(f"{s}_knee_twist_m0", [0.015, 0.015, 0.005], [0, 0, 0], EST["knee_twist_kg"]))
            kt.append(ank)
        added_kg["knee twist stages x2"] = 2 * EST["knee_twist_kg"]
    if "girdle" not in skip:
        for s in "LR":
            sp = bodies[f"{s}_shoulder_pitch"]
            parent = next(b for b in root.iter("body") if sp in list(b))
            parent.remove(sp)
            p = _f(sp.get("pos"))
            sg = 1.0 if s == "L" else -1.0
            med = [p[0], p[1] - sg * 0.02, p[2]]
            el = ET.SubElement(parent, "body", dict(name=f"{s}_girdle", pos=_s(med)))
            ET.SubElement(el, "joint", dict(name=f"{s}_shoulder_elev", type="hinge", axis=_s([sg, 0, 0]),
                                            range=_s([-math.radians(10), math.radians(30)]), armature="0.0",
                                            damping=joints["L_shoulder_pitch"].get("damping")))
            el.append(_box(f"{s}_girdle_m0", [0.017, 0.014, 0.017], [0, 0, 0], EST["mx64_kg"]))
            pr = ET.SubElement(el, "body", dict(name=f"{s}_girdle_prot", pos="0 0 0"))
            ET.SubElement(pr, "joint", dict(name=f"{s}_shoulder_prot", type="hinge", axis="0 0 1",
                                            range=_s([-math.radians(20), math.radians(20)]), armature="0.0",
                                            damping=joints["L_hip_yaw"].get("damping")))
            pr.append(_box(f"{s}_girdle_m1", [0.017, 0.014, 0.017], [0, 0, 0], EST["xm430_kg"]))
            sp.set("pos", _s([0, sg * 0.02, 0]))
            pr.append(sp)
            added_kg[f"{s} shoulder girdle MX-64 + XM430"] = EST["mx64_kg"] + EST["xm430_kg"]
        for s in "LR":
            add_act(f"{s}_shoulder_elev", "L_shoulder_pitch", "MX-64AT")
            add_act(f"{s}_shoulder_prot", "L_hip_yaw", "XM430-W350-T")
    meta = copy.deepcopy(meta)
    meta["actuators"] = copy.deepcopy(acts) + new_acts
    if foot == "hybrid":
        hybrid_foot(root, meta, added_kg)
    if skin:
        body_skin(root, meta, skin, added_kg)
    if ankle_xml:
        proposed_ankle(root, meta, added_kg, ankle_xml)
    elbow_gap(root, meta, added_kg)
    meta["walk_mode"] = dict(items=[i for i in ITEMS if i not in skip], foot=foot, added_kg=added_kg,
                             added_total_kg=sum(added_kg.values()), estimates=EST,
                             note="additive walk-mode model (walk_mode_model.py); stock model unchanged")
    os.makedirs(os.path.dirname(out_xml), exist_ok=True)
    os.makedirs(os.path.dirname(out_xml), exist_ok=True)
    tree.write(out_xml)
    if "spine" not in skip:
        # spring assist: carries spine_spring_frac of the upper body's gravity moment per rad about the spine axis
        import mujoco
        m = mujoco.MjModel.from_xml_path(out_xml)
        d = mujoco.MjData(m)
        mujoco.mj_forward(m, d)
        b = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "chest")
        mu = float(m.body_subtreemass[b])
        h = float(d.subtree_com[b][2] - d.xpos[b][2])
        k = EST["spine_spring_frac"] * mu * 9.80665 * h
        for j in root.iter("joint"):
            if j.get("name") == "spine_pitch":
                j.set("stiffness", f"{k:.6g}")
        tree.write(out_xml)
        meta["walk_mode"]["spine_spring_nm_per_rad"] = k
        meta["walk_mode"]["upper_body_kg"] = mu
    json.dump(meta, open(out_xml.replace(".xml", ".meta.json"), "w"), indent=1)
    return meta["walk_mode"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", default=None)
    ap.add_argument("--skip", default="", help="comma list of items to leave out, or 'all'")
    ap.add_argument("--foot", default="flat", choices=["flat", "hybrid"])
    a = ap.parse_args()
    for s in ([a.size] if a.size else ["S", "HD-S", "M", "HD-M", "L", "HD"]):
        x = os.path.join(a.base, f"unit1_{s}.xml")
        if os.path.exists(x):
            sk = ITEMS if a.skip == "all" else tuple(t for t in a.skip.split(",") if t)
            print(s, build(x, os.path.join(a.out, f"unit1_{s}.xml"), sk, a.foot)["added_kg"])
