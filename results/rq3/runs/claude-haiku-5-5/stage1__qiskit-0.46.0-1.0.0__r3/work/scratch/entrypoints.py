"""List importable entry points of names at a git tag (AST based, read-only).

usage: entrypoints.py <repo> <tag> NAME [NAME ...]
For each NAME prints the dotted modules that bind it: package __init__ re-exports
(from-imports) and the module that defines it (class/def/assignment at top level).
"""
import ast
import json
import subprocess
import sys


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


def module_of(path):
    parts = path[:-len(".py")].split("/")
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def main():
    repo, tag, names = sys.argv[1], sys.argv[2], sys.argv[3:]
    files = git(repo, "ls-tree", "-r", "--name-only", tag, "--", "qiskit").split()
    result = {n: {"reexported_by": [], "defined_in": []} for n in names}
    for path in files:
        if not path.endswith(".py"):
            continue
        try:
            tree = ast.parse(git(repo, "show", f"{tag}:{path}"))
        except (SyntaxError, subprocess.CalledProcessError, UnicodeDecodeError):
            continue
        mod = module_of(path)
        is_init = path.endswith("__init__.py")
        for node in tree.body:
            if isinstance(node, ast.ImportFrom) and is_init:
                for alias in node.names:
                    bound = alias.asname or alias.name
                    if bound in result:
                        result[bound]["reexported_by"].append(mod)
            elif isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.name in result:
                result[node.name]["defined_in"].append(mod)
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id in result:
                        result[target.id]["defined_in"].append(mod)
    print(json.dumps(result, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
