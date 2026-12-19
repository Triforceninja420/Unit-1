# Unit-1 kung fu zero-fall / clean-execution harness + whole-body balance controller on the FICTIONAL ceiling hardware
# (Jaden, 2026-12-15, Craig on the voice call Dec 15 1:06 AM PT; spec: zerofall_harness/SPEC.md criteria C1-C10). LOCAL ONLY. MuJoCo ESTIMATES.
# OPT-IN: a new harness and controller; nothing in the walking stack or its results changes.
# Hardware (fictional ceiling, ceiling doc section 3): one box sole per foot 0.40 x 0.22 m (mu 2.0, torsional 0.2), joint ranges removed,
#   ideal torque motors clipped by the controller at the ceiling peaks (C6 table), and a yaw pivot under each sole (the sole plate turns on a
#   bearing about the vertical axis through the sole centre, 0.115 m ahead of the ankle; 2.0 N.m drag, spring-locked pin = joint equality,
#   62 N.m brake). FICTIONAL-CEILING ASSUMPTION: the pivot carries the whole ceiling sole, not the 90 mm tread of
#   docs/sim/FOOT_PIVOT_SPEC_2026-12-14.md; +0.98 kg per foot as in the spec.
# Controller (balance-rework phase 2-4 prototype): whole-body inverse dynamics every 2 ms on a NOMINAL model (the plant carries the
#   perturbation; the controller does not know it): weighted least squares over joint accelerations and contact wrenches with hard
#   contact and floating-base (and free-pivot) dynamics equalities, and an active set for unilateral contact, CoP-inside-sole (15 mm margin)
#   and friction (0.8) limits; tasks = joint tracking, COM, torso tilt, swing-foot placement, spin yaw rate. No pass rule is touched.
# Battery: the 19 practice perturbation names (eval_sets8 ROBUST + TUNE names, as kfo.py); held-out sets are never imported or run.
import os, sys, json, math, time
for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(_v, '1')
import numpy as np, mujoco

MODELS = {'m104': '/workspace/unit1-sims-2026-12-13_out/m6_pr89_actuators', 'm106': '/workspace/unit1-night-2026-12-13_out/gait/models/m106_lump',
          'm107mc': '/workspace/unit1-night-2026-12-13_out/mass/models/m107_masscut', 'm107': '/workspace/unit1-night-2026-12-13_out/gait/models/m107_roll',
          'm109': '/workspace/unit1-night-2026-12-13_out/gait/models/m109_rollyaw'}
MASS = {'m104': 104.58, 'm106': 106.11, 'm107mc': 107.64, 'm107': 107.80, 'm109': 109.26}
RUNS = [('seed0', {}), ('seed1', dict(seed=1)), ('seed2', dict(seed=2)), ('seed3', dict(seed=3)), ('seed4', dict(seed=4)), ('knee_x0.99', dict(k=0.99)),
        ('knee_x1.01', dict(k=1.01)), ('friction_x0.7', dict(mu=0.7)), ('mass_+3pct', dict(dm=0.03)), ('seed7', dict(seed=7)), ('seed8', dict(seed=8)),
        ('seed9', dict(seed=9)), ('mass_+4pct', dict(dm=0.04)), ('mass_+6pct', dict(dm=0.06)), ('friction_x0.65', dict(mu=0.65)),
        ('friction_x0.55', dict(mu=0.55)), ('knee_x0.985', dict(k=0.985)), ('knee_x1.015', dict(k=1.015)),
        ('seed10_mass_+2pct_friction_x0.75', dict(seed=10, dm=0.02, mu=0.75)),
        ('seed11', dict(seed=11))]   # 20th practice perturbation (Craig, Dec 17 5:01 PM PT: 20/20 per weight, 100/100 per form); disjoint from every held-out set
HL, HW = 0.20, 0.11
DT = 0.001; CDT = float(os.environ.get('KF_CDT', '0.001'))
CACHE = os.environ.get('KF_CACHE', '/workspace/unit1-kungfu-2026-12-15/models')
# C6: ceiling peak / continuous (RMS) N.m and speed rad/s, WITH the 1.25x margin (ceiling doc section 3); None = no speed figure
CEIL = {'hip_yaw': (567, 205, 6.5), 'hip_roll': (662, 210, 6.6), 'hip_pitch': (725, 177, 10.3), 'knee': (699, 252, 20.8),
        'ankle_pitch': (844, 317, 6.8), 'ankle_roll': (652, 203, None), 'shoulder_pitch': (500, 185, 7.9), 'shoulder_roll': (259, 73, None),
        'shoulder_yaw': (84.5, 14, None), 'elbow': (469, 128, 31.0), 'wrist_flex': (17, 4.1, None), 'wrist_dev': (17, 4.1, None),
        'girdle_elev': (152.6, 19.3, 1.30), 'girdle_prot': (123.1, 12.6, 1.16)}
# Kung fu shoulder yaw and girdle rows (Craig approved Dec 16; 1.25x the worst PEAK demand, Dec 17 scratch sizing, re-measure on Friday):
# shoulder yaw peak 67.6 N.m (row 84.5; continuous 14 kept); girdle elevation 122.1 / 15.4 N.m at 1.04 rad/s (row 152.6 / 19.3, 1.30 rad/s);
# girdle protraction 98.5 / 10.1 N.m at 0.93 rad/s (row 123.1 / 12.6, 1.16 rad/s). Was: shoulder yaw 35 / 14 (manipulation), girdle 150 N.m ESTIMATE cap.
GIRDLE_CAP = 150.0
PIV_DRAG, PIV_BRAKE = 2.0, 62.0
ARM_FLOOR = float(os.environ.get('KF_ARM', '0.02'))

# ----------------------------------------------------------------------------------------------------- compliant 2 mm Dragon Skin 10 skin
# Craig (voice, Dec 17 2026, 5:23 PM PT): the silicone skin must be compliant in the kung fu scoring runs, not only mass.
# Mass: the base models m104-m109 already carry the skin mass (full silicone body fill 4.3803 kg + silicone foot skin x2 0.071 kg
#   = 4.451 kg, meta body_skin / foot_pads / walk_mode.added_kg); nothing here changes a mass.
# Sole: compliant contact on L/R _ceil_sole (build()), repo pad model of walk_mode_model.py, 2 mm Dragon Skin 10.
# Joint stretch: the base XML already has *_skin fixed tendons (sleeve springs at the standing pose), but with the small-L full-fill
#   sleeve values scaled by dynamic similarity (x k^4 x rho = x 15.15), i.e. a thicker sleeve than the adopted 2 mm skin. They are
#   reset here to a 2 mm Dragon Skin 10 sleeve with the walk_mode_model.py formula (ESTIMATE):
#     bending k = E pi r^2 t / 2, torsion k = (E / 3) pi r^2 t, damping c = silicone_eta k / (2 pi 1.5 Hz),
#     E = skin_E_mpa 0.2 MPa, eta = 0.1, t = 2 mm; r = meta body_skin joint radius (small-L) x k = 1830/584.
#   Sleeve convention kept from the repo (Craig 7:21 AM PT): hips and knees pleated (x pleat_k_frac 0.1), ankle sleeves slack after
#   the D9 redraw (x ankle_sleeve_k_frac 0.0, so ankle stretch stays 0), shoulders and elbows tight. Shoulder yaw gets a tight
#   torsion sleeve on the upper-arm radius (not in SKIN_JOINTS; ESTIMATE). No waist joint exists in this model.
# Toes: the toe joints and their toe silicone springs stay removed (RIG above): the earlier harness found the near-massless toe
#   links destabilised the 2 ms torque loop, Model() zeroes every joint stiffness, and the controller models contacts only on the
#   sole plates. Not re-tested (configuration only, no sim run). The toe zone of the sole gets the same compliant 2 mm contact.
SKIN_T_M = 0.002            # 2 mm Dragon Skin 10 (docs/overview/FULLSIZE_MASS_BUDGET.md, adopted 2026-12-12)
SKIN_E_SOLE = 0.4e6         # walk_mode_model EST silicone_E_mpa
SKIN_E_STRETCH = 0.2e6      # walk_mode_model EST skin_E_mpa
SKIN_ETA = 0.1              # walk_mode_model EST silicone_eta
SKIN_ALPHA = 8.0            # walk_mode_model pad_alpha
SKIN_SOLE_ZETA = 1.0        # walk_mode_model pad_zeta
SKIN_SOLE_K = SKIN_E_SOLE * (2 * HL) * (2 * HW) / SKIN_T_M
SKIN_SOLE_TC = SKIN_ALPHA / math.sqrt(SKIN_SOLE_K)
SKIN_SIX_K = 1830.0 / 584.0
SKIN_R_SMALL_MM = {'thigh': 28.8, 'shank': 24.3, 'ankle': 25.1, 'upper_arm': 24.7, 'forearm': 24.1}   # meta body_skin.joints r_mm
SKIN_JOINTS = {'hip_pitch': ('thigh', 'bend', 0.1), 'hip_roll': ('thigh', 'bend', 0.1), 'hip_yaw': ('thigh', 'twist', 0.1),
               'knee': ('shank', 'bend', 0.1), 'ankle_pitch': ('ankle', 'bend', 0.0), 'ankle_roll': ('ankle', 'bend', 0.0),
               'shoulder_pitch': ('upper_arm', 'bend', 1.0), 'shoulder_roll': ('upper_arm', 'bend', 1.0),
               'shoulder_yaw': ('upper_arm', 'twist', 1.0), 'elbow': ('forearm', 'bend', 1.0)}

def skin_sleeve(jj):
    stem, kind, frac = SKIN_JOINTS[jj]; r = SKIN_R_SMALL_MM[stem] / 1000.0 * SKIN_SIX_K
    k = (SKIN_E_STRETCH * math.pi * r ** 2 * SKIN_T_M / 2) if kind == 'bend' else (SKIN_E_STRETCH / 3 * math.pi * r ** 2 * SKIN_T_M)
    k *= frac; return k, SKIN_ETA * k / (2 * math.pi * 1.5)

def skin_body_stretch(spec):
    have = {t.name: t for t in spec.tendons}
    for side in 'LR':
        for jj in SKIN_JOINTS:
            jn = side + '_' + jj; tn = jn + '_skin'
            if not any(j.name == jn for j in spec.joints): continue
            k, c = skin_sleeve(jj)
            t = have.get(tn)
            if t is None:
                t = spec.add_tendon(); t.name = tn; t.wrap_joint(jn, 1.0)
            t.stiffness = [k, 0.0, 0.0]; t.damping = [c, 0.0, 0.0]

