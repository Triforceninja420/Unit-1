"""Actuator sizing re-run at a literal 1.2 and 1.4 m/s (Craig, 2026-12-11 4:06 PM PT: "Re-run the actuator sizing tables at a literal
1.4 m/s now that the walk target moved"; flag E78 closed in walk pass 8, OPEN_FLAGS B23(g)).

Report: docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md (its tables sit between the GENERATED markers and are written by this script).

What it does. sim/walk_speed_requirements.py sizes the normal walk by dynamic similarity: a human 1.40 m/s walk scaled by sqrt(leg
length), i.e. the E43 robot speed 0.71-0.81 m/s. The target is now the literal 1.2-1.4 m/s at every size. On Unit-1's 0.24-0.31 m legs that
is Froude number v^2/(g l) = 0.47-0.92 and a human-equivalent speed v/sqrt(l_robot/l_human) of 2.07-2.76 m/s, which is between the human
fast walk (1.75) and the run (3.50) data of sim/walk_speed_requirements.py GAITS. No human data set covers that range as one gait, so the
gait is linear in human-equivalent speed between the fast-walk and run entries (the same bridge bom/parallel_ankle_rsu.py uses for the
ankle; ESTIMATE). Below 1.40 human-equivalent the existing normal walk is used, 1.40-1.75 the fast-walk interpolation.

Everything else is the repo's own machinery: W.need() (human peak moment x mass x leg ratio + skin sleeve torque, x 1.2 margin; peak joint
speed from the stride; power), the full silicone body, today's skin-on mass (bom/mass_gaps.py), the 1.25 swing headroom. The ankle uses
bom/parallel_ankle_rsu.py requirement() and sweep() (stairs and sim balance peaks included; the parallel pair's capability per pose).
RMS torque is NOT in the repo's tables: it is estimated here as peak x sqrt(stance duty / 2) (half-sine over the stance; stance duty
0.62 walk -> 0.40 run, textbook values, linear in the gait bridge) and peak / sqrt(2) at the hip pitch (loaded in stance and swing).
ESTIMATE. This pass measures the gap; it changes no part, no locked decision and no controller.

    python3 sim/actuator_sizing_literal.py            # print the tables
    python3 sim/actuator_sizing_literal.py --write    # rewrite the generated block of the report
    python3 sim/actuator_sizing_literal.py --check    # fail if the report's generated block is stale
"""
import math
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _p in (os.path.join(ROOT, "bom"), os.path.join(HERE, "mujoco"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import walk_speed_requirements as W  # noqa: E402
import servos as SV  # noqa: E402

RSU = runpy.run_path(os.path.join(ROOT, "bom", "parallel_ankle_rsu.py"), run_name="rsu_for_actuator_sizing")

REPORT = os.path.join(ROOT, "docs", "optimization", "ACTUATOR_SIZING_1P4_2026-12-11.md")
BEGIN, END = "<!-- BEGIN GENERATED (sim/actuator_sizing_literal.py --write) -->", "<!-- END GENERATED -->"
SIZES = W.SIZES
SPEEDS = (1.2, 1.4)
HEADROOM, MARGIN = W.SWING_HEADROOM, W.DESIGN_MARGIN
STANCE_WALK, STANCE_RUN = 0.62, 0.40     # stance duty of a human walk / run (textbook values; RMS model, ESTIMATE)
JT = ("hip_pitch", "hip_roll", "knee", "ankle_pitch")
JNAME = {"hip_pitch": "Hip pitch", "hip_roll": "Hip roll", "knee": "Knee", "ankle_pitch": "Ankle pitch", "ankle_roll": "Ankle roll"}


def r_ratio(n):
    return W.leg_mm(n) / W.L_H_MM


def human_equiv(n, v):
    return v / math.sqrt(r_ratio(n))


def froude(n, v):
    return v * v / (W.G * W.leg_mm(n) / 1000.0)


def bridge(v_h):
    """Human gait between the fast walk (1.75 m/s) and the run (3.50 m/s) for every joint, linear in speed (ESTIMATE)."""
    fw, rn = W.GAITS["fastwalk"], W.GAITS["run"]
    u = max(0.0, min(1.0, (v_h - fw["v_h"]) / (rn["v_h"] - fw["v_h"])))
    lin = lambda x, y: x + u * (y - x)
    g = dict(label="bridge %.2f m/s human" % v_h, v_h=v_h, u=u, stride_s=lin(fw["stride_s"], rn["stride_s"]),
             M={j: lin(fw["M"][j], rn["M"][j]) for j in W.JOINTS},
             P={j: lin(fw["P"].get(j, 0.0), rn["P"].get(j, 0.0)) for j in W.JOINTS},
             rom={j: (lin(fw["rom"][j][0], rn["rom"][j][0]), lin(fw["rom"][j][1], rn["rom"][j][1])) for j in W.JOINTS})
    g["stance"] = STANCE_WALK + u * (STANCE_RUN - STANCE_WALK)
    return g


def gait_h(v_h):
    """Piecewise human gait by human-equivalent speed: normal walk (<= 1.40), fast-walk interpolation, bridge to the run."""
    if v_h <= W.GAITS["normal"]["v_h"] + 1e-9:
        g = dict(W.GAITS["normal"])
        g["stance"] = STANCE_WALK
        return g
    if v_h <= W.GAITS["fastwalk"]["v_h"] + 1e-9:
        g = W.gait_at("walk", v_h)
        g["stance"] = STANCE_WALK
        return g
    return bridge(v_h)


def gait_robot(n, v):
    return gait_h(human_equiv(n, v))


def old_gait():
    g = dict(W.GAITS["normal"])
    g["stance"] = STANCE_WALK
    return g


def old_speed(n):
    return W.GAITS["normal"]["v_h"] * math.sqrt(r_ratio(n))


def rms_ratio(j, g):
    return math.sqrt(0.5) if j == "hip_pitch" else math.sqrt(g["stance"] / 2.0)


def req(n, g, v=None, m=None):
    """Per-joint requirement at robot mass m (default: today's full-silicone-body mass). Ankle pitch and roll add the repo's stair and
    sim-balance-peak terms (bom/parallel_ankle_rsu.py). Keys per joint: T peak, rms, w peak speed x headroom (rad/s), P W."""
    m = W.mass0(n, "full") if m is None else m
    q = W.need(n, g, m, "full")
    out = {}
    for j in JT:
        T, w = q[j]["T"], HEADROOM * q[j]["w"]
        out[j] = dict(T=T, w=w, P=q[j]["P_cap"], P_meas=q[j]["P_meas"], sleeve=q[j]["sleeve"])
    r = r_ratio(n)
    l_r = W.leg_mm(n) / 1000.0
    pp, rp = RSU["sim_peaks"](n)
    stairs = RSU["PCT"]["pf_ascent"] / 100 * m * W.G * l_r * MARGIN
    roll_h = RSU["PCT"]["inv_max"] / 100 * m * W.G * l_r * MARGIN
    out["ankle_pitch"]["T_walk"] = out["ankle_pitch"]["T"]
    out["ankle_pitch"]["T"] = max(out["ankle_pitch"]["T"], stairs, pp * MARGIN)
    out["ankle_pitch"]["P"] = max(out["ankle_pitch"]["T"] * out["ankle_pitch"]["w"] / 4, out["ankle_pitch"]["P_meas"])
    out["ankle_roll"] = dict(T=max(roll_h, rp * MARGIN), w=None, P=None, P_meas=0.0, sleeve=0.0)
    for j, d in out.items():
        d["rms"] = d["T"] * rms_ratio(j if j != "ankle_roll" else "ankle_pitch", g)
    return out


# ---- available actuators (datasheet numbers carried in the repo) -----------------------------------------------------------
def servo_av(key, label):
    s = SV.SERVOS[key]
    return dict(label=label, T=s["stall_nm"], w=s["noload_rpm"] * 2 * math.pi / 60, cont=s["cont_nm"], mass_g=s["mass_g"])


def actuators(n):
    """{joint: [available options]}; each option has T (peak, N m), w (no-load rad/s), cont (continuous / rated N m), mass_g."""
    ak = servo_av("AK45-10", "AK45-10")
    sts = servo_av("STS3250", "STS3250 (12 V figures)")
    ser = RSU["SERIAL"]
    out = {
        "hip_pitch": [servo_av("MX-64AT", "MX-64AT (BOM)"), dict(ak, label="AK45-10 (as in the walk sim)")],
        "hip_roll": [servo_av("XM540-W270-T", "XM540-W270-T (BOM)"), dict(ak, label="AK45-10 (as in the walk sim)")],
        "knee": [ak],
        "ankle_pitch": [dict(label="STS3250 + 2.5:1 stage (interim)", T=ser["pitch_peak"], w=ser["pitch_w0"], cont=ser["pitch_cont"],
                             mass_g=sts["mass_g"] + W.ankle_stage_g(n))],
        "ankle_roll": [dict(label="STS3250 direct (interim)", T=ser["roll_peak"], w=ser["roll_w0"], cont=ser["roll_cont"], mass_g=sts["mass_g"])],
    }
    a = RSU["ACT"]["J6248P"]
    rc, sw = RSU["size_crank"](n, "J6248P")
    out["ankle_pitch"].append(dict(label="2 x DM-J6248P RSU (target)", T=a["peak"] * sw["kp"], w=a["w0"] * sw["vp"],
                                   cont=a["rated"] * sw["kp"], mass_g=2 * a["mass_g"], rc=rc))
    out["ankle_roll"].append(dict(label="2 x DM-J6248P RSU (target)", T=a["peak"] * sw["kr"], w=a["w0"] * sw["vr"],
                                  cont=a["rated"] * sw["kr"], mass_g=2 * a["mass_g"], rc=rc))
    return out


def factors(q, a):
    """Required / available per metric; shortfall = the largest (>1 means the actuator cannot do it)."""
    f = dict(T=q["T"] / a["T"], rms=q["rms"] / a["cont"] if a.get("cont") else None)
    if q["w"] is not None:
        f["w"] = q["w"] / a["w"]
        f["P"] = q["P"] / (a["T"] * a["w"] / 4)
    gov = max((k for k in ("T", "w", "P") if k in f), key=lambda k: f[k])
    f["short"], f["gov"] = f[gov], gov      # peak torque, speed, power; the RMS factor is reported beside it (its basis is an ESTIMATE)
    return f


GOV = dict(T="peak torque", w="speed", P="power")


def top_speed(n, joint, a):
    """Highest literal robot speed (m/s) at which the actuator still meets peak torque, speed and power at today's mass (bisection above the E43 speed; None if it fails at the E43 speed)."""
    ok = lambda v: factors(req(n, gait_robot(n, v))[joint], a)["short"] <= 1.0 + 1e-9
    if not ok(old_speed(n)):
        return None                     # fails already at the E43 speed
    lo, hi = old_speed(n), 4.0
    if ok(hi):
        return hi
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if ok(mid) else (lo, mid)
    return lo


def moment_case(n, v, u):
    """Gait at literal speed v with the human peak moments and powers of the bridge entry u (0 = fast walk, 1 = run), speeds and stride as in the bridge."""
    g = dict(gait_robot(n, v))
    fw, rn = W.GAITS["fastwalk"], W.GAITS["run"]
    g["M"] = {j: fw["M"][j] + u * (rn["M"][j] - fw["M"][j]) for j in W.JOINTS}
    g["P"] = {j: fw["P"].get(j, 0.0) + u * (rn["P"].get(j, 0.0) - fw["P"].get(j, 0.0)) for j in W.JOINTS}
    return g


def ankle_product():
    """Per-motor peak torque x no-load speed (N m rad/s at 22.2 V) the RSU ankle needs at 1.4 m/s (bom/parallel_ankle_rsu.py need_product,
    from the J6248P solution; ESTIMATE) against the motors in the repo: DM-J6248P (ACT), DM-J8006-2EC V1.1 (Craig 3:55 PM PT, conditional at S and
    HD-S, replaced by the J6248P at 4:21 PM PT; selection-manual figures scaled linearly from 24 V) and the AK45-10."""
    need = RSU["need_product"]()
    k = RSU["V_NOM"] / 24.0 * 2 * math.pi / 60
    j8 = RSU["CATALOGUE"]["DM-J8006-2EC V1.1"]
    ak = SV.SERVOS["AK45-10"]
    avail = {"DM-J6248P-2EC": RSU["ACT"]["J6248P"]["peak"] * RSU["ACT"]["J6248P"]["w0"], "DM-J8006-2EC V1.1": j8[1] * j8[2] * k,
             "AK45-10": ak["stall_nm"] * ak["noload_rpm"] * 2 * math.pi / 60}
    return need, avail


def build():
    o = dict(sizes={})
    for n in SIZES:
        m = W.mass0(n, "full")
        e = dict(m=m, leg=W.leg_mm(n), old_v=old_speed(n), old=req(n, old_gait()), new={}, fr={}, vh={}, av=actuators(n), fac={}, top={}, it={})
        for v in SPEEDS:
            g = gait_robot(n, v)
            e["new"][v], e["fr"][v], e["vh"][v] = req(n, g), froude(n, v), human_equiv(n, v)
            e["it"][v] = W.iterate(n, g)
            e["it"][v]["min_class"] = W.min_density(n, g)
            e["fac"][v] = {j: [factors(e["new"][v][j], a) for a in e["av"][j]] for j in e["av"]}
        e["it"]["old"] = W.iterate(n, old_gait())
        e["fac"]["old"] = {j: [factors(e["old"][j], a) for a in e["av"][j]] for j in e["av"]}
        e["top"] = {j: [top_speed(n, j, a) for a in e["av"][j]] for j in e["av"]}
        e["sens"] = {}
        for j in ("hip_pitch", "hip_roll", "knee"):
            a = e["av"][j][-1]       # AK45-10 in every case
            row = []
            for u in (0.0, None, 1.0):
                q = e["new"][1.4][j] if u is None else req(n, moment_case(n, 1.4, u))[j]
                row.append((q["T"], factors(q, a)))
            e["sens"][j] = row
        o["sizes"][n] = e
    return o


def f2(x):
    return "-" if x is None else ("%.2f" % x)


def md(o):
    L, A = [], None
    A = L.append
    A("**0. Summary: shortfall factor (old E43 walk -> literal 1.2 -> literal 1.4 m/s) per joint, actuator and size.** Shortfall = the largest of the required / available factors for peak torque, speed and power; above 1.00 the actuator cannot do it. RMS and the detail are in tables 3 and 4.")
    A("")
    A("| Joint / actuator | " + " | ".join(SIZES) + " |")
    A("|---|" + "---|" * len(SIZES))
    e0 = o["sizes"][SIZES[0]]
    for j in e0["av"]:
        for k, a in enumerate(e0["av"][j]):
            cells = []
            for n in SIZES:
                e = o["sizes"][n]
                cells.append("%.2f -> %.2f -> **%.2f**" % (e["fac"]["old"][j][k]["short"], e["fac"][1.2][j][k]["short"], e["fac"][1.4][j][k]["short"]))
            A("| %s: %s | %s |" % (JNAME[j], a["label"], " | ".join(cells)))
    A("")
    A("**1. Speeds.** Robot speed v, Froude number v^2/(g l), and the human-equivalent speed v/sqrt(l_robot/l_human) the gait data has to cover "
      "(human fast walk 1.75, run 3.50 m/s; the 1.2-1.4 m/s target lands between them). 'Old' is the E43 sizing speed (human 1.40 m/s scaled to the leg).")
    A("")
    A("| Size | Leg mm | Skin-on kg | Old v m/s (E43) | Fr at old | v 1.2: Fr / human-equiv m/s | v 1.4: Fr / human-equiv m/s |")
    A("|---|---|---|---|---|---|---|")
    for n, e in o["sizes"].items():
        A("| %s | %.0f | %.2f | %.2f | %.2f | %.2f / %.2f | %.2f / %.2f |" % (
            n, e["leg"], e["m"], e["old_v"], froude(n, e["old_v"]), e["fr"][1.2], e["vh"][1.2], e["fr"][1.4], e["vh"][1.4]))
    A("")
    A("**2. Before / after: required peak torque N m (x1.2 margin, sleeve included) / peak joint speed x1.25 rad/s / power capability W**, old E43 walk "
      "-> literal 1.2 -> literal 1.4 m/s, today's skin-on mass. Ankle pitch includes the repo's stair and sim balance terms; ankle roll has no speed requirement in the repo (TBD).")
    A("")
    A("| Size | Joint | Old | 1.2 m/s | 1.4 m/s | 1.4 / old (torque, speed, power) |")
    A("|---|---|---|---|---|---|")
    for n, e in o["sizes"].items():
        for j in ("hip_pitch", "hip_roll", "knee", "ankle_pitch", "ankle_roll"):
            def c(q):
                return "%.1f / %s / %s" % (q["T"], "-" if q["w"] is None else "%.1f" % q["w"], "-" if q["P"] is None else "%.0f" % q["P"])
            a, b, d = e["old"][j], e["new"][1.2][j], e["new"][1.4][j]
            rt = "x%.2f, %s, %s" % (d["T"] / a["T"], "-" if d["w"] is None else "x%.2f" % (d["w"] / a["w"]), "-" if d["P"] is None else "x%.2f" % (d["P"] / a["P"]))
            A("| %s | %s | %s | %s | %s | %s |" % (n, JNAME[j], c(a), c(b), c(d), rt))
    for v in (1.4, 1.2):
        A("")
        A("**%s. Required vs available at a literal %.1f m/s.** Each cell is required / available. **Shortfall** = the largest of the peak-torque, speed and power factors "
          "(above 1.00 the actuator cannot do it) and the metric that sets it. The RMS factor (RMS torque / continuous or rated torque) is an ESTIMATE on both sides "
          "(rated figures: AK45-10 and STS3250 rated; MX-64AT and XM540 continuous = 20 %% of stall, ESTIMATE in sim/mujoco/servos.py; DM-J6248P rated x pose factor) and is "
          "reported beside the shortfall, not inside it. Old (E43) shortfall in the last column." % ("3" if v == 1.4 else "4", v))
        A("")
        A("| Size | Joint | Actuator | Peak N m | Speed rad/s | Power W | **Shortfall** (sets it) | RMS factor (ESTIMATE) | Old shortfall |")
        A("|---|---|---|---|---|---|---|---|---|")
        for n, e in o["sizes"].items():
            for j in e["av"]:
                for k, a in enumerate(e["av"][j]):
                    q, f, fo = e["new"][v][j], e["fac"][v][j][k], e["fac"]["old"][j][k]
                    pw = "-" if q["P"] is None else "%.0f / %.0f" % (q["P"], a["T"] * a["w"] / 4)
                    sp = "-" if q["w"] is None else "%.1f / %.1f" % (q["w"], a["w"])
                    A("| %s | %s | %s | %.1f / %.1f | %s | %s | **x%.2f** (%s) | x%.2f (%.1f / %.1f) | x%.2f |" % (
                        n, JNAME[j], a["label"], q["T"], a["T"], sp, pw, f["short"], GOV[f["gov"]], f["rms"], q["rms"], a["cont"], fo["short"]))
    A("")
    A("**5. Best shortfall per size and joint at 1.4 m/s (smallest over the listed actuators), and the highest literal speed (m/s) that actuator still carries "
      "at today's mass (peak torque, speed and power all <= 1.00; bisection above the E43 speed; 'below E43' = it fails even at the old speed).**")
    A("")
    A("| Size | Hip pitch | Hip roll | Knee | Ankle pitch | Ankle roll |")
    A("|---|---|---|---|---|---|")
    for n, e in o["sizes"].items():
        cells = []
        for j in ("hip_pitch", "hip_roll", "knee", "ankle_pitch", "ankle_roll"):
            k = min(range(len(e["av"][j])), key=lambda i: e["fac"][1.4][j][i]["short"])
            tp = e["top"][j][k]
            cells.append("x%.2f %s, top %s" % (e["fac"][1.4][j][k]["short"], e["av"][j][k]["label"].split(" (")[0],
                                               "below E43 (%.2f)" % e["old_v"] if tp is None else (">= 4.00 m/s" if tp >= 4.0 else "%.2f m/s" % tp)))
        A("| %s | %s |" % (n, " | ".join(cells)))
    A("")
    A("**6. Required torque density at 1.4 m/s** (required peak torque / mass of the actuator that is there today, N m per kg; available = datasheet peak / mass). "
      "A drop-in at the same mass needs this much; the lighter the part, the higher the density.")
    A("")
    A("| Size | Joint | Actuator | Required N m/kg | Available N m/kg | Needed / available |")
    A("|---|---|---|---|---|---|")
    for n, e in o["sizes"].items():
        for j in e["av"]:
            for a in e["av"][j]:
                q = e["new"][1.4][j]
                kg = a["mass_g"] / 1000.0
                A("| %s | %s | %s | %.1f | %.1f | x%.2f |" % (n, JNAME[j], a["label"], q["T"] / kg, a["T"] / kg, (q["T"] / kg) / (a["T"] / kg)))
    A("")
    A("**6b. Sensitivity to the gait bridge at 1.4 m/s (ESTIMATE).** The human data has no gait between the fast walk (1.75) and the run (3.50 m/s). Required peak torque N m and "
      "the AK45-10 shortfall (peak torque, speed, power) with the human moments and powers of the fast walk (u = 0, lower bound), of the linear bridge (used above) and of the run (u = 1, upper bound); "
      "stride, range of motion and speeds are the bridge's in all three.")
    A("")
    A("| Size | Joint | u = 0 (fast-walk moments) | Bridge (used) | u = 1 (run moments) |")
    A("|---|---|---|---|---|")
    for n, e in o["sizes"].items():
        for j, row in e["sens"].items():
            A("| %s | %s | " % (n, JNAME[j]) + " | ".join("%.1f N m, x%.2f (%s)" % (t, f["short"], GOV[f["gov"]]) for t, f in row) + " |")
    A("")
    A("**7. Mass budget with the repo's own iteration** (W.iterate: grow the leg actuators of record, frame and pack until the mass converges; class of record = each joint's "
      "stall x no-load / 4 per kg; minimum class = the smallest actuator class specific power W/kg, all four joints, that converges under the 40.82 kg cap). "
      "Design-of-record masses do not change in this pass; this is the mass the requirement would cost.")
    A("")
    A("| Size | Skin-on kg today | Old: converged kg | 1.2 m/s: converged kg (margin to cap) / min class W/kg | 1.4 m/s: converged kg (margin to cap) / min class W/kg |")
    A("|---|---|---|---|---|")
    for n, e in o["sizes"].items():
        def c(it):
            mc = it.get("min_class")
            tail = "" if mc is None and "min_class" in it else ("" if "min_class" not in it else " / %.0f" % mc)
            if not it["converged"]:
                return "diverges" + (" / none under cap" if "min_class" in it and mc is None else "")
            return "%.2f (%+.2f)%s" % (it["m"], it["margin"], tail if mc is not None else (" / none under cap" if "min_class" in it else ""))
        A("| %s | %.2f | %s | %s | %s |" % (n, e["m"], c(e["it"]["old"]), c(e["it"][1.2]), c(e["it"][1.4])))
    need, avail = ankle_product()
    A("")
    A("**8. Parallel ankle: per-motor peak torque x no-load speed at 22.2 V (N m rad/s), needed at 1.4 m/s vs available.** Needed = `need_product()` of "
      "bom/parallel_ankle_rsu.py (the J6248P solution meets the speed corner exactly, so it is the product that solution uses; ESTIMATE). Available = datasheet peak x no-load speed "
      "(DAMIAO 24 V figures scaled linearly to 22.2 V, ESTIMATE; DM-J8006-2EC V1.1 is the conditional S / HD-S pick of 3:55 PM PT, replaced by the J6248P front stack on Craig's 4:21 PM PT call (commit 3476856); shown for reference). Ratio = needed / available (above 1.00 it falls short).")
    A("")
    A("| Size | Needed | " + " | ".join("%s: avail. (needed / avail.)" % k_ for k_ in avail) + " |")
    A("|---|---|" + "---|" * len(avail))
    for n in SIZES:
        A("| %s | %.0f | " % (n, need[n]) + " | ".join("%.0f (x%.2f)" % (v_, need[n] / v_) for v_ in avail.values()) + " |")
    cd = W.class_density()
    A("")
    A("Class specific power of the actuators of record, W/kg: " + ", ".join("%s %.0f" % (JNAME[j], cd[j]) for j in JT) + ".")
    return "\n".join(L)


def render_report(text, block):
    a, b = text.index(BEGIN), text.index(END)
    return text[:a] + BEGIN + "\n\n" + block + "\n\n" + text[b:]


def main(argv):
    block = md(build())
    if "--write" in argv:
        text = open(REPORT, encoding="utf-8").read()
        open(REPORT, "w", encoding="utf-8").write(render_report(text, block))
    if "--check" in argv:
        text = open(REPORT, encoding="utf-8").read()
        if render_report(text, block) != text:
            print("stale: run python3 sim/actuator_sizing_literal.py --write")
            return 1
        print("ok")
        return 0
    print(block)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
