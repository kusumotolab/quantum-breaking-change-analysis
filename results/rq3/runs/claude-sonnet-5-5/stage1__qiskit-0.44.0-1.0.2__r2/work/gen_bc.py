import json
bcs=[]
def T(fqn,member=None,unc=None):
    d={"fqn":fqn,"member":member}
    if member is not None:
        d["uncertain"]=(not member.startswith("__")) if unc is None else unc
    return d
def add(desc,ref,bct,otype,targets,adapt,req="",filters=None,mod=None):
    co={"type":otype}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    if mod: co["moduleName"]=mod
    bcs.append({"Id":len(bcs),"Reference":ref,"BC_description":desc,"bc_type":bct,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfo":req,"RequireInfoFlag":bool(req)})
def mods(*fq): return [T(f) for f in fq]
QC=["qiskit.QuantumCircuit","qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
def qcm(*ms): return [T(c,m) for m in ms for c in QC]
N="releasenotes/notes/1.0/"
N45="releasenotes/notes/0.45/"
V="Verified in library clone: present at tag 0.25.0, absent at tag 1.0.2."

add("qiskit.extensions was deprecated in 0.46 and removed in 1.0 (module absent at 1.0.2, present at 0.25.0). Removed names: SingleQubitUnitary, Snapshot, ExtensionError. Other names (UnitaryGate, Initialize, Isometry, DiagonalGate, HamiltonianGate, UCGate, UCPauliRotGate, UCRXGate/UCRYGate/UCRZGate, MCGupDiag) are available from qiskit.circuit.library. "+V,
 [N+"remove-extensions-ce520ba419c93c58.yaml (upgrade)"],None,"reference",mods("qiskit.extensions"),
 "Before: from qiskit.extensions import UnitaryGate -> After: from qiskit.circuit.library import UnitaryGate (same for Initialize, Isometry, DiagonalGate, HamiltonianGate, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate; MCGupDiag from qiskit.circuit.library.generalized_gates.mcg_up_diag). SingleQubitUnitary -> UnitaryGate. Snapshot and ExtensionError have no replacement (Snapshot superseded by Aer save instructions).")

add("QuantumCircuit extension methods snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz were removed in 1.0 along with qiskit.extensions (they were attached to QuantumCircuit by that module; the module is absent at 1.0.2).",
 [N+"remove-extensions-ce520ba419c93c58.yaml (upgrade)"],"method_removal","reference",
 qcm("snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz"),
 "Append the instruction explicitly: Before: qc.isometry(m, q, []) -> After: qc.append(Isometry(m, 0, 0), q) (from qiskit.circuit.library import Isometry); likewise qc.append(DiagonalGate(d), q), qc.append(UCGate(gates), q), qc.append(UnitaryGate(u), q) for squ. snapshot has no replacement.",
 "The note says only 'appending the appropriate instruction'; exact constructor argument mapping per method is not given in the sources read.")

add("Duplicated QuantumCircuit methods cnot, toffoli, fredkin, mct and i were removed in 1.0. Present at 0.25.0, absent at 1.0.2 in quantumcircuit.py.",
 [N+"remove-extensions-ce520ba419c93c58.yaml (upgrade)"],"method_removal","reference",
 qcm("cnot","toffoli","fredkin","mct","i"),
 "qc.cnot(a,b) -> qc.cx(a,b); qc.toffoli(a,b,c) -> qc.ccx(a,b,c); qc.fredkin(a,b,c) -> qc.cswap(a,b,c); qc.mct(ctrls, t) -> qc.mcx(ctrls, t); qc.i(q) -> qc.id(q).")

add("QuantumCircuit.bind_parameters removed in 1.0 (deprecated 0.45); def present at 0.25.0, absent at 1.0.2.",
 [N+"remove-bind-parameters-13da38072c28a881.yaml (upgrade)"],"method_removal","reference",qcm("bind_parameters"),
 "Before: qc.bind_parameters(values) -> After: qc.assign_parameters(values). assign_parameters returns a new circuit by default (inplace=False); drop-in with defaults per the note.")

add("QuantumCircuit.qasm() removed in 1.0, along with Instruction.qasm(), QuantumRegister/ClassicalRegister (Register).qasm(), and the QuantumCircuit.header and extension_lib attributes (all present at 0.25.0, absent at 1.0.2).",
 [N+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml",N+"deprecate-circuit-qasm-e5bbad027388e3f2.yaml",N+"rollup-removals-ce8326ea90c0ad99.yaml",N+"remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"],"method_removal","reference",
 qcm("qasm","header","extension_lib")+[T("qiskit.circuit.Instruction","qasm"),T("qiskit.circuit.instruction.Instruction","qasm"),
   T("qiskit.circuit.QuantumRegister","qasm"),T("qiskit.circuit.ClassicalRegister","qasm"),T("qiskit.circuit.register.Register","qasm"),
   T("qiskit.circuit.quantumregister.QuantumRegister","qasm"),T("qiskit.circuit.classicalregister.ClassicalRegister","qasm")],
 "Before: s = qc.qasm() -> After: from qiskit import qasm2; s = qasm2.dumps(qc) (or qasm2.dump(qc, file)). Register.qasm() and Instruction.qasm() have no replacement; export the whole circuit with qasm2.dumps. header/extension_lib have no replacement.")

add("Setting QuantumCircuit.metadata to None now raises TypeError (at 0.25.0 the setter converted None to {} with a DeprecationWarning; at 1.0.2 any non-dict raises).",
 [N+"rollup-removals-ce8326ea90c0ad99.yaml"],None,"write",[T(c,"metadata") for c in QC],
 "Before: qc.metadata = None -> After: qc.metadata = {}.")

add("qiskit.execute_function module and the top-level qiskit.execute function were removed in 1.0 (file absent at 1.0.2, import gone from qiskit/__init__.py).",
 [N+"remove-execute-699e9aca1662c174.yaml"],"method_removal","reference",mods("qiskit.execute","qiskit.execute_function"),
 "Before: from qiskit import execute; job = execute(circuit, backend) -> After: from qiskit import transpile; job = backend.run(transpile(circuit, backend)); or BackendSampler(backend).run(circuit) (from qiskit.primitives import BackendSampler). Run options go to backend.run(); transpile options to transpile().")

add("qiskit.BasicAer and the qiskit.providers.basicaer module were removed in 1.0 (module absent at 1.0.2; replaced by qiskit.providers.basic_provider, which is new in this range).",
 [N+"refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"],"class_removal","reference",mods("qiskit.BasicAer","qiskit.providers.basicaer"),
 "BasicAer.get_backend('qasm_simulator') -> from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator') (or BasicSimulator()). BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator, statevector_simulator -> qiskit.quantum_info.Statevector(qc), unitary_simulator -> qiskit.quantum_info.Operator(qc).data. Note the new provider is not exposed as a global instance.")

add("qiskit.Aer, qiskit.IBMQ and qiskit.providers.aer (and qiskit.providers.ibmq) hooks were removed in 1.0: qiskit/__init__.py at 1.0.2 no longer defines Aer/IBMQ wrappers or extends the namespace path.",
 [N+"remove-aer-hooks-1144714bbbdd0fe8.yaml",N+"remove-ibmq-4bb57a04991da9af.yaml"],"class_removal","reference",mods("qiskit.Aer","qiskit.IBMQ","qiskit.providers.aer","qiskit.providers.ibmq"),
 "Before: from qiskit import Aer -> After: from qiskit_aer import Aer. Before: from qiskit.providers.aer import AerSimulator -> After: from qiskit_aer import AerSimulator. qiskit.IBMQ: migrate to qiskit-ibm-provider (see its migration guide linked in the note).")

add("qiskit.__qiskit_version__ was removed in 1.0 (deprecated in 0.44).",
 [N+"__qiskit_version__11305-bcf134513641462b.yaml"],"field_removal","reference",mods("qiskit.__qiskit_version__"),
 "Before: qiskit.__qiskit_version__ -> After: qiskit.__version__.")

add("The qiskit.algorithms module was removed in 1.0; the algorithms live in the standalone qiskit-algorithms package (qiskit_algorithms).",
 [N+"remove-qiskit-algorithms-a43541fe24b72208.yaml"],None,"reference",mods("qiskit.algorithms"),
 "Before: from qiskit.algorithms import VQE -> After: pip install qiskit-algorithms; from qiskit_algorithms import VQE. Submodule layout is mirrored per the note; names with a changed signature in the new package were not checked.",
 "Whether qiskit_algorithms keeps every name/signature identical was not verified (external package).")

add("The qiskit.opflow module was removed in 1.0 (deprecated 0.44).",
 [N+"remove-opflow-qi-utils-3debd943c65b17da.yaml","https://qisk.it/opflow_migration"],None,"reference",mods("qiskit.opflow"),
 "No drop-in replacement; follow the Opflow Migration Guide (https://qisk.it/opflow_migration), typically SparsePauliOp / quantum_info operators plus primitives.",
 "Migration is operator-specific; the guide at qisk.it was not fetched in this stage.")

add("QuantumInstance and legacy execution utilities in qiskit.utils were removed in 1.0: QuantumInstance, backend_utils, mitigation, measurement_error_mitigation, run_circuits, arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation, algorithm_globals (all module files absent at 1.0.2).",
 [N+"remove-opflow-qi-utils-3debd943c65b17da.yaml",N+"remove-algorithm-utils-707648b69af439dc.yaml"],"class_removal","reference",
 mods("qiskit.utils.QuantumInstance","qiskit.utils.quantum_instance","qiskit.utils.backend_utils","qiskit.utils.mitigation","qiskit.utils.measurement_error_mitigation","qiskit.utils.run_circuits","qiskit.utils.arithmetic","qiskit.utils.circuit_utils","qiskit.utils.entangler_map","qiskit.utils.name_unnamed_args","qiskit.utils.validation","qiskit.utils.algorithm_globals","qiskit.utils.algorithm_globals.algorithm_globals"),
 "QuantumInstance -> use primitives (Sampler/Estimator), see https://qisk.it/qi_migration. algorithm_globals and validation utilities moved to qiskit_algorithms.utils (pip install qiskit-algorithms).",
 "QuantumInstance migration is use-case specific (guide not fetched); qiskit.utils.validation helper names not enumerated.")

add("The qiskit.tools package was removed in 1.0 (jupyter, monitor, visualization, events, progressbar, parallel_map; qiskit/tools absent at 1.0.2). Only parallel_map has a replacement.",
 [N+"remove-tools-2d13fc5ec1f45336.yaml",N+"remove-ibmq-4bb57a04991da9af.yaml",N+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],None,"reference",mods("qiskit.tools"),
 "from qiskit.tools import parallel_map -> from qiskit.utils import parallel_map. from qiskit.tools.visualization import X -> from qiskit.visualization import X. tools.jupyter, tools.monitor, tools.events/progressbar: no replacement in Qiskit (qiskit_ibm_provider.jupyter, tqdm suggested).")

add("The qiskit.test module is no longer public (absent at 1.0.2); qiskit.test.mock import path also removed.",
 [N+"remove-qiskit-test-8f3f43ed2a185f2f.yaml",N+"remove-ibmq-4bb57a04991da9af.yaml"],None,"reference",mods("qiskit.test"),
 "No replacement; qiskit.test.mock -> qiskit.providers.fake_provider (itself reduced, see the fake-provider BC); copy any needed test helpers into the client's own harness.")

add("The legacy OpenQASM 2 parser package qiskit.qasm (Qasm class, QasmError, pygments helpers) and qiskit.converters.ast_to_dag were removed in 1.0 (qiskit/qasm contains only .inc libs at 1.0.2, no Python module).",
 [N+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],"class_removal","reference",mods("qiskit.qasm","qiskit.converters.ast_to_dag","qiskit.converters.ast_to_dag.ast_to_dag"),
 "Before: from qiskit.qasm import Qasm; ast_to_dag(Qasm(data=s).parse()) -> After: from qiskit import qasm2; qc = qasm2.loads(s) (or QuantumCircuit.from_qasm_str); dag = circuit_to_dag(qc). Pygments formatting: use the openqasm-pygments package.")

# fake provider
old=[l.strip() for l in open('fake_names_old.txt') if l.strip()]
fk=["FakeProvider","FakeProviderForBackendV2","FakeProviderFactory","FakeBackendV2","FakeBackend5QV2","FakeBackendV2LegacyQubitProps","FakeBackendSimple","FakeQasmSimulator","FakeJob","FakeQobj","ConfigurableFakeBackend","FakeMumbaiFractionalCX"]
names=sorted(set(old)|set(fk))
tg=[T("qiskit.providers.fake_provider."+n) for n in names]
tg+=mods("qiskit.providers.fake_provider.backends","qiskit.providers.fake_provider.fake_backend_v2","qiskit.providers.fake_provider.fake_provider","qiskit.providers.fake_provider.fake_job","qiskit.providers.fake_provider.fake_qobj","qiskit.providers.fake_provider.fake_qasm_simulator","qiskit.providers.fake_provider.fake_mumbai_v2","qiskit.providers.fake_provider.utils.configurable_backend")
add("The fake-provider provider/backend classes were removed from qiskit.providers.fake_provider in 1.0 (FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, every named fake device such as FakeManila/FakeManilaV2/FakeSherbrooke from the backends package, FakeQasmSimulator, FakeJob, FakeQobj, FakeBackendV2, FakeBackend5QV2, ConfigurableFakeBackend, FakeMumbaiFractionalCX). Names enumerated from qiskit/providers/fake_provider/backends/__init__.py at 0.25.0; none is exported by fake_provider/__init__.py or backends_v1 at 1.0.2. Still present at 1.0.2: FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1, GenericBackendV2.",
 [N+"remove-fake-provider-and-backends-2fcf5256c772935f.yaml",N+"remove-configfake-c009f3d28b4fa12b.yaml"],"class_removal","reference",tg,
 "pip install qiskit-ibm-runtime; Before: from qiskit.providers.fake_provider import FakeSherbrooke -> After: from qiskit_ibm_runtime.fake_provider import FakeSherbrooke (also FakeProvider). FakeBackend5QV2() -> from qiskit.providers.fake_provider import GenericBackendV2; GenericBackendV2(num_qubits=5) (generic properties; results differ). ConfigurableFakeBackend -> a suitable FakeBackend / GenericBackendV2.")

add("Pulse-job support in fake backends was dropped in 1.0 along with the removal of Aer pulse simulation; pulse-level simulation requires another library (e.g. Qiskit Dynamics).",
 [N+"remove-aer-hooks-1144714bbbdd0fe8.yaml"],None,"environment",None,
 "Use a special-purpose pulse simulation library such as Qiskit Dynamics.","Behavioural statement only; no concrete API named.")

add("qiskit.transpiler.synthesis was removed in 1.0 (module absent). graysynth moved to qiskit.synthesis.synth_cnot_phase_aam, cnot_synth to qiskit.synthesis.synth_cnot_count_full_pmh, aqc package to qiskit.synthesis.unitary.aqc; AQCSynthesisPlugin to qiskit.transpiler.passes.synthesis (present at 1.0.2).",
 [N+"remove-transpiler-synthesis-3efbd076905ed141.yaml"],"alias_removal","reference",mods("qiskit.transpiler.synthesis"),
 "from qiskit.transpiler.synthesis import graysynth -> from qiskit.synthesis import synth_cnot_phase_aam; cnot_synth -> from qiskit.synthesis import synth_cnot_count_full_pmh; from qiskit.transpiler.synthesis.aqc import X -> from qiskit.synthesis.unitary.aqc import X; AQCSynthesisPlugin -> from qiskit.transpiler.passes.synthesis import AQCSynthesisPlugin. Signature parity of graysynth vs synth_cnot_phase_aam was not compared.",
 "Argument/return parity between moved functions and their replacements not verified.")

add("qiskit.quantum_info.synthesis was removed in 1.0. OneQubitEulerDecomposer moved to qiskit.synthesis.one_qubit, TwoQubitBasisDecomposer/XXDecomposer/two_qubit_cnot_decompose to qiskit.synthesis.two_qubits; cnot_rxx_decompose, decompose_clifford and decompose_cnotdihedral removed. qiskit.quantum_info no longer exports them. The 'target' keyword alias of calling TwoQubitBasisDecomposer instances was also removed.",
 [N+"remove_qinfo_synthesis-1917c7ccfcc62180.yaml",N+"deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml",N+"rollup-removals-ce8326ea90c0ad99.yaml"],"alias_removal","reference",
 mods("qiskit.quantum_info.synthesis","qiskit.quantum_info.OneQubitEulerDecomposer","qiskit.quantum_info.TwoQubitBasisDecomposer","qiskit.quantum_info.XXDecomposer","qiskit.quantum_info.two_qubit_cnot_decompose","qiskit.quantum_info.decompose_clifford","qiskit.quantum_info.decompose_cnotdihedral"),
 "from qiskit.quantum_info.synthesis import OneQubitEulerDecomposer -> from qiskit.synthesis import OneQubitEulerDecomposer (also TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose). decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> qiskit.synthesis.synth_cnotdihedral_full. cnot_rxx_decompose: no replacement. Call with target= -> pass the unitary positionally.",
 "Whether qiskit.quantum_info re-exports OneQubitEulerDecomposer etc. at 1.0.2 was not separately verified for each name.")

add("PauliTable, StabilizerTable, random_pauli_table and random_stabilizer_table were removed from qiskit.quantum_info in 0.45 (files absent/def gone at 1.0.2).",
 [N45+"remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml",N45+"remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],"class_removal","reference",
 mods("qiskit.quantum_info.PauliTable","qiskit.quantum_info.StabilizerTable","qiskit.quantum_info.random_pauli_table","qiskit.quantum_info.random_stabilizer_table","qiskit.quantum_info.operators.symplectic.pauli_table","qiskit.quantum_info.operators.symplectic.stabilizer_table","qiskit.quantum_info.operators.symplectic.random.random_pauli_table","qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table"),
 "PauliTable and StabilizerTable -> PauliList (per note); random_pauli_table -> random_pauli_list (per note). random_stabilizer_table was removed in 0.45 and the note names random_pauli_list as its replacement.",
 "The note only names PauliList/random_pauli_list as replacement; semantic parity (e.g. stabilizer tables) not confirmed.")

add("Pauli constructor lost the separate x/z array arguments and the label keyword in 0.45 (signature at 0.25.0: __init__(data, x=None, *, z=None, label=None); at 1.0.2: __init__(data)). Importing from qiskit.quantum_info.operators.pauli was also removed (file absent).",
 [N45+"remove_8070-09b64e3a2aca1c2d.yaml"],"optional_param_removal","call",[T("qiskit.quantum_info.Pauli","__init__"),T("qiskit.quantum_info.operators.symplectic.Pauli","__init__"),T("qiskit.quantum_info.operators.symplectic.pauli.Pauli","__init__")],
 "Pauli(z=z, x=x) / Pauli(z, x) -> Pauli((z, x[, phase])); Pauli(label='XYZ') -> Pauli('XYZ').")
add("Import path qiskit.quantum_info.operators.pauli was removed in 0.45 (file absent at 1.0.2).",
 [N45+"remove_8070-09b64e3a2aca1c2d.yaml"],"alias_removal","import",mods("qiskit.quantum_info.operators.pauli"),
 "from qiskit.quantum_info.operators.pauli import Pauli -> from qiskit.quantum_info import Pauli.")

add("Transpiler pass classes removed: Unroller (1.0, file absent), CXDirection and CheckCXDirection (0.45), NoiseAdaptiveLayout and layout_method 'noise_adaptive', CrosstalkAdaptiveSchedule, BIPMapping, LinearFunctionsSynthesis (class gone from file at 1.0.2). Also module paths qiskit.transpiler.passes.scheduling.calibration_creators and .rzx_templates were removed.",
 [N+"remove-deprecated-unroller-4693330708c681e0.yaml",N45+"removed_deprecated_0.21-6c93f7bbc50ae40e.yaml",N+"remove-old-noise-passes-7e157023a04f5f16.yaml",N45+"remove-deprecated-bip-mapper-e1206c8f905502dd.yaml",N+"rollup-removals-ce8326ea90c0ad99.yaml"],"class_removal","reference",
 [T(p+n) for p in ["qiskit.transpiler.passes.","qiskit.transpiler.passes.basis.","qiskit.transpiler.passes.basis.unroller."][:1] for n in ["Unroller","CXDirection","CheckCXDirection","NoiseAdaptiveLayout","CrosstalkAdaptiveSchedule","BIPMapping","LinearFunctionsSynthesis"]]
 +mods("qiskit.transpiler.passes.basis.Unroller","qiskit.transpiler.passes.basis.unroller","qiskit.transpiler.passes.layout.noise_adaptive_layout","qiskit.transpiler.passes.routing.bip_mapping","qiskit.transpiler.passes.optimization.crosstalk_adaptive_schedule","qiskit.transpiler.passes.synthesis.linear_functions_synthesis.LinearFunctionsSynthesis","qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates"),
 "Unroller(basis) -> PassManager([UnrollCustomDefinitions(std_eqlib, basis), BasisTranslator(std_eqlib, basis)]) with std_eqlib = StandardEquivalenceLibrary. CXDirection -> GateDirection; CheckCXDirection -> CheckGateDirection. NoiseAdaptiveLayout -> VF2Layout/VF2PostLayout. LinearFunctionsSynthesis -> HighLevelSynthesis. BIPMapping -> external package qiskit-bip-mapper. calibration_creators/rzx_templates: import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, rzx_templates from qiskit.transpiler.passes. CrosstalkAdaptiveSchedule: no replacement.")

add("RZXCalibrationBuilder lost its qubit_channel_mapping argument in 0.45 (present in 0.25.0 __init__ with deprecate_arg, absent at 1.0.2).",
 [N45+"remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml"],"optional_param_removal","call",[T("qiskit.transpiler.passes.RZXCalibrationBuilder","__init__"),T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder","__init__")],
 "Drop the qubit_channel_mapping argument; RZXCalibrationBuilder(backend) style (no replacement named in the note).")

add("PassManager.append/replace lost max_iteration and the **flow_controller_conditions keyword sugar (condition=, do_while=) in 1.0; signature at 1.0.2 is append(passes: Task | list[Task]) and replace(index, passes).",
 [N+"upgrade-pass-manager-98aa64edde67b5bb.yaml"],"optional_param_removal","call",
 [T(c,m) for c in ["qiskit.transpiler.PassManager","qiskit.transpiler.passmanager.PassManager","qiskit.transpiler.StagedPassManager","qiskit.transpiler.passmanager.StagedPassManager"] for m in ["append","replace"]],
 "Before: pm.append(my_pass, condition=cond, do_while=dw) -> After: from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond)). max_iteration: no replacement argument.")

add("PassManager.passes() and StagedPassManager.passes() were removed in 1.0 (def present at 0.25.0, absent in 1.0.2 passmanager.py).",
 [N+"upgrade-pass-manager-98aa64edde67b5bb.yaml"],"method_removal","reference",
 [T(c,"passes") for c in ["qiskit.transpiler.PassManager","qiskit.transpiler.passmanager.PassManager","qiskit.transpiler.StagedPassManager","qiskit.transpiler.passmanager.StagedPassManager"]],
 "Before: pm.passes() -> After: pm.to_flow_controller().tasks (linearized tuple of tasks; different shape than the old list of dicts).")

add("Flow-controller / running-pass-manager legacy classes removed in 1.0: qiskit.passmanager.flow_controllers.FlowController, qiskit.transpiler.fencedobjs (FencedObject, FencedPropertySet, FencedDAGCircuit), qiskit.transpiler.runningpassmanager (RunningPassManager); append() removed from ConditionalController, DoWhileController, FlowControllerLinear. In 0.45 controllers also stopped being iterable.",
 [N+"upgrade-pass-manager-98aa64edde67b5bb.yaml",N45+"add-passmanager-module-3ae30cff52cb83f1.yaml"],"class_removal","reference",
 mods("qiskit.passmanager.flow_controllers.FlowController","qiskit.transpiler.fencedobjs","qiskit.transpiler.runningpassmanager","qiskit.transpiler.runningpassmanager.RunningPassManager")+
 [T(c,"append") for c in ["qiskit.passmanager.ConditionalController","qiskit.passmanager.DoWhileController","qiskit.passmanager.FlowControllerLinear","qiskit.passmanager.flow_controllers.ConditionalController","qiskit.passmanager.flow_controllers.DoWhileController","qiskit.passmanager.flow_controllers.FlowControllerLinear"]],
 "Pass the tasks to the controller constructor (frozen pipeline); use qiskit.passmanager.BaseController / FlowControllerLinear in place of RunningPassManager; no replacement for Fenced* objects.",
 "Controller classes did not exist under qiskit.passmanager at 0.25.0 (they lived in qiskit.transpiler.runningpassmanager); the append-removal targets apply to client code written against the 0.45/0.46 layout.")

add("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit was removed in 1.0 (replaced by get_vf2_limits, present at both tags).",
 [N+"deprecation-passmanager-0.25-95eb9b45b517370a.yaml"],"method_removal","reference",mods("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
 "Before: get_vf2_call_limit(level, ...) -> After: get_vf2_limits(level, ...) (see its signature; returns an object with call/max trials limits).",
 "Return shape of get_vf2_limits vs get_vf2_call_limit was not compared.")

add("Target.aquire_alignment (misspelt) removed in 1.0; Target.acquire_alignment exists at both tags.",
 [N+"deprecate_aquire_alignment-28f64480ed838328.yaml"],"method_removal","reference",[T("qiskit.transpiler.Target","aquire_alignment"),T("qiskit.transpiler.target.Target","aquire_alignment")],
 "target.aquire_alignment -> target.acquire_alignment.")

add("Clifford.__getitem__/__setitem__ removed in 1.0 (deprecated 0.44); indexing a Clifford no longer works.",
 [N+"deprecate_clifford_indexing-5e3500301a696bdc.yaml"],"method_removal","reference",[T("qiskit.quantum_info.Clifford","__getitem__"),T("qiskit.quantum_info.Clifford","__setitem__"),T("qiskit.quantum_info.operators.symplectic.clifford.Clifford","__getitem__"),T("qiskit.quantum_info.operators.symplectic.clifford.Clifford","__setitem__")],
 "Before: cliff[i] -> After: cliff.tableau[i] (index or iterate the tableau attribute).")

add("Bit.register and Bit.index properties removed in 1.0 (properties present at 0.25.0 in qiskit/circuit/bit.py, absent at 1.0.2).",
 [N+"fixes_10744-83e5f33f5db74a22.yaml"],"field_removal","read",
 [T(c,m) for c in ["qiskit.circuit.Qubit","qiskit.circuit.Clbit","qiskit.circuit.bit.Bit","qiskit.circuit.quantumregister.Qubit","qiskit.circuit.classicalregister.Clbit","qiskit.circuit.AncillaQubit"] for m in ["register","index"]],
 "Before: qubit.index / qubit.register -> After: info = qc.find_bit(qubit); info.index, info.registers (list of (register, index)).")

add("IntegerComparator.num_ancilla_qubits and PolynomialPauliRotations.num_ancilla_qubits properties were removed (0.45 for the latter, 1.0 for the former); the replacement attribute is num_ancillas (note for IntegerComparator names num_ancilla in prose).",
 [N+"5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml",N45+"num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml"],"field_removal","read",
 [T("qiskit.circuit.library.IntegerComparator","num_ancilla_qubits"),T("qiskit.circuit.library.PolynomialPauliRotations","num_ancilla_qubits")],
 "obj.num_ancilla_qubits -> obj.num_ancillas (QuantumCircuit.num_ancillas).",
 "The IntegerComparator note spells the replacement 'num_ancilla' while the PolynomialPauliRotations note says num_ancillas; num_ancillas is the QuantumCircuit property.")

add("ScheduleBlock.scoped_parameters() and search_parameters() were removed in 1.0.",
 [N+"remove-pulse-scoped-parameters-fa897399900f2ef2.yaml","https://github.com/Qiskit/qiskit/issues/11654"],"method_removal","reference",
 [T(c,m) for c in ["qiskit.pulse.ScheduleBlock","qiskit.pulse.schedule.ScheduleBlock"] for m in ["scoped_parameters","search_parameters"]],
 "Use ScheduleBlock.parameters, and iterate ScheduleBlock.references comparing to subreference Schedule.parameters to find scope.")

add("Pulse builder functions call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings were removed in 1.0, as were the default_transpiler_settings and default_circuit_scheduler_settings arguments of pulse.build; calling circuits/gates in a pulse context no longer works.",
 [N+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],"method_removal","reference",
 [T("qiskit.pulse.builder."+n) for n in ["call_gate","cx","u1","u2","u3","x","active_transpiler_settings","active_circuit_scheduler_settings","transpiler_settings","circuit_scheduler_settings"]]+[T("qiskit.pulse."+n) for n in ["call_gate","cx","u1","u2","u3","x","active_transpiler_settings","active_circuit_scheduler_settings","transpiler_settings","circuit_scheduler_settings"]],
 "Build the schedule from the backend: sched = backend.defaults().instruction_schedule_map.get('x', (0,)) (BackendV1) or backend.target['x'][(0,)].calibration (BackendV2) and pulse.call(sched).")
add("pulse.build() lost default_transpiler_settings and default_circuit_scheduler_settings keyword arguments in 1.0.",
 [N+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],"optional_param_removal","call",mods("qiskit.pulse.build","qiskit.pulse.builder.build"),
 "Drop the two keyword arguments; no replacement.")

add("Removed pulse classes/modules in 1.0: qiskit.pulse.instructions.Call, ParametricPulse (and all subclasses: the parametric_pulses module), the discrete pulse library qiskit.pulse.library.discrete, Qobj converter public methods (convert_acquire, convert_play, convert_delay, bind_pulse, convert_parametric, ... on InstructionToQobjConverter/QobjToInstructionConverter), alignment .to_dict methods (0.45), and qiskit.visualization.pulse classes.",
 [N+"deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml",N+"remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml",N+"remove-discrete-pulse-library-d7aa098a528161df.yaml",N+"remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml",N+"remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml",N45+"removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],"class_removal","reference",
 mods("qiskit.pulse.instructions.Call","qiskit.pulse.instructions.call","qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses","qiskit.pulse.library.discrete","qiskit.visualization.pulse"),
 "ParametricPulse and subclasses -> SymbolicPulse (Gaussian, Drag, etc. are SymbolicPulse subclasses at 1.0.2); discrete pulses -> their SymbolicPulse counterparts (see 0.46 release notes); visualization.pulse -> qiskit.visualization.pulse_drawer; pulse Call: no alternative.",
 "Exact discrete->symbolic mapping is in the 0.46 notes that were not itemised here.")
add("InstructionToQobjConverter and QobjToInstructionConverter public convert_* / bind_pulse methods were removed in 1.0; use the instance as a callable.",
 [N+"remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml"],"method_removal","reference",
 [T(c,m) for c in ["qiskit.qobj.converters.InstructionToQobjConverter","qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter"] for m in ["convert_acquire","convert_bundled_acquires","convert_set_frequency","convert_shift_frequency","convert_set_phase","convert_shift_phase","convert_delay","convert_play","convert_snapshot"]]+
 [T(c,m) for c in ["qiskit.qobj.converters.QobjToInstructionConverter","qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"] for m in ["convert_acquire","convert_set_phase","convert_shift_phase","convert_set_frequency","convert_shift_frequency","convert_delay","bind_pulse","convert_parametric","convert_snapshot"]],
 "Before: conv.convert_play(shift, instruction) -> After: conv(shift, instruction) (single call entry point).")

add("scheduler utils: qiskit.scheduler.utils (format_meas_map, measure, measure_all) removed in 0.45; moved to qiskit.pulse.utils.format_meas_map, qiskit.pulse.macros.measure/measure_all.",
 [N45+"remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml",N45+"remove_depreciated_0.15_code-ee5c7d343e310888.yaml"],"alias_removal","reference",mods("qiskit.scheduler.utils"),
 "from qiskit.scheduler.utils import measure -> from qiskit.pulse.macros import measure; format_meas_map -> from qiskit.pulse.utils import format_meas_map.")

add("qiskit.visualization removals in 0.45/1.0: module qiskit.visualization.qcstyle, state_visualization.num_to_latex_ket and numbers_to_latex_terms, the 'rho' keyword of plot_state_hinton/plot_bloch_multivector/plot_state_city/plot_state_paulivec/plot_state_qsphere (replaced by state; confirmed removed from plot_state_city signature), QCircuitImage/MatplotlibDrawer args qregs/cregs/layout/global_phase.",
 [N+"iqp-default-1.0-d9335e866ac8fdbc.yaml",N+"fix_11143-d32a262538873a9d.yaml",N45+"remove_depreciated_0.15_code-ee5c7d343e310888.yaml",N45+"removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],"alias_removal","reference",
 mods("qiskit.visualization.qcstyle","qiskit.visualization.state_visualization.num_to_latex_ket","qiskit.visualization.state_visualization.numbers_to_latex_terms"),
 "from qiskit.visualization.qcstyle import X -> from qiskit.visualization.circuit.qcstyle import X. num_to_latex_ket/numbers_to_latex_terms: use sympy nsimplify/latex.")
add("The 'rho' keyword was removed from plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec and plot_state_qsphere in 0.45.",
 [N45+"remove_depreciated_0.15_code-ee5c7d343e310888.yaml"],"optional_param_removal","call",
 [T(p+n) for p in ["qiskit.visualization.","qiskit.visualization.state_visualization."] for n in ["plot_state_hinton","plot_bloch_multivector","plot_state_city","plot_state_paulivec","plot_state_qsphere"]],
 "plot_state_city(rho=x) -> plot_state_city(state=x) (or positional).",filters={"keywords":["rho"]})
add("plot_histogram no longer accepts QuasiDistribution/ProbDistribution/dict distributions as 'data' in 1.0 (counts only).",
 [N+"remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"],None,"call",[T("qiskit.visualization.plot_histogram"),T("qiskit.visualization.counts_visualization.plot_histogram")],
 "Before: plot_histogram(quasi_dist) -> After: from qiskit.visualization import plot_distribution; plot_distribution(quasi_dist).",
 "Whether the argument is a distribution object cannot be determined from the call; review each call.")
add("QCircuitImage.__init__ lost the qregs, cregs, layout, global_phase arguments in 0.45 (qregs=None present at 0.25.0 latex.py, absent at 1.0.2).",
 [N45+"removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],"optional_param_removal","call",[T("qiskit.visualization.circuit.latex.QCircuitImage","__init__")],
 "Drop those arguments; they are inferred from the circuit.")
add("The default matplotlib circuit-drawer style changed to 'iqp' in 1.0 (0.46 emitted a FutureWarning); the old default is style='clifford'. Affects circuit.draw('mpl') / circuit_drawer(output='mpl') calls that omit style. (note: iqp-default-1.0)",
 [N+"iqp-default-1.0-d9335e866ac8fdbc.yaml",N45+"change-mpl-default-55c19d84713f276c.yaml"],"default_value_change","call",
 [T(c,"draw") for c in QC]+[T("qiskit.visualization.circuit_drawer"),T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")],
 "To keep old look: circuit.draw('mpl', style='clifford').")

add("Style key link_interval_dt of QiskitTimelineStyle was removed in 1.0 in favour of link_interval_percent (the _deprecated_keys mapping exists at 0.25.0, absent at 1.0.2).",
 [N+"rollup-removals-ce8326ea90c0ad99.yaml"],None,"environment",None,
 "Use the key link_interval_percent in timeline style dicts.","A dict-key/config name; no code pattern can be generated reliably.")

add("qiskit.circuit.qpy_serialization module was removed in 1.0.",
 [N+"rollup-removals-ce8326ea90c0ad99.yaml"],"alias_removal","reference",mods("qiskit.circuit.qpy_serialization"),
 "from qiskit.circuit.qpy_serialization import dump, load -> from qiskit import qpy; qpy.dump / qpy.load.")

add("Importing Int1, Int2, BooleanFunction and classical_function from qiskit.circuit is disabled in 1.0; they must be imported from qiskit.circuit.classicalfunction (requires tweedledum).",
 [N+"remove-cfun-toplevel-5d0d58bed83d57ed.yaml"],"alias_removal","import",[T("qiskit.circuit."+n) for n in ["Int1","Int2","BooleanFunction","classical_function"]],
 "from qiskit.circuit import classical_function -> from qiskit.circuit.classicalfunction import classical_function (pip install tweedledum).")

add("DAGCircuit.apply_operation_back/apply_operation_front no longer accept None for qargs or cargs in 1.0.",
 [N+"remove-dag-none-be220777dc246803.yaml"],None,"call",
 [T(c,m) for c in ["qiskit.dagcircuit.DAGCircuit","qiskit.dagcircuit.dagcircuit.DAGCircuit"] for m in ["apply_operation_back","apply_operation_front"]],
 "Pass () instead of None for empty qargs/cargs.","Cannot be filtered on the argument value; each call needs review.")

add("CouplingMap.subgraph removed in 0.45 (def present at 0.25.0, absent at 1.0.2); use reduce.",
 [N45+"removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],"method_removal","reference",[T("qiskit.transpiler.CouplingMap","subgraph"),T("qiskit.transpiler.coupling.CouplingMap","subgraph")],
 "cmap.subgraph(nodelist) -> cmap.reduce(nodelist) (note names reduce only).")

add("InstructionDurations.get no longer accepts Qubit objects for qubits (ints only) in 0.45; PulseBackendConfiguration.control lost its 'channel' argument (present at 0.25.0, absent at 1.0.2).",
 [N45+"remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],"optional_param_removal","call",
 [T("qiskit.transpiler.InstructionDurations","get"),T("qiskit.transpiler.instruction_durations.InstructionDurations","get"),T("qiskit.providers.models.PulseBackendConfiguration","control"),T("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration","control")],
 "durations.get('x', qubit.index) -> pass an integer index (qc.find_bit(qubit).index); config.control(channel=c) -> config.control(qubits=...).")

add("qiskit.qobj.Qobj class removed in 0.45 (class Qobj(QasmQobj) at 0.25.0, absent at 1.0.2).",
 [N45+"remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"],"class_removal","reference",[T("qiskit.qobj.Qobj")],
 "Qobj -> QasmQobj or PulseQobj.")

add("pauli_basis(num_qubits, weight, pauli_list=None): the pauli_list argument removed in 0.45.",
 [N45+"remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],"optional_param_removal","call",[T("qiskit.quantum_info.pauli_basis"),T("qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis")],
 "Drop pauli_list.",filters=None)

add("Removed deprecated arguments/behaviour: qpy.dump 'circuits' keyword was dropped earlier (programs is the name); SuzukiTrotter odd order now raises (0.45).",
 [N45+"removed_deprecated_0.21-6c93f7bbc50ae40e.yaml",N45+"removed_deprecation_0.20-17b0ea6a3980eb4f.yaml"],None,"environment",None,
 "Use even order for SuzukiTrotter; pass programs= to qpy.dump.",
 "qpy.dump(circuits=...) already absent from the 0.25.0 signature (not a break in this range); SuzukiTrotter change is a raise-on-input behaviour not confirmed in source.")

add("convert_to_target defaults changed in 1.0: add_delay False->True and filter_faulty False->True (signature at 0.25.0 vs 1.0.2 in qiskit/providers/backend_compat.py). Calls relying on the defaults produce a different Target.",
 [N+"Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"],"default_value_change","call",[T("qiskit.providers.backend_compat.convert_to_target")],
 "Pass add_delay=False, filter_faulty=False explicitly to keep the old result.")

# the above guarded block intentionally not used; add it properly:
add("generate_preset_pass_manager's default approximation_degree changed from None to 1.0 in 1.0 (signature confirmed at both tags); implicit approximation is disabled for calls that omit it.",
 [N+"preset-pass-manager-approximation-degree-503198b1974adf79.yaml","https://github.com/Qiskit/qiskit/pull/8595"],"default_value_change","call",
 [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")],
 "To keep the previous behaviour pass approximation_degree=None explicitly.",
 filters={"omits":[{"name":"approximation_degree","position":14}]})

add("Estimator.run no longer accepts a PauliList as an observable in 1.0 (init_observable raises QiskitError for PauliList at 1.0.2; not present in 0.25.0).",
 [N+"dep-estimator-paulilist-ef2bb2865b66f012.yaml"],None,"call",[T("qiskit.primitives.Estimator","run"),T("qiskit.primitives.BackendEstimator","run"),T("qiskit.primitives.BaseEstimator","run")],
 "Before: estimator.run(circuit, pauli_list) -> After: estimator.run(circuit, SparsePauliOp(pauli_list)).","Argument type cannot be filtered; each call needs review.")

add("quantum_info.process_fidelity, average_gate_fidelity, gate_error and diamond_norm no longer coerce arbitrary inputs to the expected types in 1.0.",
 [N+"rollup-removals-ce8326ea90c0ad99.yaml"],None,"call",[T("qiskit.quantum_info."+n) for n in ["process_fidelity","average_gate_fidelity","gate_error","diamond_norm"]],
 "Pass Channel/Operator inputs of the marked types directly (convert with Operator(...) / Choi(...) first).","Exact accepted types per function not enumerated.")

SG=["DCXGate","ECRGate","HGate","IGate","iSwapGate","SGate","SdgGate","SwapGate","SXGate","SXdgGate","TGate","TdgGate","XGate","RCCXGate","RC3XGate","YGate","ZGate","CHGate","CSGate","CSdgGate","CSwapGate","CSXGate","CXGate","CCXGate","C3SXGate","C3XGate","C4XGate","CYGate","CZGate"]
tg=[]
for g in SG:
    for m in ["label","duration","unit","condition"]+(["ctrl_state"] if g.startswith("C") and g not in("CSwapGate",) or g=="CSwapGate" else []):
        tg.append(T("qiskit.circuit.library."+g,m))
for g in ["Measure","Reset"]:
    for m in ["label","duration","unit","condition"]:
        tg.append(T("qiskit.circuit."+g,m))
add("Standard-library gates (DCX, ECR, H, I, iSwap, S, Sdg, Swap, SX, SXdg, T, Tdg, X, RCCX, RC3X, Y, Z, CH, CS, CSdg, CSwap, CSX, CX, CCX, C3SX, C3X, C4X, CY, CZ in 0.45; Measure and Reset in 1.0) became immutable singleton instances: setting label/duration/unit/condition (and ctrl_state) after construction raises. XGate is `class XGate(Gate)` at 0.25.0 and `class XGate(SingletonGate)` at 1.0.2. Also type(XGate()) is XGate no longer holds, and instances are shared.",
 [N45+"singletons-83782de8bd062cbc.yaml",N+"singletonize-instructions-78723f68cd0ac03f.yaml"],"base_class_removal","write",tg,
 "Before: g = XGate(); g.label = 'a' -> After: XGate(label='a') (kwarg) or g = XGate().to_mutable(); g.label = 'a'. condition: use g.c_if(...). Use isinstance rather than type(g) is XGate.",
 "Only the write sites are located; code relying on `type(x) is XGate` or instance identity is not locatable by name.")

add("Environment requirements raised in 1.0: symengine is a hard requirement for all platforms and must be >=0.11; rustworkx >=0.14.0; psutil dependency removed (default number of parallel processes may change; set num_processes or QISKIT_NUM_PROCS); macOS >=10.12 for wheels; Rust >=1.70 to build from source; optional extras 'bip-mapper' and 'toqm' removed; graphviz needed for plot_gate_map/plot_coupling_map/plot_error_map/plot_circuit_layout (0.45); the plugin name 'default' reserved for init/layout/optimization/scheduling stage plugins (0.45).",
 [N+"platform-support-f7f693aaf5dec044.yaml",N+"symengine_1-c907ed541eeb9a02.yaml",N+"add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml",N+"psutil-dependancy-removed-bf5366f516d92378.yaml",N+"bump-msrv-f1449061b057cac5.yaml",N45+"remove-toqm-optional-extra-90e974b64ec4a3bd.yaml",N45+"update-gate-map-visualizations-6ea907a0502fdc1a.yaml",N45+"default-reserved-plugin-name-3825c2000a579e38.yaml"],None,"environment",None,
 "Install symengine>=0.11 and rustworkx>=0.14.0; install graphviz when using gate-map plotting; rename plugins called 'default'; install qiskit-toqm / qiskit-bip-mapper directly if needed.")

add("Namespace extension hooks removed in 1.0: external packages can no longer extend the qiskit or qiskit.providers namespaces (qiskit/__init__.py at 0.25.0 used pkgutil.extend_path; absent at 1.0.2). Packages installed as qiskit.* / qiskit.providers.* subpackages (e.g. qiskit.providers.aer, qiskit.providers.ibmq, qiskit.aqua) stop importing.",
 [N+"remove-namespace-hooks-995bdb7515a9fe35.yaml"],None,"environment",None,
 "Switch to standalone namespaces (qiskit_aer, qiskit_ibm_provider, ...).")

add("Behavioural changes that cannot be located by API name (recorded, not locatable): Gate.control() may produce a different ControlledGate.definition (0.45, Unroller no longer used); UnitaryGate single-qubit definition now uses UGate instead of U3Gate; RemoveResetInZeroState disabled in preset pass managers; QasmSimulator of BasicAer gained h/p/u basis gates; QuasiDistribution repr rounds to 15 digits; PrimitiveJob now inherits BasePrimitiveJob instead of JobV1 (isinstance(job, JobV1) fails); QPY emitted format version raised to 11; BackendProperties/PulseDefaults of FakeOpenPulse2Q changed.",
 [N45+"deprecate-unroller-2081d35d6d83e7e9.yaml",N45+"unitary-u-not-u3-0a32c2d968f7890e.yaml",N45+"keep-initial-resets-a5f75cb16c8edb57.yaml",N+"update-primitive-job-f5c9b31f68c3ec3d.yaml",N+"fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml",N+"fix-v2-conversion-with-defective-backend-6d9cebe55b06b797.yaml"],None,"environment",None,
 "Review tests that compare exact gate definitions, transpiled circuits, or JobV1 types.","Not locatable by name; effect depends on client logic.")

json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=1)
print(len(bcs))
