import re,codecs,pickle,io,struct,json
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit.circuit import Parameter
src=open('/w/test/test_circuit_cutting.py').read()
m=re.search(r'"circuit": "(gAS[^"]*)"',src)
raw=codecs.decode(m.group(1).encode().decode('unicode_escape').encode(),'base64')
class Stub:
    def __init__(s,*a,**k): s.args=a
    def __setstate__(s,st): s.state=st
reg={}
class U(pickle.Unpickler):
    def find_class(self,mod,name):
        if mod.startswith('qiskit'): return reg.setdefault((mod,name),type(name,(Stub,),{}))
        if mod.startswith('symengine'): return lambda *a: ('SYM',a)
        return super().find_class(mod,name)
st=U(io.BytesIO(raw)).load().state
def S(o):
    s=o.state; return s[1] if isinstance(s,tuple) else s
qr=st['qregs'][0]; cr=st['cregs'][0]
Q=QuantumRegister(5,'q'); C=ClassicalRegister(5,'c')
qc=QuantumCircuit(Q,C,name=st['name'])
qs=st['_qubits']; cs=st['_clbits']
params={}
def P(n):
    return params.setdefault(n,Parameter(n))
def coef(blob,name):
    h=blob.hex()
    if name=='β1': return 2
    i=h.index('0f00000002000080')+16+8   # skip tag (4 bytes)
    return struct.unpack('<d',bytes.fromhex(h[i:i+16]))[0]
for ci in st['_data']:
    s=ci.state[1]; g=S(s['operation']) if False else s['operation']
    n=type(g).__name__; gs=S(g); q=[qs.index(x) for x in s['qubits']]; c=[cs.index(x) for x in s['clbits']]
    if n=='RYGate': qc.ry(gs['_params'][0],q[0])
    elif n=='RZGate':
        p=gs['_params'][0]; ps=S(p); name=list(ps['_name_map'].keys())[0]
        qc.rz(coef(ps['_symbol_expr'][1][0],name)*P(name),q[0])
    elif n=='CXGate': qc.cx(*q)
    elif n=='Barrier': qc.barrier(*q)
    elif n=='Measure': qc.measure(q[0],c[0])
    else: raise SystemExit(n)
print(qc.draw(fold=200), [str(p) for p in qc.parameters], file=__import__('sys').stderr)
out=codecs.encode(pickle.dumps(qc,protocol=4),'base64').decode()
assert pickle.loads(codecs.decode(out.encode(),'base64')).num_qubits==5
open('/tmp/new.b64','w').write(json.dumps(out)[1:-1])
print(open('/tmp/new.b64').read())
