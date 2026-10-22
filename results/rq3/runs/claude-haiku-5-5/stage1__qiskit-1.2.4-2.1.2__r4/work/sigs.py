import ast, subprocess, sys
repo, tag, path, qual = sys.argv[1:5]
try:
    src = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True, check=True).stdout
except subprocess.CalledProcessError:
    print(f"{tag} {path}: MISSING"); sys.exit(0)
tree = ast.parse(src)
parts = qual.split(".")
def find(nodes, names):
    for n in nodes:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == names[0]:
            if len(names) == 1:
                return n
            return find(n.body, names[1:])
    return None
node = find(tree.body, parts)
if node is None:
    print(f"{tag} {path}:{qual}: NOT FOUND"); sys.exit(0)
if isinstance(node, ast.ClassDef):
    print(f"{tag} {path}:{qual}: class at line {node.lineno}, bases={[ast.unparse(b) for b in node.bases]}")
    init = [n for n in node.body if isinstance(n, ast.FunctionDef) and n.name == "__init__"]
    if not init:
        print("   (no __init__)"); sys.exit(0)
    node = init[0]
a = node.args
pos = a.posonlyargs + a.args
defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
out = []
for arg, d in zip(pos, defaults):
    out.append(f"{arg.arg}" + (f"={ast.unparse(d)}" if d is not None else ""))
if a.vararg: out.append("*" + a.vararg.arg)
for arg, d in zip(a.kwonlyargs, a.kw_defaults):
    out.append(f"{arg.arg}" + (f"={ast.unparse(d)}" if d is not None else "") + "(kw)")
if a.kwarg: out.append("**" + a.kwarg.arg)
print(f"{tag} {path}:{qual} @L{node.lineno}: ({', '.join(out)})")
