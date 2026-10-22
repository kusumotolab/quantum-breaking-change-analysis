import ast,subprocess,sys
def get(tag,path):
    r=subprocess.run(['git','show',f'{tag}:{path}'],capture_output=True,text=True)
    return ast.parse(r.stdout) if r.returncode==0 else None
for spec in sys.argv[1:]:
    path,cls=spec.split(':')
    res=[]
    for tag in ('0.23.2','1.3.2'):
        t=get(tag,path); s=set()
        if t:
            for n in ast.walk(t):
                if isinstance(n,ast.ClassDef) and n.name==cls:
                    for m in n.body:
                        if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef)): s.add(m.name)
                        elif isinstance(m,ast.Assign):
                            s|={x.id for x in m.targets if isinstance(x,ast.Name)}
        res.append(s)
    print(spec,'REMOVED:',sorted(x for x in res[0]-res[1] if not x.startswith('_') or x in('__getitem__','__call__','__init__')))
