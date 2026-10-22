# Signature-level diff of public module-level functions/classes/methods in qiskit/*.py
# between two git tags. AST only; nothing is imported or executed.
# Usage: sig_diff.py REPO OLD NEW
import ast, subprocess, sys

repo, old, new = sys.argv[1:4]


def py_files(tag):
    out = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", tag, "qiskit/"],
                         capture_output=True, text=True, check=True).stdout.split()
    return {p for p in out if p.endswith(".py")}


def show(tag, path):
    r = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True)
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None


def sig(fn):
    a = fn.args
    params = []
    pos = a.posonlyargs + a.args
    defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    for arg, d in zip(pos, defaults):
        params.append(("pos", arg.arg, None if d is None else ast.unparse(d)))
    if a.vararg:
        params.append(("var_pos", a.vararg.arg, None))
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        params.append(("kwonly", arg.arg, None if d is None else ast.unparse(d)))
    if a.kwarg:
        params.append(("var_kw", a.kwarg.arg, None))
    return params


def members(tree):
    funcs, classes = {}, {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
            funcs[node.name] = sig(node)
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            meths = {}
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)) and not sub.name.startswith("__") or (
                    isinstance(sub, (ast.FunctionDef,)) and sub.name == "__init__"):
                    if sub.name.startswith("_") and sub.name != "__init__":
                        continue
                    meths[sub.name] = sig(sub)
                elif isinstance(sub, ast.Assign):
                    for t in sub.targets:
                        if isinstance(t, ast.Name) and not t.id.startswith("_"):
                            meths.setdefault("@attr", set()).add(t.id)
                elif isinstance(sub, ast.AnnAssign) and isinstance(sub.target, ast.Name) and not sub.target.id.startswith("_"):
                    meths.setdefault("@attr", set()).add(sub.target.id)
            bases = [ast.unparse(b) for b in node.bases]
            classes[node.name] = {"bases": bases, "members": meths}
    return funcs, classes


def describe(params):
    out = []
    for kind, name, d in params:
        if kind in ("var_pos", "var_kw"):
            out.append(f"*{name}" if kind == "var_pos" else f"**{name}")
        else:
            out.append(f"{name}" + (f"={d}" if d is not None else ""))
    return "(" + ", ".join(out) + ")"


def compare(label, o, n):
    onames = [p[1] for p in o if p[0] in ("pos", "kwonly")]
    nnames = [p[1] for p in n if p[0] in ("pos", "kwonly")]
    lines = []
    if o != n:
        removed = [p for p in o if p[1] not in [q[1] for q in n]]
        added = [p for p in n if p[1] not in [q[1] for q in o]]
        for p in removed:
            if p[0] == "var_pos":
                lines.append("var_positional_removal")
            elif p[0] == "var_kw":
                lines.append("var_keyword_removal")
            else:
                lines.append(("optional_param_removal" if p[2] is not None else "required_param_removal") + f" {p[1]}")
        for p in added:
            if p[0] == "var_pos" or p[0] == "var_kw":
                continue
            lines.append(("optional_param_addition" if p[2] is not None else "required_param_addition") + f" {p[1]}")
        common = [p for p in o if p[1] in [q[1] for q in n] and p[0] in ("pos", "kwonly")]
        for p in common:
            q = next(x for x in n if x[1] == p[1])
            if p[2] is None and q[2] is not None:
                lines.append(f"default_value_addition {p[1]}={q[2]}")
            elif p[2] is not None and q[2] is None:
                lines.append(f"default_value_removal {p[1]}")
            elif p[2] != q[2]:
                lines.append(f"default_value_change {p[1]}: {p[2]} -> {q[2]}")
        shared_old = [x for x in onames if x in nnames]
        shared_new = [x for x in nnames if x in onames]
        if shared_old != shared_new and not removed and not added:
            lines.append("param_reordering")
        if not lines:
            lines.append("signature-text-changed (kinds or positions)")
        return f"{label}: {describe(o)} -> {describe(n)} :: " + "; ".join(lines)
    return None


old_files, new_files = py_files(old), py_files(new)
common = sorted(old_files & new_files)
out_lines = []
for path in common:
    so, sn = show(old, path), show(new, path)
    if so is None or sn is None:
        continue
    try:
        fo, co = members(ast.parse(so))
        fn, cn = members(ast.parse(sn))
    except SyntaxError as e:
        out_lines.append(f"PARSE-ERROR {path}: {e}")
        continue
    mod = path[:-3].replace("/", ".")
    for name, o in fo.items():
        if name not in fn:
            out_lines.append(f"FUNC-REMOVED {mod}.{name} {describe(o)}")
            continue
        r = compare(f"FUNC {mod}.{name}", o, fn[name])
        if r:
            out_lines.append(r)
    for name, oc in co.items():
        if name not in cn:
            out_lines.append(f"CLASS-REMOVED {mod}.{name} bases={oc['bases']}")
            continue
        nc = cn[name]
        for b in oc["bases"]:
            if b not in nc["bases"]:
                out_lines.append(f"BASE-REMOVED {mod}.{name} lost base {b}")
        for mname, ms in oc["members"].items():
            if mname == "@attr":
                for a in ms - nc["members"].get("@attr", set()):
                    out_lines.append(f"ATTR-REMOVED {mod}.{name}.{a}")
                continue
            if mname not in nc["members"]:
                if mname not in nc["members"].get("@attr", set()):
                    out_lines.append(f"METHOD-REMOVED {mod}.{name}.{mname} {describe(ms)}")
                continue
            r = compare(f"METHOD {mod}.{name}.{mname}", ms, nc["members"][mname])
            if r:
                out_lines.append(r)
for l in out_lines:
    print(l)
