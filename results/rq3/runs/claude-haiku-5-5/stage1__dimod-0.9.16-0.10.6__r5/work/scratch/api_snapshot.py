"""Snapshot the Python-visible public API of a library tag from git, by AST.

Reads sources with `git show <tag>:<path>` and parses them with `ast`; nothing
is imported or executed. Cython (.pyx/.pxd) files are not analysed, so
Cython-implemented classes are reported as `cython_only`, not as missing.

Usage: api_snapshot.py <repo> <tag> <package> <out.json>
"""
import ast
import json
import subprocess
import sys

repo, tag, package, out = sys.argv[1:5]


def git(*args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True,
                          text=True, check=True).stdout


files = {p for p in git("ls-tree", "-r", "--name-only", tag, package).splitlines()
         if p.endswith(".py")}
cython = {p[:-4] for p in git("ls-tree", "-r", "--name-only", tag, package).splitlines()
          if p.endswith((".pyx", ".pxd", ".pyx.pxi", ".pxd.pxi", ".pyx.src"))}


def module_path(mod):
    """Return the .py path for a dotted module name, or None."""
    base = mod.replace(".", "/")
    for cand in (base + ".py", base + "/__init__.py"):
        if cand in files:
            return cand
    return None


def sig(fn):
    a = fn.args
    pos = a.posonlyargs + a.args
    defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    params = []
    for arg, d in zip(pos, defaults):
        params.append({"name": arg.arg, "kind": "pos", "required": d is None})
    if a.vararg:
        params.append({"name": a.vararg.arg, "kind": "var_pos", "required": False})
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        params.append({"name": arg.arg, "kind": "kwonly", "required": d is None})
    if a.kwarg:
        params.append({"name": a.kwarg.arg, "kind": "var_kw", "required": False})
    return params


def snapshot_module(path):
    src = git("show", f"{tag}:{path}")
    tree = ast.parse(src, filename=path)
    info = {"defs": {}, "imports": [], "star": [], "all": None}
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            methods = {}
            for m in node.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    methods.setdefault(m.name, sig(m))
                elif isinstance(m, ast.Assign):
                    for t in m.targets:
                        if isinstance(t, ast.Name):
                            methods.setdefault(t.id, "attribute")
                elif isinstance(m, ast.AnnAssign) and isinstance(m.target, ast.Name):
                    methods.setdefault(m.target.id, "attribute")
            info["defs"][node.name] = {
                "kind": "class",
                "bases": [ast.unparse(b) for b in node.bases],
                "members": methods,
            }
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            info["defs"][node.name] = {"kind": "function", "sig": sig(node)}
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    if t.id == "__all__":
                        info["all"] = [ast.literal_eval(e) for e in node.value.elts]
                    else:
                        info["defs"].setdefault(t.id, {"kind": "assign",
                                                       "value": ast.unparse(node.value)})
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if node.level:  # relative import: resolve against this module's package
                parts = path.split("/")[:-1]
                for _ in range(node.level - 1):
                    parts = parts[:-1]
                mod = ".".join(parts + ([mod] if mod else []))
            for alias in node.names:
                if alias.name == "*":
                    info["star"].append(mod)
                else:
                    info["imports"].append([mod, alias.name, alias.asname or alias.name])
    return info


cache = {}


def exports(mod, seen=()):
    """Names a module binds at top level, following `from X import *` and `__all__`."""
    if mod in cache:
        return cache[mod]
    path = module_path(mod)
    if path is None or mod in seen:
        return {}
    info = snapshot_module(path)
    names = {}
    for name, d in info["defs"].items():
        names[name] = d
    for m, name, asname in info["imports"]:
        target = module_path(m)
        names.setdefault(asname, {"kind": "import", "from": m, "name": name})
        if target is None and (m + "." + name) in {x[:-3].replace("/", ".") for x in files}:
            names[asname] = {"kind": "module", "module": m + "." + name}
    for m in info["star"]:
        for name, d in exports(m, seen + (mod,)).items():
            if name.startswith("_"):
                continue
            names.setdefault(name, d)
    if info["all"] is not None:
        for name in info["all"]:
            if name in names and isinstance(names[name], dict):
                names[name]["in_all"] = True
    if info["all"] is not None:
        for k, v in names.items():
            if isinstance(v, dict):
                v["in_all"] = k in info["all"]
    cache[mod] = names
    return names


def walk_package():
    """Snapshot every public module under the package, plus the package itself."""
    mods = {}
    for p in sorted(files):
        if "tests" in p.split("/"):
            continue
        mod = p[:-3].replace("/", ".")
        if mod.endswith(".__init__"):
            mod = mod[: -len(".__init__")]
        if any(part.startswith("_") and part != "__init__" for part in mod.split(".")[1:]):
            continue
        mods[mod] = exports(mod)
    return mods


result = {
    "tag": tag,
    "cython_only_modules": sorted(cython),
    "modules": {m: {k: v for k, v in e.items() if not k.startswith("_")}
                for m, e in walk_package().items()},
}
with open(out, "w") as f:
    json.dump(result, f, indent=1, sort_keys=True, default=str)
print("modules:", len(result["modules"]), "->", out)
