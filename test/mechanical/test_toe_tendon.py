"""Toe-tendon redesign (docs/mechanical/TOE_TENDON_REDESIGN.md): the chosen spring line meets Craig's 1.05 N.m bar at every size,
the generated params and doc tables are current, the arithmetic holds, and the CAD renders clean (when openscad exists)."""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "sim"))
import toe_tendon_study as T  # noqa: E402
import toe_thigh_mount as TM  # noqa: E402


def test_params_file_current():
    assert json.load(open(T.PARAMS, encoding="utf-8")) == json.loads(json.dumps(T.params()))


def test_doc_tables_current():
    txt = open(T.DOC, encoding="utf-8").read()
    for a, b, body in (("<!-- generated: toe_tendon_study.py -->", "<!-- end generated -->", T.doc_tables()),
                       ("<!-- generated: toe_thigh_mount.py -->", "<!-- end generated thigh -->", TM.tables())):
        assert txt[txt.index(a) + len(a):txt.index(b)].strip() == body.strip(), a


def test_chosen_meets_bar_every_size():
    sp = T.spec()
    for s in T.SIZES:
        c = sp[s]["chosen"]
        assert not c["fell"], s
        assert c["cont"] <= T.BAR, (s, c["cont"])
        assert c["sway"] < 4.54 and c["sway_mid"] < 4.54, s
        assert c["toe_rms"] <= 0.667 * T.STS3032["rated_nm"], s
        # push tolerance not worse than one bisection step (400 N / 2^7 x 0.1 s = 0.3125 N.s)
        for x, y in zip(sp[s]["base"]["push"], c["push"]):
            assert y >= x - 0.3125 - 1e-9, s


def test_base_reproduces_step3_stock():
    # sim/mujoco/results/ankle_study.md section 4, stock "stand" pitch RMS (high mass) at commit 4920ccc
    step3 = {"S": 0.77, "HD-S": 0.91, "M": 0.95, "HD-M": 1.14, "L": 1.17, "HD": 1.24}
    sp = T.spec()
    for s, v in step3.items():
        assert abs(sp[s]["base"]["stand"] - v) <= 0.006, s


def test_spring_arithmetic():
    for s in T.SIZES:
        k = T.rate_for(s)
        p = T.spring(s)
        assert abs(p["T0_n"] * T.RA_MM / 1000 - T.MKG * T.MODEL[s]["mass"]) < 1e-9
        assert abs(p["stiffness_nm_rad"] - k * 1000 * (T.RA_MM / 1000) ** 2) < 1e-12
        assert p["line_sf"] >= 5.0, s
        assert p["slack_above_deg"] >= 50.0, s              # never slack inside the 50 deg plantar stop (S at 3 N/mm was 48.4)
        assert p["T_plantar_stop_n"] >= T.T_PLANT_MIN - 0.05, s
        assert p["T_dorsi_stop_n"] * 1.2 <= 72.0, s          # 72 N spring requirement keeps 20 % margin
        assert abs(p["stroke_mm"] - T.RA_MM * math.radians(70)) < 1e-9
    assert [T.rate_for(s) for s in T.SIZES] == [2.5, 3.0, 3.0, 3.0, 3.0, 3.0]
    assert T.spring("S", ks=3.0)["slack_above_deg"] < 50.0          # the reason S takes the lower rate


def test_option_b_fails_heavy_sizes():
    sp = T.spec()
    for s in ("HD-M", "L", "HD"):
        assert sp[s]["option_b"]["ankle_nm"] < sp[s]["need_nm"], s


def test_option_a_fails_with_todays_controller():
    R, _ = T.load_results()
    for s in ("S", "M"):
        assert R[(s, "A_k3", "oneleg")]["hold_pitch_rms"] > R[(s, "base", "oneleg")]["hold_pitch_rms"]
        assert R[(s, "A_k3", "oneleg")]["toe_servo_rms_nm"] > T.STS3032["rated_nm"]


def test_doc_sections():
    txt = open(T.DOC, encoding="utf-8").read()
    for k in ("Jade's calls for Craig's review", "Needs Craig's OK", "For the fabricator", "sim/toe_tendon_params.json",
              "ESTIMATE", "20° up / 50° down"):
        assert k in txt, k


def _stl_volume_cm3(out):
    import numpy as np
    v = np.array([[float(x) for x in ln.split()[1:]] for ln in open(out) if ln.strip().startswith("vertex")]).reshape(-1, 3, 3)
    return abs(np.einsum("ij,ij->i", v[:, 0], np.cross(v[:, 1], v[:, 2])).sum() / 6) / 1000


