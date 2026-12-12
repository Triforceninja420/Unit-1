"""Phase 6: README gallery points at real files, docs it links exist, spec sheet present."""
import os
import re

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_gallery_images_exist():
    imgs = [p for p in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", read("README.md")) if not p.startswith("http")]
    assert len(imgs) == 5
    for p in imgs:
        assert os.path.exists(os.path.join(ROOT, p)), p


def test_linked_docs_exist():
    for p in re.findall(r"`((?:docs|cad|sim)/[\w./]+\.(?:md|scad|py))`", read("README.md")):
        assert os.path.exists(os.path.join(ROOT, p)), p


def test_spec_sheet_and_notes():
    s = read("docs/overview/SPEC_SHEET.md")
    for k in ["Variants", "Knee sim", "E-stop", "Stance", "Craig-approved"]:
        assert k in s, k
    assert "CI paths" in read("docs/overview/POLISH_NOTES.md")


def test_no_stale_status_wording():
    import glob
    files = ["README.md"] + [f for f in sorted(glob.glob(os.path.join(ROOT, "docs", "**", "*.md"), recursive=True)) if "archive" not in f.split(os.sep)]
    for f in files:
        rel = os.path.relpath(f, ROOT) if os.path.isabs(f) else f
        if rel.endswith("POLISH_NOTES.md") or rel.endswith("DECISIONS.md"):
            continue
        txt = read(rel)
        assert "PROPOSED" not in txt.replace("PROPOSED until", ""), rel
        assert "needs Craig sign-off" not in txt, rel


def test_flagged_for_review_section():
    t = read("docs/overview/POLISH_NOTES.md")
    assert "## Flagged for review — could be improved" in t
    for k in ["8.6 mm", "2.13–14.06 mm", "1,158–1,208", "MX-64 hole pattern", "Hand-placed docking", "3× knee pin"]:
        assert k in t, k


def test_flagged_bom_items_present():
    t = read("docs/overview/POLISH_NOTES.md")
    for k in ["Converter paralleling", "12 V setpoint", "Blue Sea 5025", "dev-kit", "ESP32-CAM", "one conductor"]:
        assert k in t, k


def test_pinout_has_no_unspecced_nodes():
    t = read("docs/electrical/pinout.md")
    assert "Left eye:" not in t and "0x022" in t  # the removal note names the old IDs once
    assert "CAN to the Orin" not in t


def test_power_architecture_consistent():
    """Fuse table in SYSTEMS_SPEC section 11: standard ratings, within the 30 A block circuit rating,
    at or above each branch's stall-sum bound, branch bounds add up to the section 5 rail bounds."""
    spec = read("docs/overview/SYSTEMS_SPEC.md")
    sec = spec[spec.index("## 11."):spec.index("## 12.")]
    standard = {3, 5, 7.5, 10, 15, 20, 25, 30}
    rows = [l for l in sec.splitlines() if l.startswith("| 12 V ") or l.startswith("| 6 V ") or l.startswith("| SBC") or l.startswith("| Logic")]
    assert len(rows) == 13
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
    assert abs(v12 - 69.2) < 0.05 and abs(v6 - 69.9) < 0.05   # 67.5 before the two thumb opposition servos (+2 x 1.2 A)
    assert "11.96 V" in sec and "nothing is paralleled" in sec


def test_worst_case_12v_output_matches_datasheet_formula():
    F, G, V0, VREF = 36500.0, 511.0, 2.59, 0.6
    vo = lambda r: V0 + VREF * F / (r + G)
    worst = max(vo(1950 * 1.001), vo(1950 * 0.999)) * 1.04      # 1.95 kohm 0.1 %, datasheet +/-4 %
    assert worst <= 12.0 and abs(worst - 11.956) < 0.002
    assert abs(vo(1820) - 11.985) < 0.001                        # datasheet table: 12 V -> 1.82 kohm
    assert vo(5900) * 1.04 < 7.4


def _id_rows():
    """Rows of the servo ID table in docs/electrical/pinout.md: (ids, servo, line)."""
    sec = read("docs/electrical/pinout.md").split("## Servo IDs and lines")[1].split("Totals:")[0]
    rows = []
    for m in re.finditer(r"^\| ([\d, –]+) \| .*? \| (.*?) \| (Dynamixel|STS [AB]|CAN) \|$", sec, re.M):
        ids = []
        for part in m.group(1).split(","):
            part = part.strip()
            if "–" in part:
                a, b = part.split("–")
                ids += list(range(int(a), int(b) + 1))
            else:
                ids.append(int(part))
        rows.append((ids, m.group(2), m.group(3)))
    return rows


def test_servo_id_map_complete_and_unique():
    rows = _id_rows()
    all_ids = [i for ids, _, _ in rows for i in ids]
    assert sorted(all_ids) == list(range(1, 74))
    count = {}
    for ids, servo, line in rows:
        count[line] = count.get(line, 0) + len(ids)
        if line == "CAN":
            assert servo.startswith("CubeMars AK45-10")
        elif line == "Dynamixel":
            assert servo in ("MX-64AT", "XM540-W270-T", "XM430-W350-T")
        else:
            assert servo in ("STS3250", "STS3215", "STS3032")
    assert count == {"Dynamixel": 10, "CAN": 4, "STS A": 14, "STS B": 45}   # hip pitch 3 and 9 on CAN since 2026-12-11 9:59 PM PT
    mx = sum(len(i) for i, s, _ in rows if s == "MX-64AT")
    x5 = sum(len(i) for i, s, _ in rows if s == "XM540-W270-T")
    x4 = sum(len(i) for i, s, _ in rows if s == "XM430-W350-T")
    xh = sum(len(i) for i, s, _ in rows if s.startswith("CubeMars AK45-10"))
    assert (mx, x5, xh, x4) == (4, 2, 4, 4)


def test_assigned_pins_are_distinct_and_avoid_reserved():
    s = read("docs/electrical/pinout.md").split("## MCU pins")[1].split("Pins deliberately")[0]
    pins = [int(m) for m in re.findall(r"^\| [A-Z_0-9 ()]+ \| (\d+) \|", s, re.M)]
    assert len(pins) == 13 and len(set(pins)) == 13
    assert not set(pins) & {0, 3, 19, 20, 26, 27, 28, 29, 30, 31, 32, 35, 36, 37, 43, 44, 45, 46}


def test_readme_ci_badge_points_at_the_workflow():
    r = read("README.md")
    assert "Triforceninja420/Unit-1/actions/workflows/ci.yml/badge.svg" in r
    assert os.path.exists(os.path.join(ROOT, ".github/workflows/ci.yml"))
    assert read(".github/workflows/ci.yml").splitlines()[0].strip() == "name: CI"