def build(mk):
    os.makedirs(CACHE, exist_ok=True)
    # self-collision cache name *_kfpiv2_skin_sc.xml (default); KF_SELF_COLLIDE=0 keeps the earlier *_kfpiv2_skin.xml build (no self-collision)
    out = '%s/%s_kfpiv2_skin%s.xml' % (CACHE, mk, '_sc' if SELF_COLLIDE else '')
    if os.path.exists(out): return out
    src = MODELS[mk] + '/clrfull_L/unit1_L.xml'
    spec = mujoco.MjSpec.from_file(src); m0 = spec.compile()
    gi = mujoco.mj_name2id(m0, mujoco.mjtObj.mjOBJ_GEOM, 'L_foot_col0'); bz = float(m0.geom_pos[gi][2] - m0.geom_size[gi][2])
    cx = float(m0.geom_pos[gi][0]); cy = float(m0.geom_pos[gi][1])
    for b in spec.bodies:
        if b.name.endswith('_foot') or '_toe' in b.name:
            for g in b.geoms: g.contype = 0; g.conaffinity = 0
    for s in 'LR':
        fb = spec.body(s + '_foot'); fb.mass = fb.mass + 0.49
        pb = fb.add_body(); pb.name = s + '_plate'; pb.pos = [cx + 0.03, cy, bz]
        pb.explicitinertial = True; pb.mass = 0.49; pb.inertia = [0.002, 0.007, 0.008]; pb.ipos = [0, 0, 0.0075]
        j = pb.add_joint(); j.name = s + '_pivot'; j.type = mujoco.mjtJoint.mjJNT_HINGE; j.axis = [0, 0, 1]; j.frictionloss = PIV_DRAG; j.armature = 0.005
        g = pb.add_geom(); g.name = s + '_ceil_sole'; g.type = mujoco.mjtGeom.mjGEOM_BOX; g.size = [HL, HW, 0.0075]; g.pos = [0, 0, 0.0075]
        g.condim = 6; g.friction = [2.0, 0.2, 0.002]; g.contype = 1; g.conaffinity = 1; g.mass = 0.0; g.rgba = [0.3, 0.3, 0.3, 1]
        # compliant 2 mm Dragon Skin 10 sole (Craig, Dec 17 5:23 PM PT): the repo pad contact model of walk_mode_model.py
        # (K = E A / t, E = silicone_E_mpa 0.4 MPa compressive ESTIMATE; solref timeconst = pad_alpha 8 / sqrt(K), dampratio = pad_zeta 1.0;
        # solimp left at the MuJoCo default, as walk_mode_model.py does). A = ceiling sole 0.40 x 0.22 m = 0.088 m2, t = 2 mm:
        # K = 1.76e7 N/m, timeconst 0.001907 s. priority 1 so the sole (not the floor, solref 0.0354 s) sets the contact.
        g.solref = [SKIN_SOLE_TC, SKIN_SOLE_ZETA]; g.priority = 1
        e = spec.add_equality(); e.name = s + '_pivot_lock'; e.type = mujoco.mjtEq.mjEQ_JOINT; e.name1 = s + '_pivot'; e.active = True
    # toes, forearm rolls and wrists held rigid (not used by the forms; their near-massless links destabilised the 2 ms torque loop)
    RIG = ('_toe', 'forearm_roll', 'wrist_flex', 'wrist_dev')
    for act in list(spec.actuators):
        if any(x in act.target for x in RIG): spec.delete(act)
    for tdn in list(spec.tendons):
        pass
    for j in list(spec.joints):
        if any(x in j.name for x in RIG): spec.delete(j)
    for j in spec.joints:
        if j.type == mujoco.mjtJoint.mjJNT_HINGE: j.limited = mujoco.mjtLimited.mjLIMITED_FALSE
    skin_body_stretch(spec)   # 2 mm Dragon Skin 10 joint sleeve stretch resistance (see below)
    if SELF_COLLIDE: self_collision(spec)   # body-to-body self-collision (see below)
    open(out, 'w').write(spec.to_xml())
    json.dump(json.load(open(MODELS[mk] + '/clrfull_L/unit1_L.meta.json')), open(out.replace('.xml', '.meta.json'), 'w'))
    return out

# ----------------------------------------------------------------------------------------------------- body-to-body self-collision
# Craig (voice, Dec 17 2026, about 5:36 PM PT): wire self-collision into the kung fu harness (configuration only, no sim run).
# The base models give body collision geoms contype 2 / conaffinity 1 and the floor contype 1 / conaffinity 2, so body geoms hit the
# floor but pass through each other. Here every body collision geom (contype 2) gets conaffinity 3: it still hits the floor (bit 1) and
# now also hits other body geoms (bit 2). The ceiling soles keep contype 1 / conaffinity 1, so a sole still hits the floor and every
# body geom (2 & 1), e.g. the other foot, a hand or a shank.
# Contact exclusions: every parent-child body pair, plus the adjacent joint / socket pairs that touch at rest but are joined through
# bodies without collision geoms (checked with a static mj_forward, no stepping):
#   pelvis - L/R thigh (hip socket; touching at qpos0, 3 mm overlap in stance, deeper in hip flexion),
#   pelvis - L/R upper_arm (shoulder socket, 0.9 mm overlap at rest), L/R forearm - L/R hand (wrist, touching).
# The source excludes (pelvis - L/R shoulder_pitch, neck - head) are kept. Limb-to-limb and limb-to-torso pairs are NOT excluded.
# Skin: body collision geoms get the 2 mm Dragon Skin 10 pad contact of the sole (solref SKIN_SOLE_TC / 1.0). Limb-to-limb contacts then
# use the skin solref; body-to-floor contacts (equal priority) average it with the floor solref 0.0354 s, i.e. about 0.0187 s.
# FINDING (static check, Dec 17): with the arms hanging straight down (the start pose of every form, shoulder roll 0) the arm boxes
# overlap the same-side leg: forearm - thigh about 79 mm, hand - shank about 65-69 mm, hand - thigh about 22 mm, and the forearm
# grazes the pelvis by 0.9 mm. These are real limb overlaps of the collision boxes, so they are left active. They clear at about
# 0.2 rad (11 deg) outward shoulder roll. Friday must check this before trusting scores (start-pose arm clearance or arm path).
SELF_COLLIDE = os.environ.get('KF_SELF_COLLIDE', '1') == '1'
START_SHOULDER_ROLL = math.radians(float(os.environ.get('KF_START_ROLL_DEG', '11.0')))   # 11 deg = 0.1920 rad; KF_START_ROLL_DEG=0 restores arms straight down
SELF_ADJACENT = [('pelvis', 'L_thigh'), ('pelvis', 'R_thigh'), ('pelvis', 'L_upper_arm'), ('pelvis', 'R_upper_arm'),
                 ('L_forearm', 'L_hand'), ('R_forearm', 'R_hand')]

def self_collision(spec):
    for g in spec.geoms:
        if g.contype == 2:
            g.conaffinity = 3
            g.solref = [SKIN_SOLE_TC, SKIN_SOLE_ZETA]
    have = {frozenset((e.bodyname1, e.bodyname2)) for e in spec.excludes}
    names = {b.name for b in spec.bodies}
    pairs = [(b.parent.name, b.name) for b in spec.bodies if b.parent is not None and b.parent.name and b.parent.name != 'world' and b.name]
    pairs += [p for p in SELF_ADJACENT if p[0] in names and p[1] in names]
    for b1, b2 in pairs:
        if frozenset((b1, b2)) in have: continue
        e = spec.add_exclude(); e.bodyname1 = b1; e.bodyname2 = b2; have.add(frozenset((b1, b2)))

# ----------------------------------------------------------------------------------------------------- torque-speed envelope
# Dec 17 audit (configuration only): the ceiling actuators were ideal torque sources clipped at the peak only. Each actuator now also
# follows a linear torque-speed (back-EMF) envelope on the fictional ceiling curves: motoring torque available =
#   tau_peak * max(0, 1 - |dq| / w_noload), braking torque (against the motion) stays at tau_peak. Applied to the plant command and
#   inside the controller's torque-cap rows. Joints with no ceiling speed row (None) keep the peak-only clip.
# Knee: the ceiling knee row 20.8 rad/s stays the scoring hardware; KF_KNEE_WN=33 selects the 1.35 m/s normal-walk custom knee
#   (about 315 rpm, 699 / 252 N.m, ceiling doc section 3.1.1). KF_TSENV=0 turns the envelope off (old ideal torque).
TSENV = os.environ.get('KF_TSENV', '1') == '1'
KNEE_WN = os.environ.get('KF_KNEE_WN')
def ts_speed(name):
    if name.endswith('knee') and KNEE_WN: return float(KNEE_WN)
    for g in sorted(CEIL, key=len, reverse=True):
        if name.endswith(g): return CEIL[g][2]
    return None

