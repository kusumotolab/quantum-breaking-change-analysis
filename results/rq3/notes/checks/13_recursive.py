import cirq, sympy
from paulicirq.gates import PauliWordExpGate, GlobalPhaseGate
from paulicirq.gates.general_rotation import General1BitRotation
from paulicirq.pauli import PauliWord
a, b = sympy.Symbol("a"), sympy.Symbol("b")
res = cirq.ParamResolver({"a": b, "b": 0.5})
def params(g):
    return {k: v for k, v in vars(g).items() if isinstance(v, (sympy.Basic, float, int)) and not isinstance(v, bool)}
for name, mk in (("GlobalPhaseGate(a)", lambda: GlobalPhaseGate(a)),
                 ("PauliWordExpGate(a, XZ)", lambda: PauliWordExpGate(a, PauliWord("XZ"))),
                 ("General1BitRotation(a, a, a)", lambda: General1BitRotation(a, a, a))):
    for rec in (True, False):
        try:
            print(f"{name} recursive={rec}: {params(cirq.resolve_parameters(mk(), res, recursive=rec))}")
        except Exception as e:
            print(f"{name} recursive={rec}: {type(e).__name__}: {str(e)[:120]}")
