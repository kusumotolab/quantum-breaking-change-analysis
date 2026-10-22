"""Signature-level diff of dimod's public API between two git tags, via ast only (no import)."""
import ast
import json
import subprocess
import sys

REPO, OLD, NEW = sys.argv[1], sys.argv[2], sys.argv[3]
OUT = sys.argv[4]


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, check=True).stdout


def modname(path):
    parts = path[:-3].split("/")
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def sig(fn):
    a = fn.args
    pos = a.posonlyargs + a.args
    defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    params = []
    for arg, d in zip(pos, defaults):
        params.append([arg.arg, "req" if d is None else "opt"])
    if a.vararg:
        params.append(["*" + a.vararg.arg, "var"])
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        params.append([arg.arg, "kwreq" if d is None else "kwopt"])
    if a.kwarg:
        params.append(["**" + a.kwarg.arg, "varkw"])
    decos = []
    for d in fn.decorator_list:
        decos.append(ast.unparse(d))
    return {"params": params, "defaults": [ast.unparse(d) if d is not None else None for d in defaults + list(a.kw_defaults)], "decorators": decos}


def bound_names(tree):
    """Names a module binds at top level (defs, classes, assignments, imports)."""
    out = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out[node.name] = {"kind": "function", "sig": sig(node)}
        elif isinstance(node, ast.ClassDef):
            methods = {}
            fields = []
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if item.name.startswith("__") and item.name not in ("__init__", "__call__"):
                        continue
                    methods[item.name] = sig(item)
                elif isinstance(item, ast.Assign):
                    for t in item.targets:
                        if isinstance(t, ast.Name):
                            fields.append(t.id)
                elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                    fields.append(item.target.id)
            out[node.name] = {"kind": "class", "bases": [ast.unparse(b) for b in node.bases], "methods": methods, "fields": fields}
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    out[t.id] = {"kind": "assign"}
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            out[node.target.id] = {"kind": "assign"}
        elif isinstance(node, ast.ImportFrom):
            for al in node.names:
                if al.name == "*":
                    out.setdefault("*imports*", []).append(("." * node.level) + (node.module or ""))
                else:
                    out[al.asname or al.name] = {"kind": "import", "from": ("." * node.level) + (node.module or ""), "name": al.name}
        elif isinstance(node, ast.Import):
            for al in node.names:
                out[(al.asname or al.name).split(".")[0]] = {"kind": "import", "from": al.name}
    return out


def load(tag):
    mods = {}
    files = [p for p in git(  "ls-tree", "-r", "--name-only", tag, "--", "dimod").decode().split("\n") if p.endswith(".py")]
    for p in files:
        src = git("show", f"{tag}:{p}").decode("utf-8", "replace")
        try:
            tree = ast.parse(src)
        except SyntaxError as e:
            mods[modname(p)] = {"_error": str(e)}
            continue
        mods[modname(p)] = {"_file": p, "names": bound_names(tree)}
    return mods


old, new = load(OLD), load(NEW)
report = {"removed_modules": [], "removed_bindings": [], "changed_signatures": [], "changed_classes": [], "added_modules": []}
for m in sorted(old):
    if m not in new:
        report["removed_modules"].append({"module": m, "file": old[m].get("_file")})
        continue
    on, nn = old[m].get("names", {}), new[m].get("names", {})
    for name, info in on.items():
        if name == "*imports*" or name.startswith("__"):
            continue
        if name not in nn:
            report["removed_bindings"].append({"module": m, "name": name, "kind": info["kind"]})
            continue
        ninfo = nn[name]
        if info["kind"] == "function" and ninfo.get("kind") == "function":
            if info["sig"] != ninfo["sig"]:
                report["changed_signatures"].append({"module": m, "name": name, "old": info["sig"], "new": ninfo["sig"]})
        elif info["kind"] == "class" and ninfo.get("kind") == "class":
            for meth, msig in info["methods"].items():
                if meth not in ninfo["methods"]:
                    report["changed_classes"].append({"module": m, "class": name, "removed_method": meth})
                elif msig != ninfo["methods"][meth]:
                    report["changed_classes"].append({"module": m, "class": name, "changed_method": meth, "old": msig, "new": ninfo["methods"][meth]})
            for f in info["fields"]:
                if f not in ninfo["fields"] and f not in ninfo["methods"]:
                    report["changed_classes"].append({"module": m, "class": name, "removed_field": f})
            if info["bases"] != ninfo["bases"]:
                report["changed_classes"].append({"module": m, "class": name, "old_bases": info["bases"], "new_bases": ninfo["bases"]})
        elif info["kind"] != ninfo.get("kind"):
            report["changed_signatures"].append({"module": m, "name": name, "kind_old": info["kind"], "kind_new": ninfo.get("kind")})
for m in sorted(new):
    if m not in old:
        report["added_modules"].append(m)
json.dump(report, open(OUT, "w"), indent=1, sort_keys=True)
print("removed_modules", len(report["removed_modules"]), "removed_bindings", len(report["removed_bindings"]), "changed_signatures", len(report["changed_signatures"]), "changed_classes", len(report["changed_classes"]))
