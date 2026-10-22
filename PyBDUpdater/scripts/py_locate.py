#!/usr/bin/env python3
"""Locate the client code each breaking change can reach: the TAPIR run, for Python.

    py_locate.py <target_dir> <pattern_file> --import-root pandas \
        --out locations.json --run-report locate-run.json

Two layers, kept apart on purpose.

  evidence   which fully qualified names a line uses. This is
             impact_analyzer.Usage -- the bundled resolver -- imported and used
             read-only: `Usage(track=True).where` says "line L names
             pandas.DataFrame.append", through import aliases, local bindings
             (`df = pd.DataFrame(rows)`) and annotations alike. This file never
             decides on its own that a line uses an API.
  pointing   which node on that line it was, its column and how it is used
             (call / read / write / import / subclass). The resolver keeps line
             numbers only, so this is recovered here with a second AST pass.

What the resolver does not keep a line for -- import statements, `self.x`
inside a subclass, a receiver it could not trace -- is found here directly and
marked with the confidence it deserves: literal imports are certain, `self` in a
subclass is medium, an untraced receiver (`?` patterns) is low.

The resolver reads one file at a time, so an object one client module makes and
another imports -- `db = SQLAlchemy()` in extensions.py, `from .extensions
import db` everywhere else, the usual shape of a Flask application -- is lost at
the import. One hop of that is followed here: module-level instances of library
classes are collected first, and their members are matched, at medium
confidence, in every client file that imports them, even one that never names
the library itself.

A file that will not parse but mentions the library makes the run incomplete:
reporting zero hits for it would be reading a failure as "unaffected". So does
a notebook that is not valid JSON, a file that cannot be read, and a file that
names the library but is not .py/.ipynb (.pyw, Cython, stubs, a python-shebang
script: `unsupported_sources`). Stage 2 then has to run grep_locate.py over
those files before it may finish. Files whose bytes are not valid UTF-8 are read
with replacement characters and listed in `decode_errors`.

Columns are zero-based UTF-8 byte offsets (Python's ast convention). In a
notebook `line` counts lines of the joined code cells; `cell` and `cell_line`
point to where an editor will find it.
"""
import argparse
import ast
import sys
import warnings
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from locator_lang import parse_pattern, validate_pattern_file  # noqa: E402
from pybd_common import (Usage, iter_client_sources, load_json,  # noqa: E402
                        mentions_root, sha256, unsupported_sources, write_json_atomic)

CONSTRUCTOR = ("__init__", "__new__")
RANK = {"high": 3, "medium": 2, "low": 1}


