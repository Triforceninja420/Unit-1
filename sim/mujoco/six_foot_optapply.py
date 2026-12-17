"""Six-foot L optimization-scan items applied (Jade, 2026-12-12; Craig approved on the voice call, about 5:16 PM PT: apply the
scan's recommended items, recommended / stock-first / lighter-wins picks). MuJoCo sim ESTIMATES. PRACTICE SETS ONLY (eval_sets8
ROBUST + TUNE, the 19 flat runs of six_foot_retune); held-out sets are refused (asserted in the reused stand / battery code).
Nothing here changes a default of any existing size, model or controller outside this script (RETUNE_BLITE itself is not edited; RETUNE_OPT
is a new variant string on top of it).

Builds on the six_foot_girdle_neck.py model root (mass92 stack + RS04 ankle roll + girdle and neck roll reinstated). Items:
  S-pitch RS03 -> RS04 shoulder pitch x2 (Craig 8:53 PM PT; default on, OPT_NO_SHOULDER_RS04=1 keeps RS03): RS04 1.42 kg 120 / 40 N.m vs RS03
      0.88 kg 60 / 20 N.m; +0.54 x 1.06 = +0.572 kg per side at the shoulder_pitch body, joint cap 120 N.m.
  #1  RS03 hip yaw / shoulder pitch over the 20 N.m continuous rating (scan: 25.9-26.4 / 37.8-39.6 N.m RMS). Controller
      retune, no part change: RETUNE_OPT (see RETUNE_OPT_TOKENS). The RS04-on-hip-yaw fallback is built only with
      OPT_RS04_HIPYAW=1 (not used when the retune is enough).
  S21/S22 wrists x4  RobStride RS05 (0.191 kg, 5.5 / 1.8 N.m: short of the 5.95 / 1.99 N.m need) -> RS00 (0.310 kg, 14 / 5 N.m, 315 rpm,
      24-60 V, full match; buildability audit): +0.119 x 1.06 = +0.126 kg per joint, 4 joints, at the forearm bodies; joint cap 14 N.m, no-load 315 rpm.
      OPT_NO_WRISTS=1 builds without it (record).
  #4  foot load cells (2 x DYHW-116 + 2 x HX711) dropped: -0.100 kg per foot (budget line, FULLSIZE_MASS_BUDGET section 2)
      x 1.06 fasteners, at the foot body COM. The sim's contact sensing (harness foot_forces from MuJoCo contacts) is unchanged.
  #10 K3 group contactor: NOT changed (EV100AAANA kept: lighter, and no repo figure shows it failing the six-foot leg-group
      current; fabricator check). No mass change.
  S30 torso roll CubeMars AK80-64 (0.85 kg; driver 52 V maximum < 54.6 V full charge: fails) -> RobStride RS04 (1.42 kg,
      120 / 40 N.m, 200 rpm, 15-60 V; need 62.2 / 36.7 N.m, 9.5 rpm, full match; lighter parts that clear 54.6 V miss the
      torque, e.g. RS03 60 / 20 N.m): +0.57 x 1.06 = +0.604 kg on the torso (pelvis body COM; the waist is not a joint here).
  S66 reserve bank custom placeholder (0.60 kg ESTIMATE) -> 4 x Maxwell BMOD0058 E016 C02 in series (0.63 kg each, 2.52 kg):
      +1.92 x 1.06 = +2.035 kg at the rear pod (pelvis body, pack box centre as mass92 B6). Other power-board picks (S62 bus
      bar 0.18 kg, S65 Protect+ 45 g, S68 ideal diode 0.2 g, S60 holders same part) replace lines inside the 2.339 kg pod
      electronics lump whose masses were not read: no mass change modelled.
  #3 / #9 thermal: six_foot_shank_taper.torso_heat now carries the Jetson capped at its 25 W reference mode and the finger
      idle current at 30 mA (Feetech STS3215 datasheet; was 50 mA ESTIMATE). thermal() evaluates it at this run's RMS.
  Hand-rail converter swap (DEFAULT since Craig 8:53 PM PT; was a variant, Craig 7:36 PM PT; OPT_HANDCONV=0 builds without it): swaps the two custom 2.16 kg hand-rail converter
      placeholders for the custom carrier around the stock NetPower QBE4120N060N76 brick (about 0.17 kg each, POWER_BOARDS_SPEC 4.5): -4.219 kg.
Usage: python3 six_foot_optapply.py build SRC_ROOT OUT_ROOT
       python3 six_foot_optapply.py verify MODEL_ROOT SRC_ROOT OUT_JSON   (env: SIX_FOOT_MODELS, SIX_FOOT_MASS_KG, SIX_FOOT_RHO)
       python3 six_foot_optapply.py stand OUT_JSONL
       python3 six_foot_optapply.py battery OUT_JSONL [NAMES]             (flat 19 + load probes, RETUNE_OPT controller)
       python3 six_foot_optapply.py battery_pr89 OUT_JSONL [NAMES]        (same battery, RETUNE_PR89 controller for the post-PR-#89 104-106 kg model)
       python3 six_foot_optapply.py battery_v2 OUT_JSONL [NAMES]          (same battery, RETUNE_V2 controller, one setting for the 104-110 kg builds)
       python3 six_foot_optapply.py battery_v3 OUT_JSONL [NAMES]          (same battery, RETUNE_V3 controller, multi-parameter optimizer pick)
       python3 six_foot_optapply.py thermal BATTERY_JSONL
       OPT_FOOT_PIVOT=1 python3 six_foot_optapply.py build SRC_ROOT OUT_ROOT  (opt-in ball-of-foot yaw pivot, locked for walking; six_foot_pivot.py)
Hip yaw S03 sim limits are the RobStride RS04's (120 N.m, 200 rpm) by default since 2026-12-14 (OPT_HIPYAW_RS04_LIMITS=0 restores the old
59.579 N.m XM430-W350-T ladder cap); see HIPYAW_RS04 below."""
import sys, os, json, math
import numpy as np
import mujoco
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import six_foot_mass92 as M92
import six_foot_girdle_neck as GN

