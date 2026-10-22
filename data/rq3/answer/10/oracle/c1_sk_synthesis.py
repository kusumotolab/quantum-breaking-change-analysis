"""C1 (S10-S13): the Solovay-Kitaev translation plugin synthesises rz(0.3), rz(1.234) and rz(2.5) into
the same gates as before the migration, with the same approximation error.

As part 1 of results/rq3/notes/checks/10_sk_backends.py (ProcessorSimulator(SimpleAllToAllProcessor(),
translation_stage_plugin='sk_synthesis'), seed_transpiler=1). The recursion degree that Qiskit's
plugin uses by default went from 3 to 5 in 2.1 (S11): left at the default, the sequences change.
"""
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Operator

from qiskit_alice_bob_provider.local.backend import ProcessorSimulator
from tests.local.processor_fixture import SimpleAllToAllProcessor


def unitary_part(t):
    u = QuantumCircuit(t.num_qubits)
    for i in t.data:
        if i.operation.name not in ("initialize", "measure", "measure_x", "delay", "barrier", "reset"):
            u.append(i.operation, [t.find_bit(q).index for q in i.qubits])
    return u


b = ProcessorSimulator(SimpleAllToAllProcessor(), translation_stage_plugin="sk_synthesis")
for theta in (0.3, 1.234, 2.5):
    def synthesised():
        c = QuantumCircuit(1)
        c.rz(theta, 0)
        t = transpile(c, b, seed_transpiler=1)
        U, V = Operator(c).data, Operator(unitary_part(t)).data
        return {"ops": dict(sorted((k, v) for k, v in t.count_ops().items() if k != "initialize")),
                "1 - |tr(U^dagger V)| / 2": 1 - abs(np.trace(U.conj().T @ V)) / 2}
    observe("rz(%s)" % theta, synthesised)
