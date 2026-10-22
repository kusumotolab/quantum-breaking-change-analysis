import kahypar
from qiskit import QuantumCircuit, QuantumRegister
from qiskit.converters import circuit_to_dagdependency
import app.partition as P
seen = {}
class Spy:
    def __init__(self, n, e, idx, edges, k):
        seen.update(n=n, edges=list(edges), idx=list(idx))
P.kahypar = type("K", (), {"Hypergraph": Spy})
qc1 = QuantumCircuit(4); qc1.cx(0, 2); qc1.cx(1, 3); qc1.cx(0, 1)
a, b = QuantumRegister(2, "a"), QuantumRegister(2, "b")
qc2 = QuantumCircuit(a, b); qc2.cx(a[0], b[0]); qc2.cx(a[1], b[1]); qc2.cx(a[0], a[1])
for name, qc in (("one register of 4", qc1), ("two registers a(2), b(2)", qc2)):
    try:
        P.dag_to_hypergraph(circuit_to_dagdependency(qc))
        print(f"{name}: hypergraph nodes {seen['n']}, edge vector {seen['edges']}")
    except Exception as e:
        print(f"{name}: {type(e).__name__}: {str(e)[:150]}")
