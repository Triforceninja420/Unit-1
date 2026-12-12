"""AK45-10 hip pitch over CAN (OPEN_FLAGS E114 item 1, 2026-12-11): the HipPitchAk45 driver and the AkCanSplit bus split on a
simulated bus with the two hip pitch drivers (IDs 3 / 9) and the two knees (IDs 4 / 10), and the stand-firmware wiring in main.cpp.

firmware/src/hip_pitch_ak45.cpp, ak_can.cpp, knee_thermal.cpp and joint_limits.cpp are compiled with test/firmware/hip_harness.cpp into
a shared library (C++11, -Wall -Wextra -Werror) and driven through ctypes, so the real firmware code runs (same switch as test_knee_ak45.py:
set HAND_CXX to a C++ compiler command if g++, clang++ and c++ are all missing)."""
import ctypes as C
import os
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
import driver_support as D  # noqa: E402

F, I = C.c_float, C.c_int
SZ = {n: i for i, n in enumerate(D.SIZES)}        # JointLimits::SizeIdx order: S, HD-S, M, HD-M, L, HD
OFF, RUN, DAMP, CUT = 0, 1, 2, 3
HF_CAN_LOSS_L, HF_TX, HF_MOTOR_L, HF_OVERTEMP, HF_ROM = 1, 8, 16, 64, 128
SOFT = {"S": (-103.0, 30.0), "HD-S": (-96.0, 30.0), "M": (-101.0, 30.0), "HD-M": (-92.5, 30.0), "L": (-98.0, 30.0), "HD": (-91.0, 30.0)}


@pytest.fixture(scope="module")
def lib(tmp_path_factory):
    L = D.build(tmp_path_factory, "hip_harness.cpp", ("hip_pitch_ak45.cpp", "ak_can.cpp", "knee_thermal.cpp", "joint_limits.cpp"))
    IP = C.POINTER(C.c_int)
    sig = {"hs_reset": (None, [I, I, F, F, I, I]), "hs_set_pos": (None, [I, F]), "hs_set_fb": (None, [I, I]), "hs_set_follow": (None, [I, I]),
           "hs_set_temp": (None, [I, I]), "hs_set_err": (None, [I, I]), "hs_set_txfail": (None, [I]),
           "hs_run": (None, [I, F, F, I, I, I, I]), "hs_enable": (I, []), "hs_state": (I, []), "hs_faults": (I, []), "hs_lower_req": (I, []),
           "hs_pitch": (F, [I]), "hs_sp": (F, [I]), "hs_cap": (F, [I]), "hs_clamped": (I, [I]), "hs_range": (F, [I]),
           "hs_mit_count": (I, [I]), "hs_dis_count": (I, [I]), "hs_drv": (F, [I, I]), "hs_split_knee_read": (I, [IP, I]),
           "hs_split_hip_read": (I, [IP, I]), "hs_bus_tick": (None, []), "hs_is_hip_id": (I, [I]), "hs_hip_recover": (I, []), "hs_const": (F, [I])}
    for name, (res, args) in sig.items():
        fn = getattr(L, name)
        fn.restype, fn.argtypes = res, args
    return L


def start(lib, size="S", pos=(-20.0, -20.0), cal=True):
    lib.hs_reset(SZ[size], 1 if cal else 0, 0.0, 0.0, 1, 1)
    lib.hs_set_pos(0, pos[0]); lib.hs_set_pos(1, pos[1])
    lib.hs_run(1, pos[0], pos[1], 0, 0, 0, 0)          # first feedback
    return lib.hs_enable()


def test_constants_match_the_config(lib):
    cfg = D.read("firmware/include/hip_pitch_ak45_config.h")
    assert lib.hs_const(5) == 3 and lib.hs_const(6) == 9                    # IDs 3 / 9 (servo_map.h hip pitch IDs)
    assert lib.hs_const(3) == pytest.approx(7.0) and lib.hs_const(4) == pytest.approx(900.0)
    assert lib.hs_const(2) == pytest.approx(0.8) and lib.hs_const(7) == 50
    assert "[none]" in cfg and "B32" in cfg and "HipPitchAk45" in cfg and "CONFIG ONLY" not in cfg


def test_split_routes_hip_and_knee_feedback(lib):
    lib.hs_reset(SZ["S"], 1, 0.0, 0.0, 1, 1)
    assert [lib.hs_is_hip_id(i) for i in (3, 9, 4, 10)] == [1, 1, 0, 0]
    lib.hs_bus_tick()                                                         # all four drivers answer once
    buf = (C.c_int * 8)()
    n = lib.hs_split_knee_read(buf, 8)
    assert sorted(buf[:n]) == [4, 10]                                         # the knee view sees only the knees ...
    n = lib.hs_split_hip_read(buf, 8)
    assert sorted(buf[:n]) == [3, 9]                                          # ... and the hip frames were kept for the hips
    assert lib.hs_hip_recover() == 0                                          # only the knee driver may start a bus-off recovery


def test_enable_needs_calibration_and_feedback(lib):
    assert start(lib, cal=False) == 0 and lib.hs_state() == OFF
    lib.hs_reset(SZ["S"], 1, 0.0, 0.0, 1, 1)
    lib.hs_set_fb(1, 0)
    lib.hs_run(1, 0.0, 0.0, 0, 0, 0, 0)
    assert lib.hs_enable() == 0                                               # right hip silent
    assert start(lib) == 1 and lib.hs_state() == RUN


