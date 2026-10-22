import ast,subprocess,sys
def sig(tag,path,qual):
    try:src=subprocess.check_output(['git','show',f'{tag}:{path}'],stderr=subprocess.DEVNULL).decode()
    except: return 'NOFILE'
    t=ast.parse(src);cur=t
    for part in qual.split('.'):
        for n in ast.walk(cur):
            if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==part: cur=n;break
        else: return 'MISSING'
    if isinstance(cur,ast.ClassDef): return 'CLASS'
    a=cur.args
    out=[]
    pos=a.posonlyargs+a.args
    d=[None]*(len(pos)-len(a.defaults))+list(a.defaults)
    for x,df in zip(pos,d): out.append(x.arg+('='+ast.unparse(df) if df is not None else ''))
    if a.vararg: out.append('*'+a.vararg.arg)
    for x,df in zip(a.kwonlyargs,a.kw_defaults): out.append(x.arg+('='+ast.unparse(df) if df is not None else ''))
    if a.kwarg: out.append('**'+a.kwarg.arg)
    return ', '.join(out)
for spec in sys.argv[1:]:
    path,qual=spec.split(':')
    for tag in ('0.23.1','1.1.0'): print(tag,qual,'(',sig(tag,path,qual),')')
