"""Zero table: calibration capture, degree <-> count conversion, left/right mirroring defaults, all-or-none leg commands, blob CRC (joint_zero.*)."""
import ctypes as C
import math
import re

import pytest

from driver_support import *  # noqa: F401,F403

@pytest.fixture(scope="module")
def lib(tmp_path_factory):
    L = build(tmp_path_factory, "harness_zero.cpp", ("joint_zero.cpp",))
    for n in ("m_info", "z_capture", "z_set_dir", "z_dir", "z_default_dir", "z_captured", "z_deg_to_counts", "z_counts_to_deg",
              "z_leg_counts", "z_leg_id", "z_serialize", "z_deserialize", "z_blob_size", "z_crc"):
        getattr(L, n).restype = C.c_int
    L.z_deg_to_counts.argtypes = [C.c_int, C.c_float, C.c_void_p]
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



def test_zero_table_refuses_until_calibrated_and_converts(lib, lib_ids):
    i = lib_ids[(JN["JOINT_ANKLE_PITCH"], SD["SIDE_LEFT"])]
    assert deg2c(lib, i, 0.0) is None                                              # uncalibrated: refuse
    assert lib.z_capture(i, 2100) == 1 and lib.z_captured(i) == 1
    assert deg2c(lib, i, 0.0) == 2100
    assert deg2c(lib, i, 90.0) == 2100 + 1024
    assert deg2c(lib, i, -45.0) == 2100 - 512
    d = C.c_float()
    assert lib.z_counts_to_deg(i, 2100 + 512, C.byref(d)) == 1 and d.value == pytest.approx(45.0)
    assert deg2c(lib, i, float("nan")) is None and deg2c(lib, i, float("inf")) is None
    assert deg2c(lib, i, 180.0) is None                                            # 2100 + 2048 > 4095: the horn must be re-mounted
    assert lib.z_capture(i, 4096) == 0 and lib.z_capture(99, 100) == 0
    assert lib.z_capture(4, 2048) == 0 and lib.z_capture(10, 2048) == 0           # the CAN knees have no entry here
    assert lib.z_capture(3, 2048) == 0 and lib.z_capture(9, 2048) == 0            # nor the AK45-10 hip pitch on CAN (2026-12-11 9:59 PM PT)
    assert lib.z_set_dir(i, 0) == 0 and lib.z_set_dir(i, 2) == 0 and lib.z_set_dir(i, -1) == 1 and lib.z_dir(i) == -1
    assert deg2c(lib, i, 45.0) == 2100 - 512


def test_left_right_mirroring_of_the_default_directions(lib, lib_ids):
    mirrored = {"JOINT_HIP_YAW", "JOINT_HIP_ROLL", "JOINT_ANKLE_ROLL", "JOINT_SHOULDER_ROLL", "JOINT_SHOULDER_YAW", "JOINT_FOREARM_ROLL", "JOINT_WRIST_DEV"}
    for j in ("JOINT_HIP_YAW", "JOINT_HIP_ROLL", "JOINT_ANKLE_PITCH", "JOINT_ANKLE_ROLL", "JOINT_SHOULDER_ROLL",
              "JOINT_SHOULDER_PITCH", "JOINT_SHOULDER_YAW", "JOINT_ELBOW", "JOINT_FOREARM_ROLL", "JOINT_WRIST_FLEX", "JOINT_WRIST_DEV"):
        l, r = lib_ids[(JN[j], SD["SIDE_LEFT"])], lib_ids[(JN[j], SD["SIDE_RIGHT"])]
        assert lib.z_default_dir(l) == 1
        assert lib.z_default_dir(r) == (-1 if j in mirrored else 1), j
        lib.z_capture(l, 2048); lib.z_capture(r, 2048)
        a, b = deg2c(lib, l, 20.0), deg2c(lib, r, 20.0)                            # the same shared command
        assert a == 2048 + 228                                                     # 20 deg = 227.6 counts -> 228
        assert b == (2048 - 228 if j in mirrored else 2048 + 228), j
    assert lib.z_default_dir(lib_ids[(JN["JOINT_HEAD_YAW"], SD["SIDE_CENTER"])]) == 1


def test_leg_counts_all_or_none_and_ids(lib):
    assert [lib.z_leg_id(0, s) for s in range(4)] == [1, 2, 5, 6]                   # no hip pitch (3) or knee (4): both AK45-10 on CAN
    assert [lib.z_leg_id(1, s) for s in range(4)] == [7, 8, 11, 12]
    assert lib.z_leg_id(2, 0) == 0 and lib.z_leg_id(0, 4) == 0
    deg = (C.c_float * 4)(10.0, 5.0, 15.0, -3.0)
    out = (C.c_int * 4)(-1, -1, -1, -1)
    assert lib.z_leg_counts(0, deg, out) == 0 and list(out) == [-1] * 4            # nothing calibrated
    for i in (1, 2, 5):
        lib.z_capture(i, 2048)
    assert lib.z_leg_counts(0, deg, out) == 0 and list(out) == [-1] * 4            # ankle roll (6) missing: no half-commanded leg
    lib.z_capture(6, 2048)
    assert lib.z_leg_counts(0, deg, out) == 1
    k = 4096 / 360
    assert list(out) == [round(2048 + d * k) for d in (10.0, 5.0, 15.0, -3.0)]


def test_zero_table_blob_round_trip_and_corruption(lib):
    assert lib.z_blob_size() == 300 == 4 + 1 + 1 + 4 * 73 + 2
    data = (C.c_uint8 * 4)(*b"123456789"[:4])
    s = (C.c_uint8 * 9)(*b"123456789")
    assert lib.z_crc(s, 9) == 0x29B1                                                # CRC-16/CCITT-FALSE check value
    lib.z_capture(2, 1500); lib.z_set_dir(8, -1); lib.z_capture(8, 2600)
    b = buf(300)
    assert lib.z_serialize(b, 299) == 0
    assert lib.z_serialize(b, 300) == 300
    raw = bytes(b[:300])
    lib.z_reset()
    assert lib.z_captured(2) == 0
    assert lib.z_deserialize(b, 300) == 1
    assert lib.z_captured(2) == 1 and deg2c(lib, 2, 0.0) == 1500 and lib.z_dir(8) == -1 and deg2c(lib, 8, 0.0) == 2600
    for pos in (0, 5, 40, 298, 299):                                               # any flipped byte (magic, count, data, CRC) is refused
        bad = bytearray(raw)
        bad[pos] ^= 0x10
        bb = (C.c_uint8 * 300)(*bad)
        assert lib.z_deserialize(bb, 300) == 0, pos
        assert lib.z_captured(2) == 0                                              # and a refused blob leaves the table uncalibrated
        lib.z_deserialize(b, 300)
    assert lib.z_deserialize(b, 299) == 0 and lib.z_captured(2) == 0


