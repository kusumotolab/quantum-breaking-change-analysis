#!/usr/bin/env python3
"""Signature-level API diff of a package between two git tags, from source only.

Reads the tags with `git archive` and parses them with `ast`; nothing is imported
or executed. Public names are followed through `from X import ...` and
`from X import *` re-exports, so a name is reported where a client can import it.

    ast_api_diff.py --repo LIB --old TAG --new TAG --package pennylane --out DIR
"""
import argparse
import ast
import io
import json
import subprocess
import tarfile
from pathlib import Path


def read_tree(repo, tag, package):
    data = subprocess.run(["git", "-C", repo, "archive", tag, package],
                          check=True, capture_output=True).stdout
    tar = tarfile.open(fileobj=io.BytesIO(data))
    files = {}
    for member in tar.getmembers():
        parts = Path(member.name).parts
        if not member.isfile() or not member.name.endswith(".py"):
            continue
        if any(p in ("tests", "test") for p in parts):
            continue
        files[member.name] = tar.extractfile(member).read().decode("utf-8", "replace")
    return files


def module_name(path):
    parts = list(Path(path).with_suffix("").parts)
    is_pkg = parts[-1] == "__init__"
    if is_pkg:
        parts = parts[:-1]
    return ".".join(parts), is_pkg


def sig_of(args):
    """Parameter list as [name, kind, default_text|None]; kind is pos/vararg/kw/varkw."""
    out = []
    positional = list(args.posonlyargs) + list(args.args)
    defaults = [None] * (len(positional) - len(args.defaults)) + [ast.unparse(d) for d in args.defaults]
    for a, d in zip(positional, defaults):
        out.append([a.arg, "pos", d])
    if args.vararg:
        out.append([args.vararg.arg, "vararg", None])
    for a, d in zip(args.kwonlyargs, args.kw_defaults):
        out.append([a.arg, "kw", ast.unparse(d) if d is not None else None])
    if args.kwarg:
        out.append([args.kwarg.arg, "varkw", None])
    return out


def func_entry(node):
    decorators = [ast.unparse(d) for d in node.decorator_list]
    return {"kind": "function", "sig": sig_of(node.args), "decorators": decorators}


def class_entry(node):
    methods = {}
    attrs = {}
    for stmt in node.body:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
            methods[stmt.name] = func_entry(stmt)
        elif isinstance(stmt, ast.Assign):
            for t in stmt.targets:
                if isinstance(t, ast.Name):
                    attrs[t.id] = None
        elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
            attrs[stmt.target.id] = ast.unparse(stmt.annotation)
    return {"kind": "class", "bases": [ast.unparse(b) for b in node.bases],
            "methods": methods, "attrs": attrs}


def parse_module(name, is_pkg, source):
    """Top-level bindings of one module: defs, imports, star imports, __all__."""
    tree = ast.parse(source)
    package = name if is_pkg else name.rpartition(".")[0]
    defs, imports, stars, all_names = {}, {}, [], None
    for stmt in tree.body:
        if isinstance(stmt, ast.FunctionDef):
            defs[stmt.name] = func_entry(stmt)
        elif isinstance(stmt, ast.ClassDef):
            defs[stmt.name] = class_entry(stmt)
        elif isinstance(stmt, ast.Import):
            for alias in stmt.names:
                bound = alias.asname or alias.name.split(".")[0]
                imports[bound] = {"module": alias.name if alias.asname else bound, "attr": None}
        elif isinstance(stmt, ast.ImportFrom):
            if stmt.level:
                base_parts = package.split(".")
                base_parts = base_parts[: len(base_parts) - (stmt.level - 1)]
                base = ".".join(base_parts + ([stmt.module] if stmt.module else []))
            else:
                base = stmt.module
            for alias in stmt.names:
                if alias.name == "*":
                    stars.append(base)
                else:
                    imports[alias.asname or alias.name] = {"module": base, "attr": alias.name}
        elif isinstance(stmt, ast.Assign):
            for t in stmt.targets:
                if isinstance(t, ast.Name) and t.id == "__all__" and isinstance(stmt.value, (ast.List, ast.Tuple)):
                    all_names = [e.value for e in stmt.value.elts if isinstance(e, ast.Constant)]
                elif isinstance(t, ast.Name):
                    defs.setdefault(t.id, {"kind": "value", "text": ast.unparse(stmt.value)[:60]})
        elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
            defs.setdefault(stmt.target.id, {"kind": "value", "text": None})
    return {"defs": defs, "imports": imports, "stars": stars, "all": all_names, "is_pkg": is_pkg}


