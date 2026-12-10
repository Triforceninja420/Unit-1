"""bom/ankle_linkage_study.py, cad/ankle_linkage.scad and docs/mechanical/ANKLE_LINKAGE_STUDY.md agree; the kinematics close."""
import math
import os
import re
import runpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
K = runpy.run_path(os.path.join(ROOT, "bom", "ankle_linkage_study.py"), run_name="ankle_linkage_study_module")


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


DOC = read("docs/mechanical/ANKLE_LINKAGE_STUDY.md")
SUM = {n: K["summary"](n) for n in K["ORDER"]}


def test_scad_constants_match_the_script():
    scad = read("cad/ankle_linkage.scad")
    rows = re.findall(r'\["([\w-]+)",\s*([\d.]+),\s*(\d+)\]', scad)
    assert len(rows) == 6
    for name, s, H in rows:
        v = K["VARIANTS"][name]
        assert (float(s), float(H)) == (v[0], float(v[2])), name
    p = {m.group(1): float(m.group(2)) for m in re.finditer(r"\b(ys|zs|c|a|b|rc)\s*=\s*(-?[\d.]+)\s*(?:\*\s*s)?\s*[;,]", scad)}
    assert p["ys"] == K["Y_S"] and p["zs"] == K["Z_S"] and p["c"] == K["ATT_BELOW_U"]
    assert re.search(r"a = %g \* s;" % K["A_K"], scad) and re.search(r"rc = %g \* s;" % K["RC_K"], scad)
    assert "h_u = z_deck + %g;" % K["H_U_ABOVE_DECK"] in scad


def test_neutral_pose_is_the_zero_crank_angle_and_the_ik_closes():
    for n in K["ORDER"]:
        P = K["params"](n)
        Lr = K["rod_length"](P)
        al = K["crank_angles"](P, 0.0, 0.0, Lr)
        assert max(abs(a) for a in al) < 1e-9, n
        for th, ph in ((50, -20), (-20, 15), (-10, -35), (20, 5)):
            t, p = math.radians(th), math.radians(ph)
            al = K["crank_angles"](P, t, p, Lr)
            assert al is not None
            R = K["_mm"](K["_rot_y"](t), K["_rot_x"](p))
            for sg, a_ in zip((1, -1), al):
                Ap = K["_mv"](R, (P["a"], sg * P["b"], -P["c"]))
                B = (P["a"], sg * (P["ys"] + P["rc"] * math.cos(a_)), P["zs"] + P["rc"] * math.sin(a_))
                assert abs(math.dist(Ap, B) - Lr) < 1e-6, (n, th, ph)


def test_joint_height_is_near_the_sim_ankle_point_and_far_below_the_drawn_pitch_axis():
    for n, S in SUM.items():
        assert 0.6 < S["dh_sim"] < 3.6, n
        assert S["h_u"] < 25.0 < S["P"]["L"]["h_p"] - 39.0, n


def test_range_torque_and_speed_figures():
    for n, S in SUM.items():
        an = S["an"]
        assert an["total"] == 165 and an["covered"] >= 160, n          # at most 5 corner poses lost
        assert all(m[0] <= -15 and m[1] <= -30 for m in an["missing"]), n   # only the dorsiflexion + inversion corner
        assert abs(an["neutral"]["k_pitch"] - 5 / 3) < 0.01, n         # crank 18 s over attach 15 s, two rods
        assert an["neutral"]["k_roll"] > 2.0, n
        assert 0.85 * 1 < an["k_min"][0] < 1.1, n                      # weakest pitch pose vs stock stall
        assert an["k_min"][0] * K["T_STALL"] > 4.13 and an["swing_max"] <= K["ALPHA_MAX"], n
        assert S["rod_pcr"] > 5 * S["rod_f"], n                         # rod buckling margin


def test_part_counts():
    assert K["part_counts"]() == (14, 28)


def test_backlash_adds_the_play_terms():
    for n, S in SUM.items():
        assert S["back_l"][0] > S["back_d"] and S["back_l"][1] > S["back_d"], n


def test_document_carries_the_script_numbers():
    for n, S in SUM.items():
        row = [l for l in DOC.splitlines() if l.startswith("| " + n + " ") and "%.2f" % S["h_u"] in l]
        assert row, n
        assert "%d / %d" % (S["an"]["covered"], S["an"]["total"]) in DOC
        for v in ("%.1f" % S["mass_l"], "%.1f" % S["mass_d"], "%.2f" % S["l2_l"], "%.1f" % S["width_l"], "%.3f" % (S["I_l"] * 1e3),
                  "%.2f" % (S["an"]["k_min"][0] * K["T_STALL"]), "%.2f" % (S["an"]["neutral"]["k_roll"] * K["T_STALL"])):
            assert v in DOC, (n, v)
        assert "%.2f / %.2f" % tuple(S["back_l"]) in DOC, n
    assert "**%d direct, %d linkage**" % K["part_counts"]() in DOC


def test_document_structure_and_rules():
    assert DOC.startswith("# ANKLE_LINKAGE_STUDY.md \u2014 ")
    for h in ("## 1. Verdict", "## 7. Why this verdict", "## 9. Jade's calls", "## 10. Needs Craig's OK", "## 11. For the fabricator",
              "## 12. Reproduce"):
        assert h in DOC, h
    assert "Keep direct drive as the design of record" in DOC and "ESTIMATE" in DOC
    assert not re.search(r"\$\s?\d", DOC), "no prices"
    fab = DOC[DOC.index("## 11. For the fabricator"):DOC.index("## 12. Reproduce")]
    assert "Craig" in DOC[DOC.index("## 10."):DOC.index("## 11.")] and "Craig" not in fab.split("(not Craig's items)")[1]
