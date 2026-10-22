from qiskit import QuantumCircuit, transpile
from qiskit.circuit import AncillaRegister
import warnings; warnings.simplefilter("ignore")
qc=QuantumCircuit(4); a=AncillaRegister(2); qc.add_register(a)
qc.mcx([0,1,2],3,ancilla_qubits=a,mode='v-chain')
print(qc.count_ops(), transpile(qc,optimization_level=3).count_ops())
print(transpile(qc,basis_gates=['cx','u'],optimization_level=3).count_ops())