FAST = 1.06
RETUNE_OPT_TOKENS = ''
RS03_RATED_NM = 20.0                       # RobStride RS03 continuous (repo parts list / RS03 manual)
ITEMS = dict(
    load_cells=dict(kg_per_foot=-0.100 * FAST, usd=-281.88, src='FULLSIZE_MASS_BUDGET foot line 0.100 kg ESTIMATE; slot map lines $271.98 + $9.90'),
    s30=dict(kg=(1.42 - 0.85) * FAST, usd=255.00 - 989.90, src='RS04 1.42 kg / AK80-64 0.85 kg and prices, repo parts list (FULLSIZE_MASS_BUDGET 9.1)'),
    wrists=dict(kg_per_side=2 * (0.310 - 0.191) * FAST, usd_per_joint=125.00 - 110.00, src='S21 / S22 wrists x4: RobStride RS05 (0.191 kg, 5.5 / 1.8 N.m: short of the 5.95 / 1.99 N.m need, partial) -> RS00 (0.310 kg, 14 / 5 N.m, 315 rpm, 24-60 V; full match, buildability audit 8:12 PM PT); price repo parts list RS00 $125.00 vs RS05 $110.00'),
    hand_conv=dict(kg=-2 * (2.16 - 0.17) * FAST, usd_est=(380.0, 620.0), src='DEFAULT swap, OPT_HANDCONV=0 disables (variant Craig 7:36 PM PT, made default 8:53 PM PT): custom hand-rail converter placeholder 2.16 kg each (six_foot_mass92 E1) -> custom carrier around the stock NetPower QBE4120N060N76 brick, about 0.17 kg each (POWER_BOARDS_SPEC 4.5, ESTIMATE); still a custom placeholder (brick is a conditional match); $190-310 each ESTIMATE, unpriced in the slot map'),
    s66=dict(kg=(2.52 - 0.60) * FAST, usd=636.32 - 150.00, src='4 x Maxwell BMOD0058 E016 C02, 0.63 kg and $159.08 each (Maxwell datasheet, digikey); placeholder 0.60 kg / $150 ESTIMATE'),
    rs04_hip_yaw=dict(kg_per_side=(1.42 - 0.88) * FAST, usd_per_side=255.00 - 225.00, src='RS04 1.42 kg / RS03 0.88 kg, repo parts list prices'),
    rs04_shoulder_pitch=dict(kg_per_side=(1.42 - 0.88) * FAST, usd_per_side=255.00 - 225.00, src='S-pitch RS03 (0.88 kg, 60 / 20 N.m; scan 37.8-39.6 N.m RMS) -> RS04 (1.42 kg, 120 / 40 N.m), repo parts list prices; Craig 8:53 PM PT'))
