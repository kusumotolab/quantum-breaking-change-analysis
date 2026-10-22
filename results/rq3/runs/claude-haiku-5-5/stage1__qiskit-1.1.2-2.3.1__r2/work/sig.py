import ast, subprocess, sys
repo, rev, path = sys.argv[1], sys.argv[2], sys.argv[3]
names = sys.argv[4:]
src = subprocess.run(["git", "-C", repo, "show", f"{rev}:{path}"], capture_output=True, text=True)
if src.returncode:
    print(f"!! {rev}:{path} missing"); sys.exit(0)
tree = ast.parse(src.stdout)
def args_of(fn):
    a = fn.args
    pos = a.posonlyargs + a.args
    d = [None] * (len(pos) - len(a.defaults)) + list(a.defaults)
    out = []
    for arg, df in zip(pos, d):
        s = arg.arg
        if df is not None: s += "=" + ast.unparse(df)
        out.append(s)
    if a.vararg: out.append("*" + a.vararg.arg)
    elif a.kwonlyargs: out.append("*")
    for arg, df in zip(a.kwonlyargs, a.kw_defaults):
        s = arg.arg
        if df is not None: s += "=" + ast.unparse(df)
        out.append(s)
    if a.kwarg: out.append("**" + a.kwarg.arg)
    return ", ".join(out)
def find(node, qual):
    parts = qual.split(".")
    cur = [node]
    for p in parts:
        nxt = []
        for n in cur:
            for c in ast.iter_child_nodes(n):
                if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and c.name == p:
                    nxt.append(c)
        cur = nxt
    return cur
for q in names:
    hits = find(tree, q)
    if not hits:
        print(f"{rev} {path}::{q} -> NOT FOUND"); continue
    for h in hits:
        if isinstance(h, ast.ClassDef):
            print(f"{rev} {path}::{q} class bases={[ast.unparse(b) for b in h.bases]}")
        else:
            print(f"{rev} {path}::{q}({args_of(h)})")
