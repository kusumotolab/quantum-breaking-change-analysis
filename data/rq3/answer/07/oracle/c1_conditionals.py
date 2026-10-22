"""C1 (S1-S7): ZXPass passes conditional gates through as before the migration: for six circuits
with a conditional gate, the output's operations in a canonical topological order
(canonical_order), each as [name, qubits], and a conditional one as ["if", register or bit, value,
the gates of its body, the gates of its else (only if it has any), qubits]. And a circuit without
conditionals keeps its unitary (up to a global phase).

The circuits are those of results/rq3/notes/checks/07_edge_circuits.py. A conditional gate is made
the way each Qiskit makes it: c_if on 1.1.2 (where the client's pass reads gate.condition), an
if_test block on 2.3.1 (where c_if is gone and only IfElseOp exists). The circuit with an empty
else and the one with a non-empty else need if_test on both.
"""
from qiskit.circuit import ClassicalRegister, Clbit, QuantumCircuit, QuantumRegister
from qiskit.quantum_info import Operator
from qiskit.transpiler import PassManager

from zxpass import ZXPass

HAS_C_IF = hasattr(QuantumCircuit(1).x(0), "c_if")


def cond(qc, condition, add):
    """Put add(qc) under condition: c_if where it exists, an if_test block otherwise."""
    if HAS_C_IF:
        add(qc).c_if(*condition)
    else:
        with qc.if_test(condition):
            add(qc)


def name_of(out, reg):
    return "bit%d" % out.find_bit(reg).index if isinstance(reg, Clbit) else reg.name


def bits_of(reg):
    return [reg] if isinstance(reg, Clbit) else list(reg)


def canonical_order(rows, wires):
    """The rows in one topological order of their dependencies (two operations depend when they
    share a qubit or a clbit, a condition's bits included), the smallest row first among those
    that are free. Qiskit 1.1.2 and 2.3.1 write the same DAG out in different orders (h on q1
    before or after the measure on q0), which is not a difference in the circuit."""
    preds = [{j for j in range(i) if wires[j] & wires[i]} for i in range(len(rows))]
    done, order = set(), []
    while len(order) < len(rows):
        i = min((i for i in range(len(rows)) if i not in done and preds[i] <= done), key=lambda i: repr(rows[i]))
        done.add(i)
        order.append(rows[i])
    return order


def describe(out):
    rows, wires = [], []
    for inst in out.data:
        op, q = inst.operation, [out.find_bit(b).index for b in inst.qubits]
        w = {("q", i) for i in q} | {("c", out.find_bit(b).index) for b in inst.clbits}
        if op.name == "if_else":
            reg, val = op.condition
            body = [i.operation.name for i in op.blocks[0].data]
            els = [i.operation.name for i in op.blocks[1].data] if len(op.blocks) > 1 and op.blocks[1] is not None else []
            row = ["if", name_of(out, reg), int(val), body] + ([els] if els else []) + [q]
        elif getattr(op, "condition", None) is not None:
            reg, val = op.condition
            row = ["if", name_of(out, reg), int(val), [op.name], q]
        else:
            row = [op.name, q]
        if row[0] == "if":
            w |= {("c", out.find_bit(b).index) for b in bits_of(reg)}
        rows.append(row)
        wires.append(w)
    return canonical_order(rows, wires)


def run(qc):
    return describe(PassManager(ZXPass()).run(qc))


q, c = QuantumRegister(2, "q"), ClassicalRegister(1, "c")
qc = QuantumCircuit(q, c); qc.h(0); qc.measure(0, 0); cond(qc, (c, 1), lambda k: k.x(1)); qc.h(1)
observe("1 if, no else", lambda: run(qc))

qc2 = QuantumCircuit(q, c); qc2.h(0); qc2.measure(0, 0)
with qc2.if_test((c, 1)) as else_:
    qc2.x(1)
with else_:
    pass
qc2.h(1)
observe("2 if, empty else", lambda: run(qc2))

qc3 = QuantumCircuit(q, c); qc3.h(0); qc3.measure(0, 0)
with qc3.if_test((c, 1)) as else_:
    qc3.x(1)
with else_:
    qc3.z(1)
qc3.h(1)
observe("3 if, else z", lambda: run(qc3))

c1, d = ClassicalRegister(1, "c"), ClassicalRegister(2, "d")
qc4 = QuantumCircuit(q, c1, d); qc4.h(0); qc4.h(1); qc4.measure(0, c1[0]); qc4.measure(1, d[0])
cond(qc4, (d, 1), lambda k: k.s(0)); qc4.h(0)
observe("4 two registers, if on d==1", lambda: run(qc4))

qc5 = QuantumCircuit(q, c); qc5.h(0); qc5.measure(0, 0); cond(qc5, (c, 1), lambda k: k.z(0))
qc5.measure(0, 0); qc5.h(0)
observe("5 measure, if, measure again", lambda: run(qc5))

qc6 = QuantumCircuit(q, c); qc6.h(0); qc6.measure(0, 0); cond(qc6, (c[0], 1), lambda k: k.x(1)); qc6.h(1)
observe("6 if on a single clbit", lambda: run(qc6))

qc7 = QuantumCircuit(2, global_phase=0.5)
qc7.h(0); qc7.t(0); qc7.cx(0, 1); qc7.s(1); qc7.t(1); qc7.t(1)
observe("7 no conditional: the same unitary up to phase",
        lambda: Operator(PassManager(ZXPass()).run(qc7)).equiv(Operator(qc7)))