POD = (-0.22324, 0.0, 0.0806826)           # pelvis_m9 box centre, rear pod (as six_foot_mass92 B6)
RS04_HIPYAW = bool(os.environ.get('OPT_RS04_HIPYAW'))
# Hip yaw sim cap correction (Jaden, 2026-12-14, Craig's go on the voice call): slot S03 hip yaw is a RobStride RS04 at 1:1
# (120 N.m peak, 40 N.m rated, 200 rpm, 1.42 kg; SLOT_MAP S03, roadmap decision 3 of Dec 12), but the six-foot model roots still carried
# the size-ladder cap of the drawn small-L servo (XM430-W350-T: 379.24 N.m reference x rho 0.15710169 = 59.579 N.m, 195 rpm).
# DEFAULT ON for build() and every battery_* entry (runtime patch of the loaded model, so the existing model roots get it without a
# hand edit of their XML); OPT_HIPYAW_RS04_LIMITS=0 restores the old cap to reproduce pre-Dec-14 results. Limits only: the budget mass of
# S03 is already the RS04 and SIX_FOOT_MASS_KG sets the total, so no mass is added (OPT_RS04_HIPYAW, the old RS03 -> RS04 fallback with
# +0.572 kg per side, is unchanged). Servo kp / kv are unchanged (no retune).
HIPYAW_RS04_LIMITS = os.environ.get('OPT_HIPYAW_RS04_LIMITS', '1') not in ('', '0')
# Ball-of-foot yaw pivot (Jaden, 2026-12-14; Craig locked foot pivots, not slower spins; balance-rework phase 4). OPT-IN, off by default:
# OPT_FOOT_PIVOT=1 makes build() add a pad body, a yaw hinge with its own range and bearing drag, and a walking lock (equality, active)
# at the ball of each foot, plus 0.98 kg per foot ESTIMATE (six_foot_pivot.py; spec docs/sim/FOOT_PIVOT_SPEC_2026-12-14.md).
FOOT_PIVOT = bool(os.environ.get('OPT_FOOT_PIVOT'))
HIPYAW_RS04 = dict(pn='RobStride RS04', peak_nm=120.0, cont_nm=40.0, rpm=200.0, kg=1.42,
                   src='RobStride RS04 user manual / repo parts list: 120 / 40 N.m, 200 rpm, 1420 g; S03 at 1:1')
def hipyaw_rs04_meta(meta, spec=None):
    """Write the RS04 limits into a model root's meta (and MjSpec actuator ranges) for both hip yaw joints."""
    w0 = HIPYAW_RS04['rpm'] * 2 * math.pi / 60
    for a in meta['actuators']:
        if a['joint'].endswith('hip_yaw'):
            a['stall_nm'] = HIPYAW_RS04['peak_nm']; a['noload_rad_s'] = w0; a['servo'] = HIPYAW_RS04['pn']
            a['label'] = a.get('label', '') + '; hip yaw S03 RobStride RS04 limits 120 N.m / 200 rpm (optapply, Dec 14)'
    for act in (spec.actuators if spec is not None else []):
        if act.target.endswith('hip_yaw'):
            T = HIPYAW_RS04['peak_nm']; act.ctrlrange = np.array([-T, T]); act.forcerange = np.array([-T, T])
