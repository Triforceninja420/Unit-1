"""Walk mode: one straight walk with the walk-mode controller settings, measured like a gait lab (Craig, 5:32-5:38 AM PT).

    python3 walk_mode_eval.py --size S --xml-dir <folder> --entry <json with L, tss, tds, p (controller), kneeT> --out x.json

Per run: speed (CoM travel over the steady strides / time, and planned), fall (harness fall or feet under 30 % of the
weight for 0.1 s), foot-roll timing (heel strike, foot-flat, heel-off, toe-off as % of the gait cycle, from the MuJoCo
contacts on the heel and forefoot thirds of the sole and on the toes), joint angle / moment / power over the gait cycle
(left leg, median of the full strides after the first, 51 points; anatomical signs: hip flexion +, knee flexion +, ankle
dorsiflexion +, shoulder forward +; moment per kg in the same sense; power = joint torque x velocity per kg, + = generated),
pelvis drop and rotation ranges, the ankle push-off work, the yaw moment at the stance foot (single support) and the
saturation of every joint (time at the speed-reduced torque limit, time within 1 deg of a range end, peak / stall).

HUMAN holds the average-adult reference with its sources; the robot numbers are sim ESTIMATES. Needs MuJoCo (not in CI)."""
import argparse, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

HUMAN = {
    "source": "Winter DA, The Biomechanics and Motor Control of Human Gait (1991) and Perry J, Gait Analysis (1992) normative "
              "curves, as summarised by C. Kirtley, clinicalgaitanalysis.com (kinetics course; Teach-in 2001 'Push-off & the "
              "effect of speed on gait', citing Chen 1997) and Mann, 'Dynamic Biomechanics of the Normal Foot and Ankle' "
              "(citing Winter). Key points marked ~ are approximate readings of the curves (ESTIMATE of the reading).",
    "timing": {"foot_flat_pct": "~8", "heel_off_pct": "~30-40", "toe_off_pct": "~60-62"},
    "ankle": {"strike_deg": "~0", "loading": "~5 plantarflexion at ~7%, eccentric dorsiflexor braking (no foot slap)",
              "peak_dorsiflexion_deg": "~10 at ~45%", "toe_off_plantarflexion_deg": "~15-20 at ~62%", "swing_deg": "~0",
              "peak_plantarflexor_moment_nm_per_kg": 1.6, "push_off_peak_power_w_per_kg": "1-2 (some labs ~3)",
              "push_off_work_j_per_kg": 0.21},
    "knee": {"strike_deg": "0-5", "loading_peak_deg": "15-20 at ~15%", "mid_stance_deg": "~5", "toe_off_deg": "~40",
             "swing_peak_deg": "~60 at ~73%"},
    "hip": {"strike_flexion_deg": "~30", "late_stance_extension_deg": "10-20 at ~55%", "swing_flexion_deg": "~30-35",
            "pelvic_drop_deg": "~5", "pelvic_rotation_deg": "+-4-5"},
    "arms": {"shoulder_swing_deg": "+-15-20, opposite the legs", "elbow": "slight flexion"},
}


def _euler(R):
    return (math.atan2(R[2, 1], R[2, 2]), math.asin(-max(-1.0, min(1.0, R[2, 0]))), math.atan2(R[1, 0], R[0, 0]))


def run(r, P, steps, t_start):
    import mujoco
    import dcm_walk as DW
    m, d = r.m, r.d
    g0 = r.foot_col[0]
    cx, hx = m.geom_pos[g0][0], m.geom_size[g0][0]
    fb = {s: r.body(f"{s}_foot") for s in "LR"}
    rec = []
    f6 = np.zeros(6)

    def cb(t):
        row = {"t": t, "pel": _euler(d.xmat[1].reshape(3, 3))}
        for s in "LR":
            heel = fore = False
            Rf = d.xmat[fb[s]].reshape(3, 3)
            o = d.xpos[fb[s]]
            pts, fs = [], []
            for i in range(d.ncon):
                c = d.contact[i]
                b1, b2 = m.geom_bodyid[c.geom1], m.geom_bodyid[c.geom2]
                b = b2 if b1 == 0 else (b1 if b2 == 0 else None)
                if b is None or b not in r.foot_bodies[s]:
                    continue
                mujoco.mj_contactForce(m, d, i, f6)
                fw = c.frame.reshape(3, 3).T @ f6[:3]
                if b1 != 0:
                    fw = -fw
                pts.append(c.pos.copy())
                fs.append(fw)
                if b != fb[s]:
                    fore = True
                    continue
                x = (Rf.T @ (c.pos - o))[0]
                if x < cx - 0.33 * hx:
                    heel = True
                elif x > cx + 0.33 * hx:
                    fore = True
                else:
                    heel = fore = True
            mz = 0.0
            if fs:
                F, Pp = np.array(fs), np.array(pts)
                cop = (Pp * F[:, 2:3]).sum(0) / max(F[:, 2].sum(), 1e-6)
                mz = float(sum(np.cross(p - cop, f)[2] for p, f in zip(Pp, F)))
            row[s] = (heel, fore, mz)
        rec.append(row)

    W = DW.Walker(r, P)
    W.settle()
    if callable(steps):
        steps = steps()      # built after the settle: the stance foot spacing is read from the settled pose
    log, fell = W.run(steps, t_start=t_start, on_tick=cb)
    return W, log, fell, rec


