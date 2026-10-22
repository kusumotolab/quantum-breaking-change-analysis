"""List @deprecated / @deprecated_parameter / @deprecated_class decorators with their fix text,
for every top-level or class-level def/class in the given git tag (ast only)."""
import ast
import subprocess
import sys

REPO, TAG = sys.argv[1], sys.argv[2]
files = subprocess.run(["git", "-C", REPO, "ls-tree", "-r", "--name-only", TAG],
                       capture_output=True, text=True, check=True).stdout.splitlines()
files = [f for f in files if f.endswith(".py") and "_test" not in f and "/examples/" not in f]
for path in files:
    try:
        src = subprocess.run(["git", "-C", REPO, "show", f"{TAG}:{path}"],
                             capture_output=True, text=True, check=True).stdout
        tree = ast.parse(src)
    except (SyntaxError, subprocess.CalledProcessError, UnicodeDecodeError):
        continue
    def walk(node, prefix):
        for child in getattr(node, "body", []):
            if isinstance(child, (ast.FunctionDef, ast.ClassDef)):
                for dec in child.decorator_list:
                    name = getattr(dec, "func", None)
                    dname = getattr(name, "id", None) or getattr(name, "attr", None)
                    if dname and dname.startswith("deprecated"):
                        kw = {k.arg: ast.unparse(k.value)[:90] for k in dec.keywords}
                        print(f"{path}:{child.lineno}\t{prefix}{child.name}\t{dname}\t{kw.get('deadline','')}\t{kw.get('fix','') or kw.get('parameter_desc','')}")
                if isinstance(child, ast.ClassDef):
                    walk(child, prefix + child.name + ".")
    walk(tree, "")
