"""Automatic checks on candidate windows, ahead of the manual pass.

For every window whose verdict is breaks:client, breaks:target or silent, and
that triage.csv does not hold yet:

  after     does the developer's after tree resolve it (README's condition 3)
  name      the name the break is about (cannot import name 'X', no attribute
            'X', unexpected keyword argument 'X', No module named 'M')
  patched   does the before->after diff remove a line that uses that name
  rq1       does RQ1 (results/rq1/bc_issues.csv, read only) record a BC that
            mentions the name, in a release pair between the two versions. A
            name RQ1 never saw may belong to another library: qNetTI's
            `quantum_fn` was qnetvo's, not PennyLane's
  fork_of   another candidate window with the same before commit in another
            repository (a fork carries its upstream's commits)
  recheck   the verdict recomputed with the current compare.py

usage: python migration_benchmark/mining/triage.py   (appends to rq3_work/triage.csv and triage.md)
"""
import csv
import json
import re
import sys
from pathlib import Path

from packaging.version import InvalidVersion, Version

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare  # noqa: E402
import harness  # noqa: E402
import review  # noqa: E402
import trees  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT.parent / "rq3_work"
RUNS = WORK / "runs"
OUT_CSV, OUT_MD = WORK / "triage.csv", WORK / "triage.md"
FIELDS = ["id", "verdict", "recheck", "after", "name", "patched", "rq1", "fork_of", "code_change", "flags"]

NAME = [re.compile(p) for p in (
    r"cannot import name '([^']+)'",
    r"has no attribute '([^']+)'",
    r"unexpected keyword argument '([^']+)'",
    r"No module named '([^']+)'",
    r"missing \d+ required positional argument: '([^']+)'",
)]


def ver(s):
    try:
        return Version(str(s).lstrip("v"))
    except InvalidVersion:
        return None


_RQ1 = None


def rq1_mentions(project, old, new, name):
    """Release pairs of `project` inside [old, new] whose BC messages mention name."""
    global _RQ1
    if _RQ1 is None:
        with (ROOT / "results" / "rq1" / "bc_issues.csv").open(newline="") as issues:
            _RQ1 = list(csv.DictReader(issues))
    lo, hi = ver(old), ver(new)
    if not lo or not hi:
        return ""
    leaf = name.split(".")[-1]
    hits = set()
    for r in _RQ1:
        if r["project"] != project:
            continue
        a, b = ver(r["pre_release"]), ver(r["post_release"])
        if a and b and lo <= a and b <= hi and re.search(r"\b%s\b" % re.escape(leaf), r["message"]):
            hits.add(f"{r['pre_release']}->{r['post_release']}:{r['bc_type']}")
    return "; ".join(sorted(hits)[:4])


def patched(w, name):
    leaf = re.escape(name.split(".")[-1])
    diff = trees.git(trees.bare(w["repo"]), "diff", w["before_sha"], w["after_sha"], "--", "*.py", "*.ipynb",
                     check=False).stdout
    return any(l.startswith("-") and not l.startswith("---") and re.search(r"\b%s\b" % leaf, l)
               for l in diff.splitlines())


def main():
    done = {r["id"] for r in csv.DictReader(OUT_CSV.open())} if OUT_CSV.exists() else set()
    cands = []
    for f in sorted(RUNS.glob("*/window.json")):
        s = json.loads(f.read_text())
        if s.get("verdict") in review.CANDIDATE:
            cands.append((f.parent.name, s))
    by_before = {}
    for i, s in cands:
        by_before.setdefault(s["window"]["before_sha"], []).append(i)
    rows = []
    for i, s in cands:
        if i in done:
            continue
        w = s["window"]
        full = {k: json.loads((RUNS / i / n / "result.json").read_text())
                for k, n in (("A", "A_before_old"), ("B", "B_before_new"), ("C", "C_after_new"))
                if (RUNS / i / n / "result.json").exists()}
        ti = sorted({m.split(".")[0] for m in harness.MODULES[w["project"]]})
        recheck, per = compare.window_verdict(full, ti)
        cand = [p for p in per if p["verdict"] in ("breaks", "silent")
                and not (p["verdict"] == "breaks" and p.get("where", "").split(":")[0] not in ("client", "target"))]
        afters = sorted({p.get("after") or "" for p in cand})
        name = ""
        for p in cand:
            for pat in NAME:
                m = pat.search(p.get("exception") or "")
                if m:
                    name = m.group(1)
                    break
            if name:
                break
        pt = patched(w, name) if name else None
        rq1 = rq1_mentions(w["project"], s["old_version"], s["new_version"], name) if name else ""
        forks = [j for j in by_before[w["before_sha"]] if j != i and j.split("__")[0] != i.split("__")[0]]
        tot, code = review.diffstat(w["repo"], w["before_sha"], w["after_sha"])
        flags = []
        if recheck != s["verdict"]:
            flags.append(f"verdict now {recheck}")
        if not any(a in ("runs", "restores_old") for a in afters):
            flags.append("after does not resolve it")
        if name and pt is False:
            flags.append("diff does not touch the name")
        if name and not rq1:
            flags.append("RQ1 has no BC naming it")
        if forks:
            flags.append("fork duplicate")
        if code[0] == 0:
            flags.append("no code change")
        if any(p["mode"] == "tests" for p in cand):
            # pytest -x stops at the first failure: piQture's was numpy 1.24's
            # ragged-array ValueError, ahead of Qiskit 1.0's removed cnot/mct
            flags.append("tests: only the first failure (-x) was seen")
        rows.append({"id": i, "verdict": s["verdict"], "recheck": recheck, "after": " ".join(afters),
                     "name": name, "patched": pt, "rq1": rq1, "fork_of": " ".join(forks),
                     "code_change": f"{code[0]} files +{code[1]}/-{code[2]}", "flags": "; ".join(flags)})
    new = not OUT_CSV.exists()
    with OUT_CSV.open("a", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=FIELDS)
        if new:
            wr.writeheader()
        wr.writerows(rows)
    with OUT_MD.open("a") as fh:
        for r in rows:
            fh.write(f"- **{r['id']}** {r['verdict']} (now {r['recheck']}); after {r['after']}; "
                     f"name `{r['name']}` patched={r['patched']}; RQ1: {r['rq1'] or '-'}; "
                     f"{r['code_change']}; flags: {r['flags'] or 'none'}\n")
    print(f"{len(rows)} new candidates triaged; {sum(1 for r in rows if not r['flags'])} with no flag")


if __name__ == "__main__":
    main()
