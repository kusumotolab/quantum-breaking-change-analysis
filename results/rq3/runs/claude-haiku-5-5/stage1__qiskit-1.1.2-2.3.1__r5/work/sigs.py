"""Print the signature of a function or method at a git tag, parsed with ast.

usage: sigs.py LIBRARY_REPO TAG PATH [QUALNAME ...]
QUALNAME is a dotted name such as "transpile" or "Gate.control". Positions are
0-based and count the parameters a caller writes (self/cls excluded), matching
the locator's omits@P convention. Nothing from the library is executed.
"""
import ast
import subprocess
import sys


def load(repo, tag, path):
    out = subprocess.run(
        ["git", "-C", repo, "show", f"{tag}:{path}"],
        capture_output=True, text=True,
    )
    if out.returncode != 0:
        return None
    return out.stdout


def find(tree, qual):
    parts = qual.split(".")
    scope = tree.body
    node = None
    for i, name in enumerate(parts):
        node = None
        for n in scope:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == name:
                node = n
                break
        if node is None:
            return None
        scope = node.body
    return node if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) else None


def describe(fn, is_method):
    a = fn.args
    pos = list(a.posonlyargs) + list(a.args)
    defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    if is_method and pos and pos[0].arg in ("self", "cls"):
        pos, defaults = pos[1:], defaults[1:]
    rows = []
    for i, (arg, d) in enumerate(zip(pos, defaults)):
        rows.append(f"  P{i:<2} {arg.arg}" + ("" if d is None else f" = {ast.unparse(d)}"))
    if a.vararg:
        rows.append(f"  *{a.vararg.arg}")
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        rows.append(f"  KW {arg.arg}" + ("" if d is None else f" = {ast.unparse(d)}"))
    if a.kwarg:
        rows.append(f"  **{a.kwarg.arg}")
    return "\n".join(rows)


def main():
    repo, tag, path, *quals = sys.argv[1:]
    src = load(repo, tag, path)
    if src is None:
        print(f"[{tag}] {path}: FILE MISSING")
        return
    tree = ast.parse(src)
    for q in quals or [""]:
        node = find(tree, q) if q else None
        if node is None:
            print(f"[{tag}] {path}::{q}: NOT FOUND")
            continue
        print(f"[{tag}] {path}::{q}")
        print(describe(node, is_method="." in q))


if __name__ == "__main__":
    main()
