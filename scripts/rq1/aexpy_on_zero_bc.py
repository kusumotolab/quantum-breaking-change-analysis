#!/usr/bin/env python3
"""Run AexPy on the release pairs where this tool found no breaking change.

results/rq1/pair_summary.csv has 227 pairs with n_issues == 0. 27 of them the
detector never looked at (no .py changed, or every changed .py was filtered
out), so the question "did we miss something?" only applies to the other 200:
files were analysed and nothing came back. This script puts AexPy on those
pairs and reports how often it disagrees.

Every pair is attempted. aexpy_issues.py gates on a hand-curated PYPI map that
lists only the projects AexPy was known to work on, which would drop 82 of the
200 before trying; but the reasons behind that list are not "absent from PyPI"
(all five excluded distributions are there, and 24 of the 82 have installable
cp312 wheels on both sides) and some of them are stale. So the map here covers
every project and failure is handled per pair: whatever cannot be installed,
imported, or diffed is recorded with a reason and skipped, never silently
counted as agreement.

What a disagreement means is narrower than "AexPy found a row":

  * rank >= --threshold (default 60 = Medium). AexPy caps private members and
    aliases pointing outside the package at Low, so a Medium+ cut is AexPy's
    own judgement that the public API broke, not a filter invented here.
  * the entity has to belong to the distribution under test (--module-scope,
    default owned). AexPy inspects an installed environment, so `pip install
    dwave-system` also brings in dwave-cloud-client and dwave-optimization,
    which share the dwave namespace package; AexPy walks all of dwave.* and
    reports their changes too. Those come from pip resolving different
    dependency versions into the two venvs, not from the release pair, and this
    tool cannot see them at all because it diffs the dwave-system repository.
    They dominate the raw counts: 98 of the 101 out-of-scope rows at rank >= 60
    are dwave.cloud or dwave.optimization. --module-scope all keeps them.

    The test is owned_by_project() from recall_vs_aexpy.py, so this script and
    the recall comparison draw the line in exactly the same place.

The issues CSV holds the rows those two filters keep, i.e. the ones the verdict
is made of. --write-all writes instead everything AexPy emitted above
--min-rank, which over the 200 pairs is 419 rows rather than 50: 269 at Low
(private members, external aliases) and 100 more belonging to dwave.cloud and
dwave.optimization. Widening later costs nothing either way, because the raw
diffs stay in aexpy_work/diff and --resume rebuilds the CSV from them in
seconds without re-installing anything.

An extraction that installs but imports nothing is a failure, not a quiet
"no changes". aexpy_work/api holds 15 pyqrack, 6 cirq, 5 qiskit-aer and 25
pennylane extractions with zero classes and functions, left by earlier runs;
extract() treats any existing file as a cache hit, so trusting them would diff
an empty API against an empty API, find nothing, and report the pair as
agreement. Every API is checked for content before use and a cached empty one
is skipped with a reason (--retry-empty to attempt it again instead).

    ./scripts/rq1/aexpy_on_zero_bc.py                   # all 200
    ./scripts/rq1/aexpy_on_zero_bc.py --sample 50       # stratified, seed 42
    ./scripts/rq1/aexpy_on_zero_bc.py --resume          # skip pairs already recorded
    ./scripts/rq1/aexpy_on_zero_bc.py --dry-run         # what would run, and cache state

Extraction and diff results are cached in aexpy_work/ under the same names
aexpy_issues.py uses, so pairs both scripts cover cost nothing the second time.
Both CSVs are rewritten after every pair, so an interrupted run keeps what it
had reached.
"""

import argparse
import csv
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "rq1"))

from aexpy_issues import (  # noqa: E402
    OUT_COLS, PYPI, driver_venv, extract, to_rows, version_of, write_csv,
)
from recall_vs_aexpy import owned_by_project  # noqa: E402

# project in pairs.csv -> PyPI distribution. Extends aexpy_issues.PYPI
# with the projects it excludes, so nothing is dropped before being tried.
# Names verified against pypi.org; the import package each one installs is in
# OWNED_PACKAGE (recall_vs_aexpy.py) and was read off the repository layout,
# e.g. mqt-qmap ships python/mqt/qmap.
DIST = dict(PYPI, **{
    "pyqrack": "pyqrack",
    "mqt-qmap": "mqt.qmap",
    "ddsim": "mqt.ddsim",
    "qiskit-aer": "qiskit-aer",
    "qbraid": "qbraid",
    "Cirq": "cirq",
    "simulaqron": "simulaqron",
    "tequila": "tequila-basic",
})

