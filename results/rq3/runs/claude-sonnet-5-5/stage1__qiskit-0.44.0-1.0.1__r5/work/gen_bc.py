import json
bcs=[]
N1="releasenotes/notes/1.0/"
N0="releasenotes/notes/0.45/"
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def mods(name,*paths):
    return [T(p+"."+name) for p in paths]
def add(desc,bt,typ,targets,adapt,refs,req="",argf=None,moduleName=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if argf: co["argFilters"]=argf
    if moduleName: co["moduleName"]=moduleName
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":refs,"bc_type":bt,
      "Changed_object":co,"Adaptation_method":adapt,"RequireInfoFlag":bool(req),"RequireInfo":req})

# 0 packaging
add("Qiskit 1.0.0 removes the qiskit-terra/qiskit metapackage split: the core code is now released as the single 'qiskit' distribution. The package cannot be upgraded in place from 0.44.x/qiskit-terra; a new virtual environment is needed, and dependencies on qiskit-terra must become qiskit. Also, importing qiskit raises ImportError when a leftover qiskit/tools directory from an old install is found (unless QISKIT_SUPPRESS_1_0_IMPORT_ERROR=1), see qiskit/__init__.py at 1.0.1.",
    None,"environment",None,
    "Before: requirements list 'qiskit-terra' / 'qiskit==0.44.*'. After: depend on 'qiskit>=1.0' and install into a fresh virtual environment (python -m venv new_env; pip install 'qiskit>=1.0').",
    [N1+"terra-nullius-7ef598626d8118c1.yaml [critical]","qiskit/__init__.py @1.0.1 lines 24-45"])
# 1 environment deps
add("Qiskit 1.0 dependency/requirement changes: rustworkx>=0.14.0 required; symengine>=0.11 is now a hard requirement on all platforms (sympy fallback dropped); psutil dependency removed so the default number of processes of parallel_map/transpile/PassManager.run may change (use num_processes, QISKIT_NUM_PROCS); plot_gate_map/plot_coupling_map/plot_error_map/plot_circuit_layout need graphviz installed (0.45); macOS >= 10.12.",
    None,"environment",None,
    "Install symengine>=0.11 and rustworkx>=0.14; install graphviz if the gate-map plotting functions are used; set num_processes / QISKIT_NUM_PROCS if the process count matters.",
    [N1+"add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml",N1+"platform-support-f7f693aaf5dec044.yaml",N1+"symengine_1-c907ed541eeb9a02.yaml",N1+"psutil-dependancy-removed-bf5366f516d92378.yaml",N0+"update-gate-map-visualizations-6ea907a0502fdc1a.yaml"])
# 2 algorithms
add("The qiskit.algorithms module was removed in 1.0.0 (deprecated in 0.44). Primitive-based algorithms live in the standalone qiskit_algorithms package.",
    None,"reference",[T("qiskit.algorithms")],
    "Before: from qiskit.algorithms import VQE  After: pip install qiskit-algorithms; from qiskit_algorithms import VQE. Algorithms that depended on QuantumInstance/opflow have no direct port (legacy functionality was not migrated).",
    [N1+"remove-qiskit-algorithms-a43541fe24b72208.yaml","git ls-tree 0.25.0 vs 1.0.1: qiskit/algorithms 161 -> 0 files"],
    "Per-algorithm import paths in qiskit_algorithms were taken from the note's statement that primitives-based algorithms migrated unchanged; the external package was not inspected.")
# 3 opflow + quantum instance
add("The qiskit.opflow module and the legacy execution utilities qiskit.utils.QuantumInstance, backend_utils, mitigation, measurement_error_mitigation, quantum_instance and run_circuits were removed in 1.0.0 (deprecated in 0.44). They are replaced by primitives and by quantum_info objects.",
    None,"reference",[T("qiskit.opflow"),T("qiskit.utils.QuantumInstance"),T("qiskit.utils.quantum_instance"),T("qiskit.utils.backend_utils"),T("qiskit.utils.mitigation"),T("qiskit.utils.measurement_error_mitigation"),T("qiskit.utils.run_circuits")],
    "Use primitives (qiskit.primitives.Sampler/Estimator) instead of QuantumInstance; use qiskit.quantum_info (SparsePauliOp, Operator, Statevector) instead of opflow. The official guides are https://qisk.it/opflow_migration and https://qisk.it/qi_migration.",
    [N1+"remove-opflow-qi-utils-3debd943c65b17da.yaml","git ls-tree: qiskit/opflow 72 -> 0 files; qiskit/utils/quantum_instance.py gone"],
    "Concrete Before->After code lives in the two external migration guides, which were not fetched; the fix depends on how opflow/QuantumInstance were used.")
# 4 qiskit.utils removed
add("Utility modules in qiskit.utils were removed in 1.0.0: arithmetic, circuit_utils, entangler_map, name_unnamed_args (no replacement, only used by algorithms/opflow), validation and algorithm_globals (moved to qiskit_algorithms.utils).",
    None,"reference",[T("qiskit.utils.arithmetic"),T("qiskit.utils.circuit_utils"),T("qiskit.utils.entangler_map"),T("qiskit.utils.name_unnamed_args"),T("qiskit.utils.validation"),T("qiskit.utils.algorithm_globals")],
    "Before: from qiskit.utils import algorithm_globals  After: from qiskit_algorithms.utils import algorithm_globals (and qiskit_algorithms.utils.validation for validation helpers).",
    [N1+"remove-algorithm-utils-707648b69af439dc.yaml",N0+"deprecate-algorithm-utils-6cdc5856015a7e65.yaml","git ls-tree: all six files absent at 1.0.1"])
# 5 extensions
add("The qiskit.extensions module was removed in 1.0.0. Its operations (DiagonalGate, HamiltonianGate, Initialize, Isometry, MCGupDiag, UCGate, UCPauliRotGate, UCRXGate/UCRYGate/UCRZGate, UnitaryGate) are in qiskit.circuit.library; SingleQubitUnitary, Snapshot and ExtensionError were removed.",
    None,"reference",[T("qiskit.extensions"),T("qiskit.extensions.ExtensionError"),T("qiskit.extensions.SingleQubitUnitary"),T("qiskit.extensions.Snapshot")],
    "Before: from qiskit.extensions import UnitaryGate  After: from qiskit.circuit.library import UnitaryGate. SingleQubitUnitary -> UnitaryGate. Snapshot -> Qiskit Aer save instructions.",
    [N1+"remove-extensions-ce520ba419c93c58.yaml",N0+"deprecate-extensions-d7ab3fca19962e2e.yaml","git ls-tree: qiskit/extensions 17 -> 0 files"])
