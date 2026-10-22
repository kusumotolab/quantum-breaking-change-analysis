import ast, subprocess, sys
lib = sys.argv[1]; old, new = sys.argv[2], sys.argv[3]
def names(tag, path):
    try:
        src = subprocess.run(["git","-C",lib,"show",f"{tag}:{path}"],capture_output=True,text=True,check=True).stdout
    except subprocess.CalledProcessError:
        return None
    t = ast.parse(src); s=set()
    for n in ast.walk(t):
        if isinstance(n,(ast.Import,ast.ImportFrom)):
            for a in n.names: s.add((a.asname or a.name).split(".")[0])
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n in t.body: s.add(n.name)
    for n in t.body:
        if isinstance(n,ast.Assign):
            for tg in n.targets:
                if isinstance(tg,ast.Name): s.add(tg.id)
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)): s.add(n.name)
    return s
for p in sys.argv[4:]:
    a,b = names(old,p), names(new,p)
    if a is None or b is None: print(p,"missing", a is None, b is None); continue
    print(p, "REMOVED:", sorted(x for x in a-b if not x.startswith("_") or x.startswith("__qi")))
