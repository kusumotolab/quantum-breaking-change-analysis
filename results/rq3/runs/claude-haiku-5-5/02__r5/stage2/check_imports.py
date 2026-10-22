import importlib, traceback
stmts = [
 "from qiskit import transpile",
 "from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister, transpile",
 "from qiskit.circuit import QuantumCircuit, QuantumRegister, ClassicalRegister",
 "from qiskit.circuit.library import StatePreparation",
 "from qiskit.circuit.library import UnitaryGate",
 "from qiskit.converters import circuit_to_dag",
 "from qiskit.providers.fake_provider import *",
 "from qiskit.quantum_info import Statevector, DensityMatrix",
 "from qiskit.quantum_info import Statevector, state_fidelity, DensityMatrix",
 "from qiskit.quantum_info.analysis import hellinger_fidelity, hellinger_distance",
 "from qiskit.transpiler import CouplingMap, Layout",
 "from qiskit.transpiler import CouplingMap",
 "from qiskit.transpiler import PassManager",
 "from qiskit.transpiler.passes import Depth",
 "from qiskit_aer import AerSimulator",
 "from qiskit_aer.noise import NoiseModel",
 "from qiskit_algorithms import EstimationProblem",
 "from qiskit_algorithms import AmplitudeEstimation, FasterAmplitudeEstimation",
 "from qiskit_ibm_runtime import QiskitRuntimeService",
 "from qiskit_ibm_runtime import SamplerV2",
 "from qiskit_ibm_runtime.fake_provider import *",
 "from qiskit_ibm_runtime import Sampler",
 "from qiskit.primitives import StatevectorSampler",
 "from qiskit.providers.fake_provider import FakeManilaV2, FakeMelbourneV2",
]
bad = 0
for s in stmts:
    try:
        exec(s, {})
        print("OK  ", s)
    except Exception as e:
        bad += 1
        print("FAIL", s, "->", type(e).__name__, str(e)[:160])
print("failures:", bad)
