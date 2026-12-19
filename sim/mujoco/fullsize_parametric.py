"""Unit-1 roadmap Step 3: continuously scaled parametric full-size MuJoCo model (Jaden, 2026-12-18).

Read-only on every existing model: the generator loads the repo six-foot L Scenario C model
sim/mujoco/models/six_foot_L_scenarioC/clrfull_L/unit1_L.xml (98.74 kg, ESTIMATE) as the verified kinematic and
structural reference and writes new XML files only to a cache folder outside the repo (default
/tmp/unit1_fullsize_parametric; override with FULLSIZE_CACHE). The 450-600 mm small-scale models are never touched.

Height ladder (docs/overview/FULLSIZE_SIZE_LADDER.md): FS-S 1524 mm, FS-M 1676 mm (anchor), FS-L 1830 mm.
Two continuous bands: Medium-Small 1524-1676 mm and Large-Medium 1676-1830 mm. Any height in [1524, 1830] mm.
Structural tiers: standard (FS-S / FS-M / FS-L) and Heavy Duty (FS-HD-S / FS-HD-M / FS-HD-L).
Skeletal frames: male and female whole-body anthropometric proportion variants.
Every number produced here is a sim ESTIMATE.

  python3 fullsize_parametric.py verify [OUT_JSON]      build + static mj_forward checks on the 12 core variants + 2 mid-band samples
  python3 fullsize_parametric.py build HEIGHT_MM TIER SEX OUT_XML
  python3 fullsize_parametric.py visual OUT_PNG        Step 3 visual: male vs female skeletal frames at FS-S / FS-M / FS-L
"""
import os, sys, json, math, tempfile
import xml.etree.ElementTree as ET
import numpy as np
import mujoco

HERE = os.path.dirname(os.path.abspath(__file__))
REF_XML = os.path.join(HERE, 'models', 'six_foot_L_scenarioC', 'clrfull_L', 'unit1_L.xml')
REF_META = REF_XML.replace('.xml', '.meta.json')
CACHE = os.environ.get('FULLSIZE_CACHE', os.path.join(tempfile.gettempdir(), 'unit1_fullsize_parametric'))

# ---------------------------------------------------------------------------------------------------------------- ladder and bands
TIERS_MM = {'FS-S': 1524.0, 'FS-M': 1676.0, 'FS-L': 1830.0}
H_MIN, H_ANCHOR, H_MAX = 1524.0, 1676.0, 1830.0
BANDS = {'medium-small': (H_MIN, H_ANCHOR), 'large-medium': (H_ANCHOR, H_MAX)}

def band_of(h_mm):
    if not (H_MIN - 1e-9 <= h_mm <= H_MAX + 1e-9):
        raise ValueError('height %.1f mm is outside the full-size ladder range [%g, %g] mm' % (h_mm, H_MIN, H_MAX))
    return 'medium-small' if h_mm <= H_ANCHOR else 'large-medium'

def band_fraction(h_mm):
    """Position inside the band: 0 at the band's lower anchor, 1 at its upper anchor (FS-M is the shared anchor)."""
    lo, hi = BANDS[band_of(h_mm)]
    return (h_mm - lo) / (hi - lo)

# ---------------------------------------------------------------------------------------------------------------- Heavy Duty tier
# Small-scale HD spec (docs/build/FAB_GUIDE.md section 1, docs/overview/SIZE_LADDER_PROPOSAL.md): HD is the L size with
# spar walls x 1.5 (wall_k 1.5), the 3/8 in knee pin and Heavy 5 mm skin; same scale and height as L, heavier payload class.
# Skin-on sim masses there: L 8.81-10.51 kg, HD 9.84-11.75 kg -> HD / L = 1.1169 (low) / 1.1180 (high), mean 1.1174.
HD_WALL_K = 1.5
HD_MASS_K = round(((9.84 / 8.81) + (11.75 / 10.51)) / 2, 4)     # 1.1174
HD_SKIN_MM = {'standard': 2.0, 'hd': 5.0}   # full-size skin 2 mm Dragon Skin 10 (FULLSIZE_MASS_BUDGET adopted); HD Heavy 5 mm carried over

