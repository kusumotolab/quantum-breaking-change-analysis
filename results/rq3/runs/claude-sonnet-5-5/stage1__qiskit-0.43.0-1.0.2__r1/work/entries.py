"""entry points of a name at a tag: defining module + every package __init__ that imports it (ast, no execution)"""
import ast, subprocess, functools, sys, json
L='/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-0.43.0-1.0.2__r1/library'
def git(*a): return subprocess.run(['git','-C',L,*a],capture_output=True,text=True).stdout
@functools.lru_cache(None)
def inits(tag):
    out={}
    for p in git('ls-tree','-r','--name-only',tag,'qiskit').split():
        if p.endswith('__init__.py'):
            try: t=ast.parse(git('show',f'{tag}:{p}'))
            except Exception: continue
            names=set()
            for n in ast.walk(t):
                if isinstance(n,ast.ImportFrom):
                    for a in n.names: names.add(a.asname or a.name)
                elif isinstance(n,ast.Import):
                    for a in n.names: names.add((a.asname or a.name).split('.')[0])
            out[p[:-12].replace('/','.')]=names
    return out
def mod_of(p): 
    m=p[:-3].replace('/','.')
    return m[:-9] if m.endswith('.__init__') else m
def entries(name,tag='0.24.0',defmod=None):
    res=[]
    if defmod is None:
        pat=rf'^(class|def) {name}\b'
        for l in git('grep','-lE',pat,tag,'--','qiskit').split():
            f=l.split(':',1)[1]
            if '/test' in f: continue
            res.append(mod_of(f)+'.'+name)
    else: res.append(defmod+'.'+name)
    for pkg,names in inits(tag).items():
        if name in names: res.append(pkg+'.'+name)
    return sorted(set(res))
if __name__=='__main__':
    for n in sys.argv[1:]: print(n, entries(n))
