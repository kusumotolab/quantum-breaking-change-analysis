import collections
import qoin.qrng as m
from qoin.qrng import QRNG

# 1. bit order: make the circuit deterministic (X on chosen qubits instead of H on all)
Orig = m.QuantumCircuit
for ones in ([0], [1], [0, 2]):
    class Fixed(Orig):
        def h(self, qubits):
            for q in ones:
                self.x(q)
            return self
    m.QuantumCircuit = Fixed
    print(f"deterministic X on {ones}: randint(0, 8) ->", QRNG().randint(0, 8))
m.QuantumCircuit = Orig

# 2. distribution over many calls
q = QRNG()
for lo, hi, n in ((0, 8, 3000), (5, 10, 3000)):
    vals = [q.randint(lo, hi) for _ in range(n)]
    c = collections.Counter(vals)
    print(f"randint({lo}, {hi}) x{n}: types {sorted({type(v).__name__ for v in vals})}, "
          f"range [{min(vals)}, {max(vals)}], counts {dict(sorted(c.items()))}")
print("type of _backend:", type(q._backend).__name__)