class Snapshot:
    def __init__(self, files):
        self.modules = {}
        for path, source in files.items():
            name, is_pkg = module_name(path)
            self.modules[name] = parse_module(name, is_pkg, source)
        self._cache = {}

    def has_module(self, name):
        return name in self.modules

    def resolve(self, module, attr, depth=0):
        """Final definition of `module.attr`: {'fqn', 'entry'} or None."""
        if depth > 12:
            return None
        key = (module, attr)
        if key in self._cache:
            return self._cache[key]
        self._cache[key] = None
        found = None
        mod = self.modules.get(module)
        if mod is not None:
            if attr in mod["defs"]:
                found = {"fqn": f"{module}.{attr}", "entry": mod["defs"][attr]}
            elif attr in mod["imports"]:
                imp = mod["imports"][attr]
                if imp["attr"] is None:
                    found = {"fqn": imp["module"], "entry": {"kind": "module"}}
                else:
                    found = self.resolve(imp["module"], imp["attr"], depth + 1)
                    if found is None and f"{imp['module']}.{imp['attr']}" in self.modules:
                        found = {"fqn": f"{imp['module']}.{imp['attr']}", "entry": {"kind": "module"}}
            else:
                for star in mod["stars"]:
                    if star in self.modules:
                        star_names = self.public_names(star, depth + 1)
                        if attr in star_names:
                            found = self.resolve(star, attr, depth + 1)
                            break
        elif f"{module}.{attr}" in self.modules:
            found = {"fqn": f"{module}.{attr}", "entry": {"kind": "module"}}
        self._cache[key] = found
        return found

    def public_names(self, module, depth=0):
        """Names a `from module import *` (or attribute access) can reach."""
        mod = self.modules.get(module)
        if mod is None:
            return set()
        if mod["all"] is not None:
            return set(mod["all"])
        names = {n for n in list(mod["defs"]) + list(mod["imports"]) if not n.startswith("_")}
        if depth < 12:
            for star in mod["stars"]:
                if star in self.modules:
                    names |= self.public_names(star, depth + 1)
        return names

    def exports(self, module):
        """{public name: resolved entry} for one module (submodules excluded)."""
        out = {}
        for name in sorted(self.public_names(module)):
            res = self.resolve(module, name)
            if res is not None:
                out[name] = res
        return out


def public_module(name):
    return not any(p.startswith("_") for p in name.split("."))


def diff(old, new):
    report = {"modules_removed": [], "modules_added": [], "names_removed": [],
              "names_moved": [], "signature_changed": [], "class_changed": [], "kind_changed": []}
    old_mods = {m for m in old.modules if public_module(m)}
    new_mods = {m for m in new.modules if public_module(m)}
    report["modules_removed"] = sorted(old_mods - new_mods)
    report["modules_added"] = sorted(new_mods - old_mods)
    for module in sorted(old_mods & new_mods):
        oe, ne = old.exports(module), new.exports(module)
        for name, res in oe.items():
            if name not in ne:
                report["names_removed"].append({"module": module, "name": name, "was": res["fqn"]})
                continue
            nres = ne[name]
            if nres["fqn"] != res["fqn"]:
                report["names_moved"].append({"module": module, "name": name,
                                              "was": res["fqn"], "now": nres["fqn"]})
            oent, nent = res["entry"], nres["entry"]
            if oent["kind"] != nent["kind"]:
                report["kind_changed"].append({"module": module, "name": name,
                                               "was": oent["kind"], "now": nent["kind"]})
                if oent["kind"] == "function" and nent["kind"] == "class":
                    init = nent["methods"].get("__init__")
                    report.setdefault("function_to_class_sig", []).append(
                        {"module": module, "name": name, "was": oent["sig"],
                         "now": init["sig"] if init else None})
                continue
            if oent["kind"] == "function" and oent["sig"] != nent["sig"]:
                report["signature_changed"].append({"module": module, "name": name,
                                                    "was": oent["sig"], "now": nent["sig"]})
            if oent["kind"] == "class":
                if oent["bases"] != nent["bases"]:
                    report["class_changed"].append({"module": module, "name": name, "what": "bases",
                                                    "was": oent["bases"], "now": nent["bases"]})
                for m, mentry in oent["methods"].items():
                    if m.startswith("_") and m != "__init__":
                        continue
                    if m not in nent["methods"]:
                        report["class_changed"].append({"module": module, "name": name,
                                                        "what": f"method removed: {m}"})
                    elif mentry["sig"] != nent["methods"][m]["sig"]:
                        report["class_changed"].append({"module": module, "name": name,
                                                        "what": f"method signature: {m}",
                                                        "was": mentry["sig"],
                                                        "now": nent["methods"][m]["sig"]})
                for a in oent["attrs"]:
                    if not a.startswith("_") and a not in nent["attrs"] and a not in nent["methods"]:
                        report["class_changed"].append({"module": module, "name": name,
                                                        "what": f"attribute removed: {a}"})
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--package", default="pennylane")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    old = Snapshot(read_tree(args.repo, args.old, args.package))
    new = Snapshot(read_tree(args.repo, args.new, args.package))
    report = diff(old, new)
    Path(args.out).write_text(json.dumps(report, indent=1, default=str))
    for key in ("modules_removed", "modules_added", "names_removed", "names_moved",
                "signature_changed", "class_changed", "kind_changed"):
        print(f"{key}: {len(report[key])}")


if __name__ == "__main__":
    main()
