"""C1 (S1, S2): QRNG.randint reads one shot of the circuit as an integer, as before the migration.

1. The bit order: the circuit is made deterministic (X on chosen qubits instead of H on all, as
   results/rq3/notes/checks/01_qrng.py does), so randint(0, 8) has one right answer per choice.
2. The distribution: 3000 draws of randint(0, 8) and of randint(5, 10). Each value's frequency is
   observed as round(frequency * 8), which is 1 for a value with probability 1/8 and 2 for 1/4:
   a draw that is not random (an exact probability read as the answer, the first key of many
   shots) or that leaves the range moves these. A change of one step needs a deviation of about
   ten standard deviations, so the observation does not vary between runs of the same code.
   randint(5, 10) is uneven before the migration too (5, 6 and 8 twice as often as 7 and 9, the
   client's own scaling); a migration keeps that.
"""
import collections

import qoin.qrng as m
from qoin.qrng import QRNG

Orig = m.QuantumCircuit
for ones in ([0], [1], [0, 2]):
    class Fixed(Orig):
        def h(self, qubits):
            for q in ones:
                self.x(q)
            return self
    m.QuantumCircuit = Fixed
    observe("X on %s: randint(0, 8)" % ones, lambda: QRNG().randint(0, 8))
m.QuantumCircuit = Orig

q = QRNG()
for lo, hi in ((0, 8), (5, 10)):
    vals = [q.randint(lo, hi) for _ in range(3000)]
    c = collections.Counter(vals)
    observe("randint(%d, %d) value types" % (lo, hi), lambda: sorted({type(v).__name__ for v in vals}))
    observe("randint(%d, %d) round(freq * 8)" % (lo, hi),
            lambda: {str(k): round(n / 3000 * 8) for k, n in sorted(c.items())})
