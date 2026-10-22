import json
N="releasenotes/notes/"
bcs=[]
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member: d["uncertain"]=bool(unc)
    return d
def add(desc,ref,bct,typ,targets,adapt,flag=False,info="",argf=None,mod=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if argf: co["argFilters"]=argf
    if mod: co["moduleName"]=mod
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":bct,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfoFlag":flag,"RequireInfo":info if flag else ""})
def mods(*names): return [T(n) for n in names]
FP="qiskit.providers.fake_provider"

add("qiskit.extensions removed in 1.0 (deprecated 0.45/0.46). Source: qiskit/extensions/ exists at 0.23.1, absent at 1.1.0. Gates moved to qiskit.circuit.library (UnitaryGate, Initialize, DiagonalGate, HamiltonianGate, Isometry, UCGate, UCPauliRotGate, UCRXGate/UCRYGate/UCRZGate, MCGupDiag); SingleQubitUnitary, Snapshot and ExtensionError have no equivalent (UnitaryGate replaces SingleQubitUnitary).",
 [N+"1.0/remove-extensions-ce520ba419c93c58.yaml [upgrade_circuits]",N+"0.45/deprecate-extensions-d7ab3fca19962e2e.yaml"],"alias_removal","reference",
 mods("qiskit.extensions"),
 "Before: from qiskit.extensions import UnitaryGate, Initialize  ->  After: from qiskit.circuit.library import UnitaryGate, Initialize (confirmed exported at 1.1.0). SingleQubitUnitary -> UnitaryGate; Snapshot (use Aer save instructions) and ExtensionError have no replacement.")
add("QuantumCircuit gate-helper methods added by qiskit.extensions removed in 1.0: snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz (assigned onto QuantumCircuit at 0.23.1, no longer present at 1.1.0).",
 [N+"1.0/remove-extensions-ce520ba419c93c58.yaml [upgrade_circuits]"],"method_removal","reference",
 [T(c,m,True) for c in ("qiskit.circuit.QuantumCircuit","qiskit.QuantumCircuit") for m in ("snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz")],
 "Release note: 'These operations can still be performed by appending the appropriate instruction to a quantum circuit', e.g. qc.append(DiagonalGate(...), qubits) / qc.append(Isometry(...), ...) from qiskit.circuit.library. squ/snapshot: use UnitaryGate / no replacement. Exact per-method Before->After beyond that is not given in the note.",
 True,"Release note only states to append the equivalent instruction; per-method argument mapping (qubit ordering, e.g. isometry) not documented in the note; client-specific.")
add("Duplicate QuantumCircuit gate methods removed in 1.0 (deprecated 0.45): cnot, toffoli, fredkin, mct, i. Present at 0.23.1 (def in quantumcircuit.py), absent at 1.1.0.",
 [N+"1.0/remove-extensions-ce520ba419c93c58.yaml [upgrade_circuits]",N+"0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml"],"method_removal","reference",
 [T(c,m,True) for c in ("qiskit.circuit.QuantumCircuit","qiskit.QuantumCircuit") for m in ("cnot","toffoli","fredkin","mct","i")],
 "qc.cnot(a,b) -> qc.cx(a,b); qc.toffoli(...) -> qc.ccx(...); qc.fredkin(...) -> qc.cswap(...); qc.mct(...) -> qc.mcx(...); qc.i(q) -> qc.id(q).")
add("QuantumCircuit.bind_parameters removed in 1.0 (deprecated 0.45). Present at 0.23.1, absent at 1.1.0.",
 [N+"1.0/remove-bind-parameters-13da38072c28a881.yaml",N+"0.45/deprecate-bind-parameters-283c94069e8a9142.yaml"],"method_removal","reference",
 [T(c,"bind_parameters",True) for c in ("qiskit.circuit.QuantumCircuit","qiskit.QuantumCircuit")],
 "qc.bind_parameters(values) -> qc.assign_parameters(values) (drop-in with its defaults per the release note; assign_parameters has inplace=False default).")
add("QuantumCircuit.qasm(), Instruction.qasm(), QuantumRegister/ClassicalRegister.qasm() and the QuantumCircuit.header/extension_lib attributes removed in 1.0. Present at 0.23.1; absent at 1.1.0 (grep of quantumcircuit.py/instruction.py/register.py).",
 [N+"1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml [upgrade_circuits]",N+"1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_qasm]",N+"1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"],"method_removal","reference",
 [T(c,m,True) for c in ("qiskit.circuit.QuantumCircuit","qiskit.QuantumCircuit") for m in ("qasm","header","extension_lib")]+
 [T("qiskit.circuit.Instruction","qasm",True),T("qiskit.circuit.QuantumRegister","qasm",True),T("qiskit.circuit.ClassicalRegister","qasm",True)],
 "qc.qasm() -> from qiskit import qasm2; qasm2.dumps(qc) (or qasm2.dump(qc, file)). Instruction.qasm / Register.qasm: no replacement for isolated instructions; use qasm2.dump(s) on the full circuit. header/extension_lib: no replacement (internal).")
