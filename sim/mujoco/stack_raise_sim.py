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

    def attach(self, r, e=None):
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


def _seg_dist(p1, q1, p2, q2):
    """Closest distance between segments p1-q1 and p2-q2 (3D)."""
    d1, d2, r_ = q1 - p1, q2 - p2, p1 - p2
    a, e_, f = float(d1 @ d1), float(d2 @ d2), float(d2 @ r_)
    c, b = float(d1 @ r_), float(d1 @ d2)
    den = a * e_ - b * b
    s = min(max((b * f - c * e_) / den, 0.0), 1.0) if den > 1e-12 else 0.0
    t_ = (b * s + f) / e_
    if t_ < 0.0:
        t_, s = 0.0, min(max(-c / a, 0.0), 1.0)
    elif t_ > 1.0:
        t_, s = 1.0, min(max((b - c) / a, 0.0), 1.0)
    return float(np.linalg.norm((p1 + d1 * s) - (p2 + d2 * t_)))


KNEE_CAP_DEG = {}            # per size, the swing knee cap (Craig 7:55 PM PT pick, option 3); filled by retune() / the picks file
SHANK_MIN_MM = 80.0          # shank-axis spacing the eval requires (Craig 7:55 PM PT: 76.5 mm stacks plus margin)
BAY_LEG_MIN_MM = 2.0         # bay envelope (82 mm cradle) to the other leg / its bays: the frame's internal clearance CLR


class LegRec(StackRec):
    """StackRec plus, from e["stk"]: a hard cap on the commanded knee flexion (knee_cap_deg), a lateral guard on the capture-step
    shift (the swing foot lands >= lat_min_m to the side of the stance foot), and the measurements the eval needs: real kneel-pad
    lowest point per phase, shank-axis spacing (closest distance of the knee-ankle segments), bay-to-other-leg distance."""

    def attach(self, r, e=None):
        import mujoco
        super().attach(r, e)
        stk = dict((e or {}).get("stk") or {})
        self.stk = stk
        m = r.m
        names = [mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, i) or "" for i in range(m.ngeom)]
        pads = {nm: i for i, nm in enumerate(names) if "kneel_pad" in nm}
        sole = {s: [i for i, nm in enumerate(names) if nm.startswith(f"{s}_sole") or nm.startswith(f"{s}_toe")] for s in "LR"}
        bid = lambda nm: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, nm)
        kb = {s: bid(f"{s}_shank") for s in "LR"}
        ab = {s: bid(f"{s}_ankle") for s in "LR"}
        self.pz, self.shank_min = {}, 9.0
        cap = stk.get("knee_cap_deg")
        if cap is not None:
            ik = [r.idx["L_knee"], r.idx["R_knee"]]
            inner = r.servo_tau
            cr = math.radians(float(cap))

            def servo_tau(q_ref, qd_ref=None):
                q = np.array(q_ref, dtype=float)
                q[ik] = np.minimum(q[ik], cr)
                return inner(q, qd_ref)
            r.servo_tau = servo_tau
        lat = stk.get("lat_min_m")
        if True:
            import dcm_walk as DW
            if not hasattr(DW.Walker, "_stk_orig_shift"):
                DW.Walker._stk_orig_shift = DW.Walker._shift_plan

                def shift(self_, plan, t_now, side, dshift, cur_feet, t_start, t_end, roll, com0):
                    lm = getattr(DW.Walker, "_stk_lat", None)
                    if lm:
                        k0 = next(k for k, s in enumerate(plan.swing) if s[1] <= t_now < s[2])
                        st0 = plan.steps[k0]
                        o = "R" if st0["side"] == "L" else "L"
                        y_o = float(cur_feet[o][0][1])
                        y_new = float(np.array(st0["xy"], float)[1] + dshift[1])
                        sg = 1.0 if st0["side"] == "L" else -1.0
                        if sg * (y_new - y_o) < lm:
                            dshift = np.array(dshift, float)
                            dshift[1] = y_o + sg * lm - float(np.array(st0["xy"], float)[1])
                    return DW.Walker._stk_orig_shift(self_, plan, t_now, side, dshift, cur_feet, t_start, t_end, roll, com0)
                DW.Walker._shift_plan = shift
            DW.Walker._stk_lat = float(lat) if lat else 0.0       # reset per walk: the patch is class-level and workers are reused
        st = r.step
        me = self

        def step(*aa, **kk):
            st(*aa, **kk)
            if me.n % 5:
                return
            d = r.d
            if r.tilt_deg() > 25:
                return
            me.shank_min = min(me.shank_min, _seg_dist(d.xpos[kb["L"]].copy(), d.xpos[ab["L"]].copy(), d.xpos[kb["R"]].copy(), d.xpos[ab["R"]].copy()))
            for s in "LR":
                fz = min((d.geom_xpos[i][2] - (np.abs(d.geom_xmat[i].reshape(3, 3)) @ m.geom_size[i])[2] for i in sole[s]), default=1.0)
                ph = "stance" if fz < 0.003 else "swing"
                for nm, i in pads.items():
                    if nm.startswith(s + "_"):
                        z = d.geom_xpos[i][2] - (np.abs(d.geom_xmat[i].reshape(3, 3)) @ m.geom_size[i])[2]
                        key = f"pad{nm[-1]}|{ph}"
                        me.pz[key] = min(me.pz.get(key, 9.0), float(z))
        r.step = step

    def result(self):
        o = super().result()
        o["pad_z_mm"] = {k: round(v * 1000, 1) for k, v in self.pz.items()}
        o["shank_axis_min_mm"] = round(self.shank_min * 1000, 1)
        dd = [v for k, v in o["dist_mm"].items() if k.startswith("bay") and k.split("|")[1] in ("other_leg", "other_bay")]
        o["bay_other_leg_min_mm"] = min(dd) if dd else None
        o["stk"] = self.stk
        return o