def _clean(x, k=4):
    x = x.copy()
    n, i = len(x), 0
    while i < n:
        j = i
        while j < n and x[j] == x[i]:
            j += 1
        if j - i < k and i > 0 and j < n:
            x[i:j] = x[i - 1]
        i = j
    return x


def analyse(r, log, rec, mass):
    t = np.array([row["t"] for row in rec])
    q, qd, tau = np.array(log["q"]), np.array(log["qd"]), np.array(log["tau"])
    n = min(len(t), len(q))
    t, q, qd, tau, rec = t[:n], q[:n], qd[:n], tau[:n], rec[:n]
    out = {}
    st = {}
    for s in "LR":
        H = _clean(np.array([row[s][0] for row in rec]))
        F = _clean(np.array([row[s][1] for row in rec]))
        ON = _clean(np.array([row[s][0] or row[s][1] for row in rec]))
        ev, k = [], 1
        while k < n:
            if ON[k] and not ON[k - 1]:
                e = k
                while e < n and ON[e]:
                    e += 1
                w = slice(k, min(k + 3, e))
                first = "heel" if H[w].any() and not F[w].any() else ("toe" if F[w].any() and not H[w].any() else "flat")
                fl = next((u for u in range(k, e) if H[u] and F[u]), None)
                ho = next((u for u in range(fl, e) if F[u] and not H[u]), None) if fl is not None else None
                ev.append(dict(k=k, e=e if e < n else None, first=first, flat=fl, heel_off=ho))
                k = e
            k += 1
        st[s] = ev
    full = [(a, b) for a, b in zip(st["L"][:-1], st["L"][1:]) if a["e"] is not None]
    if len(full) > 2:
        full = full[1:]
    tim = []
    for a, b in full:
        T = t[b["k"]] - t[a["k"]]
        f = lambda x: None if x is None else round(100.0 * (t[x] - t[a["k"]]) / T, 1)
        tim.append(dict(first=a["first"], flat_pct=f(a["flat"]), heel_off_pct=f(a["heel_off"]), toe_off_pct=f(a["e"]), cycle_s=round(float(T), 3)))
    med = lambda k: (float(np.median([x[k] for x in tim if x[k] is not None])) if any(x[k] is not None for x in tim) else None)
    out["foot_roll"] = dict(strides=len(tim), heel_first=sum(x["first"] == "heel" for x in tim), foot_flat_pct=med("flat_pct"),
                            heel_off_pct=med("heel_off_pct"), heel_off_strides=sum(x["heel_off_pct"] is not None for x in tim),
                            toe_off_pct=med("toe_off_pct"), cycle_s=med("cycle_s"))
    ix = r.idx
    defs = {"ankle": ("L_ankle_pitch", -1.0), "knee": ("L_knee", 1.0), "hip": ("L_hip_pitch", -1.0),
            "hip_roll": ("L_hip_roll", 1.0), "shoulder": ("L_shoulder_pitch", -1.0)}
    gp = np.linspace(0, 100, 51)
    curves = {}
    for nm, (j, sg) in defs.items():
        i = ix[j]
        A, M, Pw = [], [], []
        for a, b in full:
            sl = slice(a["k"], b["k"])
            tt = 100.0 * (t[sl] - t[a["k"]]) / (t[b["k"]] - t[a["k"]])
            A.append(np.interp(gp, tt, sg * np.degrees(q[sl, i])))
            M.append(np.interp(gp, tt, sg * tau[sl, i] / mass))
            Pw.append(np.interp(gp, tt, tau[sl, i] * qd[sl, i] / mass))
        if A:
            curves[nm] = dict(angle_deg=np.round(np.median(A, 0), 2).tolist(), moment_nm_per_kg=np.round(np.median(M, 0), 4).tolist(),
                              power_w_per_kg=np.round(np.median(Pw, 0), 4).tolist())
    out["curves_pct"] = gp.tolist()
    out["curves"] = curves
    k0 = full[0][0]["k"] if full else 0
    k1 = full[-1][1]["k"] if full else n
    pel = np.degrees(np.array([row["pel"] for row in rec[k0:k1]])) if k1 > k0 else np.zeros((1, 3))
    out["pelvis"] = dict(roll_range_deg=round(float(np.ptp(pel[:, 0])), 2), yaw_range_deg=round(float(np.ptp(pel[:, 2])), 2))
    if "ankle" in curves and out["foot_roll"]["cycle_s"]:
        pw = np.array(curves["ankle"]["power_w_per_kg"])
        sel = (gp >= 40) & (gp <= 75)
        out["ankle_push_off_work_j_per_kg"] = round(float(np.clip(pw[sel], 0, None).sum() * 0.02 * out["foot_roll"]["cycle_s"]), 4)
        out["ankle_peak_power_w_per_kg"] = round(float(pw.max()), 3)
    mz = []
    for row in rec[k0:k1]:
        on = [s for s in "LR" if row[s][0] or row[s][1]]
        if len(on) == 1:
            mz.append(abs(row[on[0]][2]))
    out["stance_yaw_moment_nm"] = dict(mean=round(float(np.mean(mz)), 4) if mz else None, p95=round(float(np.percentile(mz, 95)), 4) if mz else None)
    # ankle dorsiflexion use (the 20 deg stop is the joint's lower bound) and the toe hinge (windlass) over the steady strides
    ia = [ix[x] for x in ("L_ankle_pitch", "R_ankle_pitch")]
    qa = q[k0:k1, :][:, ia] if k1 > k0 else q[:, ia]
    lo = r.lo[ia[0]]
    it = [i for i, nm in enumerate(r.names) if "toe" in nm]
    qt = (q[k0:k1, :] if k1 > k0 else q)[:, it] if it else None
    out["dorsiflexion"] = dict(
        stop_deg=round(math.degrees(-lo), 1),
        peak_dorsi_deg=round(float(np.degrees(-qa.min())), 1),
        min_gap_to_stop_deg=round(float(np.degrees(qa.min() - lo)), 2),
        time_on_stop=round(float((qa < lo + math.radians(1)).mean()), 3),
        peak_plantar_deg=round(float(np.degrees(qa.max())), 1),
        toe_peak_dorsi_deg=(round(float(np.degrees((r.q_stand[it] - qt).max())), 1) if it else None))
    sat = {}
    groups = sorted(set(nm[2:] if nm[:2] in ("L_", "R_") else nm for nm in r.names))
    for j in groups:
        if "toe" in j:
            continue
        ii = [ix[x] for x in (f"L_{j}", f"R_{j}", j) if x in ix]
        st_, w0 = r.stall[ii[0]], r.w0[ii[0]]
        mot = (tau[:, ii] * qd[:, ii]) > 0
        av = st_ * np.clip(1 - np.abs(qd[:, ii]) / w0, 0, 1)
        u = np.where(mot, np.abs(tau[:, ii]) / np.maximum(av, 1e-6), np.abs(tau[:, ii]) / st_)
        rg = ((q[:, ii] < r.lo[ii] + math.radians(1)) | (q[:, ii] > r.hi[ii] - math.radians(1))).mean()
        sat[j] = dict(torque=round(float((u > 0.97).mean()), 3), range=round(float(rg), 3),
                      peak_over_stall=round(float(np.abs(tau[:, ii]).max() / st_), 2),
                      peak_speed_over_noload=round(float(np.abs(qd[:, ii]).max() / w0), 2))
    out["saturation"] = sat
    com = np.array(log["com"])
    tl = np.array(log["t"])
    if full:
        a, b = full[0][0]["k"], full[-1][1]["k"]
        out["speed_steady_m_s"] = round(float((com[b, 0] - com[a, 0]) / max(tl[b] - tl[a], 1e-3)), 4)
    return out


