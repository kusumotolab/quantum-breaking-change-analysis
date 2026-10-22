import ast,subprocess,sys
L='library'
def sig(tag,path,qual):
    try: src=subprocess.check_output(['git','-C',L,'show',f'{tag}:{path}'],stderr=subprocess.DEVNULL).decode()
    except Exception: return 'NOFILE'
    t=ast.parse(src); parts=qual.split('.'); nodes=t.body
    n=None
    for p in parts:
        n=None
        for x in nodes:
            if getattr(x,'name',None)==p: n=x;break
        if n is None: return 'MISSING'
        nodes=getattr(n,'body',[])
    if isinstance(n,ast.ClassDef):
        for x in n.body:
            if getattr(x,'name',None)=='__init__': n=x;break
        else: return 'class (no __init__)'
    a=n.args; out=[]
    pos=a.posonlyargs+a.args; d=[None]*(len(pos)-len(a.defaults))+list(a.defaults)
    for p,df in zip(pos,d): out.append(p.arg+('='+ast.unparse(df) if df is not None else ''))
    if a.vararg: out.append('*'+a.vararg.arg)
    elif a.kwonlyargs: out.append('*')
    for p,df in zip(a.kwonlyargs,a.kw_defaults): out.append(p.arg+('='+ast.unparse(df) if df is not None else ''))
    if a.kwarg: out.append('**'+a.kwarg.arg)
    return ', '.join(out)
for spec in sys.argv[1:]:
    path,qual=spec.split('::')
    print(spec); print('  old:',sig('1.1.2',path,qual)); print('  new:',sig('2.3.1',path,qual))
