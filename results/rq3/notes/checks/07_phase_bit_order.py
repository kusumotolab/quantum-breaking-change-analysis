# ZXPass on circuits without conditionals: global phase, bit order, and the unitary.
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit.circuit import Qubit, Clbit
from qiskit.transpiler import PassManager
from qiskit.quantum_info import Operator
from zxpass import ZXPass
pm = PassManager(ZXPass())
qc = QuantumCircuit(2, global_phase=0.5)
qc.h(0); qc.t(0); qc.cx(0, 1); qc.s(1); qc.t(1); qc.t(1)
out = pm.run(qc)
print("1 global_phase in", round(float(qc.global_phase), 6), "out", round(float(out.global_phase), 6),
      "| Operator equal (with phase):", Operator(out) == Operator(qc),
      "| equiv up to phase:", Operator(out).equiv(Operator(qc)))
qr = QuantumRegister(2, "q"); cr = ClassicalRegister(1, "c")
qc2 = QuantumCircuit([Qubit()], qr, cr)
qc2.h(0); qc2.cx(0, 1); qc2.x(2); qc2.measure(1, 0)
out2 = pm.run(qc2)
idx = lambda c: [(c.find_bit(q).registers[0][0].name if c.find_bit(q).registers else "loose") + str(c.find_bit(q).index) for q in c.qubits]
print("2 qubits in", idx(qc2), "out", idx(out2), "| same bit objects in order:", list(out2.qubits) == list(qc2.qubits))
print("2 ops out", [(i.operation.name, [out2.find_bit(q).index for q in i.qubits]) for i in out2.data])
