import hashlib
import numpy as np
from qiskit.circuit.library import QuantumVolume
from qiskit.quantum_info import Operator
from qvtsim.transpiler_passes import preset_passes
for opts in ({"tol": 0.996, "mirror": True}, {"tol": 0.996, "mirror": True, "arbitrary_angles": True}, {"tol": 0.99, "mirror": False}):
    for k in range(3):
        qc = QuantumVolume(4, seed=10 + k).decompose()
        out = preset_passes("high", opts).run(qc)
        U, V = Operator(qc).data, Operator(out).data
        fid = abs(np.trace(U.conj().T @ V)) / 16
        print(f"high {opts} QV(4, seed={10 + k}): ops {dict(sorted(out.count_ops().items()))} 1-|tr|/d {1 - fid:.3e} hash {hashlib.sha1(str(out).encode()).hexdigest()[:10]}")
for lvl in ("low", "medium"):
    qc = QuantumVolume(4, seed=10).decompose()
    out = preset_passes(lvl, {}).run(qc)
    print(f"{lvl} QV(4, seed=10): ops {dict(sorted(out.count_ops().items()))} hash {hashlib.sha1(str(out).encode()).hexdigest()[:10]}")
