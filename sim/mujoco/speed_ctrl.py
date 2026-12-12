"""Speed controller v1 for the 1.2-1.4 m/s target (Jade, 2026-12-11; docs/sim/SPEED_CONTROLLER.md). MuJoCo sim ESTIMATES.

Craig, 5:58 PM PT Dec 11 (picks 1-3 of docs/sim/WALK_SPEED_1P2_1P4.md): a jog / grounded-run gait is allowed above Fr ~0.5; a NEW
speed controller is built against the HYPOTHETICAL 2030-class actuator variant (walk_speed_2030.actuator_set), practice floors
only; the pass-8 walker stays the controller of record for slow walking and standing. Method = Jade's call for Craig's review:

  Footstep MPC (this file) + the existing whole-body tracking layer (dcm_walk.Walker: DCM tracking, admittance, capture step,
  in-gait stabilizer, IK, torque-aware servo layer) on the 2030 plant.

  - Model: linear inverted pendulum, w = sqrt(g / z_c), DCM xi; the walker builds its DCM reference from the footsteps by the
    usual backward recursion, so the planner's job is the step sequence: step length L_k and step period T_k.
  - MPC: a speed profile v_ref(k) (ramp up at accel m/s per step, hold, ramp down, closing step) is tracked by a receding-horizon
    search: at each step k, every (L, T) pair on a grid is scored over a 2-step horizon (the second step at its own best pair) on
        J = (L/T - v_ref_k)^2 + r_L (L - L_{k-1})^2 + r_T (T - T_{k-1})^2
    (r_T is high by default: the whole-body layer, tuned at a fixed cadence, falls when the step period swings; the speed comes
    mostly from step length, with cadence moving slowly)
    subject to L <= lmax x leg, |L - L_{k-1}| <= dl_max x leg, T_min <= T <= T_max, and the swing-foot speed limit
        swing_peak x 2 L / (T - t_ds) <= v_swing (from the 2030 hip-pitch no-load speed x leg x swing_frac);
    the first step is applied and the horizon recedes.
  - DCM check: after the solve, the backward-recursion DCM offset at every touchdown (xi - p_stance, the "falling forward" margin)
    must stay under b_max x leg; if it does not, accel is lowered by 20 % and the plan is re-solved (outer loop, up to 8 times).
  - Grounded-run mode (Craig's pick 1): above Fr_run (default 0.5) the double support goes to t_ds_run (near zero: no flight,
    compliant bent-knee stance) and the walker's nominal knee bend knee_nom is raised (lower CoM, softer leg).

  Not yet (v2): the MPC is solved once at the start (open loop at the step level; the walker closes the loop below it). Re-solving
  online from the measured DCM, a flight phase, and a learned residual are next.

Data hygiene: runs go through walk_speed_2030.run_walk, which refuses anything but eval_sets8 ROBUST + TUNE on the flat floor or a
FLOOR_TUNE practice floor. HOLD, FRESH, FLOOR_EVAL (8 / 9 / 10), eval_sets9, the stair held-out set and the frozen floor set are
never run or tuned on."""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import walk_speed_2030 as W   # noqa: E402

G = 9.80665
FR_RUN = 0.5
LABEL = "Speed controller v1 (footstep MPC + whole-body tracking), on the " + W.LABEL_2030

MPC_DEFAULT = dict(l0=0.25, t_start=0.2, v_target=0.7, accel=0.08, n_hold=6, n_down=0, lmax=0.75, dl_max=0.12, t_min=0.15, t_max=0.34,
                   t_ds=0.02, t_ds_run=0.005, b_max=0.45, r_L=2.0, r_T=50.0, swing_peak=1.875, swing_frac=0.6,
                   knee_run=45.0, fr_run=FR_RUN)


def froude(v, leg):
    return v * v / (G * leg)


