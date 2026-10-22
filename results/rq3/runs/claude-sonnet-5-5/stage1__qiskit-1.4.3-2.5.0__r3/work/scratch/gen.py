import json
N='releasenotes/notes/'
bcs=[]
def T(fqn,member=None,unc=False):
    d={"fqn":fqn,"member":member}
    if member is not None: d["uncertain"]=bool(unc)
    return d
def add(desc,refs,bc_type,otype,targets=None,adapt="",req=False,reqinfo="",filters=None,modules=None):
    co={"type":otype}
    if targets is not None: co["targets"]=targets
    if filters: co["argFilters"]=filters
    if modules: co["moduleName"]=modules
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":refs,"bc_type":bc_type,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfoFlag":req,"RequireInfo":reqinfo})
R=lambda f:N+f
mods=lambda *a:[T(x) for x in a]

add("Qiskit 2.0.0 removed assemble() and the Qobj assembler: qiskit.compiler.assemble (also the top-level qiskit.assemble), qiskit.compiler.assembler, the qiskit.assembler package (assemble_circuits, assemble_schedules, disassemble, RunConfig) and Instruction.assemble. Confirmed: qiskit/assembler/ and qiskit/compiler/assembler.py are absent at 2.5.0 and qiskit/__init__.py no longer imports assemble.",
 [R("2.0/remove-assemble-2d5d9cea4ca504f5.yaml"),"git diff 1.4.3 2.5.0 -- qiskit/__init__.py qiskit/compiler/__init__.py"],"method_removal","reference",
 mods("qiskit.assemble","qiskit.compiler.assemble","qiskit.compiler.assembler","qiskit.assembler")+[T("qiskit.circuit.Instruction","assemble")],
 "Before: qobj = assemble(transpiled_circuits); backend.run(qobj)  After: pass the QuantumCircuit objects directly to a BackendV2.run() or to the primitives (e.g. BackendSamplerV2); the notes state no Qobj is needed any more. Remove calls to Instruction.assemble() (no replacement given).")
add("Qiskit 2.0.0 removed the Qobj data structures (qiskit.qobj package: QasmQobj, PulseQobj, QobjHeader, QasmQobjInstruction, ... ). Confirmed qiskit/qobj is absent at 2.5.0. MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result.",
 [R("2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml")],"class_removal","reference",
 mods("qiskit.qobj"),
 "Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType  After: from qiskit.result import MeasLevel, MeasReturnType (exported at 2.5.0, qiskit/result/__init__.py). The other Qobj classes have no replacement; the notes say they are unnecessary for BackendV2.")
add("Qiskit 2.0.0 removed the BackendV1 model: qiskit.providers.BackendV1, the qiskit.providers.models package (BackendConfiguration, BackendProperties, BackendStatus, PulseDefaults, GateConfig, ...), qiskit.providers.backend_compat (BackendV2Converter, convert_to_target) and the exceptions BackendPropertyError / BackendConfigurationError. Confirmed: these modules/names are absent at 2.5.0 (qiskit/providers/models/*, backend_compat.py deleted). transpile, generate_preset_pass_manager, BackendSamplerV2, BackendEstimatorV2, plot_gate_map, plot_error_map and plot_circuit_layout no longer accept BackendV1 inputs.",
 [R("2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml")],"class_removal","reference",
 mods("qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1","qiskit.providers.models","qiskit.providers.backend_compat","qiskit.providers.BackendV2Converter","qiskit.providers.convert_to_target","qiskit.providers.BackendPropertyError","qiskit.providers.BackendConfigurationError","qiskit.providers.exceptions.BackendPropertyError","qiskit.providers.exceptions.BackendConfigurationError"),
 "Before: class MyBackend(BackendV1)  After: subclass BackendV2 and expose a Target (backend.target); individual configuration/property values are read from the Target (e.g. Target.add_instruction with InstructionProperties for errors/durations), as stated in the notes. No automatic converter exists any more.")
add("Qiskit 2.0.0 removed the abstract provider classes qiskit.providers.Provider and ProviderV1 (deprecated since 1.1). Confirmed qiskit/providers/provider.py deleted at 2.5.0.",
 [R("2.0/remove_provider_abc-87b611c223311a40.yaml")],"class_removal","reference",
 mods("qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"),
 "Before: class MyProvider(ProviderV1): ...  After: class MyProvider: ...  (drop the base class; optionally implement get_backend(name=None, **kwargs) yourself, as shown in the release note).")
