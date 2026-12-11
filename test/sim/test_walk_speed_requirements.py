"""Walk pass 3 (docs/sim/WALK_MODE_PASS3.md): stretch speed targets and the paper actuator-requirements study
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
    spec = open(os.path.join(ROOT, "docs", "overview", "SPEC_SHEET.md")).read()
    row = [l for l in spec.splitlines() if l.startswith("| Walking speed targets")][0]
    for n, (lo, hi, run, spr) in APPROVED.items():
        assert f"{lo:.2f}–{hi:.2f}" in row and f"{run:.2f}" in row, n
    assert "literal 1.2–1.4 m/s is rejected" in row and "5:00 PM PT" in row
    # Craig 2026-12-11 12:22 PM PT: the normal walking speed target is 1.2-1.4 m/s; the old target is kept above as history
    assert "superseded 2026-12-11 12:22 PM PT" in row and "docs/MASTER_SPEC.md" in row
    dec = open(os.path.join(ROOT, "docs", "DECISIONS.md")).read()
    assert "The literal human 1.2–1.4 m/s at Unit-1's size is rejected" in dec
