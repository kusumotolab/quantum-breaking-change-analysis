"""C2 (S18, and the transpile path through S1, S5, S8, S12-S14): circuits whose two-qubit gate does or
does not need routing still transpile to the physical-cat backends and the logical one, at every
optimisation level.

As results/rq3/notes/checks/10_layout_routing.py: 3 qubits, initialize('000'), one cx, measurements;
seed_transpiler=1. Only whether each transpile goes through is compared: before the migration all
of them did (S18: re-applying TrivialLayout and the embedding in the translation stage makes the
new Qiskit fail with KeyError).
"""
from qiskit import QuantumCircuit, transpile

from qiskit_alice_bob_provider import AliceBobLocalProvider

p = AliceBobLocalProvider()


def circ(a, b, n=3):
    c = QuantumCircuit(n, n)
    c.initialize("0" * n, range(n))
    c.cx(a, b)
    c.measure(range(n), range(n))
    return c


for name in ("EMU:6Q:PHYSICAL_CATS", "EMU:40Q:PHYSICAL_CATS", "EMU:40Q:LOGICAL_TARGET"):
    be = p.get_backend(name)
    for label, (a, b) in (("cx(0,1)", (0, 1)), ("cx(0,2)", (0, 2)), ("cx(2,0)", (2, 0))):
        for lvl in (0, 1, 2, 3):
            observe("%s %s level %d transpiles" % (name, label, lvl),
                    lambda: transpile(circ(a, b), be, optimization_level=lvl, seed_transpiler=1) is not None)
