"""Human reference values for the Intermediate and Challenging tiers and the hand: knee moment per kg of body mass,
finger-joint speed, grip and pinch force, single-leg stance and sit-to-stand time. Every number is typed from a public
source (cited per block); the summary functions only compute medians, ranges and unit conversions, so the tests can
recompute every derived figure. Nothing here is measured on the robot.

Knee moment source: Zhang L, Liu G, Han B, Wang Z, Yan Y, Ma J, Wei P. Knee Joint Biomechanics in Physiological Conditions and
How Pathologies Can Affect It: A Systematic Review. Appl Bionics Biomech 2020;2020:7451683, doi 10.1155/2020/7451683
(open access, PMC7160724), Tables 2, 5, 8 and 11 (peak sagittal knee extension moment of each cited study, N.m per kg of
body mass; each row is one study's group mean, so the median here is a median of study means, not of subjects).
Usage: python bom/human_reference_values.py"""
import statistics

# ---- knee moment, N.m/kg (Zhang et al. 2020) ----------------------------------------------------------------
# Level walking, Table 2: E = first peak knee extension moment (early stance), G = second peak (late stance).
# (study, speed m/s or None, E, G)
WALK = [("Collins", 1.25, 0.556, 0.207), ("Shamaei", 1.25, 0.335, 0.102), ("Zheng", 1.2, 0.571, 0.114),
        ("Mooney and Herr", 1.4, 0.766, 0.189), ("Blazkiewicz", None, 0.263, 0.225), ("Ding", 1.25, 0.777, 0.204),
        ("Winter / Li", 1.3, 0.517, 0.189), ("Yang", 1.0, 0.129, 0.101), ("Dijk", 1.11, 0.945, 0.466),
        ("Briggs", None, 0.534, 0.190)]
# Running, Table 5: (study, speed m/s, E, G); E is the largest extension moment
RUN = [("Zheng", 2.1, 1.157, 0.274), ("Zheng", 2.8, 1.749, 0.320), ("Hamner and Delp", 2.0, 1.798, 0.135),
       ("Hamner and Delp", 3.0, 2.159, 0.269), ("Hamner and Delp", 4.0, 2.402, 0.405), ("Hamner and Delp", 5.0, 2.430, 0.585),
       ("Dollar and Herr", 3.2, 1.571, 0.175), ("Elliott", 3.5, 2.196, 0.248), ("Sobhani", 2.48, 2.574, 0.307)]
# Stairs, Table 8, one row per study (the 17.0 x 29.0 cm stair for Riener): ascent E, descent G (the descent peak is the
# second peak, late stance, while the leg lowers the body)
STAIRS = [("Riener / Joudzadeh 17.0 x 29.0 cm", 1.093, 1.345), ("McFadyen and Winter 22 x 28", 1.409, 1.620),
          ("Zhang 18 x 28", 0.588, 1.106), ("Musselman 15 x 26", 0.921, 1.012),
          ("Protopapadaki 18 x 28.5", 0.454, 0.365), ("Law 17 x 28", 0.899, 1.006)]
# Sit-to-stand, Table 11 (the review prints "running" in that table's caption but the table sits in its sit-to-stand section
# and lists the sit-to-stand studies): peak knee extension moment
STS = [("Wu", 2.187), ("Hurley", 0.619), ("Yoshioka", 1.087), ("Spyropoulos", 1.132), ("Karavas", 1.293),
       ("Bowser", 0.901), ("Kamali", 1.126), ("Schofield", 0.679), ("Robert", 1.136)]
STS_YOSHIOKA_RANGE = (0.51, 1.97)      # peak knee moment over 5 million computed rises, N.m/kg (Yoshioka 2007, PMC1929086)
STS_KNEE_PLUS_HIP_MIN = 1.53           # hip + knee peaks sum, N.m/kg, same paper
SQUAT_KNEE_NJT = (0.78, 0.17)          # N.m/kg mean, SD, squat net joint torque (PMC8512761, as read in a search summary)

