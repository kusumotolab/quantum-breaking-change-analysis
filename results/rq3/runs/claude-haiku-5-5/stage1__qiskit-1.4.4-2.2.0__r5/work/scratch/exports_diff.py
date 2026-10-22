# Diff the public names bound by each package __init__.py between two git tags,
# following star imports (module-level bindings of the target module, recursively).
# usage: exports_diff.py REPO OLD NEW
import ast, subprocess, sys, posixpath
repo, old, new = sys.argv[1:4]

def git(tag, path):
    r = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None

def resolve(pkg_file, module, level):
    # module path relative to the importing file, returns candidate repo paths
    base = posixpath.dirname(pkg_file)
    for _ in range(level - 1):
        base = posixpath.dirname(base)
    if level == 0:
        base = ""
    parts = module.split(".") if module else []
    p = posixpath.join(base, *parts) if (base or parts) else ""
    return [p + ".py", posixpath.join(p, "__init__.py")] if p else []

def bound(tag, path, depth=0):
    src = git(tag, path)
    if src is None or depth > 4:
        return set()
    names = set()
    for node in ast.parse(src).body:
        if isinstance(node, ast.ImportFrom):
            if node.names and node.names[0].name == "*":
                for cand in resolve(path, node.module, node.level):
                    if git(tag, cand) is not None:
                        names |= bound(tag, cand, depth + 1)
                        break
            else:
                for a in node.names:
                    names.add(a.asname or a.name)
        elif isinstance(node, ast.Import):
            for a in node.names:
                names.add((a.asname or a.name).split(".")[0])
        elif isinstance(node, (ast.ClassDef, ast.FunctionDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    names.add(t.id)
    return {n for n in names if not n.startswith("_") and n != "annotations"}

files = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", old], capture_output=True, text=True).stdout.split()
inits = sorted({f for f in files if f.startswith("qiskit/") and f.endswith("/__init__.py")
                and "/test" not in f and "/tools/" not in f and "/utils/" not in f and "/_" not in f.replace("/__init__.py", "")} | {"qiskit/__init__.py"})
for f in inits:
    o = git(old, f)
    if o is None:
        continue
    if git(new, f) is None:
        print(f"{f}: PACKAGE REMOVED at {new}")
        continue
    gone = sorted(bound(old, f) - bound(new, f))
    if gone:
        print(f"{f}: {', '.join(gone)}")
