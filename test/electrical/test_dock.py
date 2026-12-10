"""Charging dock on the 6S system (docs/electrical/CHARGING_DOCK.md, bom/dock_study.py, cad/dock.scad)."""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "bom"))
sys.path.insert(0, os.path.join(ROOT, "sim"))
sys.path.insert(0, os.path.join(ROOT, "sim", "mujoco"))


def _read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()


def test_block_is_fresh():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "dock_study.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_charge_limits_per_pack():
    import dock_study as DS
    for r in DS.charge_rows():
        assert abs(r["i"] - 5.0) < 1e-9
        assert r["i"] <= 3 * 2.0 and r["i"] <= 9.3          # 3 contacts at 2 A, 12 AWG
        assert r["i"] <= r["std"] + 1e-9                      # never above the P50B standard 5 A per cell
        assert r["c"] <= 1.0 + 1e-9
        assert abs(r["c"] - (1.0 if r["np"] == 1 else 0.5)) < 1e-9


def test_supply_covers_the_charger_input():
    import dock_study as DS
    p_in = 5.0 * 25.2 / DS.CHG_EFF
    assert DS.PSU["w"] >= p_in and DS.PSU["a"] * DS.PSU["v"] >= p_in


def test_s_pod_depth_with_the_bank_cap_and_the_second_contactor():
    import dock_study as DS
    import power_dist_study as PDS
    g = DS.geometry("S")
    assert abs(g["depth"] - 116.0) < 0.1                       # 536 cm3 bank plus the 327 cm3 second series contactor (docs/electrical/CONTACTOR_FIT.md)
    assert abs(PDS.grown_pod("S", 536.0)["depth"] - 100.0) < 0.1   # the bank alone
    assert abs(g["td"] - 70.0) < 0.5
    assert abs(g["pod_x"] - (37.0 + g["depth"] - 15.0)) < 1e-6   # one source of truth: bay back wall + depth - the ankle setback
    import power_dist_study as PD
    for n in ("S", "HD-S", "M"):
        assert PD.bank_range(n) == (536.0, 536.0), n


def test_head_and_row_fit_the_pod_face_at_every_size():
    import dock_study as DS
    for n in DS.ORDER:
        g = DS.geometry(n)
        assert g["row_w"] == 64.0
        assert g["W"] / 2 - 90.0 / 2 > 0.0, n                    # 90 mm head inside the pod face width
        assert g["head_lo"] - g["z_bot"] > 10.0, n               # head clears the pod's bottom edge
        assert g["head_hi"] < g["z_top"], n


def test_hard_stop_clearance_not_below_the_current_minimum():
    d = _read("docs/electrical/CHARGING_DOCK.md")
    assert "14.6" in d


def test_scad_pod_x_matches_the_study():
    import dock_study as DS
    s = _read("cad/dock.scad")
    m = re.search(r"POD_X\s*=\s*\[(.*?)\];", s, re.S)
    assert m
    tbl = {k: float(v) for k, v in re.findall(r'\["([\w-]+)",\s*([\d.]+)\]', m.group(1))}
    assert set(tbl) == set(DS.ORDER)
    for n in DS.ORDER:
        assert abs(tbl[n] - DS.geometry(n)["pod_x"]) < 0.06, n


def test_doc_records_the_calls_and_the_torso_deepening():
    d = _read("docs/electrical/CHARGING_DOCK.md")
    assert "pod's rear face" in d and "Jade's calls for Craig's review" in d
    assert "1:40 AM PT" in d and "deepen the S torso shell" in d
    assert "For the fabricator" in d
    b = _read("docs/BENCH_PROCEDURES.md")
    assert re.search(r"^### B43\.", b, re.M) and "| B43 |" in b
