"""Pilot: run the harness on the 16 windows of the first benchmark.

Their answers are known from the 2026-10-11 manual re-run, so this checks the
harness before it is trusted with windows nobody has looked at. It must find,
among others, that GregDMeyer/quantum-advantage does not break, and that the
EngiOptiQA break sits in a third-party plug-in.

usage: python migration_benchmark/mining/pilot.py [--jobs N] [ids...]
"""
import argparse
import csv
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness  # noqa: E402
import manifests  # noqa: E402
import trees  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT.parent / "rq3_work" / "pilot_v7"


def commit_date(repo, sha):
    s = trees.git(trees.bare(repo), "show", "-s", "--format=%cI", sha).stdout.strip()
    return datetime.fromisoformat(s).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def best_spec(repo, sha, project):
    paths = [p for _, t, _, p in trees.ls_tree(repo, sha) if t == "blob" and manifests.is_manifest(p)]
    files = trees.read_files(repo, sha, set(paths))
    specs = manifests.target_specs(files, project)
    rank = {"==": 0, "~=": 1, "range": 2, "*": 3, "": 4, "invalid": 5}
    specs.sort(key=lambda s: (rank.get(s[3], 9), s[0].count("/"), not s[0].endswith(".txt")))
    return specs[0] if specs else None


def window_of(row):
    project = row["library"]
    b = best_spec(row["repo"], row["before_sha"], project)
    a = best_spec(row["repo"], row["after_sha"], project)
    return {"id": row["id"], "project": project, "repo": row["repo"], "dist": b[1], "to_dist": a[1],
            "before_sha": row["before_sha"], "after_sha": row["after_sha"],
            "before_date": commit_date(row["repo"], row["before_sha"]),
            "after_date": commit_date(row["repo"], row["after_sha"]),
            "old_spec": b[2], "new_spec": a[2], "spec_path": b[0]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    rows = list(csv.DictReader(open(ROOT / "migration_benchmark" / "index.csv")))
    if a.ids:
        rows = [r for r in rows if r["id"] in a.ids]

    def one(row):
        try:
            w = window_of(row)
            s = harness.run_window(w, OUT / row["id"])
            per = "; ".join(f"{v.get('path')}={v['verdict']}"
                            + (f"[{v.get('where')}|after {v.get('after')}]" if v['verdict'] in ('breaks', 'silent') else "")
                            for v in s.get("per_entry", []))
            print(f"{row['id']}: py{s.get('python')} {s.get('old_version')}->{s.get('new_version')} "
                  f"VERDICT={s.get('verdict', '')} :: {per}", flush=True)
        except Exception as e:  # report and go on; the pilot is a survey
            print(f"{row['id']}: ERROR {type(e).__name__}: {e}", flush=True)

    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(one, rows))


if __name__ == "__main__":
    main()
