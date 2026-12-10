"""Toe-tendon redesign (docs/TOE_TENDON_REDESIGN.md): the chosen spring line meets Craig's 1.05 N.m bar at every size,
the generated params and doc tables are current, the arithmetic holds, and the CAD renders clean (when openscad exists)."""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "sim"))
import toe_tendon_study as T  # noqa: E402


def test_params_file_current():
    assert json.load(open(T.PARAMS)) == json.loads(json.dumps(T.params()))


def test_doc_tables_current():
    txt = open(T.DOC).read()
    a, b = "<!-- generated: toe_tendon_study.py -->", "<!-- end generated -->"
    assert txt[txt.index(a) + len(a):txt.index(b)].strip() == T.doc_tables().strip()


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
    # sim/mujoco/ankle_study.md section 4, stock "stand" pitch RMS (high mass) at commit 4920ccc
    step3 = {"S": 0.77, "HD-S": 0.91, "M": 0.95, "HD-M": 1.14, "L": 1.17, "HD": 1.24}
    sp = T.spec()
    for s, v in step3.items():
        assert abs(sp[s]["base"]["stand"] - v) <= 0.006, s


def test_spring_arithmetic():
    for s in T.SIZES:
        p = T.spring(s)
        assert abs(p["T0_n"] * T.RA_MM / 1000 - T.MKG * T.MODEL[s]["mass"]) < 1e-9
        assert abs(p["stiffness_nm_rad"] - T.KS * 1000 * (T.RA_MM / 1000) ** 2) < 1e-12
        assert p["line_sf"] >= 5.0, s
        assert p["slack_above_deg"] >= 48.0, s          # never slack inside the 48 deg firmware soft limit
        assert p["T_dorsi_stop_n"] * 1.2 <= 72.0, s          # 72 N spring requirement keeps 20 % margin
        assert abs(p["stroke_mm"] - T.RA_MM * math.radians(70)) < 1e-9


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
    txt = open(T.DOC).read()
    for k in ("Jade's calls for Craig's review", "Needs Craig's OK", "For the fabricator", "sim/toe_tendon_params.json",
              "ESTIMATE", "20° up / 50° down"):
        assert k in txt, k


@pytest.mark.skipif(shutil.which("openscad") is None, reason="openscad not installed")
def test_cad_renders_clean_and_volumes():
    scad = os.path.join(ROOT, "cad", "toe_tendon_spring.scad")
    for part, cm3 in list(T.PRINTED_CM3.items()) + [("spring_env", None)]:
        name = "fairlead" if part == "fairlead" else part
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "p.stl")
            r = subprocess.run(["openscad", "--hardwarnings", "-D", f'part="{name}"', "-o", out, scad], capture_output=True, text=True)
            assert r.returncode == 0, r.stderr
            assert "WARNING" not in r.stderr, r.stderr
            if cm3 is None:
                continue
            import numpy as np
            v = np.array([[float(x) for x in ln.split()[1:]] for ln in open(out) if ln.strip().startswith("vertex")]).reshape(-1, 3, 3)
            vol = abs(np.einsum("ij,ij->i", v[:, 0], np.cross(v[:, 1], v[:, 2])).sum() / 6) / 1000
            want = cm3 / 2 if part == "fairlead" else cm3
            assert abs(vol - want) / want < 0.02, (part, vol, want)
