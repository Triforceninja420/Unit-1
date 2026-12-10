"""AK45-10 V3.0 knees over CAN (Craig-approved 2026-12-09 11:37 PM PT): frame packing and parsing against the
CubeMars AK Series Product Manual V3.2.0 (section 4.4.1 examples), the thermal model, the derate curve, rest
windows, shedding and the knee controller (CAN loss, faults, controlled lowering) on a simulated bus.

firmware/src/ak_can.cpp, knee_thermal.cpp and knee_ak45.cpp are compiled with test/firmware/knee_harness.cpp into a
shared library (C++11, -Wall -Wextra -Werror) and driven through ctypes, so the real firmware code runs.
Set HAND_CXX to a C++ compiler command if g++, clang++ and c++ are all missing (same switch as test_hand.py).
"""
import ctypes as C
import math
import os
import re
import shlex
import shutil
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FW = os.path.join(ROOT, "firmware")
F, I, U8P, U32 = C.c_float, C.c_int, C.POINTER(C.c_uint8), C.c_uint32
FP = C.POINTER(C.c_float)


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def _compiler():
    env = os.environ.get("HAND_CXX")
    if env:
        return shlex.split(env)
    for name in ("g++", "clang++", "c++"):
        p = shutil.which(name)
        if p:
            return [p]
    if os.environ.get("CI"):
        pytest.fail("no C++ compiler found in CI")
    pytest.skip("no C++ compiler (set HAND_CXX)")


