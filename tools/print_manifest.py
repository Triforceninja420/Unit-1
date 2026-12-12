#!/usr/bin/env python3
"""Print manifest for Unit-1: every printed part, per size, from the SCAD files.

STL exports are git-ignored, so this script is the record of what to print. It exports each
printed part with OpenSCAD (``--hardwarnings``), measures the solid volume and the bounding box of
the exported STL, and writes the tables of ``docs/parts/PRINT_MANIFEST.md`` between the markers
``<!-- PRINT_MANIFEST:BEGIN -->`` and ``<!-- PRINT_MANIFEST:END -->``.

Usage (from the repo root):
    python3 tools/print_manifest.py            # print the generated block
    python3 tools/print_manifest.py --write    # re-measure (about 5 min), rewrite docs/parts/print_manifest.json and the doc block
    python3 tools/print_manifest.py --check    # fast: exit 1 if the doc block differs from docs/parts/print_manifest.json
    python3 tools/print_manifest.py --stale    # fast: which SCAD files changed since the measurements
    python3 tools/print_manifest.py --json     # re-measure and print the measurements

Needs the ``openscad`` binary (2021.01 used). Standard library only.

Volumes are rendered solid volumes (cm3). Masses are ESTIMATES: volume x density
(Tough 2000 1.20 g/cm3 post-cured, docs/build/FAB_GUIDE.md section 2; PETG 1.27 g/cm3, docs/parts/BOM.md dock row).
Supports, rafts and failed prints are not included. Print times are ESTIMATES from stated
assumptions (see the doc, section 3); no printer speed is sourced in the repo.

Parts drawn only at S (hands, toes, forefeet, thumb turret) are scaled x s^3, the rule of
docs/overview/SCALE.md ("Mass scaling"). The shoulder block is drawn at one size for all sizes
(servo pockets do not scale, docs/overview/SCALE.md); the hip block is drawn per size since the AK45-10 hip pitch
redraw (its motor cup wall follows the knee block's 3.4 x s x k rule, docs/mechanical/HIP_BLOCK_AK45.md).
"""
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAD = os.path.join(ROOT, "cad")
DOC = os.path.join(ROOT, "docs", "parts", "PRINT_MANIFEST.md")
BEGIN = "<!-- PRINT_MANIFEST:BEGIN -->"
END = "<!-- PRINT_MANIFEST:END -->"

SIZES = ["S", "HD-S", "M", "HD-M", "L", "HD"]
SCALE = {"S": 1.00, "HD-S": 1.075, "M": 1.15, "HD-M": 1.225, "L": 1.30, "HD": 1.30}

DENSITY = {"Tough 2000": 1.20, "PETG": 1.27}   # g/cm3

# Print-time assumptions (ESTIMATES, no sourced printer speed):
#   SLA (Form 3 class): layer 0.100 mm, 12 s per layer -> 30 mm of build height per hour, plus 10 min per build.
#   FDM (dock, PETG): 25 cm3 of solid per hour, plus 10 min per build.
SLA_LAYER_MM = 0.100
SLA_S_PER_LAYER = 12.0
FDM_CM3_PER_H = 25.0
SETUP_MIN = 10.0
SLA_PLATE = (145.0, 145.0)     # Form 3 build area, mm (Formlabs)
FDM_PLATE = (220.0, 220.0)     # 220 x 220 mm bed, docs/build/FAB_GUIDE.md section 2 dock note

JOINTS = ["hip_pitch", "hip_roll", "hip_yaw", "shoulder_roll", "shoulder_pitch", "shoulder_yaw",
          "elbow", "forearm_roll", "wrist_flex", "wrist_dev", "neck_tilt", "head_yaw"]
# stop sets per robot: limb joints left and right (2), neck tilt and head yaw single (1)
JOINT_QTY = {j: (1 if j in ("neck_tilt", "head_yaw") else 2) for j in JOINTS}


def scad(path):
    return os.path.join(CAD, path)


