"""Find the windows: where a repository moved the library to a newer version.

The definition is the first pipeline's (recovered from benchmark_migration_windows
bytecode), with two changes that are marked below.

  1. Manifests at HEAD (requirements*.txt, setup.py, setup.cfg, pyproject.toml,
     environment.y*ml, Pipfile); each one's history with --follow.
  2. The library's declared version at every commit that touched the file. A
     ceiling alone (`qiskit<1`) is a decision not to migrate and is not read.
  3. A window is a consecutive pair of declared versions where the second is
     newer. before = the parent of the commit that moved the version (the bump).
  4. The developer's code changes may come after the bump: up to 12 commits
     after it are looked at, and the window must contain .py/.ipynb changes to
     files that use the library. Wider than 40 commits is rejected.

  Change A: the after side ends at the last commit that itself changed a file
  using the library, not at the end of the 12-commit look-ahead. The first
  pipeline's end (`after_sha_v1`) is kept for comparison; it swept unrelated
  work into the reference.
  Change B: the version is read with a real requirement parser, so poetry
  carets, Pipfile tables, extras and qiskit-terra are seen too; `kind` records
  the operator (==, ~=, range), and nothing is treated as exact unless it is.

usage: python migration_benchmark/mining/windows.py [--workers N] [--limit N]
                                                    [--repo OWNER/NAME] [--out FILE]
"""
import argparse
import csv
import re
import sys
import warnings
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.version import InvalidVersion, Version

sys.path.insert(0, str(Path(__file__).resolve().parent))
import manifests  # noqa: E402
import trees  # noqa: E402

warnings.filterwarnings("ignore", category=SyntaxWarning)

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT.parent / "rq3_work"
MANIFEST = re.compile(r"(^|/)(requirements[\w.-]*\.txt|setup\.py|setup\.cfg|pyproject\.toml|"
                      r"environment\.ya?ml|Pipfile)$", re.I)
VENDOR = re.compile(r"(^|/)(venv|\.venv|env|site-packages|node_modules|\.tox|build|dist)/")
SETTLE, MAX_COMMITS, MAX_HISTORY = 12, 40, 400
FIELDS = ["project", "repo", "dist", "to_dist", "spec_path", "from_spec", "from_kind", "from_version",
          "to_spec", "to_kind", "to_version", "bump_sha", "before_sha", "after_sha", "after_sha_v1",
          "before_date", "bump_date", "after_date", "n_commits", "n_commits_v1", "n_lib_files"]


def utc(s):
    return datetime.fromisoformat(s).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def spec_version(spec):
    """The version a declaration names: the exact pin, the ~= base, or the floor."""
    try:
        ss = SpecifierSet(spec)
    except InvalidSpecifier:
        return None
    for op in ("==", "===", "~=", ">=", ">"):
        for s in ss:
            if s.operator == op and "*" not in s.version:
                try:
                    return Version(s.version)
                except InvalidVersion:
                    return None
    return None


def file_history(repo, path):
    """-> [(sha, iso date, blob oid, path at that commit)] oldest first."""
    out = trees.git(trees.bare(repo), "log", "--follow", "--no-abbrev", "--raw", f"-n{MAX_HISTORY}",
                    "--format=%x1e%H%x1f%cI", "--", path, check=False).stdout
    rows = []
    for chunk in out.split("\x1e")[1:]:
        head, _, rest = chunk.partition("\n")
        sha, date = head.split("\x1f")
        oid, p = None, path
        for line in rest.splitlines():
            if line.startswith(":"):
                meta, _, names = line.partition("\t")
                parts = meta.split()
                oid = parts[3]
                p = names.split("\t")[-1]
        if oid and not set(oid) <= {"0"}:
            rows.append((sha, date, oid, p))
    return list(reversed(rows))


def read_blobs(repo, oids):
    trees.fetch_blobs(repo, oids)
    import subprocess
    p = subprocess.run(["git", *trees.AUTH, "-C", str(trees.bare(repo)), "cat-file", "--batch"],
                       input=("\n".join(oids) + "\n").encode(), capture_output=True, env=trees.ENV)
    buf, i, out = p.stdout, 0, {}
    while i < len(buf):
        nl = buf.index(b"\n", i)
        head = buf[i:nl].decode().split()
        if len(head) < 3 or head[1] == "missing":
            i = nl + 1
            continue
        size = int(head[2])
        out[head[0]] = buf[nl + 1:nl + 1 + size].decode("utf-8", "replace")
        i = nl + 1 + size + 1
    return out


def timeline(repo, project, path):
    """-> [(sha, date, dist, spec, kind, version)] at each change of the declared version."""
    hist = file_history(repo, path)
    texts = read_blobs(repo, sorted({h[2] for h in hist}))
    pts, last = [], None
    for sha, date, oid, p in hist:
        text = texts.get(oid)
        if text is None:
            continue
        specs = [(d, s, k) for _, d, s, k in manifests.target_specs({p: text}, project)
                 if k in ("==", "~=", "range", "*")]
        if not specs:
            continue
        d, s, k = specs[0]
        v = spec_version(s)
        if v is None or v == last:
            continue
        pts.append((sha, date, d, s, k, v))
        last = v
    return pts


def lib_pattern(project):
    roots = sorted({m.split(".")[0] for m in trees_modules(project)})
    return re.compile(r"^\s*(?:from|import)\s+(?:%s)\b" % "|".join(map(re.escape, roots)), re.M)


_MODS = None


