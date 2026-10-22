"""C3 (S4): an expression with a variable that is only in quadratic terms (dimod 0.8 gives it the
linear bias int 0, not 0.0) still compiles to the same QUBO, Ising model and energy; and a
Placeholder in the expression is still evaluated with the value fed.

The direction of a quadratic key is not looked at here (C4 does): each key is sorted first.
"""
from pyqubo import Placeholder, Qbit


def unordered(quadratic):
    return sorted([sorted(k, key=repr), v] for k, v in quadratic.items())


def qubo(m, **kw):
    q, offset = m.to_qubo(**kw)
    return unordered(q), offset


def ising(m, **kw):
    h, J, offset = m.to_ising(**kw)
    return h, unordered(J), offset


x, y, z = Qbit("x"), Qbit("y"), Qbit("z")
a = Placeholder("a")
m = (x * y + y * z + 3 * z).compile()            # x only in x*y
observe("x*y + y*z + 3*z to_qubo", lambda: qubo(m))
observe("x*y + y*z + 3*z to_ising", lambda: ising(m))
observe("x*y + y*z + 3*z energy(1, 1, 0)", lambda: m.energy({"x": 1, "y": 1, "z": 0}, vartype="BINARY"))
m2 = (a * x * y + z).compile()                    # x and y only in a*x*y
observe("a*x*y + z to_qubo a=2", lambda: qubo(m2, feed_dict={"a": 2.0}))
observe("a*x*y + z to_qubo a=-1.5", lambda: qubo(m2, feed_dict={"a": -1.5}))
m3 = ((x + y - a) ** 2).compile()
observe("(x + y - a)**2 to_qubo a=2", lambda: qubo(m3, feed_dict={"a": 2.0}))
observe("(x + y - a)**2 to_ising a=2", lambda: ising(m3, feed_dict={"a": 2.0}))
