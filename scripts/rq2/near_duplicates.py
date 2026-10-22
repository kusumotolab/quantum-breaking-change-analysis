#!/usr/bin/env python
"""Measure how much of a repository's library use is the same file written again.

Research artefacts generate their clients. QDiff's 26,819 Qiskit files are one
178-line template emitted thousands of times with two lines changed, and that
one repository is 15.4% of every Qiskit file found. Counting those as thousands
of independent clients would let a single artefact decide the result.

Exact matching does not see them. After collapsing whitespace, QDiff still shows
only 25% repeats, QDP-FSL and Q-Bridge none at all, because the generator varies
a literal and inserts a line. Similarity is the question, not equality, so this
is the usual near-duplicate machinery: token shingles, MinHash signatures,
banded LSH to propose neighbours, and an exact Jaccard on the proposals.

The measurement is per (repository, library) and only within a repository. Two
independent clients that both write the obvious three lines around
`BinaryQuadraticModel` are two clients; a thousand files a script emitted from
one template are one.

Nothing is dropped here. The share is recorded so the corpus can be reported
with and without, which is what the three studies this work follows never had to
do because none of them deduplicated at all.

Input:  clients/, data/rq2/corpus/clients_provenance.csv, data/rq1/library_modules.csv
Output: data/rq2/corpus/clients_nearcopy.csv  one row per (project, client repo)

Usage:
    python scripts/rq2/near_duplicates.py --min-files 20
"""

import argparse
import csv
import hashlib
import random
import sys
import tokenize
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from io import StringIO
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from classify_clients import MAX_PARSE  # noqa: E402
from verify_clients import (KEEP_SUFFIX, imported_names, matches,  # noqa: E402
                            notebook_source)

FIELDS = ["project", "client_repo", "n_import_files", "n_near_dup", "near_dup_share",
          "largest_cluster"]

SHINGLE = 5        # tokens per shingle
PERMS = 64         # MinHash signature length
BANDS = 16         # 16 bands of 4 -> proposes pairs at roughly Jaccard 0.6 and up
JACCARD = 0.8      # what counts as the same file written again
MERSENNE = (1 << 61) - 1


def tokens(source):
    """Identifier and operator stream, with literals folded to a placeholder.

    Numbers and strings go because that is exactly what a generator varies:
    QDiff's files differ by a qubit index and an output filename.
    """
    out = []
    try:
        for t in tokenize.generate_tokens(StringIO(source).readline):
            if t.type in (tokenize.NUMBER, tokenize.STRING):
                out.append("\0lit")
            elif t.type in (tokenize.NAME, tokenize.OP):
                out.append(t.string)
    except (tokenize.TokenError, IndentationError, SyntaxError, ValueError):
        return []
    return out


def shingles(toks):
    if len(toks) < SHINGLE:
        return frozenset(["\0".join(toks)]) if toks else frozenset()
    return frozenset("\0".join(toks[i:i + SHINGLE])
                     for i in range(len(toks) - SHINGLE + 1))


def shingle_hash(s):
    """A hash that does not change between runs.

    Python salts str.__hash__ per process, so the MinHash signatures -- and with
    them the LSH buckets and the greedy representative each bucket picks -- came
    out slightly different every time. Two runs of this file disagreed on 47
    repositories, by one or two files each. Nothing downstream noticed, which is
    the problem with it.
    """
    return int.from_bytes(hashlib.blake2b(s.encode("utf-8", "replace"),
                                          digest_size=7).digest(), "big")


def signature(sh, coeffs):
    """MinHash of a shingle set: one minimum per permutation."""
    base = [shingle_hash(s) for s in sh]
    return tuple(min((a * h + b) % MERSENNE for h in base) for a, b in coeffs)


