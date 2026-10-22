import re,pickle,codecs
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from math import pi
q=QuantumRegister(5,"q"); c=ClassicalRegister(5,"c")
qc=QuantumCircuit(q,c,name="circuit-1543")
a1,a2=pi/3,2*pi/3
for i,a in enumerate([a1,a1,a2,a2,a1]): qc.ry(a,i)
qc.barrier()
for ctrl,tgt in [(2,0),(3,0),(3,1),(4,0),(4,1),(4,2)]:
    qc.cx(ctrl,tgt); qc.rz(0.5,tgt); qc.cx(ctrl,tgt)
qc.barrier()
for i,a in enumerate([a1,a1,a2,a2,a1]):
    qc.ry(a,i); qc.rz(0.5,i); qc.ry(-a,i)
qc.barrier()
for i in range(5): qc.measure(i,4-i)
assert pickle.loads(pickle.dumps(qc)).num_qubits==5
b=codecs.encode(pickle.dumps(qc),"base64").decode().replace("\n","\\n")
p="/w/test/test_circuit_cutting.py"
s=open(p).read()
n=re.subn(r'(?<="circuit": ")gASV[^"]+(?=")',lambda m:b,s)
assert n[1]==1
open(p,"w").write(n[0])
