import ast,subprocess,sys
lib='library'
def sigs(tag,path,names):
    src=subprocess.run(['git','-C',lib,'show',f'{tag}:{path}'],capture_output=True,text=True).stdout
    if not src: print(tag,path,'MISSING'); return
    t=ast.parse(src)
    for n in ast.walk(t):
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names:
            if isinstance(n,ast.ClassDef):
                for m in n.body:
                    if isinstance(m,ast.FunctionDef) and m.name=='__init__': n=m
            a=n.args
            ps=[x.arg for x in a.posonlyargs+a.args]
            d=[None]*(len(ps)-len(a.defaults))+[ast.unparse(x) for x in a.defaults]
            out=[f"{p}={v}" if v is not None else p for p,v in zip(ps,d)]
            if a.vararg: out.append('*'+a.vararg.arg)
            out+= [f"{k.arg}={ast.unparse(v) if v else ''}" for k,v in zip(a.kwonlyargs,a.kw_defaults)]
            if a.kwarg: out.append('**'+a.kwarg.arg)
            print(tag,path,n.name,'(',', '.join(out),')')
if __name__=='__main__':
    path=sys.argv[1]; names=set(sys.argv[2:])
    for t in ('1.4.4','2.2.0'): sigs(t,path,names)
