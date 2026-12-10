"""Safety firmware requirements FR-1 to FR-4 (docs/overview/SAFETY.md section 13; docs/overview/SYSTEMS_SPEC.md section 17; bench B40):
FR-1 / FR-2 torso and pod cut-off and the 30 min session limit (torso_session, see test_torso_session.py), FR-3 the
auxiliary contacts of both series main contactors and the weld log (contactor_weld), FR-4 one-knee CAN loss unchanged
and no gait while either knee lowers (safety_hooks)."""
import ctypes as C
import re

import pytest

from driver_support import build, read

OFF, RUN, REST, LOWERING, CUT = 0, 1, 2, 3, 4


@pytest.fixture(scope="module")
def lib(tmp_path_factory):
    L = build(tmp_path_factory, "harness_safety_req.cpp", ("contactor_weld.cpp",))
    L.cw_update.argtypes = [C.c_uint] * 6
    L.cw_qualify_ms.restype = C.c_uint
    return L


def cw(lib):
    o = (C.c_int * 7)()
    lib.cw_out(o)
    return dict(zip(("now0", "now1", "log0", "log1", "fault0", "fault1", "event"), list(o)))


@pytest.fixture(autouse=True)
def fresh(lib):
    lib.cw_reset()


def test_requirements_are_on_main_and_constants_match():
    safety = read("docs/overview/SAFETY.md")
    for fr in ("FR-1", "FR-2", "FR-3", "FR-4"):
        assert fr in safety
    assert "### B40." in read("docs/BENCH_PROCEDURES.md")
    assert "17.3" in read("docs/overview/SYSTEMS_SPEC.md")
    hdr = read("firmware/include/torso_session.h")
    assert "WARN_C            = 38.0f" in hdr and "TRIP_C            = 39.0f" in hdr and "RESTART_BELOW_C   = 36.0f" in hdr
    assert "SESSION_LIMIT_MS  = 30u * 60u * 1000u" in hdr


def test_weld_needs_commanded_open_and_closed_aux_for_the_qualification_time(lib):
    q = lib.cw_qualify_ms()
    assert q == 100
    lib.cw_update(0, 0, 1, 0, 0, 0)                     # commanded open, contactor 0 aux closed
    assert cw(lib)["now0"] == 0 and cw(lib)["event"] == 0  # not yet qualified
    lib.cw_update(q - 1, 0, 1, 0, 0, 0)
    assert cw(lib)["now0"] == 0
    lib.cw_update(q, 0, 1, 0, 0, 0)
    o = cw(lib)
    assert (o["now0"], o["now1"], o["log0"], o["event"]) == (1, 0, 1, 1)
    lib.cw_update(q + 10, 0, 1, 0, 0, 0)                 # still welded: logged, but no second log event
    o = cw(lib)
    assert o["log0"] == 1 and o["event"] == 0


def test_no_weld_when_commanded_closed_or_aux_open_or_aux_fault(lib):
    q = lib.cw_qualify_ms()
    lib.cw_update(0, 1, 1, 1, 0, 0)                      # commanded closed, contacts closed: normal
    lib.cw_update(5 * q, 1, 1, 1, 0, 0)
    assert cw(lib)["log0"] == 0 and cw(lib)["log1"] == 0
    lib.cw_update(6 * q, 0, 0, 0, 0, 0)                  # commanded open, contacts open: normal opening
    lib.cw_update(20 * q, 0, 0, 0, 0, 0)
    assert cw(lib)["log0"] == 0 and cw(lib)["log1"] == 0
    lib.cw_update(21 * q, 0, 1, 1, 1, 1)                 # aux sense broken: reported as a fault, not a weld
    lib.cw_update(40 * q, 0, 1, 1, 1, 1)
    o = cw(lib)
    assert (o["log0"], o["log1"], o["fault0"], o["fault1"]) == (0, 0, 1, 1)


def test_opening_transient_shorter_than_qualification_is_not_a_weld(lib):
    q = lib.cw_qualify_ms()
    lib.cw_update(0, 0, 1, 1, 0, 0)
    lib.cw_update(q // 2, 0, 0, 0, 0, 0)                 # contacts opened before the qualification time
    lib.cw_update(q * 3, 0, 0, 0, 0, 0)
    assert cw(lib)["log0"] == 0 and cw(lib)["log1"] == 0


def test_second_contactor_weld_and_latched_log(lib):
    q = lib.cw_qualify_ms()
    lib.cw_update(0, 0, 0, 1, 0, 0)
    lib.cw_update(q, 0, 0, 1, 0, 0)
    o = cw(lib)
    assert (o["log0"], o["log1"], o["event"]) == (0, 1, 1)
    lib.cw_update(q + 5, 1, 0, 0, 0, 0)                  # closed again: welded_now clears, the log stays latched
    o = cw(lib)
    assert o["now1"] == 0 and o["log1"] == 1
    lib.cw_clear_log()
    assert cw(lib)["log1"] == 0


def test_weld_monitor_has_no_output_to_a_coil():
    hdr = read("firmware/include/contactor_weld.h")
    src = read("firmware/src/contactor_weld.cpp")
    assert "digitalWrite" not in hdr + src and "pinMode" not in hdr + src
    assert "no firmware action opens a contactor" in hdr.lower() or "No firmware action opens a contactor" in hdr


def test_fr1_torso_trip_folds_into_the_power_loss_input(lib):
    assert lib.sh_fold(0, 0) == 0
    assert lib.sh_fold(0, 1) == 1                       # torso trip -> lowering request through the existing input
    assert lib.sh_fold(1, 0) == 1                       # never clears a real power loss
    assert lib.sh_fold(1, 1) == 1


def test_fr4_no_gait_while_either_knee_lowers(lib):
    assert lib.sh_gait(RUN, 0, 0) == 1 and lib.sh_gait(REST, 0, 0) == 1 and lib.sh_gait(OFF, 0, 0) == 1
    assert lib.sh_gait(LOWERING, 0, 0) == 0 and lib.sh_gait(CUT, 0, 0) == 0
    assert lib.sh_gait(RUN, 1, 0) == 0 and lib.sh_gait(RUN, 0, 1) == 0 and lib.sh_gait(REST, 1, 1) == 0


def test_knee_safety_code_is_not_changed_by_the_hooks():
    for f in ("firmware/src/knee_ak45.cpp", "firmware/include/knee_ak45.h", "firmware/src/main.cpp"):
        t = read(f)
        assert "safety_hooks" not in t and "torso_session" not in t and "contactor_weld" not in t, f
