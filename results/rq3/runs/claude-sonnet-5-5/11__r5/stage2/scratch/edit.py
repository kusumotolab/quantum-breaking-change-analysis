import re,sys
root='workspace/'
files=['tests/qiskit_provider/test_ng_provider.py','src/quantum_gates/_qiskit_provider/ng_backend.py','src/quantum_gates/_utility/simulations_utility.py','docs/tutorials/simulation_demo.py','docs/tutorials/notebooks/tutorial_quantum_gates.ipynb','docs/tutorials/notebooks/tutorial_qiskit_NoisyGatesProvider.ipynb','README.md']
pat=re.compile(r'^(?P<ind>[ \t"]*)(?P<kw>seed_transpiler=[^,\n"\\]+)(?P<comma>,?)(?P<tail>(?:\\n)?"?)$',re.M)
def sub(m):
    ind,kw,c,t=m['ind'],m['kw'],m['comma'],m['tail']
    # new line goes after; keep trailing-comma style
    if c:
        return f'{ind}{kw},{t[:0]}{t}' if False else None
for f in files:
    s=open(root+f,encoding='utf-8').read()
    out=[];n=0
    for line in s.split('\n'):
        m=re.match(r'^(\s*"?\s*)(seed_transpiler=[^,"\\]+)(,?)(\\n)?("?,?)$',line)
        if m:
            ind,kw,c,nl,q=m.groups(); nl=nl or ''
            ws=re.match(r'\s*"?\s*',line)[0]
            if c:   # had trailing comma: append new kwarg with comma-less end? keep style
                out.append(line); out.append(f'{ws}optimization_level=1,{nl}{q}')
            else:
                out.append(f'{ws}{kw},{nl}{q}'); out.append(f'{ws}optimization_level=1{nl}{q}')
            n+=1
        else: out.append(line)
    open(root+f,'w',encoding='utf-8').write('\n'.join(out)); print(f,n)