@pytest.mark.skipif(shutil.which("openscad") is None, reason="openscad not installed")
def test_cad_renders_clean_and_volumes():
    # volumes are the 4.0 mm post (every size but S) and the generic 12 mm anchor arm (ARM is per size in the CAD: -D ARM overrides it)
    scad = os.path.join(ROOT, "cad", "toe_tendon_spring.scad")
    want = dict(TM.PRINTED_CM3, thigh_anchor=TM.THIGH_ANCHOR_CM3)
    want["fairlead"] = want["fairlead"] / 2
    parts = list(want.items()) + [("tensioner", T.PRINTED_CM3["tensioner"]), ("slider", T.PRINTED_CM3["slider"]),
                                  ("spring_env", None), ("adjuster_env", None), ("all", None)]
    for part, cm3 in parts:
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "p.stl")
            r = subprocess.run(["openscad", "--hardwarnings", "-D", f'part="{part}"', "-D", 'variant="M"', "-D", "ARM=12.0", "-o", out, scad], capture_output=True, text=True)
            assert r.returncode == 0, r.stderr
            assert "WARNING" not in r.stderr, r.stderr
            if cm3 is None:
                continue
            vol = _stl_volume_cm3(out)
            assert abs(vol - cm3) / cm3 < 0.02, (part, vol, cm3)


