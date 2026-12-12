"""Parallel DM-J6248P RSU ankle in the sim (sim/mujoco/rsu_ankle.py; Craig 4:21 / 4:23 PM PT Dec 11 2026). No MuJoCo needed."""
import json, math, os, runpy, subprocess, sys, tempfile
import xml.etree.ElementTree as ET

import numpy as np
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "sim", "mujoco"))
import rsu_ankle as RA  # noqa: E402

# docs/mechanical/PARALLEL_ANKLE_RSU.md section 16: worst-pose pitch / roll with both motors at peak (6 mm cranks)
DOC = {"S": (40.7, 27.0), "HD-S": (44.7, 28.9), "M": (51.2, 29.3), "HD-M": (56.7, 31.0), "L": (55.5, 39.1), "HD": (56.5, 38.1)}
DOC_SPEED = {"S": 16.0, "HD-S": 14.9, "M": 14.2, "HD-M": 13.4, "L": 12.9, "HD": 12.9}


@pytest.mark.parametrize("n", RA.SIZES)
def test_worst_pose_limits_match_the_doc(n):
    w6 = RA.grid_worst(n, crank_t=6.0)
    assert abs(w6["pitch_nm"] - DOC[n][0]) <= 0.6 and abs(w6["roll_nm"] - DOC[n][1]) <= 0.3
    assert abs(w6["pitch_rad_s"] - DOC_SPEED[n]) <= 0.1
    w4 = RA.grid_worst(n)                               # Craig's 4 mm cranks move the result by under 1 N m
    assert abs(w4["pitch_nm"] - w6["pitch_nm"]) < 1.0 and abs(w4["roll_nm"] - w6["roll_nm"]) < 1.0
    assert w4["roll_nm"] > 4 * 4.903                    # far above the serial STS3250's 4.90 N m roll


@pytest.mark.parametrize("n", ("S", "M", "L", "HD"))
def test_jacobian_matches_the_bom_script(n):
    F = runpy.run_path(os.path.join(ROOT, "bom", "rsu_shank_frame.py"), run_name="rsu_frame_for_test")
    C = RA.chains(n)
    for th, ph in ((0, 0), (20, -15), (-25, 25), (10, 5)):
        a = np.array(F["jacobian"](C, math.radians(th), math.radians(ph)))
        b = RA.jacobian(C, math.radians(th), math.radians(ph))
        assert np.allclose(a, b, atol=1e-5)
        g = RA.JGrid(n)(math.radians(th), math.radians(ph))
        assert np.allclose(g, b, atol=2e-3)


def test_coupled_clip_is_the_motor_polygon():
    J = RA.jacobian(RA.chains("L"), 0.0, 0.0)
    kp, kr = RA.joint_capacity(J)
    t, tm = RA.coupled_clip(J, np.array([1e4, 0.0]), np.zeros(2))     # pure pitch demand: limited, one motor at peak
    assert max(abs(tm)) == pytest.approx(RA.PEAK_NM)
    t2, _ = RA.coupled_clip(J, np.array([0.5 * kp, 0.5 * kr]), np.zeros(2))   # inside the polygon: unchanged
    assert np.allclose(t2, [0.5 * kp, 0.5 * kr])
    t3, tm3 = RA.coupled_clip(J, np.array([0.0, 1e4]), np.array([0.0, 100.0]))  # motoring past no-load speed: no torque
    assert np.allclose(tm3, 0.0)


def test_armature_and_mass():
    for n in RA.SIZES:
        a = RA.armature(n)
        assert 0.03 < a["pitch"] < 0.06 and 0.01 < a["roll"] < 0.04
        lumps = RA.shank_lumps(n)
        assert sum(g for lab, g, _ in lumps if "motor" in lab and "cradle" not in lab) == pytest.approx(2 * 660.0)
    assert RA.MOTOR_G == 660.0 and RA.MOTOR_G_ALT == 628.0 and RA.CRANK_T == 4.0


def test_built_model_has_the_rsu_ankle():
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([sys.executable, os.path.join(ROOT, "sim", "mujoco", "build_model.py"), "--size", "S", "--ankle", "serial_sts3250", "--out", d],
                       check=True, capture_output=True)
        x0 = os.path.join(d, "unit1_S.xml")
        m0 = json.load(open(x0.replace(".xml", ".meta.json")))
        out = os.path.join(d, "rsu.xml")
        info = RA.convert(x0, "S", out)
        root = ET.parse(out).getroot()
        for j in root.iter("joint"):
            if j.get("name", "").endswith(("ankle_pitch", "ankle_roll")):
                lo, hi = map(float, j.get("range").split())
                assert lo == pytest.approx(-math.radians(25), abs=1e-5) and hi == pytest.approx(math.radians(25), abs=1e-5)
                assert float(j.get("armature")) > 0.01
        m1 = json.load(open(out.replace(".xml", ".meta.json")))
        assert m1["ankle"] == "rsu_j6248p"
        assert 2.0 < info["added_kg"] < 3.0
        assert m1["total_mass_kg_input"] == pytest.approx(m0["total_mass_kg_input"] + info["added_kg"])
        k0 = {a["joint"]: a["kp"] for a in m0["actuators"]}
        assert all(a["kp"] == k0[a["joint"]] for a in m1["actuators"])      # no gain retune
