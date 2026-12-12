"""Front-stack raise in the MuJoCo sim (Craig 7:20 PM PT, kneel pad option 1). Practice sets only; held-out sets are never built here
(fidelity.practice_episodes asserts it). Jade, 2026-12-11. All numbers are MuJoCo / geometry ESTIMATES.

  python3 sim/mujoco/stack_raise_sim.py --measure   virtual (massless, non-colliding) kneel pads at raises 0..90 mm over the capped, re-tuned
                                                     gaits (the adopted picks of results/sim_fidelity_caps_practice.json): lowest pad point
                                                     per phase, so the raise that clears each pad can be read off
  python3 sim/mujoco/stack_raise_sim.py --walk       pad-on walks (real pad mass, soft contact, real caps) with the stack raised by
                                                     STACK_RAISE_MM: passes out of 30, pad floor contact, bay distances to knee / thigh / other leg
Env: FID_MODELS (model dir), FID_RESULTS (output JSON).
"""
import copy
import json
import math
import os
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np                                   # noqa: E402
import fidelity as F                                 # noqa: E402
import stack_raise as SR                             # noqa: E402

CAPS_JSON = os.path.join(HERE, "results", "sim_fidelity_caps_practice.json")
S_LIST = (0, 10, 20, 30, 40, 50, 60, 70, 80, 90)     # virtual pad raises, mm up the shank
BAY_R_MM = 41.0                                      # bay envelope radius: 76 mm OD motor + 3 mm cradle wall
BAY_HALF_Y_MM = 38.25                                # crank face of the 4 mm crank: |y| 36.25 + 2


def _shank_len_m(root, side):
    for b in root.iter("body"):
        if b.get("name") == f"{side}_ankle":
            return -float(b.get("pos").split()[2])
    raise KeyError(side)


def _add(root, side, e):
    for b in root.iter("body"):
        if b.get("name") == f"{side}_shank":
            b.append(e)
            return
    raise KeyError(side)


def add_virtual(src, dst, n, s_list=S_LIST, bays_at=None):
    """nopad model + non-colliding, ~massless kneel-pad boxes at each raise in s_list (+ the two bay cylinders at raise bays_at)."""
    tree = ET.parse(src)
    root = tree.getroot()
    for side in "LR":
        L_m = _shank_len_m(root, side)
        for k, (x, z, hx, hy, hz) in enumerate(F.kneel_pads(n, 0.0, 0.0)):
            for s in s_list:
                _add(root, side, ET.Element("geom", dict(name=f"{side}_vpad{k}_s{s}", type="box", size=f"{hx / 1000:.6g} {hy / 1000:.6g} {hz / 1000:.6g}",
                                                         pos=f"{x / 1000:.6g} 0 {-L_m + (z + s) / 1000:.6g}", mass="1e-9", contype="0",
                                                         conaffinity="0", group="3")))
    if bays_at is not None:
        add_bays(root, n, bays_at)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tree.write(dst)
    meta = src.replace(".xml", ".meta.json")
    json.dump(json.load(open(meta)), open(dst.replace(".xml", ".meta.json"), "w"), indent=1)


def add_bays(root, n, s):
    """Two non-colliding ~massless bay cylinders (axis y, radius 41 mm, half length 38.25 mm) at raise s, for distance checks."""
    import rsu_ankle as RA
    for side in "LR":
        L_m = _shank_len_m(root, side)
        for k, ch in enumerate(RA.chains(n, 1, RA.CRANK_T)):
            z = -L_m + (ch["zc"] + s) / 1000
            x = ch["xc"] / 1000
            _add(root, side, ET.Element("geom", dict(name=f"{side}_vbay{k}", type="cylinder", size=f"{BAY_R_MM / 1000:.6g}",
                                                     fromto=f"{x:.6g} {-BAY_HALF_Y_MM / 1000:.6g} {z:.6g} {x:.6g} {BAY_HALF_Y_MM / 1000:.6g} {z:.6g}",
                                                     mass="1e-9", contype="0", conaffinity="0", group="3")))


def add_bays_to_pad_models(sizes, stack):
    d0 = os.path.join(F.FID_MODELS, "pad")
    for n in sizes:
        p = os.path.join(d0, f"clrfull_{n}", f"unit1_{n}.xml")
        tree = ET.parse(p)
        add_bays(tree.getroot(), n, stack[n])
        tree.write(p)


