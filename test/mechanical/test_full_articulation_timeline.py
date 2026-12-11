"""Full articulation at every size (Craig 2026-12-11, bom/full_articulation_timeline.py, docs/articulation/CHEST_AND_ARMS.md section 7.1):
the generated block is fresh, the stage fills agree with bom/articulation.py, and the sourced growth rates keep their order."""
import math
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "bom"))
import articulation as A  # noqa: E402
import full_articulation_timeline as F  # noqa: E402


def test_block_fresh():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "bom", "full_articulation_timeline.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_fills_match_articulation_model():
    # L and HD already build hands (full) and the spine bend: S1 is the as-built fill
    for n in ("L", "HD"):
        assert abs(F.fill(n, "S1") - A.build(n)["final"]["frac"]) < 1e-9
    # S3 at L / HD equals the 'all nine' fill of the generated table in CHEST_AND_ARMS.md (177 %)
    assert round(100 * F.fill("L", "S3")) == 177
    # a bigger stage never fits better
    for n in A.SIZES:
        assert F.fill(n, "S1") < F.fill(n, "S2") < F.fill(n, "S3")


def test_shrink_factor_brings_fill_to_100_percent():
    for n in A.SIZES:
        for st in ("S2", "S3"):
            k = F.k_needed(n, st)
            assert k is not None and 0 < k < 1
            s, f, sp = F.parts(n, st)
            assert abs((k * sum(s.values()) + sum(f.values())) / sp - 1.0) < 1e-9


def test_rates_and_years():
    r = F.rates()
    assert 0 < r["slow"] < r["mid"] < r["fast"] < 0.2
    assert F.year_for(0.5, 0.10) == 2026 + math.ceil(math.log(2) / math.log(1.1))
    assert F.year_for(1.0, 0.1) == F.BASE_YEAR
    for n in A.SIZES:      # pulling every lever never makes a size need a harder shrink
        ks = [F.k_needed(n, "S3", **kw) for _, kw in F.LEVERS]
        assert all(a < b for a, b in zip(ks, ks[1:])), n


def test_sources_present():
    for row in F.DATA:
        assert row[7].startswith("http") or row[7].startswith("sim/"), row[0]
    for row in F.BIG:
        assert row[4].startswith("http"), row[0]


# ---- pod relocation study (docs/articulation/POD_RELOCATION_STUDY.md) ----
def test_pod_plan_sums_to_demand_and_stays_in_spaces():
    for n in A.SIZES:
        dem = F.demand_shell(n)
        pl = F.plan(n, dem)
        assert abs(pl["bay"] + pl["band"] + pl["pod"] - dem) < 1e-6, n
        assert 0 <= pl["bay"] <= F.bay_free(n)[0] + 1e-9
        assert 0 <= pl["band"] <= F.band_free(n)["free"] + 1e-9


def test_pod_out_always_helps_and_lowers_com():
    for n in A.SIZES:
        for st in ("S1", "S2", "S3"):
            assert F.chest_B(n, st, F.removed_by_plan(n, st))[0] < F.chest_B(n, st)[0], (n, st)
        pl = F.plan(n, F.demand_shell(n))
        zs = (pl["bay"] * F.Z_BAY + pl["band"] * F.Z_BAND + pl["pod"] * F.Z_POD) / F.demand_shell(n)
        assert 0.5 < F.com_drop(n, zs) < 5.0, n     # millimetres: a small, positive drop


def test_pod_fits_without_outline_change_only_at_the_big_sizes():
    for n in ("HD-M", "L", "HD"):
        assert F.plan(n, F.demand_shell(n))["pg"]["torso_grow"] == 0.0
    for n in ("S", "HD-S", "M"):
        assert F.plan(n, F.demand_shell(n))["pg"]["torso_grow"] > 0.0


def test_shell_basis_k_consistent():
    for n in A.SIZES:
        rem = F.removed_by_plan(n, "S3")
        k = F.k_needed_B(n, "S3", rem)
        assert k is not None and 0 < k < 1
