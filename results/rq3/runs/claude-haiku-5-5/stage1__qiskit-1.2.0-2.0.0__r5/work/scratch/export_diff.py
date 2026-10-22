"""List public names bound at module level in a package __init__ (or module) at two tags.

Reads files with `git show` from the library clone; prints names present at OLD and
absent at NEW, and names added. Star imports are reported, not expanded.
"""
import ast
import subprocess
import sys

REPO, OLD, NEW = sys.argv[1], sys.argv[2], sys.argv[3]
MODULES = sys.argv[4:]


def source(tag, path):
    r = subprocess.run(["git", "-C", REPO, "show", f"{tag}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def module_path(tag, mod):
    base = mod.replace(".", "/")
    for cand in (f"{base}/__init__.py", f"{base}.py"):
        if source(tag, cand) is not None:
            return cand
    return None


def names(tag, mod):
    path = module_path(tag, mod)
    if path is None:
        return None, []
    tree = ast.parse(source(tag, path))
    out, stars = set(), []
    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            if any(a.name == "*" for a in node.names):
                stars.append(node.module)
            for a in node.names:
                out.add((a.asname or a.name))
        elif isinstance(node, ast.Import):
            for a in node.names:
                out.add((a.asname or a.name).split(".")[0])
        elif isinstance(node, (ast.ClassDef, ast.FunctionDef)):
            out.add(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    out.add(t.id)
    return path, sorted(n for n in out if not n.startswith("_"))


for mod in MODULES:
    old_path, old = names(OLD, mod)
    new_path, new = names(NEW, mod)
    if old_path is None and new_path is None:
        print(f"## {mod}: absent at both tags")
        continue
    print(f"## {mod}: {old_path} -> {new_path}")
    removed = sorted(set(old) - set(new))
    added = sorted(set(new) - set(old))
    print("  removed:", ", ".join(removed) or "-")
    print("  added:  ", ", ".join(added) or "-")
