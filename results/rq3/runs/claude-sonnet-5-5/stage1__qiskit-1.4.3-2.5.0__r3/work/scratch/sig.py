import subprocess,sys,ast
L='library'
def show(tag,path):
    r=subprocess.run(['git','-C',L,'show',f'{tag}:{path}'],capture_output=True,text=True)
    return r.stdout if r.returncode==0 else None
def fmt(fn):
    a=fn.args; out=[]
    pos=a.posonlyargs+a.args; d=[None]*(len(pos)-len(a.defaults))+list(a.defaults)
    for x,df in zip(pos,d): out.append(x.arg+('='+ast.unparse(df) if df is not None else ''))
    if a.vararg: out.append('*'+a.vararg.arg)
    elif a.kwonlyargs: out.append('*')
    for x,df in zip(a.kwonlyargs,a.kw_defaults): out.append(x.arg+('='+ast.unparse(df) if df is not None else ''))
    if a.kwarg: out.append('**'+a.kwarg.arg)
    return ', '.join(out)
def find(tree,qual):
    parts=qual.split('.'); nodes=tree.body
    n=None
    for p in parts:
        n=next((x for x in nodes if getattr(x,'name',None)==p),None)
        if n is None: return None
        nodes=getattr(n,'body',[])
    return n
for spec in sys.argv[1:]:
    path,qual=spec.split(':')
    for tag in ('1.4.3','2.5.0'):
        src=show(tag,path)
        if src is None: print(tag,spec,'FILE MISSING'); continue
        n=find(ast.parse(src),qual)
        print(tag,qual, 'MISSING' if n is None else fmt(n) if hasattr(n,'args') else 'class')
