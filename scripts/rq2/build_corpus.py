#!/usr/bin/env python
"""The repositories RQ2 measures, one row each, with what is known about them.

Everything upstream proposes candidates; this decides membership. A repository
is in when it has code of its own that imports a studied library -- not a
re-upload of the library, not a committed virtualenv, and not a vendored copy
sitting in someone's results directory.

Repository-level exclusion is used once, for repositories that reproduce a
library. Content matching proves a copy but cannot disprove one: a fork with
local edits, or a file changed after the window the clones cover, stops matching,
so PennyLaneAI/pennylane would keep 324 files and quantumlib/Cirq 215 under a
file-level rule. Being the library is a property of the repository, so it is
answered there.

Everything else is decided per file, by impact_analyzer.client_files, and the counts
here are what that rule leaves. A repository that vendors the library in one
directory stays, minus that directory -- ahanbm/flaky-test-exp keeps 363 of its
407 Qiskit files. A repository whose every hit was inside .venv keeps nothing and
falls out on its own, without a rule naming it.

Two properties are recorded and not acted on, because acting on them would be
this study inventing an eligibility criterion its references do not use:

  is_generated       the library use is one file emitted many times. QDiff is
                     26,819 Qiskit files from one 178-line template, 15.4% of
                     everything found for Qiskit. None of Xavier, Zhang or
                     DLocator deduplicate; removing duplicates moved our own
                     per-repository result by 0.1pt. Reporting file counts with
                     and without needs the flag, not an exclusion.
  has_committed_env  the author committed their virtualenv, which suggests a
                     project not managing dependencies at all. It is also just
                     the extreme end of pinning: 17.1% of pairs pin an exact
                     version in a manifest. Excluding on intent-to-migrate is a
                     different study; the flag makes the sensitivity checkable.

Input:  data/rq2/corpus/clients_provenance.csv  what each repository is
        data/rq2/corpus/clients_verified.csv    import evidence, manifests, kind
        data/rq2/corpus/clients_metadata.csv    stars, dates, language
        data/rq2/corpus/clients_nearcopy.csv    near-duplicate share (optional)
        data/rq2/corpus/clients_commits.csv     the commit each repository was fetched at (optional)
Output: data/rq2/clients_final.csv       one row per (project, repository)

commit_sha and commit_status say which source was measured and whether it can be
fetched again as it was (verified or fetched); see data/rq2/corpus/README.md.

Membership is a .py import. Notebooks are counted where a repository is already
in -- quantum client code is written in them heavily -- but a repository whose
only use of the library sits in a .ipynb is out, which is 6,572 of them. That is
a real restriction of the population and has to be stated as one, not left to be
inferred from the file counts.

Usage:
    python scripts/rq2/build_corpus.py
    python scripts/rq2/build_corpus.py --include-notebooks
"""

import argparse
from pathlib import Path

import pandas as pd

FIELDS = ["project", "client_repo", "url", "n_client_files", "n_py", "n_nb",
          "n_excluded_env", "n_excluded_copy", "n_near_dup", "near_dup_share",
          "is_generated", "has_committed_env", "pinned", "manifest_spec",
          "n_projects", "stars", "forks", "created_at", "pushed_at", "language",
          "provenance", "commit_sha", "commit_status"]

