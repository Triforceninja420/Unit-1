"""Human reference values of docs/mechanical/GAIT_GAP_PROPOSAL.md section 2.1 / 2.1.1: the three TBDs are replaced by sourced or labeled
derived values, the scaled table follows the Froude rule, and the derivation script's summary logic works (the dataset itself
is not needed: the heavy part, reading c3d files, is not run in CI)."""
import math
import os
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
import human_gait_reference as H  # noqa: E402


def doc():
    return open(os.path.join(ROOT, "docs", "mechanical", "GAIT_GAP_PROPOSAL.md"), encoding="utf-8").read()


def table_rows(text, start):
    rows = []
    for line in text[text.index(start):].splitlines()[2:]:
        if not line.startswith("|"):
            break
        rows.append([c.strip() for c in line.strip("|").split("|")])
    return rows


def test_three_tbds_are_replaced():
    d = doc()
    sec = d[d.index("### 2.1 Human baseline"):d.index("### 2.1.1")]
    for key in ("Peak knee extension velocity (terminal swing", "Stride time, normal speed", "Stance time, normal speed", "Maximum knee flexion, deep squat"):
        line = [l for l in sec.splitlines() if l.startswith("| " + key)][0]
        assert "TBD" not in line, key
    assert "| Human knee torque per kg | **0.55 N·m/kg**" in sec         # closed 2026-12-10 (checklist item 123), section 2.1.3
    assert "Derived estimate, not a published figure" in sec or "**Derived estimate, not a published figure**" in sec
    assert "~~Fetch the three missing human numbers~~ Done 2026-12-09" in d


def test_published_sources_are_cited_with_links_or_ids():
    d = doc()
    for k in ("pubmed.ncbi.nlm.nih.gov/16514664", "10.6084/m9.figshare.7734767", "10.1016/j.gaitpost.2017.07.004", "10.1016/j.knee.2025.104293",
              "10.1038/s41597-019-0124-4", "Hemmerich", "McKay", "Schreiber"):
        assert k in d, k
    assert "157 ± 6°" in d and "153.7 ± 10.4°" in d


def test_scaled_table_follows_the_froude_rule_and_the_existing_toe_off_targets():
    d = doc()
    rows = table_rows(d, "| Size | H (mm) | Factor |")
    assert [r[0] for r in rows] == ["S", "HD-S", "M", "HD-M", "L", "HD"]
    toe_targets = [576, 556, 537, 521, 505, 505]                      # the targets already in the repo
    for r, tt in zip(rows, toe_targets):
        h = float(r[1])
        f = math.sqrt(h / 1740)
        assert abs(float(r[2]) - f) < 0.0005
        assert abs(float(r[3]) - 1.0957 * f) < 0.0006 and abs(float(r[4]) - 0.6955 * f) < 0.0006
        assert int(r[5]) == tt == round(292.7 / f)
        assert abs(int(r[6]) - 372.36 / f) <= 1 and abs(int(r[7]) - 390.9 / f) <= 1


def test_calibration_arithmetic():
    ratio = 292.7 / 278.82
    assert abs(ratio - 1.050) < 0.001
    assert abs(372.36 * ratio - 390.9) < 1.0
    d = doc()
    assert "1.050" in d and "−391" in d and "34 %" in d
    assert abs(391 / 292.7 - 1.34) < 0.005


def test_summary_logic_on_synthetic_cycles():
    rows = [dict(f="a", subj="s1", side="R", height_m=1.7, age=30, speed=1.2, stride=1.1, stance=0.7, stance_pct=63.6, kav3=280.0, ext_peak=-370.0, swing_flex=62.0),
            dict(f="b", subj="s2", side="L", height_m=1.8, age=40, speed=1.3, stride=1.0, stance=0.64, stance_pct=64.0, kav3=290.0, ext_peak=-380.0, swing_flex=63.0),
            dict(f="c", subj="s2", side="R", height_m=1.8, age=40, speed=1.7, stride=0.9, stance=0.55, stance_pct=61.1, kav3=330.0, ext_peak=-410.0, swing_flex=64.0)]
    s = H.summarize(rows)
    g = s["1.0-1.5"]
    assert g["n_cycles"] == 2 and g["n_subjects"] == 2 and abs(g["stride"][0] - 1.05) < 1e-9 and abs(g["ext_peak"][0] + 375.0) < 1e-9
    assert s["1.5-2.0"]["n_cycles"] == 1
    assert H.HAMEAU_KAV3[(1.0, 1.5)] == (292.7, 37.7) and H.HAMEAU_KAV3[(1.5, 2.0)] == (365.6, 35.5)
