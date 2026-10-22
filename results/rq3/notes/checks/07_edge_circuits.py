from qiskit.circuit import QuantumCircuit, QuantumRegister, ClassicalRegister, IfElseOp, Clbit
from qiskit.transpiler import PassManager
from zxpass import ZXPass

def desc(out, inst):
    op = inst.operation
    q = [out.find_bit(b).index for b in inst.qubits]
    c = [out.find_bit(b).index for b in inst.clbits]
    if isinstance(op, IfElseOp):
        reg, val = op.condition
        name = reg.name if hasattr(reg, "name") and not isinstance(reg, Clbit) else f"bit{out.find_bit(reg).index}"
        body = [i.operation.name for i in op.blocks[0].data]
        els = "" if len(op.blocks) < 2 or op.blocks[1] is None else f" else{[i.operation.name for i in op.blocks[1].data]}"
        return f"if({name}=={val}){body}{els}@q{q}c{c}"
    return f"{op.name}@q{q}c{c}"

def show(name, qc):
    try:
        out = PassManager(ZXPass()).run(qc)
        print(f"{name}: " + " ".join(desc(out, i) for i in out.data))
    except Exception as e:
        print(f"{name}: {type(e).__name__}: {str(e)[:150]}")

q, c = QuantumRegister(2, "q"), ClassicalRegister(1, "c")
qc = QuantumCircuit(q, c); qc.h(0); qc.measure(0, 0)
with qc.if_test((c, 1)):
    qc.x(1)
qc.h(1); show("1 if, no else", qc)

qc = QuantumCircuit(q, c); qc.h(0); qc.measure(0, 0)
with qc.if_test((c, 1)) as else_:
    qc.x(1)
with else_:
    pass
qc.h(1); show("2 if, empty else", qc)

qc = QuantumCircuit(q, c); qc.h(0); qc.measure(0, 0)
with qc.if_test((c, 1)) as else_:
    qc.x(1)
with else_:
    qc.z(1)
qc.h(1); show("3 if, else z", qc)

c1, d = ClassicalRegister(1, "c"), ClassicalRegister(2, "d")
qc = QuantumCircuit(q, c1, d); qc.h(0); qc.h(1); qc.measure(0, c1[0]); qc.measure(1, d[0])
with qc.if_test((d, 1)):
    qc.s(0)
qc.h(0); show("4 two registers, if on d==1", qc)

qc = QuantumCircuit(q, c); qc.h(0); qc.measure(0, 0)
with qc.if_test((c, 1)):
    qc.z(0)
qc.measure(0, 0); qc.h(0); show("5 measure, if, measure again", qc)

qc = QuantumCircuit(q, c); qc.h(0); qc.measure(0, 0)
with qc.if_test((c[0], 1)):
    qc.x(1)
qc.h(1); show("6 if on a single clbit", qc)
