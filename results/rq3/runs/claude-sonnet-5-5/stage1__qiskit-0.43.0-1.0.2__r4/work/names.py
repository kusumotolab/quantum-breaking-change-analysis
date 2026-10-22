import sys,subprocess,re,ast
def names(tag,path):
    try:src=subprocess.check_output(['git','show',f'{tag}:{path}'],text=True,stderr=subprocess.DEVNULL)
    except Exception:return None
    t=ast.parse(src);out=set()
    for n in ast.walk(t):
        if isinstance(n,(ast.Import,ast.ImportFrom)):
            for a in n.names: out.add((a.asname or a.name).split('.')[0])
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n in t.body: out.add(n.name)
        elif isinstance(n,ast.Assign) and n in t.body:
            for x in n.targets:
                if isinstance(x,ast.Name): out.add(x.id)
    return out
p=sys.argv[1]
o=names('0.24.0',p);n=names('1.0.2',p)
print(p,'removed:',sorted(x for x in (o or []) if not x.startswith('_') and x not in (n or set())))
