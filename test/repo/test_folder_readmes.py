"""Every folder README lists every tracked file of its folder (repository reorganisation, Jade's call for Craig's review, 2026-12-10).
Add a row to the folder README when you add a file. Uses `git ls-files`, so untracked build outputs never count."""
import os
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# README -> the folder prefix it covers and whether it covers subfolders
READMES = {
    "docs/README.md": ("docs/", True),
    "sim/README.md": ("sim/", True),
    "sim/mujoco/results/README.md": ("sim/mujoco/results/", True),
    "test/README.md": ("test/", True),
    "bom/README.md": ("bom/", True),
    "cad/README.md": ("cad/", True),
    "hardware/README.md": ("hardware/", True),
}
# sim/README.md lists sim/ and sim/mujoco/ code; the results folder has its own README
EXCLUDE = {"sim/README.md": ("sim/mujoco/results/",)}


def tracked():
    try:
        out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("git not available")
    return [f for f in out.split("\n") if f]


@pytest.mark.parametrize("readme", sorted(READMES))
def test_folder_readme_lists_its_files(readme):
    files = tracked()
    if not files:
        pytest.skip("no git index")
    text = open(os.path.join(ROOT, readme), encoding="utf-8").read()
    prefix, _ = READMES[readme]
    missing = [f for f in files if f.startswith(prefix) and f != readme and os.path.basename(f) != "README.md"
               and not f.startswith(EXCLUDE.get(readme, ("\0",))) and "`%s`" % f not in text]
    assert not missing, "%s does not list: %s" % (readme, ", ".join(missing))
