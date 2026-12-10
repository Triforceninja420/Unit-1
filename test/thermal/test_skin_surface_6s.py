"""Skin surface temperature model at 6S (knees, rear pod, torso electronics): the page is the generated one and its headline numbers hold."""
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
import skin_surface_6s as M  # noqa: E402


def test_page_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "skin_surface_6s.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_torso_pcm_then_no_path():
    for n in M.SIZES:
        lo = M.torso_rows(n, M.TORSO_W[0], 9.0)
        hi = M.torso_rows(n, M.TORSO_W[1], 9.0)
        assert 38.0 < hi["t_sat"] < lo["t_sat"] < 48.5                 # the brick lasts 38-48 min, the repo's own 44-47 inside it
        assert abs(lo["t_out_melt"] - 33.5) < 0.1                       # skin outside while the PCM melts
        assert hi["t_out_after"] > 41.0 + 20 and hi["extra"] > 25.0     # no path after saturation: far over the cap
    assert M.torso_rows("S", 43.9, 9.0)["t_out_after"] > M.torso_rows("HD", 43.9, 9.0)["t_out_after"]


def test_pod_is_set_by_the_coils():
    for n in M.SIZES:
        back = M.pod_areas(n)[0]
        assert M.T_AMB + M.POD_STAND_W[0] / (9.0 * back) < 41.0        # 2.7 W holds the cap
        assert M.T_AMB + M.POD_STAND_W[1] / (9.0 * back) > 41.0        # 7.7 W does not, back face only


def test_knees_standing_meet_and_walking_is_a_time_limit():
    for n in M.SIZES:
        d = M.A.duty_rows(n, M.K.DECIDED_TA[n])
        assert M.K.surface_c(M.K.heat(d["stand"])) < 41.0
        t = M.K.minutes_to_cap(M.K.heat(d["walk"]), M.K.network(n, M.K.CENTRAL), 0.6)
        assert 3.0 < t < 10.0


def test_doc_states_the_open_items():
    s = open(os.path.join(ROOT, "docs", "thermal", "SKIN_SURFACE_MODEL.md"), encoding="utf-8").read()
    assert "no thermal conductivity" in s and "TBD" in s
    assert "Needs Craig's OK" in s and "Jade's call for Craig's review" in s and "For the fabricator" in s
    assert "41 °C" in s
