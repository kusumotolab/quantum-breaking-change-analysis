import json
N="releasenotes/notes/"
bcs=[]
def add(desc, ref, typ, targets, adapt, bc_type=None, ctype="reference", filt=None, req="", extra=None):
    t=[]
    for x in targets:
        if isinstance(x,str): t.append({"fqn":x,"member":None})
        else:
            d={"fqn":x[0],"member":x[1]}
            d["uncertain"]=bool(len(x)>2 and x[2])
            t.append(d)
    co={"type":ctype,"targets":t}
    if filt: co["argFilters"]=filt
    bcs.append({"Id":len(bcs),"Reference":ref,"BC_description":desc,"bc_type":bc_type,
      "Changed_object":co,"Adaptation_method":adapt,"RequireInfo":req,"RequireInfoFlag":bool(req)})

P="Removed in Qiskit 2.0.0. "
add(P+"The whole qiskit.pulse package (Qiskit Pulse), qiskit.visualization.pulse_drawer / pulse_v2, qiskit.scheduler (sequence, schedule_circuit, ScheduleConfig) and the pulse-related qiskit.compiler.schedule/sequence were deleted; confirmed absent at tag 2.5.0 (qiskit/pulse, qiskit/scheduler, qiskit/visualization/pulse_v2, qiskit/compiler/scheduler.py, sequencer.py).",
 [N+"2.0/remove-pulse-eb43f66499092489.yaml (upgrade)",N+"2.0/remove-schedule-sequence-a6249577da8d1c86.yaml",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],
 None,["qiskit.pulse","qiskit.scheduler","qiskit.compiler.schedule","qiskit.compiler.sequence","qiskit.compiler.scheduler","qiskit.compiler.sequencer","qiskit.visualization.pulse_v2","qiskit.visualization.pulse_drawer","qiskit.utils.deprecate_pulse"],
 "No replacement in Qiskit 2.0+; Pulse is only available in Qiskit < 2.0 (release note). Remove pulse/schedule usage or pin the pulse-using code to Qiskit 1.x.","class_removal")
add(P+"qiskit.assembler (assemble_circuits, assemble_schedules, disassemble, RunConfig) and qiskit.compiler.assemble were removed together with Qobj. Confirmed: qiskit/assembler and qiskit/compiler/assembler.py absent at 2.5.0.",
 [N+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml"],None,["qiskit.assembler","qiskit.compiler.assemble","qiskit.compiler.assembler"],
 "No replacement; Qobj is obsolete: transpile circuits and use the primitives / BackendV2.run directly (release note).","method_removal")
add(P+"The Qobj model (qiskit.qobj: QasmQobj, PulseQobj, QobjHeader, ... ) was removed. MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result (qiskit.result.models).",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],None,["qiskit.qobj"],
 "Replace 'from qiskit.qobj.utils import MeasLevel, MeasReturnType' with 'from qiskit.result import MeasLevel, MeasReturnType'. Other Qobj classes have no replacement.","class_removal")
add(P+"BackendV1 and the whole BackendV1 workflow were removed: qiskit.providers.BackendV1, qiskit.providers.models (BackendConfiguration, BackendProperties, BackendStatus, PulseDefaults, GateConfig, ...), BackendV2Converter and convert_to_target (qiskit.providers.backend_compat), plus BackendPropertyError/BackendConfigurationError. Confirmed absent at 2.5.0 (qiskit/providers/backend_compat.py and qiskit/providers/models deleted, BackendV1 not in qiskit/providers/__init__.py).",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],None,
 ["qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1","qiskit.providers.models","qiskit.providers.BackendV2Converter","qiskit.providers.convert_to_target","qiskit.providers.backend_compat","qiskit.providers.exceptions.BackendPropertyError","qiskit.providers.exceptions.BackendConfigurationError","qiskit.providers.BackendPropertyError","qiskit.providers.BackendConfigurationError"],
 "Before: class MyBackend(BackendV1) ... After: implement BackendV2 (qiskit.providers.BackendV2) with a Target; read configuration from backend.target instead of BackendConfiguration/BackendProperties.","class_removal")
