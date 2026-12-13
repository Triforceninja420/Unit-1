"""Six-foot L decoupling guard (decoupling D7, Craig's go 4:39 PM PT Dec 12, 2026): the active six-foot L code, data and docs must not
depend on the small-scale retire-candidate files (retired/README.md, "Left in place, retire-candidate"). The walking controller in sim/mujoco
(w3, w4, dcm_walk, eval_sets8 and the rest of its import closure) is a shared core and is allowed; the small-L k = 1 regression is kept.
Frozen records are exempt: sim/unit1_L_fullsize_6ft_base.json and docs/overview/FULLSIZE_SMALL_L_REFERENCE.md name their small-scale sources."""
import ast
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SIM_DIRS = [os.path.join(ROOT, "sim"), os.path.join(ROOT, "sim", "mujoco")]
SIX_FOOT_MODULES = ["six_foot_retune", "six_foot_ankle_envelope", "six_foot_shank_taper"]
# small-scale modules the six-foot path must not import (directly or through the shared core)
BANNED_MODULES = {"variants", "size_ladder", "build_model", "sim_mass", "unit1_sim", "joint_stops", "walk_speed_requirements",
                  "actuator_sizing_literal", "torque_budget_realistic", "budget", "run_sim"}
# known remaining edge, pending: six_foot_retune imports rsu_ankle for the RSU 628.5 kg gap probe (rsu_ankle runs bom/parallel_ankle_rsu.py,
# which reaches sim/variants.py). Dropping it (D5) was stopped: it shifts the small-L k = 1 regression clear_mm by 0.1 mm in 6 of 19 runs.
# The closure does not descend into a pending module; remove it from PENDING once the edge is cut.
PENDING = {"rsu_ankle": {"six_foot_retune"}}
# retire-candidate paths (prefixes) that six-foot files must not cite
RETIRE_PATHS = ["sim/variants.py", "sim/custom_model.json", "sim/actuator_sizing_literal.py", "sim/torque_budget_realistic.py",
                "sim/mujoco/size_ladder.py", "sim/mujoco/build_model.py",
                "docs/overview/SIZE_LADDER_PROPOSAL.md", "docs/overview/SCALE.md", "docs/overview/SPEC_SHEET.md",
                "docs/overview/SYSTEMS_SPEC.md", "docs/overview/DIMENSION_SHEET.md", "docs/overview/DESIGN.md",
                "docs/overview/SAFETY.md", "docs/overview/POLISH_NOTES.md", "docs/build/", "docs/parts/",
                "docs/mechanical/GAIT_GAP_PROPOSAL.md", "docs/mechanical/AK45_DEEP_KNEE_PROPOSAL.md",
                "docs/mechanical/ELBOW_UPGRADE_STUDY.md", "docs/mechanical/ANKLE_STAGE.md", "docs/mechanical/ANKLE_JOINT.md",
                "docs/mechanical/GEARED_ANKLE_STUDY.md", "docs/mechanical/ANKLE_LINKAGE_STUDY.md",
                "docs/mechanical/KNEE_ROM_155_STUDY.md", "docs/articulation/", "docs/BENCH_PROCEDURES.md", "docs/optimization/",
                "docs/sim/CUSTOM_MODEL_SOFTWARE_TRACK.md", "bom/"]
SIX_FOOT_FILES = ["sim/unit1_L_fullsize_6ft.json", "sim/mujoco/six_foot_retune.py", "sim/mujoco/six_foot_ankle_envelope.py",
                  "sim/mujoco/six_foot_shank_taper.py", "test/sim/test_unit1_L_fullsize_6ft.py",
                  "docs/mechanical/SLOT_MAP_6FT_L.md", "docs/overview/FULLSIZE_MASS_BUDGET.md", "docs/overview/FULLSIZE_SIZE_LADDER.md"]


def _path(mod):
    for d in SIM_DIRS:
        p = os.path.join(d, mod + ".py")
        if os.path.exists(p):
            return p
    return None


def _imports(src):
    out = set()
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Import):
            out |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module:
            out.add(n.module.split(".")[0])
    return out


def closure():
    seen, todo = {}, list(SIX_FOOT_MODULES)
    while todo:
        m = todo.pop()
        p = _path(m)
        if m in seen or p is None or m in PENDING:
            continue
        src = open(p).read()
        seen[m] = src
        todo += sorted(_imports(src))
    return seen


def test_six_foot_modules_exist():
    for m in SIX_FOOT_MODULES:
        assert _path(m), m


def test_import_closure_has_no_small_scale_module():
    c = closure()
    bad = sorted(set(c) & BANNED_MODULES)
    assert not bad, bad


def test_pending_edges_only_where_known():
    c = closure()
    for mod, allowed in PENDING.items():
        users = {m for m, src in c.items() if mod in _imports(src)}
        assert users <= allowed, (mod, sorted(users - allowed))


def test_import_closure_runs_no_bom_script():
    for m, src in closure().items():
        assert not re.search(r"run_path\([^)]*['\"]bom['\"]", src), m


def test_six_foot_files_cite_no_retire_candidate():
    hits = []
    for f in SIX_FOOT_FILES:
        text = open(os.path.join(ROOT, f)).read()
        for p in RETIRE_PATHS:
            if re.search(r"(?<![\w/])" + re.escape(p), text):
                hits.append((f, p))
    assert not hits, hits


def test_six_foot_models_are_in_repo():
    for d in ("small_L_pass8", "six_foot_L_scenarioC"):
        for f in ("unit1_L.xml", "unit1_L.meta.json"):
            assert os.path.exists(os.path.join(ROOT, "sim", "mujoco", "models", d, "clrfull_L", f)), (d, f)
