"""Second series contactor against the rear pod (docs/electrical/CONTACTOR_FIT.md, bom/contactor_study.py): depths, torso rule, dock POD_X, SPEC_SHEET rows, bookkeeping."""
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
for p in ("bom", "sim", os.path.join("sim", "mujoco")):
    sys.path.insert(0, os.path.join(ROOT, p))
import contactor_study as C  # noqa: E402
import dock_study as DS      # noqa: E402
import power_dist_study as PD  # noqa: E402
import torso_shell as T      # noqa: E402


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_doc_block_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "contactor_study.py"), "--check"])
    assert r.returncode == 0


def test_the_contactor_envelope_is_the_gv200_class_box():
    assert abs(PD.SECOND_CONTACTOR_CM3 - 80.5 * 56.0 * 72.6 / 1000.0) < 1e-9
    assert abs(PD.grown_pod("S", 536.0, 0.0)["depth"] - PD.grown_pod("S", 536.0)["depth"]) < 1e-12      # the default pod is unchanged


def test_pod_depths_with_the_second_contactor():
    want = {"S": 115.98, "HD-S": 87.47, "M": 93.27, "HD-M": 69.60, "L": 69.81, "HD": 69.81}
    for n, d in want.items():
        assert abs(T.pod_depth(n) - d) < 0.01, n
    for n in ("HD-M", "L", "HD"):
        assert T.pod_depth(n) < T.td_rule(n), n                  # these pods stay shallower than their torsos


def test_the_torso_follows_the_pod_where_the_pod_is_deeper():
    assert (T.td_rule("S"), T.td_rule("HD-S"), T.td_rule("M")) == (116.0, 87.5, 93.3)
    for r in T.shell_rows():
        assert r["td"] >= r["pd"], r["n"]
    rows = {r["n"]: r for r in C.rows()}
    assert abs(rows["S"]["over"] - 15.9) < 0.1 and abs(rows["HD-S"]["over"] - 12.2) < 0.1 and abs(rows["M"]["over"] - 12.8) < 0.1
    assert 30 < rows["S"]["mb"] < 36 and 40 < rows["HD-S"]["mb"] < 48 and 28 < rows["M"]["mb"] < 34


def test_options_and_the_pick():
    rows = {r["n"]: r for r in C.rows()}
    assert rows["S"]["hbay"] > 60 and rows["M"]["hbay"] > 50          # (a) the pelvis needs a much taller bay
    assert abs(rows["S"]["td_d"] - 102.1) < 0.05                      # (d) the torso nearly holds it at S
    assert rows["HD-S"]["free_gross"][1] < 0                          # and not at HD-S
    assert rows["S"]["td_c"] < rows["S"]["td_b"]                      # (c) a smaller part would need less
    assert rows["HD-S"]["hi"] / rows["HD-S"]["grossb"] <= 1.0         # HD-S passes the gross rule with the deeper torso


def test_s_com_cases():
    c = C.com_options()
    # upper bounds -3.8 / -1.1 -> -3.7 / -1.0: the lengthened forearms (Craig 2:53 AM PT 2026-12-10, +58.6 to +137.2 g per robot, in the arms, forward of
    # the ankle axis) move the S CoM about 0.1 mm forward: sym -3.9 -> -3.8, fix0 -1.2 -> -1.1
    # sym -3.8 -> -5.2: the accepted 116.0 mm S torso (Craig 3:27 AM PT) moves the pod 7.95 mm further aft in the symmetric-growth convention, and adds
    # +34 g of torso shell and skin against the 100.1 mm torso; fix0 -1.05 and torso_d +2.26 stay inside their bounds
    # sym -5.2 -> -4.7: the 2.5:1 ankle pitch stage (Craig 6:31 AM PT 2026-12-10, A1; +187 g per ankle at the pitch axis, sim/sim_mass.py)
    # adds mass low and near the ankle axis, which moves the S CoM about 0.4-0.5 mm toward it (fix0 -1.05 -> -0.67; torso_d 2.26 -> 2.55, bound 2.5 -> 3.0)
    # sym -4.7 -> -4.2, fix0 -0.67 -> -0.20, need 2.93 -> 1.35, fix +0.61 -> +0.92 mm: the AK45-10 hip pitch over the MX-64AT (+254 g per robot, OPEN_FLAGS E114, ESTIMATE) sits at the hip, ahead of the S ankle axis
    assert -4.6 < c["sym"] < -3.8 and -0.6 < c["fix0"] < 0.0 and 1.5 < c["torso_d"] < 3.2      # the earlier cases, before the layout move
    # need 4.37 -> 3.47 mm, fix +0.48 -> +0.61 mm: the stage drawn beside the ankle (Craig 7:53 AM PT, D9) puts the cradle-side stage parts 17 mm ahead
    # of the pitch axis and adds +59.5 g at S (sim/sim_mass.py d9_net_g)
    # 3.47 -> 2.93 mm: the S knee block widened 73.20 -> 78.50 mm (Craig 2026-12-11 5:42 PM PT, +6.7 g per robot at the knees) moves the S CoM slightly forward
    assert 1.0 < c["need"] < 5.0       # 6.0-9.0 before the ankle pitch stage (A1, +374 g low in the legs): the pod move needed to reach CoM 0 is 3.47 mm; lower bound 3.0 -> 2.8 after the S knee widening
    # abs(fix) < 0.2 -> < 0.6 with the ankle pitch stage (A1; +0.48 mm, still about 0 over the axis); abs(fix) < 0.1 -> < 0.2 earlier: with the accepted 116.0 mm S torso inputs (+97 g shell and skin against the 70 mm torso) fix is +0.13 mm (it was +0.08 mm at 100.1 mm)
    assert c["fwd"] == 7.5 and abs(c["fix"]) < 1.2                                                  # Craig 3:27 AM PT: S CoM at about 0 over the ankle axis with the 7.5 mm layout shift