add(P+"The abstract base classes Provider and ProviderV1 were removed (deprecated since 1.1.0). Confirmed qiskit/providers/provider.py absent at 2.5.0.",
 [N+"2.0/remove_provider_abc-87b611c223311a40.yaml"],None,["qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"],
 "Before: class MyProvider(ProviderV1): ... After: class MyProvider: (no base class) and implement backends() and, if needed, get_backend(self, name=None, **kwargs) that calls self.backends(name, **kwargs) and raises QiskitBackendNotFoundError unless exactly one matches.","class_removal")
add(P+"All BackendV1-based fake backends and fake-backend infrastructure were removed from qiskit.providers.fake_provider (FakeBackend, FakeQasmBackend, FakePulseBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1; modules backends_v1, utils). Only GenericBackendV2 remains in the package at 2.5.0.",
 [N+"2.0/remove-fake-v1-backends-b66bc47886702904.yaml"],None,
 ["qiskit.providers.fake_provider.FakeBackend","qiskit.providers.fake_provider.FakeQasmBackend","qiskit.providers.fake_provider.FakePulseBackend","qiskit.providers.fake_provider.Fake1Q","qiskit.providers.fake_provider.FakeOpenPulse2Q","qiskit.providers.fake_provider.FakeOpenPulse3Q","qiskit.providers.fake_provider.Fake5QV1","qiskit.providers.fake_provider.Fake20QV1","qiskit.providers.fake_provider.Fake7QPulseV1","qiskit.providers.fake_provider.Fake27QPulseV1","qiskit.providers.fake_provider.Fake127QPulseV1","qiskit.providers.fake_provider.fake_backend","qiskit.providers.fake_provider.fake_qasm_backend","qiskit.providers.fake_provider.fake_pulse_backend","qiskit.providers.fake_provider.fake_1q","qiskit.providers.fake_provider.fake_openpulse_2q","qiskit.providers.fake_provider.fake_openpulse_3q","qiskit.providers.fake_provider.backends_v1","qiskit.providers.fake_provider.utils"],
 "Use qiskit.providers.fake_provider.GenericBackendV2(num_qubits=..., coupling_map=...) (release note names it as the replacement in tests).","class_removal")
