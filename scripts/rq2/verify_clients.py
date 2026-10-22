#!/usr/bin/env python
"""Confirm each candidate really depends on the library, and keep its Python source.

collect_clients.py only proposes candidates, so that no discovery source gets
to define what a client is. A repository joins the corpus here, on evidence in
its own files: it imports one of the paths the library shipped under
(data/rq1/library_modules.csv). Import is the criterion rather than a manifest
entry because a repository that pins qiskit but never imports it cannot be
broken by a change to qiskit's API, and because the later usage analysis needs
the import bindings anyway.

Manifest constraints are recorded alongside but do not decide membership: they
are what a version-aware variant of the impact measure would need, and Xavier
et al. (SANER 2017) had no equivalent.

The default branch is fetched as a tarball from codeload, which needs no API
call and so does not compete with the code search rate limit. Only source files
and manifests are kept; everything else is discarded as it streams past.

The commit a tarball came from is in its pax header, and is written to
clients_commits.csv with status `fetched`, so the corpus can be fetched again as
it was. The corpus of August 2026 was fetched before this was recorded; for it,
--recover-commits takes the default branch's last commit before the files'
mtime (GraphQL, through the gh CLI) and accepts it only when the git blob SHA of
the files on disk equals the blob at the same path in that commit:

    verified     every checked blob is equal
    mismatch     a commit was found, but some blob differs
    no_commit    the default branch has no commit before the fetch
    unavailable  the repository is gone, private or empty now
    no_files     nothing under clients/ to compare

--at-recorded-commits rebuilds clients/ for the population as it was measured: every
repository of data/rq2/clients_final.csv whose commit is verified (or was recorded when
fetched) is fetched again at that commit, with the same caps and the same second try,
so the same files are kept. The others cannot be fetched again as they were and are
only counted (data/rq2/corpus/README.md).

Input:  data/rq2/corpus/clients_index.csv    from scripts/rq2/collect_clients.py
        data/rq1/library_modules.csv  from scripts/rq1/library_modules.py
        data/rq2/corpus/clients_metadata.csv stars and forks
Output: data/rq2/corpus/clients_verified.csv one row per (project, client repo)
        data/rq2/corpus/clients_commits.csv  one row per client repo: the commit fetched
        clients/<owner>__<repo>/     the source, for the usage analysis

Usage:
    python scripts/rq2/verify_clients.py --project mitiq
    python scripts/rq2/verify_clients.py --limit 50
    python scripts/rq2/verify_clients.py --recover-commits   # the repositories of data/rq2/clients_final.csv
    python scripts/rq2/verify_clients.py --at-recorded-commits   # clients/ as measured, from clients_final.csv
"""

import argparse
import ast
import csv
import datetime as dt
import hashlib
import io
import json
import re
import subprocess
import sys
import tarfile
import tempfile
import time
import warnings
from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from collect_clients import query_plan  # noqa: E402

FIELDS = ["project", "client_repo", "verified", "kind", "dist_name", "matched_modules",
          "n_source_files", "n_py_match", "n_nb_match", "manifest_spec", "stars", "forks",
          "sources", "note"]

MANIFESTS = ("requirements.txt", "requirements-dev.txt", "setup.py", "setup.cfg",
             "pyproject.toml", "Pipfile", "environment.yml")

COMMIT_FIELDS = ["client_repo", "fetched_before", "commit_sha", "committed_date",
                 "n_checked", "n_matched", "status"]
# The files of one fetch are written within seconds of each other; the margin
# only covers the time between the tarball's request and its first file.
MARGIN = dt.timedelta(minutes=10)
# Notebooks count as client source here. In this domain they are not incidental:
# quantum client code is written in them heavily, and skipping them drops real
# usage -- one mitiq candidate carried 196 .ipynb against 152 .py.
KEEP_SUFFIX = (".py", ".ipynb")