add("qiskit.qasm legacy OpenQASM 2 parser package and qiskit.converters.ast_to_dag removed in 1.0 (deprecated 0.46). qiskit/qasm contains only .inc data files at 1.1.0 (no Python modules).",
 [N+"1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml [upgrade_qasm]"],"class_removal","reference",
 mods("qiskit.qasm","qiskit.converters.ast_to_dag","qiskit.converters.ast_to_dag.ast_to_dag"),
 "Before: Qasm(filename=...).parse() / ast_to_dag(ast) -> After: qc = QuantumCircuit.from_qasm_file(path) (or from_qasm_str); dag = circuit_to_dag(qc); or qiskit.qasm2.load/loads.",
 True,"Check `qiskit.converters.ast_to_dag.ast_to_dag` target: only confirmed the module qiskit/converters/ast_to_dag.py is removed at 1.1.0; `import qiskit.qasm` itself still resolves to a data-only namespace dir at 1.1.0 (only submodule/name imports fail).")
add("qiskit.execute / qiskit.execute_function.execute removed in 1.0 (deprecated 0.46). qiskit/execute_function.py absent at 1.1.0; qiskit/__init__.py no longer exports execute.",
 [N+"1.0/remove-execute-699e9aca1662c174.yaml"],"method_removal","reference",
 mods("qiskit.execute","qiskit.execute_function"),
 "Before: job = execute(circuit, backend) -> After: from qiskit import transpile; job = backend.run(transpile(circuit, backend)). Alternative: BackendSampler(backend).run(circuit).")
add("qiskit.BasicAer / qiskit.providers.basicaer removed in 1.0 (deprecated 0.46), replaced by qiskit.providers.basic_provider (exists at 1.1.0). New provider has no global instance.",
 [N+"1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"],"alias_removal","reference",
 mods("qiskit.BasicAer","qiskit.providers.basicaer"),
 "BasicAer.get_backend('qasm_simulator') -> from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator') (or BasicSimulator()). statevector_simulator -> quantum_info.Statevector(qc); unitary_simulator -> quantum_info.Operator(qc).data. Class map: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator.")
add("qiskit.Aer and qiskit.IBMQ lazy aliases, the qiskit.providers.aer / qiskit.providers.ibmq namespace-extension hooks removed in 1.0 (pkgutil.extend_path removed from qiskit/__init__.py and qiskit/providers/__init__.py; qiskit/namespace.py gone).",
 [N+"1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml",N+"1.0/remove-ibmq-4bb57a04991da9af.yaml",N+"1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml"],"alias_removal","reference",
 mods("qiskit.Aer","qiskit.IBMQ","qiskit.providers.aer","qiskit.providers.ibmq"),
 "from qiskit import Aer -> from qiskit_aer import Aer (drop-in, `pip install qiskit-aer`); from qiskit.providers.aer import X -> from qiskit_aer import X. qiskit.IBMQ -> qiskit-ibm-provider package (see its migration guide).",
 False)
add("qiskit.tools removed in 1.0 (deprecated 0.46): qiskit.tools.jupyter, monitor, visualization, events/progressbar removed; qiskit.tools.parallel_map moved to qiskit.utils.parallel_map (exists at 1.1.0 in qiskit/utils/parallel.py).",
 [N+"1.0/remove-tools-2d13fc5ec1f45336.yaml",N+"1.0/remove-ibmq-4bb57a04991da9af.yaml"],"class_removal","reference",
 mods("qiskit.tools"),
 "from qiskit.tools import parallel_map -> from qiskit.utils import parallel_map; from qiskit.tools.visualization import X -> from qiskit.visualization import X. jupyter/monitor/progressbar: no in-library replacement (tqdm suggested for progress bars; qiskit_ibm_provider.jupyter).")
add("qiskit.test module is no longer public (directory qiskit/test absent at 1.1.0) and qiskit.test.mock import redirect removed.",
 [N+"1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml",N+"1.0/remove-ibmq-4bb57a04991da9af.yaml"],"class_removal","reference",
 mods("qiskit.test"),
 "No alternative provided; fake backends formerly via qiskit.test.mock: use qiskit_ibm_runtime.fake_provider (see fake_provider BC) or GenericBackendV2.")
add("qiskit.algorithms removed in 1.0 (deprecated 0.25/0.44); migrated to standalone qiskit_algorithms package. qiskit/algorithms absent at 1.1.0.",
 [N+"1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml",N+"0.25/deprecate-algorithms-7149dee2da586549.yaml"],"class_removal","reference",
 mods("qiskit.algorithms"),
 "pip install qiskit-algorithms; from qiskit.algorithms import X -> from qiskit_algorithms import X (primitives-based algorithms only; QuantumInstance/opflow based ones were not migrated, see https://qisk.it/algo_migration).")
add("qiskit.opflow and the QuantumInstance-era utilities removed in 1.0: qiskit.opflow, qiskit.utils.QuantumInstance (and quantum_instance module), backend_utils, mitigation, measurement_error_mitigation, run_circuits.",
 [N+"1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml"],"class_removal","reference",
 mods("qiskit.opflow","qiskit.utils.QuantumInstance","qiskit.utils.quantum_instance","qiskit.utils.backend_utils","qiskit.utils.mitigation","qiskit.utils.measurement_error_mitigation","qiskit.utils.run_circuits"),
 "Migrate to primitives (Sampler/Estimator); see https://qisk.it/opflow_migration and https://qisk.it/qi_migration. No mechanical Before->After in the note.",
 True,"Release note defers to external migration guides (qisk.it links, not fetched); the fix depends on how opflow/QuantumInstance was used.")
