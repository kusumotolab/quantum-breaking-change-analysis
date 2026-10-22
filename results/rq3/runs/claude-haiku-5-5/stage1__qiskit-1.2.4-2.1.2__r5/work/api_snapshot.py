import ast, json, subprocess, sys
LIB, OUT = sys.argv[1], sys.argv[2]
REV = {"old": "1.2.4", "new": "2.1.2"}

def git(*args):
    return subprocess.run(["git", "-C", LIB, *args], capture_output=True, text=True, check=True).stdout

def modname(path):
    parts = path[:-len(".py")].split("/")
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)

def sig(fn):
    a = fn.args
    pos = [x.arg for x in a.posonlyargs + a.args]
    ndef = len(a.defaults)
    defaults = {}
    for i, name in enumerate(pos[len(pos) - ndef:]):
        defaults[name] = True
    for x, d in zip(a.kwonlyargs, a.kw_defaults):
        defaults[x.arg] = d is not None
    return {
        "positional": pos,
        "defaults": sorted(n for n in defaults if defaults[n]),
        "kwonly": [x.arg for x in a.kwonlyargs],
        "vararg": a.vararg.arg if a.vararg else None,
        "kwarg": a.kwarg.arg if a.kwarg else None,
    }

def snapshot(rev):
    files = [f for f in git("ls-tree", "-r", "--name-only", rev, "--", "qiskit").splitlines() if f.endswith(".py")]
    mods = {}
    for f in files:
        mod = modname(f)
        if any(part.startswith("_") for part in f[: -len(".py")].split("/") if part != "__init__"):
            # private modules: skip, but keep public re-exports via __init__ below
            continue
        try:
            tree = ast.parse(git("show", f"{rev}:{f}"))
        except SyntaxError:
            continue
        names = {}
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
                names[node.name] = {"kind": "function", "sig": sig(node)}
            elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                methods = {}
                for m in node.body:
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and (not m.name.startswith("_") or m.name == "__init__"):
                        decos = [ast.unparse(d) for d in m.decorator_list]
                        methods[m.name] = {"sig": sig(m), "decorators": decos}
                    elif isinstance(m, ast.Assign):
                        for t in m.targets:
                            if isinstance(t, ast.Name) and not t.id.startswith("_"):
                                methods[t.id] = {"attr": True}
                    elif isinstance(m, ast.AnnAssign) and isinstance(m.target, ast.Name) and not m.target.id.startswith("_"):
                        methods[m.target.id] = {"attr": True}
                bases = [ast.unparse(b) for b in node.bases]
                names[node.name] = {"kind": "class", "bases": bases, "members": methods}
            elif isinstance(node, ast.ImportFrom) and f.endswith("__init__.py"):
                for alias in node.names:
                    exported = alias.asname or alias.name
                    if not exported.startswith("_"):
                        names.setdefault(exported, {"kind": "reexport", "from": ("." * node.level) + (node.module or "") + ":" + alias.name})
            elif isinstance(node, ast.Assign) and f.endswith("__init__.py"):
                for t in node.targets:
                    if isinstance(t, ast.Name) and not t.id.startswith("_"):
                        names.setdefault(t.id, {"kind": "assign"})
        if names:
            mods[mod] = {"file": f, "names": names}
    return mods

snap = {k: snapshot(v) for k, v in REV.items()}
json.dump(snap, open(OUT, "w"), indent=1, sort_keys=True)
for k in snap:
    print(k, len(snap[k]), "modules;", sum(len(m["names"]) for m in snap[k].values()), "names")
