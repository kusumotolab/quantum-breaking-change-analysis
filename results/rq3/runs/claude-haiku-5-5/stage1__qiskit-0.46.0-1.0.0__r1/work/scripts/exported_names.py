"""Print names a package __init__ binds at module level, for two git tags.

Usage: exported_names.py REPO TAG_OLD TAG_NEW MODULE_PATH [--backends-star]
Reads sources with `git show`; nothing from the repo is imported or executed.
"""
import ast
import subprocess
import sys


def source(repo, tag, path):
    out = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"],
                         capture_output=True, text=True)
    return out.stdout if out.returncode == 0 else None


def bound_names(text):
    names, stars = set(), []
    for node in ast.parse(text).body:
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name == "*":
                    stars.append(node.module)
                else:
                    names.add(alias.asname or alias.name)
        elif isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    names.add(t.id)
    return names, stars


def names_for(repo, tag, path):
    text = source(repo, tag, path)
    if text is None:
        return None
    names, stars = bound_names(text)
    for mod in stars:
        if mod is None:
            continue
        rel = path.rsplit("/", 1)[0] + "/" + mod.lstrip(".").replace(".", "/") + "/__init__.py"
        sub = source(repo, tag, rel)
        if sub is not None:
            names |= {n for n in bound_names(sub)[0] if not n.startswith("_")}
    return names


if __name__ == "__main__":
    repo, old, new, path = sys.argv[1:5]
    a, b = names_for(repo, old, path), names_for(repo, new, path)
    print(f"{path}: old={len(a or [])} new={len(b or [])}")
    print("REMOVED:", " ".join(sorted((a or set()) - (b or set()))))
    print("ADDED:", " ".join(sorted((b or set()) - (a or set()))))