add("Qiskit 2.0.0 removed the BackendV1-based fake backends from qiskit.providers.fake_provider: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1. Confirmed in qiskit/providers/fake_provider/__init__.py (1.4.3 imports them, 2.5.0 does not; files deleted).",
 [R("2.0/remove-fake-v1-backends-b66bc47886702904.yaml")],"class_removal","reference",
 mods(*["qiskit.providers.fake_provider."+n for n in "FakeBackend FakePulseBackend FakeQasmBackend Fake1Q FakeOpenPulse2Q FakeOpenPulse3Q Fake5QV1 Fake20QV1 Fake7QPulseV1 Fake27QPulseV1 Fake127QPulseV1".split()]+["qiskit.providers.fake_provider.fake_backend","qiskit.providers.fake_provider.fake_qasm_backend","qiskit.providers.fake_provider.fake_pulse_backend","qiskit.providers.fake_provider.fake_1q","qiskit.providers.fake_provider.fake_openpulse_2q","qiskit.providers.fake_provider.fake_openpulse_3q","qiskit.providers.fake_provider.backends_v1"]),
 "Before: backend = Fake5QV1()  After: backend = GenericBackendV2(num_qubits=5, ...) (qiskit.providers.fake_provider.GenericBackendV2, present at 2.5.0), as named in the release note.")
add("Qiskit 2.0.0 removed Qiskit Pulse entirely: the qiskit.pulse package, qiskit.scheduler package, compiler.schedule/sequence (also top-level qiskit.schedule / qiskit.sequence), qiskit.visualization.pulse_drawer / pulse_v2, and the pulse-calibration transpiler passes (PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle, rzx_templates; package qiskit.transpiler.passes.calibration). Confirmed: qiskit/pulse and qiskit/scheduler directories absent at 2.5.0, the passes deleted and not exported.",
 [R("2.0/remove-pulse-eb43f66499092489.yaml"),R("2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"),R("2.0/remove-schedule-sequence-a6249577da8d1c86.yaml")],"class_removal","reference",
 mods("qiskit.pulse","qiskit.scheduler","qiskit.schedule","qiskit.sequence","qiskit.compiler.schedule","qiskit.compiler.sequence","qiskit.compiler.scheduler","qiskit.compiler.sequencer","qiskit.visualization.pulse_drawer","qiskit.visualization.pulse_v2","qiskit.transpiler.passes.calibration")+mods(*["qiskit.transpiler.passes."+n for n in "PulseGates ValidatePulseGates RXCalibrationBuilder RZXCalibrationBuilder RZXCalibrationBuilderNoEcho EchoRZXWeylDecomposition NormalizeRXAngle rzx_templates".split()]),
 "No replacement exists; the notes state Pulse was removed with no proposed alternative (Qiskit versions < 2.0 keep it). Code must stop using pulse schedules/calibrations or stay on Qiskit 1.x.",
 req=True,reqinfo="Official notes give no migration for pulse features; fix depends on how the client used pulse.")
add("Qiskit 2.0.0 removed pulse/calibration members from core classes: QuantumCircuit.calibrations, add_calibration, has_calibration_for; DAGCircuit/DAGDependency calibrations; Target.has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map, Target.target_to_backend_properties; BackendV2.instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel; InstructionProperties(calibration=...). Confirmed absent at 2.5.0 (QuantumCircuit/Target/BackendV2 sources; InstructionProperties.__init__(duration, error)).",
 [R("2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"),R("2.0/remove-pulse-eb43f66499092489.yaml"),R("2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml")],"method_removal","reference",
 [T("qiskit.circuit.QuantumCircuit",m) for m in ("calibrations","add_calibration","has_calibration_for")]+
 [T("qiskit.transpiler.Target",m) for m in ("has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map","target_to_backend_properties")]+
 [T("qiskit.transpiler.target.Target",m) for m in ("has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map","target_to_backend_properties")]+
 [T("qiskit.providers.BackendV2",m) for m in ("instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel")]+
 [T("qiskit.dagcircuit.DAGCircuit",m) for m in ("calibrations","has_calibration_for")]+[T("qiskit.dagcircuit.DAGDependency","calibrations")],
 "No replacement; calibrations/pulse are gone. Use Target.add_instruction with InstructionProperties(duration, error) for per-gate timing/error data (from the notes).")
