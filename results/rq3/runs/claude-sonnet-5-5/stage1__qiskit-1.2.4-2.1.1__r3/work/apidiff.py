import ast,os,sys,json
def collect(root):
    mods={}
    for dp,dn,fn in os.walk(os.path.join(root,'qiskit')):
        for f in fn:
            if not f.endswith('.py'): continue
            p=os.path.join(dp,f); rel=os.path.relpath(p,root)[:-3].replace(os.sep,'.')
            if rel.endswith('.__init__'): rel=rel[:-9]
            if any(s.startswith('_') for s in rel.split('.')[1:]): continue
            if '.tests' in rel or rel.endswith('.test'): continue
            try: t=ast.parse(open(p,encoding='utf8').read())
            except Exception: continue
            names={}
            def sig(fn):
                a=fn.args; out=[]
                pos=a.posonlyargs+a.args; nd=len(pos)-len(a.defaults)
                for i,x in enumerate(pos):
                    d=a.defaults[i-nd] if i>=nd else None
                    out.append(x.arg+('='+ast.unparse(d) if d is not None else ''))
                if a.vararg: out.append('*'+a.vararg.arg)
                for x,d in zip(a.kwonlyargs,a.kw_defaults): out.append('kw:'+x.arg+('='+ast.unparse(d) if d is not None else ''))
                if a.kwarg: out.append('**'+a.kwarg.arg)
                return '('+', '.join(out)+')'
            for n in t.body:
                if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and not n.name.startswith('_'): names[n.name]='def'+sig(n)
                elif isinstance(n,ast.ClassDef) and not n.name.startswith('_'):
                    names[n.name]='class('+','.join(ast.unparse(b) for b in n.bases)+')'
                    for m in n.body:
                        if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef)) and (not m.name.startswith('_') or m.name=='__init__'):
                            names[n.name+'.'+m.name]='def'+sig(m)
                elif isinstance(n,(ast.Import,ast.ImportFrom)):
                    for al in n.names:
                        nm=al.asname or al.name.split('.')[0]
                        if not nm.startswith('_') and nm!='*': names.setdefault(nm,'import')
                elif isinstance(n,ast.Assign):
                    for tg in n.targets:
                        if isinstance(tg,ast.Name) and not tg.id.startswith('_'): names[tg.id]='var'
            mods[rel]=names
    return mods
o=collect('work/src_old'); n=collect('work/src_new')
json.dump({'old':o,'new':n},open('work/api.json','w'))
rm=[m for m in o if m not in n]
print('REMOVED MODULES',len(rm)); print('\n'.join(sorted(rm)))
