"""Mass-budget gaps (backlog 155, bom/mass_gaps.py): the additive layer on top of final(), the pod depth with the second contactor, and the CoM."""
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
sys.path.insert(0, os.path.join(ROOT, "sim"))
import mass_gaps as G  # noqa: E402
import mass_budget as M  # noqa: E402


def test_generated_doc_is_current():
    assert subprocess.run([sys.executable, os.path.join(ROOT, "bom", "mass_gaps.py"), "--check"]).returncode == 0
    assert subprocess.run([sys.executable, os.path.join(ROOT, "bom", "mass_budget.py"), "--check"]).returncode == 0


def test_final_is_unchanged_and_gaps_are_additive():
    # final() before the lengthened forearms: S 11.72-13.72, HD-S 13.09-15.25, M 12.80-14.96, HD-M 14.75-17.12, L 14.26-16.62, HD 15.41-17.91.
    # Now includes the longer forearms (+58.6 to +137.2 g per robot, bom/arm_wrist.py mass_extra_g; Craig 2:53 AM PT 2026-12-10).
    # Now also includes the 2.5:1 ankle pitch stage at all sizes (+374 g per robot, sim/sim_mass.py PITCH_STAGE_G; Craig 6:31 AM PT 2026-12-10, A1);
    # before it: S 11.80-13.80, HD-S 13.23-15.38, M 12.87-15.04, HD-M 14.87-17.25, L 14.32-16.68, HD 15.52-18.02.
    # Now also includes the stage drawn beside the ankle (fork and cradle growth, drawn stage over 187 g: +59.5 to +82.2 g per robot,
    # sim/sim_mass.py d9_net_g; Craig 7:53 AM PT 2026-12-10, D9); before it: S 12.18-14.17, HD-S 13.60-15.76, M 13.24-15.41, HD-M 15.24-17.62,
    # L 14.69-17.06, HD 15.90-18.39.
    # S 12.23-14.23 before the S knee block was widened 73.20 -> 78.50 mm (+6.7 g per robot, Craig 2026-12-11 5:42 PM PT)
    # Now also includes the AK45-10 hip pitch over the MX-64AT (+254 g per robot, sim/sim_mass.py hip_pitch_net_g; OPEN_FLAGS E114, ESTIMATE);
    # before it: S 12.24-14.24, HD-S 13.68-15.83, M 13.30-15.47, HD-M 15.32-17.70, L 14.75-17.12, HD 15.98-18.47.
    want = {"S": (12.50, 14.49), "HD-S": (13.94, 16.09), "M": (13.56, 15.72), "HD-M": (15.58, 17.96), "L": (15.01, 17.37), "HD": (16.23, 18.73)}
    for n, w in want.items():
        lo, hi = M.final(n)
        assert abs(lo - w[0]) < 0.006 and abs(hi - w[1]) < 0.006, n               # final() is not touched by this layer
        g = G.gaps_g(n)
        assert 0 < g[0] < g[1], n
        assert abs(G.complete_kg(n)[1] - hi - g[1] / 1000.0) < 1e-9, n
        assert G.complete_kg(n)[1] < G.CAP_KG - 7.5, n                              # every size stays well under the 27.2 kg cap (HD 7.91 kg with the stage drawn, D9; 7.99 with the 187 g estimate; was 8.0)


def test_gap_lines_are_labeled_and_sourced():
    for n in G.SIZES:
        for label, lo, hi, where, basis in G.lines(n):
            assert 0 <= lo <= hi and where in ("pod", "feed", "ankle", "torso", "elbow") and basis, label
    assert abs(G.toe_g("S")[0] - 42.46) < 0.05                                          # thigh mount, sim/toe_thigh_mount.py mass_com (was 48.97, shank layout)
    lo, hi = G.bank_wire_g()
    assert abs(lo - 47.7) < 0.1 and abs(hi - 63.9) < 0.1


