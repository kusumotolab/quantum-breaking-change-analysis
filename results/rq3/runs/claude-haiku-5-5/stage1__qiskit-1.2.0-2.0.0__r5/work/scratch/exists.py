"""For each module:name, report whether the name is bound at module level at each tag.

Usage: exists.py REPO TAG[,TAG...] MODULE:NAME [MODULE:NAME ...]
A name counts as bound if the module's __init__ (or module file) binds it by import,
class/def or assignment. Star imports are reported as UNKNOWN.
"""
import ast
import subprocess
import sys

REPO, TAGS = sys.argv[1], sys.argv[2].split(",")
PAIRS = [a.split(":", 1) for a in sys.argv[3:]]


def source(tag, path):
    r = subprocess.run(["git", "-C", REPO, "show", f"{tag}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def bound(tag, mod, name):
    base = mod.replace(".", "/")
    for cand in (f"{base}/__init__.py", f"{base}.py"):
        src = source(tag, cand)
        if src is None:
            continue
        tree = ast.parse(src)
        stars = False
        for node in tree.body:
            if isinstance(node, ast.ImportFrom) and any(a.name == "*" for a in node.names):
                stars = True
            if isinstance(node, ast.ImportFrom):
                if any((a.asname or a.name) == name for a in node.names):
                    return "yes"
            elif isinstance(node, ast.Import):
                if any((a.asname or a.name).split(".")[0] == name for a in node.names):
                    return "yes"
            elif isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.name == name:
                return "yes"
            elif isinstance(node, ast.Assign):
                if any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
                    return "yes"
        return "UNKNOWN(star)" if stars else "no"
    return "no-module"


for mod, name in PAIRS:
    print(f"{mod}:{name}  " + "  ".join(f"{t}={bound(t, mod, name)}" for t in TAGS))
