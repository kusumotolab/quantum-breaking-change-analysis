import ast,subprocess
def files(tag):
    return [f for f in subprocess.check_output(['git','ls-tree','-r','--name-only',tag,'qiskit'],text=True).split() if f.endswith('.py')]
def names(tag,f):
    try: src=subprocess.check_output(['git','show',f'{tag}:{f}'],text=True)
    except: return None
    t=ast.parse(src); s=set()
    for n in t.body:
        if isinstance(n,(ast.Import,ast.ImportFrom)):
            for a in n.names:
                nm=(a.asname or a.name).split('.')[0]
                if nm!='*': s.add(nm)
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)): s.add(n.name)
        elif isinstance(n,ast.Assign):
            for tg in n.targets:
                if isinstance(tg,ast.Name): s.add(tg.id)
    return {x for x in s if not x.startswith('_')}
import json
res={}
for f in files('1.1.2'):
    o=names('1.1.2',f); n=names('2.3.1',f)
    mod=f[:-3].replace('/','.')
    if n is None: continue   # whole module gone, handled elsewhere
    rem=sorted(o-n)
    if rem: res[mod]=rem
for k,v in res.items(): print(k,v)