class Model:
    """One compiled model + indices (plant or the controller's nominal copy)."""
    def __init__(self, mk, pv=None):
        pv = pv or {}
        xml = build(mk); self.m = m = mujoco.MjModel.from_xml_path(xml); self.d = mujoco.MjData(m)
        meta = json.load(open(xml.replace('.xml', '.meta.json')))
        self.anames = [mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, m.actuator_trnid[a, 0]) for a in range(m.nu)]
        self.aidx = {n: i for i, n in enumerate(self.anames)}
        self.jq = np.array([m.jnt_qposadr[m.actuator_trnid[a, 0]] for a in range(m.nu)]); self.jv = np.array([m.jnt_dofadr[m.actuator_trnid[a, 0]] for a in range(m.nu)])
        self.piv_q = {s: m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, s + '_pivot')] for s in 'LR'}
        self.piv_v = {s: m.jnt_dofadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, s + '_pivot')] for s in 'LR'}
        self.eq = {s: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_EQUALITY, s + '_pivot_lock') for s in 'LR'}
        for e_ in self.eq.values(): m.eq_solref[e_] = [float(os.environ.get('KF_EQTC', '0.002')), 1.0]; m.eq_solimp[e_, :3] = [0.99, 0.999, 0.001]   # stiff pivot lock (the default 0.02 s soft lock let the stance plate twist under SS loads)
        self.plate = {s: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, s + '_plate') for s in 'LR'}
        self.sole = {s: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, s + '_ceil_sole') for s in 'LR'}
        self.pelvis = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, 'pelvis')
        st = meta['stance']; self.q0 = np.zeros(m.nu)
        for s in 'LR':
            self.q0[self.aidx[s + '_hip_pitch']] = st['q_hip']; self.q0[self.aidx[s + '_knee']] = st['q_knee']; self.q0[self.aidx[s + '_ankle_pitch']] = st['q_ankle']
        # start pose: 11 deg outward shoulder roll on both sides (Craig approved, voice Dec 17 5:44 PM PT), so the hanging arms clear the legs
        # with self-collision on. Outward = +L / -R shoulder roll (checked statically). Keyframe shoulder-roll values are offsets from this pose.
        self.q0[self.aidx['L_shoulder_roll']] = START_SHOULDER_ROLL; self.q0[self.aidx['R_shoulder_roll']] = -START_SHOULDER_ROLL
        m.dof_damping[self.jv] = 0.0; m.jnt_stiffness[:] = 0.0; m.jnt_limited[:] = 0
        m.actuator_ctrllimited[:] = 0; m.actuator_forcelimited[:] = 0
        for a in range(m.nu):
            m.actuator_gaintype[a] = mujoco.mjtGain.mjGAIN_FIXED; m.actuator_biastype[a] = mujoco.mjtBias.mjBIAS_NONE
            m.actuator_gainprm[a, :] = 0; m.actuator_gainprm[a, 0] = 1.0; m.actuator_biasprm[a, :] = 0
        m.actuator_gear[:, 0] = 1.0
        if 'mu' in pv: m.geom_friction[:, 0] *= pv['mu']
        if 'k' in pv:
            for s in 'LR': m.actuator_gainprm[self.aidx[s + '_knee'], 0] = pv['k']   # knee torque constant error
        if 'dm' in pv:
            m.body_mass[self.pelvis] += pv['dm'] * float(m.body_subtreemass[1])
        mujoco.mj_setConst(m, self.d)
        # reflected rotor inertia floor (geared actuators): the toe / wrist links are nearly massless in the model (M_ii down to 2e-5)
        self.d.qpos[3] = 1.0; mujoco.mj_forward(m, self.d); Mf = np.zeros((m.nv, m.nv)); mujoco.mj_fullM(m, self.d, Mf)
        for dv in self.jv:
            if Mf[dv, dv] < ARM_FLOOR: m.dof_armature[dv] += ARM_FLOOR
        self.mass = float(m.body_subtreemass[1])
        self.cap = np.array([CEIL[max((g for g in CEIL if n.endswith(g)), key=len)][0] if any(n.endswith(g) for g in CEIL) else GIRDLE_CAP for n in self.anames])   # longest suffix match (girdle rows); neck: 150 N.m ESTIMATE
        self.wn = np.array([ts_speed(n) or np.inf for n in self.anames], float)   # no-load speed per actuator (inf = no speed row)
        self.floor = 0
    def place(self, qa, base_xy=(0, 0)):
        m, d = self.m, self.d; mujoco.mj_resetData(m, d); d.qpos[3] = 1.0; d.qpos[0:2] = base_xy
        d.qpos[self.jq] = qa; mujoco.mj_forward(m, d)
        zmin = min(self.plate_corners(s)[:, 2].min() for s in 'LR')
        d.qpos[2] -= zmin - 0.0003; mujoco.mj_forward(m, d)
    def plate_corners(self, s):
        d = self.d; b = self.plate[s]; R = d.xmat[b].reshape(3, 3); p = d.xpos[b]
        return np.array([p + R @ np.array([sx * HL, sy * HW, 0.0]) for sx in (-1, 1) for sy in (-1, 1)])

# ----------------------------------------------------------------------------------------------------- moves
def S(**k): return k
def keyframes_blend(kf, t, idx, q0):
    q = q0.copy()
    if t >= kf[-1][0]: t = kf[-1][0]
    for i in range(len(kf) - 1):
        (ta, a), (tb, b) = kf[i], kf[i + 1]
        if ta <= t <= tb:
            s = 0.5 - 0.5 * math.cos(math.pi * (t - ta) / max(tb - ta, 1e-9))
            for k in set(a) | set(b):
                va, vb = a.get(k, 0.0), b.get(k, 0.0); q[idx[k]] = q0[idx[k]] + va + s * (vb - va)
            return q
    return q

def move_def(mv):
    """Joint keyframes (offsets from stance), support schedule, strikes. Strike timing and keyframes as kfo.py (full speed, TS 1)."""
    sh = float(os.environ.get('KF_SH', '1.5'))   # single-support start; the COM shift ramp runs over [0, sh - 0.3]
    if mv == 'stand':
        return dict(kf=[(0, S()), (5.0, S())], T=5.0, strikes=[], ss=None)
    # ---- added vocabulary (Dec 15): stances, blocks and basic strikes from a fixed-feet horse stance (no stepping planner yet).
    # Reference timings are ESTIMATES of brisk human execution (uncited): block 0.40 s out (ceiling shoulder speed 7.9 rad/s) / 0.45 s back, single straight punch 0.15 s.
    H = dict(L_knee=0.75, R_knee=0.75, L_hip_pitch=-0.42, R_hip_pitch=-0.42, L_ankle_pitch=-0.33, R_ankle_pitch=-0.33)
    GU = dict(L_shoulder_pitch=-0.9, R_shoulder_pitch=-0.9, L_elbow=-1.9, R_elbow=-1.9)
    if mv == 'horse_stance':
        kf = [(0, S()), (1.0, dict(H)), (4.0, dict(H)), (5.0, S()), (7.0, S())]
        return dict(kf=kf, T=kf[-1][0], strikes=[], ss=None)
    if mv == 'crane_stance':
        lu = float(os.environ.get('KF_CRLIFT', '0.6')); cr_roll = float(os.environ.get('KF_CRROLL', '-0.25'))   # lifted-leg hip roll (keeps the lifted foot clear of the stance foot)   # knee-lift time (a stance form: no strike timing)
        kf = [(0, S()), (sh, S()), (sh + lu, S(R_hip_pitch=-1.3, R_knee=1.6, R_ankle_pitch=0.3, R_hip_roll=cr_roll)), (sh + lu + 2.0, S(R_hip_pitch=-1.3, R_knee=1.6, R_ankle_pitch=0.3, R_hip_roll=cr_roll)), (sh + 2 * lu + 2.0, S()), (sh + 2 * lu + 4.0, S())]
        return dict(kf=kf, T=kf[-1][0], strikes=[], ss=(sh, sh + 2 * lu + 2.0))
    if mv in ('rising_block', 'inward_block', 'low_block', 'straight_punch'):
        base = dict(H, **GU); kf = [(0, S()), (1.0, dict(base))]
        if mv == 'rising_block': e = dict(base, R_shoulder_pitch=-2.6, R_shoulder_roll=-0.3, R_elbow=-1.3); dt_ = float(os.environ.get('KF_RB_DT', '0.40')); strikes = []
        if mv == 'inward_block': e = dict(base, R_shoulder_pitch=-1.4, R_shoulder_yaw=0.0, R_shoulder_roll=0.35, R_elbow=-1.6); dt_ = 0.40; strikes = []
        if mv == 'low_block': e = dict(base, R_shoulder_pitch=-0.4, R_shoulder_roll=-0.15, R_elbow=-0.2); dt_ = 0.40; strikes = []
        if mv == 'straight_punch': e = dict(base, R_shoulder_pitch=-1.55, R_elbow=-0.1); dt_ = 0.15; strikes = [dict(t=1.5 + dt_, body='R_hand', J=20.0, kind='punch')]
        kf += [(1.5, dict(base)), (1.5 + dt_, e), (1.5 + dt_ + 0.15, e), (1.5 + dt_ + 0.45, dict(base)), (3.0, dict(base)), (4.0, S()), (6.0, S())]
        return dict(kf=kf, T=kf[-1][0], strikes=strikes, ss=None, form_check=dict(t=1.5 + dt_, body='R_hand') if not strikes else None)
    if mv == 'punch_combo':
        G = dict(L_shoulder_pitch=-1.2, R_shoulder_pitch=-1.2, L_elbow=-2.0, R_elbow=-2.0, L_knee=0.3, R_knee=0.3, L_hip_pitch=-0.15, R_hip_pitch=-0.15, L_ankle_pitch=-0.15, R_ankle_pitch=-0.15)
        tp = float(os.environ.get('KF_PC_PREP', '0.4')); kf = [(0, S()), (tp, dict(G))]; t = tp; strikes = []   # guard-up prep (diagnostic knob; default unchanged)
        for i in range(4):
            s = 'RL'[i % 2]; e = dict(G); e[s + '_shoulder_pitch'] = -1.55; e[s + '_elbow'] = -0.1
            tw = float(os.environ.get('KF_PC_TWIST', '0.25')); e['L_hip_yaw'] = e['R_hip_yaw'] = (tw if s == 'R' else -tw)
            kf += [(t + 0.5 - 0.12 - 0.18, dict(G)), (t + 0.5 - 0.18, e), (t + 0.5, dict(G))]; strikes.append(dict(t=t + 0.5 - 0.18, body=s + '_hand', J=20.0, kind='punch')); t += 0.5
        kf += [(t + 0.4, S()), (t + 2.6, S())]
        return dict(kf=kf, T=kf[-1][0], strikes=strikes, ss=None)
    if mv == 'roundhouse':
        kf = [(0, S()), (sh, S()), (sh + 0.35, S(R_hip_pitch=-1.2, R_knee=2.0, R_hip_roll=-1.2, R_hip_yaw=-0.5, L_hip_yaw=0.6)),
              (sh + 0.5, S(R_hip_pitch=-1.2, R_knee=2.0, R_hip_roll=-1.4, R_hip_yaw=-0.6, L_hip_yaw=0.7)),
              (sh + 0.69, S(R_hip_pitch=-1.2, R_knee=0.2, R_hip_roll=-1.4, R_hip_yaw=-0.6, L_hip_yaw=0.7)),
              (sh + 0.95, S(R_hip_pitch=-1.1, R_knee=2.0, R_hip_roll=-1.1, R_hip_yaw=-0.4, L_hip_yaw=0.5)), (sh + 1.45, S()), (sh + 1.45 + 2.6, S())]
        return dict(kf=kf, T=kf[-1][0], strikes=[dict(t=sh + 0.69, body='R_foot', J=40.0, kind='kick')], ss=(sh, sh + 1.45))
    if mv == 'low_sweep':
        A = dict(L_knee=0.9, L_hip_pitch=-0.55, L_ankle_pitch=-0.4)
        kf = [(0, S()), (sh, dict(A)), (sh + 0.5, dict(A, R_hip_roll=-1.25, R_knee=0.1, R_hip_pitch=-0.4, L_hip_yaw=-0.7)),
              (sh + 1.0, dict(A, R_hip_roll=-1.25, R_knee=0.1, R_hip_pitch=-0.4, L_hip_yaw=0.7)), (sh + 1.6, S()), (sh + 1.6 + 2.6, S())]
        return dict(kf=kf, T=kf[-1][0], strikes=[dict(t=sh + 0.9, body='R_foot', J=40.0, kind='sweep')], ss=(sh + 0.1, sh + 1.6))
    if mv == 'spinning_heel_kick':
        # pivot path (Craig okayed, Dec 15): COM onto the L sole with the R foot down, then a 0.30 s two-feet wind-up (R foot pushes,
        # L pivot free, arms counter-swing), R foot lifts and the robot turns free on the L pivot; 360 deg in 1.0 s from wind-up start
        # (full speed, as the reference), strike at the reference time sh + 0.85; R foot back down and the pivot brakes/relocks.
        ts = sh + 0.1
        kf = [(0, S()), (ts - 0.4, S(L_shoulder_roll=0.4, R_shoulder_roll=-0.4, L_hip_yaw=-0.35, R_hip_yaw=-0.35)), (ts, S(L_shoulder_roll=0.4, R_shoulder_roll=-0.4, L_hip_yaw=-0.35, R_hip_yaw=-0.35)),
              (ts + 0.3, S()), (ts + 0.5, S(R_hip_pitch=-0.5, R_knee=0.8, R_hip_roll=-0.9)),
              (sh + 0.8, S(R_hip_pitch=-0.6, R_knee=0.1, R_hip_roll=-1.45)), (sh + 0.9, S(R_hip_pitch=-0.6, R_knee=0.1, R_hip_roll=-1.45)),
              (sh + 1.3, S(R_hip_pitch=-0.4, R_knee=0.8, R_hip_roll=-0.6)), (sh + 1.7, S()), (sh + 1.7 + 2.6, S())]
        return dict(kf=kf, T=kf[-1][0], strikes=[dict(t=sh + 0.85, body='R_foot', J=40.0, kind='kick')], ss=(ts + 0.3, sh + 1.7),
                    spin=dict(t0=ts, push=0.3, T=1.0, wind=-0.35))
    if mv == 'jump_kick':
        c = 1.2; pt = 0.22; t0 = 0.8
        C = dict(L_hip_pitch=-0.6 * c, R_hip_pitch=-0.6 * c, L_knee=c, R_knee=c, L_ankle_pitch=-0.4 * c, R_ankle_pitch=-0.4 * c)
        X = dict(L_hip_pitch=0.05, R_hip_pitch=0.05, L_knee=0.0, R_knee=0.0, L_ankle_pitch=0.35, R_ankle_pitch=0.35)
        K = dict(L_hip_pitch=-0.9, L_knee=1.6, L_ankle_pitch=-0.4, R_hip_pitch=-1.45, R_knee=0.15, R_ankle_pitch=0.0)
        L = dict(L_hip_pitch=-0.5, R_hip_pitch=-0.5, L_knee=0.9, R_knee=0.9, L_ankle_pitch=-0.35, R_ankle_pitch=-0.35)
        kf = [(0, S()), (t0, dict(C)), (t0 + pt, dict(X)), (t0 + pt + 0.12, dict(K)), (t0 + pt + 0.25, dict(K)), (t0 + pt + 0.42, dict(L)), (t0 + pt + 1.2, S()), (t0 + pt + 3.6, S())]
        return dict(kf=kf, T=kf[-1][0], strikes=[dict(t=t0 + pt + 0.2, body='R_foot', J=40.0, kind='jump')], ss=None, jump=dict(takeoff=t0 + pt - 0.02, land=t0 + pt + 0.3))
    raise ValueError(mv)

