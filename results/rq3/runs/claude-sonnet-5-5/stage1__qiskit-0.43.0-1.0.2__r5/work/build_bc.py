import json
N='releasenotes/notes/'
bcs=[]
def T(s, unc=False):
    if '#' in s:
        f,m=s.split('#'); d={'fqn':f,'member':m}
        d['uncertain']=bool(unc)
        return d
    return {'fqn':s,'member':None}
def add(desc,refs,bt,ctype,targets,adapt,unc=False,filters=None,req=None):
    co={'type':ctype}
    if targets is not None: co['targets']=[T(t,unc) for t in targets]
    if filters: co['argFilters']=filters
    bcs.append({'Id':len(bcs),'Reference':refs,'BC_description':desc,'bc_type':bt,'Changed_object':co,
        'Adaptation_method':adapt,'RequireInfo':req or '','RequireInfoFlag':bool(req)})
def ents(cls_mods, members):
    return [f'{m}#{x}' for m in cls_mods for x in members]
QC=['qiskit.QuantumCircuit','qiskit.circuit.QuantumCircuit','qiskit.circuit.quantumcircuit.QuantumCircuit']
def mod(names, base): return [f'{base}.{n}' for n in names]

# 0 extensions module
add("Removed in 1.0.0: the qiskit.extensions module (pending deprecation 0.45, deprecated 0.46). DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, UnitaryGate now live in qiskit.circuit.library; SingleQubitUnitary, Snapshot and ExtensionError are removed outright. Verified: qiskit/extensions exists at 0.24.0 and not at 1.0.2.",
 [N+'1.0/remove-extensions-ce520ba419c93c58.yaml','releasenotes/notes/0.45/deprecate-extensions-d7ab3fca19962e2e.yaml','PR #11488'],
 'alias_removal','reference',['qiskit.extensions'],
 "Before: from qiskit.extensions import UnitaryGate, Initialize, HamiltonianGate / After: from qiskit.circuit.library import UnitaryGate, Initialize, HamiltonianGate (same for DiagonalGate, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate; MCGupDiag from qiskit.circuit.library.generalized_gates.mcg_up_diag). SingleQubitUnitary -> UnitaryGate. Snapshot and ExtensionError have no replacement (Snapshot is superseded by Aer save instructions).")
# 1 extension circuit methods
add("Removed in 1.0.0: QuantumCircuit methods that qiskit.extensions attached dynamically (QuantumCircuit.X = X in qiskit/extensions/*): snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz. Verified: assigned in the 0.24.0 extension modules, absent at 1.0.2.",
 [N+'1.0/remove-extensions-ce520ba419c93c58.yaml'],'method_removal','reference',
 ents(QC,['snapshot','squ','diagonal','hamiltonian','isometry','iso','uc','ucrx','ucry','ucrz']),
 "Append the instruction instead. Before: qc.diagonal(diag, qubits) / After: from qiskit.circuit.library import DiagonalGate; qc.append(DiagonalGate(diag), qubits). Likewise isometry/iso -> Isometry, uc -> UCGate, ucrx/ucry/ucrz -> UCRXGate/UCRYGate/UCRZGate, hamiltonian -> HamiltonianGate, squ -> UnitaryGate. snapshot has no replacement.",unc=True)
# 2 duplicates
add("Removed in 1.0.0: duplicate QuantumCircuit gate methods cnot, toffoli, fredkin, mct, i (deprecated 0.45). Verified: defined at 0.24.0, absent at 1.0.2.",
 [N+'1.0/remove-extensions-ce520ba419c93c58.yaml',N+'0.45/deprecate-duplicates-a871f83bbbe1c96f.yaml'],'method_removal','reference',
 ents(QC,['cnot','toffoli','fredkin','mct','i']),
 "Before: qc.cnot(0,1); qc.toffoli(0,1,2); qc.fredkin(0,1,2); qc.mct([0,1],2); qc.i(0) / After: qc.cx(0,1); qc.ccx(0,1,2); qc.cswap(0,1,2); qc.mcx([0,1],2); qc.id(0).",unc=True)
# 3 bind_parameters
add("Removed in 1.0.0: QuantumCircuit.bind_parameters (deprecated 0.45). Verified absent at 1.0.2.",
 [N+'1.0/remove-bind-parameters-13da38072c28a881.yaml'],'method_removal','reference',ents(QC,['bind_parameters']),
 "Before: qc.bind_parameters(values) / After: qc.assign_parameters(values) (drop-in with defaults; assign_parameters has inplace=False default like bind_parameters).",unc=True)
# 4 qasm methods
add("Removed in 1.0.0: QuantumCircuit.qasm(), Instruction.qasm() (and overrides), QuantumRegister.qasm() and ClassicalRegister.qasm(). Verified defined at 0.24.0, absent at 1.0.2. The QuantumCircuit.qasm replacement is qiskit.qasm2.dump/dumps; no replacement exists for the per-instruction and per-register methods.",
 [N+'1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml',N+'1.0/deprecate-circuit-qasm-e5bbad027388e3f2.yaml',N+'1.0/rollup-removals-ce8326ea90c0ad99.yaml'],'method_removal','reference',
 ents(QC,['qasm'])+['qiskit.circuit.Instruction#qasm','qiskit.circuit.instruction.Instruction#qasm','qiskit.circuit.QuantumRegister#qasm','qiskit.circuit.ClassicalRegister#qasm','qiskit.circuit.quantumregister.QuantumRegister#qasm','qiskit.circuit.classicalregister.ClassicalRegister#qasm','qiskit.QuantumRegister#qasm','qiskit.ClassicalRegister#qasm'],
 "Before: s = qc.qasm() / After: from qiskit import qasm2; s = qasm2.dumps(qc); qasm2.dump(qc, 'file.qasm'). If qc.qasm(formatted=True) was used for pygments output, use the standalone openqasm-pygments package. Instruction.qasm and Register.qasm have no replacement.",unc=True)
# 5 header / extension_lib
add("Removed in 1.0.0: QuantumCircuit attributes header and extension_lib (deprecated 0.45). Verified present at 0.24.0, absent at 1.0.2.",
 [N+'1.0/remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml'],'field_removal','reference',ents(QC,['header','extension_lib']),
 "No alternative; these were internals of the OpenQASM 2 exporter. Drop uses; export via qiskit.qasm2.dumps.",unc=True)
# 6 metadata None
add("Removed in 1.0.0: QuantumCircuit.metadata can no longer be set to None (deprecated 0.43). At 0.24.0 the setter accepted None; at 1.0.2 it raises TypeError('Only a dictionary is accepted for circuit metadata') for any non-dict.",
 [N+'1.0/rollup-removals-ce8326ea90c0ad99.yaml'],None,'write',ents(QC,['metadata']),
 "Before: qc.metadata = None / After: qc.metadata = {}",unc=True)
