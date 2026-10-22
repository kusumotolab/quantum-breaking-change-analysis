# Print the signature of named functions/methods from a file at a git tag: sigs.py REPO TAG FILE NAME [NAME...]
import ast, subprocess, sys
repo, tag, path, names = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
src = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True).stdout
if not src:
    print(f"{tag} {path}: MISSING"); sys.exit(0)
tree = ast.parse(src)
found = {}
for node in ast.walk(tree):
    if isinstance(node, ast.ClassDef):
        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                found.setdefault(f"{node.name}.{item.name}", item)
    elif isinstance(node, ast.FunctionDef):
        found.setdefault(node.name, node)
def fmt(f):
    a = f.args
    pos = a.posonlyargs + a.args
    defs = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    parts = []
    for arg, d in zip(pos, defs):
        parts.append(arg.arg + (f"={ast.unparse(d)}" if d is not None else ""))
    if a.vararg: parts.append("*" + a.vararg.arg)
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        parts.append(arg.arg + (f"={ast.unparse(d)}" if d is not None else "") + "(kw)")
    if a.kwarg: parts.append("**" + a.kwarg.arg)
    return "(" + ", ".join(parts) + ")"
for n in names:
    f = found.get(n)
    print(f"{tag} {path}::{n}: " + (fmt(f) if f else "NOT FOUND"))
