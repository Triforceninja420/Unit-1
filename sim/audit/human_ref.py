"""Human reference values for the whole-body audit (docs/sim/BODY_AUDIT.md). Every number is typed from the source named on
its line; unsourced values are None (TBD). Scaling rules (Jade's call for Craig's review, same family as
sim/mujoco/basic_report.py): k = H_robot / 1740 mm; lengths x k; angles unchanged; times x sqrt(k); speeds x sqrt(k)
(Froude); forces x (robot mass / human mass) and torques x (robot mass / human mass) x k (body-weight-relative, the
repo's 'torque per kg x k' rule); the geometric k^2 force bar is reported beside it as information only."""

H_HUMAN_MM = 1740.0           # the repo's human reference stature (sim/mujoco/basic_report.py)
# Adult (20+) mean body mass, US Aug 2021-Aug 2023: men 199.0 lb, women 171.8 lb (CDC FastStats, Body Measurements)
LB_KG = 0.45359237
M_HUMAN_KG = (199.0 + 171.8) / 2 * LB_KG
M_HUMAN_SRC = "CDC FastStats Body Measurements (adults 20+, Aug 2021-Aug 2023): men 199.0 lb, women 171.8 lb; mean 84.1 kg"
M_HUMAN_URL = "https://www.cdc.gov/nchs/fastats/body-measurements.htm"

# Active range of motion, degrees, AAOS normative values (AAOS 1965, Joint Motion: Method of Measuring and Recording), as
# tabulated by goniometer.io (AAOS chart) and cross-checked against Botman et al. supplementary table (AAOS) and Norkin &
# White Table A.1 (AAOS column).
AAOS_URL = "https://goniometer.io/range-of-motion"
AAOS_URL2 = "https://cdn-links.lww.com/permalink/prsgo/b/prsgo_8_6_2020_04_17_hendriks_gox-d-20-00155r2_sdc1.pdf"
CERVICAL_ROT_ALT_URL = "https://www.physio-pedia.com/Range_of_Motion_Normative_Values"   # 80 deg rotation (VA table)
AAOS_ROM = {
    ("hip_pitch", "flexion"): 120, ("hip_pitch", "extension"): 30,       # Botman/AAOS sdc1 lists extension 20
    ("hip_roll", "abduction"): 45, ("hip_roll", "adduction"): 30,
    ("hip_yaw", "external rotation"): 45, ("hip_yaw", "internal rotation"): 45,
    ("knee", "flexion"): 135, ("knee", "extension"): 0,
    ("ankle_pitch", "dorsiflexion"): 20, ("ankle_pitch", "plantarflexion"): 50,
    ("ankle_roll", "inversion"): 35, ("ankle_roll", "eversion"): 15,
    ("shoulder_pitch", "flexion"): 180, ("shoulder_pitch", "extension"): 60,
    ("shoulder_roll", "abduction"): 180, ("shoulder_roll", "adduction"): 40,
    ("shoulder_yaw", "external rotation"): 90, ("shoulder_yaw", "internal rotation"): 70,
    ("elbow", "flexion"): 150, ("elbow", "extension (hyperextension)"): 0,
    ("forearm_roll", "pronation"): 80, ("forearm_roll", "supination"): 80,
    ("wrist_flex", "flexion"): 80, ("wrist_flex", "extension"): 70,
    ("wrist_dev", "radial"): 20, ("wrist_dev", "ulnar"): 30,
    ("neck_tilt", "flexion"): 45, ("neck_tilt", "extension"): 45,
    ("head_yaw", "left"): 60, ("head_yaw", "right"): 60,               # 80 in the VA / other compilations
    ("neck_side_bend", "each side"): 45,
    ("finger_mcp", "flexion"): 90, ("finger_pip", "flexion"): 100, ("finger_dip", "flexion"): 90,
    ("thumb_mcp", "flexion"): 50, ("thumb_ip", "flexion"): 80, ("thumb_cmc", "abduction"): 70,
}
# Missing degrees of freedom (no joint in the model; parked later-phase items, DECISIONS 2026-12-10), with the human range
MISSING_DOF = [
    ("spine / trunk rotation", "thoracolumbar rotation 30 deg each side (VA table, physio-pedia)"),
    ("spine flexion / extension", "thoracolumbar flexion 90 / extension 30 deg (VA table, physio-pedia)"),
    ("spine side bend", "thoracolumbar lateral flexion 30 deg each side (VA table, physio-pedia)"),
    ("neck side bend", "cervical lateral flexion 45 deg each side (AAOS)"),
    ("shoulder girdle (scapula elevation / protraction)", "TBD (no AAOS value; parked)"),
    ("subtalar ankle (separate axis)", "inversion 35 / eversion 15 deg (AAOS) - the model's ankle roll covers the range on one axis"),
    ("knee rotation", "TBD (not in AAOS chart; parked)"),
    ("finger abduction / spread", "TBD (AAOS MCP abduction not tabulated in the chart used)"),
    ("thumb CMC abduction / opposition", "CMC abduction 70 deg (AAOS); the opposition axis is a design, not in the sim"),
    ("palm cupping (4th/5th metacarpal)", "TBD"),
]

# Visual field, one eye: about 60 deg nasal, 100 temporal, 60 superior, 75 inferior (Spector RH, Visual Fields, in Clinical
# Methods 3rd ed., Butterworths 1990, ch. 116, NCBI Bookshelf NBK220)
VF_URL = "https://www.ncbi.nlm.nih.gov/books/NBK220/"
VF_H_BINOC_DEG = 2 * 100          # temporal + temporal across both eyes
VF_V_DEG = 60 + 75

# Grip and pinch, adults 20-29, right hand (Mathiowetz et al. 1985), men and women, N (bom/human_reference_values.py)
LBF_N = 4.4482216152605
GRIP_URL = "https://websites.umich.edu/~tja/strength/gripStrn.html"
GRIP_N = dict(men=120.9 * LBF_N, women=72.5 * LBF_N)
TIP_PINCH_N = dict(men=18.2 * LBF_N, women=11.5 * LBF_N)
KEY_PINCH_N = dict(men=26.4 * LBF_N, women=17.7 * LBF_N)

# Isometric elbow flexion torque, dominant arm: men 76.7, women 52.5 N.m (van Rijn / systematic review, Table 3, PMC5960876)
ELBOW_FLEX_NM = dict(men=76.7, women=52.5)
ELBOW_URL = "https://pmc.ncbi.nlm.nih.gov/articles/PMC5960876/"
# Shoulder flexion, women 20-26 y, Cybex 60 deg/s: 34.5 N.m (Berg et al. 1985 via isokinetics.net); men: TBD (not retrieved)
SHOULDER_FLEX_NM_WOMEN = 34.5
SHOULDER_URL = "https://isokinetics.net/shoulder-flexion-extension/"

# Segment lengths as a fraction of stature (Drillis & Contini 1966, as in Winter, Biomechanics and Motor Control of Human
# Movement, 4th ed. 2009, Fig. 4.1): shoulder height 0.818, upper arm 0.186, forearm 0.146, hand 0.108 H.
SEG = dict(shoulder_h=0.818, upper_arm=0.186, forearm=0.146, hand=0.108)
SEG_SRC = "Drillis & Contini 1966 segment fractions as in Winter (2009) Biomechanics and Motor Control of Human Movement, Fig. 4.1"


def mean(d):
    return sum(d.values()) / len(d)