def fetch_tarball(repo, max_bytes, timeout=180, retries=3, ref="HEAD"):
    """-> (bytes, note). Truncated downloads are kept; a partial tree still shows imports.

    An empty response is not an absent repository. Downloading four at a time,
    four candidates came back empty and were written down as `unreachable`; every
    one of them returned 200 when asked again on its own. That is the same
    mistake as reading a failed search as an empty one, except here it drops a
    real client from the corpus instead of a query. So only an HTTP status
    settles it, and anything else is retried.
    """
    url = f"https://codeload.github.com/{repo}/tar.gz/{ref}"
    for attempt in range(retries):
        with tempfile.NamedTemporaryFile() as tmp:
            r = subprocess.run(["curl", "-sL", "--max-filesize", str(max_bytes),
                                "--max-time", str(timeout), "-o", tmp.name,
                                "-w", "%{http_code}", url],
                               capture_output=True, text=True, timeout=timeout + 30)
            code = r.stdout.strip()
            # curl exits 63 once the cap trips, having already written the prefix
            if r.returncode == 63:
                return Path(tmp.name).read_bytes(), "truncated"
            if code in ("404", "451"):      # deleted, renamed away, or blocked
                return None, f"http{code}"
            if r.returncode == 0 and code == "200":
                return Path(tmp.name).read_bytes(), ""
        time.sleep(5 * (attempt + 1))
    return None, "unreachable"


CACHED = "\0cached"   # not a note curl can produce


def prefetched(repos, cache, max_bytes, workers, lookahead, refs=None):
    """-> (repo, blob, note), with downloads running ahead of the consumer.

    Almost all of the wall clock is spent waiting on codeload: 40 repositories
    took 67s of which 13s was CPU. Only the fetch is moved off the main thread --
    extraction, scanning and writing stay where they were, and repositories are
    yielded in the order given, so the output does not depend on which download
    finished first.
    """
    with ThreadPoolExecutor(max_workers=workers) as ex:
        pending, it = deque(), iter(repos)

        def fill():
            while len(pending) < lookahead:
                repo = next(it, None)
                if repo is None:
                    return
                dest = Path(cache) / repo.replace("/", "__")
                pending.append((repo, None if dest.exists()
                                else ex.submit(fetch_tarball, repo, max_bytes,
                                               ref=(refs or {}).get(repo, "HEAD"))))

        fill()
        while pending:
            repo, fut = pending.popleft()
            fill()
            yield (repo, None, CACHED) if fut is None else (repo, *fut.result())


def extract(blob, dest):
    """Stream the tarball, writing source files and manifests under dest.

    -> (n_src, manifests, commit, committed): codeload writes the commit into the
    pax header, and every member's mtime is that commit's time.
    """
    dest.mkdir(parents=True, exist_ok=True)
    n_src, manifests, commit, committed = 0, {}, "", ""
    try:
        with tarfile.open(fileobj=io.BytesIO(blob), mode="r|gz") as tf:
            for m in tf:
                if not commit:
                    commit = tf.pax_headers.get("comment", "")
                    committed = utc(m.mtime)
                if not m.isfile():
                    continue
                rel = m.name.split("/", 1)[-1]  # drop the <repo>-HEAD/ prefix
                name = rel.rsplit("/", 1)[-1]
                if rel.endswith(KEEP_SUFFIX):
                    fh = tf.extractfile(m)
                    if fh is None:
                        continue
                    out = dest / rel
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_bytes(fh.read())
                    n_src += 1
                elif name in MANIFESTS:
                    fh = tf.extractfile(m)
                    if fh is not None:
                        body = fh.read()
                        manifests[rel] = body.decode("utf-8", "replace")
                        # kept on disk so a resumed run can classify without refetching
                        out = dest / rel
                        out.parent.mkdir(parents=True, exist_ok=True)
                        out.write_bytes(body)
    except (tarfile.TarError, EOFError, OSError):
        pass  # truncated stream: keep whatever was read before the cut
    return n_src, manifests, commit, committed