# 7 execute
add("Removed in 1.0.0: qiskit.execute (qiskit.execute_function.execute). Verified: exported from qiskit/__init__.py at 0.24.0, module and name absent at 1.0.2.",
 [N+'1.0/remove-execute-699e9aca1662c174.yaml','PR #11565'],'method_removal','reference',['qiskit.execute','qiskit.execute_function'],
 "Before: job = execute(circuit, backend) / After: from qiskit import transpile; job = backend.run(transpile(circuit, backend)). Alternatively use qiskit.primitives.BackendSampler(backend).run(circuit). Options passed to execute must be split between transpile(...) and backend.run(...).")
# 8 BasicAer
add("Removed in 1.0.0: qiskit.BasicAer and the qiskit.providers.basicaer module (deprecated 0.46), replaced by qiskit.providers.basic_provider (new at 1.0.2, absent at 0.24.0). Mapping: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator; UnitarySimulatorPy and StatevectorSimulatorPy have no equivalent simulator (use quantum_info.Operator / Statevector).",
 [N+'1.0/refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml','PR #11422'],'alias_removal','reference',['qiskit.BasicAer','qiskit.providers.basicaer'],
 "Before: from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator') / After: from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator') (or BasicSimulator()). statevector_simulator -> qiskit.quantum_info.Statevector(qc); unitary_simulator -> qiskit.quantum_info.Operator(qc).data. Note there is no global instance so 'from qiskit import BasicProvider' does not work.")
# 9 Aer / IBMQ
add("Removed in 1.0.0: qiskit.Aer (lazy wrapper), qiskit.IBMQ (lazy wrapper) and the qiskit.providers.aer import hook. Verified: Aer = AerWrapper() and IBMQ = IBMQWrapper() in qiskit/__init__.py at 0.24.0, gone at 1.0.2. qiskit.providers.aer was never a path inside the qiskit repository (namespace package from qiskit-aer / qiskit-ibmq-provider).",
 [N+'1.0/remove-aer-hooks-1144714bbbdd0fe8.yaml',N+'1.0/remove-ibmq-4bb57a04991da9af.yaml','PR #11442'],'alias_removal','reference',['qiskit.Aer','qiskit.IBMQ','qiskit.providers.aer','qiskit.providers.ibmq'],
 "Before: from qiskit import Aer; from qiskit.providers.aer import AerSimulator / After: from qiskit_aer import Aer, AerSimulator (pip install qiskit-aer). IBMQ: migrate to qiskit-ibm-provider / qiskit-ibm-runtime.")
# 10 __qiskit_version__
add("Removed in 1.0.0: qiskit.__qiskit_version__ (QiskitVersion, deprecated 0.25/0.44). Verified at 0.24.0 qiskit/__init__.py:103, absent at 1.0.2.",
 [N+'1.0/__qiskit_version__11305-bcf134513641462b.yaml'],'field_removal','reference',['qiskit.__qiskit_version__','qiskit.QiskitVersion'],
 "Before: qiskit.__qiskit_version__['qiskit-terra'] / After: qiskit.__version__ (a plain str); other packages expose their own __version__.")
# 11 algorithms & opflow
add("Removed in 1.0.0: qiskit.algorithms (moved to the separate qiskit-algorithms package, import root qiskit_algorithms) and qiskit.opflow (no replacement package; see Opflow migration guide). Verified: both packages exist at 0.24.0 and are absent at 1.0.2. Legacy QuantumInstance-based algorithms were NOT migrated.",
 [N+'1.0/remove-qiskit-algorithms-a43541fe24b72208.yaml',N+'1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml',N+'0.25/deprecate-algorithms-7149dee2da586549.yaml','https://qisk.it/opflow_migration','https://qisk.it/algo_migration'],'alias_removal','reference',['qiskit.algorithms','qiskit.opflow'],
 "Before: from qiskit.algorithms import VQE / After: pip install qiskit-algorithms; from qiskit_algorithms import VQE (only primitive-based algorithms exist there). qiskit.opflow: migrate operators to qiskit.quantum_info (SparsePauliOp, Operator, Statevector) following the Opflow migration guide.",
 req="Replacement of individual opflow classes is described only by an external migration guide (https://qisk.it/opflow_migration) which was not fetched; the per-class mapping is not recorded here.")
# 12 utils QuantumInstance etc
add("Removed in 1.0.0: qiskit.utils.QuantumInstance and the modules qiskit.utils.backend_utils, mitigation, measurement_error_mitigation, run_circuits, quantum_instance; algorithm_globals and qiskit.utils.validation; arithmetic, circuit_utils, entangler_map, name_unnamed_args (exports get_entangler_map, validate_entangler_map, name_args, summarize_circuits, has_aer, has_ibmq). Verified: exported from qiskit/utils/__init__.py at 0.24.0, absent at 1.0.2.",
 [N+'1.0/remove-opflow-qi-utils-3debd943c65b17da.yaml',N+'1.0/remove-algorithm-utils-707648b69af439dc.yaml','https://qisk.it/qi_migration'],'alias_removal','reference',
 ['qiskit.utils.QuantumInstance','qiskit.utils.algorithm_globals','qiskit.utils.get_entangler_map','qiskit.utils.validate_entangler_map','qiskit.utils.name_args','qiskit.utils.summarize_circuits','qiskit.utils.has_aer','qiskit.utils.has_ibmq']+mod(['backend_utils','mitigation','measurement_error_mitigation','run_circuits','quantum_instance','algorithm_globals','validation','arithmetic','circuit_utils','entangler_map','name_unnamed_args'],'qiskit.utils'),
 "QuantumInstance -> primitives (qiskit.primitives.Sampler/Estimator or BackendSampler/BackendEstimator) per the QuantumInstance migration guide. algorithm_globals and validation utils -> qiskit_algorithms.utils.algorithm_globals / qiskit_algorithms.utils.validation. has_aer/has_ibmq: test imports of qiskit_aer / qiskit_ibm_provider yourself.",
 req="No official 1-to-1 replacement is given for arithmetic, circuit_utils, entangler_map, name_unnamed_args, summarize_circuits, has_aer, has_ibmq; the fix depends on how the client used them. QuantumInstance migration is only described in an external guide (https://qisk.it/qi_migration).")
