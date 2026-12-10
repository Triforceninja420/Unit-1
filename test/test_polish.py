"""Phase 6: README gallery points at real files, docs it links exist, spec sheet present."""
import os
import re

ROOT = os.path.join(os.path.dirname(__file__), "..")


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_gallery_images_exist():
    imgs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", read("README.md"))
    assert len(imgs) == 5
    for p in imgs:
        assert os.path.exists(os.path.join(ROOT, p)), p


def test_linked_docs_exist():
    for p in re.findall(r"`((?:docs|cad|sim)/[\w./]+\.(?:md|scad|py))`", read("README.md")):
        assert os.path.exists(os.path.join(ROOT, p)), p


def test_spec_sheet_and_notes():
    s = read("docs/SPEC_SHEET.md")
    for k in ["Variants", "Knee sim", "E-stop", "Stance", "Craig-approved"]:
        assert k in s, k
    assert "CI paths" in read("docs/POLISH_NOTES.md")


def test_no_stale_status_wording():
    import glob
    files = ["README.md"] + sorted(glob.glob(os.path.join(ROOT, "docs", "*.md")))
    for f in files:
        rel = os.path.relpath(f, ROOT) if os.path.isabs(f) else f
        if rel.endswith("POLISH_NOTES.md") or rel.endswith("DECISIONS.md"):
            continue
        txt = read(rel)
        assert "PROPOSED" not in txt.replace("PROPOSED until", ""), rel
        assert "needs Craig sign-off" not in txt, rel


def test_flagged_for_review_section():
    t = read("docs/POLISH_NOTES.md")
    assert "## Flagged for review — could be improved" in t
    for k in ["8.6 mm", "2.13–14.06 mm", "1,158–1,208", "MX-64 hole pattern", "Hand-placed docking", "3× knee pin"]:
        assert k in t, k


def test_flagged_bom_items_present():
    t = read("docs/POLISH_NOTES.md")
    for k in ["Converter paralleling", "12 V setpoint", "Blue Sea 5025", "dev-kit", "ESP32-CAM", "one conductor"]:
        assert k in t, k


def test_pinout_has_no_unspecced_nodes():
    t = read("docs/pinout.md")
    assert "Left eye:" not in t and "0x022" in t  # the removal note names the old IDs once
    assert "CAN to the Orin" not in t


def test_power_architecture_consistent():
    """Fuse table in SYSTEMS_SPEC section 11: standard ratings, within the 30 A block circuit rating,
    at or above each branch's stall-sum bound, branch bounds add up to the section 5 rail bounds."""
    spec = read("docs/SYSTEMS_SPEC.md")
    sec = spec[spec.index("## 11."):spec.index("## 12.")]
    standard = {3, 5, 7.5, 10, 15, 20, 25, 30}
    rows = [l for l in sec.splitlines() if l.startswith("| 12 V ") or l.startswith("| 6 V ") or l.startswith("| SBC") or l.startswith("| Logic")]
    assert len(rows) == 11
    v12 = v6 = 0.0
    for l in rows:
        cells = [c.strip() for c in l.strip("|").split("|")]
        bound = float(re.search(r"([\d.]+) A", cells[2].replace("(jack maximum)", "").replace("about ", "")).group(1))
        fuses = [float(x) for x in re.findall(r"([\d.]+) A /", cells[4] + " " + cells[5])]
        assert fuses and all(f in standard for f in fuses), l
        out = float(re.match(r"([\d.]+) A", cells[5]).group(1))
        assert out >= bound, l          # output fuse never below the stall-sum bound
        if l.startswith("| 12 V "):
            v12 += bound
        elif l.startswith("| 6 V "):
            v6 += bound
    assert abs(v12 - 57.4) < 0.05 and abs(v6 - 67.5) < 0.05
    assert "11.96 V" in sec and "nothing is paralleled" in sec


def test_worst_case_12v_output_matches_datasheet_formula():
    F, G, V0, VREF = 36500.0, 511.0, 2.59, 0.6
    vo = lambda r: V0 + VREF * F / (r + G)
    worst = max(vo(1950 * 1.001), vo(1950 * 0.999)) * 1.04      # 1.95 kohm 0.1 %, datasheet +/-4 %
    assert worst <= 12.0 and abs(worst - 11.956) < 0.002
    assert abs(vo(1820) - 11.985) < 0.001                        # datasheet table: 12 V -> 1.82 kohm
    assert vo(5900) * 1.04 < 7.4
