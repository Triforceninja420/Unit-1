"""docs/electrical/POWER_DIST_FIT_OPTIONS.md: rear electronics pod (option A), confirmed by Craig 2026-12-09 11:56 PM PT, needs-OK 1a closed."""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "bom"))
sys.path.insert(0, os.path.join(ROOT, "sim"))
import power_dist_study as D   # noqa: E402


def test_doc_records_craig_confirmation_and_block_is_current():
    txt = open(os.path.join(ROOT, "docs", "electrical", "POWER_DIST_FIT_OPTIONS.md"), encoding="utf-8").read()
    assert "Craig confirmed, 2026-12-09 11:56 PM PT" in txt and "Yes do the swap with the backup bank" in txt
    assert "375 cm³ or less" in txt
    assert D.main(["--check"]) == 0


def test_bom_swap_is_applied():
    import runpy
    g = runpy.run_path(os.path.join(ROOT, "bom", "build_bom.py"), run_name="bom_module")
    rows = g["rows"]
    blocks = [r for r in rows if r["model"] == "Blue Sea 5028"]
    assert blocks and all(sum(r["q"]) == 0 for r in blocks)                       # 5028 out of the totals
    ev = [r for r in rows if "EV100AAANA" in r["model"]]
    assert len(ev) == 1 and ev[0]["q"][0] == 2                                     # two group contactors
    ks = [r for r in rows if "Keystone 3568" in r["model"]]
    assert len(ks) == 1 and ks[0]["q"][0] == 30
    pro = [g["sub"](s) for s in g["SIZES"]][:4]                                    # the four original sizes; HD-S and HD-M are pinned in test_variants / test_bom
    md = open(os.path.join(ROOT, "docs", "parts", "BOM.md"), encoding="utf-8").read()
    quoted = re.search(r"\| \*\*Subtotal, pro-rata\*\* \| (.*?) \|\n", md).group(1).replace("*", "").split(" | ")
    assert [round(x, 2) for x in pro] == [float(q) for q in quoted[:4]]            # self-consistent with the generated BOM.md (the totals move with every BOM change)


def test_pod_depths_with_the_375_bank():
    assert D.BANK_CM3 == 375.0
    assert [round(D.pod(n)["depth"]) for n in D.SIZES] == [68, 57, 51, 51, 68, 54]
    for n in D.SIZES:
        d = D.pod(n)
        assert d["depth"] < d["td"], n                                            # inside the torso depth at every size


def test_generator_cli():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "power_dist_study.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