def install_hipyaw_rs04():
    """Runtime form of hipyaw_rs04_meta for model roots built before Dec 14 (this process only; default on, see HIPYAW_RS04_LIMITS)."""
    import harness
    if not HIPYAW_RS04_LIMITS or getattr(harness.Robot, '_hipyaw_rs04', False): return False
    i0 = harness.Robot.__init__
    def ni(self, *a, **kw):
        i0(self, *a, **kw)
        msk = np.array([a_['joint'].endswith('hip_yaw') for a_ in self.acts])
        self.stall = np.where(msk, HIPYAW_RS04['peak_nm'], self.stall)
        self.w0 = np.where(msk, HIPYAW_RS04['rpm'] * 2 * math.pi / 60, self.w0)
        for ai in range(self.m.nu):
            jn = mujoco.mj_id2name(self.m, mujoco.mjtObj.mjOBJ_JOINT, self.m.actuator_trnid[ai, 0]) or ''
            if jn.endswith('hip_yaw'):
                T = HIPYAW_RS04['peak_nm']; self.m.actuator_ctrlrange[ai] = [-T, T]; self.m.actuator_forcerange[ai] = [-T, T]
    harness.Robot.__init__ = ni; harness.Robot._hipyaw_rs04 = True
    return True
SHOULDER_RS04 = not os.environ.get('OPT_NO_SHOULDER_RS04')   # default on (Craig 8:53 PM PT); OPT_NO_SHOULDER_RS04=1 keeps RS03
HANDCONV = os.environ.get('OPT_HANDCONV', '1') not in ('', '0')   # default on (Craig 8:53 PM PT); OPT_HANDCONV=0 restores the pre-swap mass

HIP_ROLL_GAIN = 0.55                       # six_foot_mass92 recommendation for this design (PR #65: 19/19 with only this change)
def retune_opt():
    import six_foot_retune as S
    base = S.RETUNE_BLITE
    assert 'kpg_hip_roll=0.65' in base
    return base.replace('kpg_hip_roll=0.65', 'kpg_hip_roll=%g' % HIP_ROLL_GAIN) + RETUNE_OPT_TOKENS

# Post-PR-#89 gait retune (Jaden, 2026-12-13, Craig's ask 2:41 AM PT; opt-in, RETUNE_OPT unchanged). The X12-320 shoulder pitch and
# X8-90 elbow raised the arm stall caps to 320 / 90 N.m; the harness anti-windup clamp is 50 % of stall, so the arm hold integrators
# could wind to 160 / 45 N.m and the arms pushed 278-288 N.m into the torso at the walk start (104.58 kg: 7/19 flat, 0/4 knee runs).
# Walking-mode driver torque limits (current limits on the X12 / X8 drivers; the parts are unchanged, the full rating stays available
# for manipulation) put the arm caps back at the pre-swap 120 / 60 N.m, plus RETUNE_C100's step_gain x0.90 and hip roll gain 0.65
# (env clearance 73.5 mm min on passing runs, over the 62.67 mm need). Practice sets only, MuJoCo ESTIMATES:
# 104.58 kg flat 19/19 (knee 4/4), 106.11 kg flat 17/19 (knee 4/4; fails mass_+3pct, mass_+4pct). results/six_foot_gait_pr89.json.
RETUNE_PR89_TOKENS = '+capa_shoulder_pitch=120+capa_elbow=60+P:step_gain=0.7212140482418613+kpg_hip_roll=0.65'
def retune_pr89():
    return retune_opt() + RETUNE_PR89_TOKENS

