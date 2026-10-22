"""C2 (S3): Gate.power (whose lazy import of UnitaryGate the module import does not reach) runs as
before the migration, on a one-qubit gate of qdao's that is X as a matrix.

What comes back (the matrix of X^0.5, or the exception's type if qdao's gate cannot be made into an
Operator) is compared with before the migration.
"""
import numpy as np

from qdao.qiskit.gate import Gate


class XLike(Gate):
    def __init__(self):
        super().__init__("xlike", 1, [])

    def __array__(self, dtype=None, copy=None):
        return np.array([[0, 1], [1, 0]], dtype=complex)


observe("XLike().power(0.5)", lambda: np.asarray(XLike().power(0.5).to_matrix()))
