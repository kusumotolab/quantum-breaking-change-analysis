import sys
sys.path.insert(0, "/w/src")
import qiskit, pqca
from qiskit import QuantumCircuit, QuantumRegister
backend = pqca.backend.qiskit()
print("default backend of pqca.backend.qiskit():", type(backend.__closure__[0].cell_contents).__name__ if getattr(backend, "__closure__", None) else backend)
cx = QuantumCircuit(2); cx.cx(0, 1)
tes = pqca.tessellation.one_dimensional(10, 2)
for init in ([1] * 10, [1, 0, 1, 1, 0, 0, 1, 0, 1, 1]):
    a = pqca.Automaton(init, [pqca.UpdateFrame(tes, cx), pqca.UpdateFrame(tes.shifted_by(1), cx)], backend)
    print(f"README example from {init}: " + " -> ".join(str(next(a)) for _ in range(3)))
ra, rb = QuantumRegister(1, "a"), QuantumRegister(1, "b")
two = QuantumCircuit(ra, rb); two.cx(ra[0], rb[0])
try:
    f = pqca.UpdateFrame(tes, two)
    print("cell circuit with registers a(1), b(1): first instructions", [(i[0].name, [q._index for q in i[1]]) for i in f.full_circuit_instructions[:3]])
    a = pqca.Automaton([1] * 10, [f], backend)
    print("  one step from all ones:", next(a))
except Exception as e:
    print(f"cell circuit with registers a(1), b(1): {type(e).__name__}: {str(e)[:150]}")
