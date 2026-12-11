"""Walk pass 5: a torque-aware joint layer for the walking controller (sim ESTIMATE; controller-side, no servo or spec change).

Under the rated-torque servo model (the servo's D term inside its torque-speed clip) the pass-4 walks fell after 2-10 of
14 steps: the leg PD commands reached 6-27x stall (p99), so the clip turned the servo into a bang-bang drive, the D term
lost its authority and the knee and ankle pitch over-sped past the servo's no-load speed (p99 1.0-1.7 w0), where a
servo has no motoring torque left. This layer sits between the gait controller and the servos and keeps every leg
joint's request inside its envelope, in priority order:

  1. reference rate limit   |dq_ref/dt| <= vf * w0         (the plan is slowed instead of the servo being over-asked)
  2. error clamp            |q_ref - q|  <= ef * stall / kp  (P saturates before the clip, so the D term keeps headroom:
                                                              damping priority)
  3. speed governor         tau_ff -= kg * stall * (|qd|/w0 - vs)+ * sign(qd)   (brakes a joint nearing no-load speed;
                                                              braking torque is always available up to stall)

It only reshapes the reference and adds a feed-forward the servo's own clip still bounds, so it never raises the delivered
torque above the rating. All numbers are sim ESTIMATES; gains are per walk entry (p['tac']).

Walk pass 6: r.tac_stats counts control steps (ticks) and the ticks where the layer clips at least one leg joint, per
stage (rate limit, error clamp, governor) and in total ('any'); activation rate = count / ticks.
"""
import numpy as np

GROUPS = ("hip_yaw", "hip_roll", "hip_pitch", "knee", "ankle_pitch", "ankle_roll")
DEFAULT = dict(vf=0.8, ef=1.5, vs=0.8, kg=4.0)


def leg_index(r):
    """{group: [L index, R index]} for the six leg joint groups."""
    return {g: [r.idx[f"{s}_{g}"] for s in "LR"] for g in GROUPS}


def params(tac):
    """Fill a p['tac'] dict with defaults; per-group overrides as {'knee': {'ef': 1.2}, ...}."""
    out = dict(DEFAULT)
    out.update({k: v for k, v in (tac or {}).items() if k in DEFAULT})
    return out


def install(r, tac):
    """Wrap r.step with the torque-aware layer. tac: dict (see DEFAULT) with optional per-group override dicts."""
    base = params(tac)
    ix = leg_index(r)
    n = len(r.names)
    vf, ef, vs, kg = (np.full(n, np.nan) for _ in range(4))
    for g, ii in ix.items():
        c = dict(base, **{k: v for k, v in (tac or {}).get(g, {}).items() if k in DEFAULT}) if isinstance((tac or {}).get(g), dict) else base
        for i in ii:
            vf[i], ef[i], vs[i], kg[i] = c["vf"], c["ef"], c["vs"], c["kg"]
    leg = ~np.isnan(vf)
    st = dict(q_prev=None)
    inner = r.step
    dt = r.m.opt.timestep

    def step(q_ref, qd_ref=None, tau_ff=None):
        q_ref = np.array(q_ref, float)
        q = r.d.qpos[r.qadr]
        qd = r.d.qvel[r.vadr]
        if st["q_prev"] is None:
            st["q_prev"] = q.copy()
        # 1. reference rate limit
        vmax = vf * r.w0 * dt
        dq = q_ref - st["q_prev"]
        c_rate = leg & (np.abs(dq) > vmax)
        q_ref = np.where(leg, st["q_prev"] + np.clip(dq, -vmax, vmax), q_ref)
        st["q_prev"] = q_ref.copy()
        # 2. error clamp (damping priority)
        emax = ef * r.stall / np.maximum(r.kp, 1e-9)
        q_cmd = np.where(leg, q + np.clip(q_ref - q, -emax, emax), q_ref)
        c_clamp = leg & (np.abs(q_ref - q) > emax)
        # 3. speed governor
        over = np.clip(np.abs(qd) / np.maximum(r.w0, 1e-9) - vs, 0.0, None)
        brake = np.where(leg, -kg * r.stall * over * np.sign(qd), 0.0)
        c_gov = leg & (over > 0) & (kg > 0)
        ts = r.tac_stats
        ts["ticks"] += 1
        ts["rate"] += int(c_rate.any()); ts["clamp"] += int(c_clamp.any()); ts["gov"] += int(c_gov.any())
        ts["any"] += int((c_rate | c_clamp | c_gov).any())
        tau_ff = (np.zeros(n) if tau_ff is None else np.array(tau_ff, float)) + brake
        if qd_ref is not None:
            qd_ref = np.where(leg, np.clip(qd_ref, -vf * r.w0, vf * r.w0), qd_ref)
        inner(q_cmd, qd_ref, tau_ff)

    def reset():
        st["q_prev"] = None
    base_reset = r.reset_stand

    def reset_stand(*a, **k):
        reset()
        return base_reset(*a, **k)
    r.tac_stats = dict(ticks=0, rate=0, clamp=0, gov=0, any=0)
    r.step = step
    r.reset_stand = reset_stand
    r.tac_reset = reset
    return r


def activation(r):
    """Share of control steps where the layer clipped at least one leg joint: {'any', 'rate', 'clamp', 'gov'} in 0..1."""
    ts = getattr(r, "tac_stats", None)
    if not ts or not ts["ticks"]:
        return None
    return {k: ts[k] / ts["ticks"] for k in ("any", "rate", "clamp", "gov")}
