import ast,subprocess,sys
def names(tag,path):
    try:src=subprocess.check_output(['git','show',f'{tag}:{path}'],stderr=subprocess.DEVNULL).decode()
    except: return None
    t=ast.parse(src);s=set()
    for n in ast.walk(t):
        if isinstance(n,(ast.ImportFrom,ast.Import)):
            for a in n.names:s.add((a.asname or a.name).split('.')[0])
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n in t.body:s.add(n.name)
    for n in t.body:
        if isinstance(n,ast.Assign):
            for x in n.targets:
                if isinstance(x,ast.Name):s.add(x.id)
    return s
if __name__=='__main__':
    p=sys.argv[1]
    o=names('0.23.1',p);n=names('1.1.0',p) or set()
    print(sorted(x for x in o-n if not x.startswith('_')))
