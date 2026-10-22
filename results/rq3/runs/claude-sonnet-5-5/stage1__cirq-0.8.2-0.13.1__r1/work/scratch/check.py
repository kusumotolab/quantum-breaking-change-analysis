import ast, json, subprocess, sys
L='../library'
tag=sys.argv[1]; prefix=sys.argv[2]  # old: 'cirq' ; new: 'cirq-core/cirq'
def show(p):
    r=subprocess.run(['git','-C',L,'show',f'{tag}:{p}'],capture_output=True,text=True)
    return r.stdout if r.returncode==0 else None
def roots(tag):
    return {'cirq':[prefix] if prefix=='cirq' else ['cirq-core/cirq'], }
def names(src):
    s=set(); t=ast.parse(src)
    for n in ast.walk(t):
        if isinstance(n,(ast.ImportFrom,ast.Import)):
            for a in n.names: s.add((a.asname or a.name).split('.')[0])
        elif isinstance(n,(ast.FunctionDef,ast.ClassDef)): s.add(n.name)
        elif isinstance(n,ast.Assign):
            for x in n.targets:
                if isinstance(x,ast.Name): s.add(x.id)
    return s
def modfile(parts):
    base = prefix if parts[0]=='cirq' else None
    rel='/'.join(parts[1:])
    for cand in ([f'{base}/{rel}/__init__.py'] if rel else [f'{base}/__init__.py'])+[f'{base}/{rel}.py']:
        s=show(cand)
        if s is not None: return cand,s
    return None,None
def resolve(fqn):
    parts=fqn.split('.')
    for i in range(len(parts),0,-1):
        f,s=modfile(parts[:i])
        if f:
            if i==len(parts): return 'module '+f
            if i==len(parts)-1:
                return 'name' if parts[i] in names(s) else 'MISSING name %s in %s'%(parts[i],f)
            return 'deep?'
    return 'MISSING module'
bcs=json.load(open('bc_final_list.json'))['breaking_changes']
for b in bcs:
    for t in b['Changed_object'].get('targets',[]):
        r=resolve(t["fqn"])
        print(b["Id"],t["fqn"],t["member"],r)
