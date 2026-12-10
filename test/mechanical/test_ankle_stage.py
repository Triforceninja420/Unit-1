"""docs/mechanical/ANKLE_STAGE.md carries the numbers bom/ankle_stage.py computes, and the stage CAD and BOM rows exist."""
import os
import runpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = runpy.run_path(os.path.join(ROOT, "bom", "ankle_stage.py"), run_name="ankle_stage_module")


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def test_stage_numbers_in_the_document():
    doc = read("docs/mechanical/ANKLE_STAGE.md")
    jt = A["joint_torques"]()
    assert A["ratio"]() == 2.5 and A["center_distance"]() == 35.0
    for v in ("%.2f N·m" % jt["stall"], "%.2f N·m" % jt["cont"], "%.0f °/s" % A["joint_speed_dps"](), "%.2f" % A["stiffness_scale"]()):
        assert v in doc, v
    lm = A["lost_motion_deg"]()
    assert "%.2f–%.2f°" % (lm["total_lo"], lm["total_hi"]) in doc
    assert "%.0f g" % A["stage_mass_g"]() in doc
    assert "$%.2f" % A["per_robot"]()["cost"] in doc
    assert "%.0f g" % A["per_robot"]()["mass_g"] in doc or "%.3f" % (A["per_robot"]()["mass_g"] / 1000) in doc


def test_stage_is_craigs_pitch_pick_at_all_sizes_and_keeps_the_sts3250():
    # Craig 2026-12-10 6:31 AM PT, ankle pick A1: the stage on the pitch servo at all six sizes (was: failed his condition, option only)
    doc = read("docs/mechanical/ANKLE_STAGE.md")
    assert "CRAIG'S PICK A1" in doc.splitlines()[0] and "ALL SIX SIZES" in doc.splitlines()[0]
    assert "APPROVED PENDING SIM STEP 3" not in doc
    src = read("bom/build_bom.py")
    assert "failed craig's condition" not in src.lower() and "Craig 6:31 AM PT A1" in src
    assert 'Ankle pitch stage pinion, 1 per ankle (2 per robot, all six sizes; Craig 6:31 AM PT A1)","KHK SS1-20' in src
    assert "pending sim step 3" not in src.lower()
    assert "Feetech STS3250 (ST-3250-C001, 12 V)" in src          # the servo row is not removed


def test_cad_is_consistent_with_the_calculation():
    scad = read("cad/ankle_stage.scad")
    assert "z_in   = 20;" in scad and "z_out  = 50;" in scad and "m      = 1.0;" in scad
    assert "face   = 10;" in scad


def test_hds_pack_fits_the_139_mm_torso():
    """Craig 11:43 PM PT: HD-S carries the 6S1P of 6 x P50B (was the 4S2P, 136.7 mm); core set 123.1 mm, TinyBMS slot fits (docs/electrical/POWER_6S.md s1)."""
    import sys
    sys.path.insert(0, os.path.join(ROOT, "bom"))
    sys.path.insert(0, os.path.join(ROOT, "sim"))
    import pelvis_packaging as P
    s, H = P.EXTRA["HD-S"]["s"], P.EXTRA["HD-S"]["H"]
    W, D = 0.191 * H, 70.0 * s
    assert P.HDS_PACK is P.PACK_6S1P_BUILD
    for pack, want in ((P.PACK_4S2P_BUILD, 136.7), (P.PACK_6S1P_BUILD, 123.1)):
        its = [pack] + [i for i in P.COMMON if i[0].startswith(P.CORE) and not i[0].startswith("Enepaq")]
        vol = sum(P.vol(i) for i in its)
        tallest = max(P.fit_height(i[1], W, D) for i in its)
        h = max(vol * 1000.0 / (W * D * P.PACK_EFF), tallest + P.FLOOR_MM)
        assert abs(h - want) < 0.1 and h < 0.288 * H
        assert abs(P.extra_core("HD-S", pack)["h"] - h) < 1e-9
    ok, spare = P.slot_check("HD-S", h)
    assert ok and abs(spare - 13.60) < 0.05
    doc = read("docs/overview/SIZE_LADDER_PROPOSAL.md")
    assert "123.1 mm" in doc and "$11,124.24" in doc and "11.80–13.63" in doc and "136.7 mm" in doc
    assert 'for n in ("S", "M", "HD-S", "HD-M")' in read("sim/variants.py")