# Gait v2 for the shoulder-swap builds (Jaden, 2026-12-13, Craig's ask 3:18 AM PT; opt-in, RETUNE_OPT / RETUNE_PR89 unchanged).
# On top of RETUNE_PR89: walking-mode driver limits on the swapped shoulder roll (RS04, 120 / 40 N.m) and yaw (RS03, 60 / 20 N.m)
# at 36 / 5.5 N.m (the pre-swap caps, under both ratings; full rating kept for manipulation), stance knee_nom 30 -> 32 deg,
# step_gain 0.721214 -> 0.65, hip roll gain 0.65 -> 0.75 (later P: / kpg_ tokens override earlier ones), and the leg-crossing fix:
#   swc=M      swing-foot lateral clearance: while one foot is in the air its IK target is kept at least M (six-foot m) to the outside
#              of the stance-foot target, in the stance foot's yaw frame (controller-side targets only, no sim truth). The legs crossed
#              at the closing step, where the swing foot passed 0.20-0.24 m from the stance foot (nominal 0.26-0.31 m).
#   wfloor=0.8 the existing landing step-width floor (six_foot_retune), so the landings agree with the swing clearance.
# Practice flat 19 only, MuJoCo ESTIMATES; results/six_foot_gait_v2.json and docs/DECISIONS.md.
RETUNE_V2_TOKENS = (RETUNE_PR89_TOKENS + '+capa_shoulder_roll=36+capa_shoulder_yaw=5.5'
                    '+P:knee_nom=32+P:step_gain=0.65+kpg_hip_roll=0.75+wfloor=0.8+swc=0.30')
def retune_v2():
    return retune_opt() + '+'.join(t for t in RETUNE_V2_TOKENS.split('+') if not t.startswith('swc='))
def install_swing_clear(wmin, dz=0.002):
    """Swing-foot lateral clearance (RETUNE_V2 swc=): IK target of the higher (swing) foot kept >= wmin m outside the stance target."""
    import harness, math
    if getattr(harness.Robot, '_swc', None) is not None: harness.Robot._swc = wmin; return
    harness.Robot._swc = wmin
    ik0 = harness.Robot.ik
    def ik(self, ppos, Rp, q, tg, iters=40, *a, **kw):
        feet = [i for i, t in enumerate(tg) if t[0].endswith('_foot')]
        if len(feet) == 2 and abs(tg[feet[0]][2][2] - tg[feet[1]][2][2]) > dz:
            sw, st = feet if tg[feet[0]][2][2] > tg[feet[1]][2][2] else feet[::-1]
            psw = np.array(tg[sw][2], float); pst = np.array(tg[st][2], float); R = tg[st][3]
            yaw = math.atan2(R[1, 0], R[0, 0]) if R is not None else 0.0
            c, s_ = math.cos(yaw), math.sin(yaw); sgn = 1.0 if tg[sw][0].startswith('L') else -1.0
            lat = sgn * (-s_ * (psw[0] - pst[0]) + c * (psw[1] - pst[1]))
            if lat < harness.Robot._swc:
                off = (harness.Robot._swc - lat) * sgn; psw[0] += -s_ * off; psw[1] += c * off
                tg = list(tg); t = tg[sw]; tg[sw] = (t[0], t[1], psw, t[3]) + tuple(t[4:])
        return ik0(self, ppos, Rp, q, tg, iters, *a, **kw)
    harness.Robot.ik = ik

