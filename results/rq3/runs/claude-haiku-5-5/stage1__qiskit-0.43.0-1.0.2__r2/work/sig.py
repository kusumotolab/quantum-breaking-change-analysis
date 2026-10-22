"""Print the parameter layout of a function at one git tag.

usage: sig.py REPO TAG PATH QUALNAME
QUALNAME is `func` or `Class.method`. Positions are 0-based over positional
parameters (self excluded for methods), as a client writes the call.
"""
import ast
import subprocess
import sys

repo, tag, path, qual = sys.argv[1:5]
src = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"],
                     capture_output=True, text=True, check=True).stdout
tree = ast.parse(src)


def find(body, parts):
    for node in body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == parts[-1] and len(parts) == 1:
            return node
        if isinstance(node, ast.ClassDef) and node.name == parts[0] and len(parts) > 1:
            return find(node.body, parts[1:])
    return None


fn = find(tree.body, qual.split("."))
if fn is None:
    print(f"NOT FOUND {qual} in {tag}:{path}")
    raise SystemExit(0)
args = fn.args
pos = [a.arg for a in args.posonlyargs + args.args]
if qual.count(".") and pos and pos[0] in ("self", "cls"):
    pos = pos[1:]
defaults_start = len(pos) - len(args.defaults)
out = []
for i, name in enumerate(pos):
    out.append(f"{name}@{i}{'=' if i >= defaults_start else ''}")
kwonly = [a.arg + ("=" if d is not None else "") for a, d in zip(args.kwonlyargs, args.kw_defaults)]
print(f"{tag}:{path}:{qual} positional: {', '.join(out)}")
print(f"   *args={args.vararg.arg if args.vararg else None} "
      f"keyword-only: {', '.join(kwonly) or '-'} **kwargs={args.kwarg.arg if args.kwarg else None}")
