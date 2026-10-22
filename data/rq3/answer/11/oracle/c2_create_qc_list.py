"""C2 (S2): create_qc_list (not called by the validation) transpiles circuits of 2, 3 and 4 qubits
for a 6-qubit device and returns them, each still measuring its n qubits into n bits.

The circuits and the device are those of results/rq3/notes/checks/11_create_qc_list.py (a chain
of H and CX, a CCX from 3 qubits up, and measurements; GenericBackendV2(6, seed=11), layout
[0..5]). The gates of the result are not compared: they differ between Qiskit versions, and the
developer's fix (dropping the first stage) changes them too, which the ground truth accepts.
"""
import contextlib
import io

from qiskit import QuantumCircuit
from qiskit.providers.fake_provider import GenericBackendV2
from quantum_gates._utility.simulations_utility import create_qc_list


def gen(n):
    qc = QuantumCircuit(n, n)
    qc.h(0)
    for i in range(n - 1):
        qc.cx(i, i + 1)
    if n >= 3:
        qc.ccx(0, 1, n - 1)
    qc.measure(range(n), range(n))
    return qc


out = {}


def run():
    with contextlib.redirect_stdout(io.StringIO()):
        out["qcs"] = create_qc_list(gen, [2, 3, 4], [0, 1, 2, 3, 4, 5], GenericBackendV2(6, seed=11))
    return len(out["qcs"])


observe("create_qc_list returns", run)
observe("bits and measurements of each circuit",
        lambda: [[qc.num_clbits, qc.count_ops().get("measure", 0)] for qc in out["qcs"]])