def build(src, out):
    os.makedirs(out + '/clrfull_L', exist_ok=True)
    spec = mujoco.MjSpec.from_file(src + '/clrfull_L/unit1_L.xml')
    meta = json.load(open(src + '/clrfull_L/unit1_L.meta.json'))
    m_before = float(sum(spec.compile().body_mass))
    led = []
    for s in 'LR':
        b = spec.body(s + '_foot'); led.append(('load_cells', s + '_foot', ITEMS['load_cells']['kg_per_foot'], tuple(float(x) for x in b.ipos)))
    led.append(('s30', 'pelvis', ITEMS['s30']['kg'], tuple(float(x) for x in spec.body('pelvis').ipos)))
    if HANDCONV: led.append(('hand_conv', 'pelvis', ITEMS['hand_conv']['kg'], (0.0, 0.0, 0.26352)))   # torso centre, as six_foot_mass92 E1
    if not os.environ.get('OPT_NO_WRISTS'):
        for s_ in 'LR': led.append(('wrists_rs00', s_ + '_forearm', ITEMS['wrists']['kg_per_side'], tuple(float(x) for x in spec.body(s_ + '_forearm').ipos)))
    if SHOULDER_RS04:
        for s in 'LR':
            b = spec.body(s + '_shoulder_pitch'); led.append(('rs04_shoulder_pitch', b.name, ITEMS['rs04_shoulder_pitch']['kg_per_side'], tuple(float(x) for x in b.ipos)))
    if not os.environ.get('OPT_NO_S66'): led.append(('s66', 'pelvis', ITEMS['s66']['kg'], POD))
    if RS04_HIPYAW:
        for s in 'LR':
            b = spec.body(s + '_hip_yaw') if any(x.name == s + '_hip_yaw' for x in spec.bodies) else spec.body('pelvis')
            led.append(('rs04_hip_yaw', b.name, ITEMS['rs04_hip_yaw']['kg_per_side'], tuple(float(x) for x in b.ipos)))
    by = {}
    for it, b, kg, p in led: by.setdefault(b, []).append((kg, p))
    for b, adds in by.items(): M92.apply_mass(spec.body(b), adds)
    if not os.environ.get('OPT_NO_WRISTS'):
        for a in meta['actuators']:
            if 'wrist' in a['joint']:
                a['stall_nm'] = 14.0; a['noload_rad_s'] = 315.0 * 2 * math.pi / 60; a['label'] = a.get('label', '') + '; wrist RS00 (optapply)'
        for act in spec.actuators:
            if 'wrist' in act.target: act.ctrlrange = np.array([-14.0, 14.0]); act.forcerange = np.array([-14.0, 14.0])
    if HIPYAW_RS04_LIMITS: hipyaw_rs04_meta(meta, spec)
    if RS04_HIPYAW:
        for a in meta['actuators']:
            if a['joint'].endswith('hip_yaw'):
                a['stall_nm'] = min(120.0, max(a['stall_nm'], 120.0)); a['label'] = a.get('label', '') + '; hip yaw RS04 fallback (optapply)'
        for act in spec.actuators:
            if act.target.endswith('hip_yaw'): act.ctrlrange = np.array([-120.0, 120.0]); act.forcerange = np.array([-120.0, 120.0])
    if SHOULDER_RS04:
        for a in meta['actuators']:
            if a['joint'].endswith('shoulder_pitch'):
                a['stall_nm'] = min(120.0, max(a['stall_nm'], 120.0)); a['label'] = a.get('label', '') + '; shoulder pitch RS04 (optapply)'
        for act in spec.actuators:
            if act.target.endswith('shoulder_pitch'): act.ctrlrange = np.array([-120.0, 120.0]); act.forcerange = np.array([-120.0, 120.0])
    if FOOT_PIVOT:
        import six_foot_pivot as PV
        led.append(('foot_pivot', 'L_foot,R_foot', 2 * (PV.PIVOT['pad_kg'] + PV.PIVOT['foot_add_kg']), None)); PV.add_pivot(spec)
    m = spec.compile(); mt = float(sum(m.body_mass))
    items = {}
    for it, b, kg, p in led: items[it] = round(items.get(it, 0.0) + kg, 4)
    meta.setdefault('six_foot_L', {})['optapply'] = dict(items_kg=items, total_kg=mt, before_kg=m_before, rs04_hip_yaw=RS04_HIPYAW, hipyaw_rs04_limits=HIPYAW_RS04_LIMITS, foot_pivot=FOOT_PIVOT, hand_converter_swap=HANDCONV, rs04_shoulder_pitch=SHOULDER_RS04)
    meta['total_mass_kg_input'] = mt
    open(out + '/clrfull_L/unit1_L.xml', 'w').write(spec.to_xml())
    json.dump(meta, open(out + '/clrfull_L/unit1_L.meta.json', 'w'), indent=1)
    return dict(out=out, before_kg=round(m_before, 4), total_kg=round(mt, 4), delta_kg=round(mt - m_before, 4), items_kg=items)

