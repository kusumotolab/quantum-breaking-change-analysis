import json
BCS = []
RN = "releasenotes/notes/"
def T(fqn, member=None, uncertain=False):
    d = {"fqn": fqn, "member": member}
    if member is not None:
        d["uncertain"] = bool(uncertain)
    return d
def add(desc, refs, bc_type, ctype, targets=None, adapt="", req=False, reqinfo="", filters=None, modules=None):
    co = {"type": ctype}
    if targets is not None:
        co["targets"] = targets
    if filters:
        co["argFilters"] = filters
    if modules:
        co["moduleName"] = modules
    BCS.append({"Id": len(BCS), "Reference": refs, "BC_description": desc, "bc_type": bc_type,
                "Changed_object": co, "Adaptation_method": adapt, "RequireInfo": reqinfo, "RequireInfoFlag": req})
def mods(*names):
    return [T(n) for n in names]
def members(classes, ms, unc=False):
    return [T(c, m, unc) for c in classes for m in ms]
QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
NOTE_NOTE = "Source check: present at tag 0.23.1, absent at tag 1.1.0 (git show / git grep)."

# 0 execute
add("qiskit.execute (qiskit.execute_function.execute) was removed in 1.0.0. Verified: qiskit/execute_function.py is gone at 1.1.0 and qiskit/__init__.py no longer imports execute.",
    [RN+"1.0/remove-execute-699e9aca1662c174.yaml", "PR #11565"], "method_removal", "reference",
    mods("qiskit.execute", "qiskit.execute_function"),
    "Before: from qiskit import execute; job = execute(circuit, backend)  After: from qiskit import transpile; new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)  (or BackendSampler(backend).run(circuit) from qiskit.primitives)")
# 1 BasicAer
add("qiskit.BasicAer and the module qiskit.providers.basicaer were removed in 1.0.0 (deprecated in 0.46). Verified: qiskit/providers/basicaer is gone at 1.1.0 and qiskit/__init__.py no longer binds BasicAer. Replacement qiskit.providers.basic_provider exists at 1.1.0.",
    [RN+"1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"], "alias_removal", "reference",
    mods("qiskit.BasicAer", "qiskit.providers.basicaer"),
    "Before: from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')  After: from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator')  (or BasicSimulator()). statevector_simulator -> qiskit.quantum_info.Statevector(qc); unitary_simulator -> qiskit.quantum_info.Operator(qc).data. Class map: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator.")
# 2 Aer
add("qiskit.Aer and imports from qiskit.providers.aer were removed in 1.0.0. Verified: AerWrapper / Aer binding in qiskit/__init__.py at 0.23.1 is gone at 1.1.0 and the namespace-extension hook (pkgutil.extend_path) is removed.",
    [RN+"1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml", RN+"1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml"], "alias_removal", "reference",
    mods("qiskit.Aer", "qiskit.providers.aer"),
    "Before: from qiskit import Aer / from qiskit.providers.aer import AerSimulator  After: from qiskit_aer import Aer / from qiskit_aer import AerSimulator (requires pip install qiskit-aer)")
# 3 IBMQ
add("qiskit.IBMQ alias object was removed in 1.0.0. Verified: IBMQWrapper in qiskit/__init__.py at 0.23.1 is gone at 1.1.0.",
    [RN+"1.0/remove-ibmq-4bb57a04991da9af.yaml"], "alias_removal", "reference",
    mods("qiskit.IBMQ"),
    "Migrate to the qiskit-ibm-provider package (see the migration guide linked in the release note); no drop-in replacement in qiskit.",
    True, "The note links an external migration notebook; no exact Before->After code was read. Fix depends on how the client used IBMQ.")
# 4 __qiskit_version__
add("qiskit.__qiskit_version__ was removed in 1.0.0 (deprecated 0.25/0.44). Verified: absent at 1.1.0.",
    [RN+"1.0/__qiskit_version__11305-bcf134513641462b.yaml", RN+"0.45/qiskit_terra_version-956916f7b8d7bbb9.yaml"], "field_removal", "reference",
    mods("qiskit.__qiskit_version__"),
    "Before: qiskit.__qiskit_version__  After: qiskit.__version__ (other packages expose their own __version__)")
# 5 extensions
add("The qiskit.extensions module was removed in 1.0.0. Verified: qiskit/extensions is absent at 1.1.0. Operations now live in qiskit.circuit.library (UnitaryGate, Initialize, DiagonalGate, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, HamiltonianGate, MCGupDiag). SingleQubitUnitary, Snapshot and ExtensionError are removed without a same-name replacement (SingleQubitUnitary -> UnitaryGate).",
    [RN+"1.0/remove-extensions-ce520ba419c93c58.yaml", "PR #11488"], "alias_removal", "reference",
    mods("qiskit.extensions"),
    "Before: from qiskit.extensions import UnitaryGate  After: from qiskit.circuit.library import UnitaryGate (same for Initialize, DiagonalGate, Isometry, UCGate, UCRXGate, UCRYGate, UCRZGate, HamiltonianGate). SingleQubitUnitary -> qiskit.circuit.library.UnitaryGate. Snapshot: no replacement (Aer save instructions).")
# 6 duplicates methods
add("Duplicated QuantumCircuit methods cnot, toffoli, fredkin, mct and i were removed in 1.0.0 (deprecated 0.45). Verified: defined in quantumcircuit.py at 0.23.1, absent at 1.1.0.",
    [RN+"1.0/remove-extensions-ce520ba419c93c58.yaml"], "method_removal", "reference",
    members(QC, ["cnot", "toffoli", "fredkin", "mct", "i"], True),
    "Before: qc.cnot(0,1) / qc.toffoli(0,1,2) / qc.fredkin(0,1,2) / qc.mct(ctrls, tgt) / qc.i(0)  After: qc.cx(0,1) / qc.ccx(0,1,2) / qc.cswap(0,1,2) / qc.mcx(ctrls, tgt) / qc.id(0)")
