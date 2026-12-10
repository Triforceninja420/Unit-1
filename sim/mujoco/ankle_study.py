"""Step 3 ankle study: is the stock STS3250 enough, does the geared STS3250 + 2.5:1 (180 deg/s) pass, and what ankle
torque does each size need (peak, continuous, with and without the toes)?

    python sim/mujoco/ankle_study.py [--out ankle_study] [--workers 8]

Models first: build_model.py --size X --mass-case Y --ankle stock --tag _stock, and --ankle geared --tag _geared
(sizes S, HD-S, M, HD-M, L, HD; mass cases mid and high), and for the sensitivity --ankle geared --stage-eff 0.92
--stage-backlash-deg 0.41 --tag _gsens at HD-M, L and HD (high).

Both actuator variants get the same closed-loop output stiffness and damping (the servo P / D registers are set for it)
and the realism the stock model lacked until now: the STS3250 rotor inertia reflected through its 1/345 gearbox
(ESTIMATE) and its 0.5 deg datasheet backlash; the geared one adds the stage of docs/mechanical/ANKLE_STAGE.md (2.5:1, efficiency
0.95, 3.6e-5 kg.m^2, gear backlash 0.30 deg that the servo encoder does not see, 2 x 187 g per leg on the shin).
Controller: step 2 balance.py, realistic sensing (sensors.py), 100 Hz. Scenarios (high mass unless noted):
  stand   30 s quiet standing (mid and high)
  oneleg  CoM over the left foot (2 s), right foot up 2 cm (1 s), 10 s hold, down (1 s), back (2 s)
  wshift  slow side-to-side weight shift: 80 % of the half stance width, 4 s period, 3 cycles
  push    0.1 s horizontal push at the pelvis after 1 s, forward / backward / sideways; the largest survived impulse
          by bisection (9 steps, about 0.08 N.s resolution; survival is not perfectly monotonic near the limit, so
          differences under about 0.2 N.s are noise)
Loads exclude the first second (settle -> controller hand-over). One-leg peaks and RMS are for the stance foot; the
swing ankle steps its reference at lift-off and slams at touch-down (gait finding for step 5, reported separately).
All numbers are sim ESTIMATES (no bench data)."""
import argparse
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SIZES = ("S", "HD-S", "M", "HD-M", "L", "HD")
GEARED_SIZES = ("HD-M", "L", "HD")          # Craig 11:21 PM PT approval list
ONELEG = {"wait": 1.0, "tl": 1.0}
BAR_SWAY = 4.54


def _lower(pl, com0, k=1.5):
    """Keep the unloaded leg reachable when the pelvis moves sideways at a fixed height (otherwise that knee is driven
    straight, a singular IK pose): lower the pelvis by k x ys^2 / (2 z_hip)."""
    ys = pl["com"][:, 1] - com0[1]
    pl["pel_z"] = pl["pel_z"] - k * ys ** 2 / (2 * pl["pel_z"])


