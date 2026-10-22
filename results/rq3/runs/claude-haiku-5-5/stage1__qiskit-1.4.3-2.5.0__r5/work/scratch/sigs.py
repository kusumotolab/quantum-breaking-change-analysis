import ast, subprocess, sys
LIB = sys.argv[1]
# args: tag:path:qualname  (qualname like Class.method or func)
for spec in sys.argv[2:]:
    tag, path, qual = spec.split(":")
    src = subprocess.run(["git", "-C", LIB, "show", f"{tag}:{path}"], capture_output=True, text=True).stdout
    if not src:
        print(f"{spec}: FILE MISSING"); continue
    tree = ast.parse(src)
    parts = qual.split(".")
    node_list = tree.body
    found = None
    for i, p in enumerate(parts):
        match = None
        for n in node_list:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == p:
                match = n; break
        if match is None:
            break
        if i == len(parts) - 1:
            found = match
        node_list = match.body if hasattr(match, "body") else []
    if found is None or not isinstance(found, ast.FunctionDef):
        print(f"{spec}: NOT FOUND"); continue
    a = found.args
    pos = a.posonlyargs + a.args
    defaults = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    out = []
    for arg, d in zip(pos, defaults):
        out.append(arg.arg + ("" if d is None else "=" + ast.unparse(d)))
    if a.vararg: out.append("*" + a.vararg.arg)
    elif a.kwonlyargs: out.append("*")
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        out.append(arg.arg + ("" if d is None else "=" + ast.unparse(d)))
    if a.kwarg: out.append("**" + a.kwarg.arg)
    print(f"{spec}\n    ({', '.join(out)})")
