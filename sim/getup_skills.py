"""Get-up skill set, quasi-static torque screen per size (docs/sim/GETUP_SKILLS.md; walk pass 8, Craig 4:44 PM PT Dec 11 2026).

Paper ESTIMATES only: hand calculations from the committed sizing data, no sim run, nothing trained or tuned. No held-out set (HOLD, FRESH,
FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10) is read or used here.

Method (all ESTIMATE; same method as docs/sim/FALL_RECOVERY.md section 5.3, so the knee numbers match its table):
  * Mass, thigh = shin and arm lengths: the sim values of FALL_RECOVERY.md section 2 (full silicone body).
  * Body split (human-proportion ESTIMATE): upper body incl. head and arms 0.64 of the mass, each leg 0.18. Trunk-plus-head height 211 s mm
    (449 s mm tall minus 238 s mm leg), upper-body CoM 0.40 of that above the hip. Hand length 87 s mm.
  * Knee, feet loaded: each leg carries share w of the weight W = m g; knee torque = w W L sin(phi/2) (hips over the ankles, vertical ground
    reaction, L = thigh = shin). A seat of height h puts the hips at h, so phi = 2 acos(h / 2L).
  * Kneel-up (hips rising over knees on the pad): per knee 0.5 (0.82 W) L sin(psi), psi = thigh angle from vertical at the critical point.
  * Hip pitch: upper-body weight not carried by the hands, times the heaviest hip's share, times the CoM offset d sin(trunk lean); a swing leg
    adds 0.13 W L about its own hip (thigh and shank at 0.10 / 0.08 of W, thigh horizontal, shank hanging).
  * Hip roll: leg share x W x lateral offset between hip and support point.
  * Ankle (J6248P RSU, worst pose, docs/mechanical/PARALLEL_ANKLE_RSU.md section 16): pitch = leg share x W x 27 s mm (CoM half-way along the
    forward foot span, 0.8 x 0.152 H = 54 s mm); roll = leg share x W x 15 s mm (25 s mm single support).
  * Hands: per-hand vertical load F = hand share x W / hands. Arm type sets the levers (shoulder, elbow) as a fraction of the arm reach
    R = upper arm + forearm and of the forearm: strut (0.15 R, 0.10 Lf), mid (0.30 R, 0.30 Lf), bent (0.50 R, 0.50 Lf). Wrist flex torque =
    F x 0.10 x hand length (palm-heel contact, load line near the wrist axis).
  * Limits: AK45-10 knee 7.0 N.m peak; hip pitch MX-64AT 5.72 stall; hip roll XM540-W270-T 10.27 stall; shoulder MX-64AT 5.72; elbow STS3250
    4.90; wrist STS3032 0.44 stall (0.15 rated); ankle = per-size J6248P worst-pose pitch / roll.
  * Rating: r = worst need / limit. r <= 0.85 feasible; r <= 1.0 marginal (tight); r > 1.0 on a rise stage is marginal only if the knee work
    check passes (E_need <= E_avail, momentum route, unverified), otherwise infeasible; r > 1.0 elsewhere is infeasible.

    python3 sim/getup_skills.py            # print the tables
    python3 sim/getup_skills.py --write    # rewrite the generated block of docs/sim/GETUP_SKILLS.md
    python3 sim/getup_skills.py --check    # fail if that block is stale
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DOC = os.path.join(ROOT, "docs", "sim", "GETUP_SKILLS.md")
BEGIN, END = "<!-- BEGIN GENERATED (sim/getup_skills.py --write) -->", "<!-- END GENERATED -->"

G = 9.81
# mass sensitivity: skin-on today (PARALLEL_ANKLE_RSU.md section 4) and fully sized at 1.4 m/s (MASS_GAPS.md, Craig 4:41 PM PT), kg
MASS_TODAY = {"S": 17.88, "HD-S": 19.34, "M": 19.97, "HD-M": 22.34, "L": 22.32, "HD": 23.79}
MASS_SIZED = {"S": 29.02, "HD-S": 31.38, "M": 31.44, "HD-M": 35.31, "L": 34.21, "HD": 37.14}
KNEE_2030 = {"S": 11.8, "HD-S": 12.9, "M": 13.4, "HD-M": 15.1, "L": 15.1, "HD": 16.2}   # MASTER_SPEC.md section 9, peak N m at 1.4 m/s walk
# size: (scale s, sim mass kg, thigh = shin mm, upper arm mm, forearm mm); FALL_RECOVERY.md section 2
SIZES = {
    "S": (1.000, 15.52, 110, 110, 146),
    "HD-S": (1.075, 17.57, 118, 118, 155),
    "M": (1.150, 17.64, 126, 126, 154),
    "HD-M": (1.225, 20.45, 135, 135, 162),
    "L": (1.300, 20.43, 143, 143, 161),
    "HD": (1.300, 21.84, 143, 143, 166),
}
ORDER = list(SIZES)
# Craig 4:28 PM PT Dec 11 (momentum rise at every size except S) and 5:04 PM PT (extension to HD-S approved): the momentum rise covers HD-S, M,
# HD-M, L and HD. S needs a route without momentum: a stage over the actuator limit gets no rise-work credit there, and skill 2 is not an edge
# of its graph. HD-S is marginal (7.2 N m needed against the 7.0 N m knee peak); the pike rise (4d) and the assisted rise are its backup routes.
MOMENTUM = ("HD-S", "M", "HD-M", "L", "HD")
UB, LEGM = 0.64, 0.18
KNEE_PEAK, HIP_PITCH, HIP_ROLL, SHOULDER, ELBOW, WRIST = 7.0, 5.72, 10.27, 5.72, 4.90, 0.44
WRIST_RATED, KNEE_RATED, GRIP_CONT, GRIP_PIN = 0.15, 2.5, 41.0, 78.0
# J6248P RSU worst-pose joint torque, PARALLEL_ANKLE_RSU.md section 16 (S and HD-S are the fall-back J6248P rows)
ANK_PITCH = {"S": 40.7, "HD-S": 44.7, "M": 51.2, "HD-M": 56.7, "L": 55.5, "HD": 56.5}
ANK_ROLL = {"S": 27.0, "HD-S": 28.9, "M": 29.3, "HD-M": 31.0, "L": 39.1, "HD": 38.1}
ARM = {"strut": (0.15, 0.10), "mid": (0.30, 0.30), "bent": (0.50, 0.50)}
FEAS, MARG = 0.85, 1.0
ROM_T = 0.6          # s, rise time used for the knee work check
KNEE_W0 = 14.5       # rad/s no-load, AK45-10 at 22.2 V


def geo(n):
    s, m, L, la, lf = SIZES[n]
    return dict(s=s, m=m, W=m * G, L=L / 1000.0, la=la / 1000.0, lf=lf / 1000.0, R=(la + lf) / 1000.0,
                d=0.40 * 0.211 * s, hand=0.087 * s, xc=0.027 * s, yc=0.015 * s, yc1=0.025 * s, hipw=0.0429 * s)


def seat_phi(n, h_over_L):
    return math.degrees(2 * math.acos(min(1.0, h_over_L / 2.0)))


# arm types: (shoulder lever / R, elbow lever / forearm). "prop" = forearm on the floor, upper arm near vertical: wrist unloaded.
ARM["prop"] = (0.15, 0.50)
HIP_W0 = 6.6         # rad/s no-load, MX-64AT (63 rpm, sim/mujoco/servos.py)


def stage_needs(n, st):
    """Joint torques (N m) and per-hand load (N) for one stage dict."""
    g = geo(n)
    W, L = g["W"], g["L"]
    out = dict(knee=0.0, hip_pitch=0.0, hip_roll=0.0, ankle_pitch=0.0, ankle_roll=0.0, shoulder=0.0, elbow=0.0, wrist=0.0, hand_N=0.0)
    legs = st.get("legs", [])                                   # [(share of W, knee flexion deg)]
    for w, phi in legs:
        out["knee"] = max(out["knee"], w * W * L * math.sin(math.radians(phi) / 2))
        out["ankle_pitch"] = max(out["ankle_pitch"], w * W * g["xc"])
        out["ankle_roll"] = max(out["ankle_roll"], w * W * (g["yc1"] if len(legs) == 1 else g["yc"]))
    if "kneelup" in st:
        out["knee"] = max(out["knee"], 0.5 * 0.82 * W * L * math.sin(math.radians(st["kneelup"])))
    fh, nh = st.get("hands", (0.0, 2))
    if st.get("hip", True):
        hp = UB * W * (1 - fh) * st.get("hs", 0.5) * g["d"] * math.sin(math.radians(st.get("lean", 45)))
        out["hip_roll" if st.get("lean_roll") else "hip_pitch"] = hp
    if st.get("swing"):
        out["hip_pitch"] = max(out["hip_pitch"], 0.13 * W * L)
    if st.get("ry"):
        out["hip_roll"] = max(out["hip_roll"], st["ry"][0] * W * st["ry"][1] * g["hipw"])
    if fh > 0:
        F = fh * W / nh
        ls, le = ARM[st.get("arm", "mid")]
        out["hand_N"] = F
        out["shoulder"] = F * ls * g["R"]
        out["elbow"] = F * le * g["lf"]
        out["wrist"] = 0.0 if st.get("contact") == "forearm" else F * 0.10 * g["hand"]
    return out


def ratios(n, need):
    return {"knee": need["knee"] / KNEE_PEAK, "hip_pitch": need["hip_pitch"] / HIP_PITCH, "hip_roll": need["hip_roll"] / HIP_ROLL,
            "ankle_pitch": need["ankle_pitch"] / ANK_PITCH[n], "ankle_roll": need["ankle_roll"] / ANK_ROLL[n],
            "shoulder": need["shoulder"] / SHOULDER, "elbow": need["elbow"] / ELBOW, "wrist": need["wrist"] / WRIST}


def work_avail(st):
    """Knee + hip-pitch work (J) of the working legs over the rise, constant speed over ROM_T seconds (ESTIMATE)."""
    legs = st["legs"]
    phi = math.radians(legs[0][1])
    wk = phi / ROM_T
    knee = KNEE_PEAK * max(0.0, 1 - wk / KNEE_W0) * phi
    dh = math.radians(st.get("lean", 45) + legs[0][1] / 2.0)
    wh = dh / ROM_T
    hip = HIP_PITCH * max(0.0, 1 - wh / HIP_W0) * dh
    return len(legs) * knee, len(legs) * hip


def energy_need(n, share, phi_deg):
    g = geo(n)
    return share * g["W"] * 2 * g["L"] * (1 - math.cos(math.radians(phi_deg) / 2))


def seat_stage(n, hL, fh):
    return dict(name="seat-off", legs=[((1 - fh) / 2, seat_phi(n, hL))] * 2, hands=(fh, 2), arm="mid", lean=45, rise=True)


# stage id -> (skill, stage). Static stages; the chair stages depend on the seat height and are built per size.
def stage_defs(n, hL=1.6):
    return {
        "2": ("2", dict(name="half-kneel hold, front foot flat, hands on thighs", legs=[(0.8, 90)], hands=(0.15, 2), arm="mid", lean=40, hs=0.8, ry=(0.8, 0.5), rise=True, palm=True)),
        "3a": ("3a", seat_stage(n, hL, 0.0)),
        "3b": ("3b", dict(seat_stage(n, hL, 0.25), palm=True)),
        "4a": ("4", dict(name="all fours, hands + knees on the pad", hands=(0.40, 2), arm="strut", lean=90, palm=True)),
        "4b": ("4", dict(name="bear stance, hands + feet", legs=[(0.275, 90)] * 2, hands=(0.45, 2), arm="strut", lean=70, palm=True)),
        "4c": ("4", dict(name="high squat (phi 90) to stand", legs=[(0.5, 90)] * 2, lean=60, rise=True)),
        "4d": ("4", dict(name="pike rise, hips high (phi 70) to stand, no momentum", legs=[(0.5, 70)] * 2, lean=70)),
        "5a": ("5", dict(name="prone to forearm support", hands=(0.35, 2), arm="prop", contact="forearm", lean=75)),
        "5b": ("5", dict(name="push to hands and knees, bent arms", hands=(0.55, 2), arm="bent", lean=80, palm=True)),
        "6a": ("6", dict(name="supine to side-lying roll", swing=True, hip=False)),
        "6b": ("6", dict(name="side-lying to side-sit, one forearm prop", hands=(0.35, 1), arm="prop", contact="forearm", lean=60, hs=1.0, lean_roll=True)),
        "7b": ("7", dict(name="side-sit or all fours to two-knee kneel (kneel-up)", hands=(0.25, 2), arm="mid", lean=40, kneelup=45, palm=True)),
        "8a": ("8", dict(name="weight shift to one knee, front leg swings", swing=True, ry=(0.82, 0.5), lean=20)),
        "8b": ("8", dict(name="plant front foot at 30 % load", legs=[(0.3, 90)], hands=(0.15, 2), arm="mid", lean=30, hs=0.7, palm=True)),
        "9": ("9", dict(name="deep squat (phi 120) to stand", legs=[(0.5, 120)] * 2, lean=60, rise=True)),
        "10": ("10", dict(name="floor sit, lean onto hands / forearm", hands=(0.20, 2), arm="mid", lean=70, palm=True)),
        "11": ("11", dict(name="assisted rise, hands on rail or wall", legs=[(0.35, 90)] * 2, hands=(0.30, 2), arm="mid", lean=40, rise=True, palm=True)),
    }


SKILL_STAGES = {"2": ["2"], "3a": ["3a"], "3b": ["3b"], "4": ["4a", "4b", "4c"], "5": ["5a", "5b"], "6": ["6a", "6b"], "7": ["6b", "7b"],
                "8": ["8a", "8b"], "9": ["9"], "10": ["10"], "11": ["11"]}
LEVEL = {"feasible": 0, "marginal": 1, "infeasible": 2}
NAME_OF = {v: k for k, v in LEVEL.items()}


def eval_stage(n, sid, hL=1.6, wrist=True):
    sk, st = stage_defs(n, hL)[sid]
    need = stage_needs(n, st)
    r = ratios(n, need)
    if not wrist:
        r["wrist"] = 0.0          # variant: the palm load rides on the wrist's mechanical extension stop, not on the wrist servo
    j = max(r, key=r.get)
    e = None
    if st.get("rise") and st.get("legs"):
        kn, hp = work_avail(st)
        e = energy_need(n, sum(w for w, _ in st["legs"]), st["legs"][0][1]) / (kn + hp)
    if r[j] <= FEAS:
        lv = 0
    elif r[j] <= MARG:
        lv = 1
    elif n in MOMENTUM and st.get("rise") and j == "knee" and e is not None and e <= 1.0:
        lv = 1
    else:
        lv = 2
    return dict(id=sid, name=st["name"], need=need, r=r[j], joint=j, level=lv, e=e, palm=bool(st.get("palm")))


def skill_stages(n, key):
    """Stage ids of a skill at size n: the quadruped rise ends in the pike rise (4d) where momentum is not allowed (S)."""
    ids = list(SKILL_STAGES[key])
    if key == "4" and n not in MOMENTUM:
        ids[-1] = "4d"
    return ids


def eval_skill(n, key, hL=1.6, wrist=True):
    sts = [eval_stage(n, s, hL, wrist) for s in skill_stages(n, key)]
    w = max(sts, key=lambda s: (s["level"], s["r"]))
    peak = {}
    for s in sts:
        for j, v in s["need"].items():
            peak[j] = max(peak.get(j, 0.0), v)
    return dict(level=w["level"], r=w["r"], joint=w["joint"], stage=w["name"], peak=peak, e=w["e"], palm=any(s["palm"] for s in sts), stages=sts)


def full_ratings(hL=1.6, wrist=True):
    R = {}
    for n in ORDER:
        R[n] = {k: eval_skill(n, k, hL, wrist) for k in SKILL_STAGES}
        # skill 10 is its own lean stage plus the better of two routes: via skill 4, or via skills 7, 8 and 2
        via4 = (R[n]["4"]["level"], R[n]["4"]["r"])
        via7 = max((R[n][k]["level"], R[n][k]["r"]) for k in ("7", "8", "2"))
        own = R[n]["10"]
        best = min(via4, via7)
        R[n]["10"] = dict(own, level=max(own["level"], best[0]), r=max(own["r"], best[1]),
                          stage=own["stage"] + "; route via " + ("skill 4" if via4 <= via7 else "skills 7, 8, 2"))
    return R


def rate(res):
    return NAME_OF[res["level"]]


def min_seat_hL(n, fh, target=FEAS):
    """Smallest seat height (multiples of the thigh length) at which the knee ratio is <= target."""
    lo, hi = 1.0, 2.0
    for _ in range(50):
        mid = (lo + hi) / 2
        r = stage_needs(n, seat_stage(n, mid, fh))["knee"] / KNEE_PEAK
        if r > target:
            lo = mid
        else:
            hi = mid
    return hi


def f1(x):
    return "%.1f" % x


def f2(x):
    return "%.2f" % x


NAMES = {"2": "2 half-kneel momentum rise (existing, quasi-static view)", "3a": "3a chair rise, hands-free", "3b": "3b chair rise, arm push",
         "4": "4 quadruped rise", "5": "5 prone push-up to all fours", "6": "6 supine to side-sit", "7": "7 side-lying to kneel",
         "8": "8 two-knee kneel to half-kneel", "9": "9 deep squat to stand", "10": "10 floor sit to stand", "11": "11 assisted rise"}
KEYS = ["2", "3a", "3b", "4", "5", "6", "7", "8", "9", "10", "11"]

# State graph. Edge = (from, to, skill label, [stage ids], needs_support). Stage ids index stage_defs(); "-" is a step with no load
# (skill 1 roll-over: FALL_RECOVERY.md section 4, hip and arm torque well below stall there; the support-reaching steps).
EDGES = [
    ("PRONE", "ALL_FOURS", "5", ["5a", "5b"], False),
    ("PRONE", "SIDE", "1", [], False),
    ("SUPINE", "SIDE", "1", [], False),
    ("SIDE", "PRONE", "1", [], False),
    ("SUPINE", "SIDE_SIT", "6", ["6a", "6b"], False),
    ("SIDE", "SIDE_SIT", "7", ["6b"], False),
    ("SIDE_SIT", "KNEEL2", "7", ["7b"], False),
    ("ALL_FOURS", "KNEEL2", "4 / 7", ["7b"], False),
    ("ALL_FOURS", "BEAR", "4", ["4a", "4b"], False),
    ("BEAR", "SQUAT", "4", ["4b"], False),
    ("SQUAT", "STAND", "4", ["4c"], False),
    ("KNEEL2", "HALF_KNEEL", "8", ["8a", "8b"], False),
    ("HALF_KNEEL", "STAND", "2", ["2"], False),
    ("CROUCH_135", "STAND", "9", ["9"], False),
    ("CROUCH_135", "BEAR", "4", ["4b"], False),
    ("KNEEL2", "ALL_FOURS", "4", ["4a"], False),
    ("HALF_KNEEL", "KNEEL2", "8 reversed", ["8b"], False),
    ("SEATED_FLOOR", "ALL_FOURS", "10", ["10"], False),
    ("SEATED_FLOOR", "SIDE_SIT", "10", ["10", "6b"], False),
    ("LONG_SIT", "ALL_FOURS", "10", ["10"], False),
    ("LONG_SIT", "SIDE_SIT", "10", ["10", "6b"], False),
    ("CROSS_SIT", "ALL_FOURS", "10", ["10"], False),
    ("CROSS_SIT", "SIDE_SIT", "10", ["10", "6b"], False),
    ("CHAIR_SEATED", "STAND", "3a", ["3a"], False),
    ("CHAIR_SEATED", "STAND", "3b", ["3b"], False),
    ("SEATED_FLOOR", "SUPPORTED", "11", [], True),
    ("ALL_FOURS", "SUPPORTED", "11", [], True),
    ("KNEEL2", "SUPPORTED", "11", [], True),
    ("HALF_KNEEL", "SUPPORTED", "11", [], True),
    ("SQUAT", "SUPPORTED", "11", [], True),
    ("CROUCH_135", "SUPPORTED", "11", [], True),
    ("SUPPORTED", "STAND", "11", ["11"], True),
]
NODES = sorted({e[0] for e in EDGES} | {e[1] for e in EDGES})
FALL_END_POSES = ("PRONE", "SUPINE", "SIDE", "SEATED_FLOOR", "KNEEL2", "CROUCH_135")   # FALL_RECOVERY.md sections 3.7 and 5.1, 3.6


def reachable(node, assisted=True):
    seen, todo = set(), [node]
    while todo:
        a = todo.pop()
        for f, t, _, _, sup in EDGES:
            if f == a and (assisted or not sup) and t not in seen:
                seen.add(t)
                todo.append(t)
    return seen


def best_route(n, start, assisted, R=None):
    """Minimax over the graph: path level = worst stage level on it; return (level, path labels)."""
    R = R or full_ratings()
    best = {start: (0, [start])}
    changed = True
    while changed:
        changed = False
        for f, t, sk, sids, sup in EDGES:
            if f not in best or (sup and not assisted) or (sk == "2" and n not in MOMENTUM):
                continue
            lv = max([best[f][0]] + [eval_stage(n, "4d" if (s == "4c" and n not in MOMENTUM) else s)["level"] for s in sids])
            cand = (lv, best[f][1] + ["-%s->" % sk, t])
            if t not in best or (lv, len(cand[1])) < (best[t][0], len(best[t][1])):
                best[t] = cand
                changed = True
    return best.get("STAND")


def build():
    R = full_ratings()
    o = []
    o.append("### Per-size inputs (paper ESTIMATES; sim mass and lengths from FALL_RECOVERY.md section 2)")
    o.append("")
    o.append("| Size | Mass kg | Weight N | Thigh = shin mm | Upper arm / forearm mm | Hand length mm | Ankle J6248P pitch / roll, worst pose N m |")
    o.append("|---|---|---|---|---|---|---|")
    for n in ORDER:
        g = geo(n)
        o.append("| %s | %.2f | %.1f | %d | %d / %d | %.0f | %.1f / %.1f |" % (n, g["m"], g["W"], round(g["L"] * 1000), round(g["la"] * 1000), round(g["lf"] * 1000), g["hand"] * 1000, ANK_PITCH[n], ANK_ROLL[n]))
    o.append("")
    o.append("### Peak joint torque per skill and size (N m, quasi-static ESTIMATE, worst stage of the skill)")
    o.append("")
    for key in KEYS:
        o.append("**Skill %s** (stages %s at HD-S and up; %s at S)" % (NAMES[key], ", ".join(skill_stages("HD-S", key)), ", ".join(skill_stages("S", key))))
        o.append("")
        o.append("| Size | Knee | Hip pitch | Hip roll | Ankle pitch | Ankle roll | Shoulder | Elbow | Wrist | Hand load N / hand | Binding joint (stage) | Need / limit | Rating |")
        o.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for n in ORDER:
            res, pk = R[n][key], R[n][key]["peak"]
            o.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s (%s) | %s | **%s** |" % (
                n, f1(pk["knee"]), f1(pk["hip_pitch"]), f1(pk["hip_roll"]), f1(pk["ankle_pitch"]), f1(pk["ankle_roll"]),
                f1(pk["shoulder"]), f1(pk["elbow"]), f2(pk["wrist"]), f1(pk["hand_N"]) if pk["hand_N"] else "0",
                res["joint"].replace("_", " "), res["stage"], f2(res["r"]), rate(res)))
        o.append("")
    o.append("### Rating summary (skill x size)")
    o.append("")
    o.append("| Skill | " + " | ".join(ORDER) + " |")
    o.append("|---|" + "---|" * len(ORDER))
    for key in KEYS:
        o.append("| %s | %s |" % (NAMES[key], " | ".join(rate(R[n][key]) + ("†" if R[n][key]["palm"] else "") + " (r %s)" % f2(R[n][key]["r"]) for n in ORDER)))
    o.append("")
    o.append("Skill 2 is specified for HD-S, M, HD-M, L and HD (Craig 4:28 PM PT; HD-S approved 5:04 PM PT); the S cell shows what it would need without momentum and is not used. HD-S is marginal on the knee (7.2 N m needed against the 7.0 peak) and passes only on the rise-work check. Skill 4 ends in the pike rise (4d) at S and in the high-squat rise (4c) at HD-S and up; the pike rise is HD-S's backup. r = worst joint need over its limit. † = a stage puts weight on the palm or palm heel; the rating assumes the palm can bear it (flag B27: the hand design does not support palm weight-bearing today).")
    o.append("")
    o.append("### S (no momentum route) and HD-S (backup routes): knee need of every get-up stage that ends in a stand (limit 7.0 N m peak)")
    o.append("")
    o.append("| Size | 2 half-kneel (not used at S) | 4c high squat phi 90 | **4d pike rise phi 70** | 9 deep squat phi 120 | 3a chair, hands-free at 1.6 L | 3b chair, arm push | 11 assisted |")
    o.append("|---|---|---|---|---|---|---|---|")
    for n in ("S", "HD-S"):
        c = []
        for sid in ("2", "4c", "4d", "9", "3a", "3b", "11"):
            nd = eval_stage(n, sid)["need"]
            c.append("%s (%s)" % (f1(nd["knee"]), f2(nd["knee"] / KNEE_PEAK)))
        o.append("| %s | %s |" % (n, " | ".join(c)))
    o.append("")
    o.append("Pike rise hip pitch at S / HD-S: %s / %s N m (limit 5.72); palm load in the bear stance before it: %s / %s N per hand against the wrist caps of the palm table." % tuple([f1(eval_stage(n, "4d")["need"]["hip_pitch"]) for n in ("S", "HD-S")] + [f1(eval_stage(n, "4b")["need"]["hand_N"]) for n in ("S", "HD-S")]))
    o.append("")
    o.append("### Rating if the palm load rides on the wrist's extension stop (wrist servo not loaded; stop capacity not in the repo)")
    o.append("")
    R2 = full_ratings(wrist=False)
    o.append("| Skill | " + " | ".join(ORDER) + " |")
    o.append("|---|" + "---|" * len(ORDER))
    for key in KEYS:
        o.append("| %s | %s |" % (NAMES[key], " | ".join(rate(R2[n][key]) + " (r %s)" % f2(R2[n][key]["r"]) for n in ORDER)))
    o.append("")
    o.append("### Chair height (Jade's call for Craig's review)")
    o.append("")
    o.append("Seat height h sets the knee flexion at seat-off (hips over the ankles), phi = 2 acos(h / 2L). ESTIMATES, for a padded seat top.")
    o.append("")
    o.append("| Size | L mm | Min h hands-free (knee <= 0.85 peak) | Min h arm push | Range given | Recommended h | Knee at recommended h, hands-free / arm push N m | Standing hip height mm |")
    o.append("|---|---|---|---|---|---|---|---|")
    for n in ORDER:
        L = geo(n)["L"] * 1000
        a, b = min_seat_hL(n, 0.0), min_seat_hL(n, 0.25)
        k0 = stage_needs(n, seat_stage(n, 1.6, 0.0))["knee"]
        k1 = stage_needs(n, seat_stage(n, 1.6, 0.25))["knee"]
        o.append("| %s | %.0f | %.0f mm (%.2f L)%s | %.0f mm (%.2f L)%s | %.0f-%.0f mm | %.0f mm | %s / %s | %.0f |" % (
            n, L, a * L, a, " (above range)" if a > 1.8 else "", b * L, b, " (above range)" if b > 1.8 else "", 1.3 * L, 1.8 * L, 1.6 * L, f1(k0), f1(k1), 2 * L + 22))
    o.append("")
    o.append("### Rise work check, skills 2, 4c, 9 and 11 (knee + hip pitch work, ESTIMATE)")
    o.append("")
    o.append("Need = leg share x W x hip rise 2L (1 - cos(phi/2)). Available = AK45-10 knee and MX-64AT hip pitch, each at the constant speed that covers its range in %.1f s (T = T0 (1 - w / w0)), times the range, per working leg; the rear leg and the arms add work not counted. A ratio over 1.00 means the rise needs more work than the actuators can deliver in that time, so momentum alone does not close the gap." % ROM_T)
    o.append("")
    o.append("| Size | Stage | Need J | Knee J | Hip J | Need / available |")
    o.append("|---|---|---|---|---|---|")
    for n in ORDER:
        for sid in ("2", "4c", "9", "11"):
            sk, st = stage_defs(n)[sid]
            kn, hp = work_avail(st)
            need = energy_need(n, sum(w for w, _ in st["legs"]), st["legs"][0][1])
            o.append("| %s | %s | %s | %s | %s | %s |" % (n, sid, f1(need), f1(kn), f1(hp), f2(need / (kn + hp))))
    o.append("")
    o.append("### Mass sensitivity (every torque above is linear in the mass)")
    o.append("")
    o.append("| Size | Sim mass kg | Skin-on today kg (x) | Fully sized at 1.4 m/s kg (x) | Knee, skill 4c / 9 / 3b at the fully sized mass N m | 2030 knee requirement for the 1.4 m/s walk N m (MASTER_SPEC section 9) |")
    o.append("|---|---|---|---|---|---|")
    for n in ORDER:
        m = SIZES[n][1]
        k = [eval_stage(n, s)["need"]["knee"] * MASS_SIZED[n] / m for s in ("4c", "9", "3b")]
        o.append("| %s | %.2f | %.2f (%.2f) | %.2f (%.2f) | %s / %s / %s | %.1f |" % (n, m, MASS_TODAY[n], MASS_TODAY[n] / m, MASS_SIZED[n], MASS_SIZED[n] / m, f1(k[0]), f1(k[1]), f1(k[2]), KNEE_2030[n]))
    o.append("")
    o.append("### Palm-heel push loads against the wrist servo (N per hand; wrist STS3032, palm-heel contact, load line 0.10 x hand length from the wrist axis)")
    o.append("")
    o.append("| Size | Cap at wrist stall 0.44 N m | Cap at wrist rated 0.15 N m | Largest palm stage load | Stage | Rail grip load, skill 11 (41 N continuous, 78 N pin limit) |")
    o.append("|---|---|---|---|---|---|")
    for n in ORDER:
        hand = geo(n)["hand"]
        worst = max(((eval_stage(n, s)["need"]["hand_N"], s) for s, (k, st) in stage_defs(n).items() if st.get("palm") and st.get("contact") != "forearm"))
        o.append("| %s | %s | %s | %s | %s | %s |" % (n, f1(WRIST / (0.10 * hand)), f1(WRIST_RATED / (0.10 * hand)), f1(worst[0]), worst[1], f1(eval_stage(n, "11")["need"]["hand_N"])))
    o.append("")
    o.append("### State graph edges (skill 1 = roll-over, FALL_RECOVERY.md section 4)")
    o.append("")
    o.append("| From | Skill | To | Stages | Needs a fixed support |")
    o.append("|---|---|---|---|---|")
    for f, t, sk, sids, sup in EDGES:
        o.append("| %s | %s | %s | %s | %s |" % (f, sk, t, ", ".join(sids) if sids else "none (roll or reach)", "yes" if sup else "no"))
    o.append("")
    o.append("### Best route to STAND from each fall end pose (worst stage level on the path; ESTIMATE)")
    o.append("")
    o.append("| Start | Route | " + " | ".join(ORDER) + " |")
    o.append("|---|---|" + "---|" * len(ORDER))
    for p in FALL_END_POSES:
        for assisted in (False, True):
            cells = []
            for n in ORDER:
                b = best_route(n, p, assisted)
                cells.append(NAME_OF[b[0]] if b else "no route")
            o.append("| %s | %s | %s |" % (p, "with a support" if assisted else "unassisted", " | ".join(cells)))
    return "\n".join(o) + "\n"


def main(argv):
    block = build()
    if "--write" in argv or "--check" in argv:
        text = open(DOC, encoding="utf-8").read()
        i, j = text.index(BEGIN) + len(BEGIN), text.index(END)
        new = text[:i] + "\n" + block + text[j:]
        if "--check" in argv:
            if new != text:
                print("GETUP_SKILLS.md generated block is stale; run python3 sim/getup_skills.py --write")
                return 1
            print("GETUP_SKILLS.md generated block is current")
            return 0
        open(DOC, "w", encoding="utf-8").write(new)
        print("wrote", DOC)
        return 0
    print(block)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
