"""Basic tier with the DCM walking controller (sim/mujoco/dcm_walk.py), docs/WALKING_CONTROLLER.md.

Same movements, metrics and bars as basic_tier.py / basic_report.py (size-scaled human bars), run with the new
controller on the current hardware: stock STS3250 ankle (or the 2.5:1 geared stage when --xml-dir points at a tree
built with build_model.py --ankle geared), 20 deg dorsiflexion stop, AK45-10 knee with the 135 deg limit, the
committed joint stops and masses, the thigh-mounted toe spring (S 2.5, others 3.0 N/mm) at every size, realistic
sensing (sensors.py: 100 Hz loop, delayed / quantised encoders, BNO085 gyro, 6 ms command lag).

  quiet standing, arm swing   the controller's stand mode (no footsteps; CoM held over the feet)
  slow walk                   10 steps with start and stop; speed = CoM progress from the first lift to the last landing
  turn in place 90            n footsteps (1-2 turning steps + the closing step); duration = n x (t_ss + t_ds)
  forward reach               arms to 90 deg flexion, trunk lean ramped in 5 deg steps, pelvis moved back by the CoM
                              hold; reach = hand travel from the arms-raised start; the lean must hold 2 s

Usage: python3 dcm_basic.py --size S [--mass-case mid] [--xml-dir DIR] [--params dcm_walk_params.json] --out FILE
Needs MuJoCo; the committed results JSON is what test/test_walking_controller.py checks (CI has no MuJoCo).
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dcm_walk as DW  # noqa: E402   (imports without MuJoCo; the runs below need it)

SEED = 0
PARAMS_JSON = os.path.join(HERE, "dcm_walk_params.json")


def bars(H_mm):
    """basic_report.py size-scaled bars: k = H / 1740; slow walk 0.95 sqrt(k) m/s, turn 1.53 sqrt(k) s, reach 0.424 k m,
    arm swing p2p 16 deg and the peak velocity scaled by the Froude frequency."""
    k = H_mm / 1740.0
    return dict(slow_walk_m_s=0.95 * math.sqrt(k), turn_s=1.53 * math.sqrt(k), reach_m=0.424 * k)


def make(size, mass_case="mid", xml_dir=None, kv=None, spring=True):
    from harness import Robot
    suf = "" if mass_case == "mid" else "_" + mass_case
    xml = os.path.join(xml_dir, f"unit1_{size}{suf}.xml") if xml_dir else None
    r = Robot(size, mass_case, xml=xml) if xml else Robot(size, mass_case)
    if spring:
        DW.add_thigh_spring(r)
    DW.set_leg_damping(r, kv or {})
    return r


def load_params(size, path=PARAMS_JSON):
    allp = json.load(open(path))
    return allp["sizes"][size]


def _load(r, log):
    import metrics
    out = metrics.torque_load(r, dict(tau=log["tau"]))
    tau = np.abs(np.asarray(log["tau"]))
    pk, rms = {}, {}
    for j in ("ankle_pitch", "knee", "hip_pitch", "hip_roll", "ankle_roll"):
        ii = [r.idx[f"{s}_{j}"] for s in "LR"]
        pk[j] = float(tau[:, ii].max())
        rms[j] = float(max(np.sqrt((tau[:, i] ** 2).mean()) for i in ii))
    out = dict(peak_nm=pk, rms_nm=rms, worst_joint=out["worst_joint"], worst_peak_frac_stall=out["worst_peak_frac_stall"],
               longest_sat_run_s=out["longest_sat_run_s"])
    return out


# stand mode (quiet standing, arm swing, forward reach): no admittance offset, stock servo D, no hip-rate damping,
# no posture feedback; tuned at S on the 30 s CoP velocity (work grid, 48 settings; Jade's call)
STAND_CTRL = dict(k_adm=0.0, kv={}, hip_d=0.0, posture=[0.0, 0.0])


def ctrl_for(p, move):
    """Controller settings for a movement: the size's walking set, then the stand-mode set for the standing
    movements, then the movement's own (tuned) set."""
    c = dict(p["walk"]["ctrl"])
    if move in ("stand", "reach"):
        c.update(STAND_CTRL)
    c.update(p.get(move, {}).get("ctrl", {}))
    for k in ("Ls", "every", "t0", "t1", "n"):
        c.pop(k, None)
    return c


