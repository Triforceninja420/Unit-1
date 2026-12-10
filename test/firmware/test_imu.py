"""IMU interface and the MPU-6050 driver (imu.h, imu_mpu6050.h) on a fake I2C bus; the BNO08x placeholder."""
import ctypes as C
import math
import re

import pytest

from driver_support import *  # noqa: F401,F403



@pytest.fixture(scope="module")
def lib(tmp_path_factory):
    L = build(tmp_path_factory, "harness_imu.cpp")
    for n in ("i_mpu_begin", "i_mpu_read_without_begin", "i_mpu_read", "i_bno_begin", "i_regs", "i_writes"):
        getattr(L, n).restype = C.c_int
    L.i_setup.argtypes = [C.c_int, C.c_int, C.c_void_p]
    return L

# ---------------------------------------------------------------- IMU
def burst(ax=0, ay=0, az=0, temp=0, gx=0, gy=0, gz=0):
    out = bytearray()
    for v in (ax, ay, az, temp, gx, gy, gz):
        out += (v & 0xFFFF).to_bytes(2, "big")
    return (C.c_uint8 * 14)(*out)


def test_mpu6050_begin_configures_ranges_and_reads(lib):
    lib.i_setup(0x68, 0, burst(az=8192, temp=0, gx=655, gy=-655, gz=1))
    assert lib.i_mpu_begin() == 1
    assert (lib.i_regs(0x6B), lib.i_regs(0x1B), lib.i_regs(0x1C)) == (0x00, 0x08, 0x08)   # awake, +-500 dps, +-4 g like balance_controller.cpp
    o = (C.c_float * 8)()
    assert lib.i_mpu_read(o) == 1
    assert o[0] == pytest.approx(0.0) and o[1] == pytest.approx(0.0) and o[2] == pytest.approx(1.0)   # 1 g on z
    assert o[3] == pytest.approx(10.0, abs=1e-3) and o[4] == pytest.approx(-10.0, abs=1e-3)          # 655 / 65.5 = 10 dps
    assert o[6] == pytest.approx(36.53) and o[7] == 0.0                                              # raw 0 -> 36.53 C, no quaternion
    lib.i_setup(0x68, 0, burst(ax=-8192, temp=340 * 10))
    assert lib.i_mpu_read(o) == 1 and o[0] == pytest.approx(-1.0) and o[6] == pytest.approx(46.53)
    # the existing controller's scales agree with the driver's
    bc = read("firmware/src/balance_controller.cpp")
    assert "8192.0f" in bc and "Wire.write(0x08)" in bc


def test_mpu6050_rejects_wrong_chip_bus_errors_and_read_before_begin(lib):
    lib.i_setup(0x70, 0, None)
    assert lib.i_mpu_begin() == 0
    lib.i_setup(0x68, 1, None)
    assert lib.i_mpu_begin() == 0
    lib.i_setup(0x68, 0, None)
    assert lib.i_mpu_read_without_begin() == 0
    assert lib.i_bno_begin() == 0                                     # BNO08x placeholder never claims to work