add("Qiskit 2.0.0: InstructionProperties no longer accepts a calibration argument (InstructionProperties.__init__(duration=None, error=None) at 2.5.0, calibration=None at 1.4.3).",
 [R("2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml")],"optional_param_removal","call",
 [T("qiskit.transpiler.InstructionProperties","__init__"),T("qiskit.transpiler.target.InstructionProperties","__init__")],
 "Before: InstructionProperties(duration=d, error=e, calibration=sched)  After: InstructionProperties(duration=d, error=e).")
add("Qiskit 2.0.0 removed qiskit.result.mitigation (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator, utils). Confirmed deleted at 2.5.0 and not exported from qiskit.result.",
 [R("2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml")],"class_removal","reference",
 mods("qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator","qiskit.result.BaseReadoutMitigator"),
 "Per the note there is no alternative in Qiskit; functionality moved to the external mthree package (qiskit-addon-mthree).")
add("Qiskit 2.0.0 removed the V1 primitive implementations and unversioned aliases: qiskit.primitives.Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator, BaseSampler, plus the utilities init_circuit, init_observable, final_measurement_mapping in qiskit.primitives.utils. BaseEstimatorV1/BaseSamplerV1 are kept. Confirmed: names absent from qiskit/primitives at 2.5.0 (the remaining 'Estimator'/'Sampler' hits are docs aliasing the V2 classes).",
 [R("2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml")],"class_removal","reference",
 mods(*["qiskit.primitives."+n for n in "Estimator Sampler BackendEstimator BackendSampler BaseEstimator BaseSampler".split()]+["qiskit.primitives.estimator","qiskit.primitives.sampler","qiskit.primitives.backend_estimator","qiskit.primitives.backend_sampler","qiskit.primitives.utils.init_circuit","qiskit.primitives.utils.init_observable","qiskit.primitives.utils.final_measurement_mapping"]),
 "Before: Estimator() / Sampler() / BackendEstimator(b) / BackendSampler(b)  After: StatevectorEstimator() / StatevectorSampler() / BackendEstimatorV2(b) / BackendSamplerV2(b). BaseEstimator/BaseSampler -> BaseEstimatorV1/BaseSamplerV1 (kept) or the V2 base classes. init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout with SparsePauliOp.apply_layout (or mthree.utils). NOTE: V2 primitives have a different call/result interface (PUBs, .data), not a drop-in.")
add("Qiskit 2.0.0 removed the qiskit.circuit.classicalfunction module (classical_function, ClassicalFunction, BooleanExpression, ClassicalElement), which depended on tweedledum. Confirmed qiskit/circuit/classicalfunction deleted at 2.5.0.",
 [R("2.0/remove_classical_function-7d9057bc5c77d268.yaml"),R("2.0/boolean_expression_update-39c19edbbe71ba0d.yaml")],"class_removal","reference",
 mods("qiskit.circuit.classicalfunction","qiskit.circuit.classicalfunction.BooleanExpression","qiskit.circuit.classicalfunction.classical_function"),
 "Use PhaseOracleGate or BitFlipOracleGate (qiskit.circuit.library) to build circuits from boolean expressions, per the note. BitFlipOracleGate replaces BooleanExpression synthesis.")
add("Qiskit 2.0.0 simplified PhaseOracle: the `synthesizer` parameter was removed and `expression` must be a string (PhaseOracle.__init__(expression, var_order=None) at 2.5.0; was (expression, synthesizer=None, var_order=None) at 1.4.3). PhaseOracle is deprecated in favour of PhaseOracleGate (2.2).",
 [R("2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"),R("2.2/deprecate-circuit-libraries-d39877bc0e962f05.yaml")],"required_param_removal","call",
 [T("qiskit.circuit.library.PhaseOracle","__init__"),T("qiskit.circuit.library.phase_oracle.PhaseOracle","__init__")],
 "Before: PhaseOracle(expr, synthesizer=s)  After: PhaseOracle(expr) with expr a str; or PhaseOracleGate(expr). Positional second argument is now var_order.")