def straight_steps(r, n, L, t_ss, t_ds):
    _, _, feet, _ = r.stand_kinematics()
    hw = abs(feet["L"][0][1] - feet["R"][0][1])
    st, side = [], "L"
    for k in range(n):
        dx = L if k < n - 1 else 0.0
        st.append(dict(side=side, dxy=(dx, hw if side == "L" else -hw), yaw=0.0, t_ss=t_ss, t_ds=t_ds))
        side = "R" if side == "L" else "L"
    return st


def turn_steps(r, n, total_deg, t_ss, t_ds):
    """n footsteps, the left foot first (counter-clockwise turn); the feet turn about the stance midpoint, the last
    step closes the stance at the full angle."""
    _, _, feet, _ = r.stand_kinematics()
    c = 0.5 * (feet["L"][0][:2] + feet["R"][0][:2])
    hw = abs(feet["L"][0][1] - feet["R"][0][1]) / 2
    st, side = [], "L"
    for k in range(n):
        yaw = math.radians(total_deg) * min(1.0, (k + 1) / max(n - 1, 1))
        off = np.array([0.0, hw if side == "L" else -hw])
        R = np.array([[math.cos(yaw), -math.sin(yaw)], [math.sin(yaw), math.cos(yaw)]])
        st.append(dict(side=side, xy=c + R @ off, yaw=yaw, t_ss=t_ss, t_ds=t_ds))
        side = "R" if side == "L" else "L"
    return st


def walk_metrics(W, log, fell, t_start):
    t = np.asarray(log["t"]) - log["t"][0]
    com = np.asarray(log["com"])
    lands = [e[0] for e in W.events if e[2] == "land"]
    lifts = [s[1] for s in W.plan.swing]
    v = 0.0
    if lifts and lands:
        ta, tb = lifts[0], lands[-1]
        ia, ib = np.searchsorted(t, ta), min(np.searchsorted(t, tb), len(t) - 1)
        v = float((com[ib, 0] - com[ia, 0]) / max(tb - ta, 1e-6))
    return dict(fell=bool(fell), completed_steps=len(lands), planned_steps=len(lifts), mean_speed_m_s=v,
                com_distance_m=float(np.linalg.norm(com[-1, :2] - com[0, :2])), duration_s=float(t[-1]))


def slow_walk(size, p, mass_case="mid", xml_dir=None, n=10):
    g = p["walk"]
    c = ctrl_for(p, "walk")
    r = make(size, mass_case, xml_dir, c.get("kv"))
    W = DW.Walker(r, c, seed=SEED)
    W.settle()
    log, fell = W.run(straight_steps(r, n, g["L"], g["t_ss"], g["t_ds"]), t_start=c.get("tstart", 0.6))
    w = walk_metrics(W, log, fell, c.get("tstart", 0.6))
    qd = np.abs(np.asarray(log["qd"]))
    w.update(step_length_m=g["L"], t_ss=g["t_ss"], t_ds=g["t_ds"], planned_speed_m_s=g["L"] / (g["t_ss"] + g["t_ds"]),
             peak_hip_pitch_vel_rad_s=float(max(qd[:, r.idx["L_hip_pitch"]].max(), qd[:, r.idx["R_hip_pitch"]].max())),
             peak_knee_vel_rad_s=float(max(qd[:, r.idx["L_knee"]].max(), qd[:, r.idx["R_knee"]].max())),
             load=_load(r, log))
    return w


def turn_in_place(size, p, mass_case="mid", xml_dir=None):
    g = p["turn"]
    c = ctrl_for(p, "turn")
    r = make(size, mass_case, xml_dir, c.get("kv"))
    W = DW.Walker(r, c, seed=SEED)
    W.settle()
    log, fell = W.run(turn_steps(r, g["n"], 90.0, g["t_ss"], g["t_ds"]), t_start=c.get("tstart", 0.6))
    yaw = np.degrees(np.unwrap(np.asarray(log["yaw"])))
    w = walk_metrics(W, log, fell, 0.0)
    w.update(achieved_yaw_deg=float(yaw[-1] - yaw[0]), planned_yaw_deg=90.0, planned_steps=g["n"],
             planned_duration_s=float(g["n"] * (g["t_ss"] + g["t_ds"])), t_ss=g["t_ss"], t_ds=g["t_ds"], load=_load(r, log))
    return w


