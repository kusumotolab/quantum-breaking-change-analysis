from qiskit import transpile, qasm3
from qiskit.circuit import QuantumCircuit, QuantumRegister, ClassicalRegister, IfElseOp
from qiskit.converters import circuit_to_dag
from qiskit.transpiler import PassManager
from zxpass import ZXPass
q, c = QuantumRegister(2, "q"), ClassicalRegister(1, "c")
qc = QuantumCircuit(q, c); qc.h(0); qc.measure(0, 0)
with qc.if_test((c, 1)):
    qc.x(1)
qc.h(1)
out = PassManager(ZXPass()).run(qc)
dag = circuit_to_dag(out)
ifn = [n for n in dag.op_nodes() if isinstance(n.op, IfElseOp)][0]
print("predecessor ops of the IfElseOp in the DAG:", sorted(p.op.name for p in dag.op_predecessors(ifn)))
try:
    t = transpile(out, basis_gates=["h", "x", "measure", "if_else"], optimization_level=1)
    print("after transpile (level 1):", [i.operation.name for i in t.data])
except Exception as e:
    print("transpile:", type(e).__name__, str(e)[:200])
try:
    print("qasm3:", " | ".join(l.strip() for l in qasm3.dumps(out).splitlines()[2:]))
except Exception as e:
    print("qasm3:", type(e).__name__, str(e)[:200])