def install_opt(tokens=None):
    """Two controller knobs six_foot_retune has no token for (this process only, opt-in through RETUNE_OPT):
    kpa_<joint>=F  servo kp and kv x F on the actuators whose joint name ends with <joint> (arm joints; kpg_ covers legs only)
    ffg_<joint>=F  feed-forward torque (gravity / swing inverse dynamics) x F on those actuators
    capa_<joint>=NM driver torque (current) limit on those actuators: stall = min(part stall, NM) (walking-mode limit, RETUNE_PR89)"""
    import harness
    KPA, FFG, CAPA = {}, {}, {}
    for t in (tokens if tokens is not None else RETUNE_OPT_TOKENS).split('+'):
        if t.startswith('kpa_'): g, f = t[4:].split('='); KPA[g] = float(f)
        if t.startswith('ffg_'): g, f = t[4:].split('='); FFG[g] = float(f)
        if t.startswith('capa_'): g, f = t[5:].split('='); CAPA[g] = float(f)
    if CAPA and not getattr(harness.Robot, '_opt_capa', False):
        i1 = harness.Robot.__init__
        def nc(self, *a, **kw):
            i1(self, *a, **kw)
            for g, v in CAPA.items():
                msk = np.array([a_['joint'].endswith(g) for a_ in self.acts])
                self.stall = np.where(msk, np.minimum(self.stall, v), self.stall)
        harness.Robot.__init__ = nc; harness.Robot._opt_capa = True
    if KPA and not getattr(harness.Robot, '_opt_kpa', False):
        i0 = harness.Robot.__init__
        def ni(self, *a, **kw):
            i0(self, *a, **kw)
            for g, f in KPA.items():
                msk = np.array([a_['joint'].endswith(g) for a_ in self.acts])
                self.kp = np.where(msk, self.kp * f, self.kp); self.kv = np.where(msk, self.kv * f, self.kv)
        harness.Robot.__init__ = ni; harness.Robot._opt_kpa = True
    if FFG and not getattr(harness.Robot, '_opt_ffg', False):
        s0 = harness.Robot.step
        def step(self, q_ref, qd_ref=None, tau_ff=None):
            if tau_ff is not None:
                if not hasattr(self, '_ffm'):
                    self._ffm = np.array([next((f for g, f in FFG.items() if a_['joint'].endswith(g)), 1.0) for a_ in self.acts])
                tau_ff = np.asarray(tau_ff, float) * self._ffm
            return s0(self, q_ref, qd_ref, tau_ff)
        harness.Robot.step = step; harness.Robot._opt_ffg = True
    return dict(kpa=KPA, ffg=FFG, capa=CAPA)

def battery(out_jsonl, names=None):
    import six_foot_retune as S, six_foot_shank_taper as T
    install_opt()
    install_hipyaw_rs04()
    if not M92.NO_RS04: M92.patch_rs04(T)
    S.RETUNE_BLITE = retune_opt()            # this process only: T.battery reads S.RETUNE_BLITE at call time
    return T.battery(out_jsonl, names)

def battery_v2(out_jsonl, names=None):
    """The flat 19 practice battery with RETUNE_V2 (shoulder-swap builds, 104-110 kg; held-out refused in T.battery)."""
    import six_foot_retune as S, six_foot_shank_taper as T
    install_opt(RETUNE_V2_TOKENS)
    install_hipyaw_rs04()
    install_swing_clear(float([t for t in RETUNE_V2_TOKENS.split('+') if t.startswith('swc=')][0][4:]))
    if not M92.NO_RS04: M92.patch_rs04(T)
    S.RETUNE_BLITE = retune_v2()
    return T.battery(out_jsonl, names)

# Gait v3 (Jaden, 2026-12-13, Craig's ask 6:02 AM PT; opt-in, RETUNE_OPT / RETUNE_PR89 / RETUNE_V2 unchanged): the pick of a
# multi-parameter (1+8) evolution strategy from RETUNE_V2 over knee_nom, step_gain, hip roll gain, hip_d, wfloor and swc, every
# candidate scored on the full flat 19 practice battery at 104.58 / 106.11 / 107.64 / 107.80 / 109.26 kg (fails + negative leg-gap
# runs, then hip roll RMS over 145 N.m). One setting for every mass (no mass gating). MuJoCo ESTIMATES; results/six_foot_gait_v3.json.
RETUNE_V3_TOKENS = (RETUNE_PR89_TOKENS + '+capa_shoulder_roll=36+capa_shoulder_yaw=5.5'
                    '+P:knee_nom=32.8247+P:step_gain=0.65+kpg_hip_roll=0.7637+P:hip_d=0.178+wfloor=0.8+swc=0.3')
