import subprocess,ast,sys
L='.'
def allnames(tag,path):
    src=subprocess.run(['git','show',f'{tag}:{path}'],capture_output=True,text=True).stdout
    if not src: return None
    t=ast.parse(src);n=set()
    for x in ast.walk(t):
        if isinstance(x,(ast.ImportFrom,ast.Import)):
            for a in x.names: n.add((a.asname or a.name).split('.')[0])
        elif isinstance(x,(ast.ClassDef,ast.FunctionDef)) and x in t.body: n.add(x.name)
        elif isinstance(x,ast.Assign) and x in t.body:
            for tg in x.targets:
                if isinstance(tg,ast.Name): n.add(tg.id)
                if isinstance(tg,ast.Name) and tg.id=='__all__':
                    try:
                        n|=set(ast.literal_eval(x.value))
                    except Exception: pass
    return n
for p in sys.argv[1:]:
    a=allnames('1.4.3',p);b=allnames('2.5.0',p)
    print(p, 'removed:',sorted(a-b) if a and b else (a is None, b is None))
