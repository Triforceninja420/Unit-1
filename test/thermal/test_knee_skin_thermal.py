"""Knee skin surface against the 41 C cap (Craig, 2026-12-10 12:10 AM PT): the generated block of docs/thermal/KNEE_THERMAL.md section 7
is current, the central numbers hold, the options order as the doc says, and the doc carries the decision and the open items."""
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
import knee_skin_thermal as K  # noqa: E402


def doc():
    return open(os.path.join(ROOT, "docs", "thermal", "KNEE_THERMAL.md"), encoding="utf-8").read()


def test_generated_block_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "knee_skin_thermal.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_central_numbers():
    net = K.network("S", K.CENTRAL)
    assert abs(net["B0"]["P"] - 1.95) < 0.01                      # what the skin sheds at 41 C, as drawn
    assert abs(net["B0"]["ntc"] - 53.6) < 0.1                     # NTC reading at the cap
    assert abs(net["B0"]["k_eff"] - 3.3) < 0.1                    # skin factor
    assert abs(K.surface_c(1.95) - 41.0) < 0.05
    assert abs(K.tau_max(net["B0"]["P"]) - 0.68) < 0.01


def test_option_ordering():
    for n in K.SIZES:
        net = K.network(n, K.CENTRAL)
        assert net["O2"]["P"] > net["B0"]["P"]                    # plate + sleeve helps
        assert net["O12"]["P"] < net["O2"]["P"]                   # the air gap does not add to the plate
        assert net["O23"]["P"] > net["O2"]["P"]
        assert net["O23"]["P"] < 4.5                              # no passive option gets past about 4 W


def test_craigs_springs_against_the_cap():
    """Table D: with S 0.95, HD-S 0.95 and 1.15 elsewhere, every size meets the cap in the two-leg hold as drawn; the earlier S 0.45 did not."""
    for n in K.SIZES:
        tau = K.A.duty_rows(n, K.DECIDED_TA[n])["stand"]
        assert K.surface_c(K.heat(tau)) < 41.0, n
    tau_old = K.A.duty_rows("S", K.PROPOSED_TA["S"])["stand"]
    assert K.surface_c(K.heat(tau_old)) > 41.0
    assert K.surface_c(K.heat(K.A.duty_rows("HD-S", 0.85)["stand"])) < 41.0


def test_walking_and_one_leg_cannot_be_steady_state():
    for n in K.SIZES:
        assert K.heat(K.one_leg(n, K.DECIDED_TA[n])) > 6.0
        m = K.minutes_to_cap(K.heat(K.A.duty_rows(n, K.DECIDED_TA[n])["walk"]), K.network(n, K.CENTRAL), 0.6)
        assert 2.0 < m < 12.0, (n, m)


def test_ratios_use_the_rotor_inclusive_load():
    r = K.speed_ratios(1.25, 22.2)
    assert abs(r[0] - 0.938) < 0.002 and abs(r[1] - 0.969) < 0.002 and abs(r[2] - 1.000) < 0.002


def test_doc_records_the_decision_and_the_open_items():
    d = doc()
    assert "41 °C" in d and "Decided (Craig" in d
    assert "45 °C" in d and "50 °C" in d
    assert "For the fabricator" in d
    assert "Needs Craig's OK" in d and "Jade's call for Craig's review" in d
    assert "Sustained walking and one-leg stance" in d and "Craig's stage-1 springs" in d
