"""For each NAME, list the package __init__ modules that bound it at the old tag.

usage: offered_before.py LIB OLD_TAG NEW_TAG NAME [NAME ...]
Prints, per name: where it was offered at OLD and whether NEW still binds it.
Scratch helper for Stage 1 evidence; run with -I. Reads with `git show`.
"""
import ast
import subprocess
import sys

LIB, OLD, NEW = sys.argv[1:4]
NAMES = sys.argv[4:]


def git(*args):
    return subprocess.run(["git", "-C", LIB, *args], capture_output=True, text=True)


def inits(tag):
    res = git("ls-tree", "-r", "--name-only", tag, "qiskit")
    return [p for p in res.stdout.splitlines()
            if p.endswith("__init__.py") and "/tests/" not in p]


def bound(tag, path):
    res = git("show", f"{tag}:{path}")
    if res.returncode != 0:
        return {}
    out = {}
    for node in ast.parse(res.stdout).body:
        if isinstance(node, ast.ImportFrom):
            for a in node.names:
                if a.name != "*":
                    out.setdefault(a.asname or a.name, node.module or "")
        elif isinstance(node, (ast.ClassDef, ast.FunctionDef)):
            out.setdefault(node.name, "")
    return out


def module_of(path):
    return path[: -len("/__init__.py")].replace("/", ".")


old_map = {p: bound(OLD, p) for p in inits(OLD)}
new_map = {p: bound(NEW, p) for p in inits(NEW)}
for name in NAMES:
    old_homes = sorted(module_of(p) for p, names in old_map.items() if name in names)
    new_homes = sorted(module_of(p) for p, names in new_map.items() if name in names)
    print(f"{name}: offered_before={old_homes} still_offered_after={new_homes}")
