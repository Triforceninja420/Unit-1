"""RSU ankle tuning pass (Jade, 2026-12-11; Craig approved 5:28 PM PT). PRACTICE SETS ONLY. Sim ESTIMATES.

Craig's picks: (1) an RSU-specific tuning pass on practice sets only; (2) keep the +-25 deg pitch stop and change the gait to
stay inside it (OPEN_FLAGS E89, E90). Model: the full RSU ankle of sim/mujoco/rsu_ankle.py (coupled limits, +-25 deg stops,
armature, +1.5 kg per shank). Starting point: the pass-8 A pick of each size.

Search (seeded random, per size): step length (g.L), stance knee flexion (p.knee_nom), pelvis drop, trailing-heel rise
(p.heel_deg) and toe push (p.push_deg) -- the gait levers on peak dorsiflexion -- plus the ankle rating the controller reads
(k_ank x the serial rating, up to the RSU's own capacity). Selection: SEL, six ROBUST + TUNE runs. The pick is then scored
on all 19 ROBUST + TUNE runs and on FLOOR_TUNE x seed 0 (11 practice floors). HOLD, FRESH, FLOOR_EVAL, FLOOR_EVAL9 and
FLOOR_EVAL10 are never run. Results: sim/mujoco/results/rsu_ankle_tuning.json (+ a JSONL log written as runs finish).

    python3 sim/mujoco/rsu_tune.py [--sizes HD,L,HD-M,...] [--n 12] [--procs 2]
    RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance [--sizes HD,...] [--procs 1]   # 2026-12-12 stance-width lever
    RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance2 [--sizes HD,...] [--procs 2]  # 2026-12-13 pass (WIDE2)
    RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance4 [--sizes HD,...] [--procs 2]  # 2026-12-15 pass (WIDE4)
    RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance3 [--sizes HD,...] [--procs 2]  # 2026-12-14 pass (WIDE3)
    RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance5 [--sizes HD,...] [--procs 2]  # 2026-12-16 pass (WIDE5)
    RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance6 [--sizes HD,...] [--procs 2]  # 2026-12-17 pass (WIDE6)
    RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance7 [--sizes HD,...] [--procs 2]  # 2026-12-18 pass (WIDE7; recovered on 12-19)
    RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance8 [--sizes HD,...] [--procs 2]  # 2026-12-19 pass (WIDE8)
    RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance9 [--sizes HD,...] [--procs 2]  # 2026-12-20 pass (WIDE9)
    RSU_VARIANT=rsu_clr python3 sim/mujoco/rsu_tune.py --stance10 [--sizes HD,...] [--procs 2]  # 2026-12-21 pass (WIDE10)
"""
import copy, json, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsu_ankle as RA  # noqa: E402

SEL = ("seed0", "seed1", "seed7", "knee_x0.99", "mass_+3pct", "friction_x0.7")
# Round 1 (step length, knee flexion, pelvis drop, heel, push, k_ank; 12 candidates x 6 runs at HD and L): nothing stood.
# The AK45-10 knee saturated (0.13 s at L vs 0.006 s serial), so round 2 adds the swing levers: slower steps (T scales
# t_min / t_max), lower foot lift and less swing-knee flexion.
SPACE1 = dict(L=(0.6, 0.75, 0.9, 1.0), knee_nom=(0.6, 0.8, 1.0), pelvis_drop_deg=(0.0, 0.5, 1.0), heel_add=(0.0, 4.0, 8.0),
              push=(0.5, 1.0), k_ank=(1.0, 1.5, 2.5))
SPACE = dict(L=(0.6, 0.8, 1.0), T=(1.0, 1.25, 1.5), lift=(0.6, 1.0), swing_knee=(0.6, 1.0), knee_nom=(0.7, 1.0),
             heel_add=(0.0, 6.0), k_ank=(1.0, 2.0))
STAB_GRID = (0.0, 0.03, 0.075)
RA_SCALE = dict(S=1.0, **{"HD-S": 1.075, "M": 1.15, "HD-M": 1.225, "L": 1.30, "HD": 1.30})
# Round 3 (Craig 5:50 PM PT): posture so stance keeps the ankle 3-5 deg inside the -25 deg stop (DORSI_MAX), scored with the
# 1 deg uphill PRACTICE floors PRACTICE_UP1 of the uphill branch's sim/mujoco/uphill.py (seeds 700-799, generator 20261219).
POSTURE = dict(com_off=(0.0, -0.005, -0.010, -0.015), trunk=(-0.05, 0.0, 0.05), knee_nom=(0.5, 0.7, 1.0), L=(0.6, 0.8),
               T=(1.0, 1.25))
DORSI_MAX = 22.0
UPHILL_PY = os.environ.get("UPHILL_PY", "/workspace/parallel-ankle-sim/uphill.py")
BASE = dict(L=1.0, T=1.0, lift=1.0, swing_knee=1.0, knee_nom=1.0, pelvis_drop_deg=1.0, heel_add=0.0, push=1.0, k_ank=1.0)
RSU_VARIANT = os.environ.get("RSU_VARIANT", "rsu")      # "rsu_clr" = the same model plus the zero-mass clearance envelope
LOG = os.environ.get("RSU_TUNE_LOG", "/workspace/parallel-ankle-sim/tune/rsu_tune_runs.jsonl")
OUT = os.path.join(HERE, "results", "rsu_ankle_tuning.json")


def candidate(n, c):
    c = dict(BASE, **c)
    e = RA._pick(n)
    e["g"]["L"] = e["g"]["L"] * c["L"]
    for k in ("t_min", "t_max"):
        if e["g"].get(k):
            e["g"][k] = e["g"][k] * c["T"]
    for k, f in (("knee_nom", c["knee_nom"]), ("pelvis_drop_deg", c["pelvis_drop_deg"]), ("push_deg", c["push"]),
                 ("lift", c["lift"]), ("swing_knee_deg", c["swing_knee"])):
        if k in e["p"] and e["p"][k] is not None:
            e["p"][k] = e["p"][k] * f
    e["p"]["heel_deg"] = (e["p"].get("heel_deg") or 0.0) + c["heel_add"]
    if c.get("com_off"):              # round 3 posture (Craig 5:50 PM PT pick a): CoM offset, m x size scale (- = back)
        off = c["com_off"] * RA_SCALE[n]
        e["p"]["com_off"] = (lambda t, off=off: off)
    if c.get("trunk"):                # trunk pitch, rad (+ = forward lean)
        e["p"]["trunk_pitch"] = float(e["p"].get("trunk_pitch") or 0.0) + c["trunk"]
    if "stab_gait" in c:              # in-gait stabilizer gain (Craig 5:44 PM PT); the pass-8 picks run at 0
        e["p"]["stab_gait"] = c["stab_gait"]
    # round 4 (Craig 6:30 PM PT, E107): torque layer, admittance and knee load, all multipliers on the size's pick
    if any(k in c for k in ("tac_ef", "tac_kg", "knee_ef", "knee_vf")):
        tac = dict(e["p"].get("tac") or {})
        base = {k: tac.get(k, v) for k, v in (("vf", 0.8), ("ef", 1.5), ("vs", 0.8), ("kg", 4.0))}
        tac["ef"] = base["ef"] * c.get("tac_ef", 1.0)
        tac["kg"] = base["kg"] * c.get("tac_kg", 1.0)
        tac["knee"] = dict(ef=tac["ef"] * c.get("knee_ef", 1.0), vf=base["vf"] * c.get("knee_vf", 1.0), vs=base["vs"], kg=tac["kg"])
        e["p"]["tac"] = tac
    if "adm_k" in c:
        k_ = e["p"].get("k_adm") or 0.0
        e["p"]["k_adm"] = [x * c["adm_k"] for x in k_] if isinstance(k_, (list, tuple)) else k_ * c["adm_k"]
    if "adm_lim_s" in c:
        e["p"]["adm_lim"] = e["p"]["adm_lim"] * c["adm_lim_s"]
    if "adm_tau_s" in c:
        e["p"]["adm_tau"] = e["p"]["adm_tau"] * c["adm_tau_s"]
    if "knee_kp" in c:
        e["p"]["kp_mult"] = dict(e["p"].get("kp_mult") or {}, knee=(e["p"].get("kp_mult") or {}).get("knee", 1.0) * c["knee_kp"])
    if "k_roll_f" in c:               # 2026-12-14: multiplier on the lateral ankle-roll DCM feedback k_ank_roll (rad/m)
        e["p"]["k_ank_roll"] = float(e["p"].get("k_ank_roll") or 0.0) * c["k_roll_f"]
    if "roll_lim_f" in c:             # 2026-12-15: multiplier on the ankle-roll clip ank_roll_lim (deg; dcm_walk default 5.0)
        e["p"]["ank_roll_lim"] = float(e["p"].get("ank_roll_lim") or 5.0) * c["roll_lim_f"]
    if "knee_kv" in c:
        kv = dict(e["p"].get("kv") or {})
        if "knee" in kv:
            kv["knee"] = kv["knee"] * c["knee_kv"]
        e["p"]["kv"] = kv
    return e


PAD_RHO = 1070.0   # kg/m3, heel pad density of the model


def extend_heel(r, d_mm):
    """Lengthen the heel contact of both feet rearward by d_mm at run time (Craig 6:13 PM PT): the heelmid box (the flat
    rear contact, 6.0-7.5 mm behind the ankle axis today), the heel_bottom box and the heel pad grow rearward with the front
    edge kept, and the pad mass is added to the foot body. Same change as sim/mujoco/heel_study.py on branch
    envelope-picks-2026-12-11. Nothing in the CAD or the sole drawing changes."""
    import mujoco
    if not d_mm:
        return
    m, d = r.m, d_mm / 1000.0
    for side in ("L", "R"):
        for nm in ("sole_heelmid", "sole_heel_bottom", "heelpad_m0"):
            gid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "%s_%s" % (side, nm))
            assert gid >= 0, nm
            m.geom_size[gid][0] += d / 2.0
            m.geom_pos[gid][0] -= d / 2.0
            if nm == "heelpad_m0":
                m.body_mass[m.geom_bodyid[gid]] += PAD_RHO * d * 2 * m.geom_size[gid][1] * 2 * m.geom_size[gid][2]
    mujoco.mj_setConst(m, r.d)
    mujoco.mj_forward(m, r.d)


_PEAK = {}


def _job(a):
    n, cid, c, grp, name, pv, fl = a
    sys.path.insert(0, RA.PASS8_WORK)
    import walk8, w3, w4, feas8, harness, numpy as np   # noqa: E401
    if not hasattr(w3, "_rsu_orig"):
        w3._rsu_orig = (w3.MODELS, w3.install_servo)
        H = harness.Robot.step
        def step(self, *x, **k):
            out = H(self, *x, **k)
            for s in "LR":
                q = float(self.d.qpos[self.qadr[self.idx[s + "_ankle_pitch"]]])
                _PEAK["dorsi"] = min(_PEAK.get("dorsi", 0.0), q)
                _PEAK["knee_sat"] = max(_PEAK.get("knee_sat", 0.0), float(self.sat_time[self.idx[s + "_knee"]]))
            return out
        harness.Robot.step = step
    w3.MODELS = os.path.join(RA.RSU_MODELS, RSU_VARIANT)
    if RSU_VARIANT == "rsu_clr":         # 6:56 PM PT: clearance measured on the RSU envelope
        RA.patch_probe(w3, n)
    k = dict(BASE, **c)["k_ank"]
    def inst(r, _o=w3._rsu_orig[1]):
        _o(r)
        for i, nm in enumerate(r.names):
            if nm.endswith(("ankle_pitch", "ankle_roll")):
                r.stall[i] = min(r.stall[i] * k, 0.9 * (RA.summary(n)["worst"]["pitch_nm" if nm.endswith("pitch") else "roll_nm"]))
        RA.install(r)
    w3.install_servo = inst
    _PEAK["dorsi"] = 0.0
    _PEAK["knee_sat"] = 0.0
    dw = 2.0 * float(c.get("dw_mm", 0.0)) / 1000.0   # 2026-12-12 stance-width lever: planned foot-to-foot width + 2 x dw_mm
    fn = lambda r, e: feas8.plan(float(r.com()[2]), w4.half_width(r) + dw, e["g"], w4.SCALE[n])
    hm = c.get("heel_mm", 0)
    pre = (lambda r, e: extend_heel(r, hm)) if hm else None
    res = walk8.safe(n, candidate(n, c), dict(pv), t_end=3.0, steps_fn=fn, pre=pre, floor=fl if isinstance(fl, list) else (tuple(fl) if fl else None))
    out = {k_: res.get(k_) for k_ in ("fell", "sp", "v_plan", "clear_mm", "end_tilt_deg", "err")}
    out["peak_dorsi_deg"] = round(-float(np.degrees(_PEAK["dorsi"])), 2)
    out["knee_sat_s"] = round(_PEAK["knee_sat"], 4)   # longest continuous knee saturation (|tau| >= 0.99 stall), either knee
    rec = dict(size=n, cid=cid, cand=c, group=grp, run=name, **out)
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def score(R):
    return (sum(map(RA.strict_rsu, R)), sum(not r["fell"] for r in R), -sum(min(r["end_tilt_deg"] or 99, 99) for r in R))


