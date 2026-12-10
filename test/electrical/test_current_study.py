"""Peak-load battery-current study (bom/current_study.py, docs/electrical/CURRENT_LIMIT_STUDY.md; Craig's 10:40 PM PT request)."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "bom"), os.path.join(ROOT, "sim")]
import current_study as C  # noqa: E402


def test_block_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "current_study.py"), "--check"])
    assert r.returncode == 0, "run python bom/current_study.py --write"


def test_bound_matches_spec():
    i12, i6, b = C.bound()
    assert (round(i12, 1), round(i6, 1), round(b, 1)) == (69.2, 69.9, 117.2)


def test_real_cases_below_100_and_fuse():
    for n, worst_real, worst in C.checks():
        assert worst_real < 100.0 and worst < C.FUSE


def test_uniform_100_breaks_bend_margin():
    b, rows = C.option_rows()
    assert 1.5 * rows[0][1] < 1.5


def test_doc_says_needs_ok_and_no_firmware_change():
    txt = open(os.path.join(ROOT, "docs", "electrical", "CURRENT_LIMIT_STUDY.md"), encoding="utf-8").read()
    assert "needs Craig's OK" in txt and "No firmware was changed" in txt


def test_two_level_limit_specified():
    spec = open(os.path.join(ROOT, "docs", "overview", "SYSTEMS_SPEC.md"), encoding="utf-8").read()
    notes = open(os.path.join(ROOT, "firmware", "NOTES.md"), encoding="utf-8").read()
    bench = open(os.path.join(ROOT, "docs", "BENCH_PROCEDURES.md"), encoding="utf-8").read()
    assert "Firmware current limit: two-level (Craig-decided 2026-12-09, 11:00 PM PT" in spec
    for needle in ("10 s window", "2 s", "50 %", "30 %", "70 %", "85 %", "90 A", "137.5 A"):
        assert needle in spec, needle
    assert "## Two-level battery current limit" in notes and "### B27." in bench
