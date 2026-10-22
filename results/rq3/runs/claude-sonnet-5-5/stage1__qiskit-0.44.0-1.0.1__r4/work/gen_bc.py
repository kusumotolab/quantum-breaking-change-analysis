import json
fake=[l.strip() for l in open('fake_old.txt')]
fake=[f for f in fake if f not in ('FakeBackend','FakeBackendV2')]
BCS=[]
NOTES="releasenotes/notes/1.0/"
def add(desc,refs,typ,targets,adapt,bc_type=None,flag=False,req="",filters=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    BCS.append({"Id":len(BCS),"Reference":refs,"BC_description":desc,"bc_type":bc_type,"Changed_object":co,"Adaptation_method":adapt,"RequireInfo":req,"RequireInfoFlag":flag})
def T(*f): return [{"fqn":x,"member":None} for x in f]
def M(cls_fqns,*members,unc=True):
    return [{"fqn":c,"member":m,"uncertain":unc} for c in cls_fqns for m in members]
QC=["qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit","qiskit.QuantumCircuit"]
G="git diff 0.25.0 1.0.1 (source-confirmed)"

add("qiskit.execute / qiskit.execute_function.execute removed in 1.0 (deprecated 0.46). `qiskit/execute_function.py` exists at 0.25.0 and not at 1.0.1; `from .execute_function import execute` and `execute` in __all__ are gone from qiskit/__init__.py.",
 [NOTES+"remove-execute-699e9aca1662c174.yaml","qiskit/__init__.py","qiskit/execute_function.py"],"reference",
 T("qiskit.execute","qiskit.execute_function"),
 "Before: job = execute(circuit, backend)  After: new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)  (or BackendSampler(backend).run(circuit)).","method_removal")
add("qiskit.BasicAer (global provider instance) and the qiskit.providers.basicaer package removed in 1.0. Replaced by qiskit.providers.basic_provider (BasicProvider, BasicSimulator), Statevector and Operator.",
 [NOTES+"refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml","qiskit/providers/basicaer (absent at 1.0.1)","qiskit/providers/basic_provider (new at 1.0.1)"],"reference",
 T("qiskit.BasicAer","qiskit.providers.basicaer"),
 "Before: BasicAer.get_backend('qasm_simulator')  After: from qiskit.providers.basic_provider import BasicProvider; BasicProvider().get_backend('basic_simulator') (or BasicSimulator()). statevector_simulator -> qiskit.quantum_info.Statevector(qc); unitary_simulator -> qiskit.quantum_info.Operator(qc).data.","class_removal")
add("qiskit.Aer lazy wrapper removed from qiskit/__init__.py and `qiskit.providers.aer` namespace extension removed in 1.0. Pulse jobs no longer supported by fake backends.",
 [NOTES+"remove-aer-hooks-1144714bbbdd0fe8.yaml","qiskit/__init__.py"],"reference",
 T("qiskit.Aer","qiskit.providers.aer"),
 "Before: from qiskit import Aer / from qiskit.providers.aer import AerSimulator  After: from qiskit_aer import Aer / from qiskit_aer import AerSimulator (pip install qiskit-aer).","alias_removal")
add("qiskit.IBMQ alias removed in 1.0 (IBMQWrapper in qiskit/__init__.py at 0.25.0 is gone at 1.0.1); qiskit-ibmq-provider is retired.",
 [NOTES+"remove-ibmq-4bb57a04991da9af.yaml","qiskit/__init__.py"],"reference",T("qiskit.IBMQ","qiskit.providers.ibmq"),
 "Migrate to the qiskit-ibm-provider package (per upstream migration guide linked in the note); the exact replacement depends on how IBMQ was used.","alias_removal",True,
 "The note only points to the qiskit-ibm-provider migration guide notebook; no single Before->After given. Not fetched.")
add("qiskit.__qiskit_version__ removed in 1.0 (deprecated 0.44); only qiskit.__version__ remains.",
 [NOTES+"__qiskit_version__11305-bcf134513641462b.yaml","qiskit/__init__.py"],"reference",T("qiskit.__qiskit_version__"),
 "Before: qiskit.__qiskit_version__  After: qiskit.__version__ (a plain string).","field_removal")
add("qiskit.algorithms package removed in 1.0 (deprecated 0.44); moved to the standalone qiskit-algorithms package (import root qiskit_algorithms).",
 [NOTES+"remove-qiskit-algorithms-a43541fe24b72208.yaml","qiskit/algorithms (absent at 1.0.1)"],"reference",T("qiskit.algorithms"),
 "Before: from qiskit.algorithms import VQE  After: pip install qiskit-algorithms; from qiskit_algorithms import VQE. QuantumInstance-based and opflow algorithms are not in the new package.","class_removal")
add("qiskit.opflow package removed in 1.0 (deprecated 0.44).",
 [NOTES+"remove-opflow-qi-utils-3debd943c65b17da.yaml","qiskit/opflow (absent at 1.0.1)"],"reference",T("qiskit.opflow"),
 "See upstream Opflow Migration Guide (https://qisk.it/opflow_migration); replacement depends on usage (e.g. quantum_info operators, primitives).","class_removal",True,
 "Migration guide is an external URL that was not fetched; no concrete Before->After in the note.")
add("QuantumInstance and legacy execution utility modules removed from qiskit.utils in 1.0: quantum_instance, backend_utils (has_ibmq, has_aer), mitigation, measurement_error_mitigation, run_circuits.",
 [NOTES+"remove-opflow-qi-utils-3debd943c65b17da.yaml","qiskit/utils/__init__.py"],"reference",
 T("qiskit.utils.QuantumInstance","qiskit.utils.quantum_instance","qiskit.utils.backend_utils","qiskit.utils.has_aer","qiskit.utils.has_ibmq","qiskit.utils.mitigation","qiskit.utils.measurement_error_mitigation","qiskit.utils.run_circuits"),
 "Replace QuantumInstance by primitives (Sampler/Estimator); see https://qisk.it/qi_migration.","class_removal",True,
 "Migration depends on how QuantumInstance was used; guide is an external URL, not fetched.")
add("Algorithm-support utilities removed from qiskit.utils in 1.0: arithmetic, circuit_utils (summarize_circuits), entangler_map (get_entangler_map, validate_entangler_map), name_unnamed_args (name_args), validation, algorithm_globals. The latter two were migrated to qiskit_algorithms.utils.",
 [NOTES+"remove-algorithm-utils-707648b69af439dc.yaml","qiskit/utils/__init__.py"],"reference",
 T("qiskit.utils.arithmetic","qiskit.utils.circuit_utils","qiskit.utils.summarize_circuits","qiskit.utils.entangler_map","qiskit.utils.get_entangler_map","qiskit.utils.validate_entangler_map","qiskit.utils.name_unnamed_args","qiskit.utils.name_args","qiskit.utils.validation","qiskit.utils.algorithm_globals"),
 "algorithm_globals / validation: from qiskit_algorithms.utils import algorithm_globals (pip install qiskit-algorithms). Others have no stated replacement.","alias_removal",True,
 "No replacement is stated for arithmetic, circuit_utils, entangler_map, name_unnamed_args.")
ext=["qiskit.extensions"]
add("qiskit.extensions module removed in 1.0. Its operations live in qiskit.circuit.library; SingleQubitUnitary, Snapshot and ExtensionError were removed outright.",
 [NOTES+"remove-extensions-ce520ba419c93c58.yaml","qiskit/extensions (absent at 1.0.1)"],"reference",T("qiskit.extensions"),
 "Before: from qiskit.extensions import UnitaryGate  After: from qiskit.circuit.library import UnitaryGate (same for DiagonalGate, HamiltonianGate, Initialize, Isometry, UCGate, UCPauliRotGate, UCRXGate, UCRYGate, UCRZGate, MCGupDiag). SingleQubitUnitary -> UnitaryGate; Snapshot has no replacement (Aer save instructions).","class_removal")
add("Duplicate QuantumCircuit gate methods removed in 1.0 (deprecated 0.45): cnot, toffoli, fredkin, mct, i.",
 [NOTES+"remove-extensions-ce520ba419c93c58.yaml","qiskit/circuit/quantumcircuit.py"],"call",
 M(QC,"cnot","toffoli","fredkin","mct","i"),
 "qc.cnot -> qc.cx; qc.toffoli -> qc.ccx; qc.fredkin -> qc.cswap; qc.mct -> qc.mcx; qc.i -> qc.id.","method_removal")
add("QuantumCircuit extension methods removed with qiskit.extensions in 1.0: snapshot, squ, diagonal, hamiltonian, isometry, iso, uc, ucrx, ucry, ucrz.",
 [NOTES+"remove-extensions-ce520ba419c93c58.yaml","qiskit/extensions/*"],"call",
 M(QC,"snapshot","squ","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz"),
 "Append the instruction explicitly, e.g. qc.append(DiagonalGate(diag), qubits) with the class from qiskit.circuit.library.","method_removal",True,
 "The note says only 'append the appropriate instruction'; the per-method argument mapping was not checked against the library classes.")
add("QuantumCircuit.bind_parameters removed in 1.0 (deprecated 0.45).",
 [NOTES+"remove-bind-parameters-13da38072c28a881.yaml","qiskit/circuit/quantumcircuit.py"],"call",M(QC,"bind_parameters"),
 "qc.bind_parameters(values) -> qc.assign_parameters(values) (drop-in with defaults).","method_removal")
add("OpenQASM 2 string export methods removed in 1.0: QuantumCircuit.qasm, Instruction.qasm, QuantumRegister.qasm, ClassicalRegister.qasm (BlueprintCircuit.qasm too).",
 [NOTES+"deprecate-circuit-qasm-e5bbad027388e3f2.yaml",NOTES+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml",NOTES+"rollup-removals-ce8326ea90c0ad99.yaml"],"call",
 M(QC+["qiskit.circuit.Instruction","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister"],"qasm"),
 "Before: qc.qasm()  After: from qiskit.qasm2 import dumps; dumps(qc) (or qasm2.dump(qc, file)). No replacement for single instructions or registers.","method_removal")
add("QuantumCircuit.header and QuantumCircuit.extension_lib attributes removed in 1.0 (deprecated 0.45).",
 [NOTES+"remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"],"read",M(QC,"header","extension_lib"),
 "No replacement; internal details of the former OpenQASM 2 exporter.","field_removal")
add("qiskit.tools removed in 1.0 (jupyter, monitor, visualization, events, progressbar). Only parallel_map survives, as qiskit.utils.parallel_map.",
 [NOTES+"remove-tools-2d13fc5ec1f45336.yaml",NOTES+"remove-ibmq-4bb57a04991da9af.yaml"],"reference",T("qiskit.tools"),
 "from qiskit.tools import parallel_map -> from qiskit.utils import parallel_map; from qiskit.tools.visualization import X -> from qiskit.visualization import X; jupyter/monitor/events have no in-tree replacement.","alias_removal")
add("qiskit.test no longer a public module (and qiskit.test.mock import path removed).",
 [NOTES+"remove-qiskit-test-8f3f43ed2a185f2f.yaml","qiskit/test (absent at 1.0.1)"],"reference",T("qiskit.test"),
 "No replacement; for qiskit.test.mock imports use qiskit.providers.fake_provider (or qiskit_ibm_runtime.fake_provider). Include needed test helpers in your own harness.","class_removal")
add("qiskit.providers.fake_provider: FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeQasmSimulator, FakeJob, FakeQobj, FakeBackendV2 / FakeBackend5QV2 / FakeBackendSimple / FakeBackendV2LegacyQubitProps, ConfigurableFakeBackend and all 90 named fake backends (exported by the old `backends` package) are removed from the package namespace in 1.0.",
 [NOTES+"remove-fake-provider-and-backends-2fcf5256c772935f.yaml",NOTES+"remove-configfake-c009f3d28b4fa12b.yaml","qiskit/providers/fake_provider/__init__.py","qiskit/providers/fake_provider/backends/__init__.py"],"reference",
 T(*["qiskit.providers.fake_provider."+n for n in ["FakeProvider","FakeProviderForBackendV2","FakeProviderFactory","FakeQasmSimulator","FakeJob","FakeQobj","FakeBackendV2","FakeBackend5QV2","FakeBackendSimple","FakeBackendV2LegacyQubitProps","FakeMumbaiFractionalCX","ConfigurableFakeBackend","backends","fake_backend_v2","fake_provider","utils"]]+["qiskit.providers.fake_provider."+n for n in fake]),
 "Before: from qiskit.providers.fake_provider import FakeSherbrooke  After: pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeSherbrooke. FakeBackend5QV2() -> GenericBackendV2(num_qubits=5) (different results).","alias_removal")
add("Legacy OpenQASM 2 parser package qiskit.qasm and qiskit.converters.ast_to_dag removed in 1.0.",
 [NOTES+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml","qiskit/qasm has no __init__.py at 1.0.1"],"reference",
 T("qiskit.qasm","qiskit.converters.ast_to_dag"),
 "Before: from qiskit.qasm import Qasm  After: qiskit.qasm2.load/loads, or QuantumCircuit.from_qasm_file/from_qasm_str; ast_to_dag(ast) -> circuit_to_dag(QuantumCircuit.from_qasm_str(s)).","class_removal")
add("qiskit.transpiler.synthesis removed in 1.0 (aqc, graysynth, cnot_synth moved).",
 [NOTES+"remove-transpiler-synthesis-3efbd076905ed141.yaml"],"reference",T("qiskit.transpiler.synthesis"),
 "qiskit.transpiler.synthesis.aqc -> qiskit.synthesis.unitary.aqc; AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin; graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh.","alias_removal")
add("qiskit.quantum_info.synthesis removed in 1.0; OneQubitEulerDecomposer, TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose, decompose_clifford, decompose_cnotdihedral, cnot_rxx_decompose no longer exported from qiskit.quantum_info.",
 [NOTES+"remove_qinfo_synthesis-1917c7ccfcc62180.yaml",NOTES+"deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml","qiskit/quantum_info/__init__.py"],"reference",
 T("qiskit.quantum_info.synthesis","qiskit.quantum_info.OneQubitEulerDecomposer","qiskit.quantum_info.TwoQubitBasisDecomposer","qiskit.quantum_info.XXDecomposer","qiskit.quantum_info.two_qubit_cnot_decompose","qiskit.quantum_info.decompose_clifford","qiskit.quantum_info.decompose_cnotdihedral"),
 "Import from qiskit.synthesis (OneQubitEulerDecomposer in qiskit.synthesis.one_qubit; TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose in qiskit.synthesis.two_qubits); decompose_clifford -> synth_clifford_full; decompose_cnotdihedral -> synth_cnotdihedral_full; cnot_rxx_decompose has no replacement.","alias_removal")
P="qiskit.transpiler.passes."
add("Transpiler passes removed in 1.0: Unroller, NoiseAdaptiveLayout (and the 'noise_adaptive' layout_method), CrosstalkAdaptiveSchedule, LinearFunctionsSynthesis, CXDirection, CheckCXDirection, BIPMapping.",
 [NOTES+"remove-deprecated-unroller-4693330708c681e0.yaml",NOTES+"remove-old-noise-passes-7e157023a04f5f16.yaml",NOTES+"rollup-removals-ce8326ea90c0ad99.yaml","releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml","releasenotes/notes/0.45/remove-deprecated-bip-mapper-e1206c8f905502dd.yaml"],"reference",
 T(*[P+n for n in ["Unroller","NoiseAdaptiveLayout","CrosstalkAdaptiveSchedule","LinearFunctionsSynthesis","CXDirection","CheckCXDirection","BIPMapping","basis.unroller","layout.noise_adaptive_layout","optimization.crosstalk_adaptive_schedule","utils.cx_direction","utils.check_cx_direction","routing.bip_mapping"]]),
 "Unroller(basis) -> PassManager([UnrollCustomDefinitions(std_eqlib, basis), BasisTranslator(std_eqlib, basis)]); CXDirection/CheckCXDirection -> GateDirection/CheckGateDirection; LinearFunctionsSynthesis -> HighLevelSynthesis; NoiseAdaptiveLayout -> VF2Layout/VF2PostLayout; BIPMapping -> qiskit-bip-mapper plugin; CrosstalkAdaptiveSchedule has no replacement.","class_removal",True,
 "GateDirection/CheckGateDirection argument compatibility was not checked against CXDirection signatures.")
add("Import paths removed in 1.0: qiskit.transpiler.passes.scheduling.calibration_creators, qiskit.transpiler.passes.scheduling.rzx_templates, qiskit.circuit.qpy_serialization, qiskit.visualization.qcstyle, qiskit.scheduler.utils, qiskit.quantum_info.operators.pauli, qiskit.visualization.pulse legacy classes.",
 [NOTES+"rollup-removals-ce8326ea90c0ad99.yaml",NOTES+"iqp-default-1.0-d9335e866ac8fdbc.yaml","releasenotes/notes/0.45/remove_8070-09b64e3a2aca1c2d.yaml","releasenotes/notes/0.45/remove_0.15_qiskit_scheduler_utils-fab5ec8a7ceddb56.yaml"],"reference",
 T("qiskit.transpiler.passes.scheduling.calibration_creators","qiskit.transpiler.passes.scheduling.rzx_templates","qiskit.circuit.qpy_serialization","qiskit.visualization.qcstyle","qiskit.scheduler.utils","qiskit.quantum_info.operators.pauli","qiskit.visualization.pulse.matplotlib","qiskit.visualization.pulse.interpolation","qiskit.visualization.pulse.qcstyle"),
 "calibration_creators -> `from qiskit.transpiler.passes import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho`; rzx_templates -> `from qiskit.transpiler.passes import rzx_templates`; qpy_serialization -> qiskit.qpy; qcstyle -> qiskit.visualization.circuit.qcstyle; scheduler.utils.{format_meas_map,measure,measure_all} -> qiskit.pulse.utils.format_meas_map / qiskit.pulse.macros.measure / measure_all; operators.pauli -> qiskit.quantum_info; qiskit.visualization.pulse.* -> qiskit.visualization.pulse_drawer.","alias_removal")
add("Clifford.__getitem__/__setitem__ removed in 1.0 (deprecated 0.44): indexing a Clifford object fails.",
 [NOTES+"deprecate_clifford_indexing-5e3500301a696bdc.yaml","qiskit/quantum_info/operators/symplectic/clifford.py"],"call",
 M(["qiskit.quantum_info.Clifford","qiskit.quantum_info.operators.symplectic.clifford.Clifford"],"__getitem__","__setitem__",unc=False),
 "cliff[i] -> cliff.tableau[i]; iterate over cliff.tableau.","method_removal",True,
 "Subscript syntax (cliff[i]) may not be located by the AST locator; review Clifford objects manually.")
add("Bit.register and Bit.index properties removed in 1.0 (deprecated 0.25).",
 [NOTES+"fixes_10744-83e5f33f5db74a22.yaml","qiskit/circuit/bit.py"],"read",
 M(["qiskit.circuit.Qubit","qiskit.circuit.Clbit","qiskit.circuit.Bit"],"register","index",unc=True),
 "Before: qubit.index / qubit.register  After: qc.find_bit(qubit).index / qc.find_bit(qubit).registers.","field_removal")
add("PassManager.append/replace no longer accept max_iteration or flow-controller keyword conditions (condition=, do_while=); PassManager.passes()/StagedPassManager.passes() removed (1.0).",
 [NOTES+"upgrade-pass-manager-98aa64edde67b5bb.yaml","qiskit/transpiler/passmanager.py"],"call",
 M(["qiskit.transpiler.PassManager","qiskit.transpiler.passmanager.PassManager","qiskit.transpiler.StagedPassManager"],"append","replace","passes",unc=True),
 "pm.append(p, condition=c) -> pm.append(ConditionalController(p, condition=c)) (from qiskit.passmanager import ConditionalController, DoWhileController); pm.passes() -> pm.to_flow_controller().tasks; drop max_iteration argument (set in PassManager(max_iteration=...)).","optional_param_removal")
add("Pass-manager internals removed in 1.0: qiskit.transpiler.runningpassmanager (RunningPassManager, FlowController, FlowControllerLinear, DoWhileController, ConditionalController) and qiskit.transpiler.fencedobjs; flow controllers now live in qiskit.passmanager and no longer have append().",
 [NOTES+"upgrade-pass-manager-98aa64edde67b5bb.yaml","qiskit/passmanager/flow_controllers.py"],"reference",
 T("qiskit.transpiler.runningpassmanager","qiskit.transpiler.fencedobjs","qiskit.transpiler.flow_controllers"),
 "from qiskit.transpiler.runningpassmanager import ConditionalController -> from qiskit.passmanager import ConditionalController (pass all tasks to the constructor).","class_removal",True,
 "qiskit.transpiler.flow_controllers existence at 0.25.0 not separately checked; RunningPassManager has no direct replacement.")
add("Pulse: qiskit.pulse.instructions.Call (also exported as qiskit.pulse.Call) removed in 1.0.",
 [NOTES+"deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml","qiskit/pulse/__init__.py"],"reference",T("qiskit.pulse.Call","qiskit.pulse.instructions.Call","qiskit.pulse.instructions.call"),
 "No replacement instruction; use pulse.call within a pulse builder context.","class_removal")
disc=["constant","zero","square","sawtooth","triangle","cos","sin","gaussian","gaussian_deriv","sech","sech_deriv","gaussian_square","drag"]
add("Pulse library: ParametricPulse and its parametric_pulses module and the discrete pulse library (qiskit.pulse.library.discrete and its lowercase functions) removed in 1.0.",
 [NOTES+"remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml",NOTES+"remove-discrete-pulse-library-d7aa098a528161df.yaml","qiskit/pulse/library/__init__.py"],"reference",
 T("qiskit.pulse.ParametricPulse","qiskit.pulse.library.ParametricPulse","qiskit.pulse.library.parametric_pulses","qiskit.pulse.library.discrete",*["qiskit.pulse.library."+d for d in disc]),
 "ParametricPulse -> SymbolicPulse; discrete functions (e.g. gaussian(...)) -> the SymbolicPulse counterparts (Gaussian(...) etc.); see 0.46 release notes.","alias_removal",True,
 "Per-function mapping and argument differences (e.g. gaussian -> Gaussian.get_waveform()) are in the 0.46 release notes, which are not in this clone's range.")
add("Pulse builder legacy circuit/gate injection removed in 1.0: call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings; build() arguments default_transpiler_settings and default_circuit_scheduler_settings removed.",
 [NOTES+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml","qiskit/pulse/builder.py"],"reference",
 T(*[b+n for b in ("qiskit.pulse.","qiskit.pulse.builder.") for n in ["call_gate","cx","u1","u2","u3","x","active_transpiler_settings","active_circuit_scheduler_settings","transpiler_settings","circuit_scheduler_settings"]]),
 "Build a schedule from circuits with transpile+schedule and call it: `with pulse.build(backend) as s: pulse.call(sched)`; or backend.defaults().instruction_schedule_map.get('x', (0,)).","method_removal")
add("pulse.builder.build default_transpiler_settings / default_circuit_scheduler_settings arguments removed in 1.0.",
 [NOTES+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],"call",T("qiskit.pulse.build","qiskit.pulse.builder.build"),
 "Delete these two keyword arguments.","optional_param_removal",filters={"keywords":["default_transpiler_settings"]},
 req="Filter covers only the first keyword; calls passing only default_circuit_scheduler_settings need a manual look.",flag=True)
add("ScheduleBlock.scoped_parameters and ScheduleBlock.search_parameters removed in 1.0.",
 [NOTES+"remove-pulse-scoped-parameters-fa897399900f2ef2.yaml","qiskit/pulse/schedule.py"],"call",
 M(["qiskit.pulse.ScheduleBlock","qiskit.pulse.schedule.ScheduleBlock"],"scoped_parameters","search_parameters"),
 "Use ScheduleBlock.parameters and iterate ScheduleBlock.references, comparing with sub-schedule .parameters.","method_removal")
conv=["convert_acquire","convert_bundled_acquires","convert_set_frequency","convert_shift_frequency","convert_set_phase","convert_shift_phase","convert_delay","convert_play","convert_snapshot","bind_pulse","convert_parametric"]
add("Public per-instruction methods of InstructionToQobjConverter and QobjToInstructionConverter removed in 1.0 (now protected; call the converter instance).",
 [NOTES+"remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml","qiskit/qobj/converters/pulse_instruction.py"],"call",
 M(["qiskit.qobj.converters.InstructionToQobjConverter","qiskit.qobj.converters.QobjToInstructionConverter","qiskit.qobj.converters.pulse_instruction.InstructionToQobjConverter","qiskit.qobj.converters.pulse_instruction.QobjToInstructionConverter"],*conv),
 "Call the converter object itself: converter(shift, instruction) instead of converter.convert_play(...).","method_removal",True,
 "Not all listed names exist on both classes; 'convert_parametric' and 'bind_pulse' are QobjToInstructionConverter only. Exact call signature of the new entry point not re-read.")
add("qiskit.qobj.Qobj class (a backwards-compat alias of QasmQobj) removed in 0.45.",
 ["releasenotes/notes/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml","qiskit/qobj/__init__.py","qiskit/providers/models/backendconfiguration.py"],"reference",
 T("qiskit.qobj.Qobj"),"Qobj(...) -> QasmQobj(...) or PulseQobj(...).","class_removal")
add("PulseBackendConfiguration.control(qubits, channel=None): `channel` argument removed in 0.45 (signature at 1.0.1: control(self, qubits=None)).",
 ["releasenotes/notes/0.45/remove-deprecated-code-in-0.19-a97ccfec62405b9a.yaml","qiskit/providers/models/backendconfiguration.py"],"call",
 M(["qiskit.providers.models.PulseBackendConfiguration","qiskit.providers.models.backendconfiguration.PulseBackendConfiguration"],"control"),
 "config.control(channel=x) -> config.control(qubits=...).","optional_param_removal",filters=None)
add("Pauli constructor: separate z/x arrays and `label` keyword removed (0.45); Pauli.__init__ now only takes `data`.",
 ["releasenotes/notes/0.45/remove_8070-09b64e3a2aca1c2d.yaml","qiskit/quantum_info/operators/symplectic/pauli.py"],"call",
 T("qiskit.quantum_info.Pauli","qiskit.quantum_info.operators.symplectic.pauli.Pauli"),
 "Pauli(z, x) -> Pauli((z, x)) / Pauli((z, x, phase)); Pauli(label='XYZ') -> Pauli('XYZ').","optional_param_removal")
for t in (BCS[-1],):
    for tg in t["Changed_object"]["targets"]: tg["member"]="__init__"; tg["uncertain"]=False
add("quantum_info removals in 0.45: PauliTable, StabilizerTable, random_pauli_table, random_stabilizer_table, pauli_basis(pauli_list=) argument.",
 ["releasenotes/notes/0.45/remove-deprecated-in-quantum-info-0f9bd2b0c093307d.yaml","releasenotes/notes/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml","qiskit/quantum_info/__init__.py"],"reference",
 T("qiskit.quantum_info.PauliTable","qiskit.quantum_info.StabilizerTable","qiskit.quantum_info.random_pauli_table","qiskit.quantum_info.random_stabilizer_table","qiskit.quantum_info.random.random_stabilizer_table","qiskit.quantum_info.operators.symplectic.pauli_table","qiskit.quantum_info.operators.symplectic.stabilizer_table"),
 "PauliTable/StabilizerTable -> PauliList; random_pauli_table/random_stabilizer_table -> random_pauli_list.","class_removal")
add("pauli_basis(num_qubits, weight=False, pauli_list=None): `pauli_list` argument removed (0.45).",
 ["releasenotes/notes/0.45/remove-deprecated-code-in-0.22-128475199e6f3cc2.yaml","qiskit/quantum_info/operators/symplectic/pauli_utils.py"],"call",
 T("qiskit.quantum_info.pauli_basis"),"Drop pauli_list=...; the function always returns a PauliList.","optional_param_removal",filters={"keywords":["pauli_list"]})
add("Visualization helpers state_visualization.num_to_latex_ket and numbers_to_latex_terms removed in 1.0 (the link_interval_dt timeline-style key was also removed; not locatable here).",
 ["releasenotes/notes/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml",NOTES+"fix_11143-d32a262538873a9d.yaml",NOTES+"rollup-removals-ce8326ea90c0ad99.yaml"],"reference",
 T("qiskit.visualization.state_visualization.num_to_latex_ket","qiskit.visualization.state_visualization.numbers_to_latex_terms"),
 "Use sympy nsimplify/latex for the latex helpers; for the QiskitTimelineStyle key use link_interval_percent.","method_removal",True,
 "The note gives no replacement beyond pointing at sympy; link_interval_dt is a dict key and is not locatable.")
add("plot_state_* functions: keyword `rho` removed (replaced by `state`) in 0.45.",
 ["releasenotes/notes/0.45/remove_depreciated_0.15_code-ee5c7d343e310888.yaml","qiskit/visualization/state_visualization.py"],"call",
 T(*["qiskit.visualization."+n for n in ["plot_state_hinton","plot_bloch_multivector","plot_state_city","plot_state_paulivec","plot_state_qsphere"]]),
 "plot_state_city(rho=x) -> plot_state_city(state=x) (or positional).","optional_param_removal",filters={"keywords":["rho"]})
add("Misc functions/methods removed: get_vf2_call_limit (preset_passmanagers.common), Target.aquire_alignment, IntegerComparator.num_ancilla_qubits, PolynomialPauliRotations.num_ancilla_qubits, CouplingMap.subgraph, PrimitiveJob.submit / wait_for_final_state, RZXCalibrationBuilder qubit_channel_mapping argument.",
 [NOTES+"deprecation-passmanager-0.25-95eb9b45b517370a.yaml",NOTES+"deprecate_aquire_alignment-28f64480ed838328.yaml",NOTES+"5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml","releasenotes/notes/0.45/num-ancilla-qubits-deprecation-d616c3fc24250d22.yaml","releasenotes/notes/0.45/removed_deprecation_0.20-17b0ea6a3980eb4f.yaml",NOTES+"update-primitive-job-f5c9b31f68c3ec3d.yaml"],"call",
 T("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit")+
 M(["qiskit.transpiler.Target","qiskit.transpiler.target.Target"],"aquire_alignment")+
 M(["qiskit.circuit.library.IntegerComparator"],"num_ancilla_qubits")+
 M(["qiskit.circuit.library.PolynomialPauliRotations"],"num_ancilla_qubits")+
 M(["qiskit.transpiler.CouplingMap"],"subgraph")+
 M(["qiskit.primitives.PrimitiveJob"],"submit","wait_for_final_state"),
 "get_vf2_call_limit -> get_vf2_limits; aquire_alignment -> acquire_alignment; num_ancilla_qubits -> num_ancilla (IntegerComparator) / num_ancillas (PolynomialPauliRotations); CouplingMap.subgraph -> CouplingMap.reduce; PrimitiveJob.submit/wait_for_final_state: no replacement (not public API).","method_removal")
add("The RZXCalibrationBuilder `qubit_channel_mapping` argument was removed in 0.45.",
 ["releasenotes/notes/0.45/remove-deprecated-code-in-0.22.0-139fa09ee0cc6df9.yaml","qiskit/transpiler/passes/calibration/rzx_builder.py"],"call",
 T("qiskit.transpiler.passes.RZXCalibrationBuilder","qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho"),"Drop the qubit_channel_mapping keyword.","optional_param_removal",filters={"keywords":["qubit_channel_mapping"]})
add("Behaviour change: generate_preset_pass_manager default approximation_degree changed from None to 1.0 (no implicit approximation) in 1.0.",
 [NOTES+"preset-pass-manager-approximation-degree-503198b1974adf79.yaml","qiskit/transpiler/preset_passmanagers/__init__.py (None at 0.25.0, 1.0 at 1.0.1)"],"call",
 T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager","qiskit.transpiler.generate_preset_pass_manager"),
 "Pass approximation_degree explicitly if the previous implicit approximation is desired.","default_value_change",
 filters={"omits":[{"name":"approximation_degree","position":None}]})
add("Behaviour change: convert_to_target defaults add_delay and filter_faulty changed from False to True in 1.0.",
 [NOTES+"Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml","qiskit/providers/backend_compat.py (False at 0.25.0, True at 1.0.1)"],"call",
 T("qiskit.providers.backend_compat.convert_to_target","qiskit.providers.convert_to_target"),
 "Pass add_delay=False, filter_faulty=False to keep old behaviour.","default_value_change")
add("Behaviour change: default matplotlib circuit drawer style changed to 'iqp' (formerly 'iqx'; old default available as 'clifford') in 1.0.",
 [NOTES+"iqp-default-1.0-d9335e866ac8fdbc.yaml","releasenotes/notes/0.45/change-mpl-default-55c19d84713f276c.yaml","qiskit/visualization/circuit/qcstyle.py"],"call",
 M(QC,"draw",unc=True)+T("qiskit.visualization.circuit_drawer"),
 "circuit.draw('mpl', style='clifford') to keep the old look.","default_value_change")
add("QuantumCircuit.metadata can no longer be set to None (raises TypeError) in 1.0; setter at 0.25.0 converted None to {} with a warning.",
 [NOTES+"rollup-removals-ce8326ea90c0ad99.yaml","qiskit/circuit/quantumcircuit.py"],"write",M(QC,"metadata"),
 "qc.metadata = None -> qc.metadata = {}.",None)
add("qiskit.circuit no longer lazily exports Int1, Int2, BooleanFunction, classical_function (1.0).",
 [NOTES+"remove-cfun-toplevel-5d0d58bed83d57ed.yaml","qiskit/circuit/__init__.py"],"reference",
 T("qiskit.circuit.Int1","qiskit.circuit.Int2","qiskit.circuit.BooleanFunction","qiskit.circuit.classical_function"),
 "from qiskit.circuit import classical_function -> from qiskit.circuit.classicalfunction import classical_function (needs tweedledum); Int1/Int2 from qiskit.circuit.classicalfunction.types.","alias_removal")
add("Standard singleton gates (XGate, HGate, CXGate, ... plus Measure and Reset) are immutable in 0.45/1.0: setting label, condition, duration, unit or ctrl_state on an existing instance raises; type(XGate()) is XGate no longer holds.",
 ["releasenotes/notes/0.45/singletons-83782de8bd062cbc.yaml",NOTES+"singletonize-instructions-78723f68cd0ac03f.yaml"],"environment",None,
 "Use gate.to_mutable() before mutating, pass label/duration/unit at construction, c_if() for condition; use isinstance rather than type() is.",None,True,
 "Not locatable: 30+ gate classes and generic attribute names; not turned into patterns to avoid noise.")
add("Environment/dependency changes: symengine>=0.11 is a hard requirement on all platforms (sympy fallback gone); rustworkx>=0.14.0; psutil dependency removed (default parallel_map process count may change; use num_processes / QISKIT_NUM_PROCS); plot_gate_map/plot_coupling_map/plot_error_map/plot_circuit_layout need graphviz; qpy.dump emits QPY version 11; namespace extension of qiskit / qiskit.providers by external packages removed; from-source builds need Rust >=1.70.",
 [NOTES+"platform-support-f7f693aaf5dec044.yaml",NOTES+"symengine_1-c907ed541eeb9a02.yaml",NOTES+"add-token-swapper-synthesis-plugin-4ed5009f5f21519d.yaml",NOTES+"psutil-dependancy-removed-bf5366f516d92378.yaml","releasenotes/notes/0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml",NOTES+"fix-qpy-custom-gates-name-conflict-5c4c7df3484f04e0.yaml",NOTES+"remove-namespace-hooks-995bdb7515a9fe35.yaml",NOTES+"bump-msrv-f1449061b057cac5.yaml"],"environment",None,
 "Ensure the environment satisfies the new requirements; update dependency declarations.",None,False,"")
add("NOT CONFIRMED / recorded without pattern: (a) release note says qiskit.utils.deprecation.deprecate_function was removed in 0.45, but `deprecate_function` is still defined in qiskit/utils/deprecation.py and exported from qiskit.utils at 1.0.1; (b) note says plot_histogram no longer accepts QuasiDistribution data, but counts_visualization.py at 1.0.1 still handles those types; (c) removed Estimator.run PauliList observable, TwoQubitBasisDecomposer `target` keyword, process_fidelity/average_gate_fidelity/gate_error/diamond_norm input coercion, SuzukiTrotter odd-order exception, InstructionDurations.get Qubit inputs and the QCircuitImage/MatplotlibDrawer argument removals were read in release notes but not individually verified against source.",
 [NOTES+"rollup-removals-ce8326ea90c0ad99.yaml","releasenotes/notes/0.45/remove_deprecated_functionality-13b33f9dfa7d690a.yaml",NOTES+"dep-estimator-paulilist-ef2bb2865b66f012.yaml"],"environment",None,
 "No adaptation recorded; evidence missing.",None,True,"Evidence missing or contradicting; see description.")
json.dump({"breaking_changes":BCS},open('bc_final_list.json','w'),indent=1)
print(len(BCS))
