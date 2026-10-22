"""C1 (S1, S2, S3): the README's automaton (a CX update on a 10-cell line, and the same shifted by
one) with the default backend (pqca.backend.qiskit(), whose default and whose run were S1 and S2)
steps through the same states as before the migration, from two initial states, three steps each.
The update frames map the cell circuit onto the cells (S3).

As results/rq3/notes/checks/19_automaton.py. Each step is one shot of a circuit of X and CX on basis
states, so its result does not depend on chance. Which simulator is the default is not compared.
"""
import sys

sys.path.insert(0, "/w/src")
import pqca  # noqa: E402
from qiskit import QuantumCircuit  # noqa: E402

backend = pqca.backend.qiskit()
cx = QuantumCircuit(2)
cx.cx(0, 1)
tes = pqca.tessellation.one_dimensional(10, 2)
for init in ([1] * 10, [1, 0, 1, 1, 0, 0, 1, 0, 1, 1]):
    def steps():
        a = pqca.Automaton(init, [pqca.UpdateFrame(tes, cx), pqca.UpdateFrame(tes.shifted_by(1), cx)], backend)
        return [list(next(a)) for _ in range(3)]
    observe("README example from %s" % init, steps)
