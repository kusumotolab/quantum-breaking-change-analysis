#!/usr/bin/env python
"""What counts as a client's own code, and how to read it.

The corpus is a list of repositories, not a list of files, so every analysis
that opens one has to answer the same question: which files here did this
project write? A tree can carry the library three ways that nothing in the
import statement distinguishes --

    .venv/lib/python3.12/site-packages/cirq/...   pip put it there
    task2results/qiskit-aqua-main/qiskit/ml/...   a person unzipped it there
    qiskit/circuit/quantumcircuit.py              the repository is Qiskit

-- and all three import the library exactly as a client would. Counting them
gave Qiskit 26,819 files from one repository and put qutip's own repository
among qutip's clients.

Path settles the first: nobody's own code lives under site-packages. Content
settles the second: the library clones under repos/ hold every version of every
file the library ever published, and git names a blob by the SHA-1 of its
content, so asking whether a file is one of them has no threshold in it. The
third is not a file-level question at all -- a fork with local edits stops
matching by content, so a repository that reproduces the library is excluded
whole, upstream in build_corpus.py, and never reaches here.

Import this rather than re-deriving it: two analyses disagreeing about what a
client file is would be invisible in the results.

    from impact_analyzer import client_files, library_blobs
    blobs = library_blobs("repos/Qiskit__qiskit")
    for path in client_files(Path("clients/owner__repo"), blobs):
        ...
"""

import hashlib
import json
import subprocess
from pathlib import Path

KEEP_SUFFIX = (".py", ".ipynb")

# A path through any of these is the library as installed, or a build artefact,
# never code the repository's author wrote.
ENV_DIRS = frozenset((
    "site-packages", "dist-packages", ".venv", "venv", "virtualenv", "env",
    ".env", "node_modules", ".tox", ".eggs", ".nox", "__pypackages__",
    ".ipynb_checkpoints", "build", "dist",
))


def blob_sha(data):
    """git's name for this content."""
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(data))
    h.update(data)
    return h.digest()


def library_blobs(*repo_dirs):
    """-> every blob SHA-1 those clones hold, across their whole history."""
    out = set()
    for d in repo_dirs:
        r = subprocess.run(["git", "-C", str(d), "cat-file", "--batch-all-objects",
                            "--batch-check=%(objecttype) %(objectname)"],
                           capture_output=True, text=True)
        for line in r.stdout.splitlines():
            kind, _, name = line.partition(" ")
            if kind == "blob":
                out.add(bytes.fromhex(name))
    return out


def in_env(rel):
    """Is this path inside an installed environment or a build directory?"""
    return any(part in ENV_DIRS for part in str(rel).split("/"))


def client_files(root, blobs=(), with_bytes=False):
    """Yield the paths under root that are the repository's own source.

    `blobs` is what library_blobs returned for the libraries in question; pass
    nothing to skip the content check and drop only the environment paths.
    """
    root = Path(root)
    for path in sorted(root.rglob("*")):
        if path.suffix not in KEEP_SUFFIX or not path.is_file():
            continue
        if in_env(path.relative_to(root).as_posix()):
            continue
        if not blobs and not with_bytes:
            yield path
            continue
        try:
            raw = path.read_bytes()
        except OSError:
            continue
        if blobs and blob_sha(raw) in blobs:
            continue                      # a file the library itself published
        yield (path, raw) if with_bytes else path


def notebook_source(text):
    """Concatenated code cells of a .ipynb, or '' if it will not parse as one.

    Magics and shell escapes are dropped line by line rather than by cell: a cell
    that starts with `!pip install` usually continues into real code.
    """
    try:
        cells = json.loads(text).get("cells", [])
    except (json.JSONDecodeError, AttributeError, TypeError):
        return ""
    out = []
    for c in cells:
        if c.get("cell_type") != "code":
            continue
        src = c.get("source", "")
        src = "".join(src) if isinstance(src, list) else src
        out.append("\n".join(l for l in src.splitlines()
                              if not l.lstrip().startswith(("%", "!", "?"))))
    return "\n".join(out)


def read_source(path, raw=None):
    """-> the Python in this file, notebook or not."""
    if raw is None:
        raw = Path(path).read_bytes()
    text = raw.decode("utf-8", "replace")
    return notebook_source(text) if str(path).endswith(".ipynb") else text
