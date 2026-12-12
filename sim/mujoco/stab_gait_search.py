"""In-gait stabilizer search (Jade, Craig 4:26 PM PT Dec 11 2026; docs/sim/STABILIZER_IN_GAIT.md; OPEN_FLAGS B23 h).
Starts from each size's pass-8 variant-A walk of record (picks8.json) and searches the stabilizer gain schedule during
the gait: stab_gait (ankle / hip / integral gains x stab_gait from the first swing to the last; pass-8 picks have 0)
and stab_ramp (the ramp in and out of that schedule). PRACTICE ONLY: eval_sets8 ROBUST + TUNE level walks (19) and
FLOOR_TUNE practice floors (11, seed 0). HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and FLOOR_EVAL10 are never run here.
Strict pass-8 rule: no fall, end tilt <= 10 deg, >= 20 mm clearance, 3 s stand after the last step.
Stage 1: stab_gait grid 0.15 / 0.3 / 0.5 / 1.0 (pick's ramp). Stage 2 around the best stage-1 value: ramp 0.15,
and gait half-way to the next lower grid value (machine load cut the planned 6-value grid). Every candidate runs all 30 practice episodes (no screening).
Keep rule: walk passes >= baseline, total practice passes > baseline, min level-walk speed >= 95 % of baseline.
Serial (default) model; re-check on the parallel-ankle (RSU) model once it lands. All numbers are MuJoCo sim ESTIMATES.
Stage 3 (run after stage 2 on the same episodes): stab_gait 0.03 / 0.05, env LOW=1.
Runner: needs the pass-8 walk runner walk8.py and its w3 / w4 / stack / try1 chain, which are still Jade's work files,
not in the repo (OPEN_FLAGS B23 f); this file holds the search, sets, rule and keep rule. Results:
sim/mujoco/results/stabilizer_in_gait.json.
argv: picks8.json out.json [sizes]   env NP, LOW"""
import sys, os, json, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import walk8, w4, feas8, eval_sets8 as E
from multiprocessing import Pool
SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]
GRID = [0.15, 0.3, 0.5, 1.0]
WALK = E.selection_sets(); FLOOR = E.FLOOR_TUNE
EPS = [("w:" + n, pv, None) for n, pv in WALK] + [("f:" + n, {}, fl) for n, fl in FLOOR]


def ok(r):
    return (not r["fell"]) and r.get("clear_mm") is not None and r["clear_mm"] >= E.CLEAR_MM and r.get("end_tilt_deg", 99) <= E.END_TILT_DEG


def task(a):
    size, ci, e, ei = a
    n, pv, fl = EPS[ei]
    fn = lambda r, ee: feas8.plan(float(r.com()[2]), w4.half_width(r), ee["g"], w4.SCALE[size])
    r = walk8.safe(size, e, pv, t_end=E.TURN_HOLD_S, steps_fn=fn, floor=fl)
    return size, ci, n, {k: r.get(k) for k in ("fell", "sp", "clear_mm", "end_tilt_deg", "lim_pct", "err")}


def summarize(runs):
    w = {k: r for k, r in runs.items() if k[0] == "w"}; f = {k: r for k, r in runs.items() if k[0] == "f"}
    nw = sum(ok(r) for r in w.values()); nf = sum(ok(r) for r in f.values())
    sp = [r["sp"] for r in w.values() if ok(r)]
    return dict(walk_pass=nw, walk_n=len(w), floor_pass=nf, floor_n=len(f), total=nw + nf,
                min_walk_speed=round(min(sp), 4) if nw == len(w) and sp else 0.0, mean_walk_speed=round(sum(sp) / len(sp), 4) if sp else 0.0,
                fails=sorted(k for k, r in runs.items() if not ok(r)))


def cand(base, g, ramp=None):
    e = copy.deepcopy(base); e["p"]["stab_gait"] = round(g, 4)
    if ramp is not None: e["p"]["stab_ramp"] = ramp
    return e


def run_stage(P, C, dump=None, stage=0):
    nmax = max(len(C[s]) for s in C)
    tasks = [(s, ci, C[s][ci]["e"], ei) for ci in range(nmax) for s in C if ci < len(C[s]) for ei in range(len(EPS))]
    for j, (s, ci, n, r) in enumerate(P.imap_unordered(task, tasks, chunksize=1)):
        C[s][ci].setdefault("runs", {})[n] = r
        if dump and j % 30 == 29: dump(stage + 0.5); print(stage, j + 1, len(tasks), flush=True)