def spin_angle(sp, t):
    """Reference body yaw of the spin: constant angular acceleration over the push, then constant rate; 2 pi at t0 + T."""
    if not sp: return 0.0, 0.0
    t0, tp, T = sp['t0'], sp['push'], sp['T']; w = 2 * math.pi / (T - tp / 2)
    u = t - t0
    if u <= 0: return 0.0, 0.0
    if u <= tp: return 0.5 * w / tp * u * u, w * u / tp
    if u <= T: return 0.5 * w * tp + w * (u - tp), w
    return 2 * math.pi, 0.0

# ----------------------------------------------------------------------------------------------------- sensor noise / latency hook (opt-in)
# KF_SENSORS=1: the controller sees delayed, quantized joint angles and delayed, noisy joint and base velocities, with the timing and
# noise figures of sim/mujoco/sensors.py (encoder latency about 0.8-2.4 ms by bus, 4096 counts/rev; command delay 6 ms is NOT added
# here). sensors.py itself is written for the walking harness Robot (servo tables, encoder_pos), so this is a self-contained
# equivalent for the kung fu Model. Default OFF (KF_SENSORS unset): the controller sees the true state, as in every recorded run.
# KF_SENSE=1 (already present): sensed contact, a still-loaded foot stays a contact in single support.
SENSORS = os.environ.get('KF_SENSORS', '0') == '1'
SENS_ENC_LAG_S = 0.0014; SENS_COUNTS = 4096; SENS_Q_NOISE = 0.02   # rad/s joint velocity noise, ESTIMATE
class SensorHook:
    def __init__(self, seed=0):
        import collections
        self.rng = np.random.default_rng(seed + 77); self.hist = collections.deque(maxlen=64)
    def read(self, qpos, qvel):
        self.hist.append((qpos.copy(), qvel.copy()))
        lag = min(int(round(SENS_ENC_LAG_S / DT)), len(self.hist) - 1)
        qp = qpos.copy(); qv = qvel.copy(); old_p, old_v = self.hist[-1 - lag]
        res = 2 * math.pi / SENS_COUNTS
        qp[7:] = np.round(old_p[7:] / res) * res
        qv[6:] = old_v[6:] + self.rng.normal(0, SENS_Q_NOISE, len(qv) - 6)
        qv[3:6] = old_v[3:6] + self.rng.normal(0, 0.005, 3)   # gyro noise 0.005 rad/s (sensors.py)
        return qp, qv

def ts_caps(M, qd):
    # Per-actuator torque limits (positive cap_p, negative magnitude cap_n) under the linear torque-speed envelope.
    if not TSENV: return M.cap.copy(), M.cap.copy()
    v = qd[M.jv]; f = np.clip(1.0 - np.abs(v) / M.wn, 0.0, 1.0)
    motor = M.cap * f
    cap_p = np.where(v > 0, motor, M.cap); cap_n = np.where(v < 0, motor, M.cap)
    return cap_p, cap_n

class Ref:
    def __init__(self, mv, M):
        self.mv = mv; D = move_def(mv); self.D = D; self.T = D['T']
        N = int(D['T'] / CDT) + 2; self.N = N
        Q = np.array([keyframes_blend(D['kf'], i * CDT, M.aidx, M.q0) for i in range(N)])
        self.Q = Q; self.Qd = np.gradient(Q, CDT, axis=0); self.Qdd = np.gradient(self.Qd, CDT, axis=0)
    def at(self, t):
        i = min(int(round(t / CDT)), self.N - 1); return self.Q[i], self.Qd[i], self.Qdd[i]

def support(D, t):
    """Planned support feet, L share of the COM target, pivot modes."""
    ss = D.get('ss'); sp = D.get('spin'); jp = D.get('jump')
    piv = {'L': 'lock', 'R': 'lock'}
    if jp:
        if jp['takeoff'] <= t < jp['land']: return set(), 0.5, piv, 'flight'
        return {'L', 'R'}, 0.5, piv, ('land' if t >= jp['land'] else 'ds')
    if not ss: return {'L', 'R'}, 0.5, piv, 'ds'
    a, b = ss
    if sp and sp['t0'] <= t < sp['t0'] + sp['T'] + 0.25: piv['L'] = 'free'
    if sp and sp['t0'] + sp['T'] + 0.25 <= t < sp['t0'] + sp['T'] + 0.6: piv['L'] = 'brake'
    if t < a:
        sh0 = sp['t0'] if sp else a - 0.3
        u = min(1.0, t / max(sh0, 1e-3)); al = 0.5 + 0.5 * (0.5 - 0.5 * math.cos(math.pi * u))
        if sp: al = 0.5 + 0.35 * (0.5 - 0.5 * math.cos(math.pi * u)) + (0.15 * min(1, (t - sp['t0']) / sp['push']) if t > sp['t0'] else 0)
        return {'L', 'R'}, al, piv, 'ds'
    if t < b: return {'L'}, 1.0, piv, 'ss'
    u = min(1.0, (t - b) / float(os.environ.get('KF_LAND', '1.2'))); return {'L', 'R'}, 1.0 - 0.5 * (0.5 - 0.5 * math.cos(math.pi * u)), piv, 'land'

