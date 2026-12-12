"""Backward-push test, PRACTICE only (Jade, Craig 6:13 PM PT Dec 11 2026, pick 2a of docs/sim/HEEL_STUDY.md; OPEN_FLAGS E95).
Question: after the walk stops, does the pass-8 robot stay up when pushed straight backward, and does the +17 mm longer heel
change that? Sets: sim/mujoco/eval_sets_push.py (10 NEW perturbation runs, seeds 400-499, x backward pushes of 0 / 0.10 / 0.15 /
0.20 m/s of body speed, frozen and pushed before the first run; the 0 level is the no-push control of the same run). Level
floor only. STAND_EVAL9, HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and FLOOR_EVAL10 are never imported as run sets and never run.
Serial (two-hinge) ankle model of record, pass-8 variant-A picks unchanged (no retuning), the RSU ankle is not run (OPEN_FLAGS E89).
All numbers are MuJoCo sim ESTIMATES.

Push: a horizontal force on the pelvis of mass x dv / 0.1 s straight back (-x) for 0.1 s, starting 0.8 s after the last planned
landing (as the practice push of docs/sim/L_STANDING_ANALYSIS.md, backward only). The robot mass is taken before the heel is
extended, so +0 and +17 mm get the same force. The walk then continues to the usual 3 s stand after the last step, so the
robot has about 2.1 s to recover. Pass = the strict pass-8 rule of heel_study.ok: no fall, end tilt <= 10 deg, clearance >= 20 mm.
A run that falls before the last landing never gets pushed ("pushed" false) and counts as a fail.

Runner: heel_study.py (same folder) for the heel model change and the pass rule, plus Jade's pass-8 chain (walk8 / w3 / w4 /
feas8 / stack), still not in the repo (OPEN_FLAGS B23 f, E96): set WALK8_DIR to the folder holding them.
argv: picks8.json out.json   (or: --md out.json to print the report tables)   env NP (2), LENGTHS ("0,17"), SIZES, DEADLINE_MIN"""
import sys, os, json, time
sys.path.insert(0, os.environ.get("WALK8_DIR", "/workspace/jad74p8/work"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mujoco
import heel_study as H
import walk8, w3, w4, feas8, stack
import eval_sets_push as P
from multiprocessing import Pool
E = H.E
SIZES = H.SIZES
EPS = P.push_episodes()


def run_one(size, e, pv, push, d_mm, t_end):
    """walk8.walk with the heel extension and the backward push (copy of that function's flow; see its doc)."""
    r = w3.mk(size, True, None, "clrfull"); w3.apply_pert(r, e, pv)
    mass = float(r.m.body_subtreemass[1])          # before the heel change: same force at every heel length
    H.extend_heel(r, d_mm)
    W = walk8.DW.Walker(r, e["p"], seed=pv.get("seed", 0)); W.settle()
    fn = lambda rr, ee: feas8.plan(float(rr.com()[2]), w4.half_width(rr), ee["g"], w4.SCALE[size])
    st, info = fn(r, e)
    pid = mujoco.mj_name2id(r.m, mujoco.mjtObj.mjOBJ_BODY, "pelvis")
    F = P.push_force(push, mass) if push else None
    pr = w3.Probe(r); tilts = []; ts = []; state = dict(on=None, v0=None, vmin=0.0)
    def tick(t):
        pr.tick(t); tilts.append(float(r.tilt_deg())); ts.append(t)
        if push:
            if state["on"] is None:
                ev = [x[0] for x in W.events if x[2] == "land"]
                if len(ev) >= len(st):
                    state["on"] = ev[-1] + push["delay"]
            on = state["on"]
            if on is not None and on <= t < on + push["dur"]:
                r.d.xfrc_applied[pid, :2] = F
            else:
                r.d.xfrc_applied[pid, :2] = 0
            if on is not None:
                mujoco.mj_subtreeVel(r.m, r.d); vx = float(r.d.subtree_linvel[1][0])
                if state["v0"] is None and t >= on:
                    state["v0"] = vx
                if state["v0"] is not None and t < on + push["dur"] + 0.15:
                    state["vmin"] = min(state["vmin"], vx - state["v0"])
    if hasattr(r, "tac_stats"):
        for k in r.tac_stats: r.tac_stats[k] = 0
    log, fell = W.run(st, t_start=e["p"].get("tstart", 0.4), t_end=t_end, on_tick=tick)
    fell = bool(fell) or stack.lost_support(r, log)
    clr = round(1000 * pr.mn, 1) if pr.mn < 1e8 else None
    on = state["on"]
    tl = np.array(tilts); tt = np.array(ts)
    after = tl[tt >= on] if (on is not None and len(tl)) else tl[:0]
    return dict(fell=fell, clear_mm=clr, end_tilt_deg=round(float(np.mean(tilts[-20:])) if tilts else 99.0, 1),
                pushed=bool(on is not None and bool(push)), max_tilt_after_deg=round(float(after.max()), 1) if len(after) else None,
                dv_peak_back=round(-state["vmin"], 3) if push and state["v0"] is not None else None)


def task(a):
    size, d, e, ei = a
    n, pv, push = EPS[ei]
    t0 = time.time()
    try:
        out = run_one(size, e, pv, push, d, E.TURN_HOLD_S)
    except Exception as ex:
        out = dict(fell=True, clear_mm=None, end_tilt_deg=99.0, pushed=False, err=str(ex)[:160])
    out["cpu_s"] = round(time.time() - t0, 1)
    return size, d, n, out


def level(n):
    return float(n.split("+back")[1])


def summarize(runs):
    levels = sorted({level(k) for k in runs})
    by = {}
    for lv in levels:
        rs = {k: r for k, r in runs.items() if level(k) == lv}
        by["%.2f" % lv] = dict(n=len(rs), passed=sum(H.ok(r) for r in rs.values()), fell=sum(bool(r["fell"]) for r in rs.values()),
                               not_pushed=sum((lv > 0) and not r.get("pushed") for r in rs.values()))
    push = [r for k, r in runs.items() if level(k) > 0]
    return dict(by_level=by, push_pass=sum(H.ok(r) for r in push), push_n=len(push),
                control_pass=by["0.00"]["passed"], control_n=by["0.00"]["n"],
                fails=sorted(k for k, r in runs.items() if not H.ok(r)))


def main():
    picks = json.load(open(sys.argv[1]))["walk"]; out = sys.argv[2]
    lengths = [int(x) for x in os.environ.get("LENGTHS", "0,17").split(",")]
    sizes = os.environ.get("SIZES", ",".join(SIZES)).split(",")
    t_start = time.time(); deadline = t_start + 60 * float(os.environ.get("DEADLINE_MIN", "30"))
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
        json.dump(dict(what="Backward-push test, practice episodes only (MuJoCo sim ESTIMATES)", seeds_sha256=P.seeds_digest(),
                       set_sha256=P.digest_push(), summary=sm, raw={"%s|%s|%s" % k: v for k, v in res.items()}),
                  open(out, "w"), indent=0, default=float)
    done = 0
    with Pool(int(os.environ.get("NP", "2"))) as Pl:
        for s, d, n, r in Pl.imap_unordered(task, tasks, chunksize=1):
            res[(s, str(d), n)] = r; done += 1
            if done % 12 == 0:
                dump(); print(done, len(tasks), round(time.time() - t_start), flush=True)
            if time.time() > deadline:
                print("deadline", flush=True); Pl.terminate(); break
    dump(); print("DONE", flush=True)


def md(path):
    D = json.load(open(path)); S = D["summary"]
    lens = sorted({int(k.split("|")[1]) for k in S}); sizes = [s for s in SIZES if any(k.startswith(s + "|") for k in S)]
    lv = ["0.10", "0.15", "0.20"]
    L = ["| Size | " + " | ".join("+%d mm: control /10, 0.10 /10, 0.15 /10, 0.20 /10, pushes /30" % d for d in lens) + " |", "|---|" + "---|" * len(lens)]
    for s in sizes:
        row = []
        for d in lens:
            c = S["%s|%d" % (s, d)]; b = c["by_level"]
            row.append("%d, %d, %d, %d, **%d**" % (c["control_pass"], b["0.10"]["passed"], b["0.15"]["passed"], b["0.20"]["passed"], c["push_pass"]))
        L.append("| %s | " % s + " | ".join(row) + " |")
    L.append("| All six (/60, /180) | " + " | ".join("%d, %d" % (sum(S["%s|%d" % (s, d)]["control_pass"] for s in sizes), sum(S["%s|%d" % (s, d)]["push_pass"] for s in sizes)) for d in lens) + " |")
    L.append("")
    L += ["| Push level, passes of %d (six sizes x 10 runs) | " % (10 * len(sizes)) + " | ".join("+%d mm" % d for d in lens) + " |", "|---|" + "---|" * len(lens)]
    for l in ["0.00"] + lv:
        L.append("| %s m/s | " % l + " | ".join(str(sum(S["%s|%d" % (s, d)]["by_level"][l]["passed"] for s in sizes)) for d in lens) + " |")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "--md":
        md(sys.argv[2])
    else:
        main()