# ---------------------------------------------------------------------------------------------------------------- male / female frames
# Multipliers on the reference (six-foot L Scenario C) proportions. The reference is treated as the male frame.
# Female factors are ESTIMATES from published adult anthropometry ratios (female / male, relative to stature):
#   biacromial breadth ~0.95-0.96 (set to 0.97 here, see clearance note), bi-iliac / hip breadth ~1.06-1.08 (1.06 used), ribcage (chest breadth) ~0.94, chest depth ~0.96,
#   upper arm and forearm slightly shorter (~0.98 / 0.97), thigh ~0.99, shank ~0.98, hand length ~0.95, hand breadth ~0.92,
#   foot length ~0.96, foot breadth ~0.94; Q-angle (hip-knee-ankle frontal angle) male ~12 deg, female ~17 deg;
#   elbow carrying angle male ~10 deg, female ~15 deg; whole-body mass female ~0.90-0.94 of male at the same stature,
#   with a larger share of body mass in the pelvis / hips and a smaller share in the shoulders / arms (lower CoM).
FRAMES = {
    'male': dict(shoulder_w=1.00, hip_w=1.00, ribcage_w=1.00, pelvis_d=1.00, upper_arm=1.00, forearm=1.00, thigh=1.00,
                 shank=1.00, hand_len=1.00, hand_w=1.00, foot_len=1.00, foot_w=1.00, q_angle_deg=12.0, carry_angle_deg=10.0,
                 mass_k=1.00, seg_mass=dict(pelvis=1.00, hip=1.00, thigh=1.00, shank=1.00, shoulder=1.00, arm=1.00)),
    'female': dict(shoulder_w=0.97, hip_w=1.06, ribcage_w=0.94, pelvis_d=1.03, upper_arm=0.98, forearm=0.97, thigh=0.99,
                   shank=0.98, hand_len=0.95, hand_w=0.92, foot_len=0.96, foot_w=0.94, q_angle_deg=17.0, carry_angle_deg=15.0,
                   mass_k=0.92, seg_mass=dict(pelvis=1.08, hip=1.06, thigh=1.03, shank=1.00, shoulder=0.90, arm=0.90)),
}

# compliant 2 mm Dragon Skin 10 pad contact of the kung fu harness (kungfu_zerofall.py): K = E A / t, solref = 8 / sqrt(K)
SKIN_SOLE_TC = 0.001907
START_ROLL_DEG = 11.0
SELF_ADJACENT = [('pelvis', 'L_thigh'), ('pelvis', 'R_thigh'), ('pelvis', 'L_upper_arm'), ('pelvis', 'R_upper_arm'),
                 ('L_forearm', 'L_hand'), ('R_forearm', 'R_hand')]


def _f(v):
    return ' '.join('%.7g' % x for x in v) if isinstance(v, (list, tuple, np.ndarray)) else '%.7g' % v

def _vec(e, attr, default=None):
    s = e.get(attr)
    return None if s is None else np.array([float(x) for x in s.split()])


class Ref:
    """Reference model facts measured once."""
    def __init__(self):
        self.m = mujoco.MjModel.from_xml_path(REF_XML)
        d = mujoco.MjData(self.m); mujoco.mj_forward(self.m, d)
        lo, hi = vertical_extent(self.m, d)
        self.sole_to_crown_mm = (hi - lo) * 1000.0
        self.mass = float(self.m.body_mass.sum())
        self.meta = json.load(open(REF_META))

_REF = None
def ref():
    global _REF
    if _REF is None: _REF = Ref()
    return _REF


def vertical_extent(m, d):
    lo, hi = 1e9, -1e9
    for g in range(m.ngeom):
        if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_PLANE: continue
        c = d.geom_xpos[g]; R = d.geom_xmat[g].reshape(3, 3)
        ab = m.geom_aabb[g]; cc = c + R @ ab[:3]; half = np.abs(R) @ ab[3:]
        lo = min(lo, cc[2] - half[2]); hi = max(hi, cc[2] + half[2])
    return lo, hi