def forward_reach(size, p, mass_case="mid", xml_dir=None, leans=np.arange(0.0, 45.0, 2.5)):
    """Leans below 45 deg only: harness.Robot.fallen counts a pelvis tilt over 45 deg as a fall (same test as
    basic_tier.py). Arms: 90 deg flexion, then + the lean so they stay horizontal (functional-reach posture).
    The CoM is moved forward by com_off (x size scale) toward the toes while the trunk leans."""
    best = dict(reach_m=0.0, lean_deg=0.0)
    rp = p.get("reach", {})
    for lean in leans:
        c = ctrl_for(p, "reach")
        r = make(size, mass_case, xml_dir, c.get("kv"))
        c["trunk_pitch"] = (lambda t, L=math.radians(lean): L * DW.min_jerk((t - 1.0) / 1.0))
        co = rp.get("com_off", 0.0) * r.meta["s"]
        c["com_off"] = (lambda t, co=co: co * DW.min_jerk((t - 1.0) / 1.0))
        W = DW.Walker(r, c, seed=SEED)
        W.settle()
        hand = r.body("R_hand")
        rec = {}

        def tick(t):
            if abs(t - 1.0) < 0.005:
                rec["start"] = r.d.xpos[hand].copy()
            rec["end"] = r.d.xpos[hand].copy()

        def arm_fn(t, L=math.radians(lean)):
            a = -math.pi / 2 * min(1.0, t / 1.0) - L * DW.min_jerk((t - 1.0) / 1.0)
            return {"L_shoulder_pitch": a, "R_shoulder_pitch": a}
        log, fell = W.run([], t_start=0.0, t_end=4.0, arm_fn=arm_fn, on_tick=tick)
        if fell or "start" not in rec:
            break
        reach = float(rec["end"][0] - rec["start"][0])
        if reach > best["reach_m"]:
            best = dict(reach_m=reach, lean_deg=float(lean), com_off_m=co, load=_load(r, log))
    return best


def quiet_standing(size, p, mass_case="mid", xml_dir=None, T=30.0):
    c = ctrl_for(p, "stand")
    r = make(size, mass_case, xml_dir, c.get("kv"))
    W = DW.Walker(r, c, seed=SEED)
    W.settle()
    log, fell = W.run([], t_start=0.0, t_end=T)
    import metrics
    s = metrics.cop_sway(log["cop"][int(1.0 / 0.01):], 0.01)   # skip the first second, as basic_tier.py
    s.update(fell=bool(fell), duration_s=float(log["t"][-1] - log["t"][0]), load=_load(r, log))
    return s


def arm_swing(size, p, mass_case="mid", xml_dir=None, T=8.0):
    r0 = make(size, mass_case, xml_dir)
    H = r0.meta["H_mm"] if "H_mm" in r0.meta else None
    freq = 0.9 * math.sqrt(1740.0 / H) if H else 0.9
    out = dict(freq_hz=freq)
    for p2p in (16.0, 23.0, 36.0):
        c = ctrl_for(p, "stand")
        r = make(size, mass_case, xml_dir, c.get("kv"))
        W = DW.Walker(r, c, seed=SEED)
        W.settle()
        A = math.radians(p2p / 2)
        log, fell = W.run([], t_start=0.0, t_end=T, arm_fn=lambda t: {"L_shoulder_pitch": A * math.sin(2 * math.pi * freq * t),
                                                                     "R_shoulder_pitch": -A * math.sin(2 * math.pi * freq * t)})
        import metrics
        j = r.idx["R_shoulder_pitch"]
        a = metrics.amplitude(np.asarray(log["q"])[:, j], log["t"])
        a.update(commanded_p2p_deg=p2p, fell=bool(fell), max_tilt_deg=float(np.max(log["tilt"])), load=_load(r, log))
        out[f"{int(p2p)}deg"] = a
    return out


