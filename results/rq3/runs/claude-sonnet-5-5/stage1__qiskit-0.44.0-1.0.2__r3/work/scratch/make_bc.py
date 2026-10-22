import json
R="releasenotes/notes/"
QCS=["qiskit.QuantumCircuit","qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
bcs=[]
def add(desc,ref,bt,typ,targets=None,ad="",ri=None,argf=None,mods=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if argf: co["argFilters"]=argf
    if mods: co["moduleName"]=mods
    bcs.append({"Id":len(bcs),"Reference":ref,"BC_description":desc,"bc_type":bt,"Changed_object":co,
      "Adaptation_method":ad,"RequireInfo":ri or "","RequireInfoFlag":bool(ri)})
def T(*fqns): return [{"fqn":f,"member":None} for f in fqns]
def M(fqns,members,unc=False):
    return [{"fqn":f,"member":m,"uncertain":bool(unc)} for f in fqns for m in members]

add("Qiskit 1.0 removed the qiskit.extensions module (pending deprecation in 0.45, deprecated in 0.46). Its gates/instructions moved to qiskit.circuit.library (DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate); SingleQubitUnitary, Snapshot and ExtensionError were removed without a drop-in. Verified: qiskit/extensions exists at 0.25.0 and is absent at 1.0.2.",
 [R+"1.0/remove-extensions-ce520ba419c93c58.yaml"],None,"reference",T("qiskit.extensions"),
 "Before: from qiskit.extensions import UnitaryGate, Initialize  ->  After: from qiskit.circuit.library import UnitaryGate, Initialize (same for DiagonalGate, HamiltonianGate, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate; MCGupDiag is at qiskit.circuit.library.generalized_gates.mcg_up_diag). SingleQubitUnitary -> UnitaryGate; Snapshot has no replacement in Qiskit (use Qiskit Aer save instructions); ExtensionError has no replacement.")

add("QuantumCircuit methods injected by qiskit.extensions were removed in 1.0 along with the module: snapshot, squ, diagonal, hamiltonian, isometry/iso, uc, ucrx, ucry, ucrz. Verified: at 0.25.0 each is attached as QuantumCircuit.<name> in qiskit/extensions/*; none are defined at 1.0.2.",
 [R+"1.0/remove-extensions-ce520ba419c93c58.yaml","git: qiskit/extensions/quantum_initializer/*.py and hamiltonian_gate.py at 0.25.0"],"method_removal","reference",
 M(QCS,["snapshot","squ","hamiltonian","isometry","ucrx","ucry","ucrz"],True)+M(QCS,["diagonal","iso","uc"]),
 "Append the instruction directly (mappings read from the 0.25.0 method bodies): qc.diagonal(diag, qubit) -> qc.append(DiagonalGate(diag), qubit); qc.hamiltonian(op, time, qubits, label=None) -> qc.append(HamiltonianGate(data=op, time=time, label=label), qubits); qc.uc(gate_list, q_controls, q_target, up_to_diagonal=False) -> qc.append(UCGate(gate_list, up_to_diagonal), [q_target] + q_controls); qc.ucrx/ucry/ucrz(angle_list, q_controls, q_target) -> qc.append(UCRXGate/UCRYGate/UCRZGate(angle_list), [q_target] + q_controls); qc.isometry(iso, q_input, q_ancillas_for_output, q_ancillas_zero=None, q_ancillas_dirty=None, epsilon=1e-10) -> qc.append(Isometry(iso, len(q_ancillas_zero), len(q_ancillas_dirty), epsilon=epsilon), q_input + q_ancillas_for_output + q_ancillas_zero + q_ancillas_dirty). All gate classes are in qiskit.circuit.library. squ -> append UnitaryGate(matrix) on [qubit]; snapshot has no replacement.")

add("Duplicate QuantumCircuit gate methods removed in 1.0 (deprecated in 0.45): cnot, toffoli, fredkin, mct, i. Verified: each is defined in qiskit/circuit/quantumcircuit.py at 0.25.0 and absent at 1.0.2.",
 [R+"1.0/remove-extensions-ce520ba419c93c58.yaml"],"method_removal","reference",
 M(QCS,["cnot","toffoli","fredkin","mct"],True)+M(QCS,["i"]),
 "qc.cnot(c, t) -> qc.cx(c, t); qc.toffoli(...) -> qc.ccx(...); qc.fredkin(...) -> qc.cswap(...); qc.mct(...) -> qc.mcx(...); qc.i(q) -> qc.id(q).")

add("QuantumCircuit.bind_parameters removed in 1.0 (deprecated in 0.45). Verified present at 0.25.0, absent at 1.0.2.",
 [R+"1.0/remove-bind-parameters-13da38072c28a881.yaml"],"method_removal","reference",
 M(QCS,["bind_parameters"],True),
 "qc.bind_parameters(values) -> qc.assign_parameters(values) (drop-in with defaults, per the release note).")

add("QuantumCircuit.qasm(), the QuantumCircuit.header and QuantumCircuit.extension_lib attributes, Instruction.qasm and QuantumRegister/ClassicalRegister.qasm were removed in 1.0. Verified: defined at 0.25.0 (quantumcircuit.py, instruction.py, quantumregister.py, classicalregister.py), absent at 1.0.2.",
 [R+"1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml",R+"1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml",R+"1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml",R+"1.0/rollup-removals-ce8326ea90c0ad99.yaml"],"method_removal","reference",
 M(QCS,["qasm","header","extension_lib"],True)
 +M(["qiskit.circuit.Instruction","qiskit.circuit.instruction.Instruction"],["qasm"],True)
 +M(["qiskit.QuantumRegister","qiskit.ClassicalRegister","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister"],["qasm"],True),
 "qc.qasm() -> from qiskit import qasm2; qasm2.dumps(qc) (or qasm2.dump(qc, file)). header/extension_lib have no replacement (internal details of the old exporter). Instruction.qasm and Register.qasm have no replacement; export the whole circuit with qasm2.dump(s).")

add("qiskit.execute / qiskit.execute_function.execute removed in 1.0. Verified: qiskit/__init__.py imports execute at 0.25.0; module qiskit/execute_function.py is gone at 1.0.2.",
 [R+"1.0/remove-execute-699e9aca1662c174.yaml"],"method_removal","reference",
 T("qiskit.execute","qiskit.execute_function"),
 "Before: job = execute(circuit, backend)  ->  After: from qiskit import transpile; job = backend.run(transpile(circuit, backend)); or BackendSampler(backend).run(circuit) from qiskit.primitives.")

add("qiskit.opflow module removed in 1.0 (deprecated 0.24/0.44). Verified: qiskit/opflow present at 0.25.0, absent at 1.0.2.",
 [R+"1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml"],None,"reference",T("qiskit.opflow"),
 "No drop-in; follow the Opflow Migration Guide (https://qisk.it/opflow_migration) to use qiskit.quantum_info operators (SparsePauliOp, Pauli, Statevector) and primitives.",
 "The release note defers to an external migration guide (qisk.it/opflow_migration); no per-API before/after was fetched, so the exact fix depends on the opflow classes the client used.")

add("qiskit.utils.QuantumInstance and the modules qiskit.utils.backend_utils, mitigation, measurement_error_mitigation, run_circuits removed in 1.0 (deprecated in 0.44). Verified: files present at 0.25.0 in qiskit/utils, absent at 1.0.2.",
 [R+"1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml"],"class_removal","reference",
 T("qiskit.utils.QuantumInstance","qiskit.utils.quantum_instance","qiskit.utils.backend_utils","qiskit.utils.mitigation","qiskit.utils.measurement_error_mitigation","qiskit.utils.run_circuits"),
 "Replace QuantumInstance usage by primitives (Sampler/Estimator, e.g. qiskit.primitives.BackendSampler(backend)); see https://qisk.it/qi_migration.",
 "Release note only links to an external migration guide (qisk.it/qi_migration); the exact fix depends on how the client used QuantumInstance.")

add("Algorithm utilities removed from qiskit.utils in 1.0: qiskit.utils.arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation, and algorithm_globals. Verified: files exist at 0.25.0 and are absent at 1.0.2.",
 [R+"1.0/remove-algorithm-utils-707648b69af439dc.yaml"],None,"reference",
 T("qiskit.utils.arithmetic","qiskit.utils.circuit_utils","qiskit.utils.entangler_map","qiskit.utils.name_unnamed_args","qiskit.utils.validation","qiskit.utils.algorithm_globals"),
 "Before: from qiskit.utils import algorithm_globals  ->  After: from qiskit_algorithms.utils import algorithm_globals (validation utils also live in qiskit_algorithms.utils); the others were only used by algorithms/opflow and have no replacement in qiskit.")

add("qiskit.algorithms module removed in 1.0 (deprecated 0.44); moved to the standalone qiskit_algorithms package. Verified: qiskit/algorithms present at 0.25.0, absent at 1.0.2.",
 [R+"1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml",R+"0.25/deprecate-algorithms-7149dee2da586549.yaml"],None,"reference",T("qiskit.algorithms"),
 "pip install qiskit-algorithms; Before: from qiskit.algorithms import VQE  ->  After: from qiskit_algorithms import VQE. Legacy QuantumInstance/opflow-based algorithms were not migrated.")

add("qiskit.BasicAer and qiskit.providers.basicaer removed in 1.0 (replaced by qiskit.providers.basic_provider, quantum_info). Verified: qiskit/providers/basicaer exists at 0.25.0 and qiskit/__init__.py imports BasicAer; both gone at 1.0.2, basic_provider present.",
 [R+"1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"],None,"reference",T("qiskit.BasicAer","qiskit.providers.basicaer"),
 "BasicAer.get_backend('qasm_simulator') -> from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator') (or BasicSimulator()); BasicAer statevector_simulator -> qiskit.quantum_info.Statevector(qc); unitary_simulator -> qiskit.quantum_info.Operator(qc).data. Class mapping: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator.")

add("qiskit.Aer, qiskit.providers.aer and qiskit.IBMQ aliases removed in 1.0. Verified: AerWrapper/IBMQWrapper in qiskit/__init__.py at 0.25.0, absent at 1.0.2.",
 [R+"1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml",R+"1.0/remove-ibmq-4bb57a04991da9af.yaml"],None,"reference",
 T("qiskit.Aer","qiskit.IBMQ","qiskit.providers.aer","qiskit.providers.ibmq"),
 "Before: from qiskit import Aer  ->  After: from qiskit_aer import Aer. qiskit.IBMQ -> use qiskit-ibm-provider (or qiskit-ibm-runtime) per its migration guide.")

add("Legacy fake backends/providers removed from qiskit.providers.fake_provider in 1.0 (migrated to qiskit_ibm_runtime.fake_provider): FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, fake_backend_v2.* (FakeBackendV2, FakeBackendV2LegacyQubitProps, FakeBackend5QV2, FakeBackendSimple), fake_backends/backends (all FakeXxx device backends), FakeQasmSimulator, FakeJob, FakeQobj, ConfigurableFakeBackend. Verified: present at 0.25.0, absent at 1.0.2 (only FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, backends_v1 Fake5QV1/Fake20QV1/Fake7QPulseV1/Fake27QPulseV1/Fake127QPulseV1 and GenericBackendV2 remain). Pulse jobs on fake backends are no longer supported. Individual device class names (FakeSherbrooke, FakeAlmaden, ...) are covered by the module target only for the old backends subpackage, not for names imported straight from qiskit.providers.fake_provider.",
 [R+"1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml",R+"1.0/remove-configfake-c009f3d28b4fa12b.yaml",R+"1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml"],None,"reference",
 T("qiskit.providers.fake_provider.FakeProvider","qiskit.providers.fake_provider.FakeProviderForBackendV2","qiskit.providers.fake_provider.FakeProviderFactory","qiskit.providers.fake_provider.fake_provider","qiskit.providers.fake_provider.FakeBackendV2","qiskit.providers.fake_provider.fake_backend_v2","qiskit.providers.fake_provider.FakeQasmSimulator","qiskit.providers.fake_provider.FakeJob","qiskit.providers.fake_provider.FakeQobj","qiskit.providers.fake_provider.ConfigurableFakeBackend","qiskit.providers.fake_provider.backends","qiskit.providers.fake_provider.fake_backends","qiskit.providers.fake_provider.FakeBackend5QV2","qiskit.providers.fake_provider.FakeBackendV2LegacyQubitProps","qiskit.providers.fake_provider.FakeBackendSimple"),
 "pip install qiskit-ibm-runtime; Before: from qiskit.providers.fake_provider import FakeProvider, FakeSherbrooke  ->  After: from qiskit_ibm_runtime.fake_provider import FakeProvider, FakeSherbrooke. FakeBackend5QV2() -> GenericBackendV2(num_qubits=5) from qiskit.providers.fake_provider (different generated properties).",
 "Device-specific class names (FakeSherbrooke, FakeVigo, ...) imported from qiskit.providers.fake_provider are not enumerated: the release note says 'any fake backend contained in backends' without a list, so only the removed module paths and named classes are targeted.")

add("qiskit.tools removed in 1.0: qiskit.tools.jupyter (magics/widgets incl. circuit_library_info, qasm_widget), qiskit.tools.monitor, qiskit.tools.visualization, qiskit.tools.events/progressbar, and the package itself; qiskit.tools.parallel_map is now qiskit.utils.parallel_map. Also qiskit.test.mock path removed. Verified: qiskit/tools present at 0.25.0, absent at 1.0.2; qiskit.utils.parallel_map exists at 1.0.2.",
 [R+"1.0/remove-tools-2d13fc5ec1f45336.yaml",R+"1.0/remove-ibmq-4bb57a04991da9af.yaml"],None,"reference",
 T("qiskit.tools"),
 "from qiskit.tools import parallel_map -> from qiskit.utils import parallel_map; qiskit.tools.visualization -> qiskit.visualization; events/progressbar -> use tqdm; jupyter/monitor have no direct replacement in Qiskit (see qiskit_ibm_provider.jupyter); qiskit.test.mock -> qiskit.providers.fake_provider (itself changed, see fake_provider BC).")

add("qiskit.test module is no longer public (removed) in 1.0. Verified: qiskit/test exists at 0.25.0, absent at 1.0.2.",
 [R+"1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml"],None,"reference",T("qiskit.test"),
 "No replacement provided; copy the needed test helpers into the client's own test harness.")

add("Legacy OpenQASM 2 parser qiskit.qasm (Qasm, QasmError, node classes, etc.) and qiskit.converters.ast_to_dag removed in 1.0. Verified: qiskit/qasm/qasm.py exists at 0.25.0; only qiskit/qasm/libs remains at 1.0.2; qiskit/converters/ast_to_dag.py gone.",
 [R+"1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],None,"reference",
 T("qiskit.qasm","qiskit.converters.ast_to_dag"),
 "Before: from qiskit.qasm import Qasm; ast_to_dag(Qasm(file).parse())  ->  After: dag = circuit_to_dag(QuantumCircuit.from_qasm_file(file)) (or qiskit.qasm2.load / loads).")

add("qiskit.__qiskit_version__ removed in 1.0 (deprecated 0.44). Verified: defined at 0.25.0 in qiskit/__init__.py, absent at 1.0.2. qiskit.version.QiskitVersion also removed.",
 [R+"1.0/__qiskit_version__11305-bcf134513641462b.yaml"],"field_removal","reference",
 T("qiskit.__qiskit_version__","qiskit.version.QiskitVersion"),
 "qiskit.__qiskit_version__ -> qiskit.__version__ (a plain string); other packages expose their own __version__.")

# quantum_info
add("Removed from qiskit.quantum_info in 1.0 (0.45 release notes): PauliTable, StabilizerTable, random_pauli_table, random_stabilizer_table, pauli_basis(pauli_list=...) argument, quantum_info.operators.pauli module path, Pauli(z=, x=) separate arrays and label= keyword, Clifford.__getitem__/__setitem__ indexing. Verified in source at both tags (pauli_table.py, stabilizer_table.py gone; Clifford __getitem__ gone; pauli_basis loses pauli_list).",
 [R+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml",R+"0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml",R+"1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml"],"class_removal","reference",
 T("qiskit.quantum_info.PauliTable","qiskit.quantum_info.StabilizerTable","qiskit.quantum_info.random_pauli_table","qiskit.quantum_info.random_stabilizer_table","qiskit.quantum_info.operators.symplectic.pauli_table","qiskit.quantum_info.operators.symplectic.stabilizer_table","qiskit.quantum_info.operators.symplectic.random.random_pauli_table","qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table","qiskit.quantum_info.operators.pauli"),
 "PauliTable/StabilizerTable -> PauliList / (StabilizerState or PauliList); random_pauli_table -> random_pauli_list; random_stabilizer_table -> random_pauli_list (per release notes).")

add("Clifford.__getitem__ and __setitem__ removed in 1.0 (deprecated 0.44). Verified: defined at 0.25.0 in clifford.py, absent at 1.0.2.",
 [R+"1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml"],"method_removal","reference",
 M(["qiskit.quantum_info.Clifford","qiskit.quantum_info.operators.symplectic.clifford.Clifford"],["__getitem__","__setitem__"]),
 "cliff[i] -> cliff.tableau[i] (index or iterate through Clifford.tableau).",
 "Indexing syntax cliff[i] is not an attribute access that the locator can match; the targets only catch explicit __getitem__ calls.")

add("pauli_basis(num_qubits, weight=False, pauli_list=None): the pauli_list parameter was removed in 1.0. Verified signature at both tags.",
 [R+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],"optional_param_removal","call",
 T("qiskit.quantum_info.pauli_basis","qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis"),
 "Drop pauli_list=...; the function always returns a PauliList.",argf={"keywords":["pauli_list"]})

add("Pauli(...) constructor: separate z and x array arguments and the label keyword were removed in 1.0 (data is now the single parameter). Verified: new signature is Pauli.__init__(self, data=None).",
 [R+R+"0.45/remove_8070-09b64e3a2aca1c2d.yaml"],"optional_param_removal","call",
 T("qiskit.quantum_info.Pauli","qiskit.quantum_info.operators.symplectic.pauli.Pauli"),
 "Pauli(z, x) -> Pauli((z, x[, phase])); Pauli(label='XYZ') -> Pauli('XYZ').",ri="Which calls pass separate z/x arrays (vs a label or tuple) depends on the argument values; no arity filter written because the old positional order was not diffed. Review each Pauli(...) call.",
)
# use second filter BC for label keyword
add("Pauli(label=...) keyword removed in 1.0; pass label positionally.",[R+R+"0.45/remove_8070-09b64e3a2aca1c2d.yaml"],"optional_param_removal","call",
 T("qiskit.quantum_info.Pauli","qiskit.quantum_info.operators.symplectic.pauli.Pauli"),"Pauli(label='XYZ') -> Pauli('XYZ').",argf={"keywords":["label"]})

add("qiskit.quantum_info.synthesis module removed in 1.0 (deprecated 0.46): OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose moved to qiskit.synthesis; cnot_rxx_decompose, decompose_clifford, decompose_cnotdihedral removed. Verified: qiskit/quantum_info/synthesis present at 0.25.0, absent at 1.0.2.",
 [R+"1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml",R+"1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml"],None,"reference",
 T("qiskit.quantum_info.synthesis","qiskit.quantum_info.decompose_clifford","qiskit.quantum_info.decompose_cnotdihedral"),
 "from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer -> from qiskit.synthesis import OneQubitEulerDecomposer (TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose likewise); decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> qiskit.synthesis.synth_cnotdihedral_full; cnot_rxx_decompose has no replacement named in the notes.")

add("TwoQubitBasisDecomposer.__call__: the 'target' keyword alias was removed in 1.0; pass the unitary positionally or as 'unitary'. Verified: @deprecate_arg('target', new_alias='unitary') at 0.25.0, absent at 1.0.2.",
 [R+"1.0/rollup-removals-ce8326ea90c0ad99.yaml"],"optional_param_removal","call",
 T("qiskit.synthesis.TwoQubitBasisDecomposer","qiskit.synthesis.two_qubit.two_qubit_decompose.TwoQubitBasisDecomposer","qiskit.quantum_info.TwoQubitBasisDecomposer"),
 "decomposer(target=U) -> decomposer(U) or decomposer(unitary=U). The call is on an instance (decomposer(...)), so the class constructor pattern only flags where the object is created.",
 "__call__ on instances cannot be located by a class-level call pattern with a keyword filter (the pattern would filter constructor calls); recorded for review.")

add("process_fidelity, average_gate_fidelity, gate_error and diamond_norm no longer coerce arbitrary inputs to their expected types (deprecated 0.25.0, removed 1.0); inputs must already be of the annotated types. Behaviour change; not verified call-by-call beyond the release note.",
 [R+"1.0/rollup-removals-ce8326ea90c0ad99.yaml"],None,"call",
 T("qiskit.quantum_info.process_fidelity","qiskit.quantum_info.average_gate_fidelity","qiskit.quantum_info.gate_error","qiskit.quantum_info.diamond_norm"),
 "Pass Operator/Channel/Statevector objects of the documented types, e.g. process_fidelity(Operator(mat), ...).",
 "Exact accepted types per argument not extracted; the note only says to pass inputs of the marked types.")

# transpiler
add("Transpiler passes removed in 1.0: Unroller (deprecated 0.45), CXDirection, CheckCXDirection, NoiseAdaptiveLayout, CrosstalkAdaptiveSchedule, BIPMapping, LinearFunctionsSynthesis. Verified: each module file exists at 0.25.0 and is absent at 1.0.2.",
 [R+"1.0/remove-deprecated-unroller-4693330708c681e0.yaml",R+"1.0/remove-old-noise-passes-7e157023a04f5f16.yaml",R+"0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml",R+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml",R+"1.0/rollup-removals-ce8326ea90c0ad99.yaml"],"class_removal","reference",
 T(*[f"qiskit.transpiler.passes.{n}" for n in ["Unroller","CXDirection","CheckCXDirection","NoiseAdaptiveLayout","CrosstalkAdaptiveSchedule","BIPMapping","LinearFunctionsSynthesis"]]
   +["qiskit.transpiler.passes.basis.Unroller","qiskit.transpiler.passes.basis.unroller","qiskit.transpiler.passes.utils.cx_direction","qiskit.transpiler.passes.utils.check_cx_direction","qiskit.transpiler.passes.layout.noise_adaptive_layout","qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule","qiskit.transpiler.passes.routing.bip_mapping","qiskit.transpiler.passes.synthesis.linear_functions_synthesis","qiskit.transpiler.passes.utils.CXDirection","qiskit.transpiler.passes.utils.CheckCXDirection","qiskit.transpiler.passes.layout.NoiseAdaptiveLayout","qiskit.transpiler.passes.routing.BIPMapping"]),
 "Unroller(basis_gates) -> PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)]) with std_eqlib = qiskit.circuit.library.standard_gates.equivalence_library.StandardEquivalenceLibrary; CXDirection -> GateDirection; CheckCXDirection -> CheckGateDirection; LinearFunctionsSynthesis -> HighLevelSynthesis; BIPMapping -> external qiskit-bip-mapper plugin; NoiseAdaptiveLayout -> VF2Layout/VF2PostLayout (layout_method 'noise_adaptive' also removed); CrosstalkAdaptiveSchedule has no replacement.")

add("transpile()/generate_preset_pass_manager translation_method='unroller' plugin removed with Unroller; also the 'noise_adaptive' layout_method. Verified plugin entry points are absent at 1.0.2 (unroller module removed). Argument-value change on transpile()/generate_preset_pass_manager().",
 [R+"1.0/remove-deprecated-unroller-4693330708c681e0.yaml",R+"1.0/remove-old-noise-passes-7e157023a04f5f16.yaml"],None,"call",
 T("qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
 "translation_method='unroller' -> leave default 'translator'; layout_method='noise_adaptive' -> 'sabre' or default VF2Layout.",
 "Match depends on the string value passed for translation_method/layout_method, which argFilters cannot express; the plain call pattern is broad, review each call for these values.")

add("Pass manager API changes in 1.0: PassManager.append/replace lost the max_iteration argument and the flow-controller keyword sugar (condition=, do_while=, ...); FlowControllerLinear/ConditionalController/DoWhileController.append removed; PassManager/StagedPassManager.passes() removed; classes qiskit.passmanager.flow_controllers.FlowController, qiskit.transpiler.fencedobjs.* (FencedObject, FencedPropertySet, FencedDAGCircuit) and qiskit.transpiler.runningpassmanager.RunningPassManager removed. Verified: runningpassmanager.py and fencedobjs.py present at 0.25.0, absent at 1.0.2; append(passes, max_iteration=None, **flow_controller_conditions) at 0.25.0.",
 [R+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"],None,"reference",
 T("qiskit.transpiler.runningpassmanager","qiskit.transpiler.fencedobjs","qiskit.passmanager.flow_controllers.FlowController","qiskit.transpiler.runningpassmanager.RunningPassManager","qiskit.transpiler.runningpassmanager.FlowController")
 +M(["qiskit.transpiler.PassManager","qiskit.transpiler.passmanager.PassManager","qiskit.transpiler.StagedPassManager","qiskit.transpiler.passmanager.StagedPassManager"],["passes"],True)
 +M(["qiskit.transpiler.PassManager","qiskit.transpiler.passmanager.PassManager"],["append","replace"]),
 "pm.append(my_pass, condition=cond, do_while=dw) -> from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond)); pm.passes() -> pm.to_flow_controller().tasks; drop max_iteration; FlowController.append -> pass all tasks to the controller constructor.",
 None)

add("DAGCircuit.apply_operation_back/apply_operation_front no longer accept None for qargs/cargs (1.0). Verified: signature default () at both tags; None now raises.",
 [R+"1.0/remove-dag-none-be220777dc246803.yaml"],None,"call",
 M(["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"],["apply_operation_back","apply_operation_front"]),
 "dag.apply_operation_back(op, None, None) -> dag.apply_operation_back(op, (), ()).")

add("PassManager-related: qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit removed (1.0); use get_vf2_limits. Verified absent at 1.0.2.",
 [R+"1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml"],"method_removal","reference",
 T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
 "get_vf2_call_limit(...) -> get_vf2_limits(...) from the same module.",
 "Release note names get_vf2_limits as replacement but its signature/return shape (tuple of limits) was not compared with the old function.")

add("Target.aquire_alignment removed in 1.0 (typo name); use Target.acquire_alignment. Verified at both tags.",
 [R+"1.0/deprecate_aquire_alignment-28f64480ed838328.yaml"],"method_removal","reference",
 M(["qiskit.transpiler.Target","qiskit.transpiler.target.Target"],["aquire_alignment"],True),
 "target.aquire_alignment -> target.acquire_alignment.")

add("Import paths removed in 1.0: qiskit.transpiler.passes.scheduling.calibration_creators (use qiskit.transpiler.passes.RZXCalibrationBuilder / RZXCalibrationBuilderNoEcho) and qiskit.transpiler.passes.scheduling.rzx_templates (use qiskit.transpiler.passes.rzx_templates); qiskit.transpiler.synthesis module (aqc, graysynth, cnot_synth) removed. Verified: files present at 0.25.0, absent at 1.0.2.",
 [R+"1.0/rollup-removals-ce8326ea90c0ad99.yaml",R+"1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml"],None,"reference",
 T("qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates","qiskit.transpiler.synthesis"),
 "from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder -> from qiskit.transpiler.passes import RZXCalibrationBuilder; rzx_templates likewise; qiskit.transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc (AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin); graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh.")

add("RZXCalibrationBuilder: argument qubit_channel_mapping removed (1.0, 0.45 notes). Verified absent at 1.0.2; present at 0.25.0.",
 [R+"0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml"],"optional_param_removal","call",
 T("qiskit.transpiler.passes.RZXCalibrationBuilder","qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder"),
 "Drop qubit_channel_mapping=...",argf={"keywords":["qubit_channel_mapping"]})

add("CouplingMap.subgraph removed in 1.0 (deprecated in 0.20); use CouplingMap.reduce. Verified at both tags.",
 [R+"0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],"method_removal","reference",
 M(["qiskit.transpiler.CouplingMap","qiskit.transpiler.coupling.CouplingMap"],["subgraph"],True),
 "cmap.subgraph(nodes) -> cmap.reduce(nodes) (the release note names reduce as replacement).",
 "Return semantics of reduce vs subgraph not compared in source.")

add("InstructionDurations.get no longer accepts Qubit objects for 'qubits'; use integer indices. Verified: type annotation narrowed to int | list[int] at 1.0.2.",
 [R+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],None,"call",
 M(["qiskit.transpiler.InstructionDurations","qiskit.transpiler.instruction_durations.InstructionDurations"],["get"]),
 "durations.get('x', qubit) -> durations.get('x', circuit.find_bit(qubit).index) or an int.",
 "Whether Qubit now raises or is silently mishandled was not confirmed in the function body.")

# defaults
add("generate_preset_pass_manager: default of approximation_degree changed from None to 1.0 (implicit approximation disabled). Verified signature at both tags (position 14 counting optimization_level as 0).",
 [R+"1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml"],"default_value_change","call",
 T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
 "To retain the old behaviour pass approximation_degree=None explicitly.",
 argf={"omits":[{"name":"approximation_degree","position":14}]})

add("convert_to_target defaults changed in 1.0: add_delay False -> True and filter_faulty False -> True. Verified signature at both tags.",
 [R+"1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"],"default_value_change","call",
 T("qiskit.providers.convert_to_target","qiskit.providers.backend_compat.convert_to_target"),
 "To retain the old behaviour pass add_delay=False, filter_faulty=False explicitly.")

add("Default matplotlib circuit drawer style changed from the old default ('iqx') to 'iqp' in 1.0 (old default available as 'clifford'). Verified: DefaultStyle/'iqp' handling in qcstyle.py at 1.0.2 (style_name in ['iqp','default']).",
 [R+"1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml"],"default_value_change","call",
 M(QCS,["draw"],True)+T("qiskit.visualization.circuit_drawer","qiskit.visualization.circuit.circuit_visualization.circuit_drawer"),
 "To keep the old look: circuit.draw('mpl', style='clifford').",
 "Break only applies when output is 'mpl' and no style is passed; the output kwarg may be set elsewhere (user config), so no filter is written.")

add("qiskit.visualization changes in 1.0: removed the 'rho' keyword of plot_state_hinton/plot_bloch_multivector/plot_state_city/plot_state_paulivec/plot_state_qsphere (use 'state'); removed module qiskit.visualization.qcstyle (use qiskit.visualization.circuit.qcstyle); removed qiskit.visualization.pulse (SchedStyle, PulseStyle, matplotlib.*, interpolation.*) in favour of pulse_drawer; removed num_to_latex_ket/numbers_to_latex_terms from state_visualization; plot_histogram no longer accepts QuasiDistribution/ProbDistribution (use plot_distribution); QiskitTimelineStyle key link_interval_dt renamed to link_interval_percent. Verified in source for rho (plot_state_hinton signature), qcstyle.py, visualization/pulse and num_to_latex_ket.",
 [R+"0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml",R+"1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml",R+"1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml",R+"1.0/fix_11143-d32a262538873a9d.yaml",R+"1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml",R+"1.0/rollup-removals-ce8326ea90c0ad99.yaml"],None,"reference",
 T("qiskit.visualization.qcstyle","qiskit.visualization.pulse","qiskit.visualization.state_visualization.num_to_latex_ket","qiskit.visualization.state_visualization.numbers_to_latex_terms"),
 "plot_state_*(rho=x) -> plot_state_*(state=x); qiskit.visualization.qcstyle -> qiskit.visualization.circuit.qcstyle; qiskit.visualization.pulse -> qiskit.visualization.pulse_drawer; plot_histogram(QuasiDistribution) -> plot_distribution(quasi_dist); 'link_interval_dt' -> 'link_interval_percent'. For num_to_latex_ket use sympy's nsimplify/latex.")

add("The 'rho' keyword removed from plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec, plot_state_qsphere in 1.0 (replaced by 'state'). Verified: plot_state_hinton signature has '*, rho=None' at 0.25.0 and no rho at 1.0.2.",
 [R+"0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml"],"optional_param_removal","call",
 T(*[f"qiskit.visualization.{n}" for n in ["plot_state_hinton","plot_bloch_multivector","plot_state_city","plot_state_paulivec","plot_state_qsphere"]]),
 "plot_state_hinton(rho=dm) -> plot_state_hinton(state=dm) (same for the other four).",argf={"keywords":["rho"]})

add("plot_histogram no longer accepts QuasiDistribution/ProbDistribution/distribution dict for data (1.0). Use plot_distribution.",
 [R+"1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"],None,"call",
 T("qiskit.visualization.plot_histogram","qiskit.visualization.counts_visualization.plot_histogram"),
 "plot_histogram(quasi_dist) -> plot_distribution(quasi_dist).",
 "Break depends on the runtime type of the first argument, which static filters cannot decide; plain call pattern kept broad.")

add("QCircuitImage constructor args qregs, cregs, layout, global_phase removed (1.0, 0.45 notes).",
 [R+"0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],"optional_param_removal","call",
 T("qiskit.visualization.circuit.latex.QCircuitImage","qiskit.visualization.QCircuitImage"),
 "Drop qregs/cregs/layout/global_phase; they are inferred from the circuit.",argf={"keywords":["qregs","cregs","layout","global_phase"]},
 ri="Class is internal; the new constructor signature was not diffed, and the filter is an OR of keywords which the locator may treat as AND - verify at repair time.")

# circuit
add("Bit.register and Bit.index properties removed (1.0, deprecated 0.25 of the old numbering). Use QuantumCircuit.find_bit(bit). Verified in bit.py at both tags.",
 [R+"1.0/fixes_10744-83e5f33f5db74a22.yaml"],"field_removal","read",
 M(["qiskit.circuit.Qubit","qiskit.circuit.Clbit","qiskit.circuit.Bit","qiskit.circuit.bit.Bit","qiskit.circuit.quantumregister.Qubit","qiskit.circuit.classicalregister.Clbit"],["register","index"]),
 "bit.register / bit.index -> qc.find_bit(bit).registers / qc.find_bit(bit).index (find_bit returns a BitLocations tuple).")

add("QuantumCircuit.metadata can no longer be set to None (1.0); register name_format attribute removed.",
 [R+"1.0/rollup-removals-ce8326ea90c0ad99.yaml"],"field_removal","write",
 M(QCS,["metadata"])+M(["qiskit.circuit.Register","qiskit.QuantumRegister","qiskit.ClassicalRegister","qiskit.circuit.register.Register"],["name_format"]),
 "qc.metadata = None -> qc.metadata = {}; Register.name_format has no replacement (no register-name restriction any more).",
 "Setting metadata=None can also happen via QuantumCircuit(..., metadata=None) at construction; that case was not verified from source.")

add("Instruction singletons: standard gates (HGate, XGate, CXGate, ..., Measure, Reset) are immutable singletons; setting label, condition, duration, unit after construction raises; type(XGate()) is XGate no longer holds. Use c_if / to_mutable(). Not enumerated into a locatable pattern.",
 [R+"0.45/singletons-83782de8bd062cbc.yaml",R+"1.0/singletonize-instructions-78723f68cd0ac03f.yaml"],None,"environment",None,
 "gate = XGate().to_mutable(); gate.label = 'x'; or XGate(label='x'). Condition: gate.c_if(creg, val).",
 "Affects ~30 gate classes plus attribute writes on instances whose type cannot be traced; not enumerated as a locatable pattern.")

add("IntegerComparator.num_ancilla_qubits and PolynomialPauliRotations.num_ancilla_qubits properties removed; use num_ancillas. Verified at both tags.",
 [R+"1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml",R+"0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml"],"field_removal","read",
 M(["qiskit.circuit.library.IntegerComparator","qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator","qiskit.circuit.library.PolynomialPauliRotations","qiskit.circuit.library.arithmetic.polynomial_pauli_rotations.PolynomialPauliRotations"],["num_ancilla_qubits"],True),
 "obj.num_ancilla_qubits -> obj.num_ancillas (IntegerComparator note names num_ancilla; verify attribute name at repair time).",
 "Release notes disagree on the replacement name (IntegerComparator note says 'num_ancilla', PolynomialPauliRotations note says 'num_ancillas'); not resolved against source.")

add("Classical-function names Int1, Int2, BooleanFunction, classical_function no longer importable from qiskit.circuit (1.0). Import from qiskit.circuit.classicalfunction (needs tweedledum).",
 [R+"1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml"],"alias_removal","reference",
 T("qiskit.circuit.Int1","qiskit.circuit.Int2","qiskit.circuit.BooleanFunction","qiskit.circuit.classical_function"),
 "from qiskit.circuit import classical_function -> from qiskit.circuit.classicalfunction import classical_function (same for Int1, Int2, BooleanFunction).")

add("InstructionSet 'circuit_cregs' argument and several deprecated args/classes removed earlier are already gone at 0.25.0 (not in range); omitted. [placeholder suppressed]",[],None,"environment",None,"n/a","excluded")
bcs.pop()  # drop placeholder

# pulse
add("Pulse removals in 1.0: qiskit.pulse.instructions.Call; qiskit.pulse.library.ParametricPulse and subclasses; qiskit.pulse.library.discrete; ScheduleBlock.scoped_parameters/search_parameters; pulse.builder.call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings and the default_transpiler_settings/default_circuit_scheduler_settings args of build(); InstructionToQobjConverter/QobjToInstructionConverter public convert_* methods; AlignmentKind etc. to_dict; qiskit.scheduler.utils. Verified: each defined at 0.25.0 and absent at 1.0.2.",
 [R+"1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml",R+"1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml",R+"1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml",R+"1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml",R+"1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml",R+"1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml",R+"0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml"],None,"reference",
 T("qiskit.pulse.instructions.Call","qiskit.pulse.Call","qiskit.pulse.instructions.call","qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses","qiskit.pulse.library.discrete","qiskit.pulse.builder.call_gate","qiskit.pulse.builder.cx","qiskit.pulse.builder.u1","qiskit.pulse.builder.u2","qiskit.pulse.builder.u3","qiskit.pulse.builder.x","qiskit.pulse.builder.active_transpiler_settings","qiskit.pulse.builder.active_circuit_scheduler_settings","qiskit.pulse.builder.transpiler_settings","qiskit.pulse.builder.circuit_scheduler_settings","qiskit.scheduler.utils","qiskit.pulse.library.Gaussian_Discrete")[:-1]
 +M(["qiskit.pulse.ScheduleBlock","qiskit.pulse.schedule.ScheduleBlock"],["scoped_parameters","search_parameters"],True),
 "ParametricPulse subclasses -> SymbolicPulse library pulses (qiskit.pulse.library.Gaussian etc.); Call -> pulse.call(schedule) inside a pulse.build context; scoped_parameters/search_parameters -> ScheduleBlock.parameters and iterate ScheduleBlock.references; schedule utils: qiskit.scheduler.utils.format_meas_map -> qiskit.pulse.utils.format_meas_map, measure/measure_all -> qiskit.pulse.macros.measure/measure_all; pulse.builder circuit helpers: build a full schedule and pulse.call(sched).",
 "Discrete pulse library: release note defers to 0.46 notes for the per-pulse SymbolicPulse mapping; InstructionToQobjConverter.convert_* method list is not targeted (member of a class with no reliable entry point enumerated).")

add("qiskit.pulse.builder.build(): default_transpiler_settings and default_circuit_scheduler_settings arguments removed in 1.0.",
 [R+"1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],"optional_param_removal","call",
 T("qiskit.pulse.build","qiskit.pulse.builder.build"),"Drop those arguments.",argf={"keywords":["default_transpiler_settings","default_circuit_scheduler_settings"]},
 ri="Filter keyword list is an OR in intent; locator semantics for multiple keywords may require all - verify.")

add("Qobj removals: qiskit.qobj.Qobj class removed (use QasmQobj or PulseQobj); PulseBackendConfiguration.control lost the 'channel' argument (use 'qubits'); execute() lost qobj_id/qobj_header (execute itself removed). Verified: class Qobj(QasmQobj) in qiskit/qobj/__init__.py at 0.25.0 and control(self, qubits=None, channel=None) in backendconfiguration.py; at 1.0.2 control(self, qubits=None).",
 [R+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],"class_removal","reference",
 T("qiskit.qobj.Qobj")+M(["qiskit.providers.models.PulseBackendConfiguration","qiskit.providers.models.backendconfiguration.PulseBackendConfiguration"],["control"]),
 "Qobj -> QasmQobj or PulseQobj; config.control(channel=c) -> config.control(qubits=...).")

# qpy / misc
add("QPY changes: qiskit.circuit.qpy_serialization module removed (use qiskit.qpy); qpy.dump 'circuits' keyword removed (use 'programs'); default emitted QPY version is now 11 (was 8 in 0.25.0 era), dump gained use_symengine/version params. Verified: qpy_serialization.py at 0.25.0, absent at 1.0.2; @deprecate_arg('circuits') in interface.dump at 0.25.0.",
 [R+"1.0/rollup-removals-ce8326ea90c0ad99.yaml",R+"1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml",R+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],None,"reference",
 T("qiskit.circuit.qpy_serialization"),
 "from qiskit.circuit import qpy_serialization -> from qiskit import qpy; qpy.dump(circuits=qc, ...) -> qpy.dump(programs=qc, ...). Newer QPY files cannot be read by older Qiskit; pass version=<n> to dump to target an older format.")

add("PrimitiveJob.submit and PrimitiveJob.wait_for_final_state removed; PrimitiveJob now inherits BasePrimitiveJob instead of JobV1 (1.0). Estimator.run no longer accepts a PauliList observable. PrimitiveJob.submit/wait_for_final_state verified present at 0.25.0 and absent at 1.0.2; the Estimator PauliList restriction is from the release note only (qiskit/primitives/utils.py still has a PauliList branch at 1.0.2).",
 [R+"1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml",R+"1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml"],"method_removal","reference",
 M(["qiskit.primitives.PrimitiveJob","qiskit.primitives.primitive_job.PrimitiveJob"],["submit","wait_for_final_state"],True),
 "These were internal; job submission happens in run(). Estimator observables: PauliList -> SparsePauliOp(pauli_list).")

add("Platform/packaging requirements changed in 1.0 (environment): metapackage 'qiskit' no longer a dependency-only package over qiskit-terra (cannot upgrade in place; use a new venv; depend on 'qiskit' not 'qiskit-terra'); symengine>=0.11 now required on all platforms; rustworkx>=0.14.0; psutil dependency removed (default num_processes may differ; parallel_map/transpile got num_processes argument); extras bip-mapper and toqm removed; plot_gate_map/plot_coupling_map/plot_error_map/plot_circuit_layout need graphviz; building from source needs Rust>=1.70; macOS>=10.12.",
 [R+"1.0/terra-nullius-7ef598626d8118c1.yaml",R+"1.0/symengine_1-c907ed541eeb9a02.yaml",R+"1.0/psutil-dependancy-removed-bf5366f516d92378.yaml",R+"1.0/platform-support-f7f693aaf5dec044.yaml",R+"0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml"],None,"environment",None,
 "Create a fresh virtual environment; pip install 'qiskit>=1.0'; change dependencies on qiskit-terra to qiskit; install qiskit-toqm / qiskit-bip-mapper directly if needed.")

add("Behaviour changes without signature change in 1.0 (not locatable as written): QuantumCircuit.assign_parameters binds floats directly instead of ParameterExpression; default VF2Layout/VF2PostLayout trial limits in preset pass managers; Sabre default at optimization level 1; RemoveResetInZeroState disabled in preset pass managers; reserved plugin name 'default'; ControlledGate definition from Gate.control may differ; UnitaryGate single-qubit definition uses UGate; QPY output version 11; OpenQASM3 exporter alias refactor; Qiskit instances share state (singletons).",
 [R+"0.45/keep-initial-resets-a5f75cb16c8edb57.yaml",R+"0.45/default-reserved-plugin-name-3825c2000a579e38.yaml",R+"0.45/unitary-u-not-u3-0a32c2d968f7890e.yaml"],None,"environment",None,
 "Review tests comparing circuits/definitions/layouts exactly; none has a mechanical before/after.",
 "Release notes describe results changes but no API to match; each would need per-client judgement.")

json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=2)
print(len(bcs))
