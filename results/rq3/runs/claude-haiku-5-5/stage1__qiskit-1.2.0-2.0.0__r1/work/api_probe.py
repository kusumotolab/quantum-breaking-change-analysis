"""Static probe of a library's public API at two git tags (no import, no execution).

Resolves a fully qualified name by walking the package files at a tag with ast,
following `from .x import Y` re-exports, and reports whether a symbol or a class
member exists and the signature of a function / class constructor.
"""
import ast
import json
import subprocess
import sys

LIB = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/stage1__qiskit-1.2.0-2.0.0__r1/library"
ROOT = "qiskit"

_files = {}
_src = {}


def _run(args):
    return subprocess.run(["git", "-C", LIB] + args, capture_output=True, check=False)


def files(tag):
    if tag not in _files:
        out = _run(["ls-tree", "-r", "--name-only", tag, ROOT]).stdout.decode()
        _files[tag] = set(out.split())
    return _files[tag]


def source(tag, path):
    key = (tag, path)
    if key not in _src:
        r = _run(["show", f"{tag}:{path}"])
        _src[key] = r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None
    return _src[key]


def is_pkg_dir(tag, parts):
    prefix = "/".join(parts) + "/"
    return any(f.startswith(prefix) for f in files(tag))


def module_file(tag, parts):
    """Return the path of the module `parts` (package or file) at tag, or None."""
    base = "/".join(parts)
    if f"{base}.py" in files(tag):
        return f"{base}.py"
    if f"{base}/__init__.py" in files(tag):
        return f"{base}/__init__.py"
    return None


def _sig(fn):
    a = fn.args
    pos = a.posonlyargs + a.args
    defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    out = []
    for arg, d in zip(pos, defaults):
        out.append([arg.arg, ast.unparse(d) if d is not None else None])
    if a.vararg:
        out.append(["*" + a.vararg.arg, None])
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        out.append([arg.arg, ast.unparse(d) if d is not None else None, "kwonly"])
    if a.kwarg:
        out.append(["**" + a.kwarg.arg, None])
    return out


def _find_top(tree, name):
    """Top-level binding of `name` in a module: ('def'|'class'|'assign'|'import', node)."""
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            return "def", node
        if isinstance(node, ast.ClassDef) and node.name == name:
            return "class", node
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in targets:
                if isinstance(t, ast.Name) and t.id == name:
                    return "assign", node
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                if (alias.asname or alias.name.split(".")[0]) == name:
                    return "import", node
        if isinstance(node, ast.If) or isinstance(node, ast.Try):
            # conditional definitions (e.g. try/except imports): look one level down
            for sub in ast.walk(node):
                if isinstance(sub, (ast.FunctionDef, ast.ClassDef)) and sub.name == name:
                    return ("class" if isinstance(sub, ast.ClassDef) else "def"), sub
    return None, None


def resolve_symbol(tag, parts, name, depth=0):
    """Is `name` bound in module `parts` at tag? Follows re-exports. Returns dict."""
    if depth > 8:
        return {"found": False, "why": "re-export depth"}
    path = module_file(tag, parts)
    if path is None:
        return {"found": False, "why": f"no module {'.'.join(parts)}"}
    tree = ast.parse(source(tag, path) or "")
    kind, node = _find_top(tree, name)
    if kind in ("def", "class", "assign"):
        return {"found": True, "file": path, "line": node.lineno, "kind": kind, "node": node}
    if kind == "import":
        # follow the import to its source module
        if isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if node.level:
                pkg = parts if path.endswith("__init__.py") else parts[:-1]
                up = node.level - 1
                base = pkg[: len(pkg) - up] if up else pkg
                target = base + (mod.split(".") if mod else [])
            else:
                target = mod.split(".")
            orig = next(a.name for a in node.names if (a.asname or a.name) == name)
            if target and target[0] == ROOT or node.level:
                r = resolve_symbol(tag, target, orig, depth + 1)
                if r.get("found"):
                    r["via"] = f"{path}:{node.lineno} -> {'.'.join(target)}.{orig}"
                    return r
                # maybe the import target is a submodule
                if module_file(tag, target + [orig]):
                    return {"found": True, "file": module_file(tag, target + [orig]), "kind": "module"}
                return {"found": False, "why": f"import at {path}:{node.lineno} unresolved"}
            return {"found": True, "file": path, "line": node.lineno, "kind": "external-import"}
        return {"found": True, "file": path, "line": node.lineno, "kind": "import"}
    # submodule access (package attribute)
    if module_file(tag, parts + [name]):
        return {"found": True, "file": module_file(tag, parts + [name]), "kind": "module"}
    # module-level __getattr__ (lazy / deprecated access)
    if any(isinstance(n, ast.FunctionDef) and n.name == "__getattr__" for n in tree.body):
        return {"found": "getattr", "file": path, "kind": "module __getattr__"}
    return {"found": False, "why": f"{name} not bound in {'.'.join(parts)} ({path})"}


