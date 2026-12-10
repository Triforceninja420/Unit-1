"""cad/ankle_joint.scad, bom/ankle_joint.py and docs/ANKLE_JOINT.md agree; travel matches the sim ROM."""
import os
import re
import runpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = runpy.run_path(os.path.join(ROOT, "bom", "ankle_joint.py"), run_name="ankle_joint_module")


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def scad_params():
    out = {}
    for line in read("cad/ankle_joint.scad").splitlines():
        if line[:1].isspace() or line.startswith("//"):
            continue
        for m in re.finditer(r"(?:^|;)\s*([A-Za-z_]\w*)\s*=\s*(-?[\d.]+)\s*(?=;)", line):
            out[m.group(1)] = float(m.group(2))
    return out


def test_scad_constants_match_the_script():
    p = scad_params()
    assert (p["dorsi_deg"], p["plantar_deg"], p["inv_deg"], p["ev_deg"]) == (A["DORSI"], A["PLANTAR"], A["INV"], A["EV"])
    for k, v in [("sv_L", "SV_L"), ("sv_W", "SV_W"), ("sv_case", "SV_CASE"), ("shaft_from_end", "SHAFT_FROM_END"),
                 ("horn_top", "HORN_TOP"), ("bump_t", "BUMP_T"), ("clr", "CLR"), ("lap_t", "LAP_T"), ("t_mp", "T_MP"),
                 ("r_sp", "R_SP"), ("pin_d", "PIN_D"), ("stub_d", "STUB_D"), ("stub_sock", "STUB_SOCK"), ("brg_w", "BRG_W")]:
        assert p[k] == A[v], k
    src = read("cad/ankle_joint.scad")
    rows = {m.group(1): (float(m.group(2)), float(m.group(3)), int(m.group(4)))
            for m in re.finditer(r'\["([\w-]+)",\s*([\d.]+),\s*([\d.]+),\s*(\d+)\]', src)}
    assert rows == A["VARIANTS"]


def test_size_table_matches_the_master():
    src = read("cad/unit1_master.scad")
    for n in ("S", "M", "L", "HD"):
        s, wk, H = A["VARIANTS"][n]
        assert re.search(r'\["%s",\s*%.2f,\s*%.1f,.*%d\]' % (n, s, wk, H), src), n


def test_travel_matches_the_sim_rom():
    src = read("sim/mujoco/build_model.py")
    for k, v in [("ankle_plantar", 50), ("ankle_inv", 35), ("ankle_ev", 15)]:
        assert re.search(r"%s=%d\b" % (k, v), src), k
    # Craig 6:31 AM PT (A3) drawn stop is 30 deg. sim/mujoco/build_model.py belongs to the walking job, which still carries the old 20 deg default
    # in ROM (its walk-mode proposed-ankle case already uses 30 deg); accept either until that job updates it (flag in docs/DECISIONS.md).
    assert re.search(r"ankle_dorsi=(20|30)\b", src)


def test_geometry_holds():
    for n in A["ORDER"]:
        L = A["layout"](n)
        assert L["h_r"] < L["h_p"] < L["z_if"] < L["knee_h"], n
        assert L["X_F"] < L["x_slot"], n                      # clear of the toe slots
        assert L["h_r"] - 12.36 >= L["s"] * 9.0 + 2.0 - 1e-9   # R on the deck, above the forefoot
    st = A["stops"]("S")
    assert st["dorsi_rigid"] > 20 and st["plantar_rigid"] > 50 and st["inv_rigid"] > 35 and st["ev_rigid"] > 15


def test_document_carries_the_numbers():
    doc = read("docs/ANKLE_JOINT.md")
    for n in A["ORDER"]:
        L, m, c = A["layout"](n), A["mass"](n, True), A["com"](n, True)
        for v in ("%.2f mm" % L["h_r"], "%.2f mm" % L["h_p"], "%.2f mm" % L["z_if"], "%.2f mm" % L["shank_left"],
                  "%.1f mm" % c["z"], "| %.1f |" % m["new"], "%+.1f to %+.1f" % m["delta"]):
            assert v in doc, (n, v)
    st = A["stops"]("S")
    for v in ("%.2f°" % st["dorsi_rigid"], "%.2f°" % st["plantar_rigid"], "%.2f°" % st["inv_rigid"], "%.2f°" % st["ev_rigid"]):
        assert v in doc, v
    assert "PROPOSAL" in doc and "No mismatch" in doc and "human-textbook stand-ins" in doc
    assert "Needs Craig's OK" in doc and "Jade's calls for Craig's review" in doc and "For the fabricator" in doc


