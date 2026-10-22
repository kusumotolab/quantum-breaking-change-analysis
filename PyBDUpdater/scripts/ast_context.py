#!/usr/bin/env python3
"""The smallest complete unit around each location (BDUpdater's ast_context).

    ast_context.py <client file> --target-root DIR --locations-file locations.json \
        [--locations-file supplemental-locations.json] [--json]

What a repair decision needs is the code around a hit, the file's library
imports (they say where the receiver came from), and every location that falls
inside the same snippet -- with its BC id, backend and confidence intact, so a
low-confidence text hit is never mistaken for a resolved one. Locations are
matched by exact relative path, never by basename.

The unit is the smallest function, class, `if`, `for`, `while`, `try` or `match`
that contains the location's (line, column) -- BDUpdater's complete units, in
Python -- else the top-level statement. A file that does not parse gets a fixed
window of lines instead, marked as such.

It fails closed, as BDUpdater's does: a file with no location in the given
files, a location outside the file (the file changed since the locate run), or
a malformed location entry is an error, not an empty result. Locations repeated
across --locations-file inputs are kept once, with all their fields.
"""
import argparse
import ast
import json
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pybd_common import load_json, read_client_source, split_lines  # noqa: E402

WINDOW = 8
UNITS = {ast.FunctionDef: "function", ast.AsyncFunctionDef: "function", ast.ClassDef: "class",
         ast.If: "if", ast.For: "for", ast.AsyncFor: "for", ast.While: "while", ast.Try: "try"}
for _name, _kind in (("TryStar", "try"), ("Match", "match")):
    if hasattr(ast, _name):
        UNITS[getattr(ast, _name)] = _kind
LOCATION_KEYS_DROPPED = ("file",)


def enclosing(tree, line, col=0):
    """-> (kind, name, start, end) of the smallest unit containing (line, col),
    else the top-level statement containing the line."""
    best = None
    for node in ast.walk(tree):
        kind = UNITS.get(type(node))
        if kind is None:
            continue
        decorators = getattr(node, "decorator_list", [])
        start = min([(node.lineno, node.col_offset)] + [(d.lineno, d.col_offset - 1) for d in decorators])
        end = (node.end_lineno, node.end_col_offset)
        if start <= (line, col) < end or (start[0] <= line <= end[0] and line != start[0] and line != end[0]):
            size = (end[0] - start[0], end[1] - start[1])
            if best is None or size < best[0]:
                best = (size, kind, getattr(node, "name", None), start[0], end[0])
    if best:
        return best[1], best[2], best[3], best[4]
    for stmt in tree.body:
        start = min([stmt.lineno] + [d.lineno for d in getattr(stmt, "decorator_list", [])])
        if start <= line <= stmt.end_lineno:
            return "statement", None, start, stmt.end_lineno
    return "line", None, line, line


def library_imports(tree, lines, roots):
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            names = [node.module]
        else:
            continue
        if roots and not any(n.split(".")[0] in roots for n in names):
            continue
        out.append({"line": node.lineno,
                    "code": "\n".join(lines[node.lineno - 1: node.end_lineno])})
    return sorted(out, key=lambda i: i["line"])


def contexts(path: Path, root: Path, locations, roots=None):
    source = read_client_source(path, root)
    lines = split_lines(source.text)
    if lines and lines[-1] == "":
        lines.pop()
    mine, seen = [], set()
    for loc in locations:
        if not isinstance(loc, dict) or not isinstance(loc.get("file"), str):
            raise SystemExit(f"malformed location entry: {loc!r}"[:300])
        if loc["file"] != source.rel:
            continue
        line, col = loc.get("line"), loc.get("col", 0)
        if isinstance(line, bool) or not isinstance(line, int) or not isinstance(col, int):
            raise SystemExit(f"location in {source.rel} has no integer line/col: {loc!r}"[:300])
        if not 1 <= line <= len(lines):
            raise SystemExit(f"{source.rel}:{line} is outside the file ({len(lines)} lines): "
                             "the file changed after the locate run; locate again")
        key = (loc.get("pattern_id"), loc.get("pattern_index"), line, col, loc.get("backend"))
        if key not in seen:
            seen.add(key)
            mine.append(loc)
    if not mine:
        raise SystemExit(f"no location in the given locations file(s) is in {source.rel}")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tree = ast.parse(source.text)
    except (SyntaxError, ValueError, RecursionError):
        tree = None
    groups = {}
    for loc in mine:
        line = loc["line"]
        if tree is not None:
            kind, name, start, end = enclosing(tree, line, loc.get("col") or 0)
        else:
            kind, name, start, end = "window", None, max(1, line - WINDOW), min(len(lines), line + WINDOW)
        key = (start, end)
        g = groups.setdefault(key, {"file": source.rel, "scope": kind, "name": name,
                                    "start_line": start, "end_line": end, "locations": []})
        # every field the locator wrote survives (pattern, `?`, end position, filter state)
        g["locations"].append({k: v for k, v in loc.items() if k not in LOCATION_KEYS_DROPPED})
    imports = library_imports(tree, lines, roots) if tree is not None else []
    out = []
    for (start, end), g in sorted(groups.items()):
        g["code"] = "\n".join(f"{n:>5}  {lines[n - 1]}" for n in range(start, end + 1)
                              if n - 1 < len(lines))
        g["imports"] = imports
        if source.is_notebook:
            g["cells"] = sorted({source.origin(n)[0] for n in range(start, end + 1)
                                 if source.origin(n)[0] is not None})
        out.append(g)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--target-root", required=True)
    ap.add_argument("--locations-file", action="append", required=True)
    ap.add_argument("--import-root", action="append", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    root = Path(args.target_root).resolve()
    path = Path(args.file).resolve()
    try:
        path.relative_to(root)
    except ValueError:
        raise SystemExit(f"{path} is not under {root}")
    locations = []
    for lf in args.locations_file:
        locations.extend(load_json(Path(lf)))
    result = contexts(path, root, locations, set(args.import_root or ()))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    for g in result:
        title = f"{g['file']}:{g['start_line']}-{g['end_line']} ({g['scope']}"
        title += f" {g['name']})" if g["name"] else ")"
        print("=" * len(title))
        print(title)
        for loc in g["locations"]:
            print(f"  BC {loc['pattern_id']}: line {loc['line']} col {loc['col']} "
                  f"{loc.get('kind')} {loc.get('confidence')} via {loc.get('via')} "
                  f"[{loc.get('backend')}]" + (f" filter={loc['filter']}" if loc.get("filter") else "")
                  + f"  {loc.get('pattern', '')}")
        print(g["code"])


if __name__ == "__main__":
    main()
