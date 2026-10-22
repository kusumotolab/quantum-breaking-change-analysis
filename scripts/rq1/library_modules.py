#!/usr/bin/env python
"""Derive the import namespaces each library ships, across the whole studied span.

Client discovery searches for import statements, so it needs the names a client
would write. Taking them from the paths in bc_issues.csv skews the denominator:
a package with two breaking changes contributes the common prefix of just those
two files (`cirq_web.circuits.symbols` rather than `cirq_web`), while a namespace
package with changes spread across it contributes only the namespace root
(`dwave` rather than `dwave.system`, which then also matches dwave-cloud-client
and dwave-graphs clients). Either way the set of clients found is not the set of
clients the library has.

The namespace is read off the repository tree instead: a directory holding
__init__.py is a package, and one without is a namespace, so the walk continues
into it. That separates dwave.system from dwave.cloud from dwave.graphs without
being told about them.

Every pair's pre and post commit is inspected, not just the latest, because the
names move: qiskit-aer shipped as qiskit.providers.aer before qiskit_aer, ddsim
and qmap were jkq before mqt, dwave-graphs was dwave_networkx, and simulaqron
also shipped cqc and virtNode. A search that knows only current names misses
every client of the earlier ones.

Input:  data/rq1/pairs.csv, repos/
Output: data/rq1/library_modules.csv  one row per (project, import namespace)

Usage:
    python scripts/rq1/library_modules.py
"""

import argparse
import subprocess
from collections import defaultdict
from pathlib import Path

import pandas as pd

SOURCE_ROOTS = ("src", "python", "lib", "packages")
NON_PACKAGE = {"test", "tests", "docs", "doc", "examples", "example", "benchmarks",
               "benchmark", "dev_tools", "tools", "rtd_docs", "perf", "scripts",
               "utils_test", "conftest", "tests_integration"}

# Names too common to search on. SimulaQron ships top-level packages called cli,
# general, local and toolbox; `import cli` matches 3.08 million files on GitHub
# and `import general` 101 thousand, essentially none of them SimulaQron's. A
# client of these would have to be found through one of the library's
# distinctive namespaces instead, so they are dropped rather than searched.
GENERIC = {"cli", "general", "local", "toolbox", "common", "core", "utils", "util",
           "config", "client", "server", "api", "base", "main", "app", "lib",
           "data", "models", "settings", "helpers", "shared"}

MANIFESTS = {"setup.py", "setup.cfg", "pyproject.toml"}


def tree(repo_dir, sha):
    r = subprocess.run(["git", "-C", str(repo_dir), "ls-tree", "-r", "--name-only", sha],
                       capture_output=True, text=True)
    return r.stdout.splitlines() if r.returncode == 0 else []


def dist_dirs(files, have_init):
    """-> directories that package something rather than being importable.

    A monorepo gives each distribution its own directory, and that directory is
    not part of any import path: PennyLane keeps setup.py and pennylane_qchem/
    under qchem/, so a client writes `import pennylane_qchem`. Most such names
    give themselves away by not being identifiers (cirq-google), but qchem is
    one, so it was read as a namespace package and searched as `import qchem` --
    which found 229 unrelated quantum-chemistry repositories and no PennyLane
    client that `import pennylane` had not already found.

    Holding a manifest is the signal, not the name. A directory that is itself
    a package is never one, so a distribution laid out as pkg/setup.py beside
    pkg/__init__.py keeps its name.
    """
    out = set()
    for f in files:
        head, _, tail = f.rpartition("/")
        if tail in MANIFESTS and head:
            d = tuple(head.split("/"))
            if d not in have_init:
                out.add(d)
    return out


