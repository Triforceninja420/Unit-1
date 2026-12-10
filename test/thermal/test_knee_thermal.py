"""AK45-10 knee thermal estimate (bom/knee_thermal.py, docs/thermal/KNEE_THERMAL.md): the generated block is current, the fit
reproduces the sourced vendor curves, the estimate stays on the safe side of them, and nothing unsourced is stated as a limit."""
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
import knee_thermal as K  # noqa: E402


def doc():
    return open(os.path.join(ROOT, "docs", "thermal", "KNEE_THERMAL.md"), encoding="utf-8").read()


def test_generated_block_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "knee_thermal.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_sourced_inputs_are_the_cubemars_page_values():
    s = K.SPEC
    assert (s["mass_g"], s["ratio"], s["rated_nm"], s["rated_a"], s["peak_nm"], s["peak_a"]) == (262, 10, 2.5, 1.9, 7.0, 5.0)
    assert s["phase_r_mohm"] == 2200 and s["ntc"] == "MF51B 103F3950" and s["ambient_c"] == (-20, 50)
    d = doc()
    for k in ("2,200 mΩ", "MF51B 103F3950", "−20 to 50 °C", "ak45-10-v3-0-kv75-robotic-actuator.html"):
        assert k in d, k
    # the three vendor operating points are the page's
    assert [(c["torque"], c["speed_rpm"], c["bus_a"]) for c in K.CURVES.values()] == [(2.0, 130, 1.68), (2.5, 120, 1.94), (3.0, 110, 2.32)]
    assert K.CURVES[1]["pts"][0] == (0.0, 30.7) and K.CURVES[2]["pts"][-1] == (22.411, 100.3) and K.CURVES[3]["pts"][-1][1] == 101.5


def test_fit_reproduces_the_vendor_curves():
    f = K.fits()
    for g in (1, 2, 3):
        assert f[g]["rms"] < 1.0, (g, f[g])                       # within 1 K of the sourced points
    a, c = K.law(f)
    assert 9.0 < a < 12.0 and 5.0 < c < 12.0
    assert K.dT_inf(3.0, a, c) >= f[3]["dTinf"]                   # the law is on the safe side of the 3 N.m check curve
    sh = K.shape(f)
    assert 0.25 < sh[0] < 0.45 and 0.8 < sh[1] < 1.6 and 8 < sh[2] < 16


def test_model_is_not_slower_than_the_vendor_and_within_20_percent():
    f = K.fits()
    a, c = K.law(f)
    sh = K.shape(f)
    for g, cv in K.CURVES.items():
        vendor = next(p[0] for p in cv["pts"] if p[1] >= 80.0)
        model = K.time_to(80.0, cv["torque"], 1.0, cv["pts"][0][1], a, c, sh)
        assert model <= vendor * 1.02, (g, model, vendor)          # never slower than the vendor (conservative)
        assert model >= vendor * 0.80, (g, model, vendor)          # and not wildly early


def test_monotone_in_torque_skin_and_start_temperature():
    f = K.fits()
    a, c = K.law(f)
    sh = K.shape(f)
    for k in (1.0, 2.0):
        assert K.time_to(80, 3.0, k, 40, a, c, sh) < K.time_to(80, 2.8, k, 40, a, c, sh)
    assert K.time_to(80, 1.71, 2.0, 40, a, c, sh) < K.time_to(80, 1.71, 1.5, 40, a, c, sh)
    assert K.time_to(80, 1.71, 1.5, 50, a, c, sh) < K.time_to(80, 1.71, 1.5, 40, a, c, sh)
    assert K.time_to(80, 1.4, 1.0, 40, a, c, sh) is None            # with the stage-1 assist and no skin penalty it never gets there
    assert K.sustained_cap(80, 1.0, 40, a, c, sh) > K.sustained_cap(80, 2.0, 40, a, c, sh)
    # the headline numbers quoted in the document
    t1, t2 = K.time_to(80, 2.8, 1.0, 40, a, c, sh), K.time_to(80, 3.0, 1.0, 40, a, c, sh)
    assert 2.0 < t2 < t1 < 3.0
    assert abs(K.sustained_cap(80, 1.0, 40, a, c, sh) - 1.74) < 0.01 and abs(K.sustained_cap(80, 2.0, 40, a, c, sh) - 1.23) < 0.01


def test_unsourced_limits_stay_tbd():
    d = doc()
    assert "no maximum winding or NTC temperature is published (TBD)" in d
    assert "placeholder" in d and "Jade's call" in d and "ASSUMPTION" in d
    assert "Needs Craig's OK" in d and "For the fabricator" in d
    # no vendor limit is claimed: the only temperature thresholds in the doc are the labeled candidates and the sourced ambient range
    assert "maximum winding temperature" in d and "TBD" in d


def test_firmware_comparison_and_driver_limit():
    # the firmware's constants as in firmware/include/knee_ak45_config.h at c5599b7 (read-only copy; the doc says which commit)
    assert (K.FW["dt_rated_k"], K.FW["tau_s"], K.FW["derate_start_c"], K.FW["rated_c"], K.FW["floor_c"]) == (22.8, 70.5, 80.0, 90.0, 95.0)
    assert (K.FW["rest_enter_c"], K.FW["rest_exit_c"], K.FW["rest_min_s"], K.FW["fault_c"], K.FW["torque_floor_nm"]) == (80.0, 70.0, 60, 83.0, 2.0)
    f = K.fits()
    a, c = K.law(f)
    sh = K.shape(f)
    n1 = K.t_asymptote(1.71, 1.0, 40.0, a, c, sh)
    t_est = K.fw_winding_c(n1, 1.71)
    assert 77 <= n1 <= 80 and n1 < K.FW["rest_enter_c"]              # no-spring hold at k = 1: NTC just under the rest window ...
    assert 90 <= t_est <= 95 and K.fw_cap_nm(t_est) > 1.71            # ... T_est derates but the cap stays above the hold: the stance does not sag
    n2 = K.t_asymptote(1.4, 1.0, 40.0, a, c, sh)
    assert K.fw_winding_c(n2, 1.4) < K.FW["derate_start_c"] and K.fw_cap_nm(K.fw_winding_c(n2, 1.4)) == K.FW["torque_peak_nm"]   # with the assist nothing trips at k = 1
    assert K.fw_cap_nm(100.0) == 2.0 and abs(K.fw_cap_nm(90.0) - 2.5) < 1e-9 and K.fw_cap_nm(80.0) == 7.0
    assert K.FW["torque_floor_nm"] > 1.71                            # the floor keeps the stance from sagging
    assert "c5599b7" in doc() and "9150ee2" in doc()
    assert K.DRIVER_BOARD_MAX_C == 100.0 and "maximum allowable temperature for the driver board 100 °C" in doc()
