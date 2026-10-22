import ast,sys,subprocess
def names(tag,path):
    src=subprocess.check_output(['git','show',f'{tag}:{path}'],text=True)
    t=ast.parse(src);out=set()
    for n in t.body:
        if isinstance(n,ast.ImportFrom):
            for a in n.names: out.add(a.asname or a.name)
        elif isinstance(n,ast.Import):
            for a in n.names: out.add((a.asname or a.name).split('.')[0])
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)): out.add(n.name)
        elif isinstance(n,ast.Assign):
            for x in n.targets:
                if isinstance(x,ast.Name): out.add(x.id)
    return out
o=names('v0.8.2','cirq/__init__.py'); n=names('v0.13.1','cirq-core/cirq/__init__.py')
print(len(o),len(n)); print(sorted(o-n))
