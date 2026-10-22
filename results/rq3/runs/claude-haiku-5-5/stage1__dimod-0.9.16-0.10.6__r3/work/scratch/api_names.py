"""Static public-name inventory per file at a git tag (ast only, nothing imported)."""
import ast
import json
import subprocess
import sys

REPO, OLD, NEW = sys.argv[1], sys.argv[2], sys.argv[3]


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True, check=True).stdout


def files(tag):
    out = git("ls-tree", "-r", "--name-only", tag, "--", "dimod")
    return sorted(p for p in out.splitlines() if p.endswith(".py"))


def inventory(tag):
    inv = {}
    for path in files(tag):
        try:
            tree = ast.parse(git("show", f"{tag}:{path}"))
        except SyntaxError:
            continue
        names = set()
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if not node.name.startswith("_"):
                    names.add(node.name)
                if isinstance(node, ast.ClassDef):
                    for sub in node.body:
                        if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)) and not sub.name.startswith("_"):
                            names.add(f"{node.name}.{sub.name}")
            elif isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name) and not t.id.startswith("_") and t.id.isupper() is False:
                        names.add(t.id)
        inv[path] = sorted(names)
    return inv


old, new = inventory(OLD), inventory(NEW)
report = {}
for path in sorted(set(old) & set(new)):
    gone = sorted(set(old[path]) - set(new[path]))
    if gone:
        report[path] = gone
moved = {}
for path in sorted(set(old) - set(new)):
    moved[path] = old[path]
json.dump({"removed_in_surviving_files": report, "files_gone": moved}, sys.stdout, indent=1)