# 13 tools, test
add("Removed in 1.0.0: qiskit.tools (jupyter magics/widgets, monitor, events/progressbar, visualization redirect; only parallel_map survives as qiskit.utils.parallel_map) and the qiskit.test package (qiskit.test.mock redirect and test base classes). Verified: all present at 0.24.0, absent at 1.0.2.",
 [N+'1.0/remove-tools-2d13fc5ec1f45336.yaml',N+'1.0/remove-ibmq-4bb57a04991da9af.yaml',N+'1.0/remove-qiskit-test-8f3f43ed2a185f2f.yaml'],'alias_removal','reference',['qiskit.tools','qiskit.test'],
 "Before: from qiskit.tools import parallel_map / After: from qiskit.utils import parallel_map. qiskit.tools.visualization -> qiskit.visualization. qiskit.test.mock -> qiskit.providers.fake_provider (itself reduced, see the fake_provider BC). qiskit.tools.jupyter / monitor / events / progressbar and qiskit.test.* have no replacement (use qiskit_ibm_provider.jupyter, tqdm, own test harness).")
# 14 qasm legacy
add("Removed in 1.0.0: the legacy OpenQASM 2 parser package qiskit.qasm (no __init__.py at 1.0.2, only data files) and qiskit.converters.ast_to_dag. Verified at both tags.",
 [N+'1.0/remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml'],'alias_removal','reference',['qiskit.qasm','qiskit.converters.ast_to_dag'],
 "Before: from qiskit.qasm import Qasm / After: from qiskit import qasm2; qc = qasm2.load(path) or qasm2.loads(text) (or QuantumCircuit.from_qasm_file / from_qasm_str). ast_to_dag: dag = circuit_to_dag(QuantumCircuit.from_qasm_str(text)).")
# 15 old namespace / path moves
add("Removed in 0.25-1.0: legacy import locations qiskit.util (-> qiskit.utils, removed 0.25), qiskit.circuit.qpy_serialization (-> qiskit.qpy), qiskit.visualization.qcstyle (-> qiskit.visualization.circuit.qcstyle), qiskit.quantum_info.operators.pauli (-> qiskit.quantum_info), qiskit.scheduler.utils (functions moved to qiskit.pulse.macros / qiskit.pulse.utils), qiskit.transpiler.passes.scheduling.calibration_creators and .rzx_templates (-> qiskit.transpiler.passes). Verified: modules exist at 0.24.0, gone at 1.0.2.",
 [N+'0.25/remove-util-3cd9eae2efc95176.yaml',N+'1.0/rollup-removals-ce8326ea90c0ad99.yaml',N+'1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml',N+'0.45/remove_8070-09b64e3a2aca1c2d.yaml',N+'0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml'],'alias_removal','reference',
 ['qiskit.util','qiskit.circuit.qpy_serialization','qiskit.visualization.qcstyle','qiskit.quantum_info.operators.pauli','qiskit.scheduler.utils','qiskit.transpiler.passes.scheduling.calibration_creators','qiskit.transpiler.passes.scheduling.rzx_templates'],
 "Before: from qiskit.util import X / After: from qiskit.utils import X. from qiskit.circuit.qpy_serialization import dump -> from qiskit.qpy import dump. qcstyle -> qiskit.visualization.circuit.qcstyle. from qiskit.quantum_info.operators.pauli import Pauli -> from qiskit.quantum_info import Pauli. scheduler.utils.format_meas_map/measure/measure_all -> qiskit.pulse.utils.format_meas_map / qiskit.pulse.macros.measure / measure_all. calibration_creators -> from qiskit.transpiler.passes import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho; rzx_templates -> from qiskit.transpiler.passes import rzx_templates.")
# 16 fake provider
fakes=[l.strip() for l in open('removed_fakes.txt') if l.strip()]
add("Removed in 1.0.0: legacy fake backends and fake-provider infrastructure in qiskit.providers.fake_provider (FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2, FakeBackend5QV2, FakeBackendSimple, FakeBackendV2LegacyQubitProps, FakeJob, FakeQobj, FakeQasmSimulator, ConfigurableFakeBackend, every device-specific fake such as FakeManila/FakeManilaV2 etc.). The device fakes moved to qiskit_ibm_runtime.fake_provider; V1 fakes Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, Fake1Q, FakeOpenPulse2Q/3Q, FakeBackend, FakeQasmBackend, FakePulseBackend remain. Verified: names exported from fake_provider/__init__.py at 0.24.0 and absent at 1.0.2 (list = set difference of the Fake* names).",
 [N+'1.0/remove-fake-provider-and-backends-2fcf5256c772935f.yaml',N+'1.0/remove-configfake-c009f3d28b4fa12b.yaml','PR #11376','PR #11568'],'alias_removal','reference',
 [f'qiskit.providers.fake_provider.{n}' for n in fakes if n not in ('FakeBackendSimple',)]+['qiskit.providers.fake_provider.FakeBackendSimple','qiskit.providers.fake_provider.FakeBackendV2LegacyQubitProps']+mod(['backends','fake_provider','fake_backend_v2','fake_job','fake_qobj','fake_qasm_simulator','utils.configurable_backend'],'qiskit.providers.fake_provider'),
 "Before: from qiskit.providers.fake_provider import FakeManilaV2 / After: pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeManilaV2. FakeBackend5QV2() -> GenericBackendV2(num_qubits=5) (different generated properties and results). ConfigurableFakeBackend -> a suitable FakeBackend subclass or GenericBackendV2.",
 req="Note: some Fake* names are not themselves classes (FakeMumbaiFractionalCX is in the removed list because it was exported at 0.24.0). Pulse jobs are not supported in the remaining fake V1 backends (no replacement).")
# 17 synthesis moves
add("Removed in 1.0.0: qiskit.quantum_info.synthesis and qiskit.transpiler.synthesis (deprecated 0.46). Moves: OneQubitEulerDecomposer -> qiskit.synthesis.one_qubit, TwoQubitBasisDecomposer / XXDecomposer / two_qubit_cnot_decompose -> qiskit.synthesis.two_qubits, qiskit.transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc (AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis), graysynth -> qiskit.synthesis.synth_cnot_phase_aam, cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh; cnot_rxx_decompose removed; decompose_clifford -> synth_clifford_full, decompose_cnotdihedral -> synth_cnotdihedral_full (also removed from qiskit.quantum_info namespace). The names OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose, decompose_clifford are no longer exported by qiskit.quantum_info (verified in __init__.py at both tags).",
 [N+'1.0/remove_qinfo_synthesis-1917c7ccfcc62180.yaml',N+'1.0/remove-transpiler-synthesis-3efbd076905ed141.yaml',N+'1.0/deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml','PR #11592','PR #11570'],'alias_removal','reference',
 ['qiskit.quantum_info.synthesis','qiskit.transpiler.synthesis','qiskit.quantum_info.OneQubitEulerDecomposer','qiskit.quantum_info.TwoQubitBasisDecomposer','qiskit.quantum_info.XXDecomposer','qiskit.quantum_info.two_qubit_cnot_decompose','qiskit.quantum_info.decompose_clifford','qiskit.quantum_info.decompose_cnotdihedral','qiskit.quantum_info.cnot_rxx_decompose'],
 "Before: from qiskit.quantum_info import OneQubitEulerDecomposer / from qiskit.quantum_info.synthesis import TwoQubitBasisDecomposer / After: from qiskit.synthesis import OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose. decompose_clifford(cliff) -> qiskit.synthesis.synth_clifford_full(cliff). transpiler.synthesis.graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh.")