def _body_name(b):
    return b.get('name') or ''

def _seg_of(name):
    stem = name[2:] if name[:2] in ('L_', 'R_') else name
    if stem in ('hip_yaw', 'hip_roll'): return 'hip'
    if stem in ('thigh',): return 'thigh'
    if stem in ('shank', 'ankle', 'foot') or stem.startswith('toe'): return 'shank'
    if stem in ('shoulder_pitch', 'shoulder_roll'): return 'shoulder'
    if stem in ('upper_arm', 'forearm', 'wrist_a', 'wrist_b', 'hand'): return 'arm'
    return 'pelvis'


def build_xml(h_mm, tier='standard', sex='male', self_collide=True):
    """Return (xml_string, params_dict) for one parametric full-size variant."""
    h_mm = float(h_mm); tier = tier.lower(); sex = sex.lower()
    if tier in ('heavy', 'heavyduty', 'heavy-duty'): tier = 'hd'
    if tier not in ('standard', 'hd'): raise ValueError('tier must be standard or hd')
    if sex not in FRAMES: raise ValueError('sex must be male or female')
    band = band_of(h_mm); fr = FRAMES[sex]; R = ref()
    # height scale: the reference model's sole-to-crown extent at qpos0 is 1848.8 mm for the 1830 mm design height, so the
    # uniform scale is set from that measured extent and every variant reaches its target standing height.
    k = h_mm / R.sole_to_crown_mm
    tree = ET.parse(REF_XML); root = tree.getroot()
    S3 = lambda v: v * k

    # ---- uniform scale of every length in the model
    for e in root.iter():
        tag = e.tag
        if tag == 'body' or tag == 'geom' or tag == 'site' or tag == 'camera' or tag == 'light':
            p = _vec(e, 'pos')
            if p is not None: e.set('pos', _f(p * k))
        if tag == 'geom':
            s = _vec(e, 'size')
            if s is not None:
                t = e.get('type', 'sphere')
                n = {'sphere': 1, 'capsule': 2, 'cylinder': 2, 'box': 3, 'ellipsoid': 3, 'plane': 3}.get(t, len(s))
                s = s.copy(); s[:n] *= k; e.set('size', _f(s))
            fb = _vec(e, 'fromto')
            if fb is not None: e.set('fromto', _f(fb * k))
        if tag == 'inertial':
            p = _vec(e, 'pos')
            if p is not None: e.set('pos', _f(p * k))
        if tag == 'joint':
            p = _vec(e, 'pos')
            if p is not None: e.set('pos', _f(p * k))

    bodies = {b.get('name'): b for b in root.iter('body')}
    geoms = [g for g in root.iter('geom')]

    # ---- skeletal frame proportions (lateral / segment factors), then a vertical re-fit to the target height
    # shoulders, hips
    for s, sgn in (('L', 1), ('R', -1)):
        b = bodies[s + '_hip_yaw']; p = _vec(b, 'pos'); p[1] *= fr['hip_w']; b.set('pos', _f(p))
        b = bodies[s + '_shoulder_pitch']; p = _vec(b, 'pos'); p[1] *= fr['shoulder_w']; b.set('pos', _f(p))
        # segment lengths: child body offsets along z
        for child, key in ((s + '_shank', 'thigh'), (s + '_ankle', 'shank'), (s + '_forearm', 'upper_arm'), (s + '_wrist_a', 'forearm')):
            b = bodies[child]; p = _vec(b, 'pos'); p[2] *= fr[key]; b.set('pos', _f(p))
    # Q-angle: frontal-plane femur inclination. Reference legs are vertical, so the male 12 deg is the reference; the extra
    # female Q-angle moves the knee medially by thigh_len * tan(dQ) (dQ = 5 deg), the shank and foot follow (the ankle stays
    # under the knee line: the shank is vertical), which narrows the knee spacing of the female frame.
    thigh_len = abs(_vec(bodies['L_shank'], 'pos')[2])
    dq = math.radians(fr['q_angle_deg'] - FRAMES['male']['q_angle_deg'])
    knee_med = thigh_len * math.tan(dq)
    # carrying angle: extra lateral (outward) offset of the forearm / hand line at the wrist
    fore_len = abs(_vec(bodies['L_wrist_a'], 'pos')[2])
    dc = math.radians(fr['carry_angle_deg'] - FRAMES['male']['carry_angle_deg'])
    carry_lat = fore_len * math.tan(dc)
    for s, sgn in (('L', 1), ('R', -1)):
        b = bodies[s + '_shank']; p = _vec(b, 'pos'); p[1] += -sgn * knee_med; b.set('pos', _f(p))
        b = bodies[s + '_wrist_a']; p = _vec(b, 'pos'); p[1] += sgn * carry_lat; b.set('pos', _f(p))

    # geom shapes: limb geoms stretch with their segment; torso / pelvis widths and depths; hands; feet and toes
    parent = {}
    for b in root.iter('body'):
        for g in b.findall('geom'): parent[g] = b.get('name')
    for g in geoms:
        bn = parent.get(g, ''); n = g.get('name') or ''
        stem = bn[2:] if bn[:2] in ('L_', 'R_') else bn
        s = _vec(g, 'size'); p = _vec(g, 'pos')
        t = g.get('type', 'sphere')
        if s is None: continue
        if bn == 'pelvis':
            if n == 'pelvis_col0' or n.startswith('pelvis_m'):
                # torso / ribcage box: y = width, x = depth. Hip motor marker boxes sit at the hip joints.
                if '_m0' in n or '_m2' in n or '_m1' in n or '_m3' in n:
                    if p is not None: p[1] *= fr['hip_w'] if ('_m0' in n or '_m2' in n) else fr['shoulder_w']
                else:
                    s[1] *= fr['ribcage_w']; s[0] *= fr['pelvis_d']
                    if n == 'pelvis_m8_fill': s[1] = s[1]   # fill keeps its own width scaled the same way
        elif stem in ('thigh',):
            s[2] *= fr['thigh']
            if p is not None: p[2] *= fr['thigh']
        elif stem in ('shank', 'ankle'):
            if t == 'box': s[2] *= fr['shank']
            elif t == 'cylinder': s[0] *= fr['shank']; s[1] *= fr['shank']   # stage gear cylinder
            if p is not None: p[2] *= fr['shank']
        elif stem == 'upper_arm':
            s[2] *= fr['upper_arm']
            if p is not None: p[2] *= fr['upper_arm']
        elif stem in ('forearm', 'wrist_a', 'wrist_b'):
            s[2] *= fr['forearm']
            if p is not None: p[2] *= fr['forearm']
        elif stem == 'hand':
            s[2] *= fr['hand_len']; s[1] *= fr['hand_w']
            if p is not None: p[2] *= fr['hand_len']
        elif stem == 'foot' or stem.startswith('toe'):
            if t == 'box':
                s[0] *= fr['foot_len']; s[1] *= fr['foot_w']
            elif t == 'cylinder':   # rolling heel sole: radius (x/z) by foot length, half-length along y by foot width
                s[0] *= fr['foot_len']; s[1] *= fr['foot_w']
            elif t == 'capsule':    # ball sole: radius by foot length, half-length along its axis by foot width
                s[0] *= fr['foot_len']; s[1] *= fr['foot_w']
            if p is not None: p[0] *= fr['foot_len']; p[1] *= fr['foot_w']
        g.set('size', _f(s))
        if p is not None: g.set('pos', _f(p))
    for s_, sgn in (('L', 1), ('R', -1)):
        for i in range(1, 6):
            b = bodies['%s_toe%d' % (s_, i)]; p = _vec(b, 'pos'); p[0] *= fr['foot_len']; p[1] *= fr['foot_w']; b.set('pos', _f(p))

    # ---- masses: uniform k^3 (same construction density), frame mass factor, HD factor; segment redistribution for the frame
    hd_k = HD_MASS_K if tier == 'hd' else 1.0
    base_k = k ** 3 * fr['mass_k'] * hd_k
    inertials = []
    for b in root.iter('body'):
        ine = b.find('inertial')
        if ine is not None: inertials.append((b.get('name'), ine))
    seg_mult = {nm: fr['seg_mass'][_seg_of(nm)] for nm, _ in inertials}
    m_scaled = {nm: float(ine.get('mass')) * base_k * seg_mult[nm] for nm, ine in inertials}
    # keep the frame mass factor exact: renormalise the redistribution so the total stays k^3 * mass_k * hd_k * ref mass
    target_total = R.mass * base_k
    renorm = target_total / sum(m_scaled.values())
    for nm, ine in inertials:
        m_old = float(ine.get('mass')); m_new = m_scaled[nm] * renorm
        ine.set('mass', '%.7g' % m_new)
        di = _vec(ine, 'diaginertia')
        if di is not None:
            # inertia scales with mass and length^2 (uniform k; segment factors are small)
            ine.set('diaginertia', _f(di * (m_new / m_old) * k ** 2))
        fi = _vec(ine, 'fullinertia')
        if fi is not None: ine.set('fullinertia', _f(fi * (m_new / m_old) * k ** 2))

    # ---- skin sleeve tendons: stiffness ~ length^3 (E r^2 t), damping likewise; springlength is an angle (unchanged)
    for t in root.iter('fixed'):
        for a in ('stiffness', 'damping'):
            v = t.get(a)
            if v is not None: t.set(a, _f(float(v) * k ** 3 * (HD_SKIN_MM[tier] / HD_SKIN_MM['standard'] if tier == 'hd' else 1.0)))
    # ---- actuators: torque capacity scales with k^4 for a dynamically similar machine (mass k^3 x lever k); ESTIMATE sizing only
    for a in root.iter('general'):
        for attr in ('ctrlrange', 'forcerange'):
            v = _vec(a, attr)
            if v is not None: a.set(attr, _f(v * k ** 4 * fr['mass_k'] * hd_k))
    for j in root.iter('joint'):
        v = j.get('damping')
        if v is not None: j.set('damping', _f(float(v) * k ** 4))

    # ---- self-collision as in the kung fu harness (ea87103): body collision geoms conaffinity 3, skin pad solref,
    #      parent-child + adjacent socket excludes
    if self_collide:
        for g in geoms:
            if g.get('name') == 'floor': continue
            ct = g.get('contype', '2')
            if ct == '2':
                if (g.get('name') or '').endswith('_sole_heel'):
                    # the rolling-heel sole cylinder (r 0.442 m at FS-L) reaches up past the shank and thigh; in the reference it only
                    # meets the floor (conaffinity 1). Keep it floor-only (contype 0 / conaffinity 1: floor is contype 1; body geoms are contype 2) so it
                    # does not create false body-to-body contacts; the heel / forefoot / ball pads carry the foot contacts.
                    g.set('contype', '0'); g.set('conaffinity', '1')
                else:
                    g.set('conaffinity', '3'); g.set('solref', '%g 1' % SKIN_SOLE_TC)
        contact = root.find('contact')
        if contact is None: contact = ET.SubElement(root, 'contact')
        have = {frozenset((e.get('body1'), e.get('body2'))) for e in contact.findall('exclude')}
        names = set(bodies)
        pairs = []
        for b in root.iter('body'):
            for c in b.findall('body'):
                pairs.append((b.get('name'), c.get('name')))
        pairs += [p for p in SELF_ADJACENT if p[0] in names and p[1] in names]
        for b1, b2 in pairs:
            if frozenset((b1, b2)) in have: continue
            ET.SubElement(contact, 'exclude', body1=b1, body2=b2); have.add(frozenset((b1, b2)))

    code = ('FS-HD-' if tier == 'hd' else 'FS-')
    root.set('model', 'unit1_fullsize_%s%s_%s_%d' % ('HD_' if tier == 'hd' else '', sex, band.replace('-', ''), round(h_mm)))
    xml = ET.tostring(root, encoding='unicode')

    # ---- vertical re-fit: sex segment factors change the standing height slightly; scale every length by c so that the
    #      sole-to-crown standing height equals the target exactly (joint axes, limits and angles unchanged)
    m = mujoco.MjModel.from_xml_string(xml); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
    lo, hi = vertical_extent(m, d)
    c = (h_mm / 1000.0) / (hi - lo)
    if abs(c - 1) > 1e-12:
        xml = _uniform_scale_xml(xml, c)
    params = dict(height_mm=h_mm, band=band, band_fraction=round(band_fraction(h_mm), 4), tier=tier, sex=sex,
                  scale_vs_ref_extent=round(k, 5), vertical_refit=round(c, 5), hd_mass_k=hd_k, frame=dict(fr))
    return xml, params