def module_name(rel: str) -> str:
    """'pkg/sub/mod.py' -> 'pkg.sub.mod'; a package's __init__.py is the package."""
    parts = list(Path(rel).with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


class Facts:
    """One parsed client file: the resolver's evidence plus the nodes to point at."""

    def __init__(self, source, roots):
        self.source = source
        self.roots = roots
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            self.tree = ast.parse(source.text)

        # Evidence: impact_analyzer, unchanged.
        usage = Usage(track=True)
        usage.file = source.rel
        usage.feed(source.text, roots)
        self.by_line = defaultdict(set)
        for path, sites in usage.where.items():
            if path.split(".")[0] not in roots:
                continue                 # a bare imported name, not a resolved path
            for file, line in sites:
                if file == source.rel:
                    self.by_line[line].add(path)

        # Pointing: node index.
        self.callee = {}
        for n in ast.walk(self.tree):
            if isinstance(n, ast.Call):
                self.callee[id(n.func)] = n
        self.bases = set()
        self.classes = []
        for n in ast.walk(self.tree):
            if isinstance(n, ast.ClassDef):
                self.classes.append(n)
                for b in n.bases:
                    self.bases.add(id(b))
        self.nodes_at = defaultdict(list)
        for n in ast.walk(self.tree):
            if isinstance(n, (ast.Attribute, ast.Name)):
                self.nodes_at[n.lineno].append(n)

        rel = Path(source.rel)
        self.module = module_name(source.rel)
        self.is_package = rel.name == "__init__.py"

        # Import statements and the names they bind (literal, no inference).
        self.imports = []                # (alias node, stmt, imported path, is_star)
        self.alias = {}
        self.star_modules = set()
        for n in ast.walk(self.tree):
            if isinstance(n, ast.Import):
                for a in n.names:
                    if a.name.split(".")[0] not in roots:
                        continue
                    self.imports.append((a, n, a.name, False))
                    if a.asname:
                        self.alias[a.asname] = a.name
                    else:
                        head = a.name.split(".")[0]
                        self.alias[head] = head
            elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
                if n.module.split(".")[0] not in roots:
                    continue
                for a in n.names:
                    if a.name == "*":
                        self.imports.append((a, n, n.module, True))
                        self.star_modules.add(n.module)
                    else:
                        full = f"{n.module}.{a.name}"
                        self.imports.append((a, n, full, False))
                        self.alias[a.asname or a.name] = full

    # -- pointing helpers --------------------------------------------------

    def kind(self, node) -> str:
        if id(node) in self.bases:
            return "subclass"
        if id(node) in self.callee:
            return "call"
        if isinstance(getattr(node, "ctx", None), (ast.Store, ast.Del)):
            return "write"
        return "read"

    def spelled(self, node) -> Optional[str]:
        """The library path a node spells through import aliases alone."""
        if isinstance(node, ast.Name):
            return self.alias.get(node.id)
        if isinstance(node, ast.Call):
            return self.spelled(node.func)
        if isinstance(node, ast.Attribute):
            base = self.spelled(node.value)
            return f"{base}.{node.attr}" if base else None
        if isinstance(node, ast.Subscript):
            return self.spelled(node.value)
        return None

    def hit(self, node, kind, path, confidence, via) -> Dict[str, Any]:
        line = getattr(node, "lineno", 0)
        cell, cell_line = self.source.origin(line)
        return {
            "file": self.source.rel, "line": line,
            "col": getattr(node, "col_offset", 0),
            "end_line": getattr(node, "end_lineno", None),
            "end_col": getattr(node, "end_col_offset", None),
            "kind": kind, "path": path, "confidence": confidence, "via": via,
            "cell": cell, "cell_line": cell_line if cell is not None else None,
        }


def filtered(pat) -> bool:
    return pat["kind"] == "call" and bool(pat["arity"] or pat["keywords"] or pat["omits"])


def kind_ok(pat, kind: str) -> bool:
    # a filtered call pattern also takes the callee read without a call: a function
    # that escapes (`{'.yaml': yaml.load}`, `callback=f`) is called somewhere the
    # filter cannot see, so apply_filters keeps it as undecidable
    return pat["kind"] in ("ref", kind) or (kind == "read" and filtered(pat))


def same_class(r: str, c: str):
    """-> confidence that receiver path r is class c, or None."""
    if r == c:
        return "high"
    rs, cs = r.split("."), c.split(".")
    if rs[-1] == cs[-1] and rs[0] == cs[0]:
        return "medium"          # the same class read off another entry point
    return None


def apply_filters(facts, node, pat, hit):
    """-> the hit (possibly downgraded) or None when a filter rules it out."""
    if not filtered(pat):
        return hit
    call = facts.callee.get(id(node))
    if call is None and hit["kind"] == "read":
        hit["confidence"] = "low"
        hit["filter"] = "undecidable"     # the function escapes uncalled: its calls are elsewhere
        return hit
    if call is None:
        return None
    if any(isinstance(a, ast.Starred) for a in call.args) or any(k.arg is None for k in call.keywords):
        hit["confidence"] = "low"
        hit["filter"] = "undecidable"     # *args / **kwargs: cannot evaluate statically
        return hit
    names = {k.arg for k in call.keywords}
    if pat["arity"]:
        n = len(call.args) + len(call.keywords)
        if not pat["arity"][0] <= n <= pat["arity"][1]:
            return None
    if any(k not in names for k in pat["keywords"]):
        return None
    for name, pos in pat["omits"]:
        if name in names or (pos is not None and len(call.args) > pos):
            return None
    hit["filter"] = "applied"
    return hit


def match_imports(facts, pat):
    if pat["member"] or pat["kind"] not in ("ref", "import"):
        return
    f = pat["fqn"]
    for alias_node, stmt, path, star in facts.imports:
        node = alias_node if hasattr(alias_node, "lineno") else stmt
        if star:
            if path == f or path.startswith(f + "."):
                yield facts.hit(node, "import", path, "high", "import")
            elif f.startswith(path + "."):
                # `from numpy import *` may carry numpy.asscalar; nothing says so
                yield facts.hit(node, "import", path, "low", "star")
        elif path == f or path.startswith(f + "."):
            yield facts.hit(node, "import", path, "high", "import")


def match_names(facts, pat):
    """A module, class or function used by name (not a member through an object)."""
    if pat["member"] or pat["kind"] == "import":
        return
    f = pat["fqn"]
    tail = f.split(".")[-1]
    for line, paths in facts.by_line.items():
        # f itself, or something under it: `import lib.legacy.sub as s; s.f()`
        # uses the removed module lib.legacy without ever spelling it.
        under = {p for p in paths if p == f or p.startswith(f + ".")}
        if not under:
            continue
        found = False
        for node in facts.nodes_at.get(line, ()):
            spelled = facts.spelled(node)
            if spelled not in under:
                continue
            found = True
            k = facts.kind(node)
            if kind_ok(pat, k):
                yield node, facts.hit(node, k, spelled, "high", "import")
        if not found and f in paths:
            # The resolver saw f here but not through an import alias -- a star
            # import read with exports, or a local binding. A binding (`job =
            # execute(...)` then `job.result()`) is an object the API made, not
            # the API, so only a node actually spelled with the name counts.
            for node in facts.nodes_at.get(line, ()):
                name = node.attr if isinstance(node, ast.Attribute) else node.id
                if name == tail and facts.kind(node) != "write":
                    k = facts.kind(node)
                    if kind_ok(pat, k):
                        yield node, facts.hit(node, k, f, "medium", "resolver")
    # A star import hides where a bare name came from.
    if any(f.startswith(m + ".") for m in facts.star_modules):
        for nodes in facts.nodes_at.values():
            for node in nodes:
                if isinstance(node, ast.Name) and node.id == tail and node.id not in facts.alias:
                    k = facts.kind(node)
                    if k != "write" and kind_ok(pat, k):
                        yield node, facts.hit(node, k, f, "low", "star")


def match_members(facts, pat):
    c, m = pat["fqn"], pat["member"]
    if not m:
        return
    matched = set()
    if m in CONSTRUCTOR:
        # Nobody writes obj.__init__(...); calling the class is the use.
        for line, paths in facts.by_line.items():
            for node in facts.nodes_at.get(line, ()):
                spelled = facts.spelled(node)
                if spelled and spelled in paths and same_class(spelled, c) \
                        and facts.kind(node) == "call" and kind_ok(pat, "call"):
                    yield node, facts.hit(node, "call", f"{spelled}.{m}",
                                          same_class(spelled, c), "import")
        # `from lib.core import *` then `Table(...)`: the star hides where the name came from
        tail = c.split(".")[-1]
        if kind_ok(pat, "call") and any(c.startswith(s + ".") for s in facts.star_modules):
            for nodes in facts.nodes_at.values():
                for node in nodes:
                    if isinstance(node, ast.Name) and node.id == tail and node.id not in facts.alias \
                            and facts.kind(node) == "call":
                        yield node, facts.hit(node, "call", f"{c}.{m}", "low", "star")
        return
    for line, paths in facts.by_line.items():
        receivers = {}
        for p in paths:
            if p.endswith("." + m):
                conf = same_class(p[: -len(m) - 1], c)
                if conf:
                    receivers[p] = conf
        if not receivers:
            continue
        best = max(receivers.values(), key=RANK.get)
        path = max(receivers, key=lambda p: RANK[receivers[p]])
        for node in facts.nodes_at.get(line, ()):
            if isinstance(node, ast.Attribute) and node.attr == m:
                matched.add(id(node))
                k = facts.kind(node)
                if kind_ok(pat, k):
                    yield node, facts.hit(node, k, path, best, "resolver")
    # `self.m` inside a subclass of c: the resolver resolves it but keeps no line.
    for cls in facts.classes:
        base_paths = []
        for b in cls.bases:
            spelled = facts.spelled(b)
            if spelled and spelled in facts.by_line.get(b.lineno, ()) and same_class(spelled, c):
                base_paths.append(spelled)
        if not base_paths:
            continue
        for node in ast.walk(cls):
            if (isinstance(node, ast.Attribute) and node.attr == m
                    and isinstance(node.value, ast.Name) and node.value.id == "self"
                    and id(node) not in matched):
                matched.add(id(node))
                k = facts.kind(node)
                if kind_ok(pat, k):
                    yield node, facts.hit(node, k, f"{base_paths[0]}.{m}", "medium", "self")
    if not pat["uncertain"]:
        return
    # `?`: the receiver could not be traced to the library at all.
    for line, nodes in facts.nodes_at.items():
        foreign = {p for p in facts.by_line.get(line, ()) if p.endswith("." + m)}
        for node in nodes:
            if not (isinstance(node, ast.Attribute) and node.attr == m) or id(node) in matched:
                continue
            if foreign and facts.spelled(node.value):
                continue                  # traced, and to a different library class
            k = facts.kind(node)
            if kind_ok(pat, k):
                yield node, facts.hit(node, k, f"?.{m}", "low", "untraced")


def module_instances(facts) -> Dict[str, str]:
    """Module-level `name = lib.Class(...)` in one client .py file -> {name: class path}."""
    out = {}
    if not facts.source.rel.endswith(".py"):
        return out
    for stmt in facts.tree.body:
        if isinstance(stmt, (ast.Assign, ast.AnnAssign)) and isinstance(stmt.value, ast.Call):
            path = facts.spelled(stmt.value.func)
            if not path:
                continue
            for t in (stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]):
                if isinstance(t, ast.Name):
                    out[t.id] = path
    return out