# 18 passes removed
add("Removed in 0.45-1.0: transpiler passes Unroller (-> BasisTranslator + UnrollCustomDefinitions), NoiseAdaptiveLayout (layout_method 'noise_adaptive' also removed; superseded by VF2Layout/VF2PostLayout), CrosstalkAdaptiveSchedule (no replacement), LinearFunctionsSynthesis (-> HighLevelSynthesis), CXDirection (-> GateDirection), CheckCXDirection (-> CheckGateDirection), BIPMapping (external plugin qiskit-bip-mapper). Verified: exported from qiskit.transpiler.passes at 0.24.0, absent at 1.0.2. The translation_method 'unroller' string plugin was also removed (string value, not locatable).",
 [N+'1.0/remove-deprecated-unroller-4693330708c681e0.yaml',N+'1.0/remove-old-noise-passes-7e157023a04f5f16.yaml',N+'1.0/rollup-removals-ce8326ea90c0ad99.yaml',N+'0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml',N+'0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml'],'alias_removal','reference',
 [f'qiskit.transpiler.passes.{n}' for n in ['Unroller','NoiseAdaptiveLayout','CrosstalkAdaptiveSchedule','LinearFunctionsSynthesis','CXDirection','CheckCXDirection','BIPMapping']]+mod(['basis.unroller','layout.noise_adaptive_layout','synthesis.linear_functions_synthesis','routing.bip_mapping'],'qiskit.transpiler.passes'),
 "Before: Unroller(basis_gates) / After: PassManager([UnrollCustomDefinitions(sel, basis_gates=basis_gates), BasisTranslator(sel, target_basis=basis_gates)]) with sel = qiskit.circuit.equivalence_library.SessionEquivalenceLibrary. CXDirection -> GateDirection(coupling_map); CheckCXDirection -> CheckGateDirection; LinearFunctionsSynthesis -> HighLevelSynthesis; BIPMapping -> pip install qiskit-bip-mapper and routing_method='bip'.",
 req="NoiseAdaptiveLayout and CrosstalkAdaptiveSchedule: notes give no drop-in replacement (VF2Layout/VF2PostLayout only 'largely supersede'); fix depends on client use.")
# 19 pass manager API
add("Removed in 1.0.0: PassManager.append/replace keyword arguments (max_iteration and flow-controller keywords such as condition, do_while), PassManager.passes()/StagedPassManager.passes(), the classes qiskit.transpiler.runningpassmanager.RunningPassManager, qiskit.transpiler.fencedobjs.{FencedObject,FencedPropertySet,FencedDAGCircuit}, qiskit.transpiler.FlowController. Verified: append(passes, max_iteration=None, **flow_controller_conditions) and replace likewise at 0.24.0, only (passes) at 1.0.2; PassManager.passes defined at 0.24.0 transpiler/passmanager.py:322 and absent at 1.0.2; modules runningpassmanager and fencedobjs gone. qiskit.transpiler.FlowController no longer exported.",
 [N+'1.0/upgrade-pass-manager-98aa64edde67b5bb.yaml','PR #11448',N+'0.45/add-passmanager-module-3ae30cff52cb83f1.yaml'],'optional_param_removal','reference',
 ['qiskit.transpiler.PassManager#append','qiskit.transpiler.PassManager#replace','qiskit.transpiler.PassManager#passes','qiskit.transpiler.StagedPassManager#passes','qiskit.transpiler.passmanager.PassManager#append','qiskit.transpiler.passmanager.PassManager#replace','qiskit.transpiler.passmanager.PassManager#passes','qiskit.transpiler.passmanager.StagedPassManager#passes','qiskit.transpiler.runningpassmanager','qiskit.transpiler.fencedobjs','qiskit.transpiler.FlowController','qiskit.transpiler.FencedDAGCircuit','qiskit.transpiler.FencedPropertySet'],
 "Before: pm.append(my_pass, condition=cond, do_while=dw) / After: from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond)). pm.passes() -> pm.to_flow_controller().tasks. Drop max_iteration from append/replace (set it on PassManager(max_iteration=...) or DoWhileController options). Removed classes have no replacement.",unc=True)
# 20 dag None
add("Removed in 1.0.0: passing None as qargs/cargs to DAGCircuit.apply_operation_back and apply_operation_front now fails (signature at 1.0.2: qargs=(), cargs=()).",
 [N+'1.0/remove-dag-none-be220777dc246803.yaml',N+'0.45/dag-deprecate-none-args-e6ef868148da275d.yaml'],None,'call',
 ['qiskit.dagcircuit.DAGCircuit#apply_operation_back','qiskit.dagcircuit.DAGCircuit#apply_operation_front'],
 "Before: dag.apply_operation_back(op, None, None) / After: dag.apply_operation_back(op, (), ()).",unc=True)
# 21 pulse module removals
add("Removed in 1.0.0: qiskit.pulse.instructions.Call (also exported as qiskit.pulse.Call), qiskit.pulse.library.ParametricPulse (and qiskit.pulse.ParametricPulse), the discrete pulse library (qiskit.pulse.library.discrete and exports constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag), qiskit.visualization.pulse (SchedStyle, PulseStyle, matplotlib drawers, interpolation) and the qiskit.visualization exports SchedStyle, PulseStyle, cubic_spline, linear, step_wise. Verified at both tags.",
 [N+'1.0/deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml',N+'1.0/remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml',N+'1.0/remove-discrete-pulse-library-d7aa098a528161df.yaml',N+'1.0/remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml','PR #11537'],'alias_removal','reference',
 ['qiskit.pulse.Call','qiskit.pulse.instructions.Call','qiskit.pulse.instructions.call','qiskit.pulse.ParametricPulse','qiskit.pulse.library.ParametricPulse','qiskit.pulse.library.parametric_pulses','qiskit.pulse.library.discrete']+[f'qiskit.pulse.library.{n}' for n in ['constant','zero','square','sawtooth','triangle','cos','sin','gaussian','gaussian_deriv','sech','sech_deriv','gaussian_square','drag']]+['qiskit.visualization.pulse','qiskit.visualization.SchedStyle','qiskit.visualization.PulseStyle','qiskit.visualization.cubic_spline','qiskit.visualization.linear','qiskit.visualization.step_wise'],
 "Call -> inside a builder context use pulse.call(schedule). ParametricPulse subclasses -> SymbolicPulse and its library classes (Gaussian, Drag, ...). Discrete pulses: use the SymbolicPulse counterpart (e.g. pulse.library.Gaussian(duration, amp, sigma)) or build Waveform from samples. Pulse visualization: qiskit.visualization.pulse_drawer.",
 req="Discrete-pulse to SymbolicPulse mapping is only referenced to the 0.46 release notes (not in this tree at 1.0.2); the per-function mapping (e.g. argument order) is not recorded.")