def near_dups(sets, coeffs):
    """-> how many of these files have a near-twin here, and the largest group.

    LSH first: files agreeing on a whole band are worth comparing, everything
    else is not. The Jaccard is then computed exactly on those pairs, so the
    banding only affects what gets missed, never what gets counted.
    """
    if len(sets) < 2:
        return 0, 0
    sigs = [signature(s, coeffs) for s in sets]
    rows = PERMS // BANDS
    buckets = defaultdict(list)
    for i, sig in enumerate(sigs):
        for b in range(BANDS):
            buckets[(b, sig[b * rows:(b + 1) * rows])].append(i)

    parent = list(range(len(sets)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    # Compare against cluster representatives, not all pairs. All pairs is
    # quadratic in the bucket, and the buckets that matter here are the big ones:
    # skipping them to stay fast measured QDiff at 10% repeats while its largest
    # single cluster was 892 files. A bucket holding one generated family costs
    # one comparison per file this way.
    for members in buckets.values():
        if len(members) < 2:
            continue
        reps = []
        for i in members:
            si = sets[i]
            if not si:
                continue
            for r in reps:
                sr = sets[r]
                inter = len(si & sr)
                if inter and inter / (len(si) + len(sr) - inter) >= JACCARD:
                    ra, rb = find(i), find(r)
                    if ra != rb:
                        parent[ra] = rb
                    break
            else:
                reps.append(i)
                if len(reps) > 50:   # nothing here is a family; stop paying for it
                    break

    groups = defaultdict(int)
    for i in range(len(sets)):
        groups[find(i)] += 1
    clustered = sum(n for n in groups.values() if n > 1)
    largest = max(groups.values())
    # a group of n identical-enough files contributes one file, n-1 repeats
    repeats = sum(n - 1 for n in groups.values() if n > 1)
    return repeats, largest if largest > 1 else 0


def scan(args):
    repo, dest, projects = args
    coeffs = _COEFFS
    dest = Path(dest)
    per = defaultdict(list)
    for path in sorted(dest.rglob("*")):
        if path.suffix not in KEEP_SUFFIX or not path.is_file():
            continue
        try:
            raw = path.read_bytes()
        except OSError:
            continue
        if len(raw) > MAX_PARSE:
            continue
        text = raw.decode("utf-8", "replace")
        del raw
        src = notebook_source(text) if path.suffix == ".ipynb" else text
        names = imported_names(src)
        if not names:
            continue
        hit = [p for p in projects if matches(names, _PREFIXES[p])]
        if not hit:
            continue
        sh = shingles(tokens(src))
        for p in hit:
            per[p].append(sh)
    out = {}
    for p, sets in per.items():
        repeats, largest = near_dups(sets, coeffs)
        out[p] = (len(sets), repeats, largest)
    return repo, out


_COEFFS, _PREFIXES = [], {}


def _init(coeffs, prefixes):
    global _COEFFS, _PREFIXES
    _COEFFS, _PREFIXES = coeffs, prefixes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clients", default="clients")
    ap.add_argument("--provenance", default="data/rq2/corpus/clients_provenance.csv")
    ap.add_argument("--modules", default="data/rq1/library_modules.csv")
    ap.add_argument("--out", default="data/rq2/corpus/clients_nearcopy.csv")
    ap.add_argument("--min-files", type=int, default=20,
                    help="repositories with fewer importing files cannot carry a "
                         "generated corpus worth measuring")
    ap.add_argument("--jobs", type=int, default=4)
    args = ap.parse_args()

    mods = pd.read_csv(args.modules)
    prefixes = defaultdict(set)
    for m in mods.itertuples():
        prefixes[m.project].add(m.module)

    p = pd.read_csv(args.provenance)
    p = p[p.verdict == "client"]
    tot = p.groupby("client_repo").n_import_files.sum()
    big = set(tot[tot >= args.min_files].index)
    todo = defaultdict(set)
    for r in p[p.client_repo.isin(big)].itertuples():
        todo[r.client_repo].add(r.project)

    work = []
    for repo, projects in sorted(todo.items()):
        d = Path(args.clients) / repo.replace("/", "__")
        if d.exists():
            work.append((repo, str(d), sorted(projects)))
    print(f"{len(work):,d} repositories have >= {args.min_files} importing files "
          f"({int(tot[tot >= args.min_files].sum()):,d} of {int(tot.sum()):,d})")

    rnd = random.Random(0)
    coeffs = [(rnd.randrange(1, MERSENNE), rnd.randrange(0, MERSENNE))
              for _ in range(PERMS)]

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    seen = set()
    if out.exists() and out.stat().st_size:
        seen = {r["client_repo"] for r in csv.DictReader(out.open(newline=""))}
        work = [w for w in work if w[0] not in seen]
        print(f"resuming: {len(seen):,d} done, {len(work):,d} left")
    fh = out.open("a", newline="")
    w = csv.DictWriter(fh, fieldnames=FIELDS)
    if not seen:
        w.writeheader()

    with ProcessPoolExecutor(max_workers=args.jobs, initializer=_init,
                             initargs=(coeffs, dict(prefixes))) as ex:
        for i, (repo, per) in enumerate(ex.map(scan, work, chunksize=2), 1):
            for project, (n, repeats, largest) in sorted(per.items()):
                w.writerow({"project": project, "client_repo": repo,
                            "n_import_files": n, "n_near_dup": repeats,
                            "near_dup_share": round(repeats / n, 4) if n else 0,
                            "largest_cluster": largest})
            if i % 100 == 0:
                fh.flush()
                print(f"  [{i:,d}/{len(work):,d}]", flush=True)
    fh.close()
    print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