# 7 extension methods
add("QuantumCircuit methods injected by qiskit.extensions (snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz) were removed together with qiskit.extensions in 1.0.0. Verified: assigned as QuantumCircuit.<name> = ... in qiskit/extensions/* at 0.23.1; no such assignment at 1.1.0.",
    [RN+"1.0/remove-extensions-ce520ba419c93c58.yaml"], "method_removal", "reference",
    members(QC, ["snapshot", "squ", "diagonal", "hamiltonian", "isometry", "iso", "uc", "ucrx", "ucry", "ucrz"], True),
    "Append the instruction explicitly, e.g. Before: qc.diagonal(diag, qubits)  After: from qiskit.circuit.library import DiagonalGate; qc.append(DiagonalGate(diag), qubits). Same pattern for UCGate, UCRXGate/UCRYGate/UCRZGate, Isometry, HamiltonianGate, UnitaryGate (squ). snapshot: no replacement.",
    True, "The release note says only 'appending the appropriate instruction'; per-method argument mapping (e.g. isometry/uc arguments) was not verified against the new class constructors.")
# 8 bind_parameters
add("QuantumCircuit.bind_parameters was removed in 1.0.0 (deprecated 0.45). Verified: absent at 1.1.0.",
    [RN+"1.0/remove-bind-parameters-13da38072c28a881.yaml", "PR #11434"], "method_removal", "reference",
    members(QC, ["bind_parameters"], True),
    "Before: qc.bind_parameters(values)  After: qc.assign_parameters(values)  (drop-in with defaults)")