# human bars (baselines.BASIC, copied so this runs without MuJoCo) and the basic_report.py scaling
HUMAN = dict(qs_vel_mm_s=250.0 / 30, qs_area_mm2=125.0, walk_m_s=0.95, turn_s=1.53, reach_m=0.424, arm_p2p_deg=16.0,
             arm_vel_deg_s=57.0)
MOVE_NAMES = ("quiet_standing", "slow_walk", "turn_in_place_90", "forward_reach", "arm_swing")


def verdicts(res, H_mm):
    """Pass / fail per Basic movement, the basic_report.py rules on the size-scaled bars (weight shift: no baseline,
    not counted). Returns {move: (pass, value, bar, unit)}."""
    k = H_mm / 1740.0
    V, L, T, W = math.sqrt(k), k, math.sqrt(k), 1 / math.sqrt(k)
    out = {}
    q = res.get("quiet_standing")
    if q:
        ok = (not q["fell"]) and q["mean_vel_mm_s"] <= HUMAN["qs_vel_mm_s"] * V and q["ellipse95_mm2"] <= HUMAN["qs_area_mm2"] * L * L
        out["quiet_standing"] = (bool(ok), q["mean_vel_mm_s"], HUMAN["qs_vel_mm_s"] * V, "mm/s CoP mean velocity")
    w = res.get("slow_walk")
    if w:
        ok = (not w["fell"]) and w["mean_speed_m_s"] >= HUMAN["walk_m_s"] * V
        out["slow_walk"] = (bool(ok), w["mean_speed_m_s"] if not w["fell"] else 0.0, HUMAN["walk_m_s"] * V, "m/s")
    t = res.get("turn_in_place_90")
    if t:
        done = (not t["fell"]) and abs(t["achieved_yaw_deg"]) >= 85.0
        dur = t["planned_duration_s"] if done else 99.0
        out["turn_in_place_90"] = (bool(done and dur <= HUMAN["turn_s"] * T), dur, HUMAN["turn_s"] * T, "s")
    f = res.get("forward_reach")
    if f:
        out["forward_reach"] = (bool(f["reach_m"] >= HUMAN["reach_m"] * L), f["reach_m"], HUMAN["reach_m"] * L, "m")
    a = res.get("arm_swing")
    if a:
        cand = [v for kk, v in a.items() if isinstance(v, dict) and not v["fell"]]
        best = max(cand, key=lambda v: v["p2p_deg"], default=None)
        if best is None:
            out["arm_swing"] = (False, 0.0, HUMAN["arm_p2p_deg"], "deg p2p")
        else:
            ok = best["p2p_deg"] >= HUMAN["arm_p2p_deg"] and best["peak_vel_deg_s"] >= HUMAN["arm_vel_deg_s"] * W
            out["arm_swing"] = (bool(ok), best["p2p_deg"], HUMAN["arm_p2p_deg"], "deg p2p")
            out["arm_swing_vel"] = (bool(best["peak_vel_deg_s"] >= HUMAN["arm_vel_deg_s"] * W), best["peak_vel_deg_s"],
                                    HUMAN["arm_vel_deg_s"] * W, "deg/s")
    return out


LIMITS = dict(ankle_pitch_stall_nm=4.90, ankle_rms_bar_nm=1.05, knee_peak_nm=7.0, knee_rated_nm=2.5,
              geared_ratio=2.5, note="geared ankle: stall and RMS bar x 2.5 x stage efficiency (ESTIMATE, the "
                                     "geared_ankle_study.ratings() scaling)")
ANKLES = dict(stock=("stock", 1.0), geared_eta100=("geared", 1.0), geared_eta95=("geared", 0.95))
ANKLE_ADDED_KG = dict(stock=0.0, geared=0.748)     # +374 g per ankle, two ankles (docs/ANKLE_JOINT.md section 13)


