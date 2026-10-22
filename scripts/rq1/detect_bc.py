#!/usr/bin/env python
"""Detect potential breaking changes for each release pair.

Snapshot mode: for every changed core .py file between the two release
commits, fetch the full file contents at both commits with `git show` and
compare their ASTs directly (no diff-hunk reconstruction).

Input:  data/rq1/pairs.csv (the release pairs and their two commits)
Output: results/rq1/bc_files.csv    one row per file with detected issues
        results/rq1/bc_issues.csv   one row per issue with BC type
                                (bc_type slug + Zhang et al. SANER 2020
                                Table II index)
        results/rq1/pair_summary.csv one row per release pair

Usage:
    python scripts/rq1/detect_bc.py [--limit N] [--project NAME]
"""

import argparse
import subprocess
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from bc_detector import BreakingChangeDetector, is_core_python_file  # noqa: E402
from library_model.exports import Library, build as build_library  # noqa: E402
from library_model.messages import bc_identifiers, module_in  # noqa: E402


def run_git(repo_dir, *args, timeout=600):
    return subprocess.run(["git", "-C", str(repo_dir), *args],
                          capture_output=True, text=True, timeout=timeout)


def repo_dir_for(url, repos_dir):
    return Path(repos_dir) / url.rstrip("/").removesuffix(".git").split("github.com/")[-1].replace("/", "__")


def ensure_repo(url, repos_dir):
    d = repo_dir_for(url, repos_dir)
    if not d.exists():
        print(f"[clone] {url}")
        d.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(["git", "clone", "--quiet", url, str(d)],
                           capture_output=True, text=True, timeout=1800)
        if r.returncode != 0:
            print(f"[clone] FAILED: {r.stderr.strip()}", file=sys.stderr)
            return None
    return d


def changed_python_files(repo_dir, sha_a, sha_b):
    """Yield (status, old_path, new_path) for changed .py/.pyx files (rename-aware)."""
    r = run_git(repo_dir, "diff", "--name-status", "-M", sha_a, sha_b, "--", "*.py", "*.pyx")
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip())
    for line in r.stdout.splitlines():
        parts = line.split("\t")
        status, paths = parts[0], parts[1:]
        yield status, paths[0], paths[-1]


