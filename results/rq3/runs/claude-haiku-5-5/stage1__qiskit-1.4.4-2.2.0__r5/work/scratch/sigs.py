# Print parameters (position, name, default source) of a function or method at a git tag.
# usage: sigs.py REPO TAG FILE QUALNAME  (QUALNAME: func or Class.method)
import ast, subprocess, sys
repo, tag, path, qual = sys.argv[1:5]
src = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True)
if src.returncode:
    print(f"{tag} {path}: <absent>"); sys.exit()
tree = ast.parse(src.stdout)
parts = qual.split(".")
scope = tree.body
node = None
for p in parts:
    node = next((n for n in scope if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and n.name == p), None)
    if node is None:
        print(f"{tag} {path} {qual}: <not found>"); sys.exit()
    scope = node.body
if not isinstance(node, ast.FunctionDef):
    print(f"{tag} {qual}: not a function"); sys.exit()
a = node.args
pos = a.posonlyargs + a.args
defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
out = []
for i, (arg, d) in enumerate(zip(pos, defaults)):
    out.append(f"{i}:{arg.arg}" + (f"={ast.unparse(d)}" if d is not None else " (required)"))
for arg, d in zip(a.kwonlyargs, a.kw_defaults):
    out.append(f"kw:{arg.arg}" + (f"={ast.unparse(d)}" if d is not None else " (required)"))
print(f"{tag} {qual} @{path}:{node.lineno}\n   " + "\n   ".join(out))
