# For each check, report the first release tag (in range) where the regex no longer matches in the file.
import re, subprocess, sys
REPO = sys.argv[1]
CHECKS = [
 ("QuantumCircuit.bind_parameters", "qiskit/circuit/quantumcircuit.py", r"def bind_parameters\("),
 ("QuantumCircuit.cnot", "qiskit/circuit/quantumcircuit.py", r"def cnot\("),
 ("QuantumCircuit.toffoli", "qiskit/circuit/quantumcircuit.py", r"def toffoli\("),
 ("QuantumCircuit.fredkin", "qiskit/circuit/quantumcircuit.py", r"def fredkin\("),
 ("QuantumCircuit.mct", "qiskit/circuit/quantumcircuit.py", r"def mct\("),
 ("QuantumCircuit.i", "qiskit/circuit/quantumcircuit.py", r"def i\("),
 ("QuantumCircuit.qasm", "qiskit/circuit/quantumcircuit.py", r"def qasm\("),
 ("Instruction.qasm", "qiskit/circuit/instruction.py", r"def qasm\("),
 ("Clifford.table", "qiskit/quantum_info/operators/symplectic/clifford.py", r"def table\("),
 ("quantum_info.PauliTable", "qiskit/quantum_info/__init__.py", r"PauliTable"),
 ("qobj.Qobj", "qiskit/qobj/__init__.py", r"class Qobj\("),
 ("passes.Unroller", "qiskit/transpiler/passes/__init__.py", r"import Unroller"),
 ("passes.CXDirection", "qiskit/transpiler/passes/__init__.py", r"import CXDirection"),
 ("passes.BIPMapping", "qiskit/transpiler/passes/__init__.py", r"import BIPMapping"),
 ("CouplingMap.subgraph", "qiskit/transpiler/coupling.py", r"def subgraph\("),
 ("Target.aquire_alignment", "qiskit/transpiler/target.py", r"aquire_alignment"),
 ("DAGDepNode.condition", "qiskit/dagcircuit/dagdepnode.py", r"def condition\("),
 ("IntegerComparator.num_ancilla_qubits", "qiskit/circuit/library/arithmetic/integer_comparator.py", r"def num_ancilla_qubits\("),
 ("PolynomialPauliRotations.num_ancilla_qubits", "qiskit/circuit/library/arithmetic/polynomial_pauli_rotations.py", r"def num_ancilla_qubits\("),
 ("InstructionSet.circuit_cregs", "qiskit/circuit/instructionset.py", r"circuit_cregs"),
 ("Pauli.__init__ x/z/label", "qiskit/quantum_info/operators/symplectic/pauli.py", r"def __init__\(self, data=None, x=None"),
 ("pauli_basis.pauli_list", "qiskit/quantum_info/operators/symplectic/pauli_utils.py", r"pauli_list=None"),
 ("plot_state_hinton.rho", "qiskit/visualization/state_visualization.py", r"rho=None, filename"),
 ("QuantumCircuit.metadata None", "qiskit/circuit/quantumcircuit.py", r"def metadata\(self, metadata: Optional"),
 ("assemble.max_credits", "qiskit/compiler/assembler.py", r"max_credits: Optional"),
 ("BaseEstimator.__call__", "qiskit/primitives/base/base_estimator.py", r"def __call__\("),
 ("BaseSampler.__call__", "qiskit/primitives/base/base_sampler.py", r"def __call__\("),
 ("Estimator.__init__ observables", "qiskit/primitives/estimator.py", r"observables: BaseOperator"),
 ("Sampler.__init__ circuits", "qiskit/primitives/sampler.py", r"circuits: QuantumCircuit \| Iterable|circuits: QuantumCircuit \| Iterable"),
 ("transpiler.FencedPropertySet", "qiskit/transpiler/__init__.py", r"FencedPropertySet"),
 ("PulseBackendConfiguration.control channel", "qiskit/providers/models/backendconfiguration.py", r"def control\(self, qubits: Iterable\[int\] = None, channel"),
 ("SuzukiTrotter odd-order warning", "qiskit/synthesis/evolution/suzuki_trotter.py", r"SuzukiTrotter for odd orders is deprecated"),
 ("transpile list broadcasting", "qiskit/compiler/transpiler.py", r"isinstance\(value, list\)"),
 ("unroller translation plugin", "qiskit/transpiler/preset_passmanagers/builtin_plugins.py", r"unroller"),
 ("QuantumCircuit.isometry attach", "qiskit/extensions/quantum_initializer/isometry.py", r"QuantumCircuit\.isometry = iso"),
 ("qiskit.converters.ast_to_dag", "qiskit/converters/__init__.py", r"ast_to_dag"),
]
TAGS = [t for t in subprocess.run(["git","-C",REPO,"tag","--list"],capture_output=True,text=True).stdout.split()
        if re.fullmatch(r"(0\.2[3-9]|0\.[3-4][0-9]|1\.[0-9])(\.[0-9]+)?", t)]
def key(t): return tuple(int(x) for x in t.split("."))
TAGS = sorted(TAGS, key=key)
for name, path, rx in CHECKS:
    first_absent, first_present_old = None, None
    for t in TAGS:
        if key(t) < (0,23,2): continue
        txt = subprocess.run(["git","-C",REPO,"show",f"{t}:{path}"],capture_output=True,text=True).stdout
        present = bool(re.search(rx, txt))
        if present and first_present_old is None: pass
        if not present:
            first_absent = t; break
    # last tag in which present (for context)
    last_present = None
    for t in TAGS:
        if key(t) < (0,23,2): continue
        txt = subprocess.run(["git","-C",REPO,"show",f"{t}:{path}"],capture_output=True,text=True).stdout
        if re.search(rx, txt): last_present = t
    print(f"{name:45s} last_present={last_present} first_absent={first_absent}")