class StackRec:
    """fidelity._job hook: lowest point of every virtual pad per phase, min distances of the bay cylinders to the thigh, pelvis, other leg
    and other bays, and the largest knee flexion, over the walk (samples every 5th step while tilt <= 25 deg)."""
    def __init__(self):
        self.z, self.dist, self.kflex, self.n, self.ygap = {}, {}, 0.0, 0, 9.0

    def attach(self, r):
        import mujoco
        m = r.m
        nm = lambda i: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, i) or ""
        bn = lambda i: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_BODY, int(m.geom_bodyid[i])) or ""
        names = [nm(i) for i in range(m.ngeom)]
        coll = lambda i: (m.geom_contype[i] != 0 or m.geom_conaffinity[i] != 0) and names[i] != "floor"
        real = lambda i: not any(t in names[i] for t in ("_vpad", "_vbay", "kneel_pad"))
        vp = {names[i]: i for i in range(m.ngeom) if "_vpad" in names[i]}
        vb = {s: [i for i in range(m.ngeom) if names[i].startswith(f"{s}_vbay")] for s in "LR"}
        sole = {s: [i for i in range(m.ngeom) if names[i].startswith(f"{s}_sole") or names[i].startswith(f"{s}_toe")] for s in "LR"}
        thigh = {s: [i for i in range(m.ngeom) if coll(i) and real(i) and bn(i) == f"{s}_thigh"] for s in "LR"}
        pelvis = [i for i in range(m.ngeom) if coll(i) and real(i) and bn(i) == "pelvis"]
        leg = {s: [i for i in range(m.ngeom) if coll(i) and real(i) and bn(i).startswith(f"{s}_")] for s in "LR"}
        shank = {s: [i for i in range(m.ngeom) if coll(i) and real(i) and bn(i) == f"{s}_shank"] for s in "LR"}
        foot = {s: [i for i in range(m.ngeom) if coll(i) and real(i) and bn(i) == f"{s}_foot"] for s in "LR"}
        sh_body = {s: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, f"{s}_shank") for s in "LR"}
        knee = {s: m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, f"{s}_knee")] for s in "LR"}
        st = r.step
        me = self

        def step(*aa, **kk):
            st(*aa, **kk)
            me.n += 1
            if me.n % 5:
                return
            d = r.d
            if r.tilt_deg() > 25:
                return
            fz = {s: min((d.geom_xpos[i][2] - (np.abs(d.geom_xmat[i].reshape(3, 3)) @ m.geom_size[i])[2] for i in sole[s]), default=1.0) for s in "LR"}
            for s in "LR":
                me.kflex = max(me.kflex, math.degrees(float(d.qpos[knee[s]])))
                ph = "stance" if fz[s] < 0.003 else "swing"
                for name, i in vp.items():
                    if not name.startswith(s + "_"):
                        continue
                    z = d.geom_xpos[i][2] - (np.abs(d.geom_xmat[i].reshape(3, 3)) @ m.geom_size[i])[2]
                    key = name.split("_", 1)[1] + "|" + ph
                    me.z[key] = min(me.z.get(key, 9.0), float(z))
                o = "R" if s == "L" else "L"
                fromto = np.zeros(6)
                if s == "L":
                    me.dist["ref|shank_shank"] = min(me.dist.get("ref|shank_shank", 9.0), min((float(mujoco.mj_geomDistance(m, d, a_, b_, 0.25, fromto))
                                                                                         for a_ in shank["L"] for b_ in shank["R"]), default=9.0))
                    me.dist["ref|foot_foot"] = min(me.dist.get("ref|foot_foot", 9.0), min((float(mujoco.mj_geomDistance(m, d, a_, b_, 0.25, fromto))
                                                                                       for a_ in foot["L"] for b_ in foot["R"]), default=9.0))
                    me.ygap = min(me.ygap, abs(float(d.xpos[sh_body["L"]][1] - d.xpos[sh_body["R"]][1])))
                for k, gb in enumerate(vb[s]):
                    for cat, gl in (("thigh", thigh[s]), ("pelvis", pelvis), ("other_leg", leg[o]), ("other_shank", shank[o]),
                                    ("other_foot", foot[o]), ("other_bay", vb[o])):
                        for g2 in gl:
                            dd = mujoco.mj_geomDistance(m, d, gb, g2, 0.25, fromto)
                            key = f"bay{k}|{cat}"
                            me.dist[key] = min(me.dist.get(key, 9.0), float(dd))
        r.step = step

    def result(self):
        return dict(z_mm={k: round(v * 1000, 1) for k, v in self.z.items()}, dist_mm={k: round(v * 1000, 1) for k, v in self.dist.items()},
                    kflex_deg=round(self.kflex, 1), shank_y_gap_min_mm=round(self.ygap * 1000, 1))


