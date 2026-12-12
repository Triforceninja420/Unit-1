"""Feetech STS frames (sts_bus.h) and the 73-ID servo map (servo_map.h) checked against docs/electrical/pinout.md."""
import ctypes as C
import math
import re

import pytest

from driver_support import *  # noqa: F401,F403



@pytest.fixture(scope="module")
def lib(tmp_path_factory):
    L = build(tmp_path_factory, "harness_sts_map.cpp")
    for n in ("s_ping", "s_ping_answer", "s_torque", "s_goal", "s_sync_goals", "m_count", "m_info", "m_leg_id", "m_servo_count"):
        getattr(L, n).restype = C.c_int
    return L

# ---------------------------------------------------------------- STS
def test_sts_frames_match_the_feetech_format(lib):
    b = buf()
    n = lib.s_ping(b, 1)
    assert frame(b, n) == bytes([0xFF, 0xFF, 0x01, 0x02, 0x01, 0xFB])           # the published PING example for ID 1
    n = lib.s_torque(b, 3, 1)
    assert frame(b, n) == bytes([0xFF, 0xFF, 3, 4, 0x03, 0x28, 1]) + bytes([checksum([3, 4, 3, 0x28, 1])])   # torque switch 0x28
    n = lib.s_goal(b, 5, 2048, 800, 50)
    body = [5, 10, 0x03, 0x29, 50, 0x00, 0x08, 0, 0, 800 & 0xFF, 800 >> 8]       # ACC, pos LE, time 0, speed LE at 0x29
    assert frame(b, n) == bytes([0xFF, 0xFF] + body + [checksum(body)])
    n = lib.s_goal(b, 5, 9999, 1, 0)                                            # counts clamp to 4095
    assert frame(b, n)[7:9] == bytes([0xFF, 0x0F])


def test_sts_sync_goals_and_ping_answer(lib):
    ids = (C.c_uint8 * 2)(5, 6)
    cnt = (C.c_uint16 * 2)(2048, 1000)
    b = buf()
    n = lib.s_sync_goals(b, 256, ids, cnt, 2, 300, 20)
    blk = lambda c: [20, c & 0xFF, c >> 8, 0, 0, 300 & 0xFF, 300 >> 8]
    body = [0xFE, (7 + 1) * 2 + 4, 0x83, 0x29, 7, 5] + blk(2048) + [6] + blk(1000)
    assert frame(b, n) == bytes([0xFF, 0xFF] + body + [checksum(body)])
    assert lib.s_sync_goals(b, 10, ids, cnt, 2, 300, 20) == 0                    # does not fit the buffer
    assert lib.s_sync_goals(b, 256, ids, cnt, 33, 300, 20) == 0                  # more than 32 servos
    err = C.c_int(-1)
    ans = (C.c_uint8 * 6)(0xFF, 0xFF, 7, 2, 0x04, checksum([7, 2, 4]))
    assert lib.s_ping_answer(ans, 6, 7, C.byref(err)) == 1 and err.value == 4       # temperature flag
    assert lib.s_ping_answer(ans, 6, 8, C.byref(err)) == 0                        # wrong ID
    ans[5] ^= 1
    assert lib.s_ping_answer(ans, 6, 7, C.byref(err)) == 0                        # bad checksum
    assert lib.s_ping_answer(ans, 5, 7, C.byref(err)) == 0                        # short


# ---------------------------------------------------------------- servo map
def pinout_rows():
    rows = {}
    for line in read("docs/electrical/pinout.md").splitlines():
        m = re.match(r"\|\s*([\d,\u2013 ]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*(Dynamixel|STS A|STS B|CAN)\s*\|", line)
        if m:
            ids = []
            for part in m.group(1).split(","):
                lo_hi = re.findall(r"\d+", part)
                ids += list(range(int(lo_hi[0]), int(lo_hi[-1]) + 1))     # "13–17" is a range
            for i in ids:
                rows[i] = (m.group(2), m.group(3), m.group(4))
    return rows