def utc(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def blob_sha(data):
    """The git object id of a file's bytes."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def fetched_files(dest, check):
    """-> (fetched_before, {path: blob sha}) of a repository already on disk, or (None, {})."""
    files = [p for p in dest.rglob("*") if p.is_file()] if dest.exists() else []
    if not files:
        return None, {}
    t = min(p.stat().st_mtime for p in files)
    # Only what the fetch wrote: running a client later leaves __pycache__/*.pyc
    # behind, written weeks after and in no commit.
    files = sorted(p for p in files if p.stat().st_mtime - t < MARGIN.total_seconds()
                   and "__pycache__" not in p.parts and utf8(p.relative_to(dest)))
    return (utc(t + MARGIN.total_seconds()),
            {str(p.relative_to(dest)): blob_sha(p.read_bytes()) for p in files[:check]})


def utf8(path):
    """A path that is not valid UTF-8 on disk cannot be asked for (GitHub rejects the query)."""
    try:
        str(path).encode("utf-8")
        return True
    except UnicodeEncodeError:
        return False


def commits_query(batch):
    """GraphQL for a batch of (repo, fetched_before, {path: sha})."""
    parts = []
    for i, (repo, until, local) in enumerate(batch):
        owner, name = repo.split("/", 1)
        # as UTF-8: GitHub rejects the surrogate pairs json.dumps escapes an emoji into
        files = " ".join(f"f{j}: file(path: {json.dumps(p, ensure_ascii=False)}) {{ oid }}"
                         for j, p in enumerate(local))
        parts.append(
            f"r{i}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) {{"
            f" defaultBranchRef {{ target {{ ... on Commit {{"
            f" history(first: 1, until: {json.dumps(until)}) {{"
            f" nodes {{ oid committedDate {files} }} }} }} }} }} }}")
    return "{ " + " ".join(parts) + " }"


def graphql(q, retries=4):
    """-> the data of a GraphQL answer; a repository that is not found is null in it."""
    for attempt in range(retries):
        r = subprocess.run(["gh", "api", "graphql", "-f", f"query={q}"],
                           capture_output=True, text=True)
        try:
            data = json.loads(r.stdout).get("data")
        except json.JSONDecodeError:
            data = None
        if data is not None:
            return data
        time.sleep(30 * (attempt + 1))
    raise RuntimeError(f"gh api graphql kept failing: {r.stderr.strip()[:300]}")


def rest_blob(repo, commit, path):
    """The blob at a path in a commit, by REST: GraphQL's Commit.file leaves some
    files null (large notebooks, names with spaces) that the commit does hold."""
    r = subprocess.run(["gh", "api", f"repos/{repo}/contents/{quote(path)}?ref={commit}",
                        "--jq", ".sha"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def recovered(batch, data):
    """-> clients_commits.csv rows for a batch answered by commits_query."""
    for i, (repo, until, local) in enumerate(batch):
        row = {"client_repo": repo, "fetched_before": until, "commit_sha": "",
               "committed_date": "", "n_checked": len(local), "n_matched": 0}
        ref = (data.get(f"r{i}") or {}).get("defaultBranchRef")
        if not ref:
            yield {**row, "status": "unavailable"}
            continue
        hist = (ref.get("target") or {}).get("history", {}).get("nodes") or []
        if not hist:
            yield {**row, "status": "no_commit"}
            continue
        c = hist[0]
        matched = sum(((c.get(f"f{j}") or {}).get("oid") or rest_blob(repo, c["oid"], p)) == sha
                      for j, (p, sha) in enumerate(local.items()))
        yield {**row, "commit_sha": c["oid"], "committed_date": c["committedDate"],
               "n_matched": matched,
               "status": "verified" if matched == len(local) else "mismatch"}


def commits_log(path):
    """-> (the repositories already in clients_commits.csv, a writer appending to it, its file)."""
    path = Path(path)
    done = set(pd.read_csv(path)["client_repo"]) if path.exists() else set()
    fh = path.open("a", newline="", encoding="utf-8")
    writer = csv.DictWriter(fh, fieldnames=COMMIT_FIELDS)
    if not done:
        writer.writeheader()
    return done, writer, fh


def recover_commits(args):
    """Fill clients_commits.csv for the corpus fetched before commits were recorded.

    A mismatch already written is asked again on a rerun, and the file keeps one
    row per repository, the last.
    """
    repos = sorted(pd.read_csv(args.corpus)["client_repo"].unique())
    path = Path(args.commits)
    redo = (set(pd.read_csv(path).query("status == 'mismatch'")["client_repo"])
            if path.exists() else set())
    done, writer, fh = commits_log(path)
    todo = [r for r in repos if r not in done or r in redo][:args.limit]
    print(f"{len(repos):,d} repositories, {len(done):,d} recorded, {len(todo):,d} to recover")
    batch = []
    for n, repo in enumerate(todo, 1):
        until, local = fetched_files(Path(args.cache) / repo.replace("/", "__"), args.check)
        if until is None:
            writer.writerow({"client_repo": repo, "fetched_before": "", "commit_sha": "",
                             "committed_date": "", "n_checked": 0, "n_matched": 0,
                             "status": "no_files"})
        else:
            batch.append((repo, until, local))
        if batch and (len(batch) == args.batch or n == len(todo)):
            writer.writerows(recovered(batch, graphql(commits_query(batch))))
            fh.flush()
            batch = []
            time.sleep(args.delay)
        if n % 1000 == 0:
            print(f"  {n:,d} / {len(todo):,d}", flush=True)
    fh.close()
    got = pd.read_csv(path).drop_duplicates("client_repo", keep="last").sort_values("client_repo")
    got.to_csv(path, index=False)
    print(got["status"].value_counts().to_string())


def at_recorded_commits(args):
    """Fetch the population's repositories again at the commits measured, into --cache.

    The first fetch kept a tarball up to --max-bytes and, when that cut showed no import,
    tried once more up to --retry-bytes. The tarball of one commit is cut at the same
    point every time, so doing the same here keeps the same files. A repository already
    under --cache is left as it is.
    """
    corpus = pd.read_csv(args.corpus, dtype=str, keep_default_na=False)
    prefixes = defaultdict(set)
    for m in pd.read_csv(args.modules).itertuples():
        prefixes[m.project].add(m.module)
    projects = corpus.groupby("client_repo")["project"].apply(set)
    repos = corpus.drop_duplicates("client_repo")
    ok = repos["commit_status"].isin(["verified", "fetched"])
    print(f"{len(repos):,d} repositories; not fetched again, as they cannot be fetched as "
          f"they were: {repos[~ok]['commit_status'].value_counts().to_dict()}")
    refs = dict(zip(repos[ok]["client_repo"], repos[ok]["commit_sha"]))
    keys = sorted(refs)[:args.limit]
    counts = defaultdict(int)
    for i, (repo, blob, note) in enumerate(
            prefetched(keys, args.cache, args.max_bytes, args.workers, args.lookahead, refs), 1):
        dest = Path(args.cache) / repo.replace("/", "__")
        if note == CACHED:
            counts["already there"] += 1
        elif blob is None:
            counts[note] += 1
            print(f"{repo} @ {refs[repo][:7]}: {note}", flush=True)
        else:
            _, _, commit, _ = extract(blob, dest)
            if commit != refs[repo]:
                print(f"{repo}: the tarball is {commit or 'unmarked'}, not {refs[repo]}", flush=True)
            per_project = {p: prefixes[p] for p in projects[repo]}
            if (note == "truncated" and args.retry_bytes > args.max_bytes
                    and not any(h[2] for h in scan(dest, per_project)[1].values())):
                more, _ = fetch_tarball(repo, args.retry_bytes, timeout=600, ref=refs[repo])
                if more is not None:
                    extract(more, dest)
            counts["fetched"] += 1
        if i % 500 == 0:
            print(f"  {i:,d} / {len(keys):,d}", flush=True)
    print(dict(counts))


def read_manifests(dest):
    """Manifests already on disk, for repositories cached by an earlier run."""
    found = {}
    for name in MANIFESTS:
        for path in sorted(dest.rglob(name)):
            try:
                found[str(path.relative_to(dest))] = path.read_text("utf-8", "replace")
            except OSError:
                pass
    return found


def notebook_source(text):
    """Concatenated code cells of a .ipynb, or '' if it will not parse as one."""
    try:
        cells = json.loads(text).get("cells", [])
    except (json.JSONDecodeError, AttributeError):
        return ""
    out = []
    for c in cells:
        if c.get("cell_type") != "code":
            continue
        src = c.get("source", "")
        src = "".join(src) if isinstance(src, list) else src
        # magics and shell escapes are not Python; drop the lines, keep the cell
        out.append("\n".join(l for l in src.splitlines()
                             if not l.lstrip().startswith(("%", "!", "?"))))
    return "\n".join(out)


def imported_names(source):
    """Dotted module paths a file imports. AST, so `import a.b as c` keeps a.b."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # client code trips SyntaxWarning a lot
            tree = ast.parse(source)
    except (SyntaxError, ValueError, RecursionError):
        return set()
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            names.add(node.module)
            names.update(f"{node.module}.{a.name}" for a in node.names)
    return names


def matches(names, prefixes):
    """Which of the library's module paths this file imports (prefix match on components)."""
    hit = set()
    for n in names:
        for p in prefixes:
            if n == p or n.startswith(p + "."):
                hit.add(p)
    return hit


def scan(root, per_project):
    """-> n_source_files, {project: (n_py_match, n_nb_match, matched prefixes)}.

    Regex prefilter, AST on survivors. The prefilter runs on the raw text of a
    notebook too, which is why it is not anchored to the start of a line there.

    .py and .ipynb hits are counted apart so the corpus can be reported either
    way: a client whose only use of the library sits in a notebook is a
    different kind of evidence from one with a matching module.

    Every project is answered from one walk. Just under half the corpus imports
    more than one studied library and a handful import fourteen, so scanning per
    (project, repository) pair would re-read and re-parse the same tree that many
    times -- 38,357 walks for 23,525 repositories. Parsing is the expensive part
    and it does not depend on which project is asking.
    """
    roots = {p.split(".")[0] for ps in per_project.values() for p in ps}
    alt = "|".join(map(re.escape, sorted(roots)))
    prefilter = re.compile(r"(?:from|import)\s+(?:%s)\b" % alt)
    n_src = 0
    hits = {p: [0, 0, set()] for p in per_project}
    for path in sorted(root.rglob("*")):
        if path.suffix not in KEEP_SUFFIX or not path.is_file():
            continue
        n_src += 1
        try:
            text = path.read_text("utf-8", "replace")
        except OSError:
            continue
        if not prefilter.search(text):
            continue
        is_nb = path.suffix == ".ipynb"
        names = imported_names(notebook_source(text) if is_nb else text)
        for project, prefixes in per_project.items():
            hit = matches(names, prefixes)
            if hit:
                h = hits[project]
                h[1 if is_nb else 0] += 1
                h[2] |= hit
    return n_src, {p: (h[0], h[1], h[2]) for p, h in hits.items()}


# RQ2 asks what a breaking change does to programs, so library-to-library edges
# are dropped: those clients pin versions, ship their own releases, and absorb a
# break by cutting one. The dependency graph's Packages tab is that edge set by
# construction; this rule catches the libraries the Repositories tab and code
# search return as well.
#
# Declaring a distribution name is not enough on its own. Applications routinely
# carry a [project] name so uv or poetry will manage their environment, and a
# repository can vendor someone else's setup.py deep in its tree -- both were
# misread as libraries on the first pass (amazon-braket-examples, a notebook
# set, and a bug dataset all came back "library"). So the name has to be
# declared at the repository root *and* exist on PyPI: a library is something
# others can actually depend on.
NAME_IN_TOML = re.compile(r"^\s*name\s*=\s*[\"']([^\"']+)[\"']", re.M)
NAME_IN_SETUP = re.compile(r"\bname\s*=\s*[\"']([^\"']+)[\"']")
NAME_IN_CFG = re.compile(r"^\s*name\s*=\s*([^\s#]+)", re.M)


def declared_dist(manifests):
    """Distribution name a repository declares at its root, or None."""
    root = {rel.rsplit("/", 1)[-1]: text for rel, text in manifests.items() if "/" not in rel}
    if "pyproject.toml" in root:
        text = root["pyproject.toml"]
        for section in ("[project]", "[tool.poetry]"):
            i = text.find(section)
            if i >= 0:
                m = NAME_IN_TOML.search(text[i:i + 2000])
                if m:
                    return m.group(1)
    if "setup.py" in root:
        m = NAME_IN_SETUP.search(root["setup.py"])
        if m and not m.group(1).startswith(("{", "%")):
            return m.group(1)
    if "setup.cfg" in root:
        text = root["setup.cfg"]
        i = text.find("[metadata]")
        if i >= 0:
            m = NAME_IN_CFG.search(text[i:i + 2000])
            if m:
                return m.group(1)
    return None


def pypi_urls(name, cache, session_delay=0.2):
    """-> set of URLs the PyPI project advertises, () if unpublished, None if unreachable."""
    key = re.sub(r"[-_.]+", "-", name).lower()
    if key in cache:
        return cache[key]
    r = subprocess.run(["curl", "-s", "-w", "\n%{http_code}", "--max-time", "20",
                        f"https://pypi.org/pypi/{key}/json"], capture_output=True, text=True)
    body, _, code = r.stdout.rpartition("\n")
    if code.strip() == "404":
        cache[key] = frozenset()
    elif code.strip() == "200":
        try:
            info = json.loads(body).get("info", {})
        except json.JSONDecodeError:
            info = {}
        urls = {u for u in (info.get("project_urls") or {}).values() if u}
        urls |= {u for u in (info.get("home_page"), info.get("package_url")) if u}
        cache[key] = frozenset(u.lower() for u in urls)
    else:
        cache[key] = None
    time.sleep(session_delay)
    return cache[key]


def classify(manifests, repo, pypi_cache):
    """-> ('library' | 'program' | 'unknown', declared name or '').

    Publication alone is not proof: a repository can declare a name that some
    unrelated project already holds on PyPI. One candidate declared `qrl` and
    matched the Quantum Resistant Ledger. So the PyPI project has to point back
    at this repository before the repository counts as that library.
    """
    name = declared_dist(manifests)
    if not name:
        return "program", ""
    urls = pypi_urls(name, pypi_cache)
    if urls is None:
        return "unknown", name
    if not urls:
        return "program", name  # nothing published under that name
    slug = repo.lower()
    return ("library" if any(slug in u for u in urls) else "program"), name


def manifest_spec(manifests, roots):
    """First requirement line naming the library, e.g. 'qiskit>=0.19,<1'."""
    pat = re.compile(r"^[^#\n]*?\b((?:%s)[A-Za-z0-9._-]*\s*[<>=!~][^\n,;\"']*)"
                     % "|".join(map(re.escape, sorted(roots))), re.M | re.I)
    for text in manifests.values():
        m = pat.search(text)
        if m:
            return m.group(1).strip()
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", default="data/rq2/corpus/clients_index.csv")
    ap.add_argument("--modules", default="data/rq1/library_modules.csv")
    ap.add_argument("--metadata", default="data/rq2/corpus/clients_metadata.csv")
    ap.add_argument("--out", default="data/rq2/corpus/clients_verified.csv")
    ap.add_argument("--cache", default="clients")
    ap.add_argument("--project", default=None)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--max-bytes", type=int, default=40_000_000,
                    help="download cap; the archive is kept up to this point")
    ap.add_argument("--workers", type=int, default=4,
                    help="parallel codeload downloads")
    ap.add_argument("--lookahead", type=int, default=8,
                    help="tarballs held in memory ahead of the scanner")
    ap.add_argument("--retry-bytes", type=int, default=250_000_000,
                    help="second, larger cap tried only when a truncated tree showed no import")
    ap.add_argument("--commits", default="data/rq2/corpus/clients_commits.csv")
    ap.add_argument("--recover-commits", action="store_true",
                    help="recover the commits of the repositories in --corpus fetched "
                         "before commits were recorded, and stop")
    ap.add_argument("--at-recorded-commits", action="store_true",
                    help="fetch the repositories of --corpus again at the commits measured, "
                         "into --cache, and stop")
    ap.add_argument("--corpus", default="data/rq2/clients_final.csv")
    ap.add_argument("--check", type=int, default=5, help="files compared per repository")
    ap.add_argument("--batch", type=int, default=25, help="repositories per GraphQL query")
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between GraphQL queries")
    args = ap.parse_args()

    if args.recover_commits:
        recover_commits(args)
        return
    if args.at_recorded_commits:
        at_recorded_commits(args)
        return

    index = pd.read_csv(args.index)
    modules = pd.read_csv(args.modules)
    if args.project:
        index = index[index["project"] == args.project]

    prefixes = defaultdict(set)
    for m in modules.itertuples():
        prefixes[m.project].add(m.module)

    # library_modules.csv says what the libraries are called, so an index row for
    # a namespace it no longer lists is stale evidence and does not propose a
    # candidate. PennyLane's `qchem` is the case: a distribution directory read
    # as a package, which matched 229 unrelated quantum-chemistry repositories.
    valid = {(p, ns) for ns, ps in query_plan(modules) for p in ps}
    index = index[[(p, m) in valid for p, m in zip(index.project, index.module)]]

    meta = {}
    if Path(args.metadata).exists():
        meta = {r["client_repo"]: r for r in csv.DictReader(open(args.metadata))}

    # one entry per repository, carrying every project it was proposed for; the
    # tarball is fetched and walked once regardless of how many that is
    cand = defaultdict(lambda: {"projects": set(), "sources": set()})
    for r in index.itertuples():
        c = cand[r.client_repo]
        c["projects"].add(r.project)
        c["sources"].add(f"{r.form} {r.language}")
    keys = sorted(cand)
    if args.limit:
        keys = keys[:args.limit]

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        with out.open(newline="") as fh:
            done = {(r["project"], r["client_repo"]) for r in csv.DictReader(fh)}
    fh = out.open("a", newline="")
    writer = csv.DictWriter(fh, fieldnames=FIELDS)
    if not done:
        writer.writeheader()
    _, commits, commits_fh = commits_log(args.commits)

    # resolved before prefetching, so a resumed run downloads nothing it will skip
    keys = [r for r in keys
            if not all((p, r) in done for p in sorted(cand[r]["projects"]))]

    n_ok, n_pairs, pypi_cache = 0, 0, {}
    for i, (repo, blob, note) in enumerate(
            prefetched(keys, args.cache, args.max_bytes,
                       args.workers, args.lookahead), 1):
        c = cand[repo]
        projects = sorted(c["projects"])
        m = meta.get(repo, {})
        stars, forks = m.get("stars", ""), m.get("forks", "")
        sources = "|".join(sorted(c["sources"]))
        dest = Path(args.cache) / repo.replace("/", "__")
        per_project = {p: prefixes[p] for p in projects}
        manifests = {}
        if note == CACHED:
            note = ""
            manifests = read_manifests(dest)  # cached from an earlier run
        else:
            if blob is None:
                for p in projects:
                    writer.writerow({"project": p, "client_repo": repo, "verified": 0,
                                     "kind": "", "dist_name": "", "matched_modules": "",
                                     "n_source_files": 0,
                                     "n_py_match": 0, "n_nb_match": 0,
                                     "manifest_spec": "", "stars": stars,
                                     "forks": forks, "sources": sources,
                                     "note": note or "unreachable"})
                    n_pairs += 1
                fh.flush()
                continue
            _, manifests, commit, committed = extract(blob, dest)
            commits.writerow({"client_repo": repo, "fetched_before": utc(time.time()),
                              "commit_sha": commit, "committed_date": committed,
                              "n_checked": 0, "n_matched": 0, "status": "fetched"})
            commits_fh.flush()

        n_src, hits = scan(dest, per_project)
        # A cap that cut the archive short can hide the only importing file, so a
        # miss on a truncated tree is not evidence of independence. Re-fetch once
        # uncapped before recording; only then is a miss the repository's own.
        if (not any(h[2] for h in hits.values()) and note == "truncated"
                and args.retry_bytes > args.max_bytes):
            blob, note2 = fetch_tarball(repo, args.retry_bytes, timeout=600)
            if blob is not None:
                _, more, _, _ = extract(blob, dest)
                manifests.update(more)
                n_src, hits = scan(dest, per_project)
                note = note2 or "retried"

        kind, dist = classify(manifests, repo, pypi_cache)
        for p in projects:
            n_py, n_nb, matched = hits[p]
            spec = manifest_spec(manifests, {x.split(".")[0] for x in per_project[p]})
            verified = int(bool(matched))
            row_note = note
            if not verified and note == "truncated":
                row_note = "truncated:undecided"
            n_ok += verified
            n_pairs += 1
            writer.writerow({"project": p, "client_repo": repo, "verified": verified,
                             "kind": kind, "dist_name": dist,
                             "matched_modules": "|".join(sorted(matched)),
                             "n_source_files": n_src, "n_py_match": n_py,
                             "n_nb_match": n_nb, "manifest_spec": spec,
                             "stars": stars, "forks": forks,
                             "sources": sources, "note": row_note})
        fh.flush()
        if i % 25 == 0:
            got = [p for p in projects if hits[p][2]]
            print(f"[{i}/{len(keys)}] {repo}: "
                  f"{'OK ' + kind + ' ' + ','.join(got) if got else 'no import'} "
                  f"({n_src} source files){' ' + note if note else ''}", flush=True)

    fh.close()
    commits_fh.close()
    print(f"\nwrote {out}; verified {n_ok} of {n_pairs} (project, repository) pairs "
          f"across {len(keys)} repositories")


if __name__ == "__main__":
    main()
