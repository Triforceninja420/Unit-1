"""JAD-67: the four items closed as Jade's calls are logged, with reasoning, in DECISIONS and the B5 addendum is appended."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
DEC = (ROOT / "docs" / "DECISIONS.md").read_text(encoding="utf-8")
BENCH = (ROOT / "docs" / "BENCH_PROCEDURES.md").read_text(encoding="utf-8")
HEAD = "four open items closed as Jade's calls for Craig's review (JAD-67"


def entry():
    i = DEC.index(HEAD)
    j = DEC.find("\n## ", i)
    return DEC[i:j if j > 0 else len(DEC)]


def test_the_four_calls_are_logged():
    e = entry()
    for key in ("**1. B5 single-leg hold time", "**2. Hand scoring", "**3. Reserve (backup) bank chemistry", "**4. Failover timeouts"):
        assert key in e, key
    assert e.count("Needs Craig") >= 4 and e.count("Reasoning") >= 4


def test_bank_chemistry_matches_the_pod_decision():
    e = entry()
    assert "one 10S string of 350 F" in e and "35 F" in e and "27 V" in e and "536 cm" in e


def test_b5_bar_and_addendum_agree():
    assert "at least 45 s" in entry() and "at least **45 s**" in BENCH
    assert "### B5 addendum" in BENCH
    assert BENCH.index("### B5. Single-leg hold time") < BENCH.index("### B5 addendum")


def test_failover_values_and_cloud_stays_open():
    e = entry()
    for v in ("connect 2 s", "first token 5 s", "total 30 s"):
        assert v in e
    assert "cloud provider is still open" in e
