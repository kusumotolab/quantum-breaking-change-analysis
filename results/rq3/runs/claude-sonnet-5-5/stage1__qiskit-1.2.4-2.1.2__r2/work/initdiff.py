import ast,subprocess
def names(tag,path):
    try: s=subprocess.check_output(['git','-C','library','show',f'{tag}:{path}'],text=True,stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError: return None
    out=set()
    for n in ast.walk(ast.parse(s)):
        if isinstance(n,ast.ImportFrom):
            for a in n.names: out.add(a.asname or a.name)
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.col_offset==0: out.add(n.name)
        elif isinstance(n,ast.Assign):
            for t in n.targets:
                if isinstance(t,ast.Name): out.add(t.id)
    return out
files=subprocess.check_output(['git','-C','library','ls-tree','-r','--name-only','1.2.4','qiskit'],text=True).split()
for f in files:
    if not f.endswith('__init__.py') or '/_' in f.replace('__init__','') : continue
    o=names('1.2.4',f); n=names('2.1.2',f)
    if o is None: continue
    if n is None: print('MODULE GONE',f);continue
    gone=sorted(x for x in o-n if not x.startswith('_'))
    if gone: print(f,gone)
