"""Hand module (basic grips, stop-on-contact torque cap, human-like finger motion).

The firmware sources firmware/src/hand.cpp and firmware/src/hand_bus_sts.cpp are compiled together
with test/firmware/hand_harness.cpp into a shared library (C++11, -Wall -Wextra -Werror) and driven through
ctypes, so the tests exercise the real firmware code: trajectory and synergy math, STS frames, the
contact detector, the grip state machine and the controller, on a simulated servo bus.
Set HAND_CXX to a C++ compiler command if g++, clang++ and c++ are all missing; in CI the compiler
is required (the test fails instead of skipping).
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
    out = str(tmp_path_factory.mktemp("hand") / "libhand.so")
    cmd = _compiler() + ["-std=c++11", "-O1", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC",
                         "-I", os.path.join(FW, "include"), "-I", os.path.join(ROOT, "test", "firmware", "arduino_stub"),
                         os.path.join(ROOT, "test", "firmware", "hand_harness.cpp"),
                         os.path.join(FW, "src", "hand.cpp"), os.path.join(FW, "src", "hand_bus_sts.cpp"),
                         "-o", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    L = C.CDLL(out)
    f, i, u8p = C.c_float, C.c_int, C.POINTER(C.c_uint8)
    sig = {
        "h_minjerk": (f, [f]), "h_quintic": (None, [f, f, f, f, f, f, C.POINTER(f)]),
        "h_duration": (f, [f, f, f]), "h_delay": (f, [i, i, i]), "h_rom_max": (f, [i]), "h_design_k": (f, [i]),
        "h_rest": (f, [i]), "h_const": (f, [i]), "h_grip_target": (f, [i, i]), "h_grip_ok": (i, [i, i]),
        "h_build_write": (i, [u8p, C.c_uint8, C.c_uint8, u8p, C.c_uint8]),
        "h_build_read": (i, [u8p, C.c_uint8, C.c_uint8, C.c_uint8]),
        "h_build_sync": (i, [u8p, i, C.c_uint8, C.c_uint8, u8p, u8p, C.c_uint8]),
        "h_parse": (i, [u8p, i, C.c_uint8, C.c_uint8, u8p, u8p]),
        "h_decode_load": (i, [i]), "h_decode_mag15": (i, [i]),
        "h_contact_first": (i, [C.POINTER(C.c_uint16), C.POINTER(C.c_uint16), i]),
        "stub_reset": (None, []), "stub_push_rx": (None, [u8p, i]), "stub_tx_len": (i, []),
        "stub_tx_copy": (None, [u8p]), "stub_dir_level": (i, []), "stub_tx_clear": (None, []),
        "stub_write_goals": (i, [u8p, C.POINTER(C.c_uint16), i, i, i]),
        "stub_write_torque": (i, [i, i]), "stub_write_enable": (i, [i, i]), "stub_read_fb": (i, [C.POINTER(i), ]) if False else (i, [i, C.POINTER(i)]),
        "sim_init": (None, [i, i]), "sim_set_calibration_extras": (None, [i, i]), "sim_set_sheath_bend": (None, [f]),
        "sim_set_torque_cap": (None, [i, i]), "sim_set_block": (None, [i, i]), "sim_set_temp": (None, [i, i]),
        "sim_set_volt": (None, [i, i]), "sim_set_status": (None, [i, i]), "sim_set_fail": (None, [i, i]),
        "sim_set_pos": (None, [i, f]), "sim_enable": (i, []), "sim_disable": (None, []), "sim_grip": (i, [i, f]),
        "sim_clear_faults": (i, []), "sim_run_ms": (None, [i]), "sim_state": (i, []), "sim_joint_state": (i, [i]),
        "sim_contact_mask": (i, []), "sim_digits": (i, []), "sim_fault_mask": (i, []), "sim_fault_bits": (i, [i]),
        "sim_cmd_deg": (f, [i]), "sim_cmd_counts": (i, [i]), "sim_pos": (f, [i]), "sim_goal": (i, [i]),
        "sim_torque_limit": (i, [i]), "sim_torque_on": (i, [i]), "sim_max_torque_written": (i, [i]),
        "sim_speed_units": (i, []), "sim_plan_s": (f, []), "sim_hist_n": (i, []), "sim_hist": (f, [i, i]),
    }
    for name, (res, args) in sig.items():
        fn = getattr(L, name)
        fn.restype, fn.argtypes = res, args
    return L


def buf(data):
    return (C.c_uint8 * len(data))(*data)


# state / grip enums (match firmware/include/hand.h and hand_grip.h)
DISABLED, IDLE, CLOSING, HOLDING, CLOSED_EMPTY, OPENING, FAULT = range(7)
FREE, CONTACT, JFAULT = range(3)
OPEN, REST, POWER, PINCH, HOOK = range(5)
INDEX, MIDDLE, RING, LITTLE, THUMB = range(5)


def jidx(d, j):
    return d * 3 + j


# ---------------------------------------------------------------------------------- trajectory math
def quintic(lib, p0, v0, a0, p1, T, t):
    out = (C.c_float * 3)()
    lib.h_quintic(p0, v0, a0, p1, T, t, out)
    return tuple(out)


def test_minimum_jerk_profile_shape(lib):
    assert lib.h_minjerk(0.0) == 0.0 and lib.h_minjerk(1.0) == pytest.approx(1.0)
    assert lib.h_minjerk(0.5) == pytest.approx(0.5)
    assert lib.h_minjerk(-1.0) == 0.0 and lib.h_minjerk(2.0) == pytest.approx(1.0)
    vals = [lib.h_minjerk(i / 100) for i in range(101)]
    assert all(b >= a for a, b in zip(vals, vals[1:]))
    for t in (0.1, 0.3, 0.45):                                   # point symmetry about the midpoint
        assert lib.h_minjerk(t) + lib.h_minjerk(1 - t) == pytest.approx(1.0, abs=1e-5)


def test_quintic_rest_to_rest_matches_closed_form(lib):
    d, T = 90.0, 0.5
    p, v, a = quintic(lib, 0, 0, 0, d, T, 0)
    assert (p, v, a) == (0, 0, 0)
    p, v, a = quintic(lib, 0, 0, 0, d, T, T)
    assert p == pytest.approx(d, abs=1e-3) and abs(v) < 1e-2 and abs(a) < 1e-1
    vs = [quintic(lib, 0, 0, 0, d, T, T * i / 1000)[1] for i in range(1001)]
    accs = [quintic(lib, 0, 0, 0, d, T, T * i / 1000)[2] for i in range(1001)]
    assert max(vs) == pytest.approx(1.875 * d / T, rel=1e-3)     # peak speed 1.875 d / T
    assert max(accs) == pytest.approx(5.7735 * d / T**2, rel=2e-3)
    # jerk at t = 0 is 60 d / T^3 (6 c3)
    dt = 1e-3
    j0 = (quintic(lib, 0, 0, 0, d, T, dt)[2] - quintic(lib, 0, 0, 0, d, T, 0)[2]) / dt
    assert j0 == pytest.approx(60 * d / T**3, rel=0.02)


def test_quintic_keeps_state_continuous_on_retarget(lib):
    # moving joint: position, speed and acceleration at t = 0 equal the start state, ends at rest
    p0, v0, a0, p1, T = 20.0, 80.0, -150.0, 60.0, 0.4
    p, v, a = quintic(lib, p0, v0, a0, p1, T, 0.0)
    assert (p, v, a) == (pytest.approx(p0), pytest.approx(v0), pytest.approx(a0))
    p, v, a = quintic(lib, p0, v0, a0, p1, T, T)
    assert p == pytest.approx(p1, abs=1e-2) and abs(v) < 0.5 and abs(a) < 5.0


def test_duration_respects_speed_limit(lib):
    vmax = 300.0
    for dist, window in ((60.0, 1.0), (60.0, 0.8), (10.0, 0.5), (-45.0, 0.9)):
        T = lib.h_duration(dist, vmax, window)
        peak = max(abs(quintic(lib, 0, 0, 0, dist, T * window, t * T * window / 500)[1]) for t in range(501))
        assert abs(peak) == pytest.approx(vmax, rel=2e-3)
    assert lib.h_duration(10, 0, 1.0) > 1e6                      # no speed limit set: refuse, do not divide by zero


# ---------------------------------------------------------------------------------- synergy timing
def test_closing_order_is_proximal_pip_first_then_mcp_dip(lib):
    for d in range(4):
        pip, mcp, dip = (lib.h_delay(d, k, 1) for k in (1, 0, 2))
        assert pip < mcp and pip < dip                           # PIP leads in flexion (Li et al. 2023)


def test_opening_order_is_mcp_dip_first_then_pip(lib):
    for d in range(4):
        pip, mcp, dip = (lib.h_delay(d, k, 0) for k in (1, 0, 2))
        assert mcp < pip and dip < pip                           # DIP and MCP lead in extension


def test_finger_stagger_thumb_first_little_last(lib):
    cl = [lib.h_delay(d, 1, 1) for d in range(4)]                # PIP of each finger, closing
    assert lib.h_delay(THUMB, 0, 1) < min(cl)
    assert cl[LITTLE] == max(cl) and cl[LITTLE] > cl[INDEX]
    assert cl[INDEX] == pytest.approx(cl[MIDDLE]) == pytest.approx(cl[RING])      # long fingers move together
    assert lib.h_delay(THUMB, 1, 1) < lib.h_delay(THUMB, 2, 1)                   # thumb MCP before IP in flexion
    assert lib.h_delay(THUMB, 2, 0) < lib.h_delay(THUMB, 1, 0) < lib.h_delay(THUMB, 0, 0)  # IP, MCP, CMC when opening
    assert lib.h_delay(THUMB, 0, 0) < lib.h_delay(INDEX, 0, 0) or lib.h_delay(THUMB, 2, 0) == 0.0


def test_delays_leave_a_window_for_every_joint(lib):
    for d in range(5):
        for j in range(3):
            for c in (0, 1):
                assert 0.0 <= lib.h_delay(d, j, c) <= 0.9


def test_rest_curl_is_the_published_resting_posture_clamped_to_rom(lib):
    # Lee and Jung 2014, Tables 3 to 7 (means over all postures)
    published = [28, 30, 11, 33, 32, 12, 25, 36, 10, 31, 39, 13, 47, 39, 11]
    assert [round(lib.h_rest(j)) for j in range(15)] == published
    rest = [lib.h_grip_target(REST, j) for j in range(15)]
    for j in range(15):
        assert 0.0 <= rest[j] <= lib.h_rom_max(j)
        assert rest[j] == min(published[j], lib.h_rom_max(j))
    assert rest[jidx(THUMB, 0)] == 15.0                          # CMC clamp: 47 deg > the 15 deg CMC range


# ---------------------------------------------------------------------------------- repo cross-checks
def test_joint_ranges_match_the_cad(lib):
    scad = read("cad/finger_joint.scad")
    g = lambda n: float(re.search(rf"{n}\s*=\s*([\d.]+);", scad).group(1))
    exp = [g("finger_mcp_flex"), g("finger_pip_flex"), g("finger_dip_flex")] * 4 + \
          [g("thumb_cmc_flex"), g("thumb_mcp_flex"), g("thumb_ip_flex")]
    assert [lib.h_rom_max(j) for j in range(15)] == exp


def test_design_spool_ratios_follow_sim_results_and_the_spool_radius(lib):
    sim = read("docs/sim/SIM_RESULTS.md")
    row = lambda name: re.search(rf"^\| {name} \| ([\d.]+) \| ([\d.]+) \| ([\d.-]+) \| ([\d.-]+) \|", sim, re.M)
    radius = 5.0
    for name, j, use in (("Finger MCP", 0, 3), ("Finger PIP", 1, 3), ("Finger DIP", 2, 3),
                         ("Thumb MCP", jidx(THUMB, 1), 3), ("Thumb IP", jidx(THUMB, 2), 3)):
        m = row(name)
        rom, dl = float(m.group(1)), float(m.group(use + 0 if use < 3 else 3))
        assert lib.h_design_k(j) == pytest.approx(math.degrees(dl / radius) / rom, abs=2e-4), name
    m = row("Thumb CMC")                                          # flexor shows -0.05 mm: the extensor line sets the ratio
    assert float(m.group(4)) == 1.31
    assert lib.h_design_k(jidx(THUMB, 0)) == pytest.approx(math.degrees(1.31 / radius) / float(m.group(1)), abs=2e-4)
    assert "5 mm radius" in read("docs/overview/SCALE.md")


def test_servo_ids_match_the_pinout():
    pin = read("docs/electrical/pinout.md")
    assert "| 23–37 | Left hand" in pin and "| 38–52 | Right hand" in pin
    cfg = read("firmware/include/hand_config.h")
    assert "LEFT_FIRST_ID  = 23" in cfg and "RIGHT_FIRST_ID = 38" in cfg
    assert "PIN_STS_B_TX  = 4" in cfg and "PIN_STS_B_RX  = 6" in cfg and "PIN_STS_B_DIR = 7" in cfg


def test_constants_follow_the_spec_sheet(lib):
    assert lib.h_const(0) == pytest.approx(60 / 0.09, rel=1e-5)  # 0.09 s per 60 deg at 6 V
    assert lib.h_const(1) == pytest.approx(0.5 * 60 / 0.09, rel=1e-5)
    assert lib.h_const(2) == 333                                  # rated 1.5 / stall 4.5 kg.cm
    assert lib.h_const(5) == pytest.approx(360 / 4096)
    assert lib.h_const(6) == pytest.approx(0.732 * 6)
    assert lib.h_const(4) < lib.h_const(2) < lib.h_const(3) < 1000


# ---------------------------------------------------------------------------------- STS frames
def chk(body):
    return (~sum(body)) & 0xFF


def test_write_frame_matches_the_existing_firmware_packet(lib):
    out = (C.c_uint8 * 40)()
    d = buf([0x00, 0x08, 0x0A, 0x00])                             # position 0x0800, time 10 ms (main.cpp sendBusServoPosition)
    n = lib.h_build_write(out, 5, 0x2A, d, 4)
    exp = [0xFF, 0xFF, 5, 7, 3, 0x2A, 0x00, 0x08, 0x0A, 0x00]
    exp.append(chk(exp[2:]))
    assert list(out[:n]) == exp and n == 11


def test_read_and_sync_write_frames(lib):
    out = (C.c_uint8 * 200)()
    n = lib.h_build_read(out, 23, 0x38, 11)
    exp = [0xFF, 0xFF, 23, 4, 2, 0x38, 11]
    assert list(out[:n]) == exp + [chk(exp[2:])]
    ids = buf([23, 24, 25])
    data = buf([0, 0x00, 0x08, 0, 0, 76, 0] + [0, 0x10, 0x08, 0, 0, 76, 0] + [0, 0x20, 0x08, 0, 0, 76, 0])
    n = lib.h_build_sync(out, 200, 0x29, 7, ids, data, 3)
    frame = list(out[:n])
    assert frame[:7] == [0xFF, 0xFF, 0xFE, (7 + 1) * 3 + 4, 0x83, 0x29, 7]
    assert n == 4 + frame[3] and frame[7] == 23 and frame[7 + 8] == 24 and frame[7 + 16] == 25
    assert frame[-1] == chk(frame[2:-1])
    assert lib.h_build_sync(out, 20, 0x29, 7, ids, data, 3) == 0  # too small a buffer is refused
    ids15 = buf(list(range(23, 38)))
    big = buf([0] * (15 * 7))
    assert lib.h_build_sync(out, 200, 0x29, 7, ids15, big, 15) == 4 + 8 * 15 + 4   # 128-byte frame, 1.3 ms at 1 Mbps


def test_status_parse_accepts_good_and_rejects_bad_frames(lib):
    body = [23, 4, 0, 0x34, 0x12]                                  # ID, LEN = 2 data + 2, ERR, data
    good = [0xFF, 0xFF] + body + [chk(body)]
    err, data = (C.c_uint8 * 1)(), (C.c_uint8 * 2)()
    assert lib.h_parse(buf(good), len(good), 23, 2, err, data) == 1 and list(data) == [0x34, 0x12]
    bad = list(good); bad[-1] ^= 1
    assert lib.h_parse(buf(bad), len(bad), 23, 2, err, data) == 0
    assert lib.h_parse(buf(good), len(good), 24, 2, err, data) == 0     # wrong servo
    assert lib.h_parse(buf(good), len(good) - 1, 23, 2, err, data) == 0  # short
    assert lib.h_parse(buf(good), len(good), 23, 3, err, data) == 0     # wrong length


def test_feedback_decoding(lib):
    assert lib.h_decode_load(300) == 300 and lib.h_decode_load(0x400 | 300) == -300
    assert lib.h_decode_load(0xF800 | 5) == 5                       # bits above 10 ignored
    assert lib.h_decode_mag15(1234) == 1234 and lib.h_decode_mag15(0x8000 | 77) == -77


# ---------------------------------------------------------------------------------- grips and contact
def test_grip_targets(lib):
    for g in range(5):
        for j in range(15):
            assert 0.0 <= lib.h_grip_target(g, j) <= lib.h_rom_max(j)
    assert all(lib.h_grip_target(OPEN, j) == 0 for j in range(15))
    assert all(lib.h_grip_target(POWER, j) == lib.h_rom_max(j) for j in range(15))
    for d in range(4):
        assert lib.h_grip_target(HOOK, jidx(d, 0)) == 0                       # MCP stays open
        assert lib.h_grip_target(HOOK, jidx(d, 1)) == lib.h_rom_max(jidx(d, 1))
        assert lib.h_grip_target(HOOK, jidx(d, 2)) == lib.h_rom_max(jidx(d, 2))
    assert all(lib.h_grip_target(HOOK, jidx(THUMB, k)) == 0 for k in range(3))
    for k in range(3):
        assert lib.h_grip_target(PINCH, jidx(THUMB, k)) == lib.h_rom_max(jidx(THUMB, k))
        assert lib.h_grip_target(PINCH, jidx(INDEX, k)) == lib.h_rom_max(jidx(INDEX, k))
        for d in (MIDDLE, RING, LITTLE):
            assert lib.h_grip_target(PINCH, jidx(d, k)) == lib.h_grip_target(REST, jidx(d, k))


def test_grasp_success_rules(lib):
    thumb, index, middle = 1 << THUMB, 1 << INDEX, 1 << MIDDLE
    assert not lib.h_grip_ok(POWER, 0) and not lib.h_grip_ok(POWER, index)
    assert lib.h_grip_ok(POWER, index | middle) and lib.h_grip_ok(POWER, thumb | index)
    assert lib.h_grip_ok(PINCH, thumb | index)
    assert not lib.h_grip_ok(PINCH, thumb | middle) and not lib.h_grip_ok(PINCH, index | middle)
    assert lib.h_grip_ok(HOOK, index | middle) and not lib.h_grip_ok(HOOK, index)


def contact_first(lib, load, err):
    n = len(load)
    return lib.h_contact_first((C.c_uint16 * n)(*load), (C.c_uint16 * n)(*err), n)


def test_contact_needs_load_and_lag_for_three_samples(lib):
    hi_l, hi_e, lo_l, lo_e = 300, 60, 100, 10                      # thresholds 266 permille and 40 counts
    assert contact_first(lib, [hi_l] * 5, [hi_e] * 5) == 2         # third consecutive sample
    assert contact_first(lib, [hi_l, hi_l, lo_l, hi_l, hi_l, lo_l], [hi_e] * 6) == -1   # debounce resets
    assert contact_first(lib, [hi_l] * 6, [lo_e] * 6) == -1        # load alone (a fast move) is not contact
    assert contact_first(lib, [lo_l] * 6, [hi_e] * 6) == -1        # lag alone (a slow servo) is not contact


# ---------------------------------------------------------------------------------- controller on the simulated bus
def sim(lib, valid=1, d=1, enable=True):
    lib.sim_init(valid, d)
    if enable:
        assert lib.sim_enable()
    return lib


def test_enable_requires_a_valid_calibration(lib):
    lib.sim_init(0, 1)
    assert lib.sim_enable() == 0 and lib.sim_state() == DISABLED
    assert lib.sim_grip(POWER, 0.0) == 0
    assert all(lib.sim_torque_on(j) == 0 for j in range(15))


def test_enable_fails_if_a_servo_does_not_answer(lib):
    lib.sim_init(1, 1)
    lib.sim_set_fail(7, 1)
    assert lib.sim_enable() == 0 and lib.sim_state() == DISABLED


def test_enable_holds_the_present_pose_without_a_jump(lib):
    sim(lib, enable=False)
    for j in range(15):
        lib.sim_set_pos(j, 2048 + 5 * j)
    assert lib.sim_enable() and lib.sim_state() == IDLE
    for j in range(15):
        assert abs(lib.sim_goal(j) - lib.sim_pos(j)) <= 1
        assert lib.sim_torque_on(j) == 1
        assert lib.sim_torque_limit(j) <= 333


def test_power_grip_in_free_air_closes_to_the_limits_and_reports_empty(lib):
    sim(lib)
    assert lib.sim_grip(POWER, 0.0)
    assert lib.sim_state() == CLOSING
    lib.sim_run_ms(2500)
    assert lib.sim_state() == CLOSED_EMPTY and lib.sim_contact_mask() == 0
    for j in range(15):
        assert lib.sim_cmd_deg(j) == pytest.approx(lib.h_rom_max(j), abs=0.01)
        assert lib.sim_joint_state(j) == FREE
        assert lib.sim_torque_limit(j) == 250                      # holds at the hold torque, not the closing cap


def test_stop_on_contact_freezes_the_finger_and_drops_to_hold_torque(lib):
    sim(lib)
    k = lib.h_design_k(jidx(INDEX, 1))
    block = 2048 + int(round(40 * k / (360 / 4096)))               # object at 40 deg of index PIP
    lib.sim_set_block(jidx(INDEX, 1), block)
    lib.sim_grip(POWER, 0.0)
    lib.sim_run_ms(2500)
    j = jidx(INDEX, 1)
    assert lib.sim_joint_state(j) == CONTACT
    assert lib.sim_pos(j) <= block + 1                             # the object stops it
    assert lib.sim_cmd_deg(j) < 45                                 # the command did not run on to the 100 deg limit
    assert lib.sim_goal(j) - lib.sim_pos(j) <= 30 + 3              # squeeze offset only: it is not stalling
    assert lib.sim_torque_limit(j) == 250                          # hold torque
    assert lib.sim_max_torque_written(j) <= 333                    # never above the cap
    assert lib.sim_joint_state(jidx(INDEX, 0)) == FREE             # other joints of the finger keep going
    assert lib.sim_cmd_deg(jidx(INDEX, 0)) == pytest.approx(90, abs=0.01)


def test_two_digit_contact_is_a_successful_power_grasp(lib):
    sim(lib)
    for d in (INDEX, THUMB):
        lib.sim_set_block(jidx(d, 1), 2048 + 300)
    lib.sim_grip(POWER, 0.0)
    lib.sim_run_ms(2500)
    assert lib.sim_state() == HOLDING
    assert lib.sim_digits() == (1 << INDEX) | (1 << THUMB)


def test_pinch_needs_thumb_and_index(lib):
    sim(lib)
    lib.sim_set_block(jidx(THUMB, 1), 2048 + 200)
    lib.sim_set_block(jidx(MIDDLE, 1), 2048 + 200)
    lib.sim_grip(PINCH, 0.0)
    lib.sim_run_ms(2500)
    assert lib.sim_state() == CLOSED_EMPTY                          # thumb and middle touched, index did not
    sim(lib)
    lib.sim_set_block(jidx(THUMB, 2), 2048 + 200)
    lib.sim_set_block(jidx(INDEX, 2), 2048 + 200)
    lib.sim_grip(PINCH, 0.0)
    lib.sim_run_ms(2500)
    assert lib.sim_state() == HOLDING


def first_move_ms(lib, j, thresh=1.0):
    for i in range(lib.sim_hist_n()):
        if lib.sim_hist(j, i) > thresh:
            return i * 10
    return None


def test_closing_is_staggered_pip_first_thumb_first_little_last(lib):
    sim(lib)
    lib.sim_grip(POWER, 0.0)
    lib.sim_run_ms(1500)
    t = lambda d, k: first_move_ms(lib, jidx(d, k))
    for d in range(4):
        assert t(d, 1) < t(d, 0) and t(d, 1) < t(d, 2)             # PIP starts before MCP and DIP
    assert t(THUMB, 1) < t(INDEX, 1) < t(LITTLE, 1)
    assert t(THUMB, 1) < t(THUMB, 2)
    # all joints still finish within the plan (no joint is left behind)
    lib.sim_run_ms(1500)
    assert all(lib.sim_cmd_deg(j) == pytest.approx(lib.h_rom_max(j), abs=0.01) for j in range(15))


def test_trajectories_are_smooth_and_within_the_speed_limit(lib):
    sim(lib)
    lib.sim_grip(POWER, 0.0)
    lib.sim_run_ms(1500)
    n = lib.sim_hist_n()
    dt = 0.01
    limit = lib.h_const(1)                                         # spool deg/s
    for j in range(15):
        h = [lib.sim_hist(j, i) for i in range(n)]
        v = [(b - a) / dt for a, b in zip(h, h[1:])]
        k = lib.h_design_k(j)
        assert max(abs(x) for x in v) * k <= limit * 1.01, j
        assert abs(v[0]) < 5 and abs(v[-1]) < 5                    # starts and ends at rest
        acc = [(b - a) / dt for a, b in zip(v, v[1:])]
        total = h[-1] - h[0]
        if total > 1:
            i0 = next(i for i, x in enumerate(h) if x > 0.001 * total)
            i1 = next(i for i, x in enumerate(h) if x > 0.999 * total)
            Tm = (i1 - i0) * dt
            jerk_bound = 60.0 * total / Tm**3 * dt * 1.6            # min-jerk peak jerk x one tick, with margin
            assert max(abs(b - a) for a, b in zip(acc, acc[1:])) < jerk_bound, j
        assert all(b >= a - 1e-4 for a, b in zip(h, h[1:])), j     # monotone closing


def test_speed_limit_lengthens_a_too_short_plan(lib):
    sim(lib)
    lib.sim_grip(POWER, 0.05)                                       # ask for 50 ms
    k = lib.h_design_k(jidx(INDEX, 1))
    need = 1.875 * k * 100.0 / lib.h_const(1)                      # PIP: 100 deg through the spool ratio
    assert lib.sim_plan_s() >= need * 0.99 > 0.1
    assert lib.sim_speed_units() * lib.h_const(6) <= lib.h_const(1) + lib.h_const(6)   # servo-side cap written too


def test_retargeting_mid_motion_does_not_jump(lib):
    sim(lib)
    lib.sim_grip(POWER, 0.0)
    lib.sim_run_ms(250)
    before = [lib.sim_cmd_deg(j) for j in range(15)]
    lib.sim_grip(OPEN, 0.0)
    lib.sim_run_ms(10)
    for j in range(15):
        assert abs(lib.sim_cmd_deg(j) - before[j]) < 6.0, j        # about one tick of travel at full speed
    lib.sim_run_ms(3000)
    assert lib.sim_state() == IDLE
    assert all(lib.sim_cmd_deg(j) == pytest.approx(0, abs=0.01) for j in range(15))


def test_release_from_a_grasp_clears_contact_and_restores_the_cap(lib):
    sim(lib)
    for d in (INDEX, MIDDLE):
        lib.sim_set_block(jidx(d, 1), 2048 + 300)
    lib.sim_grip(POWER, 0.0)
    lib.sim_run_ms(2500)
    assert lib.sim_state() == HOLDING
    lib.sim_set_block(jidx(INDEX, 1), -1)
    lib.sim_set_block(jidx(MIDDLE, 1), -1)
    lib.sim_grip(OPEN, 0.0)
    assert lib.sim_state() == OPENING and lib.sim_contact_mask() == 0
    lib.sim_run_ms(3000)
    assert lib.sim_state() == IDLE
    assert all(lib.sim_cmd_deg(j) == pytest.approx(0, abs=0.01) for j in range(15))


def test_rest_curl_command_reaches_the_published_posture(lib):
    sim(lib)
    lib.sim_grip(REST, 0.0)
    lib.sim_run_ms(2000)
    assert lib.sim_state() == IDLE
    for j in range(15):
        assert lib.sim_cmd_deg(j) == pytest.approx(lib.h_grip_target(REST, j), abs=0.01)


def test_hook_grip_leaves_the_mcp_and_thumb_open(lib):
    sim(lib)
    lib.sim_grip(HOOK, 0.0)
    lib.sim_run_ms(2500)
    for d in range(4):
        assert lib.sim_cmd_deg(jidx(d, 0)) == 0 and lib.sim_cmd_deg(jidx(d, 1)) == pytest.approx(100, abs=0.01)
    assert all(lib.sim_cmd_deg(jidx(THUMB, k)) == 0 for k in range(3))


def test_torque_cap_is_never_exceeded_and_cannot_be_raised_past_the_ceiling(lib):
    sim(lib)
    lib.sim_set_torque_cap(jidx(INDEX, 0), 900)
    lib.sim_grip(POWER, 0.0)
    lib.sim_run_ms(2500)
    assert lib.sim_max_torque_written(jidx(INDEX, 0)) <= 500
    for j in range(15):
        if j != jidx(INDEX, 0):
            assert lib.sim_max_torque_written(j) <= 333


def test_over_temperature_cuts_that_servo_only(lib):
    sim(lib)
    lib.sim_grip(POWER, 0.0)
    lib.sim_run_ms(300)
    lib.sim_set_temp(4, 66)
    lib.sim_run_ms(100)
    assert lib.sim_state() == FAULT and lib.sim_fault_mask() == 1 << 4
    assert lib.sim_fault_bits(4) & 1 and lib.sim_torque_on(4) == 0
    assert sum(lib.sim_torque_on(j) for j in range(15)) == 14
    assert lib.sim_grip(OPEN, 0.0) == 0                              # no new motion while faulted
    lib.sim_set_temp(4, 40)
    assert lib.sim_clear_faults() == 1 and lib.sim_state() == IDLE and lib.sim_torque_on(4) == 1


def test_clear_faults_refuses_while_the_fault_persists(lib):
    sim(lib)
    lib.sim_set_temp(2, 70)
    lib.sim_run_ms(100)
    assert lib.sim_state() == FAULT
    assert lib.sim_clear_faults() == 0 and lib.sim_state() == FAULT


def test_thermal_derate_drops_the_torque_before_the_fault(lib):
    sim(lib)
    lib.sim_set_temp(5, 60)
    lib.sim_grip(POWER, 0.0)
    lib.sim_run_ms(300)
    assert lib.sim_state() != FAULT and lib.sim_torque_limit(5) <= 250


def test_voltage_and_servo_status_faults(lib):
    sim(lib)
    lib.sim_set_volt(3, 40)                                          # 4.0 V: under the 4.8 V product-page minimum
    lib.sim_set_status(9, 4)                                         # servo reports its own temperature error
    lib.sim_run_ms(200)
    assert lib.sim_fault_bits(3) & 2 and lib.sim_fault_bits(9) & 8 and lib.sim_state() == FAULT


def test_lost_feedback_is_a_communication_fault(lib):
    sim(lib)
    lib.sim_set_fail(11, 1)
    lib.sim_run_ms(100)
    assert lib.sim_joint_state(11) == FREE                           # a few misses are tolerated
    lib.sim_run_ms(400)
    assert lib.sim_joint_state(11) == JFAULT and lib.sim_fault_bits(11) & 4 and lib.sim_state() == FAULT


def test_disable_turns_every_servo_off(lib):
    sim(lib)
    lib.sim_disable()
    assert lib.sim_state() == DISABLED and sum(lib.sim_torque_on(j) for j in range(15)) == 0


def counts_for(lib, sheath=0, coupling=0, bend=0.0, d=1, setup=None, rest_shift=0.0):
    lib.sim_init(1, d)
    lib.sim_set_calibration_extras(sheath, coupling)
    lib.sim_set_sheath_bend(bend)
    for j in range(15):
        lib.sim_set_pos(j, 2048 + rest_shift)                          # the extended pose reads zero + sheath offset
    assert lib.sim_enable()
    if setup:
        setup()
    lib.sim_run_ms(20)
    return [lib.sim_cmd_counts(j) for j in range(15)]


def test_sheath_compensation_is_off_until_its_sign_is_set(lib):
    base = counts_for(lib)
    assert counts_for(lib, sheath=0, bend=410.0) == base
    expect_c = (0.2 * math.radians(410.0) / 5.0) * 180 / math.pi / (360 / 4096)
    on = counts_for(lib, sheath=1, bend=410.0, rest_shift=expect_c)
    expect = (0.2 * math.radians(410.0) / 5.0) * 180 / math.pi / (360 / 4096)     # 1.431 mm on a 5 mm spool, in counts
    assert expect == pytest.approx(186.4, abs=0.2)
    assert all(abs((o - b) - expect) <= 1 for o, b in zip(on, base))
    neg = counts_for(lib, sheath=-1, bend=410.0, rest_shift=-expect_c)
    assert all(abs((b - n) - expect) <= 1 for n, b in zip(neg, base))


def test_distal_coupling_compensation_uses_the_proximal_angle(lib):
    def to_mcp_90():
        lib.sim_grip(HOOK, 0.0)                                      # PIP and DIP to the limit, MCP stays 0
        lib.sim_run_ms(2000)
    off = counts_for(lib, coupling=0, setup=to_mcp_90)
    on = counts_for(lib, coupling=1, setup=to_mcp_90)
    assert off[jidx(INDEX, 0)] == on[jidx(INDEX, 0)]                 # proximal joint unaffected
    k = lib.h_design_k(jidx(INDEX, 2))
    # DIP at 90 deg: correction = -(17.2/90 x MCP + 11.1/100 x PIP) with MCP = 0 and PIP = 100
    expect = -(11.1 / 100 * 100.0) * k / (360 / 4096)
    assert abs((on[jidx(INDEX, 2)] - off[jidx(INDEX, 2)]) - expect) <= 2


def test_reversed_servo_direction_mirrors_the_counts(lib):
    fwd = counts_for(lib, d=1, setup=lambda: (lib.sim_grip(POWER, 0.0), lib.sim_run_ms(1500)))
    rev = counts_for(lib, d=-1, setup=lambda: (lib.sim_grip(POWER, 0.0), lib.sim_run_ms(1500)))
    assert all(abs((f - 2048) + (r - 2048)) <= 1 for f, r in zip(fwd, rev))


# ---------------------------------------------------------------------------------- real bus driver on the stub serial port
def test_bus_driver_frames_and_direction_pin(lib):
    lib.stub_reset()
    ids = buf([23, 24])
    counts = (C.c_uint16 * 2)(2048, 2100)
    assert lib.stub_write_goals(ids, counts, 2, 76, 0)
    n = lib.stub_tx_len()
    tx = (C.c_uint8 * n)()
    lib.stub_tx_copy(tx)
    f = list(tx)
    assert f[:7] == [0xFF, 0xFF, 0xFE, 8 * 2 + 4, 0x83, 0x29, 7]
    assert f[7:15] == [23, 0, 0x00, 0x08, 0, 0, 76, 0] and f[15:23] == [24, 0, 2100 & 255, 2100 >> 8, 0, 0, 76, 0]
    assert f[-1] == chk(f[2:-1])
    assert lib.stub_dir_level() == 0                                 # DIR back in receive after sending
    lib.stub_tx_clear()
    assert lib.stub_write_torque(30, 333)
    lib.stub_tx_copy(tx)
    assert list(tx)[:9] == [0xFF, 0xFF, 30, 5, 3, 0x30, 333 & 255, 333 >> 8, chk([30, 5, 3, 0x30, 333 & 255, 333 >> 8])]
    lib.stub_tx_clear()
    assert lib.stub_write_enable(30, 1)
    lib.stub_tx_copy(tx)
    assert list(tx)[:8] == [0xFF, 0xFF, 30, 4, 3, 0x28, 1, chk([30, 4, 3, 0x28, 1])]


def feedback_reply(servo, pos, speed, load, volt, temp, status):
    data = [pos & 255, pos >> 8, speed & 255, speed >> 8, load & 255, load >> 8, volt, temp, 0, status, 0]
    body = [servo, len(data) + 2, 0] + data
    return [0xFF, 0xFF] + body + [chk(body)]


def test_bus_driver_reads_feedback_with_and_without_echo(lib):
    out = (C.c_int * 6)()
    for echo in (False, True):
        lib.stub_reset()
        reply = feedback_reply(30, 2500, 0, 0x400 | 321, 60, 41, 0)
        if echo:
            req = [0xFF, 0xFF, 30, 4, 2, 0x38, 11]
            reply = req + [chk(req[2:])] + reply
        r = buf(reply)
        lib.stub_push_rx(r, len(reply))
        assert lib.stub_read_fb(30, out) == 1
        assert list(out) == [2500, 0, -321, 60, 41, 0]
        assert lib.stub_dir_level() == 0
    lib.stub_reset()
    assert lib.stub_read_fb(30, out) == 0                            # no reply: a failed read, not a hang
    bad = feedback_reply(30, 2500, 0, 0, 60, 41, 0)
    bad[-1] ^= 0xFF
    lib.stub_push_rx(buf(bad), len(bad))
    assert lib.stub_read_fb(30, out) == 0                            # bad checksum: rejected


# ---------------------------------------------------------------------------------- docs and repo wiring
def test_firmware_sources_are_plain_c_plus_plus_without_heap_or_exceptions():
    for rel in ("firmware/include/hand_config.h", "firmware/include/hand_math.h", "firmware/include/hand_grip.h",
                "firmware/include/hand_sts.h", "firmware/include/hand.h", "firmware/src/hand.cpp"):
        s = re.sub(r"//.*", "", read(rel))
        assert not re.search(r"\b(new|malloc|throw|std::)\b", s), rel
        assert "Arduino.h" not in s, rel
    assert "Arduino.h" in read("firmware/include/hand_bus_sts.h")


def test_hand_module_does_not_touch_hardware_definitions():
    cfg = read("firmware/include/hand_config.h")
    assert "STS3032" in cfg and "CURRENT_FEEDBACK_VERIFIED = false" in cfg
    assert "STS_REG_GOAL_POSITION" not in cfg or "0x2A" in cfg
    doc = read("docs/mechanical/HANDS.md")
    for h in ("Known limits", "Joint model and calibration", "Force limits", "Synergies and human-like motion", "Bench procedures"):
        assert re.search(rf"^## \d+\. {h}", doc, re.M), h
    bench = read("docs/BENCH_PROCEDURES.md")
    for b in ("B19", "B20", "B21", "B22", "B23"):
        assert f"### {b}." in bench and b in doc, b


# ---------------------------------------------------------------------------------- thumb opposition (second thumb axis)
OPP = 15


def test_opposition_joint_is_the_sixteenth_joint_with_its_own_bus_id(lib):
    assert lib.sim_num_joints() == 16
    assert [lib.sim_id(j) for j in range(15)] == list(range(23, 38))
    assert lib.sim_id(OPP) == 72                                   # left thumb opposition, docs/electrical/pinout.md
    cfg = read("firmware/include/hand_config.h")
    assert "LEFT_OPPOSITION_ID  = 72" in cfg and "RIGHT_OPPOSITION_ID = 73" in cfg


def test_opposition_range_is_the_aaos_abduction_value(lib):
    scad = read("cad/finger_joint.scad")
    abd = float(re.search(r"thumb_cmc_abd\s*=\s*([\d.]+);", scad).group(1))
    assert lib.h_rom_max(OPP) == abd == 70.0


def test_pinch_commands_opposition_and_power_does_not(lib):
    assert lib.h_grip_target(PINCH, OPP) == 70.0
    assert lib.h_grip_target(POWER, OPP) == 0.0
    assert lib.h_grip_target(OPEN, OPP) == 0.0
    assert lib.h_grip_target(HOOK, OPP) == 0.0
    assert lib.h_grip_target(REST, OPP) == 0.0


def test_pinch_drives_the_opposition_servo_and_stops_on_contact(lib):
    sim(lib)
    lib.sim_grip(PINCH, 0.0)
    lib.sim_run_ms(2500)
    assert lib.sim_cmd_deg(OPP) == pytest.approx(70.0, abs=0.01)
    # an object in the way of the opposition joint: it stops and the torque cap is respected
    sim(lib)
    lib.sim_set_block(OPP, 2048 + 150)
    lib.sim_set_block(jidx(THUMB, 2), 2048 + 200)
    lib.sim_set_block(jidx(INDEX, 2), 2048 + 200)
    lib.sim_grip(PINCH, 0.0)
    lib.sim_run_ms(2500)
    assert lib.sim_joint_state(OPP) == 1                           # CONTACT
    assert lib.sim_max_torque_written(OPP) <= 333


def test_opposition_contact_counts_as_thumb_contact(lib):
    sim(lib)
    lib.sim_set_block(OPP, 2048 + 150)
    lib.sim_grip(PINCH, 0.0)
    lib.sim_run_ms(2500)
    assert lib.sim_joint_state(OPP) == 1
    assert lib.sim_digits() & (1 << THUMB)