def _uniform_scale_xml(xml, c):
    root = ET.fromstring(xml)
    for e in root.iter():
        tag = e.tag
        if tag in ('body', 'geom', 'site', 'camera', 'light', 'inertial', 'joint'):
            p = _vec(e, 'pos')
            if p is not None: e.set('pos', _f(p * c))
        if tag == 'geom':
            s = _vec(e, 'size')
            if s is not None:
                t = e.get('type', 'sphere')
                n = {'sphere': 1, 'capsule': 2, 'cylinder': 2, 'box': 3, 'ellipsoid': 3, 'plane': 3}.get(t, len(s))
                s = s.copy(); s[:n] *= c; e.set('size', _f(s))
        if tag == 'inertial':
            mv = e.get('mass')
            if mv is not None: e.set('mass', '%.7g' % (float(mv) * c ** 3))
            di = _vec(e, 'diaginertia')
            if di is not None: e.set('diaginertia', _f(di * c ** 5))
            fi = _vec(e, 'fullinertia')
            if fi is not None: e.set('fullinertia', _f(fi * c ** 5))
    for j in root.iter('joint'):
        v = j.get('damping')
        if v is not None: j.set('damping', _f(float(v) * c ** 4))
    for t in root.iter('fixed'):
        for a in ('stiffness', 'damping'):
            v = t.get(a)
            if v is not None: t.set(a, _f(float(v) * c ** 3))
    for a in root.iter('general'):
        for attr in ('ctrlrange', 'forcerange'):
            v = _vec(a, attr)
            if v is not None: a.set(attr, _f(v * c ** 4))
    return ET.tostring(root, encoding='unicode')


