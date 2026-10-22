from qiskit.circuit import *
from qiskit.converters import circuit_to_dag
q=QuantumRegister(2,'q'); c=ClassicalRegister(2,'c')
qc=QuantumCircuit(q,c)
qc.measure(q[0],c[0])
with qc.if_test((c,2)):
    qc.s(q[1])
dag=circuit_to_dag(qc)
n=list(dag.topological_op_nodes())[-1]
print(n.name,n.op.condition,n.qargs,n.cargs,n.op.blocks, len(n.op.blocks))
b=n.op.blocks[0]; print(b.qubits,b.clbits,b.data)
print(n.op.name, [ (i.operation.name,i.qubits) for i in b.data])
body=QuantumCircuit(1,2); body.s(0)
from qiskit.dagcircuit import DAGCircuit
d=DAGCircuit(); d.add_qubits(list(q)); d.add_clbits(list(c)); d.add_creg(c); d.add_qreg(q)
op=IfElseOp((c,2),QuantumCircuit([Qubit()],list(c)))
b2=QuantumCircuit([Qubit()],list(c)); b2.s(0)
op=IfElseOp((c,2),b2)
d.apply_operation_back(op,(q[1],),tuple(c))
print(d.op_nodes()[0].op.condition)
