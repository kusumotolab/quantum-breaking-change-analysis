"""Static list of names bound by a package __init__.py at a git tag (ast only, nothing is executed)."""
import ast
import subprocess
import sys

REPO, TAG, PATH = sys.argv[1], sys.argv[2], sys.argv[3]
src = subprocess.run(["git", "-C", REPO, "show", f"{TAG}:{PATH}"],
                     capture_output=True, text=True, check=True).stdout
tree = ast.parse(src)
for node in tree.body:
    if isinstance(node, ast.ImportFrom):
        mod = "." * node.level + (node.module or "")
        for a in node.names:
            print(f"{a.asname or a.name}\t<- {mod}.{a.name}")
    elif isinstance(node, ast.Import):
        for a in node.names:
            print(f"{a.asname or a.name}\t<- import {a.name}")
