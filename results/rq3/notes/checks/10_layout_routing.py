# transpile to the physical-cat backends: circuits whose two-qubit gates do or do not need routing
from qiskit import QuantumCircuit, transpile
from qiskit_alice_bob_provider import AliceBobLocalProvider
p = AliceBobLocalProvider()
def circ(a, b, n=3):
    c = QuantumCircuit(n, n); c.initialize("0" * n, range(n)); c.cx(a, b); c.measure(range(n), range(n)); return c
for name in ("EMU:6Q:PHYSICAL_CATS", "EMU:40Q:PHYSICAL_CATS", "EMU:40Q:LOGICAL_TARGET"):
    be = p.get_backend(name)
    for label, c in (("cx(0,1)", circ(0, 1)), ("cx(0,2)", circ(0, 2)), ("cx(2,0)", circ(2, 0))):
        res = []
        for lvl in (0, 1, 2, 3):
            try:
                t = transpile(c, be, optimization_level=lvl, seed_transpiler=1)
                fl = t.layout.final_index_layout() if t.layout else None
                meas = {t.find_bit(i.clbits[0]).index: t.find_bit(i.qubits[0]).index for i in t.data if i.operation.name == "measure"}
                ok = fl is not None and all(meas[v] == fl[v] for v in meas)
                res.append(f"L{lvl}:ok{'' if ok else '(layout≠measure)'}")
            except Exception as e:
                res.append(f"L{lvl}:{type(e).__name__}")
        print(name, label, " ".join(res))