def run(size, case, ankle, scen, kw):
    import balance as B
    import basic_tier as bt
    import gait
    import metrics
    import sensors as SN
    from harness import Robot
    suf = "" if case == "mid" else "_" + case
    tag = "" if ankle in ("ideal", "default") else "_" + ankle      # default = the model build_model writes by default
    r = Robot(xml=os.path.join(HERE, f"unit1_{size}{suf}{tag}.xml"))
    toes = kw.get("toes", True)
    B.apply_gains(r, kw.get("damping"), toe_soft=1.0)
    bt.settle(r)
    bal = B.Balance(r, None, use_toes=toes, toe_soft=B.TOE_SOFT if toes else 1.0, damping=kw.get("damping"))
    pel0, R0, feet0, com0 = r.stand_kinematics()
    ext, hold = None, None
    if scen == "stand":
        pl = gait.hold_plan(r, kw.get("T", 30.0))
    elif scen == "push":
        pl = gait.hold_plan(r, 4.0)
        vec = np.array(dict(fwd=(1, 0), back=(-1, 0), lat=(0, 1))[kw["dir"]], float)
        F = kw["F"]

        def ext(i, q):
            r.d.xfrc_applied[1, :2] = vec * F if 100 <= i < 110 else 0.0
            return q
    elif scen == "wshift":
        half = abs(feet0["L"][0][1] - feet0["R"][0][1]) / 2
        a, P = 0.8 * half, 4.0

        def cf(t):
            return com0[:2] + np.array([0.0, a * math.sin(2 * math.pi * min(t, 3 * P) / P)])
        pl = gait.hold_plan(r, 3 * P + 1.0, cf)
        _lower(pl, com0)
    elif scen == "oneleg":
        tgt = feet0["L"][0][:2] + np.array([0.01, 0.0])
        Tsh, Tl, Th, W = 2.0, kw.get("tl", 1.0), kw.get("hold", 10.0), kw.get("wait", 1.0)
        T = Tsh + W + 2 * Tl + Th + Tsh + 1.0
        t_back = Tsh + W + 2 * Tl + Th

        def cf(t):
            if t < Tsh:
                f = 0.5 - 0.5 * math.cos(math.pi * t / Tsh)
            elif t < t_back:
                f = 1.0
            elif t < t_back + Tsh:
                f = 0.5 + 0.5 * math.cos(math.pi * (t - t_back) / Tsh)
            else:
                f = 0.0
            return com0[:2] + f * (tgt - com0[:2])
        pl = gait.hold_plan(r, T, cf)
        _lower(pl, com0)
        z = pl["foot"]["R"][:, 2].copy()
        t0 = Tsh + W
        for i, t in enumerate(pl["t"]):
            if t0 <= t < t0 + Tl:
                z[i] += 0.02 * (t - t0) / Tl
            elif t0 + Tl <= t < t0 + Tl + Th:
                z[i] += 0.02
            elif t0 + Tl + Th <= t < t0 + 2 * Tl + Th:
                z[i] += 0.02 * (1 - (t - t0 - Tl - Th) / Tl)
        pl["foot"]["R"][:, 2] = z
        hold = (t0 + Tl + 1.0, t0 + Tl + Th)
    sens = SN.Sensors(r, seed=kw.get("seed", 0))
    log, fell = gait.execute(r, pl, extra=ext, sens=sens, bal=bal, feedback=0.0, posture=0.0, ank=(0, 0), ank_roll=(0, 0), gff=1.0)
    tau = np.asarray(log["tau"])
    t = np.asarray(log["t"]) - log["t"][0]
    sel = t >= 1.0
    ia = {s: (r.idx[f"{s}_ankle_pitch"], r.idx[f"{s}_ankle_roll"]) for s in "LR"}
    it = [r.idx[f"{s}_toe{k}"] for s in "LR" for k in range(1, 6)]
    sides = "L" if scen == "oneleg" else "LR"
    P = [ia[s][0] for s in sides]
    Rr = [ia[s][1] for s in sides]
    a = np.abs(tau[sel])
    out = dict(size=size, case=case, ankle=ankle, scen=scen, kw=kw, fell=bool(fell), t_end=float(t[-1]),
               mass_kg=float(r.m.body_subtreemass[1]), stall_nm=float(r.stall[P[0]]), noload_rad_s=float(r.w0[P[0]]),
               cont_nm=float(r.meta["servos"][r.acts[P[0]]["servo"]]["cont_nm"]),
               pitch_peak=float(a[:, P].max()), roll_peak=float(a[:, Rr].max()),
               pitch_rms=float(np.sqrt((tau[sel][:, P] ** 2).mean(0)).max()), roll_rms=float(np.sqrt((tau[sel][:, Rr] ** 2).mean(0)).max()),
               toe_peak=float(a[:, it].max()), qd_pitch_peak=float(r.qd_peak[P].max()), qd_roll_peak=float(r.qd_peak[Rr].max()))
    if scen == "stand":
        out["sway_mm_s"] = metrics.cop_sway(np.asarray(log["cop"])[100:], 0.01)["mean_vel_mm_s"]
    if hold:
        hs = (t >= hold[0]) & (t < hold[1])
        out.update(hold_pitch_rms=float(np.sqrt((tau[hs][:, ia["L"][0]] ** 2).mean())), hold_roll_rms=float(np.sqrt((tau[hs][:, ia["L"][1]] ** 2).mean())),
                   hold_pitch_peak=float(np.abs(tau[hs][:, ia["L"][0]]).max()), hold_roll_peak=float(np.abs(tau[hs][:, ia["L"][1]]).max()),
                   swing_pitch_peak=float(a[:, ia["R"][0]].max()), swing_qd_pitch_peak=float(r.qd_peak[ia["R"][0]]))
    return out


