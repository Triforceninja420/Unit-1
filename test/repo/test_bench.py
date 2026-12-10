"""Bench procedures, POLISH_NOTES status lines, BOM price log and the gallery captions stay consistent."""
import os
import re

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_every_procedure_is_complete_and_has_a_result_row():
    s = read("docs/BENCH_PROCEDURES.md")
    heads = re.findall(r"^### (B\d+)\. ", s, flags=re.M)
    assert heads == [f"B{i}" for i in range(1, len(heads) + 1)] and len(heads) >= 23
    for h in heads:
        sec = s[s.index(f"### {h}. "):]
        nxt = re.search(r"^(### B\d+\. |## 3\.)", sec[5:], flags=re.M)
        sec = sec[: nxt.start() + 5] if nxt else sec
        for field in ("**Measure:**", "**Equipment:**", "**Conditions:**", "**Pass:**", "**Record:**"):
            assert field in sec, (h, field)
        assert re.search(rf"^\| {h} \|", s, flags=re.M), h
    # every pass value carries a source tag somewhere in the procedure
    for h in heads:
        sec = s[s.index(f"### {h}. "):]
        sec = sec[: sec.index("\n### ", 5)] if "\n### " in sec[5:] else sec
        assert re.search(r"`\[(doc|derived|none)\]`", sec) or h == "B14", h


def test_polish_items_have_status_and_map_to_procedures():
    notes = read("docs/overview/POLISH_NOTES.md")
    items = dict((int(n), t) for n, t in re.findall(r"^(\d+)\. (\*\*.*)$", notes, flags=re.M) if int(n) <= 22)
    assert sorted(items) == list(range(1, 23))
    for n, t in items.items():
        assert "Status" in t or "resolved" in t.split("**")[1].lower(), n
    for n in (1, 2, 3, 4, 5, 7, 8, 11, 12, 13, 14, 15, 17, 18, 22):
        assert re.search(r"\bB\d+\b", items[n]), n
    assert "docs/BENCH_PROCEDURES.md" in notes and "docs/BENCH_PROCEDURES.md" in read("docs/build/BUILDERS_GUIDE.md")
    assert "docs/BENCH_PROCEDURES.md" in read("README.md")


def test_price_log_and_vendor_rechecks():
    md = read("docs/parts/BOM.md")
    log = md[md.index("## 7. Price verification log"):]
    assert "| Date | URL | Outcome | Price |" in log
    rows = [l for l in log.splitlines() if l.startswith("| 2026-")]
    assert len(rows) >= 8
    assert any("hobbyking.com/turnigy-rapid" in l and "36.76" in l for l in rows)
    assert any("PCA9685.pdf" in l and "HTTP 200" in l for l in rows)
    assert any("UNVERIFIED" in l for l in rows)
    # nothing in the repo fetches prices
    src = read("bom/build_bom.py")
    assert "urllib" not in src and "requests" not in src


def test_bom_stand_in_fixes():
    md = read("docs/parts/BOM.md")
    assert "Leadertec PRO RIGGER 110 lb" in md and "0.80 mm" in md
    csv = read("docs/parts/BOM.csv")
    assert "TinyBMS s516" in csv and "TinyBMS s516" in md and "DALY Smart Active Balance BMS 4S-8S 200 A" not in md.split("## 7.")[0]
    assert "LiTech" not in md and "brhfishing.com/?s=" not in md.split("## 7.")[0]
    cfg = read("firmware/include/config.h")
    assert "SHEATH_GAP_MM = 0.2f" in cfg      # the 0.80 mm line matches this constant unchanged


def test_gallery_captions_say_what_matches():
    s = read("README.md")
    sec = s[s.index("## Gallery"):s.index("## Scope and locks")]
    for img in ("Frame", "Upper_Torso", "Knee", "Ankle", "Hand"):
        m = re.search(rf"`(?:docs/img/concept/)?Unit-1_{img}_Render\.jpg`:([^|]*)\|?", sec)
        assert m, img
        cap = m.group(1)
        assert ("No matching CAD" in cap) or ("Partial match" in cap), img
    assert "guess" not in sec.lower()


def test_optimized_variant_decision_is_logged_and_applied():
    d = read("docs/DECISIONS.md")
    sec = d[d.index("## Pending, conditional: optimized variant switch"):]
    sec = sec[: sec.index("\n## ", 5)]
    assert "CONDITION MET and APPLIED" in sec and "$15,000" in sec and "Superseded 9:33 PM" in sec and "$10,000" in sec and "$12,000" in sec
    assert "all four sizes" in sec and "Jade's call (t315u rule), review" in sec
    bom = read("docs/parts/BOM.md")
    for total in ("8202.21", "8290.79", "8391.16", "8493.03", "10318.88", "10363.78", "10494.44", "10787.59", "10594.88", "10639.78", "10961.72", "11063.59"):
        assert total in bom   # previous baseline (section 8) and current totals
    for total in ("8202.21", "8290.79", "8391.16", "8493.03"):
        assert f"{float(total):,.2f}" in sec   # the comparison row keeps the previous baseline
    assert "## Switch to the optimized variant" in d and "human-motion test protocol" in d and "TBD" in d
