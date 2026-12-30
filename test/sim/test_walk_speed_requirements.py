"""Walk pass 3 (retired/docs/sim/WALK_MODE_PASS3.md): stretch speed targets and the paper actuator-requirements study
(sim/walk_speed_requirements.py, sim/mujoco/results/walk_speed_requirements.json), the slow-walk bars kept (Craig 2:51 PM PT
pick 3), the 40.82 kg cap used (Craig 3:02 PM PT) and the swing-profile option in sim/mujoco/dcm_walk.py."""
import math
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "sim"), os.path.join(ROOT, "sim", "mujoco"), os.path.join(ROOT, "bom")]
import dcm_basic as DB  # noqa: E402
import dcm_walk as DW  # noqa: E402
import mass_budget as MB  # noqa: E402
import walk_speed_requirements as W  # noqa: E402

BARS = {"S": 0.483, "HD-S": 0.501, "M": 0.517, "HD-M": 0.534, "L": 0.55, "HD": 0.55}   # Craig pick 3: unchanged


def test_json_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "sim", "walk_speed_requirements.py"), "--check"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_slow_bars_unchanged_and_targets_scale():
    for n, bar in BARS.items():
        H = W.V.VARIANTS[n]["H"]
        assert abs(DB.bars(H)["slow_walk_m_s"] - bar) < 0.0015, n
        t = W.targets(n)
        assert abs(t["slow"] - bar) < 0.003, n                         # leg-length scaling lands on the height-scaled bar
        assert t["slow"] < t["normal_lo"] < t["normal_hi"] < t["run"] < t["sprint_ref"], n
        assert t["fr_run"] > 1.0                                       # the run target is past Fr = 1: needs a flight phase


def test_cap_is_the_source_of_truth():
    o = W.build()
    assert o["cap_kg"] == MB.CAP_KG == 40.82
    for n, e in o["sizes"].items():
        for g in W.GAIT_ORDER:
            for c in ("full", "baseline"):
                it = e["iterate"][g][c]
                if it["converged"]:
                    assert abs(it["margin"] - (MB.CAP_KG - it["m"])) < 1e-6
                    assert it["m"] >= it["m0"]                         # adding capability never removes mass
        for b in ("walk", "run"):
            assert e["sized"][b]["m"] <= W.SIZE_TO * MB.CAP_KG + 1e-6     # skin-on sized under 90 % of the cap


def test_mass_feedback_raises_torque():
    for n in W.SIZES:
        a = W.need(n, "normal", 20.0, "bare")["knee"]["T"]
        b = W.need(n, "normal", 30.0, "bare")["knee"]["T"]
        assert abs(b / a - 1.5) < 1e-9


def test_trap_profile():
    for a in (0.1, 0.25, 0.5):
        assert DW.trap_profile(0.0, a) == 0.0 and abs(DW.trap_profile(1.0, a) - 1.0) < 1e-12
        xs = [DW.trap_profile(i / 200, a) for i in range(201)]
        assert all(x1 >= x0 for x0, x1 in zip(xs, xs[1:]))
        vmax = max((x1 - x0) * 200 for x0, x1 in zip(xs, xs[1:]))
        assert abs(vmax - 1 / (1 - a)) < 0.02
    assert DW.DEFAULT["swing_shape"] == 0.0                            # default stays min-jerk (pass-2 results unchanged)
    assert math.isclose(DW.min_jerk(0.5), 0.5)


def test_full_body_is_headline_and_bare_is_faster():
    """Craig 3:29 / 3:30 PM PT: the full silicone body is sized to the human targets; with the same actuators the
    lighter configurations are at least as fast."""
    o = W.build()
    for n, e in o["sizes"].items():
        assert e["mass"]["full"] > e["mass"]["baseline"] > e["mass"]["bare"]
        for b, g in W.SIZING.items():
            t = e["top"][b]
            assert abs(t["full"]["v_h"] - W.GAITS[g]["v_h"]) < 0.01, (n, b)
            assert t["bare"]["v_h"] >= t["baseline"]["v_h"] >= t["full"]["v_h"] - 1e-9, (n, b)
        for g in ("normal", "run"):
            for j in W.JOINTS:
                s_ = e["sleeves"][g]
                assert s_["full"][j]["tight"] >= s_["full"][j]["pleated"] >= s_["baseline"][j]["pleated"]


# Craig 5:00 PM PT (E43): human gait scaled to the leg length; kept as normal_scaled_* (history). Craig 2026-12-11 12:22 PM
# PT: the normal-walk target is 1.2-1.4 m/s at every size (docs/MASTER_SPEC.md section 2; E78 closed in walk pass 8).
APPROVED = {  # size: (E43 normal_lo, E43 normal_hi, run, sprint_ref) m/s, skin-on
    "S": (0.61, 0.71, 1.78, 3.54), "HD-S": (0.63, 0.74, 1.84, 3.67), "M": (0.65, 0.76, 1.91, 3.80),
    "HD-M": (0.67, 0.79, 1.97, 3.92), "L": (0.70, 0.81, 2.03, 4.04), "HD": (0.70, 0.81, 2.03, 4.04)}
NORMAL = (1.2, 1.4)