def _import_source(path, tree, name):
    """If `name` is bound by an import in module `path`, return (module parts, original name)."""
    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if (alias.asname or alias.name) == name:
                    mod = node.module or ""
                    if node.level:
                        pkg = path.split("/")[:-1] if not path.endswith("__init__.py") else path.split("/")[:-1]
                        base = pkg[: len(pkg) - (node.level - 1)] if node.level > 1 else pkg
                        target = base + (mod.split(".") if mod else [])
                    else:
                        target = mod.split(".")
                    return target, alias.name
    return None, None


def find_class(tag, path, simple, depth=0):
    """Locate class `simple` visible from module `path` at tag: (class node, defining path) or (None, None)."""
    if depth > 8 or path is None:
        return None, None
    tree = ast.parse(source(tag, path) or "")
    kind, node = _find_top(tree, simple)
    if kind == "class":
        return node, path
    target, orig = _import_source(path, tree, simple)
    if target is None or not target or target[0] != ROOT:
        return None, None
    tgt_path = module_file(tag, target)
    if tgt_path is None:
        return None, None
    return find_class(tag, tgt_path, orig, depth + 1)


def class_member(tag, cls_node, path, member, depth=0):
    """Member on a class body, or set via self.<member>, or inherited through resolvable bases."""
    for n in cls_node.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == member:
            return {"found": True, "kind": "method", "line": n.lineno, "sig": _sig(n)}
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            for t in targets:
                if isinstance(t, ast.Name) and t.id == member:
                    return {"found": True, "kind": "class attribute", "line": n.lineno}
    for sub in ast.walk(cls_node):
        if isinstance(sub, ast.Attribute) and sub.attr == member and isinstance(sub.ctx, ast.Store):
            if isinstance(sub.value, ast.Name) and sub.value.id == "self":
                return {"found": True, "kind": "instance attribute", "line": sub.lineno}
    bases = [ast.unparse(b) for b in cls_node.bases]
    unresolved = []
    for b in cls_node.bases:
        bname = ast.unparse(b)
        if bname in ("object", "ABC", "abc.ABC", "Generic"):
            continue
        simple = bname.split("[")[0].split(".")[-1]
        bnode, bpath = find_class(tag, path, simple)
        if bnode is None or depth > 8:
            unresolved.append(bname)
            continue
        r = class_member(tag, bnode, bpath, member, depth + 1)
        if r.get("found"):
            r = dict(r)
            r["inherited_from"] = simple
            return r
        unresolved.extend(r.get("unresolved", []))
    return {"found": False, "bases": bases, "unresolved": unresolved}


def probe(tag, fqn, member=None):
    """Resolve fqn (module, or symbol in a module, or class) and optionally a member."""
    parts = fqn.split(".")
    if module_file(tag, parts):
        return {"found": True, "kind": "module", "file": module_file(tag, parts)}
    if is_pkg_dir(tag, parts):
        return {"found": "dir-only", "kind": "namespace dir"}
    # the symbol is parts[k] inside module parts[:k]; choose the longest such module
    for k in range(len(parts) - 1, 0, -1):
        if module_file(tag, parts[:k]) is None:
            continue
        r = resolve_symbol(tag, parts[:k], parts[k])
        out = {kk: vv for kk, vv in r.items() if kk != "node"}
        node = r.get("node")
        if node is not None and isinstance(node, ast.FunctionDef):
            out["sig"] = _sig(node)
        if node is not None and isinstance(node, ast.ClassDef):
            init = next((n for n in node.body if isinstance(n, ast.FunctionDef) and n.name == "__init__"), None)
            out["init_sig"] = _sig(init) if init else None
        if k + 1 < len(parts):
            # member access on the class (only one level supported)
            if node is None or not isinstance(node, ast.ClassDef):
                return {"found": False, "why": f"{parts[k]} is not a class in {'.'.join(parts[:k])}"}
            return {"found": "member-of-class", "class": r.get("file"), "member_probe": class_member(tag, node, r.get("file"), parts[k + 1])}
        if member and node is not None and isinstance(node, ast.ClassDef):
            out["member"] = class_member(tag, node, r.get("file"), member)
        return out
    return {"found": False, "why": "no module prefix"}


def main(argv):
    # usage: api_probe.py OLD NEW fqn[#member] [fqn[#member] ...]
    old, new = argv[1], argv[2]
    report = []
    for spec in argv[3:]:
        fqn, _, member = spec.partition("#")
        rec = {"fqn": fqn, "member": member or None}
        for tag, key in ((old, "old"), (new, "new")):
            rec[key] = probe(tag, fqn, member or None)
        report.append(rec)
    json.dump(report, sys.stdout, indent=1, default=str)


if __name__ == "__main__":
    main(sys.argv)
