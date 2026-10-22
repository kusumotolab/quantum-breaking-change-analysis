"""Print the signature of named functions/methods in a file at a git tag.

usage: sigs.py LIBRARY_REPO TAG PATH NAME [NAME ...]
NAME is a function name ("transpile") or Class.method ("Target.from_configuration").
Positions are 0-based over the positional-or-keyword parameters, self excluded.
"""
import ast
import subprocess
import sys

repo, tag, path = sys.argv[1], sys.argv[2], sys.argv[3]
names = sys.argv[4:]
try:
    src = subprocess.run(
        ["git", "-C", repo, "show", f"{tag}:{path}"],
        check=True, capture_output=True, text=True,
    ).stdout
except subprocess.CalledProcessError:
    print(f"{tag}:{path}  ABSENT")
    sys.exit(0)

tree = ast.parse(src)


def find(name):
    parts = name.split(".")
    scope = tree.body
    node = None
    for part in parts:
        node = None
        for item in scope:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and item.name == part:
                node = item
                break
        if node is None:
            return None
        scope = node.body
    return node


def describe(fn):
    a = fn.args
    pos = a.posonlyargs + a.args
    defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    out = []
    idx = 0
    for arg, d in zip(pos, defaults):
        if arg.arg in ("self", "cls") and idx == 0 and fn.args.args and fn.args.args[0] is arg:
            out.append(f"  [self]  {arg.arg}")
            continue
        dflt = "REQUIRED" if d is None else f"default={ast.unparse(d)}"
        out.append(f"  pos{idx:<2} {arg.arg}  {dflt}")
        idx += 1
    if a.vararg:
        out.append(f"  *{a.vararg.arg}")
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        dflt = "REQUIRED" if d is None else f"default={ast.unparse(d)}"
        out.append(f"  kw-only {arg.arg}  {dflt}")
    if a.kwarg:
        out.append(f"  **{a.kwarg.arg}")
    return "\n".join(out)


for name in names:
    fn = find(name)
    print(f"{tag}:{path} :: {name}")
    if fn is None or not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
        print("  NOT FOUND")
    else:
        print(describe(fn))
