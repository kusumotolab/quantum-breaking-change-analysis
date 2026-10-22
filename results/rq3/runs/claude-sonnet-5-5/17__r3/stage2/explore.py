import re,codecs,pickle,io
src=open('/w/test/test_circuit_cutting.py').read()
m=re.search(r'"circuit": "(gAS[^"]*)"',src)
raw=codecs.decode(m.group(1).encode().decode('unicode_escape').encode(),'base64')
class D:
    def __init__(self,*a): self.args=a
    def __setstate__(self,st): self.st=st
cache={}
class U(pickle.Unpickler):
    def find_class(self,mod,name):
        if mod.startswith('qiskit') or mod.startswith('symengine'):
            k=(mod,name)
            if k not in cache: cache[k]=type(name,(D,),{'mod':mod})
            return cache[k]
        return super().find_class(mod,name)
o=U(io.BytesIO(raw)).load()

from symengine.lib.symengine_wrapper import load_basic
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
import qiskit.circuit.library as L
g=Parameter('γ1')
def idx(q): return q.st[1]['_index']
new=QuantumCircuit(5,5,name=o.st['name'])
for ci in o.st['_data']:
    st=ci.st[1] if isinstance(ci.st,tuple) else ci.st
    op=st['operation']; n=type(op).__name__
    qs=[idx(q) for q in st['qubits']]; cs=[idx(c) for c in st['clbits']]
    if n=='RYGate': new.ry(op.st['_params'][0],*qs)
    elif n=='RZGate':
        pe=op.st['_params'][0]
        b=pe.st[1]['_symbol_expr'].args[0]
        h=b.hex(); import struct
        if '2d32' in h[:100]: c=-2
        else:
            j=h.index('06000000')+8; c=int(struct.unpack('<d',bytes.fromhex(h[j:j+16]))[0])
        print('COEF',c); new.rz(c*g,*qs)
    elif n=='CXGate': new.cx(*qs)
    elif n=='Barrier': new.barrier(*qs)
    elif n=='Measure': new.measure(qs[0],cs[0])
    else: raise SystemExit(n)

fix=codecs.encode(pickle.dumps(new),'base64').decode()
t=open('/w/test/test_circuit_cutting.py').read()
t=t.replace(m.group(1), fix.replace('\n','\\n'))
open('/w/test/test_circuit_cutting.py','w').write(t)