def keeps(b, c):
    return c["walk_pass"] >= b["walk_pass"] and c["total"] > b["total"] and (b["min_walk_speed"] == 0 or c["min_walk_speed"] >= 0.95 * b["min_walk_speed"])


def low(picks, out):
    C = {s: [dict(label=f"gait {g}", e=cand(picks[s]["A"], g)) for g in (0.03, 0.05)] for s in SIZES}
    def dump(stage):
        json.dump(dict(stage=stage, results={s: [dict(label=c["label"], stab_gait=c["e"]["p"]["stab_gait"], stab_ramp=c["e"]["p"].get("stab_ramp", 0.3),
                  n_done=len(c.get("runs", {})), **summarize(c.get("runs", {})), runs=c.get("runs", {})) for c in C[s]] for s in C}), open(out, "w"), indent=1, default=float)
    with Pool(int(os.environ.get("NP", "7"))) as P:
        run_stage(P, C, dump, 3); dump(3)


if __name__ == "__main__" and os.environ.get("LOW"):
    low(json.load(open(sys.argv[1]))["walk"], sys.argv[2])
elif __name__ == "__main__":
    picks = json.load(open(sys.argv[1]))["walk"]; out = sys.argv[2]
    sizes = sys.argv[3].split(",") if len(sys.argv) > 3 else SIZES
    C = {s: [dict(label="baseline (pass-8 pick)", e=picks[s]["A"])] + [dict(label=f"gait {g}", e=cand(picks[s]["A"], g)) for g in GRID] for s in sizes}
    def dump(stage):
        res = {s: [dict(label=c["label"], stab_gait=c["e"]["p"].get("stab_gait", 1.0), stab_ramp=c["e"]["p"].get("stab_ramp", 0.3),
                        **summarize(c.get("runs", {})), n_done=len(c.get("runs", {})), runs=c.get("runs", {})) for c in C[s]] for s in C}
        json.dump(dict(stage=stage, sets_digest=E.digest(), results=res), open(out, "w"), indent=1, default=float)
        return res
    with Pool(int(os.environ.get("NP", "6"))) as P:
        run_stage(P, C, dump, 1); res = dump(1); print("stage1", flush=True)
        for s in sizes:
            r = res[s]; best = max(range(1, len(r)), key=lambda i: (r[i]["total"], r[i]["walk_pass"], r[i]["min_walk_speed"]))
            g = r[best]["stab_gait"]; k = GRID.index(g); lo = GRID[k - 1] if k > 0 else 0.0; hi = GRID[k + 1] if k + 1 < len(GRID) else None
            C[s] += [dict(label=f"gait {g} ramp 0.15", e=cand(picks[s]["A"], g, 0.15)), dict(label=f"gait {round((g + lo) / 2, 3)}", e=cand(picks[s]["A"], (g + lo) / 2))]
        todo = {s: [c for c in C[s] if "runs" not in c] for s in sizes}
        run_stage(P, todo, dump, 2); res = dump(2)
    final = {}
    for s in sizes:
        r = res[s]; b = r[0]
        best = max(range(1, len(r)), key=lambda i: (r[i]["total"], r[i]["walk_pass"], r[i]["min_walk_speed"]))
        final[s] = dict(baseline={k: b[k] for k in ("walk_pass", "floor_pass", "total", "min_walk_speed", "mean_walk_speed")},
                        best=dict(label=r[best]["label"], stab_gait=r[best]["stab_gait"], stab_ramp=r[best]["stab_ramp"], **{k: r[best][k] for k in ("walk_pass", "floor_pass", "total", "min_walk_speed", "mean_walk_speed")}),
                        keep_new=keeps(b, r[best]), p=C[s][best]["e"]["p"] if keeps(b, r[best]) else None)
    d = json.load(open(out)); d["final"] = final; json.dump(d, open(out, "w"), indent=1, default=float)
    print(json.dumps({s: (f["baseline"], f["best"], f["keep_new"]) for s, f in final.items()}), flush=True); print("DONE", flush=True)
