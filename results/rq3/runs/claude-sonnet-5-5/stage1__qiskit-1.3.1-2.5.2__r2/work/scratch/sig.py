import ast,subprocess,sys
lib='library'
def sig(tag,path,qual):
    try: src=subprocess.check_output(['git','-C',lib,'show',f'{tag}:{path}'],text=True,stderr=subprocess.DEVNULL)
    except Exception: return 'FILE-MISSING'
    t=ast.parse(src); parts=qual.split('.'); node=t
    for p in parts:
        for n in ast.walk(node) if node is t else node.body:
            if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==p: node=n;break
        else: return 'ABSENT'
    if isinstance(node,ast.ClassDef):
        return 'class bases='+','.join(ast.unparse(b) for b in node.bases)
    a=node.args
    return ast.unparse(a)
for spec in sys.argv[1:]:
    path,qual=spec.split('::')
    print('##',spec)
    for tag in ('1.3.1','2.5.2'): print(' ',tag,':',sig(tag,path,qual))
