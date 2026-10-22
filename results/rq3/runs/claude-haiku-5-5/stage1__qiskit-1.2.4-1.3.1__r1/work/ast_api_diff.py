"""Signature-level diff of public Python API between two git tags (AST only, no imports).

Scratch evidence for Stage 1. Reads files via `git show`, never executes library code.
Usage: python -I ast_api_diff.py <library_repo> <old_tag> <new_tag> <out.json>
"""

import ast
import json
import subprocess
import sys


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", repo, *args], check=True, capture_output=True, text=True
    ).stdout


def module_name(path):
    parts = path[:-3].split("/")
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def is_public(name):
    return not name.startswith("_") or name == "__init__"


def sig_of(fn):
    a = fn.args
    params = []
    pos = a.posonlyargs + a.args
    defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    for arg, d in zip(pos, defaults):
        params.append(
            {"name": arg.arg, "kind": "positional", "default": None if d is None else ast.unparse(d)}
        )
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        params.append(
            {"name": arg.arg, "kind": "keyword_only", "default": None if d is None else ast.unparse(d)}
        )
    return {
        "params": params,
        "vararg": a.vararg.arg if a.vararg else None,
        "kwarg": a.kwarg.arg if a.kwarg else None,
    }


def extract(repo, tag):
    api = {}
    files = git(repo, "ls-tree", "-r", "--name-only", tag, "--", "qiskit").splitlines()
    for path in files:
        if not path.endswith(".py"):
            continue
        mod = module_name(path)
        if any(not is_public(p) for p in mod.split(".")[1:]):
            continue
        try:
            tree = ast.parse(git(repo, "show", f"{tag}:{path}"))
        except SyntaxError:
            api.setdefault("__unparsed__", []).append(path)
            continue
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and is_public(node.name):
                api[f"{mod}.{node.name}"] = {"kind": "function", "file": path, **sig_of(node)}
            elif isinstance(node, ast.ClassDef) and is_public(node.name):
                key = f"{mod}.{node.name}"
                api[key] = {
                    "kind": "class",
                    "file": path,
                    "bases": [ast.unparse(b) for b in node.bases],
                    "methods": {},
                }
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and is_public(item.name):
                        decorators = [ast.unparse(d) for d in item.decorator_list]
                        api[key]["methods"][item.name] = {"decorators": decorators, **sig_of(item)}
                    elif isinstance(item, ast.Assign):
                        for t in item.targets:
                            if isinstance(t, ast.Name) and is_public(t.id):
                                api[key]["methods"][t.id] = {"decorators": ["<class attr>"]}
            elif isinstance(node, ast.Assign):
                # module-level re-bindings, e.g. `name = other` or `from x import y` handled below
                pass
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    bound = alias.asname or alias.name
                    if is_public(bound):
                        api.setdefault(f"{mod}.{bound}", {"kind": "import", "file": path,
                                                          "source": f"{node.module}.{alias.name}"})
    return api


def diff(old, new):
    out = {"removed": [], "added_names": [], "changed": []}
    for key, o in old.items():
        if key == "__unparsed__":
            continue
        if key not in new:
            out["removed"].append({"name": key, "kind": o["kind"], "file": o.get("file")})
            continue
        n = new[key]
        if o["kind"] != n["kind"]:
            out["changed"].append({"name": key, "what": "kind", "old": o["kind"], "new": n["kind"]})
            continue
        if o["kind"] == "function":
            out["changed"].extend(compare_sig(key, o, n))
        elif o["kind"] == "class":
            if o["bases"] != n["bases"]:
                out["changed"].append({"name": key, "what": "bases", "old": o["bases"], "new": n["bases"]})
            for m, mo in o["methods"].items():
                if m not in n["methods"]:
                    out["removed"].append({"name": f"{key}#{m}", "kind": "method", "file": o.get("file")})
                elif "params" in mo:
                    out["changed"].extend(compare_sig(f"{key}#{m}", mo, n["methods"][m]))
    for key in new:
        if key not in old and key != "__unparsed__":
            out["added_names"].append(key)
    return out


def compare_sig(name, o, n):
    res = []
    op = {p["name"]: p for p in o["params"]}
    np_ = {p["name"]: p for p in n["params"]}
    for p in o["params"]:
        if p["name"] not in np_:
            res.append({"name": name, "what": "param_removed", "param": p["name"],
                        "old_default": p["default"]})
    for p in n["params"]:
        if p["name"] not in op:
            res.append({"name": name, "what": "param_added", "param": p["name"],
                        "new_default": p["default"]})
        else:
            od, nd = op[p["name"]]["default"], p["default"]
            if od != nd:
                res.append({"name": name, "what": "default_changed", "param": p["name"],
                            "old_default": od, "new_default": nd})
    old_order = [p["name"] for p in o["params"] if p["name"] in np_]
    new_order = [p["name"] for p in n["params"] if p["name"] in op]
    if old_order != new_order:
        res.append({"name": name, "what": "param_order", "old": old_order, "new": new_order})
    if o["vararg"] and not n["vararg"]:
        res.append({"name": name, "what": "vararg_removed"})
    if o["kwarg"] and not n["kwarg"]:
        res.append({"name": name, "what": "kwarg_removed"})
    return res


if __name__ == "__main__":
    repo, old_tag, new_tag, out_path = sys.argv[1:5]
    old_api = extract(repo, old_tag)
    new_api = extract(repo, new_tag)
    result = diff(old_api, new_api)
    result["meta"] = {"old": old_tag, "new": new_tag,
                      "old_public_names": len(old_api), "new_public_names": len(new_api)}
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
    print(json.dumps(result["meta"]))
    print("removed:", len(result["removed"]), "changed:", len(result["changed"]))