# 22 pulse builder
add("Removed in 1.0.0: pulse builder functions call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings and the default_transpiler_settings / default_circuit_scheduler_settings arguments of pulse.builder.build. Verified present at 0.24.0 (builder.py), absent at 1.0.2.",
 [N+'1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml'],'method_removal','reference',
 [f'qiskit.pulse.builder.{n}' for n in ['call_gate','cx','u1','u2','u3','x','active_transpiler_settings','active_circuit_scheduler_settings','transpiler_settings','circuit_scheduler_settings']]+[f'qiskit.pulse.{n}' for n in ['cx','u1','u2','u3','x','active_transpiler_settings','active_circuit_scheduler_settings','transpiler_settings','circuit_scheduler_settings']],
 "Schedule the circuit first, then call the schedule: sched = schedule(transpile(qc, backend), backend); with pulse.build(backend) as s: pulse.call(sched). Or fetch calibrations via backend.defaults().instruction_schedule_map.get('x', (0,)) or backend.target['x'][(0,)].calibration. Drop the default_*_settings arguments to build().")
# 23 build args
add("Removed in 1.0.0: the keyword arguments default_transpiler_settings and default_circuit_scheduler_settings of qiskit.pulse.builder.build (qiskit.pulse.build). Verified in the signature at 0.24.0 (builder.py:559-560), absent at 1.0.2.",
 [N+'1.0/remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml'],'optional_param_removal','call',['qiskit.pulse.build','qiskit.pulse.builder.build'],
 "Before: pulse.build(backend, default_transpiler_settings={...}) / After: pulse.build(backend) and transpile/schedule the circuit before calling the resulting schedule.",
 filters={'keywords':['default_transpiler_settings']},
 req="The filter covers default_transpiler_settings only; a call passing only default_circuit_scheduler_settings is missed (keyword filters are AND, not OR). Check such calls manually.")
# 24 ScheduleBlock
add("Removed in 1.0.0: ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters (verified at 0.24.0 pulse/schedule.py, absent at 1.0.2).",
 [N+'1.0/remove-pulse-scoped-parameters-fa897399900f2ef2.yaml','PR #11692','issue #11654'],'method_removal','reference',
 ents(['qiskit.pulse.ScheduleBlock','qiskit.pulse.schedule.ScheduleBlock'],['scoped_parameters','search_parameters']),
 "Use ScheduleBlock.parameters, and iterate ScheduleBlock.references and compare their sub-schedule .parameters when the subroutine matters.",unc=True)
# 25 qobj converter, Qobj
add("Removed in 0.45-1.0: qiskit.qobj.Qobj (-> QasmQobj / PulseQobj), InstructionToQobjConverter.convert_* and QobjToInstructionConverter.convert_*/bind_pulse public methods (replaced by protected methods reached through calling the converter object), AlignmentKind/AlignEquispaced/AlignFunc.to_dict, PulseBackendConfiguration.control(channel=...) argument. Verified: Qobj class at qiskit/qobj/__init__.py:81 at 0.24.0, absent at 1.0.2; control(self, qubits=None, channel=None) at 0.24.0 vs control(self, qubits=None) at 1.0.2; to_dict defs gone from pulse/transforms/alignments.py.",
 [N+'0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml',N+'0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml',N+'1.0/remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml','PR #11410'],'method_removal','reference',
 ['qiskit.qobj.Qobj','qiskit.providers.models.backendconfiguration.PulseBackendConfiguration#control','qiskit.providers.models.PulseBackendConfiguration#control']+ents(['qiskit.pulse.transforms.AlignmentKind','qiskit.pulse.transforms.AlignEquispaced','qiskit.pulse.transforms.AlignFunc'],['to_dict'])+ents(['qiskit.qobj.converters.InstructionToQobjConverter'],['convert_acquire','convert_bundled_acquires','convert_set_frequency','convert_shift_frequency','convert_set_phase','convert_shift_phase','convert_delay','convert_play','convert_snapshot'])+ents(['qiskit.qobj.converters.QobjToInstructionConverter'],['convert_set_frequency','convert_shift_frequency','convert_delay','bind_pulse','convert_parametric','convert_snapshot']),
 "Qobj -> QasmQobj or PulseQobj. control(channel=c) -> control(qubits=...). Converter public methods: call the converter object directly (converter(instruction) / converter(qobj_instruction)). AlignmentKind.to_dict has no replacement.",unc=True,
 req="Verified only for Qobj, PulseBackendConfiguration.control and to_dict; converter method removals are taken from the release note (not diffed in source). Argument-level removal of 'channel' not filtered to avoid hiding positional calls.")
# 26 quantum_info removals
add("Removed in 0.45: qiskit.quantum_info.PauliTable, StabilizerTable, random_pauli_table, random_stabilizer_table (also from qiskit.quantum_info.operators and qiskit.quantum_info.random). Verified exported at 0.24.0 and absent at 1.0.2.",
 [N+'0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml',N+'0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml'],'class_removal','reference',
 ['qiskit.quantum_info.PauliTable','qiskit.quantum_info.StabilizerTable','qiskit.quantum_info.random_pauli_table','qiskit.quantum_info.random_stabilizer_table','qiskit.quantum_info.random.random_stabilizer_table','qiskit.quantum_info.random.random_pauli_table','qiskit.quantum_info.operators.PauliTable','qiskit.quantum_info.operators.StabilizerTable','qiskit.quantum_info.operators.symplectic.PauliTable','qiskit.quantum_info.operators.symplectic.StabilizerTable','qiskit.quantum_info.operators.symplectic.pauli_table','qiskit.quantum_info.operators.symplectic.stabilizer_table'],
 "Before: PauliTable / StabilizerTable / random_pauli_table(n) / random_stabilizer_table(n) / After: PauliList / StabilizerTable -> PauliList / random_pauli_list(n) / random_pauli_list(n) (use Clifford-based stabilizers via qiskit.quantum_info.random_clifford if a stabilizer state is needed). Note PauliList has different semantics for phases.",
 req="PauliList is the official replacement for PauliTable and StabilizerTable but the notes do not describe API differences (e.g. phase handling, to_labels); the fix depends on how the table was used.")