def evaluate(size, xml_dir, entry, mass_case="mid"):
    import harness
    import dcm_walk as DW
    suffix = "" if mass_case == "mid" else f"_{mass_case}"
    p = entry["p"]
    r = harness.Robot(size, mass_case, xml=os.path.join(xml_dir, f"unit1_{size}{suffix}.xml"))
    DW.add_thigh_spring(r)
    if entry.get("kneeT") is not None:
        DW.set_knee_spring(r, entry["kneeT"])
    DW.set_leg_damping(r, p.get("kv", {}))
    n, L = 10, entry["L"]

    def steps():
        _, _, feet, _ = r.stand_kinematics()
        hw = abs(feet["L"][0][1] - feet["R"][0][1])
        out_, side = [], "L"
        for k in range(n):
            out_.append(dict(side=side, dxy=(L if k < n - 1 else 0.0, hw if side == "L" else -hw), yaw=0.0, t_ss=entry["tss"], t_ds=entry["tds"]))
            side = "R" if side == "L" else "L"
        return out_
    W, log, fell, rec = run(r, p, steps, p.get("tstart", 0.4))
    ff = np.array(log["ff"]).sum(1)
    mg = float(r.m.body_subtreemass[1]) * 9.80665
    run_ = 0
    for x in ff < 0.3 * mg:
        run_ = run_ + 1 if x else 0
        if run_ >= 10:
            fell = True
            break
    out = dict(size=size, xml_dir=xml_dir, mass_kg=round(float(r.m.body_subtreemass[1]), 3), fell=bool(fell), landings=len(W.events),
               L_m=L, t_ss=entry["tss"], t_ds=entry["tds"], planned_speed_m_s=round(L / (entry["tss"] + entry["tds"]), 4),
               knee_spring_nm=entry.get("kneeT"))
    out.update(analyse(r, log, rec, float(r.m.body_subtreemass[1])))
    if fell:
        out["speed_steady_m_s"] = 0.0
    return out