# 9 qasm methods
add("The OpenQASM 2 export methods QuantumCircuit.qasm(), Instruction.qasm() (and overrides) and QuantumRegister/ClassicalRegister.qasm() were removed in 1.0.0. Verified: absent at 1.1.0.",
    [RN+"1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", RN+"1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml", RN+"1.0/rollup-removals-ce8326ea90c0ad99.yaml"], "method_removal", "reference",
    members(QC + ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction", "qiskit.circuit.QuantumRegister", "qiskit.circuit.ClassicalRegister"], ["qasm"], True),
    "Before: qc.qasm()  After: from qiskit import qasm2; qasm2.dumps(qc)  (or qasm2.dump(qc, file)). Instruction.qasm and Register.qasm: no replacement for an isolated instruction/register; export a full circuit with qasm2.dump(s). Pygments-formatted output (qc.qasm(formatted=True)): use the openqasm-pygments package.")
# 10 header/extension_lib
add("QuantumCircuit.header and QuantumCircuit.extension_lib attributes were removed in 1.0.0 (deprecated 0.45). Verified: absent at 1.1.0.",
    [RN+"1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"], "field_removal", "read",
    members(QC, ["header", "extension_lib"], True),
    "No replacement; they were internal details of the legacy OpenQASM 2 exporter. Use qiskit.qasm2.dumps(qc).")
# 11 metadata None
add("QuantumCircuit.metadata can no longer be set to None (0.24 made it always a dict, 1.0 removed None support): the setter raises TypeError for non-dict values and the default is {}. Verified in quantumcircuit.py at 1.1.0 (metadata.setter raises TypeError).",
    [RN+"0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml", RN+"1.0/rollup-removals-ce8326ea90c0ad99.yaml"], None, "write",
    [T(c, "metadata") for c in QC],
    "Before: qc.metadata = None (and tests like `qc.metadata is None`)  After: qc.metadata = {}; test emptiness with `not qc.metadata`")
# 12 DAG metadata default
add("The default value of metadata on DAGCircuit and DAGDependency changed from None to {} in 0.24.",
    [RN+"0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml"], None, "read",
    [T("qiskit.dagcircuit.DAGCircuit", "metadata"), T("qiskit.dagcircuit.DAGDependency", "metadata")],
    "Code testing `dag.metadata is None` should test `not dag.metadata` (or == {}).")
# 13 Bit.register / index
add("Bit.register and Bit.index were removed in 1.0.0 (deprecated 0.25). Verified: absent from qiskit/circuit/bit.py at 1.1.0.",
    [RN+"1.0/fixes_10744-83e5f33f5db74a22.yaml"], "field_removal", "read",
    members(["qiskit.circuit.Bit", "qiskit.circuit.Qubit", "qiskit.circuit.Clbit", "qiskit.circuit.AncillaQubit"], ["register", "index"], True),
    "Before: qubit.register / qubit.index  After: qc.find_bit(qubit) returns BitLocations(index, registers) within a circuit: qc.find_bit(qubit).index, qc.find_bit(qubit).registers")
# 14 Register.name_format
add("Register.name_format was removed in 1.0.0 (deprecated 0.40). Verified: absent at 1.1.0.",
    [RN+"1.0/rollup-removals-ce8326ea90c0ad99.yaml"], "field_removal", "read",
    members(["qiskit.circuit.Register", "qiskit.circuit.QuantumRegister", "qiskit.circuit.ClassicalRegister"], ["name_format"]),
    "No restriction on register names remains; the old pattern was the regular expression [a-z][a-zA-Z0-9_]*.")
# 15 ancilla props
add("IntegerComparator.num_ancilla_qubits and PolynomialPauliRotations.num_ancilla_qubits properties were removed (1.0.0 / 0.45). Verified: absent at 1.1.0.",
    [RN+"1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml", RN+"0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml"], "field_removal", "read",
    members(["qiskit.circuit.library.IntegerComparator", "qiskit.circuit.library.arithmetic.IntegerComparator", "qiskit.circuit.library.PolynomialPauliRotations", "qiskit.circuit.library.arithmetic.PolynomialPauliRotations"], ["num_ancilla_qubits"]),
    "Before: comp.num_ancilla_qubits  After: comp.num_ancillas (PolynomialPauliRotations) / comp.num_ancilla (IntegerComparator, per the release note)")
# 16 classical function names
add("Deprecated lazy names qiskit.circuit.Int1, Int2, classical_function and BooleanExpression (module-level __getattr__ at 0.23.1) are no longer importable from qiskit.circuit at 1.1.0 (the release note lists 'BooleanFunction', but the old __getattr__ table contains BooleanExpression).",
    [RN+"1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml", "PR #11486"], "alias_removal", "reference",
    mods("qiskit.circuit.Int1", "qiskit.circuit.Int2", "qiskit.circuit.classical_function", "qiskit.circuit.BooleanExpression", "qiskit.circuit.BooleanFunction"),
    "Before: from qiskit.circuit import classical_function, Int1  After: from qiskit.circuit.classicalfunction import classical_function; from qiskit.circuit.classicalfunction.types import Int1, Int2 (requires the tweedledum package)")
# 17 qasm module & ast_to_dag
add("The legacy OpenQASM 2 parser module qiskit.qasm and qiskit.converters.ast_to_dag were removed in 1.0.0. Verified: qiskit/qasm has no Python module at 1.1.0 and ast_to_dag is not defined.",
    [RN+"1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml", "PR #11308"], "class_removal", "reference",
    mods("qiskit.qasm", "qiskit.converters.ast_to_dag", "qiskit.converters.ast_to_dag.ast_to_dag"),
    "Before: from qiskit.qasm import Qasm; dag = ast_to_dag(Qasm(filename=f).parse())  After: qc = QuantumCircuit.from_qasm_file(f) (or qiskit.qasm2.load); dag = circuit_to_dag(qc)")
# 18 tools
add("The qiskit.tools module (jupyter, monitor, events/progressbar, visualization, parallel_map, qasm_widget) was removed in 1.0.0. Verified: absent at 1.1.0. qiskit.utils.parallel_map exists at 1.1.0.",
    [RN+"1.0/remove-tools-2d13fc5ec1f45336.yaml", RN+"1.0/remove-ibmq-4bb57a04991da9af.yaml", RN+"1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"], "class_removal", "reference",
    mods("qiskit.tools"),
    "Before: from qiskit.tools import parallel_map  After: from qiskit.utils import parallel_map. qiskit.tools.visualization -> qiskit.visualization. qiskit.tools.jupyter / monitor: use qiskit_ibm_provider equivalents or remove; events/progressbar: no replacement (use tqdm).")
# 19 test
add("qiskit.test (including qiskit.test.mock) is no longer a public module as of 1.0.0. Verified: qiskit/test is absent at 1.1.0.",
    [RN+"1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml", RN+"1.0/remove-ibmq-4bb57a04991da9af.yaml"], "class_removal", "reference",
    mods("qiskit.test"),
    "No alternative; copy needed helpers into the client's own tests. qiskit.test.mock -> qiskit.providers.fake_provider (which itself lost most fake backends, see the fake_provider BC).")
# 20 algorithms
add("qiskit.algorithms was removed in 1.0.0 (deprecated 0.25) and migrated to the qiskit_algorithms package. Verified: absent at 1.1.0.",
    [RN+"1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml", RN+"0.25/deprecate-algorithms-7149dee2da586549.yaml"], "class_removal", "reference",
    mods("qiskit.algorithms"),
    "Before: from qiskit.algorithms import VQE  After: pip install qiskit-algorithms; from qiskit_algorithms import VQE (the new package does not include QuantumInstance/opflow-based algorithms; see https://qisk.it/algo_migration).")
# 21 opflow
add("qiskit.opflow was removed in 1.0.0 (deprecated 0.24/0.44). Verified: absent at 1.1.0.",
    [RN+"1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml"], "class_removal", "reference",
    mods("qiskit.opflow"),
    "Follow the Opflow Migration Guide (https://qisk.it/opflow_migration); typically quantum_info operators (SparsePauliOp, Pauli, Statevector) and primitives replace opflow.",
    True, "No concrete per-class mapping in the release notes or in the library clone (guide is an external page that was not fetched). Fix depends on the opflow classes used.")
# 22 utils
utils_mods = ["quantum_instance", "backend_utils", "mitigation", "measurement_error_mitigation", "run_circuits", "arithmetic", "circuit_utils", "entangler_map", "name_unnamed_args", "validation", "algorithm_globals"]
add("QuantumInstance and algorithm-era helpers in qiskit.utils were removed in 1.0.0: QuantumInstance, backend_utils, mitigation, measurement_error_mitigation, run_circuits, arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation and algorithm_globals. Verified: each file is absent at 1.1.0 and QuantumInstance/algorithm_globals are no longer exported from qiskit.utils.",
    [RN+"1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml", RN+"1.0/remove-algorithm-utils-707648b69af439dc.yaml"], "class_removal", "reference",
    mods("qiskit.utils.QuantumInstance", "qiskit.utils.algorithm_globals") + mods(*["qiskit.utils." + m for m in utils_mods]),
    "QuantumInstance -> primitives (https://qisk.it/qi_migration). algorithm_globals, validation and algorithm utils exist in qiskit_algorithms.utils (pip install qiskit-algorithms).",
    True, "QuantumInstance migration is described only by an external guide that was not fetched; the replacement depends on use. Names exported from qiskit.utils other than QuantumInstance/algorithm_globals (e.g. validation helpers re-exported at top level) were not enumerated exhaustively.")
# 23 util
add("The qiskit.util module (deprecated since 0.17) was removed in 0.25. Verified: qiskit/util.py present at 0.23.1, absent at 1.1.0.",
    [RN+"0.25/remove-util-3cd9eae2efc95176.yaml"], "class_removal", "reference",
    mods("qiskit.util"), "Before: from qiskit.util import X  After: from qiskit.utils import X")
# 24 qinfo synthesis
add("The qiskit.quantum_info.synthesis module was removed in 1.0.0. OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer and two_qubit_cnot_decompose moved to qiskit.synthesis (they are still exported from qiskit.quantum_info at 1.1.0); cnot_rxx_decompose was removed. Verified: module path absent at 1.1.0.",
    [RN+"1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml", "PR #11592"], "alias_removal", "reference",
    mods("qiskit.quantum_info.synthesis", "qiskit.quantum_info.synthesis.cnot_rxx_decompose"),
    "Before: from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer  After: from qiskit.synthesis import OneQubitEulerDecomposer (TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose from qiskit.synthesis, or from qiskit.quantum_info). cnot_rxx_decompose: no replacement stated.")
add("qiskit.quantum_info.decompose_clifford and decompose_cnotdihedral were removed in 1.0.0 (deprecated 0.40). Verified: not exported at 1.1.0; qiskit.synthesis.synth_clifford_full exists.",
    [RN+"1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml", RN+"1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml"], "method_removal", "reference",
    mods("qiskit.quantum_info.decompose_clifford", "qiskit.quantum_info.decompose_cnotdihedral"),
    "Before: from qiskit.quantum_info import decompose_clifford  After: from qiskit.synthesis import synth_clifford_full (decompose_cnotdihedral -> synth_cnotdihedral_full)")
add("The qiskit.transpiler.synthesis module was removed in 1.0.0. aqc moved to qiskit.synthesis.unitary.aqc (AQCSynthesisPlugin to qiskit.transpiler.passes.synthesis), graysynth -> qiskit.synthesis.synth_cnot_phase_aam, cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh. Verified: module absent at 1.1.0.",
    [RN+"1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml", "PR #11570"], "alias_removal", "reference",
    mods("qiskit.transpiler.synthesis"),
    "Before: from qiskit.transpiler.synthesis import graysynth, cnot_synth  After: from qiskit.synthesis import synth_cnot_phase_aam, synth_cnot_count_full_pmh (check signature differences before swapping arguments)")
# quantum_info tables
add("PauliTable, StabilizerTable, random_pauli_table and random_stabilizer_table were removed in 0.45/1.0 (Clifford.table was removed with them). Verified: absent at 1.1.0.",
    [RN+"0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml", RN+"0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"], "class_removal", "reference",
    mods("qiskit.quantum_info.PauliTable", "qiskit.quantum_info.StabilizerTable", "qiskit.quantum_info.random_pauli_table", "qiskit.quantum_info.operators.symplectic.pauli_table", "qiskit.quantum_info.operators.symplectic.stabilizer_table", "qiskit.quantum_info.random.random_pauli_table", "qiskit.quantum_info.random.random_stabilizer_table")
    + members(["qiskit.quantum_info.Clifford"], ["table"], True),
    "PauliTable/StabilizerTable -> PauliList; random_pauli_table -> random_pauli_list; random_stabilizer_table -> random_pauli_list; Clifford.table -> Clifford.tableau")
add("Clifford.__getitem__ / __setitem__ (indexing a Clifford) were removed in 1.0.0 (deprecated 0.44). Verified: absent at 1.1.0. Indexing syntax cannot be located by name; only the dunder members are targeted.",
    [RN+"1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml"], "method_removal", "reference",
    members(["qiskit.quantum_info.Clifford"], ["__getitem__", "__setitem__"]),
    "Before: cliff[i]  After: cliff.tableau[i] (index or iterate through Clifford.tableau)",
    True, "Subscript expressions are not matched by the AST locator; review Clifford objects manually.")
add("pauli_basis no longer accepts pauli_list (0.45); Pauli() no longer accepts separate z, x arrays or the label keyword (0.45). Verified: pauli_basis(num_qubits, weight=False) and Pauli.__init__(self, data=None) at 1.1.0 vs (…, pauli_list=None) and (data=None, x=None, *, z=None, label=None) at 0.23.1.",
    [RN+"0.45/remove_8070-09b64e3a2aca1c2d.yaml", RN+"0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"], "optional_param_removal", "call",
    [T("qiskit.quantum_info.Pauli", "__init__"), T("qiskit.quantum_info.operators.symplectic.pauli.Pauli", "__init__"), T("qiskit.quantum_info.pauli_basis"), T("qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis")],
    "Before: Pauli(z=z, x=x) / Pauli(z, x) / Pauli(label='XYZ')  After: Pauli((z, x)) / Pauli((z, x, phase)) / Pauli('XYZ'). pauli_basis(n, weight, pauli_list=...) -> drop pauli_list.")
add("The module qiskit.quantum_info.operators.pauli and qiskit.quantum_info.operators.symplectic.pauli_table-style shim imports were removed; importing from qiskit.quantum_info.operators.pauli is no longer allowed (0.45).",
    [RN+"0.45/remove_8070-09b64e3a2aca1c2d.yaml"], "alias_removal", "reference",
    mods("qiskit.quantum_info.operators.pauli"),
    "Before: from qiskit.quantum_info.operators.pauli import Pauli  After: from qiskit.quantum_info import Pauli")
add("process_fidelity, average_gate_fidelity, gate_error and diamond_norm no longer coerce arbitrary inputs to the annotated types (1.0.0); the 1.1.0 signatures are typed with Operator | QuantumChannel (verified in measures.py).",
    [RN+"1.0/rollup-removals-ce8326ea90c0ad99.yaml"], None, "call",
    [T("qiskit.quantum_info." + n) for n in ["process_fidelity", "average_gate_fidelity", "gate_error", "diamond_norm"]],
    "Before: process_fidelity(circuit_or_matrix, target)  After: convert inputs explicitly, e.g. process_fidelity(Operator(x), Operator(y)) or a QuantumChannel")
# Estimator
add("PauliList is no longer accepted as an observable of Estimator.run (1.0.0).",
    [RN+"1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml", "PR #11521"], None, "call",
    [T("qiskit.primitives.Estimator", "run"), T("qiskit.primitives.BackendEstimator", "run"), T("qiskit.primitives.BaseEstimator", "run")],
    "Before: estimator.run(circuits, pauli_list)  After: estimator.run(circuits, SparsePauliOp(pauli_list))")
add("Primitives (0.24): the context-manager usage and construction with circuits / observables / parameters were removed from Sampler and Estimator. Verified: Sampler.__init__ / Estimator.__init__ accept only keyword options at 1.1.0 and BaseEstimator __enter__/__exit__/close are gone.",
    [RN+"0.24/delete-args-and-methods-in-primitives-d89d444ec0217ae6.yaml"], "optional_param_removal", "call",
    [T("qiskit.primitives.Sampler", "__init__"), T("qiskit.primitives.Estimator", "__init__"), T("qiskit.primitives.BaseSampler", "__init__"), T("qiskit.primitives.BaseEstimator", "__init__")]
    + members(["qiskit.primitives.Sampler", "qiskit.primitives.Estimator", "qiskit.primitives.BaseSampler", "qiskit.primitives.BaseEstimator"], ["__enter__", "__exit__", "close"]),
    "Before: with Sampler(circuits=[qc]) as s: s(circuit_indices=[0])  After: sampler = Sampler(); job = sampler.run([qc]); result = job.result() (circuits, observables and parameters are passed to run).")
add("PrimitiveJob.submit no longer blocks on execution (0.24), so Sampler.run/Estimator.run return immediately and only result() blocks.",
    [RN+"0.24/primitive-job-submit-a7633872e2ae3c7b.yaml"], None, "call",
    [T("qiskit.primitives.PrimitiveJob", "submit")],
    "Call job.result() before relying on the run having finished.", True, "Behaviour change only; whether a client depends on blocking cannot be decided from the notes.")
# transpiler passes removed
def pas(cls, sub, file):
    return mods("qiskit.transpiler.passes." + cls, "qiskit.transpiler.passes.%s.%s" % (sub, cls), "qiskit.transpiler.passes.%s.%s" % (sub, file))
add("Transpiler passes removed in 1.0.0: Unroller, NoiseAdaptiveLayout, CrosstalkAdaptiveSchedule, LinearFunctionsSynthesis, CXDirection, CheckCXDirection, BIPMapping (and the 'noise_adaptive' layout_method plugin). Verified: classes absent at 1.1.0 and no longer exported from qiskit.transpiler.passes.",
    [RN+"1.0/remove-deprecated-unroller-4693330708c681e0.yaml", RN+"1.0/remove-old-noise-passes-7e157023a04f5f16.yaml", RN+"1.0/rollup-removals-ce8326ea90c0ad99.yaml", RN+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml", RN+"0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml"], "class_removal", "reference",
    pas("Unroller", "basis", "unroller") + pas("NoiseAdaptiveLayout", "layout", "noise_adaptive_layout") + pas("CrosstalkAdaptiveSchedule", "optimization", "crosstalk_adaptive_schedule")
    + pas("LinearFunctionsSynthesis", "synthesis", "linear_functions_synthesis") + pas("CXDirection", "utils", "cx_direction") + pas("CheckCXDirection", "utils", "check_cx_direction") + pas("BIPMapping", "routing", "bip_mapping"),
    "Unroller(basis) -> PassManager([UnrollCustomDefinitions(std_eqlib, basis), BasisTranslator(std_eqlib, basis)]) with std_eqlib = StandardEquivalenceLibrary; LinearFunctionsSynthesis -> HighLevelSynthesis; CXDirection -> GateDirection; CheckCXDirection -> CheckGateDirection; NoiseAdaptiveLayout -> VF2Layout/VF2PostLayout; BIPMapping -> qiskit-bip-mapper plugin; CrosstalkAdaptiveSchedule: no replacement.")
add("Removed transpiler module paths (1.0.0): qiskit.transpiler.passes.scheduling.calibration_creators and qiskit.transpiler.passes.scheduling.rzx_templates; qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit; qiskit.transpiler.runningpassmanager (RunningPassManager, FlowController), qiskit.transpiler.fencedobjs (FencedObject, FencedPropertySet, FencedDAGCircuit). Verified: absent at 1.1.0.",
    [RN+"1.0/rollup-removals-ce8326ea90c0ad99.yaml", RN+"1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml", RN+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"], "alias_removal", "reference",
    mods("qiskit.transpiler.passes.scheduling.calibration_creators", "qiskit.transpiler.passes.scheduling.rzx_templates", "qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit", "qiskit.transpiler.runningpassmanager", "qiskit.transpiler.fencedobjs"),
    "Before: from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder  After: from qiskit.transpiler.passes import RZXCalibrationBuilder (same for RZXCalibrationBuilderNoEcho, rzx_templates). get_vf2_call_limit -> get_vf2_limits. RunningPassManager/FlowController/Fenced*: no direct replacement; use qiskit.passmanager controllers (ConditionalController, DoWhileController, FlowControllerLinear) and PassManager.to_flow_controller().")
add("PassManager.append/replace no longer take max_iteration or the flow-controller keyword arguments (condition, do_while, ...); PassManager.passes() and StagedPassManager.passes() were removed (1.0.0). Verified: append(self, passes) and replace(self, index, passes) at 1.1.0; no `def passes` in qiskit/transpiler at 1.1.0.",
    [RN+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"], "var_keyword_removal", "call",
    [T("qiskit.transpiler.PassManager", "append"), T("qiskit.transpiler.PassManager", "replace"), T("qiskit.transpiler.PassManager", "passes"), T("qiskit.transpiler.StagedPassManager", "passes")],
    "Before: pm.append(my_pass, condition=cond, do_while=dw)  After: from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond)). pm.passes() -> pm.to_flow_controller().tasks")
add("CouplingMap.subgraph was removed in 0.45 (deprecated 0.20). Verified: absent at 1.1.0.",
    [RN+"0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"], "method_removal", "reference",
    members(["qiskit.transpiler.CouplingMap", "qiskit.transpiler.coupling.CouplingMap"], ["subgraph"]),
    "Use CouplingMap.reduce in place of subgraph (per release note; semantics of arguments not compared).", True, "Release note only says reduce 'can be used in place'; argument/return differences not verified.")
add("Target.aquire_alignment (property) and the Target constructor keyword aquire_alignment were removed in 1.0.0. Verified: absent at 1.1.0.",
    [RN+"1.0/deprecate_aquire_alignment-28f64480ed838328.yaml", RN+"0.24/fix-target-aquire_alignment-typo-d32ff31742b448a1.yaml"], "field_removal", "reference",
    members(["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"], ["aquire_alignment"]),
    "Before: Target(aquire_alignment=1) / target.aquire_alignment  After: Target(acquire_alignment=1) / target.acquire_alignment")
add("Target.__init__ keyword aquire_alignment was removed in 1.0.0.",
    [RN+"1.0/deprecate_aquire_alignment-28f64480ed838328.yaml"], "optional_param_removal", "call",
    [T("qiskit.transpiler.Target", "__init__"), T("qiskit.transpiler.target.Target", "__init__")],
    "Rename the keyword aquire_alignment to acquire_alignment.", False, "", {"keywords": ["aquire_alignment"]})
add("DAGCircuit.apply_operation_back/apply_operation_front no longer accept None for qargs/cargs (1.0.0). Verified: 0.23.1 handled None; 1.1.0 calls tuple(qargs).",
    [RN+"1.0/remove-dag-none-be220777dc246803.yaml"], None, "call",
    [T("qiskit.dagcircuit.DAGCircuit", "apply_operation_back", True), T("qiskit.dagcircuit.DAGCircuit", "apply_operation_front", True)],
    "Pass () instead of None.")
add("InstructionDurations.get no longer accepts Qubit objects for qubits (0.45). Verified: the isinstance(qubits, (int, Qubit)) branch is gone at 1.1.0.",
    [RN+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"], None, "call",
    [T("qiskit.transpiler.InstructionDurations", "get"), T("qiskit.transpiler.instruction_durations.InstructionDurations", "get")],
    "Pass integer qubit indices, e.g. durations.get('cx', [0, 1]) instead of Qubit objects.")
add("RZXCalibrationBuilder / RZXCalibrationBuilderNoEcho.__init__ lost qubit_channel_mapping (0.45); verbose moved to position 1 and a target keyword was added. Verified: __init__(instruction_schedule_map, verbose, target) at 1.1.0 vs (instruction_schedule_map, qubit_channel_mapping, verbose) at 0.23.1.",
    [RN+"0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml"], "optional_param_removal", "call",
    [T(p + n, "__init__") for p in ["qiskit.transpiler.passes.", "qiskit.transpiler.passes.calibration.", "qiskit.transpiler.passes.calibration.rzx_builder."] for n in ["RZXCalibrationBuilder", "RZXCalibrationBuilderNoEcho"]],
    "Drop the qubit_channel_mapping argument; pass verbose by keyword.")
# deprecate_function claim: not confirmed -> not included
# preset pass manager default
add("generate_preset_pass_manager: the default of approximation_degree changed from None to 1.0 (1.0.0). Verified in transpiler/preset_passmanagers/__init__.py: approximation_degree=None at 0.23.1, =1.0 at 1.1.0. Calls that omit it now get no approximation.",
    [RN+"1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml", "PR #8595"], "default_value_change", "call",
    [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"), T("qiskit.transpiler.generate_preset_pass_manager")],
    "Pass approximation_degree=None explicitly to keep the old behaviour (None meant 'use the default of the transpile path', see source), otherwise accept 1.0.",
    False, "", {"omits": [{"name": "approximation_degree", "position": None}]})
# convert_to_target defaults
add("convert_to_target: defaults add_delay False->True and new filter_faulty=True (1.0.0). Verified in providers/backend_compat.py.",
    [RN+"1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"], "default_value_change", "call",
    [T("qiskit.providers.backend_compat.convert_to_target"), T("qiskit.providers.convert_to_target")],
    "Pass add_delay=False, filter_faulty=False to keep the old conversion.")
# transpile broadcast
add("transpile() no longer broadcasts lists of per-circuit argument values (0.25). Verified: _parse_transpile_args broadcasting is gone at 1.1.0. A list of circuits as first argument is still accepted.",
    [RN+"0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml"], None, "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile")],
    "Before: transpile([qc]*6, coupling_map=cmaps)  After: [transpile(qc, coupling_map=cm) for cm in cmaps]; or parallel_map.",
    False, "")
add("max_credits was removed from assemble (and the Qobj configs QasmQobjConfig/PulseQobjConfig) in 0.24 and execute. Verified: assemble signature at 1.1.0 has no max_credits.",
    [RN+"0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml"], "optional_param_removal", "call",
    [T("qiskit.assemble"), T("qiskit.compiler.assemble"), T("qiskit.compiler.assembler.assemble"), T("qiskit.qobj.QasmQobjConfig", "__init__"), T("qiskit.qobj.PulseQobjConfig", "__init__")],
    "Drop the max_credits argument; no alternative is necessary.")
add("qiskit.qobj.Qobj class was removed in 0.45. Verified: absent at 1.1.0.",
    [RN+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"], "class_removal", "reference",
    mods("qiskit.qobj.Qobj"), "Before: Qobj  After: QasmQobj or PulseQobj")
add("PulseBackendConfiguration.control lost the channel argument (0.45). Verified: control(self, qubits=None) at 1.1.0.",
    [RN+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"], "optional_param_removal", "call",
    [T("qiskit.providers.models.PulseBackendConfiguration", "control"), T("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration", "control")],
    "Use the qubits argument in place of channel.", False, "", {"keywords": ["channel"]})
# fake provider
fo = open('/tmp/fo').read().split(); fn = open('/tmp/fn').read().split()
removed_fakes = sorted(set(fo) - set(fn))
add("qiskit.providers.fake_provider lost FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2 (+ FakeBackend5QV2/FakeBackendV2LegacyQubitProps/FakeBackendSimple), FakeQasmSimulator, FakeJob, FakeQobj, ConfigurableFakeBackend and every device-specific fake backend (FakeVigo, FakeSherbrooke, ... incl. *V2 variants) in 1.0.0. Verified by comparing names in fake_provider/__init__.py at both tags (the list in targets is the set of Fake* names present at 0.23.1 and absent at 1.1.0) and by confirming no `class <name>` is defined at 1.1.0. Still available: FakeBackend, FakeQasmBackend, FakePulseBackend, Fake1Q, FakeOpenPulse2Q/3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, GenericBackendV2.",
    [RN+"1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml", RN+"1.0/remove-configfake-c009f3d28b4fa12b.yaml", "PR #11376", "PR #11568"], "class_removal", "reference",
    [T("qiskit.providers.fake_provider." + n) for n in removed_fakes] + mods("qiskit.providers.fake_provider.backends", "qiskit.providers.fake_provider.fake_backend_v2", "qiskit.providers.fake_provider.utils.configurable_backend", "qiskit.providers.fake_provider.ConfigurableFakeBackend", "qiskit.providers.fake_provider.FakeBackend5QV2"),
    "Before: from qiskit.providers.fake_provider import FakeSherbrooke  After: pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeSherbrooke (also FakeProvider). FakeBackend5QV2() -> GenericBackendV2(num_qubits=5) (generates different results). ConfigurableFakeBackend -> a suitable FakeBackend.")
add("Pulse jobs are no longer supported in fake backends and the BackendProperties/PulseDefaults models of FakeOpenPulse2Q changed (1.0.0).",
    [RN+"1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml", RN+"1.0/fix-v2-conversion-with-defective-backend-6d9cebe55b06b797.yaml"], None, "reference",
    [T("qiskit.providers.fake_provider.FakeOpenPulse2Q")],
    "Use a pulse-level simulator such as qiskit-dynamics; or use the backend with Qiskit 0.46 and export via qpy.", True, "Notes give no concrete code; impact depends on how the fake backend was used.")
# pulse
pl = ["constant", "zero", "square", "sawtooth", "triangle", "cos", "sin", "gaussian", "gaussian_deriv", "sech", "sech_deriv", "gaussian_square", "drag"]
add("Pulse removals in 1.0.0: qiskit.pulse.instructions.Call (also qiskit.pulse.Call), ParametricPulse and its subclasses in qiskit.pulse.library.parametric_pulses, the discrete pulse library qiskit.pulse.library.discrete (constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag). Verified: modules absent and names no longer exported from qiskit.pulse.library at 1.1.0.",
    [RN+"1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml", RN+"1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml", RN+"1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml"], "class_removal", "reference",
    mods("qiskit.pulse.instructions.Call", "qiskit.pulse.Call", "qiskit.pulse.instructions.call", "qiskit.pulse.library.ParametricPulse", "qiskit.pulse.library.parametric_pulses", "qiskit.pulse.library.discrete") + mods(*["qiskit.pulse.library." + n for n in pl]),
    "Call: no alternative instruction; use pulse.call within a builder context. ParametricPulse -> SymbolicPulse. Discrete pulses -> the SymbolicPulse counterparts (e.g. gaussian(...) -> pulse.Gaussian(...); consult the 0.46 release notes).",
    True, "Per-function discrete->symbolic argument mapping is not in the notes read (they refer to the 0.46 notes, not in the 0.23.1..1.1.0 clone range checked).")
bf = ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]
add("qiskit.pulse.builder circuit-injection helpers were removed in 1.0.0: call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings; build() lost default_transpiler_settings and default_circuit_scheduler_settings. Verified for each function by grep.",
    [RN+"1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml", "PR #11191"], "method_removal", "reference",
    mods(*["qiskit.pulse.builder." + n for n in bf]) + mods(*["qiskit.pulse." + n for n in ["call_gate", "cx", "u1", "u2", "u3", "x", "active_transpiler_settings", "active_circuit_scheduler_settings", "transpiler_settings", "circuit_scheduler_settings"]]),
    "Build a full schedule and call it: sched = schedule(transpile(qc, backend), backend); with pulse.build(backend): pulse.call(sched). Or backend.defaults().instruction_schedule_map.get('x', (0,)) / backend.target['x'][(0,)].calibration.")
add("The build() arguments default_transpiler_settings and default_circuit_scheduler_settings were removed.",
    [RN+"1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"], "optional_param_removal", "call",
    [T("qiskit.pulse.build"), T("qiskit.pulse.builder.build")], "Drop those arguments.", False, "", None)
add("ScheduleBlock.scoped_parameters and search_parameters were removed in 1.0.0. Verified absent at 1.1.0.",
    [RN+"1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml", "Issue #11654", "PR #11692"], "method_removal", "reference",
    members(["qiskit.pulse.ScheduleBlock", "qiskit.pulse.schedule.ScheduleBlock"], ["scoped_parameters", "search_parameters"]),
    "Use ScheduleBlock.parameters, and iterate ScheduleBlock.references comparing to the sub-reference parameters to separate subroutines.")
conv_m = ["convert_acquire", "convert_bundled_acquires", "convert_set_frequency", "convert_shift_frequency", "convert_set_phase", "convert_shift_phase", "convert_delay", "convert_play", "convert_snapshot"]
add("Public per-instruction methods of InstructionToQobjConverter and QobjToInstructionConverter were removed in 1.0.0 (now protected; call the converter object like a function). Verified: 18 such methods at 0.23.1, 0 at 1.1.0 in qobj/converters/pulse_instruction.py.",
    [RN+"1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml", "PR #11410"], "method_removal", "reference",
    members(["qiskit.qobj.converters.InstructionToQobjConverter", "qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"], conv_m)
    + members(["qiskit.qobj.converters.QobjToInstructionConverter", "qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"], conv_m + ["bind_pulse", "convert_parametric"]),
    "Call the converter instance directly: converter(shift, instruction) instead of converter.convert_<kind>(shift, instruction).")
add("to_dict methods of pulse.transforms AlignmentKind, AlignEquispaced and AlignFunc were removed (0.45). Verified absent.",
    [RN+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"], "method_removal", "reference",
    members(["qiskit.pulse.transforms.AlignmentKind", "qiskit.pulse.transforms.AlignEquispaced", "qiskit.pulse.transforms.AlignFunc", "qiskit.pulse.transforms.alignments.AlignmentKind"], ["to_dict"]),
    "No replacement stated in the release note.", True, "Release note names no replacement.")
add("qiskit.scheduler.utils (format_meas_map, measure, measure_all) was removed in 0.45.",
    [RN+"0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml", RN+"0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"], "alias_removal", "reference",
    mods("qiskit.scheduler.utils"),
    "format_meas_map -> qiskit.pulse.utils.format_meas_map; measure/measure_all -> qiskit.pulse.macros.measure / measure_all")
add("Pulse visualization legacy API removed in 1.0.0: qiskit/visualization/pulse package (SchedStyle, PulseStyle, matplotlib.EventsOutputChannels/WaveformDrawer/ScheduleDrawer, interpolation.interp1d/step_wise). Verified: directory absent at 1.1.0.",
    [RN+"1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"], "class_removal", "reference",
    mods("qiskit.visualization.pulse"), "Use qiskit.visualization.pulse_drawer.")
# visualization
add("qiskit.visualization.qcstyle and state_visualization.num_to_latex_ket / numbers_to_latex_terms were removed in 1.0.0. Verified absent.",
    [RN+"1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml", RN+"1.0/fix_11143-d32a262538873a9d.yaml"], "alias_removal", "reference",
    mods("qiskit.visualization.qcstyle", "qiskit.visualization.state_visualization.num_to_latex_ket", "qiskit.visualization.state_visualization.numbers_to_latex_terms"),
    "qcstyle -> qiskit.visualization.circuit.qcstyle; latex helpers -> sympy nsimplify and latex.")
add("The rho keyword of plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec and plot_state_qsphere was removed (0.45). Verified: rho is keyword-only in the 0.23.1 signatures and absent at 1.1.0 for plot_state_hinton and plot_bloch_multivector (the others per the release note).",
    [RN+"0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"], "optional_param_removal", "call",
    [T("qiskit.visualization." + n) for n in ["plot_state_hinton", "plot_bloch_multivector", "plot_state_city", "plot_state_paulivec", "plot_state_qsphere"]],
    "Before: plot_state_city(rho=state)  After: plot_state_city(state)", False, "", {"keywords": ["rho"]})
add("plot_histogram no longer accepts QuasiDistribution/ProbDistribution/distribution dicts (1.0.0); plot_distribution exists at 1.1.0.",
    [RN+"1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"], None, "call",
    [T("qiskit.visualization.plot_histogram"), T("qiskit.visualization.counts_visualization.plot_histogram")],
    "Before: plot_histogram(quasi_dist)  After: plot_distribution(quasi_dist)")
add("plot_histogram default figsize changed from (7, 5) to None (size determined automatically) and hard-coded style options were removed (1.1.0). Verified in counts_visualization.py signature.",
    [RN+"1.1/histogram-style-03807965c3cc2e8a.yaml", "PR #8761"], "default_value_change", "call",
    [T("qiskit.visualization.plot_histogram"), T("qiskit.visualization.counts_visualization.plot_histogram")],
    "Pass figsize=(7, 5) explicitly to keep the old size; apply Matplotlib style files or customise via ax.",
    False, "", {"omits": [{"name": "figsize", "position": 1}]})
add("The default matplotlib circuit drawer style is now 'iqp' (1.0.0; 0.45 warned). The old default is style 'clifford'.",
    [RN+"1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml", RN+"0.45/change-mpl-default-55c19d84713f276c.yaml"], None, "call",
    [T("qiskit.visualization.circuit_drawer")] + members(QC, ["draw"]),
    "Pass style='clifford' to keep the old look, or style='iqp'.", True, "Only the mpl output is affected; the call filter cannot restrict to output='mpl'.")
add("plot_gate_map, plot_coupling_map, plot_error_map and plot_circuit_layout now require the graphviz external dependency (0.45).",
    [RN+"0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml"], None, "environment", None,
    "Install graphviz (https://graphviz.org/download/).")
add("QCircuitImage constructor arguments qregs, cregs, layout, global_phase were removed (0.45, deprecated 0.20). Verified in visualization/circuit/latex.py: __init__ at 0.23.1 has layout, global_phase, qregs, cregs; none at 1.1.0 (later positional parameters shift).",
    [RN+"0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"], "optional_param_removal", "call",
    [T("qiskit.visualization.circuit.latex.QCircuitImage", "__init__")],
    "Infer from the circuit argument; drop these arguments.", False, "", None)
# singleton
gates = ["DCXGate", "ECRGate", "HGate", "IGate", "iSwapGate", "SGate", "SdgGate", "SwapGate", "SXGate", "SXdgGate", "TGate", "TdgGate", "XGate", "RCCXGate", "RC3XGate", "YGate", "ZGate", "CHGate", "CSGate", "CSdgGate", "CSwapGate", "CSXGate", "CXGate", "CCXGate", "C3SXGate", "C3XGate", "C4XGate", "CYGate", "CZGate"]
add("Standard gates XGate, HGate, CXGate, ... (29 gates listed in the note) plus Measure and Reset became singletons (0.45/1.0): setting label, duration, unit, condition (and ctrl_state) on an instance raises. Verified: XGate(SingletonGate) in standard_gates/x.py at 1.1.0 and SingletonGate.__setattr__ raising TypeError in circuit/singleton.py.",
    [RN+"0.45/singletons-83782de8bd062cbc.yaml", RN+"1.0/singletonize-instructions-78723f68cd0ac03f.yaml"], "attribute_type_change", "write",
    [T("qiskit.circuit.library." + g, m) for g in gates for m in ["label", "duration", "unit", "condition", "ctrl_state"]]
    + [T("qiskit.circuit." + g, m) for g in ["Measure", "Reset"] for m in ["label", "duration", "unit", "condition"]],
    "Before: g = XGate(); g.label = 'x'  After: g = XGate(label='x') or g = XGate().to_mutable(); g.label = 'x'. Use gate.c_if(...) for condition.",
    True, "Only the 29 listed gates were targeted via qiskit.circuit.library.<Gate>; the same classes imported from qiskit.circuit.library.standard_gates.* and gates created through QuantumCircuit methods (instruction objects read from qc.data) are not enumerated.")
add("type(XGate()) is XGate is no longer true for singleton gates; use isinstance, or Instruction.base_class.",
    [RN+"0.45/singletons-83782de8bd062cbc.yaml"], None, "reference", None, "Use isinstance(); Instruction.base_class for the base type.", True, "A `type(x) is Cls` test cannot be located by name.") if False else None
# DAGDepNode.condition
add("DAGDepNode.condition attribute and the condition constructor keyword were removed in 0.24. Verified: DAGDepNode at 1.1.0 has no condition attribute.",
    [RN+"0.24/6110-709f6fa891bdb26b.yaml"], "field_removal", "read",
    members(["qiskit.dagcircuit.DAGDepNode", "qiskit.dagcircuit.dagdepnode.DAGDepNode"], ["condition"]),
    "Before: node.condition  After: node.op.condition when node.type == 'op'")
# qpy
add("qiskit.circuit.qpy_serialization was removed in 1.0.0 (deprecated 0.40). Verified absent.",
    [RN+"1.0/rollup-removals-ce8326ea90c0ad99.yaml"], "alias_removal", "reference",
    mods("qiskit.circuit.qpy_serialization"), "Before: from qiskit.circuit.qpy_serialization import dump, load  After: from qiskit.qpy import dump, load")
# pulse deprecated: complex amp skip.
# environment
add("Qiskit Terra 0.25 dropped Python 3.7 (setup.py python_requires >=3.7 at 0.23.1, pyproject requires-python >=3.8 at 1.1.0).",
    [RN+"0.25/drop-python3.7-8689e1fa349a49df.yaml", "pyproject.toml@1.1.0"], None, "environment", None, "Use Python >= 3.8 (1.1.0 deprecates 3.8 but still supports it).")
add("Dependency changes: symengine is a hard requirement (>=0.11), rustworkx >=0.14.0 (was >=0.12.0), psutil and ply no longer required, scipy/numpy bounds changed (requirements.txt at 0.23.1 vs 1.1.0). Default process counts used by parallel_map/transpile may change since psutil was removed.",
    [RN+"1.0/platform-support-f7f693aaf5dec044.yaml", RN+"1.0/symengine_1-c907ed541eeb9a02.yaml", RN+"1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml", RN+"1.0/psutil-dependancy-removed-bf5366f516d92378.yaml", "requirements.txt@0.23.1,1.1.0"], None, "environment", None,
    "Ensure symengine>=0.11 and rustworkx>=0.14.0 are installable; set num_processes / QISKIT_NUM_PROCS if parallelism matters.")
# QPY
add("The default QPY format version emitted by qpy.dump increased across the range (8 in 0.25, 11 in 1.0.0, 12 in 1.1.0 per the release notes); older Qiskit releases may be unable to load QPY files dumped with the new default.",
    [RN+"0.25/qpy-layout-927ab34f2b47f4aa.yaml", RN+"1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml", RN+"1.1/storage-var-a00a33fcf9a71f3f.yaml"], None, "call",
    [T("qiskit.qpy.dump")], "Use qpy.dump(..., version=N) to emit an older format (dump has a version argument at 1.1.0).", False, "")
# 1.1 BackendV1 transpile etc not breaking.
json.dump({"breaking_changes": [b for b in BCS]}, open("bc_final_list.json", "w"), indent=2)
print(len(BCS))
