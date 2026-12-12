"""Sim fidelity upgrades 1-8 (sim/mujoco/fidelity.py, sim/mujoco/hil.py; docs/sim/SIM_FIDELITY_UPGRADES.md). No MuJoCo needed."""
import json, math, os, sys
import xml.etree.ElementTree as ET

import numpy as np
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "sim", "mujoco"))
import fidelity as F  # noqa: E402
import hil as H  # noqa: E402
import eval_sets8 as E8  # noqa: E402
import eval_sets10 as E10  # noqa: E402


# ---- 1 friction
def test_friction_table_is_the_uf_table_and_in_range():
    assert F.FRICTION_TABLE == {"soft_rubber": {"concrete": 0.85, "wood": 0.95}, "hard_rubber": {"concrete": 0.60, "wood": 0.70}}
    for s in F.SURFACE_MATERIAL:
        for fl in ("concrete", "wood"):
            assert 0.6 <= F.friction_for(s, fl) <= 0.95
    assert F.FLOOR_GEOM_MU < min(min(v.values()) for v in F.FRICTION_TABLE.values())   # max() picks the robot surface
    assert F.friction_for("sole", "concrete", {"sole": 0.7}) == 0.7 and F.friction_for("sole", "wood", {("sole", "wood"): 0.9}) == 0.9


def test_surface_classification():
    assert F.surface_of("L_sole_heel") == "sole" and F.surface_of("R_toe3_col0") == "toe"
    assert F.surface_of("L_shank_col0") == "shin" and F.surface_of("R_forearm_col0") == "forearm"
    assert F.surface_of("L_kneel_pad1") == "kneel_pad" and F.surface_of("pelvis_col0") == "other"


def _mini_model(tmp_path, ankle=None):
    """A tiny stand-in for a built model: floor, shank, foot sole, forearm, knee / hip / ankle joints."""
    x = """<mujoco><worldbody><geom name="floor" type="plane" size="2 2 0.05"/>
    <body name="pelvis"><geom name="pelvis_col0" type="box" size="0.04 0.05 0.07"/>
     <body name="L_thigh"><joint name="L_hip_pitch" type="hinge"/><joint name="L_hip_roll" type="hinge"/><joint name="L_hip_yaw" type="hinge"/>
      <body name="L_shank" pos="0 0 -0.1265"><joint name="L_knee" type="hinge"/><geom name="L_shank_col0" type="box" size="0.01265 0.017825 0.06325"/>
       <body name="L_ankle" pos="0 0 -0.1265"><joint name="L_ankle_pitch" type="hinge"/><joint name="L_ankle_roll" type="hinge"/>
        <body name="L_foot"><geom name="L_sole_heel" type="box" size="0.01 0.02 0.003" solref="0.022 1"/><geom name="L_foot_m0" type="box" size="0.01 0.01 0.01" contype="0" conaffinity="0"/></body></body></body></body>
     <body name="R_shank" pos="0 0 -0.1265"><geom name="R_shank_col0" type="box" size="0.01265 0.017825 0.06325"/>
       <body name="R_ankle" pos="0 0 -0.1265"/></body>
     <body name="L_forearm"><geom name="L_forearm_col0" type="box" size="0.01265 0.017825 0.07"/></body></body></worldbody>
    <actuator><motor name="L_knee_act" joint="L_knee" ctrlrange="-7 7"/><motor name="L_hip_pitch_act" joint="L_hip_pitch" ctrlrange="-5.7 5.7"/>
    <motor name="L_ankle_pitch_act" joint="L_ankle_pitch" ctrlrange="-11 11"/></actuator></mujoco>"""
    p = tmp_path / "unit1_M.xml"
    p.write_text(x)
    meta = dict(size="M", actuators=[dict(joint="L_knee", servo="AK45-10", stall_nm=7.0), dict(joint="L_hip_pitch", servo="MX-64AT", stall_nm=5.7222),
                                     dict(joint="L_hip_roll", servo="XM540-W270-T", stall_nm=10.2667), dict(joint="L_hip_yaw", servo="XM430-W350-T", stall_nm=3.9333),
                                     dict(joint="L_ankle_pitch", servo="STS3250-G2.5", stall_nm=11.65), dict(joint="L_ankle_roll", servo="STS3250", stall_nm=4.9)])
    if ankle:
        meta["ankle"] = ankle
    (tmp_path / "unit1_M.meta.json").write_text(json.dumps(meta))
    return str(p)


