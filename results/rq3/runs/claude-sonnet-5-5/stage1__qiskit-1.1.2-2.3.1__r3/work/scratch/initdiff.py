import ast,subprocess,sys
L='library'
def names(tag,path):
    try: src=subprocess.check_output(['git','-C',L,'show',f'{tag}:{path}'],stderr=subprocess.DEVNULL).decode()
    except Exception: return None
    t=ast.parse(src);out=set()
    for n in ast.walk(t):
        if isinstance(n,ast.ImportFrom):
            for a in n.names: out.add(a.asname or a.name)
        elif isinstance(n,ast.Import):
            for a in n.names: out.add((a.asname or a.name).split('.')[0])
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n in t.body: out.add(n.name)
        elif isinstance(n,ast.Assign) and n in t.body:
            for x in n.targets:
                if isinstance(x,ast.Name): out.add(x.id)
    return {x for x in out if not x.startswith('_')}
for p in sys.argv[1:]:
    a=names('1.1.2',p);b=names('2.3.1',p)
    if a is None or b is None: print(p,'missing',a is None,b is None);continue
    print(p,'REMOVED:',sorted(a-b))