GENERATED = 0.5   # over half the library use is the same file written again


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provenance", default="data/rq2/corpus/clients_provenance.csv")
    ap.add_argument("--verified", default="data/rq2/corpus/clients_verified.csv")
    ap.add_argument("--metadata", default="data/rq2/corpus/clients_metadata.csv")
    ap.add_argument("--nearcopy", default="data/rq2/corpus/clients_nearcopy.csv")
    ap.add_argument("--commits", default="data/rq2/corpus/clients_commits.csv")
    ap.add_argument("--out", default="data/rq2/clients_final.csv")
    ap.add_argument("--include-notebooks", action="store_true",
                    help="admit repositories whose only use of the library is in "
                         "a .ipynb; the corpus is .py by default")
    args = ap.parse_args()

    p = pd.read_csv(args.provenance)
    v = pd.read_csv(args.verified)
    m = pd.read_csv(args.metadata).set_index("client_repo")

    copies = set(p[p.verdict == "copy"].client_repo)
    print(f"excluded whole: {len(copies):,d} repositories that reproduce a library")

    near = {}
    if Path(args.nearcopy).exists():
        for r in pd.read_csv(args.nearcopy).itertuples():
            near[(r.project, r.client_repo)] = (r.n_near_dup, r.near_dup_share)

    commits = {}
    if Path(args.commits).exists():
        c = pd.read_csv(args.commits, dtype=str).fillna("")
        commits = dict(zip(c.client_repo, zip(c.commit_sha, c.status)))

    ev = {(r.project, r.client_repo): r for r in v[v.verified == 1].itertuples()}

    rows = []
    for r in p.itertuples():
        if r.client_repo in copies:
            continue
        env = int(r.n_installed)
        copied = max(0, int(r.n_copied) - env)
        own = int(r.n_import_files) - env - copied
        if own <= 0:
            continue                       # nothing here was written by this author
        e = ev.get((r.project, r.client_repo))
        # the py/nb split comes from verification, which counted before any
        # exclusion; scale it rather than claim a precision it does not have
        n_py = n_nb = ""
        if e is not None and (e.n_py_match + e.n_nb_match):
            share = own / (e.n_py_match + e.n_nb_match)
            n_py, n_nb = round(e.n_py_match * share), round(e.n_nb_match * share)
            if not args.include_notebooks and not n_py:
                continue
        nd, nds = near.get((r.project, r.client_repo), (0, 0.0))
        spec = "" if e is None else (e.manifest_spec if isinstance(e.manifest_spec, str) else "")
        meta = m.loc[r.client_repo] if r.client_repo in m.index else None
        rows.append({
            "project": r.project, "client_repo": r.client_repo,
            "url": f"https://github.com/{r.client_repo}",
            "n_client_files": own, "n_py": n_py, "n_nb": n_nb,
            "n_excluded_env": env, "n_excluded_copy": copied,
            "n_near_dup": nd, "near_dup_share": nds,
            "is_generated": int(nds >= GENERATED),
            "has_committed_env": int(env > 0),
            "pinned": int("==" in spec), "manifest_spec": spec,
            "n_projects": 0,
            "stars": "" if meta is None else meta.stars,
            "forks": "" if meta is None else meta.forks,
            "created_at": "" if meta is None else str(meta.created_at)[:10],
            "pushed_at": "" if meta is None else str(meta.pushed_at)[:10],
            "language": "" if meta is None else meta.language,
            "provenance": r.verdict,
            "commit_sha": commits.get(r.client_repo, ("", ""))[0],
            "commit_status": commits.get(r.client_repo, ("", ""))[1],
        })

    out = pd.DataFrame(rows, columns=FIELDS)
    counts = out.client_repo.value_counts()
    out["n_projects"] = out.client_repo.map(counts)
    out = out.sort_values(["project", "n_client_files"], ascending=[True, False])
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(args.out, index=False)

    print(f"\nwrote {args.out}")
    print(f"  {len(out):,d} (project, repository) pairs")
    print(f"  {out.client_repo.nunique():,d} distinct repositories")
    print(f"  {int(out.n_client_files.sum()):,d} client files")
    print(f"  excluded on the way: {int(out.n_excluded_env.sum()):,d} in environments, "
          f"{int(out.n_excluded_copy.sum()):,d} vendored")
    print(f"  flagged generated: {int(out.is_generated.sum()):,d} pairs "
          f"({int(out[out.is_generated == 1].n_client_files.sum()):,d} files)")
    print(f"  flagged committed env: {int(out.has_committed_env.sum()):,d} pairs")
    if commits:
        st = out.drop_duplicates("client_repo").commit_status.value_counts()
        print("  commits: " + ", ".join(f"{k or 'none'} {n:,d}" for k, n in st.items()))


if __name__ == "__main__":
    main()