@pytest.fixture(scope="session")
def lib(tmp_path_factory):
    out = str(tmp_path_factory.mktemp("knee") / "libknee.so")
    cmd = _compiler() + ["-std=c++11", "-O1", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC",
                         "-I", os.path.join(FW, "include"),
                         os.path.join(ROOT, "test", "firmware", "knee_harness.cpp"),
                         os.path.join(FW, "src", "ak_can.cpp"), os.path.join(FW, "src", "knee_thermal.cpp"),
                         os.path.join(FW, "src", "knee_ak45.cpp"), "-o", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    L = C.CDLL(out)
    sig = {
        "ak_f2u": (I, [F, F, F, I]),
        "ak_pack_mit": (I, [I, FP, F, F, F, F, F, U8P, C.POINTER(U32)]),
        "ak_unpack_mit": (I, [U32, U8P, FP, FP]),
        "ak_pack": (I, [I, I, F, I, I, U8P, C.POINTER(U32)]),
        "ak_parse": (I, [U32, U8P, I, FP]),
        "ak_out_rpm": (F, [F]), "ak_mit_ranges": (None, [FP]), "k_const": (F, [I]),
        "th_model_run": (F, [F, F, I, F]), "th_cap": (F, [F]), "th_shed": (F, [I]), "th_knee_cap": (F, [F, I]),
        "th_rest_run": (None, [FP, C.POINTER(U32), I, C.POINTER(I)]), "th_bus_current": (F, [F, F, F]),
        "k_profile": (F, [F, F, FP]), "k_profile_end": (F, [F]),
        "sim_reset": (None, [I, F, F, I, I]), "sim_set_pos": (None, [I, F]), "sim_set_fb": (None, [I, I]),
        "sim_set_follow": (None, [I, I]), "sim_set_temp": (None, [I, I]), "sim_set_iq": (None, [I, F]),
        "sim_set_err": (None, [I, I]), "sim_set_busoff": (None, [I, I]), "sim_set_txfail": (None, [I]),
        "sim_recoveries": (I, []), "sim_run": (None, [I, F, F, F, F, I, I, I, I, F]), "sim_enable": (I, []),
        "sim_operator_lower": (None, []), "sim_operator_disable": (None, []), "sim_clear": (I, []),
        "sim_state": (I, []), "sim_single": (I, [I]), "sim_lift": (I, [I]), "sim_arm_blocked": (I, []), "sim_gate_arm": (F, [I, F]), "sim_faults": (I, []),
        "sim_set_stage2": (None, [I, I, I, I]), "sim_stage2": (I, []), "sim_stage2_refused": (I, []), "sim_cause": (I, []), "sim_now": (U32, []),
        "sim_flex": (F, [I]), "sim_sp": (F, [I]), "sim_cap": (F, [I]), "sim_winding": (F, [I]),
        "sim_last_error": (I, [I]), "sim_mit": (F, [I, I]), "sim_mit_count": (I, [I]),
        "sim_disable_count": (I, [I]), "sim_disable_ack": (I, [I]), "sim_rest_count": (I, []),
        "sim_cut": (I, []), "sim_bus_current": (F, [F]), "sim_lower_elapsed": (F, []),
    }
    for name, (res, args) in sig.items():
        fn = getattr(L, name)
        fn.restype, fn.argtypes = res, args
    return L


def farr(vals):
    return (F * len(vals))(*vals)


def pack(lib, kind, drv, a=0.0, b=0, c=0):
    d, fid = (C.c_uint8 * 8)(), U32()
    n = lib.ak_pack(kind, drv, a, b, c, d, C.byref(fid))
    return fid.value, bytes(d[:n])


def pack_mit(lib, ranges, drv, p, v, kp, kd, t):
    d, fid = (C.c_uint8 * 8)(), U32()
    n = lib.ak_pack_mit(drv, farr(ranges), p, v, kp, kd, t, d, C.byref(fid))
    assert n == 8
    return fid.value, bytes(d)


def parse(lib, fid, data):
    o = (F * 8)()
    k = lib.ak_parse(fid, (C.c_uint8 * 8)(*data), len(data), o)
    return k, list(o)


def H(s):
    return bytes.fromhex(s.replace(" ", ""))


# Constants (index into k_const)
RATED_A, PEAK_A, DT_RATED, TAU, T_START, T_RATED, T_FLOOR, CAP_FLOOR = range(8)
REST_IN, REST_OUT, REST_MIN, T_FAULT, PEAK_NM, RATED_NM, FB_TO, WDOG = range(8, 16)
R1, MID, HOLD, R2, END, HANDOFF, KP, KD = range(16, 24)
# KneeState / faults / causes
OFF, RUN, REST, LOWERING, CUT = range(5)
KF_CAN_L, KF_CAN_R, KF_BUS_OFF, KF_TX, KF_MOT_L, KF_MOT_R, KF_OT, KF_ROM = (1 << i for i in range(8))
CAUSE_KILL, CAUSE_BMS, CAUSE_POWER, CAUSE_FAULT, CAUSE_OP = 1, 2, 3, 4, 5

# PM 4.4.1 MIT examples are encoded with these ranges (the AK10-9 V/T row of PM 4.2, position +-12.5 rad,
# Kp 0-500, Kd 0-5); the bytes below reproduce only with them.
EX_RANGES = [-12.5, 12.5, -28.0, 28.0, -54.0, 54.0, 0.0, 500.0, 0.0, 5.0]


# ---------------------------------------------------------------- protocol: manual section 4.4.1 vectors
def test_servo_mode_frames_match_manual_examples(lib):
    assert pack(lib, 1, 0x68, -4.0) == (0x168, H("FF FF F0 60"))       # current loop -4 A
    assert pack(lib, 1, 0x68, 4.0) == (0x168, H("00 00 0F A0"))        # +4 A
    assert pack(lib, 4, 0x68, 0, 5000) == (0x368, H("00 00 13 88"))    # velocity 5000 ERPM
    assert pack(lib, 4, 0x68, 0, -5000) == (0x368, H("FF FF EC 78"))
    assert pack(lib, 2, 0x68, 600.0) == (0x468, H("00 5B 8D 80"))      # position 600 deg
    assert pack(lib, 2, 0x68, -600.0) == (0x468, H("FF A4 72 80"))
    assert pack(lib, 3, 0x68, 1000.0, 10000, 10000) == (0x668, H("00 98 96 80 03 E8 03 E8"))
    fid, d = pack(lib, 3, 0x68, -1000.0, -10000, -10000)
    # The manual's negative example sends accel FC 18, but 4.1.7 gives the accel range as 0..32767:
    # the firmware follows the range (clamps to 0). Position and speed bytes match the example.
    assert fid == 0x668 and d[:6] == H("FF 67 69 80 FC 18") and d[6:] == H("00 00")
    assert pack(lib, 6, 0x0A) == (0xF0A, b"")                          # disable: mode 15, no data
    assert pack(lib, 5, 0x04, 0, 0) == (0x504, H("00"))                # temporary origin
    assert pack(lib, 7, 0x04, 0, 0x8000) == (0x1004, H("00 00 00 00 00 00 80 00"))  # add the 0x2A frame


def mit_fields(d):
    return {"kp": (d[0] << 4) | (d[1] >> 4), "kd": ((d[1] & 0xF) << 8) | d[2], "p": (d[3] << 8) | d[4],
            "v": (d[5] << 4) | (d[6] >> 4), "t": ((d[6] & 0xF) << 8) | d[7]}


def test_mit_frames_match_manual_examples(lib):
    # PM 4.4.1 MIT examples. Kp, Kd and the 16-bit position reproduce exactly with the PM 4.2 float_to_uint()
    # (scale 1 << bits) for the +-6 rad frames. The zero speed, zero torque and zero position fields of the
    # examples are 1 LSB below that function (0x7FF / 0x7FFF, not 0x800 / 0x8000), so the examples are not all
    # from one formula. The firmware follows the printed function; 1 LSB is 0.0004 rad, 0.010 rad/s and
    # 0.004 N*m at the AK45-10 ranges (B32 step (c) checks the decode on a real driver).
    cases = [((6.0, 0, 2, 2, 0), "01 06 66 BD 70 7F F7 FF"), ((-6.0, 0, 2, 2, 0), "01 06 66 42 8F 7F F7 FF"),
             ((0, 0, 0, 0, 2.0), "00 00 00 7F FF 7F F8 4B"), ((0, 0, 0, 0, 4.0), "00 00 00 7F FF 7F F8 97")]
    for args, hexs in cases:
        fid, d = pack_mit(lib, EX_RANGES, 0x68, *args)
        assert fid == 0x868
        got, want = mit_fields(d), mit_fields(H(hexs))
        assert got["kp"] == want["kp"] and got["kd"] == want["kd"], args
        for k in ("p", "v", "t"):
            assert abs(got[k] - want[k]) <= 1, (args, k)
    assert pack_mit(lib, EX_RANGES, 0x68, 6.0, 0, 2, 2, 0)[1][:5] == H("01 06 66 BD 70")   # exact


def test_float_to_uint_clamps_and_never_overflows(lib):
    assert lib.ak_f2u(12.5, -12.5, 12.5, 16) == 65535       # the manual's version returns 65536 here
    assert lib.ak_f2u(99.0, -12.5, 12.5, 16) == 65535
    assert lib.ak_f2u(-99.0, -12.5, 12.5, 16) == 0
    assert lib.ak_f2u(8.0, -8.0, 8.0, 12) == 4095


def test_mit_round_trip_with_ak45_ranges(lib):
    r = (F * 10)()
    lib.ak_mit_ranges(r)
    rng = list(r)
    assert rng[2:6] == [-20.0, 20.0, -8.0, 8.0]              # SW 2.2 table, AK45-10
    for p, v, kp, kd, t in [(0.5, 1.0, 20, 0.5, 1.5), (-2.0, -5.0, 100, 1.2, -6.5), (2.35, 0, 0, 0, 0)]:
        fid, d = pack_mit(lib, rng, 4, p, v, kp, kd, t)
        assert fid == 0x804
        o = (F * 5)()
        assert lib.ak_unpack_mit(fid, (C.c_uint8 * 8)(*d), r, o) == 1
        q = list(o)
        assert abs(q[0] - p) <= 25.0 / 65536 + 1e-6 and abs(q[1] - v) <= 40.0 / 4096 + 1e-6
        assert abs(q[2] - kp) <= 500.0 / 4096 + 1e-6 and abs(q[3] - kd) <= 5.0 / 4096 + 1e-6
        assert abs(q[4] - t) <= 16.0 / 4096 + 1e-6
    # out-of-range inputs are clamped to the AK45-10 limits
    fid, d = pack_mit(lib, rng, 4, 0, 0, 0, 0, 50.0)
    o = (F * 5)()
    lib.ak_unpack_mit(fid, (C.c_uint8 * 8)(*d), r, o)
    assert abs(o[4] - 8.0) < 0.01


def test_status_frame_parsing(lib):
    data = list(H("04 D2 FE 0C 00 FA FB 02"))              # 1234, -500, 250, -5, error 2
    k, o = parse(lib, 0x2904, data)
    assert k == 1 and o[0] == 4
    assert abs(o[1] - 123.4) < 1e-3 and o[2] == -5000.0 and abs(o[3] - 2.5) < 1e-6
    assert o[4] == -5 and o[5] == 2 and o[6] == 0
    k, o = parse(lib, 0x290A, list(H("00 00 00 00 00 00 1E 77")))   # disable acknowledgement
    assert k == 1 and o[0] == 10 and o[6] == 1 and o[5] == 0 and o[4] == 30
    k, o = parse(lib, 0x2A04, list(H("FF FF FF 9C 00 00 00 00")))   # int32 -100 = -1.00 deg
    assert k == 2 and abs(o[7] + 1.0) < 1e-6
    k, _ = parse(lib, 0x2C04, list(H("FA FB FC FD")))
    assert k == 3
    k, _ = parse(lib, 0x2C04, list(H("FA FB FC FE")))
    assert k == 0
    k, _ = parse(lib, 0x2904, list(H("00 00 00")))                  # short frame ignored
    assert k == 0
    for code in range(1, 8):                                           # PM 4.3.1 error codes 1-7
        k, o = parse(lib, 0x2904, [0, 0, 0, 0, 0, 0, 20, code])
        assert o[5] == code


def test_output_speed_from_erpm(lib):
    # 150 rpm no-load (product page) = 150 x 14 pole pairs x 10:1 = 21,000 ERPM
    assert abs(lib.ak_out_rpm(21000.0) - 150.0) < 1e-3


# ---------------------------------------------------------------- thermal model and derate
def test_thermal_model_first_order(lib):
    k = lib.k_const
    rated, peak, dtr, tau = k(RATED_A), k(PEAK_A), k(DT_RATED), k(TAU)
    assert (rated, peak) == (pytest.approx(1.9), 5.0)
    assert abs(lib.th_model_run(rated, 1.0, int(20 * tau), 0.0) - dtr) < 0.01           # steady state
    assert abs(lib.th_model_run(rated, 0.01, int(tau / 0.01), 0.0) - dtr * (1 - math.exp(-1))) < 0.05
    ss_peak = dtr * (peak / rated) ** 2
    assert abs(lib.th_model_run(peak, 1.0, int(20 * tau), 0.0) - ss_peak) < 0.05
    assert lib.th_model_run(0.0, 1.0, int(10 * tau), 30.0) < 0.01                          # cools down
    assert lib.th_model_run(-rated, 1.0, int(20 * tau), 0.0) == pytest.approx(dtr, abs=0.01)  # sign-free
    # exact discrete step: same result for 1 x 10 s and 1000 x 0.01 s
    assert abs(lib.th_model_run(peak, 10.0, 1, 0.0) - lib.th_model_run(peak, 0.01, 1000, 0.0)) < 0.01


def derived_peak_seconds(lib, ntc, limit):
    """Seconds at the peak current from a cold winding (rise 0) until the estimate reaches limit."""
    k = lib.k_const
    ss = k(DT_RATED) * (k(PEAK_A) / k(RATED_A)) ** 2
    return -k(TAU) * math.log(1 - (limit - ntc) / ss)


def test_documented_thermal_numbers(lib):
    spec = read("docs/overview/SYSTEMS_SPEC.md")
    k = lib.k_const
    ss = k(DT_RATED) * (k(PEAK_A) / k(RATED_A)) ** 2
    assert f"{ss:.1f} K" in spec
    for ntc in (30, 50):
        s = derived_peak_seconds(lib, ntc, k(T_START))
        assert f"{s:.1f} s" in spec, (ntc, s)


def test_thermal_constants_follow_knee_thermal_fit(lib):
    """TH_DT_RATED_K and TH_TAU_S come from the fast part of docs/thermal/KNEE_THERMAL.md's fit (bom/knee_thermal.py)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("knee_thermal_study", os.path.join(ROOT, "bom", "knee_thermal.py"))
    kt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kt)
    f = kt.fits()
    a, _c = kt.law(f)
    w1, t1_min, _t2 = kt.shape(f)
    k = lib.k_const
    assert k(DT_RATED) == pytest.approx(w1 * a * 2.5 ** 2, abs=0.05)   # fast part at rated torque, hold law
    assert k(TAU) == pytest.approx(t1_min * 60.0, abs=0.5)
    assert k(T_START) == kt.PLACEHOLDER_THROTTLE == k(REST_IN)        # the study's 80 C throttle placeholder
    assert k(T_FAULT) < kt.DRIVER_BOARD_MAX_C


def test_fault_trigger_keeps_every_lowering_3c_under_the_driver_limit(lib):
    """Craig 2026-12-10 12:42 AM PT: a lowering that starts at the fault trigger ends under the driver board's 100 C
    with >= 3 C margin at every size and skin factor, in the lifted window (bom/knee_lowering_window.py: the study's
    torque along the profile, the KNEE_THERMAL two-exponential NTC model, stage-1 springs of 12:47 AM PT)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("knee_window_study", os.path.join(ROOT, "bom", "knee_lowering_window.py"))
    w = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(w)
    k = lib.k_const
    trig = k(T_FAULT)
    limit = w.DRIVER_BOARD_MAX_C - w.MARGIN_C
    assert w.trigger_ok(int(trig))                                  # worst end <= 97 C, one sensor step above the trigger
    assert not w.trigger_ok(int(trig) + 1)                          # and the trigger is the highest whole degree that is
    end, _n, _k = w.worst_end(trig, w.SENSOR_STEP_C)
    bound, _n, _k = w.worst_end(trig, w.SENSOR_STEP_C, True)
    assert end <= limit and bound <= limit
    assert k(REST_IN) + 2.0 <= trig < k(T_FLOOR)                    # the rest window still comes first
    assert w.SPRING_NM == {"S": 0.95, "HD-S": 0.95, "M": 1.15, "HD-M": 1.15, "L": 1.15, "HD": 1.15}
    assert w.SPRING_NM == w.KB.TA_CRAIG                              # read from sim/ak45_knee.py, not hardcoded
    k2 = {n: w.size_case(n)[1] for n in w.A.ORDER}                   # the stage-2 rates re-solved for those springs
    assert k2["S"] == 0 and k2["HD-S"] < 0.05                        # none / preload only
    assert k2["M"] == pytest.approx(0.6, abs=0.05) and k2["HD-M"] == pytest.approx(8.4, abs=0.1)
    assert k2["L"] == pytest.approx(13.6, abs=0.1) and k2["HD"] == pytest.approx(10.7, abs=0.1)
    spec_md = read("docs/overview/SYSTEMS_SPEC.md")
    assert f"{end:.1f}" in spec_md and f"{bound:.1f}" in spec_md and "Craig's decision 12:42 AM PT" in spec_md


def test_mit_ranges_follow_sw_parameter_table():
    cfg = read("firmware/include/knee_ak45_config.h")
    assert "{ -12.56f, 12.56f, -20.0f, 20.0f, -8.0f, 8.0f, 0.0f, 500.0f, 0.0f, 5.0f }" in cfg   # SW 2.2, page 31


def test_derate_curve(lib):
    k = lib.k_const
    assert lib.th_cap(25.0) == 7.0 and lib.th_cap(k(T_START)) == 7.0
    assert lib.th_cap(k(T_RATED)) == pytest.approx(2.5)
    assert lib.th_cap((k(T_START) + k(T_RATED)) / 2) == pytest.approx(4.75)
    assert lib.th_cap(k(T_FLOOR)) == pytest.approx(k(CAP_FLOOR))
    assert lib.th_cap(150.0) == pytest.approx(k(CAP_FLOOR))
    caps = [lib.th_cap(40 + 0.25 * i) for i in range(300)]
    assert all(a >= b - 1e-6 for a, b in zip(caps, caps[1:]))
    # the floor stays above the two-leg stance hold without the spring (1.65-1.71 N*m, AK45 study)
    assert k(CAP_FLOOR) > 1.71
    assert k(T_FAULT) <= 97.0                                  # 3 C under the driver's 100 C maximum (DRV 1.1), 12:42 AM PT


def test_shedding_factor_and_cap(lib):
    assert [lib.th_shed(i) for i in range(4)] == [1.0, 1.0, 1.0, pytest.approx(0.85)]
    assert lib.th_shed(9) == pytest.approx(0.85)                # out of range: worst level, never below 85 %
    assert lib.th_knee_cap(7.0, 3) == pytest.approx(5.95)
    assert lib.th_knee_cap(2.5, 3) == pytest.approx(2.5)        # thermal cap lower: it wins
    assert lib.th_knee_cap(7.0, 0) == pytest.approx(7.0)


def test_rest_scheduler_hysteresis_and_minimum_time(lib):
    k = lib.k_const
    temps = [60, 79.9, 80.0, 75, 69, 69, 69, 71, 69]
    times = [0, 1000, 2000, 3000, 4000, 30000, 61999, 62000, 62001]
    out = (I * len(temps))()
    lib.th_rest_run(farr(temps), (U32 * len(times))(*times), len(temps), out)
    assert list(out) == [0, 0, 1, 1, 1, 1, 1, 1, 0]
    assert k(REST_MIN) == 60000 and k(REST_IN) == 80 and k(REST_OUT) == 70


def test_bus_current_estimate_matches_vendor_points(lib):
    # cubemars.com AK45-10 V3.0 product page test points at 24 V: (torque N*m, rpm, bus current A)
    for tq, rpm, amps in [(2.0, 130, 1.68), (2.5, 120, 1.94), (3.0, 110, 2.32)]:
        iq = tq / 1.1286
        est = lib.th_bus_current(iq, rpm * 2 * math.pi / 60, 24.0)
        assert abs(est - amps) / amps < 0.07, (tq, est, amps)


# ---------------------------------------------------------------- lowering profile
def test_lowering_profile_matches_gait_gap_section_14(lib):
    r = F()
    assert lib.k_profile(25.0, 0.0, C.byref(r)) == 25.0 and r.value == 30.0
    assert lib.k_profile(25.0, 1.0, C.byref(r)) == pytest.approx(55.0)
    t1 = 65.0 / 30.0
    assert lib.k_profile(25.0, t1 + 1.0, C.byref(r)) == 90.0 and r.value == 0.0         # 2 s hold
    assert lib.k_profile(25.0, t1 + 2.0 + 1.0, C.byref(r)) == pytest.approx(100.0) and r.value == 10.0
    assert lib.k_profile(25.0, 20.0, C.byref(r)) == 135.0 and r.value == 0.0
    # GAIT_GAP_PROPOSAL 14.3 phase-1 times from the stance starts S 25, M 20, L 15.5, HD 14.5, HD-S 20, HD-M 16
    for start, t in [(25.0, 2.17), (20.0, 2.33), (15.5, 2.48), (14.5, 2.52), (16.0, 2.47)]:
        assert round((90 - start) / 30, 2) == t
        assert lib.k_profile_end(start) == pytest.approx((90 - start) / 30 + 2.0 + 4.5)
    # start already past 90: hold where it is, then 10 deg/s
    assert lib.k_profile(100.0, 1.0, C.byref(r)) == 100.0
    assert lib.k_profile_end(100.0) == pytest.approx(2.0 + 3.5)
    # the longest profile (from 0 deg) ends well inside the 15 s watchdog
    assert lib.k_profile_end(0.0) + 0.5 < lib.k_const(WDOG) / 1000


# ---------------------------------------------------------------- controller on the simulated bus
ZL, ZR, DL, DR = 10.0, -20.0, 1, -1      # calibration used below: output deg = zero + dir x flexion


def out_deg(i, flex):
    return (ZL + DL * flex) if i == 0 else (ZR + DR * flex)


def start(lib, flex=25.0, calibrated=1):
    lib.sim_reset(calibrated, ZL, ZR, DL, DR)
    for i in (0, 1):
        lib.sim_set_pos(i, out_deg(i, flex))
    return lib.sim_enable()


def run(lib, ms, cmd=25.0, cmd_r=None, tff=0.0, kill=0, bms=0, power=0, shed=0, rest=25.0):
    lib.sim_run(ms, cmd, cmd if cmd_r is None else cmd_r, tff, tff, kill, bms, power, shed, rest)


def test_enable_needs_calibration_and_feedback(lib):
    assert start(lib, calibrated=0) == 0 and lib.sim_state() == OFF
    lib.sim_reset(1, ZL, ZR, DL, DR)
    lib.sim_set_fb(1, 0)
    for i in (0, 1):
        lib.sim_set_pos(i, out_deg(i, 25))
    assert lib.sim_enable() == 0                                  # right knee silent
    assert start(lib, flex=25.0) == 1 and lib.sim_state() == RUN
    assert lib.sim_flex(0) == pytest.approx(25.0, abs=0.06) and lib.sim_flex(1) == pytest.approx(25.0, abs=0.06)


def test_commands_follow_calibration_and_rom(lib):
    assert start(lib) == 1
    run(lib, 500, cmd=40.0)
    for i in (0, 1):
        assert lib.sim_sp(i) == pytest.approx(40.0, abs=0.1)
        assert lib.sim_mit(i, 0) == pytest.approx(out_deg(i, 40.0), abs=0.05)
        assert lib.sim_mit(i, 2) == pytest.approx(lib.k_const(KP), abs=0.13)
    run(lib, 1000, cmd=150.0)
    assert max(lib.sim_sp(0), lib.sim_sp(1)) <= 135.0 + 1e-3
    run(lib, 1000, cmd=-10.0)
    assert min(lib.sim_sp(0), lib.sim_sp(1)) >= -1e-3
    assert lib.sim_state() == RUN and lib.sim_faults() == 0


def test_command_slew_limit(lib):
    assert start(lib) == 1
    run(lib, 10, cmd=120.0)                                       # one period: at most 600 deg/s x 10 ms
    assert lib.sim_sp(0) == pytest.approx(31.0, abs=0.1)


def test_torque_bound_limits_position_error(lib):
    assert start(lib) == 1
    lib.sim_set_follow(0, 0)                                       # left actuator held at 25 deg
    run(lib, 300, cmd=100.0)
    win = math.degrees(lib.k_const(PEAK_NM) / lib.k_const(KP))  # 7 / 20 rad = 20.05 deg
    assert abs(lib.sim_mit(0, 0) - out_deg(0, 25.0)) <= win + 0.05
    assert lib.sim_cap(0) == pytest.approx(7.0)
    run(lib, 300, cmd=100.0, tff=3.0)                              # feed-forward uses part of the cap
    win2 = math.degrees((7.0 - 3.0) / lib.k_const(KP))
    assert abs(lib.sim_mit(0, 0) - out_deg(0, 25.0)) <= win2 + 0.05
    assert lib.sim_mit(0, 4) == pytest.approx(3.0, abs=0.01)
    run(lib, 100, cmd=100.0, shed=3)                               # shed level 3: legs at 85 %
    assert lib.sim_cap(0) == pytest.approx(5.95)


def test_one_knee_can_loss_lowers_both_knees_in_sync(lib):
    """Craig 2026-12-10 1:46 AM PT (replaces 12:23 AM PT): a CAN loss of one knee lowers BOTH knees, in sync."""
    assert start(lib, flex=25.0) == 1
    run(lib, 200, cmd=25.0)
    lib.sim_set_fb(1, 0)                                            # right knee silent
    run(lib, 40, cmd=25.0)
    assert lib.sim_state() == RUN and lib.sim_single(1) == 0 and lib.sim_single(0) == 0   # within the 50 ms timeout
    run(lib, 30, cmd=25.0)
    assert lib.sim_single(1) == 1 and lib.sim_single(0) == 1        # the healthy knee lowers too
    assert lib.sim_faults() & KF_CAN_R and not lib.sim_faults() & KF_CAN_L
    for _ in range(30):
        run(lib, 500, cmd=25.0)
        assert lib.sim_sp(0) == pytest.approx(lib.sim_sp(1), abs=1e-4)   # same setpoint on both knees at every step
    assert lib.sim_sp(0) > 25.0                                     # both run the lowering profile
    assert lib.sim_state() == RUN and lib.sim_cut() == 0            # no leg cut from a one-knee CAN loss
    run(lib, 15000, cmd=25.0)
    assert lib.sim_sp(0) == pytest.approx(135.0, abs=0.01) and lib.sim_sp(1) == pytest.approx(135.0, abs=0.01)
    assert lib.sim_state() == RUN and lib.sim_cut() == 0
    assert lib.sim_disable_count(1) == 10                           # the silent knee: disable frames repeated to the retry limit
    assert lib.sim_disable_count(0) >= 1                            # the healthy knee: disabled too (it acknowledges, so no repeats)


def test_one_knee_can_loss_common_start_is_the_larger_angle(lib):
    """Both knees start the profile from the larger of the two angles, so neither is commanded to extend."""
    assert start(lib, flex=25.0) == 1
    run(lib, 300, cmd=40.0)                                         # caller moves both knees to 40 deg; the right one is the silent one
    lib.sim_set_fb(1, 0)
    run(lib, 80, cmd=40.0)
    assert lib.sim_single(0) == 1 and lib.sim_single(1) == 1
    assert lib.sim_sp(0) >= 39.0 and lib.sim_sp(1) >= 39.0          # starts at 40, not at 25
    assert lib.sim_sp(0) == pytest.approx(lib.sim_sp(1), abs=1e-4)


def test_both_knees_can_loss_lowers_both(lib):
    assert start(lib) == 1
    lib.sim_set_fb(0, 0)
    lib.sim_set_fb(1, 0)
    run(lib, 80)
    assert lib.sim_state() == LOWERING and lib.sim_cause() == CAUSE_FAULT


def test_power_loss_during_one_knee_can_loss_lowers_both_with_lift(lib):
    assert start(lib) == 1
    lib.sim_set_fb(1, 0)
    run(lib, 80)
    assert lib.sim_single(1) == 1 and lib.sim_state() == RUN
    run(lib, 10, power=1)
    assert lib.sim_state() == LOWERING and lib.sim_cause() == CAUSE_POWER and lib.sim_single(1) == 0


def test_power_loss_lift_window(lib):
    """Lifted window (Craig 12:23 AM PT; bounds Jade's call): power-loss lowering, profile setpoint >= 30 deg."""
    assert start(lib, flex=25.0) == 1
    for i in (0, 1):
        lib.sim_set_temp(i, 82)                                     # NTC 82: hot, under the 83 C fault
    run(lib, 100, shed=3)
    run(lib, 10, power=1, shed=3)
    assert lib.sim_state() == LOWERING and lib.sim_cause() == CAUSE_POWER
    assert lib.sim_sp(0) < 30.0 and lib.sim_lift(0) == 0
    assert lib.sim_cap(0) == pytest.approx(5.95)                    # before 30 deg: caps on (shed level 3)
    for _ in range(100):
        run(lib, 10, power=1, shed=3)
        if lib.sim_lift(0):
            break
    assert lib.sim_lift(0) == 1 and lib.sim_sp(0) >= 30.0
    assert lib.sim_cap(0) == pytest.approx(7.0) and lib.sim_cap(1) == pytest.approx(7.0)
    run(lib, 4000, power=1, shed=3)
    assert lib.sim_lift(0) == 1 and lib.sim_cap(0) == pytest.approx(7.0)   # 4 s in the window: still lifted


def test_power_loss_lift_lasts_until_the_cut(lib):
    """The 10 s time cap (LIFT_TIME_CAP_MS) is a backstop: the lowering is cut at the profile end + 0.5 s, or by
    the 15 s watchdog, so the lifted window never outlives the lowering. Here the knee does not follow."""
    assert start(lib, flex=40.0) == 1
    for i in (0, 1):
        lib.sim_set_follow(i, 0)
        lib.sim_set_temp(i, 82)
    run(lib, 10, power=1)
    assert lib.sim_state() == LOWERING and lib.sim_lift(0) == 1 and lib.sim_cap(0) == pytest.approx(7.0)
    end = lib.k_profile_end(40.0)
    run(lib, int((end + 0.3) * 1000), power=1)
    assert lib.sim_state() == LOWERING and lib.sim_lift(0) == 1     # still lifted inside the grace
    run(lib, 400, power=1)
    assert lib.sim_state() == CUT and lib.sim_lift(0) == 0          # the cut ends the lifted window


def lifted_at_30deg(lib, **trig):
    for _ in range(300):
        run(lib, 10, shed=3, **trig)
        if lib.sim_sp(0) >= 30.0:
            break
    run(lib, 10, shed=3, **trig)
    return lib.sim_lift(0), lib.sim_lift(1), lib.sim_cap(0), lib.sim_cap(1)


@pytest.mark.parametrize("trig,cause", [({"kill": 1}, CAUSE_KILL), ({"bms": 1}, CAUSE_BMS), ({"power": 1}, CAUSE_POWER)])
def test_lift_in_kill_bms_and_power_loss_lowerings(lib, trig, cause):
    """Craig 2026-12-10 12:42 AM PT: the lifted window applies to every lowering but the operator's."""
    assert start(lib, flex=20.0) == 1
    for i in (0, 1):
        lib.sim_set_temp(i, 82)
    run(lib, 100, shed=3)
    run(lib, 10, shed=3, **trig)
    assert lib.sim_state() == LOWERING and lib.sim_cause() == cause
    assert lib.sim_lift(0) == 0 and lib.sim_cap(0) == pytest.approx(5.95)       # below 30 deg: capped
    assert lifted_at_30deg(lib, **trig) == (1, 1, pytest.approx(7.0), pytest.approx(7.0))


def test_lift_in_the_over_temperature_lowering_at_the_new_trigger(lib):
    assert start(lib, flex=20.0) == 1
    run(lib, 100, shed=3)
    lib.sim_set_temp(0, int(lib.k_const(T_FAULT)))                  # NTC at the trigger
    run(lib, 20, shed=3)
    assert lib.sim_state() == LOWERING and lib.sim_cause() == CAUSE_FAULT and lib.sim_faults() & KF_OT
    assert lib.sim_lift(0) == 0 and lib.sim_cap(0) < 7.0
    assert lifted_at_30deg(lib) == (1, 1, pytest.approx(7.0), pytest.approx(7.0))
    run(lib, 15000, shed=3)
    assert lib.sim_state() == CUT and lib.sim_flex(0) == pytest.approx(135.0, abs=0.1)


def test_no_fault_below_the_trigger_and_fault_at_it(lib):
    assert start(lib) == 1
    lib.sim_set_temp(0, int(lib.k_const(T_FAULT)) - 1)
    run(lib, 100)
    assert lib.sim_faults() & KF_OT == 0 and lib.sim_state() in (RUN, REST)
    lib.sim_set_temp(0, int(lib.k_const(T_FAULT)))
    run(lib, 20)
    assert lib.sim_faults() & KF_OT and lib.sim_state() == LOWERING


def test_lift_in_the_one_knee_can_loss_lowering(lib):
    assert start(lib, flex=20.0) == 1
    run(lib, 200, cmd=20.0, shed=3)
    lib.sim_set_fb(1, 0)
    run(lib, 80, cmd=20.0, shed=3)
    assert lib.sim_single(1) == 1 and lib.sim_state() == RUN
    for _ in range(400):
        run(lib, 10, cmd=20.0, shed=3)
        if lib.sim_sp(1) >= 30.0:
            break
    run(lib, 10, cmd=20.0, shed=3)
    assert lib.sim_lift(1) == 1 and lib.sim_cap(1) == pytest.approx(7.0)
    assert lib.sim_lift(0) == 1 and lib.sim_cap(0) == pytest.approx(7.0)        # Craig 1:46 AM PT: the healthy knee is lifted too


def test_operator_lowering_keeps_the_caps(lib):
    """Jade's call (12:42 AM PT): an operator-requested lowering is planned, not an emergency; it keeps the caps."""
    assert start(lib, flex=60.0) == 1
    lib.sim_operator_lower()
    run(lib, 100, shed=3)
    assert lib.sim_state() == LOWERING and lib.sim_cause() == CAUSE_OP and lib.sim_sp(0) >= 60.0
    assert lib.sim_lift(0) == 0 and lib.sim_cap(0) == pytest.approx(5.95)


@pytest.mark.parametrize("which,cause", [("kill", CAUSE_KILL), ("bms", CAUSE_BMS), ("power", CAUSE_POWER)])
def test_triggers_run_the_controlled_lowering(lib, which, cause):
    assert start(lib, flex=25.0) == 1
    run(lib, 100)
    args = {which: 1}
    run(lib, 10, **args)
    assert lib.sim_state() == LOWERING and lib.sim_cause() == cause
    run(lib, 2160, **args)                                          # 65 deg at 30 deg/s = 2.17 s
    assert lib.sim_sp(0) == pytest.approx(90.0, abs=0.6)
    run(lib, 1500, **args)
    assert lib.sim_sp(0) == pytest.approx(90.0, abs=1e-3)           # holding
    run(lib, 1500, **args)
    assert 90.0 < lib.sim_sp(0) < 100.0                             # second phase at 10 deg/s
    assert lib.sim_mit(0, 1) == pytest.approx(math.radians(10.0), abs=0.01)
    run(lib, 4000, **args)
    assert lib.sim_state() == CUT
    assert abs(lib.sim_lower_elapsed() - (lib.k_profile_end(25.0))) < 0.6
    assert lib.sim_flex(0) == pytest.approx(135.0, abs=0.1) and lib.sim_flex(1) == pytest.approx(135.0, abs=0.1)
    assert lib.sim_cap(0) == pytest.approx(7.0)                     # cool and no shedding: the full peak


def test_lowering_keeps_thermal_and_shed_caps(lib):
    """Craig 2026-12-10 12:13 AM PT: heat throttle and torque limits stay active during the lowering."""
    assert start(lib) == 1
    run(lib, 100, shed=3)
    assert lib.sim_cap(0) == pytest.approx(5.95)                    # shed level 3 alone
    lib.sim_operator_lower()
    run(lib, 100, shed=3)
    assert lib.sim_state() == LOWERING and lib.sim_cause() == CAUSE_OP
    assert lib.sim_cap(0) == pytest.approx(5.95)                    # still capped while lowering
    for i in (0, 1):
        lib.sim_set_temp(i, 92)                                     # NTC 92: derated (fault latched, the cause stays the operator's)
    run(lib, 100, shed=0)
    assert lib.sim_state() == LOWERING and lib.sim_cap(0) < 3.0
    run(lib, 15000)
    assert lib.sim_state() == CUT
    assert lib.sim_flex(0) == pytest.approx(135.0, abs=0.1)         # the lowering still ends at 135 deg


def test_driver_error_code_faults(lib):
    assert start(lib) == 1
    lib.sim_set_err(0, 1)                                           # motor over-temperature
    run(lib, 20)
    assert lib.sim_state() == LOWERING and lib.sim_faults() & KF_MOT_L and lib.sim_last_error(0) == 1
    assert lib.sim_clear() == 0                                     # not while lowering


def test_overtemperature_and_rom_faults(lib):
    assert start(lib) == 1
    lib.sim_set_temp(1, 96)
    run(lib, 20)
    assert lib.sim_state() == LOWERING and lib.sim_faults() & KF_OT
    assert start(lib) == 1
    lib.sim_set_follow(0, 0)
    lib.sim_set_pos(0, out_deg(0, 141.0))                           # read-back beyond 135 + 5 deg
    run(lib, 20)
    assert lib.sim_faults() & KF_ROM and lib.sim_state() == LOWERING


def test_rest_window_hands_off_to_spring_stance_and_returns(lib):
    assert start(lib, flex=40.0) == 1
    for i in (0, 1):
        lib.sim_set_temp(i, 79)                                     # KNEE_THERMAL: no-spring hold, k 1.0, 40 C air
        lib.sim_set_iq(i, 1.9)                                      # rated current: estimate -> 79 + 22.8 C
    run(lib, 600000, cmd=40.0, rest=25.0)
    assert lib.sim_state() == RUN                                   # the estimate alone never starts a rest
    assert lib.sim_winding(0) > lib.k_const(REST_IN)
    assert lib.sim_cap(0) < 7.0                                     # ... but it derates the peak
    for i in (0, 1):
        lib.sim_set_temp(i, 80)                                     # NTC reaches the 80 C placeholder throttle
    run(lib, 20, cmd=40.0, rest=25.0)
    assert lib.sim_state() == REST and lib.sim_rest_count() == 1
    run(lib, 2000, cmd=40.0, rest=25.0)
    assert lib.sim_sp(0) == pytest.approx(25.0, abs=0.01)           # at the spring stance
    for i in (0, 1):
        lib.sim_set_temp(i, 74)                                     # spring-assisted hold, k 1.5: 74-78 C
        lib.sim_set_iq(i, 0.0)
    run(lib, 120000, cmd=40.0, rest=25.0)
    assert lib.sim_state() == REST                                  # above the 70 C exit: stays on the spring
    for i in (0, 1):
        lib.sim_set_temp(i, 70)
    run(lib, 20, cmd=40.0, rest=25.0)
    assert lib.sim_state() == RUN
    run(lib, 500, cmd=40.0, rest=25.0)
    assert 25.0 < lib.sim_sp(0) < 40.0                              # returns at the slow hand-off rate
    run(lib, 2000, cmd=40.0, rest=25.0)
    assert lib.sim_sp(0) == pytest.approx(40.0, abs=0.01)


def test_overtemp_fault_is_on_the_ntc_not_the_estimate(lib):
    assert start(lib) == 1
    for i in (0, 1):
        lib.sim_set_temp(i, 82)
        lib.sim_set_iq(i, 5.0)                                      # estimate far above the 83 C trigger
    run(lib, 60000)
    assert lib.sim_faults() & KF_OT == 0 and lib.sim_state() == REST
    assert lib.sim_cap(0) == pytest.approx(lib.k_const(CAP_FLOOR))  # derated to the floor
    lib.sim_set_temp(0, 83)
    run(lib, 20)
    assert lib.sim_faults() & KF_OT and lib.sim_state() == LOWERING


def test_rest_handoff_rate(lib):
    assert start(lib, flex=60.0) == 1
    for i in (0, 1):
        lib.sim_set_temp(i, 82)                                     # NTC over the rest threshold at once
    run(lib, 10, cmd=60.0, rest=25.0)
    assert lib.sim_state() == REST
    run(lib, 1000, cmd=60.0, rest=25.0)
    assert lib.sim_sp(0) == pytest.approx(60.0 - lib.k_const(HANDOFF) * 1.01, abs=0.15)


def test_bus_off_recovery_then_fault(lib):
    assert start(lib) == 1
    lib.sim_set_busoff(1, 1)
    run(lib, 20)
    assert lib.sim_recoveries() == 1 and lib.sim_state() == RUN and lib.sim_faults() == 0
    lib.sim_set_busoff(1, 0)
    run(lib, 20)
    assert lib.sim_faults() & KF_BUS_OFF and lib.sim_state() == LOWERING


def test_tx_failures_fault(lib):
    assert start(lib) == 1
    lib.sim_set_txfail(1)
    run(lib, 20)
    assert lib.sim_state() == RUN                                   # 4 failed sends so far
    run(lib, 20)
    assert lib.sim_faults() & KF_TX and lib.sim_state() == LOWERING


def test_clear_faults_and_operator_disable(lib):
    assert start(lib) == 1
    lib.sim_operator_disable()
    assert lib.sim_state() == OFF and lib.sim_disable_count(0) == 1
    assert start(lib) == 1
    run(lib, 10, kill=1)
    run(lib, 10000)
    assert lib.sim_state() == CUT and lib.sim_clear() == 1 and lib.sim_state() == OFF and lib.sim_faults() == 0


def test_bus_current_from_feedback(lib):
    assert start(lib) == 1
    for i in (0, 1):
        lib.sim_set_iq(i, 2.0)
    run(lib, 20)
    # standing still: copper loss only, 2 x (1.5 x 2.2 x 2^2 + 1) W at 22.2 V
    assert lib.sim_bus_current(22.2) == pytest.approx(2 * (1.5 * 2.2 * 4 + 1) / 22.2, rel=1e-3)


# ---------------------------------------------------------------- docs and wiring
def test_docs_and_wiring_are_updated():
    cfg = read("firmware/include/knee_ak45_config.h")
    assert "ak-series-prodcut-manual-v3-2-0" in read("firmware/include/ak_can.h")
    assert "PIN_CAN_TX       = 13" in cfg and "PIN_CAN_RX       = 14" in cfg
    pins = read("docs/electrical/pinout.md")
    assert "CAN_TX (knees)" in pins and "CAN_RX (knees)" in pins
    notes = read("firmware/NOTES.md")
    assert "## AK45-10 knees over CAN" in notes and "B32" in notes
    spec = read("docs/overview/SYSTEMS_SPEC.md")
    sec = spec[spec.index("## 16. Knee actuator firmware"):]
    for k in ("4.2", "4.3.1", "4.4.1", "TBD", "For the fabricator", "needs Craig's OK", "Jade's call for Craig's review",
              "JAD-49", "120 Ω", "1 Mbps"):
        assert k in sec, k
    bench = read("docs/BENCH_PROCEDURES.md")
    m = re.search(r"^### (B\d+)\. AK45-10 knee CAN bring-up", bench, flags=re.M)
    assert m and m.group(1) in notes and m.group(1) in sec
    main = read("firmware/src/main.cpp")
    assert "knees.update(now, kin)" in main and "LEFT_LEG.knee" not in main


# ---------------------------------------------------------------- stage-2 spring release (B29): supported postures only
S2_ARMED, S2_RELEASING, S2_RELEASED = 0, 1, 2


def test_stage2_release_only_in_supported_posture(lib):
    assert start(lib, flex=98.0) == 1
    run(lib, 100, cmd=98.0)
    assert lib.sim_stage2() == S2_ARMED
    lib.sim_set_stage2(1, 0, 0, 0)                                   # request, not supported
    run(lib, 20, cmd=98.0)
    assert lib.sim_stage2() == S2_ARMED and lib.sim_stage2_refused() == 1
    run(lib, 1000, cmd=135.0)
    assert lib.sim_sp(0) <= 100.0 + 1e-3                            # armed: flexion limited to 100 deg
    lib.sim_set_stage2(1, 1, 0, 0)                                   # request in a supported posture
    run(lib, 20, cmd=98.0)
    assert lib.sim_stage2() == S2_RELEASING and lib.sim_stage2_refused() == 0
    lib.sim_set_stage2(0, 1, 1, 0)                                   # gate-open confirmation
    run(lib, 20, cmd=98.0)
    assert lib.sim_stage2() == S2_RELEASED
    run(lib, 2000, cmd=135.0)
    assert lib.sim_sp(0) == pytest.approx(135.0, abs=0.1)
    lib.sim_set_stage2(0, 0, 1, 0)                                   # support lost: re-arm
    run(lib, 20, cmd=135.0)
    assert lib.sim_stage2() == S2_ARMED


def test_stage2_release_refused_before_98_and_during_lowering(lib):
    assert start(lib, flex=60.0) == 1
    lib.sim_set_stage2(1, 1, 0, 0)
    run(lib, 20, cmd=60.0)
    assert lib.sim_stage2() == S2_ARMED and lib.sim_stage2_refused() == 1   # not yet at the 98 deg point
    assert start(lib, flex=98.0) == 1
    run(lib, 10, power=1)
    lib.sim_set_stage2(1, 1, 0, 0)
    run(lib, 20, power=1)
    assert lib.sim_state() == LOWERING and lib.sim_stage2() == S2_ARMED and lib.sim_stage2_refused() == 1


def test_stage2_rearm_on_seat_confirmation(lib):
    assert start(lib, flex=98.0) == 1
    lib.sim_set_stage2(1, 1, 1, 0)
    run(lib, 20, cmd=98.0)
    lib.sim_set_stage2(0, 1, 1, 0)
    run(lib, 20, cmd=98.0)
    assert lib.sim_stage2() == S2_RELEASED
    lib.sim_set_stage2(0, 1, 0, 1)                                   # ferrule seated on return
    run(lib, 20, cmd=98.0)
    assert lib.sim_stage2() == S2_ARMED


def test_arm_payload_lift_interlock(lib):
    """Jade's call for Craig's review (12:58 AM PT): the arm payload lift is blocked/shed while a lifted-window lowering
    is active, so the lifted knees and the arm lift never draw together (SYSTEMS_SPEC 16.7)."""
    assert lib.sim_gate_arm(0, 5.0) == 5.0 and lib.sim_gate_arm(1, 5.0) == 0.0
    assert start(lib, flex=20.0) == 1
    run(lib, 200, shed=3)
    assert lib.sim_arm_blocked() == 0                                # normal running: the arm may lift
    lib.sim_operator_lower()
    run(lib, 3000, shed=3)
    assert lib.sim_state() == LOWERING and lib.sim_arm_blocked() == 0   # operator lowering keeps its caps, no interlock
    for trig, cause in (({"kill": 1}, CAUSE_KILL), ({"bms": 1}, CAUSE_BMS), ({"power": 1}, CAUSE_POWER)):
        assert start(lib, flex=20.0) == 1
        run(lib, 100, shed=3)
        run(lib, 20, shed=3, **trig)
        assert lib.sim_state() == LOWERING and lib.sim_cause() == cause
        assert lib.sim_arm_blocked() == 1                            # blocked from the start, before the 30 deg window
        run(lib, 4000, shed=3, **trig)
        assert lib.sim_lift(0) == 1 and lib.sim_arm_blocked() == 1   # and inside the lifted window
        run(lib, 6000, shed=3, **trig)
        assert lib.sim_state() == CUT and lib.sim_arm_blocked() == 0  # released at the cut
        assert lib.sim_clear() == 1
    assert start(lib, flex=20.0) == 1                                # over-temperature fault lowering
    run(lib, 100, shed=3)
    lib.sim_set_temp(0, int(lib.k_const(T_FAULT)))
    run(lib, 20, shed=3)
    assert lib.sim_cause() == CAUSE_FAULT and lib.sim_arm_blocked() == 1


def test_arm_payload_interlock_one_knee_can_loss(lib):
    assert start(lib, flex=20.0) == 1
    run(lib, 200, cmd=20.0, shed=3)
    assert lib.sim_arm_blocked() == 0
    lib.sim_set_fb(1, 0)
    run(lib, 80, cmd=20.0, shed=3)
    assert lib.sim_single(1) == 1 and lib.sim_single(0) == 1 and lib.sim_arm_blocked() == 1     # both knees lower (Craig 1:46 AM PT), lifted, interlock on
    run(lib, 2500, cmd=20.0, shed=3)
    assert lib.sim_lift(1) == 1 and lib.sim_arm_blocked() == 1
    run(lib, 12000, cmd=20.0, shed=3)                                # lifted window used up (10 s cap)
    assert lib.sim_lift(1) == 0 and lib.sim_arm_blocked() == 0


def test_arm_interlock_documented():
    spec = read("docs/overview/SYSTEMS_SPEC.md")
    assert "armLiftBlocked" in spec and "gateArmLift" in spec and "Jade's call for Craig's review (12:58 AM PT)" in spec


def test_leg_cut_pin_and_bms_trip_wording():
    cfg = read("firmware/include/knee_ak45_config.h")
    pins = {k: int(v) for k, v in re.findall(r"constexpr int\s+(PIN_\w+)\s*=\s*(\d+);", cfg)}
    assert pins["PIN_LEG_CUT"] == 1                      # docs/electrical/ELECTRONICS.md section 6: LEG_CUT on GPIO 1
    assert len(set(pins.values())) == len(pins), pins    # no two knee pins share a GPIO
    main = read("firmware/src/main.cpp")
    assert "pinMode(KneeAk45Config::PIN_LEG_CUT, OUTPUT)" in main
    assert re.search(r"digitalWrite\(KneeAk45Config::PIN_LEG_CUT,\s*knees\.cutRequested\(\)\s*\?\s*HIGH\s*:\s*LOW\)", main)
    assert main.index("digitalWrite(KneeAk45Config::PIN_LEG_CUT, LOW)") < main.index("pinMode(KneeAk45Config::PIN_LEG_CUT, OUTPUT)")
    spec = read("docs/overview/SYSTEMS_SPEC.md")
    assert "KILL_SENSE on +B" in spec and "A BMS trip removes the pack" not in spec and "output pin TBD" not in spec
    assert "a BMS cut shows on the power sense" not in read("firmware/NOTES.md")
