"""C3 (S5, S8, S9, S12, S13): on each local backend, a circuit with initialize('+'), cx, measure_x and
measure transpiles (with the provider's scheduling plugin, whose durations S9 reads from the
instructions themselves) and runs, and gives the same transpiled circuit, the same delays and the
same noisy circuit as the developer's migration.

As part 2 of results/rq3/notes/checks/10_sk_backends.py (seed_transpiler=3, seed_simulator=1). The
reference is the developer's migration on the same Qiskit: one backend's circuit and how its delays
are spread differ between Qiskit 1.3.1 and 2.5.2 whatever the client does (the notes).
"""
import hashlib

from qiskit import QuantumCircuit, transpile

from qiskit_alice_bob_provider import AliceBobLocalProvider


def digest(x):
    return hashlib.sha1(str(x).encode()).hexdigest()[:12]


for be in AliceBobLocalProvider().backends():
    def run():
        n = min(2, be.num_qubits)
        c = QuantumCircuit(n, n)
        c.initialize("+", 0)
        if n > 1:
            c.cx(0, 1)
        c.measure_x(0, 0)
        if n > 1:
            c.measure(1, 1)
        t = transpile(c, be, seed_transpiler=3)
        delays = sorted([t.find_bit(i.qubits[0]).index, float(i.operation.duration)]
                        for i in t.data if i.operation.name == "delay")
        job = be.run(t, shots=5, seed_simulator=1)
        noisy = job.noisy_circuits()[0] if hasattr(job, "noisy_circuits") else None
        return {"ops": dict(sorted(t.count_ops().items())), "transpiled": digest(t), "delays": delays,
                "noisy": digest(noisy) if noisy is not None else None}
    observe(be.name, run)
