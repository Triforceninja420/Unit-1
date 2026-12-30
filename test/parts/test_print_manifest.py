"""tools/print_manifest.py and docs/parts/PRINT_MANIFEST.md: the catalogue matches the CAD, the doc block is the one the
saved measurements build, the totals are consistent, and (when openscad exists) a few parts re-measure to the saved
volumes. The full re-measure (python3 tools/print_manifest.py --write) takes minutes and is not run here."""
import json
import os
import shutil
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import print_manifest as PM  # noqa: E402

DATA = json.load(open(PM.JSON_PATH, encoding="utf-8"))
DOC = open(PM.DOC, encoding="utf-8").read()
SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]


def rows():
    return PM.rows_from_json(DATA)


def test_sizes_match_the_ladder():
    assert PM.SIZES == SIZES
    assert PM.SCALE == {"S": 1.00, "HD-S": 1.075, "M": 1.15, "HD-M": 1.225, "L": 1.30, "HD": 1.30}


def test_doc_block_is_current_and_between_markers():
    block = PM.build_block(rows())
    assert PM.BEGIN in DOC and PM.END in DOC
    assert block.strip() in DOC
    assert DOC.count(PM.BEGIN) == 1 and DOC.count(PM.END) == 1


def test_catalogue_files_and_parts_exist_in_the_cad():
    for r in PM.catalogue():
        path = os.path.join(PM.CAD, r["file"])
        assert os.path.exists(path), r["file"]
        src = open(path, encoding="utf-8").read()
        if r["defs"].get("part"):
            assert f'"{r["defs"]["part"]}"' in src, (r["file"], r["defs"])
        if r["sizevar"]:
            assert r["sizevar"] in src
    # every joint of the stops table is in the catalogue
    data = open(os.path.join(PM.CAD, "joint_stops_data.scad"), encoding="utf-8").read()
    for j in PM.JOINTS:
        assert f'"{j}"' in data


def test_every_size_has_every_part_except_the_missing_dock_sections():
    for r in rows():
        have = set(r["per_size"])
        if r["name"] == "Dock: column section 3":
            assert have == {"M", "HD-M", "L", "HD"}, have      # two sections at S and HD-S (cad/dock.scad n_seg)
        else:
            assert have == set(SIZES), (r["name"], have)
        for vol, bb in r["per_size"].values():
            assert vol > 0 and all(x > 0 for x in bb), r["name"]


def test_scaling_rules_hold():
    for r in rows():
        ps = r["per_size"]
        if r["kind"] == "s3":
            for sz in SIZES:
                assert ps[sz][0] == pytest.approx(ps["S"][0] * PM.SCALE[sz] ** 3, rel=1e-3), (r["name"], sz)
        if r["kind"] == "fixed":
            for sz in SIZES:
                assert ps[sz][0] == pytest.approx(ps["S"][0], rel=1e-9)
    # L and HD share the scale: the sized femur differs only by wall_k, so HD is the heavier
    fem = next(r for r in rows() if r["name"].startswith("Knee block: femur"))
    vols = [fem["per_size"][s][0] for s in SIZES]
    assert vols[SIZES.index("HD")] > vols[SIZES.index("L")] > vols[SIZES.index("M")] > vols[SIZES.index("S")]


def test_totals_arithmetic():
    for sz in SIZES:
        t = PM.size_totals(rows(), sz)
        tv = sum(r["per_size"][sz][0] * r["qty"] for r in rows() if sz in r["per_size"] and r["material"] == "Tough 2000")
        pv = sum(r["per_size"][sz][0] * r["qty"] for r in rows() if sz in r["per_size"] and r["material"] == "PETG")
        assert t["tv"] == pytest.approx(tv) and t["pv"] == pytest.approx(pv)
        assert t["tm"] == pytest.approx(tv * 1.20) and t["pm"] == pytest.approx(pv * 1.27)
    # the dock grows with the size (the rendered figures of build_bom.py DV are older than the redesigned dock)
    pv = [PM.size_totals(rows(), sz)["pv"] for sz in SIZES]
    assert pv == sorted(pv) and pv[0] > 100


def test_packing_and_time_model():
    assert PM.pack([], PM.SLA_PLATE) == []
    assert PM.pack([(10, 100.0)], PM.SLA_PLATE) == [10]
    b = PM.pack([(10, 15000.0), (20, 15000.0), (5, 100.0)], PM.SLA_PLATE)     # 145 x 145 = 21,025 mm2
    assert b == [20, 10]
    assert PM.sla_minutes(30.0) == pytest.approx(60.0)       # 30 mm at 12 s per 0.1 mm layer = 1 h


def test_doc_says_estimates_and_keeps_its_sections():
    for k in ("ESTIMATE", "estimates", "For the fabricator", "Jade's calls for Craig's review", "Tough 2000",
              "FAB_GUIDE", "1.20 g/cm", "tools/print_manifest.py", "Not in", "Findings"):
        assert k in DOC, k
    assert "Needs Craig's OK" in DOC
    for sz in SIZES:
        assert f"### Size {sz} " in DOC


def test_readme_lists_the_script_and_the_doc():
    readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    assert "docs/parts/PRINT_MANIFEST.md" in readme
    assert "tools/print_manifest.py" in readme


def test_stale_measurements_are_reported_not_failed():
    """Other jobs change the CAD all the time; a changed SCAD file only raises a warning here (rerun --write)."""
    import warnings
    stale = PM.stale_sources(DATA)
    if stale:
        warnings.warn("docs/parts/print_manifest.json is older than: " + ", ".join(stale) + " (python3 tools/print_manifest.py --write)")
    assert isinstance(stale, list)


@pytest.mark.skipif(shutil.which("openscad") is None, reason="openscad not installed")
def test_stable_parts_re_measure_to_the_saved_volumes():
    import tempfile
    by = {r["name"]: r for r in rows()}
    cases = [("Hip block (yaw XM430, roll XM540, pitch AK45-10)", "S"), ("Shoulder block (pitch MX-64, roll MX-64, yaw XM430)", "S"),
             ("Toe spring line: idler pulley", "S")]
    for name, sz in cases:
        r = by[name]
        defs = dict(r["defs"])
        if r["sizevar"]:
            defs[r["sizevar"]] = sz
        with tempfile.TemporaryDirectory() as d:
            tris, _ = PM.export(d, r["file"], defs)
        vol, bb = PM.part_measure(tris)
        assert vol == pytest.approx(r["per_size"][sz][0], rel=2e-3), name
        assert bb == pytest.approx(r["per_size"][sz][1], abs=0.05), name


def test_bom_resin_covers_the_drawn_parts():
    """The BOM's SLA resin quantity (L, +25 %) is at or above what the drawn printed parts alone need (the manifest's totals lines)."""
    import csv
    import re
    doc = open(os.path.join(ROOT, "docs", "parts", "PRINT_MANIFEST.md"), encoding="utf-8").read()
    drawn = {m.group(1): float(m.group(2)) for m in re.finditer(r"\*\*Totals, (\S+) \(estimates\):\*\*.*?\(([\d.]+) L with the BOM's", doc)}
    assert set(drawn) == {"S", "M", "L", "HD", "HD-S", "HD-M"}
    rows = list(csv.reader(open(os.path.join(ROOT, "docs", "parts", "BOM.csv"), encoding="utf-8", newline="")))
    row = next(r for r in rows if r[1].startswith("SLA resin for printed frame"))
    for i, size in enumerate(rows[0][3:9]):
        size = size.replace("qty_", "")
        assert float(row[3 + i]) >= drawn[size] - 1e-9, (size, row[3 + i], drawn[size])
