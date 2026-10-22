import ast,json,re,sys
W='workspace/'
def patch_py(path):
    src=open(W+path).read(); lines=src.split('\n'); tree=ast.parse(src)
    calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call) and getattr(n.func,'id',None)=='transpile']
    for n in sorted(calls,key=lambda n:-n.end_lineno):
        if any(k.arg=='optimization_level' for k in n.keywords): continue
        last=max(list(n.args)+[k.value for k in n.keywords],key=lambda a:(a.end_lineno,a.end_col_offset))
        i=last.end_lineno-1; ec=last.end_col_offset
        ref=n.keywords[-1] if n.keywords else None
        indent=re.match(r'\s*',lines[(ref.value.lineno if ref else last.lineno)-1]).group(0)
        l=lines[i]; rest=l[ec:]
        if rest.strip().startswith(','):  # trailing comma
            lines[i]=l[:ec]+rest
            lines.insert(i+1,indent+'optimization_level=1,')
        else:
            lines[i]=l[:ec]+','+rest
            lines.insert(i+1,indent+'optimization_level=1')
    open(W+path,'w').write('\n'.join(lines))
for p in ['src/quantum_gates/_qiskit_provider/ng_backend.py','src/quantum_gates/_utility/simulations_utility.py','tests/qiskit_provider/test_ng_provider.py','docs/tutorials/simulation_demo.py']:
    patch_py(p)
