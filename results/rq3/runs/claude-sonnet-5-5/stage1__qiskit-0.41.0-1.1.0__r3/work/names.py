import ast,subprocess,sys
def names(tag,path):
    src=subprocess.run(['git','show',f'{tag}:{path}'],capture_output=True,text=True).stdout
    t=ast.parse(src);s=set()
    for n in ast.walk(t):
        if isinstance(n,ast.ImportFrom):
            for a in n.names: s.add(a.asname or a.name)
        elif isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n in t.body: s.add(n.name)
        elif isinstance(n,ast.Assign) and n in t.body:
            for x in n.targets:
                if isinstance(x,ast.Name): s.add(x.id)
    return s
p=sys.argv[1]
o=names('0.23.1',p);n=names('1.1.0',p)
print('REMOVED',sorted(o-n));print('ADDED',sorted(n-o))
