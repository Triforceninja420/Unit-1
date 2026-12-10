"""Joint stops (docs/mechanical/JOINT_STOPS.md): generated files are current and the stop rule holds.

numpy only (no MuJoCo, no OpenSCAD): the geometry sweep is recomputed for M and compared with the committed JSON.
"""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sim"))
import joint_stops as js  # noqa: E402

SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]
JOINTS = {"hip_pitch", "hip_roll", "hip_yaw", "shoulder_pitch", "shoulder_roll", "shoulder_yaw", "elbow", "forearm_roll",
          "wrist_flex", "wrist_dev", "neck_tilt", "head_yaw"}


def load(z):
    with open(os.path.join(ROOT, "docs", "mechanical", "joint_stops", f"joint_stops_{z}.json")) as f:
        return json.load(f)


def test_sizes_and_joints():
    assert list(js.SIZES) == SIZES
    for z in SIZES:
        joints = {r["joint"] for r in load(z)["rows"]}
        assert joints == JOINTS, (z, joints ^ JOINTS)  # ankle (ankle job) and knee (AK45-10 job) are out of scope


@pytest.mark.parametrize("z", SIZES)
def test_stop_rule(z):
    for r in load(z)["rows"]:
        k = (z, r["joint"], r["dir"])
        assert r["bumper"] == r["soft"] + 2, k
        assert r["hard"] == r["soft"] + 5, k
        assert 0 <= r["soft"] <= r["target"], k
        if r["skin_contact"] is not None:
            assert r["soft"] <= r["skin_contact"], k
        if r["bare_contact"] is not None:
            assert r["hard"] <= r["bare_contact"], k
        assert r["limiter"], k


def test_scad_table_current():
    with open(os.path.join(ROOT, "cad", "joint_stops_data.scad")) as f:
        assert f.read() == js.scad_data([load(z) for z in SIZES])


def test_doc_block_current():
    with open(js.DOC, encoding="utf-8") as f:
        cur = f.read()
    assert js.splice(cur, js.doc_block([load(z) for z in SIZES])) == cur, "run python3 sim/joint_stops.py --doc"


def test_m_geometry_recomputes():
    res = js.run("M")
    want = {(r["joint"], r["dir"]): r for r in load("M")["rows"]}
    got = {(r["joint"], r["dir"]): r for r in res["rows"]}
    assert set(got) == set(want)
    for k, r in got.items():
        for f in ("soft", "bumper", "hard", "bare_contact", "skin_contact"):
            assert r[f] == want[k][f], (k, f, r[f], want[k][f])
    hp = got[("hip_pitch", "flexion")]
    assert hp["soft"] == 101.0 and hp["hard"] == 106.0      # 98.5 / 103.5 before the 2026-12-10 hip relief


# Craig's joint-stop decisions, 2026-12-10 12:15 AM PT (docs/DECISIONS.md)
@pytest.mark.parametrize("z", SIZES)
def test_shoulder_moved_out_clears_bay(z):
    res = load(z)
    g = res["layout"]
    add = [r for r in res["rows"] if r["joint"] == "shoulder_roll" and r["dir"] == "adduction"][0]["extra"]
    assert add["gap_at_roll0_bare_mm"] >= 2 * g["skin"] + js.SH_REST_AIR - 1e-6, (z, add)
    assert add["min_abduction_skin"] == 0.0
    assert g["sh_y"] > g["sh_y0"]


@pytest.mark.parametrize("z", SIZES)
def test_neck_rise_minimal_and_reaches_target(z):
    g = js.layout(z)
    if g["neck_rise"] > 0:      # minimal: 0.5 mm less misses a target (skin-on 45 deg or bare 50 deg)
        c = js.neck_contacts(dict(g, neck_z=g["neck_z"] - 0.5), js.head_box(g))
        assert any(x is not None and x < n for x, n in zip(c, (50, 45, 50, 45))), (z, c)
    rows = {r["dir"]: r for r in load(z)["rows"] if r["joint"] == "neck_tilt"}
    assert rows["flexion"]["soft"] == 45 and rows["extension"]["soft"] == 45
    g = load(z)["layout"]
    assert g["H_standing"] == g["H"] + g["neck_rise"] == js.layout(z)["H_standing"]


@pytest.mark.parametrize("z", SIZES)
def test_hip_relief_keeps_contents(z):
    g = js.layout(z)
    assert js.relief_keep(g, g["relief"]) >= js.RELIEF_KEEP
    hp = [r for r in load(z)["rows"] if r["joint"] == "hip_pitch" and r["dir"] == "flexion"][0]
    no_rel = js.limits(120, hp["extra"]["bare_no_relief"], hp["extra"]["skin_no_relief"])["soft"]
    assert hp["soft"] >= no_rel
    assert js.HIP_RELIEF_120[z]["conflicts"], "a 120 deg relief that fits the contents would have been applied"


def test_pelvis_bay_relief_table_matches():
    import re
    src = open(os.path.join(ROOT, "cad", "pelvis_bay.scad")).read()
    rows = dict((m[0], (float(m[1]), float(m[2]), float(m[3])))
                for m in re.findall(r'\["([\w-]+)",\s*([\d.]+),\s*([\d.]+),\s*([\d.]+)\]', src.split("HIP_RELIEF = [")[1].split("];")[0]))
    for z in SIZES:
        g = js.layout(z)
        strip = round(g["bay_wall"] + g["bone_w"] / 2 + g["skin"], 2)
        assert rows[z] == (js.HIP_RELIEF[z][1], js.HIP_RELIEF[z][2], strip), (z, rows[z])


def test_firmware_header_current():
    with open(js.FW_HEADER) as f:
        cur = f.read()
    assert cur == js.fw_header([load(z) for z in SIZES], cur), "run python3 sim/joint_stops.py --firmware"
