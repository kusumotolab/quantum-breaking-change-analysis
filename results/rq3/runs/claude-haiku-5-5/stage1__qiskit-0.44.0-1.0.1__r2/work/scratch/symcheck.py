"""Static existence check of a dotted name in a library tag (no import, no execution).

usage: symcheck.py REPO TAG FQN [FQN ...]
Prints one line per name: EXISTS | MISSING | UNKNOWN with the resolution path.
"""
import ast, subprocess, sys

REPO, TAG = sys.argv[1], sys.argv[2]
FILES = set(subprocess.run(["git", "-C", REPO, "ls-tree", "-r", "--name-only", TAG, "qiskit"],
                           capture_output=True, text=True, check=True).stdout.split())
_cache = {}


def src(path):
    if path not in _cache:
        out = subprocess.run(["git", "-C", REPO, "show", f"{TAG}:{path}"], capture_output=True, text=True)
        try:
            _cache[path] = ast.parse(out.stdout)
        except SyntaxError:
            _cache[path] = None
    return _cache[path]


def module_file(parts):
    p = "/".join(parts)
    if p + ".py" in FILES:
        return p + ".py"
    if p + "/__init__.py" in FILES:
        return p + "/__init__.py"
    return None


def module_binding(path, name, seen, depth=0):
    """Return (status, detail) for a module-level name in file `path`."""
    if (path, name) in seen or depth > 12:
        return ("UNKNOWN", "cycle")
    seen.add((path, name))
    tree = src(path)
    if tree is None:
        return ("UNKNOWN", f"unparsable {path}")
    pkg_parts = path.split("/")[:-1] if path.endswith("__init__.py") else path.split("/")[:-1]
    star = []
    getattr_ = False
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == name:
            return ("EXISTS", f"{'class' if isinstance(node, ast.ClassDef) else 'def'} in {path}")
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in targets:
                if isinstance(t, ast.Name) and t.id == name:
                    return ("EXISTS", f"assign in {path}")
        if isinstance(node, ast.FunctionDef) and node.name == "__getattr__":
            getattr_ = True
        if isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                up = pkg_parts[: len(pkg_parts) - (node.level - 1)] if node.level > 1 else pkg_parts
                mod = up + (base.split(".") if base else [])
            else:
                mod = base.split(".")
            for alias in node.names:
                if alias.name == "*":
                    star.append(mod)
                    continue
                bound = alias.asname or alias.name
                if bound == name:
                    # re-export: resolve the source module, then the original name
                    mf = module_file(mod)
                    if mf is None:
                        return ("UNKNOWN", f"import from unresolved {'.'.join(mod)}")
                    st, det = module_binding(mf, alias.name, seen, depth + 1)
                    if st == "MISSING":
                        # could be a submodule
                        sub = module_file(mod + [alias.name])
                        if sub:
                            return ("EXISTS", f"submodule {'.'.join(mod + [alias.name])}")
                    return (st, f"re-export {'.'.join(mod)}.{alias.name} <- {det}")
        if isinstance(node, ast.Import):
            for alias in node.names:
                if (alias.asname or alias.name.split(".")[0]) == name:
                    return ("EXISTS", f"import {alias.name} in {path}")
    for mod in star:
        mf = module_file(mod)
        if mf:
            st, det = module_binding(mf, name, seen, depth + 1)
            if st == "EXISTS":
                return (st, f"star {'.'.join(mod)} <- {det}")
    # submodule of this package?
    if path.endswith("__init__.py"):
        sub = module_file(path.split("/")[:-1] + [name])
        if sub:
            return ("EXISTS", f"submodule {sub}")
    if getattr_:
        return ("UNKNOWN", f"module __getattr__ in {path}")
    return ("MISSING", f"no binding in {path}")


STDLIB_BASES = {"object", "ABC", "Generic", "Enum", "IntEnum", "Exception", "ValueError", "TypeError",
                "NotImplementedError", "dict", "list", "tuple", "str", "int", "float", "Protocol", "Mapping", "MutableMapping", "Sequence", "AnalysisPass",
                "TransformationPass", "BasePassManager", "Mixin", "metaclass"}


