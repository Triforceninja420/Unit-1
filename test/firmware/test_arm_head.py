"""Arm and head planner (soft limits, coupled limits, calibration refusal, approach zone), the lip-sync hook and the knee arm-lift interlock call (arm_head.*)."""
import ctypes as C
import math
import re

import pytest

from driver_support import *  # noqa: F401,F403

@pytest.fixture(scope="module")
def lib(tmp_path_factory):
    L = build(tmp_path_factory, "harness_arm.cpp", ("joint_limits.cpp", "joint_zero.cpp", "arm_head.cpp"))
    for n in ("m_info", "z_capture", "a_plan", "a_speed_units", "a_lipsync"):
        getattr(L, n).restype = C.c_int
    L.a_payload.restype = C.c_float
    i, f, p = C.c_int, C.c_float, C.c_void_p
    L.a_plan.argtypes = [i, i, f, f, p, p, p, p]
    L.a_payload.argtypes = [i, f]
    L.a_speed_units.argtypes = [i, f]
    return L

JN = enum_of("firmware/include/servo_map.h", "Joint")
SD = enum_of("firmware/include/servo_map.h", "Side")


@pytest.fixture(scope="module")
def lib_ids(lib):
    ids = {}
    out = (C.c_int * 5)()
    for i in range(1, 74):
        lib.m_info(i, out)
        ids.setdefault((out[2], out[3]), i)
    return ids


@pytest.fixture(autouse=True)
def fresh(lib):
    lib.z_reset()


def deg2c(lib, i, d):
    c = C.c_int()
    return (c.value if lib.z_deg_to_counts(i, d, C.byref(c)) else None)



def plan(lib, size, i, goal, cur=0.0):
    c, g, sp, cl = C.c_int(), C.c_float(), C.c_float(), C.c_int()
    r = lib.a_plan(size, i, goal, cur, C.byref(c), C.byref(g), C.byref(sp), C.byref(cl))
    return r, c.value, g.value, sp.value, cl.value


def test_arm_head_planner(lib, lib_ids):
    OK, BAD_ID, NO_LIMITS, UNCAL, BAD_ANGLE, RANGE = range(6)
    elbow_l = lib_ids[(JN["JOINT_ELBOW"], SD["SIDE_LEFT"])]
    sh_roll_r = lib_ids[(JN["JOINT_SHOULDER_ROLL"], SD["SIDE_RIGHT"])]
    sh_roll_l = lib_ids[(JN["JOINT_SHOULDER_ROLL"], SD["SIDE_LEFT"])]
    head = lib_ids[(JN["JOINT_HEAD_YAW"], SD["SIDE_CENTER"])]
    jaw = lib_ids[(JN["JOINT_JAW"], SD["SIDE_CENTER"])]
    assert plan(lib, 0, elbow_l, -10.0)[0] == UNCAL
    for i in (elbow_l, sh_roll_r, sh_roll_l, head, jaw):
        lib.z_capture(i, 2048)
    assert plan(lib, 0, 4, 0.0)[0] == BAD_ID and plan(lib, 0, 0, 0.0)[0] == BAD_ID and plan(lib, 0, 80, 0.0)[0] == BAD_ID
    assert plan(lib, 0, jaw, 0.0)[0] == NO_LIMITS                                   # no soft-limit row for the jaw: refused, TBD
    assert plan(lib, 0, elbow_l, float("nan"))[0] == BAD_ANGLE
    r, counts, g, sp, cl = plan(lib, 0, elbow_l, -90.0, -80.0)
    assert (r, g, sp, cl) == (OK, -90.0, 1.0, 0) and counts == round(2048 - 90 * 4096 / 360)
    r, counts, g, sp, cl = plan(lib, 0, elbow_l, -200.0, -149.0)                    # past the -150 soft limit, 1 deg from it
    assert (r, g, cl) == (OK, -150.0, 1) and sp == pytest.approx(0.30) and counts == round(2048 - 150 * 4096 / 360)
    r, counts, g, sp, cl = plan(lib, 0, sh_roll_l, 0.0, 30.0)                       # arm hangs at roll 0: coupled min abduction 0 since the shoulder pivots moved out
    assert (r, g, cl) == (OK, 0.0, 0)                                          # not clamped: coupled min abduction 0 since the shoulder pivots moved out
    r, counts, g, sp, cl = plan(lib, 0, sh_roll_r, 0.0, -30.0)                      # right side: mirrored sign for goal, limit and counts
    assert (r, g, cl) == (OK, -0.0, 0) and counts == round(2048 + 0.0 * 4096 / 360)
    assert plan(lib, 5, head, 90.0)[2] == 60.0 and plan(lib, 5, head, -90.0)[2] == -60.0
    lib.z_capture(elbow_l, 100)                                                     # horn zero too close to the end: -90 deg needs -1024 counts
    assert plan(lib, 0, elbow_l, -90.0)[0] == RANGE


def test_payload_interlock_lipsync_and_speed_units(lib):
    assert lib.a_payload(1, 5.0) == 0.0 and lib.a_payload(0, 5.0) == 5.0
    assert lib.a_lipsync(3) == 3                                                    # the interface exists; the null hook does nothing else
    assert lib.a_speed_units(0, 0.3) == 1 and lib.a_speed_units(0, 1.0) == 1   # never 0 (= maximum speed)
    hdr = read("firmware/include/arm_head.h")
    assert "gateArmLift(knee_lift_blocked, requested)" in hdr                       # calls the knee code's gate, not a copy
