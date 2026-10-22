import ast,os,sys
def names(path):
    try: t=ast.parse(open(path,encoding='utf8').read())
    except Exception: return None
    s=set()
    for n in t.body:
        if isinstance(n,(ast.ImportFrom,ast.Import)):
            for a in n.names: s.add((a.asname or a.name).split('.')[0])
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)): s.add(n.name)
        elif isinstance(n,ast.Assign):
            for tg in n.targets:
                if isinstance(tg,ast.Name): s.add(tg.id)
    return s
for root,_,fs in os.walk('old/qiskit'):
    for f in fs:
        if f.endswith('.py'):
            p=os.path.join(root,f); q='new'+p[3:]
            o=names(p)
            if o is None: continue
            mod=p[4:-3].replace('/','.').replace('.__init__','')
            if not os.path.exists(q):
                if f=='__init__.py' or True: print('MODULE_GONE',mod)
                continue
            n=names(q) or set()
            miss=sorted(x for x in o-n if not x.startswith('_'))
            if miss and f=='__init__.py' or (miss and not f.startswith('_')):
                print('MISSING',mod,miss)