def namespaces(files):
    """-> import namespaces, as component tuples.

    A path is kept only up to the shallowest ancestor that is itself a package,
    so `dwave/system/__init__.py` yields dwave.system when `dwave/__init__.py`
    is absent, and just `dwave` when it is present.
    """
    inits = {f for f in files if f.endswith("/__init__.py")}
    have_init = {tuple(f.split("/")[:-1]) for f in inits}
    dists = dist_dirs(files, have_init)
    out = set()
    for parts in have_init:
        parts = list(parts)
        prefix = []
        while parts:
            prefix.append(parts[0])
            if parts[0] in SOURCE_ROOTS or tuple(prefix) in dists:
                parts = parts[1:]
            else:
                prefix.pop()
                break
        # dist-dir layout whose name was never importable: cirq-google/cirq_google/...
        if len(parts) > 1 and not parts[0].isidentifier() and parts[1].isidentifier():
            parts = parts[1:]
        if not parts or not all(p.isidentifier() for p in parts):
            continue
        if any(p in ("test", "tests") for p in parts):
            continue
        if parts[0] in NON_PACKAGE or (len(parts) == 1 and parts[0] in GENERIC):
            continue
        out.add(tuple(parts))
    # keep the shortest chain: a.b is dropped when a is itself a package
    kept = set()
    for c in sorted(out, key=len):
        if not any(c[:len(k)] == k for k in kept):
            kept.add(c)
    return kept


def uncollapsed(seen):
    """The namespaces as observed, before any ancestor swallowed its children."""
    return set(seen)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", default="data/rq1/pairs.csv")
    ap.add_argument("--repos-dir", default="repos")
    ap.add_argument("--out", default="data/rq1/library_modules.csv")
    ap.add_argument("--min-releases", type=int, default=1,
                    help="drop a namespace seen in fewer commits than this")
    args = ap.parse_args()

    pairs = pd.read_csv(args.pairs)
    per_project = {}
    for project, grp in pairs.groupby("project", sort=True):
        url = grp.iloc[0]["repo_url"]
        d = Path(args.repos_dir) / url.rstrip("/").removesuffix(".git").split("github.com/")[-1].replace("/", "__")
        if not d.exists():
            print(f"[skip] {project}: no clone at {d}")
            continue
        seen = defaultdict(int)
        shas = set(grp["pre_commit_sha"]) | set(grp["post_commit_sha"])
        for sha in shas:
            for ns in namespaces(tree(d, sha)):
                seen[ns] += 1

        # Collapsing per commit is not enough. braket/__init__.py exists in the
        # early releases and not the late ones, so the same distribution yields
        # `braket` from one commit and eighteen `braket.*` from another; a client
        # writes `braket` either way. Whenever an ancestor was ever seen, its
        # descendants belong to it.
        ancestors = sorted(seen, key=len)
        kept = set()
        for ns in ancestors:
            if not any(ns[:len(k)] == k for k in kept):
                kept.add(ns)

        # No share threshold. A namespace that shows up in a handful of commits
        # is usually a rename boundary, not noise: jkq appears in 6 of ddsim's 34
        # and dwave.graphs in 1 of 8, and both are exactly the old and new names
        # clients were written against. Dropping them loses the era the rename
        # separates. Generic names are excluded by GENERIC instead, at the point
        # where the namespace is read.
        per_project[project] = (kept, dict(seen), len(shas), uncollapsed(seen))

    # Collapsing to an ancestor is only safe when that ancestor belongs to one
    # library. dwave-system carries dwave/__init__.py in its older releases, so
    # dwave.system collapsed to `dwave` -- and so did dwave-cloud-client's, which
    # left the two projects with identical namespaces and no way to tell their
    # clients apart. Where a root is claimed by more than one studied project,
    # each keeps its own deeper namespaces.
    claimed = defaultdict(set)
    for project, (kept, _, _, _) in per_project.items():
        for ns in kept:
            claimed[ns[0]].add(project)

    rows = []
    for project, (kept, seen, n_shas, deep) in sorted(per_project.items()):
        final = set()
        for ns in kept:
            if len(ns) == 1 and len(claimed[ns[0]]) > 1:
                below = {d for d in deep if d[0] == ns[0] and len(d) > 1}
                if below:
                    print(f"  [split] {project}: {ns[0]} is shared -> "
                          f"{sorted('.'.join(b) for b in below)}")
                    final |= below
                    continue
            final.add(ns)
        for ns in sorted(final):
            rows.append({"project": project, "module": ".".join(ns),
                         "search_root": ns[0],
                         "n_commits": seen.get(ns, 0), "n_commits_total": n_shas})
        print(f"{project:20s} {sorted('.'.join(n) for n in final)}")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"\nwrote {out} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
