"""Human baselines for the Unit-1 tier tests. Every number carries its source; anything without a source is None
and marked TBD. 'Absolute' values are adult human values; the robot (H = 516 mm at size M) is compared against them
as-is (Craig's bar: meet or exceed human data). Height- or Froude-scaled values are reported only as information."""

BASIC = {
    "quiet_standing": dict(
        metric="CoP sway path length over 30 s, eyes open, bipedal stance (lower is better)",
        value=250.0, sd=116.0, unit="mm / 30 s",
        extra=dict(ellipse_area_mm2=125.0, ellipse_area_sd=82.0, mean_velocity_mm_s=250.0 / 30),
        source="Becker et al. 2025, BMC Sports Sci Med Rehabil, 173 adults aged 18-30, force plate, eyes open, 30 s",
        url="https://link.springer.com/article/10.1186/s13102-025-01128-z",
        note="mean velocity derived = path / 30 s. Prieto et al. 1996 (IEEE TBME 43:956) defines the CoP measures; "
             "its values were not retrieved."),
    "weight_shift": dict(
        metric="lateral / fore-aft limits of stability (CoM excursion as % of base of support)",
        value=None, unit="%", source="TBD",
        note="TBD: Holbein-Jenny et al. 2007 (Ergonomics 50:631) functional stability limits are paywalled; "
             "no open-access value retrieved. Robot result is measured and reported without a pass/fail."),
    "slow_walk": dict(
        metric="walking speed, slow condition (higher is better)",
        value=0.95, unit="m/s",
        source="Comfortable speed, men 20-29: 1.36 m/s (Bohannon & Andrews 2011, Physiotherapy 97:182, meta-analysis); "
               "slow = 70 % of comfortable per the Fukuchi et al. 2018 gait-dataset protocol (PeerJ 6:e4640)",
        url="https://peerj.com/articles/4640/",
        note="0.95 = 0.70 x 1.36 (derived). Gait start and stop must complete without a fall (no numeric baseline: TBD)."),
    "turn_in_place_90": dict(
        metric="90 deg turn: duration and number of steps (lower is better)",
        value=1.53, unit="s", extra=dict(steps=3.40),
        source="Young adults, 90 deg turn at slow speed (turning around a rod while walking, not in place: proxy), "
               "Frontiers in Human Neuroscience 2024, doi 10.3389/fnhum.2024.1269772",
        url="https://www.frontiersin.org/articles/10.3389/fnhum.2024.1269772",
        note="PROXY: walking turn, not an in-place turn; normal-speed turn 1.46 s / 3.75 steps."),
    "forward_reach": dict(
        metric="functional reach distance (higher is better)",
        value=0.424, sd=0.048, unit="m",
        extra=dict(women_m=0.371, men_height_scaled_frac=None),
        source="Duncan et al. 1990, J Gerontol 45:M192, ages 20-40: men 16.7 +/- 1.9 in, women 14.6 +/- 2.2 in",
        url="https://doi.org/10.1093/geronj/45.6.M192",
        note="height-scaled comparison needs the subjects' stature, which was not retrieved (TBD); an ESTIMATE using "
             "1.77 m gives 0.24 H."),
    "arm_swing": dict(
        metric="arm swing range (peak-to-peak) and peak angular velocity at 0.9 Hz (higher or equal is the bar)",
        value=16.0, unit="deg p2p", extra=dict(peak_vel_deg_s=57.0, at_4kmh_deg=36.0, at_4kmh_vel=122.0),
        source="Romijnders / Warmerdam et al. 2020, Sensors 20:5963 (treadmill 2 km/h: 16 deg, 57 deg/s; "
               "3 km/h: 23 deg, 84 deg/s; 4 km/h: 36 deg, 122 deg/s; ~0.9 Hz)",
        url="https://www.mdpi.com/1424-8220/20/20/5963",
        note="human values are measured during walking; the robot swings while standing (walking was not stable)."),
}


# Basic forward-reach bar per size (Craig, 2026-12-10 5:42 AM PT, audit pick 5: "What the body reaches now"). The Basic pass/fail
# reach bar is the reach the current body reaches under the Basic test's 45 deg tilt rule, per size, from the whole-body audit
# (docs/sim/BODY_AUDIT.md Part 3 "static bound (45 deg tilt)", sim/mujoco/results/reach_bound.json tilt_limit_45, lean 42.5 deg), rounded to
# 0.1 mm. ESTIMATES (statics, mid mass). The human functional reach (0.424 m x H / 1740, Duncan et al. 1990) stays the
# later-tier goal and is still reported for information: BASIC["forward_reach"]["value"] is unchanged.
BASIC_REACH_BAR_M = {"S": 0.0875, "HD-S": 0.0871, "M": 0.0943, "HD-M": 0.0882, "L": 0.0937, "HD": 0.0887}
BASIC_REACH_BAR_SOURCE = ("Craig 2026-12-10 5:42 AM PT (audit pick 5): Basic reach bar = what the body reaches now; values = "
                          "sim/mujoco/results/reach_bound.json tilt_limit_45 per size (docs/sim/BODY_AUDIT.md Part 3), rounded to 0.1 mm")
