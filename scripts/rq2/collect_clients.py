#!/usr/bin/env python
"""Enumerate the repositories that import each studied library.

Discovery is import-statement code search only. GitHub's dependency graph was
the other channel, but it has no package linked for 6 of the 18 projects, so the
corpus would have been built to a different standard per library -- the one
confound a per-project impact rate cannot carry. Dropping it costs 33.8% of the
verified clients, whose imports exist but sit outside GitHub's code index.

Exhaustive, not first-1000. GitHub returns at most 1000 results per query but
reports the true total, so a `size:` range that overflows is split until every
slice fits. Verified on mitiq: 3 + 24 + 50 under three ranges matches the
unsplit total of 77. Files over 384 KB are not indexed at all -- `size:>384000`
returns zero -- which is the honest bound on "all of them", together with
repositories GitHub has not indexed and imports built at runtime.

Both `language:python` and `language:"Jupyter Notebook"` are queried. GitHub
files .ipynb under its own language, so the first alone hides every notebook:
"import dimod" returns 4320 hits unqualified against 2792 under python.

Searching uses the full namespace, not its first component. Truncating to a root
collapses qiskit-aer's `qiskit.providers.aer` into `qiskit`, which matches
239,616 files against the namespace's own 21,764 -- an eleven-fold over-match
that also drags in every Qiskit client. `dwave` would likewise merge
dwave-system, dwave-cloud-client and dwave-graphs. The `from X` form is a prefix,
so `from braket` still reaches all eighteen `braket.*` packages without
enumerating them, and a namespace shared by two projects is searched once.

The library's own repository is kept and flagged `is_library` rather than
excluded, as are repositories under the library's organisation (`is_self_org`).

Input:  data/rq1/library_modules.csv  from scripts/rq1/library_modules.py
        data/rq1/pairs.csv      project -> GitHub slug
Output: data/rq2/corpus/clients_index.csv    one row per (root, form, language, repository)
        data/rq2/corpus/clients_metadata.csv fork / archived / size / dates
        data/rq2/clients.csv          one row per (project, repository)

Usage:
    python scripts/rq2/collect_clients.py                    # all three stages
    python scripts/rq2/collect_clients.py --stages table     # rebuild the join only
    python scripts/rq2/collect_clients.py --root mitiq       # one namespace
"""

import argparse
import csv
import itertools
import json
import re
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

import pandas as pd

INDEX_FIELDS = ["project", "module", "form", "language", "client_repo"]
# What each query was asked and what it returned. The index alone cannot say
# whether a query came back whole -- a walk that reported 9 of 6,464 files still
# writes a plausible-looking handful of repositories -- so the two file counts
# are kept beside it, as the record that each query came back whole.
QUERY_FIELDS = ["module", "form", "language", "walked_files", "true_files",
                "repos", "agreement"]
META_FIELDS = ["client_repo", "exists", "is_fork", "parent", "is_archived", "is_empty",
               "stars", "forks", "disk_kb", "pushed_at", "created_at", "language"]
# One row per (project, repository), the same unit as clients_final.csv. A
# repository that imports several studied libraries appears once per library:
# 43% of them do, and backordinary/QDP-FSL does it fourteen times. Keeping the
# libraries in one pipe-joined cell instead made the two files count different
# things -- 23,525 rows against 23,680 -- which read as a corpus that had grown
# under filtering.
TABLE_FIELDS = ["project", "client_repo", "url", "n_projects", "search_roots",
                "is_library", "is_self_org", "is_fork", "parent", "is_archived",
                "created_at", "pushed_at", "stars", "forks", "disk_kb", "language"]

LANGUAGES = ("python", '"Jupyter Notebook"')
MAX_INDEXED = 384_001          # GitHub does not index files at or above this size
PAGE_CAP = 10                  # 10 pages x 100 = the 1000-result ceiling


def gh(args, timeout=90):
    r = subprocess.run(["gh", "api", "-X", "GET", "search/code", *args],
                       capture_output=True, text=True, timeout=timeout)
    return r.stdout, r.stderr


class SearchFailed(Exception):
    """A query did not return a count, which is not the same as returning zero."""


