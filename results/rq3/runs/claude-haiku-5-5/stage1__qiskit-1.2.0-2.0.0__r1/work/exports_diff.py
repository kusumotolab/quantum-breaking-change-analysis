"""Diff public top-level names bound in every qiskit/**/__init__.py between two tags (static)."""
import ast, subprocess, sys
LIB = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/stage1__qiskit-1.2.0-2.0.0__r1/library"
def git(*a):
    return subprocess.run(["git", "-C", LIB, *a], capture_output=True).stdout.decode("utf-8", "replace")
def exports(tag):
    out = set()
    paths = git("ls-tree", "-r", "--name-only", tag, "qiskit").split()
    for p in paths:
        if not p.endswith("__init__.py") and not (p.endswith(".py") and p.count("/") == 1):
            continue
        src = git("show", f"{tag}:{p}")
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        mod = p[:-len("/__init__.py")].replace("/", ".") if p.endswith("__init__.py") else p[:-3].replace("/", ".")
        for node in ast.walk(tree):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node in tree.body:
                names = [node.name]
            elif isinstance(node, (ast.Import, ast.ImportFrom)) and node in tree.body:
                names = [(a.asname or a.name.split(".")[0]) for a in node.names]
            elif isinstance(node, ast.Assign) and node in tree.body:
                names = [t.id for t in node.targets if isinstance(t, ast.Name)]
            else:
                continue
            for n in names:
                if not n.startswith("_") and n != "*":
                    out.add(f"{mod}.{n}")
    return out
old, new = exports(sys.argv[1]), exports(sys.argv[2])
# report names whose module prefix disappeared or name disappeared
for x in sorted(old - new):
    print("REMOVED", x)
print("ADDED", len(new - old))
