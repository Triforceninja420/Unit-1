"""JAD-64 / JAD-65 bookkeeping: README rows, DECISIONS entries and BOM rows for the knee pad, the CF spar inserts and the component data."""
import csv
import os

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_readme_has_a_row_for_every_new_doc():
    r = read("README.md")
    for d in ("docs/mechanical/KNEE_PAD.md", "docs/mechanical/CF_SPAR_INSERTS.md", "docs/parts/COMPONENT_DATA.md"):
        assert d in r, d


def test_decisions_entry_logs_the_calls():
    d = read("docs/DECISIONS.md")
    i = d.index("JAD-64 and JAD-65")
    e = d[i:]
    for frag in ("Jade's calls for Craig's review", "Needs Craig", "For the fabricator", "KNEE_PAD.md", "CF_SPAR_INSERTS.md", "COMPONENT_DATA.md"):
        assert frag in e, frag


def test_bom_rows():
    rows = list(csv.reader(open(os.path.join(ROOT, "docs", "parts", "BOM.csv"), encoding="utf-8")))
    hdr = rows[0]
    cf = [r for r in rows[1:] if "carbon-fiber spar inserts" in r[hdr.index("item")]]
    pad = [r for r in rows[1:] if "Knee flexion-stop pads" in r[hdr.index("item")]]
    assert len(cf) == 1 and len(pad) == 1
    st = hdr.index("status")
    assert cf[0][st].startswith("OPTION") and pad[0][st] == "TBD"
    qcol = [i for i, h in enumerate(hdr) if h.startswith("qty")]
    q = [cf[0][i] for i in qcol]
    assert "0.564" in q and sum(float(x) for x in q if x) == 0.564                     # HD only, the drawn quantity
    assert "two pads per robot" in pad[0][-1] and all(pad[0][i] == "TBD" for i in qcol)         # an unpriced row: quantity cells read TBD, the guidance carries the 2
    assert float(cf[0][hdr.index("unit_price_usd")]) == 8.99
