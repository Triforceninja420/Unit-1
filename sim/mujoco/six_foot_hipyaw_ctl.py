# Six-foot L hip yaw controller torque limit + RETUNE_V4 (Jaden, 2026-12-15, Craig on the voice call, Dec 15 1:06 AM PT). OPT-IN.
# RETUNE_V3 was tuned while the sim hip yaw cap was the false 59.579 N.m ladder value; with the RS04 limits (120 N.m peak, 40 N.m rated,
# 200 rpm; six_foot_optapply.HIPYAW_RS04_LIMITS, default on since Dec 14) the RETUNE_V3 walks hit the 120 N.m cap and the hip yaw RMS rose
# to 50.6-51.6 N.m against the 40 N.m rating. This module adds the torque limit INSIDE the controller (the driver's current limit, as a
# real RS04 driver does it): per hip yaw actuator, a running mean square of the delivered torque (window HY_WIN s) lowers the allowed
# torque from the 120 N.m peak toward the 40 N.m rating once the running RMS passes HY_SOFT x rated (I^2 t style thermal limit).
# The motor, its peak and its rating are unchanged; nothing about the robot's mass, slots or the pass rule changes.
# RETUNE_V4 = RETUNE_V3 tokens + the limiter + the retuned gains below (one setting for every mass, no mass gating).
# Opt-in compliant-skin walking preset on top of RETUNE_V4: h6_s3_kv16_hy11 (2026-12-18; RETUNE_V3 stays untouched as default).
# RETUNE_V3 stays available and unchanged (six_foot_optapply.battery_v3); MuJoCo ESTIMATES, practice batteries only.
#   python3 six_foot_hipyaw_ctl.py battery_v4 OUT_JSONL [NAMES]                    flat 19 practice battery, RETUNE_V4
#   python3 six_foot_hipyaw_ctl.py battery_v4_skin OUT_JSONL [NAMES]               flat 19 practice battery, RETUNE_V4 + h6_s3_kv16_hy11
#   python3 six_foot_hipyaw_ctl.py battery_v4_preset PRESET OUT_JSONL [NAMES]      flat 19 practice battery, RETUNE_V4 + named preset
#   env OPT_HY_CTL=peak,rated,win,soft overrides the limiter; OPT_HY_TOKENS=+tok+tok overrides the V4 extra controller tokens;
#   env OPT_V4_PRESET=h6_s3_kv16_hy11 selects a named opt-in preset on top of RETUNE_V4 for battery_v4.
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import six_foot_optapply as O

HY_DEFAULT = dict(peak=120.0, rated=40.0, win=3.0, soft=0.85)   # Dec 15 screen pick (c4 of c0-c8, practice batteries only)
V4_EXTRA = '+kpg_hip_yaw=1.3'
SKIN_WALK_PRESET_NAME = 'h6_s3_kv16_hy11'
SKIN_WALK_EXTRA = '+P:heel_deg=6+P:strike_deg=3+P:press=0+kvr=1.6+kpg_ankle_pitch=0.9+kpg_ankle_roll=0.9+kpg_hip_yaw=1.1'
V4_PRESETS = {
    SKIN_WALK_PRESET_NAME: SKIN_WALK_EXTRA,
}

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
RETUNE_V4_SKIN_TOKENS = RETUNE_V4_TOKENS + SKIN_WALK_EXTRA

def retune_v4():
    return O.retune_v3() + v4_extra()

def retune_v4_preset(preset=SKIN_WALK_PRESET_NAME):
    if preset not in V4_PRESETS:
        raise KeyError(f'unknown RETUNE_V4 preset {preset!r}; known: {sorted(V4_PRESETS)}')
    return retune_v4() + V4_PRESETS[preset]

def retune_v4_skin():
    return retune_v4_preset(SKIN_WALK_PRESET_NAME)

def battery_v4(out_jsonl, names=None, preset=None):
    """The flat 19 practice battery with RETUNE_V4 or an opt-in preset on top of it (held-out refused in T.battery)."""
    import six_foot_retune as S, six_foot_shank_taper as T
    preset = preset if preset is not None else os.environ.get('OPT_V4_PRESET')
    O.install_opt(O.RETUNE_V3_TOKENS)
    O.install_hipyaw_rs04()
    install_hy_limit()
    O.install_swing_clear(float([t for t in O.RETUNE_V3_TOKENS.split('+') if t.startswith('swc=')][0][4:]))
    if not O.M92.NO_RS04: O.M92.patch_rs04(T)
    if preset:
        S.RETUNE_BLITE = retune_v4_preset(preset)
        print('RETUNE_V4_PRESET', preset, S.RETUNE_BLITE, hy_params(), flush=True)
    else:
        S.RETUNE_BLITE = retune_v4()
        print('RETUNE_V4', S.RETUNE_BLITE, hy_params(), flush=True)
    return T.battery(out_jsonl, names)

def battery_v4_skin(out_jsonl, names=None):
    """The flat 19 practice battery with RETUNE_V4 + opt-in compliant-skin walking preset h6_s3_kv16_hy11."""
    return battery_v4(out_jsonl, names, preset=SKIN_WALK_PRESET_NAME)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'battery_v4':
        battery_v4(sys.argv[2], sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] else None)
    elif cmd == 'battery_v4_skin':
        battery_v4_skin(sys.argv[2], sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] else None)
    elif cmd == 'battery_v4_preset':
        battery_v4(sys.argv[3], sys.argv[4].split(',') if len(sys.argv) > 4 and sys.argv[4] else None, preset=sys.argv[2])
