import ast,subprocess,sys
L='/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__cirq-0.8.2-0.13.1__r2/library'
def names(tag,path):
    try: src=subprocess.check_output(['git','-C',L,'show',f'{tag}:{path}'],stderr=subprocess.DEVNULL).decode()
    except Exception: return None
    s=set()
    for n in ast.walk(ast.parse(src)):
        if isinstance(n,ast.ImportFrom):
            for a in n.names: s.add(a.asname or a.name)
        elif isinstance(n,ast.Import):
            for a in n.names: s.add((a.asname or a.name).split('.')[0])
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)): s.add(n.name)
        elif isinstance(n,ast.Assign):
            for t in n.targets:
                if isinstance(t,ast.Name): s.add(t.id)
    return s
old,new,op,np_=sys.argv[1:5]
a=names('v0.8.2',op); b=names('v0.13.1',np_)
print(len(a),len(b) if b else None)
print(sorted(a-b))