def test_servo_map_counts_unique_and_pinout(lib):
    lines = enum_of("firmware/include/servo_map.h", "Line")
    models = enum_of("firmware/include/servo_map.h", "Model")
    assert lib.m_servo_count() == 73
    assert [lib.m_count(lines[k]) for k in ("LINE_DXL", "LINE_STS_A", "LINE_STS_B", "LINE_CAN")] == [10, 14, 45, 4]   # hip pitch IDs 3 and 9 moved to CAN (AK45-10, 2026-12-11 9:59 PM PT)
    rows = pinout_rows()
    assert sorted(rows) == list(range(1, 74))
    want_line = {"Dynamixel": "LINE_DXL", "STS A": "LINE_STS_A", "STS B": "LINE_STS_B", "CAN": "LINE_CAN"}
    want_model = {"CubeMars AK45-10 (CAN, not a Dynamixel)": "MODEL_AK45", "MX-64AT": "MODEL_MX64", "XM540-W270-T": "MODEL_XM540", "XM430-W350-T": "MODEL_XM430", "STS3250": "MODEL_STS3250",
                  "STS3215": "MODEL_STS3215", "STS3032": "MODEL_STS3032"}
    out = (C.c_int * 5)()
    for i in range(1, 74):
        assert lib.m_info(i, out) == 1
        name, model, line = rows[i]
        assert out[0] == lines[want_line[line]], (i, name)
        assert out[1] == models[want_model[model]], (i, name, model)
    assert lib.m_info(0, out) == 0 and lib.m_info(74, out) == 0


def test_servo_map_leg_ids_and_sides(lib):
    joints = enum_of("firmware/include/servo_map.h", "Joint")
    sides = enum_of("firmware/include/servo_map.h", "Side")
    for side, base in (("SIDE_LEFT", 1), ("SIDE_RIGHT", 7)):
        got = [lib.m_leg_id(sides[side], joints[j]) for j in ("JOINT_HIP_YAW", "JOINT_HIP_ROLL", "JOINT_HIP_PITCH", "JOINT_KNEE", "JOINT_ANKLE_PITCH", "JOINT_ANKLE_ROLL")]
        assert got == [base, base + 1, base + 2, base + 3, base + 4, base + 5], side
        out = (C.c_int * 5)()
        for i in got:
            lib.m_info(i, out)
            assert out[3] == sides[side]
    # the numbering of the V0.8 firmware: LEFT_LEG / RIGHT_LEG in config.h
    cfg = read("firmware/include/config.h")
    assert re.search(r"LEFT_LEG\s*=\s*\{1,\s*2,\s*3,\s*4,\s*5,\s*6\}", cfg) and re.search(r"RIGHT_LEG\s*=\s*\{7,\s*8,\s*9,\s*10,\s*11,\s*12\}", cfg)





def test_hip_pitch_ak45_on_can_and_config_ids_match():
    """Hip pitch IDs 3 and 9 are AK45-10 on CAN (Jade's delegated pick, Craig delegated 2026-12-11 9:59 PM PT); the CAN IDs in
    hip_pitch_ak45_config.h equal those servo IDs and do not collide with the knee CAN IDs."""
    rows = pinout_rows()
    assert rows[3] == ("Left hip pitch", "CubeMars AK45-10 (CAN, not a Dynamixel)", "CAN")
    assert rows[9] == ("Right hip pitch", "CubeMars AK45-10 (CAN, not a Dynamixel)", "CAN")
    cfg = read("firmware/include/hip_pitch_ak45_config.h")
    knee = read("firmware/include/knee_ak45_config.h")
    ids = {k: int(re.search(k + r"\s*=\s*(\d+);", cfg).group(1)) for k in ("CAN_ID_LEFT", "CAN_ID_RIGHT")}
    kids = {int(re.search(k + r"\s*=\s*(\d+);", knee).group(1)) for k in ("CAN_ID_LEFT", "CAN_ID_RIGHT")}
    assert ids == {"CAN_ID_LEFT": 3, "CAN_ID_RIGHT": 9} and not (set(ids.values()) & kids)
    smap = read("firmware/include/servo_map.h")
    assert "{3, LINE_CAN, MODEL_AK45, JOINT_HIP_PITCH, SIDE_LEFT, 0}" in smap and "{9, LINE_CAN, MODEL_AK45, JOINT_HIP_PITCH, SIDE_RIGHT, 0}" in smap
    main = read("firmware/src/main.cpp")
    assert "sendBusServoPosition(Serial1, LEFT_LEG.hip_pitch" not in main and "sendBusServoPosition(Serial1, RIGHT_LEG.hip_pitch" not in main
