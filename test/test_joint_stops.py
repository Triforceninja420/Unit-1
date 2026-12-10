"""Joint stops (docs/JOINT_STOPS.md): generated files are current and the stop rule holds.

numpy only (no MuJoCo, no OpenSCAD): the geometry sweep is recomputed for M and compared with the committed JSON.
"""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "sim"))
import joint_stops as js  # noqa: E402

SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]
JOINTS = {"hip_pitch", "hip_roll", "hip_yaw", "shoulder_pitch", "shoulder_roll", "shoulder_yaw", "elbow", "forearm_roll",
          "wrist_flex", "wrist_dev", "neck_tilt", "head_yaw"}


def load(z):
    with open(os.path.join(ROOT, "docs", f"joint_stops_{z}.json")) as f:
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
    assert hp["soft"] == 98.5 and hp["hard"] == 103.5
