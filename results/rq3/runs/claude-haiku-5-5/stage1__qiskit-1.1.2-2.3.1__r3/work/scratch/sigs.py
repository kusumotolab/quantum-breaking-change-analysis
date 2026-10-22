"""Print AST signatures of named functions/methods at a git tag.

usage: sigs.py REPO TAG PATH QUALNAME [QUALNAME ...]   (QUALNAME e.g. transpile or Gate.control)
"""
import ast
import subprocess
import sys

repo, tag, path, *names = sys.argv[1:]
src = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True)
if src.returncode != 0:
    print(f"{tag}:{path} MISSING")
    sys.exit(0)
tree = ast.parse(src.stdout)


def fmt(fn):
    a = fn.args
    out = []
    pos = a.posonlyargs + a.args
    defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    for arg, d in zip(pos, defaults):
        out.append(arg.arg + ("" if d is None else "=" + ast.unparse(d)))
    if a.vararg:
        out.append("*" + a.vararg.arg)
    elif a.kwonlyargs:
        out.append("*")
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        out.append(arg.arg + ("" if d is None else "=" + ast.unparse(d)))
    if a.kwarg:
        out.append("**" + a.kwarg.arg)
    return out


def walk(body, prefix=""):
    for node in body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            yield prefix + node.name, node
        elif isinstance(node, ast.ClassDef):
            yield from walk(node.body, prefix + node.name + ".")


found = dict(walk(tree.body))
for n in names:
    if n in found:
        fn = found[n]
        print(f"{tag} {path}:{fn.lineno} {n}({', '.join(fmt(fn))})")
    else:
        print(f"{tag} {path} {n}: NOT FOUND")
