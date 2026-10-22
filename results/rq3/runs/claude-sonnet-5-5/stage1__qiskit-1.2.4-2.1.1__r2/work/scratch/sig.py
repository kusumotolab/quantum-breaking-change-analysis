import ast,subprocess,sys
def sig(tag,path,qual):
    try: src=subprocess.check_output(['git','show',f'{tag}:{path}'],stderr=subprocess.DEVNULL).decode()
    except Exception: return 'NOFILE'
    t=ast.parse(src); parts=qual.split('.'); nodes=t.body
    for i,p in enumerate(parts):
        for n in nodes:
            if getattr(n,'name',None)==p and isinstance(n,(ast.FunctionDef,ast.ClassDef)):
                if i==len(parts)-1:
                    if isinstance(n,ast.ClassDef):
                        return 'class bases=%s'%[ast.unparse(b) for b in n.bases]
                    a=n.args
                    return ast.unparse(a)
                nodes=n.body;break
        else: return 'MISSING'
for spec in sys.argv[1:]:
    path,qual=spec.split(':')
    for tag in ('1.2.4','2.1.1'): print(tag,qual,'->',sig(tag,path,qual))
