import ast, subprocess, sys
REPO = sys.argv[1]
def git(*a): return subprocess.run(["git","-C",REPO,*a],capture_output=True,check=True).stdout.decode()
def defs(tag, path):
    try: tree = ast.parse(git("show", f"{tag}:{path}"))
    except subprocess.CalledProcessError: return None
    out = {}
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and not n.name.startswith("_"):
            a = n.args
            out[n.name] = [x.arg for x in a.posonlyargs + a.args] + ["*"+a.vararg.arg if a.vararg else ""] + [x.arg for x in a.kwonlyargs] + (["**"+a.kwarg.arg] if a.kwarg else []) + ["defaults=%d" % len(a.defaults)]
        elif isinstance(n, ast.ClassDef) and not n.name.startswith("_"):
            out[n.name] = "class"
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name) and not t.id.startswith("_"): out[t.id] = "const"
    return out
for leaf in ["json", "bson", "coo"]:
    o = defs("0.7.4", f"dimod/io/{leaf}.py"); nw = defs("0.8.4", f"dimod/serialization/{leaf}.py")
    print("###", leaf)
    for k in sorted(set(o) | set(nw)):
        if o.get(k) != nw.get(k): print("  differs:", k, "old=", o.get(k), "new=", nw.get(k))
