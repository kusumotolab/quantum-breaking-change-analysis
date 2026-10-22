#!/usr/bin/env python
"""Count how many clients reach each breaking change, per library.

The analysis lives in impact_analyzer/; this reads the corpus, walks it once per
library, and writes the counts. See impact_analyzer/README.md for what is
DLocator's Algorithm 1 and what is extended, and for why the result is reported
at three levels rather than as one number.

The denominator is repositories, which is what every study this follows reports:
Xavier's 2.54% is a share of client systems, Zhang counts 5,538 repositories,
DLocator's headline is 169 of 916 projects, ICSE'22 counts 731. Files are the
wrong unit here for the same reason none of them used it -- one repository,
QDiff, holds 26,819 of Qiskit's 113,165 client files, all generated from one
template.

Per pair as well as pooled. Xavier's RQ3 compares a single release pair,
diff(Rn, Rn-1); a rate over every change in nine years is a different measure,
since a client counts once it touches any of them and the number then climbs
with how many pairs a library shipped rather than with exposure.

Input:  data/rq2/clients_final.csv  the corpus, from scripts/rq2/build_corpus.py
        results/rq1/bc_issues.csv      the changes, from scripts/rq1/detect_bc.py
        clients/, repos/
Output: results/rq2/impact_issues.csv   one row per breaking change
        results/rq2/impact_clients.csv  one row per (project, client repository)
        results/rq2/impact_pairs.csv    one row per release pair

Each project's rows are appended as it finishes, and a rerun skips the projects
already there. Qiskit alone is 14,085 changes against 9,689 clients, so losing a
finished library to a crash in a later one is not a cost worth carrying.

Usage:
    python scripts/rq2/measure_impact.py                  # every project
    python scripts/rq2/measure_impact.py --project dimod
"""

import argparse
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from library_model.exports import Library, build as build_library  # noqa: E402
from library_model.messages import (bc_identifiers, module_in,  # noqa: E402
                                    parse_message)
from impact_analyzer import (Usage, client_files, library_blobs,  # noqa: E402
                             match, read_source)

ISSUE_FIELDS = ["project", "pair_no", "bc_type", "owner", "member", "module",
                "unparsed", "internal", "n_L0", "n_L1"]
CLIENT_FIELDS = ["project", "client_repo", "n_bc_L0", "n_bc_L1"]
PAIR_FIELDS = ["project", "pair_no", "pre_release", "post_release", "n_bc",
               "n_clients", "n_L0", "pct_L0", "n_L1", "pct_L1"]


_SHARED = {}


def _init_worker(roots, blobs, exports):
    _SHARED["roots"], _SHARED["blobs"] = roots, blobs
    _SHARED["exports"] = exports


def _scan_one(arg):
    """Read one repository in a worker. -> (repo, indexed Usage) or (repo, None).

    Scanning is where the time goes -- 29s of a 29s dimod run, against 0s for
    516 changes x 913 clients of matching -- and it is per repository and
    independent, so it is the part worth spreading out.
    """
    repo, dest = arg
    u, n = scan_client(Path(dest), _SHARED["roots"], _SHARED["blobs"],
                       _SHARED["exports"])
    return repo, (u if n else None)


def scan_client(root, roots, blobs, exports=None):
    """-> an indexed Usage for one repository, and how many files fed it.

    client_files decides what belongs to the client: nothing under a virtualenv
    or a build directory, and nothing whose bytes the library itself published.
    Without it a committed .venv contributes site-packages/qiskit, and the
    repository appears to use every API in the library.
    """
    u, ok = Usage(), 0
    for path, raw in client_files(root, blobs, with_bytes=True):
        text = raw.decode("utf-8", "replace")
        if not any(r in text for r in roots):
            continue
        ok += u.feed(read_source(path, raw), roots, exports)
    return u.index(), ok


