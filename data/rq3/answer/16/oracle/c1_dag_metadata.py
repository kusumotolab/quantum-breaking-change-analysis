"""C1 (S1, S2, S3): get_dag_metadata (not run by the validation) builds the same graph of two-qubit
gates as before the migration: the number of vertices, the edges, and the names of the vertices.

The circuits are those of results/rq3/notes/checks/16_dag_metadata.py (cx, cz and swap at random
on 4, 5 and 6 qubits). Keying the vertices by id() of the nodes, which the Rust DAG makes anew on
every access, gives a KeyError or a wrong graph. The imports of cut_circuit (S1) and dag (S3) are
part of running it.
"""
import random

from qiskit import QuantumCircuit

import cutqc2.core.dag  # noqa: F401
from cutqc2.core.cut_circuit import CutCircuit


def two_qubit_only(n, depth, seed):
    r = random.Random(seed)
    qc = QuantumCircuit(n)
    for _ in range(depth):
        a, b = r.sample(range(n), 2)
        getattr(qc, r.choice(["cx", "cz", "swap"]))(a, b)
    return qc


for n, d, s in ((4, 8, 1), (5, 12, 2), (6, 20, 3)):
    def graph():
        m = CutCircuit.get_dag_metadata(CutCircuit.get_inter_wire_dag(CutCircuit.get_labeled_circuit(
            two_qubit_only(n, d, s))))
        return {"n_vertices": m["n_vertices"], "edges": sorted(m["edges"]),
                "vertex_ids": sorted(m["vertex_ids"].items())}
    observe("n=%d depth=%d seed=%d" % (n, d, s), graph)
