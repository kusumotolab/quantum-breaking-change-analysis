import ast,subprocess,sys
def names(tag,path):
    src=subprocess.check_output(['git','show',f'{tag}:{path}'],text=True)
    t=ast.parse(src); s=set()
    for n in ast.walk(t):
        if isinstance(n,ast.ImportFrom) or isinstance(n,ast.Import):
            for a in n.names: s.add((a.asname or a.name).split('.')[0])
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)): s.add(n.name)
        elif isinstance(n,ast.Assign):
            for x in n.targets:
                if isinstance(x,ast.Name): s.add(x.id)
    return s
if __name__=='__main__':
    a=names(sys.argv[1],sys.argv[2]); b=names(sys.argv[3],sys.argv[4])
    print(sorted(a-b))
