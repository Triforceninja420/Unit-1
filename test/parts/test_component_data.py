"""docs/parts/COMPONENT_DATA.md: the sourced numbers are the ones in the opened documents, the generated block is current, and the
head-load estimates keep their stated order of magnitude (JAD-64)."""
import math
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "bom"))
import component_data as C  # noqa: E402


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def test_generated_block_is_current():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "component_data.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_sourced_servo_numbers():
    doc = read("docs/parts/COMPONENT_DATA.md")
    assert abs(60.0 / C.STS3032["t60_s_6v"] - 666.7) < 0.1                     # 0.09 s per 60 deg at 6 V
    assert C.STS3032["rated_kgcm_6v"] == 1.5 and C.STS3032["stall_kgcm_6v"] == 4.5
    for frag in ["-15 to +70 C", "-20 to +60 C", "-10 to +60 C", "-5 to +80 C", "**30 mA**", "**180 mA**", "0.222 s / 60 deg",
                 "**900 %**", "34 psi (SD 6) unprimed, 157 psi (SD 70)", "0.18 W/m.K", "615", "2028"]:
        assert frag in doc, frag


def test_every_source_has_an_https_url_and_the_doc_names_it():
    doc = read("docs/parts/COMPONENT_DATA.md")
    rows = [l for l in doc.splitlines() if re.match(r"\| [FRSP]\d\w? \|", l)]
    assert len(rows) >= 20
    for l in rows:
        assert re.search(r"https://\S+", l), l


def test_syllable_rates_are_the_published_means():
    assert C.SYL_RATE["English"] == 6.19 and C.SYL_RATE["Japanese (fastest mean)"] == 7.84 and C.SYL_RATE["Mandarin (slowest mean)"] == 5.18


def test_lip_sync_speed_is_not_the_limit_for_a_speech_sized_mouth():
    w_nl = 60.0 / C.STS3032["t60_s_6v"]
    a = C.jaw_angle_pp_deg(C.GAPE_HI_MM)
    assert abs(C.jaw_angle_pp_deg(C.GAPE_MEAN_MM) - 4.59) < 0.02 and abs(a - 7.65) < 0.05
    assert math.pi * 7.84 * a / w_nl < 0.30                                   # fastest mean rate, largest normal gape
    assert math.pi * 7.84 * 30.0 / w_nl > 1.0                                 # a 30 deg mouth cannot be followed at that rate


def test_jaw_load_is_dominated_by_the_skin_not_the_mass():
    for n in C.ORDER:
        t = C.jaw_torques(n, 7.65, 7.84, 0.3)
        assert t["skin"] > 20 * (t["grav"] + t["dyn"]), n
        e = C.jaw_torques(n, 7.65, 7.84, 0.3, "Ecoflex 00-30")
        assert abs(e["skin"] / t["skin"] - 10.0 / 22.0) < 1e-9


def test_neck_and_eye_margins():
    for n in C.ORDER:
        tn, pk = C.nod_torque(n, 20.0, 2.0, 2)
        assert C.kgcm(tn) < C.STS3215["rated_kgcm_6v"] / 4.0, n               # at least 4x under rated at the high-mass case
        assert pk < 0.6 * 60.0 / C.STS3215["t60_s_6v"], n
    assert C.kgcm(C.eye("S", 16.0)["tau"]) < 1e-3 * C.STS3032["rated_kgcm_6v"] * 10


def test_pointer_in_systems_spec_and_readme_row():
    assert "docs/parts/COMPONENT_DATA.md" in read("docs/overview/SYSTEMS_SPEC.md")
    assert "docs/parts/COMPONENT_DATA.md" in read("README.md")


def test_lip_patch_extent_is_tied_to_the_jaw_travel():
    for n in C.ORDER:
        p = C.patch(n)
        assert abs(p["g18"] / p["hp"] - 0.20) < 1e-9, n                          # design strain 20 % at the 18 mm gape
        assert abs(p["eps_mean"] - 0.12) < 1e-9, n
        assert abs(p["g18"] - C.GAPE_HI_MM * C.H_MM[n] / 1750.0) < 1e-9
        assert abs(p["overall"] - (p["hp"] + 20.0)) < 1e-9
    assert abs(C.patch("S")["hp"] - 23.1) < 0.05 and abs(C.patch("HD")["hp"] - 30.0) < 0.05


def test_lip_patch_jaw_load_is_under_rated_and_speed_is_not_the_limit():
    for n in C.ORDER:
        q = C.patch_jaw(n)
        assert C.kgcm(q["total"]) < C.STS3032["rated_kgcm_6v"], n                # 31-56 % of rated
        ds = C.jaw_torques(n, C.jaw_angle_pp_deg(C.GAPE_HI_MM), 7.84, 0.3, "Dragon Skin 10")
        assert q["total"] < 0.35 * ds["total"], n                                # well below the earlier Dragon Skin 10 bound
        need = math.pi * 7.84 * C.jaw_angle_pp_deg(C.GAPE_HI_MM)
        assert need / C.droop_speed(q["total"]) < 0.40, n
        assert q["bond_shear"] < 0.01 and 1.0 < q["force"] < 2.0


def test_craig_lip_patch_decision_is_recorded():
    for rel in ("docs/parts/COMPONENT_DATA.md", "docs/overview/SYSTEMS_SPEC.md", "docs/DECISIONS.md"):
        t = read(rel)
        assert "Ecoflex 00-30 lip patch" in t and "Craig" in t, rel
    assert "Craig's decision" in read("docs/DECISIONS.md")
    assert "### B41." in read("docs/BENCH_PROCEDURES.md")


def test_scale_c018_cells_are_filled():
    t = read("docs/overview/SCALE.md")
    assert "C018 idle TBD" not in t and "C018 TBD" not in t
    assert "C018 idle 0.120 A" in t and "C018 0.720 A" in t
