"""Compare signatures of public functions, classes (__init__) and methods present in both trees."""
import ast
import json
import os
import sys

ROOT_OLD, ROOT_NEW, PKG = sys.argv[1], sys.argv[2], "pennylane"


def sig(fn):
    a = fn.args
    pos = [x.arg for x in a.posonlyargs + a.args]
    defaults = [None] * (len(pos) - len(a.defaults)) + [ast.unparse(d) for d in a.defaults]
    kwonly = [x.arg for x in a.kwonlyargs]
    kwdef = [None if d is None else ast.unparse(d) for d in a.kw_defaults]
    return {
        "positional": list(zip(pos, defaults)),
        "vararg": a.vararg.arg if a.vararg else None,
        "kwonly": list(zip(kwonly, kwdef)),
        "kwarg": a.kwarg.arg if a.kwarg else None,
    }


def collect(root):
    out = {}
    for dirpath, dirnames, filenames in os.walk(os.path.join(root, PKG)):
        dirnames[:] = [d for d in dirnames if d not in ("tests", "__pycache__")]
        for fn in filenames:
            if not fn.endswith(".py"):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root)
            mod = rel[:-3].replace(os.sep, ".")
            if mod.endswith(".__init__"):
                mod = mod[: -len(".__init__")]
            try:
                tree = ast.parse(open(full, encoding="utf-8").read())
            except SyntaxError:
                continue
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef,)) and not node.name.startswith("_"):
                    out[mod + ":" + node.name] = {"file": rel, "sig": sig(node)}
                elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef) and item.name in ("__init__", "__call__") or (
                            isinstance(item, ast.FunctionDef) and not item.name.startswith("_")
                        ):
                            out[mod + ":" + node.name + "." + item.name] = {"file": rel, "sig": sig(item)}
    return out


old, new = collect(ROOT_OLD), collect(ROOT_NEW)
changes = []
for key in sorted(old):
    if key not in new:
        continue
    o, n = old[key]["sig"], new[key]["sig"]
    if o != n:
        changes.append({"key": key, "old_file": old[key]["file"], "new_file": new[key]["file"], "old": o, "new": n})
json.dump(changes, sys.stdout, indent=1)
