from qiskit import QuantumCircuit, transpile
qc=QuantumCircuit(8); qc.mcx([0,1,2,3],4,ancilla_qubits=[5,6,7],mode='v-chain')
print(qc.count_ops())
print(transpile(qc,optimization_level=3).count_ops())
print(transpile(qc,optimization_level=3,basis_gates=['cx','ry','rz','u','x']).count_ops())