def variant_name(h_mm, tier, sex):
    tier_code = {1524.0: 'S', 1676.0: 'M', 1830.0: 'L'}.get(float(h_mm), '%d' % round(h_mm))
    return 'FS-%s%s-%s' % ('HD-' if tier == 'hd' else '', tier_code, sex)


def write_variant(h_mm, tier='standard', sex='male', out=None):
    xml, params = build_xml(h_mm, tier, sex)
    os.makedirs(CACHE, exist_ok=True)
    out = out or os.path.join(CACHE, variant_name(h_mm, tier, sex) + '.xml')
    with open(out, 'w') as f: f.write(xml)
    return out, params


# ---------------------------------------------------------------------------------------------------------------- static checks
def _jid(m, n): return mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)

def set_start_pose(m, d, roll_deg=START_ROLL_DEG, stance=True):
    mujoco.mj_resetData(m, d)
    st = ref().meta['stance']
    if stance:
        for s in 'LR':
            d.qpos[m.jnt_qposadr[_jid(m, s + '_hip_pitch')]] = st['q_hip']
            d.qpos[m.jnt_qposadr[_jid(m, s + '_knee')]] = st['q_knee']
            d.qpos[m.jnt_qposadr[_jid(m, s + '_ankle_pitch')]] = st['q_ankle']
    r = math.radians(roll_deg)
    d.qpos[m.jnt_qposadr[_jid(m, 'L_shoulder_roll')]] = r
    d.qpos[m.jnt_qposadr[_jid(m, 'R_shoulder_roll')]] = -r
    mujoco.mj_forward(m, d)
    # put the lowest point on the floor
    lo, hi = vertical_extent(m, d)
    d.qpos[2] -= lo
    mujoco.mj_forward(m, d)