def total(query, delay, retries=4):
    """-> file count for this query. Raises rather than reporting a failure as 0.

    `import qiskit` came back empty during a run and was recorded as zero files,
    zero repositories -- the whole project vanished from the corpus while the
    log said [ok]. Any response that is not a number means the query failed, so
    it is retried with backoff and finally raised, never silently believed.
    """
    for attempt in range(retries):
        out, err = gh([f"-fq={query}", "-fper_page=1", "--jq=.total_count"])
        time.sleep(delay)
        try:
            return int(out.strip())
        except ValueError:
            wait = 30 * (attempt + 1)
            print(f"    [retry] count for {query!r}: {(out + err).strip()[:90]!r}, "
                  f"sleeping {wait}s", file=sys.stderr)
            time.sleep(wait)
    raise SearchFailed(query)


REPO_NAME = re.compile(r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$")


def page_repos(query, delay, retries=4):
    """-> repository names across every page GitHub will serve for this query.

    A 429 comes back on stdout as a JSON body, not as an error, and splitting it
    on whitespace yields fragments that look like results. Twenty-three of those
    reached the index before this was caught -- and worse than the junk names,
    the page they replaced was silently lost. Anything not shaped like
    owner/name means the page failed, so it is retried rather than accepted.
    """
    found = set()
    for page in range(1, PAGE_CAP + 1):
        for attempt in range(retries):
            out, err = gh([f"-fq={query}", "-fper_page=100", f"-fpage={page}",
                           "--jq=.items[].repository.full_name"])
            time.sleep(delay)
            got = [x for x in out.split() if x]
            if all(REPO_NAME.match(x) for x in got):
                break
            wait = 30 * (attempt + 1)
            print(f"    [retry] page {page} of {query!r}: bad response, "
                  f"sleeping {wait}s", file=sys.stderr)
            time.sleep(wait)
        else:
            print(f"    [lost] page {page} of {query!r} after {retries} tries",
                  file=sys.stderr)
            break
        found |= set(got)
        if len(got) < 100:
            break
    return found


# GitHub's result counts are approximate and do not decompose: `"from cirq"
# language:"Jupyter Notebook" size:0..191999` reports 1,296 while its two halves
# report 1,058 and 217, and the same query answers 1,296 every time, so this is
# the count's nature and not a flaky read. Sums were seen to fall up to 9% short
# of the range they cover, and to exceed it as well.
#
# So agreement cannot be exact, and the thresholds are set where the noise ends
# and real loss begins: the walks that actually failed came back with 0.1%, 1.6%
# and 14.8% of their files, an order of magnitude away from the drift. The split
# check is the loose canary that localises a retry; the whole-query check is the
# gate that decides whether a query is written at all.
AGREE_SPLIT = 0.70
AGREE_TOTAL = 0.85


def walk(base, lo, hi, delay, depth=0, attempts=3):
    """Split [lo, hi) until each slice is under the result cap. -> repos, files.

    Every split is checked against its parent. Under load GitHub answers a count
    with a well-formed number that is simply wrong -- not an error, not always a
    zero -- and a slice that comes back small is indistinguishable from a slice
    that is small. `"import qutip" language:python` split into halves reporting 4
    and 5 files, both under the paging cap, so the walk finished satisfied having
    seen 9 of the query's 6,464 files. qutip's own repository was not among its
    clients and nothing in the run looked wrong.

    The halves must account for the parent, which costs nothing extra to check
    because both numbers are already in hand, and localises the retry to the
    subtree that lied.
    """
    query = f"{base} size:{lo}..{hi - 1}"
    n = total(query, delay)
    if n == 0:
        return set(), 0
    if n <= 1000 or depth >= 12 or hi - lo <= 1:
        if n > 1000:
            print(f"    [cap] {query}: {n:,d} files, only the first 1,000 "
                  f"results are reachable", file=sys.stderr)
        return page_repos(query, delay), n
    mid = lo + (hi - lo) // 2
    for attempt in range(attempts):
        a, na = walk(base, lo, mid, delay, depth + 1)
        b, nb = walk(base, mid, hi, delay, depth + 1)
        if na + nb >= n * AGREE_SPLIT:
            return a | b, na + nb
        print(f"    [split] {query}: halves report {na + nb:,d} of {n:,d} files, "
              f"redoing ({attempt + 1}/{attempts})", file=sys.stderr)
    raise SearchFailed(f"{query}: halves report {na + nb:,d} of {n:,d} files")


STABLE = 0.97   # two walks this close covered the same ground


def walk_reconciled(base, delay, attempts=3):
    """-> repos, files walked, files the whole-query count claims.

    The per-split check above cannot see a lie told about the root itself, so the
    finished walk is compared against the same query asked without any size
    filter -- an independent measurement of the same number.

    Falling short of it is not proof of loss, because that count is approximate.
    Repeating the walk tells the two apart. A walk that lost data loses different
    data each time: `"import qutip" language:python` came back with 9 files on one
    run and 5,965 on the next. A walk that merely disagrees with the count
    reproduces itself: `"from qiskit_aer" language:"Jupyter Notebook"` covered
    11,290 files in one run and 11,382 in another hours later, both against a
    reported 13,456. So two attempts landing in the same place is accepted as
    having covered what the API will serve, and the repositories from every
    attempt are unioned either way.
    """
    seen, best, files, expected = set(), 0, 0, 0
    for attempt in range(attempts):
        repos, files = walk(base, 0, MAX_INDEXED, delay)
        seen |= repos
        expected = total(base, delay)
        if expected == 0 or files >= expected * AGREE_TOTAL:
            return seen, files, expected, "count"
        if best and min(files, best) >= max(files, best) * STABLE:
            print(f"    [stable] {base}: {files:,d} and {best:,d} of "
                  f"{expected:,d} files, two walks agree", file=sys.stderr)
            return seen, max(files, best), expected, "stable"
        print(f"    [short] {base}: walked {files:,d} of {expected:,d} files, "
              f"redoing ({attempt + 1}/{attempts})", file=sys.stderr)
        best = max(best, files)
    raise SearchFailed(f"{base}: walked {files:,d} of {expected:,d} files")


def import_forms(ns):
    """The ways a client names this namespace at the top of a file.

    Both are prefixes: "import a.b" matches `import a.b.c`, and "from a.b"
    matches `from a.b.c import x`, so sub-packages need no separate queries.
    """
    return [f'"import {ns}"', f'"from {ns}"']


def query_plan(mods):
    """-> [(namespace to search, projects it belongs to)], fewest queries.

    Both query forms are prefixes, so when every namespace under a root belongs
    to the same single project the root covers them all in one query. Braket
    ships eighteen braket.* packages and no other studied library claims the
    root, which turns 72 queries into 4. Roots shared between projects (dwave,
    jkq, qiskit) are left alone -- collapsing them would merge the projects.

    stage_table reads the index back by this same key, so the two must not
    drift apart.
    """
    ns_projects = defaultdict(set)
    for m in mods.itertuples():
        ns_projects[m.module].add(m.project)
    root_owners = defaultdict(set)
    for ns, ps in ns_projects.items():
        root_owners[ns.split(".")[0]] |= ps
    collapsed = {}
    for ns, ps in ns_projects.items():
        root = ns.split(".")[0]
        key = root if len(root_owners[root]) == 1 and root not in ns_projects else ns
        collapsed.setdefault(key, set()).update(ps)
    return sorted(collapsed.items())


# --- stage 1: discovery ------------------------------------------------------

def stage_discover(args, namespaces):
    out, qpath = Path(args.index), Path(args.queries)
    out.parent.mkdir(parents=True, exist_ok=True)

    # Resume reads the query log, not the index. A query that legitimately finds
    # nothing writes no index rows, so the index cannot tell it from one that was
    # never run: the twenty-two empty namespaces were re-searched on every
    # restart, and a query dropped from the index to force a redo would have been
    # skipped if the log had not also been trimmed.
    done = set()
    if qpath.exists():
        with qpath.open(newline="") as f:
            done = {(r["module"], r["form"], r["language"]) for r in csv.DictReader(f)}

    need_index_header = not out.exists() or out.stat().st_size == 0
    need_query_header = not qpath.exists() or qpath.stat().st_size == 0
    fh, qfh = out.open("a", newline=""), qpath.open("a", newline="")
    w = csv.DictWriter(fh, fieldnames=INDEX_FIELDS)
    qw = csv.DictWriter(qfh, fieldnames=QUERY_FIELDS)
    if need_index_header:
        w.writeheader()
    if need_query_header:
        qw.writeheader()

    for ns, projects in namespaces:
        for form, lang in itertools.product(import_forms(ns), LANGUAGES):
            if (ns, form, lang) in done:
                print(f"  [skip] {ns} {form} {lang}")
                continue
            try:
                repos, files, true_files, agreement = walk_reconciled(
                    f"{form} language:{lang}", args.delay)
            except SearchFailed as e:
                print(f"  [FAIL] {ns} {form} {lang}: {e}", file=sys.stderr)
                print(f"  [FAIL] {ns:26s} {form:30s} {lang:18s} "
                      f"-- not written, rerun to fill", flush=True)
                continue
            for repo in sorted(repos):
                for p in projects:
                    w.writerow({"project": p, "module": ns, "form": form,
                                "language": lang, "client_repo": repo})
            qw.writerow({"module": ns, "form": form, "language": lang,
                         "walked_files": files, "true_files": true_files,
                         "repos": len(repos), "agreement": agreement})
            fh.flush()
            qfh.flush()
            print(f"  [ok]   {ns:26s} {form:30s} {lang:18s} "
                  f"files {files:7,d}/{true_files:<7,d}  repos {len(repos):6,d}",
                  flush=True)
    fh.close()
    qfh.close()


# --- stage 2: repository metadata -------------------------------------------

FRAGMENT = """
    a%d: repository(owner: %s, name: %s) {
      nameWithOwner isFork isArchived isEmpty stargazerCount forkCount diskUsage
      pushedAt createdAt
      parent { nameWithOwner }
      primaryLanguage { name }
    }"""


def run_graphql(batch):
    body = "".join(FRAGMENT % (i, json.dumps(o), json.dumps(n))
                   for i, (o, n) in enumerate(batch))
    r = subprocess.run(["gh", "api", "graphql", "-f", f"query=query {{{body}\n}}"],
                       capture_output=True, text=True, timeout=180)
    if not r.stdout.strip():
        return None, r.stderr.strip()
    try:
        return json.loads(r.stdout), None
    except json.JSONDecodeError as e:
        return None, str(e)


def meta_row(repo, node):
    if node is None:
        return dict.fromkeys(META_FIELDS, "") | {"client_repo": repo, "exists": 0}
    return {
        "client_repo": repo, "exists": 1,
        "is_fork": int(bool(node["isFork"])),
        "parent": (node.get("parent") or {}).get("nameWithOwner", ""),
        "is_archived": int(bool(node["isArchived"])),
        "is_empty": int(bool(node["isEmpty"])),
        "stars": node["stargazerCount"], "forks": node["forkCount"],
        "disk_kb": node["diskUsage"], "pushed_at": node["pushedAt"],
        "created_at": node["createdAt"],
        "language": (node.get("primaryLanguage") or {}).get("name", ""),
    }


def stage_metadata(index_path, out_path, batch_size, delay):
    repos = sorted(set(pd.read_csv(index_path)["client_repo"]))
    out = Path(out_path)
    done = set()
    if out.exists():
        with out.open(newline="") as fh:
            done = {r["client_repo"] for r in csv.DictReader(fh)}
    todo = [r for r in repos if r not in done]
    print(f"\n=== metadata: {len(repos)} repositories, {len(todo)} to fetch")
    if not todo:
        return
    fh = out.open("a", newline="")
    w = csv.DictWriter(fh, fieldnames=META_FIELDS)
    if not done:
        w.writeheader()
    for start in range(0, len(todo), batch_size):
        chunk = todo[start:start + batch_size]
        data, err = run_graphql([tuple(r.split("/", 1)) for r in chunk])
        if data is None:
            print(f"  [warn] batch at {start}: {err}", file=sys.stderr)
            time.sleep(5)
            continue
        nodes = data.get("data") or {}
        for i, repo in enumerate(chunk):
            w.writerow(meta_row(repo, nodes.get(f"a{i}")))
        fh.flush()
        print(f"  [{min(start + batch_size, len(todo))}/{len(todo)}]")
        time.sleep(delay)
    fh.close()


# --- stage 3: one row per repository ----------------------------------------

def stage_table(index_path, meta_path, modules_path, pairs_path, out_path):
    # The index is append-only and keeps every namespace ever searched, including
    # ones later found not to be import names at all: PennyLane's qchem/ is a
    # distribution directory, and `import qchem` matched 229 quantum-chemistry
    # repositories that have nothing to do with PennyLane. library_modules.csv is
    # what the study claims the libraries are called, so it decides what counts
    # here, and dropping a namespace there drops its rows without rewriting the
    # record of what was searched.
    valid = {(p, ns) for ns, ps in query_plan(pd.read_csv(modules_path))
             for p in ps}

    pairs = pd.read_csv(pairs_path)
    lib_slug, lib_org = {}, {}
    for p in pairs.drop_duplicates("project").itertuples():
        slug = p.repo_url.replace("https://github.com/", "").rstrip("/")
        lib_slug[p.project] = slug.lower()
        lib_org[p.project] = slug.split("/")[0].lower()

    root_of = {ns: ps for ns, ps in query_plan(pd.read_csv(modules_path))}

    meta = {r["client_repo"]: r for r in csv.DictReader(open(meta_path))}
    roots, projects = defaultdict(set), defaultdict(set)
    dropped = defaultdict(int)
    for r in csv.DictReader(open(index_path)):
        if (r["project"], r["module"]) not in valid:
            dropped[(r["project"], r["module"])] += 1
            continue
        roots[r["client_repo"]].add(r["module"])
        projects[r["client_repo"]].add(r["project"])
    for (p, ns), n in sorted(dropped.items()):
        print(f"  [stale] {p} {ns}: {n:,d} index rows ignored "
              f"(not in {modules_path})")

    rows = []
    for repo in sorted(roots):
        m = meta.get(repo, {})
        if m.get("exists") == "0":
            continue
        ps = sorted(projects[repo])
        low = repo.lower()
        for project in ps:
            rows.append({
                "project": project,
                "client_repo": repo, "url": f"https://github.com/{repo}",
                "n_projects": len(ps),
                "search_roots": "|".join(sorted(r for r in roots[repo]
                                                if project in root_of.get(r, ()))),
                "is_library": int(low == lib_slug[project]),
                "is_self_org": int(low.split("/")[0] == lib_org[project]),
                "is_fork": m.get("is_fork", ""), "parent": m.get("parent", ""),
                "is_archived": m.get("is_archived", ""),
                "created_at": (m.get("created_at") or "")[:10],
                "pushed_at": (m.get("pushed_at") or "")[:10],
                "stars": m.get("stars", ""), "forks": m.get("forks", ""),
                "disk_kb": m.get("disk_kb", ""), "language": m.get("language", ""),
            })
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows, columns=TABLE_FIELDS).to_csv(out, index=False)
    n_lib = sum(r["is_library"] for r in rows)
    n_org = sum(r["is_self_org"] for r in rows)
    print(f"\nwrote {out} ({len(rows)} pairs, "
          f"{len({r['client_repo'] for r in rows})} repositories; "
          f"{n_lib} are a studied library, {n_org} under its organisation)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modules", default="data/rq1/library_modules.csv")
    ap.add_argument("--pairs", default="data/rq1/pairs.csv")
    ap.add_argument("--index", default="data/rq2/corpus/clients_index.csv")
    ap.add_argument("--queries", default="data/rq2/corpus/clients_queries.csv",
                    help="per-query file counts; also what resume reads")
    ap.add_argument("--metadata", default="data/rq2/corpus/clients_metadata.csv")
    ap.add_argument("--out", default="data/rq2/clients.csv")
    ap.add_argument("--stages", default="discover,metadata,table")
    ap.add_argument("--root", default=None, help="restrict discovery to one namespace")
    ap.add_argument("--delay", type=float, default=6.8,
                    help="seconds between code search calls (limit is 10/min)")
    ap.add_argument("--batch", type=int, default=50, help="repositories per GraphQL call")
    args = ap.parse_args()
    stages = args.stages.split(",")

    namespaces = query_plan(pd.read_csv(args.modules))
    if args.root:
        namespaces = [(n, p) for n, p in namespaces if n == args.root or n.startswith(args.root + ".")]

    if "discover" in stages:
        print(f"searching {len(namespaces)} namespaces")
        stage_discover(args, namespaces)
    if "metadata" in stages:
        stage_metadata(args.index, args.metadata, args.batch, 1.0)
    if "table" in stages:
        stage_table(args.index, args.metadata, args.modules, args.pairs, args.out)


if __name__ == "__main__":
    main()