# 27 Pauli args
add("Removed in 0.45: the x and z array arguments and label keyword of Pauli.__init__ (0.24.0: __init__(self, data=None, x=None, *, z=None, label=None); 1.0.2: __init__(self, data=None)), and the pauli_basis(pauli_list=...) argument (0.24.0: pauli_basis(num_qubits, weight=False, pauli_list=None); 1.0.2: pauli_basis(num_qubits, weight=False)).",
 [N+'0.45/remove_8070-09b64e3a2aca1c2d.yaml',N+'0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml'],'optional_param_removal','call',
 ['qiskit.quantum_info.Pauli#__init__','qiskit.quantum_info.operators.symplectic.pauli.Pauli#__init__','qiskit.quantum_info.operators.Pauli#__init__','qiskit.quantum_info.pauli_basis','qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis'],
 "Before: Pauli(z=z, x=x) / Pauli(label='XYZ') / Pauli(z, x) / pauli_basis(n, pauli_list=True) / After: Pauli((z, x)) / Pauli('XYZ') / Pauli((z, x)) / pauli_basis(n) (returns PauliList; pass nothing for pauli_list).",
 req="No argFilters written: the Pauli(data, x) positional form is also affected and Pauli('XYZ') is not; the call shapes cannot be separated by arity or keyword alone.")
# 28 Clifford getitem
add("Removed in 1.0.0: Clifford.__getitem__ / __setitem__ (indexing a Clifford; deprecated 0.44). Verified in clifford.py at both tags.",
 [N+'1.0/deprecate_clifford_indexing-5e3500301a696bdc.yaml'],'method_removal','reference',
 ['qiskit.quantum_info.Clifford#__getitem__','qiskit.quantum_info.Clifford#__setitem__','qiskit.quantum_info.operators.symplectic.Clifford#__getitem__','qiskit.quantum_info.operators.symplectic.clifford.Clifford#__getitem__','qiskit.quantum_info.operators.symplectic.clifford.Clifford#__setitem__'],
 "Before: cliff[i] / After: cliff.tableau[i]; iterate with 'for row in cliff.tableau'.",
 req="Subscripting syntax (cliff[i]) is not an attribute access; the locator cannot see it. Only explicit __getitem__ calls are located. Search manually for subscripts on Clifford objects.")
# 29 visualization
add("Removed in 0.45-1.0: the rho keyword of plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec, plot_state_qsphere (use state=); plot_histogram no longer accepts QuasiDistribution/ProbDistribution objects as data (use plot_distribution); visualization.state_visualization.num_to_latex_ket and numbers_to_latex_terms; QCircuitImage constructor args qregs/cregs/layout/global_phase; QiskitTimelineStyle key link_interval_dt (use link_interval_percent). Verified: rho in the 0.24.0 signature (with @deprecate_arguments) and gone at 1.0.2.",
 [N+'0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml',N+'1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml',N+'1.0/fix_11143-d32a262538873a9d.yaml',N+'0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml',N+'1.0/rollup-removals-ce8326ea90c0ad99.yaml'],'optional_param_removal','call',
 [f'qiskit.visualization.{n}' for n in ['plot_state_hinton','plot_bloch_multivector','plot_state_city','plot_state_paulivec','plot_state_qsphere']],
 "Before: plot_state_city(rho=dm) / After: plot_state_city(state=dm) (or positional).",
 filters={'keywords':['rho']})
add("Removed in 1.0.0: qiskit.visualization.state_visualization.num_to_latex_ket and numbers_to_latex_terms (verified defined at 0.24.0, absent at 1.0.2).",
 [N+'1.0/fix_11143-d32a262538873a9d.yaml'],'method_removal','reference',
 ['qiskit.visualization.state_visualization.num_to_latex_ket','qiskit.visualization.state_visualization.numbers_to_latex_terms'],
 "Use sympy's nsimplify and latex functions for similar functionality (no 1-to-1 replacement).")
add("Removed in 1.0.0: plot_histogram no longer accepts QuasiDistribution, ProbDistribution or distribution dicts in its data argument. 0.24.0 counts_visualization.py:134 handled QuasiDistribution/ProbDistribution; the branch is gone at 1.0.2 (the import remains).",
 [N+'1.0/remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml'],None,'call',['qiskit.visualization.plot_histogram'],
 "Before: plot_histogram(quasi_dist) / After: plot_distribution(quasi_dist) (qiskit.visualization.plot_distribution).",
 req="The break depends on the argument's type, which cannot be expressed as an argument filter; check each call's data argument.")
add("Changed default in 1.0.0: the matplotlib circuit drawer default style changed from the old default (named 'iqx') to 'iqp'; the old look is style='clifford' (0.46 emitted FutureWarning). Verified: qcstyle docs at 0.24.0 list iqx/iqx-dark/default; at 1.0.2 'iqp' (default) / 'iqp-dark' / 'clifford' and default_style_dict = 'iqp.json'. Only drawings with output='mpl' and no explicit style change.",
 [N+'0.45/change-mpl-default-55c19d84713f276c.yaml',N+'1.0/iqp-default-1.0-d9335e866ac8fdbc.yaml'],'default_value_change','call',
 ['qiskit.visualization.circuit_drawer','qiskit.visualization.circuit.circuit_visualization.circuit_drawer']+ents(QC,['draw']),
 "To keep the old appearance: circuit.draw('mpl', style='clifford') / circuit_drawer(circuit, output='mpl', style='clifford').",
 filters={'omits':[{'name':'style','position':3}]},unc=True)
