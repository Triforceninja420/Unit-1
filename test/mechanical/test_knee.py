"""XH540-W150-T knee change (Craig-approved 2026-12-09 10:17 PM PT) and the 27.2 kg limit (10:22 PM PT):
the power bounds re-derive from the stall currents, the BOM carries the two parts, and the docs quote the result."""
import csv
import io
import os

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


def test_power_bounds_rederive_from_stall_currents():
    leg = 2.3 + 4.4 + 4.1 + 4.9                     # hip yaw XM430, hip roll XM540, hip pitch MX-64, knee XH540
    v12 = 2 * leg + 2 * 8.4 + 2 * 10.5
    v6 = 18.0 + 18.0 + 12.1 + 12.1 + 7.3
    batt = (v12 * 11.5 + v6 * 6.0 + 4.2 * 12.0) / 0.9 / 12.0
    assert abs(leg - 15.7) < 1e-9 and abs(v12 - 69.2) < 1e-9 and abs(batt - 115.85) < 0.01
    assert leg < 20 and batt < 125                  # 20 A converter and fuse, 125 A main fuse
    assert 500 >= 1.17 * batt and 180 >= 1.2 * batt  # GV200 contactor 500 A carries the load since the 11:11 PM PT TinyBMS change (136 A requirement); Nexus 180 A (>= 139.1 A)
    spec = read("docs/overview/SYSTEMS_SPEC.md")
    for needle in ("**15.7 A**", "12 V 69.2 A", "about 115.9 A", "139.1 A", "XH540-W150-T"):
        assert needle in spec, needle


def test_bom_has_two_ak45_knees_and_two_xm540_hip_rolls():
    """The AK45-10 V3.0 (Craig 11:37 PM PT 2026-12-09) is the knee in the totals; the XH540-W150-T is an option row outside them."""
    rows = list(csv.DictReader(io.StringIO(read("docs/parts/BOM.csv"))))
    ak = [r for r in rows if "AK45-10 V3.0" in r["part/model"] and r["category"] == "servos" and r["item"].startswith("Knees")]
    assert len(ak) == 1
    ak = ak[0]
    hp = [r for r in rows if "AK45-10 V3.0" in r["part/model"] and r["item"] == "Hip pitch (2)"]   # hip pitch AK45-10 since 2026-12-11 9:59 PM PT
    assert len(hp) == 1 and hp[0]["status"] == "selected" and all(hp[0]["qty_" + s] == "2" for s in ("S", "M", "L", "HD", "HD-S", "HD-M"))
    assert ak["status"] == "selected" and float(ak["unit_price_usd"]) == 155.90
    assert all(ak["qty_" + s] == "2" for s in ("S", "M", "L", "HD", "HD-S", "HD-M"))
    xh = [r for r in rows if "XH540-W150-T" in r["part/model"]][0]
    assert xh["status"] == "OPTION (not in totals)" and xh["line_total_S"] == "" and float(xh["unit_price_usd"]) == 620.89
    xm = [r for r in rows if "XM540-W270-T" in r["part/model"]][0]
    assert xm["qty_S"] == xm["qty_HD"] == "2" and float(xm["unit_price_usd"]) == 482.89


def test_knee_change_is_logged_and_cap_is_27_2():
    d = read("docs/DECISIONS.md")
    assert "Craig-approved knee change (2026-12-09, 10:17 PM PT)" in d and "XH540-W150-T" in d
    assert "27.2 kg (60 lb)" in d and "10:22 PM PT" in d and "For the fabricator" in d
    assert "0.355" in read("cad/knee_assist.scad")