def test_approved_speed_targets_pinned():
    for n, (lo, hi, run, spr) in APPROVED.items():
        t = W.targets(n)
        assert (t["normal_lo"], t["normal_hi"]) == NORMAL, n                 # the new normal-walk target, every size
        assert abs(t["normal_scaled_lo"] - lo) < 0.006 and abs(t["normal_scaled_hi"] - hi) < 0.006, n   # E43, history
        assert abs(t["run"] - run) < 0.006 and abs(t["sprint_ref"] - spr) < 0.006, n
        assert abs(t["slow"] - BARS[n]) < 0.003, n                      # slow bars stay as milestone 1
    spec = open(os.path.join(ROOT, "docs", "overview", "SPEC_SHEET.md"), encoding="utf-8").read()
    row = [l for l in spec.splitlines() if l.startswith("| Walking speed targets")][0]
    for n, (lo, hi, run, spr) in APPROVED.items():
        assert f"{lo:.2f}–{hi:.2f}" in row and f"{run:.2f}" in row, n
    assert "literal 1.2–1.4 m/s is rejected" in row and "5:00 PM PT" in row
    # Craig 2026-12-11 12:22 PM PT: the normal walking speed target is 1.2-1.4 m/s; the old target is kept above as history
    assert "superseded 2026-12-11 12:22 PM PT" in row and "docs/MASTER_SPEC.md" in row
    dec = open(os.path.join(ROOT, "docs", "DECISIONS.md"), encoding="utf-8").read()
    assert "The literal human 1.2–1.4 m/s at Unit-1's size is rejected" in dec


# ---- actuator sizing at a literal 1.2 / 1.4 m/s (Craig 2026-12-11 4:06 PM PT; sim/actuator_sizing_literal.py,
# docs/optimization/ACTUATOR_SIZING_1P4_2026-12-11.md). Paper ESTIMATES; the old (E43) column is the repo's own normal gait.
import actuator_sizing_literal as AS  # noqa: E402

_AS = {}


def _as_build():
    if not _AS:
        _AS["o"] = AS.build()
    return _AS["o"]


def test_literal_sizing_report_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "sim", "actuator_sizing_literal.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_literal_sizing_changes_no_part_and_keeps_the_old_column():
    assert W.JOINTS == {"hip_pitch": "MX-64AT", "hip_roll": "XM540-W270-T", "knee": "AK45-10", "ankle_pitch": "STS3250-G2.5"}
    for n, e in _as_build()["sizes"].items():
        q = W.need(n, "normal", W.mass0(n, "full"), "full")
        for j in ("hip_pitch", "hip_roll", "knee"):
            assert abs(e["old"][j]["T"] - q[j]["T"]) < 1e-9 and abs(e["old"][j]["w"] - W.SWING_HEADROOM * q[j]["w"]) < 1e-9, (n, j)
        assert abs(e["old_v"] - W.targets(n)["normal_scaled_hi"]) < 1e-9, n


def test_literal_requirements_exceed_the_old_walk_and_grow_with_speed():
    for n, e in _as_build()["sizes"].items():
        assert 0.4 < e["fr"][1.2] < e["fr"][1.4] < 0.9, n                    # past the human walk-to-run transition near Fr 0.5
        assert 1.75 < e["vh"][1.2] < e["vh"][1.4] < 3.5, n                   # inside the fast-walk to run bridge
        for j in ("hip_pitch", "hip_roll", "knee", "ankle_pitch"):
            for k in ("T", "w", "P"):
                assert e["old"][j][k] < e["new"][1.2][j][k], (n, j, k)
                # the bridge's peak joint speed is nearly flat (hip pitch: longer range but a shorter stride): allow 2 % either way
                assert e["new"][1.4][j][k] > e["new"][1.2][j][k] * (0.98 if k == "w" else 1.0), (n, j, k)


def test_literal_ankle_matches_the_parallel_ankle_study():
    for n, e in _as_build()["sizes"].items():
        r = AS.RSU["requirement"](n, W.mass0(n, "full"), 1.4)
        assert abs(e["new"][1.4]["ankle_pitch"]["T"] - r["pitch"]) < 1e-6, n
        assert abs(e["new"][1.4]["ankle_pitch"]["w"] - r["w_need"]) < 1e-6, n
        assert abs(e["new"][1.4]["ankle_roll"]["T"] - r["roll"]) < 1e-6, n


# before the AK45-10 hip pitch mass (+254 g per robot, OPEN_FLAGS E114, ESTIMATE): S 2.70, HD-S 2.81, M 2.78, HD-M 2.99, L 2.87, HD 3.07
KNEE_1P4 = {"S": 2.74, "HD-S": 2.85, "M": 2.81, "HD-M": 3.02, "L": 2.90, "HD": 3.10}   # AK45-10 knee shortfall at 1.4 m/s


def test_literal_shortfalls_pinned():
    for n, e in _as_build()["sizes"].items():
        assert abs(e["fac"][1.4]["knee"][0]["short"] - KNEE_1P4[n]) < 0.006, n
        assert e["fac"][1.4]["ankle_pitch"][0]["short"] > 10.0, n            # serial STS3250 pitch (power / speed)
        assert e["fac"][1.4]["ankle_pitch"][1]["short"] <= 1.0 + 0.011, n    # the two-J6248P RSU: sized to the 1.4 m/s speed corner
        assert e["fac"][1.4]["hip_pitch"][0]["short"] > 3.0, n               # MX-64AT of the BOM
        lo = e["sens"]["knee"][0][1]["short"]
        assert lo > 1.2, n                                                   # the AK45-10 knee misses even with the fast-walk moments
        for j in e["fac"][1.4]:
            for k in range(len(e["fac"][1.4][j])):
                assert e["fac"][1.4][j][k]["short"] >= e["fac"][1.2][j][k]["short"] - 1e-9, (n, j, k)


def test_literal_mass_iteration_stays_under_the_cap():
    for n, e in _as_build()["sizes"].items():
        for v in AS.SPEEDS:
            it = e["it"][v]
            assert it["converged"] and it["m"] < MB.CAP_KG and it["m"] > e["m"], (n, v)
        assert e["it"][1.2]["m"] < e["it"][1.4]["m"], n
