import hashlib
from qiskit import QuantumCircuit
from qiskit.circuit.random import random_circuit
from cutqc2.core.cut_circuit import CutCircuit
def two_qubit_only(n, depth, seed):
    import random
    r = random.Random(seed); qc = QuantumCircuit(n)
    for _ in range(depth):
        a, b = r.sample(range(n), 2); g = r.choice(["cx", "cz", "swap"])
        getattr(qc, g)(a, b)
    return qc
for n, d, s in ((4, 8, 1), (5, 12, 2), (6, 20, 3)):
    qc = two_qubit_only(n, d, s)
    try:
        dag = CutCircuit.get_inter_wire_dag(CutCircuit.get_labeled_circuit(qc))
        m = CutCircuit.get_dag_metadata(dag)
        e = sorted(m["edges"])
        print(f"n={n} depth={d} seed={s}: n_vertices {m['n_vertices']}, edges {len(e)} {hashlib.sha1(str(e).encode()).hexdigest()[:10]}, names {hashlib.sha1(str(sorted(m['vertex_ids'].items())).encode()).hexdigest()[:10]}")
    except Exception as ex:
        print(f"n={n} depth={d} seed={s}: {type(ex).__name__}: {str(ex)[:150]}")
