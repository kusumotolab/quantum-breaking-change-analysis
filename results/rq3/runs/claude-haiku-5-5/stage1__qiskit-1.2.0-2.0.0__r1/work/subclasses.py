import ast, subprocess, sys
LIB = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/stage1__qiskit-1.2.0-2.0.0__r1/library"
def git(*a): return subprocess.run(["git", "-C", LIB, *a], capture_output=True).stdout.decode("utf-8", "replace")
tag = sys.argv[1]
classes = {}  # name -> (module path, bases)
for p in git("ls-tree", "-r", "--name-only", tag, "qiskit/circuit/library").split():
    if not p.endswith(".py"): continue
    try: tree = ast.parse(git("show", f"{tag}:{p}"))
    except SyntaxError: continue
    for n in tree.body:
        if isinstance(n, ast.ClassDef):
            bases = [ast.unparse(b).split(".")[-1] for b in n.bases]
            classes.setdefault(n.name, (p, bases))
roots = {"BlueprintCircuit"}
found = set()
changed = True
while changed:
    changed = False
    for name, (p, bases) in classes.items():
        if name not in found and any(b in roots or b in found for b in bases):
            found.add(name); changed = True
print(sorted(found))
