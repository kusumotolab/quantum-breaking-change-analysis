import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit.providers.fake_provider import GenericBackendV2
from qvar import QVAR
backends = {"AerSimulator()": AerSimulator(),
            "GenericBackendV2(20)": AerSimulator.from_backend(GenericBackendV2(20, noise_info=False, seed=7), noise_model=None)}
for name, b in backends.items():
    for u_size in (2, 3):
        for k in range(3):
            rng = np.random.default_rng(100 * u_size + k)
            U = QuantumCircuit(u_size)
            U.h(list(range(u_size)))
            for z in range(u_size):
                U.ry(rng.uniform(0, 2 * np.pi), z)
            v = QVAR(U, version="STATEVECTOR", backend=b)
            print(f"{name} u{u_size} k{k} {v:.12f}")
