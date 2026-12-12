"""Practice-only re-tune of the walk controller for the AK45-10 hip pitch (OPEN_FLAGS E114 items 3 and 5; Jade, 2026-12-11).

The hip pitch of record moved from the MX-64AT to the CubeMars AK45-10 at all six sizes (docs/DECISIONS.md, 2026-12-11 9:59 PM PT,
pick A). The pass-8 walk models and picks of record were built and tuned with the MX-64AT. This script

1. derives AK45-10 hip-pitch walk models from the pass-8 clrfull_<size> models (derive()): the hip pitch servo item on the hip-roll
   body becomes the AK45-10 (262 g, 53 x 53 x 43 mm box, sim/mujoco/servos.py), so each hip pitch gains 127 g (2 x 127 = 254 g per
   robot, the sim/sim_mass.py hip_pitch_net_g line, ESTIMATE until the hip block is redrawn); the hip pitch joint gets the knee's
   AK45-10 armature and damping; the motor range is +-7.0 N m; the actuator table (meta) gets the AK45-10 stall 7.0 N m, kp, kv and
   no-load speed, exactly as the knee row (build_model.py HIP_PITCH_SERVO = "AK45-10" gives the same actuator). Joint axes and the
   hip block geometry are NOT changed (the hip block redraw is for the fabricator);
2. runs the pass-8 picks on those models over the PRACTICE sets only (ROBUST + TUNE on the level floor and FLOOR_TUNE x seed0,
   fidelity.practice_episodes(), 30 runs per size), with the pass-8 runner and pass rule (fidelity._job variant "base", fidelity.strict);
3. re-tunes: per size, candidate 0 is the pick with its hip-pitch control law scaled back to the MX-64AT numbers
   (mx_equivalent()), and k - 1 random draws around it (candidates()); each is screened on the level ROBUST seeds 0-2, and the best
   one (or the pass-8 pick when no candidate beats it) is run on the full practice set.

HELD-OUT RULE: every held-out set (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, the stair
held-out set) stays clean. Every episode passes fidelity.assert_practice() before it runs, and nothing here can run a held-out
episode. No validation is run: validation is one-shot only, on Craig's say-so. The counts written here are PRACTICE-ONLY MuJoCo sim
ESTIMATES; they are not walk pass counts of record.

    python3 hip_ak45_retune.py derive [--src /workspace/walkctl/models8] [--dst DIR]
    python3 hip_ak45_retune.py run [--dst DIR] [--k 6] [--sizes S,M]      (one worker; about 2-3 s per run)
"""
import argparse
import copy
import json
import math
import os
import random
import sys
import time
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import servos as SV  # noqa: E402

SIZES = ("S", "HD-S", "M", "HD-M", "L", "HD")
RESULTS = os.path.join(HERE, "results", "hip_ak45_retune_practice.json")
SRC_MODELS = os.environ.get("PASS8_MODELS", "/workspace/walkctl/models8")
DST_MODELS = os.environ.get("HIP_AK45_MODELS", "/workspace/hip-flags/models_ak45hip")
AK = SV.SERVOS["AK45-10"]
MX = SV.SERVOS["MX-64AT"]
HIP_NET_G = AK["mass_g"] - MX["mass_g"]            # 127 g per hip pitch, 254 g per robot (ESTIMATE until the hip block redraw)
SCREEN = ("seed0", "seed1", "seed2")               # level ROBUST seeds used to screen candidates (practice)
KV_HIP_RANGE = (0.6, 1.4)                          # hip-pitch kv / kp multiplier factors drawn per candidate (log-uniform)
TAC_HIP_RANGE = (0.8, 2.0)                         # hip-pitch rate-limit / governor factors of the torque-aware layer
MX_KP, MX_KV = 20.0 * MX["stall_nm"], 0.3 * MX["stall_nm"]       # build_model.py: kp = 20 x stall, kv = 0.3 x stall (the meta tables)
AK_KP, AK_KV = 20.0 * AK["stall_nm"], 0.3 * AK["stall_nm"]
W_RATIO = (MX["noload_rpm"] * 2 * math.pi / 60) / (AK["noload_rpm"] * 2 * math.pi / 60)   # 6.306 / 14.530 rad/s


def _f(x):
    return f"{x:.6g}"


