"""Heel-length study (Jade, Craig 5:37 PM PT Dec 11 2026, pick 3 of docs/sim/STABILIZER_ENVELOPE.md; OPEN_FLAGS E95).
Question: does a longer heel contact (the sole extended rearward of the ankle axis by +10 / +17 / +21 mm) help the walk-pass-8
robot stand, hold floors and not fall backward, before any drawing change? PRACTICE ONLY: eval_sets8 ROBUST + TUNE level
walks (19, 3 s stand after the last step) and FLOOR_TUNE practice floors (11, seed 0), the same 30 episodes as
sim/mujoco/stab_gait_search.py, so the +0 mm cell must equal that file's baseline. HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and
FLOOR_EVAL10 are never imported as run sets or run. Serial (two-hinge) ankle model of record, pass-8 variant-A picks
unchanged (no retuning): the RSU ankle does not stand with those picks (OPEN_FLAGS E89), so this is a serial-model result.
All numbers are MuJoCo sim ESTIMATES.

Model change (applied at run time to the loaded model, nothing in the repo's CAD changes): the flat rear sole contact of the
hybrid foot is the heelmid box (rear edge about 4-7 mm behind the ankle axis; the rolling heel cylinder touches at the same x).
The extension lengthens the heelmid box (the contact), the heel_bottom box and the heel pad rearward by d, keeping its front edge,
and adds the pad's mass (1070 kg/m3, the pad density of the model) to the foot body. Inertia and the foot-body CoM are not
updated (4.5 g at S to 8.5 g at HD per foot at d = 21 mm, from the measured robot mass: ESTIMATE).
Runner: needs Jade's pass-8 walk runner walk8.py and its w3 / w4 / stack chain (still not in the repo, OPEN_FLAGS B23 f, E96):
set WALK8_DIR to the folder holding them.
argv: picks8.json out.json   (or: --md out.json to print the report tables)   env NP (2), LENGTHS ("0,17,21"), SIZES, DEADLINE_MIN (stop submitting after this many minutes)"""
import sys, os, json, copy, time
sys.path.insert(0, os.environ.get("WALK8_DIR", "/workspace/jad74p8/work"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mujoco
import walk8, w4, feas8, eval_sets8 as E
from multiprocessing import Pool
SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]
WALK = E.selection_sets(); FLOOR = E.FLOOR_TUNE
EPS = [("w:" + n, pv, None) for n, pv in WALK] + [("f:" + n, {}, fl) for n, fl in FLOOR]
PAD_RHO = 1070.0   # kg/m3, heel pad density of the model (0.0141351 kg / 1.3213e-5 m3 at HD)


def ok(r):
    return (not r["fell"]) and r.get("clear_mm") is not None and r["clear_mm"] >= E.CLEAR_MM and r.get("end_tilt_deg", 99) <= E.END_TILT_DEG


def extend_heel(r, d_mm):
    """Lengthen the heel contact of both feet rearward by d_mm (see module doc)."""
    if not d_mm:
        return
    m, d = r.m, d_mm / 1000.0
    for side in ("L", "R"):
        for nm, grow in (("sole_heelmid", True), ("sole_heel_bottom", True), ("heelpad_m0", True)):
            gid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "%s_%s" % (side, nm))
            assert gid >= 0, nm
            m.geom_size[gid][0] += d / 2.0
            m.geom_pos[gid][0] -= d / 2.0
            if nm == "heelpad_m0":
                b = m.geom_bodyid[gid]
                m.body_mass[b] += PAD_RHO * d * 2 * m.geom_size[gid][1] * 2 * m.geom_size[gid][2]
    mujoco.mj_setConst(m, r.d)
    mujoco.mj_forward(m, r.d)


def task(a):
    size, d, e, ei = a
    n, pv, fl = EPS[ei]
    fn = lambda r, ee: feas8.plan(float(r.com()[2]), w4.half_width(r), ee["g"], w4.SCALE[size])
    t0 = time.time()
    res = walk8.safe(size, e, pv, t_end=E.TURN_HOLD_S, steps_fn=fn, floor=fl, pre=lambda r, ee: extend_heel(r, d))
    out = {k: res.get(k) for k in ("fell", "sp", "clear_mm", "end_tilt_deg", "lim_pct", "err")}
    out["cpu_s"] = round(time.time() - t0, 1)
    return size, d, n, out


def geometry(size, picks):
    """Rear / front flat-contact reach of the sole from the ankle axis at the settled stand, for each extension (mm)."""
    import w3
    out = {}
    for d in (0, 10, 17, 21):
        r = w3.mk(size, True, None, "clrfull"); e = copy.deepcopy(picks[size]["A"]); w3.apply_pert(r, e, {})
        extend_heel(r, d)
        m, dd = r.m, r.d
        ank = dd.xanchor[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, "L_ankle_pitch")]
        W = walk8.DW.Walker(r, e["p"], seed=0); W.settle(); mujoco.mj_forward(m, dd)
        xs = [c.pos[0] - ank[0] for c in dd.contact[:dd.ncon]
              if "L_" in str(mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, c.geom1)) + str(mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, c.geom2))]
        out[d] = dict(rear_mm=round(-1000 * min(xs), 1), front_mm=round(1000 * max(xs), 1), mass_kg=round(float(m.body_subtreemass[1]), 3))
    return out


