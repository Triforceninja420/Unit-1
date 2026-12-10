"""Shared helpers for the driver tests (compiler lookup, doc reads, enum parsing, shared-library build)."""
import ctypes as C
import os
import re
import shlex
import shutil
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FW = os.path.join(ROOT, "firmware")
SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]


def compiler():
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


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def enum_of(header, name):
    body = re.search(r"enum %s[^{]*\{([^}]*)\}" % name, read(header)).group(1)
    out, nxt = {}, 0
    for item in (x.strip() for x in body.replace("\n", " ").split(",") if x.strip()):
        if "=" in item:
            item, val = [t.strip() for t in item.split("=")]
            nxt = int(val)
        out[item] = nxt
        nxt += 1
    return out


def build(tmp_path_factory, harness, sources=()):
    """Compile test/<harness> with firmware/src/<sources> into a shared library and load it."""
    out = str(tmp_path_factory.mktemp("drv") / "lib.so")
    srcs = [os.path.join(ROOT, "test", "firmware", harness)] + [os.path.join(FW, "src", n) for n in sources]
    cmd = compiler() + ["-std=c++11", "-O1", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC", "-I", os.path.join(FW, "include"),
                        "-I", os.path.join(ROOT, "test", "firmware", "arduino_stub")] + srcs + ["-o", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return C.CDLL(out)


def buf(n=256):
    return (C.c_uint8 * n)()


def frame(b, n):
    return bytes(b[:n])


def checksum(payload):
    return (~sum(payload)) & 0xFF