# ----------------------------------------------------------------------------------------------------- whole-body controller
class WBC:
    W = dict(joint=1.0, joint_ss_stance=0.05, joint_swing=20.0, arm=15.0, syaw=300.0, jw={'girdle_elev': 100.0}, com=400.0, comz=20.0, tilt=300.0, yaw=200.0, swing=300.0, freg=1e-3, absorb=0.01)
    G = dict(kp=900.0, kd=60.0, kc=60.0, dc=16.0, kt=400.0, dt=40.0, ks=400.0, dsw=40.0, fbmax=150.0, kcv=20.0)
    def __init__(self, M, ref, over=None):
        self.M = M; self.ref = ref; m = M.m; self.nv = m.nv
        if over: self.W = dict(self.W, **over.get('W', {})); self.G = dict(self.G, **over.get('G', {}))
        self.act = M.jv; self.Mfull = np.zeros((m.nv, m.nv)); self.Jc_prev = None
        self.jp = np.zeros((3, m.nv)); self.jr = np.zeros((3, m.nv)); self.jcom = np.zeros((3, m.nv))
        self.leg = {s: np.array([i for i, n in enumerate(M.anames) if n.startswith(s + '_') and any(x in n for x in ('hip', 'knee', 'ankle', 'toe'))]) for s in 'LR'}
        self.arm = np.array([i for i, n in enumerate(M.anames) if any(x in n for x in ('shoulder', 'elbow', 'wrist', 'forearm', 'girdle'))])
    def jac6(self, body, point):
        m, d = self.M.m, self.M.d; jp = np.zeros((3, m.nv)); jr = np.zeros((3, m.nv)); mujoco.mj_jac(m, d, jp, jr, point, body); return np.vstack([jp, jr])
    def jac6dot(self, body, point):
        m, d = self.M.m, self.M.d; jp = np.zeros((3, m.nv)); jr = np.zeros((3, m.nv)); mujoco.mj_jacDot(m, d, jp, jr, point, body); return np.vstack([jp, jr])
    def solve(self, qpos, qvel, t, contacts, piv, com_t, comv_t, phase, swing_tgt, yaw_rate_ref, fzmax=None):
        M = self.M; m, d = M.m, M.d; nv = m.nv
        d.qpos[:] = qpos; d.qvel[:] = qvel
        mujoco.mj_fwdPosition(m, d); mujoco.mj_fwdVelocity(m, d)
        mujoco.mj_fullM(m, d, self.Mfull); h = d.qfrc_bias - d.qfrc_passive; qd = qvel
        C = sorted(contacts); nc = len(C); nx = nv + 6 * nc
        rows, rhs, wts = [], [], []
        def task(A, b, w):
            A = np.atleast_2d(A); rows.append(np.hstack([A, np.zeros((A.shape[0], 6 * nc))])); rhs.append(np.atleast_1d(b)); wts.append(np.full(A.shape[0], w))
        qr, qdr, qddr = self.ref.at(t)
        qr = qr.copy(); q = qpos[M.jq]; v = qvel[M.jv]
        # lift-off re-basing: when a leg leaves contact, its joint reference starts from where the leg actually is (the stance-time
        # COM shift bent it away from the nominal pose) and blends back to the nominal reference over 0.5 s
        prev = getattr(self, '_prevC', set(contacts))
        for s_ in 'LR':
            if s_ in prev and s_ not in contacts and phase != 'flight': self._lift = getattr(self, '_lift', {}); self._lift[s_] = (t, q[self.leg[s_]] - qr[self.leg[s_]])
        self._prevC = set(contacts)
        if getattr(self, '_prevSw', False) and swing_tgt is None and phase == 'ss': self._lift = getattr(self, '_lift', {}); self._lift['R'] = (t, q[self.leg['R']] - qr[self.leg['R']])   # hand-over from the Cartesian lift: re-base again
        self._prevSw = swing_tgt is not None
        for s_, (t_l, dq) in getattr(self, '_lift', {}).items():
            if s_ not in contacts and t - t_l < 0.5:
                b_ = 0.5 + 0.5 * math.cos(math.pi * (t - t_l) / 0.5); qr[self.leg[s_]] += b_ * dq
        des = qddr + np.clip(self.G['kp'] * (qr - q) + self.G['kd'] * (qdr - v), -self.G['fbmax'], self.G['fbmax'])   # bounded feedback acceleration
        w = np.full(m.nu, self.W['joint']); w[self.arm] = self.W['arm']
        if 'syaw' in self.W: w[[i for i, n in enumerate(M.anames) if n.endswith('shoulder_yaw')]] = self.W['syaw']
        for suf, wv in self.W.get('jw', {}).items(): w[[i for i, n in enumerate(M.anames) if n.endswith(suf)]] = wv   # per-joint posture weights (iteration 3)
        if phase == 'ss': w[self.leg['L']] = self.W['joint_ss_stance']; w[self.leg['R']] = self.W['joint_swing']
        if phase in ('ds', 'land'): w[self.leg['L']] = self.W['joint_ss_stance']; w[self.leg['R']] = self.W['joint_ss_stance']
        if phase == 'flight': w[self.leg['L']] = self.W['joint_swing']; w[self.leg['R']] = self.W['joint_swing']
        if swing_tgt is not None: w[self.leg['R']] = self.W['joint_ss_stance']
        for (t_imp, limb) in getattr(self, 'impacts', []):   # compliant absorption: the struck limb yields for 0.2 s after an impact
            if t_imp <= t < t_imp + self.G.get('absorb_t', 0.6):
                sel = np.array([i for i, n in enumerate(M.anames) if n.startswith(limb[0] + '_') and (('hand' in limb and any(x in n for x in ('shoulder', 'elbow', 'girdle'))) or ('foot' in limb and any(x in n for x in ('hip', 'knee', 'ankle'))))], int)
                w[sel] = self.W['absorb']
        E = np.zeros((m.nu, nv)); E[np.arange(m.nu), M.jv] = 1.0
        task(E * np.sqrt(w)[:, None], des * np.sqrt(w), 1.0)
        mujoco.mj_jacSubtreeCom(m, d, self.jcom, 1)
        jd = (self.jcom - self.Jc_prev) / CDT @ qd if self.Jc_prev is not None else np.zeros(3); self.Jc_prev = self.jcom.copy()
        c = d.subtree_com[1].copy(); cv = self.jcom @ qd
        if com_t is None: com_t = c[:2].copy() if not hasattr(self, '_c0') else self._c0
        if not hasattr(self, '_c0'): self._c0 = com_t.copy()
        if phase != 'flight':
            ac = self.G['kc'] * (com_t - c[:2]) + self.G['dc'] * (comv_t - cv[:2])
            task(self.jcom[:2], ac - jd[:2], self.W['com'])
            mujoco.mj_jacBody(m, d, self.jp, self.jr, M.pelvis)
            zb = d.xmat[M.pelvis].reshape(3, 3)[:, 2]; err = np.cross(zb, [0, 0, 1.0]); om = self.jr @ qd
            task(self.jr[:2], self.G['kt'] * err[:2] - self.G['dt'] * om[:2], self.W['tilt'])
            if yaw_rate_ref is not None: task(self.jr[2:3], [8.0 * (yaw_rate_ref - om[2])], self.W['yaw'])
        if swing_tgt is not None:
            p_t, w_s = swing_tgt; b = M.plate['R']; pnt = d.xpos[b].copy(); J6 = self.jac6(b, pnt); v6 = J6 @ qd
            R = d.xmat[b].reshape(3, 3); ez = np.cross(R[:, 2], [0, 0, 1.0]); yaw_e = math.atan2(p_t[1][1, 0] - 0, 1) * 0
            Rt = p_t[1]; eo = 0.5 * (np.cross(R[:, 0], Rt[:, 0]) + np.cross(R[:, 1], Rt[:, 1]) + np.cross(R[:, 2], Rt[:, 2]))
            a6 = np.hstack([self.G['ks'] * (p_t[0] - pnt) - self.G['dsw'] * v6[:3], self.G['ks'] * eo - self.G['dsw'] * v6[3:]])
            task(J6, a6 - self.jac6dot(b, pnt) @ qd, self.W['swing'] * w_s)
        A = np.vstack(rows); b_ = np.concatenate(rhs); ww = np.concatenate(wts)
        H = A.T @ (A * ww[:, None]); g = A.T @ (b_ * ww)
        H[nv:, nv:] += self.W['freg'] * np.eye(6 * nc); H[:nv, :nv] += 1e-8 * np.eye(nv)
        # equalities
        Aeq, beq = [], []
        Jcs = []
        for k, s in enumerate(C):
            bd = M.plate[s]; pnt = d.xpos[bd].copy(); J6 = self.jac6(bd, pnt); Jcs.append(J6)
            row = np.hstack([J6, np.zeros((6, 6 * nc))]); Aeq.append(row); beq.append(-self.jac6dot(bd, pnt) @ qd - self.G['kcv'] * (J6 @ qd))
        U = list(range(6))
        for s in 'LR':
            pv = M.piv_v[s]
            if piv[s] == 'lock':
                r_ = np.zeros(nx); r_[pv] = 1.0; Aeq.append(r_[None]); beq.append(np.array([-20.0 * qd[pv]]))
            else: U.append(pv)
        Jc = np.vstack(Jcs) if nc else np.zeros((0, nv))
        tp = np.zeros(nv)
        for s in 'LR':
            if piv[s] == 'brake': tp[M.piv_v[s]] = -PIV_BRAKE * math.tanh(qd[M.piv_v[s]] / 0.05)
        Ar = np.hstack([self.Mfull[U], -Jc[:, U].T]) if nc else self.Mfull[U]
        Aeq.append(Ar); beq.append(-h[U] + tp[U])
        Aeq = np.vstack(Aeq); beq = np.concatenate(beq)
        # inequalities (active set): per contact, sole frame
        Gi, hi = [], []
        for k, s in enumerate(C):
            R = d.xmat[M.plate[s]].reshape(3, 3)
            def frow(vf, vt):
                r_ = np.zeros(nx); r_[nv + 6 * k: nv + 6 * k + 3] = R @ vf; r_[nv + 6 * k + 3: nv + 6 * k + 6] = R @ vt; return r_
            ez = np.array([0, 0, 1.0]); mg = self.G.get('copmg', 0.03); mu = 0.8   # 30 mm controller CoP margin (iteration 3; was 15) so the measured CoP keeps the spec's 10 mm
            Gi += [frow(-ez, 0 * ez), frow(-(HL - mg) * ez, np.array([0, 1.0, 0])), frow(-(HL - mg) * ez, np.array([0, -1.0, 0])),
                   frow(-(HW - mg) * ez, np.array([1.0, 0, 0])), frow(-(HW - mg) * ez, np.array([-1.0, 0, 0])),
                   frow(np.array([1.0, 0, -mu]), 0 * ez), frow(np.array([-1.0, 0, -mu]), 0 * ez), frow(np.array([0, 1.0, -mu]), 0 * ez), frow(np.array([0, -1.0, -mu]), 0 * ez),
                   frow(-0.08 * ez, ez), frow(-0.08 * ez, -ez)]
            hi += [-30.0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
            if fzmax and s in fzmax: Gi.append(frow(ez, 0 * ez)); hi.append(max(fzmax[s], 31.0))
        Gi = np.array(Gi) if Gi else np.zeros((0, nx)); hi = np.array(hi)
        # inequalities as stiff penalties on the violated rows (robust active-set variant; keeps the KKT matrix well conditioned)
        # torque caps (C6, controller-applied) as rows on x: tau_a = M_a qacc + h_a - Jc_a^T f
        Ta = np.hstack([self.Mfull[M.jv], -Jc[:, M.jv].T]) if nc else self.Mfull[M.jv]
        cap_p, cap_n = ts_caps(M, qd)   # torque-speed envelope (motoring side shrinks with |dq|; braking side keeps the peak)
        Gi = np.vstack([Gi, Ta, -Ta]); hi = np.concatenate([hi, cap_p - h[M.jv], cap_n + h[M.jv]])
        sc = 1.0 / np.maximum(np.linalg.norm(Gi, axis=1), 1e-9); Gi = Gi * sc[:, None]; hi = hi * sc
        K = np.block([[H, Aeq.T], [Aeq, np.zeros((Aeq.shape[0], Aeq.shape[0]))]]); rh = np.concatenate([g, beq]); act = set()
        for it in range(10):
            try: sol = np.linalg.solve(K, rh)
            except np.linalg.LinAlgError: sol = np.linalg.lstsq(K, rh, rcond=1e-10)[0]
            x = sol[:nx]
            viol = Gi @ x - hi; new = [i for i in np.where(viol > 1e-4)[0] if i not in act]
            if not new: break
            for i in new:
                act.add(i); K[:nx, :nx] += 1e7 * np.outer(Gi[i], Gi[i]); rh[:nx] += 1e7 * Gi[i] * (hi[i] - 1e-3)
        qacc = x[:nv]; f = x[nv:]
        tau = self.Mfull @ qacc + h - (Jc.T @ f if nc else 0)
        ta = tau[M.jv]
        return np.clip(ta, -cap_n, cap_p), dict(com=c, comv=cv, nact=len(act), qacc=qacc, f=f, C=C)

# ----------------------------------------------------------------------------------------------------- one run
def rot_z(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])