def v_profile(m):
    """Per-step speed reference: ramp up at accel per step to v_target, hold n_hold steps, ramp down over n_down steps."""
    if m["accel"] <= 0:
        raise ValueError("accel must be positive")
    ups, v = [], 0.0
    while v < m["v_target"] - 1e-9:
        v = min(m["v_target"], v + m["accel"])
        ups.append(v)
    downs = [m["v_target"] * (1 - (i + 1) / (m["n_down"] + 1)) for i in range(int(m["n_down"]))]
    return ups + [m["v_target"]] * int(m["n_hold"]) + downs, len(ups)


def _grid(m, leg):
    import numpy as np
    Ls = np.linspace(0.0, m["lmax"] * leg, 41)
    Ts = np.arange(m["t_min"], m["t_max"] + 1e-9, 0.005)
    return Ls, Ts


def mpc_steps(m, leg, w, size_scale=1.0, v_swing=None):
    """Receding-horizon (L, T) sequence for v_profile(m). -> list of (L, T, t_ds, v_ref), n_ramp."""
    import numpy as np
    vr, n_up = v_profile(m)
    Ls, Ts = _grid(m, leg)
    LL, TT = np.meshgrid(Ls, Ts, indexing="ij")
    out, Lp, Tp = [], m.get("l0", 0.0) * leg, (m["t_start"] if m.get("t_start") else m["t_max"])
    for k, v in enumerate(vr):
        v2 = vr[k + 1] if k + 1 < len(vr) else 0.0
        run = froude(v, leg) > m["fr_run"]
        tds = m["t_ds_run"] if run else m["t_ds"]
        feas = (np.abs(LL - Lp) <= m["dl_max"] * leg) & (TT > tds + 0.05)
        if v_swing:
            feas &= m["swing_peak"] * (LL + (Lp if k else 0.0)) / np.maximum(TT - tds, 1e-3) <= v_swing
        J1 = (LL / TT - v) ** 2 + m["r_L"] * (LL - Lp) ** 2 + m["r_T"] * (TT - Tp) ** 2
        # second horizon step: its best cost from each first-step pair (vectorized over a coarse sub-grid)
        Ls2, Ts2 = Ls[::4], Ts[::3]
        J2 = np.full(LL.shape, np.inf)
        tds2 = m["t_ds_run"] if froude(v2, leg) > m["fr_run"] else m["t_ds"]
        for L2 in Ls2:
            for T2 in Ts2:
                ok = (np.abs(L2 - LL) <= m["dl_max"] * leg) & (T2 > tds2 + 0.05)
                if v_swing:
                    ok &= m["swing_peak"] * (L2 + LL) / max(T2 - tds2, 1e-3) <= v_swing
                c = (L2 / T2 - v2) ** 2 + m["r_L"] * (L2 - LL) ** 2 + m["r_T"] * (T2 - TT) ** 2
                J2 = np.where(ok, np.minimum(J2, c), J2)
        J = np.where(feas, J1 + 0.5 * J2, np.inf)
        i, j = np.unravel_index(np.argmin(J), J.shape)
        if not np.isfinite(J[i, j]):
            raise ValueError("No feasible MPC step satisfies the configured limits")
        Lp, Tp = float(Ls[i]), float(Ts[j])
        out.append((Lp, Tp, tds, v))
    return out, n_up


def dcm_offsets(seq, w):
    """Backward-recursion DCM offset (xi - p_stance) at the start of every step, ending at rest over the last foot."""
    off, xi_rel = [], 0.0          # DCM relative to the NEXT stance foot at the end of the step
    for L, T, tds, v in reversed(seq):
        xi_start = (xi_rel + L) * math.exp(-w * T)   # relative to this step's stance foot (next foot = +L)
        off.append(xi_start)
        xi_rel = xi_start
    return list(reversed(off))