# 30 misc removals
add("Removed in 1.0.0: Bit.register and Bit.index properties (deprecated 0.25), Register.name_format, IntegerComparator.num_ancilla_qubits and PolynomialPauliRotations.num_ancilla_qubits (0.45/1.0), Target.aquire_alignment (typo name). Verified: defined at 0.24.0, absent at 1.0.2 (Register.index(bit) method is a different member and still exists).",
 [N+'1.0/fixes_10744-83e5f33f5db74a22.yaml',N+'1.0/rollup-removals-ce8326ea90c0ad99.yaml',N+'1.0/5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml',N+'0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml',N+'1.0/deprecate_aquire_alignment-28f64480ed838328.yaml'],'field_removal','reference',
 ents(['qiskit.circuit.Qubit','qiskit.circuit.Clbit','qiskit.circuit.Bit','qiskit.circuit.bit.Bit'],['register'])+ents(['qiskit.circuit.Qubit','qiskit.circuit.Clbit','qiskit.circuit.Bit','qiskit.circuit.bit.Bit'],['index'])+ents(['qiskit.circuit.Register','qiskit.circuit.QuantumRegister','qiskit.circuit.ClassicalRegister','qiskit.circuit.register.Register'],['name_format'])+ents(['qiskit.circuit.library.IntegerComparator','qiskit.circuit.library.PolynomialPauliRotations'],['num_ancilla_qubits'])+ents(['qiskit.transpiler.Target','qiskit.transpiler.target.Target'],['aquire_alignment']),
 "Before: bit.register, bit.index / After: qc.find_bit(bit).registers and qc.find_bit(bit).index. name_format: no replacement (no restrictions on register names). num_ancilla_qubits -> num_ancillas / num_ancilla. aquire_alignment -> acquire_alignment.",unc=True)
add("Removed in 1.0.0: qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit (def at 0.24.0 common.py:549, absent at 1.0.2; replaced by get_vf2_limits(optimization_level, layout_method=None, initial_layout=None) -> VF2Limits).",
 [N+'1.0/deprecation-passmanager-0.25-95eb9b45b517370a.yaml',N+'0.45/remove_deprecated_functionality-13b33f9dfa7d690a.yaml'],'method_removal','reference',
 ['qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit'],
 "Before: get_vf2_call_limit(optimization_level, layout_method, initial_layout) / After: get_vf2_limits(optimization_level, layout_method, initial_layout) which returns a VF2Limits(call_limit, max_trials) tuple instead of a single call limit.",
 req="The release note for 0.45 also says qiskit.utils.deprecation.deprecate_function was removed, but source at 1.0.2 still defines it (utils/deprecation.py:279) and exports it from qiskit.utils, so that claim is NOT targeted (not confirmed).")
add("Removed in 1.0.0: top-level qiskit.circuit imports of Int1, Int2, BooleanFunction and classical_function (lazy loaded at 0.24.0 via qiskit/circuit/__init__.py:358-360); they now must come from qiskit.circuit.classicalfunction (needs tweedledum).",
 [N+'1.0/remove-cfun-toplevel-5d0d58bed83d57ed.yaml'],'alias_removal','reference',
 ['qiskit.circuit.Int1','qiskit.circuit.Int2','qiskit.circuit.BooleanFunction','qiskit.circuit.classical_function'],
 "Before: from qiskit.circuit import classical_function, Int1 / After: from qiskit.circuit.classicalfunction import classical_function; from qiskit.circuit.classicalfunction.types import Int1, Int2.")
add("Removed in 0.25: InstructionSet(circuit_cregs=...) argument (verified at 0.24.0 instructionset.py:100, absent at 1.0.2); QuantumCircuit-visualisation internals TextDrawing/MatplotlibDrawer args layout/global_phase/qregs/cregs (internal).",
 [N+'0.25/remove-deprecate-instructionset-circuit-cregs-91617e4b0993db9a.yaml',N+'0.24/circuit_visualization_args_removed-73399f362ab863b3.yaml',N+'0.25/remove-deprecated-mpl-drawer-9d6eaa40d5a86777.yaml'],'optional_param_removal','call',
 ['qiskit.circuit.InstructionSet','qiskit.circuit.instructionset.InstructionSet'],
 "Before: InstructionSet(circuit_cregs=cregs) / After: InstructionSet(resource_requester=requester) where requester(specifier) resolves a Clbit/ClassicalRegister/int to a Clbit.",
 filters={'keywords':['circuit_cregs']})
add("Removed in 0.25: argument broadcasting in qiskit.transpile (passing lists of values for arguments other than circuits, e.g. coupling_map=[cm1, cm2] or basis_gates per circuit). Verified: the broadcasting code in 0.24.0 transpiler.py (~line 620-650) is gone in 1.0.2.",
 [N+'0.25/remove-transpile-broadcast-1dfde28d508efa0d.yaml'],None,'call',['qiskit.transpile','qiskit.compiler.transpile','qiskit.compiler.transpiler.transpile'],
 "Before: transpile([qc]*6, coupling_map=cmaps) / After: [transpile(qc, coupling_map=cm) for cm in cmaps]. Parallelise with qiskit.utils.parallel_map if needed.",
 req="Whether a call is affected depends on the argument values being lists, which is not expressible as an argument filter; check each transpile call that passes a list for a non-circuit argument.")
add("Removed in 0.45: CouplingMap.subgraph (use reduce). Verified: defined at 0.24.0 coupling.py:128 and absent at 1.0.2. (InstructionDurations.get Qubit support and RZXCalibrationBuilder qubit_channel_mapping were also removed - verified qubit_channel_mapping only at 0.24.0 - but are not targeted here.)",
 [N+'0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml',N+'0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml',N+'0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml'],'method_removal','reference',
 ['qiskit.transpiler.CouplingMap#subgraph','qiskit.transpiler.coupling.CouplingMap#subgraph'],
 "Before: cmap.subgraph(nodes) / After: cmap.reduce(nodes) (note: reduce returns a CouplingMap with relabelled nodes).",unc=True,
 req="CouplingMap.subgraph -> reduce is stated in the note; their return types (rustworkx PyGraph vs CouplingMap) were not diffed. The InstructionDurations.get(Qubit) and RZXCalibrationBuilder(qubit_channel_mapping) removals are not covered by a locatable pattern.")
add("Removed in 1.0.0 per release note: the target keyword alias of TwoQubitBasisDecomposer.__call__ (use first positional or unitary=), quantum_info process_fidelity/average_gate_fidelity/gate_error/diamond_norm no longer coerce inputs. Not verified at source level.",
 [N+'1.0/rollup-removals-ce8326ea90c0ad99.yaml'],None,'environment',None,
 "Pass TwoQubitBasisDecomposer(...)(unitary) positionally; pass SuperOp/Operator instances to the fidelity functions directly.",
 req="Not confirmed at the source level (TwoQubitBasisDecomposer.__call__ moved modules; the 1.0.2 definition is __call__(self, unitary, *, atol)). Not locatable here; recorded only.")