def excluded_pairs(m):
    out = set()
    for i in range(m.nexclude):
        sig = int(m.exclude_signature[i]); out.add(frozenset((sig >> 16, sig & 0xffff)))
    return out

def self_clearance(m, d):
    """Minimum signed distance between body collision geoms that can collide with each other (non-excluded pairs)."""
    ex = excluded_pairs(m)
    cols = [g for g in range(m.ngeom) if m.geom_type[g] != mujoco.mjtGeom.mjGEOM_PLANE and (m.geom_contype[g] & 2 or m.geom_conaffinity[g] & 2)
            and (m.geom_contype[g] or m.geom_conaffinity[g])]
    best = (1e9, None); ncon_self = 0
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            g1, g2 = cols[i], cols[j]; b1, b2 = int(m.geom_bodyid[g1]), int(m.geom_bodyid[g2])
            if b1 == b2 or frozenset((b1, b2)) in ex: continue
            if not ((m.geom_contype[g1] & m.geom_conaffinity[g2]) or (m.geom_contype[g2] & m.geom_conaffinity[g1])): continue
            dist = mujoco.mj_geomDistance(m, d, g1, g2, 1.0, None)
            if dist < best[0]:
                best = (dist, (mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g1), mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g2)))
    for c in range(d.ncon):
        b1 = int(m.geom_bodyid[d.contact[c].geom1]); b2 = int(m.geom_bodyid[d.contact[c].geom2])
        if b1 != 0 and b2 != 0: ncon_self += 1
    return best[0], best[1], ncon_self

