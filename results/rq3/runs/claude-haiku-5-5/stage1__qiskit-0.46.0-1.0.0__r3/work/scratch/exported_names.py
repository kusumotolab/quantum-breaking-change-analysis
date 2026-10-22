"""Print public names an __init__.py binds via from-imports at a git tag (AST, read-only).

usage: exported_names.py <repo> <tag> <path-to-__init__.py> [<path> ...]
"""
import ast
import json
import subprocess
import sys


def names_bound(repo, tag, path):
    src = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True, check=True).stdout
    names = set()
    for node in ast.parse(src).body:
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name != "*":
                    names.add(alias.asname or alias.name)
        elif isinstance(node, ast.ClassDef) or isinstance(node, ast.FunctionDef):
            names.add(node.name)
    return {n for n in names if not n.startswith("_")}


if __name__ == "__main__":
    repo, tag, paths = sys.argv[1], sys.argv[2], sys.argv[3:]
    out = {}
    for p in paths:
        try:
            out[p] = sorted(names_bound(repo, tag, p))
        except subprocess.CalledProcessError:
            out[p] = None  # file absent at this tag
    print(json.dumps(out, indent=1))
