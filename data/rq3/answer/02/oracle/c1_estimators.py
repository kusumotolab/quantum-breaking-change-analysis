"""C1 (S1, S2, S3): the 'AE' and 'FAE' branches of QVAR run with the Sampler they now make and return
a finite number.

The values themselves are not compared: the V1 reference Sampler of 1.2.4 returned exact
probabilities, and the V2 Samplers that replace it sample (1024 shots by default), which the
ground truth accepts (S1: whether default_shots or a seed is given does not matter).
"""
import math

import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qvar import QVAR


def finite_number(v):
    return isinstance(v, (int, float, np.integer, np.floating)) and math.isfinite(float(v))


rng = np.random.default_rng(7)
U = QuantumCircuit(2)
U.h([0, 1])
for z in range(2):
    U.ry(rng.uniform(0, 2 * np.pi), z)
for version in ("AE", "FAE"):
    observe(version + " returns a finite number",
            lambda: finite_number(QVAR(U, version=version, backend=AerSimulator())))