@pytest.mark.parametrize("ankle", [None, "rsu_j6248p"])
def test_convert_sets_friction_soft_contact_pad_and_joint_loss(tmp_path, ankle):
    src = _mini_model(tmp_path, ankle)
    out = str(tmp_path / "out.xml")
    rep = F.convert(src, "M", out)["report"]
    g = {e.get("name"): e for e in ET.parse(out).getroot().iter("geom")}
    j = {e.get("name"): e for e in ET.parse(out).getroot().iter("joint")}
    assert float(g["floor"].get("friction").split()[0]) == F.FLOOR_GEOM_MU
    assert float(g["L_sole_heel"].get("friction").split()[0]) == 0.85
    assert float(g["L_shank_col0"].get("friction").split()[0]) == 0.60
    assert g["L_foot_m0"].get("friction") is None                                  # non-colliding mass items untouched
    assert g["L_sole_heel"].get("solref") == "0.022 1"                              # sole pad stiffness kept (walk_mode_model)
    tc = float(g["L_shank_col0"].get("solref").split()[0])
    assert 0.002 <= tc <= 0.05 and g["L_forearm_col0"].get("solimp")
    pads = [n for n in g if "kneel_pad" in n]
    assert len(pads) == 4 and len(rep["kneel_pad"]) == 2                           # two bays per shank, both shanks
    assert float(g["L_kneel_pad0"].get("friction").split()[0]) == 0.85
    assert abs(float(j["L_knee"].get("frictionloss")) - 0.14) < 1e-6               # 2 % of 7 N m
    assert abs(float(j["L_hip_pitch"].get("armature")) - 0.004) < 1e-9             # JAD-101 rotor inertia x 200^2
    assert j["L_hip_roll"].get("frictionloss") and j["L_hip_yaw"].get("frictionloss")
    assert (j["L_ankle_pitch"].get("frictionloss") is not None) == (ankle == "rsu_j6248p")   # RSU ankle only
    meta = json.load(open(out.replace(".xml", ".meta.json")))
    assert meta["fidelity"]["motor_placeholder"] is False


def test_kneel_pad_at_all_six_sizes_with_the_lower_bay_raised(tmp_path):
    """Craig 4:21 PM PT (M-HD) + 5:50 PM PT (S, HD-S); 6:14 PM PT pick 1: the lower bay and its pad are raised, at most what keeps
    the two bays 2 mm apart (76 mm OD)."""
    import rsu_ankle as RA
    assert F.KNEEL_PAD_SIZES == F.SIZES
    for n in F.SIZES:
        up, lo = RA.chains(n, 1)
        gap = lambda r: math.hypot(up["xc"] - lo["xc"], up["zc"] - (lo["zc"] + r)) - F.KNEEL_PAD["motor_od_mm"]
        assert 0 < F.RAISE_LOWER_MM[n] <= 12.0 and gap(F.RAISE_LOWER_MM[n]) >= 1.99, n
        pads = F.kneel_pads(n)
        assert abs(pads[1][1] - (lo["zc"] + F.RAISE_LOWER_MM[n])) < 1e-9 and abs(pads[0][1] - up["zc"]) < 1e-9
        assert F.kneel_pads(n, raise_mm=0.0)[1][1] == lo["zc"]
    src = _mini_model(tmp_path)
    out = str(tmp_path / "s.xml")
    F.convert(src, "S", out)
    assert len([e for e in ET.parse(out).getroot().iter("geom") if "kneel_pad" in e.get("name", "")]) == 4