def derive(src_xml, dst_xml, size):
    """AK45-10 hip-pitch copy of a pass-8 clrfull model (XML and meta). Returns a dict of what changed."""
    tree = ET.parse(src_xml)
    root = tree.getroot()
    bodies = {b.get("name"): b for b in root.iter("body")}
    knee = next(j for j in root.iter("joint") if j.get("name") == "L_knee")
    w, hh, dd = AK["dims_mm"]
    mw, mh, md = MX["dims_mm"]
    changed = []
    for side in ("L", "R"):
        hr = bodies[f"{side}_hip_roll"]
        cand = [g for g in hr.findall("geom") if abs(float(g.get("mass", "0")) - MX["mass_g"] / 1000) < 1e-9 and
                [round(float(x), 5) for x in g.get("size").split()] == [round(md / 2000, 5), round(mw / 2000, 5), round(mh / 2000, 5)]]
        assert len(cand) == 1, (side, [g.get("name") for g in cand])
        g = cand[0]
        g.set("mass", _f(AK["mass_g"] / 1000))
        g.set("size", " ".join(_f(x / 2000) for x in (dd, w, hh)))
        jt = next(j for j in root.iter("joint") if j.get("name") == f"{side}_hip_pitch")
        jt.set("armature", knee.get("armature"))
        jt.set("damping", knee.get("damping"))
        mo = next(m for m in root.iter("motor") if m.get("joint") == f"{side}_hip_pitch")
        mo.set("ctrlrange", f"{-AK['stall_nm']:g} {AK['stall_nm']:g}")
        changed.append(g.get("name"))
    os.makedirs(os.path.dirname(dst_xml), exist_ok=True)
    tree.write(dst_xml)
    meta = json.load(open(src_xml.replace(".xml", ".meta.json")))
    kn = next(a for a in meta["actuators"] if a["joint"] == "L_knee")
    for a in meta["actuators"]:
        if a["group"] == "hip_pitch":
            a.update(servo="AK45-10", stall_nm=kn["stall_nm"], kp=kn["kp"], kv=kn["kv"], noload_rad_s=kn["noload_rad_s"])
    meta["total_mass_kg_input"] = meta["total_mass_kg_input"] + 2 * HIP_NET_G / 1000
    for side in ("L", "R"):
        meta["body_mass_kg"][f"{side}_hip_roll"] += HIP_NET_G / 1000
    meta["hip_pitch_ak45"] = dict(src=os.path.relpath(src_xml, SRC_MODELS) if src_xml.startswith(SRC_MODELS) else src_xml,
                                  net_g_per_hip=HIP_NET_G, geoms=changed, note="ESTIMATE: hip block geometry not redrawn")
    json.dump(meta, open(dst_xml.replace(".xml", ".meta.json"), "w"), indent=1)
    return dict(size=size, geoms=changed, net_g=2 * HIP_NET_G, total_kg=meta["total_mass_kg_input"])


def derive_all(src=SRC_MODELS, dst=DST_MODELS, sizes=SIZES):
    return [derive(os.path.join(src, f"clrfull_{n}", f"unit1_{n}.xml"), os.path.join(dst, f"clrfull_{n}", f"unit1_{n}.xml"), n) for n in sizes]


def mx_equivalent(pick):
    """The pass-8 pick with the hip-pitch control law scaled back to the MX-64AT's numbers on the AK45-10 model: kv and kp
    multipliers MX / AK45 and the torque-aware layer's hip-pitch rate limit and speed governor at the MX-64AT no-load speed."""
    e = copy.deepcopy(pick)
    kv = dict(e["p"].get("kv") or {})
    kv["hip_pitch"] = float(kv.get("hip_pitch", 1.0)) * MX_KV / AK_KV
    e["p"]["kv"] = kv
    km = dict(e["p"].get("kp_mult") or {})
    km["hip_pitch"] = float(km.get("hip_pitch", 1.0)) * MX_KP / AK_KP
    e["p"]["kp_mult"] = km
    if e["p"].get("tac"):
        t = dict(e["p"]["tac"])
        t["hip_pitch"] = dict(vf=t["vf"] * W_RATIO, vs=min(1.0, t["vs"] * W_RATIO))
        e["p"]["tac"] = t
    return e