@pytest.mark.parametrize("size", D.SIZES)
def test_soft_range_per_size_and_goal_clamp(lib, size):
    assert start(lib, size) == 1
    lo, hi = SOFT[size]
    assert lib.hs_range(0) == pytest.approx(lo) and lib.hs_range(1) == pytest.approx(hi)
    lib.hs_run(100, -150.0, 60.0, 0, 0, 0, 0)                                 # 1 s, both goals far outside the range
    assert lib.hs_clamped(0) == 1 and lib.hs_clamped(1) == 1
    assert lib.hs_pitch(0) == pytest.approx(lo, abs=0.15) and lib.hs_pitch(1) == pytest.approx(hi, abs=0.15)
    assert lib.hs_faults() == 0


def test_run_sends_mit_to_ids_3_and_9_with_the_run_gains(lib):
    assert start(lib) == 1
    lib.hs_run(10, -25.0, -25.0, 0, 0, 0, 0)
    assert lib.hs_mit_count(0) > 0 and lib.hs_mit_count(1) > 0
    assert lib.hs_mit_count(2) == 0 and lib.hs_mit_count(3) == 0              # no frame to the knee IDs
    assert lib.hs_drv(0, 0) == pytest.approx(20.0, abs=0.2) and lib.hs_drv(0, 1) == pytest.approx(0.5, abs=0.01)
    assert lib.hs_pitch(0) == pytest.approx(-25.0, abs=0.15)
    assert lib.hs_cap(0) == pytest.approx(7.0)


def test_slew_limit_and_torque_bound(lib):
    assert start(lib, pos=(0.0, 0.0)) == 1
    lib.hs_set_follow(0, 0)                                                   # left output does not move
    lib.hs_run(1, -90.0, -90.0, 0, 0, 0, 0)
    w = 7.0 / 20.0 * 57.29577951308232                                        # cap / Kp: 20.05 deg of allowed error
    assert lib.hs_drv(0, 2) >= -w - 0.1                                       # bounded by the torque budget, not the 9 deg slew step
    lib.hs_run(1, -90.0, -90.0, 0, 0, 0, 0)
    assert lib.hs_sp(1) >= -2 * 9.0 - 0.1                                     # 900 deg/s x 10 ms per period on the right


def test_can_loss_damps_and_requests_the_knee_lowering(lib):
    assert start(lib) == 1
    lib.hs_set_fb(0, 0)
    lib.hs_run(10, -20.0, -20.0, 0, 0, 0, 0)                                  # 100 ms > the 50 ms timeout
    assert lib.hs_faults() & HF_CAN_LOSS_L and lib.hs_state() == DAMP and lib.hs_lower_req() == 1
    assert lib.hs_drv(1, 0) == 0.0 and lib.hs_drv(1, 1) == pytest.approx(0.8, abs=0.01)   # Kp 0, Kd 0.8 on the live hip


@pytest.mark.parametrize("what", ["err", "temp", "rom", "tx"])
def test_faults(lib, what):
    assert start(lib) == 1
    if what == "err":
        lib.hs_set_err(1, 2)
    elif what == "temp":
        lib.hs_set_temp(0, 83)
    elif what == "rom":
        lib.hs_set_follow(0, 0); lib.hs_set_pos(0, 40.0)                      # 10 deg past the 30 deg extension limit
    else:
        lib.hs_set_txfail(1)
    lib.hs_run(6, -20.0, -20.0, 0, 0, 0, 0)
    bit = {"err": 32, "temp": HF_OVERTEMP, "rom": HF_ROM, "tx": HF_TX}[what]
    assert lib.hs_faults() & bit and lib.hs_state() == DAMP and lib.hs_lower_req() == 1


def test_knee_lowering_and_kill_damp_without_a_hip_fault(lib):
    for kill, low in ((1, 0), (0, 1)):
        assert start(lib) == 1
        lib.hs_run(2, -20.0, -20.0, kill, low, 0, 0)
        assert lib.hs_state() == DAMP and lib.hs_faults() == 0 and lib.hs_lower_req() == 0


def test_leg_cut_disables_both_until_acked(lib):
    assert start(lib) == 1
    lib.hs_run(1, -20.0, -20.0, 0, 1, 0, 0)
    lib.hs_run(3, -20.0, -20.0, 0, 1, 1, 0)
    assert lib.hs_state() == CUT
    assert lib.hs_dis_count(0) == 1 and lib.hs_dis_count(1) == 1              # acked at once: no retries


def test_shed_level_3_caps_the_torque(lib):
    assert start(lib) == 1
    lib.hs_run(2, -20.0, -20.0, 0, 0, 0, 3)
    assert lib.hs_cap(0) == pytest.approx(7.0 * 0.85)


def test_stand_firmware_drives_the_hip_pitch():
    main = D.read("firmware/src/main.cpp")
    assert "hips.update(now, hin)" in main and "AkCanSplit can_split(knee_can)" in main
    assert "KneeAk45 knees(can_split.knees())" in main and "HipPitchAk45 hips(can_split.hips()" in main
    assert re.search(r"hin\.leg_cut\s*=\s*knees\.cutRequested\(\)", main)
    assert "if (hips.lowerRequested()) knees.operatorLower(now)" in main
    assert "sendBusServoPosition(Serial1, LEFT_LEG.hip_pitch" not in main     # still no serial frame to IDs 3 / 9
    assert "not written yet" not in main
