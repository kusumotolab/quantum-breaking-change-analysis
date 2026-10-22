import json, sys
bcs = []
RN = "releasenotes/notes/2.0/"
def T(fqn, member=None, unc=False):
    d = {"fqn": fqn, "member": member}
    if member is not None: d["uncertain"] = bool(unc)
    return d
def add(desc, ref, bct, typ, targets=None, adapt="", info="", af=None, **kw):
    co = {"type": typ}
    if targets is not None: co["targets"] = targets
    if af: co["argFilters"] = af
    co.update(kw)
    bcs.append({"Id": len(bcs), "Reference": ref, "BC_description": desc, "bc_type": bct,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfo": info, "RequireInfoFlag": bool(info)})
def mods(names): return [T(n) for n in names]
P = "qiskit.providers"
FP = "qiskit.providers.fake_provider"
TP = "qiskit.transpiler.passes"

add("Qiskit 2.0.0 removed Qiskit Pulse entirely: the qiskit.pulse package (verified: qiskit/pulse exists at 1.2.0, absent at 2.0.0), the pulse drawers qiskit.visualization.pulse_drawer / pulse_drawer_v2 (qiskit/visualization/pulse_v2 absent at 2.0.0) and ScheduleBlock QPY support. Pulse was deprecated in 1.3.",
    [RN+"remove-pulse-eb43f66499092489.yaml", RN+"remove-pulse-qpy-07a96673c8f10e38.yaml", "git diff 1.2.0 2.0.0 --stat -- qiskit/pulse"],
    None, "reference", mods(["qiskit.pulse", "qiskit.visualization.pulse_v2", "qiskit.visualization.pulse_drawer", "qiskit.visualization.pulse_drawer_v2"]),
    "No in-library replacement. Users needing pulse must stay on Qiskit < 2.0 (release note remove-pulse-eb43f66499092489). Pulse-drawing/schedule code has to be deleted or kept behind a version guard.")

add("The Qobj workflow was removed in 2.0.0: qiskit.qobj, the qiskit.assembler package, the qiskit.compiler.assemble function (also re-exported as qiskit.assemble), assemble_circuits/assemble_schedules/disassemble/RunConfig and Instruction.assemble. Deprecated in 1.2. Verified: qiskit/qobj, qiskit/assembler and qiskit/compiler/assembler.py exist at 1.2.0 and not at 2.0.0; qiskit.compiler.__init__ no longer exports assemble.",
    [RN+"remove-assemble-2d5d9cea4ca504f5.yaml", RN+"prepare-2.0.0-bab067ae93d40bb1.yaml"],
    None, "reference", mods(["qiskit.qobj", "qiskit.assembler", "qiskit.compiler.assemble", "qiskit.compiler.assembler", "qiskit.assemble"]) + [T("qiskit.circuit.Instruction", "assemble")],
    "Remove assemble()/Qobj usage: transpile circuits and pass them directly to backend.run() or to the primitives (BackendSamplerV2/BackendEstimatorV2, StatevectorSampler/Estimator). The notes name no 1:1 replacement for disassemble/RunConfig.",
    "Release notes state only that the Qobj pipeline is obsolete; no concrete per-call Before->After exists for disassemble() or RunConfig users.")

add("qiskit.compiler.schedule and qiskit.compiler.sequence (also qiskit.schedule / qiskit.sequence), qiskit.scheduler (schedule_circuit, sequence, ScheduleConfig) were removed with Pulse; deprecated in 1.3. Verified: qiskit/compiler/scheduler.py and qiskit/scheduler exist at 1.2.0, gone at 2.0.0; qiskit/__init__ at 2.0.0 imports only transpile from qiskit.compiler.",
    [RN+"remove-schedule-sequence-a6249577da8d1c86.yaml", RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],
    None, "reference", mods(["qiskit.compiler.schedule", "qiskit.compiler.sequence", "qiskit.compiler.scheduler", "qiskit.scheduler", "qiskit.schedule", "qiskit.sequence"]),
    "Removed with no proposed alternative (release note).")

add("The BackendV1 model was removed in 2.0.0: BackendV1, BackendV2Converter, convert_to_target, qiskit.providers.models.* (BackendConfiguration, BackendProperties, BackendStatus, PulseDefaults, ...) and the exceptions BackendPropertyError / BackendConfigurationError. Verified: qiskit/providers/models and backend_compat.py absent at 2.0.0; providers/__init__ no longer exports BackendV1/BackendV2Converter/convert_to_target; providers/exceptions.py no longer defines the two errors.",
    [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],
    None, "reference",
    mods([P+".BackendV1", P+".backend.BackendV1", P+".models", P+".BackendV2Converter", P+".convert_to_target", P+".backend_compat",
          P+".exceptions.BackendPropertyError", P+".exceptions.BackendConfigurationError", P+".BackendPropertyError", P+".BackendConfigurationError"]),
    "Port backends to BackendV2 (subclass qiskit.providers.BackendV2 and expose a Target). Configuration items are read from backend.target, e.g. backend.num_qubits / backend.target.operation_names instead of backend.configuration().",
    "The release note states BackendV2/Target supersede the models but gives no mapping for each removed models class (e.g. PulseDefaults, GateProperties).")

add("The abstract Provider and ProviderV1 base classes were removed in 2.0.0 (deprecated in 1.1). Verified: qiskit/providers/provider.py absent at 2.0.0 and no longer exported from qiskit.providers.",
    [RN+"remove_provider_abc-87b611c223311a40.yaml"],
    "class_removal", "reference", mods([P+".Provider", P+".ProviderV1", P+".provider"]),
    "Before: class MyProvider(ProviderV1): ... After: class MyProvider: ... (drop the parent) and keep/implement get_backend(self, name=None, **kwargs) as shown in the release note.")

fake_names = ["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1"]
add("All BackendV1-based fake backends were removed from qiskit.providers.fake_provider (deprecated in 1.2). Verified: __init__ at 1.2.0 imports these names from fake_backend, fake_qasm_backend, fake_pulse_backend, fake_openpulse_2q/3q, fake_1q and backends_v1; at 2.0.0 only GenericBackendV2 remains and those modules are absent.",
    [RN+"remove-fake-v1-backends-b66bc47886702904.yaml"],
    "class_removal", "reference",
    mods([FP+"."+n for n in fake_names] + [FP+".fake_backend", FP+".fake_qasm_backend", FP+".fake_pulse_backend", FP+".fake_openpulse_2q", FP+".fake_openpulse_3q", FP+".fake_1q", FP+".backends_v1"]),
    "Before: from qiskit.providers.fake_provider import Fake5QV1; backend = Fake5QV1() After: from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5) (replacement named in the release note).")

prim = ["Estimator","Sampler","BackendEstimator","BackendSampler","BaseEstimator","BaseSampler"]
add("Primitives V1 reference implementations and unversioned aliases were removed in 2.0.0 (deprecated in 1.2): qiskit.primitives.Estimator, Sampler, BackendEstimator, BackendSampler, and the aliases BaseEstimator / BaseSampler (also in qiskit.primitives.base), plus utils init_circuit, init_observable, final_measurement_mapping. Verified: qiskit/primitives/{estimator,sampler,backend_estimator,backend_sampler}.py absent at 2.0.0; primitives/__init__ and primitives/base/__init__ export only the V1/V2 versioned bases; primitives/utils.py lost the three helpers. BaseEstimatorV1/BaseSamplerV1 and result/job classes are kept.",
    [RN+"remove-v1-primitive-impl-65ef9518013a1778.yaml"],
    None, "reference",
    mods(["qiskit.primitives."+n for n in prim] + ["qiskit.primitives.base."+n for n in ("BaseEstimator","BaseSampler")] +
         ["qiskit.primitives.estimator", "qiskit.primitives.sampler", "qiskit.primitives.backend_estimator", "qiskit.primitives.backend_sampler",
          "qiskit.primitives.utils.init_circuit", "qiskit.primitives.utils.init_observable", "qiskit.primitives.utils.final_measurement_mapping"]),
    "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2; BaseEstimator/BaseSampler -> BaseEstimatorV1/BaseSamplerV1. These V2 classes use the PUB run interface and a different result type (PrimitiveResult), so call sites must change too. init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout + SparsePauliOp.apply_layout (or mthree.utils.final_measurement_mapping).")

add("The qiskit.circuit.classicalfunction module (ClassicalFunction, classical_function, BooleanExpression) was removed in 2.0.0 (deprecated in 1.4). Verified: qiskit/circuit/classicalfunction exists at 1.2.0 and is absent at 2.0.0.",
    [RN+"remove_classical_function-7d9057bc5c77d268.yaml", RN+"boolean_expression_update-39c19edbbe71ba0d.yaml"],
    None, "reference", mods(["qiskit.circuit.classicalfunction", "qiskit.circuit.classicalfunction.ClassicalFunction", "qiskit.circuit.classicalfunction.BooleanExpression", "qiskit.circuit.classicalfunction.classical_function"]),
    "Use PhaseOracleGate / BitFlipOracleGate (qiskit.circuit.library) built from a string boolean expression; BooleanExpression is superseded by BitFlipOracleGate (release note). BitFlipOracleGate acts on one extra qubit.")

add("PhaseOracle.__init__ no longer takes a `synthesizer` argument and `expression` must be a str (ClassicalElement/ClassicalFunction no longer accepted). Verified: 1.2.0 signature (expression: Union[str, ClassicalElement], synthesizer=None, var_order=None); 2.0.0 signature (expression: str, var_order=None). PhaseOracleGate was added as the forward alternative.",
    [RN+"boolean_expression_update-39c19edbbe71ba0d.yaml", "qiskit/circuit/library/phase_oracle.py"],
    "optional_param_removal", "call", [T("qiskit.circuit.library.PhaseOracle", "__init__"), T("qiskit.circuit.library.phase_oracle.PhaseOracle", "__init__")],
    "Before: PhaseOracle(expr, synthesizer=f) After: PhaseOracle(expr) with expr a string; or PhaseOracleGate(expr). Positional var_order moves from index 2 to 1.")

add("The internal function qiskit.circuit.add_control.add_control was removed (qiskit/circuit/add_control.py exists at 1.2.0, absent at 2.0.0).",
    [RN+"private-add_control-2367872c0f7136c4.yaml"],
    "method_removal", "reference", mods(["qiskit.circuit.add_control"]),
    "Before: add_control(SomeGate(...), n) After: SomeGate(...).control(n) (Gate.control).")

add("qiskit.result.mitigation was removed (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator and utils); deprecated in 1.3. Verified: qiskit/result/mitigation absent at 2.0.0 and no longer exported from qiskit.result.",
    [RN+"remove-result-mitigators-e9b97fb2f9349b1c.yaml"],
    "class_removal", "reference", mods(["qiskit.result.mitigation"] + ["qiskit.result."+n for n in ("LocalReadoutMitigator","CorrelatedReadoutMitigator","BaseReadoutMitigator")]),
    "No Qiskit alternative; the release note points to the mthree add-on (qiskit-addon-mthree).")

pas = ["CXCancellation","StochasticSwap","ASAPSchedule","ALAPSchedule","DynamicalDecoupling","AlignMeasures"]
add("Legacy transpiler passes removed in 2.0.0: CXCancellation (use InverseCancellation([CXGate()])), StochasticSwap and the 'stochastic' routing plugin (use SabreSwap / routing_method='sabre'), and the legacy scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures (use ALAPScheduleAnalysis, ASAPScheduleAnalysis, PadDynamicalDecoupling, ConstrainedReschedule). Verified: names exported from qiskit.transpiler.passes at 1.2.0 are absent at 2.0.0; modules cx_cancellation.py, stochastic_swap.py, scheduling/dynamical_decoupling.py absent.",
    [RN+"remove_cxcancellation_11937-1d225c4331b7b4e2.yaml", RN+"remove-stochastic-swap-88e2d6be4c0d5713.yaml", RN+"drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml"],
    "class_removal", "reference",
    mods([TP+"."+n for n in pas] + [TP+".optimization.CXCancellation", TP+".routing.StochasticSwap", TP+".scheduling.ASAPSchedule", TP+".scheduling.ALAPSchedule", TP+".scheduling.DynamicalDecoupling", TP+".scheduling.AlignMeasures", TP+".scheduling.alignments.AlignMeasures"]),
    "CXCancellation() -> InverseCancellation([CXGate()]); StochasticSwap -> SabreSwap; routing_method='stochastic' -> 'sabre'; ASAPSchedule/ALAPSchedule -> ASAPScheduleAnalysis/ALAPScheduleAnalysis (analysis passes, need TimeUnitConversion and a padding pass such as PadDelay); DynamicalDecoupling -> PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule. The scheduling replacements have different constructor signatures (target/durations), so a drop-in rename is not enough.",
    "String usages such as routing_method='stochastic' cannot be located by a name pattern; the replacement scheduling passes have different constructors and the notes do not give per-argument mappings.")

add("Pulse-related transpiler passes and helpers removed: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle, rzx_templates, and qiskit.transpiler.passes.calibration. Verified: qiskit/transpiler/passes/calibration absent at 2.0.0, optimization/echo_rzx_weyl_decomposition.py and normalize_rx_angle.py absent, names no longer exported.",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],
    "class_removal", "reference",
    mods([TP+"."+n for n in ("PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates")] +
         [TP+".calibration", TP+".scheduling.ValidatePulseGates", TP+".optimization.EchoRZXWeylDecomposition", TP+".optimization.NormalizeRXAngle"]),
    "No replacement (Pulse removed). Delete the pass from pass-manager definitions.")

add("The decorators qiskit.utils.deprecate_function and qiskit.utils.deprecate_arguments were removed (deprecated since 0.24). Verified: defined in utils/deprecation.py and exported from qiskit.utils at 1.2.0, absent at 2.0.0.",
    [RN+"deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"],
    "method_removal", "reference", mods(["qiskit.utils.deprecate_function", "qiskit.utils.deprecate_arguments", "qiskit.utils.deprecation.deprecate_function", "qiskit.utils.deprecation.deprecate_arguments"]),
    "@deprecate_function -> @deprecate_func; @deprecate_arguments -> @deprecate_arg (release note). The new decorators have different keyword arguments (e.g. since=, additional_msg=, pending=), which the note does not map one by one.",
    "The note names the replacements but their parameter lists differ; no per-argument mapping is given.")

QC = ["qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
add("Internal QuantumCircuit helpers removed (deprecated in 1.2): cast, cbit_argument_conversion, cls_instances, cls_prefix, qbit_argument_conversion. Verified: defined in quantumcircuit.py at 1.2.0, absent at 2.0.0.",
    [RN+"remove-circuit-cruft-30740668cf2f04e0.yaml"],
    "method_removal", "reference",
    [T(q, m, m != "cast") for q in QC for m in ("cast","cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion")],
    "No replacement is provided (release note); these were never intended as public API.")

cal = []
for q in QC: cal += [T(q, m, True) for m in ("calibrations","has_calibration_for","add_calibration")]
for q in ("qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"): cal += [T(q, m, True) for m in ("calibrations","has_calibration_for")]
for q in ("qiskit.dagcircuit.DAGDependency", "qiskit.dagcircuit.dagdependency.DAGDependency"): cal.append(T(q, "calibrations", True))
for q in ("qiskit.transpiler.Target", "qiskit.transpiler.target.Target"): cal += [T(q, m, True) for m in ("has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map")]
for q in ("qiskit.transpiler.InstructionProperties", "qiskit.transpiler.target.InstructionProperties"): cal.append(T(q, "calibration", True))
for q in (P+".BackendV2", P+".backend.BackendV2"): cal += [T(q, m, True) for m in ("instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel")]
add("Calibration / pulse attributes removed from the circuit and transpiler data model: QuantumCircuit.calibrations/has_calibration_for/add_calibration, DAGCircuit.calibrations/has_calibration_for, DAGDependency.calibrations, Target.has_calibration/get_calibration/instruction_schedule_map/update_from_instruction_schedule_map, InstructionProperties.calibration, and BackendV2.instruction_schedule_map/drive_channel/measure_channel/acquire_channel/control_channel. Verified by absence of the defs in 2.0.0 source (quantumcircuit.py, dagcircuit.py, dagdependency.py, target.py, providers/backend.py).",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml", RN+"remove-pulse-eb43f66499092489.yaml"],
    None, "reference", cal, "No replacement (Pulse removed).")

add("GenericBackendV2 lost its pulse arguments: `calibrate_instructions` (and the drive/measure/acquire/control channel attributes). Verified: 1.2.0 __init__ has calibrate_instructions, 2.0.0 __init__ does not. Later positional parameters shift.",
    [RN+"remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml", "qiskit/providers/fake_provider/generic_backend_v2.py"],
    "optional_param_removal", "call",
    [T(FP+".GenericBackendV2", "__init__"), T(FP+".generic_backend_v2.GenericBackendV2", "__init__")],
    "Drop the calibrate_instructions=... argument; there is no replacement.")

add("BasicSimulator.configuration() and BasicSimulator.run_experiment() were removed (configuration deprecated in 1.3; both tied to BackendV1/Qobj). Verified: both defs present in basic_simulator.py at 1.2.0 and absent at 2.0.0.",
    [RN+"remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml"],
    "method_removal", "call",
    [T(c+".BasicSimulator", m) for c in ("qiskit.providers.basic_provider", "qiskit.providers.basic_provider.basic_simulator", "qiskit.providers") for m in ("configuration","run_experiment")],
    "Use backend attributes or backend.target (e.g. backend.target.num_qubits, backend.num_qubits, backend.operation_names) instead of backend.configuration(). run_experiment has no replacement.")

INST = ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction", "qiskit.circuit.Gate", "qiskit.circuit.gate.Gate"]
add("Instruction/Gate classical-condition and duration members removed (deprecated in 1.3): `duration`, `unit`, `condition`, `c_if()`, `condition_bits()` (also InstructionSet.c_if). Verified: defs present in instruction.py and instructionset.py at 1.2.0, absent at 2.0.0. Also affects every subclass (standard gates).",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml"],
    None, "reference",
    [t for i in INST for t in (T(i, "duration"), T(i, "unit"), T(i, "condition"), T(i, "c_if", True), T(i, "condition_bits", True))] + [T("qiskit.circuit.InstructionSet", "c_if", True)],
    "Before: qc.x(0).c_if(creg, 1) After: with qc.if_test((creg, 1)): qc.x(0) (IfElseOp). Durations: set InstructionProperties.duration on a Target instead of Instruction.duration.",
    "`duration`, `unit` and `condition` are generic attribute names; matches on untraced receivers are not enabled so only receivers traced to Instruction/Gate classes are located.")

add("Instruction.__init__ no longer accepts `duration` and `unit` (deprecated 1.3). Verified: 1.2.0 signature (name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None); 2.0.0 signature (name, num_qubits, num_clbits, params, label=None). `label` moves from index 6 to 4.",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml", "qiskit/circuit/instruction.py"],
    "optional_param_removal", "call", [T("qiskit.circuit.Instruction", "__init__"), T("qiskit.circuit.instruction.Instruction", "__init__")],
    "Drop duration=/unit= when constructing Instruction (and super().__init__ calls in subclasses); set durations on a Target instead.")

add("DAGNode.sort_key was removed (deprecated 1.4). Verified: no sort_key attribute remains in dagnode.py / dag_node.rs at 2.0.0.",
    [RN+"remove-deprecated-sort-key-8921c52db826c8ba.yaml"],
    "field_removal", "read", [T(n, "sort_key", True) for n in ("qiskit.dagcircuit.DAGNode","qiskit.dagcircuit.DAGOpNode","qiskit.dagcircuit.DAGInNode","qiskit.dagcircuit.DAGOutNode")],
    "Reproduce the key manually: ','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs)) for op nodes, str(node.wire) for in/out nodes (release note).")

add("DAGOpNode(...) / DAGNode constructors no longer accept the `dag` keyword. Verified in crates/circuit/src/dag_node.rs: 1.2.0 signature (op, qargs=None, cargs=None, *, dag=None); 2.0.0 (op, qargs=None, cargs=None); DAGInNode/DAGOutNode wire constructors likewise.",
    [RN+"removal_13022-13f237b337e3d5fb.yaml", "crates/circuit/src/dag_node.rs"],
    "optional_param_removal", "call", [T("qiskit.dagcircuit.DAGOpNode", "__init__"), T("qiskit.dagcircuit.DAGInNode", "__init__"), T("qiskit.dagcircuit.DAGOutNode", "__init__"), T("qiskit.dagcircuit.DAGNode", "__init__")],
    "Remove the dag= argument (it had been ignored since 1.3).")

add("DAGCircuit.control_flow_op_nodes() now always returns a list; previously it returned None when there were none. Verified in the release note; behaviour sits in Rust (dag_circuit.rs). Callers that compare against None break silently.",
    [RN+"control-flow-op-nodes-ceece8c398bd30ee.yaml"],
    None, "call", [T("qiskit.dagcircuit.DAGCircuit", "control_flow_op_nodes", True)],
    "Before: if dag.control_flow_op_nodes() is None: ... After: nodes = dag.control_flow_op_nodes(); if not nodes: ...")

add("transpile() lost the arguments inst_map, backend_properties, instruction_durations and timing_constraints, and custom `basis_gates` entries not in the backend now raise ValueError; BackendV1 inputs are no longer accepted. Verified: 1.2.0 transpile signature includes inst_map, backend_properties, instruction_durations, timing_constraints; 2.0.0 does not. Because the removed parameters sit among positional ones, later positional arguments shift. (instruction_durations/timing_constraints were deprecated in 1.3; backend_properties and inst_map in 1.2/1.3.)",
    [RN+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", RN+"remove-backend-props-transpiler-64aa771784084313.yaml", RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],
    "optional_param_removal", "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile")],
    "Move the information into a Target: Target.from_configuration(basis_gates=..., num_qubits=..., coupling_map=..., instruction_durations=..., timing_constraints=..., custom_name_mapping=...) and pass target=. For custom basis gates use custom_name_mapping (release-note example).")

add("generate_preset_pass_manager() lost inst_map, backend_properties, instruction_durations and timing_constraints (and rejects custom basis gates); optimization_level became optional (default 2). Verified: 1.2.0 signature (optimization_level, backend, target, basis_gates, inst_map, coupling_map, instruction_durations, backend_properties, timing_constraints, ...) vs 2.0.0 (optimization_level=2, backend, target, basis_gates, coupling_map, initial_layout, ...). Positional parameters after basis_gates shift.",
    [RN+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", RN+"remove-backend-props-transpiler-64aa771784084313.yaml", RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"), T("qiskit.transpiler.generate_preset_pass_manager"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager")],
    "Build a Target (Target.from_configuration(...)) carrying the durations/timing constraints and pass target=.")

add("Other APIs lost BackendProperties/inst_map arguments: PassManagerConfig.__init__ (inst_map, backend_properties), Target.from_configuration (inst_map, backend_properties), generate_routing_passmanager (backend_properties), generate_translation_passmanager (backend_props). Verified against the 1.2.0 and 2.0.0 signatures in passmanager_config.py, target.py and preset_passmanagers/common.py (instruction_durations/timing_constraints remain on PassManagerConfig).",
    [RN+"remove-backend-props-transpiler-64aa771784084313.yaml", RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.PassManagerConfig", "__init__"), T("qiskit.transpiler.passmanager_config.PassManagerConfig", "__init__"),
     T("qiskit.transpiler.Target", "from_configuration"), T("qiskit.transpiler.target.Target", "from_configuration"),
     T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"), T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager"),
     T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"), T("qiskit.transpiler.preset_passmanagers.generate_translation_passmanager")],
    "Remove inst_map= / backend_properties= / backend_props=; put per-instruction errors and durations on the Target via Target.add_instruction (release note).")

add("Layout/synthesis passes dropped BackendProperties arguments: DenseLayout(backend_prop), VF2Layout(properties), VF2PostLayout(properties and coupling_map), UnitarySynthesis(backend_props). Verified: 2.0.0 DenseLayout.__init__(coupling_map=None, target=None), VF2Layout and VF2PostLayout have no `properties`, VF2PostLayout has no coupling_map; 1.2.0 had them.",
    [RN+"remove-backend-props-transpiler-64aa771784084313.yaml"],
    "optional_param_removal", "call",
    [T(TP+".DenseLayout","__init__"), T(TP+".VF2Layout","__init__"), T(TP+".VF2PostLayout","__init__"), T(TP+".UnitarySynthesis","__init__"),
     T(TP+".layout.DenseLayout","__init__"), T(TP+".layout.VF2Layout","__init__"), T(TP+".layout.VF2PostLayout","__init__"), T(TP+".synthesis.UnitarySynthesis","__init__")],
    "Pass target=Target(...) holding the gate errors/durations instead of backend_prop/properties/backend_props; VF2PostLayout(target=target).")

add("The default of generate_routing_passmanager's `seed_transpiler` changed from None to -1 (verified in common.py: 1.2.0 `seed_transpiler=None`, 2.0.0 `seed_transpiler=-1`). Callers that relied on the default now get a different VF2PostLayout seed behaviour. The old signature places seed_transpiler at index 5.",
    [RN+"vf2-order-3ef2b4ca5ebd0588.yaml", "qiskit/transpiler/preset_passmanagers/common.py"],
    "default_value_change", "call",
    [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"), T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager")],
    "To keep the old behaviour pass seed_transpiler=None explicitly.",
    af={"omits": [{"name": "seed_transpiler", "position": 5}]})

add("QuantumCircuit.measure_active() now names the classical register it creates `meas` instead of `measure` (the old name clashed with an OpenQASM keyword). Verified: _create_creg(..., 'measure') at 1.2.0 vs 'meas' at 2.0.0 in quantumcircuit.py.",
    [RN+"closes_12345-2356fd2d919e3f4a.yaml"],
    None, "call", [T(q, "measure_active") for q in QC],
    "Code looking up the register by name: before qc.cregs named 'measure'; after 'meas' (same as measure_all).")

draw = ["qiskit.visualization.circuit_drawer", "qiskit.visualization.circuit.circuit_visualization.circuit_drawer"]
add("Circuit drawers: the default of `idle_wires` changed from True to 'auto' (hides idle wires when the circuit has a layout). Verified in circuit_visualization.py: 1.2.0 `idle_wires: bool | None = None` with config default True; 2.0.0 `idle_wires: bool | str | None = None` with default 'auto'. Affects drawings of transpiled circuits that do not pass idle_wires.",
    [RN+"closes_12361-d3ea2c442a4a74a7.yaml", "qiskit/visualization/circuit/circuit_visualization.py"],
    "default_value_change", "call", [T(d) for d in draw] + [T(q, "draw") for q in QC],
    "Pass idle_wires=True explicitly to keep showing all wires.",
    af={"omits": [{"name": "idle_wires", "position": None}]})

bits = ["Bit","Register","Qubit","Clbit","AncillaQubit","QuantumRegister","ClassicalRegister","AncillaRegister"]
add("Bit, Register and their subclasses (Qubit, Clbit, AncillaQubit, QuantumRegister, ClassicalRegister, AncillaRegister) can no longer be subclassed (moved to Rust in 2.0.0). Client classes inheriting from them fail.",
    [RN+"add-bit-register-rust-979dd113aefb3563.yaml", "crates/circuit/src/bit.rs"],
    "base_class_removal", "subclass", [T("qiskit.circuit."+b) for b in bits],
    "No replacement; use composition or the existing Qubit/Clbit/registers directly. (The release note says subclassing was never supported.)")

add("The base Bit and Register classes can no longer be instantiated directly; also `is` identity between bits is no longer guaranteed. Release note add-bit-register-rust.",
    [RN+"add-bit-register-rust-979dd113aefb3563.yaml"],
    None, "call", [T("qiskit.circuit.Bit", "__init__"), T("qiskit.circuit.Register", "__init__")],
    "Use Qubit/Clbit and QuantumRegister/ClassicalRegister; compare with == instead of `is`.")

add("The `atomic_evolution` callable passed to ProductFormula, QDrift, LieTrotter and SuzukiTrotter has a new signature: (evol_circuit, pauli_op, time) appends in place instead of (pauli_op, time) -> QuantumCircuit. At 2.0.0 the docstring states the three-argument form (product_formula.py). Introduced in 1.3 and kept; the 1.2.0 source still takes the old form.",
    [RN+"fixes_13858-2dacfc0431c1a6ea.yaml", "releasenotes/notes/1.3/product-formula-improvements-1bc40650151cf107.yaml"],
    None, "call",
    [T("qiskit.synthesis."+c, "__init__") for c in ("ProductFormula","QDrift","LieTrotter","SuzukiTrotter")],
    "Before: def atomic_evolution(pauli_op, time): qc = QuantumCircuit(pauli_op.num_qubits); ...; return qc  After: def atomic_evolution(evol_circuit, pauli_op, time): ...append to evol_circuit in place.",
    "Whether a call site is affected depends on whether it passes atomic_evolution; no argument filter was written because it can be passed positionally and the break is value-dependent.")

add("BasePassManager.run reserves the keyword `property_set`; it can no longer be forwarded as a kwarg to a subclass's input conversion. Verified: 2.0.0 run(in_programs, callback, num_processes, *, property_set=None, **kwargs) vs 1.2.0 without it.",
    [RN+"pass-call-as-passmanager-7f874917b9b303f0.yaml", "qiskit/passmanager/passmanager.py"],
    "optional_param_addition", "call",
    [T("qiskit.passmanager.BasePassManager", "run", True), T("qiskit.transpiler.PassManager", "run"), T("qiskit.transpiler.StagedPassManager", "run")],
    "Rename any custom kwarg named property_set.",
    af={"keywords": ["property_set"]})

add("Custom translation-stage plugins must now respect Target gate directionality themselves (the preset pass managers no longer add fix-up passes), and the preset managers no longer populate the implicit `pre_optimization` stage. Source: translation-direction release note.",
    [RN+"translation-direction-40059e267f77e178.yaml"],
    None, "subclass", [T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
    "Append GateDirection(pass_manager_config.coupling_map, pass_manager_config.target) to the translation pass manager returned by the plugin (release-note example).",
    "Only translation-stage plugins are affected; the locator cannot tell the stage of a plugin subclass.")

add("QPY: QPY_COMPATIBILITY_VERSION raised from 10 to 13, so qpy.dump(..., version=N) with N < 13 can no longer be used; ScheduleBlock dump support removed. Verified: qiskit/qpy/common.py `QPY_COMPATIBILITY_VERSION = 10` at 1.2.0 and `= 13` at 2.0.0. (The note also says the minimum is enforced by dump; the exact exception raised was not verified in source.)",
    [RN+"qpy-missing-symengine-ee8265348c992ef3.yaml", RN+"remove-pulse-qpy-07a96673c8f10e38.yaml", "qiskit/qpy/common.py"],
    None, "call", [T("qiskit.qpy.dump"), T("qiskit.qpy.interface.dump")],
    "Do not request version < 13; payloads for Qiskit 1.3/1.4 readers can use version=13.",
    "The 2.0.0 error raised for version < 13 was not checked in source; the filter is left off because version may be positional.")

add("Environment: Qiskit 2.0 requires a 64-bit platform (no i686 / 32-bit Windows wheels), Python >= 3.9 (raised from 3.8 in 1.3; pyproject requires-python >=3.9 at 2.0.0), and sympy/symengine are no longer guaranteed installed: ParameterExpression.sympify and loading QPY v1-12 payloads can raise MissingOptionalLibrary.",
    [RN+"64-bit-only-4132f330ec7804b3.yaml", RN+"qpy-missing-symengine-ee8265348c992ef3.yaml", "releasenotes/notes/1.3/py3.9-min-now-c9781484a0eb288e.yaml"],
    None, "environment", None,
    "Run on 64-bit Python >= 3.9; install sympy (and symengine 0.11/0.13 for old QPY payloads) explicitly if used.",
    "Which of the optional libraries stay hard requirements in 2.0.0 was not cross-checked against requirements.txt (output ambiguous).")

add("Silent behaviour changes without a statically locatable API: UnitaryGate objects in circuits are no longer shared references and CircuitInstruction.params no longer contains the matrix (unitary-gate-rs); BlueprintCircuit.copy_empty_like (NLocal, ZZFeatureMap, ...) returns a plain QuantumCircuit (fix-blueprint-copy-empty); Bit/DAGNode identity semantics. Recorded for review; not locatable.",
    [RN+"unitary-gate-rs-e51f0928d053accd.yaml", RN+"fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml", "releasenotes/notes/1.3/dag-oxide-60b3d7219cb21703.yaml"],
    None, "environment", None,
    "UnitaryGate: use circuit.matrix / op.params; to mutate use qc.data[i] = qc.data[i].replace(operation=new_op). copy_empty_like: treat result as QuantumCircuit.",
    "Receivers cannot be traced statically (generic members such as .params / .copy_empty_like), so no pattern was written; sources are release notes only.")

json.dump({"breaking_changes": bcs}, open(sys.argv[1], "w"), indent=2)
print(len(bcs))