def monkeypatched(cls, member):
    """Assignments like `QuantumCircuit.snapshot = snapshot` anywhere in the tag."""
    out = subprocess.run(["git", "-C", REPO, "grep", "-n", "-E", f"{cls}\\.{member} *= ", TAG, "--", "qiskit"],
                         capture_output=True, text=True).stdout.strip()
    return out.splitlines()[0] if out else None


def class_member(path, cls, member, depth=0):
    tree = src(path)
    if tree is None:
        return ("UNKNOWN", "unparsable")
    if depth > 10:
        return ("UNKNOWN", "bases too deep")
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == cls:
            for b in node.body:
                if isinstance(b, (ast.FunctionDef, ast.AsyncFunctionDef)) and b.name == member:
                    return ("EXISTS", f"method {cls}.{member}")
                if isinstance(b, (ast.Assign, ast.AnnAssign)):
                    targets = b.targets if isinstance(b, ast.Assign) else [b.target]
                    for t in targets:
                        if isinstance(t, ast.Name) and t.id == member:
                            return ("EXISTS", f"class attr {cls}.{member}")
                if isinstance(b, ast.ClassDef) and b.name == member:
                    return ("EXISTS", "nested class")
            for n in ast.walk(node):
                if isinstance(n, ast.Attribute) and n.attr == member and isinstance(n.value, ast.Name) and n.value.id == "self" and isinstance(n.ctx, ast.Store):
                    return ("EXISTS", f"self.{member} in {cls}")
            # inherited: resolve every base class
            unknown = []
            for base in node.bases:
                if isinstance(base, ast.Subscript):
                    base = base.value
                bname = base.id if isinstance(base, ast.Name) else (base.attr if isinstance(base, ast.Attribute) else None)
                if bname is None:
                    unknown.append("complex base")
                    continue
                if bname in STDLIB_BASES:
                    continue
                st, det = module_binding(path, bname, set(), depth + 1)
                if st != "EXISTS" or "class in " not in det:
                    unknown.append(f"base {bname} {st}")
                    continue
                cpath = det.rsplit("class in ", 1)[1]
                st2, det2 = class_member(cpath, bname, member, depth + 1)
                if st2 == "EXISTS":
                    return (st2, f"inherited via {bname}: {det2}")
                if st2 == "UNKNOWN":
                    unknown.append(f"{bname}: {det2}")
            if unknown:
                mp = monkeypatched(cls, member)
                if mp:
                    return ("EXISTS", f"monkeypatch: {mp}")
                return ("UNKNOWN", f"{member} not in {cls}; unresolved bases: {'; '.join(unknown)}")
            mp = monkeypatched(cls, member)
            if mp:
                return ("EXISTS", f"monkeypatch: {mp}")
            return ("MISSING", f"{member} not in {cls} or its bases")
    return ("MISSING", f"class {cls} not in {path}")


def check(fqn):
    parts = fqn.split(".")
    # longest module prefix
    for i in range(len(parts), 0, -1):
        mf = module_file(parts[:i])
        if mf:
            break
    else:
        return ("MISSING", "no module prefix")
    rest = parts[i:]
    if not rest:
        return ("EXISTS", f"module {mf}")
    if i == 1 and not rest:
        return ("EXISTS", "")
    if len(rest) == 1:
        return module_binding(mf, rest[0], set())
    # rest[0] is a class/attr in module, rest[1] its member
    st, det = module_binding(mf, rest[0], set())
    if st != "EXISTS":
        return (st, f"{rest[0]}: {det}")
    if len(rest) == 2:
        # find class defined where rest[0] is defined (follow re-export chains)
        if "class in " in det:
            cpath = det.rsplit("class in ", 1)[1]
            return class_member(cpath, rest[0], rest[1])
        return ("UNKNOWN", f"{rest[0]} is {det}; member check not implemented")
    return ("UNKNOWN", "deep member")


for name in sys.argv[3:]:
    st, det = check(name)
    print(f"{st:8} {name}  [{det}]")