def plan(m, leg, z_c, size_scale=1.0, v_swing=None):
    """MPC with the DCM-offset outer loop. -> (seq, n_ramp, info)."""
    m = dict(MPC_DEFAULT, **(m or {}))
    w = math.sqrt(G / z_c)
    acc = m["accel"]
    for it in range(8):
        seq, n_up = mpc_steps(dict(m, accel=acc), leg, w, size_scale, v_swing)
        off = dcm_offsets(seq, w)
        if max(off) <= m["b_max"] * leg:
            break
        acc *= 0.8
    vs = [L / T for L, T, _, _ in seq]
    return seq, n_up, dict(w=w, accel_used=acc, iters=it + 1, b_max_seen=max(off), v_peak_plan=max(vs),
                           fr_peak=froude(max(vs), leg), run_steps=sum(1 for *_, v in seq if froude(v, leg) > m["fr_run"]))


def make_plan_fn(size, mpc):
    """plan_fn for walk_speed_2030.run_walk: (z_c, half_width, g, scale) -> (steps, info) in the feas8.plan contract."""
    leg = W.LEG_M[size]
    st, w0 = W.actuator_set(size, "2030")["hip_pitch"]
    m = dict(MPC_DEFAULT, **(mpc or {}))
    v_swing = w0 * leg * m["swing_frac"]

    def fn(z_c, half_width, g, scale):
        seq, n_up, inf = plan(m, leg, z_c, scale, v_swing)
        steps, side = [], "L"
        for L, T, tds, v in seq:
            steps.append(dict(side=side, dxy=(L, half_width if side == "L" else -half_width), yaw=0.0, t_ss=round(T - tds, 4), t_ds=round(tds, 4)))
            side = "R" if side == "L" else "L"
        L_, T_, tds_, _ = seq[-1]
        steps.append(dict(side=side, dxy=(0.0, half_width if side == "L" else -half_width), yaw=0.0, t_ss=round(T_ - tds_, 4), t_ds=round(tds_, 4)))
        hold = [s_ for s_ in seq[n_up:n_up + int(m["n_hold"])]] or seq[-1:]
        Lh, Th = hold[-1][0], hold[-1][1]
        info = dict(inf, n_ramp=max(n_up, 1), L_steady=Lh, T_steady=Th, v_plan=Lh / Th)
        return steps, info
    return fn


def run_speed(size, mpc=None, genes=None, pv=None, clear=True):
    """One practice run of the speed controller on the 2030 plant. genes = walk_speed_2030 search genes (gains, swing, ...)
    on top of the pass-8 pick; mpc = MPC_DEFAULT overrides (incl. knee_run for the grounded-run posture)."""
    entry = W.load_pick(size)
    m = dict(MPC_DEFAULT, **(mpc or {}))
    po = {}
    if genes:
        _, po = W.decode(genes, entry, size)
    if froude(m["v_target"], W.LEG_M[size]) > m["fr_run"]:
        po["knee_nom"] = m["knee_run"]
    o = W.run_walk(size, "2030", p_over=po, pv=pv or dict(seed=0), ctrl="plant", entry=entry, clear=clear,
                   plan_fn=make_plan_fn(size, m))
    o["mpc"] = m
    return o


# ------------------------------------------------------------------ practice-only search (2 workers)
MPC_GENES = [("v_target", 0.4, 1.4), ("accel", 0.03, 0.2), ("n_hold", 4, 10), ("n_down", 0, 4), ("lmax", 0.4, 0.95),
             ("dl_max", 0.05, 0.25), ("t_min", 0.12, 0.25), ("t_ds", 0.005, 0.04), ("t_ds_run", 0.0, 0.02), ("b_max", 0.2, 0.8),
             ("r_L", 0.0, 5.0), ("r_T", 0.0, 100.0), ("l0", 0.0, 0.5), ("t_start", 0.15, 0.3), ("swing_frac", 0.4, 0.9), ("knee_run", 30.0, 65.0)]


