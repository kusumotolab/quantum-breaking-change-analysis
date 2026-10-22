import contextlib, hashlib, io, os, runpy, sys
import numpy as np
os.chdir("/w/run"); sys.path.insert(0, "/w/run"); sys.argv = ["state_prep.py"]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    g = runpy.run_path("/w/run/state_prep.py", run_name="__main__")
qc = g["state_prep_circuit"]
from qiskit.quantum_info import Statevector
ops = dict(qc.count_ops())
print("qubits", qc.num_qubits, "| ops", dict(sorted(ops.items(), key=lambda kv: -kv[1])))
names = {k for k in ops if k.startswith("mcx")}
print("mcx gates left:", sorted(names) or "none")
params = sorted(qc.parameters, key=lambda p: p.name)
bound = qc.assign_parameters({p: 0.1 * (i + 1) for i, p in enumerate(params)})
sv = Statevector(bound).data
k = int(np.argmax(np.abs(sv)))
norm = sv * np.exp(-1j * np.angle(sv[k]))
h1 = hashlib.sha1(np.round(np.abs(sv) ** 2, 8).tobytes()).hexdigest()[:12]
h2 = hashlib.sha1(np.round(norm, 6).view(np.float64).round(6).tobytes()).hexdigest()[:12]
top = np.argsort(-np.abs(sv))[:4]
print("probabilities hash", h1, "| phase-normalised amplitudes hash", h2)
print("largest amplitudes:", [(int(i), round(float(abs(sv[i]) ** 2), 6)) for i in top])
import base64
print("SV:" + base64.b64encode(sv.astype(np.complex128).tobytes()).decode())
