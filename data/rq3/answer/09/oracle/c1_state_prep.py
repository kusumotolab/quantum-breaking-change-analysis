"""C1 (S1, S2): the circuit that run/state_prep.py builds (the validation's program) keeps no
multi-controlled X gate (mcx, mcx_vchain, mcx_vchain_o<k>) after its transpile, and prepares the
same state as before the migration.

As results/rq3/notes/checks/09_state_prep.py: the program is run, its state_prep_circuit taken,
its parameters fixed (0.1, 0.2, ... in name order) and its state vector computed. The state is
observed as its four largest probabilities with their basis indices (6 decimal places), which
do not depend on a global phase or on how the gates are written.
"""
import contextlib
import io
import os
import runpy
import sys

import numpy as np
from qiskit.quantum_info import Statevector

os.chdir("/w/run")
sys.path.insert(0, "/w/run")
sys.argv = ["state_prep.py"]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    g = runpy.run_path("/w/run/state_prep.py", run_name="__main__")
qc = g["state_prep_circuit"]
observe("qubits", lambda: qc.num_qubits)
observe("mcx gates left", lambda: sorted(k for k in qc.count_ops() if k.startswith("mcx")))


def largest():
    params = sorted(qc.parameters, key=lambda p: p.name)
    sv = Statevector(qc.assign_parameters({p: 0.1 * (i + 1) for i, p in enumerate(params)})).data
    return [[int(i), float(abs(sv[i]) ** 2)] for i in np.argsort(-np.abs(sv))[:4]]


observe("four largest probabilities", largest)
