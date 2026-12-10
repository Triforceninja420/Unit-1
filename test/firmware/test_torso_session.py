"""Torso and pod temperature cut-off and the 30 min session limit (firmware/src/torso_session.cpp), against
docs/overview/SAFETY.md section 6.6 and FR-1 / FR-2: 38 C warn, 39 C trip, 30 min session, sensor fault = trip, restart and timer
reset only when both sensors are below 36 C. The module is a stub: nothing reads a sensor or drives the knees."""
import ctypes as C
import re

import pytest

from driver_support import build, read


@pytest.fixture(scope="module")
def lib(tmp_path_factory):
    L = build(tmp_path_factory, "harness_torso.cpp", ("torso_session.cpp",))
    L.ts_update.argtypes = [C.c_uint, C.c_float, C.c_float, C.c_int, C.c_int]
    L.ts_try_reset.argtypes = [C.c_float, C.c_float, C.c_int, C.c_int]
    L.ts_try_reset.restype = C.c_int
    L.ts_session_ms.restype = C.c_uint
    L.ts_locked.restype = C.c_int
    L.ts_const.restype = C.c_float
    return L


def out(lib):
    o = (C.c_int * 7)()
    lib.ts_out(o)
    return dict(zip(("warn", "block", "trip", "shed", "lower", "restart", "reason"), list(o)))


@pytest.fixture(autouse=True)
def fresh(lib):
    lib.ts_reset()


MIN = 60_000


def test_constants_match_safety_6_6(lib):
    assert [lib.ts_const(i) for i in range(5)] == [41.0, 38.0, 39.0, 36.0, 1_800_000.0]
    safety = read("docs/overview/SAFETY.md").split("### 6.6")[1].split("## ")[0]
    for needle in ("**38 °C**", "**39 °C**", "**30 min**", "below 36 °C", "**41 °C**"):
        assert needle in safety, needle
    hdr = read("firmware/include/torso_session.h")
    assert "STUB" in hdr


def test_normal_and_warn(lib):
    lib.ts_update(1000, 33.5, 33.0, 0, 0)
    o = out(lib)
    assert (o["warn"], o["block"], o["trip"], o["shed"], o["lower"]) == (0, 0, 0, 0, 0) and o["restart"] == 1
    lib.ts_update(2000, 38.0, 33.0, 0, 0)                        # warn on the torso sensor: block a new session, no trip
    o = out(lib)
    assert (o["warn"], o["block"], o["trip"], o["lower"]) == (1, 1, 0, 0)
    lib.ts_update(3000, 33.0, 38.9, 0, 0)                        # warn on the pod sensor
    assert out(lib)["warn"] == 1 and out(lib)["trip"] == 0
    lib.ts_update(4000, 37.9, 37.9, 0, 0)                        # back under 38: warning clears, nothing latched
    o = out(lib)
    assert (o["warn"], o["block"], o["trip"]) == (0, 0, 0)


def test_trip_at_39_on_either_sensor_is_one_shot_and_latched(lib):
    lib.ts_update(1000, 39.0, 30.0, 0, 0)
    o = out(lib)
    assert (o["trip"], o["shed"], o["lower"], o["block"], o["reason"]) == (1, 1, 1, 1, 1)
    lib.ts_update(2000, 39.5, 30.0, 0, 0)                        # still hot: no second lowering request
    assert out(lib)["lower"] == 0 and out(lib)["shed"] == 1
    lib.ts_update(3000, 30.0, 30.0, 0, 0)                        # cooled but lockout stays until the cool-down reset
    o = out(lib)
    assert (o["trip"], o["shed"], o["restart"]) == (0, 1, 0) and lib.ts_locked() == 1
    lib.ts_reset()
    lib.ts_update(1000, 30.0, 39.2, 0, 0)                        # pod sensor alone trips
    assert out(lib)["trip"] == 1 and out(lib)["reason"] == 1


def test_session_limit_30_minutes(lib):
    lib.ts_update(29 * MIN + 59_000, 33.0, 33.0, 0, 0)
    assert out(lib)["trip"] == 0 and lib.ts_session_ms() == 29 * MIN + 59_000
    lib.ts_update(30 * MIN, 33.0, 33.0, 0, 0)
    o = out(lib)
    assert (o["trip"], o["lower"], o["shed"], o["reason"]) == (1, 1, 1, 2)
    lib.ts_update(31 * MIN, 33.0, 33.0, 0, 0)
    assert out(lib)["lower"] == 0


def test_sensor_fault_counts_as_a_trip(lib):
    for args in ((-40.0, 33.0, 0, 0), (33.0, 33.0, 1, 0), (33.0, 33.0, 0, 1), (float("nan"), 33.0, 0, 0), (33.0, 200.0, 0, 0)):
        lib.ts_reset()
        lib.ts_update(1000, *args)
        o = out(lib)
        assert o["trip"] == 1 and o["lower"] == 1 and o["reason"] == 3 and o["restart"] == 0, args


def test_restart_and_timer_reset_need_both_sensors_below_36(lib):
    lib.ts_update(31 * MIN, 33.0, 33.0, 0, 0)                    # session-time trip, locked out
    assert lib.ts_locked() == 1
    assert lib.ts_try_reset(35.9, 36.0, 0, 0) == 0               # pod at 36.0 is not below 36
    assert lib.ts_try_reset(36.5, 30.0, 0, 0) == 0
    assert lib.ts_try_reset(30.0, 30.0, 1, 0) == 0               # faulty sensor never allows a reset
    assert lib.ts_locked() == 1 and lib.ts_session_ms() == 31 * MIN
    assert lib.ts_try_reset(35.9, 35.9, 0, 0) == 1
    assert lib.ts_locked() == 0 and lib.ts_session_ms() == 0
    o = out(lib)
    assert (o["shed"], o["block"], o["restart"], o["reason"]) == (0, 0, 1, 0)
    lib.ts_update(31 * MIN + 1000, 33.0, 33.0, 0, 0)             # the timer starts again from the reset
    assert lib.ts_session_ms() == 1000 and out(lib)["trip"] == 0


def test_stub_is_not_wired_into_the_knee_safety_code_or_main():
    for f in ("firmware/src/main.cpp", "firmware/src/knee_ak45.cpp", "firmware/include/knee_ak45.h"):
        assert "torso_session" not in read(f), f
