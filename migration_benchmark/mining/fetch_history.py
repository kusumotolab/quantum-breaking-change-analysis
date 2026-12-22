"""Fetch the history of every repository in the RQ3 population.

The population is every (project, repository) row of data/rq2/clients_final.csv
whose manifest names the library with a version operator (manifest_spec is not
empty): 8,986 rows over 5,662 repositories, the same set the first pipeline
started from.

Clones are bare and blobless: commits and trees only. File contents are
fetched on demand later, and only for the dependency manifests and the two
trees of each window, so the full history of 5,662 repositories does not have
to sit on disk.

usage: python migration_benchmark/mining/fetch_history.py [--work DIR] [--workers N] [--limit N]
"""
import argparse
import csv
import os
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_WORK = ROOT.parent / "rq3_work"
GH = shutil.which("gh") or "gh"


def population(path=ROOT / "data" / "rq2" / "clients_final.csv"):
    d = pd.read_csv(path, low_memory=False)
    spec = d["manifest_spec"].fillna("").astype(str).str.strip()
    return d[spec != ""][["project", "client_repo", "url", "manifest_spec"]]


def repo_dir(work, repo):
    return work / "git" / (repo.replace("/", "__") + ".git")


def clone(work, repo):
    dest = repo_dir(work, repo)
    if (dest / "HEAD").exists():
        return repo, "exists", 0.0
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part")
    subprocess.run(["rm", "-rf", str(tmp)])
    t0 = time.time()
    # Anonymous clones start failing after a few thousand ("could not read
    # Username"): GitHub answers an unauthenticated burst with 401. The gh
    # credentials go in per command, so the user's git config is not touched.
    p = subprocess.run(
        ["git", "-c", "credential.helper=", "-c", f"credential.helper=!{GH} auth git-credential",
         "clone", "--bare", "--filter=blob:none", "--quiet",
         f"https://github.com/{repo}.git", str(tmp)],
        capture_output=True, text=True, timeout=3600,
        env={"GIT_TERMINAL_PROMPT": "0", "PATH": "/usr/bin:/bin", "HOME": os.environ["HOME"]})
    if p.returncode:
        subprocess.run(["rm", "-rf", str(tmp)])
        return repo, "failed: " + " ".join(p.stderr.split())[:200], time.time() - t0
    tmp.rename(dest)
    return repo, "ok", time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", type=Path, default=DEFAULT_WORK)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    pop = population()
    repos = sorted(pop["client_repo"].unique())
    if a.limit:
        repos = repos[:a.limit]
    a.work.mkdir(parents=True, exist_ok=True)
    pop.to_csv(a.work / "population.csv", index=False)
    log = a.work / "fetch_log.csv"
    new = not log.exists()
    with log.open("a", newline="") as fh, ThreadPoolExecutor(a.workers) as ex:
        w = csv.writer(fh)
        if new:
            w.writerow(["repo", "status", "secs"])
        for i, (repo, status, secs) in enumerate(ex.map(lambda r: clone(a.work, r), repos), 1):
            w.writerow([repo, status, round(secs, 1)])
            fh.flush()
            if i % 200 == 0 or not status.startswith(("ok", "exists")):
                print(f"{i}/{len(repos)} {repo}: {status}", flush=True)
    print("done", len(repos))


if __name__ == "__main__":
    main()
