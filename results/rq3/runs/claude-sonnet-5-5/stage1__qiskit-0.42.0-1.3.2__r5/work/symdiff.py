import ast,os,sys
def modfile(root,mod):
    p=os.path.join(root,*mod.split('.'))
    if os.path.isdir(p): return os.path.join(p,'__init__.py')
    return p+'.py' if os.path.exists(p+'.py') else None
def names(root,mod,seen=None):
    seen=seen or set()
    if mod in seen: return set()
    seen.add(mod)
    f=modfile(root,mod)
    if not f or not os.path.exists(f): return None
    try: t=ast.parse(open(f).read())
    except Exception: return set()
    ispkg=f.endswith('__init__.py')
    out=set()
    for n in t.body:
        for sub in ([n]+(n.body if isinstance(n,(ast.If,ast.Try)) else [])+(sum([h.body for h in n.handlers],[]) if isinstance(n,ast.Try) else [])):
            if isinstance(sub,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)): out.add(sub.name)
            elif isinstance(sub,ast.Assign):
                for tg in sub.targets:
                    if isinstance(tg,ast.Name): out.add(tg.id)
            elif isinstance(sub,ast.AnnAssign) and isinstance(sub.target,ast.Name): out.add(sub.target.id)
            elif isinstance(sub,ast.Import):
                for a in sub.names: out.add((a.asname or a.name).split('.')[0])
            elif isinstance(sub,ast.ImportFrom):
                if sub.level:
                    base=mod.split('.') if ispkg else mod.split('.')[:-1]
                    base=base[:len(base)-(sub.level-1)]
                    full='.'.join(base+([sub.module] if sub.module else []))
                else: full=sub.module or ''
                for a in sub.names:
                    if a.name=='*':
                        r=names(root,full,seen)
                        if r: out|=r
                    else: out.add(a.asname or a.name)
    # submodules visible as attributes
    d=os.path.join(root,*mod.split('.'))
    if ispkg:
        for e in os.listdir(d):
            if e.endswith('.py') and e!='__init__.py': out.add(e[:-3]+'#sub')
            elif os.path.isdir(os.path.join(d,e)) and not e.startswith('__'): out.add(e+'#sub')
    return {x for x in out if not x.startswith('_')}
mods=sys.argv[1:]
for m in mods:
    o=names('src_old',m); n=names('src_new',m)
    if o is None: print(m,'MISSING OLD'); continue
    if n is None: print(m,'MODULE GONE (new)'); continue
    print('==',m,'removed:',sorted(o-n))