def measure(project, args, corpus, issues, pairs, modules):
    """-> (per-change rows, per-client counts, per-pair rows)."""
    issues = issues[issues["project"] == project]
    pairs = pairs[pairs["project"] == project]
    if issues.empty or pairs.empty:
        return [], {}, []

    url = pairs.iloc[0]["repo_url"]
    repo_dir = (Path(args.repos_dir) /
                url.rstrip("/").removesuffix(".git")
                   .split("github.com/")[-1].replace("/", "__"))

    # detect_bc.py already resolved the module and the entry points; the roots
    # are only needed to tell a library import from any other one while reading
    # the client.
    roots = set(modules[modules.project == project]["search_root"])
    if not roots:
        return [], {}, []
    issues = issues[issues.module.notna() & (issues.module != "")]
    if issues.empty:
        return [], {}, []

    # Which modules stopped offering each name. Empty means the name is still
    # reachable everywhere it was -- a move inside the package, which breaks
    # nobody who named the package.
    # Where the name was readable before the change. Used to say which `draw`
    # or `SampleSet` the client meant, not to decide whether the change counts:
    # every change is measured and every API is taken to be public, as Xavier
    # et al. assume. `offered_after` rides along in the output so the share that
    # kept another entry point can be reported without being acted on.
    def entry_of(row):
        return frozenset(set(str(row.offered_before).split("|")) - {"", "nan"})
    # What each module offers, for expanding `from qiskit import *`. Without it
    # a star-importing client resolves nothing: 119 of 3,491 Qiskit files.
    shas = sorted(set(pairs.pre_commit_sha) | set(pairs.post_commit_sha))
    lib = build_library(repo_dir, shas, roots, module_in) if repo_dir.exists() else Library()
    exports = {m: set(lib.names_of(m)) for m in lib.exports}

    blobs = library_blobs(repo_dir) if repo_dir.exists() else set()
    repos = sorted(corpus[corpus.project == project]["client_repo"])
    print(f"{project}: {len(issues):,d} changes, {len(repos):,d} clients, "
          f"roots {sorted(roots)}", flush=True)

    t0 = time.time()
    work = [(r, str(Path(args.clients) / r.replace("/", "__"))) for r in repos]
    work = [w for w in work if Path(w[1]).exists()]
    clients = {}
    with ProcessPoolExecutor(max_workers=args.jobs, initializer=_init_worker,
                             initargs=(roots, blobs, exports)) as ex:
        for i, (repo, u) in enumerate(ex.map(_scan_one, work, chunksize=8), 1):
            if u is not None:
                clients[repo] = u
            if i % 2000 == 0:
                print(f"  [{i:,d}/{len(work):,d}] {len(clients):,d} scanned",
                      flush=True)

    t_scan = time.time() - t0
    t0 = time.time()
    rows, per_client = [], defaultdict(lambda: defaultdict(int))
    per_pair = defaultdict(lambda: defaultdict(set))
    for r in issues.itertuples():
        owner, member = bc_identifiers(r._asdict())
        if member is None:
            rows.append({"project": project, "pair_no": r.pair_no,
                         "bc_type": r.bc_type, "owner": owner or "",
                         "member": member or "", "module": r.bc_module,
                         "unparsed": 1, "internal": 0,
                         "n_L0": 0, "n_L1": 0})
            continue
        mod = r.module
        offered = entry_of(r)
        n = {"L0": 0, "L1": 0}
        for repo, u in clients.items():
            lvl = match(u, owner, member, mod, offered)
            if lvl is None:
                continue
            reached = ["L0"] + (["L1"] if lvl == "L1" else [])
            for k in reached:
                n[k] += 1
                per_client[repo][k] += 1
                per_pair[r.pair_no][k].add(repo)
        rows.append({"project": project, "pair_no": r.pair_no, "bc_type": r.bc_type,
                     "owner": owner or "", "member": member, "module": mod,
                     "unparsed": 0, "internal": int(not offered),
                     "n_L0": n["L0"], "n_L1": n["L1"]})

    t_match = time.time() - t0
    print(f"  scan {t_scan:.0f}s / match {t_match:.0f}s "
          f"({len(issues):,d} changes x {len(clients):,d} clients)", flush=True)

    meta = {p.pair_no: (p.pre_release, p.post_release) for p in pairs.itertuples()}
    n_bc = issues[issues.unparsed_flag == 0].groupby("pair_no").size().to_dict() \
        if "unparsed_flag" in issues else issues.groupby("pair_no").size().to_dict()
    total = len(clients)
    pair_rows = []
    # every pair that shipped a change gets a row, including the ones no client
    # was touched by. Emitting only the pairs that reached someone dropped 35 of
    # 335 and pulled the median from 14.1% to 16.7% -- the zero pairs are a
    # result, not an absence of one.
    for pair_no in sorted(n_bc):
        pre, post = meta.get(pair_no, ("", ""))
        row = {"project": project, "pair_no": pair_no, "pre_release": pre,
               "post_release": post, "n_bc": n_bc.get(pair_no, 0),
               "n_clients": total}
        for lvl in ("L0", "L1"):
            hit = len(per_pair[pair_no][lvl])
            row[f"n_{lvl}"] = hit
            row[f"pct_{lvl}"] = round(100 * hit / total, 2) if total else ""
        pair_rows.append(row)
    return rows, per_client, pair_rows