add("Qiskit 2.0.0 removed deprecated transpiler passes: StochasticSwap (and the 'stochastic' routing plugin), CXCancellation, ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures, ConvertConditionsToIfOps. Confirmed deleted and unexported at 2.5.0.",
 [R("2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml"),R("2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml"),R("2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml"),R("2.0/remove-deadweight-5d68e3fa42fc19bd.yaml")],"class_removal","reference",
 mods(*["qiskit.transpiler.passes."+n for n in "StochasticSwap CXCancellation ASAPSchedule ALAPSchedule DynamicalDecoupling AlignMeasures ConvertConditionsToIfOps".split()]+["qiskit.transpiler.passes.routing.StochasticSwap","qiskit.transpiler.passes.routing.stochastic_swap","qiskit.transpiler.passes.optimization.CXCancellation","qiskit.transpiler.passes.scheduling.ASAPSchedule","qiskit.transpiler.passes.scheduling.ALAPSchedule","qiskit.transpiler.passes.scheduling.DynamicalDecoupling","qiskit.transpiler.passes.scheduling.AlignMeasures","qiskit.transpiler.passes.utils.ConvertConditionsToIfOps"]),
 "StochasticSwap -> SabreSwap (routing_method='stochastic' -> 'sabre'); CXCancellation -> InverseCancellation([CXGate()]); ASAPSchedule/ALAPSchedule -> ASAPScheduleAnalysis/ALAPScheduleAnalysis (+ PadDelay); DynamicalDecoupling -> PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule; ConvertConditionsToIfOps -> use IfElseOp directly. Scheduling analysis passes are two-pass (analysis + padding), not drop-in.")
add("Qiskit 2.0.0 removed the 'stochastic' routing_method value/plugin from transpile() and generate_preset_pass_manager(); passing routing_method='stochastic' now fails.",
 [R("2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml")],None,"call",
 [T("qiskit.compiler.transpile"),T("qiskit.transpile"),T("qiskit.compiler.transpiler.transpile"),T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),T("qiskit.transpiler.generate_preset_pass_manager")],
 "Before: transpile(qc, routing_method='stochastic', ...)  After: transpile(qc, routing_method='sabre', ...).",
 filters={"keywords":["routing_method"]})
add("Qiskit 2.0.0 removed the deprecated Instruction/Gate attributes `duration` and `unit` (constructor args and attributes), `condition`, and the methods c_if and condition_bits; InstructionSet.c_if also removed. Confirmed: Instruction.__init__(name, num_qubits, num_clbits, params, label=None) and Gate.__init__ lose duration/unit; c_if/condition_bits/InstructionSet.c_if absent at 2.5.0.",
 [R("2.0/remove-deadweight-5d68e3fa42fc19bd.yaml")],"method_removal","reference",
 [T("qiskit.circuit.Instruction","c_if",True),T("qiskit.circuit.Instruction","condition_bits",True),T("qiskit.circuit.InstructionSet","c_if",True),
  T("qiskit.circuit.Instruction","condition"),T("qiskit.circuit.Instruction","duration"),T("qiskit.circuit.Instruction","unit"),
  T("qiskit.circuit.Gate","c_if",True),T("qiskit.circuit.Gate","condition"),T("qiskit.circuit.Gate","duration"),T("qiskit.circuit.Gate","unit")],
 "Before: qc.x(0).c_if(clbit, 1)  After: with qc.if_test((clbit, True)): qc.x(0)  (IfElseOp builder, from the note). Durations: set InstructionProperties.duration on a Target instead of Instruction.duration (unit is always seconds in Target).")
add("Qiskit 2.0.0 removed the deprecated `dag` argument of DAGNode and subclasses (DAGOpNode(op, qargs, cargs, dag=None) -> DAGOpNode(op, qargs, cargs) at 2.5.0, crates/circuit/src/dag_node.rs) and the DAGNode.sort_key attribute.",
 [R("2.0/removal_13022-13f237b337e3d5fb.yaml"),R("2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml")],"optional_param_removal","call",
 [T("qiskit.dagcircuit.DAGOpNode","__init__"),T("qiskit.dagcircuit.DAGInNode","__init__"),T("qiskit.dagcircuit.DAGOutNode","__init__"),T("qiskit.dagcircuit.DAGNode","__init__")],
 "Before: DAGOpNode(op, qargs, cargs, dag=dag)  After: DAGOpNode(op, qargs, cargs). Replace node.sort_key with the helper in the release note (str(node.wire) for in/out nodes, else ','.join(f'{dag.find_bit(q).index:04d}' for q in chain(node.qargs, node.cargs))).",
 filters={"keywords":["dag"]})
