import ast,subprocess,sys
L='library'
def names(tag,path):
    r=subprocess.run(['git','-C',L,'show',f'{tag}:{path}'],capture_output=True,text=True)
    if r.returncode: return None
    t=ast.parse(r.stdout); s=set()
    for n in ast.walk(t):
        if isinstance(n,(ast.ImportFrom,ast.Import)):
            for a in n.names: s.add((a.asname or a.name).split('.')[0])
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)): s.add(n.name)
        elif isinstance(n,ast.Assign):
            for x in n.targets:
                if isinstance(x,ast.Name): s.add(x.id)
    return {x for x in s if not x.startswith('_')}
for p in sys.argv[1:]:
    o=names('0.23.2',p+'/__init__.py'); n=names('1.3.2',p+'/__init__.py')
    if o is None or n is None: print(p,'missing',o is None,n is None); continue
    print(p,'REMOVED:',' '.join(sorted(o-n)))