def kinematic_ref(mv, M, ref):
    """Reference rollout with the L sole plate fixed at its start pose (pivot angle = reference spin yaw): pelvis height, strike body
    height / reach and speed for C1(b) and C10."""
    m = M.m; d = mujoco.MjData(m); D = ref.D; sp = D.get('spin')
    M.place(ref.Q[0]); T0 = (M.d.xpos[M.plate['L']].copy(), M.d.xmat[M.plate['L']].reshape(3, 3).copy())
    out = dict(pz=np.zeros(ref.N), sb={})
    sbodies = sorted(set(s['body'] for s in D['strikes']))
    P = {b: np.zeros((ref.N, 3)) for b in sbodies}; reach = {b: np.zeros(ref.N) for b in sbodies}
    for i in range(ref.N):
        t = i * CDT; ang, _ = spin_angle(sp, t)
        d.qpos[:] = 0; d.qpos[3] = 1; d.qpos[M.jq] = ref.Q[i]; d.qpos[M.piv_q['L']] = -ang
        mujoco.mj_kinematics(m, d)
        Rp = d.xmat[M.plate['L']].reshape(3, 3); pp = d.xpos[M.plate['L']]
        Rb = T0[1] @ Rp.T; pb = T0[0] - Rb @ pp
        out['pz'][i] = (Rb @ d.xpos[M.pelvis] + pb)[2]
        for bn in sbodies:
            bid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, bn); P[bn][i] = Rb @ d.xpos[bid] + pb
            if 'hand' in bn:
                Rpel = Rb @ d.xmat[M.pelvis].reshape(3, 3); reach[bn][i] = (Rpel.T @ (Rb @ d.xpos[bid] + pb - (Rb @ d.xpos[M.pelvis] + pb)))[0]
    for bn in sbodies:
        V = np.linalg.norm(np.gradient(P[bn], CDT, axis=0), axis=1)
        out['sb'][bn] = dict(z=P[bn][:, 2], reach=reach[bn], v=V)
    fc = D.get('form_check')
    if fc:   # Dec 16: block forms (no strike) get a C10 form check: hand position in the pelvis frame at the form time, and hand speed
        bid = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, fc['body']); rel = np.zeros((ref.N, 3)); Pw = np.zeros((ref.N, 3))
        for i in range(ref.N):
            d.qpos[:] = 0; d.qpos[3] = 1; d.qpos[M.jq] = ref.Q[i]; mujoco.mj_kinematics(m, d)
            rel[i] = d.xmat[M.pelvis].reshape(3, 3).T @ (d.xpos[bid] - d.xpos[M.pelvis]); Pw[i] = d.xpos[bid]
        out['fc'] = dict(rel=rel, v=np.linalg.norm(np.gradient(Pw, CDT, axis=0), axis=1))
    return out