add("Qiskit 2.0.0 removed the DAGNode.sort_key attribute (property deprecated in 1.4; no Python-visible sort_key in 2.5.0 dag_node.rs).",
 [R("2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml")],"field_removal","read",
 [T("qiskit.dagcircuit.DAGNode","sort_key"),T("qiskit.dagcircuit.DAGOpNode","sort_key"),T("qiskit.dagcircuit.DAGInNode","sort_key"),T("qiskit.dagcircuit.DAGOutNode","sort_key")],
 "Reproduce with: str(node.wire) for DAGInNode/DAGOutNode, otherwise ','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs)) (release note).")
add("Qiskit 2.0.0 DAGCircuit.control_flow_op_nodes() now always returns a list (empty list instead of None) — crates/circuit/src/dag_circuit.rs returns Option<Vec> at 1.4.3 and Vec at 2.5.0. Code checking `is None` breaks silently.",
 [R("2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml")],None,"call",
 [T("qiskit.dagcircuit.DAGCircuit","control_flow_op_nodes",True)],
 "Before: nodes = dag.control_flow_op_nodes(); if nodes is None: ...  After: if not nodes: ...  (works in 1.x and 2.x, per the note).")
add("DAGCircuit.substitute_node / substitute_node_with_dag: the `propagate_condition` argument was removed per the 2.0 release note, BUT source at 2.5.0 still accepts it (signature propagate_condition=None) and only emits a deprecation warning, ignoring the value. Recorded as deprecation-only: not a hard break.",
 [R("2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"),"git show 2.5.0:crates/circuit/src/dag_circuit.rs (lines ~2976, ~3247)"],None,"environment",None,
 "Drop the propagate_condition argument; it has no effect at 2.5.0 and warns.",
 req=True,reqinfo="Release note says removed but 2.5.0 source still accepts the keyword (warning only); not emitted as a locatable pattern.")
add("Qiskit 2.0.0 removed the QuantumCircuit helper methods cast, cbit_argument_conversion, cls_instances, cls_prefix and qbit_argument_conversion. Confirmed absent at 2.5.0.",
 [R("2.0/remove-circuit-cruft-30740668cf2f04e0.yaml")],"method_removal","reference",
 [T("qiskit.circuit.QuantumCircuit",m) for m in ("cast","cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion")],
 "No replacement is provided (internal helpers).")
add("Qiskit 2.0.0 made the internal qiskit.circuit.add_control.add_control function private (module renamed to qiskit/circuit/_add_control.py; add_control no longer importable from qiskit.circuit.add_control).",
 [R("2.0/private-add_control-2367872c0f7136c4.yaml")],"method_removal","reference",
 [T("qiskit.circuit.add_control.add_control"),T("qiskit.circuit.add_control")],
 "Before: add_control(SomeGate(...), n, ...)  After: SomeGate(...).control(n, ...) (Gate.control).")
add("Qiskit 2.0.0 removed the deprecate_function and deprecate_arguments decorators from qiskit.utils (qiskit.utils.deprecation); also qiskit.utils.deprecate_pulse* helpers.",
 [R("2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml")],"method_removal","reference",
 mods("qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments","qiskit.utils.deprecate_pulse"),
 "Before: @deprecate_function(...) / @deprecate_arguments(...)  After: @deprecate_func(...) / @deprecate_arg(...).")
add("Qiskit 2.0.0 removed the BasicSimulator methods `configuration` and `run_experiment` (confirmed absent at 2.5.0). BasicSimulator can also no longer simulate classical control flow based on c_if/condition.",
 [R("2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml")],"method_removal","reference",
 [T("qiskit.providers.basic_provider.BasicSimulator","configuration"),T("qiskit.providers.basic_provider.BasicSimulator","run_experiment"),T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator","configuration"),T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator","run_experiment")],
 "Read configuration elements from the backend directly or from backend.target.")