def imported_instances(facts, instances: Dict[str, Dict[str, str]]) -> Dict[str, str]:
    """{local name: class path} for names this file imports from another client
    module that made them at module level (`from .extensions import db`)."""
    out = {}
    for n in ast.walk(facts.tree):
        if not isinstance(n, ast.ImportFrom):
            continue
        if n.level:
            base = facts.module.split(".") if facts.is_package else facts.module.split(".")[:-1]
            base = base[: len(base) - (n.level - 1)] if n.level > 1 else base
            mod = ".".join(base + ([n.module] if n.module else []))
        else:
            mod = n.module or ""
        # an absolute import names the module from its import root, which can sit
        # below the client directory (src/ layouts): match by suffix
        owners = [m for m in instances if m == mod or m.endswith("." + mod)]
        for a in n.names:
            for m in owners:
                if a.name in instances[m]:
                    out[a.asname or a.name] = instances[m][a.name]
    return out


def match_client_instances(facts, pat, bound: Dict[str, str]):
    """`db.create_all(...)` where `db` came from another client module (see above)."""
    c, m = pat["fqn"], pat["member"]
    if not m or m in CONSTRUCTOR or not bound:
        return
    for nodes in facts.nodes_at.values():
        for node in nodes:
            if isinstance(node, ast.Attribute) and node.attr == m and isinstance(node.value, ast.Name):
                cls = bound.get(node.value.id)
                if cls and same_class(cls, c):
                    k = facts.kind(node)
                    if kind_ok(pat, k):
                        yield node, facts.hit(node, k, f"{cls}.{m}", "medium", "client-module")


