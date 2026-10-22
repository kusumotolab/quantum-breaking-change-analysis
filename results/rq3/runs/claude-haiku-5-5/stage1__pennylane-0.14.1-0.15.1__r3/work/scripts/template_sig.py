"""Old template functions vs new template classes: compare parameter lists (self dropped)."""
import ast
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sig_sweep_lib import sig  # noqa: E402

ROOT_OLD, ROOT_NEW = sys.argv[1], sys.argv[2]


def defs(root):
    out = {}
    base = os.path.join(root, "pennylane", "templates")
    for dirpath, dirnames, filenames in os.walk(base):
        for fn in filenames:
            if not fn.endswith(".py"):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root)
            tree = ast.parse(open(full, encoding="utf-8").read())
            for node in tree.body:
                if isinstance(node, ast.FunctionDef) and not node.name.startswith("_") and node.name[0].isupper():
                    out[node.name] = ("func", rel, sig(node))
                if isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef) and item.name == "__init__":
                            s = sig(item)
                            s["positional"] = s["positional"][1:]
                            out[node.name] = ("class", rel, s)
    return out


old, new = defs(ROOT_OLD), defs(ROOT_NEW)
for name in sorted(old):
    if name not in new:
        print("MISSING", name, old[name][1])
        continue
    if old[name][2] != new[name][2]:
        print("CHANGED", name, old[name][1], "->", new[name][1])
        print("   OLD", old[name][2]["positional"], old[name][2]["kwonly"], old[name][2]["vararg"], old[name][2]["kwarg"])
        print("   NEW", new[name][2]["positional"], new[name][2]["kwonly"], new[name][2]["vararg"], new[name][2]["kwarg"])