add("Qiskit 2.0.0 removed the backend_properties argument and BackendProperties support, plus the inst_map argument, from transpile(), generate_preset_pass_manager(), generate_routing_passmanager (backend_properties), generate_translation_passmanager (backend_props), PassManagerConfig (backend_properties, inst_map), Target.from_configuration (backend_properties, inst_map), and from passes DenseLayout (backend_prop), VF2Layout (properties), VF2PostLayout (properties, coupling_map), UnitarySynthesis (backend_props). Confirmed from signatures at both tags. transpile(): instruction_durations, timing_constraints also removed; transpile/generate_preset_pass_manager no longer accept custom basis gates via `basis_gates` names unknown to the target (ValueError).",
 [R("2.0/remove-backend-props-transpiler-64aa771784084313.yaml"),R("2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml"),R("2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml")],"optional_param_removal","call",
 [T("qiskit.compiler.transpile"),T("qiskit.transpile"),T("qiskit.compiler.transpiler.transpile"),
  T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),T("qiskit.transpiler.generate_preset_pass_manager"),T("qiskit.transpiler.preset_passmanagers.generate_pass_manager.generate_preset_pass_manager"),
  T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"),
  T("qiskit.transpiler.PassManagerConfig","__init__"),T("qiskit.transpiler.passmanager_config.PassManagerConfig","__init__"),
  T("qiskit.transpiler.Target","from_configuration"),T("qiskit.transpiler.target.Target","from_configuration"),
  T("qiskit.transpiler.passes.DenseLayout","__init__"),T("qiskit.transpiler.passes.VF2Layout","__init__"),T("qiskit.transpiler.passes.VF2PostLayout","__init__"),T("qiskit.transpiler.passes.UnitarySynthesis","__init__")],
 "Before: transpile(qc, backend_properties=props, instruction_durations=d, timing_constraints=t, inst_map=m)  After: pass target= (or backend=) built with Target.from_configuration(..., instruction_durations=..., timing_constraints=..., custom_name_mapping=...) and add per-gate errors/durations via Target.add_instruction. Pass-level: DenseLayout(coupling_map, target=target), VF2Layout(..., target=target), VF2PostLayout(target=target, ...), UnitarySynthesis(..., target=target). Positional order shifted after removals (e.g. transpile: coupling_map moved from index 4 to 3), so positional callers must be reviewed.",
 )