def locate_file(facts, patterns, bound=None):
    hits = []
    for index, item in enumerate(patterns):
        pat = parse_pattern(item["pattern"])
        found = [(None, h) for h in match_imports(facts, pat)]
        found += list(match_names(facts, pat))
        found += list(match_members(facts, pat))
        found += list(match_client_instances(facts, pat, bound or {}))
        for node, h in found:
            if node is not None:
                h = apply_filters(facts, node, pat, h)
                if h is None:
                    continue
            h.update({"pattern_id": item["changelogId"], "pattern_index": index,
                      "pattern": item["pattern"], "backend": "pylocate"})
            hits.append(h)
    return hits


def dedupe(hits):
    """One hit per (BC, file, line, column): the most confident, then the most
    specific -- nested nodes share a start column, and `s.f()` should be
    reported as the call, not as the bare name `s`."""
    best = {}
    for h in hits:
        key = (h["pattern_id"], h["file"], h["line"], h["col"])
        rank = (RANK[h["confidence"]], len(h["path"] or ""))
        if key not in best or rank > (RANK[best[key]["confidence"]], len(best[key]["path"] or "")):
            best[key] = h
    return sorted(best.values(), key=lambda h: (h["file"], h["line"], h["col"], h["pattern_id"]))


def locate(target: Path, patterns: List[Dict[str, Any]], roots) -> Dict[str, Any]:
    roots = set(roots)
    hits, unparsed, star_files, decode_errors = [], [], [], []
    scanned = mentioning = 0
    parsed, others, instances = [], [], {}
    for source in iter_client_sources(target, unreadable=unparsed):
        scanned += 1
        if source.decode_errors:
            decode_errors.append(source.rel)
        if source.error:
            unparsed.append({"file": source.rel, "error": source.error[:200]})
            continue
        if not mentions_root(source.text, roots):
            others.append(source)
            continue
        mentioning += 1
        try:
            facts = Facts(source, roots)
        except (SyntaxError, ValueError, RecursionError) as exc:
            unparsed.append({"file": source.rel, "error": f"{type(exc).__name__}: {exc}"[:200]})
            continue
        if facts.star_modules:
            star_files.append(source.rel)
        parsed.append(facts)
        made = module_instances(facts)
        if made:
            instances[facts.module] = made
    names = {n for made in instances.values() for n in made}
    for source in others:
        # a file that never names the library can still use an object another module made
        if not names or not any(n in source.text for n in names):
            continue
        try:
            parsed.append(Facts(source, roots))
        except (SyntaxError, ValueError, RecursionError) as exc:
            # it names an object another module made from the library, and cannot be read
            unparsed.append({"file": source.rel, "error": f"{type(exc).__name__}: {exc}"[:200]})
    for facts in parsed:
        hits.extend(locate_file(facts, patterns, imported_instances(facts, instances)))
    return {"hits": dedupe(hits), "scanned": scanned, "mentioning": mentioning,
            "unparsed": unparsed, "star_files": star_files, "decode_errors": decode_errors,
            "unsupported": unsupported_sources(target, roots)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target_dir")
    ap.add_argument("pattern_file")
    ap.add_argument("--import-root", action="append", required=True)
    ap.add_argument("--out", default="locations.json")
    ap.add_argument("--run-report", required=True)
    args = ap.parse_args()

    target = Path(args.target_dir).resolve()
    if not target.is_dir():
        raise SystemExit(f"target directory not found: {target}")
    pattern_path = Path(args.pattern_file).resolve()
    try:
        patterns = validate_pattern_file(load_json(pattern_path))
    except ValueError as exc:
        raise SystemExit(f"invalid pattern file: {exc}") from exc

    result = locate(target, patterns, args.import_root)
    out = Path(args.out).resolve()
    write_json_atomic(out, result["hits"])
    # every BC and every pattern, zero hits included: a zero is what the `?` pass reads
    per_bc = {str(item["changelogId"]): 0 for item in patterns}
    per_pattern = [0] * len(patterns)
    for h in result["hits"]:
        per_bc[str(h["pattern_id"])] += 1
        per_pattern[h["pattern_index"]] += 1
    complete = not result["unparsed"] and not result["unsupported"]
    report = {
        "schema_version": "py-1",
        "status": "passed",
        "backend": "pylocate",
        "complete": complete,
        "supplemental_required": bool(not complete or result["star_files"]),
        "target_dir": str(target),
        "import_roots": sorted(set(args.import_root)),
        "pattern_file": str(pattern_path),
        "pattern_file_sha256": sha256(pattern_path),
        "locations_file": str(out),
        "locations_file_sha256": sha256(out),
        "files_scanned": result["scanned"],
        "files_mentioning_roots": result["mentioning"],
        "unparsed_files": result["unparsed"],
        "unsupported_sources": result["unsupported"],
        "star_import_files": result["star_files"],
        "decode_errors": result["decode_errors"],
        "column_unit": "utf-8 bytes, 0-based; lines 1-based",
        "hits_per_bc": per_bc,
        "hits_per_pattern": [{"index": i, "pattern": item["pattern"], "changelogId": item["changelogId"],
                              "hits": per_pattern[i]} for i, item in enumerate(patterns)],
        "hit_count": len(result["hits"]),
    }
    write_json_atomic(Path(args.run_report), report)
    note = "" if report["complete"] else (f"; INCOMPLETE: {len(result['unparsed'])} unparsed, "
                                          f"{len(result['unsupported'])} unsupported file(s)")
    print(f"pylocate: {len(result['hits'])} location(s) in {result['mentioning']} "
          f"file(s) naming {sorted(set(args.import_root))}{note}")
    if report["supplemental_required"]:
        print("supplemental grep_locate.py run is REQUIRED (unparsed or star-import files)")


if __name__ == "__main__":
    main()