def legs_ok(x, shank_min=SHANK_MIN_MM, bay_min=BAY_LEG_MIN_MM):
    """The eval's leg-overlap check (Craig 7:55 PM PT): bay envelope >= bay_min mm from the other leg and its bays, and the shank
    axes >= shank_min mm apart, over the whole walk."""
    h = x.get("hook") or {}
    b, s = h.get("bay_other_leg_min_mm"), h.get("shank_axis_min_mm")
    return b is not None and s is not None and b >= bay_min and s >= shank_min


def strict_stack(x):
    """Strict pass (no fall, end tilt <= 10 deg, toe clearance >= 20 mm) AND no pad-floor contact AND legs_ok."""
    return F.strict(x) and not x.get("pad_floor_steps") and legs_ok(x)


def pad_swing_min(rows, k):
    """Lowest point (mm) of real kneel pad k over the swing phase of the walks that held up (None if none held up)."""
    z = [x["hook"]["pad_z_mm"].get(f"pad{k}|swing") for x in rows if not x["fell"] and x.get("hook")]
    z = [v for v in z if v is not None]
    return min(z) if z else None


RETUNE_CAPS = (50.0, 65.0)                       # swing knee caps tried, deg (ESTIMATE grid)
RETUNE_KNOM = (10.0, 18.0)                       # stance knee flexion knee_nom tried, deg: the picks crouch at 30-34 deg, which tips the
                                                 # front stack onto the floor even in stance (first screen, cap 60-80 deg: every S walk fell)
RETUNE_SWK = (0.5,)                              # swing_knee_deg multiplier
WIDTH_MIN_M = 0.095                              # planned stance width floor (80 mm + sway margin, ESTIMATE)
LAT_MIN_M = 0.090                                # capture-step lateral guard


def candidates(n, base):
    out = []
    for cap in RETUNE_CAPS:
        for kn in RETUNE_KNOM:
            for f in RETUNE_SWK:
                c = copy.deepcopy(base)
                c["p"]["swing_knee_deg"] = float(c["p"].get("swing_knee_deg", 0.0)) * f
                c["p"]["knee_nom"] = kn
                c["stk"] = dict(knee_cap_deg=cap, width_min_m=WIDTH_MIN_M, lat_min_m=LAT_MIN_M)
                out.append((f"cap{int(cap)}_kn{int(kn)}_swk{f:g}", c))
    return out


def retune(sizes=F.SIZES, procs=2, save=None):
    """Practice-only light re-tune (Craig 7:55 PM PT): per size, the four (knee cap x stance knee) candidates with the width floor and
    the lateral guard, screened on the 9 ROBUST runs with the pad on (stack as STACK_RAISE_MM); the best by strict_stack then
    plain strict then speed runs the full 30-run practice set. Held-out sets are never built (practice_episodes asserts it)."""
    save = save or os.environ.get("FID_RESULTS", os.path.join(HERE, "results", "stack_raise_retune.json"))
    os.environ["FID_HOOK"] = "stack_raise_sim:LegRec"
    F.build_models(sizes)
    add_bays_to_pad_models(sizes, SR.STACK_RAISE_MM)
    pk = picks()
    eps = F.practice_episodes()
    rob = [x for x in eps if x[0] == "robust"]
    state = json.load(open(save)) if os.path.exists(save) else dict(
        what="Swing-knee cap + stance-width floor re-tune, pad on, real caps, stack per STACK_RAISE_MM; practice sets only; ESTIMATES",
        stack_raise_mm=dict(SR.STACK_RAISE_MM), rows=[], picks={})
    cands = {n: candidates(n, pk[n]) for n in sizes}
    run_jobs([(n, f"capp_stk_{nm}", g, en, pv, fl, c) for n in sizes for nm, c in cands[n] for g, en, pv, fl in rob], procs, save, state)

    def score(n, v, rows):
        rs = [x for x in rows if x["size"] == n and x["variant"] == v]
        return (sum(map(strict_stack, rs)), sum(map(F.strict, rs)), float(np.mean([0.0 if x["fell"] else (x["sp"] or 0.0) for x in rs])) if rs else 0.0)
    for n in sizes:
        best = max(cands[n], key=lambda kc: score(n, f"capp_stk_{kc[0]}", state["rows"]))
        state["picks"][n] = dict(cand=best[0], screen=score(n, f"capp_stk_{best[0]}", state["rows"]), pick=best[1])
    json.dump(state, open(save, "w"), default=float)
    run_jobs([(n, "capp_stk_full", g, en, pv, fl, state["picks"][n]["pick"]) for n in sizes for g, en, pv, fl in eps], procs, save, state)
    return state


