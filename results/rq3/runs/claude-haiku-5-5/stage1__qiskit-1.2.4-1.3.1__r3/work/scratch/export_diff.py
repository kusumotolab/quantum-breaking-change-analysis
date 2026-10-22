# Compare names exported by qiskit/**/__init__.py between two git tags.
# Usage: export_diff.py REPO OLD NEW
import ast, subprocess, sys

repo, old, new = sys.argv[1:4]


def ls(tag):
    out = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", tag, "qiskit/"],
                         capture_output=True, text=True, check=True).stdout.split()
    return [p for p in out if p.endswith("__init__.py")]


def show(tag, path):
    r = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def exports(src):
    tree = ast.parse(src)
    names = {}
    all_names = None
    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            for a in node.names:
                names[a.asname or a.name] = f"from {'.' * node.level}{node.module or ''} import {a.name}"
        elif isinstance(node, ast.Import):
            for a in node.names:
                names[a.asname or a.name.split(".")[0]] = f"import {a.name}"
        elif isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names[node.name] = "def/class"
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == "__all__":
                    all_names = set(ast.literal_eval(node.value))
    return names, all_names


old_files = set(ls(old))
new_files = set(ls(new))
for path in sorted(old_files | new_files):
    o = show(old, path) if path in old_files else None
    n = show(new, path) if path in new_files else None
    if o is None and n is None:
        continue
    if o is None:
        print(f"ADDED-PACKAGE {path}")
        continue
    if n is None:
        print(f"REMOVED-PACKAGE {path}")
        continue
    oa, oall = exports(o)
    na, nall = exports(n)
    gone_all = sorted((oall or set()) - (nall or set())) if oall is not None else []
    gone_bound = sorted(k for k in oa if k not in na and not k.startswith("_"))
    if gone_all or gone_bound:
        print(f"{path}: __all__ removed={gone_all} | bound-name removed={gone_bound}")
    if oall is not None and nall is not None:
        added = sorted(nall - oall)
        if added:
            print(f"{path}: __all__ added={added}")
