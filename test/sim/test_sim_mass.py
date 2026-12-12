"""The sim's mass: one source of truth (sim/sim_mass.py), the budget it is built on, and the model that carries it."""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sim"))
sys.path.insert(0, os.path.join(ROOT, "bom"))

import sim_mass as SM  # noqa: E402
import variants as V  # noqa: E402
import mass_budget as M  # noqa: E402
import ak45_study as A  # noqa: E402


def test_doc_block_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "sim", "sim_mass.py"), "--check"])
    assert r.returncode == 0, "docs/sim/SIM_MASS.md is stale: run python sim/sim_mass.py --write"


def test_six_sizes_under_the_cap_with_margin():
    assert SM.SIZES == ("S", "HD-S", "M", "HD-M", "L", "HD")
    for n in SM.SIZES:
        lo, hi = SM.total_kg(n)
        assert lo < hi < SM.CAP_KG, n
        assert SM.CAP_KG - hi > 8.5, n                          # the thinnest margin is HD: 9.49 kg at first writing, 8.81 kg with the ankle pitch stage (A1)


def test_total_is_budget_plus_knee_block_plus_ankle_exactly():
    for n in SM.SIZES:
        b, k, a, t = M.budget_final(n), SM.knee_net_g(n), SM.ankle_net_g(n), SM.total_kg(n)
        h = SM.hip_pitch_net_g(n)                               # AK45-10 hip pitch over the MX-64AT, 2 x (262 - 135) g (OPEN_FLAGS E114; ESTIMATE)
        assert h == (254.0, 254.0), n
        assert abs(t[0] - (b[0] + (k[0] + a[0] + h[0]) / 1000)) < 1e-12 and abs(t[1] - (b[1] + (k[1] + a[1] + h[1]) / 1000)) < 1e-12
        assert 0.40 < k[0] / 1000 < k[1] / 1000 < 0.70, n       # AK45-10 block net of the XH540: 0.45-0.62 kg per robot
        # drawn ankles net of the replaced undrawn share (-8 to +249 g) plus the two 187 g pitch stages (A1) plus the stage drawn beside the
        # ankle (Craig 7:53 AM PT D9: +59.5 to +82.2 g per robot, bom/ankle_joint.py d9_delta_g)
        assert -0.01 + 0.374 + 0.05 < a[1] / 1000 < a[0] / 1000 < 0.26 + 0.374 + 0.09, n
        assert 0.05 < SM.d9_net_g(n) / 1000 < 0.09, n
        assert SM.pitch_stage_net_g(n) == 374.0, n


def test_ankle_gross_masses_match_the_ankle_doc():
    want = {"S": 111.4, "HD-S": 159.2, "M": 131.1, "HD-M": 188.9, "L": 154.9, "HD": 205.6}
    for n, w in want.items():
        assert abs(SM.ankle_per_g(n)[0] - w) < 0.06, n


def test_lines_close_to_the_budget_exactly():
    # final() - generic sim total = the sum of the corrections listed line by line
    for n in SM.SIZES:
        ls = SM.lines_vs_budget(n)
        lo, hi = SM.old_sim_kg(n)
        flo, fhi = M.budget_final(n)
        assert abs(sum(x[1] for x in ls) / 1000 - (flo - lo)) < 1e-9, n
        assert abs(sum(x[2] for x in ls) / 1000 - (fhi - hi)) < 1e-9, n


def test_ankle_lines_close_to_ankle_net():
    for n in SM.SIZES:
        ls = SM.ankle_lines(n)
        lo, hi = SM.ankle_net_g(n)
        assert abs(sum(x[1] for x in ls) - lo) < 1e-9 and abs(sum(x[2] for x in ls) - hi) < 1e-9, n


def test_knee_lines_close_to_knee_net():
    for n in SM.SIZES:
        ls = SM.knee_lines(n)
        lo, hi = SM.knee_net_g(n)
        assert abs(sum(x[1] for x in ls) - lo) < 1e-9 and abs(sum(x[2] for x in ls) - hi) < 1e-9, n


def test_guess_lines_match_the_knee_study():
    # the study's own high - low spread is the spring (30 g) plus CAN (20 g) guess ranges
    for n in SM.SIZES:
        d = A.mass_delta(n)
        assert abs((d[1] - d[0]) - ((SM.KNEE_SPRING_G[1] - SM.KNEE_SPRING_G[0]) + (SM.KNEE_CAN_G[1] - SM.KNEE_CAN_G[0]))) < 1e-9


def test_generic_layer_is_untouched():
    assert [round(x, 2) for x in V.total_kg("S")] == [7.25, 8.60]
    assert [round(x, 2) for x in V.total_kg("HD")] == [9.84, 11.75]