def preflight(args, corpus, issues, pairs, modules):
    """Fail before the expensive part, not after it. -> list of complaints.

    A full run is half an hour and every mistake this session cost one: a module
    list that a caller forgot to pass, so every change without an enclosing class
    fell silent and openfermion reported 0 of 449 clients; an --out-dir still
    naming a directory the files had just been moved out of; a corpus and an
    issue set that no longer agreed on what the projects were called. None of
    them looked wrong while running.
    """
    bad = []
    have = {"corpus": set(corpus.project), "issues": set(issues.project),
            "pairs": set(pairs.project), "modules": set(modules.project)}
    common = set.intersection(*have.values())
    for k, v in have.items():
        missing = common ^ v
        if missing and k != "issues":     # issues may cover projects with no clients
            bad.append(f"{k} names projects the others do not: {sorted(missing)[:5]}")
    if not common:
        bad.append("no project appears in all four inputs")

    out = Path(args.out_dir)
    if out.exists() and not out.is_dir():
        bad.append(f"--out-dir {out} is not a directory")

    cached = sum(1 for r in list(corpus.client_repo.unique())[:200]
                 if (Path(args.clients) / r.replace("/", "__")).exists())
    if cached < 190:
        bad.append(f"only {cached}/200 sampled clients are under {args.clients}; "
                   f"the source cache looks incomplete")

    # end to end on the smallest project, which costs a second and exercises the
    # library graph, the resolver and the matcher together
    small = min(common, key=lambda p: len(corpus[corpus.project == p]))
    rows, per_client, pair_rows = measure(small, args, corpus, issues, pairs, modules)
    if not rows:
        bad.append(f"canary project {small} produced no rows")
    elif not any(v["L1"] for v in per_client.values()):
        bad.append(f"canary project {small}: no client reaches L1 at all")
    else:
        hit = sum(1 for v in per_client.values() if v["L1"])
        print(f"[preflight] {small}: {hit} clients reach L1, "
              f"{len(pair_rows)} pairs, {len(rows):,d} changes", flush=True)
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=None, help="restrict to one project")
    ap.add_argument("--corpus", default="data/rq2/clients_final.csv")
    ap.add_argument("--issues", default="results/rq1/bc_issues.csv")
    ap.add_argument("--pairs", default="data/rq1/pairs.csv")
    ap.add_argument("--modules", default="data/rq1/library_modules.csv")
    ap.add_argument("--repos-dir", default="repos")
    ap.add_argument("--clients", default="clients")
    ap.add_argument("--out-dir", default="results/rq2")
    ap.add_argument("--jobs", type=int, default=4, help="parallel repository scans")
    ap.add_argument("--skip-preflight", action="store_true")
    args = ap.parse_args()

    missing = [f"{k}: {v}" for k, v in (("corpus", args.corpus),
               ("issues", args.issues), ("pairs", args.pairs),
               ("modules", args.modules))
               if not Path(v).exists() or not Path(v).stat().st_size]
    if missing:
        for m in missing:
            print(f"[preflight] missing or empty -- {m}", file=sys.stderr)
        return 1

    issues = pd.read_csv(args.issues)
    # The identifiers come out of prose the detector writes, so a reworded
    # message stops matching and the change leaves the measurement with nothing
    # looking wrong. Say so loudly rather than quietly measuring less.
    unparsed = [m for m in issues["message"] if not parse_message(str(m))]
    if unparsed:
        print(f"WARNING: {len(unparsed):,d} of {len(issues):,d} messages "
              f"({100*len(unparsed)/len(issues):.1f}%) match no pattern; those "
              f"changes cannot reach any client.", file=sys.stderr)
        for m in unparsed[:5]:
            print(f"  unmatched: {m}", file=sys.stderr)

    corpus = pd.read_csv(args.corpus)
    pairs = pd.read_csv(args.pairs)
    modules = pd.read_csv(args.modules)

    if not args.skip_preflight:
        bad = preflight(args, corpus, issues, pairs, modules)
        if bad:
            for b in bad:
                print(f"[preflight] {b}", file=sys.stderr)
            print("refusing to start; pass --skip-preflight to override",
                  file=sys.stderr)
            return 1

    projects = [args.project] if args.project else sorted(corpus.project.unique())

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    sinks = [(out / "impact_issues.csv", ISSUE_FIELDS),
             (out / "impact_clients.csv", CLIENT_FIELDS),
             (out / "impact_pairs.csv", PAIR_FIELDS)]
    done = set()
    if not args.project:
        for path, _ in sinks:
            if path.exists() and path.stat().st_size:
                done |= set(pd.read_csv(path).project.unique())
        if done:
            print(f"resuming: {sorted(done)} already measured")
            projects = [p for p in projects if p not in done]

    for project in projects:
        rows, per_client, pair_rows = measure(project, args, corpus, issues, pairs, modules)
        if not rows:
            print(f"{project}: nothing to measure", file=sys.stderr)
            continue
        client_rows = [{"project": project, "client_repo": c,
                        "n_bc_L0": v["L0"], "n_bc_L1": v["L1"]}
                       for c, v in sorted(per_client.items())]
        for (path, fields), data in zip(sinks, (rows, client_rows, pair_rows)):
            header = not path.exists() or not path.stat().st_size
            pd.DataFrame(data, columns=fields).to_csv(
                path, mode="a", header=header, index=False)
        hit = sum(1 for v in per_client.values() if v["L1"])
        total = pair_rows[0]["n_clients"] if pair_rows else 0
        print(f"  {project}: {hit:,d} of {total:,d} clients reach L1\n", flush=True)


if __name__ == "__main__":
    sys.exit(main() or 0)
