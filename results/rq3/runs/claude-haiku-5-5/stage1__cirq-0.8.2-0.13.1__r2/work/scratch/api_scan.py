"""Compare public top-level API of cirq 0.8.2 vs 0.13.1 from git trees.

usage: api_scan.py OLD_REPO OLD_TAG NEW_REPO NEW_TAG
Reads files via `git show`; prints per exported name: removed / signature diffs /
removed public methods. Heuristic: follows `from X import Y` in __init__ files.
"""
import ast, subprocess, sys

OLD_REPO, OLD_TAG, NEW_REPO, NEW_TAG = sys.argv[1:5]


def show(repo, tag, path):
    r = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def module_path(modname, side):
    # 'cirq.a.b' -> file path in the tag
    parts = modname.split(".")
    if side == "old":
        base = parts
        return [ "/".join(base) + ".py", "/".join(base) + "/__init__.py"]
    # new: cirq.* -> cirq-core/cirq/*, cirq_google.* -> cirq-google/cirq_google/*
    if parts[0] == "cirq":
        base = ["cirq-core"] + parts
    elif parts[0] == "cirq_google":
        base = ["cirq-google"] + parts
    elif parts[0] == "cirq_pasqal":
        base = ["cirq-pasqal"] + parts
    elif parts[0] == "cirq_ionq":
        base = ["cirq-ionq"] + parts
    elif parts[0] == "cirq_aqt":
        base = ["cirq-aqt"] + parts
    else:
        base = parts
    return ["/".join(base) + ".py", "/".join(base) + "/__init__.py"]


def load_tree(repo, tag, side, modname, cache):
    key = (side, modname)
    if key in cache:
        return cache[key]
    for p in module_path(modname, side):
        src = show(repo, tag, p)
        if src is not None:
            cache[key] = (p, ast.parse(src))
            return cache[key]
    cache[key] = None
    return None


def top_exports(repo, tag, init_path):
    src = show(repo, tag, init_path)
    if src is None:
        return {}
    out = {}
    for node in ast.parse(src).body:
        if isinstance(node, ast.ImportFrom) and node.module:
            for a in node.names:
                out[a.asname or a.name] = (node.module, a.name)
    return out


def find_def(tree, name):
    for node in tree.body:
        if isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.name == name:
            return node
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == name:
                    return node
    return None


def sig(fn):
    a = fn.args
    pos = [x.arg for x in a.posonlyargs + a.args]
    npos_default = len(a.defaults)
    defaults = {}
    for i, name in enumerate(pos[len(pos) - npos_default:]):
        defaults[name] = True
    kw = {x.arg: (x.arg in [k.arg for k in a.kwonlyargs] and d is not None) for x, d in zip(a.kwonlyargs, a.kw_defaults)}
    kwonly_all = [x.arg for x in a.kwonlyargs]
    for x, d in zip(a.kwonlyargs, a.kw_defaults):
        if d is not None:
            defaults[x.arg] = True
    return {"pos": pos, "kwonly": kwonly_all, "defaults": sorted(defaults),
            "vararg": a.vararg.arg if a.vararg else None,
            "kwarg": a.kwarg.arg if a.kwarg else None}


def methods(cls):
    out = {}
    for node in cls.body:
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
            out[node.name] = sig(node)
        if isinstance(node, ast.FunctionDef) and node.name == "__init__":
            out["__init__"] = sig(node)
    return out


def resolve(repo, tag, side, modname, name, cache, depth=0):
    """Follow re-exports (from X import name) until a def/class/assign is found."""
    if depth > 6:
        return None
    m = load_tree(repo, tag, side, modname, cache)
    if m is None:
        return None
    node = find_def(m[1], name)
    if node is not None:
        return node, m[0]
    for n in m[1].body:
        if isinstance(n, ast.ImportFrom) and n.module and any((a.asname or a.name) == name for a in n.names):
            orig = [a.name for a in n.names if (a.asname or a.name) == name][0]
            return resolve(repo, tag, side, n.module, orig, cache, depth + 1)
    return None


old_init = "cirq/__init__.py"
new_init_core = "cirq-core/cirq/__init__.py"
old_exp = top_exports(OLD_REPO, OLD_TAG, old_init)
new_exp = top_exports(NEW_REPO, NEW_TAG, new_init_core)
new_exp.update(top_exports(NEW_REPO, NEW_TAG, "cirq-google/cirq_google/__init__.py"))
cache_old, cache_new = {}, {}
rows = []
for name, (mod, orig) in sorted(old_exp.items()):
    if name[0].isupper() is False and not name.isidentifier():
        continue
    ro = resolve(OLD_REPO, OLD_TAG, "old", mod, orig, cache_old)
    if ro is None:
        continue
    od = ro[0]
    if name not in new_exp:
        rows.append(f"REMOVED top-level: {name} (old {mod}.{orig}, {type(od).__name__})")
        continue
    nmod, norig = new_exp[name]
    rn = resolve(NEW_REPO, NEW_TAG, "new", nmod, norig, cache_new)
    if rn is None:
        rows.append(f"UNRESOLVED def: {name} -> {nmod}.{norig}")
        continue
    nd = rn[0]
    if isinstance(od, ast.FunctionDef) and isinstance(nd, ast.FunctionDef):
        so, sn = sig(od), sig(nd)
        if so != sn:
            rows.append(f"SIG {name}: old={so} new={sn}")
    elif isinstance(od, ast.ClassDef) and isinstance(nd, ast.ClassDef):
        mo, mn = methods(od), methods(nd)
        for m in sorted(set(mo) - set(mn)):
            rows.append(f"METHOD REMOVED {name}.{m}")
        for m in sorted(set(mo) & set(mn)):
            if mo[m] != mn[m]:
                rows.append(f"METHOD SIG {name}.{m}: old={mo[m]} new={mn[m]}")
    elif type(od) != type(nd):
        rows.append(f"KIND CHANGED {name}: {type(od).__name__} -> {type(nd).__name__}")
for r in rows:
    print(r)
print("TOTAL", len(rows))