# ---------------------------------------------------------------- STL reading
def read_stl(path):
    d = open(path, "rb").read()
    if d[:5] == b"solid" and b"facet" in d[:400]:
        verts = []
        for line in d.splitlines():
            p = line.split()
            if p and p[0] == b"vertex":
                verts.append(tuple(float(x) for x in p[1:4]))
        return [tuple(verts[i:i + 3]) for i in range(0, len(verts) - 2, 3)]
    tris = []
    n = struct.unpack("<I", d[80:84])[0]
    for i in range(n):
        f = struct.unpack("<12fH", d[84 + i * 50:134 + i * 50])
        tris.append((f[3:6], f[6:9], f[9:12]))
    return tris


def shells(tris):
    """Split a triangle soup into connected shells (shared vertices)."""
    parent = list(range(len(tris)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    seen = {}
    for i, t in enumerate(tris):
        for v in t:
            k = tuple(round(c, 4) for c in v)
            if k in seen:
                a, b = find(i), find(seen[k])
                if a != b:
                    parent[a] = b
            else:
                seen[k] = i
    groups = {}
    for i, t in enumerate(tris):
        groups.setdefault(find(i), []).append(t)
    return list(groups.values())


def volume_cm3(tris):
    v = 0.0
    for a, b, c in tris:
        v += (a[0] * (b[1] * c[2] - b[2] * c[1])
              - a[1] * (b[0] * c[2] - b[2] * c[0])
              + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0
    return v / 1000.0


def shell_records(tris):
    out = []
    for s in shells(tris):
        vs = [v for t in s for v in t]
        lo = tuple(min(v[k] for v in vs) for k in range(3))
        hi = tuple(max(v[k] for v in vs) for k in range(3))
        out.append(dict(vol=volume_cm3(s), lo=lo, hi=hi,
                        bbox=tuple(h - l for h, l in zip(hi, lo))))
    return out


def part_measure(tris):
    """Volume (cm3, ignoring empty-shell artefacts |v| < 0.001 cm3) and bounding box."""
    recs = [r for r in shell_records(tris) if abs(r["vol"]) > 0.001]
    vol = sum(r["vol"] for r in recs)
    lo = [min(r["lo"][k] for r in recs) for k in range(3)]
    hi = [max(r["hi"][k] for r in recs) for k in range(3)]
    return vol, tuple(h - l for h, l in zip(hi, lo))


def export(tmp, file, defines):
    out = os.path.join(tmp, "p.stl")
    if os.path.exists(out):
        os.remove(out)
    cmd = ["openscad", "--hardwarnings", "-o", out]
    for k, v in defines.items():
        cmd += ["-D", f'{k}="{v}"' if isinstance(v, str) else f"{k}={v}"]
    cmd.append(file if os.path.isabs(file) else scad(file))
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=CAD)
    hard = [l for l in r.stderr.splitlines() if re.search(r"\b(ERROR|WARNING)\b", l)
            and "manifold" not in l]
    if not os.path.exists(out) or os.path.getsize(out) == 0:
        return None, hard
    return read_stl(out), hard


# ---------------------------------------------------------------- part catalogue
# kind: "size" rendered per size; "s3" drawn at S only, x s^3; "fixed" one size for all sizes
def catalogue():
    P = []

    def add(**kw):
        P.append(kw)

    for part, label, orient in [
        ("femur", "Knee block: femur bar frame with motor cup", "laid flat (shortest side up); the 143 mm bar may also stand (FAB_GUIDE 2)"),
        ("yoke", "Knee block: shank yoke (two cheeks + bridge)", "laid flat on a cheek's outer face"),
        ("drum1", "Knee block: stage-1 spring drum", "laid flat on a drum face"),
    ]:
        add(group="Knee (AK45-10 block)", name=label, file="ak45_knee.scad", defs={"part": part},
            sizevar="variant", kind="size", qty=2, material="Tough 2000", process="SLA", orient=orient)
    for part, label, orient in [
        ("fork", "Ankle: fork (shank side)", "shank interface plate down, supports under the arms"),
        ("cradle", "Ankle: cradle", "laid flat on the crossbar's flat face"),
        ("heel_base", "Ankle: heel base with lateral wing", "sole face down (supports under the wing)"),
    ]:
        add(group="Ankle joint", name=label, file="ankle_joint.scad", defs={"part": part},
            sizevar="variant", kind="size", qty=2, material="Tough 2000", process="SLA", orient=orient)
    add(group="Hip and shoulder", name="Hip block (yaw XM430, roll XM540, pitch AK45-10)", file="hip_block.scad",
        defs={"part": "block"}, sizevar="variant", kind="size", qty=2, material="Tough 2000", process="SLA",
        orient="laid flat (shortest side up)")
    add(group="Hip and shoulder", name="Shoulder block (pitch MX-64, roll MX-64, yaw XM430)", file="shoulder_block.scad",
        defs={}, sizevar=None, kind="fixed", qty=2, material="Tough 2000", process="SLA",
        orient="laid flat (shortest side up)")
    for j in JOINTS:
        for part in ("ring", "plate"):
            add(group="Joint stops", name=f"Stop {part}: {j}", file="joint_stops.scad",
                defs={"part": part, "joint": j}, sizevar="size", kind="size", qty=JOINT_QTY[j],
                material="Tough 2000", process="SLA", orient="flat on the ring / plate face")
    add(group="Feet", name="Forefoot (MTP clevis block)", file="forefoot.scad", defs={}, sizevar=None,
        kind="s3", qty=2, material="Tough 2000", process="SLA", orient="sole face down (supports under the wing)")
    add(group="Feet", name="Big toe segment", file="toe_joint.scad", defs={}, sizevar=None, kind="s3",
        qty=2, material="Tough 2000", process="SLA", orient="flat on a side face", shell="big_toe")
    add(group="Feet", name="Lesser toe segment", file="toe_joint.scad", defs={}, sizevar=None, kind="s3",
        qty=8, material="Tough 2000", process="SLA", orient="flat on a side face", shell="lesser_toe")
    add(group="Hands", name="Palm (MCP clevis block + thumb CMC mount)", file="palm.scad", defs={}, sizevar=None,
        kind="s3", qty=2, material="Tough 2000", process="SLA", orient="palm back flat down")
    for sh, label, q in [("finger_prox", "Finger proximal phalanx", 8), ("finger_mid", "Finger middle phalanx", 8),
                         ("finger_dist", "Finger distal phalanx", 8), ("thumb_meta", "Thumb metacarpal", 2),
                         ("thumb_prox", "Thumb proximal phalanx", 2), ("thumb_dist", "Thumb distal phalanx", 2)]:
        add(group="Hands", name=label, file="finger_joint.scad", defs={}, sizevar=None, kind="s3",
            qty=q, material="Tough 2000", process="SLA", orient="flat on a side face", shell=sh)
    add(group="Hands", name="Thumb opposition turret, moving (drum + riser)", file="thumb_opposition.scad",
        defs={}, sizevar=None, kind="s3", qty=2, material="Tough 2000", process="SLA",
        orient="laid flat on the drum face", shell="turret")
    for part, label, q in [("idler", "Toe spring line: idler pulley", 2), ("anchor", "Toe spring line: forefoot anchor", 2),
                           ("fairlead", "Toe spring line: fairlead", 4)]:
        add(group="Toe tendon spring line", name=label, file="toe_tendon_spring.scad", defs={"part": part},
            sizevar=None, kind="fixed", qty=q, material="Tough 2000", process="SLA", orient="laid flat on the largest face")
    # thigh mount (docs/mechanical/TOE_TENDON_REDESIGN.md section 12): the post length (2.75 mm at S) and the anchor arm depend on the size
    for part, label, orient in [("eyelet_post", "Toe spring line: eyelet post (on cheek A, knee axis)", "laid flat on the base"),
                                ("thigh_anchor", "Toe spring line: thigh anchor (femur medial face, 2 x M3)", "laid flat on the plate face")]:
        add(group="Toe tendon spring line", name=label, file="toe_tendon_spring.scad", defs={"part": part},
            sizevar="variant", kind="size", qty=2, material="Tough 2000", process="SLA", orient=orient)
    # forearm straight section (Craig 2:53 AM PT 2026-12-10: forearm lengthened so the three STS3032 fit; docs/mechanical/ARM_WRIST.md). The straight section only:
    # the elbow tongue, wrist hinge and conduit are not drawn, so this is an envelope volume, not a finished print file.
    add(group="Forearm", name="Forearm: straight section with three STS3032 pockets", file="forearm.scad", defs={"part": "bar"},
        sizevar="variant", kind="size", qty=2, material="Tough 2000", process="SLA", orient="standing on an end face (TBD, for the fabricator)")
    add(group="Charging dock", name="Dock: base plate", file="dock.scad", defs={"part": "base"}, sizevar="variant",
        kind="size", qty=1, material="PETG", process="FDM", orient="flat on the plate bottom")
    add(group="Charging dock", name="Dock: contact head", file="dock.scad", defs={"part": "head"}, sizevar="variant",
        kind="size", qty=1, material="PETG", process="FDM", orient="flat on the back face")
    for i in range(3):
        add(group="Charging dock", name=f"Dock: column section {i + 1}", file="dock.scad",
            defs={"part": "column", "seg": i}, sizevar="variant", kind="size", qty=1,
            material="PETG", process="FDM", orient="standing, column axis vertical (FDM)")
    return P


def pick_shell(file, recs):
    """Identify separate printed pieces inside one print-layout STL."""
    recs = [r for r in recs if abs(r["vol"]) > 0.001]
    out = {}
    if file == "finger_joint.scad":
        front = sorted([r for r in recs if r["lo"][1] < 35], key=lambda r: r["lo"][0])
        back = sorted([r for r in recs if r["lo"][1] >= 35], key=lambda r: r["lo"][0])
        assert len(front) == 3 and len(back) == 3, (len(front), len(back))
        for k, r in zip(["finger_prox", "finger_mid", "finger_dist"], front):
            out[k] = r
        for k, r in zip(["thumb_meta", "thumb_prox", "thumb_dist"], back):
            out[k] = r
    elif file == "toe_joint.scad":
        rs = sorted(recs, key=lambda r: r["lo"][0])
        assert len(rs) == 5
        out["big_toe"] = rs[0]
        out["lesser_toe"] = rs[1]
    return out


def turret_tris(tmp):
    """The moving thumb-opposition turret alone, from a trimmed copy of the CAD (no top-level assembly)."""
    src = open(scad("thumb_opposition.scad")).read()
    i = src.index("\npalm();\n")
    d = os.path.join(tmp, "turret")
    os.makedirs(d, exist_ok=True)
    for f in ("palm.scad", "finger_joint.scad", "dxl_servos.scad"):
        if os.path.exists(scad(f)):
            shutil.copy(scad(f), d)
    open(os.path.join(d, "to_notop.scad"), "w").write(src[:i] + "\n")
    open(os.path.join(d, "turret.scad"), "w").write("include <to_notop.scad>\nturret_moving(opp_lift);\n")
    out = os.path.join(d, "turret.stl")
    subprocess.run(["openscad", "--hardwarnings", "-o", out, os.path.join(d, "turret.scad")],
                   capture_output=True, text=True, cwd=d)
    return read_stl(out)


def _measure_job(job):
    """Export and measure one (file, defs, shell) job; one retry. Returns ('multi', records) or (vol, bbox)."""
    file, defs, shell = job
    last = None
    for _ in range(2):
        with tempfile.TemporaryDirectory() as tmp:
            if shell == "turret":
                tris, hard = turret_tris(tmp), []
            else:
                tris, hard = export(tmp, file, defs)
        if tris and [x for x in shell_records(tris) if abs(x["vol"]) > 0.001]:
            val = ("multi", shell_records(tris)) if shell and shell != "turret" else part_measure(tris)
            return job, val, hard
        last = hard
    return job, None, last


def measure_all(workers=4):
    if shutil.which("openscad") is None:
        sys.exit("openscad not found")
    from concurrent.futures import ThreadPoolExecutor
    rows = catalogue()
    jobs = {}
    for r in rows:
        r["per_size"] = {}
        for sz in (SIZES if r["kind"] == "size" else ["S"]):
            defs = dict(r["defs"])
            if r["sizevar"]:
                defs[r["sizevar"]] = sz
            r.setdefault("_keys", {})[sz] = (r["file"], json.dumps(defs, sort_keys=True), r.get("shell"))
            jobs[r["_keys"][sz]] = None
    with ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(_measure_job, [(f, json.loads(d), sh) for f, d, sh in jobs]))
    cache, warnings = {}, []
    for (f, d, sh), val, hard in results:
        cache[(f, json.dumps(d, sort_keys=True), sh)] = val
        if hard and val is not None:
            warnings.append((f, d, hard[:2]))
    for r in rows:
        for sz, key in r.pop("_keys").items():
            val = cache[key]
            if val is None:
                if r["kind"] != "size":
                    sys.exit(f"export failed for {r['name']} ({key[0]} {key[1]}) at S")
                continue          # part does not exist at this size (dock column 3 at S and HD-S)
            if isinstance(val, tuple) and val and val[0] == "multi":
                rec = pick_shell(r["file"], val[1])[r["shell"]]
                r["per_size"][sz] = (rec["vol"], rec["bbox"])
            else:
                r["per_size"][sz] = val
        if r["kind"] in ("s3", "fixed"):
            base_vol, base_bb = r["per_size"]["S"]
            for sz in SIZES:
                k = SCALE[sz] ** 3 if r["kind"] == "s3" else 1.0
                kl = SCALE[sz] if r["kind"] == "s3" else 1.0
                r["per_size"][sz] = (base_vol * k, tuple(x * kl for x in base_bb))
    return rows, warnings


# ---------------------------------------------------------------- estimates
def sla_minutes(height_mm):
    return height_mm / SLA_LAYER_MM * SLA_S_PER_LAYER / 60.0


def pack(pieces, plate):
    """pieces: (height, footprint_area). Tallest first; a build's time follows its tallest piece.
    Returns a list of builds, each the height of its tallest piece."""
    area = plate[0] * plate[1]
    builds, used, tall = [], 0.0, 0.0
    for h, a in sorted(pieces, reverse=True):
        if used + a > area and used > 0:
            builds.append(tall)
            used, tall = 0.0, 0.0
        used += a
        tall = max(tall, h)
    if used > 0:
        builds.append(tall)
    return builds


def fmt(x, n=1):
    return f"{x:,.{n}f}"


def size_totals(rows, sz):
    tv = pv = 0.0
    sla, fdm, over = [], [], []
    for r in rows:
        if sz not in r["per_size"]:
            continue
        vol, bb = r["per_size"][sz]
        dims = sorted(bb)
        if r["material"] == "Tough 2000":
            tv += vol * r["qty"]
            sla += [(dims[0], dims[1] * dims[2] * 1.44)] * r["qty"]   # 20 % spacing allowance on each side
            if dims[2] > SLA_PLATE[0] and r["name"] not in over:
                over.append(r["name"])
        else:
            pv += vol * r["qty"]
            fdm += [(dims[0], dims[1] * dims[2] * 1.21)] * r["qty"]
            if dims[2] > FDM_PLATE[0] and r["name"] not in over:
                over.append(r["name"])
    sla_b = pack(sla, SLA_PLATE)
    fdm_b = pack(fdm, FDM_PLATE)
    sla_t = sum(sla_minutes(h) + SETUP_MIN for h in sla_b) / 60.0
    fdm_t = (pv / FDM_CM3_PER_H * 60 + len(fdm_b) * SETUP_MIN) / 60.0
    return dict(tv=tv, tm=tv * 1.20, pv=pv, pm=pv * 1.27, n_sla=len(sla_b), n_fdm=len(fdm_b),
                sla_h=max(sla_b), sla_t=sla_t, fdm_t=fdm_t, over=over)


def build_block(rows):
    L = [BEGIN, "",
         "_Generated by `python3 tools/print_manifest.py --write` from the SCAD files (OpenSCAD `--hardwarnings`, STL solid volume). Do not edit by hand._",
         ""]
    for sz in SIZES:
        L.append(f"### Size {sz} (s = {SCALE[sz]:.3f})")
        L.append("")
        L.append("| Group | Printed part | Qty | Process / material | Infill | Bounding box x × y × z (mm) | Volume each (cm³) | Mass each (g) | Mass total (g) | Orientation (Jade's call) |")
        L.append("| :--- | :--- | ---: | :--- | :--- | :--- | ---: | ---: | ---: | :--- |")
        for r in rows:
            if sz not in r["per_size"]:
                continue
            vol, bb = r["per_size"][sz]
            m = vol * DENSITY[r["material"]]
            q = r["qty"]
            bbs = " × ".join(fmt(b) for b in bb)
            infill = "solid (SLA)" if r["process"] == "SLA" else "100 % (upper bound, BOM)"
            L.append(f"| {r['group']} | {r['name']} | {q} | {r['process']} / {r['material']} | {infill} | {bbs} | "
                     f"{fmt(vol, 3)} | {fmt(m)} | {fmt(m * q)} | {r['orient']} |")
        t = size_totals(rows, sz)
        L.append("")
        L.append(f"**Totals, {sz} (estimates):** frame resin Tough 2000 {fmt(t['tv'], 1)} cm³ = {fmt(t['tm'], 0)} g "
                 f"({fmt(t['tv'] / 1000 * 1.25, 3)} L with the BOM's +25 % for supports and failed prints); "
                 f"dock PETG {fmt(t['pv'], 1)} cm³ = {fmt(t['pm'], 0)} g. "
                 f"Print time ESTIMATE: SLA about {fmt(t['sla_t'], 1)} h in {t['n_sla']} build(s), the tallest {fmt(t['sla_h'], 0)} mm; "
                 f"FDM dock about {fmt(t['fdm_t'], 1)} h in {t['n_fdm']} build(s)."
                 + (" Longer than the 145 mm plate side (diagonal or standing): " + "; ".join(t["over"]) + "." if t["over"] else ""))
        L.append("")
    L.append("### Summary, all sizes (estimates)")
    L.append("")
    L.append("| Size | Tough 2000 volume (cm³) | Tough 2000 mass (g) | Resin with +25 % (L) | Dock PETG volume (cm³) | Dock PETG mass (g) | SLA print time (h) | FDM print time (h) |")
    L.append("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for sz in SIZES:
        t = size_totals(rows, sz)
        L.append(f"| {sz} | {fmt(t['tv'], 1)} | {fmt(t['tm'], 0)} | {fmt(t['tv'] / 1000 * 1.25, 3)} | {fmt(t['pv'], 1)} | "
                 f"{fmt(t['pm'], 0)} | {fmt(t['sla_t'], 1)} | {fmt(t['fdm_t'], 1)} |")
    L.append("")
    L.append("### OpenSCAD export commands")
    L.append("")
    L.append("STL files are git-ignored; export them when printing. `SIZE` is one of S, HD-S, M, HD-M, L, HD.")
    L.append("")
    L.append("| Printed part | Command |")
    L.append("| :--- | :--- |")
    seen = set()
    for r in rows:
        if r.get("shell"):
            if r["shell"] in seen:
                continue
            seen.add(r["shell"])
            if r["shell"] == "turret":
                c = "no single-part export: `turret_moving(opp_lift)` of cad/thumb_opposition.scad (tools/print_manifest.py isolates it on a trimmed copy)"
                names = r["name"]
            elif r["file"] == "finger_joint.scad":
                c = "openscad --hardwarnings -o finger_joint.stl cad/finger_joint.scad (print layout: one finger and one thumb, 6 pieces; split in the slicer)"
                names = "Finger and thumb phalanges"
            else:
                c = "openscad --hardwarnings -o toe_joint.stl cad/toe_joint.scad (print layout: one big toe and four lesser toes; split in the slicer)"
                names = "Toe segments"
            L.append(f"| {names} | `{c}` |")
            continue
        defs = dict(r["defs"])
        parts = []
        for k, v in defs.items():
            if k == r["sizevar"]:
                parts.append(f"-D '{k}=\"SIZE\"'")
            elif isinstance(v, str):
                parts.append(f"-D '{k}=\"{v}\"'")
            else:
                parts.append(f"-D '{k}={v}'")
        tag = "_".join([r["file"].replace(".scad", "")] + [str(v) for k, v in defs.items() if k != r["sizevar"]])
        c = " ".join(["openscad --hardwarnings"] + parts + [f"-o {tag}_SIZE.stl cad/{r['file']}"])
        L.append(f"| {r['name']} | `{c}` |")
    L.append("")
    L.append(END)
    return "\n".join(L) + "\n"


def splice(doc, block):
    if BEGIN in doc and END in doc:
        a = doc.index(BEGIN)
        b = doc.index(END) + len(END)
        tail = doc[b:]
        if tail.startswith("\n"):
            tail = tail[1:]
        return doc[:a] + block + tail
    return doc.rstrip("\n") + "\n\n" + block


JSON_PATH = os.path.join(ROOT, "docs", "parts", "print_manifest.json")


def source_hashes():
    """sha256 of every SCAD file in cad/ (the measurements are valid for these sources)."""
    import hashlib
    out = {}
    for f in sorted(os.listdir(CAD)):
        if f.endswith(".scad"):
            out[f] = hashlib.sha256(open(os.path.join(CAD, f), "rb").read()).hexdigest()[:16]
    return out


def stale_sources(data):
    """SCAD files that changed since the measurements were taken (a hint to rerun --write, not an error)."""
    saved = data.get("cad_sha256_16", {})
    now = source_hashes()
    used = {r["file"] for r in catalogue()} | {"ak45_knee_lib.scad", "servo_cluster.scad", "dxl_servos.scad",
                                               "joint_stops_data.scad", "thumb_opposition.scad", "palm.scad",
                                               "finger_joint.scad"}
    return sorted(f for f in used if saved.get(f) != now.get(f))


def rows_to_json(rows):
    return {"openscad": "2021.01", "sizes": SIZES, "cad_sha256_16": source_hashes(),
            "parts": [dict(name=r["name"], file=r["file"], qty=r["qty"],
                           per_size={k: dict(vol=round(v[0], 4), bbox=[round(x, 2) for x in v[1]])
                                     for k, v in r["per_size"].items()}) for r in rows]}


def rows_from_json(data):
    rows = catalogue()
    assert len(rows) == len(data["parts"]), "catalogue and docs/parts/print_manifest.json differ in length; rerun --write"
    for r, d in zip(rows, data["parts"]):
        assert r["name"] == d["name"] and r["file"] == d["file"] and r["qty"] == d["qty"], r["name"]
        r["per_size"] = {k: (v["vol"], tuple(v["bbox"])) for k, v in d["per_size"].items()}
    return rows


def main():
    args = sys.argv[1:]
    if "--stale" in args:
        st = stale_sources(json.load(open(JSON_PATH)))
        print("SCAD sources changed since the measurements:", ", ".join(st) if st else "none")
        return
    if "--check" in args:            # fast: the doc block must equal the block built from docs/parts/print_manifest.json
        rows = rows_from_json(json.load(open(JSON_PATH)))
        block = build_block(rows)
        doc = open(DOC).read()
        ok = BEGIN in doc and block.strip() in doc
        print("docs/parts/PRINT_MANIFEST.md generated block is " + ("current" if ok else "stale"))
        sys.exit(0 if ok else 1)
    if "--render-block" in args:     # fast: print the block from the saved measurements
        print(build_block(rows_from_json(json.load(open(JSON_PATH)))))
        return
    rows, warnings = measure_all()
    for w in warnings:
        print("openscad warning:", w, file=sys.stderr)
    if "--json" in args:
        print(json.dumps(rows_to_json(rows), indent=1))
        return
    block = build_block(rows_from_json(rows_to_json(rows)))   # round-trip so the doc equals what --check rebuilds
    if "--write" in args:
        json.dump(rows_to_json(rows), open(JSON_PATH, "w"), indent=1)
        open(JSON_PATH, "a").write("\n")
        doc = open(DOC).read() if os.path.exists(DOC) else ""
        open(DOC, "w").write(splice(doc, block))
        print("wrote", JSON_PATH, "and", DOC)
        return
    print(block)


if __name__ == "__main__":
    main()
