"""Diff the names bound by every qiskit package __init__.py between two git tags.

Reads the source with `git show` (no checkout, no import), parses with ast and
reports, per package, the public names bound at old but not at new, and the
reverse. Scratch helper for Stage 1; run with -I.
"""
import ast
import json
import subprocess
import sys

LIB, OLD, NEW, OUT = sys.argv[1:5]


def git_show(tag, path):
    res = subprocess.run(["git", "-C", LIB, "show", f"{tag}:{path}"],
                         capture_output=True, text=True)
    return res.stdout if res.returncode == 0 else None


def list_inits(tag):
    res = subprocess.run(["git", "-C", LIB, "ls-tree", "-r", "--name-only", tag, "qiskit"],
                         capture_output=True, text=True, check=True)
    return {p for p in res.stdout.splitlines() if p.endswith("__init__.py")
            and "/tests/" not in p}


def bound_names(src):
    names = set()
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            for a in node.names:
                if a.name != "*":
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
    return {n for n in names if not n.startswith("_")}


old_inits, new_inits = list_inits(OLD), list_inits(NEW)
report = {}
for path in sorted(old_inits | new_inits):
    old_src = git_show(OLD, path) if path in old_inits else None
    new_src = git_show(NEW, path) if path in new_inits else None
    old_names = bound_names(old_src) if old_src else set()
    new_names = bound_names(new_src) if new_src else set()
    gone = sorted(old_names - new_names)
    added = sorted(new_names - old_names)
    if path not in new_inits:
        report[path] = {"package_removed": True, "names_gone": sorted(old_names)}
    elif gone or added:
        report[path] = {"names_gone": gone, "names_added": added}
with open(OUT, "w") as fh:
    json.dump(report, fh, indent=1, sort_keys=True)
print(f"packages with changed exports: {len(report)}")