def main():
    import eval_sets8 as E
    from multiprocessing import Pool
    args = sys.argv
    sizes = args[args.index("--sizes") + 1].split(",") if "--sizes" in args else ["HD", "L", "HD-M", "M", "HD-S", "S"]
    N = int(args[args.index("--n") + 1]) if "--n" in args else 16
    procs = int(args[args.index("--procs") + 1]) if "--procs" in args else 2
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    allsets = dict(E.ROBUST + E.TUNE)
    out = dict(what="RSU ankle tuning pass, practice sets only (selection: SEL of ROBUST + TUNE; scored on ROBUST + TUNE and FLOOR_TUNE x seed0). MuJoCo sim ESTIMATES.",
               doc="docs/sim/RSU_ANKLE_TUNING.md", sel=SEL, space=SPACE, sets_digest=E.digest(), sizes={})
    if os.path.exists(OUT):
        out["sizes"] = json.load(open(OUT)).get("sizes", {})
    with Pool(procs) as pool:
        for n in sizes:
            if n in out["sizes"] and "final" in out["sizes"][n]:
                continue
            rng = random.Random(20261211 + RA.SIZES.index(n))
            cands = [{k: BASE[k] for k in SPACE}]
            while len(cands) < N:
                c = {k: rng.choice(v) for k, v in SPACE.items()}
                if c not in cands:
                    cands.append(c)
            jobs = [(n, i, c, "sel", nm, allsets[nm], None) for i, c in enumerate(cands) for nm in SEL]
            R = list(pool.imap_unordered(_job, jobs))
            ranked = sorted(range(len(cands)), key=lambda i: score([r for r in R if r["cid"] == i]), reverse=True)
            best = ranked[0]
            fj = [(n, best, cands[best], g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
            fj += [(n, best, cands[best], "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
            F = list(pool.imap_unordered(_job, fj))
            st = [r for r in F if r["group"] in ("robust", "tune")]; fl = [r for r in F if r["group"].startswith("floor:")]
            s0 = [r for r in st if r["run"] == "seed0"][0]
            out["sizes"][n] = dict(
                selection=[dict(cid=i, cand=cands[i], sel_strict=score([r for r in R if r["cid"] == i])[0],
                                sel_upright=score([r for r in R if r["cid"] == i])[1]) for i in ranked],
                pick=cands[best],
                final=dict(stand_strict=sum(map(RA.strict_rsu, st)), stand_n=len(st), falls=sum(bool(r["fell"]) for r in st),
                           seed0_walk_stop=RA.strict_rsu(s0), seed0_speed_m_s=s0["sp"], seed0_v_plan=s0["v_plan"],
                           floor_tune_strict=sum(map(RA.strict_rsu, fl)), floor_tune_n=len(fl),
                           floor_tune={r["group"][6:]: RA.strict_rsu(r) for r in fl},
                           peak_dorsi_deg=max(r["peak_dorsi_deg"] for r in F),
                           peak_dorsi_upright_deg=max([r["peak_dorsi_deg"] for r in F if not r["fell"]] or [None])),
                runs=F)
            json.dump(out, open(OUT, "w"), indent=1, sort_keys=True, default=float)
            print(n, out["sizes"][n]["pick"], out["sizes"][n]["final"]["stand_strict"], out["sizes"][n]["final"]["floor_tune_strict"], flush=True)


def _uphill():
    import runpy
    U = runpy.run_path(UPHILL_PY, run_name="uphill_practice")
    return U["PRACTICE_UP1"], U["digest"]()


def posture(N=10):
    """Round 3: posture search on the RSU model, practice only. Selection: SEL[:4] + PRACTICE_UP1[:2]; score = strict passes,
    then upright runs, with candidates whose upright runs exceed DORSI_MAX dorsiflexion ranked last. The pick is scored on
    ROBUST + TUNE (19), FLOOR_TUNE x seed0 (11) and PRACTICE_UP1 (12)."""
    import eval_sets8 as E
    from multiprocessing import Pool
    out = json.load(open(OUT))
    UP, udig = _uphill()
    out["uphill_practice_digest"] = udig
    procs = int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 2
    allsets = dict(E.ROBUST + E.TUNE)
    with Pool(procs) as pool:
        for n in ["HD", "L", "HD-M", "M", "HD-S", "S"]:
            if "posture" in out["sizes"].get(n, {}):
                continue
            rng = random.Random(20261250 + RA.SIZES.index(n))
            cands = [dict(out["sizes"][n]["pick"])]
            while len(cands) < N:
                c = dict(out["sizes"][n]["pick"], **{k: rng.choice(v) for k, v in POSTURE.items()})
                if c not in cands:
                    cands.append(c)
            jobs = [(n, 200 + i, c, "sel", nm, allsets[nm], None) for i, c in enumerate(cands) for nm in SEL[:4]]
            jobs += [(n, 200 + i, c, "sel_up", nm, pv, fl) for i, c in enumerate(cands) for nm, pv, fl in UP[:2]]
            R = list(pool.imap_unordered(_job, jobs))
            def sc(i):
                Ri = [r for r in R if r["cid"] == 200 + i]
                up = [r for r in Ri if not r["fell"]]
                ok = bool(up) and all(r["peak_dorsi_deg"] <= DORSI_MAX for r in up)   # fixed 6:30 PM PT: all-fall no longer passes
                return (ok,) + score(Ri)
            ranked = sorted(range(len(cands)), key=sc, reverse=True)
            b = ranked[0]
            fj = [(n, 300, cands[b], g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
            fj += [(n, 300, cands[b], "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
            fj += [(n, 300, cands[b], "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
            F = list(pool.imap_unordered(_job, fj))
            st = [r for r in F if r["group"] in ("robust", "tune")]
            fl_ = [r for r in F if r["group"].startswith("floor:")]
            up_ = [r for r in F if r["group"].startswith("up1:")]
            ups = [r["peak_dorsi_deg"] for r in F if not r["fell"]]
            out["sizes"][n]["posture"] = dict(
                selection=[dict(cand=cands[i], key=list(sc(i))) for i in ranked], pick=cands[b],
                final=dict(stand_strict=sum(map(RA.strict_rsu, st)), upright=sum(not r["fell"] for r in st), stand_n=len(st),
                           floor_tune_strict=sum(map(RA.strict_rsu, fl_)), floor_tune_n=len(fl_),
                           up1_strict=sum(map(RA.strict_rsu, up_)), up1_upright=sum(not r["fell"] for r in up_), up1_n=len(up_),
                           peak_dorsi_upright_deg=max(ups) if ups else None, peak_dorsi_deg=max(r["peak_dorsi_deg"] for r in F)),
                runs=F)
            json.dump(out, open(OUT, "w"), indent=1, sort_keys=True, default=float)
            print(n, cands[b], out["sizes"][n]["posture"]["final"], flush=True)


def stab():
    """stab_gait grid on each size's tuned pick, all 19 ROBUST + TUNE runs (practice only)."""
    import eval_sets8 as E
    from multiprocessing import Pool
    out = json.load(open(OUT))
    procs = int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 2
    with Pool(procs) as pool:
        for n in ["HD", "L", "HD-M", "M", "HD-S", "S"]:
            if n not in out["sizes"] or "stab_gait" in out["sizes"][n]:
                continue
            res = {}
            for k, gk in enumerate(STAB_GRID):
                c = dict(out["sizes"][n]["pick"], stab_gait=gk)
                jobs = [(n, 100 + k, c, g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
                R = list(pool.imap_unordered(_job, jobs))
                res[str(gk)] = dict(stand_strict=sum(map(RA.strict_rsu, R)), upright=sum(not r["fell"] for r in R), n=len(R),
                                    peak_dorsi_deg=max(r["peak_dorsi_deg"] for r in R))
            out["sizes"][n]["stab_gait"] = res
            json.dump(out, open(OUT, "w"), indent=1, sort_keys=True, default=float)
            print(n, res, flush=True)


def finalize():
    """Pick of record per size. The round-3 ranking let a candidate with no upright runs pass the dorsiflexion gate
    vacuously, so the posture pick is kept only if its final has at least as many upright stand runs as the round-2 pick
    and its upright peak dorsiflexion is <= DORSI_MAX. Otherwise the round-2 pick stays, and it gets its own PRACTICE_UP1
    run (12) so every size has an uphill count for the pick of record."""
    from multiprocessing import Pool
    out = json.load(open(OUT))
    UP, udig = _uphill()
    procs = int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 2
    with Pool(procs) as pool:
        for n in ["HD", "L", "HD-M", "M", "HD-S", "S"]:
            s = out["sizes"][n]
            if "record" in s:
                continue
            p = s["posture"]
            r2_up = s["final"]["stand_n"] - s["final"]["falls"]
            pf = p["final"]
            keep = (p["pick"] != s["pick"] and pf["upright"] >= r2_up and pf["peak_dorsi_upright_deg"] is not None
                    and pf["peak_dorsi_upright_deg"] <= DORSI_MAX)
            if keep or p["pick"] == s["pick"]:
                up_ = [r for r in p["runs"] if r["group"].startswith("up1:")]
                src = "posture" if keep else "round2"
            else:
                up_ = list(pool.imap_unordered(_job, [(n, 400, s["pick"], "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]))
                src = "round2"
            s["record"] = dict(source=src, pick=p["pick"] if keep else s["pick"], up1_strict=sum(map(RA.strict_rsu, up_)),
                               up1_upright=sum(not r["fell"] for r in up_), up1_n=len(up_),
                               up1_peak_dorsi_deg=max(r["peak_dorsi_deg"] for r in up_), up1_runs=up_)
            json.dump(out, open(OUT, "w"), indent=1, sort_keys=True, default=float)
            print(n, src, {k: v for k, v in s["record"].items() if k != "up1_runs"}, flush=True)


def heel():
    """Heel variant (Craig 6:13 PM PT): +17 mm longer heel next to the current heel, practice floors only (FLOOR_TUNE x
    seed 0, 11 floors). At +17 mm, 4 candidates per size around the pick of record (the pick; trailing heel 0 <-> 6 deg;
    k_ank 1 <-> 2; CoM 5 mm back x size scale) are run on all 11 floors and the best by strict, then upright, is kept.
    The current heel uses the pick of record's own floor runs (round 2). Where any +17 mm candidate stays upright on a floor,
    the CoM-back candidate is also run on the current heel as a control."""
    import eval_sets8 as E
    from multiprocessing import Pool
    out = json.load(open(OUT))
    procs = int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 2
    with Pool(procs) as pool:
        for n in ["HD", "L", "HD-M", "M", "HD-S", "S"]:
            s = out["sizes"][n]
            if "heel17" in s:
                continue
            b = dict(s["record"]["pick"])
            cands = [dict(b, heel_mm=17), dict(b, heel_mm=17, heel_add=6.0 if not b.get("heel_add") else 0.0),
                     dict(b, heel_mm=17, k_ank=2.0 if b.get("k_ank", 1.0) == 1.0 else 1.0), dict(b, heel_mm=17, com_off=-0.005)]
            jobs = [(n, 500 + i, c, "floor:" + f_, "seed0", dict(seed=0), fl) for i, c in enumerate(cands) for f_, fl in E.FLOOR_TUNE]
            R = list(pool.imap_unordered(_job, jobs))
            res = []
            for i, c in enumerate(cands):
                Ri = [r for r in R if r["cid"] == 500 + i]
                res.append(dict(cand=c, key=list(score(Ri)), floor_strict=sum(map(RA.strict_rsu, Ri)),
                                floor_upright=sum(not r["fell"] for r in Ri), n=len(Ri),
                                peak_dorsi_deg=max(r["peak_dorsi_deg"] for r in Ri), runs=Ri))
            best = max(range(len(cands)), key=lambda i: res[i]["key"])
            f0 = [r for r in s["runs"] if str(r.get("group", "")).startswith("floor")] if "runs" in s else []
            s["heel17"] = dict(current_heel=dict(floor_strict=s["final"]["floor_tune_strict"], n=s["final"]["floor_tune_n"],
                                                 floor_upright=sum(not r["fell"] for r in f0) if f0 else None),
                               candidates=res, pick=cands[best], best=best)
            if any(r["floor_upright"] for r in res):   # control: the CoM-back candidate on the current heel
                cc = dict(b, com_off=-0.005)
                Rc = list(pool.imap_unordered(_job, [(n, 600, cc, "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]))
                s["heel17"]["current_heel_com_back_control"] = dict(cand=cc, floor_strict=sum(map(RA.strict_rsu, Rc)),
                    floor_upright=sum(not r["fell"] for r in Rc), n=len(Rc), peak_dorsi_deg=max(r["peak_dorsi_deg"] for r in Rc), runs=Rc)
            json.dump(out, open(OUT, "w"), indent=1, sort_keys=True, default=float)
            print(n, "cur", s["heel17"]["current_heel"], "| +17", [(r["floor_strict"], r["floor_upright"], r["peak_dorsi_deg"]) for r in res], "best", best, flush=True)


R4 = dict(tac_ef=(0.6, 1.0, 1.5), tac_kg=(0.5, 1.0, 2.0), knee_ef=(0.5, 0.75, 1.0), knee_vf=(0.2, 0.5, 1.0),
          adm_k=(0.5, 1.0, 1.5), adm_lim_s=(0.5, 1.0, 2.0), adm_tau_s=(0.5, 1.0, 2.0),
          knee_kp=(0.7, 1.0, 1.3), knee_kv=(0.5, 1.0, 2.0), knee_nom=(0.5, 0.7, 1.0))


def score4(R):
    """Round-4 key: strict passes, upright runs, upright runs with peak dorsiflexion <= DORSI_MAX (a run that fell never
    counts here), then shorter knee saturation, then lower end tilt."""
    up = [r for r in R if not r["fell"]]
    return (sum(map(RA.strict_rsu, R)), len(up), sum(r["peak_dorsi_deg"] <= DORSI_MAX for r in up),
            -round(sum(r.get("knee_sat_s") or 0.0 for r in R) / max(len(R), 1), 4),
            -sum(min(r["end_tilt_deg"] or 99, 99) for r in R))


def retune(N=16):
    """Round 4 (Craig 6:30 PM PT, E107): torque layer (tac ef, kg; knee ef and rate limit), admittance (k_adm, adm_lim,
    adm_tau) and knee load (stance knee, knee kp and kv) around each size's pick of record. Practice sets only. Selection
    on SEL[:4] stand + FLOOR_TUNE[0] + PRACTICE_UP1[0] with score4; the pick is scored on ROBUST + TUNE (19), FLOOR_TUNE x
    seed 0 (11) and PRACTICE_UP1 (12). The pick of record is also rerun on the 19 stand runs for its knee saturation."""
    import eval_sets8 as E
    from multiprocessing import Pool
    out = json.load(open(OUT))
    UP, udig = _uphill()
    procs = int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 2
    allsets = dict(E.ROBUST + E.TUNE)
    f0n, f0 = E.FLOOR_TUNE[0]
    with Pool(procs) as pool:
        for n in ["HD-M", "HD", "S", "L", "M", "HD-S"]:
            s = out["sizes"][n]
            if "retune" in s:
                continue
            t0 = time.time()
            rng = random.Random(20261800 + RA.SIZES.index(n))
            b = dict(s["record"]["pick"])
            cands = [dict(b)]
            while len(cands) < N:
                c = dict(b, **{k: rng.choice(v) for k, v in R4.items()})
                if c not in cands:
                    cands.append(c)
            jobs = [(n, 700 + i, c, "sel", nm, allsets[nm], None) for i, c in enumerate(cands) for nm in SEL[:4]]
            jobs += [(n, 700 + i, c, "sel_floor", "seed0", dict(seed=0), f0) for i, c in enumerate(cands)]
            jobs += [(n, 700 + i, c, "sel_up", UP[0][0], UP[0][1], UP[0][2]) for i, c in enumerate(cands)]
            R = list(pool.imap_unordered(_job, jobs))
            keys = {i: score4([r for r in R if r["cid"] == 700 + i]) for i in range(len(cands))}
            ranked = sorted(keys, key=lambda i: keys[i], reverse=True)
            bi = ranked[0]
            fj = [(n, 800, cands[bi], g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
            fj += [(n, 800, cands[bi], "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
            fj += [(n, 800, cands[bi], "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
            fj += [(n, 801, b, g + "_before", nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
            F = list(pool.imap_unordered(_job, fj))
            def summ(rs):
                up = [r for r in rs if not r["fell"]]
                ks = [r.get("knee_sat_s") or 0.0 for r in rs]
                return dict(strict=sum(map(RA.strict_rsu, rs)), upright=len(up), n=len(rs),
                            upright_dorsi_ok=sum(r["peak_dorsi_deg"] <= DORSI_MAX for r in up),
                            peak_dorsi_upright_deg=max([r["peak_dorsi_deg"] for r in up] or [None]),
                            knee_sat_max_s=round(max(ks), 4) if ks else None, knee_sat_mean_s=round(sum(ks) / len(ks), 4) if ks else None,
                            seed0_speed_m_s=next((r["sp"] for r in rs if r["run"] == "seed0" and r["group"] in ("robust", "tune")), None))
            st = [r for r in F if r["cid"] == 800 and r["group"] in ("robust", "tune")]
            s["retune"] = dict(selection=[dict(cand=cands[i], key=list(keys[i])) for i in ranked], pick=cands[bi],
                               before_stand=summ([r for r in F if r["cid"] == 801]),
                               stand=summ(st), floors=summ([r for r in F if r["group"].startswith("floor:")]),
                               uphill=summ([r for r in F if r["group"].startswith("up1:")]),
                               wall_s=round(time.time() - t0, 1), runs=F, sel_runs=R)
            json.dump(out, open(OUT, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", bi, {k: s["retune"][k] for k in ("before_stand", "stand", "floors", "uphill", "wall_s")}, flush=True)


def record4():
    """Round-4 pick of record (Jade's call, 6:55 PM PT): the round-4 pick replaces the earlier pick unless the total of
    upright runs over stand (19), floors (11) and uphill (12) goes down. No simulation."""
    out = json.load(open(OUT))
    for n, s in out["sizes"].items():
        R = s["retune"]
        b_st = [r for r in s["runs"] if r["group"] in ("robust", "tune")]
        b_fl = [r for r in s["runs"] if r["group"].startswith("floor")]
        before = sum(not r["fell"] for r in b_st + b_fl + s["record"]["up1_runs"])
        after = R["stand"]["upright"] + R["floors"]["upright"] + R["uphill"]["upright"]
        keep_new = after >= before
        s["record4"] = dict(source="round4" if keep_new else s["record"]["source"], pick=R["pick"] if keep_new else s["record"]["pick"],
                            upright_total_before=before, upright_total_after=after)
        print(n, s["record4"]["source"], before, after)
    json.dump(out, open(OUT, "w"), indent=1, sort_keys=True, default=float)


def rescore(procs=2):
    """Re-score under the 6:56 PM PT rule (RA.strict_rsu: RSU leg clearance >= 20 mm and walked speed >= 50 % of planned).
    No new tuning: the two picks of each size, the round-2 pick (before the round-4 re-tune) and the round-4 pick, are rerun on
    the practice sets (ROBUST + TUNE 19, FLOOR_TUNE x seed 0 11, PRACTICE_UP1 12) on the model with the clearance envelope.
    Dynamics are unchanged; only the clearance is new. Needs RSU_VARIANT=rsu_clr."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT))
    UP, udig = _uphill()
    with Pool(procs) as pool:
        for n in ["HD", "HD-M", "S", "L", "M", "HD-S"]:
            s = out["sizes"][n]
            if "rescore" in s:
                continue
            t0 = time.time()
            picks = dict(round2=s["record"]["pick"], round4=s["retune"]["pick"])
            res = {}
            for tag, c in picks.items():
                jobs = [(n, 900, c, g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
                jobs += [(n, 900, c, "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
                jobs += [(n, 900, c, "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
                R = list(pool.imap_unordered(_job, jobs))
                def sm(rs):
                    up = [r for r in rs if not r["fell"]]
                    clr = [r["clear_mm"] for r in rs if r.get("clear_mm") is not None]
                    return dict(n=len(rs), strict_rsu=sum(map(RA.strict_rsu, rs)), strict_old=sum(map(RA.strict_rsu, rs)), upright=len(up),
                                upright_clear_ok=sum(1 for r in up if (r.get("clear_mm") or 0) >= RA.CLR_MARGIN_MM),
                                upright_fast_ok=sum(1 for r in up if r.get("v_plan") and r["sp"] >= RA.MIN_SPEED_FRAC * r["v_plan"]),
                                min_clear_mm=min(clr) if clr else None,
                                speed_frac_best=round(max([r["sp"] / r["v_plan"] for r in up if r.get("v_plan")] or [0.0]), 3))
                res[tag] = dict(pick=c, stand=sm([r for r in R if r["group"] in ("robust", "tune")]),
                                floors=sm([r for r in R if r["group"].startswith("floor:")]),
                                uphill=sm([r for r in R if r["group"].startswith("up1:")]), runs=R)
                print(n, tag, {k: v for k, v in res[tag].items() if k in ("stand", "floors", "uphill")}, flush=True)
            s["rescore"] = dict(res, wall_s=round(time.time() - t0, 1), rule="strict_rsu: no fall, end tilt <= 10 deg, RSU clearance >= 20 mm, speed >= 50 % of planned")
            json.dump(out, open(OUT, "w"), indent=1, sort_keys=True, default=float)



# ---- 2026-12-12 daily ankle auto-tune (Craig, 3:24 AM PT; early run of the daily step 5) ------------------------------------
# Craig's 6:56 PM PT Dec 11 recommendation list, section 12 of docs/sim/RSU_ANKLE_TUNING.md: add a stance-width lever
# (a hip-roll offset that widens the feet) so the walk keeps the legs apart. Practice and tuning sets only, ONE process.
# dw_mm = lateral widening of every planned footstep, mm per side (the planned foot-to-foot width grows by 2 x dw_mm). The
# hip-roll offset that gives it is reported as atan(dw / hip-to-ankle height) in docs/sim/ANKLE_RETUNE_2026-12-12.md.
STANCE_DW_MM = (0.0, 5.0, 10.0, 15.0, 20.0, 30.0)   # HD first ran (0, 10, 20, 30, 40): every run at 20 mm or more fell
# Domain randomization, widened one step (the previous pass was stable: strict held at 0 at every size and upright counts
# moved by at most 2 runs per set between section 11 and the section-12 rescore). Practice set WIDE1, new seeds 40-45, with
# friction, pelvis mass and knee rating one step past ROBUST + TUNE (mu x0.55 -> x0.50, mass +6 % -> +7 %, knee x0.985 /
# x1.015 -> x0.975 / x1.025). None of these runs is a HOLD, FRESH or eval_sets9 / eval_sets10 run. Pushes and latency are
# not perturbations this runner supports, so they are not widened.
WIDE1 = [("wide_seed40_mu_x0.50", dict(seed=40, mu=0.50)), ("wide_seed41_mass_+7pct", dict(seed=41, dm=0.07)),
         ("wide_seed42_knee_x0.975", dict(seed=42, k=0.975)), ("wide_seed43_knee_x1.025", dict(seed=43, k=1.025)),
         ("wide_seed44_mass_+4.5pct_mu_x0.55", dict(seed=44, dm=0.045, mu=0.55)),
         ("wide_seed45_mass_+7pct_mu_x0.50", dict(seed=45, dm=0.07, mu=0.50))]
STABLE_TOL_RUNS = 2


def score5(R):
    """2026-12-12 key: strict passes, upright runs with RSU clearance >= 20 mm, upright runs, then the median clearance of the
    upright runs (higher is better), then shorter knee saturation."""
    up = [r for r in R if not r["fell"]]
    cl = sorted(r["clear_mm"] for r in up if r.get("clear_mm") is not None)
    med = cl[len(cl) // 2] if cl else -999.0
    return (sum(map(RA.strict_rsu, R)), sum(1 for r in up if (r.get("clear_mm") or -999) >= RA.CLR_MARGIN_MM), len(up), med,
            -round(sum(r.get("knee_sat_s") or 0.0 for r in R) / max(len(R), 1), 4))


def _sm(rs):
    up = [r for r in rs if not r["fell"]]
    clr = [r["clear_mm"] for r in up if r.get("clear_mm") is not None]
    return dict(n=len(rs), strict_rsu=sum(map(RA.strict_rsu, rs)), upright=len(up),
                upright_clear_ok=sum(1 for r in up if (r.get("clear_mm") or -999) >= RA.CLR_MARGIN_MM),
                upright_fast_ok=sum(1 for r in up if r.get("v_plan") and r["sp"] >= RA.MIN_SPEED_FRAC * r["v_plan"]),
                min_clear_upright_mm=min(clr) if clr else None, max_clear_upright_mm=max(clr) if clr else None,
                speed_frac_best=round(max([r["sp"] / r["v_plan"] for r in up if r.get("v_plan")] or [0.0]), 3),
                peak_dorsi_upright_deg=max([r["peak_dorsi_deg"] for r in up] or [None]))


def stance(sizes=("HD", "HD-M", "L", "M", "S", "HD-S"), procs=1):
    """2026-12-12: stance-width lever on the RSU model with the clearance envelope (RSU_VARIANT=rsu_clr), around each size's
    pick of record (record4). Candidates: dw_mm in STANCE_DW_MM x (the pick's k_ank, k_ank toggled 1 <-> 2) = 12 per size.
    Selection on SEL[:4] stand + FLOOR_TUNE[0] + PRACTICE_UP1[0] with score5. The pick is scored on ROBUST + TUNE (19),
    FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12) and WIDE1 (6); the before pick (record4) also gets WIDE1. The before counts
    on the other sets are the cached section-12 rescore. The pick replaces record4 only if its strict count does not drop and
    its upright total over the 42 practice runs drops by at most STABLE_TOL_RUNS (else record4 stays). Practice only."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT))
    UP, udig = _uphill()
    allsets = dict(E.ROBUST + E.TUNE)
    f0n, f0 = E.FLOOR_TUNE[0]
    with Pool(procs) as pool:
        for n in sizes:
            s = out["sizes"][n]
            if "stance_1212" in s:
                continue
            t0 = time.time()
            b = dict(s["record4"]["pick"])
            kt = 2.0 if b.get("k_ank", 1.0) == 1.0 else 1.0
            cands = [dict(b, dw_mm=dw) for dw in STANCE_DW_MM] + [dict(b, dw_mm=dw, k_ank=kt) for dw in STANCE_DW_MM]
            jobs = [(n, 1000 + i, c, "sel", nm, allsets[nm], None) for i, c in enumerate(cands) for nm in SEL[:4]]
            jobs += [(n, 1000 + i, c, "sel_floor", "seed0", dict(seed=0), f0) for i, c in enumerate(cands)]
            jobs += [(n, 1000 + i, c, "sel_up", UP[0][0], UP[0][1], UP[0][2]) for i, c in enumerate(cands)]
            R = list(pool.imap_unordered(_job, jobs))
            keys = {i: score5([r for r in R if r["cid"] == 1000 + i]) for i in range(len(cands))}
            ranked = sorted(keys, key=lambda i: keys[i], reverse=True)
            bi = ranked[0]
            fj = [(n, 1100, cands[bi], g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
            fj += [(n, 1100, cands[bi], "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
            fj += [(n, 1100, cands[bi], "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
            fj += [(n, 1100, cands[bi], "wide1", nm, pv, None) for nm, pv in WIDE1]
            fj += [(n, 1101, b, "wide1_before", nm, pv, None) for nm, pv in WIDE1]
            F = list(pool.imap_unordered(_job, fj))
            src = s["record4"]["source"]
            bef = s["rescore"]["round4" if src == "round4" else "round2"]
            aft = dict(stand=_sm([r for r in F if r["cid"] == 1100 and r["group"] in ("robust", "tune")]),
                       floors=_sm([r for r in F if r["group"].startswith("floor:")]),
                       uphill=_sm([r for r in F if r["group"].startswith("up1:")]),
                       wide1=_sm([r for r in F if r["group"] == "wide1"]))
            before = dict(stand=bef["stand"], floors=bef["floors"], uphill=bef["uphill"],
                          wide1=_sm([r for r in F if r["group"] == "wide1_before"]))
            sb = sum(before[k]["strict_rsu"] for k in ("stand", "floors", "uphill"))
            sa = sum(aft[k]["strict_rsu"] for k in ("stand", "floors", "uphill"))
            ub = sum(before[k]["upright"] for k in ("stand", "floors", "uphill"))
            ua = sum(aft[k]["upright"] for k in ("stand", "floors", "uphill"))
            keep = sa >= sb and ua >= ub - STABLE_TOL_RUNS
            s["stance_1212"] = dict(selection=[dict(cand=cands[i], key=list(keys[i])) for i in ranked], pick=cands[bi],
                                    before_pick=b, before=before, after=aft, strict_before=sb, strict_after=sa,
                                    upright_before=ub, upright_after=ua, adopted=bool(keep),
                                    record=cands[bi] if keep else b, wall_s=round(time.time() - t0, 1),
                                    rule="strict_rsu", wide1=WIDE1, dw_grid=list(STANCE_DW_MM), runs=F, sel_runs=R)
            json.dump(out, open(OUT, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", cands[bi], "adopted", keep, "strict", sb, "->", sa, "upright", ub, "->", ua,
                  {k: (before[k]["upright"], aft[k]["upright"], before[k].get("min_clear_mm", before[k].get("min_clear_upright_mm")),
                       aft[k]["min_clear_upright_mm"]) for k in aft}, "wall", round(time.time() - t0), flush=True)


COMPACT = os.path.join(HERE, "results", "ankle_retune_2026-12-12.json")


def export_stance(src=None):
    """2026-12-12: write the compact per-size stance-lever result (no per-run records) to results/ankle_retune_2026-12-12.json
    from the full results file (the tuning run writes its raw runs to OUT; default src = OUT, or env RSU_TUNE_FULL)."""
    full = json.load(open(src or os.environ.get("RSU_TUNE_FULL", OUT)))
    out = dict(what="RSU ankle re-tune 2026-12-12: stance-width lever dw_mm (per side) and the WIDE1 practice set; practice sets only; MuJoCo ESTIMATES",
               doc="docs/sim/ANKLE_RETUNE_2026-12-12.md", sets_digest=full["sets_digest"], dw_grid_mm=list(STANCE_DW_MM),
               wide1=WIDE1, sizes={})
    for n, s in full["sizes"].items():
        t = s.get("stance_1212")
        if t:
            out["sizes"][n] = {k: v for k, v in t.items() if k not in ("runs", "sel_runs")}
            out["sizes"][n]["selection"] = t["selection"][:4]
    json.dump(out, open(COMPACT, "w"), indent=1, sort_keys=True, default=float)
    print(COMPACT, len(out["sizes"]), "sizes")


# ---- 2026-12-13 daily ankle auto-tune (step 5 of the daily routine) -----------------------------------------------------
# Continues the 2026-12-12 stance-width pass. Starting point: each size's 2026-12-12 record (stance_1212.record: L dw 30 mm,
# k_ank 2; the round-4 pick at the other five). Lever: stance width dw_mm alongside the existing gains -- k_ank at L (the
# 12-12 pick sat at the top of the 30 mm grid, so 40 and 50 mm are tried, Jade's pick in section 7 of ANKLE_RETUNE_2026-12-12)
# and the round-4 knee position gain knee_kp (x0.85 / x1.15 on the record's value) at every size. The in-gait stabilizer
# gain stab_gait was not used: it lost upright runs at every size in round 3 (stab_gait block of rsu_ankle_tuning.json).
# Practice and tuning sets only.
KP_STEP = (0.85, 1.15)
STANCE2_L = [dict(dw_mm=40.0), dict(dw_mm=50.0), dict(dw_mm=40.0, k_ank=1.0), dict(dw_mm=50.0, k_ank=1.0),
             dict(dw_mm=30.0, knee_kp_f=1.15), dict(dw_mm=40.0, knee_kp_f=1.15)]
STANCE2_OTHER = [dict(dw_mm=dw, knee_kp_f=f) for dw in (0.0, 5.0, 10.0) for f in KP_STEP]


def _c2(b, d):
    """Candidate = record b with d applied; knee_kp_f multiplies the record's knee_kp (default 1.0)."""
    c = dict(b, **{k: v for k, v in d.items() if k != "knee_kp_f"})
    if "knee_kp_f" in d:
        c["knee_kp"] = round(b.get("knee_kp", 1.0) * d["knee_kp_f"], 4)
    return c


# Domain randomization, widened one more step (the 12-12 pass was stable: strict held at 0 at every size and no size lost
# upright runs beyond the 2-run tolerance; L gained 13). Practice set WIDE2, new seeds 50-55: friction x0.50 -> x0.45,
# pelvis mass +7 % -> +8 %, knee rating x0.975 / x1.025 -> x0.965 / x1.035, plus two combined runs. Push, terrain roughness
# and latency are still not perturbations this runner supports. Not a HOLD, FRESH or eval_sets9 / eval_sets10 run.
WIDE2 = [("wide2_seed50_mu_x0.45", dict(seed=50, mu=0.45)), ("wide2_seed51_mass_+8pct", dict(seed=51, dm=0.08)),
         ("wide2_seed52_knee_x0.965", dict(seed=52, k=0.965)), ("wide2_seed53_knee_x1.035", dict(seed=53, k=1.035)),
         ("wide2_seed54_mass_+5.5pct_mu_x0.50", dict(seed=54, dm=0.055, mu=0.50)),
         ("wide2_seed55_mass_+8pct_mu_x0.45", dict(seed=55, dm=0.08, mu=0.45))]
FULL2 = os.environ.get("RSU_TUNE_FULL", "/workspace/unit1_ankle_retune/rsu_ankle_tuning.with_stance.json")
OUT2 = os.environ.get("RSU_TUNE_OUT2", "/workspace/unit1_ankle_retune/rsu_ankle_tuning.1213.json")
COMPACT2 = os.path.join(HERE, "results", "ankle_retune_2026-12-13.json")


def stance2(sizes=("HD", "HD-M", "L", "M", "S", "HD-S"), procs=1):
    """2026-12-13: candidates around the 12-12 record (STANCE2_L at L, STANCE2_OTHER elsewhere; 6 each), selection as in stance()
    (SEL[:4] + FLOOR_TUNE[0] + PRACTICE_UP1[0], score5). The pick is scored on ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11),
    PRACTICE_UP1 (12), WIDE1 (6) and WIDE2 (6); the 12-12 record also gets WIDE2. Before counts on the other sets = the cached
    12-12 result. Adopted only if strict does not drop and the upright total over stand + floors + uphill + WIDE1 (48 runs)
    drops by at most STABLE_TOL_RUNS and does not drop on WIDE2 by more than STABLE_TOL_RUNS. Practice only."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT2 if os.path.exists(OUT2) else FULL2))
    UP, udig = _uphill()
    allsets = dict(E.ROBUST + E.TUNE)
    f0n, f0 = E.FLOOR_TUNE[0]
    with Pool(procs) as pool:
        for n in sizes:
            s = out["sizes"][n]
            if "stance_1213" in s:
                continue
            t0 = time.time()
            p12 = s["stance_1212"]
            b = dict(p12["record"])
            b.setdefault("dw_mm", 0.0)
            cands = [_c2(b, d) for d in (STANCE2_L if n == "L" else STANCE2_OTHER)]
            jobs = [(n, 2000 + i, c, "sel", nm, allsets[nm], None) for i, c in enumerate(cands) for nm in SEL[:4]]
            jobs += [(n, 2000 + i, c, "sel_floor", "seed0", dict(seed=0), f0) for i, c in enumerate(cands)]
            jobs += [(n, 2000 + i, c, "sel_up", UP[0][0], UP[0][1], UP[0][2]) for i, c in enumerate(cands)]
            R = list(pool.imap_unordered(_job, jobs))
            keys = {i: score5([r for r in R if r["cid"] == 2000 + i]) for i in range(len(cands))}
            ranked = sorted(keys, key=lambda i: keys[i], reverse=True)
            bi = ranked[0]
            fj = [(n, 2100, cands[bi], g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
            fj += [(n, 2100, cands[bi], "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
            fj += [(n, 2100, cands[bi], "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
            fj += [(n, 2100, cands[bi], "wide1", nm, pv, None) for nm, pv in WIDE1]
            fj += [(n, 2100, cands[bi], "wide2", nm, pv, None) for nm, pv in WIDE2]
            fj += [(n, 2101, b, "wide2_before", nm, pv, None) for nm, pv in WIDE2]
            F = list(pool.imap_unordered(_job, fj))
            src = p12["after"] if p12["adopted"] else p12["before"]
            before = dict(stand=src["stand"], floors=src["floors"], uphill=src["uphill"], wide1=src["wide1"],
                          wide2=_sm([r for r in F if r["group"] == "wide2_before"]))
            aft = dict(stand=_sm([r for r in F if r["cid"] == 2100 and r["group"] in ("robust", "tune")]),
                       floors=_sm([r for r in F if r["group"].startswith("floor:")]),
                       uphill=_sm([r for r in F if r["group"].startswith("up1:")]),
                       wide1=_sm([r for r in F if r["group"] == "wide1"]),
                       wide2=_sm([r for r in F if r["group"] == "wide2"]))
            K = ("stand", "floors", "uphill", "wide1")
            sb = sum(before[k]["strict_rsu"] for k in K + ("wide2",))
            sa = sum(aft[k]["strict_rsu"] for k in K + ("wide2",))
            ub = sum(before[k]["upright"] for k in K)
            ua = sum(aft[k]["upright"] for k in K)
            gain = (ua - ub) + (aft["wide2"]["upright"] - before["wide2"]["upright"])
            keep = (sa >= sb and ua >= ub - STABLE_TOL_RUNS and aft["wide2"]["upright"] >= before["wide2"]["upright"] - STABLE_TOL_RUNS
                    and (gain > 0 or sa > sb))
            s["stance_1213"] = dict(selection=[dict(cand=cands[i], key=list(keys[i])) for i in ranked], pick=cands[bi],
                                    before_pick=b, before=before, after=aft, strict_before=sb, strict_after=sa,
                                    upright_before=ub, upright_after=ua, gain_runs=gain, adopted=bool(keep),
                                    record=cands[bi] if keep else b, wall_s=round(time.time() - t0, 1),
                                    rule="strict_rsu", wide2=WIDE2, runs=F, sel_runs=R)
            json.dump(out, open(OUT2, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", {k: cands[bi].get(k) for k in ("dw_mm", "k_ank", "knee_kp")}, "adopted", keep, "strict", sb, "->", sa,
                  "upright48", ub, "->", ua, {k: (before[k]["upright"], aft[k]["upright"], before[k].get("min_clear_upright_mm"),
                  aft[k]["min_clear_upright_mm"]) for k in aft}, "wall", round(time.time() - t0), flush=True)


def export_stance2(src=None):
    """2026-12-13: compact per-size summary (no per-run records) to results/ankle_retune_2026-12-13.json."""
    full = json.load(open(src or OUT2))
    out = dict(what="RSU ankle re-tune 2026-12-13: stance width dw_mm with k_ank / knee_kp, WIDE2 practice set; practice sets only; MuJoCo ESTIMATES",
               doc="docs/sim/ANKLE_RETUNE_2026-12-13.md", sets_digest=full["sets_digest"], wide1=WIDE1, wide2=WIDE2,
               cands_L=STANCE2_L, cands_other=STANCE2_OTHER, sizes={})
    for n, s in full["sizes"].items():
        t = s.get("stance_1213")
        if t:
            out["sizes"][n] = {k: v for k, v in t.items() if k not in ("runs", "sel_runs")}
            out["sizes"][n]["selection"] = t["selection"][:4]
    json.dump(out, open(COMPACT2, "w"), indent=1, sort_keys=True, default=float)
    print(COMPACT2, len(out["sizes"]), "sizes")


# ---- 2026-12-14 daily ankle auto-tune (step 5 of the daily routine) -----------------------------------------------------
# Continues the 2026-12-13 pass (the plan in section 6 of ANKLE_RETUNE_2026-12-13: L at 35 mm with an ankle-roll stabilizer
# gain step). Starting point: each size's 2026-12-13 record (= the 12-12 record: L dw 30 mm, k_ank 2; round-4 pick, dw 0,
# elsewhere). Lever: stance width dw_mm alongside the lateral ankle-roll DCM feedback gain k_ank_roll of the walk controller
# (k_roll_f multiplies the pick's value; ank_roll_lim unchanged). stab_gait still not used (round 3). Practice sets only.
STANCE3_L = [dict(dw_mm=35.0), dict(dw_mm=35.0, k_roll_f=1.25), dict(dw_mm=35.0, k_roll_f=1.5),
             dict(dw_mm=30.0, k_roll_f=1.25), dict(dw_mm=30.0, k_roll_f=1.5), dict(dw_mm=40.0, k_roll_f=1.5)]
STANCE3_OTHER = [dict(dw_mm=0.0, k_roll_f=0.75), dict(dw_mm=0.0, k_roll_f=1.25), dict(dw_mm=0.0, k_roll_f=1.5),
                 dict(dw_mm=5.0, k_roll_f=1.0), dict(dw_mm=5.0, k_roll_f=1.25), dict(dw_mm=5.0, k_roll_f=1.5)]
# Domain randomization one more step (the 12-13 pass was stable: strict 0 held at every size, no record changed, so no
# practice count dropped). Practice set WIDE3, new seeds 60-65: friction x0.45 -> x0.40, pelvis mass +8 % -> +9 %, knee
# rating x0.965 / x1.035 -> x0.955 / x1.045, plus two combined runs. Push, terrain roughness and latency are still not
# perturbations this runner supports. Not a HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9 / eval_sets10 or stair run.
WIDE3 = [("wide3_seed60_mu_x0.40", dict(seed=60, mu=0.40)), ("wide3_seed61_mass_+9pct", dict(seed=61, dm=0.09)),
         ("wide3_seed62_knee_x0.955", dict(seed=62, k=0.955)), ("wide3_seed63_knee_x1.045", dict(seed=63, k=1.045)),
         ("wide3_seed64_mass_+6.5pct_mu_x0.45", dict(seed=64, dm=0.065, mu=0.45)),
         ("wide3_seed65_mass_+9pct_mu_x0.40", dict(seed=65, dm=0.09, mu=0.40))]
FULL3 = os.environ.get("RSU_TUNE_FULL3", "/workspace/unit1_ankle_retune/rsu_ankle_tuning.1213.json")
OUT3 = os.environ.get("RSU_TUNE_OUT3", "/workspace/unit1_ankle_retune/rsu_ankle_tuning.1214.json")
COMPACT3 = os.path.join(HERE, "results", "ankle_retune_2026-12-14.json")


def stance3(sizes=("HD", "HD-M", "L", "M", "S", "HD-S"), procs=1):
    """2026-12-14: candidates around the 12-13 record (STANCE3_L at L, STANCE3_OTHER elsewhere; 6 each), selection as in
    stance2 (SEL[:4] + FLOOR_TUNE[0] + PRACTICE_UP1[0], score5). The pick is scored on ROBUST + TUNE (19), FLOOR_TUNE x seed 0
    (11), PRACTICE_UP1 (12), WIDE1 (6), WIDE2 (6) and WIDE3 (6); the record also gets WIDE3. Before counts on the other sets =
    the cached 12-13 record counts. Adopted only if strict does not drop, the upright total over stand + floors + uphill +
    WIDE1 + WIDE2 (54 runs) drops by at most STABLE_TOL_RUNS, WIDE3 upright drops by at most STABLE_TOL_RUNS, and there is a
    net gain. Practice only."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT3 if os.path.exists(OUT3) else FULL3))
    UP, udig = _uphill()
    allsets = dict(E.ROBUST + E.TUNE)
    f0n, f0 = E.FLOOR_TUNE[0]
    with Pool(procs) as pool:
        for n in sizes:
            s = out["sizes"][n]
            if "stance_1214" in s:
                continue
            t0 = time.time()
            p13 = s["stance_1213"]
            b = dict(p13["record"])
            b.setdefault("dw_mm", 0.0)
            cands = [dict(b, **d) for d in (STANCE3_L if n == "L" else STANCE3_OTHER)]
            jobs = [(n, 3000 + i, c, "sel", nm, allsets[nm], None) for i, c in enumerate(cands) for nm in SEL[:4]]
            jobs += [(n, 3000 + i, c, "sel_floor", "seed0", dict(seed=0), f0) for i, c in enumerate(cands)]
            jobs += [(n, 3000 + i, c, "sel_up", UP[0][0], UP[0][1], UP[0][2]) for i, c in enumerate(cands)]
            R = list(pool.imap_unordered(_job, jobs))
            keys = {i: score5([r for r in R if r["cid"] == 3000 + i]) for i in range(len(cands))}
            ranked = sorted(keys, key=lambda i: keys[i], reverse=True)
            bi = ranked[0]
            fj = [(n, 3100, cands[bi], g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
            fj += [(n, 3100, cands[bi], "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
            fj += [(n, 3100, cands[bi], "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
            fj += [(n, 3100, cands[bi], "wide1", nm, pv, None) for nm, pv in WIDE1]
            fj += [(n, 3100, cands[bi], "wide2", nm, pv, None) for nm, pv in WIDE2]
            fj += [(n, 3100, cands[bi], "wide3", nm, pv, None) for nm, pv in WIDE3]
            fj += [(n, 3101, b, "wide3_before", nm, pv, None) for nm, pv in WIDE3]
            F = list(pool.imap_unordered(_job, fj))
            src = p13["after"] if p13["adopted"] else p13["before"]
            before = dict(stand=src["stand"], floors=src["floors"], uphill=src["uphill"], wide1=src["wide1"], wide2=src["wide2"],
                          wide3=_sm([r for r in F if r["group"] == "wide3_before"]))
            aft = dict(stand=_sm([r for r in F if r["cid"] == 3100 and r["group"] in ("robust", "tune")]),
                       floors=_sm([r for r in F if r["group"].startswith("floor:")]),
                       uphill=_sm([r for r in F if r["group"].startswith("up1:")]),
                       wide1=_sm([r for r in F if r["group"] == "wide1"]),
                       wide2=_sm([r for r in F if r["group"] == "wide2"]),
                       wide3=_sm([r for r in F if r["group"] == "wide3"]))
            K = ("stand", "floors", "uphill", "wide1", "wide2")
            sb = sum(before[k]["strict_rsu"] for k in K + ("wide3",))
            sa = sum(aft[k]["strict_rsu"] for k in K + ("wide3",))
            ub = sum(before[k]["upright"] for k in K)
            ua = sum(aft[k]["upright"] for k in K)
            gain = (ua - ub) + (aft["wide3"]["upright"] - before["wide3"]["upright"])
            keep = (sa >= sb and ua >= ub - STABLE_TOL_RUNS and aft["wide3"]["upright"] >= before["wide3"]["upright"] - STABLE_TOL_RUNS
                    and (gain > 0 or sa > sb))
            s["stance_1214"] = dict(selection=[dict(cand=cands[i], key=list(keys[i])) for i in ranked], pick=cands[bi],
                                    before_pick=b, before=before, after=aft, strict_before=sb, strict_after=sa,
                                    upright_before=ub, upright_after=ua, gain_runs=gain, adopted=bool(keep),
                                    record=cands[bi] if keep else b, wall_s=round(time.time() - t0, 1),
                                    rule="strict_rsu", wide3=WIDE3, runs=F, sel_runs=R)
            json.dump(out, open(OUT3, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", {k: cands[bi].get(k) for k in ("dw_mm", "k_roll_f", "k_ank", "knee_kp")}, "adopted", keep, "strict", sb, "->", sa,
                  "upright54", ub, "->", ua, {k: (before[k]["upright"], aft[k]["upright"], before[k].get("min_clear_upright_mm"),
                  aft[k]["min_clear_upright_mm"]) for k in aft}, "wall", round(time.time() - t0), flush=True)


def export_stance3(src=None):
    """2026-12-14: compact per-size summary (no per-run records) to results/ankle_retune_2026-12-14.json."""
    full = json.load(open(src or OUT3))
    out = dict(what="RSU ankle re-tune 2026-12-14: stance width dw_mm with the ankle-roll DCM feedback gain (k_roll_f x k_ank_roll), WIDE3 practice set; practice sets only; MuJoCo ESTIMATES",
               doc="docs/sim/ANKLE_RETUNE_2026-12-14.md", sets_digest=full["sets_digest"], wide1=WIDE1, wide2=WIDE2, wide3=WIDE3,
               cands_L=STANCE3_L, cands_other=STANCE3_OTHER, sizes={})
    for n, s in full["sizes"].items():
        t = s.get("stance_1214")
        if t:
            out["sizes"][n] = {k: v for k, v in t.items() if k not in ("runs", "sel_runs")}
            out["sizes"][n]["selection"] = t["selection"][:4]
    json.dump(out, open(COMPACT3, "w"), indent=1, sort_keys=True, default=float)
    print(COMPACT3, len(out["sizes"]), "sizes")


# ---- 2026-12-15 daily ankle auto-tune (step 5 of the daily routine) -----------------------------------------------------
# Continues the 2026-12-14 pass. Starting point: each size's 2026-12-14 record (HD-M k_roll_f 1.25 dw 0; M dw 5 k_roll_f 1.5;
# others = 12-13 record). Lever: stance width dw_mm alongside the ankle-roll DCM gain (k_roll_f) and, new, the ankle-roll
# clip (roll_lim_f x ank_roll_lim, default 5 deg). Practice sets only.
STANCE4_L = [dict(dw_mm=30.0, roll_lim_f=1.5), dict(dw_mm=30.0, roll_lim_f=2.0), dict(dw_mm=25.0, roll_lim_f=1.5),
             dict(dw_mm=25.0, k_roll_f=1.25, roll_lim_f=1.5), dict(dw_mm=30.0, k_roll_f=1.25, roll_lim_f=1.5), dict(dw_mm=25.0)]
STANCE4_HDM = [dict(k_roll_f=1.15), dict(k_roll_f=1.35), dict(k_roll_f=1.25, roll_lim_f=1.5),
               dict(k_roll_f=1.35, roll_lim_f=1.5), dict(dw_mm=5.0, k_roll_f=1.25), dict(dw_mm=5.0, k_roll_f=1.35)]
STANCE4_M = [dict(k_roll_f=1.4), dict(k_roll_f=1.6), dict(k_roll_f=1.5, roll_lim_f=1.5),
             dict(k_roll_f=1.6, roll_lim_f=1.5), dict(dw_mm=10.0, k_roll_f=1.5), dict(dw_mm=10.0, k_roll_f=1.25)]
STANCE4_OTHER = [dict(dw_mm=0.0, k_roll_f=1.0, roll_lim_f=1.5), dict(dw_mm=0.0, k_roll_f=1.25, roll_lim_f=1.5),
                 dict(dw_mm=0.0, k_roll_f=1.1), dict(dw_mm=0.0, k_roll_f=0.9),
                 dict(dw_mm=5.0, k_roll_f=1.0, roll_lim_f=1.5), dict(dw_mm=0.0, k_roll_f=1.0, roll_lim_f=2.0)]
# Domain randomization one more step (the 12-14 pass was stable: strict 0 held at every size, no practice count dropped).
# WIDE4, seeds 70-75: friction x0.40 -> x0.35, pelvis mass +9 % -> +10 %, knee rating x0.955 / x1.045 -> x0.945 / x1.055,
# plus two combined runs. Push, terrain roughness and latency are still not perturbations this runner supports.
WIDE4 = [("wide4_seed70_mu_x0.35", dict(seed=70, mu=0.35)), ("wide4_seed71_mass_+10pct", dict(seed=71, dm=0.10)),
         ("wide4_seed72_knee_x0.945", dict(seed=72, k=0.945)), ("wide4_seed73_knee_x1.055", dict(seed=73, k=1.055)),
         ("wide4_seed74_mass_+7.5pct_mu_x0.40", dict(seed=74, dm=0.075, mu=0.40)),
         ("wide4_seed75_mass_+10pct_mu_x0.35", dict(seed=75, dm=0.10, mu=0.35))]
FULL4 = os.environ.get("RSU_TUNE_FULL4", "/workspace/unit1_ankle_retune/rsu_ankle_tuning.1214.json")
OUT4 = os.environ.get("RSU_TUNE_OUT4", "/workspace/unit1_ankle_retune/rsu_ankle_tuning.1215.json")
COMPACT4 = os.path.join(HERE, "results", "ankle_retune_2026-12-15.json")


def stance4(sizes=("HD", "HD-M", "L", "M", "S", "HD-S"), procs=1):
    """2026-12-15: candidates around the 12-14 record (STANCE4_L at L, STANCE4_OTHER elsewhere; 6 each), selection as in
    stance2 (SEL[:4] + FLOOR_TUNE[0] + PRACTICE_UP1[0], score5). The pick is scored on ROBUST + TUNE (19), FLOOR_TUNE x seed 0
    (11), PRACTICE_UP1 (12), WIDE1 (6), WIDE2 (6) and WIDE4 (6); the record also gets WIDE4. Before counts on the other sets =
    the cached 12-14 record counts. Adopted only if strict does not drop, the upright total over stand + floors + uphill +
    WIDE1 + WIDE2 (54 runs) drops by at most STABLE_TOL_RUNS, WIDE4 upright drops by at most STABLE_TOL_RUNS, and there is a
    net gain. Practice only."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT4 if os.path.exists(OUT4) else FULL4))
    UP, udig = _uphill()
    allsets = dict(E.ROBUST + E.TUNE)
    f0n, f0 = E.FLOOR_TUNE[0]
    with Pool(procs) as pool:
        for n in sizes:
            s = out["sizes"][n]
            if "stance_1215" in s:
                continue
            t0 = time.time()
            p14 = s["stance_1214"]
            b = dict(p14["record"])
            b.setdefault("dw_mm", 0.0)
            cands = [dict(b, **d) for d in {"L": STANCE4_L, "HD-M": STANCE4_HDM, "M": STANCE4_M}.get(n, STANCE4_OTHER)]
            jobs = [(n, 4000 + i, c, "sel", nm, allsets[nm], None) for i, c in enumerate(cands) for nm in SEL[:4]]
            jobs += [(n, 4000 + i, c, "sel_floor", "seed0", dict(seed=0), f0) for i, c in enumerate(cands)]
            jobs += [(n, 4000 + i, c, "sel_up", UP[0][0], UP[0][1], UP[0][2]) for i, c in enumerate(cands)]
            R = list(pool.imap_unordered(_job, jobs))
            keys = {i: score5([r for r in R if r["cid"] == 4000 + i]) for i in range(len(cands))}
            ranked = sorted(keys, key=lambda i: keys[i], reverse=True)
            bi = ranked[0]
            fj = [(n, 4100, cands[bi], g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
            fj += [(n, 4100, cands[bi], "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
            fj += [(n, 4100, cands[bi], "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
            fj += [(n, 4100, cands[bi], "wide1", nm, pv, None) for nm, pv in WIDE1]
            fj += [(n, 4100, cands[bi], "wide2", nm, pv, None) for nm, pv in WIDE2]
            fj += [(n, 4100, cands[bi], "wide3", nm, pv, None) for nm, pv in WIDE3]
            fj += [(n, 4100, cands[bi], "wide4", nm, pv, None) for nm, pv in WIDE4]
            fj += [(n, 4101, b, "wide4_before", nm, pv, None) for nm, pv in WIDE4]
            F = list(pool.imap_unordered(_job, fj))
            src = p14["after"] if p14["adopted"] else p14["before"]
            before = dict(stand=src["stand"], floors=src["floors"], uphill=src["uphill"], wide1=src["wide1"], wide2=src["wide2"], wide3=src["wide3"],
                          wide4=_sm([r for r in F if r["group"] == "wide4_before"]))
            aft = dict(stand=_sm([r for r in F if r["cid"] == 4100 and r["group"] in ("robust", "tune")]),
                       floors=_sm([r for r in F if r["group"].startswith("floor:")]),
                       uphill=_sm([r for r in F if r["group"].startswith("up1:")]),
                       wide1=_sm([r for r in F if r["group"] == "wide1"]),
                       wide2=_sm([r for r in F if r["group"] == "wide2"]),
                       wide3=_sm([r for r in F if r["group"] == "wide3"]),
                       wide4=_sm([r for r in F if r["group"] == "wide4"]))
            K = ("stand", "floors", "uphill", "wide1", "wide2", "wide3")
            sb = sum(before[k]["strict_rsu"] for k in K + ("wide4",))
            sa = sum(aft[k]["strict_rsu"] for k in K + ("wide4",))
            ub = sum(before[k]["upright"] for k in K)
            ua = sum(aft[k]["upright"] for k in K)
            gain = (ua - ub) + (aft["wide4"]["upright"] - before["wide4"]["upright"])
            keep = (sa >= sb and ua >= ub - STABLE_TOL_RUNS and aft["wide4"]["upright"] >= before["wide4"]["upright"] - STABLE_TOL_RUNS
                    and (gain > 0 or sa > sb))
            s["stance_1215"] = dict(selection=[dict(cand=cands[i], key=list(keys[i])) for i in ranked], pick=cands[bi],
                                    before_pick=b, before=before, after=aft, strict_before=sb, strict_after=sa,
                                    upright_before=ub, upright_after=ua, gain_runs=gain, adopted=bool(keep),
                                    record=cands[bi] if keep else b, wall_s=round(time.time() - t0, 1),
                                    rule="strict_rsu", wide4=WIDE4, runs=F, sel_runs=R)
            json.dump(out, open(OUT4, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", {k: cands[bi].get(k) for k in ("dw_mm", "k_roll_f", "k_ank", "knee_kp")}, "adopted", keep, "strict", sb, "->", sa,
                  "upright54", ub, "->", ua, {k: (before[k]["upright"], aft[k]["upright"], before[k].get("min_clear_upright_mm"),
                  aft[k]["min_clear_upright_mm"]) for k in aft}, "wall", round(time.time() - t0), flush=True)


def export_stance4(src=None):
    """2026-12-15: compact per-size summary (no per-run records) to results/ankle_retune_2026-12-15.json."""
    full = json.load(open(src or OUT4))
    out = dict(what="RSU ankle re-tune 2026-12-15: stance width dw_mm with the ankle-roll DCM feedback gain and its clip (k_roll_f, roll_lim_f), WIDE4 practice set; practice sets only; MuJoCo ESTIMATES",
               doc="docs/sim/ANKLE_RETUNE_2026-12-15.md", sets_digest=full["sets_digest"], wide1=WIDE1, wide2=WIDE2, wide3=WIDE3, wide4=WIDE4,
               cands_L=STANCE4_L, cands_other=STANCE4_OTHER, sizes={})
    for n, s in full["sizes"].items():
        t = s.get("stance_1215")
        if t:
            out["sizes"][n] = {k: v for k, v in t.items() if k not in ("runs", "sel_runs")}
            out["sizes"][n]["selection"] = t["selection"][:4]
    json.dump(out, open(COMPACT4, "w"), indent=1, sort_keys=True, default=float)
    print(COMPACT4, len(out["sizes"]), "sizes")


# ---- 2026-12-16 daily ankle auto-tune (step 5 of the daily routine) -----------------------------------------------------
# Continues the 2026-12-15 pass. Starting point: each size's 2026-12-15 record (= the 12-14 record; nothing was adopted on
# 12-15). Lever (12-15 "Next pass": the roll lever looks exhausted, try trunk pitch / swing-knee lift): trunk pitch (trunk,
# rad added to p.trunk_pitch, + = forward lean), swing-knee lift (sk_f x the record's swing_knee multiplier on
# p.swing_knee_deg), alongside a stance-width step dw_mm (+5 mm per side; L 30 -> 25 mm). lift_f (foot lift) is supported by
# _c5 but not used in this pass. Practice sets only.
def _c5(b, trunk=0.0, sk_f=1.0, lift_f=1.0, dw_add=0.0):
    """Candidate = record b with a trunk pitch offset, swing-knee and foot-lift multipliers and a stance-width step."""
    c = dict(b)
    if trunk:
        c["trunk"] = round(float(b.get("trunk", 0.0)) + trunk, 4)
    c["swing_knee"] = round(float(b.get("swing_knee", 1.0)) * sk_f, 4)
    c["lift"] = round(float(b.get("lift", 1.0)) * lift_f, 4)
    c["dw_mm"] = float(b.get("dw_mm", 0.0)) + dw_add
    return c


STANCE5 = [dict(trunk=0.05), dict(trunk=-0.05), dict(sk_f=0.8), dict(sk_f=1.25), dict(dw_add=5.0),
           dict(trunk=0.05, sk_f=0.8)]                                                     # every size except L
STANCE5_L = [dict(trunk=0.05), dict(trunk=-0.05), dict(sk_f=0.8), dict(sk_f=1.25), dict(dw_add=-5.0),
             dict(trunk=0.05, dw_add=-5.0)]                                               # L: dw 30 -> 25 mm pairing
# Domain randomization one more step (the 12-15 pass was stable: strict 0 held at every size, no record changed).
# WIDE5, seeds 80-85: friction x0.35 -> x0.30, pelvis mass +10 % -> +11 %, knee rating x0.945 / x1.055 -> x0.935 / x1.065,
# plus two combined runs. Push, terrain roughness and latency are still not perturbations this runner supports.
WIDE5 = [("wide5_seed80_mu_x0.30", dict(seed=80, mu=0.30)), ("wide5_seed81_mass_+11pct", dict(seed=81, dm=0.11)),
         ("wide5_seed82_knee_x0.935", dict(seed=82, k=0.935)), ("wide5_seed83_knee_x1.065", dict(seed=83, k=1.065)),
         ("wide5_seed84_mass_+8.5pct_mu_x0.35", dict(seed=84, dm=0.085, mu=0.35)),
         ("wide5_seed85_mass_+11pct_mu_x0.30", dict(seed=85, dm=0.11, mu=0.30))]
FULL5 = os.environ.get("RSU_TUNE_FULL5", "/workspace/unit1_ankle_retune/rsu_ankle_tuning.1215.json")
OUT5 = os.environ.get("RSU_TUNE_OUT5", "/workspace/unit1_ankle_retune/rsu_ankle_tuning.1216.json")
COMPACT5 = os.path.join(HERE, "results", "ankle_retune_2026-12-16.json")


def stance5(sizes=("HD", "HD-M", "L", "M", "S", "HD-S"), procs=1):
    """2026-12-16: candidates around the 12-15 record (STANCE5_L at L, STANCE5 elsewhere; 6 each), selection as in stance4
    (SEL[:4] + FLOOR_TUNE[0] + PRACTICE_UP1[0], score5). The pick is scored on ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11),
    PRACTICE_UP1 (12), WIDE1-WIDE4 (6 each) and WIDE5 (6); the record also gets WIDE5. Before counts on the other sets = the
    cached 12-15 record counts. Adopted only if strict does not drop, the upright total over stand + floors + uphill +
    WIDE1-WIDE4 (60 runs) drops by at most STABLE_TOL_RUNS, WIDE5 upright drops by at most STABLE_TOL_RUNS, and there is a net
    gain. Practice only."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT5 if os.path.exists(OUT5) else FULL5))
    UP, udig = _uphill()
    allsets = dict(E.ROBUST + E.TUNE)
    f0n, f0 = E.FLOOR_TUNE[0]
    with Pool(procs) as pool:
        for n in sizes:
            s = out["sizes"][n]
            if "stance_1216" in s:
                continue
            t0 = time.time()
            p15 = s["stance_1215"]
            b = dict(p15["record"])
            b.setdefault("dw_mm", 0.0)
            cands = [_c5(b, **d) for d in (STANCE5_L if n == "L" else STANCE5)]
            jobs = [(n, 5000 + i, c, "sel", nm, allsets[nm], None) for i, c in enumerate(cands) for nm in SEL[:4]]
            jobs += [(n, 5000 + i, c, "sel_floor", "seed0", dict(seed=0), f0) for i, c in enumerate(cands)]
            jobs += [(n, 5000 + i, c, "sel_up", UP[0][0], UP[0][1], UP[0][2]) for i, c in enumerate(cands)]
            R = list(pool.imap_unordered(_job, jobs))
            keys = {i: score5([r for r in R if r["cid"] == 5000 + i]) for i in range(len(cands))}
            ranked = sorted(keys, key=lambda i: keys[i], reverse=True)
            bi = ranked[0]
            fj = [(n, 5100, cands[bi], g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
            fj += [(n, 5100, cands[bi], "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
            fj += [(n, 5100, cands[bi], "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
            for w in (1, 2, 3, 4, 5):
                fj += [(n, 5100, cands[bi], "wide%d" % w, nm, pv, None) for nm, pv in globals()["WIDE%d" % w]]
            fj += [(n, 5101, b, "wide5_before", nm, pv, None) for nm, pv in WIDE5]
            F = list(pool.imap_unordered(_job, fj))
            src = p15["after"] if p15["adopted"] else p15["before"]
            before = {k: src[k] for k in ("stand", "floors", "uphill", "wide1", "wide2", "wide3", "wide4")}
            before["wide5"] = _sm([r for r in F if r["group"] == "wide5_before"])
            aft = dict(stand=_sm([r for r in F if r["cid"] == 5100 and r["group"] in ("robust", "tune")]),
                       floors=_sm([r for r in F if r["group"].startswith("floor:")]),
                       uphill=_sm([r for r in F if r["group"].startswith("up1:")]))
            for w in (1, 2, 3, 4, 5):
                aft["wide%d" % w] = _sm([r for r in F if r["group"] == "wide%d" % w])
            K = ("stand", "floors", "uphill", "wide1", "wide2", "wide3", "wide4")
            sb = sum(before[k]["strict_rsu"] for k in K + ("wide5",))
            sa = sum(aft[k]["strict_rsu"] for k in K + ("wide5",))
            ub = sum(before[k]["upright"] for k in K)
            ua = sum(aft[k]["upright"] for k in K)
            gain = (ua - ub) + (aft["wide5"]["upright"] - before["wide5"]["upright"])
            keep = (sa >= sb and ua >= ub - STABLE_TOL_RUNS and aft["wide5"]["upright"] >= before["wide5"]["upright"] - STABLE_TOL_RUNS
                    and (gain > 0 or sa > sb))
            s["stance_1216"] = dict(selection=[dict(cand=cands[i], key=list(keys[i])) for i in ranked], pick=cands[bi],
                                    before_pick=b, before=before, after=aft, strict_before=sb, strict_after=sa,
                                    upright_before=ub, upright_after=ua, gain_runs=gain, adopted=bool(keep),
                                    record=cands[bi] if keep else b, wall_s=round(time.time() - t0, 1),
                                    rule="strict_rsu", wide5=WIDE5, runs=F, sel_runs=R)
            json.dump(out, open(OUT5, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", {k: cands[bi].get(k) for k in ("dw_mm", "trunk", "swing_knee", "lift", "k_roll_f")}, "adopted", keep,
                  "strict", sb, "->", sa, "upright60", ub, "->", ua,
                  {k: (before[k]["upright"], aft[k]["upright"], before[k].get("min_clear_upright_mm"),
                       aft[k]["min_clear_upright_mm"]) for k in aft}, "wall", round(time.time() - t0), flush=True)


def export_stance5(src=None):
    """2026-12-16: compact per-size summary (no per-run records) to results/ankle_retune_2026-12-16.json."""
    full = json.load(open(src or OUT5))
    out = dict(what="RSU ankle re-tune 2026-12-16: stance width dw_mm with trunk pitch, swing-knee lift and foot lift, WIDE5 practice set; practice sets only; MuJoCo ESTIMATES",
               doc="docs/sim/ANKLE_RETUNE_2026-12-16.md", sets_digest=full["sets_digest"], wide1=WIDE1, wide2=WIDE2, wide3=WIDE3,
               wide4=WIDE4, wide5=WIDE5, cands=STANCE5, cands_L=STANCE5_L, sizes={})
    for n, s in full["sizes"].items():
        t = s.get("stance_1216")
        if t:
            out["sizes"][n] = {k: v for k, v in t.items() if k not in ("runs", "sel_runs")}
            out["sizes"][n]["selection"] = t["selection"][:6]
    json.dump(out, open(COMPACT5, "w"), indent=1, sort_keys=True, default=float)
    print(COMPACT5, len(out["sizes"]), "sizes")


# ---- 2026-12-17 daily ankle auto-tune (step 5 of the daily routine) -----------------------------------------------------
# Continues the 2026-12-16 pass. Starting point: each size's 2026-12-16 record (HD-M trunk -0.05, k_roll_f 1.25, dw 0; L trunk
# +0.05, dw 30 mm, k_ank 2; others = 12-15 record). Lever (12-16 "Next pass": trunk-pitch fine steps around the new records,
# HD-M -0.03 / -0.07, L +0.03 / +0.07, trunk -0.05 at HD), with the stance-width step dw_mm (+5 mm per side; L 30 -> 35 mm,
# paired with L trunk +0.03) alongside. trunk offsets add to the record's trunk (so the HD-M and L lists are deltas from
# their -0.05 / +0.05 records). Swing-knee steps (won selection at no size on
# 12-16) are not retried. Practice sets only.
STANCE6 = [dict(trunk=0.03), dict(trunk=-0.03), dict(trunk=0.07), dict(trunk=-0.07), dict(dw_add=5.0),
           dict(trunk=-0.05)]                                                              # S, HD-S, M, HD-M, HD
STANCE6_HDM = [dict(trunk=0.02), dict(trunk=-0.02), dict(trunk=0.04), dict(trunk=-0.04), dict(dw_add=5.0),
              dict(trunk=0.02, dw_add=5.0)]                                               # HD-M: -0.03 / -0.07 / -0.01 / -0.09
STANCE6_L = [dict(trunk=-0.02), dict(trunk=0.02), dict(trunk=-0.04), dict(trunk=0.04), dict(dw_add=5.0),
             dict(trunk=-0.02, dw_add=5.0)]                                               # L: +0.03 / +0.07 / +0.01 / +0.09, dw 35
# Domain randomization one more step (the 12-16 pass was stable: strict 0 held at every size and the adopted gains at HD-M
# and L raised the practice counts). WIDE6, seeds 90-95: friction x0.30 -> x0.25, pelvis mass +11 % -> +12 %, knee rating
# x0.935 / x1.065 -> x0.925 / x1.075, plus two combined runs. Push, terrain roughness and latency are still not
# perturbations this runner supports.
WIDE6 = [("wide6_seed90_mu_x0.25", dict(seed=90, mu=0.25)), ("wide6_seed91_mass_+12pct", dict(seed=91, dm=0.12)),
         ("wide6_seed92_knee_x0.925", dict(seed=92, k=0.925)), ("wide6_seed93_knee_x1.075", dict(seed=93, k=1.075)),
         ("wide6_seed94_mass_+9.5pct_mu_x0.30", dict(seed=94, dm=0.095, mu=0.30)),
         ("wide6_seed95_mass_+12pct_mu_x0.25", dict(seed=95, dm=0.12, mu=0.25))]
FULL6 = os.environ.get("RSU_TUNE_FULL6", "/workspace/unit1_ankle_retune/rsu_ankle_tuning.1216.json")
OUT6 = os.environ.get("RSU_TUNE_OUT6", "/workspace/unit1_ankle_retune/rsu_ankle_tuning.1217.json")
COMPACT6 = os.path.join(HERE, "results", "ankle_retune_2026-12-17.json")
K6 = ("stand", "floors", "uphill", "wide1", "wide2", "wide3", "wide4", "wide5")


def stance6(sizes=("HD", "HD-M", "L", "M", "S", "HD-S"), procs=1):
    """2026-12-17: candidates around the 12-16 record (STANCE6_L at L, STANCE6 elsewhere; 6 each), selection as in stance5
    (SEL[:4] + FLOOR_TUNE[0] + PRACTICE_UP1[0], score5). The pick is scored on ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11),
    PRACTICE_UP1 (12), WIDE1-WIDE5 (6 each) and WIDE6 (6); the record also gets WIDE6. Before counts on the other sets = the
    cached 12-16 record counts. Adopted only if strict does not drop, the upright total over stand + floors + uphill +
    WIDE1-WIDE5 (72 runs) is higher than the record's (it improves the practice count), WIDE6 upright drops by at most
    STABLE_TOL_RUNS, and there is a net gain. Practice only."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT6 if os.path.exists(OUT6) else FULL6))
    UP, udig = _uphill()
    allsets = dict(E.ROBUST + E.TUNE)
    f0n, f0 = E.FLOOR_TUNE[0]
    with Pool(procs) as pool:
        for n in sizes:
            s = out["sizes"][n]
            if "stance_1217" in s:
                continue
            t0 = time.time()
            p16 = s["stance_1216"]
            b = dict(p16["record"])
            b.setdefault("dw_mm", 0.0)
            cands = [_c5(b, **d) for d in ({"L": STANCE6_L, "HD-M": STANCE6_HDM}.get(n, STANCE6))]
            jobs = [(n, 6000 + i, c, "sel", nm, allsets[nm], None) for i, c in enumerate(cands) for nm in SEL[:4]]
            jobs += [(n, 6000 + i, c, "sel_floor", "seed0", dict(seed=0), f0) for i, c in enumerate(cands)]
            jobs += [(n, 6000 + i, c, "sel_up", UP[0][0], UP[0][1], UP[0][2]) for i, c in enumerate(cands)]
            R = list(pool.imap_unordered(_job, jobs))
            keys = {i: score5([r for r in R if r["cid"] == 6000 + i]) for i in range(len(cands))}
            ranked = sorted(keys, key=lambda i: keys[i], reverse=True)
            bi = ranked[0]
            fj = [(n, 6100, cands[bi], g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
            fj += [(n, 6100, cands[bi], "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
            fj += [(n, 6100, cands[bi], "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
            for w in (1, 2, 3, 4, 5, 6):
                fj += [(n, 6100, cands[bi], "wide%d" % w, nm, pv, None) for nm, pv in globals()["WIDE%d" % w]]
            fj += [(n, 6101, b, "wide6_before", nm, pv, None) for nm, pv in WIDE6]
            F = list(pool.imap_unordered(_job, fj))
            src = p16["after"] if p16["adopted"] else p16["before"]
            before = {k: src[k] for k in K6}
            before["wide6"] = _sm([r for r in F if r["group"] == "wide6_before"])
            aft = dict(stand=_sm([r for r in F if r["cid"] == 6100 and r["group"] in ("robust", "tune")]),
                       floors=_sm([r for r in F if r["group"].startswith("floor:")]),
                       uphill=_sm([r for r in F if r["group"].startswith("up1:")]))
            for w in (1, 2, 3, 4, 5, 6):
                aft["wide%d" % w] = _sm([r for r in F if r["group"] == "wide%d" % w])
            sb = sum(before[k]["strict_rsu"] for k in K6 + ("wide6",))
            sa = sum(aft[k]["strict_rsu"] for k in K6 + ("wide6",))
            ub = sum(before[k]["upright"] for k in K6)
            ua = sum(aft[k]["upright"] for k in K6)
            gain = (ua - ub) + (aft["wide6"]["upright"] - before["wide6"]["upright"])
            keep = (sa >= sb and ua > ub and aft["wide6"]["upright"] >= before["wide6"]["upright"] - STABLE_TOL_RUNS
                    and (gain > 0 or sa > sb))
            s["stance_1217"] = dict(selection=[dict(cand=cands[i], key=list(keys[i])) for i in ranked], pick=cands[bi],
                                    before_pick=b, before=before, after=aft, strict_before=sb, strict_after=sa,
                                    upright_before=ub, upright_after=ua, gain_runs=gain, adopted=bool(keep),
                                    record=cands[bi] if keep else b, wall_s=round(time.time() - t0, 1),
                                    rule="strict_rsu", wide6=WIDE6, runs=F, sel_runs=R)
            json.dump(out, open(OUT6, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", {k: cands[bi].get(k) for k in ("dw_mm", "trunk", "swing_knee", "lift", "k_roll_f")}, "adopted", keep,
                  "strict", sb, "->", sa, "upright72", ub, "->", ua,
                  {k: (before[k]["upright"], aft[k]["upright"], before[k].get("min_clear_upright_mm"),
                       aft[k]["min_clear_upright_mm"]) for k in aft}, "wall", round(time.time() - t0), flush=True)


def export_stance6(src=None):
    """2026-12-17: compact per-size summary (no per-run records) to results/ankle_retune_2026-12-17.json."""
    full = json.load(open(src or OUT6))
    out = dict(what="RSU ankle re-tune 2026-12-17: stance width dw_mm with trunk-pitch fine steps, WIDE6 practice set; practice sets only; MuJoCo ESTIMATES",
               doc="docs/sim/ANKLE_RETUNE_2026-12-17.md", sets_digest=full["sets_digest"], wide1=WIDE1, wide2=WIDE2, wide3=WIDE3,
               wide4=WIDE4, wide5=WIDE5, wide6=WIDE6, cands=STANCE6, cands_HDM=STANCE6_HDM, cands_L=STANCE6_L, sizes={})
    for n, s in full["sizes"].items():
        t = s.get("stance_1217")
        if t:
            out["sizes"][n] = {k: v for k, v in t.items() if k not in ("runs", "sel_runs")}
            out["sizes"][n]["selection"] = t["selection"][:6]
    json.dump(out, open(COMPACT6, "w"), indent=1, sort_keys=True, default=float)
    print(COMPACT6, len(out["sizes"]), "sizes")


# ---- 2026-12-18 daily ankle auto-tune (step 5 of the daily routine) -----------------------------------------------------
# Continues the 2026-12-17 pass. Starting point: each size's 2026-12-17 record (= the 12-16 record; nothing was adopted on
# 12-17). Lever (12-17 "Next pass": score the runner-up selection candidates on the full practice sets, HD-M trunk -0.03 and
# L dw 35 mm; drop dw 5 at HD / S; trunk pitch looks near its best at HD-M -0.05 / L +0.05), with stance-width steps dw_mm
# where sensible. trunk offsets add to the record's trunk (HD-M and L lists are deltas from their -0.05 / +0.05 records).
# Practice sets only. Because a 6-run selection mis-picked the extreme trunk steps on 12-17, every candidate is scored on the
# full practice sets (no selection stage).
STANCE7_HDM = [dict(trunk=0.02), dict(dw_add=5.0), dict(trunk=0.02, dw_add=5.0), dict(trunk=0.01),
               dict(trunk=-0.01), dict(dw_add=2.5)]                                   # HD-M: -0.03, dw 5, dw 5 + -0.03, -0.04, -0.06, dw 2.5
STANCE7_L = [dict(dw_add=5.0), dict(trunk=-0.02, dw_add=5.0), dict(trunk=0.02), dict(dw_add=-5.0),
             dict(dw_add=10.0), dict(trunk=0.02, dw_add=-5.0)]                       # L: dw 35, dw 35 + 0.03, 0.07, dw 25, dw 40, dw 25 + 0.07
STANCE7_M = [dict(trunk=0.03), dict(trunk=-0.05), dict(dw_add=-5.0), dict(dw_add=2.5),
             dict(trunk=0.05), dict(trunk=0.03, dw_add=-5.0)]                        # M: dw 0, dw 7.5 steps
STANCE7_HDS = [dict(trunk=0.07), dict(trunk=0.03), dict(dw_add=5.0), dict(trunk=-0.07),
               dict(dw_add=10.0), dict(trunk=0.05)]                                  # HD-S (0 upright everywhere on 12-17)
STANCE7_HD = [dict(trunk=-0.07), dict(trunk=-0.03), dict(trunk=0.07), dict(trunk=0.03),
              dict(trunk=-0.05), dict(dw_add=10.0)]                                  # HD: dw 5 dropped (lost twice), dw 10 step
STANCE7_S = [dict(trunk=0.03), dict(trunk=-0.03), dict(trunk=-0.07), dict(trunk=0.07),
             dict(trunk=-0.05), dict(dw_add=10.0)]                                   # S: dw 5 dropped (lost twice), dw 10 step
# Domain randomization one more step (the 12-17 pass was stable: strict 0 held at every size, nothing adopted, no record
# changed). WIDE7, seeds 100-105: friction x0.25 -> x0.20, pelvis mass +12 % -> +13 %, knee rating x0.925 / x1.075 ->
# x0.915 / x1.085, plus two combined runs. Push, terrain roughness and latency are still not perturbations this runner supports.
WIDE7 = [("wide7_seed100_mu_x0.20", dict(seed=100, mu=0.20)), ("wide7_seed101_mass_+13pct", dict(seed=101, dm=0.13)),
         ("wide7_seed102_knee_x0.915", dict(seed=102, k=0.915)), ("wide7_seed103_knee_x1.085", dict(seed=103, k=1.085)),
         ("wide7_seed104_mass_+10.5pct_mu_x0.25", dict(seed=104, dm=0.105, mu=0.25)),
         ("wide7_seed105_mass_+13pct_mu_x0.20", dict(seed=105, dm=0.13, mu=0.20))]
FULL7 = os.environ.get("RSU_TUNE_FULL7", "/workspace/unit1_ankle_retune/rsu_ankle_tuning.1217.json")
OUT7 = os.environ.get("RSU_TUNE_OUT7", "/workspace/unit1_ankle_retune/rsu_ankle_tuning.1218.json")
COMPACT7 = os.path.join(HERE, "results", "ankle_retune_2026-12-18.json")
K7 = ("stand", "floors", "uphill", "wide1", "wide2", "wide3", "wide4", "wide5", "wide6")
STANCE7_SIZES = ("HD", "HD-M", "L", "M", "S", "HD-S")


def _full7(pool, n, cid, c, UP, E, wide7_only=False):
    fj = []
    if not wide7_only:
        fj += [(n, cid, c, g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
        fj += [(n, cid, c, "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
        fj += [(n, cid, c, "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
        for w in range(1, 7):
            fj += [(n, cid, c, "wide%d" % w, nm, pv, None) for nm, pv in globals()["WIDE%d" % w]]
    fj += [(n, cid, c, "wide7", nm, pv, None) for nm, pv in WIDE7]
    return list(pool.imap_unordered(_job, fj))


def _summ7(F, cid):
    F = [r for r in F if r["cid"] == cid]
    o = dict(stand=_sm([r for r in F if r["group"] in ("robust", "tune")]),
             floors=_sm([r for r in F if r["group"].startswith("floor:")]),
             uphill=_sm([r for r in F if r["group"].startswith("up1:")]))
    for w in range(1, 7):
        o["wide%d" % w] = _sm([r for r in F if r["group"] == "wide%d" % w])
    return o


def stance7(sizes=STANCE7_SIZES, procs=1):
    """2026-12-18: 6 candidates per size around the 12-17 record, each scored on the full practice sets: ROBUST + TUNE (19),
    FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1-WIDE6 (6 each) = 78 runs, plus the new WIDE7 (6). The record is
    re-measured on the same sets (main moved from 590dd9b to f9a39ba since 12-17) plus WIDE7. The best candidate = most
    upright runs of 78, ties by score5 over its 78 runs. Adopted only if strict does not drop, the upright total of 78 is
    higher than the record's, and WIDE7 upright drops by at most STABLE_TOL_RUNS. Practice only."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT7 if os.path.exists(OUT7) else FULL7))
    UP, udig = _uphill()
    lists = {"HD-M": STANCE7_HDM, "L": STANCE7_L, "M": STANCE7_M, "HD-S": STANCE7_HDS, "HD": STANCE7_HD, "S": STANCE7_S}
    with Pool(procs) as pool:
        for n in sizes:
            s = out["sizes"][n]
            if "stance_1218" in s:
                continue
            t0 = time.time()
            p17 = s["stance_1217"]
            b = dict(p17["record"])
            b.setdefault("dw_mm", 0.0)
            cands = [_c5(b, **d) for d in lists[n]]
            RB = _full7(pool, n, 7101, b, UP, E)
            before = _summ7(RB, 7101)
            before["wide7"] = _sm([r for r in RB if r["group"] == "wide7"])
            cached = p17["after"] if p17["adopted"] else p17["before"]
            CR = []
            res = []
            for i, c in enumerate(cands):
                F = _full7(pool, n, 7200 + i, c, UP, E)
                CR += F
                a = _summ7(F, 7200 + i)
                a["wide7"] = _sm([r for r in F if r["group"] == "wide7"])
                res.append(dict(cand=c, after=a, upright=sum(a[k]["upright"] for k in K7),
                                strict=sum(a[k]["strict_rsu"] for k in K7 + ("wide7",)),
                                key=list(score5([r for r in F if r["group"] != "wide7"]))))
            order = sorted(range(len(res)), key=lambda i: (res[i]["upright"], res[i]["key"]), reverse=True)
            bi = order[0]
            aft = res[bi]["after"]
            sb = sum(before[k]["strict_rsu"] for k in K7 + ("wide7",))
            sa = res[bi]["strict"]
            ub = sum(before[k]["upright"] for k in K7)
            ua = res[bi]["upright"]
            gain = (ua - ub) + (aft["wide7"]["upright"] - before["wide7"]["upright"])
            keep = (sa >= sb and ua > ub and aft["wide7"]["upright"] >= before["wide7"]["upright"] - STABLE_TOL_RUNS
                    and (gain > 0 or sa > sb))
            s["stance_1218"] = dict(candidates=res, order=order, pick=cands[bi], before_pick=b, before=before,
                                    cached_1217_before={k: cached[k] for k in K7 if k in cached},
                                    after=aft, strict_before=sb, strict_after=sa, upright_before=ub, upright_after=ua,
                                    gain_runs=gain, adopted=bool(keep), record=cands[bi] if keep else b,
                                    wall_s=round(time.time() - t0, 1), rule="strict_rsu", wide7=WIDE7,
                                    runs=RB + CR, basis="upright of 78 (stand 19, floors 11, uphill 12, WIDE1-6 36)")
            json.dump(out, open(OUT7, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", {k: cands[bi].get(k) for k in ("dw_mm", "trunk", "swing_knee", "lift", "k_roll_f")}, "adopted", keep,
                  "strict", sb, "->", sa, "upright78", ub, "->", ua,
                  "cands", [(res[i]["cand"].get("dw_mm"), res[i]["cand"].get("trunk"), res[i]["upright"], res[i]["after"]["wide7"]["upright"]) for i in order],
                  "wide7", before["wide7"]["upright"], "->", aft["wide7"]["upright"],
                  "cached78", sum(cached[k]["upright"] for k in K7 if k in cached), "wall", round(time.time() - t0), flush=True)


def export_stance7(src=None):
    """2026-12-18: compact per-size summary (no per-run records) to results/ankle_retune_2026-12-18.json."""
    full = json.load(open(src or OUT7))
    out = dict(what="RSU ankle re-tune 2026-12-18: stance width dw_mm with trunk-pitch steps, all candidates scored on the full practice sets, WIDE7 practice set; practice sets only; MuJoCo ESTIMATES",
               doc="docs/sim/ANKLE_RETUNE_2026-12-18.md", sets_digest=full["sets_digest"], wide1=WIDE1, wide2=WIDE2, wide3=WIDE3,
               wide4=WIDE4, wide5=WIDE5, wide6=WIDE6, wide7=WIDE7, cands_HDM=STANCE7_HDM, cands_L=STANCE7_L, cands_M=STANCE7_M,
               cands_HDS=STANCE7_HDS, cands_HD=STANCE7_HD, cands_S=STANCE7_S, sizes={})
    for n, s in full["sizes"].items():
        t = s.get("stance_1218")
        if t:
            out["sizes"][n] = {k: v for k, v in t.items() if k not in ("runs",)}
    json.dump(out, open(COMPACT7, "w"), indent=1, sort_keys=True, default=float)
    print(COMPACT7, len(out["sizes"]), "sizes")


# ---- 2026-12-19 daily ankle auto-tune (step 5 of the daily routine) -----------------------------------------------------
# Continues the 2026-12-18 pass (sims finished 09:14 PT on 12-18, but that pass was never committed or reported; recovered
# on 12-19). Starting point: each size's 2026-12-18 record (stance_1218.record: HD-M dw 2.5 trunk -0.05; L dw 25 mm trunk
# +0.05; S trunk +0.07; HD, M, HD-S = 12-17 record). Lever: stance-width / hip-roll offset dw_mm fine steps around the new
# records, paired with trunk-pitch steps and the ankle-roll DCM feedback multiplier k_roll_f. trunk offsets add to the
# record's trunk. Every candidate is scored on the full practice sets (no selection stage), as on 12-18. Practice sets only.
STANCE8_HDM = [dict(dw_add=-1.25), dict(dw_add=1.25), dict(trunk=0.01, dw_add=-2.5), dict(dw_add=-1.25, trunk=0.01),
               dict(dw_add=1.25, trunk=-0.01), dict(k_roll_f=1.5)]                # HD-M: dw 1.25, 3.75, dw 0 + -0.04 (12-18 runner-up, 58), dw 1.25 + -0.04, dw 3.75 + -0.06, k_roll 1.5
STANCE8_L = [dict(dw_add=-2.5), dict(dw_add=2.5), dict(dw_add=-5.0), dict(dw_add=-2.5, trunk=0.01),
             dict(dw_add=5.0, trunk=0.02), dict(k_roll_f=1.25)]                  # L: dw 22.5, 27.5, 20, dw 22.5 + 0.06, dw 30 + 0.07, k_roll 1.25
STANCE8_S = [dict(trunk=0.02), dict(trunk=-0.02), dict(trunk=0.04), dict(trunk=-0.04),
             dict(dw_add=2.5), dict(trunk=0.02, dw_add=2.5)]                     # S: trunk 0.09, 0.05, 0.11, 0.03, dw 2.5, dw 2.5 + 0.09
STANCE8_HD = [dict(trunk=-0.03), dict(trunk=-0.02), dict(trunk=-0.04), dict(trunk=-0.03, dw_add=2.5),
              dict(dw_add=2.5), dict(k_roll_f=1.25)]                             # HD: trunk -0.03 (tied 54 on 12-18), -0.02, -0.04, pairings, k_roll 1.25
STANCE8_M = [dict(dw_add=1.25), dict(dw_add=-1.25), dict(dw_add=3.75), dict(dw_add=-3.75),
             dict(k_roll_f=1.25), dict(k_roll_f=1.75)]               # M: dw 6.25, 3.75, 8.75, 1.25, k_roll 1.25, 1.75
STANCE8_HDS = [dict(trunk=0.07, dw_add=5.0), dict(trunk=-0.03, dw_add=5.0), dict(dw_add=2.5), dict(sk_f=0.6),
               dict(lift_f=0.6), dict(k_roll_f=1.25)]                            # HD-S (0 upright everywhere so far)
# Domain randomization one more step (the 12-18 pass was stable: strict 0 held at every size, adopted gains at HD-M, L and S
# raised the practice counts, no record regressed). WIDE8, seeds 110-115: friction x0.20 -> x0.15, pelvis mass +13 % -> +14 %,
# knee rating x0.915 / x1.085 -> x0.905 / x1.095, plus two combined runs. Push, terrain roughness and latency are still not
# perturbations this runner supports.
WIDE8 = [("wide8_seed110_mu_x0.15", dict(seed=110, mu=0.15)), ("wide8_seed111_mass_+14pct", dict(seed=111, dm=0.14)),
         ("wide8_seed112_knee_x0.905", dict(seed=112, k=0.905)), ("wide8_seed113_knee_x1.095", dict(seed=113, k=1.095)),
         ("wide8_seed114_mass_+11.5pct_mu_x0.20", dict(seed=114, dm=0.115, mu=0.20)),
         ("wide8_seed115_mass_+14pct_mu_x0.15", dict(seed=115, dm=0.14, mu=0.15))]
FULL8 = os.environ.get("RSU_TUNE_FULL8", "/workspace/unit1_ankle_1219/rsu_ankle_tuning.1218.json")
OUT8 = os.environ.get("RSU_TUNE_OUT8", "/workspace/unit1_ankle_1219/rsu_ankle_tuning.1219.json")
COMPACT8 = os.path.join(HERE, "results", "ankle_retune_2026-12-19.json")
K8 = K7 + ("wide7",)
STANCE8_SIZES = ("HD", "HD-M", "L", "M", "S", "HD-S")


def _c8(b, trunk=0.0, sk_f=1.0, lift_f=1.0, dw_add=0.0, k_roll_f=None):
    c = _c5(b, trunk=trunk, sk_f=sk_f, lift_f=lift_f, dw_add=dw_add)
    if k_roll_f is not None:
        c["k_roll_f"] = float(k_roll_f)   # absolute multiplier, as on 12-14/12-15
    return c


def _full8(pool, n, cid, c, UP, E):
    fj = [(n, cid, c, g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
    fj += [(n, cid, c, "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
    fj += [(n, cid, c, "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
    for w in range(1, 8):
        fj += [(n, cid, c, "wide%d" % w, nm, pv, None) for nm, pv in globals()["WIDE%d" % w]]
    fj += [(n, cid, c, "wide8", nm, pv, None) for nm, pv in WIDE8]
    return list(pool.imap_unordered(_job, fj))


def _summ8(F, cid):
    F = [r for r in F if r["cid"] == cid]
    o = _summ7(F, cid)
    o["wide7"] = _sm([r for r in F if r["group"] == "wide7"])
    o["wide8"] = _sm([r for r in F if r["group"] == "wide8"])
    return o


def stance8(sizes=STANCE8_SIZES, procs=1):
    """2026-12-19: 6 candidates per size around the 12-18 record, each scored on the full practice sets: ROBUST + TUNE (19),
    FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1-WIDE7 (6 each) = 84 runs, plus the new WIDE8 (6). The record is
    re-measured on the same sets plus WIDE8. The best candidate = most upright runs of 84, ties by score5 over its 84 runs.
    Adopted only if strict does not drop, the upright total of 84 is higher than the record's, and WIDE8 upright drops by at
    most STABLE_TOL_RUNS. Practice only."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT8 if os.path.exists(OUT8) else FULL8))
    UP, udig = _uphill()
    lists = {"HD-M": STANCE8_HDM, "L": STANCE8_L, "M": STANCE8_M, "HD-S": STANCE8_HDS, "HD": STANCE8_HD, "S": STANCE8_S}
    with Pool(procs) as pool:
        for n in sizes:
            s = out["sizes"][n]
            if "stance_1219" in s:
                continue
            t0 = time.time()
            p18 = s["stance_1218"]
            b = dict(p18["record"])
            b.setdefault("dw_mm", 0.0)
            cands = [_c8(b, **d) for d in lists[n]]
            RB = _full8(pool, n, 8101, b, UP, E)
            before = _summ8(RB, 8101)
            cached = p18["after"] if p18["adopted"] else p18["before"]
            CR = []
            res = []
            for i, c in enumerate(cands):
                F = _full8(pool, n, 8200 + i, c, UP, E)
                CR += F
                a = _summ8(F, 8200 + i)
                res.append(dict(cand=c, after=a, upright=sum(a[k]["upright"] for k in K8),
                                strict=sum(a[k]["strict_rsu"] for k in K8 + ("wide8",)),
                                key=list(score5([r for r in F if r["group"] != "wide8"]))))
            order = sorted(range(len(res)), key=lambda i: (res[i]["upright"], res[i]["key"]), reverse=True)
            bi = order[0]
            aft = res[bi]["after"]
            sb = sum(before[k]["strict_rsu"] for k in K8 + ("wide8",))
            sa = res[bi]["strict"]
            ub = sum(before[k]["upright"] for k in K8)
            ua = res[bi]["upright"]
            gain = (ua - ub) + (aft["wide8"]["upright"] - before["wide8"]["upright"])
            keep = (sa >= sb and ua > ub and aft["wide8"]["upright"] >= before["wide8"]["upright"] - STABLE_TOL_RUNS
                    and (gain > 0 or sa > sb))
            s["stance_1219"] = dict(candidates=res, order=order, pick=cands[bi], before_pick=b, before=before,
                                    cached_1218_before={k: cached[k] for k in K8 if k in cached},
                                    after=aft, strict_before=sb, strict_after=sa, upright_before=ub, upright_after=ua,
                                    gain_runs=gain, adopted=bool(keep), record=cands[bi] if keep else b,
                                    wall_s=round(time.time() - t0, 1), rule="strict_rsu", wide8=WIDE8,
                                    runs=RB + CR, basis="upright of 84 (stand 19, floors 11, uphill 12, WIDE1-7 42)")
            json.dump(out, open(OUT8, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", {k: cands[bi].get(k) for k in ("dw_mm", "trunk", "swing_knee", "lift", "k_roll_f")}, "adopted", keep,
                  "strict", sb, "->", sa, "upright84", ub, "->", ua,
                  "cands", [(res[i]["cand"].get("dw_mm"), res[i]["cand"].get("trunk"), res[i]["cand"].get("k_roll_f"), res[i]["upright"], res[i]["after"]["wide8"]["upright"]) for i in order],
                  "wide8", before["wide8"]["upright"], "->", aft["wide8"]["upright"],
                  "cached84", sum(cached[k]["upright"] for k in K8 if k in cached), "wall", round(time.time() - t0), flush=True)


def export_stance8(src=None):
    """2026-12-19: compact per-size summary (no per-run records) to results/ankle_retune_2026-12-19.json."""
    full = json.load(open(src or OUT8))
    out = dict(what="RSU ankle re-tune 2026-12-19: stance-width / hip-roll offset dw_mm with trunk-pitch and ankle-roll gain steps, all candidates scored on the full practice sets, WIDE8 practice set; practice sets only; MuJoCo ESTIMATES",
               doc="docs/sim/ANKLE_RETUNE_2026-12-19.md", sets_digest=full["sets_digest"], wide1=WIDE1, wide2=WIDE2, wide3=WIDE3,
               wide4=WIDE4, wide5=WIDE5, wide6=WIDE6, wide7=WIDE7, wide8=WIDE8, cands_HDM=STANCE8_HDM, cands_L=STANCE8_L,
               cands_M=STANCE8_M, cands_HDS=STANCE8_HDS, cands_HD=STANCE8_HD, cands_S=STANCE8_S, sizes={})
    for n, s in full["sizes"].items():
        t = s.get("stance_1219")
        if t:
            out["sizes"][n] = {k: v for k, v in t.items() if k not in ("runs",)}
    json.dump(out, open(COMPACT8, "w"), indent=1, sort_keys=True, default=float)
    print(COMPACT8, len(out["sizes"]), "sizes")




# ---- 2026-12-20 daily ankle auto-tune (step 5 of the daily routine) -----------------------------------------------------
# Continues the 2026-12-19 pass (sims finished 13:48 PT on 12-19, but that pass was never committed or reported; recovered
# on 12-20, together with the 12-18 pass recovered on 12-19). Starting point: each size's 2026-12-19 record
# (stance_1219.record: HD dw 0 k_roll_f 1.25; HD-M dw 2.5 trunk -0.05 k_roll_f 1.25; L dw 25 mm trunk +0.05; M dw 5 mm
# k_roll_f 1.5; S dw 0 trunk +0.07; HD-S dw 0). Lever: stance-width / hip-roll offset dw_mm around the records, with
# trunk-pitch and ankle-roll gain (k_roll_f) steps alongside. trunk offsets add to the record's trunk; k_roll_f is the
# absolute multiplier. Every candidate is scored on the full practice sets (no selection stage), as on 12-18 / 12-19.
STANCE9_HD = [dict(k_roll_f=1.125), dict(k_roll_f=1.375), dict(k_roll_f=1.5), dict(trunk=-0.02),
              dict(trunk=-0.02, k_roll_f=1.125), dict(dw_add=2.5)]                 # HD: k_roll 1.25 adopted 12-19; runner-up trunk -0.02 (58)
STANCE9_HDM = [dict(k_roll_f=1.375), dict(k_roll_f=1.5, trunk=0.01), dict(k_roll_f=1.5, dw_add=-1.25),
               dict(k_roll_f=1.5, dw_add=1.25), dict(dw_add=-2.5, trunk=0.01), dict(k_roll_f=1.125)]
               # HD-M: k_roll 1.5 got WIDE8 4 but 60 of 84 on 12-19; dw 0 + -0.04 tied 60
STANCE9_L = [dict(dw_add=1.25), dict(dw_add=3.75), dict(dw_add=2.5, trunk=0.01), dict(dw_add=2.5, k_roll_f=1.25),
             dict(dw_add=-1.25), dict(k_roll_f=1.5)]                              # L: dw 27.5 tied 39 on 12-19
STANCE9_M = [dict(dw_add=0.625), dict(dw_add=-0.625), dict(dw_add=1.25, k_roll_f=1.625), dict(dw_add=1.25, k_roll_f=1.375),
             dict(k_roll_f=1.625), dict(dw_add=1.875)]                            # M: dw 6.25 and 3.75 tied 7 on 12-19
STANCE9_S = [dict(trunk=-0.01), dict(trunk=-0.03), dict(trunk=-0.02, k_roll_f=1.25), dict(k_roll_f=1.25),
             dict(trunk=-0.02, dw_add=1.25), dict(trunk=-0.04, k_roll_f=1.25)]    # S: trunk 0.05 got 18 of 84 but WIDE8 1 -> 0
STANCE9_HDS = [dict(dw_add=1.25), dict(dw_add=7.5), dict(trunk=0.02), dict(trunk=-0.05),
               dict(k_roll_f=1.5), dict(sk_f=1.25)]                              # HD-S (0 upright everywhere so far)
# Domain randomization one more step (the 12-19 pass was stable: strict 0 held at every size, HD adopted k_roll_f 1.25 with
# upright of 84 57 -> 59, no record regressed). WIDE9, seeds 120-125: friction x0.15 -> x0.10, pelvis mass +14 % -> +15 %,
# knee rating x0.905 / x1.095 -> x0.895 / x1.105, plus two combined runs. Push, terrain roughness and latency are still not
# perturbations this runner supports.
WIDE9 = [("wide9_seed120_mu_x0.10", dict(seed=120, mu=0.10)), ("wide9_seed121_mass_+15pct", dict(seed=121, dm=0.15)),
         ("wide9_seed122_knee_x0.895", dict(seed=122, k=0.895)), ("wide9_seed123_knee_x1.105", dict(seed=123, k=1.105)),
         ("wide9_seed124_mass_+12.5pct_mu_x0.15", dict(seed=124, dm=0.125, mu=0.15)),
         ("wide9_seed125_mass_+15pct_mu_x0.10", dict(seed=125, dm=0.15, mu=0.10))]
FULL9 = os.environ.get("RSU_TUNE_FULL9", "/workspace/unit1_ankle_1220/rsu_ankle_tuning.1219.json")
OUT9 = os.environ.get("RSU_TUNE_OUT9", "/workspace/unit1_ankle_1220/rsu_ankle_tuning.1220.json")
COMPACT9 = os.path.join(HERE, "results", "ankle_retune_2026-12-20.json")
K9 = K8 + ("wide8",)
STANCE9_SIZES = ("HD", "HD-M", "L", "M", "S", "HD-S")


def _full9(pool, n, cid, c, UP, E):
    fj = [(n, cid, c, g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
    fj += [(n, cid, c, "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
    fj += [(n, cid, c, "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
    for w in range(1, 9):
        fj += [(n, cid, c, "wide%d" % w, nm, pv, None) for nm, pv in globals()["WIDE%d" % w]]
    fj += [(n, cid, c, "wide9", nm, pv, None) for nm, pv in WIDE9]
    return list(pool.imap_unordered(_job, fj))


def _summ9(F, cid):
    F = [r for r in F if r["cid"] == cid]
    o = _summ8(F, cid)
    o["wide8"] = _sm([r for r in F if r["group"] == "wide8"])
    o["wide9"] = _sm([r for r in F if r["group"] == "wide9"])
    return o


def stance9(sizes=STANCE9_SIZES, procs=1):
    """2026-12-20: 6 candidates per size around the 12-19 record, each scored on the full practice sets: ROBUST + TUNE (19),
    FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1-WIDE8 (6 each) = 90 runs, plus the new WIDE9 (6). The record is
    re-measured on the same sets plus WIDE9. The best candidate = most upright runs of 90, ties by score5 over its 90 runs.
    Adopted only if strict does not drop, the upright total of 90 is higher than the record's, and WIDE9 upright drops by at
    most STABLE_TOL_RUNS, with a net gain. Practice only."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT9 if os.path.exists(OUT9) else FULL9))
    UP, udig = _uphill()
    lists = {"HD-M": STANCE9_HDM, "L": STANCE9_L, "M": STANCE9_M, "HD-S": STANCE9_HDS, "HD": STANCE9_HD, "S": STANCE9_S}
    with Pool(procs) as pool:
        for n in sizes:
            s = out["sizes"][n]
            if "stance_1220" in s:
                continue
            t0 = time.time()
            p19 = s["stance_1219"]
            b = dict(p19["record"])
            b.setdefault("dw_mm", 0.0)
            cands = [_c8(b, **d) for d in lists[n]]
            RB = _full9(pool, n, 9101, b, UP, E)
            before = _summ9(RB, 9101)
            cached = p19["after"] if p19["adopted"] else p19["before"]
            CR = []
            res = []
            for i, c in enumerate(cands):
                F = _full9(pool, n, 9200 + i, c, UP, E)
                CR += F
                a = _summ9(F, 9200 + i)
                res.append(dict(cand=c, after=a, upright=sum(a[k]["upright"] for k in K9),
                                strict=sum(a[k]["strict_rsu"] for k in K9 + ("wide9",)),
                                key=list(score5([r for r in F if r["group"] != "wide9"]))))
            order = sorted(range(len(res)), key=lambda i: (res[i]["upright"], res[i]["key"]), reverse=True)
            bi = order[0]
            aft = res[bi]["after"]
            sb = sum(before[k]["strict_rsu"] for k in K9 + ("wide9",))
            sa = res[bi]["strict"]
            ub = sum(before[k]["upright"] for k in K9)
            ua = res[bi]["upright"]
            gain = (ua - ub) + (aft["wide9"]["upright"] - before["wide9"]["upright"])
            keep = (sa >= sb and ua > ub and aft["wide9"]["upright"] >= before["wide9"]["upright"] - STABLE_TOL_RUNS
                    and (gain > 0 or sa > sb))
            s["stance_1220"] = dict(candidates=res, order=order, pick=cands[bi], before_pick=b, before=before,
                                    cached_1219_before={k: cached[k] for k in K9 if k in cached},
                                    after=aft, strict_before=sb, strict_after=sa, upright_before=ub, upright_after=ua,
                                    gain_runs=gain, adopted=bool(keep), record=cands[bi] if keep else b,
                                    wall_s=round(time.time() - t0, 1), rule="strict_rsu", wide9=WIDE9,
                                    runs=RB + CR, basis="upright of 90 (stand 19, floors 11, uphill 12, WIDE1-8 48)")
            json.dump(out, open(OUT9, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", {k: cands[bi].get(k) for k in ("dw_mm", "trunk", "swing_knee", "lift", "k_roll_f")}, "adopted", keep,
                  "strict", sb, "->", sa, "upright90", ub, "->", ua,
                  "cands", [(res[i]["cand"].get("dw_mm"), res[i]["cand"].get("trunk"), res[i]["cand"].get("k_roll_f"), res[i]["upright"], res[i]["after"]["wide9"]["upright"]) for i in order],
                  "wide9", before["wide9"]["upright"], "->", aft["wide9"]["upright"],
                  "cached90", sum(cached[k]["upright"] for k in K9 if k in cached), "wall", round(time.time() - t0), flush=True)


def export_stance9(src=None):
    """2026-12-20: compact per-size summary (no per-run records) to results/ankle_retune_2026-12-20.json."""
    full = json.load(open(src or OUT9))
    out = dict(what="RSU ankle re-tune 2026-12-20: stance-width / hip-roll offset dw_mm with trunk-pitch and ankle-roll gain steps, all candidates scored on the full practice sets, WIDE9 practice set; practice sets only; MuJoCo ESTIMATES",
               doc="docs/sim/ANKLE_RETUNE_2026-12-20.md", sets_digest=full["sets_digest"], wide1=WIDE1, wide2=WIDE2, wide3=WIDE3,
               wide4=WIDE4, wide5=WIDE5, wide6=WIDE6, wide7=WIDE7, wide8=WIDE8, wide9=WIDE9, cands_HDM=STANCE9_HDM, cands_L=STANCE9_L,
               cands_M=STANCE9_M, cands_HDS=STANCE9_HDS, cands_HD=STANCE9_HD, cands_S=STANCE9_S, sizes={})
    for n, s in full["sizes"].items():
        t = s.get("stance_1220")
        if t:
            out["sizes"][n] = {k: v for k, v in t.items() if k not in ("runs",)}
    json.dump(out, open(COMPACT9, "w"), indent=1, sort_keys=True, default=float)
    print(COMPACT9, len(out["sizes"]), "sizes")


# ---- 2026-12-21 daily ankle auto-tune (step 5 of the daily routine) -----------------------------------------------------
# Continues the 2026-12-20 pass (sims finished 13:03 PT on 12-20, but that pass was never committed or reported; recovered
# on 12-21, together with the 12-18 and 12-19 passes recovered earlier but never pushed). Starting point: each size's
# 2026-12-20 record (stance_1220.record: HD dw 0 k_roll_f 1.25; HD-M dw 2.5 trunk -0.05 k_roll_f 1.25; L dw 27.5 mm trunk
# +0.06; M dw 6.25 mm k_roll_f 1.625; S dw 0 trunk +0.07; HD-S dw 0). Lever: stance-width / hip-roll offset dw_mm around
# the records, with trunk-pitch and ankle-roll gain (k_roll_f) steps alongside. trunk offsets add to the record's trunk;
# k_roll_f is the absolute multiplier. Every candidate is scored on the full practice sets (no selection stage), as on
# 12-18 to 12-20. The 12-20 pass left no next-pass note; the lists follow its results.
STANCE10_HD = [dict(k_roll_f=1.5), dict(k_roll_f=1.625), dict(trunk=-0.02, k_roll_f=1.5), dict(trunk=-0.01),
               dict(k_roll_f=1.5, dw_add=1.25), dict(dw_add=1.25)]                # HD: k_roll 1.5 tied 61 of 90 on 12-20 (WIDE9 2 vs 3)
STANCE10_HDM = [dict(k_roll_f=1.375), dict(k_roll_f=1.375, dw_add=1.25), dict(k_roll_f=1.375, dw_add=-1.25),
                dict(k_roll_f=1.3125), dict(k_roll_f=1.4375), dict(k_roll_f=1.5, dw_add=1.25)]
                # HD-M: k_roll 1.375 got 64 of 90 on 12-20 but WIDE9 2 -> 1 (net 0); dw 3.75 + k_roll 1.5 got 62, WIDE9 3
STANCE10_L = [dict(dw_add=1.25), dict(dw_add=1.25, trunk=-0.01), dict(dw_add=-1.25), dict(trunk=0.01),
              dict(trunk=-0.01), dict(dw_add=2.5)]                                # L: dw 27.5 + trunk 0.06 adopted 12-20; runner-up dw 28.75 (42)
STANCE10_M = [dict(dw_add=-0.625, k_roll_f=1.5), dict(dw_add=0.625), dict(dw_add=-0.625), dict(k_roll_f=1.75),
              dict(k_roll_f=1.5), dict(dw_add=0.625, k_roll_f=1.75)]              # M: dw 6.25 + k_roll 1.625 adopted 12-20; runner-up dw 5.625 k_roll 1.5 (8)
STANCE10_S = [dict(trunk=-0.02), dict(trunk=-0.03), dict(trunk=-0.02, k_roll_f=1.25), dict(trunk=0.01),
              dict(dw_add=1.25, trunk=-0.02), dict(k_roll_f=1.25)]                # S: trunk 0.05 and 0.04 tied the record on 12-19 / 12-20 but lost WIDE8 / WIDE9
STANCE10_HDS = [dict(dw_add=2.5), dict(dw_add=3.75), dict(trunk=0.05), dict(trunk=-0.02),
                dict(k_roll_f=1.25), dict(lift_f=0.6)]                            # HD-S (0 upright everywhere so far)
# Domain randomization one more step (the 12-20 pass was stable: strict 0 held at every size, L adopted dw 27.5 mm +
# trunk +0.06 (upright of 90 41 -> 43) and M dw 6.25 mm + k_roll_f 1.625 (7 -> 8), no record regressed). WIDE10, seeds
# 130-135: friction x0.10 -> x0.05, pelvis mass +15 % -> +16 %, knee rating x0.895 / x1.105 -> x0.885 / x1.115, plus two
# combined runs. Push, terrain roughness and latency are still not perturbations this runner supports.
WIDE10 = [("wide10_seed130_mu_x0.05", dict(seed=130, mu=0.05)), ("wide10_seed131_mass_+16pct", dict(seed=131, dm=0.16)),
          ("wide10_seed132_knee_x0.885", dict(seed=132, k=0.885)), ("wide10_seed133_knee_x1.115", dict(seed=133, k=1.115)),
          ("wide10_seed134_mass_+13.5pct_mu_x0.10", dict(seed=134, dm=0.135, mu=0.10)),
          ("wide10_seed135_mass_+16pct_mu_x0.05", dict(seed=135, dm=0.16, mu=0.05))]
FULL10 = os.environ.get("RSU_TUNE_FULL10", "/workspace/unit1_ankle_1221/rsu_ankle_tuning.1220.json")
OUT10 = os.environ.get("RSU_TUNE_OUT10", "/workspace/unit1_ankle_1221/rsu_ankle_tuning.1221.json")
COMPACT10 = os.path.join(HERE, "results", "ankle_retune_2026-12-21.json")
K10 = K9 + ("wide9",)
STANCE10_SIZES = ("HD", "HD-M", "L", "M", "S", "HD-S")


def _full10(pool, n, cid, c, UP, E):
    fj = [(n, cid, c, g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
    fj += [(n, cid, c, "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
    fj += [(n, cid, c, "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
    for w in range(1, 10):
        fj += [(n, cid, c, "wide%d" % w, nm, pv, None) for nm, pv in globals()["WIDE%d" % w]]
    fj += [(n, cid, c, "wide10", nm, pv, None) for nm, pv in WIDE10]
    return list(pool.imap_unordered(_job, fj))


def _summ10(F, cid):
    F = [r for r in F if r["cid"] == cid]
    o = _summ9(F, cid)
    o["wide9"] = _sm([r for r in F if r["group"] == "wide9"])
    o["wide10"] = _sm([r for r in F if r["group"] == "wide10"])
    return o


def stance10(sizes=STANCE10_SIZES, procs=1):
    """2026-12-21: 6 candidates per size around the 12-20 record, each scored on the full practice sets: ROBUST + TUNE (19),
    FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1-WIDE9 (6 each) = 96 runs, plus the new WIDE10 (6). The record is
    re-measured on the same sets plus WIDE10. The best candidate = most upright runs of 96, ties by score5 over its 96 runs.
    Adopted only if strict does not drop, the upright total of 96 is higher than the record's, and WIDE10 upright drops by at
    most STABLE_TOL_RUNS, with a net gain. Practice only."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT10 if os.path.exists(OUT10) else FULL10))
    UP, udig = _uphill()
    lists = {"HD-M": STANCE10_HDM, "L": STANCE10_L, "M": STANCE10_M, "HD-S": STANCE10_HDS, "HD": STANCE10_HD, "S": STANCE10_S}
    with Pool(procs) as pool:
        for n in sizes:
            s = out["sizes"][n]
            if "stance_1221" in s:
                continue
            t0 = time.time()
            p20 = s["stance_1220"]
            b = dict(p20["record"])
            b.setdefault("dw_mm", 0.0)
            cands = [_c8(b, **d) for d in lists[n]]
            RB = _full10(pool, n, 10101, b, UP, E)
            before = _summ10(RB, 10101)
            cached = p20["after"] if p20["adopted"] else p20["before"]
            CR = []
            res = []
            for i, c in enumerate(cands):
                F = _full10(pool, n, 10200 + i, c, UP, E)
                CR += F
                a = _summ10(F, 10200 + i)
                res.append(dict(cand=c, after=a, upright=sum(a[k]["upright"] for k in K10),
                                strict=sum(a[k]["strict_rsu"] for k in K10 + ("wide10",)),
                                key=list(score5([r for r in F if r["group"] != "wide10"]))))
            order = sorted(range(len(res)), key=lambda i: (res[i]["upright"], res[i]["key"]), reverse=True)
            bi = order[0]
            aft = res[bi]["after"]
            sb = sum(before[k]["strict_rsu"] for k in K10 + ("wide10",))
            sa = res[bi]["strict"]
            ub = sum(before[k]["upright"] for k in K10)
            ua = res[bi]["upright"]
            gain = (ua - ub) + (aft["wide10"]["upright"] - before["wide10"]["upright"])
            keep = (sa >= sb and ua > ub and aft["wide10"]["upright"] >= before["wide10"]["upright"] - STABLE_TOL_RUNS
                    and (gain > 0 or sa > sb))
            s["stance_1221"] = dict(candidates=res, order=order, pick=cands[bi], before_pick=b, before=before,
                                     cached_1220_before={k: cached[k] for k in K10 if k in cached},
                                     after=aft, strict_before=sb, strict_after=sa, upright_before=ub, upright_after=ua,
                                     gain_runs=gain, adopted=bool(keep), record=cands[bi] if keep else b,
                                     wall_s=round(time.time() - t0, 1), rule="strict_rsu", wide10=WIDE10,
                                     runs=RB + CR, basis="upright of 96 (stand 19, floors 11, uphill 12, WIDE1-9 54)")
            json.dump(out, open(OUT10, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", {k: cands[bi].get(k) for k in ("dw_mm", "trunk", "swing_knee", "lift", "k_roll_f")}, "adopted", keep,
                  "strict", sb, "->", sa, "upright96", ub, "->", ua,
                  "cands", [(res[i]["cand"].get("dw_mm"), res[i]["cand"].get("trunk"), res[i]["cand"].get("k_roll_f"), res[i]["upright"], res[i]["after"]["wide10"]["upright"]) for i in order],
                  "wide10", before["wide10"]["upright"], "->", aft["wide10"]["upright"],
                  "cached96", sum(cached[k]["upright"] for k in K10 if k in cached), "wall", round(time.time() - t0), flush=True)


def export_stance10(src=None):
    """2026-12-21: compact per-size summary (no per-run records) to results/ankle_retune_2026-12-21.json."""
    full = json.load(open(src or OUT10))
    out = dict(what="RSU ankle re-tune 2026-12-21: stance-width / hip-roll offset dw_mm with trunk-pitch and ankle-roll gain steps, all candidates scored on the full practice sets, WIDE10 practice set; practice sets only; MuJoCo ESTIMATES",
               doc="docs/sim/ANKLE_RETUNE_2026-12-21.md", sets_digest=full["sets_digest"], wide1=WIDE1, wide2=WIDE2, wide3=WIDE3,
               wide4=WIDE4, wide5=WIDE5, wide6=WIDE6, wide7=WIDE7, wide8=WIDE8, wide9=WIDE9, wide10=WIDE10, cands_HDM=STANCE10_HDM, cands_L=STANCE10_L,
               cands_M=STANCE10_M, cands_HDS=STANCE10_HDS, cands_HD=STANCE10_HD, cands_S=STANCE10_S, sizes={})
    for n, s in full["sizes"].items():
        t = s.get("stance_1221")
        if t:
            out["sizes"][n] = {k: v for k, v in t.items() if k not in ("runs",)}
    json.dump(out, open(COMPACT10, "w"), indent=1, sort_keys=True, default=float)
    print(COMPACT10, len(out["sizes"]), "sizes")


def export_stance9_recovered(src=None):
    """2026-12-21: compact 12-20 summary (recovered pass) from the 12-20 full run file."""
    export_stance9(src or os.environ.get("RSU_TUNE_OUT9", "/workspace/unit1_ankle_1220/rsu_ankle_tuning.1220.json"))


def export_stance8_recovered(src=None):
    """2026-12-20: compact 12-19 summary (recovered pass) from the 12-19 full run file."""
    export_stance8(src or FULL9)

# ---- 2026-12-22 daily ankle auto-tune (step 5 of the daily routine) -----------------------------------------------------
# Continues the 2026-12-21 pass (sims finished 10:35 PT on 12-21, exit code 0, but that pass was never written up, committed
# or pushed; its lock /workspace/ankle_retune.lock was left behind, taken "Mon Dec 21 07:56:26 PST 2026"). Starting point:
# each size's 2026-12-21 record (stance_1221.record: HD dw 0 trunk -0.02 k_roll_f 1.5; HD-M dw 2.5 trunk -0.05 k_roll_f 1.25;
# L dw 27.5 mm trunk +0.06; M dw 6.875 mm k_roll_f 1.75; S dw 0 trunk +0.07; HD-S dw 0). Lever: stance-width / hip-roll
# offset dw_mm around the records, with trunk-pitch and ankle-roll gain (k_roll_f) steps alongside. trunk offsets add to the
# record's trunk; k_roll_f is the absolute multiplier. Every candidate is scored on the full practice sets (no selection
# stage), as on 12-18 to 12-21. The 12-21 pass left no next-pass note; the lists follow its results.
STANCE11_HD = [dict(trunk=-0.01), dict(trunk=0.01), dict(k_roll_f=1.5625), dict(k_roll_f=1.4375),
               dict(trunk=-0.01, k_roll_f=1.5625), dict(dw_add=1.25, trunk=-0.01)]
               # HD: trunk -0.02 + k_roll 1.5 adopted 12-21 (64 -> 66 of 96); k_roll 1.5 alone 63, k_roll 1.625 alone 61
STANCE11_HDM = [dict(k_roll_f=1.375), dict(k_roll_f=1.5, dw_add=1.25), dict(k_roll_f=1.375, trunk=0.01),
                dict(k_roll_f=1.375, trunk=-0.01), dict(k_roll_f=1.4375, dw_add=1.25), dict(dw_add=0.625, k_roll_f=1.375)]
                # HD-M: k_roll 1.375 and dw 3.75 + k_roll 1.5 both tied the record (65 of 96) on 12-21
STANCE11_L = [dict(dw_add=1.25, trunk=-0.01), dict(dw_add=-1.25), dict(dw_add=1.25, trunk=-0.005),
              dict(dw_add=-1.25, trunk=-0.005), dict(dw_add=0.625), dict(dw_add=-0.625)]
              # L: dw 28.75 + trunk 0.05 and dw 26.25 + trunk 0.06 both 44 of 96 vs record 45 on 12-21
STANCE11_M = [dict(dw_add=0.625), dict(dw_add=-0.625), dict(k_roll_f=1.875), dict(k_roll_f=1.6875),
              dict(dw_add=0.625, k_roll_f=1.875), dict(dw_add=-0.625, k_roll_f=1.625)]
              # M: dw 6.875 + k_roll 1.75 adopted 12-21 (8 -> 10 of 96)
STANCE11_S = [dict(trunk=-0.02), dict(trunk=-0.015), dict(trunk=-0.025), dict(trunk=-0.02, dw_add=-1.0),
              dict(trunk=-0.01), dict(trunk=-0.02, k_roll_f=1.125)]
              # S: trunk 0.05 tied the record (19 of 96) on 12-21 and gained WIDE10 0 -> 1; trunk 0.04 18
STANCE11_HDS = [dict(dw_add=1.25), dict(dw_add=5.0), dict(trunk=0.03), dict(trunk=-0.03),
                dict(k_roll_f=1.5), dict(sk_f=1.25)]                              # HD-S (0 upright everywhere so far)
# Domain randomization one more step (the 12-21 pass was stable: strict 0 held at every size, HD adopted trunk -0.02 +
# k_roll_f 1.5 (upright of 96 64 -> 66) and M dw 6.875 mm + k_roll_f 1.75 (8 -> 10), no record regressed). WIDE11, seeds
# 140-145: friction x0.05 -> x0.0 (the floor of the friction multiplier), pelvis mass +16 % -> +17 %, knee rating
# x0.885 / x1.115 -> x0.875 / x1.125, plus two combined runs. Push, terrain roughness and latency are still not
# perturbations this runner supports. Not a HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9 / eval_sets10 or stair run.
WIDE11 = [("wide11_seed140_mu_x0.00", dict(seed=140, mu=0.0)), ("wide11_seed141_mass_+17pct", dict(seed=141, dm=0.17)),
          ("wide11_seed142_knee_x0.875", dict(seed=142, k=0.875)), ("wide11_seed143_knee_x1.125", dict(seed=143, k=1.125)),
          ("wide11_seed144_mass_+14.5pct_mu_x0.05", dict(seed=144, dm=0.145, mu=0.05)),
          ("wide11_seed145_mass_+17pct_mu_x0.00", dict(seed=145, dm=0.17, mu=0.0))]
FULL11 = os.environ.get("RSU_TUNE_FULL11", "/workspace/unit1_ankle_1222/rsu_ankle_tuning.1221.json")
OUT11 = os.environ.get("RSU_TUNE_OUT11", "/workspace/unit1_ankle_1222/rsu_ankle_tuning.1222.json")
COMPACT11 = os.path.join(HERE, "results", "ankle_retune_2026-12-22.json")
K11 = K10 + ("wide10",)
STANCE11_SIZES = ("HD", "HD-M", "L", "M", "S", "HD-S")


def _full11(pool, n, cid, c, UP, E):
    fj = [(n, cid, c, g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
    fj += [(n, cid, c, "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
    fj += [(n, cid, c, "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
    for w in range(1, 11):
        fj += [(n, cid, c, "wide%d" % w, nm, pv, None) for nm, pv in globals()["WIDE%d" % w]]
    fj += [(n, cid, c, "wide11", nm, pv, None) for nm, pv in WIDE11]
    return list(pool.imap_unordered(_job, fj))


def _summ11(F, cid):
    F = [r for r in F if r["cid"] == cid]
    o = _summ10(F, cid)
    o["wide10"] = _sm([r for r in F if r["group"] == "wide10"])
    o["wide11"] = _sm([r for r in F if r["group"] == "wide11"])
    return o


def stance11(sizes=STANCE11_SIZES, procs=1):
    """2026-12-22: 6 candidates per size around the 12-21 record, each scored on the full practice sets: ROBUST + TUNE (19),
    FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1-WIDE10 (6 each) = 102 runs, plus the new WIDE11 (6). The record is
    re-measured on the same sets plus WIDE11. The best candidate = most upright runs of 102, ties by score5 over its 102 runs.
    Adopted only if strict does not drop, the upright total of 102 is higher than the record's, and WIDE11 upright drops by at
    most STABLE_TOL_RUNS, with a net gain. Practice only."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT11 if os.path.exists(OUT11) else FULL11))
    UP, udig = _uphill()
    lists = {"HD-M": STANCE11_HDM, "L": STANCE11_L, "M": STANCE11_M, "HD-S": STANCE11_HDS, "HD": STANCE11_HD, "S": STANCE11_S}
    with Pool(procs) as pool:
        for n in sizes:
            s = out["sizes"][n]
            if "stance_1222" in s:
                continue
            t0 = time.time()
            p21 = s["stance_1221"]
            b = dict(p21["record"])
            b.setdefault("dw_mm", 0.0)
            cands = [_c8(b, **d) for d in lists[n]]
            RB = _full11(pool, n, 11101, b, UP, E)
            before = _summ11(RB, 11101)
            cached = p21["after"] if p21["adopted"] else p21["before"]
            CR = []
            res = []
            for i, c in enumerate(cands):
                F = _full11(pool, n, 11200 + i, c, UP, E)
                CR += F
                a = _summ11(F, 11200 + i)
                res.append(dict(cand=c, after=a, upright=sum(a[k]["upright"] for k in K11),
                                strict=sum(a[k]["strict_rsu"] for k in K11 + ("wide11",)),
                                key=list(score5([r for r in F if r["group"] != "wide11"]))))
            order = sorted(range(len(res)), key=lambda i: (res[i]["upright"], res[i]["key"]), reverse=True)
            bi = order[0]
            aft = res[bi]["after"]
            sb = sum(before[k]["strict_rsu"] for k in K11 + ("wide11",))
            sa = res[bi]["strict"]
            ub = sum(before[k]["upright"] for k in K11)
            ua = res[bi]["upright"]
            gain = (ua - ub) + (aft["wide11"]["upright"] - before["wide11"]["upright"])
            keep = (sa >= sb and ua > ub and aft["wide11"]["upright"] >= before["wide11"]["upright"] - STABLE_TOL_RUNS
                    and (gain > 0 or sa > sb))
            s["stance_1222"] = dict(candidates=res, order=order, pick=cands[bi], before_pick=b, before=before,
                                     cached_1221_before={k: cached[k] for k in K11 if k in cached},
                                     after=aft, strict_before=sb, strict_after=sa, upright_before=ub, upright_after=ua,
                                     gain_runs=gain, adopted=bool(keep), record=cands[bi] if keep else b,
                                     wall_s=round(time.time() - t0, 1), rule="strict_rsu", wide11=WIDE11,
                                     runs=RB + CR, basis="upright of 102 (stand 19, floors 11, uphill 12, WIDE1-10 60)")
            json.dump(out, open(OUT11, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", {k: cands[bi].get(k) for k in ("dw_mm", "trunk", "swing_knee", "lift", "k_roll_f")}, "adopted", keep,
                  "strict", sb, "->", sa, "upright102", ub, "->", ua,
                  "cands", [(res[i]["cand"].get("dw_mm"), res[i]["cand"].get("trunk"), res[i]["cand"].get("k_roll_f"), res[i]["upright"], res[i]["after"]["wide11"]["upright"]) for i in order],
                  "wide11", before["wide11"]["upright"], "->", aft["wide11"]["upright"],
                  "cached102", sum(cached[k]["upright"] for k in K11 if k in cached), "wall", round(time.time() - t0), flush=True)


def export_stance11(src=None):
    """2026-12-22: compact per-size summary (no per-run records) to results/ankle_retune_2026-12-22.json."""
    full = json.load(open(src or OUT11))
    out = dict(what="RSU ankle re-tune 2026-12-22: stance-width / hip-roll offset dw_mm with trunk-pitch and ankle-roll gain steps, all candidates scored on the full practice sets, WIDE11 practice set; practice sets only; MuJoCo ESTIMATES",
               doc="docs/sim/ANKLE_RETUNE_2026-12-22.md", sets_digest=full["sets_digest"], wide1=WIDE1, wide2=WIDE2, wide3=WIDE3,
               wide4=WIDE4, wide5=WIDE5, wide6=WIDE6, wide7=WIDE7, wide8=WIDE8, wide9=WIDE9, wide10=WIDE10, wide11=WIDE11,
               cands_HDM=STANCE11_HDM, cands_L=STANCE11_L,
               cands_M=STANCE11_M, cands_HDS=STANCE11_HDS, cands_HD=STANCE11_HD, cands_S=STANCE11_S, sizes={})
    for n, s in full["sizes"].items():
        t = s.get("stance_1222")
        if t:
            out["sizes"][n] = {k: v for k, v in t.items() if k not in ("runs",)}
    json.dump(out, open(COMPACT11, "w"), indent=1, sort_keys=True, default=float)
    print(COMPACT11, len(out["sizes"]), "sizes")


def export_stance10_recovered(src=None):
    """2026-12-22: compact 12-21 summary (recovered pass) from the 12-21 full run file."""
    export_stance10(src or os.environ.get("RSU_TUNE_OUT10", "/workspace/unit1_ankle_1221/rsu_ankle_tuning.1221.json"))



# ---- 2026-12-23 daily ankle auto-tune (step 5 of the daily routine) -----------------------------------------------------
# Continues the 2026-12-22 pass (sims finished 13:26 PT on 12-22, exit code 0, but that pass was never written up, committed
# or pushed; its lock /workspace/ankle_retune.lock was left behind, taken "Tue Dec 22 07:57:35 PST 2026"). Starting point:
# each size's 2026-12-22 record (stance_1222.record: HD dw 0 trunk -0.02 k_roll_f 1.5; HD-M dw 2.5 trunk -0.05 k_roll_f 1.25;
# L dw 27.5 mm trunk +0.06; M dw 6.875 mm k_roll_f 1.75; S dw 0 trunk +0.05 k_roll_f 1.125 (adopted 12-22); HD-S dw 0).
# Lever: stance-width / hip-roll offset dw_mm around the records, with trunk-pitch and ankle-roll gain (k_roll_f) steps.
# Fast pass: the 12-22 pass took 5.44 h (08:00-13:26 PT), of which L alone took 14,427 s (about 4.0 h) against 1,302 s for L
# on 12-21, with the other sizes at their usual 8-27 min: contention from other jobs on the shared box, not the sim itself
# (a re-run of single L record runs on 12-23 took 1.3-5.6 s each and reproduced the 12-22 numbers exactly). The runner is
# deterministic, so this pass re-uses the 12-22 runs of each record and of one 12-22 candidate per size (108 runs each:
# 102 practice + WIDE11) and only simulates the new WIDE12 runs and one new candidate per size on the full sets:
# 6 x 6 + 6 x 6 + 6 x 114 = 756 new runs instead of 6 x 7 x 114 = 4,788. Practice / tuning sets only.
STANCE12_REUSE = {"HD": 11203, "HD-M": 11205, "L": 11200, "M": 11205, "S": 11202, "HD-S": 11202}
              # 12-22 candidate cid re-used per size: HD k_roll 1.4375 (68 of 102, tie); HD-M dw 3.125 + k_roll 1.375 (68 vs 67,
              # WIDE11 3 -> 2, not adopted); L dw 28.75 + trunk 0.05 (46 vs 47); M dw 6.25 + k_roll 1.625 (8 vs 10);
              # S trunk 0.045 (20 of 102, tie); HD-S trunk +0.03 (0)
STANCE12_NEW = {"HD": dict(k_roll_f=1.4375, dw_add=0.625),     # HD: the 12-22 tie k_roll 1.4375 with a small stance step
                "HD-M": dict(k_roll_f=1.3125, dw_add=0.625),  # HD-M: dw 3.125 with the gain between the record 1.25 and 1.375
                "L": dict(dw_add=0.625, trunk=-0.005),       # L: dw 28.125 with trunk 0.055, between the record and dw 28.75
                "M": dict(dw_add=-0.3125, k_roll_f=1.6875),  # M: dw 6.5625 with k_roll 1.6875
                "S": dict(k_roll_f=1.0625),                  # S: new record k_roll 1.125 -> 1.0625
                "HD-S": dict(dw_add=2.5)}                    # HD-S (0 upright everywhere so far)
# Domain randomization one more step (the 12-22 pass was stable: strict 0 held at every size, S adopted trunk +0.05 +
# k_roll_f 1.125 (upright of 102 19 -> 20), no record regressed). WIDE12, seeds 150-155: friction stays at x0.00 (already the
# floor on WIDE11), pelvis mass +17 % -> +18 %, knee rating x0.875 / x1.125 -> x0.865 / x1.135, plus two combined runs.
# Push, terrain roughness and latency are still not perturbations this runner supports. Not a HOLD, FRESH, FLOOR_EVAL*,
# STAND_EVAL9, eval_sets9 / eval_sets10 or stair run.
WIDE12 = [("wide12_seed150_mu_x0.00", dict(seed=150, mu=0.0)), ("wide12_seed151_mass_+18pct", dict(seed=151, dm=0.18)),
          ("wide12_seed152_knee_x0.865", dict(seed=152, k=0.865)), ("wide12_seed153_knee_x1.135", dict(seed=153, k=1.135)),
          ("wide12_seed154_mass_+15.5pct_mu_x0.05", dict(seed=154, dm=0.155, mu=0.05)),
          ("wide12_seed155_mass_+18pct_mu_x0.00", dict(seed=155, dm=0.18, mu=0.0))]
FULL12 = os.environ.get("RSU_TUNE_FULL12", "/workspace/unit1_ankle_1222/rsu_ankle_tuning.1222.json")
OUT12 = os.environ.get("RSU_TUNE_OUT12", "/workspace/unit1_ankle_1223/rsu_ankle_tuning.1223.json")
COMPACT12 = os.path.join(HERE, "results", "ankle_retune_2026-12-23.json")
K12 = K11 + ("wide11",)          # upright basis of 108: stand 19, floors 11, uphill 12, WIDE1-11 66
STANCE12_SIZES = ("L", "HD", "HD-M", "M", "S", "HD-S")


def _jobs12(n, cid, c, UP, E, wide12_only=False):
    fj = []
    if not wide12_only:
        fj += [(n, cid, c, g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
        fj += [(n, cid, c, "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
        fj += [(n, cid, c, "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
        for w in range(1, 12):
            fj += [(n, cid, c, "wide%d" % w, nm, pv, None) for nm, pv in globals()["WIDE%d" % w]]
    fj += [(n, cid, c, "wide12", nm, pv, None) for nm, pv in WIDE12]
    return fj


def _wide12(pool, n, cid, c):
    return list(pool.imap_unordered(_job, _jobs12(n, cid, c, None, None, wide12_only=True)))


def _full12(pool, n, cid, c, UP, E):
    return list(pool.imap_unordered(_job, _jobs12(n, cid, c, UP, E)))


def _summ12(F, cid):
    F = [r for r in F if r["cid"] == cid]
    o = _summ11(F, cid)
    o["wide11"] = _sm([r for r in F if r["group"] == "wide11"])
    o["wide12"] = _sm([r for r in F if r["group"] == "wide12"])
    return o


def stance12(sizes=STANCE12_SIZES, procs=1):
    """2026-12-23: 2 candidates per size around the 12-22 record: one 12-22 candidate whose 108 runs (102 practice + WIDE11)
    are re-used from the 12-22 full run file (deterministic runner) plus its new WIDE12 runs, and one new candidate scored on
    the full practice sets: ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1-WIDE11 (6 each) = 108 runs,
    plus the new WIDE12 (6). The record's 108 runs are re-used from 12-22 and its WIDE12 runs are simulated. Best candidate =
    most upright runs of 108, ties by score5 over its 108 runs. Adopted only if strict does not drop, the upright total of 108
    is higher than the record's, and WIDE12 upright drops by at most STABLE_TOL_RUNS, with a net gain. Practice only."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT12 if os.path.exists(OUT12) else FULL12))
    UP, udig = _uphill()
    with Pool(procs) as pool:
        for n in sizes:
            s = out["sizes"][n]
            if "stance_1223" in s:
                continue
            t0 = time.time()
            p22 = s["stance_1222"]
            b = dict(p22["record"])
            b.setdefault("dw_mm", 0.0)
            RB0 = [r for r in p22["runs"] if r["cand"] == b]
            assert len(RB0) == 108, (n, "record", len(RB0))
            rc = STANCE12_REUSE[n]
            RC0 = [r for r in p22["runs"] if r["cid"] == rc]
            assert len(RC0) == 108, (n, "reuse", len(RC0))
            c_reuse = dict(RC0[0]["cand"])
            c_new = _c8(b, **STANCE12_NEW[n])
            new_runs = []
            RB = [dict(r, cid=12101) for r in RB0] + _wide12(pool, n, 12101, b)
            new_runs += [r for r in RB if r["cid"] == 12101 and r["group"] == "wide12"]
            before = _summ12(RB, 12101)
            res, CR = [], []
            RC = [dict(r, cid=12200) for r in RC0] + _wide12(pool, n, 12200, c_reuse)
            CR += RC
            NC = _full12(pool, n, 12201, c_new, UP, E)
            CR += NC
            for cid, c, F, src in ((12200, c_reuse, RC, "reused_1222_cid_%d" % rc), (12201, c_new, NC, "simulated_1223")):
                a = _summ12(F, cid)
                res.append(dict(cand=c, source=src, after=a, upright=sum(a[k]["upright"] for k in K12),
                                strict=sum(a[k]["strict_rsu"] for k in K12 + ("wide12",)),
                                key=list(score5([r for r in F if r["group"] != "wide12"]))))
            order = sorted(range(len(res)), key=lambda i: (res[i]["upright"], res[i]["key"]), reverse=True)
            bi = order[0]
            aft = res[bi]["after"]
            sb = sum(before[k]["strict_rsu"] for k in K12 + ("wide12",))
            sa = res[bi]["strict"]
            ub = sum(before[k]["upright"] for k in K12)
            ua = res[bi]["upright"]
            gain = (ua - ub) + (aft["wide12"]["upright"] - before["wide12"]["upright"])
            keep = (sa >= sb and ua > ub and aft["wide12"]["upright"] >= before["wide12"]["upright"] - STABLE_TOL_RUNS
                    and (gain > 0 or sa > sb))
            s["stance_1223"] = dict(candidates=res, order=order, pick=res[bi]["cand"], before_pick=b, before=before,
                                     after=aft, strict_before=sb, strict_after=sa, upright_before=ub, upright_after=ua,
                                     gain_runs=gain, adopted=bool(keep), record=res[bi]["cand"] if keep else b,
                                     wall_s=round(time.time() - t0, 1), rule="strict_rsu", wide12=WIDE12,
                                     runs=RB + CR, new_runs=len(new_runs) + len(NC) + 6,
                                     basis="upright of 108 (stand 19, floors 11, uphill 12, WIDE1-11 66)")
            json.dump(out, open(OUT12, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", {k: res[bi]["cand"].get(k) for k in ("dw_mm", "trunk", "swing_knee", "lift", "k_roll_f")}, "adopted", keep,
                  "strict", sb, "->", sa, "upright108", ub, "->", ua,
                  "cands", [(res[i]["cand"].get("dw_mm"), res[i]["cand"].get("trunk"), res[i]["cand"].get("k_roll_f"), res[i]["upright"], res[i]["after"]["wide12"]["upright"], res[i]["source"]) for i in order],
                  "wide12", before["wide12"]["upright"], "->", aft["wide12"]["upright"], "wall", round(time.time() - t0), flush=True)


def export_stance12(src=None):
    """2026-12-23: compact per-size summary (no per-run records) to results/ankle_retune_2026-12-23.json."""
    full = json.load(open(src or OUT12))
    out = dict(what="RSU ankle re-tune 2026-12-23: stance-width / hip-roll offset dw_mm with trunk-pitch and ankle-roll gain steps, 2 candidates per size (one re-used from 12-22, one new) on the full practice sets, WIDE12 practice set; practice sets only; MuJoCo ESTIMATES",
               doc="docs/sim/ANKLE_RETUNE_2026-12-23.md", sets_digest=full["sets_digest"],
               **{"wide%d" % w: globals()["WIDE%d" % w] for w in range(1, 13)},
               reuse_1222_cid=STANCE12_REUSE, cands_new=STANCE12_NEW, sizes={})
    for n, s in full["sizes"].items():
        t = s.get("stance_1223")
        if t:
            out["sizes"][n] = {k: v for k, v in t.items() if k not in ("runs",)}
    json.dump(out, open(COMPACT12, "w"), indent=1, sort_keys=True, default=float)
    print(COMPACT12, len(out["sizes"]), "sizes")


# ---- 2026-12-24 daily ankle auto-tune (step 5 of the daily routine) -----------------------------------------------------
# Continues the 2026-12-23 pass (branch auto-opt-ankle-2026-12-23, head 8dce971, not merged into main; this file carries its
# --stance7..--stance12 code forward from that branch). Starting point: each size's 2026-12-23 record (= its 12-22 record,
# nothing adopted on 12-23): HD dw 0 trunk -0.02 k_roll_f 1.5; HD-M dw 2.5 trunk -0.05 k_roll_f 1.25; L dw 27.5 mm trunk +0.06
# k_ank 2; M dw 6.875 mm k_roll_f 1.75; S dw 0 trunk +0.05 k_roll_f 1.125; HD-S dw 0.
# Lever (12-23 next-pass note): stance-width / hip-roll offset dw_mm with the swing-knee / foot-lift multipliers or k_ank at L,
# and trunk-pitch offsets at M (on its current record dw 6.875 / k_roll_f 1.75, which has had none).
# Fast pass (12-23 design): the runner is deterministic, so this pass re-uses the 12-23 runs of each record and of the best
# 12-23 candidate per size (114 runs each: 108 practice + WIDE12) and only simulates the new WIDE13 runs and one new candidate
# per size on the full sets: 6 x 6 + 6 x 6 + 6 x 120 = 792 new runs instead of 6 x 3 x 120 = 2,160. Practice / tuning sets only.
STANCE13_REUSE = {"HD": 12200, "HD-M": 12200, "L": 12200, "M": 12200, "S": 12200, "HD-S": 12201}
              # 12-23 cid re-used per size (best 12-23 candidate by upright of 108): HD k_roll 1.4375 (70, tie); HD-M dw 3.125 +
              # k_roll 1.375 (70, tie); L dw 28.75 + trunk 0.05 (48 vs 49); M dw 6.25 + k_roll 1.625 (8 vs 10); S trunk 0.045
              # (20, tie); HD-S dw 2.5 (0)
STANCE13_NEW = {"L": dict(dw_add=-0.625, sk_f=1.25),          # L: dw 26.875 with swing_knee 0.6 -> 0.75
                "M": dict(trunk=0.02),                       # M: trunk +0.02 rad on the current record
                "HD": dict(lift_f=1.25),                     # HD: lift 0.6 -> 0.75
                "HD-M": dict(dw_add=0.625, sk_f=1.25),       # HD-M: dw 3.125 with swing_knee 0.6 -> 0.75
                "S": dict(sk_f=1.25),                        # S: swing_knee 0.6 -> 0.75
                "HD-S": dict(dw_add=1.25, lift_f=1.25)}      # HD-S (0 upright everywhere so far): dw 1.25 with lift 1.25
# Domain randomization one more step (the 12-23 pass was stable: strict 0 held at every size, nothing adopted, no record
# changed or regressed; "stable but no gain"). WIDE13, seeds 160-165: friction stays at x0.00 (floor since WIDE11), pelvis
# mass +18 % -> +19 %, knee rating x0.865 / x1.135 -> x0.855 / x1.145, plus two combined runs. Push, terrain roughness and
# latency are still not perturbations this runner supports. Not a HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9 /
# eval_sets10 or stair run.
WIDE13 = [("wide13_seed160_mu_x0.00", dict(seed=160, mu=0.0)), ("wide13_seed161_mass_+19pct", dict(seed=161, dm=0.19)),
          ("wide13_seed162_knee_x0.855", dict(seed=162, k=0.855)), ("wide13_seed163_knee_x1.145", dict(seed=163, k=1.145)),
          ("wide13_seed164_mass_+16.5pct_mu_x0.05", dict(seed=164, dm=0.165, mu=0.05)),
          ("wide13_seed165_mass_+19pct_mu_x0.00", dict(seed=165, dm=0.19, mu=0.0))]
FULL13 = os.environ.get("RSU_TUNE_FULL13", "/workspace/unit1_ankle_1224/rsu_ankle_tuning.1223.json")
OUT13 = os.environ.get("RSU_TUNE_OUT13", "/workspace/unit1_ankle_1224/rsu_ankle_tuning.1224.json")
COMPACT13 = os.path.join(HERE, "results", "ankle_retune_2026-12-24.json")
K13 = K12 + ("wide12",)          # upright basis of 114: stand 19, floors 11, uphill 12, WIDE1-12 72
STANCE13_SIZES = ("L", "HD", "HD-M", "M", "S", "HD-S")


def _jobs13(n, cid, c, UP, E, wide13_only=False):
    fj = []
    if not wide13_only:
        fj += [(n, cid, c, g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
        fj += [(n, cid, c, "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
        fj += [(n, cid, c, "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
        for w in range(1, 13):
            fj += [(n, cid, c, "wide%d" % w, nm, pv, None) for nm, pv in globals()["WIDE%d" % w]]
    fj += [(n, cid, c, "wide13", nm, pv, None) for nm, pv in WIDE13]
    return fj


def _wide13(pool, n, cid, c):
    return list(pool.imap_unordered(_job, _jobs13(n, cid, c, None, None, wide13_only=True)))


def _full13(pool, n, cid, c, UP, E):
    return list(pool.imap_unordered(_job, _jobs13(n, cid, c, UP, E)))


def _summ13(F, cid):
    F = [r for r in F if r["cid"] == cid]
    o = _summ12(F, cid)
    o["wide12"] = _sm([r for r in F if r["group"] == "wide12"])
    o["wide13"] = _sm([r for r in F if r["group"] == "wide13"])
    return o


def stance13(sizes=STANCE13_SIZES, procs=1):
    """2026-12-24: 2 candidates per size around the 12-23 record: the best 12-23 candidate whose 114 runs (108 practice + WIDE12)
    are re-used from the 12-23 full run file (deterministic runner) plus its new WIDE13 runs, and one new candidate scored on
    the full practice sets: ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1-WIDE12 (6 each) = 114 runs,
    plus the new WIDE13 (6). The record's 114 runs are re-used from 12-23 and its WIDE13 runs are simulated. Best candidate =
    most upright runs of 114, ties by score5 over its 114 runs. Adopted only if strict does not drop, the upright total of 114
    is higher than the record's, and WIDE13 upright drops by at most STABLE_TOL_RUNS, with a net gain. Practice only."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT13 if os.path.exists(OUT13) else FULL13))
    UP, udig = _uphill()
    with Pool(procs) as pool:
        for n in sizes:
            s = out["sizes"][n]
            if "stance_1224" in s:
                continue
            t0 = time.time()
            p23 = s["stance_1223"]
            b = dict(p23["record"])
            b.setdefault("dw_mm", 0.0)
            RB0 = [r for r in p23["runs"] if r["cand"] == b]
            assert len(RB0) == 114, (n, "record", len(RB0))
            rc = STANCE13_REUSE[n]
            RC0 = [r for r in p23["runs"] if r["cid"] == rc]
            assert len(RC0) == 114, (n, "reuse", len(RC0))
            c_reuse = dict(RC0[0]["cand"])
            c_new = _c8(b, **STANCE13_NEW[n])
            new_runs = []
            RB = [dict(r, cid=13101) for r in RB0] + _wide13(pool, n, 13101, b)
            new_runs += [r for r in RB if r["group"] == "wide13"]
            before = _summ13(RB, 13101)
            res, CR = [], []
            RC = [dict(r, cid=13200) for r in RC0] + _wide13(pool, n, 13200, c_reuse)
            CR += RC
            NC = _full13(pool, n, 13201, c_new, UP, E)
            CR += NC
            for cid, c, F, src in ((13200, c_reuse, RC, "reused_1223_cid_%d" % rc), (13201, c_new, NC, "simulated_1224")):
                a = _summ13(F, cid)
                res.append(dict(cand=c, source=src, after=a, upright=sum(a[k]["upright"] for k in K13),
                                strict=sum(a[k]["strict_rsu"] for k in K13 + ("wide13",)),
                                key=list(score5([r for r in F if r["group"] != "wide13"]))))
            order = sorted(range(len(res)), key=lambda i: (res[i]["upright"], res[i]["key"]), reverse=True)
            bi = order[0]
            aft = res[bi]["after"]
            sb = sum(before[k]["strict_rsu"] for k in K13 + ("wide13",))
            sa = res[bi]["strict"]
            ub = sum(before[k]["upright"] for k in K13)
            ua = res[bi]["upright"]
            gain = (ua - ub) + (aft["wide13"]["upright"] - before["wide13"]["upright"])
            keep = (sa >= sb and ua > ub and aft["wide13"]["upright"] >= before["wide13"]["upright"] - STABLE_TOL_RUNS
                    and (gain > 0 or sa > sb))
            s["stance_1224"] = dict(candidates=res, order=order, pick=res[bi]["cand"], before_pick=b, before=before,
                                     after=aft, strict_before=sb, strict_after=sa, upright_before=ub, upright_after=ua,
                                     gain_runs=gain, adopted=bool(keep), record=res[bi]["cand"] if keep else b,
                                     wall_s=round(time.time() - t0, 1), rule="strict_rsu", wide13=WIDE13,
                                     runs=RB + CR, new_runs=len(new_runs) + len(NC) + 6,
                                     basis="upright of 114 (stand 19, floors 11, uphill 12, WIDE1-12 72)")
            json.dump(out, open(OUT13, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", {k: res[bi]["cand"].get(k) for k in ("dw_mm", "trunk", "swing_knee", "lift", "k_ank", "k_roll_f")}, "adopted", keep,
                  "strict", sb, "->", sa, "upright114", ub, "->", ua,
                  "cands", [(res[i]["cand"].get("dw_mm"), res[i]["cand"].get("trunk"), res[i]["cand"].get("swing_knee"), res[i]["cand"].get("lift"), res[i]["upright"], res[i]["after"]["wide13"]["upright"], res[i]["source"]) for i in order],
                  "wide13", before["wide13"]["upright"], "->", aft["wide13"]["upright"], "wall", round(time.time() - t0), flush=True)


def export_stance13(src=None):
    """2026-12-24: compact per-size summary (no per-run records) to results/ankle_retune_2026-12-24.json."""
    full = json.load(open(src or OUT13))
    out = dict(what="RSU ankle re-tune 2026-12-24: stance-width / hip-roll offset dw_mm with swing-knee / foot-lift multipliers (and trunk-pitch offsets at M), 2 candidates per size (one re-used from 12-23, one new) on the full practice sets, WIDE13 practice set; practice sets only; MuJoCo ESTIMATES",
               doc="docs/sim/ANKLE_RETUNE_2026-12-24.md", sets_digest=full["sets_digest"],
               **{"wide%d" % w: globals()["WIDE%d" % w] for w in range(1, 14)},
               reuse_1223_cid=STANCE13_REUSE, cands_new=STANCE13_NEW, sizes={})
    for n, s in full["sizes"].items():
        t = s.get("stance_1224")
        if t:
            out["sizes"][n] = {k: v for k, v in t.items() if k not in ("runs",)}
    json.dump(out, open(COMPACT13, "w"), indent=1, sort_keys=True, default=float)
    print(COMPACT13, len(out["sizes"]), "sizes")


# ---- 2026-12-25 daily ankle auto-tune (step 5 of the daily routine) -----------------------------------------------------
# Continues the 2026-12-24 pass (branch auto-opt-ankle-2026-12-24, head 069dd62, not merged into main; this file carries its
# --stance13 code forward from that branch onto main 8a03718, whose rsu_tune.py is identical to the 12-24 branch base a1253bf).
# Starting point: each size's 2026-12-24 record (= its 12-22 record, nothing adopted on 12-23 or 12-24): HD dw 0 trunk -0.02
# k_roll_f 1.5 lift 0.6; HD-M dw 2.5 trunk -0.05 k_roll_f 1.25; L dw 27.5 mm trunk +0.06 k_ank 2; M dw 6.875 mm k_roll_f 1.75;
# S dw 0 trunk +0.05 k_roll_f 1.125; HD-S dw 0.
# Lever (12-24 next-pass note): stance-width / hip-roll offset dw_mm with k_ank between 1 and 2 at L (k_ank 1.5 at the record
# dw) and a small negative trunk-pitch offset at M (trunk -0.01 rad). The 12-24 swing-knee x1.25 step (swing_knee 0.6 -> 0.75)
# lost clearly at L, HD-M and S and is not repeated. Other sizes: HD lift 0.6 -> 0.5 (the other lift direction; lift 0.75 lost),
# HD-M dw 2.8125 mm halfway from the record to the near-tie dw 3.125 / k_roll_f 1.375, S lift 0.85, HD-S k_ank 2.
# Fast pass (12-23 design): the runner is deterministic, so this pass re-uses the 12-24 runs of each record and of the best
# 12-24 candidate per size (120 runs each: 114 practice + WIDE13) and only simulates the new WIDE14 runs and one new candidate
# per size on the full sets: 6 x 6 + 6 x 6 + 6 x 126 = 828 new runs instead of 6 x 3 x 126 = 2,268. Practice / tuning sets only.
STANCE14_REUSE = {"HD": 13200, "HD-M": 13200, "L": 13200, "M": 13200, "S": 13200, "HD-S": 13200}
              # 12-24 cid re-used per size (best 12-24 candidate by upright of 114): HD k_roll 1.4375 (72, tie); HD-M dw 3.125 +
              # k_roll 1.375 (71 vs 72); L dw 28.75 + trunk 0.05 (50 vs 51); M dw 6.25 + k_roll 1.625 (8 vs 10); S trunk 0.045
              # (20 vs 21); HD-S dw 2.5 (0)
STANCE14_NEW = {"L": dict(k_ank=1.5),                         # L: k_ank 2 -> 1.5 at the record dw 27.5 mm
                "M": dict(trunk=-0.01),                      # M: trunk -0.01 rad on the current record
                "HD": dict(lift_f=0.5 / 0.6),                # HD: lift 0.6 -> 0.5
                "HD-M": dict(dw_add=0.3125, k_roll_f=1.3125),  # HD-M: dw 2.8125 mm with k_roll_f 1.3125
                "S": dict(lift_f=0.85),                      # S: lift 1.0 -> 0.85
                "HD-S": dict(k_ank=2.0)}                     # HD-S (0 upright everywhere so far): k_ank 1 -> 2
# Domain randomization one more step (the 12-24 pass was stable: strict 0 held at every size, nothing adopted, no record
# changed or regressed; "stable but nothing improved"). WIDE14, seeds 170-175: friction stays at x0.00 (floor since WIDE11),
# pelvis mass +19 % -> +20 %, knee rating x0.855 / x1.145 -> x0.845 / x1.155, plus two combined runs. Push, terrain roughness
# and latency are still not perturbations this runner supports. Not a HOLD, FRESH, FLOOR_EVAL*, STAND_EVAL9, eval_sets9 /
# eval_sets10 or stair run.
WIDE14 = [("wide14_seed170_mu_x0.00", dict(seed=170, mu=0.0)), ("wide14_seed171_mass_+20pct", dict(seed=171, dm=0.20)),
          ("wide14_seed172_knee_x0.845", dict(seed=172, k=0.845)), ("wide14_seed173_knee_x1.155", dict(seed=173, k=1.155)),
          ("wide14_seed174_mass_+17.5pct_mu_x0.05", dict(seed=174, dm=0.175, mu=0.05)),
          ("wide14_seed175_mass_+20pct_mu_x0.00", dict(seed=175, dm=0.20, mu=0.0))]
FULL14 = os.environ.get("RSU_TUNE_FULL14", "/workspace/unit1_ankle_1224/rsu_ankle_tuning.1224.json")
OUT14 = os.environ.get("RSU_TUNE_OUT14", "/workspace/unit1_ankle_1225/rsu_ankle_tuning.1225.json")
COMPACT14 = os.path.join(HERE, "results", "ankle_retune_2026-12-25.json")
K14 = K13 + ("wide13",)          # upright basis of 120: stand 19, floors 11, uphill 12, WIDE1-13 78
STANCE14_SIZES = ("L", "HD", "HD-M", "M", "S", "HD-S")


def _c14(b, k_ank=None, **kw):
    c = _c8(b, **kw)
    if k_ank is not None:
        c["k_ank"] = float(k_ank)        # absolute ankle-gain multiplier, as on 12-12/12-13
    if "lift_f" in kw:
        c["lift"] = round(float(b.get("lift", 1.0)) * kw["lift_f"], 4)
    return c


def _jobs14(n, cid, c, UP, E, wide14_only=False):
    fj = []
    if not wide14_only:
        fj += [(n, cid, c, g, nm, pv, None) for g, S_ in (("robust", E.ROBUST), ("tune", E.TUNE)) for nm, pv in S_]
        fj += [(n, cid, c, "floor:" + f_, "seed0", dict(seed=0), fl) for f_, fl in E.FLOOR_TUNE]
        fj += [(n, cid, c, "up1:" + nm, nm, pv, fl) for nm, pv, fl in UP]
        for w in range(1, 14):
            fj += [(n, cid, c, "wide%d" % w, nm, pv, None) for nm, pv in globals()["WIDE%d" % w]]
    fj += [(n, cid, c, "wide14", nm, pv, None) for nm, pv in WIDE14]
    return fj


def _wide14(pool, n, cid, c):
    return list(pool.imap_unordered(_job, _jobs14(n, cid, c, None, None, wide14_only=True)))


def _full14(pool, n, cid, c, UP, E):
    return list(pool.imap_unordered(_job, _jobs14(n, cid, c, UP, E)))


def _summ14(F, cid):
    F = [r for r in F if r["cid"] == cid]
    o = _summ13(F, cid)
    o["wide13"] = _sm([r for r in F if r["group"] == "wide13"])
    o["wide14"] = _sm([r for r in F if r["group"] == "wide14"])
    return o


def stance14(sizes=STANCE14_SIZES, procs=1):
    """2026-12-25: 2 candidates per size around the 12-24 record: the best 12-24 candidate whose 120 runs (114 practice + WIDE13)
    are re-used from the 12-24 full run file (deterministic runner) plus its new WIDE14 runs, and one new candidate scored on
    the full practice sets: ROBUST + TUNE (19), FLOOR_TUNE x seed 0 (11), PRACTICE_UP1 (12), WIDE1-WIDE13 (6 each) = 120 runs,
    plus the new WIDE14 (6). The record's 120 runs are re-used from 12-24 and its WIDE14 runs are simulated. Best candidate =
    most upright runs of 120, ties by score5 over its 120 runs. Adopted only if strict does not drop, the upright total of 120
    is higher than the record's, and WIDE14 upright drops by at most STABLE_TOL_RUNS, with a net gain. Practice only."""
    import eval_sets8 as E
    from multiprocessing import Pool
    assert RSU_VARIANT == "rsu_clr", "set RSU_VARIANT=rsu_clr"
    out = json.load(open(OUT14 if os.path.exists(OUT14) else FULL14))
    UP, udig = _uphill()
    with Pool(procs) as pool:
        for n in sizes:
            s = out["sizes"][n]
            if "stance_1225" in s:
                continue
            t0 = time.time()
            p24 = s["stance_1224"]
            b = dict(p24["record"])
            b.setdefault("dw_mm", 0.0)
            RB0 = [r for r in p24["runs"] if r["cand"] == b]
            assert len(RB0) == 120, (n, "record", len(RB0))
            rc = STANCE14_REUSE[n]
            RC0 = [r for r in p24["runs"] if r["cid"] == rc]
            assert len(RC0) == 120, (n, "reuse", len(RC0))
            c_reuse = dict(RC0[0]["cand"])
            c_new = _c14(b, **STANCE14_NEW[n])
            assert c_new != b and c_new != c_reuse, (n, "new candidate repeats a known one")
            new_runs = []
            RB = [dict(r, cid=14101) for r in RB0] + _wide14(pool, n, 14101, b)
            new_runs += [r for r in RB if r["group"] == "wide14"]
            before = _summ14(RB, 14101)
            res, CR = [], []
            RC = [dict(r, cid=14200) for r in RC0] + _wide14(pool, n, 14200, c_reuse)
            CR += RC
            NC = _full14(pool, n, 14201, c_new, UP, E)
            CR += NC
            for cid, c, F, src in ((14200, c_reuse, RC, "reused_1224_cid_%d" % rc), (14201, c_new, NC, "simulated_1225")):
                a = _summ14(F, cid)
                res.append(dict(cand=c, source=src, after=a, upright=sum(a[k]["upright"] for k in K14),
                                strict=sum(a[k]["strict_rsu"] for k in K14 + ("wide14",)),
                                key=list(score5([r for r in F if r["group"] != "wide14"]))))
            order = sorted(range(len(res)), key=lambda i: (res[i]["upright"], res[i]["key"]), reverse=True)
            bi = order[0]
            aft = res[bi]["after"]
            sb = sum(before[k]["strict_rsu"] for k in K14 + ("wide14",))
            sa = res[bi]["strict"]
            ub = sum(before[k]["upright"] for k in K14)
            ua = res[bi]["upright"]
            gain = (ua - ub) + (aft["wide14"]["upright"] - before["wide14"]["upright"])
            keep = (sa >= sb and ua > ub and aft["wide14"]["upright"] >= before["wide14"]["upright"] - STABLE_TOL_RUNS
                    and (gain > 0 or sa > sb))
            s["stance_1225"] = dict(candidates=res, order=order, pick=res[bi]["cand"], before_pick=b, before=before,
                                     after=aft, strict_before=sb, strict_after=sa, upright_before=ub, upright_after=ua,
                                     gain_runs=gain, adopted=bool(keep), record=res[bi]["cand"] if keep else b,
                                     wall_s=round(time.time() - t0, 1), rule="strict_rsu", wide14=WIDE14,
                                     runs=RB + CR, new_runs=len(new_runs) + len(NC) + 6,
                                     basis="upright of 120 (stand 19, floors 11, uphill 12, WIDE1-13 78)")
            json.dump(out, open(OUT14, "w"), indent=1, sort_keys=True, default=float)
            print(n, "pick", {k: res[bi]["cand"].get(k) for k in ("dw_mm", "trunk", "swing_knee", "lift", "k_ank", "k_roll_f")}, "adopted", keep,
                  "strict", sb, "->", sa, "upright120", ub, "->", ua,
                  "cands", [(res[i]["cand"].get("dw_mm"), res[i]["cand"].get("trunk"), res[i]["cand"].get("swing_knee"), res[i]["cand"].get("lift"), res[i]["cand"].get("k_ank"), res[i]["upright"], res[i]["after"]["wide14"]["upright"], res[i]["source"]) for i in order],
                  "wide14", before["wide14"]["upright"], "->", aft["wide14"]["upright"], "wall", round(time.time() - t0), flush=True)


def export_stance14(src=None):
    """2026-12-25: compact per-size summary (no per-run records) to results/ankle_retune_2026-12-25.json."""
    full = json.load(open(src or OUT14))
    out = dict(what="RSU ankle re-tune 2026-12-25: stance-width / hip-roll offset dw_mm with k_ank 1.5 at L and a trunk-pitch offset -0.01 rad at M (lift / stance / k_ank steps elsewhere), 2 candidates per size (one re-used from 12-24, one new) on the full practice sets, WIDE14 practice set; practice sets only; MuJoCo ESTIMATES",
               doc="docs/sim/ANKLE_RETUNE_2026-12-25.md", sets_digest=full["sets_digest"],
               **{"wide%d" % w: globals()["WIDE%d" % w] for w in range(1, 15)},
               reuse_1224_cid=STANCE14_REUSE, cands_new=STANCE14_NEW, sizes={})
    for n, s in full["sizes"].items():
        t = s.get("stance_1225")
        if t:
            out["sizes"][n] = {k: v for k, v in t.items() if k not in ("runs",)}
    json.dump(out, open(COMPACT14, "w"), indent=1, sort_keys=True, default=float)
    print(COMPACT14, len(out["sizes"]), "sizes")

if __name__ == "__main__":
    if "--export-stance14" in sys.argv:
        export_stance14()
    elif "--stance14" in sys.argv:
        stance14(tuple(sys.argv[sys.argv.index("--sizes") + 1].split(",")) if "--sizes" in sys.argv else STANCE14_SIZES,
                 int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1)
    if "--export-stance13" in sys.argv:
        export_stance13()
    elif "--stance13" in sys.argv:
        stance13(tuple(sys.argv[sys.argv.index("--sizes") + 1].split(",")) if "--sizes" in sys.argv else STANCE13_SIZES,
                 int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1)
    if "--export-stance12" in sys.argv:
        export_stance12()
    elif "--stance12" in sys.argv:
        stance12(tuple(sys.argv[sys.argv.index("--sizes") + 1].split(",")) if "--sizes" in sys.argv else STANCE12_SIZES,
                 int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1)
    elif "--export-stance11" in sys.argv:
        export_stance11()
    elif "--stance11" in sys.argv:
        stance11(tuple(sys.argv[sys.argv.index("--sizes") + 1].split(",")) if "--sizes" in sys.argv else STANCE11_SIZES,
                 int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1)
    elif "--export-stance10-recovered" in sys.argv:
        export_stance10_recovered()
    elif "--export-stance10" in sys.argv:
        export_stance10()
    elif "--stance10" in sys.argv:
        stance10(tuple(sys.argv[sys.argv.index("--sizes") + 1].split(",")) if "--sizes" in sys.argv else STANCE10_SIZES,
                 int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1)
    elif "--export-stance9-recovered" in sys.argv:
        export_stance9_recovered()
    elif "--export-stance9" in sys.argv:
        export_stance9()
    elif "--stance9" in sys.argv:
        stance9(tuple(sys.argv[sys.argv.index("--sizes") + 1].split(",")) if "--sizes" in sys.argv else STANCE9_SIZES,
                int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1)
    elif "--export-stance8" in sys.argv:
        export_stance8()
    elif "--stance8" in sys.argv:
        stance8(tuple(sys.argv[sys.argv.index("--sizes") + 1].split(",")) if "--sizes" in sys.argv else STANCE8_SIZES,
                int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1)
    elif "--export-stance7" in sys.argv:
        export_stance7()
    elif "--stance7" in sys.argv:
        stance7(tuple(sys.argv[sys.argv.index("--sizes") + 1].split(",")) if "--sizes" in sys.argv else STANCE7_SIZES,
                int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1)
    if "--export-stance6" in sys.argv:
        export_stance6()
    elif "--stance6" in sys.argv:
        stance6(tuple(sys.argv[sys.argv.index("--sizes") + 1].split(",")) if "--sizes" in sys.argv else ("HD", "HD-M", "L", "M", "S", "HD-S"),
                int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1)
    if "--export-stance5" in sys.argv:
        export_stance5()
    elif "--stance5" in sys.argv:
        stance5(tuple(sys.argv[sys.argv.index("--sizes") + 1].split(",")) if "--sizes" in sys.argv else ("HD", "HD-M", "L", "M", "S", "HD-S"),
                int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1)
    elif "--export-stance4" in sys.argv:
        export_stance4()
    elif "--stance4" in sys.argv:
        stance4(tuple(sys.argv[sys.argv.index("--sizes") + 1].split(",")) if "--sizes" in sys.argv else ("HD", "HD-M", "L", "M", "S", "HD-S"),
                int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1)
    elif "--export-stance3" in sys.argv:
        export_stance3()
    elif "--stance3" in sys.argv:
        stance3(tuple(sys.argv[sys.argv.index("--sizes") + 1].split(",")) if "--sizes" in sys.argv else ("HD", "HD-M", "L", "M", "S", "HD-S"),
                int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1)
    elif "--export-stance2" in sys.argv:
        export_stance2()
    elif "--stance2" in sys.argv:
        stance2(tuple(sys.argv[sys.argv.index("--sizes") + 1].split(",")) if "--sizes" in sys.argv else ("HD", "HD-M", "L", "M", "S", "HD-S"),
                int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1)
    elif "--export-stance" in sys.argv:
        export_stance()
    elif "--stance" in sys.argv:
        stance(tuple(sys.argv[sys.argv.index("--sizes") + 1].split(",")) if "--sizes" in sys.argv else ("HD", "HD-M", "L", "M", "S", "HD-S"),
               int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1)
    elif "--rescore" in sys.argv:
        rescore(int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 2)
    elif "--record4" in sys.argv:
        record4()
    elif "--retune" in sys.argv:
        retune()
    elif "--heel" in sys.argv:
        heel()
    elif "--finalize" in sys.argv:
        finalize()
    elif "--stab" in sys.argv:
        stab()
    elif "--posture" in sys.argv:
        posture()
    else:
        main()