def utilisation(raw, ankle_key):
    """Worst load / limit over slow walk and turn (lower is better): ankle peak / stall, ankle RMS / RMS bar,
    knee peak / 7 N.m, knee RMS / 2.5 N.m."""
    kind, eta = ANKLES[ankle_key]
    g = LIMITS["geared_ratio"] * eta if kind == "geared" else 1.0
    out = {}
    for m in ("slow_walk", "turn_in_place_90"):
        ld = raw[m]["load"]
        out[m] = dict(ankle_peak=ld["peak_nm"]["ankle_pitch"] / (LIMITS["ankle_pitch_stall_nm"] * g),
                      ankle_rms=ld["rms_nm"]["ankle_pitch"] / (LIMITS["ankle_rms_bar_nm"] * g),
                      knee_peak=ld["peak_nm"]["knee"] / LIMITS["knee_peak_nm"],
                      knee_rms=ld["rms_nm"]["knee"] / LIMITS["knee_rated_nm"])
    worst = max(v for d in out.values() for v in d.values())
    return out, worst


def collect(run_dir, out_path):
    """Per-run JSONs <size>_<ankle_key>.json -> walking_controller_results.json with verdicts and the per-size pick."""
    res = dict(limits=LIMITS, results={}, pick={}, note="sim ESTIMATES, realistic sensing, seed 0, mid mass")
    for size in ("S", "HD-S", "M", "HD-M", "L", "HD"):
        H = json.load(open(os.path.join(HERE, f"unit1_{size}.meta.json")))["H_mm"]
        res["results"][size] = {}
        for key in ANKLES:
            f = os.path.join(run_dir, f"{size}_{key}.json")
            if not os.path.exists(f):
                continue
            raw = json.load(open(f))
            v = verdicts(raw, H)
            util, worst = utilisation(raw, key)
            res["results"][size][key] = dict(
                raw={m: raw[m] for m in MOVE_NAMES}, params=raw.get("params"),
                verdicts={m: dict(**{"pass": x[0], "value": x[1], "bar": x[2], "unit": x[3]}) for m, x in v.items()},
                n_pass=sum(1 for m in MOVE_NAMES if v[m][0]), basic_pass=all(v[m][0] for m in MOVE_NAMES),
                utilisation=util, worst_utilisation=worst)
        r = res["results"][size]
        if "stock" in r and "geared_eta100" in r:
            st, g = r["stock"], r["geared_eta100"]
            if st["n_pass"] != g["n_pass"]:
                a, rule = ("stock" if st["n_pass"] > g["n_pass"] else "geared"), "more Basic moves"
            elif abs(st["worst_utilisation"] - g["worst_utilisation"]) > 0.05:
                a, rule = ("stock" if st["worst_utilisation"] < g["worst_utilisation"] else "geared"), "margins"
            else:
                a, rule = "stock", "lighter"
            res["pick"][size] = dict(ankle=a, rule=rule, key="stock" if a == "stock" else "geared_eta100",
                                     n_pass=dict(stock=st["n_pass"], geared=g["n_pass"]),
                                     worst_utilisation=dict(stock=st["worst_utilisation"], geared=g["worst_utilisation"]))
    json.dump(res, open(out_path, "w"), indent=1, default=float)
    return res


MOVES = (("quiet_standing", quiet_standing), ("slow_walk", slow_walk), ("turn_in_place_90", turn_in_place),
         ("forward_reach", forward_reach), ("arm_swing", arm_swing))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="S")
    ap.add_argument("--mass-case", default="mid")
    ap.add_argument("--xml-dir", default=None)
    ap.add_argument("--params", default=PARAMS_JSON)
    ap.add_argument("--ankle", default="stock")
    ap.add_argument("--only", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--collect", default=None, help="directory of per-run JSONs -> walking_controller_results.json")
    a = ap.parse_args()
    if a.collect:
        collect(a.collect, a.out or os.path.join(HERE, "walking_controller_results.json"))
        return
    p = json.load(open(a.params))["sizes"][a.size]
    res = dict(size=a.size, mass_case=a.mass_case, ankle=a.ankle, xml_dir=a.xml_dir, params=p)
    for name, fn in MOVES:
        if a.only and name not in a.only.split(","):
            continue
        res[name] = fn(a.size, p, a.mass_case, a.xml_dir)
        print(name, "done", flush=True)
    json.dump(res, open(a.out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
