"""C4 (S5, S6): the quadratic keys that to_qubo and to_ising return point the same way as before the
migration (('x', 'y'), not ('y', 'x')), with labels and with index labels (index_label=True).

The four expressions are those of results/rq3/notes/checks/21_qubo_ising_keys.py.
"""
from pyqubo import Qbit

x, y, z, w = Qbit("x"), Qbit("y"), Qbit("z"), Qbit("w")
cases = {"x*y + y*z + 3*z": x * y + y * z + 3 * z, "z*x + w*y + 2*x": z * x + w * y + 2 * x,
         "(w + z + x - 1)**2": (w + z + x - 1) ** 2, "x*y": x * y}
for name, e in cases.items():
    m = e.compile()
    observe(name + " to_qubo", lambda: m.to_qubo()[0])
    observe(name + " to_qubo index", lambda: m.to_qubo(index_label=True)[0])
    observe(name + " to_ising", lambda: m.to_ising()[1])
    observe(name + " to_ising index", lambda: m.to_ising(index_label=True)[1])
