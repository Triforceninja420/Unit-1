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
