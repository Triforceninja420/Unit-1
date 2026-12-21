"""Every file reference in the markdown docs must resolve.

A reference is a backticked path or a markdown link target that ends in a known
file extension. It resolves if it exists relative to the referring file or to the
repo root. Names that are generated outputs or examples are listed in IGNORE.

docs/DECISIONS.md is append-only, so its older entries keep the paths the files had before the
repository reorganisation; those resolve through the old-to-new table in docs/MOVED_FILES.md.
"""
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXT = r"(?:md|scad|py|h|cpp|ini|yml|yaml|csv|jpg|png|stl|txt|json)"
TOKEN = re.compile(r"^[A-Za-z0-9_./\-]+\." + EXT + r"$")
IGNORE = {
    "x.stl",
    "BOM_priced.csv",  # priced-BOM working file, kept outside the repo (POLISH_NOTES item 12)
    "/workspace/unit1_common_rules.md",  # the parent's rules file on the box (DECISIONS.md open-flag sweep 6 names it); not a repo file
    "docs/img/roadmap/fullsize_male_female_sml_comparison.png",  # Roadmap Step 3 visual named in an older docs/DECISIONS.md entry; the PNG was never committed (the push path takes text files only) and docs/DECISIONS.md is append-only
}
APPEND_ONLY = os.path.join("docs", "DECISIONS.md")
MOVED = os.path.join("docs", "MOVED_FILES.md")
SOURCE_DIRS = ("cad", "sim", "test", "bom", "firmware", "firmware/include", "firmware/src")


def md_files():
    out = [os.path.join(ROOT, "README.md")]
    out += sorted(glob.glob(os.path.join(ROOT, "docs", "**", "*.md"), recursive=True))  # every folder under docs/, archive included
    return out


def moved_table():
    """Old path -> new path, read from docs/MOVED_FILES.md."""
    out = {}
    p = os.path.join(ROOT, MOVED)
    if os.path.exists(p):
        for m in re.finditer(r"^\|\s*`([^`]+)`\s*\|\s*`([^`]+)`\s*\|", open(p, encoding="utf-8").read(), re.M):
            out[m.group(1)] = m.group(2)
    return out


def refs(text):
    for m in re.finditer(r"`([^`\n]+)`", text):
        yield m.group(1)
    for m in re.finditer(r"\]\(([^)\s#]+)(?:#[^)]*)?\)", text):
        if not m.group(1).startswith(("http://", "https://", "mailto:")):
            yield m.group(1)


def find_all_dirs():
    """Every directory under the repo root that holds files a bare name may live in (cad/, sim/mujoco/, test/<group>/ ...)."""
    out = []
    for d in SOURCE_DIRS + ("docs",):
        for dp, _, _ in os.walk(os.path.join(ROOT, d)):
            out.append(dp)
    return out


def test_file_references_resolve():
    bad = []
    table = moved_table()
    old_names = {os.path.basename(o) for o in table}
    for f in md_files():
        rel = os.path.relpath(f, ROOT)
        if rel == MOVED:
            continue  # that page names the old paths on purpose
        base = os.path.dirname(f)
        for t in refs(open(f, encoding="utf-8").read()):
            if not TOKEN.match(t) or t in IGNORE:
                continue
            where = [base, ROOT]
            if "/" not in t:  # a bare source file name may live in a source directory
                where += [os.path.join(ROOT, d) for d in SOURCE_DIRS]
            if any(os.path.exists(os.path.join(w, t)) for w in where):
                continue
            if rel == APPEND_ONLY and (t in table or os.path.basename(t) in old_names):
                continue  # an older entry written before the move
            bad.append((rel, t))
    assert not bad, bad


def test_code_comments_point_at_existing_docs():
    cfg = open(os.path.join(ROOT, "firmware", "include", "config.h"), encoding="utf-8").read()
    for t in re.findall(r"(?<![A-Za-z0-9_/])docs/[A-Za-z0-9_/\-]+\.md", cfg):
        assert os.path.exists(os.path.join(ROOT, t)), t


def test_archived_docs_exist():
    for n in "BUILD FRAME MASTER_DESIGN OPTIMUS_MAP UBHP-1 INDUSTRIAL PIPELINE TORQUE MIN_PARTS OPTIONAL_SHELL VISION CONSTITUTION FAILURES".split():
        assert os.path.exists(os.path.join(ROOT, "retired", "superseded", "docs", n + ".md")), n


def test_moved_table_points_at_real_files():
    table = moved_table()
    assert table, "docs/MOVED_FILES.md has no rows"
    for old, new in table.items():
        assert os.path.exists(os.path.join(ROOT, new)), (old, new)
        assert not os.path.exists(os.path.join(ROOT, old)), ("old path is back", old)
