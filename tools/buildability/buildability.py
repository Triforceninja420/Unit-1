#!/usr/bin/env python3
"""Unit-1 six-foot L buildability counter.
Usage: buildability.py REPO_PATH [--dry-run] [--json] [--overrides FILE] [--history FILE] [--check-baseline FILE]
Reads docs/mechanical/SLOT_MAP_6FT_L.md (section 3 slot rows: ID, side, count) from REPO_PATH, applies the live-check
classifications in buildability_overrides.json (keyed by slot id, per-position class counts), prints the counts and the two
percentages, and appends a row to HISTORY.csv (unless --dry-run).

Classes (positions): a in stock now | b orderable with a stated lead time | c custom placeholder (main part) |
d partial match / conditional | s stock main part holding a custom sub-part (counted NOT buildable) | na n/a | defer deferred.
buildable = a + b.  applicable = total - na - defer.
pct_applicable = buildable / applicable ; pct_all = buildable / total (207).
pct_verified_applicable = (a+b positions whose slot was live-checked) / applicable (unverified stock slots excluded).
Sensitivities: pct_main_part_only counts s as buildable; pct_s63_whole_row_not_buildable also drops the stock S63 positions.
"""
import sys, os, re, json, csv, subprocess, datetime
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__))
CLASSES = ["a", "b", "c", "d", "s", "na", "defer"]

def parse_slots(repo):
    p = os.path.join(repo, "docs/mechanical/SLOT_MAP_6FT_L.md")
    txt = open(p, encoding="utf-8").read().split("\n")
    start = next(i for i, l in enumerate(txt) if l.startswith("## 3. Slot map"))
    end = next(i for i, l in enumerate(txt) if i > start and l.startswith("## 4."))
    rows = []
    for l in txt[start:end]:
        if re.match(r"^\| S\d+\w* \|", l):
            c = [x.strip().lstrip("|").strip() for x in l.split(" | ")]
            rows.append({"id": c[0], "category": c[1], "name": c[2], "side": c[3], "count": int(c[4])})
    return rows

def compute(repo, overrides_path):
    ov = json.load(open(overrides_path, encoding="utf-8"))["slots"]
    rows = parse_slots(repo)
    tot = {k: 0 for k in CLASSES}; ver_ab = 0; s63_stock = 0; problems = []
    for r in rows:
        o = ov.get(r["id"])
        if o is None:
            problems.append("no override for " + r["id"]); continue
        cls = o["cls"]
        if sum(cls.values()) != r["count"]:
            problems.append("%s: class sum %d != slot count %d" % (r["id"], sum(cls.values()), r["count"]))
        r["cls"] = cls; r["o"] = o
        for k, v in cls.items(): tot[k] += v
        if o.get("verified"): ver_ab += cls.get("a", 0) + cls.get("b", 0)
        if r["id"] == "S63": s63_stock = cls.get("a", 0) + cls.get("b", 0)
    total = sum(r["count"] for r in rows)
    applicable = total - tot["na"] - tot["defer"]
    buildable = tot["a"] + tot["b"]
    res = {"slot_ids": len(rows), "total": total, **tot, "applicable": applicable, "buildable": buildable,
           "not_buildable": tot["c"] + tot["d"] + tot["s"],
           "pct_applicable": round(100.0 * buildable / applicable, 2),
           "pct_all": round(100.0 * buildable / total, 2),
           "verified_buildable": ver_ab,
           "pct_verified_applicable": round(100.0 * ver_ab / applicable, 2),
           "pct_main_part_only": round(100.0 * (buildable + tot["s"]) / applicable, 2),
           "pct_s63_whole_row_not_buildable": round(100.0 * (buildable - s63_stock) / applicable, 2),
           "problems": problems}
    return rows, res

def git(repo, *a):
    try: return subprocess.check_output(["git", "-C", repo] + list(a), text=True, stderr=subprocess.DEVNULL).strip()
    except Exception: return ""

HIST_COLS = ["timestamp_pt", "sha", "total", "a", "b", "c", "d", "s", "na", "defer", "applicable", "buildable",
             "pct_applicable", "pct_all", "pct_verified_applicable", "pct_main_part_only"]

def main():
    args = sys.argv[1:]
    if not args or args[0].startswith("--"):
        print(__doc__); sys.exit(2)
    repo = args[0]
    def opt(name, default):
        return args[args.index(name) + 1] if name in args else default
    ovp = opt("--overrides", os.path.join(HERE, "buildability_overrides.json"))
    hist = opt("--history", os.path.join(HERE, "HISTORY.csv"))
    rows, res = compute(repo, ovp)
    sha = git(repo, "rev-parse", "--short", "HEAD") or "unknown"
    if git(repo, "status", "--porcelain"): sha += "+dirty"
    ts = datetime.datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d %H:%M:%S %Z")
    if "--json" in args: print(json.dumps({"timestamp_pt": ts, "sha": sha, **res}, indent=1))
    else:
        print("repo %s  sha %s  %s" % (repo, sha, ts))
        print("positions %d across %d slot ids | a=%d b=%d c=%d d=%d s=%d na=%d defer=%d" % (res["total"], res["slot_ids"], res["a"], res["b"], res["c"], res["d"], res["s"], res["na"], res["defer"]))
        print("applicable %d  buildable (a+b) %d  not buildable %d" % (res["applicable"], res["buildable"], res["not_buildable"]))
        print("PCT buildable / applicable = %.2f%%   PCT buildable / all %d = %.2f%%" % (res["pct_applicable"], res["total"], res["pct_all"]))
        print("live-verified only / applicable = %.2f%% ; main-part-only (s counted buildable) = %.2f%% ; S63 whole row not buildable = %.2f%%" % (res["pct_verified_applicable"], res["pct_main_part_only"], res["pct_s63_whole_row_not_buildable"]))
    for p in res["problems"]: print("PROBLEM:", p)
    if res["problems"]: sys.exit(1)
    if "--check-baseline" in args:
        bl = open(opt("--check-baseline", ""), encoding="utf-8").read()
        m = re.search(r"BASELINE_JSON: (\{.*\})", bl); b = json.loads(m.group(1))
        bad = [k for k in b if k in res and b[k] != res[k]]
        print("BASELINE CHECK:", "REPRODUCED" if not bad else "MISMATCH " + str(bad)); sys.exit(1 if bad else 0)
    if "--dry-run" not in args:
        new = not os.path.exists(hist)
        with open(hist, "a", newline="") as f:
            w = csv.writer(f)
            if new: w.writerow(HIST_COLS)
            d = {"timestamp_pt": ts, "sha": sha, **res}
            w.writerow([d[c] for c in HIST_COLS])
        print("appended to", hist)

if __name__ == "__main__":
    main()
