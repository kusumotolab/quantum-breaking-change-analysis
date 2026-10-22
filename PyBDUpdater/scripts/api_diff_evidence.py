#!/usr/bin/env python3
"""What a signature-level API diff saw between two versions: source evidence for Stage 1.

    api_diff_evidence.py --project P --from 1.5.3 --to 2.0.0 \
        [--symbol append] [--bc-type method_removal] [--module-prefix pandas.core] \
        [--json] [--limit 50]
    api_diff_evidence.py --project P --from 1.5.3 --to 2.0.0 --summary
    --api-diff-dir DIR   a directory holding bc_issues.csv and pairs_resolved.csv
                         (default $PYBD_API_DIFF_DIR)

BDUpdater's Stage 1 verifies each changelog claim against the new-version
source, because changelogs are vague and stale. When the library's releases
have already been diffed AST to AST, a claim can be checked against that record
instead of re-diffing by hand: did the release that removed
`pandas.DataFrame.append` actually remove it, and which modules offered the
name before (`offered_before`, computed while both releases were checked out)?

The record is two CSV files. bc_issues.csv has one row per signature-level
change -- project, pre_release, post_release, bc_type (one of the 16 categories
of references/bc-extraction.md), message, module, file, offered_before,
offered_after -- and pairs_resolved.csv lists the release pairs it covers
(project, pair_no, pre_release, pre_commit_sha, post_release, post_commit_sha).

The record is read, never written. Two limits to keep in mind:
  * It covers only the release pairs it lists, often minor transitions
    (1.5.3 -> 2.0.0). A change made in a patch release outside them is not in it.
  * It sees signatures only. A default that changes behaviour without changing
    the signature is not here, and its absence is not evidence that nothing
    changed.
"""
import argparse
import csv
import json
import os
import sys
from collections import Counter
from pathlib import Path

from packaging.version import InvalidVersion, Version

BC_ISSUES = PAIRS = None


def use_api_diff_dir(directory) -> None:
    """The two files of the record: bc_issues.csv and pairs_resolved.csv."""
    global BC_ISSUES, PAIRS
    directory = directory or os.environ.get("PYBD_API_DIFF_DIR")
    if not directory:
        raise SystemExit("pass --api-diff-dir (a directory with bc_issues.csv and pairs_resolved.csv)")
    BC_ISSUES = Path(directory) / "bc_issues.csv"
    PAIRS = Path(directory) / "pairs_resolved.csv"
    for f in (BC_ISSUES, PAIRS):
        if not f.is_file():
            raise SystemExit(f"API diff file missing: {f}")


def version(text):
    try:
        return Version(str(text).lstrip("v"))
    except InvalidVersion:
        return None


def in_range(post, lo, hi):
    v = version(post)
    return v is not None and lo < v <= hi


def rows(project, lo, hi):
    with BC_ISSUES.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["project"] == project and in_range(row["post_release"], lo, hi):
                yield row


def pairs(project, lo, hi):
    out = []
    with PAIRS.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["project"] == project and in_range(row["post_release"], lo, hi):
                out.append({k: row[k] for k in ("pair_no", "pre_release", "pre_commit_sha",
                                                "post_release", "post_commit_sha")})
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True, help="the project name the record uses")
    ap.add_argument("--from", dest="lo", required=True)
    ap.add_argument("--to", dest="hi", required=True)
    ap.add_argument("--symbol", action="append", default=[],
                    help="substring that must appear in the message or module (repeatable: any)")
    ap.add_argument("--bc-type", action="append", default=[])
    ap.add_argument("--module-prefix", default=None)
    ap.add_argument("--summary", action="store_true", help="counts per release pair and bc_type only")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--limit", type=int, default=200)
    ap.add_argument("--api-diff-dir", default=os.environ.get("PYBD_API_DIFF_DIR"))
    args = ap.parse_args()
    use_api_diff_dir(args.api_diff_dir)

    lo, hi = version(args.lo), version(args.hi)
    if lo is None or hi is None or not lo < hi:
        raise SystemExit("--from and --to must be versions with from < to")
    covered = pairs(args.project, lo, hi)
    if not covered:
        raise SystemExit(f"the API diff has no release pair of {args.project} inside ({lo}, {hi}]")

    selected = []
    for row in rows(args.project, lo, hi):
        hay = row["message"] + " " + row["module"]
        if args.symbol and not any(s in hay for s in args.symbol):
            continue
        if args.bc_type and row["bc_type"] not in args.bc_type:
            continue
        if args.module_prefix and not row["module"].startswith(args.module_prefix):
            continue
        selected.append(row)

    if args.summary:
        print(f"release pairs inside ({lo}, {hi}]:")
        for p in covered:
            print(f"  #{p['pair_no']}: {p['pre_release']} ({p['pre_commit_sha'][:10]}) -> "
                  f"{p['post_release']} ({p['post_commit_sha'][:10]})")
        by_pair = Counter((r["pre_release"], r["post_release"]) for r in selected)
        by_type = Counter(r["bc_type"] for r in selected)
        print(f"\n{len(selected)} detected BCs")
        for (a, b), n in sorted(by_pair.items(), key=lambda kv: version(kv[0][1])):
            print(f"  {a} -> {b}: {n}")
        print()
        for t, n in by_type.most_common():
            print(f"  {t}: {n}")
        return

    shown = selected[: args.limit]
    if args.json:
        for r in shown:
            print(json.dumps({k: r[k] for k in ("pre_release", "post_release", "bc_type", "message",
                                                "module", "file", "offered_before", "offered_after")},
                             ensure_ascii=False))
    else:
        for r in shown:
            print(f"[{r['pre_release']} -> {r['post_release']}] {r['bc_type']}: {r['message']}")
            print(f"    module={r['module']}  file={r['file']}")
            if r["offered_before"]:
                print(f"    offered_before={r['offered_before']}  offered_after={r['offered_after'] or '-'}")
    if len(selected) > len(shown):
        print(f"... {len(selected) - len(shown)} more (raise --limit or narrow with --symbol)",
              file=sys.stderr)


if __name__ == "__main__":
    main()