# One record per pair the run touched. The issues CSV cannot stand in for it:
# a pair AexPy found nothing in contributes no rows, and those pairs are
# precisely the result being measured.
PAIR_COLS = ["project", "pair_no", "pre_release", "post_release",
             "pypi", "pre_version", "post_version",
             "changed_py_files", "core_py_files",
             "status", "reason", "verdict", "n_rows", "n_owned",
             "n_owned_at_threshold", "n_owned_high", "note"]

# Why a pair could not be checked. Kept coarse so the CSV can be grouped;
# the free-text note carries the detail.
REASONS = {
    "no-dist": "no PyPI distribution mapped",
    "extract": "wheel would not install, or import failed",
    "empty-api": "installed but AexPy extracted 0 classes/functions",
    "diff": "aexpy diff failed",
}


def owned(row):
    """Whether an AexPy row belongs to the distribution under test."""
    return owned_by_project(row["project"], row["module"], row["message"])


def wilson(k, n, z=1.96):
    """95% CI for a proportion. Normal approximation is unusable at k = 0,
    which is the expected result for most of these pairs."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def api_entities(path):
    """Classes + functions in an extracted API, or -1 if it cannot be read."""
    try:
        d = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return -1
    return len(d.get("classes", {})) + len(d.get("functions", {}))


def ensure_api(pkg, version, path, work, args):
    """Extract pkg==version if needed. Returns (ok, reason, note).

    extract() returns True for any file that already exists, so a cached
    extraction is checked for content here rather than trusted.
    """
    if path.exists():
        n = api_entities(path)
        if n > 0:
            return True, "", ""
        if not args.retry_empty:
            return False, "empty-api", (f"cached extraction for {version} has "
                                        f"no classes or functions")
        path.unlink(missing_ok=True)
    if not extract(pkg, version, path, work, args.keep_venvs, args.timeout):
        return False, "extract", f"extraction failed for {pkg}=={version}"
    if api_entities(path) <= 0:
        # extract() deletes these itself, so reaching here means a version of
        # it that did not; treated the same way either way.
        path.unlink(missing_ok=True)
        return False, "empty-api", f"{pkg}=={version} extracted 0 entities"
    return True, "", ""


def load_population(summary_path, zero_kind):
    """The zero-BC pairs from pair_summary.csv."""
    with open(summary_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    zero = []
    for r in rows:
        if r["status"] != "ok" or int(r["n_issues"]) != 0:
            continue
        if zero_kind == "analyzed" and int(r["core_py_files"]) == 0:
            continue
        zero.append(r)
    return rows, zero


def sample_pairs(pairs, n, seed):
    """One pair per project first, then random fill. Mirrors the sampling in
    aexpy_issues.py, so a --sample run here is stratified the same way."""
    rng = random.Random(seed)
    by_project = defaultdict(list)
    for p in pairs:
        by_project[p["project"]].append(p)
    for v in by_project.values():
        rng.shuffle(v)
    names = list(by_project)
    rng.shuffle(names)

    picked, seen = [], set()
    for proj in names:
        if len(picked) >= n:
            break
        p = by_project[proj][0]
        picked.append(p)
        seen.add((p["project"], p["pair_no"]))
    rest = [p for p in pairs if (p["project"], p["pair_no"]) not in seen]
    rng.shuffle(rest)
    picked.extend(rest[:max(0, n - len(picked))])
    return picked


def classify(rows, threshold, scope="owned"):
    """Split AexPy's output for one pair into the counts the verdict uses."""
    kept = rows if scope == "all" else [r for r in rows if owned(r)]
    at = [r for r in kept if int(r["rank"] or 0) >= threshold]
    high = [r for r in at if int(r["rank"] or 0) >= 100]
    return kept, at, high