def test_pod_is_aft_and_inside_the_budget_pod():
    for n in SM.SIZES:
        g = SM.pod_geometry(n)
        assert g["x_mm"] < -0.5 * g["td_mm"]                    # behind the torso back face
        lo, hi = SM.pod_g(n)
        pl, ph = M.pod_total()
        assert 1500 < lo < hi < 1950 and lo > pl and hi > ph    # budget pod rows + the GV200 (380 g)
        assert 7.0 < SM.pod_com_aft_mm(n) < 10.5                # the pod study bounds 9-11 mm at the low total; the high total gives 7.6-9.7 mm


def test_model_totals_equal_the_sim_total_and_place_the_blocks():
    sys.path.insert(0, os.path.join(ROOT, "sim", "mujoco"))
    import build_model as BM
    for n in SM.SIZES:
        for case, k in (("low", 0), ("high", 1)):
            BM.ESTIMATES.clear()
            bodies, meta = BM.build(n, case)
            tot = sum(b.struct_g + sum(i[1] for i in b.items) for b in bodies) / 1000
            assert abs(tot - SM.total_kg(n)[k]) < 1e-6, (n, case)
            pel = bodies[0]
            pod = [i for i in pel.items if i[0].startswith("rear electronics pod")]
            assert len(pod) == 1 and pod[0][2][0] < -0.5 * 70.0 * V.VARIANTS[n]["s"]
            th = next(b for b in bodies if b.name == "L_thigh")
            assert not any(i[0].startswith("servo XH540") for i in th.items)
            assert any("AK45-10 motor" in i[0] for i in th.items)
            assert any("yoke" in i[0] for i in next(b for b in bodies if b.name == "L_shank").items)
            # drawn ankle: parts present, the undrawn feet share gone, both servos at their drawn heights, axes where they were
            ft = next(b for b in bodies if b.name == "R_foot")
            assert any("heel base" in i[0] for i in ft.items) and not any(i[0].startswith("heel / ankle undrawn") for i in ft.items)
            ank = next(b for b in bodies if b.name == "L_ankle")
            assert any("cradle" in i[0] for i in ank.items)
            roll = [i for i in ank.items if i[0].endswith("(L_ankle_roll)")][0]
            assert abs(roll[2][2] - SM.ankle_items(n)[1]["roll"]) < 1e-9
            assert ank.pos == (0, 0, -110.0 * V.VARIANTS[n]["s"])


def test_shank_com_matches_the_knee_job():
    # the shank carries the 0.319 kg assembly at L/2 plus yoke and drum 1: CoM 51.5 ... 64.2 mm below the knee
    # (S 51.6 before the S knee block was widened 73.20 -> 78.50 mm, Craig 2026-12-11 5:42 PM PT)
    import ak45_knee as K
    want = {"S": 51.5, "HD-S": 53.5, "M": 58.0, "HD-M": 59.2, "L": 64.2, "HD": 61.7}
    for n, w in want.items():
        assert abs(K.shank_com(n)["new"] - w) < 0.06, n


def test_s_widened_yoke_centroid_reaches_the_shank_model():
    import ak45_knee as K
    _, shank = SM.knee_items("S")
    yoke = next(item for item in shank if "yoke" in item[0])
    assert K.CAD["S"]["yoke"] == (36.985, 28.83)
    assert yoke[2] == 28.83
    mass, centroid = K.shank_add("S")
    assert abs(mass * centroid - yoke[1] * 28.83) < 1e-9


def test_com_record_is_consistent():
    rec = json.load(open(os.path.join(ROOT, "sim", "mujoco", "results", "mass_com.json")))
    assert rec["case"] == "high"
    assert abs(rec["sizes"]["S"]["after"]["com_x_from_ankle_mm"] - 7.883421) < 1e-6
    assert abs(rec["sizes"]["S"]["after"]["com_z_from_ankle_mm"] - 217.499057) < 1e-6
    for n, v in rec["sizes"].items():
        assert abs(v["after"]["mass_kg"] - SM.total_kg(n)[1]) < 5e-3, n
        assert -10.0 < v["d_com_x_mm"] < -6.0 and v["d_com_z_mm"] < -10.0, n


def test_previous_model_still_available():
    with tempfile.TemporaryDirectory() as td:
        r = subprocess.run([sys.executable, os.path.join(ROOT, "sim", "mujoco", "build_model.py"), "--size", "M", "--mass-case", "high",
                            "--no-ak45-mass", "--out", td], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        meta = json.load(open(os.path.join(td, "unit1_M_high.meta.json")))
        assert abs(meta["total_mass_kg_input"] - M.budget_final("M")[1]) < 1e-6


def test_s_pod_contents_are_forward_by_layout_not_by_moving_the_envelope():
    """Craig 3:27 AM PT: S pod contents centroid 7.5 mm forward (bom/power_dist_study.py POD_FWD_MM); the envelope, so the dock POD_X, does not move."""
    for n in SM.SIZES:
        g = SM.pod_geometry(n)
        assert g["fwd_mm"] == (7.5 if n == "S" else 0.0), n
        assert abs(g["x_mm"] - g["fwd_mm"] + 0.5 * g["td_mm"] + 0.5 * g["depth_mm"]) < 1e-9, n
