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
    for k, v in [("ankle_dorsi", 20), ("ankle_plantar", 50), ("ankle_inv", 35), ("ankle_ev", 15)]:
        assert re.search(r"%s=%d\b" % (k, v), src), k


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
        L, m, c = A["layout"](n), A["mass"](n), A["com"](n)
        for v in ("%.2f mm" % L["h_r"], "%.2f mm" % L["h_p"], "%.2f mm" % L["z_if"], "%.2f mm" % L["shank_left"],
                  "%.1f mm" % c["z"], "| %.1f |" % m["new"], "%+.1f to %+.1f" % m["delta"]):
            assert v in doc, (n, v)
    st = A["stops"]("S")
    for v in ("%.2f°" % st["dorsi_rigid"], "%.2f°" % st["plantar_rigid"], "%.2f°" % st["inv_rigid"], "%.2f°" % st["ev_rigid"]):
        assert v in doc, v
    assert "PROPOSAL" in doc and "No mismatch" in doc and "human-textbook stand-ins" in doc
    assert "Needs Craig's OK" in doc and "Jade's calls for Craig's review" in doc and "For the fabricator" in doc
