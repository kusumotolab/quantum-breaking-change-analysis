import ast,subprocess,sys
def files(t):
    return [l for l in subprocess.run(['git','ls-tree','-r','--name-only',t,'qiskit'],capture_output=True,text=True).stdout.split() if l.endswith('.py')]
def names(t,f):
    src=subprocess.run(['git','show',f'{t}:{f}'],capture_output=True,text=True).stdout
    try: tree=ast.parse(src)
    except Exception: return None
    s=set()
    for n in tree.body:
        if isinstance(n,(ast.Import,ast.ImportFrom)):
            for a in n.names:
                if a.name!='*': s.add((a.asname or a.name).split('.')[0])
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)): s.add(n.name)
        elif isinstance(n,ast.Assign):
            for tg in n.targets:
                if isinstance(tg,ast.Name): s.add(tg.id)
    return s
old=set(files('0.25.0'));new=set(files('1.0.1'))
for f in sorted(old&new):
    if not f.endswith('__init__.py'): continue
    a=names('0.25.0',f);b=names('1.0.1',f)
    if a is None or b is None: continue
    gone=sorted(x for x in a-b if not x.startswith('_'))
    if gone: print(f, gone)
