"""One card per candidate window, for the manual pass.

Candidates are the windows whose verdict is breaks:client, breaks:target or
silent. A card shows what broke and where, whether the developer's after tree
runs, how large the before->after change is (all files, and .py/.ipynb only),
and whatever the environment needed beyond the declaration.

usage: python migration_benchmark/mining/review.py [--all] [--verdict V] > cards.md
"""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trees  # noqa: E402

WORK = Path(__file__).resolve().parents[3] / "rq3_work"
CANDIDATE = ("breaks:client", "breaks:target", "silent")


def diffstat(repo, a, b):
    out = trees.git(trees.bare(repo), "diff", "--numstat", a, b, check=False).stdout
    tot = [0, 0, 0]
    code = [0, 0, 0]
    for line in out.splitlines():
        p = line.split("\t")
        if len(p) != 3:
            continue
        add = int(p[0]) if p[0].isdigit() else 0
        dele = int(p[1]) if p[1].isdigit() else 0
        tot = [tot[0] + 1, tot[1] + add, tot[2] + dele]
        if p[2].endswith((".py", ".ipynb")):
            code = [code[0] + 1, code[1] + add, code[2] + dele]
    return tot, code


def card(row):
    d = WORK / "runs" / row["id"]
    s = json.loads((d / "window.json").read_text())
    w = s["window"]
    tot, code = diffstat(w["repo"], w["before_sha"], w["after_sha"])
    lines = [f"### {row['id']}", "",
             f"- {w['project']} `{w['dist']}` {s['old_version']} -> {s['new_version']}  (declared {row['from_spec']} -> {row['to_spec']}), py{s.get('python')}",
             f"- https://github.com/{w['repo']}/compare/{w['before_sha'][:12]}...{w['after_sha'][:12]}",
             f"- change: {tot[0]} files +{tot[1]}/-{tot[2]}; code {code[0]} files +{code[1]}/-{code[2]}",
             f"- verdict **{s['verdict']}**"]
    for p in s.get("per_entry", []):
        if p["verdict"] in ("breaks", "silent"):
            lines.append(f"  - `{p.get('path') or p['mode']}` ({p['mode']}): {p['verdict']}"
                         f"{' at ' + p['where'] if p.get('where') else ''}, after {p.get('after')}")
            if p.get("exception"):
                lines.append(f"    - `{p['exception'][:220]}`")
            if p.get("first_diff"):
                lines.append(f"    - first difference {p['first_diff'][:200]} ({p.get('n_diffs')} tokens)")
    added = sorted({a["dist"] for k in "ABC" for a in (s.get(k) or {}).get("undeclared_added", [])})
    partial = sorted({x["line"] for k in "ABC" for x in (s.get(k) or {}).get("env", {}).get("partial", [])})
    if added:
        lines.append(f"- undeclared imports installed: {', '.join(added)}")
    if partial:
        lines.append(f"- declared but not installable: {', '.join(partial)[:300]}")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--verdict")
    a = ap.parse_args()
    rows = list(csv.DictReader((WORK / "verdicts.csv").open()))
    for r in rows:
        if a.verdict and r["verdict"] != a.verdict:
            continue
        if not a.all and not a.verdict and r["verdict"] not in CANDIDATE:
            continue
        print(card(r))


if __name__ == "__main__":
    main()
