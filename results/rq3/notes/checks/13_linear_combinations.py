# recursive=False on the linear combinations (linear_combinations.py, S9/S10): a term rx(a) and a coefficient a, with {a: b, b: 0.5}
import cirq, sympy
from paulicirq.linear_combinations import LinearCombinationOfOperations, LinearCombinationOfMoments
a, b = sympy.Symbol("a"), sympy.Symbol("b")
q = cirq.LineQubit(0)
res = cirq.ParamResolver({"a": b, "b": 0.5})
for name, mk in (("Operations {(rx(a),): 1}", lambda: LinearCombinationOfOperations({(cirq.rx(a).on(q),): 1.0})),
                 ("Moments {Moment(rx(a)): 1}", lambda: LinearCombinationOfMoments({cirq.Moment([cirq.rx(a).on(q)]): 1.0})),
                 ("Operations {(rx(0.1),): a}", lambda: LinearCombinationOfOperations({(cirq.rx(0.1).on(q),): a}))):
    for rec in (True, False):
        try:
            r = cirq.resolve_parameters(mk(), res, recursive=rec)
            print(f"{name} recursive={rec}: {[(str(k), v) for k, v in r.items()]}")
        except Exception as e:
            print(f"{name} recursive={rec}: {type(e).__name__}: {str(e)[:150]}")
