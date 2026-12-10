"""The generated BOM files match the script, and the builder documents carry what they promise."""
import csv
import io
import os
import re
import runpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
G = runpy.run_path(os.path.join(ROOT, "bom", "build_bom.py"), run_name="bom_module")
ROWS = G["rows"]


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def test_generated_files_are_current():
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(G["HDR"])
    for r in G["csv_rows"]():
        w.writerow(r)
    assert buf.getvalue() == read("docs/parts/BOM.csv"), "docs/parts/BOM.csv is stale: run python3 bom/build_bom.py"
    assert G["md"]() == read("docs/parts/BOM.md"), "docs/parts/BOM.md is stale: run python3 bom/build_bom.py"


def test_bom_header_states_the_limits():
    md = read("docs/parts/BOM.md")
    head = md[:1500]
    assert "Floor estimate as of 2026-12-09" in head
    for w in ("shipping", "tax", "tools", "molds", "printers"):
        assert w in head
    assert "snapshot" in head and "migration" in head


def test_status_labels_and_requirements():
    allowed = {"selected", "STAND-IN, not selected", "TBD", "OPTION (not in totals)"}
    for r in ROWS:
        assert r["status"] in allowed, r["item"]
        if r["status"] == "STAND-IN, not selected":
            assert len(r["req"]) > 40, "stand-in without a requirement spec: " + r["item"]
        if r["status"] == "TBD":
            assert r["req"].startswith("TBD - guidance:") and len(r["req"]) > 80, r["item"]
    with open(os.path.join(ROOT, "docs", "parts", "BOM.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["status"] == "TBD":
                assert row["requirement_or_guidance"].startswith("TBD \u2014 guidance:")
                assert row["line_total_S"] == ""


def test_no_duplicate_single_items():
    for key in ("Main DC contactor", "E-stop mushroom", "Overvoltage cut-off", "Main fuse 125 A", "Battery pack 4S1P"):
        n = sum(1 for r in ROWS if r["item"].startswith(key))
        assert n == 1, (key, n)


def test_required_unpriced_items_are_covered():
    text = " ".join(r["item"] + " " + r["model"] for r in ROWS).lower()
    for k in ("jst ehr-03", "5264", "robot cable-3p", "heat-shrink", "32 awg", "m2.5", "heat-set", "eye clear lenses",
              "contact target pads", "bms", "pcm enclosure", "dock dc supply", "xt150"):
        assert k in text, k


def test_spec_sheet_totals_match_bom():
    sheet = read("docs/overview/SPEC_SHEET.md")
    for s in G["SIZES"]:
        total = sum(G["T"][s].values())
        assert "%s $%s" % (s, "{:,.2f}".format(total)) in sheet, s


def test_builders_guide_sequence_and_sections():
    g = read("docs/build/BUILDERS_GUIDE.md")
    order = ["Gate 0", "Gate 1 \u2014 E-stop test first", "Gate 2 \u2014 rails unloaded", "Gate 3 \u2014 controller lines",
             "Gate 4 \u2014 servo IDs", "Gate 5 \u2014 first motion at limited torque", "Gate 6 \u2014 docking test", "Gate 7 \u2014 skin last"]
    pos = [g.index(o) for o in order]
    assert pos == sorted(pos)
    for needle in ("MX(2.0)", "11.5 V", "6.0 V", "## 9. Open decisions", "### Knee: XH540-W150-T",
                   "### Dynamixel lead time and stock risk", "### Remaining flagged items", "docs/build/FAB_GUIDE.md",
                   "What to order first"):
        assert needle in g, needle
    assert "BUILDERS_GUIDE.md" in read("README.md")
    assert "BOM.md" in read("README.md")


def test_bom_totals_quoted_in_readme_and_spec_sheet_are_current():
    totals = G["totals"]()
    sub = {s: sum(totals[s].values()) for s in G["SIZES"]}
    fmt = {s: "{:,.2f}".format(sub[s]) for s in sub}
    spec = read("docs/overview/SPEC_SHEET.md")
    for s in ("S", "M", "L", "HD"):
        assert "%s $%s" % (s, fmt[s]) in spec, s
    readme = read("README.md")
    assert "$%s (S)" % fmt["S"] in readme and "$%s (HD)" % fmt["HD"] in readme


def test_imu_stand_in_matches_the_firmware_register_map():
    imu = [r for r in ROWS if r["item"].startswith("IMU")]
    assert len(imu) == 1 and "BNO085" in imu[0]["model"]
    # the firmware still drives an MPU-6050 at 0x68: the driver change must stay flagged as open
    assert "BNO08x driver" in read("firmware/NOTES.md") and "BNO085 firmware driver (open)" in read("docs/overview/POLISH_NOTES.md")
    assert "0x68" in read("firmware/include/balance_controller.h")
    assert "0x6B" in read("firmware/src/balance_controller.cpp")
