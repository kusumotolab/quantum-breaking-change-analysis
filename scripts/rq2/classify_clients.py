#!/usr/bin/env python
"""Separate client programs from copies of the libraries they appear to use.

Import evidence alone cannot tell a program that calls Qiskit from a re-upload
of Qiskit itself: both import qiskit, in files that parse the same way. Manual
review of the twenty-five largest candidates found not one ordinary client among
them, and three different reasons why:

  library copy      JoseCarlos458/qiskit, Arka221B/Qiskit_terra, HAMEEMM/qiskit,
                    ziahmed/cirq, quantumlib/Cirq itself -- whole trees, with the
                    library's own setup.py and docs
  vendored copy     AayushSarkar/cirq-playground carries Cirq-main/cirq-core
                    inside an otherwise unremarkable repository
  installed copy    AayushSarkar/Qiskit-Experiment-Hub committed .venv/, so
                    site-packages/qiskit was counted as the client's own code

verify_clients.py classifies by reading the root manifest and asking PyPI which
repository the distribution points back to, which by construction only ever
recognises the official repository. A fork, a re-upload and a vendored directory
all pass it as programs.

So provenance is decided by identity instead. Every library clone under repos/
holds, in its object database, the exact bytes of every version of every file it
has ever shipped, and git names a blob by the SHA-1 of its content. Hashing a
client's files the same way asks a question with no threshold in it: is this file
one that the library itself published? No history of the client is needed, and
nothing has to be downloaded again.

A third signal is recorded but not acted on. Research artefacts generate their
clients: QDiff carries 26,819 files that are one 178-line template repeated with
two lines changed, which is 15.4% of everything found for Qiskit. The three
studies this work follows deduplicate nothing, and removing duplicates moved our
own per-repository result by 0.1pt, so these stay in the corpus with the
measurements attached rather than being cut on a threshold this script invents.

Input:  repos/                        library clones, full history
        clients/                      client source, from verify_clients.py
        data/rq2/corpus/clients_verified.csv  which projects each client matched
        data/rq1/library_modules.csv   the namespaces each library ships
Output: data/rq2/corpus/clients_provenance.csv  one row per (project, client repo)

Usage:
    python scripts/rq2/classify_clients.py
    python scripts/rq2/classify_clients.py --jobs 8
"""

import argparse
import csv
import hashlib
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from verify_clients import (KEEP_SUFFIX, imported_names, matches,  # noqa: E402
                            notebook_source)

FIELDS = ["project", "client_repo", "n_import_files", "n_copied", "copied_share",
          "n_installed", "n_distinct", "dup_share", "n_files", "n_files_copied",
          "has_vendored_pkg", "n_unparsed", "verdict"]

# A path under any of these is the library as installed or vendored, never the
# client's own code. site-packages is decisive on its own; the others are the
# conventional names for a virtualenv committed by accident.
INSTALLED = ("site-packages", "dist-packages", ".venv", "venv", "virtualenv",
             "node_modules", ".tox", ".eggs")

# Parsing is capped, hashing is not. A notebook carrying embedded image output
# runs to hundreds of megabytes, and json.loads plus an AST of it took a worker
# to 6.8 GB and had it killed. Above the cap the file still gets its blob hash,
# so it can be recognised as the library's, and is counted in n_unparsed rather
# than silently treated as importing nothing.
MAX_PARSE = 20_000_000


def blob_sha(data):
    """git's name for this content, so a client file can be looked up in a clone."""
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(data))
    h.update(data)
    return h.digest()


def library_blobs(repo_dir):
    """-> every blob SHA-1 the clone holds, across its whole history."""
    r = subprocess.run(["git", "-C", str(repo_dir), "cat-file", "--batch-all-objects",
                        "--batch-check=%(objecttype) %(objectname)"],
                       capture_output=True, text=True)
    out = set()
    for line in r.stdout.splitlines():
        kind, _, name = line.partition(" ")
        if kind == "blob":
            out.add(bytes.fromhex(name))
    return out


def normalise(text):
    """Content with layout removed, for counting how much of a repo repeats itself."""
    return "".join(text.split()).encode("utf-8", "replace")


def scan_repo(args):
    """-> (repo, {project: counts}, repo-level counts). Runs in a worker process.

    The blob sets stay in worker globals. Sending them with each item pickled
    Qiskit's 59,359 hashes 21,939 times over and killed the pool.
    """
    repo, dest, projects = args
    per_project = {p: (_PREFIXES[p], _BLOBS.get(p, frozenset())) for p in projects}
    dest = Path(dest)
    n_files = n_files_copied = n_unparsed = 0
    per = {p: {"n_import_files": 0, "n_copied": 0, "n_installed": 0,
               "hashes": set()} for p in per_project}
    vendored = False
    for path in sorted(dest.rglob("*")):
        if path.suffix not in KEEP_SUFFIX or not path.is_file():
            continue
        try:
            raw = path.read_bytes()
        except OSError:
            continue
        n_files += 1
        rel = path.relative_to(dest).as_posix()
        installed = any(part in INSTALLED for part in rel.split("/"))
        sha = blob_sha(raw)
        if sha in _ANY_BLOB:
            n_files_copied += 1
            # a published file sitting outside a virtualenv was put there on
            # purpose, which is what vendoring looks like
            if not installed:
                vendored = True
        if len(raw) > MAX_PARSE:
            n_unparsed += 1
            continue
        text = raw.decode("utf-8", "replace")
        del raw
        src = notebook_source(text) if path.suffix == ".ipynb" else text
        names = imported_names(src)
        if not names:
            continue
        for project, (prefixes, blobs) in per_project.items():
            if not matches(names, prefixes):
                continue
            e = per[project]
            e["n_import_files"] += 1
            if sha in blobs:
                e["n_copied"] += 1
            if installed:
                e["n_installed"] += 1
            e["hashes"].add(hashlib.sha1(normalise(text)).digest())
    out = {}
    for project, e in per.items():
        if e["n_import_files"]:
            out[project] = (e["n_import_files"], e["n_copied"], e["n_installed"],
                            len(e["hashes"]))
    return repo, out, n_files, n_files_copied, vendored, n_unparsed