def picks():
    d = json.load(open(CAPS_JSON))
    return {n: (d["picks"].get(n, {}).get("pick") or F._pick(n)) for n in F.SIZES}


def run_jobs(jobs, procs=2, save=None, state=None, label=""):
    from multiprocessing import Pool
    rows = state["rows"] if state else []
    done = {(x["size"], x["variant"], x["group"], x["run"]) for x in rows}
    jobs = [j for j in jobs if (j[0], j[1], j[2], j[3]) not in done]
    with Pool(procs) as pool:
        for a, r in pool.imap_unordered(F._job, jobs, chunksize=1):
            rows.append(dict(size=a[0], variant=a[1], group=a[2], run=a[3], **r))
            if save and len(rows) % 10 == 0:
                json.dump(state, open(save, "w"), default=float)
    if save:
        json.dump(state, open(save, "w"), default=float)
    return rows


def measure(sizes=F.SIZES, procs=2, save=None):
    save = save or os.environ.get("FID_RESULTS", os.path.join(HERE, "results", "stack_raise_clearance.json"))
    os.environ["FID_HOOK"] = "stack_raise_sim:StackRec"
    F.build_models(sizes)
    for n in sizes:
        add_virtual(os.path.join(F.FID_MODELS, "nopad", f"clrfull_{n}", f"unit1_{n}.xml"),
                    os.path.join(F.FID_MODELS, "virt", f"clrfull_{n}", f"unit1_{n}.xml"), n)
    pk = picks()
    eps = F.practice_episodes()
    state = json.load(open(save)) if os.path.exists(save) else dict(what="virtual kneel pads at raises 0..90 mm over the capped, re-tuned gaits; practice sets only; ESTIMATES",
                                                                   s_list=list(S_LIST), rows=[])
    jobs = [(n, "capv", g, nm, pv, fl, pk[n]) for n in sizes for g, nm, pv, fl in eps]
    run_jobs(jobs, procs, save, state)
    return state


def walk(sizes=F.SIZES, procs=2, save=None, variant="capp_stk", pk=None, groups=None):
    save = save or os.environ.get("FID_RESULTS", os.path.join(HERE, "results", "stack_raise_walks.json"))
    os.environ["FID_HOOK"] = "stack_raise_sim:StackRec"
    F.build_models(sizes)
    add_bays_to_pad_models(sizes, SR.STACK_RAISE_MM)
    pk = pk or picks()
    eps = F.practice_episodes()
    state = json.load(open(save)) if os.path.exists(save) else dict(what="pad-on walks with the front stack raised; real caps; practice sets only; ESTIMATES",
                                                                   stack_raise_mm=dict(SR.STACK_RAISE_MM), rows=[])
    jobs = [(n, variant, g, nm, pv, fl, pk[n]) for n in sizes for g, nm, pv, fl in eps if groups is None or g in groups]
    run_jobs(jobs, procs, save, state)
    return state


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--measure", action="store_true")
    ap.add_argument("--walk", action="store_true")
    ap.add_argument("--sizes", default=",".join(F.SIZES))
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--groups", default=None, help="comma list of practice groups to run (robust, tune, floor:...); default all")
    ap.add_argument("--raise-json", default=None, help='JSON {"S": mm, ...} overriding STACK_RAISE_MM')
    a = ap.parse_args()
    if a.raise_json:
        SR.STACK_RAISE_MM.update({k: float(v) for k, v in json.loads(a.raise_json).items()})
    sz = a.sizes.split(",")
    if a.measure:
        measure(sz, a.procs)
    if a.walk:
        walk(sz, a.procs, groups=a.groups.split(",") if a.groups else None)