def retune_v3():
    return retune_opt() + '+'.join(t for t in RETUNE_V3_TOKENS.split('+') if not t.startswith('swc='))
def battery_v3(out_jsonl, names=None):
    """The flat 19 practice battery with RETUNE_V3 (held-out refused in T.battery)."""
    import six_foot_retune as S, six_foot_shank_taper as T
    install_opt(RETUNE_V3_TOKENS)
    install_hipyaw_rs04()
    install_swing_clear(float([t for t in RETUNE_V3_TOKENS.split('+') if t.startswith('swc=')][0][4:]))
    if not M92.NO_RS04: M92.patch_rs04(T)
    S.RETUNE_BLITE = retune_v3()
    return T.battery(out_jsonl, names)

def battery_pr89(out_jsonl, names=None):
    """The flat 19 practice battery with RETUNE_PR89 (post-PR-#89 arm drivers at walking-mode limits; held-out refused in T.battery)."""
    import six_foot_retune as S, six_foot_shank_taper as T
    install_opt(RETUNE_PR89_TOKENS)
    install_hipyaw_rs04()
    if not M92.NO_RS04: M92.patch_rs04(T)
    S.RETUNE_BLITE = retune_pr89()
    return T.battery(out_jsonl, names)

TORSO_ACTS = ('hip_yaw', 'shoulder_pitch', 'shoulder_roll', 'neck')
def rs03_rows(rows):
    A = {}
    for r in rows:
        if not r['strict']: continue
        for a, v in r['loads']['actuators'].items():
            if any(x in a for x in ('hip_yaw', 'shoulder_pitch', 'girdle_prot')): A.setdefault(a, []).append(v['rms_tau'])
    return {a: dict(rms_mean=round(float(np.mean(v)), 2), rms_max=round(float(max(v)), 2), rated_nm=RS03_RATED_NM,
                    within_rating=bool(max(v) <= RS03_RATED_NM)) for a, v in A.items()}

def thermal(bat_jsonl):
    import six_foot_shank_taper as T
    rows = [json.loads(l) for l in open(bat_jsonl)]; st = [r for r in rows if r['strict']] or rows
    rms = {}
    for r in st:
        for a, v in r['loads']['actuators'].items():
            if any(x in a for x in TORSO_ACTS): rms.setdefault(a, []).append(v['rms_tau'])
    walk_rms = {a: float(np.mean(v)) for a, v in rms.items()}
    out = dict(walk_rms={a: round(v, 2) for a, v in walk_rms.items()})
    for nm, walking in (('walk', True), ('stand', False)):
        h = T.torso_heat(walk_rms if walking else {a: 0.0 for a in walk_rms}, walking)
        q = h['base_W']        # PR #59 / section 11 convention: the PCM estimate is on the base torso heat (actuator copper is reported, not added)
        out[nm + '_heat'] = h; out[nm + '_old_base_W'] = round(h['base_W'] + (32 * 12 * 0.05 - 32 * 12 * 0.030) + (32 * 12 * 0.05 / 0.87 - 32 * 12 * 0.05) - (32 * 12 * 0.030 / 0.87 - 32 * 12 * 0.030), 1); out[nm + '_pcm'] = {str(c): T.pcm_need(q, c) for c in (25.0, 30.0, 35.0)}
    return out

if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'build': print(json.dumps(build(sys.argv[2], sys.argv[3]), indent=1))
    elif c == 'verify':
        for x in GN.verify(sys.argv[2], sys.argv[3], sys.argv[4]): print('PASS' if x['ok'] else 'FAIL', x['check'], '|', x['detail'])
    elif c == 'stand': M92.stand(sys.argv[2])
    elif c == 'battery': battery(sys.argv[2], sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] else None)
    elif c == 'battery_pr89': battery_pr89(sys.argv[2], sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] else None)
    elif c == 'battery_v2': battery_v2(sys.argv[2], sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] else None)
    elif c == 'battery_v3': battery_v3(sys.argv[2], sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] else None)
    elif c == 'thermal': print(json.dumps(thermal(sys.argv[2]), indent=1))