UPPER_KNOBS = ("arm_amp_deg", "elbow_deg", "torso_yaw_deg", "k_ank_roll")


def margins(size, xml_dir, entry, mass_case="mid", geared=False):
    """Walk-mode walk and the Basic 90 deg turn (its own tuned timing and gains plus the walk-mode upper-body settings),
    with walk_margins.py's ZMP margin and peak torque / limit, and the standing push margins (stand mode)."""
    import dcm_basic as B
    import walk_margins as WM
    B.KNEE_SPRING_NM = entry.get("kneeT")
    p = json.load(open(os.path.join(HERE, "dcm_walk_params.json")))["sizes"][size]
    base = p["geared"] if geared else p
    pp = dict(walk=dict(L=entry["L"], t_ss=entry["tss"], t_ds=entry["tds"], ctrl=entry["p"]),
              turn=json.loads(json.dumps(base["turn"])))
    pp["turn"].setdefault("ctrl", {})
    for k in UPPER_KNOBS:
        if k in entry["p"]:
            pp["turn"]["ctrl"][k] = entry["p"][k]
    out = dict(walk=WM.run(size, pp, "walk", xml_dir, mass_case, geared), turn=WM.run(size, pp, "turn", xml_dir, mass_case, geared))
    turn_plain = dict(walk=dict(base["walk"]), turn=json.loads(json.dumps(base["turn"])))
    out["turn_basic_controller"] = WM.run(size, turn_plain, "turn", xml_dir, mass_case, geared)
    pp["stand"] = {}
    out["push_fwd"] = WM.push_margin(size, pp, xml_dir, mass_case, 1)
    out["push_back"] = WM.push_margin(size, pp, xml_dir, mass_case, -1)
    B.KNEE_SPRING_NM = None
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="S")
    ap.add_argument("--xml-dir", required=True)
    ap.add_argument("--entry", required=True)
    ap.add_argument("--mass-case", default="mid")
    ap.add_argument("--out", required=True)
    ap.add_argument("--margins", action="store_true")
    ap.add_argument("--geared", action="store_true")
    a = ap.parse_args()
    o = evaluate(a.size, a.xml_dir, json.load(open(a.entry)), a.mass_case)
    if a.margins:
        o["margins"] = margins(a.size, a.xml_dir, json.load(open(a.entry)), a.mass_case, a.geared)
    json.dump(o, open(a.out, "w"), indent=1, default=float)
    print(json.dumps({k: o[k] for k in ("size", "fell", "speed_steady_m_s", "planned_speed_m_s", "foot_roll")}))