def trees_modules(project):
    global _MODS
    if _MODS is None:
        m = pd.read_csv(ROOT / "data" / "rq1" / "library_modules.csv")
        _MODS = {p: list(g["module"]) for p, g in m.groupby("project")}
    return _MODS[project]


def changed_code(repo, a, b):
    """.py/.ipynb paths changed between a and b."""
    out = trees.git(trees.bare(repo), "diff", "--name-only", a, b, check=False).stdout.split("\n")
    return [p for p in out if p.endswith((".py", ".ipynb"))][:200]


def windows_for(project, repo):
    bare = trees.bare(repo)
    if not (bare / "HEAD").exists():
        return [], "not_fetched"
    head = trees.git(bare, "ls-tree", "-r", "--name-only", "HEAD", check=False).stdout.splitlines()
    paths = sorted((p for p in head if MANIFEST.search(p) and not VENDOR.search(p)),
                   key=lambda p: (p.count("/"), p))[:10]
    pat = lib_pattern(project)
    found = {}
    for path in paths:
        pts = timeline(repo, project, path)
        for (sa, da, distA, specA, kA, va), (sb, db, dist, specB, kB, vb) in zip(pts, pts[1:]):
            if not vb > va:
                continue
            before = trees.git(bare, "rev-parse", f"{sb}~1", check=False).stdout.strip()
            if not before:
                continue
            fwd = trees.git(bare, "log", "--reverse", "--format=%H", f"{sb}..HEAD", check=False).stdout.split()
            fwd = fwd[:SETTLE]
            span = [sb] + fwd
            end_v1 = span[-1]
            # files that use the library, among those the window changes
            touched = changed_code(repo, before, end_v1)
            if not touched:
                continue
            rows = {p: oid for _, t, oid, p in trees.ls_tree(repo, end_v1) if t == "blob" and p in touched}
            texts = read_blobs(repo, sorted(set(rows.values())))
            lib_files = {p for p, oid in rows.items() if pat.search(texts.get(oid, "")[:20000])}
            if not lib_files:
                continue
            # Change A: end at the last commit that itself touched a library file
            end = sb
            for c in span:
                ch = set(trees.git(bare, "diff-tree", "--no-commit-id", "--name-only", "-r", c,
                                   check=False).stdout.split())
                if ch & lib_files:
                    end = c
            n = len(trees.git(bare, "rev-list", f"{before}..{end}", check=False).stdout.split())
            n_v1 = len(trees.git(bare, "rev-list", f"{before}..{end_v1}", check=False).stdout.split())
            if n_v1 > MAX_COMMITS:
                continue
            dates = {}
            for k, s in (("before", before), ("bump", sb), ("after", end)):
                dates[k] = utc(trees.git(bare, "show", "-s", "--format=%cI", s).stdout.strip())
            key = (project, str(va), str(vb))
            row = {"project": project, "repo": repo, "dist": distA, "to_dist": dist, "spec_path": path,
                   "from_spec": specA, "from_kind": kA, "from_version": str(va),
                   "to_spec": specB, "to_kind": kB, "to_version": str(vb),
                   "bump_sha": sb, "before_sha": before, "after_sha": end, "after_sha_v1": end_v1,
                   "before_date": dates["before"], "bump_date": dates["bump"], "after_date": dates["after"],
                   "n_commits": n, "n_commits_v1": n_v1, "n_lib_files": len(lib_files)}
            if key not in found or n < found[key]["n_commits"]:
                found[key] = row
    return list(found.values()), "ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--repo")
    ap.add_argument("--out", type=Path, default=WORK / "windows.csv")
    a = ap.parse_args()
    pop = pd.read_csv(WORK / "population.csv")
    pairs = sorted(set(zip(pop["project"], pop["client_repo"])))
    if a.repo:
        pairs = [p for p in pairs if p[1] == a.repo]
    if a.limit:
        pairs = pairs[:a.limit]
    # resumable: a pair is done once it has a line in the status file, and rows
    # are appended as each pair finishes, so one slow repository holds nothing up
    status_f = a.out.with_name(a.out.stem + "_status.csv")
    done = set()
    if status_f.exists() and not a.repo:
        done = {(r["project"], r["repo"]) for r in csv.DictReader(status_f.open())}
    todo = [p for p in pairs if p not in done]
    print(f"{len(pairs)} pairs, {len(todo)} to scan", flush=True)
    new_out = not a.out.exists() or a.repo
    new_st = not status_f.exists() or a.repo
    from concurrent.futures import as_completed
    status = {}
    with a.out.open("w" if a.repo else "a", newline="") as fh, \
            status_f.open("w" if a.repo else "a", newline="") as sh, ThreadPoolExecutor(a.workers) as ex:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        s = csv.writer(sh)
        if new_out:
            w.writeheader()
        if new_st:
            s.writerow(["project", "repo", "status", "n_windows"])
        futs = {ex.submit(_safe, *pr): pr for pr in todo}
        for i, f in enumerate(as_completed(futs), 1):
            (project, repo), (rows, st) = futs[f], f.result()
            status[st] = status.get(st, 0) + 1
            for r in rows:
                w.writerow(r)
            s.writerow([project, repo, st, len(rows)])
            fh.flush()
            sh.flush()
            if i % 500 == 0:
                print(f"{i}/{len(todo)} {status}", flush=True)
    print("done", status, flush=True)


def _safe(project, repo):
    try:
        return windows_for(project, repo)
    except Exception as e:  # one repository must not stop the scan
        return [], f"error:{type(e).__name__}"


if __name__ == "__main__":
    main()