# ---- 3 motor model (wired to JAD-101, sim/torque_budget_realistic.py)
def test_motor_model_uses_the_realistic_curves():
    tb = F.load_torque_budget()
    assert tb is not None and os.path.exists(F.TORQUE_BUDGET_DOC)
    mm = F.MotorModel(["AK45-10", "MX-64AT", "XM540-W270-T", "XM430-W350-T"], [7.0, 5.722, 10.267, 3.933], [14.53, 6.31, 3.03, 4.64])
    assert not mm.placeholder
    c0 = mm.curve(np.zeros(4))
    assert abs(c0[0] - 7.0) < 1e-6                                                 # AK45-10 peak
    assert abs(c0[1] - tb["t_at_speed"]("MX-64AT", 0.0)) < 1e-3 and c0[1] < 5.722  # MX-64AT graph ends below the spec stall
    assert c0[3] == 3.933                                                           # XM430 not in JAD-101: straight line
    w = np.array([4.0, 4.0, 1.0, 2.0])
    assert np.all(mm.curve(w) <= c0 + 1e-9)
    assert abs(mm.curve(w)[0] - tb["t_at_speed"]("AK45-10", 4.0)) < 0.05
    assert np.allclose(mm.derate(), 1.0)
    for _ in range(30000):                                                          # 300 s at the continuous rating
        mm.update(np.array([2.5, 1.1444, 2.0533, 1.0]), np.zeros(4), 0.01)
    assert mm.T[0] > 95.0 and mm.T[3] == mm.t_amb[3]                                # warm 35 C ambient + sleeve: past the limit
    assert mm.derate()[0] < 1.0
    e = mm.efficiency(np.array([2.5, 1.0, 2.0, 1.0]))
    assert 0 < e[0] < 1 and 0 < e[1] < 1 and np.isnan(e[3])
    assert abs(F.reflected_armature("MX-64AT") - 1.0e-7 * 200.0 ** 2) < 1e-12


# ---- 4 joint losses
def test_joint_loss_values_and_sources():
    assert F.JOINT_LOSS["hip_pitch"]["backlash_arcmin"] == 20.0 and F.JOINT_LOSS["hip_roll"]["backlash_arcmin"] == 15.0
    assert F.JOINT_LOSS["knee"]["backlash_arcmin"] == 18.0
    assert F.loss_for("L_ankle_pitch", 11.0, False) is None and F.loss_for("L_ankle_pitch", 11.0, True)
    assert F.loss_for("L_elbow", 4.9, True) is None


# ---- 5 randomization guard
@pytest.mark.parametrize("name", ["HOLD", "FRESH", "FLOOR_EVAL", "FLOOR_EVAL9", "STAND_EVAL9", "FLOOR_EVAL10", "ROBUST+HOLD"])
def test_guard_refuses_held_out_sets_by_name(name):
    with pytest.raises(F.HeldOutError):
        F.assert_practice(name)
    with pytest.raises(F.HeldOutError):
        F.draw_randomization(name, "x")


def test_guard_refuses_held_out_episodes_by_content():
    for nm, pv in E8.HOLD + E8.FRESH:
        with pytest.raises(F.HeldOutError):
            F.assert_practice("PRACTICE", [("renamed", pv)])
    for nm, fl in E8.FLOOR_EVAL:
        with pytest.raises(F.HeldOutError):
            F.assert_practice("PRACTICE", [("renamed", dict(seed=0), fl)])
    nm, pv, fl = E10.FLOOR_EVAL10[0]
    with pytest.raises(F.HeldOutError):
        F.assert_practice("PRACTICE", [(nm, dict(seed=0))])
    with pytest.raises(F.HeldOutError):
        F.assert_practice("PRACTICE", [("renamed", dict(seed=0), fl)])


def test_practice_sets_pass_and_draws_are_bounded_and_deterministic():
    eps = F.practice_episodes()
    assert len(eps) == len(E8.ROBUST) + len(E8.TUNE) + len(E8.FLOOR_TUNE) == 30
    a, b = F.draw_randomization("PRACTICE", "robust/seed0"), F.draw_randomization("PRACTICE", "robust/seed0")
    assert a == b and a != F.draw_randomization("PRACTICE", "robust/seed1")
    for k, (lo, hi) in F.DR_RANGES.items():
        assert lo <= a[k] <= hi


# ---- 6 hand tendon (gated)
def test_hand_tendon_is_gated_and_inactive():
    assert F.HAND_TENDON["active"] is False and not F.hand_sim_exists()
    with pytest.raises(NotImplementedError):
        F.install_hand_tendon(None)
    assert abs(F.tendon_tip_force(100.0, math.pi, 0.1) - 100 * math.exp(-0.1 * math.pi)) < 1e-9
    txt = open(os.path.join(ROOT, "docs", "mechanical", "HANDS.md"), encoding="utf-8").read().split("\n")
    assert "Sheath friction and hysteresis are not modeled" in txt[113]


