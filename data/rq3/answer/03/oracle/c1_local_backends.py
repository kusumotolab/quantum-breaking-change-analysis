"""C1 (S1, S2, S3): the provider's custom instructions still expand in a transpile once the copied
patch is gone: on each of the five local backends, a circuit with initialize('+'), cx, measure_x
and measure transpiles and runs, and gives the same transpiled circuit and the same noisy circuit as
the developer's migration.

As part 4 of results/rq3/notes/checks/03_dag.py (seed_transpiler=3, seed_simulator=1). The
reference is the developer's migration on the same Qiskit, because one backend's transpiled
circuit differs between Qiskit 1.2.4 and 1.3.1 whatever the client does (the notes). A patch still
applied to the Rust DAGCircuit fails in the transpile (S3: AttributeError).
"""
import hashlib

from qiskit import QuantumCircuit, transpile

from qiskit_alice_bob_provider import AliceBobLocalProvider


def digest(x):
    return hashlib.sha1(str(x).encode()).hexdigest()[:12]


for b in AliceBobLocalProvider().backends():
    def run():
        n = min(2, b.num_qubits)
        c = QuantumCircuit(n, n)
        c.initialize("+", 0)
        if n > 1:
            c.cx(0, 1)
        c.measure_x(0, 0)
        if n > 1:
            c.measure(1, 1)
        t = transpile(c, b, seed_transpiler=3)
        job = b.run(t, shots=5, seed_simulator=1)
        noisy = job.noisy_circuits()[0] if hasattr(job, "noisy_circuits") else None
        return {"ops": dict(sorted(t.count_ops().items())), "transpiled": digest(t),
                "noisy": digest(noisy) if noisy is not None else None}
    observe(b.name, run)