def test_dock_pod_x_is_one_source_of_truth():
    s = read("cad/dock.scad")
    tbl = {k: float(v) for k, v in re.findall(r'\["([\w-]+)",\s*([\d.]+)\]', re.search(r"POD_X\s*=\s*\[(.*?)\];", s, re.S).group(1))}
    for n in DS.ORDER:
        assert abs(tbl[n] - C.dock_pod_x(n)) < 0.06, n
        g = DS.geometry(n)
        assert abs(g["pod_x"] - C.dock_pod_x(n)) < 1e-9, n
        assert abs(g["pod_x"] - (g["g"]["bay_x"] + T.pod_depth(n) - 15.0 * g["g"]["s"])) < 1e-6, n
    assert abs(tbl["S"] - 138.0) < 0.06


def test_spec_sheet_rows_are_current():
    t = read("docs/overview/SPEC_SHEET.md")
    row = {l.split("|")[1].strip(): l for l in t.splitlines() if l.startswith("| ")}
    assert "6S1P" in row["Power"] and "second normally-open series contactor" in row["Power"] and "4S: Turnigy" not in row["Power"]
    assert "25.0°" in row["Stance"] and "29.95° at S" not in row["Stance"]
    assert "AK45-10" in " ".join(v for k, v in row.items() if k.startswith("Knee sim"))
    assert "MX-64AT knee" not in " ".join(v for k, v in row.items() if k.startswith("Knee sim"))


def test_bookkeeping():
    assert "docs/electrical/CONTACTOR_FIT.md" in read("README.md") and "contactor_study.py" in read("README.md")
    assert read("docs/electrical/CONTACTOR_FIT.md").startswith("# CONTACTOR_FIT.md — ")
    d = read("docs/DECISIONS.md")
    i = d.index("second series contactor against the pod, the S pod position")
    e = d[i:]
    for frag in ("Jade's calls for Craig's review", "Needs Craig's OK", "For the fabricator", "116.0", "-1.2".replace("-", "−"), "138.0"):
        assert frag in e, frag


def test_rigid_s_pod_move_does_not_fit_so_the_layout_carries_it():
    """Craig 3:27 AM PT: the pod envelope stays at the bay back wall (a rigid 7.5 mm move would cut into the converter decks 2 mm behind the 2.0 mm wall,
    the 116.3 mm pod face is wider than the 112.3 mm shell interior, and the 16.9 mm hip-extension clearance would fall to about 9.4 mm)."""
    r0 = C.rows()[0]
    inner_w = r0["g"]["W"] - 2 * C.T.WALL_MM * r0["g"]["k"]
    assert r0["W"] > inner_w + 1.0 and abs(C.PD.pod_fwd("S") - 7.5) < 1e-9
    assert C.PD.pod_fwd("S") > 2.0 * r0["g"]["k"] + 2.0                       # more than the wall plus the free gap behind it
    assert 16.9 - C.PD.pod_fwd("S") < 10.0
    assert abs(C.DS.geometry("S")["pod_x"] - 138.0) < 0.05                    # the dock POD_X is unchanged
