"""Realistic torque budget (docs/optimization/TORQUE_BUDGET_REALISTIC_2026-12-11.md, sim/torque_budget_realistic.py; Craig 2026-12-11
5:14 PM PT): the report's generated block is current, the realistic numbers stay on the published data, and the flagged status changes hold."""
import math
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "sim"), os.path.join(ROOT, "sim", "mujoco"), os.path.join(ROOT, "bom")]
import torque_budget_realistic as TB  # noqa: E402

O = TB.build()


def rows(v, j, key):
    return [r for r in O["rows"][v] if r["j"] == j and r["key"] == key and "screening" not in r["label"]]


def test_report_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "sim", "torque_budget_realistic.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-500:] + r.stderr


def test_published_figures_carried():
    ak = TB.MOT["AK45-10"]
    assert (ak["t_max"], ak["rated"], ak["j_rotor"], ak["ratio"]) == (7.0, 2.5, 157.33e-7, 10.0)
    assert abs(TB.ak45_rpm(0.0, 24.0) - 150.0) < 1e-9 and abs(TB.ak45_rpm(3.0, 24.0) - 110.0) < 1e-9
    j6 = TB.MOT["J6248P"]
    assert (j6["t_max"], j6["rated"], j6["nl24"], j6["rated_rpm24"]) == (97.0, 30.0, 60.0, 40.0)
    assert abs(TB.damiao_rpm(j6, 30.0, 24.0) - 40.0) < 1e-9          # the curve passes through the published rated point
    sts = TB.MOT["STS3215"]
    assert abs(sts["t_max"] - 16.5 * TB.KGCM) < 1e-12 and abs(sts["cont"] - 4.0 * TB.KGCM) < 1e-12
    # ROBOTIS graph maxima are below the stall ratings (the reason the hips get worse)
    assert TB.MOT["MX-64AT"]["t_max"] < 0.5 * TB.MOT["MX-64AT"]["stall_spec"]
    assert TB.MOT["XM540-W270-T"]["t_max"] < TB.MOT["XM540-W270-T"]["stall_spec"]


def test_derating_and_efficiency_bounds():
    for lim in (70.0, 80.0, 100.0):
        assert 0.6 < TB.derate(lim) < 0.8
    for key in ("MX-64AT", "XM540-W270-T", "AK45-10", "J6248P", "STS3215"):
        e = TB.eff_at(key, TB.MOT[key].get("rated", TB.MOT[key]["cont"]))
        assert 0.2 < e < 0.8, key


def test_ankle_pitch_flags_pass_to_fail():
    for v in (1.4, 1.2):
        rs = rows(v, "ankle_pitch", "J6248P")
        assert len(rs) == 6
        for r in rs:
            assert r["old_short"] <= 1.0 + 1e-9 and r["short"] > 1.0, (v, r["n"])
            assert r["gov"] == "c"                                       # set by the speed under load
    # it passes only with no torque at peak speed, no rotor term and an ideal linkage (sensitivity R4)
    for n in TB.SIZES:
        lab, key, tr = TB.options(n)["ankle_pitch"][0]
        assert TB.evaluate(n, 1.4, "ankle_pitch", lab, key, tr, inertia=False, corner=0.0, eta_link=1.0)["short"] <= 1.0 + 1e-9


def test_other_joints_and_e86():
    for r in rows(1.4, "ankle_roll", "J6248P"):
        assert r["short"] < 0.2 and r["th"] < 0.5
    for r in rows(1.4, "hip_roll", "XM540-W270-T") + rows(1.4, "hip_pitch", "MX-64AT"):
        assert r["short"] > r["old_short"] > 1.0
    flips = sorted(r["n"] for r in rows(1.2, "hip_roll", "XM540-W270-T") if r["old_short"] <= 1.0 + 1e-9 < r["short"])
    assert flips == ["M"]          # ["HD-M", "M"] before the AK45-10 hip pitch mass (+254 g, OPEN_FLAGS E114): HD-M is already short at the old figure now
    e86 = TB.knee_e86(O)
    assert set(e86) == set(TB.SIZES)
    for n, k in e86.items():
        assert k["T_peak"] > k["T_load"] and k["rated"] > k["rms"] > 2.5 and 2.0 < k["short"] < k["old"]


def test_hands_continuous_below_knife_squeeze_holds():
    for n, h in O["hands"].items():
        assert h["knife_old"] and not h["knife_new"] and not h["knife_new_hi"], n
        assert h["cont"][1] < h["old_cont"][0]
        assert abs(h["squeeze"][0] - h["pin"]) < 1e-6                   # the 78 N squeeze stays pin-capped
        assert 0.3 < h["eta"][0] < h["eta"][1] < 0.7
        assert h["dl"][0] > h["dl"][1] and h["spool_deg"][1] > 100     # 30 GPa stretches more than 60 GPa


def test_picks_approved_549_pm():
    """Craig approved 5:49 PM PT: picks 1-5. Speed under load and the rotor term are the base method (picks 1, 2)."""
    doc = open(os.path.join(ROOT, "docs", "optimization", "TORQUE_BUDGET_REALISTIC_2026-12-11.md"), encoding="utf-8").read()
    assert doc.count("**APPROVED (a), Craig 5:49 PM PT.**") == 5
    an = TB.ankle_2030(O)                                   # pick 3: 2030 ankle pitch requirement
    assert list(an) == list(TB.SIZES)
    assert [round(a["w"], 1) for a in an.values()] == [15.7, 14.8, 14.1, 13.4, 12.8, 12.8]
    tc = [a["T_corner"] for a in an.values()]
    assert 8.5 <= min(tc) and max(tc) <= 10.70     # 10.65 before the AK45-10 hip pitch mass (+254 g, OPEN_FLAGS E114)
    pk = [a["T_peak"] for a in an.values()]
    assert 34.0 <= min(pk) and max(pk) <= 42.7     # 42.6 before the AK45-10 hip pitch mass (+254 g, OPEN_FLAGS E114)
    for a in an.values():
        assert a["short"] > 1.0 >= a["old"] - 0.011
    assert TB.STRETCH_LIMIT_MM == 5.0                        # pick 5
    for n, h in O["hands"].items():
        assert h["knife_squeeze"], n                        # pick 4: the knife grip as a short squeeze
        assert 14.5 < h["ea_need_kN"] < 18.0, n
        assert h["ea_need_kN"] * 1000 * TB.STRETCH_LIMIT_MM / 1000 == pytest_approx(h["t_line"] * h["L"])


def pytest_approx(x):
    return _Approx(x)


class _Approx:
    def __init__(self, x):
        self.x = x

    def __eq__(self, y):
        return abs(y - self.x) < 1e-6 * max(1.0, abs(self.x))