add("Algorithm helper utilities removed from qiskit.utils in 1.0: arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation, algorithm_globals (and top-level exports get_entangler_map, validate_entangler_map, name_args, summarize_circuits, has_ibmq, has_aer, algorithm_globals).",
 [N+"1.0/remove-algorithm-utils-707648b69af439dc.yaml",N+"0.45/deprecate-algorithm-utils-6cdc5856015a7e65.yaml"],"alias_removal","reference",
 mods("qiskit.utils.arithmetic","qiskit.utils.circuit_utils","qiskit.utils.entangler_map","qiskit.utils.name_unnamed_args","qiskit.utils.validation","qiskit.utils.algorithm_globals","qiskit.utils.get_entangler_map","qiskit.utils.validate_entangler_map","qiskit.utils.name_args","qiskit.utils.summarize_circuits","qiskit.utils.has_ibmq","qiskit.utils.has_aer"),
 "algorithm_globals and validation utils: use qiskit_algorithms.utils (per the 0.45 deprecation note). Other removed utils have no replacement documented.",
 True,"Note gives replacement only for validation/algorithm_globals (qiskit_algorithms.utils); the others were algorithm/opflow-internal with no stated replacement.")
add("qiskit.util module removed in 0.25 (qiskit/util.py absent at 1.1.0); import qiskit.utils instead. Also qiskit.__qiskit_version__ removed in 1.0.",
 [N+"0.25/remove-util-3cd9eae2efc95176.yaml",N+"1.0/__qiskit_version__11305-bcf134513641462b.yaml"],"alias_removal","reference",
 mods("qiskit.util","qiskit.__qiskit_version__"),
 "from qiskit.util import X -> from qiskit.utils import X; qiskit.__qiskit_version__ -> qiskit.__version__.")
add("Fake backend / fake provider classes removed from qiskit.providers.fake_provider in 1.0 (moved to qiskit-ibm-runtime): FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2 family, FakeJob, FakeQobj, FakeQasmSimulator, ConfigurableFakeBackend, FakeMumbaiFractionalCX and ~100 named backends (FakeAlmaden, FakeSherbrooke, ...; V1 and V2 variants). Name list computed as class definitions under fake_provider at 0.23.1 absent at 1.1.0. Still present: FakeBackend, FakeQasmBackend, FakePulseBackend, Fake1Q, FakeOpenPulse2Q/3Q, Fake5QV1.., GenericBackendV2.",
 [N+"1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml",N+"1.0/remove-configfake-c009f3d28b4fa12b.yaml"],"class_removal","reference",
 [T(FP+"."+n.strip()) for n in open("/tmp/removed_fake.txt") if n.strip()]+mods(FP+".backends",FP+".fake_provider",FP+".fake_backend_v2",FP+".fake_job",FP+".fake_qobj",FP+".fake_qasm_simulator",FP+".fake_mumbai_v2",FP+".utils.configurable_backend"),
 "pip install qiskit-ibm-runtime; from qiskit.providers.fake_provider import FakeSherbrooke -> from qiskit_ibm_runtime.fake_provider import FakeSherbrooke. FakeBackend5QV2 etc. -> from qiskit.providers.fake_provider import GenericBackendV2; GenericBackendV2(num_qubits=5) (results differ). ConfigurableFakeBackend -> a suitable FakeBackend.")
add("Pulse simulation / pulse payloads removed from fake backends and Fake backend models (FakeOpenPulse2Q model objects updated). Behavioural; no locatable symbol.",
 [N+"1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml",N+"1.0/fix-v2-conversion-with-defective-backend-6d9cebe55b06b797.yaml"],None,"environment",None,
 "Use qiskit-dynamics for pulse-level simulation; for old model objects use Qiskit 0.46 + qpy.",True,"Behavioural/runtime note only; no API symbol to locate.")
add("Removed transpiler passes and plugin names in 1.0: Unroller (deprecated 0.45), CXDirection, CheckCXDirection (0.45), NoiseAdaptiveLayout (+ 'noise_adaptive' layout_method), CrosstalkAdaptiveSchedule, LinearFunctionsSynthesis, BIPMapping (0.45). Present in transpiler.passes at 0.23.1, absent at 1.1.0.",
 [N+"1.0/remove-deprecated-unroller-4693330708c681e0.yaml",N+"1.0/remove-old-noise-passes-7e157023a04f5f16.yaml",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_transpiler]",N+"0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml",N+"0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml"],"class_removal","reference",
 [T(p+"."+n) for p in ("qiskit.transpiler.passes",) for n in ("Unroller","CXDirection","CheckCXDirection","NoiseAdaptiveLayout","CrosstalkAdaptiveSchedule","LinearFunctionsSynthesis","BIPMapping")]+
 mods("qiskit.transpiler.passes.basis.unroller","qiskit.transpiler.passes.layout.noise_adaptive_layout","qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates"),
 "Unroller(basis) -> PassManager([UnrollCustomDefinitions(std_eqlib, basis), BasisTranslator(std_eqlib, basis)]) with std_eqlib = StandardEquivalenceLibrary from qiskit.circuit.library.standard_gates.equivalence_library; CXDirection -> GateDirection; CheckCXDirection -> CheckGateDirection; LinearFunctionsSynthesis -> HighLevelSynthesis; NoiseAdaptiveLayout -> VF2Layout/VF2PostLayout; BIPMapping -> qiskit-bip-mapper plugin; scheduling.calibration_creators / rzx_templates -> import from qiskit.transpiler.passes directly. CrosstalkAdaptiveSchedule: no replacement.")
