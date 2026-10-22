"""Signature snapshot of public qiskit API at two git tags (scratch, Stage 1 evidence).

usage: api_snapshot.py <library_repo> <old_tag> <new_tag> <out_dir>
Writes removed.txt, sigchanged.txt, added.txt (public names only).
"""
import ast
import json
import os
import subprocess
import sys

repo, old_tag, new_tag, out_dir = sys.argv[1:5]


def git(*args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


def py_files(tag):
    names = git("ls-tree", "-r", "--name-only", tag, "--", "qiskit").splitlines()
    return [n for n in names if n.endswith(".py") and "/test" not in n]


def sig(fn):
    a = fn.args
    parts = []
    pos = a.posonlyargs + a.args
    defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    for arg, d in zip(pos, defaults):
        parts.append(arg.arg + ("=" if d is not None else ""))
    if a.vararg:
        parts.append("*" + a.vararg.arg)
    elif a.kwonlyargs:
        parts.append("*")
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        parts.append(arg.arg + ("=" if d is not None else ""))
    if a.kwarg:
        parts.append("**" + a.kwarg.arg)
    return "(" + ",".join(parts) + ")"


def is_prop(fn):
    return any(isinstance(d, ast.Name) and d.id in ("property", "cached_property") for d in fn.decorator_list)


def snapshot(tag):
    table = {}
    for path in py_files(tag):
        try:
            tree = ast.parse(git("show", f"{tag}:{path}"))
        except SyntaxError:
            continue
        mod = path[:-3].replace("/", ".")
        if mod.endswith(".__init__"):
            mod = mod[: -len(".__init__")]
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
                table[f"{mod}.{node.name}"] = {"kind": "function", "sig": sig(node)}
            elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                bases = [ast.unparse(b) for b in node.bases]
                table[f"{mod}.{node.name}"] = {"kind": "class", "sig": "", "bases": bases}
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and (
                        item.name == "__init__" or not item.name.startswith("_")
                    ):
                        kind = "property" if is_prop(item) else "method"
                        table[f"{mod}.{node.name}#{item.name}"] = {"kind": kind, "sig": sig(item)}
    return table


old, new = snapshot(old_tag), snapshot(new_tag)
os.makedirs(out_dir, exist_ok=True)
removed = sorted(k for k in old if k not in new)
added = sorted(k for k in new if k not in old)
changed = sorted(k for k in old if k in new and (old[k]["sig"] != new[k]["sig"] or old[k]["kind"] != new[k]["kind"]))
def dump(name, keys, fn):
    with open(os.path.join(out_dir, name), "w") as f:
        for k in keys:
            f.write(fn(k) + "\n")
dump("removed.txt", removed, lambda k: f"{k}\t{old[k]['kind']}\t{old[k]['sig']}")
dump("added.txt", added, lambda k: f"{k}\t{new[k]['kind']}\t{new[k]['sig']}")
dump("sigchanged.txt", changed, lambda k: f"{k}\t{old[k]['kind']}->{new[k]['kind']}\t{old[k]['sig']} -> {new[k]['sig']}")
print(json.dumps({"old_public": len(old), "new_public": len(new), "removed": len(removed), "added": len(added), "changed": len(changed)}))
