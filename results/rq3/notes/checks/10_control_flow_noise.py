# Noise inside control-flow blocks (local_noise_pass.py, S6/S7): an if_test circuit on the local backends.
import hashlib
from qiskit import QuantumCircuit, transpile
from qiskit_alice_bob_provider import AliceBobLocalProvider
h = lambda x: hashlib.sha1(str(x).encode()).hexdigest()[:10]
def inner_ops(c):
    out = {}
    for i in c.data:
        for b in getattr(i.operation, "blocks", ()) or ():
            for j in b.data:
                out[j.operation.name] = out.get(j.operation.name, 0) + 1
    return dict(sorted(out.items()))
p = AliceBobLocalProvider()
for be in p.backends():
    if be.num_qubits < 2:
        continue
    c = QuantumCircuit(2, 2); c.initialize("+", 0); c.measure_x(0, 0)
    with c.if_test((c.clbits[0], 1)):
        c.x(1)
    c.measure(1, 1)
    try:
        t = transpile(c, be, seed_transpiler=3)
        job = be.run(t, shots=200, seed_simulator=1)
        noisy = job.noisy_circuits()[0] if hasattr(job, "noisy_circuits") else None
        counts = dict(sorted(job.result().get_counts().items()))
        print(f"{be.name}: transpiled {h(t)} noisy {h(noisy)} ops-in-blocks noisy {inner_ops(noisy) if noisy is not None else '-'} counts {counts}")
    except Exception as e:
        print(f"{be.name}: {type(e).__name__}: {str(e)[:200]}")
