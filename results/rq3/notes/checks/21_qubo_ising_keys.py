from pyqubo import Qbit, Spin
x, y, z, w = Qbit("x"), Qbit("y"), Qbit("z"), Qbit("w")
cases = {
    "x*y + y*z + 3*z": x * y + y * z + 3 * z,
    "z*x + w*y + 2*x": z * x + w * y + 2 * x,
    "(w + z + x - 1)**2": (w + z + x - 1) ** 2,
    "x*y": x * y,
}
for name, e in cases.items():
    try:
        m = e.compile()
        q, off = m.to_qubo()
        qi, _ = m.to_qubo(index_label=True)
        lin, quad, off2 = m.to_ising()
        print(f"{name}: order {m.variable_order} | qubo {sorted((k, round(v, 4)) for k, v in q.items() if k[0] != k[1])} | qubo index {sorted(k for k in qi if k[0] != k[1])} | ising {sorted((k, round(v, 4)) for k, v in quad.items())}")
    except Exception as ex:
        print(f"{name}: {type(ex).__name__}: {str(ex)[:120]}")
from pyqubo import Placeholder
a = Placeholder("a")
for name, e in {"a*x*y + z": a * x * y + z, "(x + y - a)**2": (x + y - a) ** 2}.items():
    try:
        m = e.compile()
        q, off = m.to_qubo(feed_dict={"a": 2.0})
        lin, quad, off2 = m.to_ising(index_label=True, feed_dict={"a": 2.0})
        print(f"placeholder {name}: qubo {sorted((k, round(v, 4)) for k, v in q.items())} offset {off} | ising index {sorted((k, round(v, 4)) for k, v in quad.items())}")
    except Exception as ex:
        print(f"placeholder {name}: {type(ex).__name__}: {str(ex)[:120]}")
