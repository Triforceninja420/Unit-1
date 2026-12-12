"""Stabilizer operating envelope study (Jade, JAD-98; Craig 4:45 PM PT Dec 11 2026). MuJoCo sim + paper ESTIMATES.

Three parts, all reproducible from this file:
  1. PRACTICE tilt floors for the stress test of the walk-pass-8 continuous stabilizer: 8 floor levels (lateral tilt
     left / right and pitch up / down at 0.5 and 1 deg) x practice walk perturbations drawn from
     random.Random(PRACTICE_SEED) with walk seeds 500-599. These seeds are disjoint from every held-out or frozen set
     (eval_sets8 ROBUST/TUNE 0-10, FRESH 100-199, eval_sets9 RUNS9 200-299, eval_sets10 FLOOR_EVAL10 300-399); the check
     reads only the set DEFINITIONS, never runs them. HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and FLOOR_EVAL10 are not run.
  2. Quasi-static torque needs per joint, per size and per capability (get-up transitions, slow CoM moves, single-leg
     holds) against the current actuators (AK45-10 knee, AK45-10-class hips, DM-J6248P RSU ankle front stack, MX-64AT
     shoulder / STS3215 elbow) and the 2030 motor class (docs/MASTER_SPEC.md section 9 requirement at 1.4 m/s).
  3. --raw RAW.json: summarize the stress-test runs (one row per episode, written by the pass-8 walk runner) into
     sim/mujoco/results/stabilizer_envelope.json together with the torque table.

Geometry and mass split come from the sim models (clrfull, walk pass 8): leg thigh = shin, sole contact points
(toe reach ahead of the ankle axis, heel reach behind it, sole width), hip half-spacing, HAT (head, arms, trunk) mass
share and HAT CoM height above the hip pitch axis. Masses are today's skin-on mass + the J6248P pair
(bom/parallel_ankle_rsu.py option(n, "J6248P") m_new). Every number is an ESTIMATE.
Usage: python3 sim/mujoco/stabilizer_envelope.py [--raw RAW.json] [--md]"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "stabilizer_envelope.json")
G = 9.80665
SIZES = ("S", "HD-S", "M", "HD-M", "L", "HD")

# ---- 1. practice tilt floors (never the frozen levels' episodes) ----
PRACTICE_SEED = 20261298
PRACTICE_WALK_SEEDS = (500, 599)
HELD_OUT_SEED_RANGES = {"eval_sets8 ROBUST+TUNE+HOLD": (0, 10), "eval_sets8 FRESH": (100, 199),
                        "eval_sets9 RUNS9": (200, 299), "eval_sets10 FLOOR_EVAL10": (300, 399)}
# floor format of eval_sets8.slope_episodes: ("grav2", (pitch_deg, tilt_deg)); pitch > 0 uphill, tilt > 0 left side up
LEVELS = (("tiltL0.5", (0.0, 0.5)), ("tiltR0.5", (0.0, -0.5)), ("tiltL1", (0.0, 1.0)), ("tiltR1", (0.0, -1.0)),
          ("up0.5", (0.5, 0.0)), ("up1", (1.0, 0.0)), ("down0.5", (-0.5, 0.0)), ("down1", (-1.0, 0.0)))
N_RUNS = 3
# stress-test variants, all on top of the frozen pass-8 variant-A walk picks (picks8.json, frozen 2026-12-11 14:58 PST)
VARIANTS = {
    "A": "pass-8 variant-A picks unchanged (sim ankle: roll 4.90 N m, pitch 11.65 N m)",
    "A_roll27": "A with the ankle-roll stall raised to 27.0 N m (J6248P RSU roll, worst pose at S; labeled approximation: "
                "stall only, no RSU armature, coupling or speed change)",
    "A_rsu": "A with roll 27.0 N m and pitch 40.7 N m stall (RSU worst-pose torques at S; same approximation)",
    "A_roll27_gait0.3": "A_roll27 with the stabilizer kept at 0.3 x gain during the steps (stab_gait 0.3)",
    "A_roll27_gait0.1": "A_roll27 with stab_gait 0.1 (run p_1 only)",
    "A_roll27_kroll-1.5": "A_roll27 with a stabilizer ankle-roll gain of -1.5 rad/m (HD's pick) and a 10 deg roll clip at every size (run p_1 only)",
}


def practice_runs(n=N_RUNS, seed=PRACTICE_SEED):
    """Practice walk perturbations: walk seed, knee spring factor, floor friction factor, added pelvis mass share."""
    rng = random.Random(seed)
    seeds = rng.sample(range(PRACTICE_WALK_SEEDS[0], PRACTICE_WALK_SEEDS[1] + 1), n)
    return [("p_%d" % (i + 1), dict(seed=seeds[i], k=round(rng.uniform(0.975, 1.025), 3), mu=round(rng.uniform(0.6, 0.95), 3),
                                    dm=round(rng.uniform(0.0, 0.06), 3))) for i in range(n)]


def practice_episodes(n=N_RUNS):
    return [("%s@%s" % (fn, rn), pv, [("grav2", fl)]) for fn, fl in LEVELS for rn, pv in practice_runs(n)]


def held_out_walk_seeds():
    """Walk seeds used by the held-out / frozen sets, read from their definitions (nothing is run)."""
    sys.path.insert(0, HERE)
    import eval_sets8 as E8
    import eval_sets9 as E9
    import eval_sets10 as E10
    s = {pv.get("seed", 0) for _, pv in E8.ROBUST + E8.TUNE + E8.HOLD + E8.FRESH}
    s |= {pv["seed"] for _, pv in E9.RUNS9}
    s |= {pv["seed"] for _, pv, _ in E10.FLOOR_EVAL10}
    return s


def check_disjoint():
    mine = {pv["seed"] for _, pv in practice_runs()}
    return sorted(mine & held_out_walk_seeds())


# ---- 2. quasi-static torque needs ----
# sim-model geometry (m): thigh = shin, sole toe / heel reach from the ankle axis, sole width, hip half-spacing,
# HAT CoM above the hip pitch axis; mass shares of the sim model: HAT, one thigh, one shank + foot, arms (both)
GEO = {
    "S":    dict(L=0.110, toe=0.055, heel=0.012, width=0.060, hip_y=0.043, hat_dz=0.046, zc=0.25),
    "HD-S": dict(L=0.118, toe=0.059, heel=0.013, width=0.065, hip_y=0.046, hat_dz=0.050, zc=0.27),
    "M":    dict(L=0.126, toe=0.063, heel=0.014, width=0.069, hip_y=0.049, hat_dz=0.054, zc=0.28),
    "HD-M": dict(L=0.135, toe=0.067, heel=0.015, width=0.073, hip_y=0.053, hat_dz=0.055, zc=0.30),
    "L":    dict(L=0.143, toe=0.071, heel=0.016, width=0.078, hip_y=0.056, hat_dz=0.063, zc=0.32),
    "HD":   dict(L=0.143, toe=0.071, heel=0.016, width=0.078, hip_y=0.056, hat_dz=0.061, zc=0.32),
}
SHARE = {  # sim model kg / total kg
    "S": dict(hat=10.60 / 15.52, thigh=1.44 / 15.52, shank_foot=1.02 / 15.52, arms=2.60 / 15.52),
    "HD-S": dict(hat=11.80 / 17.57, thigh=1.62 / 17.57, shank_foot=1.26 / 17.57, arms=3.21 / 17.57),
    "M": dict(hat=12.06 / 17.64, thigh=1.58 / 17.64, shank_foot=1.21 / 17.64, arms=3.21 / 17.64),
    "HD-M": dict(hat=13.83 / 20.45, thigh=1.81 / 20.45, shank_foot=1.50 / 20.45, arms=3.97 / 20.45),
    "L": dict(hat=14.12 / 20.43, thigh=1.73 / 20.43, shank_foot=1.42 / 20.43, arms=3.93 / 20.43),
    "HD": dict(hat=14.76 / 21.84, thigh=1.90 / 21.84, shank_foot=1.64 / 21.84, arms=4.39 / 21.84),
}
ARM_L = {"S": 0.256, "HD-S": 0.273, "M": 0.280, "HD-M": 0.297, "L": 0.304, "HD": 0.309}  # upper arm + forearm (FALL_RECOVERY 2)
# today's skin-on mass + J6248P pair (bom/parallel_ankle_rsu.py option(n, "J6248P")["m_new"]), kg
MASS_NOW = {"S": 20.17, "HD-S": 21.57, "M": 22.25, "HD-M": 24.55, "L": 24.58, "HD": 25.98}
# converged mass when the legs are sized for 1.4 m/s (ACTUATOR_SIZING_1P4 table 7), kg: the 2030 sensitivity case
MASS_2030 = {"S": 29.02, "HD-S": 31.38, "M": 31.44, "HD-M": 35.31, "L": 34.21, "HD": 37.14}
DORSI_MAX_DEG = 25.0      # RSU workspace +-25 deg (docs/mechanical/PARALLEL_ANKLE_RSU.md)
# available peak / rated N m. Current: AK45-10 (7.0 / 2.5) at the knee and, as the class of record minimum, at both hip
# axes (MASTER_SPEC 9 pick 2); J6248P RSU worst-pose joint torque, front stack (PARALLEL_ANKLE_RSU section 18).
AK45 = dict(peak=7.0, rated=2.5, w0=14.5)
RSU_PITCH = {"S": 40.7, "HD-S": 44.7, "M": 51.2, "HD-M": 56.7, "L": 55.5, "HD": 56.5}
RSU_ROLL = {"S": 27.0, "HD-S": 28.9, "M": 29.3, "HD-M": 31.0, "L": 39.1, "HD": 38.1}
RSU_PITCH_W = {"S": 16.0, "HD-S": 14.9, "M": 14.2, "HD-M": 13.4, "L": 12.9, "HD": 12.9}   # rad/s, worst pose
RSU_BW_HZ = {"S": 24.3, "HD-S": 23.5, "M": 22.8, "HD-M": 22.1, "L": 21.6, "HD": 21.6}
SIM_ANKLE = dict(pitch=11.65, roll=4.90)   # the walk sim's ankle (STS3250 + 2.5:1 pitch, STS3250 roll)
SHOULDER = 5.72   # MX-64AT stall, N m (shoulder pitch / roll)
# 2030 motor class: the required peak at a literal 1.4 m/s (MASTER_SPEC section 9 tables), N m
REQ2030 = {"knee": {"S": 11.8, "HD-S": 12.9, "M": 13.4, "HD-M": 15.1, "L": 15.1, "HD": 16.2},
           "hip_pitch": {"S": 9.0, "HD-S": 10.1, "M": 10.7, "HD-M": 12.4, "L": 12.7, "HD": 13.6},
           "hip_roll": {"S": 8.7, "HD-S": 9.8, "M": 10.4, "HD-M": 12.0, "L": 12.3, "HD": 13.2}}
RATED_SHARE = AK45["rated"] / AK45["peak"]   # 2030 rated ~ the AK45-10 rated / peak share (ESTIMATE)
RESERVE = 1.3     # balance-control reserve: static need x 1.3 must fit the peak (the stabilizer needs headroom)


def squat_pose(n, phi_deg, m, frac_on_legs=1.0, arms_forward=True):
    """Symmetric two-foot squat at knee flexion phi, shin lean capped by the ankle dorsiflexion limit. The HAT leans
    (and the arms reach forward) to put the whole-body CoM over the middle of the sole. Returns per-leg knee and hip
    pitch torque (N m), the trunk lean (deg) and whether a static balance exists. frac_on_legs < 1: the rest of the
    weight goes through the hands (thigh or floor push), straight-arm struts."""
    g, s = GEO[n], SHARE[n]
    L = g["L"]
    phi = math.radians(phi_deg)
    beta = min(phi / 2.0, math.radians(DORSI_MAX_DEG))
    xk, zk = L * math.sin(beta), L * math.cos(beta)
    th = phi - beta
    xh = xk - L * math.sin(th)
    m_hat, m_th, m_sf = s["hat"] * m, s["thigh"] * m, s["shank_foot"] * m
    x_cop = 0.5 * (g["toe"] - g["heel"])
    x_th, x_sf = 0.5 * (xk + xh), 0.5 * xk
    # x_hat that puts the CoM at x_cop
    x_hat = (m * x_cop - 2 * m_th * x_th - 2 * m_sf * x_sf) / m_hat
    need = x_hat - xh
    arm_off = (s["arms"] / s["hat"]) * 0.5 * ARM_L[n] if arms_forward else 0.0
    reach = g["hat_dz"] + arm_off     # most the HAT CoM can move ahead of the hip (90 deg lean + arms forward)
    lean = math.degrees(math.asin(max(-1.0, min(1.0, (need - arm_off) / g["hat_dz"])))) if abs(need - arm_off) <= g["hat_dz"] else 90.0
    # with hands carrying part of the weight the hands widen the support, so a balanced pose exists by construction
    ok = need <= reach or frac_on_legs < 1.0
    w = frac_on_legs
    # joint torques from the ground reaction under the sole (w x half the weight per foot at x_cop) and the leg segment
    # weights below the joint, i.e. the torque the joint needs once the pose is balanced (by lean, arms or hands)
    hip = abs(0.5 * w * m * G * (x_cop - xh) - G * (m_th * (x_th - xh) + m_sf * (x_sf - xh)))
    knee = abs(0.5 * w * m * G * (x_cop - xk) - G * m_sf * (x_sf - xk))
    # FALL_RECOVERY 5.3 hand formula (hips over ankles, whole mass) for comparison
    knee_fr = 0.5 * w * m * G * L * math.sin(phi / 2.0)
    return dict(knee=knee, hip_pitch=hip, lean_deg=lean, static_ok=ok, need_mm=1000 * need, reach_mm=1000 * reach,
                knee_fr=knee_fr)


def single_leg(n, phi_deg, m, lean_deg=0.0):
    """Single-leg hold, pelvis level, whole-body CoM over the stance sole. Stance knee at flexion phi (hip over the
    ankle, shin lean phi / 2 within the dorsiflexion cap). lean_deg = trunk lean toward the stance side (HAT CoM moves
    hat_dz x sin(lean) over the stance hip). Returns stance hip roll, knee, hip pitch, ankle roll and pitch needs."""
    g, s = GEO[n], SHARE[n]
    m_leg = (s["thigh"] + s["shank_foot"]) * m
    m_hat = s["hat"] * m
    m_above = m - m_leg
    y_rel = (m_hat * (g["hip_y"] - g["hat_dz"] * math.sin(math.radians(lean_deg))) + m_leg * 2 * g["hip_y"]) / m_above
    hip_roll = m_above * G * max(0.0, y_rel)
    phi = math.radians(phi_deg)
    m_above_knee = m - s["shank_foot"] * m
    knee = m_above_knee * G * g["L"] * math.sin(phi / 2.0)
    dorsi_ok = phi_deg / 2.0 <= DORSI_MAX_DEG
    W = m * G
    ankle_roll_cap = W * 0.5 * g["width"]            # CoP at the sole edge: the most the foot can transmit
    ankle_pitch_cap = W * g["toe"]
    return dict(hip_roll=hip_roll, knee=knee, hip_pitch=0.0, dorsi_ok=dorsi_ok,
                ankle_roll_use=0.8 * ankle_roll_cap, ankle_pitch_use=0.8 * ankle_pitch_cap)


def verdict(r_now, r_2030):
    """r = static need x RESERVE / available peak."""
    if r_now <= 1.0:
        return "feasible now"
    if r_2030 <= 1.0:
        return "needs 2030 class"
    return "beyond the 2030 class"


CAPS = (
    # name, kind, args
    ("Two-foot slow CoM sway (ankle strategy, CoP to 80 % of the sole)", "sway", {}),
    ("Chair / seat rise, seat at knee height (knee 115 deg), hands-free", "squat", dict(phi=115.0)),
    ("Chair / seat rise, seat at knee height, 25 % of weight through the arms", "squat", dict(phi=115.0, w=0.75)),
    ("Deep squat to stand (knee 140 deg), hands-free", "squat", dict(phi=140.0)),
    ("Deep squat to stand, hands on thighs / floor taking 40 %", "squat", dict(phi=140.0, w=0.6)),
    ("Half squat hold / transition pose (knee 60 deg)", "squat", dict(phi=60.0)),
    ("Quadruped / bear: knees or feet carry 60 %, hands 40 % (straight arms)", "squat", dict(phi=110.0, w=0.6)),
    ("Half-kneel quasi-static rise, front leg carries 70 % (knee 90 deg)", "lunge", dict(phi=90.0, w=0.7)),
    ("Single-leg hold, straight knee (10 deg), trunk upright", "single", dict(phi=10.0, lean=0.0)),
    ("Single-leg hold, straight knee, trunk leaned 30 deg over the stance hip", "single", dict(phi=10.0, lean=30.0)),
    ("Single-leg bent-knee hold (knee 45 deg), trunk leaned 30 deg", "single", dict(phi=45.0, lean=30.0)),
    ("Single-leg squat (pistol, knee 90 deg)", "single", dict(phi=90.0, lean=30.0)),
)


def cap_rows():
    rows = []
    for name, kind, a in CAPS:
        per = {}
        for n in SIZES:
            m = MASS_NOW[n]
            if kind == "sway":
                W = m * G
                need = {"ankle_pitch": 0.5 * W * 0.8 * GEO[n]["toe"], "ankle_roll": 0.5 * W * 0.8 * 0.5 * GEO[n]["width"]}
                extra = {}
            elif kind in ("squat", "lunge"):
                if kind == "lunge":
                    # front leg alone carries w of the weight: same pose, one leg, so x2 the per-leg two-foot share
                    q = squat_pose(n, a["phi"], m, 2.0 * a["w"])
                else:
                    q = squat_pose(n, a["phi"], m, a.get("w", 1.0))
                need = {"knee": q["knee"], "hip_pitch": q["hip_pitch"]}
                extra = dict(static_ok=q["static_ok"], lean_deg=round(q["lean_deg"], 1), knee_fall_recovery_formula=round(q["knee_fr"], 2))
            else:
                q = single_leg(n, a["phi"], m, a["lean"])
                need = {"knee": q["knee"], "hip_roll": q["hip_roll"], "ankle_roll": q["ankle_roll_use"], "ankle_pitch": q["ankle_pitch_use"]}
                extra = dict(dorsi_ok=q["dorsi_ok"])
            ratios = {}
            for j, t in need.items():
                if j == "knee" or j.startswith("hip"):
                    now = t * RESERVE / AK45["peak"]
                    fut = t * RESERVE / REQ2030[j][n]
                    fut_mass = t * (MASS_2030[n] / m) * RESERVE / REQ2030[j][n]
                elif j == "ankle_pitch":
                    now = fut = fut_mass = t * RESERVE / RSU_PITCH[n]
                else:
                    now = fut = fut_mass = t * RESERVE / RSU_ROLL[n]
                ratios[j] = dict(need_nm=round(t, 2), now=round(now, 2), c2030=round(fut, 2), c2030_at_2030_mass=round(fut_mass, 2),
                                 sim_ankle=(round(t * RESERVE / SIM_ANKLE["pitch" if j == "ankle_pitch" else "roll"], 2) if j.startswith("ankle") else None))
            worst_j = max(ratios, key=lambda j: ratios[j]["now"])
            r_now = ratios[worst_j]["now"]
            r_fut = max(v["c2030"] for v in ratios.values())
            v = verdict(r_now, r_fut)
            if extra.get("static_ok") is False:
                v += " (no static balance hands-free: CoM cannot reach the sole)"
            if extra.get("dorsi_ok") is False:
                v += " (shin lean over the 25 deg dorsiflexion cap)"
            per[n] = dict(verdict=v, limiting_joint=worst_j, ratio_now=r_now, ratio_2030=r_fut, joints=ratios, **extra)
        rows.append(dict(capability=name, kind=kind, sizes=per))
    return rows


def hold_rows():
    """Holds longer than about 5 s: static need (no reserve) against the rated torque."""
    out = {}
    for n in SIZES:
        m = MASS_NOW[n]
        sl = single_leg(n, 10.0, m, 30.0)
        sq = squat_pose(n, 60.0, m)
        slb = single_leg(n, 45.0, m, 30.0)
        out[n] = {
            "single-leg straight, hip roll / AK45-10 rated": round(sl["hip_roll"] / AK45["rated"], 2),
            "single-leg straight, hip roll / 2030 rated (ESTIMATE)": round(sl["hip_roll"] / (RATED_SHARE * REQ2030["hip_roll"][n]), 2),
            "half squat 60 deg, knee / AK45-10 rated": round(sq["knee"] / AK45["rated"], 2),
            "single-leg 45 deg, knee / AK45-10 rated": round(slb["knee"] / AK45["rated"], 2),
            "single-leg 45 deg, knee / 2030 rated (ESTIMATE)": round(slb["knee"] / (RATED_SHARE * REQ2030["knee"][n]), 2),
        }
    return out


def bandwidth_rows():
    out = {}
    for n in SIZES:
        w0 = math.sqrt(G / GEO[n]["zc"])
        out[n] = dict(zc_m=GEO[n]["zc"], omega0_rad_s=round(w0, 2), lip_hz=round(w0 / (2 * math.pi), 2),
                      joint_loop_needed_hz=round(5 * w0 / (2 * math.pi), 1), ankle_rsu_hz=RSU_BW_HZ[n],
                      sim_serial_ankle_hz="5.7 / 10.9 (pitch / roll)", slow_skill_joint_speed_rad_s=1.6,
                      speed_ratio_knee=round(1.6 / AK45["w0"], 2), speed_ratio_ankle=round(1.6 / RSU_PITCH_W[n], 2))
    return out


def summarize(raw):
    agg = {}
    for r in raw:
        k = (r["var"], r["size"])
        a = agg.setdefault(k, dict(n=0, ok=0, falls=0, floors={}))
        a["n"] += 1
        a["ok"] += int(bool(r["ok"]))
        a["falls"] += int(bool(r["fell"]))
        f = a["floors"].setdefault(r["floor"], [0, 0])
        f[0] += int(bool(r["ok"]))
        f[1] += 1
    out = {}
    for (v, s), a in sorted(agg.items()):
        out.setdefault(v, {})[s] = dict(ok=a["ok"], n=a["n"], falls=a["falls"], floors={k: "%d/%d" % tuple(x) for k, x in sorted(a["floors"].items())})
    return out


def build(raw=None):
    res = dict(what="Stabilizer operating envelope study (JAD-98): practice tilt-floor stress test + quasi-static torque "
                    "feasibility per capability and size. MuJoCo sim and paper ESTIMATES.",
               practice=dict(seed=PRACTICE_SEED, walk_seed_range=PRACTICE_WALK_SEEDS, runs=practice_runs(),
                             levels=[[n, list(fl)] for n, fl in LEVELS], held_out_overlap=check_disjoint()),
               mass_now_kg=MASS_NOW, mass_2030_kg=MASS_2030, reserve=RESERVE,
               capabilities=cap_rows(), holds=hold_rows(), bandwidth=bandwidth_rows())
    if raw is not None:
        res["stress_test"] = summarize(raw)
        res["stress_test_episodes"] = len(raw)
        res["stress_test_variants"] = VARIANTS
        res["stress_test_raw"] = [[r["var"], r["size"], r["floor"], r["run"], int(bool(r["ok"])), int(bool(r["fell"])), r["sp"],
                                   r["clear_mm"], r["end_tilt_deg"]] for r in sorted(raw, key=lambda r: (r["var"], r["size"], r["floor"], r["run"]))]
        res["stress_test_raw_fields"] = ["variant", "size", "floor", "run", "ok", "fell", "speed_m_s", "clear_mm", "end_tilt_deg"]
    return res


def md_table(res):
    lines = ["| Capability | " + " | ".join(SIZES) + " |", "|---|" + "---|" * len(SIZES)]
    short = {"feasible now": "now", "needs 2030 class": "2030", "beyond the 2030 class": ">2030"}
    for row in res["capabilities"]:
        cells = []
        for n in SIZES:
            p = row["sizes"][n]
            v = p["verdict"]
            tag = next((t for k, t in short.items() if v.startswith(k)), v)
            if "no static" in v:
                tag += "†"
            if "dorsiflexion" in v:
                tag += "‡"
            cells.append("%s (%s %.2f / %.2f)" % (tag, p["limiting_joint"].replace("_", " "), p["ratio_now"], p["ratio_2030"]))
        lines.append("| %s | %s |" % (row["capability"], " | ".join(cells)))
    return "\n".join(lines)


def main(argv):
    raw = None
    if "--raw" in argv:
        raw = json.load(open(argv[argv.index("--raw") + 1]))
    res = build(raw)
    if raw is None and os.path.exists(OUT):
        old = json.load(open(OUT))
        for k in ("stress_test", "stress_test_episodes", "stress_test_variants", "stress_test_raw", "stress_test_raw_fields"):
            if k in old:
                res[k] = old[k]
    if "--md" in argv:
        print(md_table(res))
        return
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    print("wrote", OUT, "held-out seed overlap:", res["practice"]["held_out_overlap"])


if __name__ == "__main__":
    main(sys.argv[1:])