# 6 QuantumCircuit methods from extensions
qc=["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
def qcm(names,unc=()):
    return [T(c,n,n in unc) for n in names for c in qc]
add("QuantumCircuit methods snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry and ucrz (added by qiskit.extensions) were removed in 1.0.0.",
    "method_removal","call",qcm(["snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz"],unc=("snapshot","squ","hamiltonian","isometry","ucrx","ucry","ucrz")),
    "Append the instruction explicitly: Before: qc.diagonal(diag, qubits)  After: from qiskit.circuit.library import DiagonalGate; qc.append(DiagonalGate(diag), qubits). Likewise HamiltonianGate, Isometry, UCGate, UCRXGate/UCRYGate/UCRZGate; qc.squ(u, q) -> qc.append(UnitaryGate(u), [q]).",
    [N1+"remove-extensions-ce520ba419c93c58.yaml","git show 0.25.0:qiskit/circuit/quantumcircuit.py vs 1.0.1 (def snapshot/squ/... absent)"],
    "The note only says 'append the appropriate instruction'; exact constructor-argument mapping per method (e.g. isometry's num_ancillas/num_ctrl_qubits, uc's up_to_diagonal) was not read from source.")
add("Duplicate gate methods on QuantumCircuit were removed in 1.0.0 (deprecated 0.45): cnot, toffoli, fredkin, mct, i.",
    "method_removal","call",qcm(["cnot","toffoli","fredkin","mct","i"],unc=("cnot","toffoli","fredkin","mct")),
    "qc.cnot(a,b) -> qc.cx(a,b); qc.toffoli -> qc.ccx; qc.fredkin -> qc.cswap; qc.mct -> qc.mcx; qc.i(q) -> qc.id(q).",
    [N1+"remove-extensions-ce520ba419c93c58.yaml",N0+"deprecate-duplicates-a871f83bbbe1c96f.yaml"])
add("QuantumCircuit.bind_parameters was removed in 1.0.0 (deprecated 0.45).",
    "method_removal","call",qcm(["bind_parameters"],unc=("bind_parameters",)),
    "Before: qc.bind_parameters(values)  After: qc.assign_parameters(values) (drop-in replacement with defaults).",
    [N1+"remove-bind-parameters-13da38072c28a881.yaml",N0+"deprecate-bind-parameters-283c94069e8a9142.yaml"])
# qasm
add("OpenQASM 2 export methods were removed in 1.0.0: QuantumCircuit.qasm(), Instruction.qasm(), QuantumRegister.qasm()/ClassicalRegister.qasm().",
    "method_removal","call",qcm(["qasm"],unc=("qasm",))+[T("qiskit.circuit.Instruction","qasm",True),T("qiskit.circuit.instruction.Instruction","qasm",True),T("qiskit.circuit.QuantumRegister","qasm",True),T("qiskit.circuit.ClassicalRegister","qasm",True)],
    "Before: s = qc.qasm()  After: from qiskit import qasm2; s = qasm2.dumps(qc) (or qasm2.dump(qc, file)). Pygments-colored output: use the standalone openqasm-pygments package.",
    [N1+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml",N1+"deprecate-circuit-qasm-e5bbad027388e3f2.yaml",N1+"rollup-removals-ce8326ea90c0ad99.yaml"])
add("The data attributes QuantumCircuit.header and QuantumCircuit.extension_lib were removed in 1.0.0 (deprecated 0.45).",
    "field_removal","read",[T(c,m,True) for c in qc for m in ("header","extension_lib")],
    "No replacement; these were internal details of the legacy OpenQASM 2 exporter. Remove the usage.",
    [N1+"remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml",N0+"qasm2-new-api-4e1e4803d6a5a175.yaml"])
# tools
add("The qiskit.tools module (jupyter, monitor, visualization, events/progressbar, parallel) was removed in 1.0.0. Only parallel_map survives, as qiskit.utils.parallel_map.",
    None,"reference",[T("qiskit.tools"),T("qiskit.tools.parallel_map"),T("qiskit.tools.visualization")],
    "Before: from qiskit.tools import parallel_map  After: from qiskit.utils import parallel_map. Before: from qiskit.tools.visualization import plot_histogram  After: from qiskit.visualization import plot_histogram. qiskit.tools.jupyter/monitor/events have no replacement in qiskit (qiskit_ibm_provider.jupyter covers part).",
    [N1+"remove-tools-2d13fc5ec1f45336.yaml",N1+"remove-ibmq-4bb57a04991da9af.yaml","git ls-tree: qiskit/tools 21 -> 0 files; qiskit.utils.parallel_map exported at 1.0.1"])
add("The qiskit.test module is no longer public and was removed (including qiskit.test.mock).",
    None,"reference",[T("qiskit.test")],
    "No alternative; qiskit.test.mock imports -> qiskit.providers.fake_provider is no longer possible either (see the fake_provider BC).",
    [N1+"remove-qiskit-test-8f3f43ed2a185f2f.yaml","git ls-tree: qiskit/test 56 -> 0 files"])
add("The legacy OpenQASM 2 parser module qiskit.qasm (Qasm class etc.) and qiskit.converters.ast_to_dag were removed in 1.0.0.",
    None,"reference",[T("qiskit.qasm"),T("qiskit.converters.ast_to_dag"),T("qiskit.tools.jupyter.library.qasm_widget")],
    "Before: dag = ast_to_dag(Qasm(data=s).parse())  After: from qiskit import QuantumCircuit; from qiskit.converters import circuit_to_dag; dag = circuit_to_dag(QuantumCircuit.from_qasm_str(s)) (from_qasm_file for files).",
    [N1+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml","git ls-tree: qiskit/qasm keeps only libs/*.inc data files; qiskit/converters/ast_to_dag.py gone"])
# providers
add("qiskit.providers.basicaer and qiskit.BasicAer were removed in 1.0.0 (deprecated 0.46); replaced by qiskit.providers.basic_provider, Statevector and Operator.",
    None,"reference",[T("qiskit.providers.basicaer"),T("qiskit.BasicAer"),T("qiskit.providers.basicaer.BasicAerProvider"),T("qiskit.providers.basicaer.QasmSimulatorPy"),T("qiskit.providers.basicaer.UnitarySimulatorPy"),T("qiskit.providers.basicaer.StatevectorSimulatorPy")],
    "Before: from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')  After: from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator'). statevector_simulator -> qiskit.quantum_info.Statevector(qc); unitary_simulator -> qiskit.quantum_info.Operator(qc).data. Class map: BasicAerProvider->BasicProvider, BasicAerJob->BasicProviderJob, QasmSimulatorPy->BasicSimulator.",
    [N1+"refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml","git ls-tree: qiskit/providers/basicaer 8 -> 0, basic_provider 0 -> 6 files"])
fp="qiskit.providers.fake_provider"
fake_names="FakeAlmaden FakeAlmadenV2 FakeArmonk FakeArmonkV2 FakeAthens FakeAthensV2 FakeAuckland FakeBelem FakeBelemV2 FakeBoeblingen FakeBoeblingenV2 FakeBogota FakeBogotaV2 FakeBrooklyn FakeBrooklynV2 FakeBurlington FakeBurlingtonV2 FakeCairo FakeCairoV2 FakeCambridge FakeCambridgeAlternativeBasis FakeCambridgeV2 FakeCasablanca FakeCasablancaV2 FakeEssex FakeEssexV2 FakeGeneva FakeGuadalupe FakeGuadalupeV2 FakeHanoi FakeHanoiV2 FakeJakarta FakeJakartaV2 FakeJohannesburg FakeJohannesburgV2 FakeKolkata FakeKolkataV2 FakeLagos FakeLagosV2 FakeLima FakeLimaV2 FakeLondon FakeLondonV2 FakeManhattan FakeManhattanV2 FakeManila FakeManilaV2 FakeMelbourne FakeMelbourneV2 FakeMontreal FakeMontrealV2 FakeMumbai FakeMumbaiV2 FakeNairobi FakeNairobiV2 FakeOslo FakeOurense FakeOurenseV2 FakeParis FakeParisV2 FakePerth FakePoughkeepsie FakePoughkeepsieV2 FakePrague FakeQuito FakeQuitoV2 FakeRochester FakeRochesterV2 FakeRome FakeRomeV2 FakeRueschlikon FakeSantiago FakeSantiagoV2 FakeSherbrooke FakeSingapore FakeSingaporeV2 FakeSydney FakeSydneyV2 FakeTenerife FakeTokyo FakeToronto FakeTorontoV2 FakeValencia FakeValenciaV2 FakeVigo FakeVigoV2 FakeWashington FakeWashingtonV2 FakeYorktown FakeYorktownV2".split()
other_fake=["FakeProvider","FakeProviderForBackendV2","FakeProviderFactory","FakeQasmSimulator","FakeJob","FakeQobj","FakeBackend5QV2","FakeMumbaiFractionalCX","ConfigurableFakeBackend"]
add("Most of qiskit.providers.fake_provider was removed in 1.0.0 (moved to qiskit-ibm-runtime): every named fake backend (FakeVigo, FakeManilaV2, FakeSherbrooke, ...), FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeQasmSimulator, FakeJob, FakeQobj, ConfigurableFakeBackend, FakeBackend5QV2 and the fake_backend_v2 module. Kept: FakeBackend, FakeQasmBackend, FakePulseBackend, FakeOpenPulse2Q/3Q, Fake1Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and the new GenericBackendV2. Pulse jobs are no longer supported in the remaining fake backends. Names are enumerated from fake_provider/backends/__init__.py at 0.25.0.",
    None,"reference",[T(fp+"."+n) for n in fake_names+other_fake]+[T(fp+".backends"),T(fp+".fake_backend_v2"),T(fp+".fake_provider"),T(fp+".utils.configurable_backend")],
    "Before: from qiskit.providers.fake_provider import FakeSherbrooke  After: pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeSherbrooke. FakeBackend5QV2() -> GenericBackendV2(num_qubits=5) (different generated properties).",
    [N1+"remove-fake-provider-and-backends-2fcf5256c772935f.yaml",N1+"remove-configfake-c009f3d28b4fa12b.yaml","git ls-tree: fake_provider 244 -> 35 files; fake_provider/__init__.py at 1.0.1"],
    "Per-backend equivalents in qiskit_ibm_runtime.fake_provider were taken from the note's migration example; the external package was not inspected, and fake backends exposing the same name may differ in data.")
add("qiskit.Aer, qiskit.IBMQ, the qiskit.providers.aer namespace and qiskit.providers.ibmq lazy redirects were removed in 1.0.0; qiskit.__qiskit_version__ was removed too.",
    None,"reference",[T("qiskit.Aer"),T("qiskit.IBMQ"),T("qiskit.providers.aer"),T("qiskit.providers.ibmq"),T("qiskit.__qiskit_version__")],
    "Before: from qiskit import Aer  After: from qiskit_aer import Aer. Before: from qiskit.providers.aer import AerSimulator  After: from qiskit_aer import AerSimulator. qiskit.IBMQ -> qiskit-ibm-provider / qiskit-ibm-runtime. qiskit.__qiskit_version__ -> qiskit.__version__.",
    [N1+"remove-aer-hooks-1144714bbbdd0fe8.yaml",N1+"remove-ibmq-4bb57a04991da9af.yaml",N1+"remove-namespace-hooks-995bdb7515a9fe35.yaml",N1+"__qiskit_version__11305-bcf134513641462b.yaml","qiskit/__init__.py at 0.25.0 (AerWrapper, IBMQWrapper, __qiskit_version__) vs 1.0.1"])
add("qiskit.execute (qiskit.execute_function.execute) was removed in 1.0.0; the module file qiskit/execute_function.py is gone.",
    "method_removal","reference",[T("qiskit.execute"),T("qiskit.execute_function")],
    "Before: job = execute(circuit, backend)  After: from qiskit import transpile; job = backend.run(transpile(circuit, backend)). Alternatively BackendSampler(backend).run(circuit).",
    [N1+"remove-execute-699e9aca1662c174.yaml","git ls-tree: qiskit/execute_function.py absent at 1.0.1"])
# synthesis moves
add("qiskit.transpiler.synthesis (aqc, graysynth, cnot_synth) was removed in 1.0.0.",
    None,"reference",[T("qiskit.transpiler.synthesis"),T("qiskit.transpiler.synthesis.graysynth"),T("qiskit.transpiler.synthesis.cnot_synth")],
    "qiskit.transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc (AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin); graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh.",
    [N1+"remove-transpiler-synthesis-3efbd076905ed141.yaml","git ls-tree: qiskit/transpiler/synthesis 15 -> 0 files"],
    "Argument-level differences between graysynth/cnot_synth and their replacements were not compared.")
qis=["qiskit.quantum_info","qiskit.quantum_info.synthesis"]
add("qiskit.quantum_info.synthesis was removed and OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer and two_qubit_cnot_decompose are no longer importable from qiskit.quantum_info (moved to qiskit.synthesis in 1.0.0). cnot_rxx_decompose, decompose_clifford and decompose_cnotdihedral were removed. TwoQubitBasisDecomposer.__call__ lost its 'target' keyword alias (use 'unitary').",
    "alias_removal","reference",[T(m+"."+n) for m in qis for n in ("OneQubitEulerDecomposer","TwoQubitBasisDecomposer","XXDecomposer","two_qubit_cnot_decompose","cnot_rxx_decompose","decompose_clifford","decompose_cnotdihedral")]+[T("qiskit.quantum_info.synthesis.one_qubit_decompose"),T("qiskit.quantum_info.synthesis.two_qubit_decompose"),T("qiskit.quantum_info.synthesis.xx_decompose")],
    "Before: from qiskit.quantum_info import OneQubitEulerDecomposer  After: from qiskit.synthesis import OneQubitEulerDecomposer (same for TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose). decompose_clifford -> qiskit.synthesis.synth_clifford_full; decompose_cnotdihedral -> qiskit.synthesis.synth_cnotdihedral_full. cnot_rxx_decompose has no replacement.",
    [N1+"remove_qinfo_synthesis-1917c7ccfcc62180.yaml",N1+"deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml",N1+"rollup-removals-ce8326ea90c0ad99.yaml","qiskit/quantum_info/__init__.py at 1.0.1 has no synthesis import"])
# transpiler passes
tp="qiskit.transpiler.passes"
def passentry(name,sub):
    return [T(tp+"."+name),T(tp+"."+sub+"."+name)]
add("The Unroller transpiler pass was removed in 1.0.0 (deprecated 0.45).",
    "class_removal","reference",passentry("Unroller","basis")+[T(tp+".basis.unroller")],
    "Before: Unroller(basis_gates)  After: from qiskit.circuit.library.standard_gates.equivalence_library import StandardEquivalenceLibrary as std_eqlib; PassManager([UnrollCustomDefinitions(std_eqlib, basis_gates), BasisTranslator(std_eqlib, basis_gates)]). The translation_method='unroller' plugin string is also gone (use 'translator').",
    [N1+"remove-deprecated-unroller-4693330708c681e0.yaml",N0+"deprecate-unroller-2081d35d6d83e7e9.yaml"])
add("CXDirection and CheckCXDirection transpiler passes were removed in 0.45.",
    "class_removal","reference",passentry("CXDirection","utils")+passentry("CheckCXDirection","utils"),
    "CXDirection -> GateDirection; CheckCXDirection -> CheckGateDirection (same module qiskit.transpiler.passes).",
    [N0+"removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"])
add("BIPMapping routing pass was removed in 0.45 (plugin package qiskit-bip-mapper).",
    "class_removal","reference",passentry("BIPMapping","routing"),
    "Install qiskit-bip-mapper and use it through the routing_method plugin of transpile().",
    [N0+"remove-deprecated-bip-mapper-e1206c8f905502dd.yaml"],
    "Exact plugin name of qiskit-bip-mapper not read from its repository.")
add("NoiseAdaptiveLayout (and layout_method='noise_adaptive') and CrosstalkAdaptiveSchedule transpiler passes were removed in 1.0.0.",
    "class_removal","reference",passentry("NoiseAdaptiveLayout","layout")+passentry("CrosstalkAdaptiveSchedule","optimization"),
    "NoiseAdaptiveLayout -> VF2Layout / VF2PostLayout. CrosstalkAdaptiveSchedule has no replacement (use Qiskit 0.46.x if needed).",
    [N1+"remove-old-noise-passes-7e157023a04f5f16.yaml"])
add("LinearFunctionsSynthesis pass was removed in 1.0.0.",
    "class_removal","reference",passentry("LinearFunctionsSynthesis","synthesis"),
    "Use HighLevelSynthesis instead.",
    [N1+"rollup-removals-ce8326ea90c0ad99.yaml"])
add("Import paths qiskit.transpiler.passes.scheduling.calibration_creators and qiskit.transpiler.passes.scheduling.rzx_templates were removed in 1.0.0.",
    "alias_removal","reference",[T(tp+".scheduling.calibration_creators"),T(tp+".scheduling.rzx_templates")],
    "Before: from qiskit.transpiler.passes.scheduling.calibration_creators import RZXCalibrationBuilder  After: from qiskit.transpiler.passes import RZXCalibrationBuilder (also RZXCalibrationBuilderNoEcho, rzx_templates).",
    [N1+"rollup-removals-ce8326ea90c0ad99.yaml"])
add("RZXCalibrationBuilder lost its 'qubit_channel_mapping' argument in 0.45.",
    "optional_param_removal","call",[T(tp+".RZXCalibrationBuilder","__init__"),T(tp+".calibration.RZXCalibrationBuilder","__init__"),T(tp+".RZXCalibrationBuilderNoEcho","__init__")],
    "Remove the qubit_channel_mapping argument.",
    [N0+"remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml","rzx_builder.py __init__ signature at 0.25.0 vs 1.0.1"])
add("preset_passmanagers.common.get_vf2_call_limit was removed in 1.0.0.",
    "method_removal","reference",[T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")],
    "Before: get_vf2_call_limit(...)  After: get_vf2_limits(...) (same module).",
    [N1+"deprecation-passmanager-0.25-95eb9b45b517370a.yaml"],
    "get_vf2_limits signature/return shape was not compared with get_vf2_call_limit.")
add("generate_preset_pass_manager's default approximation_degree changed from None to 1.0 (no approximation) in 1.0.0, matching transpile().",
    "default_value_change","call",[T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager")],
    "Calls that relied on the old default now run without approximation; pass approximation_degree explicitly to keep the old behaviour.",
    [N1+"preset-pass-manager-approximation-degree-503198b1974adf79.yaml","signature at 0.25.0 (None) vs 1.0.1 (1.0) in qiskit/transpiler/preset_passmanagers/__init__.py"],
    argf={"omits":[{"name":"approximation_degree","position":14}]})
add("Pass manager API rework in 1.0.0: PassManager.append/replace and StagedPassManager.append/replace no longer accept max_iteration or flow-controller keyword conditions (condition=, do_while=, ...), the passes() method was removed, and FlowController, FencedObject, FencedPropertySet, FencedDAGCircuit and RunningPassManager were removed.",
    "var_keyword_removal","call",[T("qiskit.transpiler.PassManager","append"),T("qiskit.transpiler.passmanager.PassManager","append"),T("qiskit.transpiler.PassManager","replace"),T("qiskit.transpiler.passmanager.PassManager","replace"),T("qiskit.transpiler.StagedPassManager","append"),T("qiskit.transpiler.passmanager.StagedPassManager","append")],
    "Before: pm.append(my_pass, condition=cond, do_while=dw)  After: from qiskit.passmanager import ConditionalController, DoWhileController; pm.append(ConditionalController(DoWhileController(my_pass, do_while=dw), condition=cond)). max_iteration: pass it to the controller / PassManager constructor.",
    [N1+"upgrade-pass-manager-98aa64edde67b5bb.yaml","passmanager.py append signature at 0.25.0 vs 1.0.1"])
add("PassManager.passes() and StagedPassManager.passes() were removed in 1.0.0.",
    "method_removal","call",[T("qiskit.transpiler.PassManager","passes"),T("qiskit.transpiler.passmanager.PassManager","passes"),T("qiskit.transpiler.StagedPassManager","passes"),T("qiskit.transpiler.passmanager.StagedPassManager","passes")],
    "Before: pm.passes()  After: pm.to_flow_controller().tasks (returns a tuple of task instances, not the list-of-dicts format).",
    [N1+"upgrade-pass-manager-98aa64edde67b5bb.yaml","def passes at lines 322/526 at 0.25.0, absent at 1.0.1"])
add("Pass manager helper classes were removed in 1.0.0: FlowController, FencedObject, FencedPropertySet, FencedDAGCircuit, RunningPassManager (modules qiskit.transpiler.runningpassmanager and qiskit.transpiler.fencedobjs); append() of the flow controllers (FlowControllerLinear, DoWhileController, ConditionalController) was removed.",
    "class_removal","reference",[T("qiskit.transpiler.runningpassmanager"),T("qiskit.transpiler.fencedobjs"),T("qiskit.transpiler.runningpassmanager.FlowController"),T("qiskit.transpiler.runningpassmanager.RunningPassManager"),T("qiskit.passmanager.flow_controllers.FlowController"),T("qiskit.passmanager.FlowController")],
    "Build controllers by passing all tasks to the constructor (ConditionalController(tasks, condition=...)); use PassManager.to_flow_controller() to get the task pipeline.",
    [N1+"upgrade-pass-manager-98aa64edde67b5bb.yaml","git ls-tree: runningpassmanager.py and fencedobjs.py absent at 1.0.1"],
    "Old-location flow-controller classes (FlowControllerLinear, DoWhileController, ConditionalController in 0.25.0's runningpassmanager.py) were not enumerated as targets.")
add("Target.aquire_alignment (misspelling) was removed in 1.0.0.",
    "method_removal","call",[T("qiskit.transpiler.Target","aquire_alignment",True),T("qiskit.transpiler.target.Target","aquire_alignment",True)],
    "Before: target.aquire_alignment  After: target.acquire_alignment",
    [N1+"deprecate_aquire_alignment-28f64480ed838328.yaml","target.py def at 0.25.0, absent at 1.0.1"])
add("CouplingMap.subgraph was removed in 0.45.",
    "method_removal","call",[T("qiskit.transpiler.CouplingMap","subgraph",True),T("qiskit.transpiler.coupling.CouplingMap","subgraph",True)],
    "Use CouplingMap.reduce(mapping) instead of subgraph(nodelist).",
    [N0+"removed_deprecation_0.20-17b0ea6a3980eb4f.yaml","coupling.py def subgraph present at 0.25.0, absent at 1.0.1"],
    "The note says reduce() 'can be used in place of' subgraph; the argument/return differences (mapping list vs node list) were not compared.")
add("DAGCircuit.apply_operation_back/apply_operation_front no longer accept None for qargs/cargs (the old code converted None to ()).",
    None,"call",[T("qiskit.dagcircuit.DAGCircuit","apply_operation_back"),T("qiskit.dagcircuit.DAGCircuit","apply_operation_front"),T("qiskit.dagcircuit.dagcircuit.DAGCircuit","apply_operation_back"),T("qiskit.dagcircuit.dagcircuit.DAGCircuit","apply_operation_front")],
    "Before: dag.apply_operation_back(op, None, None)  After: dag.apply_operation_back(op, (), ())",
    [N1+"remove-dag-none-be220777dc246803.yaml",N0+"dag-deprecate-none-args-e6ef868148da275d.yaml","dagcircuit.py at 0.25.0 (line 'qargs = tuple(qargs) if qargs is not None else ()') vs 1.0.1 ('qargs = tuple(qargs)')"])
# circuits
bits=["qiskit.circuit.Bit","qiskit.circuit.bit.Bit","qiskit.circuit.Qubit","qiskit.circuit.Clbit"]
add("Bit.register and Bit.index (also on Qubit/Clbit) were removed in 1.0.0; bits now live only in the context of a QuantumCircuit.",
    "field_removal","read",[T(b,m) for b in bits for m in ("register","index")],
    "Before: qubit.index / qubit.register  After: loc = qc.find_bit(qubit); loc.index; loc.registers (list of (register, index)).",
    [N1+"fixes_10744-83e5f33f5db74a22.yaml","bit.py def register/index at 0.25.0, absent at 1.0.1"],
    "Receivers such as qc.qubits[i].index lose provenance; the member names are generic so uncertain matching is not enabled.")
add("Register.name_format was removed in 1.0.0 (register names are unrestricted).",
    "field_removal","read",[T(r,"name_format") for r in ("qiskit.circuit.Register","qiskit.circuit.register.Register","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister")],
    "Remove the usage; the old pattern was [a-z][a-zA-Z0-9_]*.",
    [N1+"rollup-removals-ce8326ea90c0ad99.yaml"])
add("Setting QuantumCircuit.metadata to None now raises TypeError (deprecated in 0.43).",
    None,"write",[T(c,"metadata") for c in qc],
    "Before: qc.metadata = None  After: qc.metadata = {}",
    [N1+"rollup-removals-ce8326ea90c0ad99.yaml","quantumcircuit.py metadata setter at 0.25.0 (None warns) vs 1.0.1 (TypeError)"])
add("IntegerComparator.num_ancilla_qubits (1.0.0) and PolynomialPauliRotations.num_ancilla_qubits (0.45) were removed.",
    "field_removal","read",[T(c,"num_ancilla_qubits",True) for c in ("qiskit.circuit.library.IntegerComparator","qiskit.circuit.library.arithmetic.IntegerComparator","qiskit.circuit.library.arithmetic.integer_comparator.IntegerComparator","qiskit.circuit.library.PolynomialPauliRotations","qiskit.circuit.library.arithmetic.PolynomialPauliRotations","qiskit.circuit.library.arithmetic.polynomial_pauli_rotations.PolynomialPauliRotations")],
    "Before: c.num_ancilla_qubits  After: c.num_ancillas (IntegerComparator: c.num_ancilla for IntegerComparator per note).",
    [N1+"5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml",N0+"num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml"],
    "The notes name different replacements (IntegerComparator.num_ancilla vs PolynomialPauliRotations.num_ancillas); the IntegerComparator replacement property was not read from source.")
add("Int1, Int2, BooleanExpression and classical_function can no longer be imported from qiskit.circuit (1.0.0); they live in qiskit.circuit.classicalfunction (requires tweedledum).",
    "alias_removal","reference",[T("qiskit.circuit."+n) for n in ("Int1","Int2","BooleanFunction","BooleanExpression","classical_function")],
    "Before: from qiskit.circuit import classical_function, Int1  After: from qiskit.circuit.classicalfunction import classical_function; from qiskit.circuit.classicalfunction.types import Int1.",
    [N1+"remove-cfun-toplevel-5d0d58bed83d57ed.yaml","qiskit/circuit/__init__.py _DEPRECATED_NAMES at 0.25.0, absent at 1.0.1"],
    "The release note names BooleanFunction, while the 0.25.0 source exports BooleanExpression; both are targeted. The submodule path for BooleanExpression/BooleanFunction was not checked.")
add("Standard gates converted to singletons (0.45, completed with Measure/Reset in 1.0.0) are immutable: setting label, condition, duration or unit on them raises; instances are shared and may be reused between circuit operations.",
    None,"write",[T("qiskit.circuit.Instruction",m,True) for m in ("label","duration","unit","condition")]+[T("qiskit.circuit.Gate",m,True) for m in ("label","duration","unit","condition")],
    "Before: gate = XGate(); gate.label = 'x'  After: XGate(label='x') or gate = XGate().to_mutable(); gate.label = 'x'; condition: use gate.c_if(...).",
    [N0+"singletons-83782de8bd062cbc.yaml",N1+"singletonize-instructions-78723f68cd0ac03f.yaml"],
    "Only standard-library singleton gates are affected; the affected gate list (29 gates plus Measure/Reset) was not expanded into per-class targets, so matches need manual review.")
add("Passing a PauliList as the observable to Estimator.run is no longer supported (1.0.0).",
    None,"call",[T("qiskit.primitives.Estimator","run"),T("qiskit.primitives.BaseEstimator","run"),T("qiskit.primitives.BackendEstimator","run")],
    "Before: estimator.run(circuit, pauli_list)  After: estimator.run(circuit, SparsePauliOp(pauli_list))",
    [N1+"dep-estimator-paulilist-ef2bb2865b66f012.yaml"],
    "Not confirmed in source (behaviour in estimator input validation was not diffed); condition depends on the argument type, so no filter.")
add("PrimitiveJob now inherits BasePrimitiveJob instead of JobV1, and PrimitiveJob.submit / wait_for_final_state were removed (1.0.0).",
    "method_removal","call",[T("qiskit.primitives.PrimitiveJob","submit",True),T("qiskit.primitives.PrimitiveJob","wait_for_final_state",True),T("qiskit.primitives.primitive_job.PrimitiveJob","submit",True),T("qiskit.primitives.primitive_job.PrimitiveJob","wait_for_final_state",True)],
    "Remove the calls; jobs are submitted on creation by run().",
    [N1+"update-primitive-job-f5c9b31f68c3ec3d.yaml","primitive_job.py at 0.25.0 (class PrimitiveJob(JobV1), def submit) vs 1.0.1 (BasePrimitiveJob)"])
# pulse
add("The pulse API shrank in 1.0.0: ScheduleBlock.scoped_parameters/search_parameters removed.",
    "method_removal","call",[T("qiskit.pulse.ScheduleBlock","scoped_parameters",True),T("qiskit.pulse.ScheduleBlock","search_parameters",True),T("qiskit.pulse.schedule.ScheduleBlock","scoped_parameters",True),T("qiskit.pulse.schedule.ScheduleBlock","search_parameters",True)],
    "Use ScheduleBlock.parameters and iterate ScheduleBlock.references, comparing with subreference .parameters.",
    [N1+"remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"])
add("qiskit.pulse.instructions.Call was removed in 1.0.0.",
    "class_removal","reference",[T("qiskit.pulse.instructions.Call"),T("qiskit.pulse.Call"),T("qiskit.pulse.instructions.call.Call")],
    "No alternative instruction is provided; use pulse.call(schedule) in a builder context, which builds a reference.",
    [N1+"deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml","qiskit/pulse/instructions/__init__.py"],
    "Whether qiskit.pulse.Call was exported at 0.25.0 was not verified.")
pb="qiskit.pulse.builder"
add("Pulse builder gate/circuit injection functions were removed in 1.0.0: call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings.",
    "method_removal","reference",[T(pb+"."+n) for n in ("call_gate","cx","u1","u2","u3","x","active_transpiler_settings","active_circuit_scheduler_settings","transpiler_settings","circuit_scheduler_settings")]+[T("qiskit.pulse."+n) for n in ("call_gate","cx","u1","u2","u3","x","active_transpiler_settings","active_circuit_scheduler_settings","transpiler_settings","circuit_scheduler_settings")],
    "Build schedules explicitly: transpile and schedule the circuit outside, then pulse.call(sched) inside pulse.build(backend); or fetch calibrations via backend.defaults().instruction_schedule_map.get('x', (0,)) / backend.target['x'][(0,)].calibration.",
    [N1+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"])
add("pulse.builder.build lost the default_transpiler_settings and default_circuit_scheduler_settings arguments in 1.0.0.",
    "optional_param_removal","call",[T(pb+".build"),T("qiskit.pulse.build")],
    "Remove the default_transpiler_settings / default_circuit_scheduler_settings keyword arguments.",
    [N1+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"])
add("ParametricPulse and the discrete pulse library (qiskit.pulse.library.discrete: constant, zero, square, sawtooth, triangle, cos, sin, gaussian, gaussian_deriv, sech, sech_deriv, gaussian_square, drag as functions) were removed in 1.0.0.",
    None,"reference",[T("qiskit.pulse.library.ParametricPulse"),T("qiskit.pulse.library.parametric_pulses"),T("qiskit.pulse.library.discrete")]+[T("qiskit.pulse.library."+n) for n in ("constant","zero","square","sawtooth","triangle","cos","sin","gaussian","gaussian_deriv","sech","sech_deriv","gaussian_square","drag")]+[T("qiskit.pulse."+n) for n in ("constant","zero","square","sawtooth","triangle","cos","sin","gaussian","gaussian_deriv","sech","sech_deriv","gaussian_square","drag")],
    "Use SymbolicPulse subclasses (e.g. qiskit.pulse.library.Gaussian(duration, amp, sigma), Drag, Constant, ...) in place of the lower-case discrete functions and ParametricPulse; consult the 0.46 release notes for the per-function mapping.",
    [N1+"remove-discrete-pulse-library-d7aa098a528161df.yaml",N1+"remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml","pulse/library/__init__.py at 0.25.0 imports from .discrete and .parametric_pulses; absent at 1.0.1"],
    "Per-function mapping to SymbolicPulse classes lives in the 0.46 release notes (not in this repository's range), and lower-case functions return Waveform while SymbolicPulse classes return pulses.")
conv="qiskit.qobj.converters"
mem_i=["convert_acquire","convert_bundled_acquires","convert_set_frequency","convert_shift_frequency","convert_set_phase","convert_shift_phase","convert_delay","convert_play","convert_snapshot"]
mem_q=["convert_acquire","convert_set_phase","convert_shift_phase","convert_set_frequency","convert_shift_frequency","convert_delay","bind_pulse","convert_parametric","convert_snapshot"]
add("Public per-instruction methods of InstructionToQobjConverter and QobjToInstructionConverter were removed in 1.0.0 (replaced by protected methods reached by calling the converter object).",
    "method_removal","call",[T(p+".InstructionToQobjConverter",m) for p in (conv,conv+".pulse_instruction") for m in mem_i]+[T(p+".QobjToInstructionConverter",m) for p in (conv,conv+".pulse_instruction") for m in mem_q],
    "Before: converter.convert_play(shift, play)  After: converter(shift, play) (call the converter object).",
    [N1+"remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml"])
add("qiskit.qobj.Qobj was removed in 0.45.",
    "class_removal","reference",[T("qiskit.qobj.Qobj")],
    "Use qiskit.qobj.QasmQobj or qiskit.qobj.PulseQobj.",
    [N0+"remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml"])
add("PulseBackendConfiguration.control lost its 'channel' argument (0.45); InstructionDurations.get no longer accepts Qubit objects (0.45).",
    "optional_param_removal","call",[T("qiskit.providers.models.PulseBackendConfiguration","control",True),T("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration","control",True),T("qiskit.transpiler.InstructionDurations","get",False),T("qiskit.transpiler.instruction_durations.InstructionDurations","get",False)],
    "backend_config.control(channel=...) -> backend_config.control(qubits=...); durations.get(inst, qubit_obj) -> durations.get(inst, qc.find_bit(qubit_obj).index) (integer indices).",
    [N0+"remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml","backendconfiguration.py and instruction_durations.py at 0.25.0 vs 1.0.1"])
add("qiskit.scheduler.utils was removed in 0.45 (format_meas_map, measure, measure_all moved to qiskit.pulse.utils / qiskit.pulse.macros).",
    "alias_removal","reference",[T("qiskit.scheduler.utils")],
    "format_meas_map -> qiskit.pulse.utils.format_meas_map; measure -> qiskit.pulse.macros.measure; measure_all -> qiskit.pulse.macros.measure_all.",
    [N0+"remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml",N0+"remove_depreciated_0.15_code-ee5c7d343e310888.yaml"])
# quantum_info
add("qiskit.quantum_info.PauliTable, StabilizerTable, random_pauli_table and random_stabilizer_table were removed in 0.45.",
    "class_removal","reference",[T("qiskit.quantum_info.PauliTable"),T("qiskit.quantum_info.StabilizerTable"),T("qiskit.quantum_info.random_pauli_table"),T("qiskit.quantum_info.random.random_stabilizer_table"),T("qiskit.quantum_info.operators.symplectic.pauli_table"),T("qiskit.quantum_info.operators.symplectic.stabilizer_table")],
    "PauliTable -> PauliList; random_pauli_table -> random_pauli_list; random_stabilizer_table -> random_pauli_list (per note).",
    [N0+"remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml",N0+"remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml"],
    "StabilizerTable has no explicit replacement named in the note (it names PauliList for both).")
add("Pauli() lost the separate 'x', 'z' array arguments and the 'label' keyword in 0.45; import from qiskit.quantum_info.operators.pauli was removed.",
    "optional_param_removal","call",[T("qiskit.quantum_info.Pauli","__init__"),T("qiskit.quantum_info.operators.symplectic.Pauli","__init__"),T("qiskit.quantum_info.operators.symplectic.pauli.Pauli","__init__")],
    "Before: Pauli(z, x) / Pauli(label='XYZ')  After: Pauli((z, x[, phase])) / Pauli('XYZ').",
    [N0+"remove_8070-09b64e3a2aca1c2d.yaml","pauli.py __init__ at 0.25.0 (x=None, *, z=None, label=None) vs 1.0.1"])
add("The module qiskit.quantum_info.operators.pauli was removed in 0.45.",
    "alias_removal","reference",[T("qiskit.quantum_info.operators.pauli")],
    "Import from qiskit.quantum_info instead.",
    [N0+"remove_8070-09b64e3a2aca1c2d.yaml"])
add("pauli_basis lost the 'pauli_list' argument in 0.45.",
    "optional_param_removal","call",[T("qiskit.quantum_info.pauli_basis"),T("qiskit.quantum_info.operators.pauli_basis")],
    "Remove the pauli_list argument.",
    [N0+"remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml","pauli_utils.py signature at 0.25.0 vs 1.0.1"],
    argf={"keywords":["pauli_list"]})
add("Clifford.__getitem__/__setitem__ were removed in 1.0.0 (indexing a Clifford).",
    "method_removal","environment",None,
    "Before: cliff[i]  After: cliff.tableau[i]; iterate cliff.tableau.",
    [N1+"deprecate_clifford_indexing-5e3500301a696bdc.yaml","clifford.py def __getitem__/__setitem__ at 0.25.0, absent at 1.0.1"],
    "Not locatable: subscript on an untyped receiver is not expressible as a locator pattern; recorded for manual review.")
add("process_fidelity, average_gate_fidelity, gate_error and diamond_norm no longer coerce arbitrary inputs to their expected types (1.0.0).",
    None,"call",[T("qiskit.quantum_info.process_fidelity"),T("qiskit.quantum_info.average_gate_fidelity"),T("qiskit.quantum_info.gate_error"),T("qiskit.quantum_info.diamond_norm")],
    "Pass arguments already converted to the marked types (e.g. Operator/Choi/SuperOp) instead of raw arrays/circuits.",
    [N1+"rollup-removals-ce8326ea90c0ad99.yaml"],
    "Not diffed in the function bodies; the exact accepted types per argument were not read from source.")
# visualization
add("plot_state_hinton, plot_state_city, plot_state_paulivec, plot_state_qsphere and plot_bloch_multivector lost the deprecated 'rho' keyword argument in 0.45 (use 'state').",
    "optional_param_removal","call",[T(m+"."+n) for m in ("qiskit.visualization","qiskit.visualization.state_visualization") for n in ("plot_state_hinton","plot_state_city","plot_state_paulivec","plot_state_qsphere","plot_bloch_multivector")],
    "Before: plot_state_city(rho=state)  After: plot_state_city(state).",
    [N0+"remove_depreciated_0.15_code-ee5c7d343e310888.yaml","visualization/state_visualization.py signatures at 0.25.0 (rho=None) vs 1.0.1"],
    argf={"keywords":["rho"]})
add("QiskitTimelineStyle key link_interval_dt was renamed link_interval_percent in 1.0.0 (string key, not locatable). The modules/names qiskit.visualization.qcstyle, qiskit.visualization.pulse (and its classes) and the state_visualization helpers num_to_latex_ket / numbers_to_latex_terms were removed in 1.0.0.",
    None,"reference",[T("qiskit.visualization.qcstyle"),T("qiskit.visualization.pulse"),T("qiskit.visualization.state_visualization.num_to_latex_ket"),T("qiskit.visualization.state_visualization.numbers_to_latex_terms")],
    "qcstyle -> qiskit.visualization.circuit.qcstyle; pulse styles/drawers -> qiskit.visualization.pulse_drawer; latex helpers -> sympy nsimplify/latex.",
    [N1+"iqp-default-1.0-d9335e866ac8fdbc.yaml",N1+"remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml",N1+"fix_11143-d32a262538873a9d.yaml","git ls-tree: qiskit/visualization/pulse 4 -> 0, qcstyle.py gone"])
add("The default matplotlib circuit drawer style changed to 'iqp' in 1.0.0 (previously 'iqx'; the old default is 'clifford').",
    "default_value_change","call",[T(c,"draw") for c in qc]+[T("qiskit.visualization.circuit_drawer"),T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer")],
    "To keep the old look: qc.draw('mpl', style='clifford').",
    [N1+"iqp-default-1.0-d9335e866ac8fdbc.yaml",N0+"change-mpl-default-55c19d84713f276c.yaml"],
    "Only output='mpl' (or the configured default) is affected and the style position differs between QuantumCircuit.draw (index 3) and circuit_drawer (index 3 after circuit), so no filter is written.")
add("plot_histogram no longer accepts QuasiDistribution/ProbDistribution objects via 'data' (1.0.0).",
    None,"call",[T("qiskit.visualization.plot_histogram"),T("qiskit.visualization.counts_visualization.plot_histogram")],
    "Use plot_distribution for QuasiDistribution / ProbDistribution inputs.",
    [N1+"remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"],
    "Condition depends on the argument type; no filter written.")
# convert_to_target, qpy, execute args
add("convert_to_target defaults changed in 1.0.0: add_delay and filter_faulty now default to True (were False).",
    "default_value_change","call",[T("qiskit.providers.convert_to_target"),T("qiskit.providers.backend_compat.convert_to_target")],
    "Pass add_delay=False, filter_faulty=False explicitly to keep old behaviour.",
    [N1+"Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml","backend_compat.py signature at 0.25.0 vs 1.0.1"])
add("QPY: the latest format version emitted by qpy.dump is now 11 (was 9 at 0.25.0); and the deprecated 'circuits' keyword of qpy.dump was removed (0.45).",
    "optional_param_removal","call",[T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump")],
    "dump(circuits=...) -> dump(programs=...). To write for older readers pass version=<N> (new parameter).",
    [N1+"fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml",N0+"removed_deprecated_0.21-6c93f7bbc50ae40e.yaml","qpy/common.py QPY_VERSION 9 -> 11; interface.py @deprecate_arg('circuits') removed"],
    argf={"keywords":["circuits"]})
add("qiskit.circuit.qpy_serialization was removed in 1.0.0.",
    "alias_removal","reference",[T("qiskit.circuit.qpy_serialization")],
    "Before: from qiskit.circuit import qpy_serialization  After: from qiskit import qpy",
    [N1+"rollup-removals-ce8326ea90c0ad99.yaml","git ls-tree: qiskit/circuit/qpy_serialization.py absent at 1.0.1"])
add("Pulse transform alignment classes lost to_dict (0.45); pulse transforms.",
    "method_removal","call",[T("qiskit.pulse.transforms.AlignmentKind","to_dict",True),T("qiskit.pulse.transforms.AlignEquispaced","to_dict",True),T("qiskit.pulse.transforms.AlignFunc","to_dict",True)],
    "Remove the to_dict call; no replacement is named in the note.",
    [N0+"removed_deprecated_0.21-6c93f7bbc50ae40e.yaml"],
    "Not confirmed in source (module path qiskit.pulse.transforms.* and to_dict absence were not diffed).")
add("Plugin name 'default' is reserved for the init/layout/optimization/scheduling stages (0.45); passes RemoveResetInZeroState is no longer in the preset pass managers (0.45); QuasiDistribution repr rounds to 15 digits (0.45); the Gate.control definition may differ (0.45); QuantumCircuit limited to 2^32 bits (1.0). Behaviour-only upgrade notes with no locatable API.",
    None,"environment",None,
    "Rename custom stage plugins named 'default'; no code change otherwise.",
    [N0+"default-reserved-plugin-name-3825c2000a579e38.yaml",N0+"keep-initial-resets-a5f75cb16c8edb57.yaml",N0+"decimals_for_sampler-5aaa56642cce23e0.yaml",N1+"bit-interning-35da0aaa76aa7fc5.yaml"],
    "Recorded only; no concrete location pattern.")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=1)
print(len(bcs))
