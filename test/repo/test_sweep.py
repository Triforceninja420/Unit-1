"""Repository hygiene and cross-document consistency (final sweep)."""
import glob
import os
import re
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARCHIVED = ["BUILD", "FRAME", "MASTER_DESIGN", "OPTIMUS_MAP", "UBHP-1", "INDUSTRIAL", "PIPELINE", "TORQUE",
            "MIN_PARTS", "OPTIONAL_SHELL", "VISION", "CONSTITUTION", "FAILURES"]


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def live_docs():
    out = sorted(glob.glob(os.path.join(ROOT, "docs", "**", "*.md"), recursive=True))
    return [p for p in out if os.sep + "archive" + os.sep not in p]


def test_gitignore_and_no_tracked_caches():
    gi = read(".gitignore")
    assert "__pycache__/" in gi and "*.py[cod]" in gi
    if shutil.which("git") and os.path.isdir(os.path.join(ROOT, ".git")):
        out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split("\n")
        assert not [f for f in out if "__pycache__" in f or f.endswith(".pyc")]


def test_archived_docs_are_not_in_docs_root():
    for name in ARCHIVED:
        assert not os.path.exists(os.path.join(ROOT, "docs", name + ".md")), name
        assert os.path.exists(os.path.join(ROOT, "retired", "superseded", "docs", name + ".md")), name
        assert not os.path.exists(os.path.join(ROOT, "docs", "archive", name + ".md")), name


def test_live_doc_headers_follow_one_pattern():
    for p in live_docs():
        first = read(os.path.relpath(p, ROOT)).split("\n")[0]
        name = os.path.basename(p)
        assert first.startswith("# " + name + " \u2014 "), (name, first)


def test_readme_anchors_resolve():
    text = read("README.md")
    slugs = set()
    for m in re.finditer(r"^#{1,6}\s+(.+?)\s*$", text, re.M):
        s = re.sub(r"[^\w\s-]", "", m.group(1).lower()).strip().replace(" ", "-")
        slugs.add(s)
    for a in re.findall(r"\]\(#([^)]+)\)", text):
        assert a in slugs, a


def test_readme_layout_lists_everything():
    text = read("README.md")
    layout = text[text.index("## Repository layout"):text.index("## Check it locally")]
    for d in ("cad", "sim", "firmware", "test", "docs", "bom", ".github"):
        assert "`%s/`" % d in layout, d
    for p in live_docs():
        assert os.path.basename(p) in layout or os.path.basename(p) in text, p
    for name in ARCHIVED:
        assert "`%s`" % name in layout, name


def test_key_numbers_agree_across_documents():
    must = {
        "11.5 V": ["README.md", "docs/overview/SPEC_SHEET.md", "docs/overview/SCALE.md", "docs/overview/SYSTEMS_SPEC.md", "docs/build/FAB_GUIDE.md", "docs/DECISIONS.md", "docs/overview/POLISH_NOTES.md"],
        "40.82 kg": ["README.md", "docs/overview/SPEC_SHEET.md", "docs/overview/SCALE.md", "docs/overview/SYSTEMS_SPEC.md", "docs/overview/DESIGN.md", "docs/overview/LOCKS.md"],
        "3,794.60": ["docs/overview/SCALE.md", "docs/overview/SPEC_SHEET.md", "docs/build/FAB_GUIDE.md", "docs/build/BUILDERS_GUIDE.md"],
        "71": ["docs/overview/SPEC_SHEET.md", "docs/overview/SYSTEMS_SPEC.md", "docs/build/FAB_GUIDE.md"],
        "7.25": ["README.md", "docs/overview/SPEC_SHEET.md", "docs/overview/SCALE.md", "docs/overview/SYSTEMS_SPEC.md", "docs/build/FAB_GUIDE.md"],
        "8.95": ["README.md", "docs/overview/SPEC_SHEET.md", "docs/overview/SCALE.md", "docs/overview/SYSTEMS_SPEC.md"],
        "2.92": ["README.md", "docs/build/FAB_GUIDE.md", "docs/sim/SIM_RESULTS.md"],
        "12.0 V": ["docs/overview/SYSTEMS_SPEC.md", "docs/overview/SPEC_SHEET.md", "docs/overview/SCALE.md"],
        "125 A": ["docs/overview/SYSTEMS_SPEC.md", "docs/DECISIONS.md", "docs/build/FAB_GUIDE.md", "docs/parts/BOM.md", "docs/build/BUILDERS_GUIDE.md"],
        "2 AWG": ["docs/overview/SYSTEMS_SPEC.md", "docs/DECISIONS.md", "docs/parts/BOM.md"],
    }
    for k, files in must.items():
        for f in files:
            assert k in read(f), (k, f)


def test_current_state_docs_have_no_stale_design_values():
    # current-state documents must not describe the retired architecture as current
    current = ["README.md", "docs/overview/SPEC_SHEET.md", "docs/build/FAB_GUIDE.md", "docs/build/BUILDERS_GUIDE.md"]
    for f in current:
        t = read(f)
        for stale in ("36 A", "D24V150F12", "ESP32-CAM", "STM32", "6 V-A", "6 V-B"):
            assert stale not in t, (f, stale)
    for f in ("README.md", "docs/overview/SPEC_SHEET.md", "docs/build/FAB_GUIDE.md", "docs/build/BUILDERS_GUIDE.md"):
        assert "3.5 kg" not in read(f), f
        assert "PROPOSED" not in read(f), f


def test_fuse_count_matches_documents():
    import runpy
    g = runpy.run_path(os.path.join(ROOT, "bom", "build_bom.py"), run_name="bom_module")
    n = sum(int(r["q"][0]) for r in g["rows"] if r["model"].startswith("Littelfuse ATO"))
    assert n == 32
    assert "Fuse count 30" in read("docs/overview/SYSTEMS_SPEC.md")
