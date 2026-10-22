"""Compare public Python API of qiskit between two git tags (AST only, no imports)."""
import ast
import json
import subprocess
import sys

REPO, OLD, NEW, OUT = sys.argv[1:5]


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True, check=True).stdout


def is_public_path(path):
    parts = path[:-3].split("/")
    return not any(p.startswith("_") and p != "__init__" for p in parts[1:])


def sig(fn):
    a = fn.args
    pos = a.posonlyargs + a.args
    defaults = [None] * (len(pos) - len(a.defaults)) + [ast.unparse(d) for d in a.defaults]
    return {
        "pos": [x.arg for x in pos],
        "defaults": dict(zip([x.arg for x in pos], defaults)),
        "vararg": a.vararg.arg if a.vararg else None,
        "kwonly": {x.arg: (ast.unparse(d) if d is not None else None) for x, d in zip(a.kwonlyargs, a.kw_defaults)},
        "kwarg": a.kwarg.arg if a.kwarg else None,
    }


def parse_module(src):
    tree = ast.parse(src)
    mod = {"bound": {}, "star": False, "getattr": False, "funcs": {}, "classes": {}}
    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            for al in node.names:
                if al.name == "*":
                    mod["star"] = True
                else:
                    mod["bound"][al.asname or al.name] = "import"
        elif isinstance(node, ast.Import):
            for al in node.names:
                mod["bound"][(al.asname or al.name).split(".")[0]] = "import"
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name == "__getattr__":
                mod["getattr"] = True
            mod["bound"][node.name] = "func"
            mod["funcs"][node.name] = sig(node)
        elif isinstance(node, ast.ClassDef):
            mod["bound"][node.name] = "class"
            methods, fields = {}, []
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    decos = [ast.unparse(d) for d in item.decorator_list]
                    if "property" in decos or any(d.endswith((".setter", ".getter", ".deleter")) for d in decos):
                        fields.append(item.name)
                    else:
                        methods[item.name] = {"sig": sig(item), "static": any("staticmethod" in d for d in decos)}
                elif isinstance(item, ast.Assign):
                    for t in item.targets:
                        if isinstance(t, ast.Name):
                            fields.append(t.id)
                elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                    fields.append(item.target.id)
            mod["classes"][node.name] = {
                "bases": [ast.unparse(b) for b in node.bases],
                "methods": methods,
                "fields": sorted(set(fields)),
            }
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in targets:
                if isinstance(t, ast.Name):
                    mod["bound"].setdefault(t.id, "var")
    return mod


def load(tag):
    out = {}
    for path in git("ls-tree", "-r", "--name-only", tag, "--", "qiskit").splitlines():
        if not path.endswith(".py") or not is_public_path(path):
            continue
        if "/tests/" in path or "/test/" in path:
            continue
        mod_name = path[:-3].replace("/", ".")
        mod_name = mod_name[: -len(".__init__")] if mod_name.endswith(".__init__") else mod_name
        try:
            out[mod_name] = parse_module(git("show", f"{tag}:{path}"))
        except SyntaxError as exc:
            out[mod_name] = {"error": str(exc)}
    return out


old, new = load(OLD), load(NEW)
report = {"removed_names": [], "removed_modules": [], "sig_changes": [], "class_base_changes": [], "field_or_method_removed": []}

for m, om in sorted(old.items()):
    if "error" in om:
        continue
    if m not in new:
        report["removed_modules"].append(m)
        continue
    nm = new[m]
    if "error" in nm:
        continue
    for name, kind in sorted(om["bound"].items()):
        if name.startswith("_") or name in nm["bound"]:
            continue
        report["removed_names"].append({"module": m, "name": name, "kind": kind, "new_module_star_or_getattr": nm["star"] or nm["getattr"]})
    for name, osig in sorted(om["funcs"].items()):
        if name.startswith("_") or name not in nm["funcs"]:
            continue
        if osig != nm["funcs"][name]:
            report["sig_changes"].append({"module": m, "name": name, "old": osig, "new": nm["funcs"][name]})
    for cname, oc in sorted(om["classes"].items()):
        if cname.startswith("_") or cname not in nm["classes"]:
            continue
        nc = nm["classes"][cname]
        if oc["bases"] != nc["bases"]:
            report["class_base_changes"].append({"module": m, "class": cname, "old": oc["bases"], "new": nc["bases"]})
        for f in oc["fields"]:
            if not f.startswith("_") and f not in nc["fields"] and f not in nc["methods"]:
                report["field_or_method_removed"].append({"module": m, "class": cname, "field": f})
        for meth, oinfo in sorted(oc["methods"].items()):
            if meth != "__init__" and meth.startswith("_"):
                continue
            if meth not in nc["methods"]:
                if meth not in nc["fields"]:
                    report["field_or_method_removed"].append({"module": m, "class": cname, "method": meth})
                continue
            if oinfo["sig"] != nc["methods"][meth]["sig"]:
                report["sig_changes"].append({"module": m, "class": cname, "method": meth, "old": oinfo["sig"], "new": nc["methods"][meth]["sig"]})

json.dump(report, open(OUT, "w"), indent=1, sort_keys=True)
print({k: len(v) for k, v in report.items()})
