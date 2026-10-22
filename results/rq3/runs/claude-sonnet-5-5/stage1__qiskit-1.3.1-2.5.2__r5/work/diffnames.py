import ast,os,sys
def names(root):
    res={}
    for dp,dn,fn in os.walk(root+'/qiskit'):
        for f in fn:
            if not f.endswith('.py'): continue
            p=os.path.join(dp,f)
            mod=os.path.relpath(p,root)[:-3].replace('/','.')
            if mod.endswith('.__init__'): mod=mod[:-9]
            try: t=ast.parse(open(p,encoding='utf8').read())
            except Exception: continue
            s=set()
            def visit(body):
                for n in body:
                    if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)): s.add(n.name)
                    elif isinstance(n,ast.Assign):
                        for tg in n.targets:
                            if isinstance(tg,ast.Name): s.add(tg.id)
                    elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name): s.add(n.target.id)
                    elif isinstance(n,(ast.Import,ast.ImportFrom)):
                        for a in n.names: s.add((a.asname or a.name).split('.')[0])
                    elif isinstance(n,(ast.If,ast.Try)):
                        visit(n.body); visit(getattr(n,'orelse',[]))
                        for h in getattr(n,'handlers',[]): visit(h.body)
            visit(t.body)
            res[mod]=s
    return res
o=names('old'); n=names('new')
for m in sorted(o):
    if any(p.startswith('_') for p in m.split('.')[1:]) : continue
    if m not in n:
        print('MODULE GONE',m); continue
    gone=sorted(x for x in o[m]-n[m] if not x.startswith('_'))
    if gone: print(m,':',' '.join(gone))
