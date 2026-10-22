import ast,subprocess,sys
def sig(tag,path,name,cls=None):
    try: src=subprocess.check_output(['git','show',f'{tag}:{path}'],text=True,stderr=subprocess.DEVNULL)
    except Exception: return 'NOFILE'
    t=ast.parse(src)
    body=t.body
    if cls:
        c=[n for n in body if isinstance(n,ast.ClassDef) and n.name==cls]
        if not c: return 'NOCLASS'
        body=c[0].body
    for n in body:
        if isinstance(n,ast.FunctionDef) and n.name==name:
            a=n.args; ps=[x.arg for x in a.posonlyargs+a.args]; d=len(a.defaults)
            out=[]
            for i,p in enumerate(ps):
                j=i-(len(ps)-d)
                out.append(p+('='+ast.unparse(a.defaults[j]) if j>=0 else ''))
            if a.vararg: out.append('*'+a.vararg.arg)
            for k,dv in zip(a.kwonlyargs,a.kw_defaults): out.append(k.arg+('='+ast.unparse(dv) if dv else ''))
            if a.kwarg: out.append('**'+a.kwarg.arg)
            return ', '.join(out)
    return 'NOTFOUND'
if __name__=='__main__':
    path,name=sys.argv[1],sys.argv[2]; cls=sys.argv[3] if len(sys.argv)>3 else None
    for t in ('1.1.2','2.3.1'): print(t,sig(t,path,name,cls))
