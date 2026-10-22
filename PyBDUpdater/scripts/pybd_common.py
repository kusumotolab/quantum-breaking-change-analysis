"""Shared plumbing for the Python port of BDUpdater: hashing, JSON, client sources.

Everything that decides *what a client names* comes from `impact_analyzer` and
`library_model`, bundled beside this file -- a name resolver (DLocator's
Algorithm 1, extended), shipped unchanged the way BDUpdater ships TAPIR. It is
never re-derived here, so there is one answer to what a client file is and what
an import means.
"""
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any, Iterator, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from impact_analyzer import Usage, client_files  # noqa: E402,F401


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()


def load_json(path: Path) -> Any:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc


def write_json_atomic(path: Path, value: Any) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                     prefix=f".{path.name}.", delete=False) as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        temp_name = handle.name
    os.replace(temp_name, path)


def resolve_artifact(anchor: Path, artifact: str) -> Path:
    """A path recorded relative to the JSON file that recorded it."""
    p = Path(artifact)
    return p if p.is_absolute() else Path(anchor).parent / p


# ---------------------------------------------------------------------------
# Client sources, with a line map back into notebooks
# ---------------------------------------------------------------------------

MAGIC = ("%", "!", "?")
# Python's own line ends (what ast numbers by); str.splitlines also splits on
# \f, \v, \x1c-\x1e, \x85, \u2028 and \u2029, which would shift line numbers
LINE_END = re.compile(r"\r\n|\r|\n")
# files that hold Python a client runs or ships, but that client_files() does not
# read as client code; a run that sees them naming the library says so
UNSUPPORTED_SUFFIXES = (".pyw", ".pyx", ".pxd", ".pyi")


def split_lines(text: str) -> List[str]:
    """Lines as ast numbers them: line n is split_lines(text)[n - 1]."""
    return LINE_END.split(text)


class Source:
    """One client file as Python text, and the way back to where it came from.

    A notebook is parsed as its code cells joined in order, because an import in
    cell 1 is what makes a name in cell 7 resolvable. Every source line keeps a
    pointer to (cell, line-in-cell), so a location can be reported where an
    editor will find it. Magic and shell lines become blank lines rather than
    disappearing, which is what keeps the line map one-to-one.
    """

    def __init__(self, rel: str, text: str,
                 cells: Optional[List[Tuple[int, int]]] = None,
                 error: Optional[str] = None, decode_errors: bool = False):
        self.rel = rel
        self.text = text
        self.cells = cells          # per joined line: (cell_index, line_in_cell)
        self.error = error          # why the file could not be read as Python, if it could not
        self.decode_errors = decode_errors

    @property
    def is_notebook(self) -> bool:
        return self.cells is not None

    def origin(self, line: int) -> Tuple[Optional[int], int]:
        """-> (cell_index or None, line within that cell or file)."""
        if not self.cells or not 1 <= line <= len(self.cells):
            return None, line
        return self.cells[line - 1]


def notebook_cells(nb: dict) -> List[dict]:
    """Code cells with their source, in nbformat 4 (`cells`) or 3 (`worksheets`, `input`)."""
    if isinstance(nb.get("cells"), list):
        return [c for c in nb["cells"] if isinstance(c, dict)]
    out = []
    for ws in nb.get("worksheets") or []:
        for c in ws.get("cells") or []:
            if isinstance(c, dict):
                out.append(dict(c, source=c.get("input", c.get("source", ""))))
    return out


def notebook_text(raw: str) -> Tuple[str, List[Tuple[int, int]], Optional[str]]:
    """-> (joined code, line map, error). An unreadable notebook is an error, never
    an empty file: reading it as empty would report it unaffected."""
    try:
        nb = json.loads(raw)
    except json.JSONDecodeError as exc:
        return "", [], f"notebook is not valid JSON: {exc}"
    if not isinstance(nb, dict) or not ("cells" in nb or "worksheets" in nb):
        return "", [], "notebook has neither `cells` nor `worksheets`"
    lines, where = [], []
    for index, cell in enumerate(notebook_cells(nb)):
        if cell.get("cell_type") != "code":
            continue
        src = cell.get("source", "")
        src = "".join(src) if isinstance(src, list) else str(src)
        for number, line in enumerate(split_lines(src.rstrip("\r\n")) if src else [], 1):
            lines.append("" if line.lstrip().startswith(MAGIC) else line)
            where.append((index, number))
    return "\n".join(lines) + "\n", where, None


def read_client_source(path: Path, root: Path) -> Source:
    rel = path.relative_to(root).as_posix()
    data = path.read_bytes()
    try:
        raw, bad = data.decode("utf-8"), False
    except UnicodeDecodeError:
        raw, bad = data.decode("utf-8", "replace"), True
    if path.suffix == ".ipynb":
        text, where, error = notebook_text(raw)
        return Source(rel, text, where, error=error, decode_errors=bad)
    return Source(rel, raw, decode_errors=bad)


def iter_client_sources(root: Path, unreadable: Optional[list] = None) -> Iterator[Source]:
    """Every .py/.ipynb the client wrote -- impact_analyzer.client_files decides.
    A file that cannot be read at all is appended to `unreadable`, not dropped silently."""
    root = Path(root).resolve()
    for path in client_files(root):
        if any(part == ".git" for part in path.relative_to(root).parts):
            continue
        try:
            yield read_client_source(path, root)
        except OSError as exc:
            if unreadable is not None:
                unreadable.append({"file": path.relative_to(root).as_posix(),
                                   "error": f"unreadable: {exc}"[:200]})


SKIP_TREE = {".git", ".hg", ".svn", "node_modules", "site-packages", "__pycache__",
             ".tox", ".venv", "venv", "env", "build", "dist"}


def unsupported_sources(root: Path, roots) -> List[str]:
    """Python a client keeps outside .py/.ipynb (.pyw, Cython, stubs, extensionless
    scripts with a python shebang) that names one of the import roots. Not client
    code to the locator; listed so a run that cannot read them says so."""
    root = Path(root).resolve()
    out = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if not path.is_file() or set(rel.parts) & SKIP_TREE:
            continue
        if path.suffix not in UNSUPPORTED_SUFFIXES:
            if path.suffix or path.stat().st_size > 2_000_000:
                continue
            try:
                head = path.open("rb").readline(200)
            except OSError:
                continue
            if not (head.startswith(b"#!") and b"python" in head):
                continue
        try:
            text = path.read_bytes().decode("utf-8", "replace")
        except OSError:
            continue
        if mentions_root(text, roots):
            out.append(rel.as_posix())
    return out


def mentions_root(text: str, roots) -> bool:
    return any(r in text for r in roots)
