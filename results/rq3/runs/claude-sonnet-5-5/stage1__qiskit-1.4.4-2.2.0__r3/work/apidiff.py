import ast,subprocess
lib='library'
def files(tag):
    return set(f for f in subprocess.run(['git','-C',lib,'ls-tree','-r','--name-only',tag,'qiskit'],capture_output=True,text=True).stdout.split() if f.endswith('.py'))
def names(tag,f):
    s=subprocess.run(['git','-C',lib,'show',f'{tag}:{f}'],capture_output=True,text=True).stdout
    try: t=ast.parse(s)
    except Exception: return None
    r={}
    for n in t.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and not n.name.startswith('_'):
            r[n.name]=[m.name for m in n.body if isinstance(m,ast.FunctionDef) and not m.name.startswith('_')] if isinstance(n,ast.ClassDef) else []
    return r
o=files('1.4.4'); n=files('2.2.0')
for f in sorted(o&n):
    if '/pulse/' in f or 'visualization/pulse' in f: continue
    a=names('1.4.4',f); b=names('2.2.0',f)
    if a is None or b is None: continue
    for k in a:
        if k not in b: print('REMOVED',f,k)
        else:
            rm=set(a[k])-set(b[k])
            if rm: print('MEMBERS',f,k,sorted(rm))
