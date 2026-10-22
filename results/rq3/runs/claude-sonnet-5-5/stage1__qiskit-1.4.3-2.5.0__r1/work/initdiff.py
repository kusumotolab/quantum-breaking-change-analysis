import ast,subprocess,sys
def files(tag):
    return [f for f in subprocess.check_output(['git','ls-tree','-r','--name-only',tag,'qiskit'],text=True).split('\n') if f.endswith('__init__.py')]
def names(tag,f):
    try: src=subprocess.check_output(['git','show',f'{tag}:{f}'],text=True,stderr=subprocess.DEVNULL)
    except Exception: return None
    t=ast.parse(src); s=set()
    for n in ast.walk(t):
        if isinstance(n,(ast.Import,ast.ImportFrom)):
            for a in n.names: s.add((a.asname or a.name).split('.')[0])
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)): s.add(n.name)
        elif isinstance(n,ast.Assign):
            for tg in n.targets:
                if isinstance(tg,ast.Name): s.add(tg.id)
                if isinstance(tg,ast.Name) and tg.id=='__all__' and isinstance(n.value,(ast.List,ast.Tuple)):
                    for e in n.value.elts:
                        if isinstance(e,ast.Constant): s.add(e.value)
    return {x for x in s if not x.startswith('_')}
for f in sorted(files('1.4.3')):
    o=names('1.4.3',f); n=names('2.5.0',f)
    if n is None: continue
    rem=sorted(o-n)
    if rem: print(f.replace('/__init__.py','').replace('/','.'),rem)
