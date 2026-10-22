import json
BCS=[]
RN="releasenotes/notes/1.0/"
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def add(desc,typ,targets,adapt,ref,bct=None,flag=False,info="",filters=None,config=None):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    if config: co["moduleName"]=config
    BCS.append({"Id":len(BCS),"Reference":ref,"BC_description":desc,"bc_type":bct,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfo":info,"RequireInfoFlag":flag})
def mods(*fq): return [T(f) for f in fq]
QC=["qiskit.QuantumCircuit","qiskit.circuit.QuantumCircuit","qiskit.circuit.quantumcircuit.QuantumCircuit"]
def qcm(*ms,unc=False): return [T(c,m,unc) for m in ms for c in QC]

add("qiskit.execute / qiskit.execute_function.execute was removed in 1.0.0 (verified: absent from qiskit/__init__.py and qiskit/execute_function.py is gone at 1.0.2).","reference",
 mods("qiskit.execute","qiskit.execute_function"),
 "Before: job = execute(circuit, backend)  After: new_circuit = transpile(circuit, backend); job = backend.run(new_circuit)  (or BackendSampler(backend).run(circuit)).",
 [RN+"remove-execute-699e9aca1662c174.yaml"],"method_removal")
add("qiskit.Aer, qiskit.IBMQ, qiskit.BasicAer top-level objects and the qiskit.providers.aer import path were removed in 1.0.0 (names absent from qiskit/__init__.py at 1.0.2).","reference",
 mods("qiskit.Aer","qiskit.IBMQ","qiskit.BasicAer","qiskit.providers.aer"),
 "Before: from qiskit import Aer  After: from qiskit_aer import Aer. qiskit.IBMQ: migrate to qiskit-ibm-provider. BasicAer: see the basicaer BC (basic_provider).",
 [RN+"remove-aer-hooks-1144714bbbdd0fe8.yaml",RN+"remove-ibmq-4bb57a04991da9af.yaml"],"alias_removal")
add("qiskit.providers.basicaer module (BasicAer, BasicAerProvider, QasmSimulatorPy, UnitarySimulatorPy, StatevectorSimulatorPy) removed in 1.0.0; replaced by qiskit.providers.basic_provider (module exists at 1.0.2).","reference",
 mods("qiskit.providers.basicaer"),
 "Before: from qiskit import BasicAer; backend = BasicAer.get_backend('qasm_simulator')  After: from qiskit.providers.basic_provider import BasicProvider; backend = BasicProvider().get_backend('basic_simulator'). Statevector simulator -> quantum_info.Statevector(qc); unitary simulator -> quantum_info.Operator(qc).data.",
 [RN+"refactor-basicaer-to-basicprovider-e27aff9c8e81d26e.yaml"],"class_removal")
add("qiskit.opflow module removed in 1.0.0 (directory absent at 1.0.2).","reference",mods("qiskit.opflow"),
 "Migrate per the Opflow migration guide https://qisk.it/opflow_migration (quantum_info operators / primitives).",
 [RN+"remove-opflow-qi-utils-3debd943c65b17da.yaml"],"class_removal",True,
 "Release note only points at an external migration guide (not fetched); the replacement depends on how opflow was used.")
add("qiskit.algorithms module removed in 1.0.0 (directory absent at 1.0.2); superseded by the standalone qiskit-algorithms package (qiskit_algorithms).","reference",mods("qiskit.algorithms"),
 "Before: from qiskit.algorithms import VQE  After: pip install qiskit-algorithms; from qiskit_algorithms import VQE. Legacy QuantumInstance-based algorithms are not in the new package.",
 [RN+"remove-qiskit-algorithms-a43541fe24b72208.yaml"],"class_removal")
add("qiskit.utils.QuantumInstance and the modules qiskit.utils.backend_utils, mitigation, measurement_error_mitigation, run_circuits were removed in 1.0.0 (absent at 1.0.2).","reference",
 mods("qiskit.utils.QuantumInstance","qiskit.utils.quantum_instance","qiskit.utils.backend_utils","qiskit.utils.mitigation","qiskit.utils.measurement_error_mitigation","qiskit.utils.run_circuits"),
 "Replace with primitives (Sampler/Estimator, BackendSampler/BackendEstimator); guide https://qisk.it/qi_migration.",
 [RN+"remove-opflow-qi-utils-3debd943c65b17da.yaml"],"class_removal",True,
 "Migration is by external guide; fix depends on client usage.")
add("Algorithm utilities removed from qiskit.utils in 1.0.0: arithmetic, circuit_utils, entangler_map, name_unnamed_args, validation modules and algorithm_globals (absent at 1.0.2).","reference",
 mods("qiskit.utils.arithmetic","qiskit.utils.circuit_utils","qiskit.utils.entangler_map","qiskit.utils.name_unnamed_args","qiskit.utils.validation","qiskit.utils.algorithm_globals"),
 "Before: from qiskit.utils import algorithm_globals  After: from qiskit_algorithms.utils import algorithm_globals (qiskit-algorithms package).",
 [RN+"remove-algorithm-utils-707648b69af439dc.yaml"],"alias_removal")
add("qiskit.extensions module removed in 1.0.0 (directory absent at 1.0.2); operations moved to qiskit.circuit.library; SingleQubitUnitary, Snapshot, ExtensionError removed.","reference",
 mods("qiskit.extensions"),
 "Before: from qiskit.extensions import UnitaryGate  After: from qiskit.circuit.library import UnitaryGate (same for DiagonalGate, HamiltonianGate, Initialize, Isometry, UCGate, UCRXGate, UCRYGate, UCRZGate, UCPauliRotGate, MCGupDiag). SingleQubitUnitary -> UnitaryGate.",
 [RN+"remove-extensions-ce520ba419c93c58.yaml"],"alias_removal")
add("QuantumCircuit gate-appending methods that were installed by qiskit.extensions were removed in 1.0.0: snapshot, diagonal, hamiltonian, isometry/iso, uc, ucrx, ucry, ucrz, squ (verified absent in quantumcircuit.py at 1.0.2; in 0.24 they were attached by the extensions package).","reference",
 qcm("snapshot","diagonal","hamiltonian","isometry","iso","uc","ucrx","ucry","ucrz","squ",unc=False),
 "Before: qc.isometry(iso, q, [])  After: qc.append(Isometry(iso, 0, 0), q); likewise append the matching class from qiskit.circuit.library.",
 [RN+"remove-extensions-ce520ba419c93c58.yaml"],"method_removal",True,
 "Only the generic statement 'append the appropriate instruction' is given; per-method arguments mapping is not documented in the note.")
add("Duplicate QuantumCircuit methods removed in 1.0.0: cnot, toffoli, fredkin, mct, i (verified absent in quantumcircuit.py at 1.0.2).","reference",
 qcm("cnot","toffoli","fredkin","mct",unc=True)+qcm("i"),
 "cnot -> cx, toffoli -> ccx, fredkin -> cswap, mct -> mcx, i -> id.",
 [RN+"remove-extensions-ce520ba419c93c58.yaml"],"method_removal")
add("QuantumCircuit.bind_parameters removed in 1.0.0 (absent at 1.0.2).","reference",qcm("bind_parameters",unc=True),
 "Before: qc.bind_parameters(values)  After: qc.assign_parameters(values) (drop-in with defaults).",
 [RN+"remove-bind-parameters-13da38072c28a881.yaml"],"method_removal")
add("QuantumCircuit.qasm(), Instruction.qasm(), QuantumRegister.qasm() and ClassicalRegister.qasm() removed in 1.0.0 (absent at 1.0.2).","reference",
 qcm("qasm")+[T("qiskit.circuit.Instruction","qasm"),T("qiskit.circuit.instruction.Instruction","qasm"),T("qiskit.circuit.QuantumRegister","qasm"),T("qiskit.circuit.ClassicalRegister","qasm")],
 "Before: qc.qasm()  After: from qiskit import qasm2; qasm2.dumps(qc) (or qasm2.dump(qc, file)). No replacement for single Instruction/Register export.",
 [RN+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml",RN+"rollup-removals-ce8326ea90c0ad99.yaml",RN+"deprecate-circuit-qasm-e5bbad027388e3f2.yaml"],"method_removal")
add("QuantumCircuit.header and QuantumCircuit.extension_lib attributes removed in 1.0.0 (absent at 1.0.2).","reference",qcm("header","extension_lib"),
 "No replacement; they were internal details of the OpenQASM 2 exporter.",[RN+"remove-deprecated-quantumcircuit-a8c69a8e0b480e17.yaml"],"field_removal")
add("The legacy OpenQASM2 parser module qiskit.qasm (Qasm, QasmError, node classes) was removed in 1.0.0 (only data dir qiskit/qasm/libs remains at 1.0.2) and qiskit.converters.ast_to_dag was removed.","reference",
 mods("qiskit.qasm","qiskit.converters.ast_to_dag","qiskit.converters.ast_to_dag.ast_to_dag"),
 "Before: ast_to_dag(Qasm(data=s).parse())  After: circuit_to_dag(QuantumCircuit.from_qasm_str(s)) (or qasm2.loads).",
 [RN+"remove-legacy-qasm2-parser-53ad3f1817fd68cc.yaml"],"class_removal")
add("qiskit.tools removed in 1.0.0 entirely (tools, tools.jupyter, tools.monitor, tools.visualization, tools.events, progressbar); parallel_map survives in qiskit.utils.","reference",
 mods("qiskit.tools"),
 "tools.parallel_map -> from qiskit.utils import parallel_map; tools.visualization -> qiskit.visualization; others have no in-tree replacement (tqdm; qiskit_ibm_provider.jupyter).",
 [RN+"remove-tools-2d13fc5ec1f45336.yaml",RN+"remove-ibmq-4bb57a04991da9af.yaml"],"alias_removal")
add("qiskit.test module is no longer public / removed in 1.0.0 (qiskit/test absent at 1.0.2), including qiskit.test.mock.","reference",mods("qiskit.test"),
 "No alternative; for qiskit.test.mock use qiskit.providers.fake_provider (itself reduced, see fake_provider BC).",[RN+"remove-qiskit-test-8f3f43ed2a185f2f.yaml",RN+"remove-ibmq-4bb57a04991da9af.yaml"],"alias_removal")
FP="qiskit.providers.fake_provider"
add("Legacy fake provider/backends removed from qiskit.providers.fake_provider in 1.0.0 (FakeProvider, FakeProviderForBackendV2, FakeProviderFactory, FakeBackendV2, FakeQasmSimulator, FakeJob, FakeQobj, ConfigurableFakeBackend, FakeBackend5QV2, FakeBackendSimple, FakeBackendV2LegacyQubitProps and every device fake backend such as FakeVigo/FakeSherbrooke/*V2); verified absent in 1.0.2. FakeOpenPulse2Q/FakeBackend stay.","reference",
 [T(FP+"."+n) for n in ["FakeProvider","FakeProviderForBackendV2","FakeProviderFactory","FakeBackendV2","FakeQasmSimulator","FakeJob","FakeQobj","FakeBackend5QV2","FakeBackendSimple","FakeBackendV2LegacyQubitProps","FakeVigo","FakeVigoV2","FakeSherbrooke","FakeSherbrookeV2","FakeManila","FakeManilaV2","FakeAthens","FakeLima","FakeBelem","FakeQuito","FakeMontreal","FakeMumbai","FakeKolkata","FakeNairobi","FakeOurense","FakeYorktown"]]+
 mods(FP+".fake_qasm_simulator",FP+".fake_job",FP+".fake_qobj",FP+".fake_provider",FP+".fake_backend_v2",FP+".backends",FP+".fake_backend.FakeBackendV2","qiskit.test.mock"),
 "Before: from qiskit.providers.fake_provider import FakeSherbrooke  After: pip install qiskit-ibm-runtime; from qiskit_ibm_runtime.fake_provider import FakeSherbrooke. FakeBackend5QV2 -> GenericBackendV2(num_qubits=5) (different generated properties).",
 [RN+"remove-fake-provider-and-backends-2fcf5256c772935f.yaml"],"class_removal",True,
 "The note says 'any fake backend in backends'; the full list of device class names is not enumerated in the note, only the commonly-used ones are listed as targets (modules fake_provider.backends covers imports from the subpackage).")
add("ConfigurableFakeBackend removed in 1.0.0 (absent at 1.0.2).","reference",mods(FP+".ConfigurableFakeBackend",FP+".utils.configurable_backend"),
 "Use a suitable FakeBackend (or GenericBackendV2).",[RN+"remove-configfake-c009f3d28b4fa12b.yaml"],"class_removal")
add("qiskit.transpiler.synthesis module removed in 1.0.0 (absent at 1.0.2) with functions moved.","reference",mods("qiskit.transpiler.synthesis"),
 "aqc -> qiskit.synthesis.unitary.aqc; AQCSynthesisPlugin -> qiskit.transpiler.passes.synthesis.AQCSynthesisPlugin; graysynth -> qiskit.synthesis.synth_cnot_phase_aam; cnot_synth -> qiskit.synthesis.synth_cnot_count_full_pmh.",
 [RN+"remove-transpiler-synthesis-3efbd076905ed141.yaml"],"alias_removal")
add("qiskit.quantum_info.synthesis module removed in 1.0.0 (absent at 1.0.2); decompose_clifford, decompose_cnotdihedral and cnot_rxx_decompose removed.","reference",
 mods("qiskit.quantum_info.synthesis","qiskit.quantum_info.decompose_clifford","qiskit.quantum_info.decompose_cnotdihedral"),
 "OneQubitEulerDecomposer -> qiskit.synthesis.one_qubit; TwoQubitBasisDecomposer, XXDecomposer, two_qubit_cnot_decompose -> qiskit.synthesis.two_qubits; decompose_clifford -> synth_clifford_full; decompose_cnotdihedral -> synth_cnotdihedral_full.",
 [RN+"remove_qinfo_synthesis-1917c7ccfcc62180.yaml",RN+"deprecate-qinfo-synthesis-23abd8c34fc0f52e.yaml"],"alias_removal")
PS="qiskit.transpiler.passes"
def pe(n,sub): return [T(PS+"."+n),T(PS+"."+sub)]
add("Transpiler passes removed in 1.0.0: BIPMapping, Unroller, NoiseAdaptiveLayout (and layout_method 'noise_adaptive'), CrosstalkAdaptiveSchedule, LinearFunctionsSynthesis, CXDirection, CheckCXDirection (all absent at 1.0.2).","reference",
 pe("BIPMapping","routing.bip_mapping")+pe("Unroller","basis.unroller")+pe("NoiseAdaptiveLayout","layout.noise_adaptive_layout")+pe("CrosstalkAdaptiveSchedule","optimization.crosstalk_adaptive_schedule")+pe("LinearFunctionsSynthesis","synthesis.linear_functions_synthesis")+pe("CXDirection","utils.cx_direction")+pe("CheckCXDirection","utils.check_cx_direction"),
 "Unroller(basis) -> PassManager([UnrollCustomDefinitions(std_eqlib, basis), BasisTranslator(std_eqlib, basis)]) with std_eqlib = StandardEquivalenceLibrary; CXDirection -> GateDirection; CheckCXDirection -> CheckGateDirection; LinearFunctionsSynthesis -> HighLevelSynthesis; NoiseAdaptiveLayout -> VF2Layout/VF2PostLayout; BIPMapping -> qiskit-bip-mapper plugin; CrosstalkAdaptiveSchedule has no replacement.",
 [RN+"remove-deprecated-unroller-4693330708c681e0.yaml",RN+"remove-old-noise-passes-7e157023a04f5f16.yaml",RN+"rollup-removals-ce8326ea90c0ad99.yaml","releasenotes/notes/0.45/removed_deprecated_0.21-6c93f7bbc50ae40e.yaml",RN+"remove-ibmq-4bb57a04991da9af.yaml"],"class_removal")
add("Import paths qiskit.transpiler.passes.scheduling.calibration_creators and .scheduling.rzx_templates removed in 1.0.0.","import",
 mods(PS+".scheduling.calibration_creators",PS+".scheduling.rzx_templates"),
 "Import RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho and rzx_templates from qiskit.transpiler.passes.",[RN+"rollup-removals-ce8326ea90c0ad99.yaml"],"alias_removal")
add("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit removed in 1.0.0.","reference",mods("qiskit.transpiler.preset_passmanagers.common.get_vf2_call_limit"),
 "Use get_vf2_limits in the same module.",[RN+"deprecation-passmanager-0.25-95eb9b45b517370a.yaml"],"method_removal")
add("qiskit.__qiskit_version__ removed in 1.0.0 (absent at 1.0.2).","reference",mods("qiskit.__qiskit_version__"),
 "Use qiskit.__version__.",[RN+"__qiskit_version__11305-bcf134513641462b.yaml"],"field_removal")
add("qiskit.util module (deprecated alias of qiskit.utils) removed in 0.25 (qiskit/util.py absent at 1.0.2).","import",mods("qiskit.util"),
 "Before: from qiskit.util import X  After: from qiskit.utils import X.",["releasenotes/notes/0.25 (remove qiskit.util note, quoted in upgrade list)"],"alias_removal")
add("Module qiskit.circuit.qpy_serialization and qiskit.visualization.qcstyle removed.","import",
 mods("qiskit.circuit.qpy_serialization","qiskit.visualization.qcstyle"),
 "Use qiskit.qpy; use qiskit.visualization.circuit.qcstyle.",[RN+"rollup-removals-ce8326ea90c0ad99.yaml",RN+"iqp-default-1.0-d9335e866ac8fdbc.yaml"],"alias_removal")
add("qiskit.quantum_info: PauliTable, StabilizerTable, random_pauli_table, random_stabilizer_table removed; import path qiskit.quantum_info.operators.pauli removed.","reference",
 mods("qiskit.quantum_info.PauliTable","qiskit.quantum_info.StabilizerTable","qiskit.quantum_info.random_pauli_table","qiskit.quantum_info.random_stabilizer_table","qiskit.quantum_info.operators.symplectic.pauli_table","qiskit.quantum_info.operators.symplectic.stabilizer_table","qiskit.quantum_info.operators.symplectic.PauliTable","qiskit.quantum_info.operators.symplectic.StabilizerTable","qiskit.quantum_info.operators.symplectic.random.random_pauli_table","qiskit.quantum_info.operators.symplectic.random.random_stabilizer_table","qiskit.quantum_info.random.random_stabilizer_table","qiskit.quantum_info.random.random_pauli_table","qiskit.quantum_info.operators.pauli"),
 "PauliTable/StabilizerTable -> PauliList; random_pauli_table/random_stabilizer_table -> random_pauli_list; operators.pauli -> from qiskit.quantum_info import Pauli.",
 ["releasenotes/notes/0.45 removed PauliTable note","releasenotes/notes/1.0 pauli removals"],"class_removal")
add("quantum_info.pauli_basis no longer accepts the pauli_list argument (signature at 0.24: pauli_basis(num_qubits, weight=False, pauli_list=None); at 1.0.2: pauli_basis(num_qubits, weight=False)).","call",
 mods("qiskit.quantum_info.pauli_basis","qiskit.quantum_info.operators.symplectic.pauli_utils.pauli_basis"),
 "Drop the pauli_list argument; the function always returns a PauliList.",["pauli_utils.py diff 0.24.0..1.0.2"],"optional_param_removal",False,"",{"keywords":["pauli_list"]})
add("Pauli constructor: the separate x/z array arguments and the label keyword were removed (Pauli.__init__(self, data=None, x=None, *, z=None, label=None) at 0.24; Pauli.__init__(self, data=None) at 1.0.2).","call",[T("qiskit.quantum_info.Pauli","__init__")],
 "Before: Pauli(z=z, x=x) / Pauli(z, x)  After: Pauli((z, x[, phase])); Before: Pauli(label='XYZ')  After: Pauli('XYZ').",["releasenotes/notes/0.45 pauli removals","pauli.py diff 0.24.0..1.0.2"],"optional_param_removal")
add("Clifford.__getitem__/__setitem__ removed (absent at 1.0.2).","reference",[T("qiskit.quantum_info.Clifford","__getitem__"),T("qiskit.quantum_info.Clifford","__setitem__")],
 "Index or iterate the Clifford.tableau attribute instead.",[RN+"deprecate_clifford_indexing-5e3500301a696bdc.yaml"],"method_removal",True,
 "Index syntax cliff[i] cannot be located by name; only explicit dunder references would match.")
add("qiskit.scheduler.utils removed in 1.0.0 (absent at 1.0.2).","reference",mods("qiskit.scheduler.utils"),
 "format_meas_map -> qiskit.pulse.utils.format_meas_map; measure/measure_all -> qiskit.pulse.macros.measure / measure_all.",["releasenotes/notes/0.45 scheduler.utils note"],"alias_removal")
PU="qiskit.pulse"
add("Pulse library removals: ParametricPulse and subclasses, discrete pulse library (qiskit.pulse.library.discrete) and the pulse instruction Call were removed (absent at 1.0.2).","reference",
 mods(PU+".library.ParametricPulse",PU+".library.parametric_pulses",PU+".library.discrete",PU+".instructions.Call",PU+".instructions.call",PU+".Call"),
 "ParametricPulse -> SymbolicPulse; discrete pulses -> SymbolicPulse counterparts; Call -> pulse.builder.call within a build context.",
 [RN+"remove-deprecated-parametric-pulses-class-667e4b970e1163b3.yaml",RN+"remove-discrete-pulse-library-d7aa098a528161df.yaml",RN+"deprecate-pulse-instruction-call-52dca0dd26e1c768.yaml"],"class_removal")
add("qiskit.pulse.builder functions removed in 1.0.0: call_gate, cx, u1, u2, u3, x, active_transpiler_settings, active_circuit_scheduler_settings, transpiler_settings, circuit_scheduler_settings; build() lost default_transpiler_settings/default_circuit_scheduler_settings.","reference",
 mods(*["qiskit.pulse.builder."+n for n in ["call_gate","cx","u1","u2","u3","x","active_transpiler_settings","active_circuit_scheduler_settings","transpiler_settings","circuit_scheduler_settings"]]),
 "Build full schedules (pulse.call(sched), backend.defaults().instruction_schedule_map.get('x',(0,)), backend.target['x'][(0,)].calibration).",
 [RN+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],"method_removal")
add("pulse.build(default_transpiler_settings=..., default_circuit_scheduler_settings=...) keywords removed.","call",[T("qiskit.pulse.build"),T("qiskit.pulse.builder.build")],
 "Remove the keywords.",[RN+"remove_deprecated_legacy_pulse_builder_commands-61b85da62d82fb8c.yaml"],"optional_param_removal",False,"",{"keywords":["default_transpiler_settings"]})
add("ScheduleBlock.scoped_parameters and search_parameters removed in 1.0.0.","reference",
 [T("qiskit.pulse.ScheduleBlock","scoped_parameters",True),T("qiskit.pulse.ScheduleBlock","search_parameters",True),T("qiskit.pulse.schedule.ScheduleBlock","scoped_parameters",True),T("qiskit.pulse.schedule.ScheduleBlock","search_parameters",True)],
 "Use ScheduleBlock.parameters; iterate ScheduleBlock.references for subroutine parameters.",[RN+"remove-pulse-scoped-parameters-fa897399900f2ef2.yaml"],"method_removal")
add("InstructionToQobjConverter.convert_* and QobjToInstructionConverter.convert_*/bind_pulse public methods removed in 1.0.0 (now protected; call the converter instance).","reference",
 [T("qiskit.qobj.converters.InstructionToQobjConverter",m,True) for m in ["convert_acquire","convert_bundled_acquires","convert_set_frequency","convert_shift_frequency","convert_set_phase","convert_shift_phase","convert_delay","convert_play","convert_snapshot"]]+
 [T("qiskit.qobj.converters.QobjToInstructionConverter",m,True) for m in ["convert_acquire","convert_set_phase","convert_shift_phase","convert_set_frequency","convert_shift_frequency","convert_delay","bind_pulse","convert_parametric","convert_snapshot"]],
 "Call the converter object like a function: converter(shift, instruction).",[RN+"remove-deprecated-funcs-in-qobj-converter-402408e84b3043bb.yaml"],"method_removal")
add("qiskit.visualization.pulse subpackage removed (SchedStyle, PulseStyle, matplotlib drawers, interpolation); use pulse_drawer.","reference",mods("qiskit.visualization.pulse"),
 "Use qiskit.visualization.pulse_drawer.",[RN+"remove-deprecated-visualization-pulse-8adf40ff1a69df63.yaml"],"alias_removal")
add("qiskit.qobj.Qobj class removed.","reference",mods("qiskit.qobj.Qobj"),"Use QasmQobj or PulseQobj.",["releasenotes/notes/0.45 Qobj removal"],"class_removal")
add("qiskit.circuit.Int1/Int2/BooleanFunction/classical_function top-level imports disabled (lazy aliases gone from qiskit/circuit/__init__.py).","import",
 mods("qiskit.circuit.Int1","qiskit.circuit.Int2","qiskit.circuit.BooleanFunction","qiskit.circuit.classical_function"),
 "Import from qiskit.circuit.classicalfunction (needs tweedledum).",[RN+"remove-cfun-toplevel-5d0d58bed83d57ed.yaml"],"alias_removal")
add("Bit.register and Bit.index properties removed (absent in circuit/bit.py at 1.0.2).","reference",
 [T("qiskit.circuit.Qubit","register",True),T("qiskit.circuit.Qubit","index",True),T("qiskit.circuit.Clbit","register",True),T("qiskit.circuit.Clbit","index",True),T("qiskit.circuit.Bit","register",True),T("qiskit.circuit.Bit","index",True)],
 "Use QuantumCircuit.find_bit(bit) to get registers and index.",[RN+"fixes_10744-83e5f33f5db74a22.yaml"],"field_removal")
add("Register.name_format removed.","reference",[T("qiskit.circuit.Register","name_format"),T("qiskit.circuit.QuantumRegister","name_format"),T("qiskit.circuit.ClassicalRegister","name_format")],
 "No restriction on register names; regex was [a-z][a-zA-Z0-9_]*.",[RN+"rollup-removals-ce8326ea90c0ad99.yaml"],"field_removal")
add("IntegerComparator.num_ancilla_qubits removed (IntegerComparator extends BlueprintCircuit; no definition at 1.0.2).","reference",
 [T("qiskit.circuit.library.IntegerComparator","num_ancilla_qubits"),T("qiskit.circuit.library.arithmetic.IntegerComparator","num_ancilla_qubits")],
 "Use IntegerComparator.num_ancillas.",[RN+"5079_IntegerComparator_num_ancilla_qubits-bd1cff3366c345ae.yaml"],"field_removal")
add("InstructionSet(circuit_cregs=...) argument removed (InstructionSet.__init__ is keyword-only resource_requester at 1.0.2).","call",
 [T("qiskit.circuit.InstructionSet","__init__"),T("qiskit.circuit.instructionset.InstructionSet","__init__")],
 "Pass resource_requester callable instead of circuit_cregs.",["releasenotes (circuit_cregs removal)"],"optional_param_removal",False,"",{"keywords":["circuit_cregs"]})
add("Target.aquire_alignment attribute and constructor argument removed (Target has only acquire_alignment at 1.0.2).","reference",
 [T("qiskit.transpiler.Target","aquire_alignment"),T("qiskit.transpiler.target.Target","aquire_alignment")],
 "Use acquire_alignment.",[RN+"deprecate_aquire_alignment-28f64480ed838328.yaml"],"field_removal")
add("Target(..., aquire_alignment=...) keyword removed.","call",[T("qiskit.transpiler.Target","__init__"),T("qiskit.transpiler.target.Target","__init__")],
 "Pass acquire_alignment=.",[RN+"deprecate_aquire_alignment-28f64480ed838328.yaml"],"optional_param_removal",False,"",{"keywords":["aquire_alignment"]})
add("CouplingMap.subgraph removed (def absent at 1.0.2).","reference",[T("qiskit.transpiler.CouplingMap","subgraph",True),T("qiskit.transpiler.coupling.CouplingMap","subgraph",True)],
 "Use CouplingMap.reduce.",["releasenotes/notes/0.45 removed_deprecation_0.20"],"method_removal")
add("visualization.state_visualization.num_to_latex_ket and numbers_to_latex_terms removed (absent at 1.0.2).","reference",
 mods("qiskit.visualization.state_visualization.num_to_latex_ket","qiskit.visualization.state_visualization.numbers_to_latex_terms"),
 "Use Sympy nsimplify / latex.",[RN+"fix_11143-d32a262538873a9d.yaml"],"method_removal")
add("rho keyword removed from plot_state_hinton, plot_bloch_multivector, plot_state_city, plot_state_paulivec, plot_state_qsphere (0.24 signature had *, rho=None).","call",
 mods(*["qiskit.visualization."+n for n in ["plot_state_hinton","plot_bloch_multivector","plot_state_city","plot_state_paulivec","plot_state_qsphere"]]),
 "Before: plot_state_city(rho=state)  After: plot_state_city(state).",["releasenotes/notes/0.45 rho removal"],"optional_param_removal",False,"",{"keywords":["rho"]})
add("plot_histogram no longer accepts QuasiDistribution/ProbDistribution objects as data.","call",mods("qiskit.visualization.plot_histogram"),
 "Use plot_distribution for those inputs.",[RN+"remove-visualization-code-deprecated-in-0.22-7bc99235f5912424.yaml"],None,True,
 "Behaviour depends on argument type, which cannot be filtered; no argFilters.")
add("Internal visualisation worker args removed: QCircuitImage (layout, global_phase, qregs, cregs), TextDrawing, MatplotlibDrawer; verified for QCircuitImage __init__ at 1.0.2.","call",
 [T("qiskit.visualization.circuit.latex.QCircuitImage","__init__"),T("qiskit.visualization.circuit.text.TextDrawing","__init__"),T("qiskit.visualization.circuit.matplotlib.MatplotlibDrawer","__init__")],
 "Remove the arguments; they are inferred from the circuit.",["releasenotes/notes/0.45 removed_deprecation_0.20 and sibling notes"],"optional_param_removal")
add("QiskitTimelineStyle key link_interval_dt removed (only link_interval_percent).","reference",[T("qiskit.visualization.timeline.stylesheet.QiskitTimelineStyle")],
 "Use link_interval_percent.",[RN+"rollup-removals-ce8326ea90c0ad99.yaml"],None,True,"Key is a dict key string; a name-based locator only finds the class, not the key use.")
add("InstructionDurations.get no longer accepts Qubit objects for qubits (no Qubit handling in instruction_durations.py at 1.0.2).","call",
 [T("qiskit.transpiler.InstructionDurations","get",True),T("qiskit.transpiler.instruction_durations.InstructionDurations","get",True)],
 "Pass integer qubit indices.",["releasenotes/notes/0.45 removed_deprecation_0.19"],"param_reordering" if False else None)
add("PulseBackendConfiguration.control(channel=...) argument removed (signature control(qubits) at 1.0.2).","call",
 [T("qiskit.providers.models.PulseBackendConfiguration","control",True),T("qiskit.providers.models.backendconfiguration.PulseBackendConfiguration","control",True)],
 "Use the qubits argument.",["releasenotes/notes/0.45 removed_deprecation_0.19"],"optional_param_removal",False,"",None)
add("RZXCalibrationBuilder(qubit_channel_mapping=...) argument removed (absent at 1.0.2).","call",
 [T("qiskit.transpiler.passes.RZXCalibrationBuilder","__init__"),T("qiskit.transpiler.passes.calibration.rzx_builder.RZXCalibrationBuilder","__init__")],
 "Drop qubit_channel_mapping.",["releasenotes/notes/0.45 removed_deprecation_0.22"],"optional_param_removal",False,"",{"keywords":["qubit_channel_mapping"]})
add("DAGCircuit.apply_operation_back/front no longer accept None for qargs/cargs (1.0 note).","call",
 [T("qiskit.dagcircuit.DAGCircuit","apply_operation_back"),T("qiskit.dagcircuit.DAGCircuit","apply_operation_front")],
 "Pass () instead of None.",[RN+"remove-dag-none-be220777dc246803.yaml"],None,True,
 "Break depends on the value passed, not on arity/keywords; no argFilters written.")
add("qiskit.transpile no longer broadcasts lists of argument values across a list of circuits (removed in 0.25/1.0; transpile signature unchanged).","call",
 mods("qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile"),
 "Call transpile once per circuit with its own arguments (optionally via parallel_map).",["releasenotes/notes/0.25 transpile list args removal"],None,True,
 "Break depends on a list value for any argument; cannot be filtered without evidence of exact arities.")
add("PassManager.append(**flow_controller_conditions) (condition=, do_while=) keyword sugar and PassManager.passes()/StagedPassManager.passes() removed in 1.0.0 (def passes absent from transpiler/passmanager.py at 1.0.2; append's **flow_controller_conditions gone).","reference",
 [T("qiskit.transpiler.PassManager","append",True),T("qiskit.transpiler.PassManager","passes",True),T("qiskit.transpiler.StagedPassManager","passes",True)],
 "Instantiate ConditionalController/DoWhileController (qiskit.passmanager) explicitly and pass them to PassManager(...); passes(): no direct replacement documented.",[RN+"upgrade-pass-manager-98aa64edde67b5bb.yaml"],None,True,
 "append and passes are generic member names; the replacement for passes() is not given in the note.")
add("convert_to_target defaults changed: add_delay False->True, filter_faulty False->True (verified in backend_compat.py).","call",
 [T("qiskit.providers.backend_compat.convert_to_target")],
 "Pass add_delay=False, filter_faulty=False to keep old behaviour.",[RN+"Update_backend_model_up_conversion_logic-75ecc2030a9fe6b1.yaml"],"default_value_change",False,"",
 {"omits":[{"name":"add_delay","position":None}]})
add("generate_preset_pass_manager approximation_degree default changed from None to 1.0 (verified in preset_passmanagers/__init__.py).","call",
 mods("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
 "Pass approximation_degree=None to keep old behaviour.",[RN+"preset-pass-manager-approximation-degree-503198b1974adf79.yaml"],"default_value_change",False,"",
 {"omits":[{"name":"approximation_degree","position":None}]})
add("Default matplotlib circuit drawer style changed to 'iqp' (previous default available as 'clifford').","call",
 [T("qiskit.QuantumCircuit","draw"),T("qiskit.circuit.QuantumCircuit","draw"),T("qiskit.visualization.circuit_drawer")],
 "circuit.draw('mpl', style='clifford') keeps old look.",[RN+"iqp-default-1.0-d9335e866ac8fdbc.yaml"],None,True,
 "Behavioural/visual only; omits-filter on style not written because default is stored in user config and draw has many modes.")
add("QuantumCircuit.metadata can no longer be set to None (always dict); DAGCircuit/DAGDependency metadata default {}.","write",
 qcm("metadata"),"Use qc.metadata = {} instead of None.",[RN+"rollup-removals-ce8326ea90c0ad99.yaml"],None,True,"Only None assignment breaks; not distinguishable by name.")
add("Standard singleton gates (HGate, XGate, CXGate, ...) and Measure/Reset are immutable: setting label, condition, duration, unit (ctrl_state) after construction raises.","write",
 [T("qiskit.circuit.library."+g,m,False) for g in ["HGate","XGate","YGate","ZGate","SGate","SdgGate","TGate","TdgGate","SwapGate","CXGate","CZGate","CCXGate"] for m in ["label","duration","unit","condition"]]+
 [T("qiskit.circuit.Measure",m) for m in ["label","duration","unit","condition"]]+[T("qiskit.circuit.Reset",m) for m in ["label","duration","unit","condition"]],
 "Use gate.to_mutable() and set the attribute on the copy, or pass label/duration/unit as constructor kwargs; condition via c_if.",
 ["releasenotes/notes/0.45 singletons-83782de8bd062cbc.yaml",RN+"singletonize-instructions-78723f68cd0ac03f.yaml"],None,True,
 "Gate list in the note is longer than the targets (not all 29 enumerated here).")
add("BackendV2 fake backend and element-type changes: QuantumCircuit.data elements are CircuitInstruction (still tuple-compatible); Qubit/Clbit have __slots__ (no arbitrary attributes).","environment",None,
 "Recorded only; not locatable by name.",["releasenotes/notes/0.24/ (data, slots)"],None,True,"Behavioural; not locatable.")
add("Python 3.7 dropped (0.25), symengine hard requirement and rustworkx>=0.14 (1.0), Rust MSRV bumps, qiskit-terra metapackage removed (1.0: cannot upgrade in place; install `qiskit` fresh), psutil removed, graphviz required for plot_gate_map & co.","environment",None,
 "Create a fresh virtualenv, pip install 'qiskit>=1.0'; depend on `qiskit` instead of `qiskit-terra`; Python >= 3.8; install symengine, graphviz where needed.",
 [RN+"terra-nullius-7ef598626d8118c1.yaml",RN+"platform-support-f7f693aaf5dec044.yaml",RN+"psutil-dependancy-removed-bf5366f516d92378.yaml",RN+"symengine_1-c907ed541eeb9a02.yaml","releasenotes/notes/0.45/update-gate-map-visualizations-6ea907a0502fdc1a.yaml"],None)
add("Estimator.run no longer accepts a PauliList observable.","call",
 [T("qiskit.primitives.Estimator","run"),T("qiskit.primitives.BaseEstimator","run"),T("qiskit.primitives.BackendEstimator","run")],
 "Wrap: SparsePauliOp(pauli_list).",[RN+"dep-estimator-paulilist-ef2bb2865b66f012.yaml"],None,True,"Depends on argument type; no filter.")
json.dump({"breaking_changes":BCS},open("bc_final_list.json","w"),indent=1)
print(len(BCS))