def job(args):
    size, case, ankle, scen, kw = args
    if scen != "push":
        return run(size, case, ankle, scen, kw)
    lo, hi, best = 0.0, 400.0, None
    for _ in range(9):
        mid = 0.5 * (lo + hi)
        o = run(size, case, ankle, "push", dict(kw, F=mid))
        if o["fell"]:
            hi = mid
        else:
            lo, best = mid, o
    o = best or dict(size=size, case=case, ankle=ankle, scen="push", kw=kw, fell=True)
    o.update(max_push_n=lo, max_impulse_ns=lo * 0.1)
    return o


def jobs():
    out = []
    for sz in SIZES:
        for an in ("stock", "geared"):
            for toes in (True, False):
                t = {} if toes else {"toes": False}
                if toes:
                    out.append((sz, "mid", an, "stand", dict(t)))
                out.append((sz, "high", an, "stand", dict(t)))
                out.append((sz, "high", an, "oneleg", dict(ONELEG, **t)))
                out.append((sz, "high", an, "wshift", dict(t)))
                for d in (("fwd", "back", "lat") if toes else ("fwd", "back")):
                    out.append((sz, "high", an, "push", dict(t, dir=d)))
    for sz in GEARED_SIZES:     # sensitivity: stage efficiency 0.92, gear backlash 0.41 deg (docs/mechanical/ANKLE_STAGE.md ranges)
        out += [(sz, "high", "gsens", "stand", {}), (sz, "high", "gsens", "oneleg", dict(ONELEG)), (sz, "high", "gsens", "wshift", {})]
        out += [(sz, "high", "gsens", "push", dict(dir=d)) for d in ("fwd", "back", "lat")]
        for an in ("stock", "geared"):   # low ankle-pitch D: does the standing D-gain set hide speed demand?
            out += [(sz, "high", an, "push", dict(dir=d, damping=dict(roll=8.0, ankle_pitch=1.0), tag="lowD")) for d in ("fwd", "lat")]
    return out


def pick(rows, **k):
    for o in rows:
        kw = o.get("kw", {})
        if all((kw.get(a, True if a == "toes" else None) if a in ("toes", "dir", "tag") else o.get(a)) == v for a, v in k.items()):
            return o
    return None


