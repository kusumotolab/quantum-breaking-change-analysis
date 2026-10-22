import ast, subprocess, sys
L='/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__dimod-0.9.16-0.10.6__r3/library'
def git(*a): return subprocess.run(['git','-C',L,*a],capture_output=True,text=True).stdout
def collect(tag):
    d={}
    for p in git('ls-tree','-r','--name-only',tag,'dimod').split():
        if not p.endswith('.py'): continue
        try: t=ast.parse(git('show',f'{tag}:{p}'))
        except Exception: continue
        mod=p[:-3].replace('/','.').removesuffix('.__init__')
        names={}
        for n in t.body:
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)): names[n.name]=n
            elif isinstance(n,ast.ClassDef):
                names[n.name]=n
                for m in n.body:
                    if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef)): names[n.name+'.'+m.name]=m
            elif isinstance(n,ast.Assign):
                for x in n.targets:
                    if isinstance(x,ast.Name): names[x.id]=n
            elif isinstance(n,(ast.Import,ast.ImportFrom)):
                for a in n.names: names[(a.asname or a.name).split('.')[0]]=n
        d[mod]=names
    return d
o=collect('0.9.16'); n=collect('0.10.6')
def sig(f):
    a=f.args
    return ast.unparse(a)
for mod in sorted(o):
    if mod not in n: print('MODULE GONE',mod); continue
    for k,v in o[mod].items():
        if k.split('.')[0].startswith('_') and not k.startswith('__init__'): continue
        if k not in n[mod]: print('REMOVED',mod,k); continue
        w=n[mod][k]
        if isinstance(v,ast.FunctionDef) and isinstance(w,ast.FunctionDef) and sig(v)!=sig(w):
            print('SIG',mod,k,'|',sig(v),'=>',sig(w))