# ---- finger joints, Li et al., Biomimetics 2023;8(2):244 (22 adults, 28.3 +- 6.4 y, sensory glove), Table 3 -------------------
FINGER_PEAK_VEL = {   # deg/s, mean and SD: (flexion, extension)
    "thumb IP": ((737.72, 196.48), (752.26, 191.66)), "thumb MCP": ((374.51, 153.94), (335.56, 104.16)),
    "long finger DIP": ((1110.37, 255.91), (1144.39, 221.80)), "long finger PIP": ((1393.99, 296.77), (1368.30, 294.90)),
    "long finger MCP": ((1260.49, 332.57), (1269.66, 243.50))}

# ---- grip and pinch, Mathiowetz et al., Arch Phys Med Rehabil 1985;66:69-74 (638 adults, Milwaukee; dynamometer and pinch gauge),
# ages 20-29, RIGHT hand, mean and SD in pounds-force, as compiled by T. Armstrong, Univ. of Michigan, websites.umich.edu/~tja/strength
LBF_N = 4.4482216152605
MATHIOWETZ_20_29_R = {   # (men mean, men SD, women mean, women SD), lbf
    "grip": (120.9, 21.8, 72.5, 14.4), "tip pinch": (18.2, 3.8, 11.5, 2.0),
    "key (lateral) pinch": (26.4, 4.3, 17.7, 2.1), "palmar pinch": (26.3, 4.8, 17.5, 2.8)}

# ---- balance and rising ------------------------------------------------------------------------------------------
UNIPEDAL_EYES_OPEN_18_39_S = 43.3      # mean seconds, 18-39 y, 549 adults, best of 3 44.7 s (Springer et al., J Geriatr Phys Ther 2007;30:8-15)
STS_YOUNG_MAX_S = 2.0                  # "STS movement times of young people are generally less than 2 s" (PMC2771026, introduction)

# ---- running knee angle, Table 4 (first peak flexion in stance A, second peak flexion in swing C), deg -----------------
RUN_KNEE_ANGLE = [("Hamner and Delp", 2.0, 42, 85), ("Hamner and Delp", 3.0, 44, 103), ("Hamner and Delp", 5.0, 47, 129),
                  ("Zheng", 2.1, 36, 80), ("Elliott", 3.5, 44, 105), ("Sobhani", 2.48, 48, 86)]


def stats(values):
    v = sorted(values)
    return dict(n=len(v), median=statistics.median(v), mean=statistics.fmean(v), min=v[0], max=v[-1])


def knee_moment_summary():
    return {"level walking, first peak E": stats([w[2] for w in WALK]),
            "level walking, second peak G": stats([w[3] for w in WALK]),
            "stair ascent, peak E": stats([s[1] for s in STAIRS]),
            "stair descent, peak G": stats([s[2] for s in STAIRS]),
            "running, peak E (2.0-5.0 m/s)": stats([r[2] for r in RUN]),
            "running, peak E (2.0-3.5 m/s)": stats([r[2] for r in RUN if r[1] <= 3.5]),
            "sit-to-stand, peak E": stats([s[1] for s in STS])}


def force_summary():
    out = {}
    for k, (m, sdm, w, sdw) in MATHIOWETZ_20_29_R.items():
        out[k] = dict(men_N=m * LBF_N, men_sd_N=sdm * LBF_N, women_N=w * LBF_N, women_sd_N=sdw * LBF_N,
                      men_kgf=m * 0.45359237, women_kgf=w * 0.45359237)
    return out


def scaled_knee_bar(human_nm_per_kg, height_mm, human_height_mm=1740.0):
    """Required peak knee moment per kg for a robot of the given height: moment / mass follows g x length, so the
    human value scales with the height ratio (the Froude rule of sim/mujoco/basic_report.py)."""
    return human_nm_per_kg * height_mm / human_height_mm


if __name__ == "__main__":
    for k, v in knee_moment_summary().items():
        print(k, {a: round(b, 3) for a, b in v.items()})
    for k, v in force_summary().items():
        print(k, {a: round(b, 1) for a, b in v.items()})
