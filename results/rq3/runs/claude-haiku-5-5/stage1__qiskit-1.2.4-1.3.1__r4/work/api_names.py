"""Compare public top-level names and public class methods per module between two git tags.

Usage: api_names.py LIBRARY_REPO OLD_TAG NEW_TAG PACKAGE_ROOT
Reads only git objects (git show / ls-tree); never imports the library.
"""
import ast
import subprocess
import sys


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True).stdout


def module_names(repo, tag, root):
    files = git(repo, "ls-tree", "-r", "--name-only", tag, "--", root).decode().split()
    out = {}
    for path in files:
        if not path.endswith(".py"):
            continue
        try:
            tree = ast.parse(git(repo, "show", f"{tag}:{path}"), filename=path)
        except SyntaxError:
            continue
        names = set()
        methods = set()

        def visit(body, prefix=""):
            for node in body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    if not node.name.startswith("_"):
                        names.add(node.name)
                    if isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                        for sub in node.body:
                            if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)) and not sub.name.startswith("_"):
                                methods.add(f"{node.name}.{sub.name}")
                elif isinstance(node, ast.Assign):
                    for t in node.targets:
                        if isinstance(t, ast.Name) and not t.id.startswith("_"):
                            names.add(t.id)
                elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                    if not node.target.id.startswith("_"):
                        names.add(node.target.id)
                elif isinstance(node, ast.ImportFrom):
                    for a in node.names:
                        n = a.asname or a.name
                        if n != "*" and not n.startswith("_"):
                            names.add(n)
                elif isinstance(node, ast.Import):
                    for a in node.names:
                        n = (a.asname or a.name).split(".")[0]
                        if not n.startswith("_"):
                            names.add(n)
                elif isinstance(node, (ast.If, ast.Try)):
                    for field in ("body", "orelse", "finalbody"):
                        visit(getattr(node, field, []) or [])
                    for h in getattr(node, "handlers", []) or []:
                        visit(h.body)
        visit(tree.body)
        out[path] = (names, methods)
    return out


def main():
    repo, old, new, root = sys.argv[1:5]
    a = module_names(repo, old, root)
    b = module_names(repo, new, root)
    print(f"# modules at {old}: {len(a)}  at {new}: {len(b)}")
    print("## modules removed")
    for p in sorted(set(a) - set(b)):
        print(p)
    print("## modules added")
    for p in sorted(set(b) - set(a)):
        print(p)
    print("## names removed (module:name) for modules present at both tags")
    for p in sorted(set(a) & set(b)):
        for n in sorted(a[p][0] - b[p][0]):
            print(f"{p}:{n}")
    print("## methods removed (module:Class.method)")
    for p in sorted(set(a) & set(b)):
        for m in sorted(a[p][1] - b[p][1]):
            print(f"{p}:{m}")


if __name__ == "__main__":
    main()