_ANY_BLOB, _BLOBS, _PREFIXES = set(), {}, {}


def _init(any_blob, blobs, prefixes):
    global _ANY_BLOB, _BLOBS, _PREFIXES
    _ANY_BLOB, _BLOBS, _PREFIXES = any_blob, blobs, prefixes


def verdict(n_import, n_copied, n_installed, vendored):
    """What this repository is, for the library in question.

    The shares are read off the files that import the library, not off the whole
    tree, because a client that vendors one package is still a client everywhere
    else. `installed` outranks `copy` when both apply: a committed virtualenv
    says nothing about the repository's own code, while a tree that reproduces
    the library's published files is the library.
    """
    if not n_import:
        return "no-import"
    if n_installed == n_import:
        return "installed"          # every hit is inside a venv or site-packages
    own = n_import - n_installed
    own_copied = max(0, n_copied - n_installed)
    if own and own_copied / own >= 0.5:
        return "copy"               # the library's own published files
    if vendored and own_copied:
        return "vendored"           # a copy sits inside, but the repo is more
    return "client"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clients", default="clients")
    ap.add_argument("--repos", default="repos")
    ap.add_argument("--pairs", default="data/rq1/pairs.csv")
    ap.add_argument("--modules", default="data/rq1/library_modules.csv")
    ap.add_argument("--verified", default="data/rq2/corpus/clients_verified.csv")
    ap.add_argument("--out", default="data/rq2/corpus/clients_provenance.csv")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    mods = pd.read_csv(args.modules)
    prefixes = defaultdict(set)
    for m in mods.itertuples():
        prefixes[m.project].add(m.module)

    pairs = pd.read_csv(args.pairs).drop_duplicates("project")
    blobs, any_blob = {}, set()
    for p in pairs.itertuples():
        d = (Path(args.repos) /
             p.repo_url.rstrip("/").removesuffix(".git")
              .split("github.com/")[-1].replace("/", "__"))
        if not d.exists():
            print(f"[skip] {p.project}: no clone at {d}")
            continue
        blobs[p.project] = library_blobs(d)
        any_blob |= blobs[p.project]
        print(f"  {p.project:20s} {len(blobs[p.project]):8,d} blobs", flush=True)
    print(f"{len(any_blob):,d} distinct blobs across {len(blobs)} libraries\n")

    v = pd.read_csv(args.verified)
    v = v[v.verified == 1]
    todo = defaultdict(set)
    for r in v.itertuples():
        todo[r.client_repo].add(r.project)

    work = []
    for repo, projects in sorted(todo.items()):
        dest = Path(args.clients) / repo.replace("/", "__")
        if not dest.exists():
            continue
        work.append((repo, str(dest), sorted(projects)))
    if args.limit:
        work = work[:args.limit]
    print(f"scanning {len(work):,d} repositories with {args.jobs} workers")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    seen = set()
    if out.exists() and out.stat().st_size:
        seen = {r["client_repo"] for r in csv.DictReader(out.open(newline=""))}
        work = [x for x in work if x[0] not in seen]
        print(f"resuming: {len(seen):,d} repositories already done, "
              f"{len(work):,d} left")
    fh = out.open("a", newline="")
    w = csv.DictWriter(fh, fieldnames=FIELDS)
    if not seen:
        w.writeheader()

    tally = defaultdict(int)
    with ProcessPoolExecutor(max_workers=args.jobs, initializer=_init,
                             initargs=(any_blob, blobs, dict(prefixes))) as ex:
        for i, (repo, per, n_files, n_files_copied, vendored, n_unp) in enumerate(
                ex.map(scan_repo, work, chunksize=4), 1):
            # A repository that reproduces one library is that library, and the
            # other libraries it imports are its own dependencies, not a client's
            # use of them: Qiskit's tree imports qiskit_aer in twenty files.
            # Being a copy is a property of the repository, not of the pairing.
            verdicts = {p: verdict(n_imp, n_cop, n_ins, vendored)
                        for p, (n_imp, n_cop, n_ins, _) in per.items()}
            if "copy" in verdicts.values():
                verdicts = {p: "copy" for p in verdicts}
            for project, (n_imp, n_cop, n_ins, n_dist) in sorted(per.items()):
                vd = verdicts[project]
                tally[vd] += 1
                w.writerow({
                    "project": project, "client_repo": repo,
                    "n_import_files": n_imp, "n_copied": n_cop,
                    "copied_share": round(n_cop / n_imp, 4) if n_imp else 0,
                    "n_installed": n_ins, "n_distinct": n_dist,
                    "dup_share": round(1 - n_dist / n_imp, 4) if n_imp else 0,
                    "n_files": n_files, "n_files_copied": n_files_copied,
                    "has_vendored_pkg": int(vendored), "n_unparsed": n_unp,
                    "verdict": vd})
            if i % 500 == 0:
                fh.flush()
                print(f"  [{i:,d}/{len(work):,d}] " +
                      "  ".join(f"{k} {v:,d}" for k, v in sorted(tally.items())),
                      flush=True)
    fh.close()
    print(f"\nwrote {out}")
    for k, n in sorted(tally.items(), key=lambda x: -x[1]):
        print(f"  {k:10s} {n:7,d}")


if __name__ == "__main__":
    main()
