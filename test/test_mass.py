"""Post-switch mass budget (bom/mass_budget.py): the generated block in SYSTEMS_SPEC section 12 is current, the 15 kg
cap is checked per size against the numbers the documents quote, and the two 2026-12-09 reconciliation findings hold."""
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
    assert M.elec_total() == (2356.3, 2686.3)


def test_documents_quote_the_final_masses_and_the_cap_status():
    spec = read("docs/SYSTEMS_SPEC.md")
    for n in M.SIZES:
        lo, hi = M.final(n)
        assert "| %s | %.2f | %.2f |" % (n, lo, hi) in spec
    hd = M.final("HD")
    assert hd[1] > M.CAP_KG and M.final("L")[1] < M.CAP_KG and M.final("M")[1] < M.CAP_KG and M.final("S")[1] < M.CAP_KG
    assert "HD 14.14–16.33" in read("docs/SPEC_SHEET.md") or "14.14–16.33" in read("docs/SPEC_SHEET.md")
    assert "14.14–16.33" in read("README.md") and "1.33 kg over" in read("docs/DECISIONS.md")


def test_options_would_close_hd_and_are_not_applied():
    opt = M.options("HD")
    hi = M.final("HD")[1]
    gauge = [v for k, v in opt.items() if k.startswith("Branch wire")][0]
    assert hi - gauge[1] / 1000 < M.CAP_KG            # the harness option alone closes the cap
    assert hi > M.CAP_KG                              # but it is not applied