REACH_HUMAN_GOAL_M = 0.424      # later-tier goal, scaled by H / 1740 at report time


def basic_reach_bar_m(size):
    """Basic-tier forward-reach pass/fail bar for one size, m (Craig 5:42 AM PT). The human value x H / 1740 is the later-tier goal."""
    return BASIC_REACH_BAR_M[size]


# Intermediate and Challenging tiers (added 2026-12-10; the movement lists are Jade's calls for Craig's review). Scaling at
# report time follows basic_report.py: lengths x k, speeds and times x sqrt(k), angles unchanged, torque per kg x k.
INTERMEDIATE = {
    "comfortable_walk": dict(
        metric="walking speed, comfortable condition (higher is better)", value=1.36, unit="m/s",
        source="Comfortable speed, men 20-29: 1.36 m/s (Bohannon & Andrews 2011, Physiotherapy 97:182, meta-analysis); "
               "same source as the Basic slow walk (which takes 70 % of it)",
        note="start and stop must complete without a fall (no numeric baseline: TBD)."),
    "walking_turn_90": dict(
        metric="90 deg turn at normal speed: duration (lower is better)", value=1.46, unit="s", extra=dict(steps=3.75),
        source="Young adults, 90 deg turn at normal speed (turning around a rod while walking, not in place: proxy), "
               "Frontiers in Human Neuroscience 2024, doi 10.3389/fnhum.2024.1269772",
        note="PROXY: a walking turn; the robot turns in place with step pairs."),
    "squat_depth": dict(
        metric="maximum knee flexion in a deep squat (higher is better; angles are not scaled)", value=157.0, sd=6.0, unit="deg",
        extra=dict(heels_down=153.7, heels_down_sd=10.4, knee_njt_nm_kg=(0.78, 0.17)),
        source="Hemmerich et al. 2006 (30 adults, mean age 48.2 y; heels up 157 +- 6, heels down 153.7 +- 10.4), as in "
               "docs/mechanical/GAIT_GAP_PROPOSAL.md section 2.1; squat knee net joint torque 0.78 +- 0.17 N.m/kg (PMC8512761, read in a search summary)",
        note="the design knee range of motion is 135 deg: the bar is a human value, the 135 deg limit is a flagged gap (needs Craig's OK)."),
    "rise_from_squat": dict(
        metric="sit-to-stand time (lower is better; a ceiling, not a mean)", value=2.0, unit="s",
        source="'STS movement times of young people are generally less than 2 s' (PMC2771026, introduction); no mean or SD retrieved",
        note="PROXY: the model has no chair, so the test rises from a held squat; peak knee moment 1.126 N.m/kg median of nine "
             "sit-to-stand studies (docs/mechanical/GAIT_GAP_PROPOSAL.md section 2.1.3)."),
    "bend_to_floor": dict(
        metric="hip flexion reached while bending to the floor (higher is better; angles are not scaled)", value=120.0, unit="deg",
        source="Hip flexion range of motion 0-120 deg (AAOS joint motion ranges, the clinical standard value; not re-fetched in this run)",
        note="hand height above the floor: no sourced human value (TBD)."),
    "single_leg_stance": dict(
        metric="single-leg stance hold time, eyes open (higher is better)", value=43.3, unit="s",
        source="Springer et al. 2007, J Geriatr Phys Ther 30:8-15, adults 18-39 (best of 3 44.7 s, mean of 3 43.3 s; 549 adults all ages), "
               "as summarised by the RehabMeasures Database (sralab.org)",
        note="the clinical test stops at 45 s; the sim window is 30 s, so a hold to the end of the window is a pass only if the scaled bar is below it."),
    "stairs": dict(metric="stair ascent and descent", value=None, unit="", source="TBD",
                   note="needs stair geometry in the MJCF; knee moment references are in docs/mechanical/GAIT_GAP_PROPOSAL.md section 2.1.3."),
}

CHALLENGING = {
    "run_knee_moment": dict(
        metric="peak knee extension moment per kg in running at 2.0-3.5 m/s (the robot must supply it)", value=1.798, unit="N.m/kg",
        source="Median of 7 study means, Zhang et al. 2020, doi 10.1155/2020/7451683, Tables 5 (range 1.157-2.574); bom/human_reference_values.py",
        note="scaled bar = value x k x robot mass; compared with the knee servo's stall torque. Analytic check, not a simulation."),
    "run_knee_flexion": dict(
        metric="peak knee flexion in swing while running, 2.0-5.0 m/s (angles unchanged)", value=85.0, unit="deg",
        extra=dict(at_5ms=129.0), source="Zhang et al. 2020 Table 4 (Hamner and Delp 2.0 m/s: 85 deg, 5.0 m/s: 129 deg)",
        note="compared with the knee range of motion."),
    "vertical_jump": dict(metric="countermovement jump height", value=None, unit="m", source="TBD", note="no source retrieved"),
    "jumping_jack": dict(metric="jumping-jack cadence and completed count", value=None, unit="", source="TBD", note="no source retrieved"),
}
