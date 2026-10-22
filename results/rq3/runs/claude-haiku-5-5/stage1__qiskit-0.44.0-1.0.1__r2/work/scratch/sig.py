"""Print the signature of a function/method at a tag. usage: sig.py REPO TAG PATH QUALNAME"""
import ast, subprocess, sys
repo, tag, path, qual = sys.argv[1:5]
tree = ast.parse(subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True).stdout)
parts = qual.split(".")
def find(body, names):
    for n in body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == names[0]:
            if len(names) == 1:
                return n
            return find(n.body, names[1:])
    return None
node = find(tree.body, parts)
if node is None:
    print("NOT FOUND"); sys.exit()
a = node.args
pos = a.posonlyargs + a.args
defs = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
out = []
for i, (arg, d) in enumerate(zip(pos, defs)):
    out.append(f"{i}:{arg.arg}" + (f"={ast.unparse(d)}" if d is not None else ""))
if a.vararg: out.append("*" + a.vararg.arg)
for arg, d in zip(a.kwonlyargs, a.kw_defaults):
    out.append(f"kw:{arg.arg}" + (f"={ast.unparse(d)}" if d is not None else ""))
if a.kwarg: out.append("**" + a.kwarg.arg)
print(f"{tag} {path}:{qual}({', '.join(out)})")