def cache_state(pair, api_dir):
    """(pre, post) each as 'ok' / 'empty' / 'missing', for --dry-run."""
    pkg = DIST.get(pair["project"])
    if not pkg:
        return ("no-dist", "no-dist")
    out = []
    for tag in (pair["pre_release"], pair["post_release"]):
        p = api_dir / f"{pkg}@{version_of(tag)}.json"
        if not p.exists():
            out.append("missing")
        else:
            out.append("ok" if api_entities(p) > 0 else "empty")
    return tuple(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", default=str(ROOT / "results" / "rq1" / "pair_summary.csv"))
    ap.add_argument("--zero-kind", choices=["analyzed", "all"], default="analyzed",
                    help="analyzed: only pairs with core_py_files > 0 (200); "
                         "all: every pair with n_issues == 0 (227)")
    ap.add_argument("--sample", type=int, default=0, metavar="N",
                    help="stratified sample of N pairs (default 0 = all)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--module-scope", choices=["owned", "all"], default="owned",
                    help="owned: count only entities belonging to the "
                         "distribution under test (default); all: count every "
                         "entity AexPy reports, including ones from "
                         "dependencies installed alongside it")
    ap.add_argument("--threshold", type=int, default=60,
                    help="rank at or above which an AexPy row counts as a "
                         "public-API break for the verdict (default 60)")
    ap.add_argument("--min-rank", type=int, default=1,
                    help="lowest rank read from the diff, used for the n_rows "
                         "column and for --write-all (default 1)")
    ap.add_argument("--write-all", action="store_true",
                    help="write every row down to --min-rank instead of only "
                         "the rows the verdict uses (rank >= --threshold and "
                         "in --module-scope)")
    ap.add_argument("--retry-empty", action="store_true",
                    help="re-attempt versions whose cached extraction has no "
                         "classes or functions (slow: they usually fail again)")
    ap.add_argument("--out", default=str(ROOT / "results" / "rq1" / "aexpy_zero_bc_issues.csv"))
    ap.add_argument("--pairs-out",
                    default=str(ROOT / "results" / "rq1" / "aexpy_zero_bc_pairs.csv"))
    ap.add_argument("--resume", action="store_true",
                    help="carry forward pairs already recorded in --pairs-out "
                         "instead of retrying them")
    ap.add_argument("--refresh", action="append", default=[], metavar="PROJ:PAIR",
                    help="discard the cached extractions and diff for this "
                         "pair and redo it, overriding --resume; repeatable. "
                         "For extractions that came out partial: an import "
                         "error part-way through leaves a well-formed API "
                         "missing whole subpackages, which no amount of "
                         "re-reading the cache can detect")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--work", default=str(ROOT / "aexpy_work"))
    ap.add_argument("--keep-venvs", action="store_true")
    ap.add_argument("--timeout", type=int, default=1800)
    args = ap.parse_args()

    if not Path(args.summary).exists():
        sys.exit(f"error: not found: {args.summary}")

    all_rows, zero = load_population(args.summary, args.zero_kind)
    print(f"pair_summary.csv          {len(all_rows)} pairs")
    print(f"zero-BC ({args.zero_kind})       {len(zero)}")
    no_dist = [r for r in zero if r["project"] not in DIST]
    if no_dist:
        print(f"  no PyPI distribution    {len(no_dist)}  "
              f"{dict(Counter(r['project'] for r in no_dist))}")

    targets = (sample_pairs(zero, args.sample, args.seed)
               if args.sample else list(zero))
    targets.sort(key=lambda r: (r["project"], int(r["pair_no"])))
    mode = f"sample of {len(targets)}" if args.sample else "all"
    print(f"\nrunning {mode}: {len(targets)} pairs, "
          f"threshold rank >= {args.threshold}, scope {args.module_scope}\n")

    work = Path(args.work)
    api_dir, diff_dir = work / "api", work / "diff"

    if args.dry_run:
        state = Counter()
        for p in targets:
            state[cache_state(p, api_dir)] += 1
        installs = 0
        for (a, b), n in sorted(state.items()):
            print(f"  pre={a:<8} post={b:<8} {n}")
            installs += n * sum(1 for s in (a, b)
                                if s == "missing" or (s == "empty"
                                                      and args.retry_empty))
        print(f"\n  version installs needed (upper bound): {installs}")
        print("  'empty' = cached extraction with no classes/functions; "
              "skipped unless --retry-empty")
        return

    refresh = set()
    for spec in args.refresh:
        if ":" not in spec:
            sys.exit(f"error: --refresh wants PROJECT:PAIR_NO, got {spec!r}")
        proj, num = spec.rsplit(":", 1)
        refresh.add((proj, num))
    known = {(p["project"], p["pair_no"]) for p in targets}
    for k in refresh - known:
        sys.exit(f"error: --refresh {k[0]}:{k[1]} is not among the pairs "
                 f"being run")

    prior = {}
    if args.resume and Path(args.pairs_out).exists():
        with open(args.pairs_out, newline="", encoding="utf-8") as f:
            prior = {(r["project"], r["pair_no"]): r for r in csv.DictReader(f)}
        print(f"resuming: {len(prior)} pair(s) already recorded\n")

    diff_dir.mkdir(parents=True, exist_ok=True)
    aex = driver_venv(work, args.timeout)

    issue_rows, records = [], []

    def flush():
        """Write both CSVs as they stand.

        Called after every pair, not once at the end: a full run is well over a
        hundred wheel installs and takes hours, and an interrupted run used to
        leave nothing behind at all. Rewriting two small files per pair costs
        nothing next to an install, and it gives --resume something to carry
        forward.
        """
        issue_rows.sort(key=lambda r: (r["project"], int(r["pair_no"]),
                                       r["file"], r["bc_type"], r["message"]))
        write_csv(issue_rows, Path(args.out))
        Path(args.pairs_out).parent.mkdir(parents=True, exist_ok=True)
        with open(args.pairs_out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=PAIR_COLS, lineterminator="\n",
                               extrasaction="ignore")
            w.writeheader()
            w.writerows(records)

    for i, pair in enumerate(targets, 1):
        key = (pair["project"], pair["pair_no"])
        pkg = DIST.get(pair["project"], "")
        pre_v, post_v = version_of(pair["pre_release"]), version_of(pair["post_release"])
        rec = {"project": pair["project"], "pair_no": pair["pair_no"],
               "pre_release": pair["pre_release"],
               "post_release": pair["post_release"], "pypi": pkg,
               "pre_version": pre_v, "post_version": post_v,
               "changed_py_files": pair["changed_py_files"],
               "core_py_files": pair["core_py_files"],
               "status": "skipped", "reason": "", "verdict": "", "n_rows": 0,
               "n_owned": 0, "n_owned_at_threshold": 0, "n_owned_high": 0,
               "note": ""}
        label = f"[{i}/{len(targets)}] {pair['project']} #{pair['pair_no']}"

        if key in refresh:
            # Drop everything cached for this pair. The API JSONs are shared
            # with any other pair on the same version, which is the point: a
            # partial extraction is wrong for all of them.
            for v in (pre_v, post_v):
                (api_dir / f"{pkg}@{v}.json").unlink(missing_ok=True)
            (diff_dir / f"{pair['project']}_{pair['pair_no']}.json").unlink(
                missing_ok=True)
            print(f"{label}  refresh: cleared cached API and diff", flush=True)

        if key in prior and key not in refresh:
            rec = dict(prior[key])
            records.append(rec)
            # What is carried forward is the expensive part -- the extraction
            # and the diff -- not the verdict. The counts and the verdict are
            # recomputed from the cached diff, because --threshold,
            # --module-scope and the ownership rule can all have changed since
            # the pair was first run, and a stale verdict here against freshly
            # filtered rows would leave the two CSVs disagreeing.
            changes = diff_dir / f"{pair['project']}_{pair['pair_no']}.json"
            n = 0
            if rec["status"] == "ok" and changes.exists():
                rows, _, _ = to_rows(changes, pair, args.min_rank)
                kept, at, high = classify(rows, args.threshold, args.module_scope)
                rec.update(n_rows=len(rows), n_owned=len(kept),
                           n_owned_at_threshold=len(at), n_owned_high=len(high),
                           verdict="aexpy_only" if at else "agree")
                keep = rows if args.write_all else at
                issue_rows.extend(keep)
                n = len(keep)
            print(f"{label}  carried forward "
                  f"({rec['status']}, {n} rows)", flush=True)
            continue

        records.append(rec)
        if not pkg:
            rec["reason"] = "no-dist"
            rec["note"] = "project has no PyPI distribution mapped in DIST"
            print(f"{label}  skip: no PyPI distribution\n", flush=True)
            flush()
            continue

        print(f"{label} ({pkg} {pre_v} -> {post_v})", flush=True)

        failed = False
        for v in (pre_v, post_v):
            ok, reason, note = ensure_api(
                pkg, v, api_dir / f"{pkg}@{v}.json", work, args)
            if not ok:
                rec["reason"], rec["note"] = reason, note
                print(f"    skip: {note}\n", flush=True)
                failed = True
                break
        if failed:
            flush()
            continue

        changes = diff_dir / f"{pair['project']}_{pair['pair_no']}.json"
        if not changes.exists():
            from aexpy_issues import run as _run
            r = _run([str(aex), "diff",
                      str(api_dir / f"{pkg}@{pre_v}.json"),
                      str(api_dir / f"{pkg}@{post_v}.json"),
                      str(changes)], timeout=args.timeout)
            if r.returncode != 0 or not changes.exists():
                rec["reason"] = "diff"
                rec["note"] = (r.stderr or r.stdout).strip()[-160:]
                print(f"    skip: diff failed\n", flush=True)
                flush()
                continue

        rows, _, _ = to_rows(changes, pair, args.min_rank)
        kept, at, high = classify(rows, args.threshold, args.module_scope)
        rec.update(status="ok", n_rows=len(rows), n_owned=len(kept),
                   n_owned_at_threshold=len(at), n_owned_high=len(high),
                   verdict="aexpy_only" if at else "agree")
        # n_rows still counts everything, so the pairs CSV records how much was
        # filtered out even when the issues CSV no longer shows it.
        issue_rows.extend(rows if args.write_all else at)
        mark = "AEXPY FOUND" if at else "agree"
        print(f"    {mark}: {len(rows)} rows, {len(kept)} in scope, "
              f"{len(at)} at rank >= {args.threshold}\n", flush=True)
        flush()

    flush()
    ok = [r for r in records if r["status"] == "ok"]
    skipped = [r for r in records if r["status"] != "ok"]
    dis = [r for r in ok if r["verdict"] == "aexpy_only"]

    print("=" * 66)
    print(f"zero-BC pairs ({args.zero_kind})          {len(zero)}")
    print(f"  attempted                       {len(targets)}")
    print(f"  checked with AexPy              {len(ok)}")
    print(f"    AexPy also found nothing      {len(ok) - len(dis)}")
    print(f"    AexPy found a public break    {len(dis)}")
    print(f"  not checked                     {len(skipped)}"
          f"  (not evidence either way)")
    for reason, n in Counter(r["reason"] for r in skipped).most_common():
        by = Counter(r["project"] for r in skipped if r["reason"] == reason)
        print(f"    {reason:<12}{n:>4}  {REASONS.get(reason, '')}")
        print(f"      {dict(by.most_common(6))}")

    if ok:
        p = len(dis) / len(ok)
        lo, hi = wilson(len(dis), len(ok))
        note = ("all reachable pairs" if not args.sample
                else f"sample, seed {args.seed}")
        print(f"\n  disagreement rate {100*p:.1f}%  "
              f"95% CI [{100*lo:.1f}, {100*hi:.1f}]  ({note})")
        print(f"  denominator is the {len(ok)} pairs AexPy could check, "
              f"not all {len(zero)}")
    if dis:
        print("\n  pairs where AexPy reports a break we do not:")
        for r in sorted(dis, key=lambda r: -int(r["n_owned_at_threshold"])):
            print(f"    {r['project']:<20}#{r['pair_no']:<5}"
                  f"{r['n_owned_at_threshold']:>4} rows "
                  f"({r['n_owned_high']} High)  "
                  f"{r['pre_release']} -> {r['post_release']}")
        kinds = Counter(
            r["aexpy_kind"] for r in issue_rows
            if int(r["rank"] or 0) >= args.threshold
            and (args.module_scope == "all" or owned(r))
            and (r["project"], r["pair_no"]) in
            {(d["project"], d["pair_no"]) for d in dis})
        print("\n  kinds behind those rows:")
        for k, v in kinds.most_common():
            print(f"    {v:>4}  {k}")
    print(f"\nwrote {args.out} ({len(issue_rows)} rows)")
    print(f"wrote {args.pairs_out} ({len(records)} pairs)")


if __name__ == "__main__":
    main()