def summarize(runs):
    w = {k: r for k, r in runs.items() if k[0] == "w"}; f = {k: r for k, r in runs.items() if k[0] == "f"}
    nw = sum(ok(r) for r in w.values()); nf = sum(ok(r) for r in f.values())
    sp = [r["sp"] for r in w.values() if ok(r)]
    return dict(walk_pass=nw, walk_n=len(w), floor_pass=nf, floor_n=len(f), total=nw + nf, n=len(runs),
                mean_walk_speed=round(sum(sp) / len(sp), 4) if sp else 0.0,
                min_walk_speed=round(min(sp), 4) if nw == len(w) and sp else 0.0,
                floors={k[2:]: bool(ok(r)) for k, r in sorted(f.items())}, fails=sorted(k for k, r in runs.items() if not ok(r)))


def main():
    picks = json.load(open(sys.argv[1]))["walk"]; out = sys.argv[2]
    lengths = [int(x) for x in os.environ.get("LENGTHS", "0,17,21").split(",")]
    sizes = os.environ.get("SIZES", ",".join(SIZES)).split(",")
    deadline = time.time() + 60 * float(os.environ.get("DEADLINE_MIN", "20"))
    res = {}
    if os.path.exists(out):
        res = {tuple(k.split("|")): v for k, v in json.load(open(out)).get("raw", {}).items()}   # resume
    tasks = [(s, d, picks[s]["A"], ei) for ei in range(len(EPS)) for d in lengths for s in sizes if (s, str(d), EPS[ei][0]) not in res]
    print(len(tasks), "tasks", flush=True)
    def dump():
        cells = {}
        for (s, d, n), r in res.items():
            cells.setdefault((s, d), {})[n] = r
        sm = {"%s|%s" % (s, d): summarize(v) for (s, d), v in cells.items()}
        json.dump(dict(what="Heel-length study, practice episodes only (MuJoCo sim ESTIMATES)", sets_digest=E.digest(), summary=sm,
                       raw={"%s|%s|%s" % k: v for k, v in res.items()}), open(out, "w"), indent=0, default=float)
    done = 0
    with Pool(int(os.environ.get("NP", "2"))) as P:
        for s, d, n, r in P.imap_unordered(task, tasks, chunksize=1):
            res[(s, str(d), n)] = r; done += 1
            if done % 12 == 0:
                dump(); print(done, len(tasks), round(time.time() - (deadline - 60 * float(os.environ.get("DEADLINE_MIN", "20")))), flush=True)
            if time.time() > deadline:
                print("deadline", flush=True); P.terminate(); break
    dump()
    if os.environ.get("GEOM", "1") == "1":
        g = {s: geometry(s, picks) for s in sizes}
        d0 = json.load(open(out)); d0["geometry"] = g; json.dump(d0, open(out, "w"), indent=0, default=float)
    print("DONE", flush=True)


def md(path):
    D = json.load(open(path)); S = D["summary"]; G = D.get("geometry", {})
    lens = sorted({int(k.split("|")[1]) for k in S})
    sizes = [s for s in SIZES if any(k.startswith(s + "|") for k in S)]
    L = []
    if G:
        L += ["| Size | " + " | ".join("+%d mm: rear / front contact (mm), robot kg" % d for d in lens) + " |", "|---|" + "---|" * len(lens)]
        for s in sizes:
            L.append("| %s | " % s + " | ".join("%.1f / %.1f, %.3f" % (G[s][str(d)]["rear_mm"], G[s][str(d)]["front_mm"], G[s][str(d)]["mass_kg"]) for d in lens) + " |")
        L.append("")
    L += ["| Size | " + " | ".join("+%d mm: walks /19, floors /11, mean walk speed m/s" % d for d in lens) + " |", "|---|" + "---|" * len(lens)]
    for s in sizes:
        L.append("| %s | " % s + " | ".join("%d, %d, %.3f" % (S["%s|%d" % (s, d)]["walk_pass"], S["%s|%d" % (s, d)]["floor_pass"], S["%s|%d" % (s, d)]["mean_walk_speed"]) for d in lens) + " |")
    L.append("| All six (/114, /66) | " + " | ".join("%d, %d" % (sum(S["%s|%d" % (s, d)]["walk_pass"] for s in sizes), sum(S["%s|%d" % (s, d)]["floor_pass"] for s in sizes)) for d in lens) + " |")
    L.append("")
    fl = sorted(S["%s|%d" % (sizes[0], lens[0])]["floors"], key=lambda f: (f.rstrip("0123456789."), float(f.lstrip("abcdefghijklmnopqrstuvwxyz"))))
    L += ["| Floor level (passes of %d sizes) | " % len(sizes) + " | ".join("+%d mm" % d for d in lens) + " |", "|---|" + "---|" * len(lens)]
    for f in fl:
        L.append("| %s | " % f + " | ".join(str(sum(S["%s|%d" % (s, d)]["floors"][f] for s in sizes)) for d in lens) + " |")
    for g, names in (("uphill (up0.25 / 0.75 / 1.5)", [f for f in fl if f.startswith("up")]), ("downhill", [f for f in fl if f.startswith("down")]),
                     ("lateral tilt", [f for f in fl if f.startswith("tilt")]), ("low friction (mu 0.35 / 0.45)", [f for f in fl if f.startswith("mu")])):
        L.append("| **%s, of %d** | " % (g, len(names) * len(sizes)) + " | ".join("**%d**" % sum(S["%s|%d" % (s, d)]["floors"][f] for s in sizes for f in names) for d in lens) + " |")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "--md":
        md(sys.argv[2])
    else:
        main()
