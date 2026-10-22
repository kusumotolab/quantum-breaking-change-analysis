import hashlib
from qiskit.circuit.random import random_circuit
from quantum_gates.qiskit_provider import NoisyGatesProvider
be = NoisyGatesProvider().get_ibm_backend("fake_brisbane")
for k, n in ((0, 3), (1, 4), (2, 5)):
    qc = random_circuit(n, 4, measure=True, seed=k)
    t = be.ng_transpile(qc, init_layout=list(range(n)), seed=10)
    print(f"ng_transpile random_circuit({n}, 4, seed={k}): ops {dict(sorted(t.count_ops().items()))} depth {t.depth()} hash {hashlib.sha1(str(t).encode()).hexdigest()[:10]}")
