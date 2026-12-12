"""Joint soft limits, coupled limits, mirroring and the approach zone (joint_limits.*) against docs/mechanical/JOINT_STOPS.md."""
import ctypes as C
import math
import re

import pytest

from driver_support import *  # noqa: F401,F403



@pytest.fixture(scope="module")
def lib(tmp_path_factory):
    L = build(tmp_path_factory, "harness_limits.cpp", ("joint_limits.cpp",))
    L.l_clamp.restype = L.l_approach.restype = L.l_soft.restype = L.l_coupled.restype = C.c_float
    i, f, p = C.c_int, C.c_float, C.c_void_p
    L.l_clamp.argtypes = [i, i, i, f, i, p]
    L.l_approach.argtypes = [i, i, i, f, f, i]
    L.l_range.argtypes = [i, i, i, i, p]
    L.l_yaw_in.restype = L.l_yaw_out.restype = L.l_yaw_clamp.restype = C.c_float
    L.l_yaw_in.argtypes = L.l_yaw_out.argtypes = [i, f]
    L.l_yaw_range.argtypes = [i, i, f, p]
    L.l_yaw_clamp.argtypes = [i, i, f, f, p]
    return L

# ---------------------------------------------------------------- joint limits
def doc_block():
    doc = read("docs/mechanical/JOINT_STOPS.md")
    blk = doc.split("<!-- JOINT_STOPS:END -->")[0].split("```cpp")[-1]
    return {m[0][5:-4]: [[float(x) for x in re.findall(r"-?\d+\.?\d*", p)] for p in re.findall(r"\{[^{}]+\}", m[1][1:-1])]
            for m in re.findall(r"constexpr float (SOFT_\w+_DEG)\[6\]\[2\] = (\{.*\});", blk)}


def doc_row(label):
    for line in read("docs/mechanical/JOINT_STOPS.md").splitlines():
        if line.startswith("| " + label):
            return [float(x.split("/")[1]) if "/" in x else float(x) for x in [c.strip() for c in line.strip("|").split("|")[1:]]]
    raise AssertionError(label)


LJ = enum_of("firmware/include/joint_limits.h", "LimJoint")


def test_soft_limits_equal_the_generated_doc_block(lib):
    d = doc_block()
    assert len(d) == 12
    for name, per_size in d.items():
        j = LJ["LJ_" + name]
        for s in range(6):
            assert (lib.l_soft(j, s, 0), lib.l_soft(j, s, 1)) == tuple(per_size[s]), (name, SIZES[s])
    consts = read("docs/mechanical/JOINT_STOPS.md")
    assert "SOFT_APPROACH_ZONE_DEG = 10.0f" in consts and "SOFT_APPROACH_SPEED_FRAC = 0.30f" in consts
    hdr = read("firmware/include/joint_limits.h")
    assert "APPROACH_ZONE_DEG = 10.0f" in hdr and "APPROACH_SPEED_FRAC = 0.30f" in hdr


def test_coupled_limits_equal_section_3_2_skin_column(lib):
    hip = doc_row("Hip adduction vs the other")
    sh = doc_row("Shoulder: minimum abduction to clear it")
    for s in range(6):
        assert lib.l_coupled(0, s) == pytest.approx(hip[s]), SIZES[s]
        assert lib.l_coupled(1, s) == pytest.approx(sh[s]), SIZES[s]


def rng(lib, size, name, side, coupled):
    o = (C.c_float * 2)()
    lib.l_range(size, LJ["LJ_" + name], side, coupled, o)
    return (o[0], o[1])


def test_mirroring_and_coupled_ranges(lib):
    LEFT, RIGHT = 0, 1
    assert rng(lib, 0, "SHOULDER_ROLL", LEFT, 0) == (-40.0, 180.0)
    assert rng(lib, 0, "SHOULDER_ROLL", RIGHT, 0) == (-180.0, 40.0)              # roll mirrors
    assert rng(lib, 0, "SHOULDER_ROLL", LEFT, 1) == (0.0, 180.0)                 # min abduction, skin column (0 since the shoulder pivots moved out)
    assert rng(lib, 0, "SHOULDER_ROLL", RIGHT, 1) == (-180.0, -0.0)
    assert rng(lib, 0, "HIP_ROLL", LEFT, 1) == (-9.0, 45.0)                      # AK45 knee blocks: other-leg limit 9.0 skin-on at S
    assert rng(lib, 0, "HIP_ROLL", RIGHT, 1) == (-45.0, 9.0)
    assert rng(lib, 2, "SHOULDER_PITCH", RIGHT, 1) == rng(lib, 2, "SHOULDER_PITCH", LEFT, 1) == (-180.0, 60.0)   # pitch does not mirror
    assert rng(lib, 0, "WRIST_DEV", RIGHT, 0) == (-20.0, 30.0)                   # deviation mirrors
    assert rng(lib, 5, "NECK_TILT", LEFT, 1) == (-45.0, 45.0)                    # HD neck 45 since the neck rise
    assert rng(lib, 0, "COUNT", LEFT, 1) == (0.0, 0.0)                           # out-of-range joint index: empty range, never a read past the table
    o = (C.c_float * 2)()
    lib.l_range(9, LJ["LJ_ELBOW"], LEFT, 1, o)
    assert (o[0], o[1]) == (0.0, 0.0)                                            # out-of-range size index
    for s in range(6):                                                           # coupled never widens a range
        for name in LJ:
            if name == "LJ_COUNT":                                                   # the enum's size sentinel, not a joint
                continue
            n = name[3:]
            a, b = rng(lib, s, n, LEFT, 0), rng(lib, s, n, LEFT, 1)
            assert b[0] >= a[0] and b[1] <= a[1]


