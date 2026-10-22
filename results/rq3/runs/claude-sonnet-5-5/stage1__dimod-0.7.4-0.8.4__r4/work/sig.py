import ast,os,sys,json
def sig(f):
    a=f.args; p=[x.arg for x in a.posonlyargs+a.args]; d=len(a.defaults)
    out=[]
    for i,x in enumerate(p):
        k=i-(len(p)-d)
        out.append(x+('='+ast.unparse(a.defaults[k]) if k>=0 else ''))
    if a.vararg: out.append('*'+a.vararg.arg)
    for x,dv in zip(a.kwonlyargs,a.kw_defaults): out.append(x.arg+('='+ast.unparse(dv) if dv else ''))
    if a.kwarg: out.append('**'+a.kwarg.arg)
    return '('+', '.join(out)+')'
def scan(root):
    r={}
    for dp,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith('.py'): continue
            p=os.path.join(dp,f); m=os.path.relpath(p,root)[:-3].replace('/','.')
            t=ast.parse(open(p).read())
            for n in t.body:
                if isinstance(n,(ast.FunctionDef,ast.ClassDef)):
                    if isinstance(n,ast.FunctionDef): r[m+'.'+n.name]=sig(n)
                    else:
                        r[m+'.'+n.name]='class('+','.join(ast.unparse(b) for b in n.bases)+')'
                        for c in n.body:
                            if isinstance(c,ast.FunctionDef):
                                dec=[ast.unparse(x) for x in c.decorator_list]
                                r[m+'.'+n.name+'.'+c.name]=sig(c)+(' '+' '.join('@'+x for x in dec) if dec else '')
    return r
o=scan(sys.argv[1]);n=scan(sys.argv[2])
for k in sorted(o):
    if k not in n: print('GONE',k)
    elif o[k]!=n[k]: print('CHG ',k,o[k],'=>',n[k])
