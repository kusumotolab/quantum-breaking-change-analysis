"""Compare public top-level names and class members between two source trees (AST only)."""
import ast
import json
import os
import sys

ROOT_OLD, ROOT_NEW, PKG = sys.argv[1], sys.argv[2], "pennylane"


def collect(root):
    out = {}
    base = os.path.join(root, PKG)
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in ("tests", "__pycache__")]
        for fn in filenames:
            if not fn.endswith(".py"):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root)
            mod = rel[:-3].replace(os.sep, ".")
            if mod.endswith(".__init__"):
                mod = mod[: -len(".__init__")]
            with open(full, encoding="utf-8") as fh:
                try:
                    tree = ast.parse(fh.read())
                except SyntaxError:
                    continue
            names = {}
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
                    names[node.name] = "def"
                elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                    names[node.name] = "class"
                    for item in node.body:
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and not item.name.startswith("_"):
                            names[node.name + "." + item.name] = "method"
                        elif isinstance(item, ast.Assign):
                            for t in item.targets:
                                if isinstance(t, ast.Name) and not t.id.startswith("_"):
                                    names[node.name + "." + t.id] = "attr"
                elif isinstance(node, (ast.Import, ast.ImportFrom)):
                    for a in node.names:
                        if a.name != "*" and not (a.asname or a.name).startswith("_"):
                            names[a.asname or a.name] = "import"
                elif isinstance(node, ast.Assign):
                    for t in node.targets:
                        if isinstance(t, ast.Name) and not t.id.startswith("_"):
                            names[t.id] = "assign"
            out[mod] = {"file": rel, "names": names}
    return out


old, new = collect(ROOT_OLD), collect(ROOT_NEW)
removed = []
for mod, info in sorted(old.items()):
    if mod not in new:
        removed.append({"module": mod, "status": "module_gone", "file": info["file"], "names": sorted(info["names"])})
        continue
    gone = sorted(n for n in info["names"] if n not in new[mod]["names"])
    if gone:
        removed.append({"module": mod, "status": "names_gone", "file": info["file"], "names": gone})
json.dump(removed, sys.stdout, indent=1)
