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


def _real_mujoco():
    """Skip unless the real MuJoCo package is installed (same guard as test_walk8_runner.py, #12). CI installs only
    pytest and numpy, and once sim/mujoco is on sys.path, `import mujoco` finds the sim/mujoco folder, not the package."""
    mj = pytest.importorskip("mujoco")
    if not hasattr(mj, "mj_rne") or not hasattr(mj, "MjModel"):
        pytest.skip("real MuJoCo not installed (sim/mujoco folder shadowing the package)")
    return mj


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
    _real_mujoco()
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


# ---- leg clearance and the walking-speed rule (Craig 6:56 PM PT Dec 11) --------------------------------------------------------
def _run(**k):
    return dict(dict(fell=False, clear_mm=30.0, end_tilt_deg=3.0, sp=0.2, v_plan=0.3), **k)


def test_strict_rsu_needs_clearance_and_walking_speed():
    assert RA.strict_rsu(_run())
    assert not RA.strict_rsu(_run(fell=True))
    assert not RA.strict_rsu(_run(clear_mm=None))               # clearance not measured: cannot pass
    assert not RA.strict_rsu(_run(clear_mm=19.9)) and RA.strict_rsu(_run(clear_mm=20.0))
    assert not RA.strict_rsu(_run(end_tilt_deg=10.1))
    assert not RA.strict_rsu(_run(sp=0.0))                       # standing still does not pass
    assert not RA.strict_rsu(_run(sp=0.1499)) and RA.strict_rsu(_run(sp=0.15))   # 50 % of the planned 0.3 m/s
    assert not RA.strict_rsu(_run(v_plan=None)) and not RA.strict_rsu(_run(v_plan=0.0))
    assert RA.MIN_SPEED_FRAC == 0.5 and RA.CLR_MARGIN_MM == 20.0
    assert RA.strict(_run(sp=0.0))                               # the serial rule is unchanged


@pytest.mark.parametrize("n", RA.SIZES)
def test_clearance_envelope_geometry(n):
    for mirror in (False, True):
        for th, ph in ((0, 0), (0.4, 0), (-0.4, 0), (0, 0.4), (0, -0.4), (0.3, -0.3)):
            sh = RA.clearance_shapes(n, th, ph, mirror=mirror)
            assert [x[1] for x in sh] == ["cylinder", "cylinder", "box", "capsule", "box", "capsule"]
            C = RA.chains(n, 1)
            sg = -1.0 if mirror else 1.0
            for k, ch in enumerate(C):
                cyl, crank, rod = sh[k], sh[2 + 2 * k], sh[3 + 2 * k]
                assert cyl[4] == pytest.approx(41.0) and np.linalg.norm(np.subtract(cyl[3], cyl[2])) == pytest.approx(68.5)
                assert np.linalg.norm(np.subtract(crank[3], crank[2])) == pytest.approx(ch["rc"])        # the pin is one crank radius out
                assert crank[4] == pytest.approx(RA.CRANK_T / 2)
                assert np.linalg.norm(np.subtract(rod[3], rod[2])) == pytest.approx(ch["L"], abs=1e-3)     # the rod keeps its length
                assert np.sign(crank[3][1]) == sg * (1 if k == 0 else -1)
    L, R = RA.clearance_shapes(n, 0.2, 0.15), RA.clearance_shapes(n, 0.2, -0.15, mirror=True)
    for a, b in zip(L, R):                                       # the right leg is the mirror image, roll -> -roll
        assert np.allclose(a[2], (b[2][0], -b[2][1], b[2][2])) and np.allclose(a[3], (b[3][0], -b[3][1], b[3][2]))


def test_converted_model_has_the_clearance_envelope():
    _real_mujoco()
    import mujoco
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([sys.executable, os.path.join(ROOT, "sim", "mujoco", "build_model.py"), "--size", "S", "--ankle", "serial_sts3250", "--out", d],
                       check=True, capture_output=True)
        x0 = os.path.join(d, "unit1_S.xml")
        RA.convert(x0, "S", os.path.join(d, "with.xml"))
        RA.convert(x0, "S", os.path.join(d, "without.xml"), clearance=False)
        m1, m0 = (mujoco.MjModel.from_xml_path(os.path.join(d, f)) for f in ("with.xml", "without.xml"))
        assert m1.nbody == m0.nbody and m1.ngeom == m0.ngeom + 12
        assert m1.body_mass.sum() == pytest.approx(m0.body_mass.sum(), rel=1e-9)        # zero mass, no contact
        nm = lambda g: mujoco.mj_id2name(m1, mujoco.mjtObj.mjOBJ_GEOM, g) or ""
        ids = {s: sorted((g for g in range(m1.ngeom) if nm(g).startswith(f"{s}_rsu_clr")), key=lambda g: int(nm(g)[len(s) + 8:])) for s in "LR"}
        assert len(ids["L"]) == len(ids["R"]) == 6
        assert all(m1.geom_contype[g] == 0 and m1.geom_conaffinity[g] == 0 for s in "LR" for g in ids[s])
        d1 = mujoco.MjData(m1)
        mujoco.mj_forward(m1, d1)
        for a, b in zip(ids["L"], ids["R"]):                                              # mirror images about the sagittal plane
            assert d1.geom_xpos[a][0] == pytest.approx(d1.geom_xpos[b][0], abs=1e-6) and d1.geom_xpos[a][1] == pytest.approx(-d1.geom_xpos[b][1], abs=1e-6)
        info = {s: dict(g=ids[s], u=np.array(m1.body_pos[mujoco.mj_name2id(m1, mujoco.mjtObj.mjOBJ_BODY, f"{s}_ankle")], float),
                        qp=int(m1.jnt_qposadr[mujoco.mj_name2id(m1, mujoco.mjtObj.mjOBJ_JOINT, f"{s}_ankle_pitch")]),
                        qr=int(m1.jnt_qposadr[mujoco.mj_name2id(m1, mujoco.mjtObj.mjOBJ_JOINT, f"{s}_ankle_roll")])) for s in "LR"}
        q0, mass0 = d1.qpos.copy(), m1.body_mass.copy()
        d1.qpos[info["L"]["qp"]], d1.qpos[info["L"]["qr"]] = 0.3, -0.2
        RA.clearance_update(m1, d1, "S", info)
        assert np.allclose(m1.body_mass, mass0)
        # the posed rod capsule ends on the pin and keeps the rod length
        sh = RA.clearance_shapes("S", 0.3, -0.2)
        g = ids["L"][3]
        half = m1.geom_size[g][1]
        assert 2 * half * 1000 == pytest.approx(np.linalg.norm(np.subtract(sh[3][3], sh[3][2])), abs=0.05)
        assert RA.clearance_shapes("S", 9.0, 9.0)                                          # outside the workspace: holds the neutral pose
