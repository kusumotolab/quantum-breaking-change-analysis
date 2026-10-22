import ast,subprocess,sys
L="/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__pennylane-0.14.1-0.15.1__r4/library"
def tree(tag):
    out=subprocess.run(["git","-C",L,"ls-tree","-r","--name-only",tag,"pennylane"],capture_output=True,text=True).stdout.split()
    return {f for f in out if f.endswith(".py") and "/tests/" not in f}
def names(tag,f):
    try: src=subprocess.run(["git","-C",L,"show",f"{tag}:{f}"],capture_output=True,text=True).stdout
    except: return None
    t=ast.parse(src);r={}
    for n in t.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)):
            r[n.name]=(type(n).__name__,[a.arg for a in n.args.args]+[a.arg for a in n.args.kwonlyargs] if isinstance(n,ast.FunctionDef) else [m.name for m in n.body if isinstance(m,ast.FunctionDef)])
        elif isinstance(n,ast.Assign):
            for x in n.targets:
                if isinstance(x,ast.Name): r[x.id]=("var",None)
        elif isinstance(n,(ast.Import,ast.ImportFrom)):
            for a in n.names: r[(a.asname or a.name).split('.')[0]]=("import",None)
    return r
O,N="v0.14.1","v0.15.1"
to,tn=tree(O),tree(N)
for f in sorted(to&tn):
    if f.startswith("pennylane/devices/tests") : continue
    a,b=names(O,f),names(N,f)
    for k,v in a.items():
        if k.startswith("__") : continue
        if k not in b: print(f,"REMOVED",k,v[0])
        elif v[0]!="import" and v!=b[k] and v[0]!="var":
            if v[0]=="FunctionDef":
                print(f,"SIG",k,v[1],"->",b[k][1])
            else:
                rm=set(v[1])-set(b[k][1])
                if rm: print(f,"METHODS-REMOVED",k,sorted(rm))