@pytest.mark.skipif(shutil.which("openscad") is None, reason="openscad not installed")
def test_spring_and_adjuster_envelopes_match_the_design():
    scad = os.path.join(ROOT, "cad", "toe_tendon_spring.scad")
    sp = TM.design_spring("S")
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "p.stl")
        r = subprocess.run(["openscad", "--hardwarnings", "-D", 'part="spring_env"', "-D", f"SP_OD={sp['od']:.2f}", "-D", f"SP_L={sp['l_max']:.1f}",
                            "-o", out, scad], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        want = math.pi / 4 * sp["od"] ** 2 * sp["l_max"] / 1000
        assert abs(_stl_volume_cm3(out) - want) / want < 0.02          # the polygon approximation of the cylinder is within 2 %


def test_thigh_rate_rule_and_spring_fit():
    for s in T.SIZES:
        sp = TM.design_spring(s)
        lay = TM.layout(s)
        assert sp["fits"] and sp["ok_len"] and sp["ok_str"], s
        assert sp["k"] == T.rate_for(s)
        assert sp["spare"] >= TM.MARGIN - 1e-9, s                              # real end clearance on the stack
        assert sp["tau_frac"] <= TM.ALLOW_FRAC, s
        # rate = G d^4 / (8 D^3 N), body = (N + 1) d, hooks D each end
        assert abs(TM.G_MPA * sp["d"] ** 4 / (8 * sp["D"] ** 3 * sp["N"]) - sp["k"]) < 1e-9
        assert abs(sp["l0"] - ((sp["N"] + 1) * sp["d"] + 2 * sp["D"])) < 1e-9
        assert abs(lay["l_avail"] - (lay["hip"] - TM.C_HIP - TM.ANCHOR_LEN - TM.MEASURED[s]["cheek_r"] - TM.C_KNEE)) < 1e-9
        ex = TM.extension(s, sp["k"])
        assert abs(sp["l_max"] - (sp["l0"] + ex["x_max"])) < 1e-9 and abs(sp["f_max"] - sp["k"] * ex["x_max"]) < 1e-9
    # S fits a run the old 3 N/mm shank spring (about 81 mm) could not use, and the shank example fits at L only
    assert TM.design_spring("S")["l_max"] < TM.layout("S")["l_avail"] - 2
    assert abs(TM.design_spring("L")["D"] - 7.0) < 1e-9 and abs(TM.design_spring("L")["N"] - 37.0) < 0.1


def test_thigh_clearances_and_knee_sweep():
    for s in T.SIZES:
        q = TM.clearances(s)
        # S eyelet post is 2.75 mm (skin fix, doc 12.8): pocket-to-bar 2.25 and adjuster-to-yoke 0.82 mm, above the 0.5 mm bare rule
        assert q["pocket_to_bar_mm"] >= (2.0 if s == "S" else 2.5), s
        assert q["adj_to_yoke_mm"] >= (0.5 if s == "S" else 1.0) and q["adj_to_fork_mm"] >= 2.0 - 1e-9, s
        assert abs(q["line_to_yoke_mm"] - (TM.post(s) - 0.4)) < 1e-9
        assert q["skin_on_gap_spring"] >= TM.SKIN_CLEAR - 1e-9, s                 # the skins on the two facing thighs clear by the 0.5 mm rule
        sw, touch = TM.sweep(s)
        assert min(v for t, v in sw.items() if t <= 140) >= 4.5, s              # the shank line clears the thigh pocket over 0..140 deg
        assert touch is None or touch >= 150, s                                  # first contact well past the knee hard stop
        assert 6.9 <= TM.layout(s)["alpha_deg"] <= 11.0 and abs(TM.layout(s)["drift"]) <= 4.1, s
    assert abs(TM.clearances("S")["inner_gap_spring"] - 6.5) < 0.1            # S legs were 4.0 mm apart (post 4.0), 6.5 mm with the 2.75 mm post
    assert TM.POST_SIZE == {"S": 2.75} and TM.post("M") == 4.0
    assert min(TM.clearances(s)["inner_gap_spring"] for s in T.SIZES if s != "S") > 12.0


def test_knee_effect_arithmetic_and_thermal_sign():
    for s in T.SIZES:
        k = T.rate_for(s)
        t0 = T.spring(s)["T0_n"]
        a, b = TM.knee_effect(s, 2.0), TM.knee_effect(s, -2.0)
        assert abs(a["M_nm"] - t0 * 0.002) < 1e-9 and abs(b["M_nm"] + t0 * 0.002) < 1e-9
        assert abs(a["dT140"] - k * 2.0 * math.radians(140)) < 1e-9
        assert t0 - a["dT140"] > 20.0, s                                          # a line behind the axis shortens on flexion but never goes slack
        assert a["holds"]["one-leg hold"] < 0 < b["holds"]["one-leg hold"]       # in front extends the knee: less heat; behind: more
        assert abs(a["holds"]["one-leg hold"]) < 4.0, s                           # K of winding rise at +-2 mm
        assert TM.knee_effect(s, 0.0)["M_nm"] == 0 and TM.knee_effect(s, 0.0)["dT135"] == 0


def test_thigh_sim_rows():
    R, _ = T.load_results()
    for s in T.SIZES:
        cont, kn, sway = {}, {}, {}
        for rk in (0.0, 2.0, -2.0):
            v = T.thigh_variant(s, rk)
            rows = [R[(s, v, c)] for c in ("stand", "oneleg", "wshift")]
            assert not any(r["fell"] for r in rows + [R[(s, v, "stand_mid")]]), (s, rk)
            cont[rk] = max(rows[0]["pitch_rms"], rows[1]["hold_pitch_rms"], rows[2]["pitch_rms"])
            kn[rk] = max(r["knee_rms_nm"] for r in rows)
            sway[rk] = rows[0]["sway_mm_s"]
            assert cont[rk] <= T.BAR, (s, rk, cont[rk])                         # under 1.05 N.m even at +-2 mm of eyelet offset
            assert sway[rk] < 4.54, (s, rk)
        assert kn[2.0] < kn[0.0] < kn[-2.0], s                                    # a line in front of the axis helps the knee
        # the zero-offset thigh rows reproduce the shank-layout rows at the same rate within noise of the model
        ref = R[(s, T.CHOSEN, "wshift")]["pitch_rms"]          # S: the 3 N/mm row, 2.5 N/mm moves the weight-shift RMS by under 0.002
        assert abs(R[(s, T.thigh_variant(s, 0.0), "wshift")]["pitch_rms"] - ref) <= 0.002, s


def test_thigh_rows_reproduce_chosen():
    R, _ = T.load_results()
    for s in T.SIZES:
        if T.rate_for(s) != T.KS:
            continue
        for c in ("stand", "stand_mid", "oneleg", "wshift"):
            a, b = R[(s, T.thigh_variant(s, 0.0), c)], R[(s, T.CHOSEN, c)]
            for key in ("pitch_rms", "hold_pitch_rms"):
                if key in a and key in b:
                    assert abs(a[key] - b[key]) <= 0.002, (s, c, key)


def test_params_has_thigh_block():
    pr = json.load(open(T.PARAMS, encoding="utf-8"))
    assert pr["thigh_mount"]["sizes"]["S"]["ks_N_per_mm"] == 2.5 and pr["sizes"]["S"]["ks_N_per_mm"] == 2.5
    for s in T.SIZES:
        assert pr["thigh_mount"]["sizes"][s]["spring"]["fits"] is True


def test_heel_base_ruling_is_recorded():
    txt = open(T.DOC, encoding="utf-8").read()
    for k in ("111.0 mm × Ø10.8", "0.0 mm", "ruled out (Jade's call, needs Craig's OK)", "S gets a toe spring on the thigh too"):
        assert k in txt, k


@pytest.mark.skipif(not (os.environ.get("UNIT1_CAD_MEASURE") and shutil.which("openscad")), reason="opt-in: UNIT1_CAD_MEASURE=1 (slow, needs openscad and trimesh)")
def test_measured_cad_numbers_current():
    trimesh = pytest.importorskip("trimesh")  # noqa: F841
    got = TM.measure()
    for s, c in TM.MEASURED.items():
        for k in ("fx0", "yoke_xmin", "cheek_r", "yoke_dist"):
            assert abs(got[s][k] - c[k]) <= 0.05, (s, k, got[s][k], c[k])