def arm_leg_clearance(m, d):
    """Minimum distance between an arm geom (upper arm, forearm, hand) and a leg / pelvis geom."""
    ex = excluded_pairs(m)
    def nm(g): return mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g) or ''
    cols = [g for g in range(m.ngeom) if m.geom_type[g] != mujoco.mjtGeom.mjGEOM_PLANE and m.geom_bodyid[g] != 0 and m.geom_contype[g]]
    arm = lambda n: any(x in n for x in ('upper_arm_col', 'forearm_col', 'hand_col'))
    leg = lambda n: any(x in n for x in ('thigh_col', 'shank_col', 'pelvis_col', 'sole_', 'toe'))
    best = (1e9, None)
    for g1 in cols:
        for g2 in cols:
            if g1 >= g2: continue
            n1, n2 = nm(g1), nm(g2)
            if not ((arm(n1) and leg(n2)) or (arm(n2) and leg(n1))): continue
            b1, b2 = int(m.geom_bodyid[g1]), int(m.geom_bodyid[g2])
            if frozenset((b1, b2)) in ex: continue
            if not ((m.geom_contype[g1] & m.geom_conaffinity[g2]) or (m.geom_contype[g2] & m.geom_conaffinity[g1])): continue
            dd = mujoco.mj_geomDistance(m, d, g1, g2, 1.0, None)
            if dd < best[0]: best = (dd, (n1, n2))
    return best

def lateral_widths(m, d):
    def ypos(n): return float(d.xpos[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, n)][1])
    shoulder = abs(ypos('L_shoulder_pitch') - ypos('R_shoulder_pitch')) * 1000
    hip = abs(ypos('L_hip_yaw') - ypos('R_hip_yaw')) * 1000
    knee = abs(ypos('L_shank') - ypos('R_shank')) * 1000
    pg = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, 'pelvis_col0')
    rib = 2 * float(m.geom_size[pg][1]) * 1000; pd = 2 * float(m.geom_size[pg][0]) * 1000
    return dict(shoulder_width_mm=shoulder, hip_width_mm=hip, knee_spacing_mm=knee, ribcage_width_mm=rib, pelvis_depth_mm=pd)