SEARCH_KNOM = (14.0, 20.0)                       # stance knee flexion tried in the search, deg
SEARCH_CAPS = (55.0, 70.0)                       # swing knee caps tried in the search, deg


def search_candidates(n, base, k=16, seed=20261211):
    """k candidates per size for the constrained search (practice only): knee cap and stance knee from the grids above (cycled),
    width floor + lateral guard always on, swing_knee_deg x 0.5, RETUNE_KEYS2 x U(0.75, 1.25), t_min x U(1.0, 1.6), L x U(0.55, 1.0).
    Candidate 0..3 are the grid points with the pick's other keys unchanged."""
    import random
    F.assert_practice("PRACTICE")
    rng = random.Random(seed + 7 + F.SIZES.index(n))
    grid = [(c, kn) for c in SEARCH_CAPS for kn in SEARCH_KNOM]
    out = []
    for i in range(k):
        cap, kn = grid[i % len(grid)]
        c = copy.deepcopy(base) if i < len(grid) else F._perturb(base, rng, 0.75, 1.25, (1.0, 1.6), (0.55, 1.0))
        c["p"]["swing_knee_deg"] = float(base["p"].get("swing_knee_deg", 0.0)) * 0.5
        c["p"]["knee_nom"] = kn
        c["stk"] = dict(knee_cap_deg=cap, width_min_m=WIDTH_MIN_M, lat_min_m=LAT_MIN_M)
        out.append((f"s{i}_cap{int(cap)}_kn{int(kn)}", c))
    return out


def search(sizes=F.SIZES, procs=1, save=None, k=16):
    """Constrained search (Craig 7:55 PM PT): screen k candidates per size on 3 ROBUST seeds with the pad on, then the best one on
    the full 30-run practice set. Score: strict_stack, then F.strict, then mean speed, then fewer pad-floor steps."""
    save = save or os.environ.get("FID_RESULTS", os.path.join(HERE, "results", "stack_raise_retune.json"))
    os.environ["FID_HOOK"] = "stack_raise_sim:LegRec"
    F.build_models(sizes)
    add_bays_to_pad_models(sizes, SR.STACK_RAISE_MM)
    pk = picks()
    eps = F.practice_episodes()
    scr = [x for x in eps if x[0] == "robust" and x[1] in ("seed0", "seed1", "seed2")]
    state = json.load(open(save)) if os.path.exists(save) else dict(
        what="Constrained search: swing-knee cap, stance knee, stance-width floor and lateral guard; pad on, real caps, stack per "
             "STACK_RAISE_MM; practice sets only; ESTIMATES", stack_raise_mm=dict(SR.STACK_RAISE_MM), rows=[], picks={})
    cands = {n: search_candidates(n, pk[n], k) for n in sizes}
    run_jobs([(n, f"capp_srch_{nm}", g, en, pv, fl, c) for n in sizes for nm, c in cands[n] for g, en, pv, fl in scr], procs, save, state)

    def score(n, v):
        rs = [x for x in state["rows"] if x["size"] == n and x["variant"] == v]
        return (sum(map(strict_stack, rs)), sum(map(F.strict, rs)), float(np.mean([0.0 if x["fell"] else (x["sp"] or 0.0) for x in rs])),
                -float(np.mean([x.get("pad_floor_steps") or 0 for x in rs])))
    for n in sizes:
        best = max(cands[n], key=lambda kc: score(n, f"capp_srch_{kc[0]}"))
        state["picks"][n] = dict(cand=best[0], screen=score(n, f"capp_srch_{best[0]}"), pick=best[1])
    json.dump(state, open(save, "w"), default=float)
    run_jobs([(n, "capp_srch_full", g, en, pv, fl, state["picks"][n]["pick"]) for n in sizes for g, en, pv, fl in eps], procs, save, state)
    return state


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--measure", action="store_true")
    ap.add_argument("--walk", action="store_true")
    ap.add_argument("--retune", action="store_true", help="swing-knee cap + width re-tune, pad on, practice sets only")
    ap.add_argument("--search", action="store_true", help="constrained search (cap, stance knee, width), pad on, practice sets only")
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
    if a.search:
        search(sz, a.procs)
    if a.retune:
        retune(sz, a.procs)
    if a.walk:
        walk(sz, a.procs, groups=a.groups.split(",") if a.groups else None)
