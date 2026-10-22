import ast,os,sys,json
sys.setrecursionlimit(10000)
T={}
def load(root):
    out={}
    for r,_,fs in os.walk(root):
        for f in fs:
            if f.endswith('.py'):
                p=os.path.join(r,f)
                try: t=ast.parse(open(p,encoding='utf8').read())
                except Exception: continue
                mod=os.path.relpath(p,root)[:-3].replace('/','.')
                if mod.endswith('.__init__'): mod=mod[:-9]; init=True
                else: init=False
                d=set();b=set()
                for n in t.body:
                    if isinstance(n,(ast.FunctionDef,ast.ClassDef)): d.add(n.name)
                    elif isinstance(n,ast.Assign):
                        for tg in n.targets:
                            if isinstance(tg,ast.Name): d.add(tg.id)
                    elif isinstance(n,ast.ImportFrom):
                        for a in n.names: b.add(a.asname or a.name)
                    elif isinstance(n,ast.If):
                        pass
                out[mod]=(init,d,b)
    return out
old=load('old'); new=load('new')
def entry(name):
    res=[]
    for mod,(init,d,b) in old.items():
        if name in d and not name.startswith('_'): res.append(mod)
        elif init and name in b: res.append(mod)
    # drop those still exposing name in new
    res=[m for m in res if not (m in new and (name in new[m][1] or name in new[m][2]))]
    return sorted(res)
if __name__=='__main__':
    for n in sys.argv[1:]: print(n,entry(n))