add("Behaviour change in 1.0.0: Estimator.run with a PauliList as observable now raises QiskitError('observable type not supported') (primitives/utils.py init_observable at 1.0.2).",
 [N+'1.0/dep-estimator-paulilist-ef2bb2865b66f012.yaml'],None,'call',
 ['qiskit.primitives.Estimator#run','qiskit.primitives.BackendEstimator#run','qiskit.primitives.StatevectorEstimator#run'][:2],
 "Before: estimator.run(circuits, pauli_list) / After: estimator.run(circuits, SparsePauliOp(pauli_list)).",unc=True,
 req="Whether a call is affected depends on the observable's type (PauliList); check each Estimator.run call.")
# 31 defaults
add("Changed default in 1.0.0: generate_preset_pass_manager approximation_degree default changed from None to 1.0 (verified signature at 0.24.0 vs 1.0.2), disabling the implicit approximations the old default allowed; now consistent with transpile.",
 [N+'1.0/preset-pass-manager-approximation-degree-503198b1974adf79.yaml','PR #11695'],'default_value_change','call',
 ['qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager','qiskit.transpiler.generate_preset_pass_manager'],
 "To keep the old behaviour pass approximation_degree=None explicitly; otherwise nothing to change.",
 filters={'omits':[{'name':'approximation_degree','position':14}]})
add("Changed defaults in 1.0.0: qiskit.providers.backend_compat.convert_to_target add_delay and filter_faulty changed from False to True (verified signatures at both tags): delay instructions are added and faulty qubits/instructions are removed by default.",
 [N+'1.0/Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml'],'default_value_change','call',
 ['qiskit.providers.backend_compat.convert_to_target','qiskit.providers.convert_to_target'],
 "To keep old behaviour: convert_to_target(config, props, defaults, add_delay=False, filter_faulty=False).",
 req="Not filtered: either parameter at default is affected, and keyword filters/omits are AND-combined; inspect each call (positions 4 and 5).")
add("Changed in 1.0.0: standard singleton gates (the 0.45 SingletonGate conversion, e.g. HGate, XGate, CXGate, SwapGate, ...) and Measure/Reset (1.0) are immutable; setting label, duration, unit, condition (and ctrl_state) on an existing instance raises; use to_mutable(), c_if(), or constructor keywords. type(XGate()) is XGate no longer holds.",
 [N+'0.45/singletons-83782de8bd062cbc.yaml',N+'1.0/singletonize-instructions-78723f68cd0ac03f.yaml'],None,'write',
 ents([f'qiskit.circuit.library.{g}' for g in ['DCXGate','ECRGate','HGate','IGate','iSwapGate','SGate','SdgGate','SwapGate','SXGate','SXdgGate','TGate','TdgGate','XGate','RCCXGate','RC3XGate','YGate','ZGate','CHGate','CSGate','CSdgGate','CSwapGate','CSXGate','CXGate','CCXGate','C3SXGate','C3XGate','C4XGate','CYGate','CZGate']]+['qiskit.circuit.Measure','qiskit.circuit.Reset'],['label','duration','unit','condition']),
 "Before: g = HGate(); g.label = 'x' / After: g = HGate(label='x') or g = HGate().to_mutable(); g.label = 'x'. Condition: g.c_if(cr, val).",
 req="Entry points enumerated: qiskit.circuit.library.<Gate>, Measure, Reset only; other import paths (qiskit.circuit.library.standard_gates.*) are not listed. Verified from release notes only (not diffed in source). Gates created inside circuits (qc.h(0)) and mutated through qc.data[i].operation are also affected and are not traceable.")
# 32 environment BCs
add("Environment 0.25/1.0: Python 3.7 support dropped in 0.25 (requires >=3.8); symengine is a hard requirement on all platforms (>=0.11) in 1.0; rustworkx >=0.14.0; psutil dependency removed (default process count of parallel_map/transpile changes; use num_processes or QISKIT_NUM_PROCS); plot_gate_map/plot_coupling_map/plot_error_map/plot_circuit_layout need graphviz; qiskit.namespace extension hooks removed (external packages extending qiskit.* or qiskit.providers.* namespaces break); 'default' plugin name reserved in transpiler stage plugins; qiskit.qasm2 conversion default; Rust MSRV 1.70 for source builds.",
 [N+'0.25/drop-python3.7-8689e1fa349a49df.yaml',N+'1.0/platform-support-f7f693aaf5dec044.yaml',N+'1.0/symengine_1-c907ed541eeb9a02.yaml',N+'1.0/add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml',N+'1.0/psutil-dependancy-removed-bf5366f516d92378.yaml',N+'0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml',N+'1.0/remove-namespace-hooks-995bdb7515a9fe35.yaml',N+'0.45/default-reserved-plugin-name-3825c2000a579e38.yaml'],None,'environment',None,
 "Use Python >=3.8 (1.0.x supports 3.8-3.12); install symengine>=0.11 and rustworkx>=0.14.0; install graphviz when using plot_gate_map and friends; set QISKIT_NUM_PROCS or num_processes= to control parallelism; rename transpiler plugins named 'default'; publish extensions under their own top-level namespace.")
# 33 other behaviours
add("Behaviour changes without signature changes (not locatable as one API): QuantumCircuit.assign_parameters binds floats/ints directly into Instruction params instead of ParameterExpression (0.25); from_qasm_str/from_qasm_file use the Rust parser (0.25); level_1/2/3 preset pass managers limit VF2 trials and Sabre is the default at level 1 for control-flow circuits (0.25); RemoveResetInZeroState no longer in preset pass managers (0.45); qpy.dump emits format version 11 by default (1.0); Gate.control definitions differ (0.45); QuasiDistribution repr rounds (0.45); OpenQASM 3 exporter uses fewer register aliases (0.25).",
 [N+'0.25/circuit-assign-parameter-to-concrete-value-7cad75c97183257f.yaml',N+'0.25/new-circuit-qasm2-methods-b1a06ee2859e2cce.yaml',N+'0.25/preset-pm-vf2-max-trials-958bb8a36fff472f.yaml',N+'0.25/sabre-ctrl-flow-o1-431cd25a19adbcdc.yaml',N+'0.45/keep-initial-resets-a5f75cb16c8edb57.yaml',N+'1.0/fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml',N+'0.45/deprecate-unroller-2081d35d6d83e7e9.yaml',N+'0.25/qasm3-alias-refactor-3389bfce3e29e4cf.yaml'],None,'environment',None,
 "Review code that isinstance-checks ParameterExpression in instruction params, depends on exact transpiled output, or loads QPY produced by older versions; no automated migration.",
 req="These are behaviour changes with no concrete API target or Before/After; recorded only and not confirmed from function bodies at both tags.")
json.dump({'breaking_changes':bcs},open('bc_final_list.json','w'),indent=1)
print(len(bcs))
