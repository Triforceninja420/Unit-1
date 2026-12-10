"""Raised swing-end knee speed bar (Craig, 2026-12-10 12:10 AM PT): the numbers in docs/mechanical/GAIT_GAP_PROPOSAL.md 2.1.2 and
docs/overview/SIZE_LADDER_PROPOSAL.md 6.4 are the generated ones, the bar is the Froude-scaled calibrated peak, and the pass/miss
statements follow from the model."""
import math
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
import swing_speed_bar as B  # noqa: E402


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_generated_block_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "swing_speed_bar.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_the_bar_is_the_scaled_calibrated_peak():
    assert abs(B.PEAK_HUMAN - 372.36 * 292.7 / 278.82) < 0.3             # section 2.1.1 calibration
    assert [round(B.bar(n)) for n in B.ORDER] == [770, 742, 718, 695, 675, 675]
    assert [round(B.old_bar(n)) for n in B.ORDER] == [576, 556, 537, 521, 505, 505]
    for n in B.ORDER:
        assert abs(B.bar(n) * math.sqrt(B.A.SIZES[n]["H"] / 1740) - 390.9) < 1e-9


def test_pass_and_miss_at_the_stated_voltages():
    r = {n: [B.ak45_dps(n, V) / B.bar(n) for V in (18.0, 21.0, 22.2)] for n in B.ORDER}
    assert all(v[0] < 1.0 for v in r.values())                           # nothing meets it at the 18.0 V cut
    assert all(v[2] > 1.0 for v in r.values())                           # everything meets it at 22.2 V
    assert [n for n in B.ORDER if r[n][1] >= 1.0] == ["M", "HD-M", "L", "HD"]
    assert abs(r["S"][1] - 0.950) < 0.002 and abs(r["HD-S"][1] - 0.981) < 0.002


def test_voltage_needed_is_consistent_with_the_speed_model():
    for n in B.ORDER:
        assert abs(B.ak45_dps(n, B.v_needed(n)) - B.bar(n)) < 1e-6


def test_documents_state_the_decision_and_the_numbers():
    g, s = read("docs/mechanical/GAIT_GAP_PROPOSAL.md"), read("docs/overview/SIZE_LADDER_PROPOSAL.md")
    assert "770 / 742 / 718 / 695 / 675 / 675" in g and "770 / 742 / 718 / 695 / 675 / 675" in s
    assert "meets the raised bar at all six sizes" in g and "misses S (95.0 % of the bar" in g
    assert "CMD_SLEW_DPS" in g and "925" in g                           # firmware slew limit below the new bar, documented not edited
    assert "Raised 2026-12-10, 12:10 AM PT" in g
