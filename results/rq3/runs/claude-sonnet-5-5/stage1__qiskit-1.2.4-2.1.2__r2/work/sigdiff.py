import ast,subprocess,sys
repo='library'
def sig(tag,path,qual):
    try: src=subprocess.check_output(['git','-C',repo,'show',f'{tag}:{path}'],text=True,stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError: return 'NOFILE'
    t=ast.parse(src); node=t
    for part in qual.split('.'):
        for n in ast.walk(node) if node is t else node.body:
            if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==part: node=n;break
        else: return 'MISSING'
    if isinstance(node,ast.ClassDef):
        for n in node.body:
            if isinstance(n,ast.FunctionDef) and n.name=='__init__': node=n;break
        else: return 'class-no-init'
    a=node.args; out=[]
    pos=a.posonlyargs+a.args; d=[None]*(len(pos)-len(a.defaults))+list(a.defaults)
    for p,df in zip(pos,d): out.append(p.arg+('='+ast.unparse(df) if df is not None else ''))
    if a.vararg: out.append('*'+a.vararg.arg)
    for p,df in zip(a.kwonlyargs,a.kw_defaults): out.append('kw:'+p.arg+('='+ast.unparse(df) if df is not None else ''))
    if a.kwarg: out.append('**'+a.kwarg.arg)
    return ', '.join(out)
for spec in sys.argv[1:]:
    path,qual=spec.split(':')
    print(spec);print('  old:',sig('1.2.4',path,qual));print('  new:',sig('2.1.2',path,qual))
