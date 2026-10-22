import ast,subprocess,sys
def src(tag,path):
    r=subprocess.run(['git','show',f'{tag}:{path}'],capture_output=True,text=True)
    return r.stdout if r.returncode==0 else None
def names(tag,mod):
    base=mod.replace('.','/')
    s=src(tag,base+'/__init__.py'); 
    if s is None: s=src(tag,base+'.py')
    if s is None: return None
    out=set()
    try: t=ast.parse(s)
    except Exception: return None
    def walk(body):
        for n in body:
            if isinstance(n,(ast.Import,ast.ImportFrom)):
                for a in n.names:
                    out.add((a.asname or a.name).split('.')[0])
            elif isinstance(n,(ast.FunctionDef,ast.ClassDef)): out.add(n.name)
            elif isinstance(n,ast.Assign):
                for tg in n.targets:
                    if isinstance(tg,ast.Name): out.add(tg.id)
            elif isinstance(n,(ast.If,ast.Try)):
                walk(n.body); walk(getattr(n,'orelse',[]))
                for h in getattr(n,'handlers',[]): walk(h.body)
    walk(t.body)
    return {x for x in out if not x.startswith('_')}
for m in sys.argv[1:]:
    a=names('0.23.2',m); b=names('1.3.2',m)
    if a is None: print(m,'OLD missing'); continue
    if b is None: print(m,'NEW MODULE GONE'); continue
    rem=sorted(a-b)
    print(m,'REMOVED:',' '.join(rem))
