import ast, sys
# usage: sigs.py SOURCE_FILE QUALNAME [QUALNAME ...]   (source read from file)
path, names = sys.argv[1], sys.argv[2:]
tree = ast.parse(open(path, encoding="utf-8").read())
def find(node, parts):
    if not parts:
        return node
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and child.name == parts[0]:
            r = find(child, parts[1:])
            if r is not None:
                return r
    return None
for q in names:
    n = find(tree, q.split("."))
    if n is None or not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
        print(f"{q}: NOT FOUND"); continue
    a = n.args
    pos = [x.arg for x in a.posonlyargs + a.args]
    dflt = [None] * (len(pos) - len(a.defaults)) + [ast.unparse(d) for d in a.defaults]
    parts = []
    for i, (p, d) in enumerate(zip(pos, dflt)):
        parts.append(f"{i}:{p}" + (f"={d}" if d is not None else ""))
    kws = []
    for p, d in zip(a.kwonlyargs, a.kw_defaults):
        kws.append(p.arg + (f"={ast.unparse(d)}" if d is not None else "(REQ)"))
    print(f"{q}: pos[{', '.join(parts)}] varargs={a.vararg.arg if a.vararg else None} kwonly[{', '.join(kws)}] varkw={a.kwarg.arg if a.kwarg else None}")