def run(mk, mv, name, pv, over=None, record=False):
    rng = np.random.default_rng(pv.get('seed', 0) + 1000)
    P = Model(mk, pv); Cm = Model(mk)            # plant (perturbed) / controller nominal model
    ref = Ref(mv, Cm); D = ref.D; kin = kinematic_ref(mv, Cm, ref)
    kin['vref_floor'] = [float(kin['sb'][s_['body']]['v'][max(0, int((s_['t'] - 0.1) / CDT)):int((s_['t'] + 0.1) / CDT)].max()) for s_ in D['strikes']]   # Dec 15 plan strike speeds: C10 speed floor (the plan here is the Dec 15 plan; a KF_* re-timing cannot lower the floor unless it changes the plan)
    sens = SensorHook(pv.get('seed', 0)) if SENSORS else None
    q0 = ref.Q[0] + (rng.normal(0, 0.01, P.m.nu) if pv.get('seed') else 0)
    P.place(q0); m, d = P.m, P.d
    d.eq_active[P.eq['L']] = 1; d.eq_active[P.eq['R']] = 1
    wbc = WBC(Cm, ref, over)
    Lc = d.xpos[P.plate['L']].copy(); Rc = d.xpos[P.plate['R']].copy(); mid = 0.5 * (Lc + Rc)
    R_home = (Rc.copy(), d.xmat[P.plate['R']].reshape(3, 3).copy())
    st_h = float(d.xpos[P.pelvis][2]) if False else 0.978          # SPEC C1: 0.538 m = 0.55 x stance height
    T = D['T']; n = int(T / CDT); mass = P.mass; g = 9.81
    L = dict(t=[], pz=[], tilt=[], com=[], comref=[], comv=[], cop=[], zmp=[], nonfoot=[], slip=[], lift=[], gap=[], tau=[], qd=[], sat=[], grf=[], contact=[], sb={}, phase=[])
    fcb = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, D['form_check']['body']) if D.get('form_check') else None; L['fc'] = []
    sbodies = sorted(set(s['body'] for s in D['strikes'])); sbid = {b: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, b) for b in sbodies}
    for b in sbodies: L['sb'][b] = []
    strikes = [dict(s) for s in D['strikes']]
    for s in strikes:
        a = rng.normal(0, math.radians(10)) if pv.get('seed') else 0.0; s['rot'] = a
    for k_ in range(int(0.3 / CDT)):           # settle 0.3 s on the stance reference before the move clock starts (not scored)
        sq_, sv_ = sens.read(d.qpos, d.qvel) if sens else (d.qpos.copy(), d.qvel.copy())
        tq, _ = wbc.solve(sq_, sv_, 0.0, {'L', 'R'}, {'L': 'lock', 'R': 'lock'}, None, np.zeros(2), 'ds', None, None)
        d.ctrl[:] = tq
        for k in range(int(round(CDT / DT))): mujoco.mj_step(m, d)
    wbc.Jc_prev = None
    Lc = d.xpos[P.plate['L']].copy(); Rc = d.xpos[P.plate['R']].copy(); R_home = (Rc.copy(), d.xmat[P.plate['R']].reshape(3, 3).copy())
    c_home = d.subtree_com[1][:2].copy()
    early_td = False; prev_tgt = None; imp = None; ss_start = None; ss_ref = None; prev_cv = None; tau = np.zeros(m.nu); sat_run = np.zeros(m.nu); land_t = None
    fell = False; info = {}
    for i in range(n):
        t = i * CDT
        planned, al, piv, phase = support(D, t)
        for s in 'LR':
            want = piv[s] == 'lock'
            if want and not d.eq_active[P.eq[s]]: m.eq_data[P.eq[s], 0] = float(d.qpos[P.piv_q[s]]); d.eq_active[P.eq[s]] = 1
            if not want and d.eq_active[P.eq[s]]: d.eq_active[P.eq[s]] = 0
        # contact sensing per plate
        fz = {'L': 0.0, 'R': 0.0}
        for c_ in range(d.ncon):
            con = d.contact[c_]
            for s in 'LR':
                if P.sole[s] in (con.geom1, con.geom2) and (con.geom1 == P.floor or con.geom2 == P.floor):
                    f6 = np.zeros(6); mujoco.mj_contactForce(m, d, c_, f6); fz[s] += f6[0]
        active = set(s for s in planned if P.plate_corners(s)[:, 2].min() < 0.006 and (fz[s] > 15.0 or phase in ('ds', 'ss')))
        if phase == 'ss' and D.get('ss') and t > D['ss'][1] - 0.35 and not D.get('spin') and (early_td or (fz['R'] > 30.0 and P.plate_corners('R')[:, 2].min() < 0.006)): early_td = True; active.add('R')   # early touchdown latches into double support (iteration 3)
        if phase == 'ss' and os.environ.get('KF_SENSE'): active |= set(s for s in 'LR' if fz[s] > 60.0 and P.plate_corners(s)[:, 2].min() < 0.006)   # sensed: a still-loaded foot stays a contact
        if phase == 'land' and D.get('jump') and land_t is None and (fz['L'] + fz['R']) > 50: land_t = t
        if phase == 'ds' and D.get('spin') and t >= D['spin']['t0'] + D['spin']['T'] - 0.2: pass
        # COM target
        u_ = (al - 0.5) / 0.5 if al >= 0.5 else 0.0
        tgt = (1 - u_) * c_home + u_ * Lc[:2]
        sw = None
        if phase == 'land' and not D.get('jump'):
            sw = ((R_home[0], R_home[1]), 1.0) if 'R' not in active else None
        if phase == 'ss' and D.get('ss'):
            a_, b_ = D['ss']
            if t > b_ - 0.35: sw = ((R_home[0] + np.array([0, 0, 0.0]), R_home[1]), (t - (b_ - 0.35)) / 0.35)
            lt = float(os.environ.get('KF_LIFT_T', '0.2')); lh = float(os.environ.get('KF_LIFT_H', '0.06'))
            if t < a_ + lt and lt > 0: sw = ((R_home[0] + np.array([0, 0, lh * (0.5 - 0.5 * math.cos(math.pi * min(1.0, (t - a_) / (0.6 * lt))))]), R_home[1]), 1.0 - max(0.0, (t - a_ - 0.6 * lt) / (0.4 * lt)))   # clear the floor first: swing-foot Cartesian lift right after lift-off
        yr = None
        if D.get('spin'):
            sp = D['spin']
            if sp['t0'] <= t < sp['t0'] + sp['T']: yr = spin_angle(sp, t)[1]
            if sp['t0'] + sp['T'] <= t < sp['t0'] + sp['T'] + 0.6: yr = 0.0
            if sw is not None:
                ang = float(-d.qpos[P.piv_q['L']]); Rz = rot_z(ang - 2 * math.pi)
                sw = ((Lc + Rz @ (R_home[0] - Lc), Rz @ R_home[1]), sw[1])
        fzm = None
        if D.get('ss') and not D.get('spin'):
            a_ = D['ss'][0]
            if a_ - 0.3 <= t < a_: fzm = {'R': mass * 9.81 * (a_ - t) / 0.3}
        if D.get('spin'):
            te = D['spin']['t0'] + D['spin']['push']
            if te - 0.15 <= t < te: fzm = {'R': mass * 9.81 * 0.5 * (te - t) / 0.15}
        tgt_v = (tgt - prev_tgt) / CDT if (prev_tgt is not None and not os.environ.get('KF_NOFF')) else np.zeros(2); prev_tgt = tgt.copy()   # COM reference velocity feed-forward (iteration 3)
        sq_, sv_ = sens.read(d.qpos, d.qvel) if sens else (d.qpos.copy(), d.qvel.copy())
        tau, inf = wbc.solve(sq_, sv_, t, active, piv, tgt, tgt_v, phase if active or phase == 'flight' else 'flight', sw, yr, fzm)
        if TSENV:
            cp_, cn_ = ts_caps(P, d.qvel); tau = np.clip(tau, -cn_, cp_)   # plant torque-speed envelope (fictional ceiling curves)
        d.ctrl[:] = tau
        if os.environ.get('KF_TRACE') and i % 10 == 0 and t >= float(os.environ['KF_TRACE']):
            j_ = np.argsort(-np.abs(tau))[:3]; print('%.3f tilt %.1f fz %.0f %.0f act %s nact %d %s cop' % (t, math.degrees(math.acos(np.clip(d.xmat[P.pelvis][8], -1, 1))), fz['L'], fz['R'], sorted(active), inf['nact'], [(P.anames[k], int(tau[k])) for k in j_]), 'piv %.3f yawL %.3f dcom %s Lz %.4f eq %d' % (d.qpos[P.piv_q['L']], math.atan2(d.xmat[P.plate['L']][3], d.xmat[P.plate['L']][0]), np.round(d.subtree_com[1][:2] - tgt, 3), P.plate_corners('L')[:, 2].min(), d.eq_active[P.eq['L']]), flush=True)
        for s in strikes:
            if abs(t - s['t']) < 1e-9 or (s['t'] <= t < s['t'] + CDT):
                v = d.cvel[sbid[s['body']]][3:].copy() if False else None
                vel = np.zeros(6); mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_BODY, sbid[s['body']], vel, 0)
                vel[3:] += np.cross(vel[:3], d.xpos[sbid[s['body']]] - d.xipos[sbid[s['body']]])   # velocity at the body frame origin (mj_objectVelocity reports the body COM)
                u = vel[3:]; nu_ = np.linalg.norm(u); u = (u / nu_) if nu_ > 1e-6 else np.array([1.0, 0, 0])
                wbc.impacts = getattr(wbc, 'impacts', []) + [(t, s['body'])]
                u = rot_z(s['rot']) @ u; imp = (sbid[s['body']], -u * s['J'] / 0.01 * (0.0 if os.environ.get('KF_DIAG_NOIMP') else 1.0), t + 0.01, i + int(round(0.01 / CDT)))   # Dec 16: exactly 0.01 s of force (float compare could add an 11th tick)
        if imp is not None:
            if i < imp[3]: d.xfrc_applied[imp[0], :3] = imp[1]
            else: d.xfrc_applied[:] = 0; imp = None
        for k in range(int(round(CDT / DT))): mujoco.mj_step(m, d)
        # ---- logging
        mujoco.mj_subtreeVel(m, d)   # Dec 16 fix: subtree_linvel is not filled by mj_step (no subtree sensors); before this, COM speed (C3 end, C7) and the COM-ZMP acceleration were read as 0
        c = d.subtree_com[1].copy(); cv = d.subtree_linvel[1].copy(); ca = (cv - prev_cv) / CDT if prev_cv is not None else np.zeros(3); prev_cv = cv
        L['t'].append(t); L['pz'].append(float(d.xpos[P.pelvis][2])); L['phase'].append(phase)
        L['tilt'].append(math.degrees(math.acos(np.clip(d.xmat[P.pelvis].reshape(3, 3)[2, 2], -1, 1))))
        L['com'].append(c[:2]); L['comref'].append(tgt.copy()); L['comv'].append(float(np.linalg.norm(cv[:2])))
        # contact forces: per plate CoP and non-foot floor contacts
        F = {'L': np.zeros(3), 'R': np.zeros(3)}; Mo = {'L': np.zeros(3), 'R': np.zeros(3)}; nonfoot = 0.0; gz = 0.0
        for c_ in range(d.ncon):
            con = d.contact[c_]
            if not (con.geom1 == P.floor or con.geom2 == P.floor): continue
            f6 = np.zeros(6); mujoco.mj_contactForce(m, d, c_, f6); fr = con.frame.reshape(3, 3).T @ f6[:3]
            other = con.geom2 if con.geom1 == P.floor else con.geom1
            if con.geom1 != P.floor: fr = -fr
            sd = [s for s in 'LR' if P.sole[s] == other]
            if sd:
                s = sd[0]; F[s] += fr; Mo[s] += np.cross(con.pos - d.xpos[P.plate[s]], fr); gz += fr[2]
            else: nonfoot = max(nonfoot, abs(f6[0]))
        L['nonfoot'].append(nonfoot); L['grf'].append(gz); L['contact'].append((F['L'][2] > 15, F['R'][2] > 15))
        # CoP margin (support polygon of loaded plates) and COM-ZMP margin
        pts = []; ftot = 0; mtot = np.zeros(3); cops = []
        for s in 'LR':
            if F[s][2] > 15:
                pts += list(P.plate_corners(s)[:, :2]); ftot += F[s][2]
                cop = d.xpos[P.plate[s]][:2] + np.array([-Mo[s][1], Mo[s][0]]) / F[s][2]; cops.append((cop, F[s][2]))
        if ftot > 0:
            cop = sum(cp * w for cp, w in cops) / ftot; hull = convex_hull(np.array(pts))
            L['cop'].append((poly_margin(hull, cop), len(cops)))
            zmp = c[:2] - c[2] / (g + ca[2]) * ca[:2] if (g + ca[2]) > 1.0 else c[:2]
            L['zmp'].append((poly_margin(hull, zmp), len(cops)))
        else: L['cop'].append((None, 0)); L['zmp'].append((None, 0))
        # stance sole slip / lift (L sole plate, from the start of single support; R also in double support phases)
        if phase in ('ss',) and ss_start is None: ss_start = t; ss_ref = (d.xpos[P.plate['L']].copy(), math.atan2(d.xmat[P.plate['L']][3], d.xmat[P.plate['L']][0]))
        if ss_start is not None and phase == 'ss':
            pp = d.xpos[P.plate['L']]; yw = math.atan2(d.xmat[P.plate['L']][3], d.xmat[P.plate['L']][0])
            L['slip'].append((float(np.linalg.norm(pp[:2] - ss_ref[0][:2])), abs(math.degrees((yw - ss_ref[1] + math.pi) % (2 * math.pi) - math.pi))))
            L['lift'].append(float(P.plate_corners('L')[:, 2].min()))
        if i % 5 == 0:
            ft = np.zeros(6); L['gap'].append(mujoco.mj_geomDistance(m, d, P.sole['L'], P.sole['R'], 0.3, ft))
        L['tau'].append(d.actuator_force.copy()); L['qd'].append(d.qvel[P.jv].copy())
        sat_run = np.where(np.abs(tau) >= 0.999 * P.cap, sat_run + CDT, 0.0); L['sat'].append(float(sat_run.max())); L.setdefault('satj', np.zeros(m.nu)); L['satj'] = np.maximum(L['satj'], sat_run)
        if fcb is not None:
            vel = np.zeros(6); mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_BODY, fcb, vel, 0); vel[3:] += np.cross(vel[:3], d.xpos[fcb] - d.xipos[fcb])
            L['fc'].append((d.xmat[P.pelvis].reshape(3, 3).T @ (d.xpos[fcb] - d.xpos[P.pelvis]), float(np.linalg.norm(vel[3:]))))
        for b in sbodies:
            vel = np.zeros(6); mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_BODY, sbid[b], vel, 0)
            vel[3:] += np.cross(vel[:3], d.xpos[sbid[b]] - d.xipos[sbid[b]])   # Dec 16 fix: velocity at the body frame origin (xpos), as the C10 reference; mj_objectVelocity is at the body COM (xipos)
            reach = (d.xmat[P.pelvis].reshape(3, 3).T @ (d.xpos[sbid[b]] - d.xpos[P.pelvis]))[0]
            L['sb'][b].append((float(d.xpos[sbid[b]][2]), float(reach), float(np.linalg.norm(vel[3:]))))
        if d.xpos[P.pelvis][2] < 0.35 or L['tilt'][-1] > 70: fell = True; break
    res = criteria(L, D, kin, mass, P, fell, land_t)
    res.update(run=name, move=mv, model=mk, mass_kg=round(mass, 2))
    return res

