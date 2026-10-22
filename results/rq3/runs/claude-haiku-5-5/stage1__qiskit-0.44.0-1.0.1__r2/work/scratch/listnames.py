import ast, subprocess, sys
repo, tag, path = sys.argv[1:4]
src = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True).stdout
tree = ast.parse(src)
names = []
for n in tree.body:
    if isinstance(n, ast.ClassDef):
        bases = [ast.unparse(b) for b in n.bases]
        names.append(f"{n.name}({','.join(bases)})")
    elif isinstance(n, ast.FunctionDef):
        names.append(f"def {n.name}")
    elif isinstance(n, ast.ImportFrom):
        names += [a.asname or a.name for a in n.names]
print(" ".join(names))
