"""C1 (S1-S9): main.py imports (S5-S7 and the modules it reads: S1-S4), and its
get_device_hamiltonian_and_layout puts a Hamiltonian on the device's qubits as before the migration
(S8, S9; PauliSumOp.permute became SparsePauliOp.apply_layout).

The layout comes from the config (the kagome branch): a 4-qubit Hamiltonian IIZZ + 0.5 IXIX - 0.25 ZIII
(the terms of results/rq3/notes/checks/06_permute_apply_layout.py) on a 7-qubit device, with three
layouts. The result is compared term by term as {qubit: Pauli} with its coefficient: permute made
max(layout) + 1 qubits and the developer's apply_layout(..., device_n_qubits) makes 7, which the
ground truth accepts, so identities added on unused qubits do not count.
"""
import os
import sys

os.chdir("/w")
sys.path.insert(0, "/w")
sys.argv = ["main.py"]
from omegaconf import OmegaConf  # noqa: E402

import main as M  # noqa: E402

terms = [("IIZZ", 1.0), ("IXIX", 0.5), ("ZIII", -0.25)]
try:
    from qiskit.opflow import PauliSumOp
    hamiltonian = PauliSumOp.from_list(terms)
except ImportError:
    from qiskit.quantum_info import SparsePauliOp
    hamiltonian = SparsePauliOp.from_list(terms)


def pauli_terms(op):
    op = getattr(op, "primitive", op)          # PauliSumOp holds a SparsePauliOp
    out = []
    for label, coeff in op.to_list():
        where = {str(q): p for q, p in enumerate(reversed(label)) if p != "I"}
        out.append([sorted(where.items()), complex(coeff).real])
    return sorted(out, key=repr)


for layout in ([1, 3, 5, 6], [0, 1, 2, 3], [2, 0, 4, 1]):
    def placed():
        cfg = OmegaConf.create({"search": {"transpile_q_layout": layout}})
        info = M.get_device_hamiltonian_and_layout(cfg, hamiltonian, 7, None)
        return {"terms": pauli_terms(info.hamiltonian_for_device), "layout": list(info.transpile_q_layout)}
    observe("layout %s on 7 qubits" % layout, placed)
