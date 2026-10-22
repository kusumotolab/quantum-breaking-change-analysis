"""Static public-API extraction from a git tag (AST only; nothing is imported)."""
import ast
import json
import subprocess
import sys

LIB, TAG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]


def git_files(tag):
    out = subprocess.run(["git", "-C", LIB, "ls-tree", "-r", "--name-only", tag, "--", "dimod"],
                         capture_output=True, text=True, check=True).stdout.split()
    return [f for f in out if f.endswith(".py")]


def read(tag, path):
    return subprocess.run(["git", "-C", LIB, "show", f"{tag}:{path}"],
                          capture_output=True, text=True).stdout


def modname(path):
    m = path[:-3].replace("/", ".")
    return m[: -len(".__init__")] if m.endswith(".__init__") else m


def sig(fn):
    a = fn.args
    pos = a.posonlyargs + a.args
    defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    params = []
    for arg, d in zip(pos, defaults):
        params.append([arg.arg, d is not None])
    if a.vararg:
        params.append(["*" + a.vararg.arg, False])
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        params.append([arg.arg, d is not None])
    if a.kwarg:
        params.append(["**" + a.kwarg.arg, False])
    return params


def is_pub(n):
    return not n.startswith("_") or n in ("__init__", "__call__", "__getitem__", "__len__", "__iter__", "__eq__", "__add__", "__sub__", "__mul__", "__rsub__", "__radd__", "__rmul__", "__neg__")


def scan(tag):
    mods = {}
    for path in git_files(tag):
        if "/tests/" in path or path.startswith("dimod/include") or "/testing/" in path and False:
            continue
        mod = modname(path)
        try:
            tree = ast.parse(read(tag, path))
        except SyntaxError as e:
            mods[mod] = {"_syntax_error": str(e)}
            continue
        names, classes, star = {}, {}, []
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and is_pub(node.name):
                names[node.name] = {"kind": "function", "params": sig(node)}
            elif isinstance(node, ast.ClassDef) and is_pub(node.name):
                meths = {}
                for b in node.body:
                    if isinstance(b, (ast.FunctionDef, ast.AsyncFunctionDef)) and is_pub(b.name):
                        decos = [ast.unparse(d) for d in b.decorator_list]
                        meths[b.name] = {"params": sig(b), "decorators": decos}
                    elif isinstance(b, ast.Assign):
                        for t in b.targets:
                            if isinstance(t, ast.Name) and is_pub(t.id):
                                meths[t.id] = {"attr": True}
                    elif isinstance(b, ast.AnnAssign) and isinstance(b.target, ast.Name) and is_pub(b.target.id):
                        meths[b.target.id] = {"attr": True}
                bases = [ast.unparse(b) for b in node.bases]
                classes[node.name] = {"bases": bases, "members": meths}
                names[node.name] = {"kind": "class"}
            elif isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name) and is_pub(t.id):
                        names[t.id] = {"kind": "assign", "value": ast.unparse(node.value)[:80]}
            elif isinstance(node, ast.ImportFrom):
                for al in node.names:
                    if al.name == "*":
                        star.append("." * node.level + (node.module or ""))
                    elif is_pub(al.asname or al.name):
                        names[al.asname or al.name] = {"kind": "import", "from": ("." * node.level) + (node.module or ""), "name": al.name}
            elif isinstance(node, ast.Import):
                for al in node.names:
                    if is_pub(al.asname or al.name.split(".")[0]):
                        names[al.asname or al.name] = {"kind": "module_import", "name": al.name}
        mods[mod] = {"file": path, "names": names, "classes": classes, "star": star}
    return mods


def resolve_star(mods):
    """Expand 'from X import *' using X's public names (one resolution pass per module, to fixpoint)."""
    def target(mod, rel):
        if rel.startswith("."):
            base = mod.split(".")
            if not mods[mod]["file"].endswith("__init__.py"):
                base = base[:-1]
            up = len(rel) - len(rel.lstrip("."))
            base = base[: len(base) - (up - 1)] if up > 1 else base
            name = rel.lstrip(".")
            return ".".join(base + ([name] if name else []))
        return rel
    changed = True
    while changed:
        changed = False
        for mod, info in mods.items():
            if "names" not in info:
                continue
            for s in list(info["star"]):
                t = target(mod, s)
                if t in mods and "names" in mods[t]:
                    for n, v in mods[t]["names"].items():
                        if n not in info["names"]:
                            info["names"][n] = {"kind": "star", "from": t, "via": v.get("kind")}
                            changed = True
            info["star"] = []


if __name__ == "__main__":
    mods = scan(TAG)
    resolve_star(mods)
    json.dump(mods, open(OUT, "w"), indent=1, sort_keys=True)
    print(len(mods), "modules", file=sys.stderr)
