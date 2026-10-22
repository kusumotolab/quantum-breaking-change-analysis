import ast,subprocess
L='/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__dimod-0.9.16-0.10.6__r3/library'
def cls(tag,path,name):
    s=subprocess.run(['git','-C',L,'show',f'{tag}:{path}'],capture_output=True,text=True).stdout
    t=ast.parse(s)
    for n in t.body:
        if isinstance(n,ast.ClassDef) and n.name==name:
            return {m.name:ast.unparse(m.args) for m in n.body if isinstance(m,ast.FunctionDef) and not m.name.startswith('_')} | {m.name:'' for m in n.body if isinstance(m,ast.FunctionDef) and m.name in('__init__',)}
o=cls('0.9.16','dimod/binary_quadratic_model.py','BinaryQuadraticModel')
n=cls('0.10.6','dimod/binary/binary_quadratic_model.py','BinaryQuadraticModel')
for k in sorted(o):
    if k not in n: print('GONE',k)
    elif o[k]!=n[k]: print('SIG',k,o[k],'=>',n[k])