def test_clamp_and_approach_zone(lib):
    c = C.c_int()
    ELBOW = LJ["LJ_ELBOW"]
    assert lib.l_clamp(0, ELBOW, 0, -170.0, 1, C.byref(c)) == -150.0 and c.value == 1
    assert lib.l_clamp(0, ELBOW, 0, -90.0, 1, C.byref(c)) == -90.0 and c.value == 0
    assert lib.l_clamp(0, ELBOW, 0, 12.0, 1, C.byref(c)) == 0.0 and c.value == 1
    v = lib.l_clamp(0, LJ["LJ_SHOULDER_ROLL"], 0, float("nan"), 1, C.byref(c))
    assert 0.0 <= v <= 180.0                                                     # NaN never lands outside the range
    assert lib.l_approach(0, ELBOW, 0, -145.0, -160.0, 1) == pytest.approx(0.30)  # heading for the -150 limit, 5 deg away
    assert lib.l_approach(0, ELBOW, 0, -140.0, -160.0, 1) == pytest.approx(0.30)  # exactly 10 deg away is in the zone
    assert lib.l_approach(0, ELBOW, 0, -139.0, -160.0, 1) == 1.0
    assert lib.l_approach(0, ELBOW, 0, -145.0, -100.0, 1) == 1.0                  # moving away from the limit
    assert lib.l_approach(0, ELBOW, 0, -5.0, 0.0, 1) == pytest.approx(0.30)       # upper limit 0
    assert lib.l_approach(0, ELBOW, 0, -60.0, -60.0, 1) == 1.0                    # no motion





# ---------------------------------------------------------------- hip-yaw band table (OPEN_FLAGS E113, Jade's delegated pick 2026-12-11)
def header_yaw_table(name):
    hdr = read("firmware/include/joint_limits.h")
    blk = hdr[hdr.index("static const float " + name):]
    blk = blk[:blk.index("};")]
    return [[float(x) for x in re.findall(r"-?\d+\.\d+", row)] for row in re.findall(r"\{([^{}]+)\}", blk)]


def yaw_range(lib, size, side, pitch):
    o = (C.c_float * 2)()
    lib.l_yaw_range(size, side, pitch, o)
    return (o[0], o[1])


def test_hip_yaw_band_lookup_matches_the_header_rows(lib):
    tin, tout = header_yaw_table("HIP_YAW_TOE_IN_DEG"), header_yaw_table("HIP_YAW_TOE_OUT_DEG")
    assert len(tin) == len(tout) == 6 and all(len(r) == 54 for r in tin + tout)
    for s in range(6):
        for k in range(54):
            lo_edge = -105.0 + 2.5 * k
            for p in (lo_edge, lo_edge + 1.25, lo_edge + 2.49):
                assert lib.l_yaw_in(s, p) == pytest.approx(tin[s][k]) and lib.l_yaw_out(s, p) == pytest.approx(tout[s][k]), (SIZES[s], p)
        assert lib.l_yaw_in(s, -150.0) == pytest.approx(tin[s][0]) and lib.l_yaw_in(s, 60.0) == pytest.approx(tin[s][-1])   # clamped to the table
        assert lib.l_yaw_in(s, math.nan) == pytest.approx(min(tin[s])) and lib.l_yaw_out(s, math.nan) == pytest.approx(min(tout[s]))
    assert lib.l_yaw_in(9, -30.0) == 0.0 and lib.l_yaw_out(-1, -30.0) == 0.0                        # bad size index: no motion


def test_hip_yaw_range_mirrors_and_stays_inside_the_soft_range(lib):
    LEFT, RIGHT = 0, 1
    for s in range(6):
        for p in (-103.0, -60.0, -30.0, -10.0, -1.0, 0.0, 10.0, 30.0):
            lo, hi = yaw_range(lib, s, LEFT, p)
            assert lo == pytest.approx(-lib.l_yaw_in(s, p)) and hi == pytest.approx(lib.l_yaw_out(s, p))
            assert -45.0 <= lo < 0.0 < hi <= 45.0
            assert yaw_range(lib, s, RIGHT, p) == (pytest.approx(-hi), pytest.approx(-lo))
    assert yaw_range(lib, 0, LEFT, -30.0) == (pytest.approx(-8.0), pytest.approx(45.0))           # S, 30 deg flexion: 8.0 deg toe-in (E113 skin)
    assert yaw_range(lib, 0, LEFT, 0.0) == (pytest.approx(-45.0), pytest.approx(36.25))           # S standing: the extension band limits toe-out
    assert yaw_range(lib, 9, LEFT, 0.0) == (0.0, 0.0)


def test_clamp_hip_yaw(lib):
    c = C.c_int(0)
    assert lib.l_yaw_clamp(0, 0, -30.0, -20.0, C.byref(c)) == pytest.approx(-8.0) and c.value == 1        # left toe-in clamped
    assert lib.l_yaw_clamp(0, 1, -30.0, 20.0, C.byref(c)) == pytest.approx(8.0) and c.value == 1          # right toe-in is positive
    assert lib.l_yaw_clamp(0, 0, -30.0, 30.0, C.byref(c)) == pytest.approx(30.0) and c.value == 0         # toe-out with the hip flexed is free
    assert lib.l_yaw_clamp(0, 0, -30.0, math.nan, C.byref(c)) == 0.0 and c.value == 1                     # NaN goal goes to 0
    assert lib.l_yaw_clamp(0, 0, math.nan, -6.0, C.byref(c)) == pytest.approx(-4.75) and c.value == 1     # NaN pitch: smallest band
