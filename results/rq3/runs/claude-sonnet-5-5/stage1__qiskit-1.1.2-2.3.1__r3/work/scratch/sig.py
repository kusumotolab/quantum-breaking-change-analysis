import ast,subprocess,sys
L='library'
def sig(tag,path,qn):
    try: src=subprocess.check_output(['git','-C',L,'show',f'{tag}:{path}'],stderr=subprocess.DEVNULL).decode()
    except Exception: return 'FILE-MISSING'
    t=ast.parse(src);node=t
    for part in qn.split('.'):
        found=None
        for n in ast.walk(node) if node is t else node.body:
            if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==part: found=n;break
        if not found: return 'NOT-FOUND'
        node=found
    if isinstance(node,ast.ClassDef):
        for n in node.body:
            if isinstance(n,ast.FunctionDef) and n.name=='__init__': node=n;break
        else: return 'class-no-init'
    a=node.args;out=[]
    pos=a.posonlyargs+a.args;d=[None]*(len(pos)-len(a.defaults))+list(a.defaults)
    for x,df in zip(pos,d): out.append(x.arg+('='+ast.unparse(df) if df is not None else ''))
    if a.vararg: out.append('*'+a.vararg.arg)
    elif a.kwonlyargs: out.append('*')
    for x,df in zip(a.kwonlyargs,a.kw_defaults): out.append(x.arg+('='+ast.unparse(df) if df is not None else ''))
    if a.kwarg: out.append('**'+a.kwarg.arg)
    return '('+', '.join(out)+')'
for spec in sys.argv[1:]:
    p,q=spec.split('::')
    for t in ('1.1.2','2.3.1'): print(t,q,sig(t,p,q))