def convex_hull(p):
    p = sorted(map(tuple, p))
    if len(p) <= 2: return np.array(p)
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in p:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(up) >= 2 and cr(up[-2], up[-1], q) <= 0: up.pop()
        up.append(q)
    return np.array(lo[:-1] + up[:-1])

def poly_margin(h, x):
    """Signed distance from x to the boundary of convex polygon h (CCW); + inside."""
    best = 1e9
    for i in range(len(h)):
        a, b = h[i], h[(i + 1) % len(h)]; e = b - a; nrm = np.array([e[1], -e[0]]) / (np.linalg.norm(e) + 1e-12)
        best = min(best, -float(np.dot(x - a, nrm)))
    return best

def runs_longer(mask, dt, lim):
    r = 0.0
    for v in mask:
        r = r + dt if v else 0.0
        if r > lim: return True
    return False

def criteria(L, D, kin, mass, P, fell, land_t):
    t = np.array(L['t']); n = len(t); out = dict(n=n, T=D['T'])
    pz = np.array(L['pz']); tilt = np.array(L['tilt'])
    kz = kin['pz'][:n]; flight = np.array([ph == 'flight' for ph in L['phase']])
    c1a = bool((pz < 0.538).any()); c1b = runs_longer(((kz - pz) > 0.20) & ~flight, CDT, 0.10); c1c = runs_longer(np.array(L['nonfoot']) > 20, CDT, 0.05); c1d = bool((tilt > 45).any())
    out['C1'] = not (fell or c1a or c1b or c1c or c1d or n < int(D['T'] / CDT) - 1); out['C1_why'] = [k for k, v in (('sim_fall', fell), ('a', c1a), ('b', c1b), ('c', c1c), ('d', c1d)) if v]
    sl = L['slip']; lift = L['lift']
    out['slip_mm'] = round(1000 * max([s[0] for s in sl] or [0]), 1); out['slip_deg'] = round(max([s[1] for s in sl] or [0]), 2); out['lift_mm'] = round(1000 * max(lift or [0]), 1)
    spin = bool(D.get('spin'))
    out['C2'] = out['slip_mm'] <= 20 and (spin or out['slip_deg'] <= 5) and out['lift_mm'] <= 5   # spin: the pivot plate is the checked point (yaw is the pivot)
    com = np.array(L['com']); cr_ = np.array(L['comref']); dev = np.linalg.norm(com - cr_, axis=1)
    out['com_dev_m'] = round(float(dev.max()), 4)
    out['com_dev_t'] = round(float(t[int(dev.argmax())]), 3)
    endv = L['comv'][-1] if L['comv'] else 9; out['com_v_end'] = round(endv, 3)
    out['C3'] = out['com_dev_m'] <= 0.05 and endv < 0.10
    cop = L['cop']; zmp = L['zmp']
    def c4bad(lst):
        bad = []
        for (mg, k), ph in zip(lst, L['phase']):
            if ph == 'flight' or mg is None: bad.append(False); continue
            bad.append(mg < (0.010 if k == 1 else 0.005))
        return bad
    cb = c4bad(cop); zb = c4bad(zmp)
    out['cop_min_m'] = round(min([mg for mg, k in cop if mg is not None] or [0]), 4); out['zmp_min_m'] = round(min([mg for mg, k in zmp if mg is not None] or [0]), 4)
    out['C4_bad_t'] = [round(float(t[i]), 3) for i in range(n) if i < len(cb) and (cb[i] or zb[i])][:1] + [round(float(t[i]), 3) for i in range(n) if i < len(cb) and (cb[i] or zb[i])][-1:]
    out['C4'] = not runs_longer(cb, CDT, 0.010) and not runs_longer(zb, CDT, 0.010); out['C4_cop_ok'] = not runs_longer(cb, CDT, 0.010)
    out['lean_max'] = round(float(tilt.max()), 2); out['C5'] = out['lean_max'] <= 15
    tau = np.array(L['tau']); qd = np.array(L['qd']); c6 = []
    for a, nm in enumerate(P.anames):
        g = next((g for g in CEIL if nm.endswith(g)), None)
        if not g: continue
        pk, rms, w = CEIL[g]
        if np.percentile(np.abs(tau[:, a]), 99.5) > pk: c6.append(nm + ':peak')
        if math.sqrt(np.mean(tau[:, a] ** 2)) > rms: c6.append(nm + ':rms')
        if w and np.percentile(np.abs(qd[:, a]), 99.5) > w: c6.append(nm + ':speed')
    if max(L['sat'] or [0]) > 0.020: c6.append('saturation>20ms:' + ','.join(P.anames[j] for j in np.where(L['satj'] > 0.020)[0]))
    out['C6'] = not c6; out['C6_why'] = c6[:6]
    # C7: back in stance (both plates loaded), C3-C5 met, within 2 s after each strike
    c7 = True
    for s in D['strikes']:
        i2 = int((s['t'] + 2.0) / CDT)
        if i2 >= n: c7 = False; break
        ok = dev[i2] <= 0.05 and L['comv'][i2] < 0.10 and tilt[i2] <= 15 and all(L['contact'][i2]) and (cop[i2][0] or -1) >= 0.005
        c7 = c7 and bool(ok)
    out['C7'] = c7
    out['sole_gap_mm'] = round(1000 * min(L['gap'] or [9]), 1); out['C8'] = out['sole_gap_mm'] > 0
    if D.get('jump'):
        if land_t is None: out['C9'] = False; out['C9_why'] = 'no landing'
        else:
            i0 = int(land_t / CDT); i1 = min(n, i0 + int(0.5 / CDT)); grf = np.array(L['grf'][i0:i1])
            peak = float(grf.max()) / (mass * 9.81) if len(grf) else 9
            lost = runs_longer([not (a or b) for a, b in L['contact'][i0:i1]], CDT, 0.020)
            out['land_peak_bw'] = round(peak, 2); out['C9'] = peak <= 3.0 and not lost
    else: out['C9'] = True
    # C10: strike within +-0.1 s of the reference time; height (kicks) or reach (punches) within 5 %; speed >= 95 % of reference (full speed)
    c10 = []; det = []
    for s in D['strikes']:
        b = s['body']; i0 = int((s['t'] - 0.1) / CDT); i1 = int((s['t'] + 0.1) / CDT); ir = int(s['t'] / CDT)
        if i1 >= n: c10.append(False); continue
        arr = np.array(L['sb'][b][i0:i1]); kr = kin['sb'][b]
        if s['kind'] == 'punch': refv = kr['reach'][ir]; val = arr[:, 1].max()
        else: refv = kr['z'][ir]; val = arr[:, 0].max() if s['kind'] != 'sweep' else arr[np.argmax(arr[:, 2]), 0]
        vref = kr['v'][i0:i1].max(); vv = arr[:, 2].max()
        ks_ = D['strikes'].index(s)
        if ks_ < len(kin.get('vref_floor', [])): vref = max(vref, kin['vref_floor'][ks_])   # never below the Dec 15 reference speed
        okh = abs(val - refv) <= 0.05 * abs(refv) if s['kind'] != 'sweep' else (val <= max(refv, 0) + 0.05 and val > 0.0)
        okv = vv >= 0.95 * vref
        det.append(dict(t=s['t'], ref=round(float(refv), 3), got=round(float(val), 3), vref=round(float(vref), 2), v=round(float(vv), 2))); c10.append(bool(okh and okv))
    fc = D.get('form_check')
    if fc and 'fc' in kin:   # block form check (Dec 16): within +-0.1 s of the form time the hand is within 5 % (of the reference hand-pelvis distance) of the reference position, and its peak speed over the move (form time - 0.5 s .. + 0.1 s) is >= 95 % of the reference
        ir = int(fc['t'] / CDT); i0 = int((fc['t'] - 0.1) / CDT); i1 = int((fc['t'] + 0.1) / CDT); j0 = max(0, int((fc['t'] - 0.5) / CDT))
        if i1 >= n or len(L['fc']) < i1: c10.append(False); det.append(dict(t=fc['t'], form='not reached'))
        else:
            rr = kin['fc']['rel'][ir]; err = min(float(np.linalg.norm(L['fc'][k][0] - rr)) for k in range(i0, i1))
            vref = float(kin['fc']['v'][j0:i1].max()); vv = max(L['fc'][k][1] for k in range(j0, i1))
            c10.append(bool(err <= 0.05 * float(np.linalg.norm(rr)) and vv >= 0.95 * vref)); det.append(dict(t=fc['t'], ref=round(float(np.linalg.norm(rr)), 3), got=round(err, 3), vref=round(vref, 2), v=round(vv, 2)))
    out['C10'] = all(c10) if c10 else True; out['C10_det'] = det
    out['clean'] = all(out['C%d' % k] for k in range(1, 11)); out['fall'] = not out['C1']
    return out

def evaluate(args):
    mk, mv, nm, over = args
    try:
        t0 = time.time(); r = run(mk, mv, nm, dict(RUNS)[nm], over); r['sec'] = round(time.time() - t0, 1); return r
    except Exception:
        import traceback
        return dict(run=nm, move=mv, model=mk, clean=False, fall=True, err=traceback.format_exc()[-600:])

if __name__ == '__main__':
    import multiprocessing as mp
    moves = sys.argv[1].split(','); mks = sys.argv[2].split(',') if sys.argv[2] != 'all' else list(MODELS)
    names = [r[0] for r in RUNS][:int(sys.argv[3])] if len(sys.argv) > 3 and sys.argv[3].isdigit() else [r[0] for r in RUNS]
    out = sys.argv[4] if len(sys.argv) > 4 else 'kf.jsonl'
    over = json.loads(os.environ.get('KF_OVER', '{}')) or None
    for mk in mks: build(mk)
    jobs = [(mk, mv, nm, over) for mv in moves for mk in mks for nm in names]
    with mp.Pool(int(os.environ.get('KF_PROCS', '8'))) as pool, open(out, 'a') as fo:
        for r in pool.imap_unordered(evaluate, jobs):
            fo.write(json.dumps(r, default=float) + '\n'); fo.flush()