def report(rows):
    md = []
    w = md.append
    g = lambda **k: pick(rows, **k)  # noqa: E731
    w("# Step 3 ankle study: stock STS3250 vs STS3250 + 2.5:1, every size (generated by ankle_study.py)")
    w("")
    w("All numbers are sim ESTIMATES (MuJoCo, realistic sensing, step 2 balance controller; high mass unless noted). "
      "Stock = STS3250 4.90 N·m stall, 1.57 N·m rated, 7.85 rad/s; geared = STS3250 + 2.5:1 (docs/mechanical/ANKLE_STAGE.md: "
      "η 0.95, 11.65 N·m stall, 3.73 N·m rated, 3.14 rad/s = 180 °/s). Both with rotor inertia and backlash (ESTIMATES, see "
      "the script docstring). HD-S and HD-M are the size-ladder proposal rows (sim only).")
    w("")
    w("## 1. Falls and push tolerance")
    w("")
    w("Largest 0.1 s push survived, impulse N·s (bisection, about 0.08 N·s steps; differences under about 0.2 N·s are noise).")
    w("")
    w("| Size | kg (high) | Falls in any case (stock / geared) | Forward, toes on (stock / geared) | Backward | Sideways | Forward, toes off | Backward, toes off |")
    w("| :--- | ---: | :--- | :--- | :--- | :--- | :--- | :--- |")
    for sz in SIZES:
        fs = {an: [f"{o['scen']}{' ' + o['kw'].get('dir', '') if o['scen'] == 'push' else ''}" for o in rows
                   if o["size"] == sz and o["ankle"] == an and o["scen"] != "push" and o.get("fell")] for an in ("stock", "geared")}
        p = lambda an, d, toes=True: g(size=sz, ankle=an, scen="push", dir=d, toes=toes, tag=None)["max_impulse_ns"]  # noqa: E731
        w(f"| {sz} | {g(size=sz, ankle='stock', scen='stand', case='high')['mass_kg']:.2f} | {', '.join(fs['stock']) or 'none'} / {', '.join(fs['geared']) or 'none'} | "
          + " | ".join(f"{p('stock', d, t):.2f} / {p('geared', d, t):.2f}" for d, t in (("fwd", True), ("back", True), ("lat", True), ("fwd", False), ("back", False))) + " |")
    w("")
    w("## 2. Speed check (geared, 180 °/s = 3.14 rad/s available)")
    w("")
    w("Peak ankle speed demanded over all cases (toes on), and the torque the geared ankle can give at that speed "
      "(linear torque-speed line) against the peak torque demanded. lowD = the same pushes with the ankle-pitch D gain "
      "at × 1 instead of the standing set (the sim's damping caps joint speed, so this checks it is not hiding demand).")
    w("")
    w("| Size | Peak pitch speed, stock / geared (rad/s) | Peak roll speed, geared | Geared: torque available at that speed / peak demanded (N·m) | lowD pushes: peak speed, geared (rad/s) / peak torque (N·m) / falls |")
    w("| :--- | :--- | :--- | :--- | :--- |")
    for sz in SIZES:
        ok = lambda o: "qd_pitch_peak" in o  # noqa: E731
        rs = {an: [o for o in rows if o["size"] == sz and o["ankle"] == an and ok(o) and o["kw"].get("toes", True) and not o["kw"].get("tag")] for an in ("stock", "geared")}
        qs = max(o["qd_pitch_peak"] for o in rs["stock"])
        qg = max(o["qd_pitch_peak"] for o in rs["geared"])
        qr = max(o["qd_roll_peak"] for o in rs["geared"])
        tg = max(max(o["pitch_peak"], o["roll_peak"]) for o in rs["geared"])
        st, w0 = rs["geared"][0]["stall_nm"], rs["geared"][0]["noload_rad_s"]
        avail = st * (1 - max(qg, qr) / w0)
        low = [o for o in rows if o["size"] == sz and o["ankle"] == "geared" and o["kw"].get("tag") == "lowD"]
        lows = (f"{max(o['qd_pitch_peak'] for o in low):.2f} / {max(o['pitch_peak'] for o in low):.2f} / "
                f"{'none' if not any(o.get('fell') for o in low) else 'yes'}") if low else "-"
        w(f"| {sz} | {qs:.2f} / {qg:.2f} | {qr:.2f} | {avail:.1f} / {tg:.2f} | {lows} |")
    w("")
    w("## 3. Ankle torque need per size (for the ankle job to size against)")
    w("")
    w("Measured with the geared ankle (it does not saturate, so these are demands, not limits). Peak = the largest "
      "torque in any case (stand, one-leg incl. lift-off and touch-down, weight shift, the largest survived pushes). "
      "Continuous = the largest RMS over a sustained case (30 s stand, 10 s one-leg hold, 13 s weight shift). "
      "Toe offload = toes off − toes on (pushes compared at each run's own largest survived push).")
    w("")
    w("| Size | Pitch peak, toes on / off (N·m) | Toe offload, pitch peak | Pitch continuous, toes on / off | Toe offload, pitch continuous | Roll peak | Roll continuous | Stock rated 1.57: pitch / roll continuous ÷ rated | Stock 4.90: pitch / roll peak ÷ stall |")
    w("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    need = {}
    for sz in SIZES:
        def agg(an, toes):
            os_ = [o for o in rows if o["size"] == sz and o["ankle"] == an and o["kw"].get("toes", True) == toes and not o["kw"].get("tag")
                   and o["case"] == "high" and "pitch_peak" in o]
            pk = max(o["pitch_peak"] for o in os_)
            rpk = max(o["roll_peak"] for o in os_)
            sus = [o for o in os_ if o["scen"] in ("stand", "oneleg", "wshift")]
            cont = max(max(o["pitch_rms"] if o["scen"] != "oneleg" else o["hold_pitch_rms"], 0) for o in sus)
            rcont = max(max(o["roll_rms"] if o["scen"] != "oneleg" else o["hold_roll_rms"], 0) for o in sus)
            return pk, cont, rpk, rcont
        on, off = agg("geared", True), agg("geared", False)
        so = agg("stock", True)
        need[sz] = dict(pitch_peak=on[0], pitch_peak_toes_off=off[0], pitch_cont=on[1], pitch_cont_toes_off=off[1], roll_peak=on[2], roll_cont=on[3],
                        stock_pitch_cont_ratio=so[1] / 1.569064, stock_roll_cont_ratio=so[3] / 1.569064,
                        stock_pitch_peak_ratio=so[0] / 4.903325, stock_roll_peak_ratio=so[2] / 4.903325)
        d1, d2 = off[0] - on[0], off[1] - on[1]
        w(f"| {sz} | {on[0]:.2f} / {off[0]:.2f} | {d1:+.2f} N·m ({100 * d1 / off[0]:+.0f} %) | {on[1]:.2f} / {off[1]:.2f} | {d2:+.2f} N·m ({100 * d2 / off[1]:+.0f} %) | "
          f"{on[2]:.2f} | {on[3]:.2f} | {so[1] / 1.569064:.2f} / {so[3] / 1.569064:.2f} | {so[0] / 4.903325:.2f} / {so[2] / 4.903325:.2f} |")
    w("")
    w("## 4. Per case (stock / geared)")
    w("")
    w("| Size | Case | Result | Sway mm/s | Pitch peak N·m | Pitch RMS N·m | Roll peak N·m | Roll RMS N·m | Peak pitch speed rad/s | Toe peak N·m |")
    w("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    for sz in SIZES:
        for sc, case, lab in (("stand", "mid", "stand, mid mass"), ("stand", "high", "stand"), ("oneleg", "high", "one-leg (hold RMS)"), ("wshift", "high", "weight shift"),
                              ("push", "high", "push fwd"), ("push", "high", "push back"), ("push", "high", "push side")):
            d = {"push fwd": "fwd", "push back": "back", "push side": "lat"}.get(lab)
            o = [g(size=sz, ankle=an, scen=sc, case=case, dir=d, toes=True, tag=None) for an in ("stock", "geared")]
            f = lambda k, fm="{:.2f}": " / ".join(fm.format(x[k]) if x and x.get(k) is not None else "-" for x in o)  # noqa: E731
            res = " / ".join("FELL" if x.get("fell") else "ok" for x in o)
            rmsk, rrk = ("hold_pitch_rms", "hold_roll_rms") if sc == "oneleg" else ("pitch_rms", "roll_rms")
            w(f"| {sz} | {lab} | {res} | {f('sway_mm_s', '{:.1f}') if sc == 'stand' else '-'} | {f('pitch_peak')} | {f(rmsk)} | {f('roll_peak')} | {f(rrk)} | {f('qd_pitch_peak')} | {f('toe_peak', '{:.3f}')} |")
    w("")
    w("## 5. Sensitivity of the geared result (stage efficiency 0.92, gear backlash 0.41°)")
    w("")
    w("| Size | Stand sway | Weight shift roll RMS | One-leg hold pitch RMS | Push fwd / back / side (N·s) | Falls |")
    w("| :--- | :--- | :--- | :--- | :--- | :--- |")
    for sz in GEARED_SIZES:
        s_ = lambda sc, d=None: g(size=sz, ankle="gsens", scen=sc, dir=d)  # noqa: E731
        fl = [o["scen"] for o in rows if o["size"] == sz and o["ankle"] == "gsens" and o.get("fell") and o["scen"] != "push"]
        w(f"| {sz} | {s_('stand')['sway_mm_s']:.1f} | {s_('wshift')['roll_rms']:.2f} | {s_('oneleg')['hold_pitch_rms']:.2f} | "
          f"{s_('push', 'fwd')['max_impulse_ns']:.2f} / {s_('push', 'back')['max_impulse_ns']:.2f} / {s_('push', 'lat')['max_impulse_ns']:.2f} | {', '.join(fl) or 'none'} |")
    w("")
    w("## 6. Swing ankle at lift-off and touch-down (one-leg case; gait finding, not an ankle-sizing input)")
    w("")
    w("| Size | Swing ankle pitch peak, stock / geared (N·m) | Swing ankle peak speed, stock / geared (rad/s) |")
    w("| :--- | :--- | :--- |")
    for sz in SIZES:
        o = [g(size=sz, ankle=an, scen="oneleg", toes=True, tag=None) for an in ("stock", "geared")]
        w(f"| {sz} | {o[0]['swing_pitch_peak']:.2f} / {o[1]['swing_pitch_peak']:.2f} | {o[0]['swing_qd_pitch_peak']:.2f} / {o[1]['swing_qd_pitch_peak']:.2f} |")
    return "\n".join(md) + "\n", need


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "results", "ankle_study"))
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    js = jobs()
    with ProcessPoolExecutor(a.workers) as ex:
        rows = list(ex.map(job, js))
    md, need = report(rows)
    json.dump(dict(rows=rows, need=need), open(a.out + ".json", "w"), indent=1)
    open(a.out + ".md", "w").write(md)
    print(md)


if __name__ == "__main__":
    main()
