"""Static (AST-only, no import) public-surface extractor for a Python package tree.

usage: api_surface.py <root_containing_qiskit_dir> <out.json>

Records, per module, the public names it binds at top level (defs, classes,
assignments, and imports, with relative imports resolved), and for every public
function/class the parameter list (name, kind, has_default, positional index) and
for classes the bases and public methods with their signatures.
"""
import ast
import json
import os
import sys

root, out_path = sys.argv[1], sys.argv[2]
pkg_root = os.path.join(root, "qiskit")


def module_name(path):
    rel = os.path.relpath(path, root)[:-3].replace(os.sep, ".")
    if rel.endswith(".__init__"):
        rel = rel[: -len(".__init__")]
    return rel


def resolve_relative(modname, is_pkg, level, target):
    parts = modname.split(".")
    base = parts if is_pkg else parts[:-1]
    if level > 1:
        base = base[: len(base) - (level - 1)]
    if target:
        return ".".join(base + target.split("."))
    return ".".join(base)


def params_of(args, drop_first=False):
    pos = list(args.posonlyargs) + list(args.args)
    defaults = [None] * (len(pos) - len(args.defaults)) + list(args.defaults)
    if drop_first and pos:
        pos = pos[1:]
        defaults = defaults[1:]
    out = []
    for i, (a, d) in enumerate(zip(pos, defaults)):
        out.append({"name": a.arg, "kind": "positional", "index": i,
                    "has_default": d is not None,
                    "default": ast.unparse(d) if d is not None else None})
    if args.vararg:
        out.append({"name": args.vararg.arg, "kind": "var_positional"})
    for a, d in zip(args.kwonlyargs, args.kw_defaults):
        out.append({"name": a.arg, "kind": "keyword_only", "has_default": d is not None,
                    "default": ast.unparse(d) if d is not None else None})
    if args.kwarg:
        out.append({"name": args.kwarg.arg, "kind": "var_keyword"})
    return out


def func_info(node, drop_first=False):
    decos = [ast.unparse(d) for d in node.decorator_list]
    return {"params": params_of(node.args, drop_first), "decorators": decos,
            "lineno": node.lineno}


def scan(path):
    modname = module_name(path)
    is_pkg = path.endswith("__init__.py")
    with open(path, encoding="utf-8", errors="replace") as fh:
        try:
            tree = ast.parse(fh.read(), filename=path)
        except SyntaxError as exc:  # keep going; record the failure
            return modname, {"syntax_error": str(exc)}
    names = {}     # public top-level name -> {"kind", "origin"}
    getattr_defined = False
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            if node.name == "__getattr__":
                getattr_defined = True
            if not node.name.startswith("_"):
                names[node.name] = {"kind": "function", "origin": modname,
                                    **func_info(node)}
        elif isinstance(node, ast.ClassDef):
            if node.name.startswith("_"):
                continue
            methods = {}
            attrs = []
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and not (
                        item.name.startswith("_") and item.name not in ("__init__", "__call__")):
                    if item.name == "__init__" or not item.name.startswith("_"):
                        is_static = any(ast.unparse(d) == "staticmethod" for d in item.decorator_list)
                        is_cls = any(ast.unparse(d) == "classmethod" for d in item.decorator_list)
                        methods[item.name] = func_info(item, drop_first=not is_static)
                        methods[item.name]["static"] = is_static
                        methods[item.name]["classmethod"] = is_cls
                elif isinstance(item, ast.Assign):
                    for t in item.targets:
                        if isinstance(t, ast.Name) and not t.id.startswith("_"):
                            attrs.append(t.id)
                elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                    if not item.target.id.startswith("_"):
                        attrs.append(item.target.id)
            names[node.name] = {"kind": "class", "origin": modname,
                                "bases": [ast.unparse(b) for b in node.bases],
                                "methods": methods, "attrs": sorted(set(attrs))}
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in targets:
                if isinstance(t, ast.Name) and not t.id.startswith("_"):
                    names.setdefault(t.id, {"kind": "assign", "origin": modname})
        elif isinstance(node, ast.ImportFrom):
            src = resolve_relative(modname, is_pkg, node.level, node.module) if node.level \
                else (node.module or "")
            for alias in node.names:
                bound = alias.asname or alias.name
                if bound == "*":
                    names.setdefault("*", {"kind": "star", "origin": src})
                    continue
                if bound.startswith("_"):
                    continue
                names[bound] = {"kind": "import", "origin": src, "orig_name": alias.name}
        elif isinstance(node, ast.Import):
            for alias in node.names:
                bound = alias.asname or alias.name.split(".")[0]
                if not bound.startswith("_"):
                    names[bound] = {"kind": "import", "origin": alias.name, "orig_name": None}
    return modname, {"names": names, "module_getattr": getattr_defined}


result = {}
for dirpath, _dirs, files in os.walk(pkg_root):
    for f in files:
        if f.endswith(".py"):
            p = os.path.join(dirpath, f)
            m, info = scan(p)
            result[m] = info

with open(out_path, "w", encoding="utf-8") as fh:
    json.dump(result, fh, indent=1, sort_keys=True)
print(f"{len(result)} modules -> {out_path}")
