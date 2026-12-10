"""Dynamixel Protocol 2.0 packet layer (firmware/src/dxl2.cpp) on the host: CRC against ROBOTIS's published example
packets, byte stuffing both ways, the sync instructions, status parsing with garbage, partial and corrupted input,
and the control-table constants against the e-Manual values."""
import ctypes as C
import os
import shlex
import shutil
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FW = os.path.join(ROOT, "firmware")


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


@pytest.fixture(scope="module")
def lib(tmp_path_factory):
    out = str(tmp_path_factory.mktemp("dxl2") / "libdxl2.so")
    cmd = _compiler() + ["-std=c++11", "-O1", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC",
                         "-I", os.path.join(FW, "include"), os.path.join(ROOT, "test", "firmware", "harness_dxl2.cpp"),
                         os.path.join(FW, "src", "dxl2.cpp"), "-o", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    L = C.CDLL(out)
    i, p = C.c_int, C.POINTER(C.c_uint8)
    L.d_crc.argtypes, L.d_crc.restype = [p, i], C.c_uint
    L.d_ping.argtypes, L.d_ping.restype = [p, i, i], i
    L.d_read.argtypes, L.d_read.restype = [p, i, i, i, i], i
    L.d_write.argtypes, L.d_write.restype = [p, i, i, i, p, i], i
    L.d_sync_write.argtypes, L.d_sync_write.restype = [p, i, i, i, p, p, i], i
    L.d_sync_read.argtypes, L.d_sync_read.restype = [p, i, i, i, p, i], i
    L.d_reboot.argtypes, L.d_reboot.restype = [p, i, i], i
    L.d_packet.argtypes, L.d_packet.restype = [p, i, i, i, p, i], i
    L.d_parse.argtypes, L.d_parse.restype = [p, i, p, C.POINTER(i)], i
    L.d_const.argtypes, L.d_const.restype = [i], i
    return L


def buf(b):
    return (C.c_uint8 * max(len(b), 1))(*b)


def out(n=256):
    return (C.c_uint8 * n)()


def call(fn, *a):
    o = out()
    n = fn(o, 256, *a)
    return bytes(o[:n])


def hx(s):
    return bytes.fromhex(s.replace(" ", ""))


def test_crc_and_ping_read_write_examples(lib):
    # ROBOTIS Protocol 2.0 e-Manual examples
    assert call(lib.d_ping, 1) == hx("FF FF FD 00 01 03 00 01 19 4E")
    assert call(lib.d_read, 1, 132, 4) == hx("FF FF FD 00 01 07 00 02 84 00 04 00 1D 15")
    d = buf([0x00, 0x02, 0x00, 0x00])
    assert call(lib.d_write, 1, 116, d, 4) == hx("FF FF FD 00 01 09 00 03 74 00 00 02 00 00 CA 89")
    assert lib.d_crc(buf(hx("FF FF FD 00 01 03 00 01")), 8) == 0x4E19


def test_reboot_and_buffer_limits(lib):
    assert call(lib.d_reboot, 5)[7] == 0x08
    o = out(8)
    assert lib.d_ping(o, 8, 1) == 0                                  # too small: nothing written as a packet
    assert lib.d_packet(out(300), 300, 1, 3, buf([0] * 65), 65) == 0   # more than MAX_PARAMS


def test_byte_stuffing_round_trip(lib):
    # parameters containing FF FF FD get an extra FD; LEN counts it; the parser removes it again
    p = [0x74, 0x00, 0xFF, 0xFF, 0xFD, 0x01]
    pkt = call(lambda o, cap, *a: lib.d_packet(o, cap, 1, 0x55, buf(p), len(p)), )
    assert pkt[8:8 + 7] == bytes([0x74, 0x00, 0xFF, 0xFF, 0xFD, 0xFD, 0x01])
    assert pkt[5] | pkt[6] << 8 == 1 + 7 + 2                         # inst + 7 stuffed params + CRC
    o = out()
    cons = C.c_int(0)
    # a "status" built with inst 0x55 carries err as its first parameter: [err=0x74 ...]
    assert lib.d_parse(buf(pkt), len(pkt), o, C.byref(cons)) == 3
    assert o[2] == 0x74 and bytes(o[4:4 + o[3]]) == bytes([0x00, 0xFF, 0xFF, 0xFD, 0x01])
    assert cons.value == len(pkt)


def test_sync_write_and_sync_read(lib):
    ids = buf([2, 8])
    data = buf([0x00, 0x08, 0x00, 0x00, 0x00, 0x04, 0x00, 0x00])        # goal 2048 and 1024 (4 bytes each)
    pkt = call(lib.d_sync_write, 116, 4, ids, data, 2)
    assert pkt[:5] == hx("FF FF FD 00 FE") and pkt[7] == 0x83
    assert pkt[8:12] == bytes([116, 0, 4, 0]) and pkt[12:17] == bytes([2, 0, 8, 0, 0]) and pkt[17:22] == bytes([8, 0, 4, 0, 0])
    assert pkt[5] | pkt[6] << 8 == 1 + 4 + 10 + 2
    pkt = call(lib.d_sync_read, 132, 4, ids, 2)
    assert pkt[7] == 0x82 and pkt[8:14] == bytes([132, 0, 4, 0, 2, 8])
    assert lib.d_sync_write(out(), 256, 116, 4, buf([1] * 20), buf([0] * 80), 20) == 0   # too many for one packet


def status(id_, err, params):
    pkt = bytearray([0xFF, 0xFF, 0xFD, 0x00, id_, 0, 0, 0x55, err] + list(params))
    n = len(pkt) - 7 + 2
    pkt[5], pkt[6] = n & 0xFF, n >> 8
    return bytes(pkt) + bytes([0, 0])


def test_parse_ping_status_example_and_errors(lib):
    pkt = hx("FF FF FD 00 01 07 00 55 00 06 04 26 65 5D")           # ROBOTIS ping answer: ID 1, XM430 model 1030, fw 0x26
    o = out()
    cons = C.c_int(0)
    assert lib.d_parse(buf(pkt), len(pkt), o, C.byref(cons)) == 3
    assert (o[0], o[1], o[2], o[3]) == (1, 0x55, 0, 3) and bytes(o[4:7]) == bytes([0x06, 0x04, 0x26])
    bad = bytearray(pkt)
    bad[-1] ^= 0xFF
    assert lib.d_parse(buf(bytes(bad)), len(bad), o, C.byref(cons)) == 2 and cons.value == len(bad)
    assert lib.d_parse(buf(pkt[:9]), 9, o, C.byref(cons)) == 1 and cons.value == 0
    junk = b"\x12\x34\xFF"
    assert lib.d_parse(buf(junk), 3, o, C.byref(cons)) == 0 and cons.value <= 3
    both = b"\x00\x00" + pkt + b"\xFF\xFF"
    assert lib.d_parse(buf(both), len(both), o, C.byref(cons)) == 3 and cons.value == 2 + len(pkt)
    assert lib.d_parse(buf(b"\xAA" * 10), 10, o, C.byref(cons)) == 0 and cons.value >= 7


def test_control_table_constants_match_the_emanual(lib):
    # XM430-W350, XM540-W270, MX-64(2.0) e-Manual control tables, fetched 2026-12-10
    c = lib.d_const
    assert (c(0), c(1), c(2), c(3), c(4), c(5), c(6), c(7), c(8)) == (64, 116, 132, 146, 70, 112, 11, 144, 4096)
