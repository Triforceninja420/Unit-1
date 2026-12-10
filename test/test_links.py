"""Every file reference in the markdown docs must resolve.

A reference is a backticked path or a markdown link target that ends in a known
file extension. It resolves if it exists relative to the referring file or to the
repo root. Names that are generated outputs or examples are listed in IGNORE.
"""
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = r"(?:md|scad|py|h|cpp|ini|yml|yaml|csv|jpg|png|stl|txt|json)"
TOKEN = re.compile(r"^[A-Za-z0-9_./\-]+\." + EXT + r"$")
IGNORE = {
    "x.stl",
    "BOM_priced.csv",  # priced-BOM working file, kept outside the repo (POLISH_NOTES item 12)
    "/workspace/unit1_common_rules.md",  # the parent's rules file on the box (DECISIONS.md open-flag sweep 6 names it); not a repo file
}


def md_files():
    out = [os.path.join(ROOT, "README.md")]
    out += sorted(glob.glob(os.path.join(ROOT, "docs", "*.md")))
    out += sorted(glob.glob(os.path.join(ROOT, "docs", "archive", "*.md")))
    return out


def refs(text):
    for m in re.finditer(r"`([^`\n]+)`", text):
        yield m.group(1)
    for m in re.finditer(r"\]\(([^)\s#]+)(?:#[^)]*)?\)", text):
        if not m.group(1).startswith(("http://", "https://", "mailto:")):
            yield m.group(1)


def test_file_references_resolve():
    bad = []
    for f in md_files():
        base = os.path.dirname(f)
        for t in refs(open(f, encoding="utf-8").read()):
            if not TOKEN.match(t) or t in IGNORE:
                continue
            where = [base, ROOT]
            if "/" not in t:  # a bare source file name may live in a source directory
                where += [os.path.join(ROOT, d) for d in ("cad", "sim", "test", "bom", "firmware", "firmware/include", "firmware/src")]
            if not any(os.path.exists(os.path.join(w, t)) for w in where):
                bad.append((os.path.relpath(f, ROOT), t))
    assert not bad, bad


def test_code_comments_point_at_existing_docs():
    cfg = open(os.path.join(ROOT, "firmware", "include", "config.h"), encoding="utf-8").read()
    for t in re.findall(r"docs/[A-Za-z0-9_/\-]+\.md", cfg):
        assert os.path.exists(os.path.join(ROOT, t)), t


def test_archived_docs_exist():
    for n in "BUILD FRAME MASTER_DESIGN OPTIMUS_MAP UBHP-1 INDUSTRIAL PIPELINE TORQUE MIN_PARTS OPTIONAL_SHELL VISION CONSTITUTION FAILURES".split():
        assert os.path.exists(os.path.join(ROOT, "docs", "archive", n + ".md")), n
