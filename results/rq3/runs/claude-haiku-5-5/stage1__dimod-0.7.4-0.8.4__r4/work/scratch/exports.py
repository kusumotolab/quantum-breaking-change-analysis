"""Effective public exports of dimod modules (explicit names, __all__, and star imports), per tag. ast only."""
import ast
import json
import subprocess
import sys

REPO, TAGS, OUT = sys.argv[1], sys.argv[2].split(","), sys.argv[3]


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, check=True).stdout


def modname(path):
    parts = path[:-3].split("/")
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def load(tag):
    mods = {}
    for p in git("ls-tree", "-r", "--name-only", tag, "--", "dimod").decode().split("\n"):
        if not p.endswith(".py"):
            continue
        try:
            tree = ast.parse(git("show", f"{tag}:{p}").decode("utf-8", "replace"))
        except SyntaxError:
            continue
        mods[modname(p)] = {"path": p, "pkg": p.endswith("__init__.py"), "tree": tree}
    return mods


def resolve(cur, node):
    base = cur.split(".")
    if not node.level:
        return node.module
    if not mods_is_pkg(cur):
        base = base[:-1]
    base = base[: len(base) - (node.level - 1)] if node.level > 1 else base
    return ".".join(base + ([node.module] if node.module else []))


def mods_is_pkg(name):
    return MODS[name]["pkg"]


def exported(name, seen=None):
    seen = seen or set()
    if name in seen or name not in MODS:
        return {}
    seen = seen | {name}
    tree = MODS[name]["tree"]
    explicit = None
    bound = {}
    star = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets):
            try:
                explicit = list(ast.literal_eval(node.value))
            except ValueError:
                explicit = []
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound[node.name] = name
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    bound[t.id] = name
        elif isinstance(node, ast.ImportFrom):
            src = resolve(name, node)
            for al in node.names:
                if al.name == "*":
                    star.append(src)
                else:
                    bound[al.asname or al.name] = f"{src}.{al.name}"
        elif isinstance(node, ast.Import):
            for al in node.names:
                if al.asname:
                    bound[al.asname] = al.name
    out = {}
    for s in star:
        out.update(exported(s, seen))
    for n, origin in bound.items():
        if explicit is None and n.startswith("_"):
            continue
        out[n] = origin
    if explicit is not None:
        out = {n: out.get(n, f"{name}.{n}") for n in explicit}
    return out


res = {}
for tag in TAGS:
    MODS = load(tag)
    res[tag] = {m: exported(m) for m in ["dimod"] + sorted(k for k in MODS if k.count(".") == 1 or k.startswith("dimod.embedding") or k.startswith("dimod.io"))}
    res[tag] = {m: v for m, v in res[tag].items() if m in MODS}
    res[tag]["_all_mods"] = sorted(MODS)
json.dump(res, open(OUT, "w"), indent=1, sort_keys=True)
old, new = res[TAGS[0]], res[TAGS[1]]
print("== top-level dimod names removed in", TAGS[1])
for n in sorted(old["dimod"]):
    if n not in new["dimod"]:
        print("  ", n, "<-", old["dimod"][n])
print("== top-level dimod names added:", sorted(n for n in new["dimod"] if n not in old["dimod"]))
for m in sorted(set(old) & set(new)):
    if m.startswith("_"):
        continue
    rm = sorted(n for n in old[m] if n not in new[m])
    if rm:
        print("== module", m, "removed exports:", rm)
