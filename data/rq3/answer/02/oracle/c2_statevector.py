"""C2 (S4): the 'STATEVECTOR' branch gives the values it gave before the migration, on a backend
without coupling constraints (the validation's AerSimulator()) and on one with them (an
AerSimulator made from GenericBackendV2(20, seed=7)), for six fixed inputs.

The inputs and backends are those of results/rq3/notes/checks/02_statevector.py. Each value is
exact (a state vector), so it is compared to 6 decimal places.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.providers.fake_provider import GenericBackendV2
from qiskit_aer import AerSimulator
from qvar import QVAR

backends = {"AerSimulator()": AerSimulator(),
            "GenericBackendV2(20)": AerSimulator.from_backend(GenericBackendV2(20, noise_info=False, seed=7),
                                                              noise_model=None)}
for name, b in backends.items():
    for u_size in (2, 3):
        for k in range(3):
            rng = np.random.default_rng(100 * u_size + k)
            U = QuantumCircuit(u_size)
            U.h(list(range(u_size)))
            for z in range(u_size):
                U.ry(rng.uniform(0, 2 * np.pi), z)
            observe("%s u%d k%d" % (name, u_size, k), lambda: QVAR(U, version="STATEVECTOR", backend=b))