add(P+"Primitive V1 implementations and the unversioned aliases were removed from qiskit.primitives: Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator, BaseSampler. The explicit BaseEstimatorV1/BaseSamplerV1 remain. Confirmed in qiskit/primitives/__init__.py and base/__init__.py at 2.5.0.",
 [N+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"],None,
 ["qiskit.primitives.Estimator","qiskit.primitives.Sampler","qiskit.primitives.BackendEstimator","qiskit.primitives.BackendSampler","qiskit.primitives.BaseEstimator","qiskit.primitives.BaseSampler","qiskit.primitives.estimator","qiskit.primitives.sampler","qiskit.primitives.backend_estimator","qiskit.primitives.backend_sampler","qiskit.primitives.base.BaseEstimator","qiskit.primitives.base.BaseSampler","qiskit.primitives.base.base_estimator.BaseEstimator","qiskit.primitives.base.base_sampler.BaseSampler"],
 "Estimator -> StatevectorEstimator, Sampler -> StatevectorSampler, BackendEstimator -> BackendEstimatorV2, BackendSampler -> BackendSamplerV2 (from the release note). V2 primitives use a different run() interface (PUBs: run([(circuit, observables, params)]) and result.data), so call sites need adapting. BaseEstimator/BaseSampler -> BaseEstimatorV2/BaseSamplerV2 (or V1 aliases explicitly).","class_removal",
 req="")
add(P+"Helper functions used only by the V1 primitives were removed from qiskit.primitives.utils: init_circuit, init_observable, final_measurement_mapping.",
 [N+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"],None,
 ["qiskit.primitives.utils.init_circuit","qiskit.primitives.utils.init_observable","qiskit.primitives.utils.final_measurement_mapping"],
 "init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout and SparsePauliOp.apply_layout (or mthree.utils.final_measurement_mapping).","method_removal")
add(P+"qiskit.result.mitigation (LocalReadoutMitigator, CorrelatedReadoutMitigator and utils) was removed. Confirmed qiskit/result/mitigation absent at 2.5.0.",
 [N+"2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml"],None,
 ["qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator"],
 "No alternative in Qiskit; use the mthree package (https://github.com/Qiskit/qiskit-addon-mthree).","class_removal")
add(P+"qiskit.circuit.classicalfunction (classical_function, ClassicalFunction, BooleanExpression, ClassicalElement, tweedledum based) was removed. A new BooleanExpression exists only in qiskit.synthesis.boolean with a different interface.",
 [N+"2.0/remove_classical_function-7d9057bc5c77d268.yaml",N+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],None,
 ["qiskit.circuit.classicalfunction","qiskit.circuit.classical_function"],
 "Use PhaseOracleGate / BitFlipOracleGate (qiskit.circuit.library) to build circuits from boolean expression strings, as named in the release notes.","class_removal")
add(P+"PhaseOracle.__init__ no longer accepts the 'synthesizer' parameter (signature (expression, synthesizer=None, var_order=None) became (expression, var_order=None)), and expression can only be a str or the new BooleanExpression; ClassicalElement is gone. A positional var_order shifts.",
 [N+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml"],"optional_param_removal",
 [("qiskit.circuit.library.PhaseOracle","__init__"),("qiskit.circuit.library.phase_oracle.PhaseOracle","__init__")],
 "Before: PhaseOracle(expr, synthesizer=f, var_order=o) After: PhaseOracle(expr, var_order=o) (or PhaseOracleGate / BitFlipOracleGate).",ctype="call")
add(P+"The transpiler passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling and AlignMeasures were removed (deprecated), along with scheduling.base_scheduler.",
 [N+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],None,
 ["qiskit.transpiler.passes.ASAPSchedule","qiskit.transpiler.passes.ALAPSchedule","qiskit.transpiler.passes.DynamicalDecoupling","qiskit.transpiler.passes.AlignMeasures","qiskit.transpiler.passes.scheduling.ASAPSchedule","qiskit.transpiler.passes.scheduling.ALAPSchedule","qiskit.transpiler.passes.scheduling.DynamicalDecoupling","qiskit.transpiler.passes.scheduling.AlignMeasures","qiskit.transpiler.passes.scheduling.asap","qiskit.transpiler.passes.scheduling.alap","qiskit.transpiler.passes.scheduling.dynamical_decoupling","qiskit.transpiler.passes.scheduling.base_scheduler","qiskit.transpiler.passes.scheduling.alignments.align_measures","qiskit.transpiler.passes.scheduling.alignments.AlignMeasures"],
 "ASAPSchedule -> ASAPScheduleAnalysis, ALAPSchedule -> ALAPScheduleAnalysis, DynamicalDecoupling -> PadDynamicalDecoupling, AlignMeasures -> ConstrainedReschedule (names from the release note; the Analysis passes are followed by PadDelay/PadDynamicalDecoupling, which now require target= or durations=).","class_removal")
add(P+"CXCancellation was removed.",[N+"2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml"],None,
 ["qiskit.transpiler.passes.CXCancellation","qiskit.transpiler.passes.optimization.CXCancellation","qiskit.transpiler.passes.optimization.cx_cancellation"],
 "Before: CXCancellation() After: InverseCancellation([CXGate()]).","class_removal")
add(P+"StochasticSwap and its routing plugin 'stochastic' were removed.",[N+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml"],None,
 ["qiskit.transpiler.passes.StochasticSwap","qiskit.transpiler.passes.routing.StochasticSwap","qiskit.transpiler.passes.routing.stochastic_swap"],
 "Use SabreSwap; transpile(routing_method='stochastic') -> routing_method='sabre'.","class_removal")
add(P+"The transpiler pass ConvertConditionsToIfOps was removed together with Instruction.condition.",[N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],None,
 ["qiskit.transpiler.passes.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.convert_conditions_to_if_ops"],
 "Use IfElseOp (QuantumCircuit.if_test) directly to condition operations.","class_removal")
add(P+"Pulse/calibration transpiler passes were removed: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle (release note spells NoramlizeRXAngle), rzx_templates. Package qiskit/transpiler/passes/calibration is deleted at 2.5.0.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],None,
 ["qiskit.transpiler.passes.calibration","qiskit.transpiler.passes.PulseGates","qiskit.transpiler.passes.ValidatePulseGates","qiskit.transpiler.passes.RXCalibrationBuilder","qiskit.transpiler.passes.RZXCalibrationBuilder","qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho","qiskit.transpiler.passes.EchoRZXWeylDecomposition","qiskit.transpiler.passes.NormalizeRXAngle","qiskit.transpiler.passes.NoramlizeRXAngle","qiskit.transpiler.passes.rzx_templates","qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition","qiskit.transpiler.passes.optimization.echo_rzx_weyl_decomposition","qiskit.transpiler.passes.optimization.NormalizeRXAngle","qiskit.transpiler.passes.optimization.normalize_rx_angle","qiskit.transpiler.passes.scheduling.alignments.pulse_gate_validation","qiskit.transpiler.passes.scheduling.alignments.ValidatePulseGates"],
 "No replacement (Pulse removed).","class_removal")
add(P+"Arguments removed from transpile() and generate_preset_pass_manager(): inst_map, backend_properties, instruction_durations, timing_constraints (signatures at 2.5.0 no longer contain them; passing them raises TypeError). Custom 'basis' gates via basis_gates now raise ValueError. No argFilters written: the arguments can be passed positionally (inst_map is the 3rd/5th positional), which a kw filter would miss.",
 [N+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],"optional_param_removal",
 ["qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile","qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"],
 "Put the information in a Target: Target.from_configuration(basis_gates, num_qubits=..., coupling_map=..., instruction_durations=..., timing_constraints=..., custom_name_mapping={'my_x': XGate()}) and pass target=...; instruction durations/errors via Target.add_instruction / InstructionProperties. Drop inst_map and backend_properties.",ctype="call")
add(P+"backend_properties/inst_map and related arguments removed from other transpiler APIs: PassManagerConfig(inst_map, backend_properties, instruction_durations, timing_constraints), generate_routing_passmanager(backend_properties), generate_translation_passmanager(backend_properties), Target.from_configuration(inst_map, backend_properties), DenseLayout(backend_prop), VF2Layout(properties), VF2PostLayout(properties, coupling_map), UnitarySynthesis(backend_props). Target.from_configuration signature at 2.5.0 dropped both params, shifting positional ones.",
 [N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml",N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],"optional_param_removal",
 [("qiskit.transpiler.PassManagerConfig","__init__"),("qiskit.transpiler.passmanager_config.PassManagerConfig","__init__"),
  "qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager","qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager",
  "qiskit.transpiler.Target.from_configuration","qiskit.transpiler.target.Target.from_configuration",
  ("qiskit.transpiler.passes.DenseLayout","__init__"),("qiskit.transpiler.passes.VF2Layout","__init__"),("qiskit.transpiler.passes.VF2PostLayout","__init__"),("qiskit.transpiler.passes.UnitarySynthesis","__init__")],
 "Pass target=Target(...) instead (add instruction errors/durations with Target.add_instruction). Remove the dropped keywords.",ctype="call")
add(P+"Pulse/calibration members removed from the circuit and transpiler data model: QuantumCircuit.calibrations, add_calibration, has_calibration_for; DAGCircuit.calibrations/has_calibration_for; DAGDependency.calibrations; Target.has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map; InstructionProperties.calibration (constructor arg and property); BackendV2.instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel; Target.target_to_backend_properties; GenericBackendV2 calibrate_instructions argument. Confirmed absent from quantumcircuit.py at 2.5.0.",
 [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",N+"2.0/remove-pulse-eb43f66499092489.yaml",N+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],"method_removal",
 [("qiskit.circuit.QuantumCircuit","calibrations",True),("qiskit.circuit.QuantumCircuit","add_calibration",True),("qiskit.circuit.QuantumCircuit","has_calibration_for",True),
  ("qiskit.dagcircuit.DAGCircuit","calibrations"),("qiskit.dagcircuit.DAGCircuit","has_calibration_for"),("qiskit.dagcircuit.DAGDependency","calibrations"),
  ("qiskit.transpiler.Target","has_calibration"),("qiskit.transpiler.Target","get_calibration"),("qiskit.transpiler.Target","instruction_schedule_map"),("qiskit.transpiler.Target","update_from_instruction_schedule_map"),("qiskit.transpiler.Target","target_to_backend_properties"),
  ("qiskit.transpiler.InstructionProperties","calibration"),("qiskit.transpiler.InstructionProperties","__init__"),
  ("qiskit.providers.BackendV2","instruction_schedule_map"),("qiskit.providers.BackendV2","drive_channel"),("qiskit.providers.BackendV2","measure_channel"),("qiskit.providers.BackendV2","acquire_channel"),("qiskit.providers.BackendV2","control_channel"),
  ("qiskit.providers.fake_provider.GenericBackendV2","__init__")],
 "No replacement (Pulse removed). Remove calibration usage. For InstructionProperties(duration, error) just do not pass calibration; for GenericBackendV2 drop calibrate_instructions.",ctype="reference")
add(P+"Instruction/Gate attributes duration and unit (and the duration=/unit= constructor arguments), condition, and the methods c_if and condition_bits were removed; InstructionSet.c_if too. Confirmed absent in qiskit/circuit/instruction.py at 2.5.0.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"method_removal",
 [("qiskit.circuit.Instruction","c_if",True),("qiskit.circuit.Instruction","condition_bits",True),("qiskit.circuit.Gate","c_if",True),("qiskit.circuit.InstructionSet","c_if",True),
  ("qiskit.circuit.Instruction","condition"),("qiskit.circuit.Instruction","duration"),("qiskit.circuit.Instruction","unit"),("qiskit.circuit.Gate","condition"),("qiskit.circuit.Gate","duration"),("qiskit.circuit.Gate","unit")],
 "Before: qc.x(0).c_if(clbit, 1) After: with qc.if_test((clbit, True)): qc.x(0). Durations: set InstructionProperties.duration in the Target (seconds); PadDelay/PadDynamicalDecoupling take target= or durations=.",ctype="reference")
add(P+"Constructor arguments duration and unit removed from Instruction.__init__ (confirmed: (name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None) became (name, num_qubits, num_clbits, params, label=None); label shifts position).",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"optional_param_removal",
 [("qiskit.circuit.Instruction","__init__")],
 "Drop duration=/unit= arguments; put durations in a Target.",ctype="call",
 req="")
add(P+"propagate_condition argument removed from DAGCircuit.substitute_node_with_dag and DAGCircuit.substitute_node.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],"optional_param_removal",
 [("qiskit.dagcircuit.DAGCircuit","substitute_node_with_dag"),("qiskit.dagcircuit.DAGCircuit","substitute_node")],
 "Remove the propagate_condition argument.",ctype="call",filt={"keywords":["propagate_condition"]})
add(P+"PadDelay and PadDynamicalDecoupling now need either target= or durations= (BasePadding.__init__ gained durations at 2.5.0; PadDelay previously derived durations from Instruction.duration). Timeline drawer now requires target.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],None,
 [("qiskit.transpiler.passes.PadDelay","__init__"),("qiskit.transpiler.passes.PadDynamicalDecoupling","__init__"),("qiskit.transpiler.passes.scheduling.PadDelay","__init__"),("qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling","__init__")],
 "Before: PadDelay() After: PadDelay(target=backend.target) (or durations=InstructionDurations(...)).",ctype="call")
add(P+"The timeline drawer now requires the target argument: durations are no longer on instructions. Signature unchanged (target: Target | None = None) but timeline/interface.py docstring at 2.5.0 states target must be specified in Qiskit 2.0 to get durations.",
 [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],None,
 ["qiskit.visualization.timeline_drawer","qiskit.visualization.timeline.interface.draw"],
 "Pass target=backend.target to timeline_drawer.",ctype="call",
 req="")
add(P+"DAGNode.sort_key attribute removed; DAGNode/DAGOpNode/DAGInNode/DAGOutNode constructors no longer accept the 'dag' argument.",
 [N+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml",N+"2.0/removal_13022-13f237b337e3d5fb.yaml"],"field_removal",
 [("qiskit.dagcircuit.DAGNode","sort_key"),("qiskit.dagcircuit.DAGOpNode","sort_key"),("qiskit.dagcircuit.DAGInNode","sort_key"),("qiskit.dagcircuit.DAGOutNode","sort_key")],
 "Reproduce the key: str(node.wire) for DAGInNode/DAGOutNode, else ','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs)).",ctype="read")
add(P+"The 'dag' constructor argument of DAGNode, DAGOpNode, DAGInNode, DAGOutNode was removed.",
 [N+"2.0/removal_13022-13f237b337e3d5fb.yaml"],"optional_param_removal",
 [("qiskit.dagcircuit.DAGOpNode","__init__"),("qiskit.dagcircuit.DAGInNode","__init__"),("qiskit.dagcircuit.DAGOutNode","__init__"),("qiskit.dagcircuit.DAGNode","__init__")],
 "Remove the dag= argument (it was ignored since 1.3).",ctype="call",filt={"keywords":["dag"]})
add(P+"QuantumCircuit helper methods cast, cbit_argument_conversion, cls_instances, cls_prefix, qbit_argument_conversion were removed (no replacement). Confirmed absent from quantumcircuit.py.",
 [N+"2.0/remove-circuit-cruft-30740668cf2f04e0.yaml"],"method_removal",
 [("qiskit.circuit.QuantumCircuit","cast"),("qiskit.circuit.QuantumCircuit","cbit_argument_conversion"),("qiskit.circuit.QuantumCircuit","cls_instances"),("qiskit.circuit.QuantumCircuit","cls_prefix"),("qiskit.circuit.QuantumCircuit","qbit_argument_conversion")],
 "No replacement is provided (internal helpers).",ctype="reference")
add(P+"The internal function qiskit.circuit.add_control.add_control was removed (module renamed to private _add_control).",
 [N+"2.0/private-add_control-2367872c0f7136c4.yaml"],"method_removal",
 ["qiskit.circuit.add_control"],"Before: add_control(SomeGate(...), ...) After: SomeGate(...).control(...).",ctype="reference")
add(P+"The decorators deprecate_function and deprecate_arguments were removed from qiskit.utils.deprecation.",
 [N+"2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"],"method_removal",
 ["qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"],
 "deprecate_function -> deprecate_func; deprecate_arguments -> deprecate_arg.",ctype="reference")
add(P+"Bit and Register (and subclasses) can no longer be subclassed; the base Bit and Register can no longer be instantiated; identity ('is') comparison is not guaranteed.",
 [N+"2.0/add-bit-register-rust-979dd113aefb3563.yaml"],"base_class_removal",
 ["qiskit.circuit.Bit","qiskit.circuit.Register"],
 "No migration given in the note: use QuantumRegister/ClassicalRegister/Qubit/Clbit directly and '==' instead of 'is'.",ctype="subclass",
 req="Release note gives no adaptation for existing subclasses; the fix depends on what the client's Bit/Register subclass did.")
add(P+"Result.__init__ no longer accepts positional arguments (all keyword-only); qobj_id no longer used internally (becomes generic metadata kwarg). Confirmed: signature starts with '*' at 2.5.0 (was *args).",
 [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],"var_positional_removal",
 [("qiskit.result.Result","__init__")],"Before: Result('name', ...) After: Result(backend_name='name', ...).",ctype="call")
add(P+"BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit instead of a BlueprintCircuit (BlueprintCircuit.copy still returns BlueprintCircuit). Silent return-type change.",
 [N+"2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml","https://github.com/Qiskit/qiskit/issues/13535"],None,
 [("qiskit.circuit.library.BlueprintCircuit","copy_empty_like")],"No code change needed unless relying on the BlueprintCircuit type or rebuild behaviour; use .copy() for a BlueprintCircuit.",ctype="call")
add(P+"QuantumCircuit.measure_active now names the created classical register 'meas' instead of 'measure' (confirmed: 1.4.3 line 3941 used 'measure').",
 [N+"2.0/closes_12345-2356fd2d919e3f4a.yaml"],None,
 [("qiskit.circuit.QuantumCircuit","measure_active")],"Replace lookups/counts keyed on register name 'measure' with 'meas'.",ctype="call")
add(P+"DAGCircuit.control_flow_op_nodes now always returns a list (previously None when empty).",
 [N+"2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml"],None,
 [("qiskit.dagcircuit.DAGCircuit","control_flow_op_nodes")],"Before: if nodes is None: ... After: nodes = dag.control_flow_op_nodes(); if not nodes: ...",ctype="call")
add(P+"The idle_wires default of all circuit drawers (QuantumCircuit.draw, circuit_drawer) is now 'auto' (hides idle wires when circuit has a layout) instead of True; confirmed in circuit_visualization.py at 2.5.0. Only calls that do not pass idle_wires are affected.",
 [N+"2.0/closes_12361-d3ea2c442a4a74a7.yaml"],"default_value_change",
 [("qiskit.circuit.QuantumCircuit","draw")],"Pass idle_wires=True explicitly to keep showing idle wires.",ctype="call",filt={"omits":[{"name":"idle_wires","position":9}]})
add(P+"circuit_drawer: same idle_wires default change ('auto').",
 [N+"2.0/closes_12361-d3ea2c442a4a74a7.yaml"],"default_value_change",
 ["qiskit.visualization.circuit_drawer","qiskit.visualization.circuit.circuit_visualization.circuit_drawer"],"Pass idle_wires=True explicitly.",ctype="call",filt={"omits":[{"name":"idle_wires","position":10}]})
add(P+"Default of generate_routing_passmanager seed_transpiler changed from None to -1 (confirmed in preset_passmanagers/common.py). Only calls omitting it are affected; backend_properties (position 4) also removed.",
 [N+"2.0/vf2-order-3ef2b4ca5ebd0588.yaml"],"default_value_change",
 ["qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"],"Pass seed_transpiler=None to restore previous behaviour.",ctype="call",filt={"omits":[{"name":"seed_transpiler","position":5}]})
add(P+"Default routing_method and translation_method are now 'default' (alias of 'sabre'/'translator' in 2.0, may change during 2.x); the stage names 'default' are reserved for built-in plugins. Behaviour change behind unchanged signature (transpile/generate_preset_pass_manager still default None).",
 [N+"2.0/default-routing-e63e1bf5a1a78891.yaml",N+"2.0/default-translation-stage-9d0335e354751af0.yaml"],None,
 ["qiskit.transpile","qiskit.compiler.transpile","qiskit.transpiler.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"],
 "Pass routing_method='sabre' / translation_method='translator' explicitly to pin old behaviour. Custom plugins must not register the name 'default'.",ctype="call",filt={"omits":[{"name":"routing_method","position":None}]},
 req="Release note says the default value changed; the omits filter covers routing_method only (translation_method is an equivalent but separate default); positional index not given because positions differ between transpile and generate_preset_pass_manager.")
add(P+"Translation-stage plugins must now respect gate directionality themselves (the preset pass managers no longer add fix-up passes) and preset pass managers no longer populate the 'pre_optimization' stage.",
 [N+"2.0/translation-direction-40059e267f77e178.yaml"],None,
 ["qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin"],
 "Append GateDirection(pass_manager_config.coupling_map, pass_manager_config.target) to the custom translation plugin's PassManager.",ctype="subclass")
add(P+"ProductFormula (QDrift, LieTrotter, SuzukiTrotter) atomic_evolution callback now has a new signature (product_formula.py at 2.5.0 documents three arguments: circuit, Pauli, time; the 1.4.3 annotation accepted both forms): it receives an existing circuit and appends the evolution of the Pauli and time to it, instead of returning a circuit.",
 [N+"2.0/fixes_13858-2dacfc0431c1a6ea.yaml"],None,
 [("qiskit.synthesis.ProductFormula","__init__"),("qiskit.synthesis.evolution.ProductFormula","__init__"),("qiskit.synthesis.QDrift","__init__"),("qiskit.synthesis.LieTrotter","__init__"),("qiskit.synthesis.SuzukiTrotter","__init__")],
 "Before: def evo(operator, time): qc = QuantumCircuit(...); ...; return qc  After: def evo(circuit, operator, time): circuit.<append evolution of operator for time>.",ctype="call",filt={"keywords":["atomic_evolution"]},
 req="")
add(P+"BasePassManager.run now reserves the keyword 'property_set'; it cannot be forwarded as a kwarg to a subclass's conversion.",
 [N+"2.0/pass-call-as-passmanager-7f874917b9b303f0.yaml"],None,
 [("qiskit.passmanager.BasePassManager","run")],"Rename any custom kwarg called property_set.",ctype="call",filt={"keywords":["property_set"]})
add(P+"qs_decomposition defaults opt_a1/opt_a2 changed in 2.2.0 from True to None (auto-chosen). Confirmed in qsd.py (bool = True -> bool | None = None). Only calls omitting them are affected.",
 [N+"2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml"],"default_value_change",
 ["qiskit.synthesis.qs_decomposition","qiskit.synthesis.unitary.qsd.qs_decomposition"],"Pass opt_a1=True, opt_a2=True to keep the previous behaviour.",ctype="call",filt={"omits":[{"name":"opt_a1","position":1}]})
add(P+"QPY: minimum emitted version raised (QPY_COMPATIBILITY_VERSION 10 -> 13) so qpy.dump can only emit v13+; qpy.load may raise MissingOptionalLibrary for v10-12 payloads without symengine/sympy; pulse ScheduleBlock serialization removed (qpy.dump), loading yields QpyError. QPY 17 (2.3) changes PauliEvolutionGate payloads.",
 [N+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",N+"2.0/remove-pulse-qpy-07a96673c8f10e38.yaml",N+"2.3/add-sparseobservable-qpy-efe8ce85401b04c0.yaml"],None,
 [("qiskit.qpy","dump")] and ["qiskit.qpy.dump","qiskit.qpy.load","qiskit.qpy.QPY_COMPATIBILITY_VERSION"],
 "Call dump(..., version=N) only with N >= 13; install symengine (0.11.0 or 0.13.0) to load v10-12 payloads.",ctype="reference",
 req="")
add(P+"ParameterExpression sympify, SparsePauliOp.simplify with parameters, array_to_latex and Operator.draw('latex'), TemplateOptimization now need the optional dependency sympy (raise MissingOptionalLibrary); symengine, sympy and python-dateutil are no longer installed with Qiskit (2.0/2.1).",
 [N+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml",N+"2.1/no-sympy-19687d5ca814042c.yaml",N+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml",N+"2.1/no-dateutil-ca2ca5f5a75fbb22.yaml"],None,
 ["qiskit.circuit.ParameterExpression.sympify"],"Install sympy (and symengine for old QPY) explicitly as client dependencies.",ctype="reference",
 req="")
bcs[-1]["Changed_object"]={"type":"environment"}
bcs[-1]["Adaptation_method"]="Add sympy (and, for loading QPY v10-12, symengine==0.11/0.13; and python-dateutil if used directly) to the client's own dependencies."
add(P+"Platform/Python requirements: Qiskit 2.0 dropped 32-bit platforms; Python 3.9 dropped in 2.3 (min 3.10); NumPy >= 2.0 required in 2.5; manylinux_2_28 (glibc >= 2.28) wheels from 2.4.",
 [N+"2.0/64-bit-only-4132f330ec7804b3.yaml",N+"2.3/drop-python3.9-6aedf82b4aa9ad54.yaml",N+"2.5/bump-numpy-1d0810023b17c90c.yaml",N+"2.4/bump-manylinux-1e139c60ca73b7b4.yaml"],None,
 [],"Use a 64-bit Python >= 3.10 and NumPy >= 2.0.",ctype="environment")
bcs[-1]["Changed_object"]={"type":"environment"}
add("Silent behaviour changes in 2.1-2.3 (not locatable by signature): HalfAdderGate/ModularAdderGate definitions changed; standard gate definitions and names (definition circuits now unnamed); ExcitationPreserving uses XXPlusYYGate; UnitaryGate/ControlFlowOp internal representation (instances stored in a circuit are not the same objects, UnitaryGate params no longer contain the matrix); gate.control(annotated=True) no longer returns AnnotatedOperation for natively controlled gates and QuantumCircuit.control annotated default is None; SolovayKitaev defaults (depth=12, reps=5) and a new basic-approximation serialization format; CSPLayout RNG; VF2Layout/VF2PostLayout max_trials semantics; QASM3 export for-loop iterator type; WrapAngles registry location.",
 [N+"2.0/unitary-gate-rs-e51f0928d053accd.yaml",N+"2.1/sk-rust-cfd5b85115e7e858.yaml",N+"2.3/control-flow-rs-639506776f571c86.yaml",N+"2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml",N+"2.3/clib-definition-noname-75d0daf1355f4038.yaml",N+"2.3/vf2-updates-51c215bb041f2c0f.yaml",N+"2.4/fix_qasm3_export_for_loop-23429092276a53fa.yaml",N+"2.1/add-new-half-adder-6532be58252b2a86.yaml"],None,
 [],"Not located automatically; review tests that assert exact circuit definitions, gate names, object identity of UnitaryGate/ControlFlowOp in circuits, or seeded results.",ctype="environment",
 req="Recorded only: behavioural/numerical changes with no locatable API entry point; individual entities were not source-verified.")
bcs[-1]["Changed_object"]={"type":"environment"}
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=1)
print(len(bcs))
