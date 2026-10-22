"""Materialise a commit of a blobless bare clone as a plain directory.

The clone holds commits and trees only. Before `git archive` can write a tree
out, every blob in it has to be present, and asking for them one at a time
costs a round trip each; `git fetch origin <oid> ...` fetches a batch in one.
"""
import os
import shutil
import subprocess
import time
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent.parent / "rq3_work"


ENV = {"GIT_TERMINAL_PROMPT": "0", "PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/tmp")}
NOLAZY = {**ENV, "GIT_NO_LAZY_FETCH": "1"}


# Anonymous fetches are refused after a burst (401, "could not read Username"),
# so every git call carries the gh credentials; the user's git config is untouched.
AUTH = ["-c", "credential.helper=", "-c", f"credential.helper=!{shutil.which('gh') or 'gh'} auth git-credential"]


def git(repo_dir, *args, check=True, timeout=600, **kw):
    return subprocess.run(["git", *AUTH, "-C", str(repo_dir), *args], capture_output=True, text=True,
                          check=check, env=ENV, timeout=timeout, **kw)


def present(repo, oid):
    return subprocess.run(["git", "-C", str(bare(repo)), "cat-file", "-e", oid],
                          capture_output=True, env=NOLAZY).returncode == 0


def bare(repo):
    return WORK / "git" / (repo.replace("/", "__") + ".git")


def ls_tree(repo, sha):
    """-> [(mode, type, oid, path)] for every entry of the commit's tree (no blob needed)."""
    out = git(bare(repo), "ls-tree", "-r", "--full-tree", sha).stdout
    rows = []
    for line in out.splitlines():
        meta, path = line.split("\t", 1)
        mode, typ, oid = meta.split()
        rows.append((mode, typ, oid, path))
    return rows


def missing_in_tree(repo, sha):
    """Blob oids of the commit's tree that are not present locally (no fetch)."""
    p = subprocess.run(["git", "-C", str(bare(repo)), "rev-list", "--objects", "--no-walk",
                        "--missing=print", sha], capture_output=True, text=True, env=NOLAZY)
    return [l[1:].split()[0] for l in p.stdout.splitlines() if l.startswith("?")]


def fetch_blobs(repo, oids, chunk=400, tries=3):
    """Fetch the absent ones among the given oids, in batches."""
    oids = sorted(o for o in set(oids) if not present(repo, o))
    for i in range(0, len(oids), chunk):
        for t in range(tries):
            p = git(bare(repo), "fetch", "-q", "--no-tags", "--no-write-fetch-head", "origin",
                    *oids[i:i + chunk], check=False)
            if p.returncode == 0:
                break
            time.sleep(2 * (t + 1))


def read_files(repo, sha, paths):
    """-> {path: text} for paths in the commit, fetching their blobs in one batch."""
    rows = {p: oid for _, typ, oid, p in ls_tree(repo, sha) if typ == "blob" and p in paths}
    fetch_blobs(repo, rows.values())
    out = {}
    if not rows:
        return out
    p = subprocess.run(["git", *AUTH, "-C", str(bare(repo)), "cat-file", "--batch"],
                       input=("\n".join(rows.values()) + "\n").encode(), capture_output=True,
                       env=ENV)
    buf, i = p.stdout, 0
    by_oid = {}
    while i < len(buf):
        nl = buf.index(b"\n", i)
        head = buf[i:nl].decode().split()
        if len(head) < 3 or head[1] == "missing":
            i = nl + 1
            continue
        size = int(head[2])
        by_oid[head[0]] = buf[nl + 1: nl + 1 + size]
        i = nl + 1 + size + 1
    for path, oid in rows.items():
        if oid in by_oid:
            out[path] = by_oid[oid].decode("utf-8", "replace")
    return out


def materialise(repo, sha):
    """-> directory holding the commit's tree (cached under rq3_work/trees)."""
    dest = WORK / "trees" / repo.replace("/", "__") / sha
    if (dest / ".rq3_complete").exists():
        return dest
    fetch_blobs(repo, missing_in_tree(repo, sha))
    left = len(missing_in_tree(repo, sha))
    subprocess.run(["rm", "-rf", str(dest)])
    dest.mkdir(parents=True)
    # whatever the batch fetch left behind is fetched lazily here
    a = subprocess.Popen(["git", *AUTH, "-C", str(bare(repo)), "archive", "--format=tar", sha],
                         stdout=subprocess.PIPE, env=ENV)
    t = subprocess.run(["tar", "-x", "-C", str(dest)], stdin=a.stdout, capture_output=True)
    a.wait()
    if a.returncode or t.returncode:
        raise RuntimeError(f"archive failed for {repo}@{sha}: {t.stderr[-300:]!r}")
    (dest / ".rq3_complete").write_text(f"missing_after_fetch={left}\n")
    return dest
