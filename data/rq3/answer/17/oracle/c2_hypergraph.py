"""C2 (S3): dag_to_hypergraph gives kahypar the same edges as before the migration, for a circuit with
one quantum register and for one with two.

As results/rq3/notes/checks/17_hypergraph.py: kahypar.Hypergraph is replaced by a spy that records
its arguments. Before the migration, Bit.index was the index within the bit's register, so in the
two-register circuit a[0] and b[0] were both vertex 0.

With two registers the code before the migration numbers a[0] and b[0] both as vertex 0 (the index
within the register; an edge from a vertex to itself), a fault the client had before the migration.
A migration keeps it (the developer's qarg._index, or a map built from dag.qregs); a numbering over
the whole circuit fixes it, and changes the hypergraph.
"""
from qiskit import QuantumCircuit, QuantumRegister
from qiskit.converters import circuit_to_dagdependency

import app.partition as P

seen = {}


class Spy:
    def __init__(self, n, e, idx, edges, k):
        seen.update(n=n, edges=list(edges), idx=list(idx))


P.kahypar = type("K", (), {"Hypergraph": Spy})
qc1 = QuantumCircuit(4)
qc1.cx(0, 2)
qc1.cx(1, 3)
qc1.cx(0, 1)
a, b = QuantumRegister(2, "a"), QuantumRegister(2, "b")
qc2 = QuantumCircuit(a, b)
qc2.cx(a[0], b[0])
qc2.cx(a[1], b[1])
qc2.cx(a[0], a[1])
for name, qc in (("one register of 4", qc1), ("two registers a(2), b(2)", qc2)):
    def edges():
        seen.clear()
        P.dag_to_hypergraph(circuit_to_dagdependency(qc))
        return {"nodes": seen["n"], "edge_vector": seen["edges"], "index_vector": seen["idx"]}
    observe(name, edges)
