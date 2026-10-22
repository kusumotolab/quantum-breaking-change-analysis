import ast,sys,subprocess
def names(tag,path):
    src=subprocess.check_output(['git','show',f'{tag}:{path}']).decode()
    out={}
    for n in ast.walk(ast.parse(src)):
        if isinstance(n,(ast.ImportFrom,)):
            for a in n.names: out[a.asname or a.name]=(n.module,n.level)
        elif isinstance(n,ast.Import):
            for a in n.names: out[(a.asname or a.name).split('.')[0]]=a.name
    return out
o=names('v0.8.2','cirq/__init__.py'); n=names('v0.13.1','cirq-core/cirq/__init__.py')
for k in sorted(set(o)-set(n)): print(k,o[k])