def _job(a):
    try:
        o = run_speed(**a)
    except Exception as ex:
        o = dict(strict=False, sp=0.0, err=str(ex)[:200], binding=None, pv=a.get("pv"))
    return dict(strict=o["strict"], sp=o["sp"], sp_raw=o.get("sp_raw", 0.0), binding=o.get("binding"), pv=o.get("pv"),
                v_plan=o.get("v_plan"), end_tilt_deg=o.get("end_tilt_deg"), use=o.get("use"), err=o.get("err"))


def evaluate(size, cands, runs, jobs=2):
    """cands: list of (mpc, genes); runs: list of pv (practice only). -> list of result lists."""
    from multiprocessing import Pool
    jl = [dict(size=size, mpc=m, genes=g, pv=pv) for m, g in cands for pv in runs]
    with Pool(jobs) as p:
        res = p.map(_job, jl, chunksize=1)
    n = len(runs)
    return [res[i * n:(i + 1) * n] for i in range(len(cands))]


def mutate_mpc(m, rng, sigma):
    y = dict(m)
    for k, lo, hi in MPC_GENES:
        if rng.random() < 0.5:
            y[k] = min(max(y[k] + rng.gauss(0, sigma * (hi - lo)), lo), hi)
    for k in ("n_hold", "n_down"):
        y[k] = int(round(y[k]))
    return y


def start_mpc(genes, size):
    """MPC start matched to a tuned gait (its cadence, double support and step length): the whole-body layer is tuned at that cadence."""
    T = float(genes["T"]); tds = float(genes["t_ds"])
    return dict(MPC_DEFAULT, t_start=T, t_min=max(0.12, min(T, MPC_DEFAULT["t_min"])), t_ds=tds, t_ds_run=min(tds, MPC_DEFAULT["t_ds_run"]),
                l0=0.5 * genes["L"] * W.SCALE[size] / W.LEG_M[size])


def search(size, genes, v_levels=(0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4), pop=6, gens=2, jobs=2, seed=1, save=None, log=None,
           start=None):
    """Speed curriculum on the MPC genes (and a light mutation of the gain genes), screened on W.SCREEN; climbs while 3/3 pass."""
    import random
    rng = random.Random(seed)
    best_m, best_g = dict(start or MPC_DEFAULT), dict(genes)
    runs = [pv for _, pv in W.SCREEN]
    out = []
    for v in v_levels:
        cands = [(dict(best_m, v_target=v), best_g)]
        cands += [(dict(mutate_mpc(best_m, rng, 0.15), v_target=v), W.mutate(best_g, rng, 0.05) if rng.random() < 0.5 else best_g) for _ in range(pop - 1)]
        lb, ls, lr = None, -1.0, None
        for gen in range(gens):
            res = evaluate(size, cands, runs, jobs)
            for c, rr in zip(cands, res):
                sc = W.score(rr)
                if sc > ls:
                    lb, ls, lr = c, sc, rr
            if log:
                print(size, v, gen, round(ls, 3), [round(r["sp"], 3) for r in lr], flush=True, file=log)
            if ls >= len(runs) + 0.9 * v:
                break
            cands = [lb] + [(dict(mutate_mpc(lb[0], rng, 0.08), v_target=v), lb[1]) for _ in range(pop - 1)]
        rec = dict(size=size, v_level=v, score=round(ls, 4), mpc=lb[0], genes=lb[1], screen=[dict(pv=r["pv"], strict=r["strict"], sp=r["sp"]) for r in lr])
        out.append(rec)
        if save:
            with open(save, "a") as fh:
                fh.write(json.dumps(rec) + "\n")
        if ls >= len(runs):
            best_m, best_g = lb
        else:
            break
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="M"); ap.add_argument("--mpc", default="{}"); ap.add_argument("--pv", default='{"seed": 0}')
    a = ap.parse_args()
    o = run_speed(a.size, json.loads(a.mpc), pv=json.loads(a.pv))
    print(json.dumps({k: o.get(k) for k in ("size", "strict", "fell", "sp", "sp_raw", "v_plan", "end_tilt_deg", "binding")}))