# ---- 7 pad stiffness
def test_pad_modulus_and_measured_slots():
    assert abs(F.gent_E_mpa(10.0) - 0.413) < 0.002 and F.PAD["dampratio"] == 1.0
    assert all(v is None for v in F.MEASURED_PAD.values())
    sr, si, K = F.soft_contact("M", 0.017825, measured=dict(K_n_per_m=4.0e4, dampratio=0.8))
    assert sr == "%.6g 0.8" % (8.0 / math.sqrt(4.0e4)) and K == 4.0e4


# ---- 8 hardware-in-the-loop scaffold
def test_hil_never_reaches_hardware_by_accident(monkeypatch):
    monkeypatch.delenv("UNIT1_HIL_ARM", raising=False)
    with pytest.raises(H.HILDisarmed):
        H.make_backend("real", armed=True, transports=dict(knee=object(), hip=object(), ankle=object()))
    monkeypatch.setenv("UNIT1_HIL_ARM", H.ARM_PHRASE)
    with pytest.raises(H.HILDisarmed):
        H.make_backend("real")                                                      # armed=False
    with pytest.raises(H.HILDisarmed):
        H.make_backend("real", armed=True)                                          # no transports
    with pytest.raises(H.HILDisarmed):
        H.NullTransport().send(b"")
    with pytest.raises(H.HILDisarmed):
        H.DynamixelP2Driver({"L_hip_pitch": 1}).write({"L_hip_pitch": 0.1})        # not armed
    import ast
    tree = ast.parse(open(H.__file__, encoding="utf-8").read())
    imported = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    imported |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
    assert imported <= {"os"}                                                       # no can / dynamixel_sdk / serial / socket


def test_dynamixel_packet_matches_robotis_ping_example():
    assert H.dxl_crc(bytes.fromhex("FFFFFD0001030001")) == 0x4E19
    assert H.dxl_packet(1, H.INST_PING) == bytes.fromhex("FFFFFD0001030001194E")
    assert H.dxl_stuff([0xFF, 0xFF, 0xFD, 0x01]) == [0xFF, 0xFF, 0xFD, 0xFD, 0x01]


def test_mit_frame_round_trip():
    R = dict(P=(-12.5, 12.5), V=(-50.0, 50.0), KP=(0.0, 500.0), KD=(0.0, 5.0), T=(-18.0, 18.0))   # test ranges only
    b = H.mit_pack(1.0, -2.0, 10.0, 0.5, 3.0, R)
    assert len(b) == 8
    p, v, kp, kd, t = H.mit_unpack(b, R)
    assert abs(p - 1.0) < 1e-3 and abs(v + 2.0) < 0.03 and abs(kp - 10.0) < 0.2 and abs(kd - 0.5) < 2e-3 and abs(t - 3.0) < 0.01
    with pytest.raises(NotImplementedError):
        H.AK45CanDriver({"L_knee": 1}, armed=True).frames_torque({"L_knee": 1.0})  # ranges TBD (fabricator)


# ---- controller caps (Craig 6:14 PM PT pick 2)
def test_controller_caps_are_the_motor_model_caps_in_place():
    import types
    names = ["L_knee", "L_hip_pitch", "L_hip_roll", "L_hip_yaw", "L_ankle_pitch"]
    acts = [dict(servo="AK45-10"), dict(servo="MX-64AT"), dict(servo="XM540-W270-T"), dict(servo="XM430-W350-T"), dict(servo="STS3250-G2.5")]
    stall = np.array([7.0, 5.7222, 10.2667, 3.9333, 11.65])
    w0 = np.array([14.53, 6.31, 3.03, 4.64, 3.14])
    ref = stall
    r = types.SimpleNamespace(names=names, acts=acts, stall=stall, w0=w0)
    mm = F.MotorModel([a["servo"] for a in acts], r.stall, r.w0)
    rep = F.apply_controller_caps(r, mm)
    assert r.stall is ref                                                           # in place: the walker holds the same array
    assert abs(r.stall[1] - 2.75) < 0.01 and abs(r.stall[2] - 8.33) < 0.01          # hip pitch 2.75, hip roll 8.33 N m
    assert r.stall[0] == 7.0 and r.stall[3] == 3.9333 and r.stall[4] == 11.65       # AK45-10 peak; no JAD-101 curve: rating kept
    assert set(rep) == {"L_hip_pitch", "L_hip_roll"}
    assert np.all(r.w0 <= np.array([14.53, 6.31, 3.03, 4.64, 3.14]) + 1e-9)
