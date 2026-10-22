"""Where a Python client declares its dependency on the library, and at what version.

npm has one file for this; a Python repository has as many as its author felt
like writing -- requirements*.txt, setup.py, setup.cfg, pyproject.toml,
environment.yml, Pipfile -- and the same project often declares the library in
three of them with three different pins. Every declaration is found and kept
with its file and line, so the update policy can be checked against all of them
rather than the first one found.

Matching is textual and deliberately strict. The name is compared as PEP 503
compares distribution names -- case and `-` / `_` / `.` do not matter, so
`PyJWT` is found where a client writes `pyjwt` -- but its boundary is not:
`pandas` must not match `pandas-stubs`, `pandas_flavor` or `pandas.*`. And the
context: a requirements file declares at the start of a line; everywhere else a
declaration is a quoted requirement string (`"pandas>=2.0"`) or a bare line in
a setup.cfg / environment.yml list. Prose that merely mentions the library --
`description = "Extensions for Pandas"`, `keywords = ["Pandas"]`, or a keyword
list spread over several lines -- is skipped as a whole block.
"""
import re
from pathlib import Path
from typing import Dict, List, Optional

from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.version import InvalidVersion, Version

MANIFEST_GLOBS = ("requirements*.txt", "requirements/*.txt", "*requirements*.txt",
                  "setup.py", "setup.cfg", "pyproject.toml", "environment.yml",
                  "environment.yaml", "Pipfile", "constraints*.txt")
SKIP_DIRS = {".git", "site-packages", "node_modules", ".venv", "venv",
             ".tox", "build", "dist", "__pycache__"}
OP = r"(?:===|==|~=|!=|<=|>=|<|>)"


PROSE_KEYS = re.compile(r"^\s*(description|keywords|name|url|homepage|summary|"
                        r"classifiers|module|packages|title)\s*[=:]", re.I)


def declaration_regex(dist: str, line_start: bool) -> re.Pattern:
    # PEP 503: -, _ and . are the same character in a distribution name
    name = r"[-_.]".join(re.escape(part) for part in re.split(r"[-_.]", dist))
    spec = rf"(?P<spec>{OP}\s*[A-Za-z0-9.*+!_-]+(?:\s*,\s*{OP}\s*[A-Za-z0-9.*+!_-]+)*)?"
    lead = r"^\s*(?:-\s*)?" if line_start else r"(?:^\s*(?:-\s*)?|[\"'])"
    tail = r"\s*(?:;|#|$)" if line_start else r"\s*(?:[\"';,#]|$)"
    return re.compile(rf"{lead}(?P<name>(?i:{name}))(?:\[[^\]]*\])?\s*{spec}{tail}")


def prose_lines(lines: List[str]) -> set:
    """Line numbers that belong to a prose key's value, however many lines it spans:
    a bracketed list or call left open (`keywords=[` ...), or an INI value continued
    on indented lines (setup.cfg `keywords =` ...)."""
    skip, depth, continued = set(), 0, False
    for number, text in enumerate(lines, 1):
        if depth > 0:
            skip.add(number)
            depth += sum(text.count(c) for c in "[({") - sum(text.count(c) for c in "])}")
            continue
        if continued and text[:1] in (" ", "\t") and text.strip():
            skip.add(number)
            continue
        continued = False
        if PROSE_KEYS.match(text):
            skip.add(number)
            depth = max(0, sum(text.count(c) for c in "[({") - sum(text.count(c) for c in "])}"))
            continued = depth == 0 and text.rstrip().endswith(("=", ":"))
    return skip


def manifest_files(root: Path) -> List[Path]:
    root = Path(root)
    seen = set()
    out = []
    for pattern in MANIFEST_GLOBS:
        for depth in ("", "*/", "*/*/"):
            for path in root.glob(depth + pattern):
                rel = path.relative_to(root)
                if path.is_file() and not (set(rel.parts) & SKIP_DIRS) and rel not in seen:
                    seen.add(rel)
                    out.append(path)
    return sorted(out)


def declarations(root: Path, dist: str) -> List[Dict]:
    """-> [{file, line, text, spec}] for every place the client names `dist`."""
    out = []
    for path in manifest_files(root):
        rx = declaration_regex(dist, line_start=path.suffix == ".txt")
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        prose = set() if path.suffix == ".txt" else prose_lines(lines)
        for number, text in enumerate(lines, 1):
            stripped = text.strip()
            if not stripped or stripped.startswith("#") or number in prose:
                continue
            for m in rx.finditer(text):
                spec = (m.group("spec") or "").replace(" ", "") or None
                out.append({"file": path.relative_to(root).as_posix(), "line": number,
                            "text": stripped[:200], "spec": spec})
    return out


def admits(spec: Optional[str], version: str) -> Optional[bool]:
    """Does the specifier admit this version? An unpinned name admits any
    version; None when the specifier cannot be read."""
    if not spec:
        return True
    try:
        return SpecifierSet(spec).contains(Version(version), prereleases=True)
    except (InvalidSpecifier, InvalidVersion):
        return None


def same_version(a: Optional[str], b: Optional[str]) -> bool:
    try:
        return a is not None and b is not None and Version(a) == Version(b)
    except InvalidVersion:
        return a == b