def candidates(n, pick, k, seed=20261211):
    """Candidate 0 = mx_equivalent(pick); then k - 1 random draws around it: fidelity.RETUNE_KEYS x U(0.85, 1.15), g.t_min x
    U(0.95, 1.05), the hip-pitch kv and kp multipliers x U(0.6, 1.4) (log-uniform) and the hip-pitch rate limit and speed governor
    of the torque-aware layer x U(0.8, 2.0). Practice only (the caller screens them on ROBUST seeds)."""
    import fidelity as F
    F.assert_practice("PRACTICE")
    rng = random.Random(seed + 101 * SIZES.index(n))
    base = mx_equivalent(pick)
    out = [base]
    lu = lambda lo, hi: math.exp(rng.uniform(math.log(lo), math.log(hi)))
    for _ in range(k - 1):
        e = copy.deepcopy(base)
        for kk in F.RETUNE_KEYS:
            v = e["p"].get(kk)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                e["p"][kk] = v * rng.uniform(0.85, 1.15)
            elif isinstance(v, list):
                e["p"][kk] = [x * rng.uniform(0.85, 1.15) for x in v]
        e["g"]["t_min"] = e["g"]["t_min"] * rng.uniform(0.95, 1.05)
        e["p"]["kv"]["hip_pitch"] *= lu(*KV_HIP_RANGE)
        e["p"]["kp_mult"]["hip_pitch"] *= lu(*KV_HIP_RANGE)
        if e["p"].get("tac"):
            t = e["p"]["tac"]["hip_pitch"]
            t["vf"] *= rng.uniform(*TAC_HIP_RANGE)
            t["vs"] = min(1.0, t["vs"] * rng.uniform(*TAC_HIP_RANGE))
        out.append(e)
    return out


def _use_models(dst):
    import w3
    import sensors
    if not hasattr(sensors, "_fid_delay0"):
        sensors._fid_delay0 = sensors.CMD_DELAY_S
    w3.MODELS = dst
    w3._fid_orig = (dst, getattr(w3, "_fid_orig", (None, w3.install_servo))[1])


def run_eps(n, pick, eps, dst):
    import fidelity as F
    F.assert_practice("PRACTICE", [(nm, pv) + ((fl,) if fl else ()) for _, nm, pv, fl in eps])
    _use_models(dst)
    rows = []
    for grp, nm, pv, fl in eps:
        _, res = F._job((n, "base", grp, nm, pv, fl, pick))
        rows.append(dict(size=n, group=grp, run=nm, **res))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["derive", "run"])
    ap.add_argument("--src", default=SRC_MODELS)
    ap.add_argument("--dst", default=DST_MODELS)
    ap.add_argument("--k", type=int, default=24)
    ap.add_argument("--sizes", default=",".join(SIZES))
    ap.add_argument("--out", default=RESULTS)
    a = ap.parse_args(argv)
    sizes = tuple(a.sizes.split(","))
    if a.cmd == "derive":
        print(json.dumps(derive_all(a.src, a.dst, sizes), indent=1))
        return 0
    import fidelity as F
    eps = F.practice_episodes()
    screen = [e for e in eps if e[0] == "robust" and e[1] in SCREEN]
    out = json.load(open(a.out)) if os.path.exists(a.out) else dict(sizes={})
    out.update(what="AK45-10 hip pitch, practice-only re-tune of the pass-8 walk controller (OPEN_FLAGS E114)",
               rule="fidelity.strict: no fall, clearance >= 20 mm, end tilt <= 10 deg", label="PRACTICE-ONLY MuJoCo sim ESTIMATES; not pass counts of record",
               held_out="not run, not tuned on (HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9, FLOOR_EVAL10, STAND_EVAL9, eval_sets9, stair held-out)",
               practice_sets="ROBUST + TUNE (level) and FLOOR_TUNE x seed0: 30 runs per size", k=a.k, screen=list(SCREEN),
               kv_hip_range=list(KV_HIP_RANGE), models="derive(): pass-8 clrfull models with the AK45-10 hip pitch, +127 g per hip (ESTIMATE)")
    for n in sizes:
        t0 = time.time()
        pick = F._pick(n)
        rows0 = run_eps(n, pick, eps, a.dst)
        sc0 = F._score([r for r in rows0 if r["group"] == "robust" and r["run"] in SCREEN])
        best, best_sc, scr = None, sc0, []
        for i, c in enumerate(candidates(n, pick, a.k)):
            rr = run_eps(n, c, screen, a.dst)
            sc = F._score(rr)
            scr.append(dict(i=i, strict=sc[0], mean_sp=round(sc[1], 4), kv_hip=round(c["p"]["kv"]["hip_pitch"], 4)))
            if sc > best_sc:
                best, best_sc = (i, c), sc
        rows1 = run_eps(n, best[1], eps, a.dst) if best else rows0
        out["sizes"][n] = dict(pick8_on_ak45=F._agg(rows0), retuned=F._agg(rows1), screen_pick8=dict(strict=sc0[0], mean_sp=round(sc0[1], 4)),
                               screen=scr, chosen=(best[0] if best else "pick8"), chosen_params=(best[1] if best else None),
                               runs_pick8=rows0, runs_retuned=rows1 if best else None, wall_s=round(time.time() - t0, 1))
        json.dump(out, open(a.out, "w"), indent=1)
        print(n, out["sizes"][n]["pick8_on_ak45"]["practice_strict"], "->", out["sizes"][n]["retuned"]["practice_strict"], "/ 30", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