def check_variant(h_mm, tier, sex):
    out, params = write_variant(h_mm, tier, sex)
    warn = []
    m = mujoco.MjModel.from_xml_path(out); d = mujoco.MjData(m)
    # upright standing height (qpos0, all joints 0)
    mujoco.mj_resetData(m, d); mujoco.mj_forward(m, d)
    lo, hi = vertical_extent(m, d); standing = (hi - lo) * 1000
    # start pose: stance legs + 11 deg outward shoulder roll
    set_start_pose(m, d)
    lo2, hi2 = vertical_extent(m, d)
    com = d.subtree_com[1]
    clr, pair, nself = self_clearance(m, d)
    arm_clr, arm_pair = arm_leg_clearance(m, d)
    finite = bool(np.all(np.isfinite(d.qpos)) and np.all(np.isfinite(d.xpos)) and np.all(np.isfinite(m.body_inertia)) and np.all(np.isfinite(d.subtree_com)))
    row = dict(variant=variant_name(h_mm, tier, sex), target_height_mm=h_mm, band=params['band'], tier=tier, sex=sex,
               standing_height_mm=round(standing, 2), height_err_mm=round(standing - h_mm, 3),
               start_pose_height_mm=round((hi2 - lo2) * 1000, 2),
               total_mass_kg=round(float(m.body_mass.sum()), 2),
               com_height_mm=round(float(com[2] - lo2) * 1000, 1), com_height_frac=round(float(com[2] - lo2) / (hi2 - lo2), 4),
               **{k_: round(v, 1) for k_, v in lateral_widths(m, d).items()},
               self_contacts_start_pose=nself, min_clearance_mm=round(clr * 1000, 2), min_clearance_pair=pair,
               arm_leg_clearance_mm=round(arm_clr * 1000, 2), arm_leg_pair=arm_pair,
               nexclude=int(m.nexclude), njnt=int(m.njnt), nu=int(m.nu), finite=finite, xml=out)
    return row

CORE = [(h, t, s) for h in (1524.0, 1676.0, 1830.0) for t in ('standard', 'hd') for s in ('male', 'female')]
MID = [(1600.0, 'standard', 'male'), (1600.0, 'standard', 'female'), (1753.0, 'standard', 'male'), (1753.0, 'standard', 'female')]

def verify_rows():
    return [check_variant(*c) for c in CORE + MID]

def verify(out_json=None):
    rows = verify_rows()
    refm = ref()
    summary = dict(reference=dict(xml=os.path.relpath(REF_XML, os.path.dirname(os.path.dirname(HERE))), mass_kg=round(refm.mass, 2),
                                  sole_to_crown_qpos0_mm=round(refm.sole_to_crown_mm, 2)),
                   hd_mass_k=HD_MASS_K, rows=rows)
    for r in rows:
        print('%-18s %-13s H %7.2f (err %+.3f)  mass %6.2f kg  CoM %6.1f mm (%.3f H)  shoulder %5.1f  hip %5.1f  knee %5.1f  rib %5.1f  self-contacts %d  min clr %6.2f mm %s  arm-leg %6.2f mm %s  excl %d  finite %s' % (
            r['variant'], r['band'], r['standing_height_mm'], r['height_err_mm'], r['total_mass_kg'], r['com_height_mm'], r['com_height_frac'],
            r['shoulder_width_mm'], r['hip_width_mm'], r['knee_spacing_mm'], r['ribcage_width_mm'], r['self_contacts_start_pose'],
            r['min_clearance_mm'], r['min_clearance_pair'], r['arm_leg_clearance_mm'], r['arm_leg_pair'], r['nexclude'], r['finite']))
    if out_json:
        json.dump(summary, open(out_json, 'w'), indent=1)
    return summary


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'verify':
        verify(a[1] if len(a) > 1 else None)
    elif a[0] == 'build':
        out, params = write_variant(float(a[1]), a[2], a[3], a[4] if len(a) > 4 else None)
        print(out); print(json.dumps(params, indent=1))
    elif a[0] == 'visual':
        from fullsize_parametric_visual import make_visual
        make_visual(a[1])
    else:
        print(__doc__)
