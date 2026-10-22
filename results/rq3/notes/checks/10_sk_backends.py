import hashlib
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Operator
from qiskit_alice_bob_provider import AliceBobLocalProvider
from qiskit_alice_bob_provider.local.backend import ProcessorSimulator
from tests.local.processor_fixture import SimpleAllToAllProcessor

h = lambda x: hashlib.sha1(str(x).encode()).hexdigest()[:10]

def unitary_part(t):
    u = QuantumCircuit(t.num_qubits)
    for i in t.data:
        if i.operation.name not in ("initialize", "measure", "measure_x", "delay", "barrier", "reset"):
            u.append(i.operation, [t.find_bit(q).index for q in i.qubits])
    return u

# 1. Solovay-Kitaev synthesis through the client's plugin
b = ProcessorSimulator(SimpleAllToAllProcessor(), translation_stage_plugin="sk_synthesis")
for theta in (0.3, 1.234, 2.5):
    c = QuantumCircuit(1); c.rz(theta, 0)
    try:
        t = transpile(c, b, seed_transpiler=1)
        U, V = Operator(c).data, Operator(unitary_part(t)).data
        fid = abs(np.trace(U.conj().T @ V)) / 2
        ops = dict(t.count_ops())
        print(f"1. sk rz({theta}): {sum(v for k, v in ops.items() if k != 'initialize')} gates {dict(sorted(ops.items()))}, 1-|tr(U+V)|/2 = {1 - fid:.2e}")
    except Exception as e:
        print(f"1. sk rz({theta}): {type(e).__name__}: {str(e)[:160]}")

# 2. the provider's local backends: transpile, delays, noisy circuit
p = AliceBobLocalProvider()
for be in p.backends():
    n = min(2, be.num_qubits)
    c = QuantumCircuit(n, n); c.initialize("+", 0)
    if n > 1:
        c.cx(0, 1)
    c.measure_x(0, 0)
    if n > 1:
        c.measure(1, 1)
    try:
        t = transpile(c, be, seed_transpiler=3)
        delays = sorted((t.find_bit(i.qubits[0]).index, float(i.operation.duration)) for i in t.data if i.operation.name == "delay")
        job = be.run(t, shots=5, seed_simulator=1)
        noisy = job.noisy_circuits()[0] if hasattr(job, "noisy_circuits") else None
        print(f"2. {be.name}: ops {dict(sorted(t.count_ops().items()))} transpiled {h(t)} delays {h(delays)} (sum {sum(d for _, d in delays):.6g}) noisy {h(noisy)}")
    except Exception as e:
        print(f"2. {be.name}: {type(e).__name__}: {str(e)[:160]}")
