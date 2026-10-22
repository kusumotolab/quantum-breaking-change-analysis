"""Print the signature of a function or a class __init__ at a git tag, via ast.

usage: sigs.py LIB TAG PATH QUALNAME
  QUALNAME is `func`, `Class` (its __init__) or `Class.method`.
Scratch helper for Stage 1 evidence; run with -I. Reads with `git show`.
"""
import ast
import subprocess
import sys

LIB, TAG, PATH, QUAL = sys.argv[1:5]
res = subprocess.run(["git", "-C", LIB, "show", f"{TAG}:{PATH}"],
                     capture_output=True, text=True)
if res.returncode != 0:
    print(f"{TAG}:{PATH} MISSING")
    sys.exit(0)
tree = ast.parse(res.stdout)
parts = QUAL.split(".")
node_list = tree.body
found = None
for depth, name in enumerate(parts):
    matches = [n for n in node_list if isinstance(n, (ast.ClassDef, ast.FunctionDef))
               and n.name == name]
    if not matches:
        found = None  # a missing name at any depth means the qualname is not defined
        break
    found = matches[0]
    if depth < len(parts) - 1:
        node_list = found.body
if found is None:
    print(f"{TAG}:{PATH} {QUAL} NOT DEFINED")
    sys.exit(0)
if isinstance(found, ast.ClassDef):
    inits = [n for n in found.body if isinstance(n, ast.FunctionDef) and n.name == "__init__"]
    if not inits:
        print(f"{TAG}:{PATH} {QUAL} class without __init__ (bases={[ast.unparse(b) for b in found.bases]})")
        sys.exit(0)
    found = inits[0]
args = found.args
pos = args.posonlyargs + args.args
defaults = [None] * (len(pos) - len(args.defaults)) + list(args.defaults)
out = []
for a, d in zip(pos, defaults):
    out.append(a.arg if d is None else f"{a.arg}={ast.unparse(d)}")
if args.vararg:
    out.append("*" + args.vararg.arg)
for a, d in zip(args.kwonlyargs, args.kw_defaults):
    out.append(a.arg if d is None else f"{a.arg}={ast.unparse(d)}")
if args.kwarg:
    out.append("**" + args.kwarg.arg)
print(f"{TAG}:{PATH} {QUAL}({', '.join(out)})")
