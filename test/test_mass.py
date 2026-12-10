"""Post-switch mass budget (bom/mass_budget.py): the generated block in SYSTEMS_SPEC section 12 is current, the 27.2 kg
(60 lb) limit is checked per size against the numbers the documents quote, and the two 2026-12-09 reconciliation findings hold."""
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
import mass_budget as M  # noqa: E402


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


def test_spec_block_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "mass_budget.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_hip_block_reconciliation():
    # 140.58 against 120.57 cm3, two hip blocks, 1.20 g/cm3: 24.0 g each, 48.03 g for the pair
    assert abs(M.HIP_BLOCK_DELTA_G - 48.03) < 0.01
    assert abs(M.HIP_BLOCK_DELTA_G / 2 - 24.01) < 0.01


def test_m_copper_scaling_reconciliation():
    pub = M.published_method("M")
    fixed = M.stage("M", hip=False, elec=False, battery=False, devkit=False)
    assert abs((pub[0] - fixed[0]) - 0.123) < 0.005 and abs((pub[1] - fixed[1]) - 0.164) < 0.005   # 818 x 0.15 and 1,096 x 0.15
    assert abs(pub[0] - 9.53) < 0.02 and abs(pub[1] - 11.44) < 0.02                                  # the published M reproduces


def test_electrical_hardware_total():
    assert M.elec_total(bms_new=False) == (2356.3, 2686.3)           # before the BMS change
    assert M.elec_total() == (2200.3, 2610.3)                        # TinyBMS 97 g + LEM sensor 82 g + 40-120 g guess replace the DALY 375 g


def test_documents_quote_the_final_masses_and_the_cap_status():
    spec = read("docs/SYSTEMS_SPEC.md")
    for n in M.SIZES:
        lo, hi = M.final(n)
        assert "| %s | %.2f | %.2f |" % (n, lo, hi) in spec
    assert M.CAP_KG == 27.2                                   # 60 lb, Craig, 2026-12-09 10:22 PM PT (was 15 kg)
    for n in M.SIZES:
        assert M.final(n)[1] < M.CAP_KG, n                    # every size is under the limit at the high end
    assert "14.03–16.30" in read("docs/SPEC_SHEET.md") and "14.03–16.30" in read("README.md")
    assert "27.2 kg" in read("docs/DECISIONS.md") and "10:22 PM PT" in read("docs/DECISIONS.md")
    assert "12.99–15.05" in read("docs/SPEC_SHEET.md")        # L now carries the Nexus pack (+276 g)
    assert M.BATTERY["L"] == M.BATTERY["HD"] == (900, 900)


def test_trim_options_are_not_applied():
    """The HD trim was dropped with the 15 kg cap; the options are kept as reference only."""
    opt = M.options("HD")
    hi = M.final("HD")[1]
    gauge = [v for k, v in opt.items() if k.startswith("Branch wire")][0]
    assert hi - gauge[1] / 1000 < 15.0                # the harness option alone would have closed the old 15 kg cap
    assert hi > 15.0                                  # but it is not applied (no longer needed)