add("Qiskit 2.0.0 changed the default of generate_routing_passmanager's seed_transpiler from None to -1 (confirmed in qiskit/transpiler/preset_passmanagers/common.py).",
 [R("2.0/vf2-order-3ef2b4ca5ebd0588.yaml")],"default_value_change","call",
 [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
 "To keep old behaviour pass seed_transpiler=None explicitly.",
 filters={"omits":[{"name":"seed_transpiler","position":4}]})
add("Qiskit 2.0.0 PadDelay and PadDynamicalDecoupling: durations are no longer available from Instruction.duration, so these passes need either `target` or `durations`; without them they cannot determine durations (get_duration returns None). Also the timeline drawer (qiskit.visualization.timeline_drawer) now requires the `target` argument.",
 [R("2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"),"git show 2.5.0:qiskit/transpiler/passes/scheduling/padding/base_padding.py"],None,"call",
 [T("qiskit.transpiler.passes.PadDelay","__init__"),T("qiskit.transpiler.passes.PadDynamicalDecoupling","__init__"),T("qiskit.visualization.timeline_drawer")],
 "Before: PadDelay()  After: PadDelay(target=backend.target) or PadDelay(durations=InstructionDurations(...)); timeline_drawer(circuit, target=backend.target).",
 )
add("Qiskit 2.0.0 reserved the keyword `property_set` in BasePassManager.run (it can no longer be forwarded as a conversion kwarg) and the translation/routing plugin stage name 'default' is now reserved. Behavioural; not verified at pattern level.",
 [R("2.0/pass-call-as-passmanager-7f874917b9b303f0.yaml"),R("2.0/default-routing-e63e1bf5a1a78891.yaml"),R("2.0/default-translation-stage-9d0335e354751af0.yaml")],None,"environment",None,
 "Rename any custom plugin named 'default'; avoid passing a property_set kwarg to PassManager.run.",
 req=True,reqinfo="Not confirmed at the source level; no locatable API surface.")
add("Qiskit 2.0.0: Plugins for the translation stage must now respect gate directionality in the Target (the preset pass managers no longer append GateDirection fix-ups), and the preset pass managers no longer populate the 'pre_optimization' stage.",
 [R("2.0/translation-direction-40059e267f77e178.yaml")],None,"subclass",
 [T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
 "Before: pm = PassManager([...]); return pm  After: pm.append(GateDirection(pass_manager_config.coupling_map, pass_manager_config.target)) inside the custom translation plugin (release note example).")
add("Qiskit 2.0.0 changed the signature of ProductFormula atomic_evolution callbacks: the 2-argument form Callable[[Pauli|SparsePauliOp, float], QuantumCircuit] (deprecated 1.4) is no longer accepted; callbacks must be Callable[[QuantumCircuit, Pauli|SparsePauliOp, float], None] that append to the circuit. Confirmed in product_formula.py at both tags.",
 [R("2.0/fixes_13858-2dacfc0431c1a6ea.yaml")],None,"call",
 [T("qiskit.synthesis.ProductFormula","__init__"),T("qiskit.synthesis.LieTrotter","__init__"),T("qiskit.synthesis.SuzukiTrotter","__init__"),T("qiskit.synthesis.QDrift","__init__")],
 "Before: def evo(pauli, time): return QuantumCircuit...  After: def evo(circuit, pauli, time): circuit.append(...)/compose(...) (appends in place).",
 filters={"keywords":["atomic_evolution"]})
add("Qiskit 2.0.0 Result(): positional arguments in the constructor are disabled (Result.__init__(*, backend_name, backend_version, job_id, success, results, ...) at 2.5.0 vs *args at 1.4.3); qobj_id is no longer used.",
 [R("2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml")],"param_reordering","call",
 [T("qiskit.result.Result","__init__"),T("qiskit.result.result.Result","__init__")],
 "Before: Result(name, version, ...)  After: Result(backend_name=name, backend_version=version, ...).")
add("Qiskit 2.0.0 Bit and Register base classes can no longer be instantiated directly (rust-backed, docstring: 'cannot be instantiated directly'); the note also says they cannot be subclassed and are not comparable with `is`. Source check: the pyclass for Bit/Register at 2.5.0 still carries `subclass`, so the 'no subclassing' claim is not confirmed; only direct instantiation is recorded as pattern.",
 [R("2.0/add-bit-register-rust-979dd113aefb3563.yaml"),"git show 2.5.0:crates/circuit/src/bit.rs"],None,"call",
 [T("qiskit.circuit.Bit","__init__"),T("qiskit.circuit.Register","__init__")],
 "Use Qubit/Clbit and QuantumRegister/ClassicalRegister instead of Bit()/Register(). Replace `is` comparisons of bits/registers with ==.",
 req=True,reqinfo="Subclassing prohibition not confirmed in source (pyclass subclass flag present at 2.5.0).")
add("Qiskit 2.0.0 QPY: QPY_COMPATIBILITY_VERSION raised from 10 to 13 so qpy.dump(version<13) fails; serialization of ScheduleBlock removed; qpy.load may raise MissingOptionalLibrary for v10-12 payloads needing symengine/sympy. qpy.dump's use_symengine default also changed True->False (confirmed in qiskit/qpy/interface.py).",
 [R("2.0/qpy-missing-symengine-ee8265348c992ef3.yaml"),R("2.0/remove-pulse-qpy-07a96673c8f10e38.yaml")],"default_value_change","call",
 [T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump"),T("qiskit.qpy.load"),T("qiskit.qpy.interface.load")],
 "Do not request version<13 in qpy.dump; install symengine (0.11/0.13) to load old v10-12 payloads that need it.",
 req=True,reqinfo="Which dump/load calls are affected depends on QPY version used by the client; no argFilters written because condition not argument-decidable.")
add("Qiskit 2.0.0 made sympy and symengine optional: ParameterExpression.sympify, array_to_latex, Operator.draw (latex), SparsePauliOp.simplify with parameterized coefficients and TemplateOptimization raise MissingOptionalLibrary if sympy is absent (sympy no longer installed by default from 2.1; symengine dropped in 2.1). Also python-dateutil no longer installed (2.1).",
 [R("2.0/qpy-missing-symengine-ee8265348c992ef3.yaml"),R("2.1/no-sympy-19687d5ca814042c.yaml"),R("2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml"),R("2.1/no-dateutil-ca2ca5f5a75fbb22.yaml")],None,"environment",None,
 "Add sympy / symengine / python-dateutil explicitly to the client's dependencies when it uses the listed features.")
add("Environment requirements raised between 1.4.3 and 2.5.0: 64-bit platform only (2.0), Python >= 3.10 (2.3), NumPy >= 2.0 (2.5), manylinux_2_28 / glibc >= 2.28 (2.4), macOS x86_64 demoted to tier 2 (2.3), build MSRV Rust 1.85 (2.2).",
 [R("2.0/64-bit-only-4132f330ec7804b3.yaml"),R("2.3/drop-python3.9-6aedf82b4aa9ad54.yaml"),R("2.5/bump-numpy-1d0810023b17c90c.yaml"),R("2.4/bump-manylinux-1e139c60ca73b7b4.yaml")],None,"environment",None,
 "Ensure Python >= 3.10, NumPy >= 2.0, a 64-bit platform.")
add("Qiskit 2.1 changed SolovayKitaev defaults and serialization: SolovayKitaev.__init__ recursion_degree default 3 -> 5 (confirmed at both tags) and new depth=12 default; basic-approximation files are saved in a new binary format (2.1) that changed again in 2.4 (files saved with <=2.3 not loadable with >=2.4 per note, legacy .npy loading deprecated).",
 [R("2.1/sk-rust-cfd5b85115e7e858.yaml"),R("2.4/upgrade_solovay_kitaev_serialization-8435ea81163255fa.yaml"),R("2.3/deprecate-sk-legacy-format-7e2770aa302ce6d3.yaml")],"default_value_change","call",
 [T("qiskit.transpiler.passes.SolovayKitaev","__init__"),T("qiskit.transpiler.passes.synthesis.SolovayKitaev","__init__"),T("qiskit.synthesis.SolovayKitaevDecomposition","__init__"),T("qiskit.synthesis.SolovayKitaevDecomposition","save_basic_approximations"),T("qiskit.synthesis.SolovayKitaevDecomposition","load_basic_approximations"),T("qiskit.synthesis.generate_basic_approximations")],
 "Pass recursion_degree=3 explicitly to keep the previous default; regenerate stored basic-approximation files with the running Qiskit version.",
 req=True,reqinfo="Release note quotes depth/reps defaults not literally present in the 1.4.3 signature; only recursion_degree 3->5 confirmed from source.")
add("Qiskit 2.2 changed qs_decomposition defaults: opt_a1 and opt_a2 now default to None (auto-choose) instead of True (confirmed in qiskit/synthesis/unitary/qsd.py).",
 [R("2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml")],"default_value_change","call",
 [T("qiskit.synthesis.qs_decomposition"),T("qiskit.synthesis.unitary.qsd.qs_decomposition")],
 "To restore previous behaviour pass opt_a1=True, opt_a2=True explicitly.",
 filters={"omits":[{"name":"opt_a1","position":1}]})
add("Qiskit 2.3 changed QuantumCircuit.control default annotated False -> None, and Gate.control / *.control methods no longer return an AnnotatedOperation when annotated=True and a native controlled class exists (MCX family in 2.2; H, S, Sdg, U3, Y, Z, SX, RX, RY, RZ, Swap, CZ, Phase etc. in 2.3).",
 [R("2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml"),R("2.2/fix-controlled-mcx-gates-6972270a555fe418.yaml")],"default_value_change","call",
 [T("qiskit.circuit.QuantumCircuit","control")],
 "Behavioural: code asserting isinstance(result, AnnotatedOperation) after .control(..., annotated=True) must be updated; the circuit semantics are unchanged.",
 req=True,reqinfo="Per-gate behaviour change on Gate.control for many classes; only QuantumCircuit.control default is a pattern.")
add("Qiskit 2.0.0 BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit instead of a BlueprintCircuit (release note #13535). Qiskit 2.1 also deprecates all QuantumCircuit subclasses in the circuit library (removal planned for 3.0, not a break here).",
 [R("2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml")],None,"call",
 [T("qiskit.circuit.library.BlueprintCircuit","copy_empty_like",True),T("qiskit.circuit.library.blueprintcircuit.BlueprintCircuit","copy_empty_like")],
 "Code relying on the BlueprintCircuit type of the result must call .copy() (still a BlueprintCircuit) instead.")
add("Qiskit 2.3 ControlFlowOp (IfElseOp, WhileLoopOp, ForLoopOp, SwitchCaseOp, BoxOp) internal representation moved to Rust: operations stored in a circuit are not the same Python object that was added and in-place mutation is lost unless re-assigned (DAGCircuit.substitute_node); blocks no longer track name/metadata. The same applies to UnitaryGate (2.0).",
 [R("2.3/control-flow-rs-639506776f571c86.yaml"),R("2.0/unitary-gate-rs-e51f0928d053accd.yaml")],None,"environment",None,
 "Re-assign mutated operations: qc.data[i] = qc.data[i].replace(operation=op), or dag.substitute_node(node, op).",
 req=True,reqinfo="Behavioural aliasing change with no locatable API signature.")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=1)
print(len(bcs))
