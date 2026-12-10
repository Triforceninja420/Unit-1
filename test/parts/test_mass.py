"""Post-switch mass budget (bom/mass_budget.py): the generated block in SYSTEMS_SPEC section 12 is current, the 40.82 kg
(90 lb) limit is checked per size against the numbers the documents quote, and the two 2026-12-09 reconciliation findings hold."""
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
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
    spec = read("docs/overview/SYSTEMS_SPEC.md")
    for n in M.SIZES:
        lo, hi = M.final(n)
        assert "| %s | %.2f | %.2f |" % (n, lo, hi) in spec
    assert M.CAP_KG == 40.82                                  # 90 lb, Craig, 2026-12-10 3:02 PM PT (was 27.2 kg from 2026-12-09 10:22 PM PT, 15 kg before)
    for n in M.SIZES:
        assert M.final(n)[1] < M.CAP_KG, n                    # every size is under the limit at the high end
    hd = "%.2f–%.2f" % M.final("HD")                         # 6S power system with the rear electronics pod (Craig 11:56 PM PT)
    assert hd in read("docs/overview/SPEC_SHEET.md") and hd in read("README.md"), hd
    assert "27.2 kg" in read("docs/DECISIONS.md") and "10:22 PM PT" in read("docs/DECISIONS.md")
    assert "Mass cap raised to 40.82 kg (90 lb)" in read("docs/DECISIONS.md") and "3:02 PM PT" in read("docs/DECISIONS.md")
    assert "%.2f–%.2f" % M.final("L") in read("docs/overview/SPEC_SHEET.md")   # L carries the Nexus pack (6S2P on 6S)
    ladder = read("docs/overview/SIZE_LADDER_PROPOSAL.md")
    for n in M.SIZES:
        assert "| %.2f–%.2f |" % M.final(n) in ladder, n         # the size table carries the final() figures
    assert M.BATTERY["L"] == M.BATTERY["HD"] == (900, 900)


def test_trim_options_are_not_applied():
    """The HD trim was dropped with the 15 kg cap; the options are kept as reference only."""
    opt = M.options("HD")
    hi = M.stage("HD", thumb=True, pod=False)[1]      # HD high end before the rear electronics pod (Craig 11:56 PM PT), the mass of the old 15 kg-cap question
    gauge = [v for k, v in opt.items() if k.startswith("Branch wire")][0]
    assert hi - gauge[1] / 1000 < 15.0                # the harness option alone would have closed the old 15 kg cap
    assert hi > 15.0                                  # but it is not applied (no longer needed)


# ---- harness copper counts supply and return (2026-12-09 11:45 PM PT follow-up) ---------------------------------
def test_harness_copper_counts_both_conductors():
    """CU_S_G is recomputed from the run lengths of SYSTEMS_SPEC section 11 with the return conductor of every run."""
    one_way_cm3 = 0.3 * 33.6 + 3.6 * 8.37 + 8.4 * 5.26 + 3.6 * 3.31          # 2 AWG main feed; 8, 10, 12 AWG branch runs
    both_g = one_way_cm3 * 2 * 8.96
    assert abs(M.CU_S_G - both_g) < 1.0, (M.CU_S_G, both_g)                  # 1,725.9 g
    assert M.CU_S_G > 1.99 * (one_way_cm3 * 8.96)                            # not the one-conductor figure (about 863 g on these runs)
    assert M.CU_S_G > 2 * 817.79 * 0.99                                      # and about twice the legacy 818 g line of sim/budget.py


def test_harness_copper_per_size_and_totals():
    legacy = (817.79, 817.79 * 1.34)                                         # sim/variants.py generic line, per unit of s
    for n in M.SIZES:
        s = M.V.VARIANTS[n]["s"]
        lo, hi = M.budget_final(n)                            # the budget without the knee block and ankles (knee/ankle are not copper)
        one_lo, one_hi = M.stage(n, thumb=True, cu_factor=0.5, forearm=True)     # same options as budget_final (which now carries the lengthened forearms, Craig 2:53 AM PT 2026-12-10), so only the copper differs
        # halving the copper removes half of the line: the budget carries the full two-conductor line
        assert abs((lo - one_lo) * 1000 - 0.5 * M.CU_S_G * s) < 0.01
        assert abs((hi - one_hi) * 1000 - 0.5 * M.CU_S_G * M.CU_INSUL_HIGH * s) < 0.01
        # the budget's copper line is well above the legacy generic line
        assert M.CU_S_G * s > 2 * legacy[0] * s * 0.99
        assert hi < M.CAP_KG and M.CAP_KG - hi > 9.5, n                     # 90 lb cap (was 60 lb), at least 10 kg of headroom at every size; grown pod lowers HD headroom to 9.91 kg


def test_budget_overrides_the_generic_harness_line():
    """sim/variants.py still carries the 818 g generic line (the sim job's file); mass_budget.py must replace it."""
    ls = {l[0]: l for l in M.V.lines("S")}
    generic = [v for k, v in ls.items() if k.startswith("Harness copper")][0]
    assert abs(generic[1] - 817.79) < 0.01
    st = M.stage("S", hip=False, elec=False, battery=False, devkit=False, thumb=False)
    raw = sum(l[1] for l in M.V.lines("S")) / 1000
    assert abs((st[0] - raw) * 1000 - (M.SERVO_DELTA_G + 86 + (M.CU_S_G - 817.79))) < 0.01   # 86 g: the published converter and cut-off delta


def test_documents_no_longer_describe_the_budget_as_one_conductor():
    guide = read("docs/build/BUILDERS_GUIDE.md")
    assert "counts both the supply and the return conductor" in guide
    assert "counts one conductor per run (about 818 g)" not in guide
    bench = read("docs/BENCH_PROCEDURES.md")
    assert "1,726 g at S" in bench and "superseded" in bench
    assert "Closed (2026-12-09, 11:45 PM PT" in read("docs/overview/POLISH_NOTES.md")
