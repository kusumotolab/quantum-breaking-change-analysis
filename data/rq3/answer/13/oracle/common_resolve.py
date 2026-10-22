"""Shared by C4 and C5 (S4-S9, S11): the client's parameterised objects, each holding the symbol a,
resolved with {a: b, b: 0.5} through cirq.resolve_parameters with the recursive given in REC.

What is observed for each object is the values it holds after resolution, as strings: "0.5" when
resolved to the end, "b" when resolved one step. The objects: the three gates of
results/rq3/notes/checks/13_recursive.py, the two linear combinations of 13_linear_combinations.py
(a term rx(a), and a coefficient a), and a GateBlock over a one-qubit generator of rx(a) (GateBlock
and OpTreeGenerator, S4 and S11).
"""
import cirq
import sympy

from paulicirq.gates import GateBlock, GlobalPhaseGate, PauliWordExpGate
from paulicirq.gates.general_rotation import General1BitRotation
from paulicirq.linear_combinations import LinearCombinationOfMoments, LinearCombinationOfOperations
from paulicirq.op_tree import OpTreeGenerator
from paulicirq.pauli import PauliWord

a, b = sympy.Symbol("a"), sympy.Symbol("b")
q = cirq.LineQubit(0)
res = cirq.ParamResolver({"a": b, "b": 0.5})


class Gen(OpTreeGenerator):
    num_qubits = 1

    def __call__(self, qubits, **kwargs):
        return [cirq.rx(a).on(qubits[0])]

    def params(self):
        return (a,)


def held(g):
    return {k: str(v) for k, v in sorted(vars(g).items())
            if isinstance(v, (sympy.Basic, float, int)) and not isinstance(v, bool)}


def terms(lc):
    return sorted([str(k), str(v)] for k, v in lc.items())


cases = {
    "GlobalPhaseGate(a)": (lambda: GlobalPhaseGate(a), held),
    "PauliWordExpGate(a, XZ)": (lambda: PauliWordExpGate(a, PauliWord("XZ")), held),
    "General1BitRotation(a, a, a)": (lambda: General1BitRotation(a, a, a), held),
    "LinearCombinationOfOperations {(rx(a),): 1}":
        (lambda: LinearCombinationOfOperations({(cirq.rx(a).on(q),): 1.0}), terms),
    "LinearCombinationOfMoments {Moment(rx(a)): 1}":
        (lambda: LinearCombinationOfMoments({cirq.Moment([cirq.rx(a).on(q)]): 1.0}), terms),
    "LinearCombinationOfOperations {(rx(0.1),): a}":
        (lambda: LinearCombinationOfOperations({(cirq.rx(0.1).on(q),): a}), terms),
    "GateBlock(rx(a))":
        (lambda: GateBlock(Gen()), lambda g: [str(op) for op in cirq.decompose_once(g.on(q))]),
}
for name, (make, show) in cases.items():
    observe("%s, recursive=%s" % (name, REC), lambda: show(cirq.resolve_parameters(make(), res, recursive=REC)))