def test_foot_covers_the_roll_servo_overhang():
    """Craig 12:48 AM PT: the foot is widened (lateral wing on the heel base) so R's lateral end is over the foot, at all six sizes."""
    src = read("cad/ankle_joint.scad")
    assert "foot_lat = sv_long + 1.0;" in src and "cube([X_F - t_a - 1.0, foot_lat - ff_w / 2 + 0.01, z_deck]);" in src
    doc = read("docs/ANKLE_JOINT.md")
    for n in A["ORDER"]:
        L, W = A["layout"](n), A["foot_widening"](n)
        assert W["lat"] == A["SV_LONG"] + 1.0 and W["lat"] > A["SV_LONG"], n           # covered, 1.0 mm margin
        assert abs(W["w_new"] - (W["lat"] + L["ff_w"] / 2)) < 1e-9 and W["w_new"] > W["w_old"], n
        assert "%.2f → **%.2f mm**" % (W["w_old"], W["w_new"]) in doc, n
        assert abs(W["dmass"] - W["dvol"] * A["RESIN"]) < 1e-9 and W["dmass"] > 0, n
    assert max(A["foot_widening"](n)["dmass"] for n in A["ORDER"]) < 10.0      # a few grams per ankle


def test_sim_and_firmware_axis_numbers_are_in_the_doc():
    doc = read("docs/ANKLE_JOINT.md")
    assert "## 11. Sim and firmware: the offset pitch and roll axes" in doc
    for n in A["ORDER"]:
        a = A["sim_axes"](n)
        assert abs(a["L1"] + a["L2"] + a["d"] + a["h_r"] - 0.530 * A["VARIANTS"][n][2]) < 1e-6, n   # H, hip and knee heights unchanged
        assert abs(a["h_p"] - a["h_r"] - a["d"]) < 1e-9 and a["L2"] < a["L2_old"], n
        for v in ("%.2f → **%.2f**" % (a["L2_old"], a["L2"]), "**%.1f**" % a["stance_y_new"], "%.2f mm / %.2f mm" % (a["p_shift_inv"], a["p_drop_inv"])):
            assert v in doc, (n, v)
        assert abs(a["stance_flex_old"] - A["STANCE"][n][1]) < 1e-9
        assert a["hip_h_new"] - a["hip_h_stance"] < 1.5, n                 # the stance barely moves when the knee flexion is kept
    cfg = read("firmware/include/config.h")
    assert "-214.3f" in cfg          # the old S stance target the table starts from


def test_pre_wing_figures_are_kept_for_the_sim_mass_job():
    """sim/sim_mass.py and its tests read mass(n) / com(n) / RENDERED; they stay the pre-wing numbers until that job opts in."""
    want = {"S": 111.4, "HD-S": 159.2, "M": 131.1, "HD-M": 188.9, "L": 154.9, "HD": 205.6}
    for n, w in want.items():
        assert abs(A["mass"](n)["new"] - w) < 0.06, n
        assert abs(A["mass"](n, True)["new"] - A["mass"](n)["new"] - A["foot_widening"](n)["dmass"]) < 1e-9, n
        assert A["RENDERED_WING"][n][0] > A["RENDERED"][n]["heel_base"][0], n


def test_firmware_ankle_soft_limits_match_the_stops():
    """Craig 2026-12-10 6:31 AM PT (ankle pick A3): 30 deg dorsiflexion contact stop, 28 deg soft limit, all six sizes."""
    src = read("firmware/include/joint_limits.h")
    st = A["stops"]("S")
    assert st["dorsi"] == 30.0 and st["soft"]["dorsi"] == 28.0
    m = re.search(r"ANKLE_PITCH_SOFT_DEG\[2\] = \{(-?[\d.]+)f, (-?[\d.]+)f\}", src)
    assert m and (float(m.group(1)), float(m.group(2))) == (-st["soft"]["dorsi"], st["soft"]["plantar"])
    m = re.search(r"ANKLE_ROLL_SOFT_DEG\[2\] = \{(-?[\d.]+)f, (-?[\d.]+)f\}", src)
    assert m and (float(m.group(1)), float(m.group(2))) == (-st["soft"]["inv"], st["soft"]["ev"])
    assert all(A["stops"](n)["soft"] == st["soft"] for n in A["ORDER"])
