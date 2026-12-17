# Six-foot L hip yaw controller torque limit + RETUNE_V4 (Jaden, 2026-12-15, Craig on the voice call, Dec 15 1:06 AM PT). OPT-IN.
# RETUNE_V3 was tuned while the sim hip yaw cap was the false 59.579 N.m ladder value; with the RS04 limits (120 N.m peak, 40 N.m rated,
# 200 rpm; six_foot_optapply.HIPYAW_RS04_LIMITS, default on since Dec 14) the RETUNE_V3 walks hit the 120 N.m cap and the hip yaw RMS rose
# to 50.6-51.6 N.m against the 40 N.m rating. This module adds the torque limit INSIDE the controller (the driver's current limit, as a
# real RS04 driver does it): per hip yaw actuator, a running mean square of the delivered torque (window HY_WIN s) lowers the allowed
# torque from the 120 N.m peak toward the 40 N.m rating once the running RMS passes HY_SOFT x rated (I^2 t style thermal limit).
# The motor, its peak and its rating are unchanged; nothing about the robot's mass, slots or the pass rule changes.
# RETUNE_V4 = RETUNE_V3 tokens + the limiter + the retuned gains below (one setting for every mass, no mass gating).
# RETUNE_V3 stays available and unchanged (six_foot_optapply.battery_v3); MuJoCo ESTIMATES, practice batteries only.
#   python3 six_foot_hipyaw_ctl.py battery_v4 OUT_JSONL [NAMES]      flat 19 practice battery, RETUNE_V4
#   env OPT_HY_CTL=peak,rated,win,soft overrides the limiter; OPT_HY_TOKENS=+tok+tok overrides the V4 extra controller tokens.
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import six_foot_optapply as O

HY_DEFAULT = dict(peak=120.0, rated=40.0, win=3.0, soft=0.85)   # Dec 15 screen pick (c4 of c0-c8, practice batteries only)
V4_EXTRA = '+kpg_hip_yaw=1.3'

def hy_params():
    p = dict(HY_DEFAULT)
    e = os.environ.get('OPT_HY_CTL')
    if e:
        a = [float(x) for x in e.split(',')]
        p.update(zip(('peak', 'rated', 'win', 'soft'), a))
    return p

def install_hy_limit(p=None):
    """Wrap every robot's servo law (harness.Robot.step re-wraps r.servo_tau whenever the walking stack replaces it per instance;
    this process only): hip yaw commanded torque limited by the running-RMS rule above (the RS04 driver's I^2 t current limit)."""
    import harness
    if getattr(harness.Robot, '_hyctl', False): return False
    p = p or hy_params(); st0 = harness.Robot.step
    pk, rt, win, soft = p['peak'], p['rated'], p['win'], p['soft']
    def wrap(self):
        inner = self.servo_tau
        ix = np.array([i for i, a in enumerate(self.acts) if a['joint'].endswith('hip_yaw')], int); ms = np.zeros(len(ix))
        def servo_tau(q_ref, qd_ref=None):
            out = inner(q_ref, qd_ref)
            if len(ix):
                x = np.clip((np.sqrt(ms) - soft * rt) / max((1 - soft) * rt, 1e-9), 0.0, 1.0)
                L = pk - (pk - rt) * x
                out[ix] = np.clip(out[ix], -L, L)
                ms[:] += self.m.opt.timestep / win * (out[ix] ** 2 - ms)
            return out
        servo_tau._hy = True; self.servo_tau = servo_tau
    def step(self, *a, **kw):
        if not getattr(self.servo_tau, '_hy', False): wrap(self)
        return st0(self, *a, **kw)
    harness.Robot.step = step; harness.Robot._hyctl = True
    return True

def v4_extra():
    return os.environ.get('OPT_HY_TOKENS', V4_EXTRA)

RETUNE_V4_TOKENS = O.RETUNE_V3_TOKENS + V4_EXTRA
def retune_v4():
    return O.retune_v3() + v4_extra()

def battery_v4(out_jsonl, names=None):
    """The flat 19 practice battery with RETUNE_V4 (held-out refused in T.battery)."""
    import six_foot_retune as S, six_foot_shank_taper as T
    O.install_opt(O.RETUNE_V3_TOKENS)
    O.install_hipyaw_rs04()
    install_hy_limit()
    O.install_swing_clear(float([t for t in O.RETUNE_V3_TOKENS.split('+') if t.startswith('swc=')][0][4:]))
    if not O.M92.NO_RS04: O.M92.patch_rs04(T)
    S.RETUNE_BLITE = retune_v4()
    print('RETUNE_V4', S.RETUNE_BLITE, hy_params(), flush=True)
    return T.battery(out_jsonl, names)

if __name__ == '__main__':
    if sys.argv[1] == 'battery_v4': battery_v4(sys.argv[2], sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] else None)