def show_file(repo_dir, sha, path):
    r = run_git(repo_dir, "show", f"{sha}:{path}")
    return r.stdout if r.returncode == 0 else ""  # added/removed file -> empty side


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", default="data/rq1/pairs.csv")
    ap.add_argument("--repos-dir", default="repos")
    ap.add_argument("--out-dir", default="results/rq1")
    ap.add_argument("--project", default=None, help="restrict to one project")
    ap.add_argument("--modules", default="data/rq1/library_modules.csv",
                    help="the import namespaces each library ships")
    ap.add_argument("--limit", type=int, default=None, help="max pairs to process")
    args = ap.parse_args()

    pairs = pd.read_csv(args.pairs)
    mods = pd.read_csv(args.modules)
    project_roots = {k: set(v) for k, v in
                     mods.groupby("project")["search_root"].apply(set).items()}
    pairs = pairs[pairs["pre_commit_sha"].notna() & pairs["post_commit_sha"].notna()]
    if args.project:
        pairs = pairs[pairs["project"] == args.project]
    if args.limit:
        pairs = pairs.head(args.limit)
    print(f"processing {len(pairs)} pairs")

    detector = BreakingChangeDetector()
    file_rows, issue_rows, pair_rows = [], [], []

    for _, p in pairs.iterrows():
        repo = ensure_repo(p["repo_url"], args.repos_dir)
        label = f"{p['project']} {p['pre_release']} -> {p['post_release']}"
        if repo is None:
            pair_rows.append({**p, "status": "clone_failed"})
            continue
        try:
            changed = list(changed_python_files(repo, p["pre_commit_sha"], p["post_commit_sha"]))
        except RuntimeError as e:
            print(f"[diff] {label}: FAILED ({e})", file=sys.stderr)
            pair_rows.append({**p, "status": "diff_failed"})
            continue

        # Filter on the pre-release path. Only removals are reported, so what
        # matters is whether the name was public API *before*. Accepting a pair
        # when either side passes let a rename out of a private module through:
        # openfermion's _bch_expansion.py -> bch_expansion.py was analysed on
        # the strength of the new name, and every function the private module
        # held was reported as removed even though none of it was public API.
        core = [(s, o, n) for s, o, n in changed if is_core_python_file(o)]

        # Which modules offered a name, before the change and after it. A client
        # is broken when the module it named stops offering the name -- not when
        # the name leaves one module for another inside the same package, which
        # `from openfermion import MolecularData` survived and
        # `from openfermion.hamiltonians import MolecularData` did not.
        roots = project_roots.get(p["project"], set())
        lib_pre = (build_library(repo, [p["pre_commit_sha"]], roots, module_in)
                   if roots else Library())
        lib_post = (build_library(repo, [p["post_commit_sha"]], roots, module_in)
                    if roots else Library())
        bc_files = 0
        n_issues = 0
        for status, old_path, new_path in core:
            before = show_file(repo, p["pre_commit_sha"], old_path)
            after = show_file(repo, p["post_commit_sha"], new_path)
            issues = detector.analyze_sources(before, after, new_path)
            if issues:
                bc_files += 1
                n_issues += len(issues)
                key = {
                    "project": p["project"], "pair_no": p["pair_no"],
                    "pre_release": p["pre_release"], "post_release": p["post_release"],
                    "file": new_path, "git_status": status,
                }
                file_rows.append({
                    **key, "n_issues": len(issues),
                    "issues": " | ".join(i["message"] for i in issues),
                })
                for i in issues:
                    owner, member = bc_identifiers({"message": i["message"]})
                    # Each side gets its own path. A rename means the new path
                    # does not exist at the pre commit, so asking where the name
                    # was offered there returns nothing: renames were the bulk
                    # of the 1,115 changes that came out with no entry point at
                    # all, and an empty entry point is an exclusion in
                    # everything but name.
                    mod_before = module_in(old_path, roots) if roots else None
                    mod_after = module_in(new_path, roots) if roots else None
                    mod = mod_after or mod_before
                    name = owner or member
                    before_at = after_at = ""
                    if mod_before and name:
                        # A removed re-export is itself the evidence that the
                        # module offered the name: `from dwave.cloud.computation
                        # import decode_qp` worked because computation.py
                        # imported it, and an ordinary module's imports leave no
                        # edge in the graph. Without saying so here, all 14,053
                        # re-export removals come out with no entry point and
                        # reach no client -- an exclusion dressed as a fact.
                        held = i["type"] == "alias_removal"
                        before_at = "|".join(sorted(
                            lib_pre.offers(name, mod_before, held=held)))
                        after_at = "|".join(sorted(
                            lib_post.offers(name, mod_after)))
                    issue_rows.append({
                        **key, "bc_type": i["type"],
                        "zhang_index": i["zhang_index"], "message": i["message"],
                        "module": mod or "", "offered_before": before_at,
                        "offered_after": after_at,
                    })
        pair_rows.append({
            "project": p["project"], "pair_no": p["pair_no"],
            "pre_release": p["pre_release"], "post_release": p["post_release"],
            "pre_commit_sha": p["pre_commit_sha"], "post_commit_sha": p["post_commit_sha"],
            "changed_py_files": len(changed), "core_py_files": len(core),
            "bc_files": bc_files, "n_issues": n_issues, "status": "ok",
        })
        print(f"[done] {label}: core files {len(core)}, BC files {bc_files}, issues {n_issues}")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(file_rows).to_csv(out_dir / "bc_files.csv", index=False)
    issues_df = pd.DataFrame(issue_rows)
    if not issues_df.empty:
        issues_df["zhang_index"] = issues_df["zhang_index"].astype("Int64")
    issues_df.to_csv(out_dir / "bc_issues.csv", index=False)
    pd.DataFrame(pair_rows).to_csv(out_dir / "pair_summary.csv", index=False)
    print(f"\nwrote {out_dir/'bc_files.csv'} ({len(file_rows)} rows)")
    print(f"wrote {out_dir/'bc_issues.csv'} ({len(issue_rows)} rows)")
    print(f"wrote {out_dir/'pair_summary.csv'} ({len(pair_rows)} rows)")


if __name__ == "__main__":
    main()
