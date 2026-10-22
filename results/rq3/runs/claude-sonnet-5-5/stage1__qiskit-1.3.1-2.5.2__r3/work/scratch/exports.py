import ast,subprocess,sys
L='library'
def files(t):
    return [f for f in subprocess.check_output(['git','-C',L,'ls-tree','-r','--name-only',t,'--','qiskit']).decode().split() if f.endswith('__init__.py') and '/test' not in f]
def names(t,f):
    try: src=subprocess.check_output(['git','-C',L,'show',f'{t}:{f}']).decode()
    except Exception: return None
    try: tree=ast.parse(src)
    except Exception: return None
    s=set()
    for n in tree.body:
        if isinstance(n,(ast.ImportFrom,ast.Import)):
            for a in n.names:
                nm=(a.asname or a.name).split('.')[0]
                if nm!='*':s.add(nm)
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)): s.add(n.name)
        elif isinstance(n,ast.Assign):
            for t_ in n.targets:
                if isinstance(t_,ast.Name): s.add(t_.id)
        elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name): s.add(n.target.id)
    return s
for f in files('1.3.1'):
    a=names('1.3.1',f); b=names('2.5.2',f)
    if a is None: continue
    if b is None:
        print(f"MODULE GONE {f}"); continue
    miss=sorted(x for x in a-b if not x.startswith('__'))
    if miss: print(f, miss)
