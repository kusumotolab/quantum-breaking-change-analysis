import ast, subprocess, sys
REPO, OLD, NEW = sys.argv[1], sys.argv[2], sys.argv[3]
PKGS = sys.argv[4].split(",")

def names(tag, pkg):
    path = pkg.replace(".", "/") + "/__init__.py"
    r = subprocess.run(["git", "-C", REPO, "show", f"{tag}:{path}"], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    out = set()
    tree = ast.parse(r.stdout)
    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            for a in node.names:
                if a.name != "*":
                    out.add(a.asname or a.name)
        elif isinstance(node, (ast.ClassDef, ast.FunctionDef)):
            if not node.name.startswith("_"):
                out.add(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and not t.id.startswith("_"):
                    out.add(t.id)
    return out

for pkg in PKGS:
    a, b = names(OLD, pkg), names(NEW, pkg)
    if a is None:
        print(f"{pkg}: absent at old"); continue
    if b is None:
        print(f"{pkg}: ABSENT at new (module removed); old had {len(a)} names"); continue
    gone = sorted(a - b)
    added = sorted(b - a)
    print(f"{pkg}: removed={gone}")
    print(f"{pkg}: added={added}")
