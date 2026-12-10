"""Torso shell (item 37): the pod-flush depth rule, the S depth of Craig's 1:40 AM PT decision, the generated doc block, the CAD table and the bookkeeping."""
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
sys.path.insert(0, os.path.join(ROOT, "sim"))
import torso_shell as T  # noqa: E402


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_every_size_is_at_least_as_deep_as_its_pod():
    for r in T.shell_rows():
        assert r["td"] >= r["pd"], r["n"]
        assert r["td"] >= 70.0 * r["g"]["s"] - 1e-9, r["n"]


def test_depth_is_the_pod_depth_with_the_second_contactor_rounded_up_to_a_tenth():
    assert abs(T.pod_depth_base("S") - 100.03) < 0.01             # without the contactor: Craig's 1:40 AM PT 100.1 mm
    assert abs(T.pod_depth("S") - 115.98) < 0.01
    assert T.td_rule("S") == 116.0 and T.td_rule("HD-S") == 87.5 and T.td_rule("M") == 93.3
    r = T.shell_rows()[0]
    assert 0.0 < r["margin"] < 0.1
    assert abs(T.td_rule("S") - T.OLD_TD_S - 46.0) < 1e-9
    for n in ("HD-M", "L", "HD"):
        assert abs(T.td_rule(n) - 70.0 * T.geo(n)["s"]) < 1e-9, n         # the pod is shallower than the torso: nobody else changes


def test_s_fill_passes_the_gross_rule_and_is_near_the_75_percent_rule():
    r = T.shell_rows()[0]
    assert r["hi"] <= r["gross"] and abs(r["gross"] - 1744) < 1.0
    assert r["hi"] / r["inner"] < 0.75


def test_s_delta_is_small_and_the_back_face_is_fixed():
    d = T.delta_s()
    assert 85 < d["tot"] < 110
    assert abs(d["dd"] - 46.0) < 1e-9
    assert 0.1 < d["fwd"] < 0.25                                   # forward, a fraction of a millimetre
    assert abs(d["pod_aft"] - 23.0) < 1e-9                         # the withdrawn symmetric convention, kept only to show why


def test_doc_block_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "torso_shell.py"), "--check"])
    assert r.returncode == 0


def test_cad_table_matches_the_python_model():
    src = read("cad/torso_shell.scad")
    rows = re.findall(r'\["([A-Z-]+)", ([\d.]+), (\d+), ([\d.]+), (\d), ([\d.]+), ([\d.]+), ([\d.]+)\]', src.split("VARIANTS =")[1].split("V = ")[0])
    assert len(rows) == 6
    for n, s, H, k, skin, pod, arm, td in rows:
        g = T.geo(n)
        assert abs(float(s) - g["s"]) < 1e-9 and int(H) == g["H"] and abs(float(k) - g["k"]) < 1e-9 and float(skin) == g["skin"], n
        assert abs(float(pod) - round(T.pod_depth(n), 2)) < 0.006, n
        assert abs(float(td) - T.td_rule(n)) < 1e-9, n


def test_bookkeeping():
    assert "docs/mechanical/TORSO_SHELL.md" in read("README.md")
    d = read("docs/DECISIONS.md")
    i = d.index("torso shell (checklist item 37)")
    e = d[i:]
    for frag in ("Craig's decision", "100.1", "Jade's call", "Needs Craig", "For the fabricator"):
        assert frag in e, frag