def test_second_contactor_pod_depth_and_s_torso():
    s = G.pod_envelope("S")
    # S torso 116.0 mm: the accepted S torso with the second series contactor (Craig 3:27 AM PT); it was 100.1 mm (Craig 1:40 AM PT), and then the
    # 116 mm pod with the contactor was 15.9 mm over it. Now the pod is flush with the torso (gv depth - torso depth about 0).
    assert abs(s["grown"]["depth"] - 100.0) < 0.1 and abs(s["gv"]["depth"] - 116.0) < 0.1 and s["td"] == 116.0
    assert abs(G.pod_envelope("S", False)["td"] - 70.0) < 1e-9 and abs(s["gv"]["depth"] - s["td"]) < 0.05
    e = G.pod_envelope("M")                                                               # within 1 mm of the torso depth before, 12-13 mm over with the contactor
    assert e["grown"]["depth"] - e["td"] < 1.0 and 12.0 < e["gv"]["depth"] - e["td"] < 13.0
    # HD-S: Craig approved 6:08 PM PT 87.5 mm, pod flush (HN9; it was +11.6 mm, 86.85 mm, at 5:35 PM PT), the pod rule depth: the pod is flush with the torso (margin +0.04 mm)
    e = G.pod_envelope("HD-S")
    assert abs(e["td"] - 87.5) < 1e-9 and 0.0 < e["td"] - e["gv"]["depth"] < 0.1
    for n in ("HD-M", "L", "HD"):
        e = G.pod_envelope(n)
        assert e["gv"]["depth"] < e["td"], n


def test_com_moves_aft_and_s_goes_behind_the_ankle():
    for n in G.SIZES:
        c = G.com(n)
        assert c["complete"][0] < c["record"][0], n
        assert abs(c["complete"][1] - c["record"][1]) < 3.0, n
    # S pod contents centroid 7.5 mm forward by layout (Craig 3:27 AM PT): the dock-convention case (pod stays at the pelvis-bay back wall,
    # com(S, False)) is +0.08 mm at the 100.1 mm torso and +0.13 mm at the accepted 116.0 mm S torso (+97 g of torso shell and skin, in front of the ankle axis).
    # The symmetric-growth convention com(S, True) is -4.0 mm, behind the ankle.
    # With the 2.5:1 ankle pitch stage (Craig 6:31 AM PT 2026-12-10, A1) the dock-convention case is +0.48 mm (was +0.13 mm), still about 0 over the axis.
    # With the stage drawn beside the ankle (Craig 7:53 AM PT, D9) it is +0.61 mm.
    # With the AK45-10 hip pitch over the MX-64AT (+254 g per robot, OPEN_FLAGS E114, ESTIMATE) it is +0.92 mm.
    assert G.com("S")["complete"][0] < 0.0 and abs(G.com("S", False)["complete"][0]) < 1.2


def test_s_torso_deepening_is_in_the_gaps():
    ls = {l[0]: l for l in G.lines("S")}
    row = [l for l in G.lines("S") if l[3] == "torso"][0]
    assert abs(row[1] - 67.9) < 1e-9 and abs(row[2] - 126.1) < 1e-9                      # +97 g +-30 % at the accepted 116.0 mm S torso (was +63 g, 44.1-81.9, at 100.1 mm), docs/mechanical/TORSO_SHELL.md
    assert all([l for l in G.lines(n) if l[3] == "torso"][0][1:3] == (0.0, 0.0) for n in G.SIZES if n != "S") and ls


def test_hds_torso_deepening_is_in_the_gaps():
    """Craig approved 6:08 PM PT: HD-S torso 87.5 mm (75.25 -> 87.5 mm, pod flush), shell and skin +44.2 g +-30 % (bom/articulation.py hds_torso())."""
    import articulation as A
    h = A.hds_torso()
    row = [l for l in G.lines("HD-S") if l[0].startswith("HD-S torso")][0]
    assert abs(h["tot_g"] - 44.22) < 0.05 and abs(row[1] - 0.7 * h["tot_g"]) < 0.1 and abs(row[2] - 1.3 * h["tot_g"]) < 0.1
    assert all([l for l in G.lines(n) if l[0].startswith("HD-S torso")][0][1:3] == (0.0, 0.0) for n in G.SIZES if n != "HD-S")
    assert abs(G.TORSO_D["HD-S"] - A.torso_dims("HD-S")[0]) < 1e-9 and abs(A.torso_dims("HD-S")[0] - (75.25 + A.HDS_TORSO_EXTRA_MM)) < 1e-9
