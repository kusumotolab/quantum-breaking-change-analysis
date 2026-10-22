import ast,sys,json
def names(path):
    t=ast.parse(open(path).read()); s=set()
    for n in ast.walk(t):
        if isinstance(n,ast.ImportFrom):
            for a in n.names: s.add(a.asname or a.name)
        elif isinstance(n,ast.Import):
            for a in n.names: s.add((a.asname or a.name).split('.')[0])
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)): s.add(n.name)
        elif isinstance(n,ast.Assign):
            for x in n.targets:
                if isinstance(x,ast.Name): s.add(x.id)
    return s
o=names(sys.argv[1]);n=names(sys.argv[2])
print(sorted(o-n))
