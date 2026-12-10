"""bom/human_reference_values.py: the medians, unit conversions and Froude scaling quoted in docs/mechanical/GAIT_GAP_PROPOSAL.md section
2.1.3 and docs/mechanical/HANDS.md section 5 are recomputed here from the typed source values (no network)."""
import math
import os
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
import human_reference_values as H  # noqa: E402


def read(name):
    import glob
    hit = glob.glob(os.path.join(ROOT, "docs", "**", name), recursive=True)
    return open(hit[0], encoding="utf-8").read()


def test_knee_moment_medians_match_the_doc():
    m = H.knee_moment_summary()
    assert m["level walking, first peak E"]["n"] == 10 and abs(m["level walking, first peak E"]["median"] - 0.545) < 1e-9
    assert abs(m["level walking, second peak G"]["median"] - 0.19) < 1e-3
    assert abs(m["stair ascent, peak E"]["median"] - 0.910) < 1e-3 and abs(m["stair descent, peak G"]["median"] - 1.059) < 1e-3
    assert abs(m["sit-to-stand, peak E"]["median"] - 1.126) < 1e-9 and m["sit-to-stand, peak E"]["n"] == 9
    assert abs(m["running, peak E (2.0-3.5 m/s)"]["median"] - 1.798) < 1e-9 and m["running, peak E (2.0-3.5 m/s)"]["n"] == 7
    d = read("GAIT_GAP_PROPOSAL.md")
    sec = d[d.index("### 2.1.3"):d.index("### 2.2 Actuator data")]
    for k, v in (("Level walking, first peak", "0.545"), ("Stair ascent, peak extension", "0.910"), ("Sit-to-stand, peak extension", "1.126"), ("Running 2.0–3.5", "1.798")):
        line = [l for l in sec.splitlines() if l.startswith("| " + k)][0]
        assert v in line, (k, v)


def test_scaled_bars_and_the_running_finding():
    m = H.knee_moment_summary()
    sizes = [("S", 449, 13.44), ("HD-S", 483, 14.98), ("M", 516, 14.70), ("HD-M", 550, 16.90), ("L", 584, 16.40), ("HD", 584, 17.72)]
    d = read("GAIT_GAP_PROPOSAL.md")
    sec = d[d.index("### 2.1.3"):d.index("### 2.2 Actuator data")]
    run = []
    for n, h, mass in sizes:
        line = [l for l in sec.splitlines() if l.startswith("| %s | %d |" % (n, h))][0]
        cells = [c.strip() for c in line.strip("|").split("|")]
        assert abs(float(cells[2]) - h / 1740) < 0.0006
        assert abs(float(cells[4]) - 7 / mass) < 0.0006
        bar = H.scaled_knee_bar(m["running, peak E (2.0-3.5 m/s)"]["median"], h)
        run.append(bar * mass)
        assert "%.1f)" % (bar * mass) in cells[-1]
        assert bar * mass > 7.0 or n == "S"
        for key in ("level walking, first peak E", "stair ascent, peak E", "stair descent, peak G", "sit-to-stand, peak E"):
            assert H.scaled_knee_bar(m[key]["median"], h) * mass < 7.0
    assert abs(min(run[1:]) - 7.5) < 0.05 and abs(max(run) - 10.7) < 0.05 and run[0] < 7.0


def test_grip_and_pinch_conversions():
    f = H.force_summary()
    assert abs(f["grip"]["men_N"] - 537.8) < 0.1 and abs(f["grip"]["women_N"] - 322.5) < 0.1
    assert abs(f["tip pinch"]["men_N"] - 81.0) < 0.1 and abs(f["key (lateral) pinch"]["men_N"] - 117.4) < 0.1 and abs(f["palmar pinch"]["men_N"] - 117.0) < 0.1
    assert abs(H.LBF_N - 4.448221615) < 1e-8
    d = read("HANDS.md")
    for k in ("538 ± 97 N", "322 ± 64 N", "81 ± 17 N", "117 ± 19 N", "117 ± 21 N", "Mathiowetz"):
        assert k in d, k
    assert "| Grip force, pinch force | TBD" not in d


def test_finger_speeds_match_the_hands_doc_and_joint_lag_stays_tbd():
    d = read("HANDS.md")
    for joint, ((fm, _), _) in H.FINGER_PEAK_VEL.items():
        assert str(round(fm)) in d, joint
    row = [l for l in d.splitlines() if l.startswith("| Joint lag sizes")][0]
    assert "TBD" in row


def test_single_leg_stance_and_sit_to_stand_constants():
    assert H.UNIPEDAL_EYES_OPEN_18_39_S == 43.3 and H.STS_YOUNG_MAX_S == 2.0
    assert abs(H.SQUAT_KNEE_NJT[0] - 0.78) < 1e-12 and H.STS_KNEE_PLUS_HIP_MIN == 1.53
    assert H.scaled_knee_bar(1.0, 870.0) == 0.5 and math.isclose(H.scaled_knee_bar(1.0, 1740.0), 1.0)
