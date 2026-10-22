"""C1 (S1-S6): the circuits the library builds with the renamed gates (mct -> mcx in NEQR, cnot -> cx
in TwoQubitUnitary) are the same as before the migration.

NEQR of a 2x2 image (values 0..3, and values up to 255) is built and its state is compared as
probabilities (6 decimal places); the real and complex general two-qubit blocks are built with
their parameters fixed (0.1, 0.2, ... in name order) and their unitaries are compared.
"""
import numpy as np
from qiskit.circuit import ParameterVector
from qiskit.quantum_info import Operator, Statevector

from piqture.data_encoder.image_representations.neqr import NEQR
from piqture.gates.two_qubit_unitary import TwoQubitUnitary

for pixels, top in (([[0, 1], [2, 3]], 3), ([[0, 255], [128, 7]], 255)):
    observe("NEQR 2x2 %s, max %d: probabilities" % (pixels, top),
            lambda: Statevector(NEQR((2, 2), pixels, top).neqr()).probabilities())


def unitary(complex_structure):
    block, _ = TwoQubitUnitary().general_parameterization(ParameterVector("t", 30), complex_structure)
    params = sorted(block.parameters, key=lambda p: p.name)
    return np.asarray(Operator(block.assign_parameters({p: 0.1 * (i + 1) for i, p in enumerate(params)})).data)


observe("general block, real", lambda: unitary(False))
observe("general block, complex", lambda: unitary(True))
