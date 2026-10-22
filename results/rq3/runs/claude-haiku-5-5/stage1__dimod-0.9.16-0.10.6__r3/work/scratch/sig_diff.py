"""Compare public function/method signatures between two git tags (ast only)."""
import ast
import json
import subprocess
import sys

REPO, OLD, NEW = sys.argv[1], sys.argv[2], sys.argv[3]


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True, check=True).stdout


def sigs(tag):
    out = {}
    paths = [p for p in git("ls-tree", "-r", "--name-only", tag, "--", "dimod").splitlines() if p.endswith(".py")]
    for path in paths:
        try:
            tree = ast.parse(git("show", f"{tag}:{path}"))
        except SyntaxError:
            continue
        def visit(body, prefix):
            for node in body:
                if isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                    visit(node.body, f"{prefix}{node.name}.")
                elif isinstance(node, (ast.FunctionDef,)) and not node.name.startswith("_") or (
                        isinstance(node, ast.FunctionDef) and node.name == "__init__"):
                    a = node.args
                    pos = a.posonlyargs + a.args
                    defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
                    params = []
                    for arg, d in zip(pos, defaults):
                        params.append((arg.arg, None if d is None else ast.unparse(d)))
                    kwonly = []
                    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
                        kwonly.append((arg.arg, None if d is None else ast.unparse(d)))
                    key = f"{path}:{prefix}{node.name}"
                    out[key] = {"pos": params, "varargs": a.vararg is not None,
                                "varkw": a.kwarg is not None, "kwonly": kwonly}
        visit(tree.body, "")
    return out


old, new = sigs(OLD), sigs(NEW)
changes = []
for key in sorted(set(old) & set(new)):
    o, n = old[key], new[key]
    if o == n:
        continue
    changes.append({"name": key, "old": o, "new": n})
gone = sorted(set(old) - set(new))
json.dump({"changed": changes, "gone": gone}, sys.stdout, indent=1)