add("get_vf2_call_limit removed from qiskit.transpiler.preset_passmanagers.common (present 0.23.1, absent 1.1.0).",
 [N+"1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml"],"method_removal","reference",
 mods("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
 "get_vf2_call_limit(...) -> get_vf2_limits(...) from the same module (signature not identical; consult source).",True,"get_vf2_limits signature/return shape not compared in this stage.")
add("PassManager.append / replace no longer accept max_iteration or flow-controller keyword arguments (condition=, do_while=); PassManager.passes() / StagedPassManager.passes() removed; FlowController, FencedObject(s), RunningPassManager removed; controller .append removed. Verified: old append(passes, max_iteration=None, **flow_controller_conditions), new append(passes).",
 [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml",N+"0.45/add-passmanager-module-3ae30cff52cb83f1.yaml"],"optional_param_removal","call",
 [T("qiskit.transpiler.PassManager","append",True),T("qiskit.transpiler.PassManager","replace",True),T("qiskit.transpiler.StagedPassManager","append",True)],
 "pm.append(my_pass, condition=cond, do_while=dw) -> from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond)).")
add("PassManager.passes() / StagedPassManager.passes() removed.",
 [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"],"method_removal","reference",
 [T("qiskit.transpiler.PassManager","passes",True),T("qiskit.transpiler.StagedPassManager","passes",True)],
 "pm.passes() -> pm.to_flow_controller().tasks")
add("Legacy pass-manager classes removed: qiskit.passmanager.flow_controllers.FlowController, qiskit.transpiler.fencedobjs (FencedObject, FencedPropertySet, FencedDAGCircuit), qiskit.transpiler.runningpassmanager.RunningPassManager.",
 [N+"1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml"],"class_removal","reference",
 mods("qiskit.passmanager.flow_controllers.FlowController","qiskit.transpiler.fencedobjs","qiskit.transpiler.runningpassmanager"),
 "Use explicit controllers: qiskit.passmanager.ConditionalController / DoWhileController / FlowControllerLinear; RunningPassManager -> FlowControllerLinear (per 0.45 note it is largely an alias).",
 True,"FlowController.controller_factory/add_flow_controller users: note says explicit instantiation; per-case mapping not documented.")
add("DAGCircuit.apply_operation_back/apply_operation_front: passing None for qargs or cargs now raises (removed in 1.0; deprecated 0.45).",
 [N+"1.0/remove-dag-none-be220777dc246803.yaml"],None,"call",
 [T("qiskit.dagcircuit.DAGCircuit","apply_operation_back",True),T("qiskit.dagcircuit.DAGCircuit","apply_operation_front",True)],
 "dag.apply_operation_back(op, None, None) -> dag.apply_operation_back(op, (), ()).")
add("Removed deprecated members: Target.aquire_alignment (use acquire_alignment, also constructor arg), CouplingMap.subgraph (use reduce), DAGDepNode.condition, Clifford.__getitem__/__setitem__ and Clifford.table (use .tableau), Bit.register / Bit.index (use QuantumCircuit.find_bit), Register.name_format, IntegerComparator.num_ancilla_qubits and PolynomialPauliRotations.num_ancilla_qubits (use num_ancillas), ScheduleBlock.scoped_parameters/search_parameters (use .parameters/.references), PrimitiveJob.submit/wait_for_final_state. Each confirmed present at 0.23.1 and absent at 1.1.0 by definition grep.",
 [N+"1.0/deprecate_aquire_alignment-28f64480ed838328.yaml",N+"1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml",N+"1.0/fixes_10744-83e5f33f5db74a22.yaml",N+"1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml",N+"0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml",N+"1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml",N+"1.0/update-primitive-job-f5c9b31f68c3ec3d.yaml",N+"0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml",N+"0.24/6110-709f6fa891bdb26b.yaml",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_circuits]"],"method_removal","reference",
 [T("qiskit.transpiler.Target","aquire_alignment",True),T("qiskit.transpiler.CouplingMap","subgraph",True),T("qiskit.dagcircuit.DAGDepNode","condition",True),
  T("qiskit.quantum_info.Clifford","__getitem__",True),T("qiskit.quantum_info.Clifford","__setitem__",True),T("qiskit.quantum_info.Clifford","table",True),
  T("qiskit.circuit.Bit","register",True),T("qiskit.circuit.Bit","index",True),T("qiskit.circuit.Qubit","register",True),T("qiskit.circuit.Qubit","index",True),T("qiskit.circuit.Clbit","register",True),T("qiskit.circuit.Clbit","index",True),
  T("qiskit.circuit.Register","name_format",True),
  T("qiskit.circuit.library.IntegerComparator","num_ancilla_qubits",True),T("qiskit.circuit.library.PolynomialPauliRotations","num_ancilla_qubits",True),
  T("qiskit.pulse.ScheduleBlock","scoped_parameters",True),T("qiskit.pulse.ScheduleBlock","search_parameters",True),
  T("qiskit.primitives.PrimitiveJob","submit",True),T("qiskit.primitives.PrimitiveJob","wait_for_final_state",True)],
 "target.aquire_alignment -> target.acquire_alignment; cmap.subgraph(...) -> cmap.reduce(...); DAGDepNode.condition -> node.op.condition (op nodes); clifford[i] / clifford.table -> clifford.tableau[...]; bit.register/bit.index -> circuit.find_bit(bit).registers / .index; IntegerComparator.num_ancilla_qubits -> .num_ancilla; PolynomialPauliRotations.num_ancilla_qubits -> .num_ancillas; ScheduleBlock.scoped_parameters()/search_parameters() -> block.parameters and iterate block.references; PrimitiveJob.submit/wait_for_final_state: no replacement (not intended public).")
add("Removed quantum_info items: PauliTable, StabilizerTable, random_pauli_table, random_stabilizer_table (0.45); synthesis module qiskit.quantum_info.synthesis (OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose moved to qiskit.synthesis; decompose_clifford, decompose_cnotdihedral, cnot_rxx_decompose removed); qiskit.quantum_info.operators.pauli import path.",
 [N+"0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml",N+"1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml",N+"1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml",N+"0.45/remove_8070-09b64e3a2aca1c2d.yaml"],"class_removal","reference",
 mods("qiskit.quantum_info.PauliTable","qiskit.quantum_info.StabilizerTable","qiskit.quantum_info.random_pauli_table","qiskit.quantum_info.random_stabilizer_table",
      "qiskit.quantum_info.operators.symplectic.pauli_table","qiskit.quantum_info.operators.symplectic.stabilizer_table",
      "qiskit.quantum_info.synthesis","qiskit.quantum_info.decompose_clifford","qiskit.quantum_info.operators.pauli"),
 "PauliTable/StabilizerTable -> PauliList; random_pauli_table/random_stabilizer_table -> random_pauli_list; quantum_info.synthesis.OneQubitEulerDecomposer -> qiskit.synthesis.OneQubitEulerDecomposer (likewise TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose); decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> synth_cnotdihedral_full; operators.pauli -> qiskit.quantum_info.")
add("Pauli constructor no longer accepts z=, x= as separate arrays or label= keyword (removed 0.45; old signature Pauli(data=None, x=None, *, z=None, label=None), new Pauli(data)). pauli_basis(pauli_list=) argument removed (now always PauliList).",
 [N+"0.45/remove_8070-09b64e3a2aca1c2d.yaml",N+"0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],"optional_param_removal","call",
 [T("qiskit.quantum_info.Pauli","__init__",False),T("qiskit.quantum_info.pauli_basis")],
 "Pauli(z=z, x=x) / Pauli(z, x) -> Pauli((z, x[, phase])); Pauli(label='XYZ') -> Pauli('XYZ'); pauli_basis(n, pauli_list=True) -> pauli_basis(n).")
add("process_fidelity, average_gate_fidelity, gate_error and diamond_norm no longer coerce arbitrary inputs to the expected types (removed 1.0; deprecated 0.25).",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_quantum_info]"],None,"call",
 [T("qiskit.quantum_info."+n) for n in ("process_fidelity","average_gate_fidelity","gate_error","diamond_norm")],
 "Pass inputs of the annotated types (e.g. Operator/QuantumChannel/Choi) directly instead of circuits/arrays.",True,"Exact accepted types per function not enumerated in the note.")
add("Estimator.run no longer supports PauliList as an observable.",
 [N+"1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml"],None,"call",
 [T("qiskit.primitives.Estimator","run",True),T("qiskit.primitives.BaseEstimator","run",True)],
 "estimator.run(circ, pauli_list) -> estimator.run(circ, SparsePauliOp(pauli_list)).")
add("Removed pulse API: qiskit.pulse.instructions.Call; legacy builder functions (call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings); pulse.builder.build(default_transpiler_settings=, default_circuit_scheduler_settings=) args; discrete pulse library qiskit.pulse.library.discrete (constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag); ParametricPulse class and parametric_pulses module; InstructionToQobjConverter/QobjToInstructionConverter public convert_* methods; PulseBackendConfiguration.control(channel=); qiskit.scheduler.utils; visualization.pulse legacy classes.",
 [N+"1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml",N+"1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml",N+"1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml",N+"1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml",N+"1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml",N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml",N+"0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml",N+"1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"],"class_removal","reference",
 mods("qiskit.pulse.instructions.Call","qiskit.pulse.Call","qiskit.pulse.library.discrete","qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses",
      "qiskit.pulse.builder.call_gate","qiskit.pulse.builder.cx","qiskit.pulse.builder.u1","qiskit.pulse.builder.u2","qiskit.pulse.builder.u3",
      "qiskit.pulse.builder.active_transpiler_settings","qiskit.pulse.builder.active_circuit_scheduler_settings","qiskit.pulse.builder.transpiler_settings","qiskit.pulse.builder.circuit_scheduler_settings",
      "qiskit.scheduler.utils","qiskit.visualization.pulse.qcstyle","qiskit.visualization.pulse.interpolation","qiskit.visualization.pulse.matplotlib")+
 [T("qiskit.pulse."+n) for n in ("call_gate","active_transpiler_settings","active_circuit_scheduler_settings","transpiler_settings","circuit_scheduler_settings")]+
 [T("qiskit.pulse.library."+n) for n in ("constant","zero","square","sawtooth","triangle","cos","sin","gaussian","gaussian_deriv","sech","sech_deriv","gaussian_square","drag")]+
 [T("qiskit.qobj.converters.InstructionToQobjConverter",m,True) for m in ("convert_acquire","convert_bundled_acquires","convert_set_frequency","convert_shift_frequency","convert_set_phase","convert_shift_phase","convert_delay","convert_play","convert_snapshot")]+
 [T("qiskit.qobj.converters.QobjToInstructionConverter",m,True) for m in ("convert_acquire","convert_set_phase","convert_shift_phase","convert_set_frequency","convert_shift_frequency","convert_delay","bind_pulse","convert_parametric","convert_snapshot")]+
 [T("qiskit.providers.models.PulseBackendConfiguration","control",True)],
 "pulse.Call -> pulse.call(sched) inside a builder context (removal: no instruction replacement); discrete pulses -> SymbolicPulse counterparts (Gaussian, Drag, ...; see 0.46 notes); ParametricPulse -> SymbolicPulse; converters: call the converter object as a function instead of public convert_*; builder legacy circuit/gate injection -> build full schedules (sched = backend.defaults().instruction_schedule_map.get('x',(0,)) or backend.target['x'][(0,)].calibration); backend config .control(channel=) -> .control(qubits=).",
 True,"Discrete pulse -> SymbolicPulse per-function mapping is deferred to 0.46 release notes (not in this repo's range/tags); build(default_*_settings) argument removal is covered by the build() BC.")
add("pulse.builder.build(): default_transpiler_settings and default_circuit_scheduler_settings arguments removed (old signature at 0.23.1 has them; new has 4 params).",
 [N+"1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],"optional_param_removal","call",
 [T("qiskit.pulse.build"),T("qiskit.pulse.builder.build")],
 "pulse.build(backend, default_transpiler_settings=..., default_circuit_scheduler_settings=...) -> pulse.build(backend) and schedule explicitly.",
 argf=None)
add("qiskit.visualization changes: plot_histogram no longer accepts QuasiDistribution/ProbDistribution/dict-of-distribution as `data` (use plot_distribution); qcstyle module path qiskit.visualization.qcstyle removed; num_to_latex_ket / numbers_to_latex_terms removed; QiskitTimelineStyle key link_interval_dt removed; default matplotlib circuit style changed to 'iqp' (was 'clifford'-like old default) in 1.0; plot_histogram hard-coded style options dropped in 1.1.",
 [N+"1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml",N+"1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml",N+"1.0/fix_11143-d32a262538873a9d.yaml",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_visualization]",N+"1.1/histogram-style-03807965c3cc2e8a.yaml"],None,"reference",
 mods("qiskit.visualization.qcstyle","qiskit.visualization.state_visualization.num_to_latex_ket","qiskit.visualization.state_visualization.numbers_to_latex_terms"),
 "from qiskit.visualization.qcstyle import X -> from qiskit.visualization.circuit.qcstyle import X; num_to_latex_ket/numbers_to_latex_terms -> sympy nsimplify/latex. plot_histogram(quasi_dist) -> plot_distribution(quasi_dist). Default style: pass style='clifford' to keep old look. Locatable part: the removed module/functions only.",
 True,"plot_histogram data-type change, link_interval_dt key, and default style change are behavioural (no removed symbol); not given dedicated patterns.")
add("qpy: default QPY_VERSION emitted by qpy.dump rose to 11 (1.0) and 12 (1.1); module qiskit.circuit.qpy_serialization removed.",
 [N+"1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml",N+"1.1/storage-var-a00a33fcf9a71f3f.yaml",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_qpy]"],"alias_removal","reference",
 mods("qiskit.circuit.qpy_serialization"),
 "from qiskit.circuit.qpy_serialization import dump, load -> from qiskit import qpy; qpy.dump / qpy.load. To keep older readers compatible pass version= to qpy.dump (new keyword at 1.1.0).")
add("RZXCalibrationBuilder / RZXCalibrationBuilderNoEcho constructor: qubit_channel_mapping argument removed (old signature: instruction_schedule_map, qubit_channel_mapping, verbose; new: instruction_schedule_map, verbose, target).",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_transpiler]",N+"0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml"],"optional_param_removal","call",
 [T("qiskit.transpiler.passes.RZXCalibrationBuilder","__init__"),T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho","__init__"),T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder","__init__")],
 "RZXCalibrationBuilder(inst_map, qubit_channel_mapping, verbose) -> RZXCalibrationBuilder(inst_map, verbose=verbose) (positional second argument shifts!). Drop qubit_channel_mapping (it had no effect).")
add("TwoQubitBasisDecomposer instance call: first parameter renamed target -> unitary (old __call__(self, target, basis_fidelity=None, *, _num_basis_uses=None) at 0.23.1 in quantum_info/synthesis/two_qubit_decompose.py; new __call__(self, unitary, basis_fidelity=None, ...) at 1.1.0 in qiskit/synthesis/two_qubit/two_qubit_decompose.py); the `target=` keyword alias was removed (0.40 deprecation).",
 [N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_transpiler]"],"optional_param_removal","call",
 [T("qiskit.synthesis.TwoQubitBasisDecomposer","__call__",True)],
 "decomposer(target=U) -> decomposer(U) or decomposer(unitary=U).",
 argf={"keywords":["target"]})
add("InstructionDurations.get no longer accepts Qubit objects for `qubits` (ints only); PulseBackendConfiguration.control(channel=) removed (covered in pulse BC).",
 [N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],None,"call",
 [T("qiskit.transpiler.InstructionDurations","get",True)],
 "durations.get('cx', [qubit_obj, ...]) -> durations.get('cx', [index, ...]) using integer qubit indices.")
add("qiskit.utils.deprecation.deprecate_function: release note 0.45 says removed, but source still defines it at 1.1.0 (qiskit/utils/deprecation.py:279, new signature) -- note contradicts source, recorded as NOT a BC.",
 [N+"0.45/remove_deprecated_functionality-13b33f9dfa7d690a.yaml","qiskit/utils/deprecation.py @1.1.0"],None,"environment",None,
 "None; dropped as unconfirmed.",True,"Contradiction between 0.45 release note and 1.1.0 source; no pattern emitted. Signature change of deprecate_function not analysed.")
add("generate_preset_pass_manager: default approximation_degree changed from None to 1.0 (old signature at 0.23.1: approximation_degree=None; new: 1.0). Positional index 14 in the old signature.",
 [N+"1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml","qiskit/transpiler/preset_passmanagers/__init__.py @0.23.1/@1.1.0"],"default_value_change","call",
 [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),T("qiskit.transpiler.generate_preset_pass_manager")],
 "To keep the old behaviour: generate_preset_pass_manager(level, backend, approximation_degree=None).",
 argf={"omits":[{"name":"approximation_degree","position":14}]})
add("providers.convert_to_target defaults changed: add_delay False -> True, and new parameter filter_faulty (default True). Both verified in backend_compat.py at the two tags.",
 [N+"1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml","qiskit/providers/backend_compat.py @0.23.1/@1.1.0"],"default_value_change","call",
 [T("qiskit.providers.convert_to_target"),T("qiskit.providers.backend_compat.convert_to_target")],
 "To keep old behaviour pass add_delay=False, filter_faulty=False.")
add("Standard gates are now immutable singletons (0.45): label, condition, duration, unit (and ctrl_state) can no longer be set after construction on DCXGate, ECRGate, HGate, IGate, iSwapGate, SGate, SdgGate, SwapGate, SXGate, SXdgGate, TGate, TdgGate, XGate, RCCXGate, RC3XGate, YGate, ZGate, CHGate, CSGate, CSdgGate, CSwapGate, CSXGate, CXGate, CCXGate, C3SXGate, C3XGate, C4XGate, CYGate, CZGate, Measure, Reset (1.0); setting raises. Also type(XGate()) is XGate no longer holds.",
 [N+"0.45/singletons-83782de8bd062cbc.yaml",N+"1.0/singletonize-instructions-78723f68cd0ac03f.yaml"],"attribute_type_change","write",
 [T("qiskit.circuit.library."+g,m,True) for g in ("DCXGate","ECRGate","HGate","IGate","iSwapGate","SGate","SdgGate","SwapGate","SXGate","SXdgGate","TGate","TdgGate","XGate","RCCXGate","RC3XGate","YGate","ZGate","CHGate","CSGate","CSdgGate","CSwapGate","CSXGate","CXGate","CCXGate","C3SXGate","C3XGate","C4XGate","CYGate","CZGate") for m in ("label","duration","unit","condition")]+
 [T("qiskit.circuit.Measure","label",True),T("qiskit.circuit.Reset","label",True)],
 "gate.label = 'x' -> g = gate.to_mutable(); g.label = 'x'; or XGate(label='x'). condition: use gate.c_if(...). Type checks: use isinstance / Instruction.base_class instead of type(gate) is XGate.",
 True,"bc_type chosen loosely (setter becomes disallowed, no signature category fits); the `type(x) is XGate` identity change and shared-instance semantics are not locatable.")
add("QuantumCircuit.metadata can no longer be set to None (must be dict); DAGCircuit/DAGDependency metadata default is {} (0.24, enforced 1.0).",
 [N+"0.24/circuit_metadata_always_dict-49015896dfa49d33.yaml",N+"1.0/rollup-removals-ce8326ea90c0ad99.yaml [upgrade_circuits]"],None,"write",
 [T("qiskit.circuit.QuantumCircuit","metadata",True),T("qiskit.QuantumCircuit","metadata",True)],
 "qc.metadata = None -> qc.metadata = {}; reads: expect {} rather than None for 'no metadata'.")
add("transpile(): lists of per-circuit argument values (broadcast of coupling_map, basis_gates, etc. across a list of circuits) removed in 0.25.",
 [N+"0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml"],None,"call",
 [T("qiskit.compiler.transpile"),T("qiskit.transpile")],
 "transpile([qc]*n, coupling_map=list_of_maps) -> [transpile(qc, coupling_map=cm) for cm in list_of_maps]; use parallel_map for parallelism.",
 True,"Break only occurs when arguments are lists matched to a list of circuits; cannot be expressed as an argFilter (arity/keyword), so no filter written; judge by context.")
add("assemble()/execute() and Qobj configs: max_credits argument removed (0.24); qobj_id/qobj_header removed from execute (execute itself removed); qiskit.qobj.Qobj class removed (0.45).",
 [N+"0.24/remove-execute_function-max_credits-8c822b8b4b3d84ba.yaml",N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],"optional_param_removal","call",
 [T("qiskit.compiler.assemble"),T("qiskit.assemble")],
 "Drop the max_credits argument; no alternative needed. Qobj -> QasmQobj or PulseQobj.",
 argf={"keywords":["max_credits"]})
add("qiskit.qobj.Qobj removed (0.45).",
 [N+"0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],"class_removal","reference",
 [T("qiskit.qobj.Qobj")],"Use qiskit.qobj.QasmQobj or qiskit.qobj.PulseQobj.")
add("qiskit.circuit top-level exports Int1, Int2, classical_function, BooleanExpression/BooleanFunction removed (1.0); import from qiskit.circuit.classicalfunction (requires tweedledum).",
 [N+"1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml"],"alias_removal","reference",
 [T("qiskit.circuit."+n) for n in ("Int1","Int2","classical_function","BooleanExpression")],
 "from qiskit.circuit import classical_function -> from qiskit.circuit.classicalfunction import classical_function (needs tweedledum installed).")
add("Deprecations introduced in 1.1 that are not removals (CXCancellation, ALAPSchedule, ASAPSchedule, DynamicalDecoupling, AlignMeasures, Provider/ProviderV1, timeline show_idle/show_barrier, TwoQubitWeylDecomposition.specialize, Python 3.8). All still present at 1.1.0.",
 [N+"1.1/fixes_11212-d6de3c007ce6d697.yaml",N+"1.1/removed_deprecated_0.21-741d08a01a7ed527.yaml"],None,"environment",None,
 "Deprecation only in 1.1 (no break): CXCancellation->InverseCancellation([CXGate()]); ALAPSchedule->ALAPScheduleAnalysis; ASAPSchedule->ASAPScheduleAnalysis; DynamicalDecoupling->PadDynamicalDecoupling; AlignMeasures->ConstrainedReschedule.",
 True,"Deprecations only (still present at 1.1.0 per source); recorded, no pattern.")
add("Behaviour changes without API change: preset pass manager outputs change (level 1/2/3 Sabre defaults, optimization_level=2 rework 1.1, vf2 trials), QuantumVolume RNG (1.1), SabreSwap seeds, QuasiDistribution rounding, plot_* output, TwoQubitWeylDecomposition no longer self-specialises (1.1), DataBin/make_data_bin returns DataBin (1.1), parallel process default (psutil removed).",
 [N+"1.1/optimization-level2-2c8c1488173aed31.yaml",N+"1.1/qv-perf-be76290f472e4777.yaml",N+"1.1/rust-two-qubit-weyl-ec551f3f9c812124.yaml",N+"1.1/databin-construction-72ec041075410cb2.yaml",N+"1.0/psutil-dependancy-removed-bf5366f516d92378.yaml"],None,"environment",None,
 "Results for fixed seeds / default pass pipelines differ; re-validate numerically. Use qpy to preserve circuits from old versions.",
 True,"Not locatable without client context; recorded for Stage 2 judgement.")
add("Environment/dependency requirements: Python 3.7 dropped (0.25); Rust MSRV 1.70 for source builds; symengine>=0.11 hard requirement; rustworkx>=0.14.0; psutil dropped; macOS>=10.12; Windows 10+ (1.1); Python 3.8 deprecated (1.1, removal planned 1.3). Optional extras bip-mapper/toqm removed. Matplotlib/graphviz needed for gate-map plots; qiskit-algorithms / qiskit-ibm-runtime needed for migrated code.",
 [N+"0.25/drop-python3.7-8689e1fa349a49df.yaml",N+"1.0/platform-support-f7f693aaf5dec044.yaml",N+"1.0/symengine_1-c907ed541eeb9a02.yaml",N+"1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml",N+"1.1/prepare-1.1.0-732e167b70ab4d01.yaml",N+"0.45/remove-toqm-optional-extra-90e974b64ec4a3bd.yaml"],None,"environment",None,
 "Ensure Python>=3.8 (3.9+ advised), install symengine>=0.11 and rustworkx>=0.14.0.",False)
json.dump({"breaking_changes":bcs},open("../bc_final_list.json","w"),indent=1)
print(len(bcs), sum(len(b["Changed_object"].get("targets",[])) for b in bcs))
