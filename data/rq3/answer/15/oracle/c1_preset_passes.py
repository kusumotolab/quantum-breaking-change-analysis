"""C1 (S1, S2, S3): the custom transpile (preset_passes, whose ApproxBlocks rebuilds the DAG) still
approximates Quantum Volume circuits as closely as before the migration, and keeps the condition
of a conditioned gate.

The circuits and settings are those of results/rq3/notes/checks/15_preset_passes.py:
QuantumVolume(4, seed=10..12) through 'high' with three settings, and through 'low' and 'medium'.
The output's gates differ between terra 0.18 and 0.21 (u2 or not), so what is compared is how far
it is from the input, 1 - |tr(U^dagger V)| / d (6 decimal places): a node put in the wrong place
(S1) changes the product. Then a small circuit with a conditioned X goes through 'high', and the
number of conditioned operations in its output is compared (S2, S3: a dropped condition).
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import QuantumVolume
from qiskit.quantum_info import Operator

from qvtsim.transpiler_passes import preset_passes


def distance(qc, out):
    U, V = Operator(qc).data, Operator(out).data
    return 1 - abs(np.trace(U.conj().T @ V)) / U.shape[0]


for opts in ({"tol": 0.996, "mirror": True}, {"tol": 0.996, "mirror": True, "arbitrary_angles": True},
             {"tol": 0.99, "mirror": False}):
    for k in range(3):
        qc = QuantumVolume(4, seed=10 + k).decompose()
        observe("high %s QV(4, seed=%d): 1 - |tr|/d" % (sorted(opts.items()), 10 + k),
                lambda: distance(qc, preset_passes("high", opts).run(qc)))
for level in ("low", "medium"):
    qc = QuantumVolume(4, seed=10).decompose()
    observe("%s QV(4, seed=10): 1 - |tr|/d" % level, lambda: distance(qc, preset_passes(level, {}).run(qc)))


def conditioned():
    qc = QuantumCircuit(3, 1)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure(0, 0)
    qc.x(2).c_if(qc.clbits[0], 1)
    qc.cx(1, 2)
    qc.cx(0, 2)
    out = preset_passes("high", {"tol": 0.996, "mirror": True}).run(qc)
    return sum(1 for inst in out.data if getattr(inst[0], "condition", None) is not None)


observe("conditioned operations after 'high'", conditioned)
