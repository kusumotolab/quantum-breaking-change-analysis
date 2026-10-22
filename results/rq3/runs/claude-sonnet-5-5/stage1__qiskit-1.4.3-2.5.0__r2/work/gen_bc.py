import json
N20="releasenotes/notes/2.0/"
bcs=[]
def add(desc,ref,bt,typ,targets=None,adapt="",flag=False,info="",filters=None):
    o={"Id":len(bcs),"Reference":ref,"BC_description":desc,"bc_type":bt,"Changed_object":{"type":typ},
       "Adaptation_method":adapt,"RequireInfo":info,"RequireInfoFlag":flag}
    if targets is not None: o["Changed_object"]["targets"]=targets
    if filters: o["Changed_object"]["argFilters"]=filters
    bcs.append(o)
def T(f,m=None,u=False):
    return {"fqn":f,"member":m,"uncertain":u} if m else {"fqn":f,"member":None}
def Ts(*fs): return [T(f) for f in fs]
SRC="Verified: present at tag 1.4.3, absent at tag 2.5.0 (git ls-tree / git grep)."

add("Qiskit 2.0.0 removed the whole Pulse package qiskit.pulse (and the qiskit.visualization.pulse_v2 pulse drawer), following its deprecation in 1.3. "+SRC,
 [N20+"remove-pulse-eb43f66499092489.yaml [upgrade]"],"class_removal","reference",
 Ts("qiskit.pulse","qiskit.visualization.pulse_v2"),
 "No in-library replacement; Pulse was not migrated to Qiskit Dynamics. Remove pulse usage or stay on Qiskit < 2.0.")
add("Qiskit 2.0.0 removed the assembler/Qobj stack: qiskit.assemble, qiskit.compiler.assemble, the qiskit.assembler package (assemble_circuits, assemble_schedules, disassemble, RunConfig), the whole qiskit.qobj package (QasmQobj, PulseQobj, QobjHeader, ... and qiskit.qobj.utils.MeasLevel/MeasReturnType) and Instruction.assemble. MeasLevel/MeasReturnType now live in qiskit.result. "+SRC,
 [N20+"remove-assemble-2d5d9cea4ca504f5.yaml [upgrade_misc]",N20+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]"],"method_removal","reference",
 Ts("qiskit.assemble","qiskit.compiler.assemble","qiskit.compiler.assembler","qiskit.assembler","qiskit.qobj")+[T("qiskit.circuit.Instruction","assemble")],
 "Before: from qiskit import assemble; qobj = assemble(circuits)  After: pass circuits directly to backend.run / primitives (BackendV2). Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType  After: from qiskit.result import MeasLevel, MeasReturnType.")
add("Qiskit 2.0.0 removed the pulse-scheduling entry points qiskit.schedule, qiskit.sequence (qiskit.compiler.schedule/sequence) and the qiskit.scheduler package (schedule_circuit, sequence, ScheduleConfig) with no proposed alternative. "+SRC,
 [N20+"remove-schedule-sequence-a6249577da8d1c86.yaml [upgrade]",N20+"remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_misc]"],"method_removal","reference",
 Ts("qiskit.schedule","qiskit.sequence","qiskit.compiler.schedule","qiskit.compiler.sequence","qiskit.compiler.scheduler","qiskit.scheduler"),
 "No replacement exists (pulse removed); remove the calls.")
add("Qiskit 2.0.0 removed the BackendV1 model: BackendV1, BackendV2Converter, convert_to_target, BackendPropertyError, BackendConfigurationError, qiskit.providers.backend_compat and the whole qiskit.providers.models package (BackendConfiguration, BackendProperties, BackendStatus, GateConfig, PulseDefaults, ...). BackendV2 is the replacement. "+SRC,
 [N20+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_providers]"],"class_removal","reference",
 Ts("qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1","qiskit.providers.BackendV2Converter","qiskit.providers.backend_compat","qiskit.providers.convert_to_target","qiskit.providers.models","qiskit.providers.BackendPropertyError","qiskit.providers.BackendConfigurationError","qiskit.providers.exceptions.BackendPropertyError","qiskit.providers.exceptions.BackendConfigurationError"),
 "Before: class MyBackend(BackendV1)  After: class MyBackend(BackendV2) exposing a Target (backend.target) instead of configuration()/properties(). Individual configuration elements are read from the backend or backend.target.")
add("Qiskit 2.0.0 removed the abstract Provider and ProviderV1 classes (qiskit.providers.Provider / ProviderV1 / qiskit.providers.provider). Providers remain a plain collection of backends.",
 [N20+"remove_provider_abc-87b611c223311a40.yaml"],"class_removal","reference",
 Ts("qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"),
 "Before: class MyProvider(ProviderV1): ...  After: class MyProvider: ... (drop the base class; optionally implement get_backend(name=None, **kwargs) calling self.backends(name, **kwargs) and raising QiskitBackendNotFoundError for 0 or >1 matches, as in the release note).")
add("Qiskit 2.0.0 removed the V1 primitive implementations Estimator, Sampler, BackendEstimator, BackendSampler and the unversioned aliases BaseEstimator, BaseSampler (qiskit.primitives and qiskit.primitives.base, plus modules primitives.estimator/sampler/backend_estimator/backend_sampler). BaseEstimatorV1/BaseSamplerV1 are kept. "+SRC,
 [N20+"remove-v1-primitive-impl-65ef9518013a1778.yaml [upgrade_primitives]"],"class_removal","reference",
 Ts("qiskit.primitives.Estimator","qiskit.primitives.Sampler","qiskit.primitives.BackendEstimator","qiskit.primitives.BackendSampler","qiskit.primitives.BaseEstimator","qiskit.primitives.BaseSampler","qiskit.primitives.base.BaseEstimator","qiskit.primitives.base.BaseSampler","qiskit.primitives.estimator","qiskit.primitives.sampler","qiskit.primitives.backend_estimator","qiskit.primitives.backend_sampler"),
 "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2 (V2 run takes PUBs and returns PrimitiveResult). BaseEstimator/BaseSampler -> BaseEstimatorV2/BaseSamplerV2 (or BaseEstimatorV1/BaseSamplerV1 to keep V1 semantics).",
 True,"V2 primitives have a different call signature and result type than V1 (PUB tuples vs circuit/observable lists); the migration depends on how the client used V1 results.")
add("Qiskit 2.0.0 removed init_circuit, init_observable and final_measurement_mapping from qiskit.primitives.utils (only used by V1 primitives); the module itself remains. Verified: defs present in 1.4.3 qiskit/primitives/utils.py, absent in 2.5.0.",
 [N20+"remove-v1-primitive-impl-65ef9518013a1778.yaml [upgrade_primitives]"],"method_removal","reference",
 Ts("qiskit.primitives.utils.init_circuit","qiskit.primitives.utils.init_observable","qiskit.primitives.utils.final_measurement_mapping"),
 "init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout with SparsePauliOp.apply_layout (or mthree.utils.final_measurement_mapping).")
add("Qiskit 2.0.0 removed the V1 fake backends from qiskit.providers.fake_provider: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q and Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 (modules fake_backend, fake_openpulse_*, fake_1q, backends_v1, utils). "+SRC,
 [N20+"remove-fake-v1-backends-b66bc47886702904.yaml [upgrade_providers]"],"class_removal","reference",
 Ts(*["qiskit.providers.fake_provider."+n for n in ["FakeBackend","FakePulseBackend","FakeQasmBackend","Fake1Q","FakeOpenPulse2Q","FakeOpenPulse3Q","Fake5QV1","Fake20QV1","Fake7QPulseV1","Fake27QPulseV1","Fake127QPulseV1","backends_v1","fake_backend","fake_1q","fake_openpulse_2q","fake_openpulse_3q"]]),
 "Use GenericBackendV2(num_qubits=..., coupling_map=...) from qiskit.providers.fake_provider (the release note's stated replacement).")
add("Qiskit 2.0.0 removed the qiskit.result.mitigation module (LocalReadoutMitigator, CorrelatedReadoutMitigator, utils). No Qiskit alternative; the note points to the mthree package. "+SRC,
 [N20+"remove-result-mitigators-e9b97fb2f9349b1c.yaml [upgrade_misc]"],"class_removal","reference",
 Ts("qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator"),
 "Use the mthree package (https://github.com/Qiskit/qiskit-addon-mthree) per the release note; no drop-in API mapping given.",True,"Release note gives no API mapping to mthree; the fix depends on client usage.")
add("Qiskit 2.0.0 removed the qiskit.circuit.classicalfunction package (ClassicalFunction, classical_function, BooleanExpression, ClassicalElement) because of the tweedledum dependency. BooleanExpression now lives in qiskit.synthesis.boolean.boolean_expression with a different design (no ClassicalElement base). "+SRC,
 [N20+"remove_classical_function-7d9057bc5c77d268.yaml [upgrade_circuits]",N20+"boolean_expression_update-39c19edbbe71ba0d.yaml [upgrade_circuits]"],"class_removal","reference",
 Ts("qiskit.circuit.classicalfunction"),
 "Use PhaseOracleGate / BitFlipOracleGate (qiskit.circuit.library) to build circuits from boolean expressions.",True,"Release note names replacement classes but gives no Before->After code; BooleanExpression's new location/semantics differ.")
add("PhaseOracle (QuantumCircuit subclass) no longer accepts the synthesizer parameter and expression can only be a string (BooleanExpression/ClassicalElement no longer accepted). Source: 1.4.3 __init__ has synthesizer=None; 2.5.0 __init__ has no synthesizer. PhaseOracle is further deprecated in 2.2 in favour of PhaseOracleGate.",
 [N20+"boolean_expression_update-39c19edbbe71ba0d.yaml","releasenotes/notes/2.2/deprecate-circuit-libraries-d39877bc0e962f05.yaml"],"optional_param_removal","call",
 [T("qiskit.circuit.library.PhaseOracle","__init__"),T("qiskit.circuit.library.phase_oracle.PhaseOracle","__init__")],
 "Before: PhaseOracle(expr, synthesizer=f)  After: PhaseOracle(expr) with expr a str (or migrate to PhaseOracleGate(expr)).")
add("Qiskit 2.0.0 removed the deprecated StochasticSwap pass and the 'stochastic' routing plugin (routing_method=\"stochastic\" now fails). Verified: stochastic_swap.py deleted.",
 [N20+"remove-stochastic-swap-88e2d6be4c0d5713.yaml"],"class_removal","reference",
 Ts("qiskit.transpiler.passes.StochasticSwap","qiskit.transpiler.passes.routing.StochasticSwap","qiskit.transpiler.passes.routing.stochastic_swap"),
 "Before: transpile(qc, routing_method=\"stochastic\", ...)  After: transpile(qc, routing_method=\"sabre\", ...); StochasticSwap -> SabreSwap.")
add("Qiskit 2.0.0 removed the legacy passes CXCancellation, ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures and ConvertConditionsToIfOps. Verified: the files are deleted at 2.5.0.",
 [N20+"remove_cxcancellation_11937-1d225c4331b7b4e2.yaml",N20+"drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",N20+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]"],"class_removal","reference",
 Ts("qiskit.transpiler.passes.CXCancellation","qiskit.transpiler.CXCancellation","qiskit.transpiler.passes.optimization.CXCancellation","qiskit.transpiler.passes.optimization.cx_cancellation",
    "qiskit.transpiler.passes.ASAPSchedule","qiskit.transpiler.passes.ALAPSchedule","qiskit.transpiler.passes.DynamicalDecoupling","qiskit.transpiler.passes.AlignMeasures",
    "qiskit.transpiler.passes.scheduling.ASAPSchedule","qiskit.transpiler.passes.scheduling.ALAPSchedule","qiskit.transpiler.passes.scheduling.DynamicalDecoupling","qiskit.transpiler.passes.scheduling.AlignMeasures","qiskit.transpiler.passes.scheduling.alignments.AlignMeasures",
    "qiskit.transpiler.passes.scheduling.base_scheduler","qiskit.transpiler.passes.ConvertConditionsToIfOps","qiskit.transpiler.passes.utils.ConvertConditionsToIfOps"),
 "CXCancellation() -> InverseCancellation([CXGate()]); ASAPSchedule/ALAPSchedule -> ASAPScheduleAnalysis/ALAPScheduleAnalysis followed by PadDelay; DynamicalDecoupling -> PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule; ConvertConditionsToIfOps -> use IfElseOp directly (all from the release notes).")
add("Qiskit 2.0.0 removed the pulse/calibration transpiler passes (PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle, rzx_templates) and the qiskit.transpiler.passes.calibration package. "+SRC,
 [N20+"remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]"],"class_removal","reference",
 Ts(*["qiskit.transpiler.passes."+n for n in ["PulseGates","ValidatePulseGates","RXCalibrationBuilder","RZXCalibrationBuilder","RZXCalibrationBuilderNoEcho","EchoRZXWeylDecomposition","NormalizeRXAngle","rzx_templates","calibration"]]+["qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition","qiskit.transpiler.passes.optimization.NormalizeRXAngle","qiskit.transpiler.passes.scheduling.ValidatePulseGates","qiskit.transpiler.passes.scheduling.alignments.ValidatePulseGates"]),
 "No replacement (pulse removed); remove the passes from pass managers.")
add("Qiskit 2.0.0 removed the deprecated decorators deprecate_function and deprecate_arguments from qiskit.utils.",
 [N20+"deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"],"method_removal","reference",
 Ts("qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"),
 "@deprecate_function -> @deprecate_func; @deprecate_arguments -> @deprecate_arg (qiskit.utils).")
add("Qiskit 2.0.0 removed qiskit.circuit.add_control (the function now lives in the private qiskit.circuit._add_control at 2.5.0).",
 [N20+"private-add_control-2367872c0f7136c4.yaml"],"alias_removal","reference",
 Ts("qiskit.circuit.add_control"),
 "Before: add_control(SomeGate(...), n)  After: SomeGate(...).control(n) (Gate.control).")
add("Qiskit 2.0.0 removed Instruction/Gate classical-condition and duration data: attributes condition, duration, unit and methods c_if, condition_bits (also InstructionSet.c_if). Verified: Instruction.__init__ lost duration/unit; no c_if in 2.5.0 qiskit/circuit.",
 [N20+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_circuits]"],"method_removal","reference",
 [T("qiskit.circuit.Instruction","c_if",True),T("qiskit.circuit.Instruction","condition_bits",True),T("qiskit.circuit.InstructionSet","c_if",True),T("qiskit.circuit.Gate","c_if",True),T("qiskit.circuit.Instruction","condition"),T("qiskit.circuit.Instruction","duration"),T("qiskit.circuit.Instruction","unit"),T("qiskit.circuit.Gate","condition"),T("qiskit.circuit.Gate","duration"),T("qiskit.circuit.Gate","unit")],
 "Before: qc.x(0).c_if(0, 1)  After: with qc.if_test((qc.clbits[0], True)): qc.x(0). Durations: set InstructionProperties.duration in a Target (seconds).")
add("Qiskit 2.0.0 removed the duration and unit constructor arguments of Instruction (1.4.3: __init__(name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None); 2.5.0: (name, num_qubits, num_clbits, params, label=None)); a positional 5th/6th argument changes meaning.",
 [N20+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_circuits]"],"optional_param_removal","call",
 [T("qiskit.circuit.Instruction","__init__")],
 "Before: Instruction(name, nq, nc, params, duration, unit, label)  After: Instruction(name, nq, nc, params, label=label); durations live in Target.")
add("Qiskit 2.0.0 removed QuantumCircuit helper methods cast, cbit_argument_conversion, cls_instances, cls_prefix, qbit_argument_conversion (internal, no replacement) and, with Pulse, QuantumCircuit.calibrations, has_calibration_for, add_calibration, plus DAGCircuit.calibrations, DAGCircuit.has_calibration_for and DAGDependency.calibrations. Verified absent in 2.5.0 quantumcircuit.py.",
 [N20+"remove-circuit-cruft-30740668cf2f04e0.yaml",N20+"remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_circuits]"],"method_removal","reference",
 [T("qiskit.circuit.QuantumCircuit",m) for m in ["cast","cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion","calibrations","has_calibration_for","add_calibration"]]+[T("qiskit.dagcircuit.DAGCircuit",m) for m in ["calibrations","has_calibration_for"]]+[T("qiskit.dagcircuit.DAGDependency","calibrations")],
 "No replacement is provided for the helper methods; calibrations were pulse-only.")
add("Qiskit 2.0.0 removed DAGNode.sort_key and the dag argument of DAGNode/DAGOpNode/DAGInNode/DAGOutNode (ignored since 1.3, deprecated 1.4). Verified: crates/circuit/src/dag_node.rs at 2.5.0 has no sort_key or dag parameter.",
 [N20+"remove-deprecated-sort-key-8921c52db826c8ba.yaml",N20+"removal_13022-13f237b337e3d5fb.yaml"],"optional_param_removal","reference",
 [T("qiskit.dagcircuit.DAGNode","sort_key"),T("qiskit.dagcircuit.DAGOpNode","sort_key"),T("qiskit.dagcircuit.DAGInNode","sort_key"),T("qiskit.dagcircuit.DAGOutNode","sort_key"),T("qiskit.dagcircuit.DAGOpNode","__init__"),T("qiskit.dagcircuit.DAGInNode","__init__"),T("qiskit.dagcircuit.DAGOutNode","__init__")],
 "Drop the dag= argument. sort_key can be reproduced: str(node.wire) for in/out nodes, else ','.join(f'{dag.find_bit(q).index:04d}' for q in chain(node.qargs, node.cargs)).")
add("DAGCircuit.control_flow_op_nodes now always returns a list (empty if none); it returned None when empty. Note states the previous None; 2.5.0 Rust signature returns a Vec.",
 [N20+"control-flow-op-nodes-ceece8c398bd30ee.yaml"],None,"call",
 [T("qiskit.dagcircuit.DAGCircuit","control_flow_op_nodes",True)],
 "Before: nodes = dag.control_flow_op_nodes(); if nodes is None: ...  After: nodes = dag.control_flow_op_nodes(); if not nodes: ...")
add("QuantumCircuit.measure_active now names the classical register it creates 'meas' instead of 'measure'. Verified in 2.5.0 source (_create_creg(..., \"meas\")).",
 [N20+"closes_12345-2356fd2d919e3f4a.yaml"],None,"call",
 [T("qiskit.circuit.QuantumCircuit","measure_active",True)],
 "Update any lookup of the register/count key 'measure' to 'meas'.")
add("Circuit drawers: the default of idle_wires changed from True to \"auto\" (idle wires hidden when the circuit has a layout). Verified: default config 'circuit_idle_wires' True (1.4.3) -> \"auto\" (2.5.0). Only calls omitting idle_wires are affected; its position differs between circuit_drawer (10) and QuantumCircuit.draw (9), so no position is given.",
 [N20+"closes_12361-d3ea2c442a4a74a7.yaml"],"default_value_change","call",
 [T("qiskit.visualization.circuit_drawer"),T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer"),T("qiskit.circuit.QuantumCircuit","draw",True)],
 "To keep old output pass idle_wires=True.",filters={"omits":[{"name":"idle_wires","position":None}]})
add("Qiskit 2.0.0 removed backend_properties, inst_map, instruction_durations and timing_constraints from transpile() and generate_preset_pass_manager() (signatures compared at both tags; positional parameters also shift). Custom basis gates via basis_gates now raise ValueError; list instruction_durations in dt need dt; UserWarning when coupling_map/basis_gates are passed with a backend; BackendV1 backends no longer accepted.",
 [N20+"remove-backend-props-transpiler-64aa771784084313.yaml",N20+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",N20+"remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]",N20+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_transpiler]"],"optional_param_removal","call",
 Ts("qiskit.transpile","qiskit.compiler.transpile","qiskit.compiler.transpiler.transpile","qiskit.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"),
 "Before: transpile(qc, backend, instruction_durations=d, timing_constraints=t)  After: target = Target.from_configuration(basis_gates=..., num_qubits=..., instruction_durations=d, timing_constraints=t); transpile(qc, target=target). Custom basis gates: Target.from_configuration(..., custom_name_mapping={...}).")
add("Qiskit 2.0.0 removed inst_map and backend_properties from PassManagerConfig.__init__, and with calibration support: Target.from_configuration(inst_map, backend_properties), Target.has_calibration/get_calibration/instruction_schedule_map/update_from_instruction_schedule_map, the calibration argument of InstructionProperties, and function qiskit.transpiler.target.target_to_backend_properties. Verified from signatures at both tags. PassManagerConfig keeps instruction_durations and timing_constraints.",
 [N20+"remove-backend-props-transpiler-64aa771784084313.yaml",N20+"remove-pulse-calibrations-4486dc101b76ec51.yaml [upgrade_transpiler]",N20+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_transpiler]"],"optional_param_removal","reference",
 [T("qiskit.transpiler.PassManagerConfig","__init__"),T("qiskit.transpiler.passmanager_config.PassManagerConfig","__init__"),T("qiskit.transpiler.Target","from_configuration"),T("qiskit.transpiler.target.Target","from_configuration"),
  T("qiskit.transpiler.Target","has_calibration",True),T("qiskit.transpiler.Target","get_calibration",True),T("qiskit.transpiler.Target","instruction_schedule_map",True),T("qiskit.transpiler.Target","update_from_instruction_schedule_map",True),T("qiskit.transpiler.target.target_to_backend_properties")],
 "Drop the arguments; add per-instruction duration/error via Target.add_instruction(..., properties) / InstructionProperties(duration, error).")
add("Qiskit 2.0.0 removed backend-properties arguments: DenseLayout(backend_prop), VF2Layout(properties), VF2PostLayout(properties, coupling_map), UnitarySynthesis(backend_props), generate_routing_passmanager(backend_properties), generate_translation_passmanager(backend_props). Verified from signatures at both tags.",
 [N20+"remove-backend-props-transpiler-64aa771784084313.yaml"],"optional_param_removal","call",
 [T("qiskit.transpiler.passes.DenseLayout","__init__"),T("qiskit.transpiler.passes.VF2Layout","__init__"),T("qiskit.transpiler.passes.VF2PostLayout","__init__"),T("qiskit.transpiler.passes.UnitarySynthesis","__init__"),
  T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager")],
 "Pass a Target carrying the error/duration data (Target.add_instruction) through the target= argument.")
add("generate_routing_passmanager default seed_transpiler changed from None to -1 (and backend_properties was removed, shifting positions). Verified in preset_passmanagers/common.py at both tags.",
 [N20+"vf2-order-3ef2b4ca5ebd0588.yaml"],"default_value_change","call",
 [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
 "To restore old behavior pass seed_transpiler=None explicitly.",filters={"omits":[{"name":"seed_transpiler","position":5}]})
add("PadDelay and PadDynamicalDecoupling now need either target or durations (BasePadding gained durations; with neither, durations are unknown since Instruction.duration was removed). timeline_drawer now requires target. Source: base_padding.get_duration returns None without target/durations at 2.5.0.",
 [N20+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_transpiler]",N20+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_visualization]"],None,"call",
 [T("qiskit.transpiler.passes.PadDelay","__init__"),T("qiskit.transpiler.passes.PadDynamicalDecoupling","__init__"),T("qiskit.visualization.timeline_drawer")],
 "Before: PadDelay()  After: PadDelay(target=backend.target) or PadDelay(durations=InstructionDurations(...)); timeline_drawer(circuit, target=backend.target).")
add("Qiskit 2.0.0 removed the BackendV2 pulse methods instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel. Verified absent in 2.5.0 qiskit/providers/backend.py.",
 [N20+"remove-pulse-eb43f66499092489.yaml [upgrade_providers]"],"method_removal","reference",
 [T("qiskit.providers.BackendV2",m,True) for m in ["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"]]+[T("qiskit.providers.backend.BackendV2",m,True) for m in ["instruction_schedule_map","drive_channel"]],
 "No replacement (pulse removed).")
add("Qiskit 2.0.0 removed pulse arguments (calibrate_instructions, pulse_channels) from GenericBackendV2 (1.4.3 had @deprecate_pulse_arg on them; absent from the 2.5.0 signature).",
 [N20+"remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],"optional_param_removal","call",
 [T("qiskit.providers.fake_provider.GenericBackendV2","__init__"),T("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2","__init__")],
 "Remove calibrate_instructions / pulse_channels arguments.")
add("Qiskit 2.0.0 removed BasicSimulator.configuration() and run_experiment(); BasicSimulator can no longer simulate classical control via c_if/condition. Verified absent at 2.5.0 basic_simulator.py.",
 [N20+"remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml",N20+"remove-deadweight-5d68e3fa42fc19bd.yaml [upgrade_providers]"],"method_removal","reference",
 [T("qiskit.providers.basic_provider.BasicSimulator","configuration"),T("qiskit.providers.basic_provider.BasicSimulator","run_experiment"),T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator","configuration"),T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator","run_experiment")],
 "Read configuration elements from the backend attributes or backend.target.")
add("qiskit.result.Result constructor no longer accepts positional arguments (1.4.3 __init__(*args, ...); 2.5.0 keyword-only backend_name, backend_version, job_id, success, results, ...); qobj_id is no longer used.",
 [N20+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml [upgrade_misc]"],"param_reordering","call",
 [T("qiskit.result.Result","__init__"),T("qiskit.result.result.Result","__init__")],
 "Before: Result(name, ver, ...)  After: Result(backend_name=name, backend_version=ver, ...)")
add("SolovayKitaev default recursion_degree changed from 3 to 5 (new keyword-only depth=12). Verified in solovay_kitaev_synthesis.py at both tags.",
 ["releasenotes/notes/2.1/sk-rust-cfd5b85115e7e858.yaml [upgrade_synthesis]"],"default_value_change","call",
 [T("qiskit.transpiler.passes.SolovayKitaev","__init__"),T("qiskit.transpiler.passes.synthesis.SolovayKitaev","__init__"),T("qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev","__init__")],
 "Pass recursion_degree=3 explicitly to keep the old value.",filters={"omits":[{"name":"recursion_degree","position":0}]})
add("Solovay-Kitaev basic-approximation files changed serialization (npy -> Rust serde/bincode in 2.1/2.2 notes; format upgraded again in 2.4, files saved by <=2.3 not loadable in >=2.4; legacy pickle loading deprecated in 2.3).",
 ["releasenotes/notes/2.1/sk-rust-cfd5b85115e7e858.yaml","releasenotes/notes/2.4/upgrade_solovay_kitaev_serialization-8435ea81163255fa.yaml","releasenotes/notes/2.3/deprecate-sk-legacy-format-7e2770aa302ce6d3.yaml"],None,"call",
 [T("qiskit.synthesis.SolovayKitaevDecomposition","load_basic_approximations"),T("qiskit.synthesis.SolovayKitaevDecomposition","save_basic_approximations"),T("qiskit.synthesis.discrete_basis.solovay_kitaev.SolovayKitaevDecomposition","load_basic_approximations"),T("qiskit.synthesis.generate_basic_approximations")],
 "Regenerate approximation files with the new version via save_basic_approximations; old files need the old version.")
add("qs_decomposition default opt_a1 changed from True to None (auto-select). Verified in qsd.py at both tags.",
 ["releasenotes/notes/2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml"],"default_value_change","call",
 Ts("qiskit.synthesis.qs_decomposition","qiskit.synthesis.unitary.qsd.qs_decomposition"),
 "Before: qs_decomposition(mat)  After (same behavior): qs_decomposition(mat, opt_a1=True, opt_a2=True)",filters={"omits":[{"name":"opt_a1","position":1}]})
add("qs_decomposition default opt_a2 changed from True to None (auto-select). Verified in qsd.py at both tags.",
 ["releasenotes/notes/2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml"],"default_value_change","call",
 Ts("qiskit.synthesis.qs_decomposition","qiskit.synthesis.unitary.qsd.qs_decomposition"),
 "Pass opt_a2=True to keep old behavior.",filters={"omits":[{"name":"opt_a2","position":2}]})
add("ProductFormula (LieTrotter, SuzukiTrotter, QDrift) atomic_evolution callable now has signature f(circuit, pauli_or_op, time) -> None and appends to the given circuit instead of returning a circuit. Verified in product_formula.py at 2.5.0 (self.atomic_evolution(circuit, operator, time=1)).",
 [N20+"fixes_13858-2dacfc0431c1a6ea.yaml"],None,"call",
 [T("qiskit.synthesis.ProductFormula","__init__"),T("qiskit.synthesis.LieTrotter","__init__"),T("qiskit.synthesis.SuzukiTrotter","__init__"),T("qiskit.synthesis.QDrift","__init__"),T("qiskit.synthesis.evolution.product_formula.ProductFormula","__init__")],
 "Before: def evo(op, time): qc = QuantumCircuit(n); ...; return qc  After: def evo(circuit, op, time): circuit.append(...)  (in place, returns None).")
add("BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit (same qubits/clbits/metadata) instead of a BlueprintCircuit; copy() still returns BlueprintCircuit.",
 [N20+"fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml"],None,"call",
 [T("qiskit.circuit.library.BlueprintCircuit","copy_empty_like",True)],
 "Do not rely on blueprint-specific attributes on the result of copy_empty_like().")
add("Qiskit 2.0.0 made Bit and Register (and Qubit, Clbit, QuantumRegister, ClassicalRegister, AncillaRegister) Rust-backed: they can no longer be subclassed, base Bit()/Register() cannot be instantiated, and `is` identity is not guaranteed (release note; Python modules for them are gone at 2.5.0).",
 [N20+"add-bit-register-rust-979dd113aefb3563.yaml"],"base_class_removal","subclass",
 Ts("qiskit.circuit.Bit","qiskit.circuit.Register","qiskit.circuit.Qubit","qiskit.circuit.Clbit","qiskit.circuit.QuantumRegister","qiskit.circuit.ClassicalRegister","qiskit.circuit.AncillaRegister"),
 "Use composition instead of subclassing; compare bits with == not `is`.")
add("Qiskit 2.0.0 deleted the modules qiskit.circuit.bit, qiskit.circuit.register, qiskit.circuit.quantumregister, qiskit.circuit.classicalregister (found by tree diff; not named in the upgrade notes). The classes remain importable from qiskit.circuit.",
 ["git diff --diff-filter=D 1.4.3 2.5.0 -- qiskit/circuit"],"alias_removal","import",
 Ts("qiskit.circuit.bit","qiskit.circuit.register","qiskit.circuit.quantumregister","qiskit.circuit.classicalregister"),
 "Before: from qiskit.circuit.quantumregister import QuantumRegister, Qubit  After: from qiskit.circuit import QuantumRegister, Qubit")
add("Other module removals found by tree diff (not in upgrade notes): qiskit.utils.multiprocessing (local_hardware_info and is_main_process are still exported from qiskit.utils; implementation in qiskit.utils.parallel), qiskit.synthesis.discrete_basis.gate_sequence and commutator_decompose, qiskit.circuit.library.standard_gates.multi_control_rotation_gates (mcrx/mcry/mcrz no longer exported from standard_gates; the QuantumCircuit.mcrx/mcry/mcrz methods remain).",
 ["git diff --diff-filter=D --name-only 1.4.3 2.5.0","qiskit/utils/__init__.py at 2.5.0"],"alias_removal","reference",
 Ts("qiskit.utils.multiprocessing","qiskit.synthesis.discrete_basis.gate_sequence","qiskit.synthesis.discrete_basis.commutator_decompose","qiskit.circuit.library.standard_gates.multi_control_rotation_gates","qiskit.circuit.library.standard_gates.mcrx","qiskit.circuit.library.standard_gates.mcry","qiskit.circuit.library.standard_gates.mcrz"),
 "qiskit.utils.multiprocessing.X -> qiskit.utils.X. No public mapping verified for the others.",
 True,"No upstream note or PR read for these tree-diff findings; replacement APIs for GateSequence/commutator_decompose/mcrx-mcrz functions not confirmed.")
add("Preset stage plugins: the built-in routing/translation stage method name 'default' is reserved and is the new default; translation stage plugins must now respect gate directionality (GateDirection no longer added automatically). Custom PassManagerStagePlugin subclasses providing a translation stage may need GateDirection.",
 [N20+"translation-direction-40059e267f77e178.yaml",N20+"default-routing-e63e1bf5a1a78891.yaml",N20+"default-translation-stage-9d0335e354751af0.yaml"],None,"subclass",
 Ts("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin"),
 "Append GateDirection(pass_manager_config.coupling_map, pass_manager_config.target) to the translation stage as shown in the release note.")
add("QPY: qpy.dump can only emit versions 13+ (QPY_COMPATIBILITY_VERSION 10 -> 13, verified in qiskit/qpy/common.py); loading pulse ScheduleBlock payloads raises QpyError; QPY <13 payloads need the optional symengine/sympy.",
 [N20+"qpy-missing-symengine-ee8265348c992ef3.yaml",N20+"remove-pulse-qpy-07a96673c8f10e38.yaml"],None,"call",
 Ts("qiskit.qpy.dump","qiskit.qpy.interface.dump"),
 "Do not request version < 13; install symengine to load v10-12 payloads.")
add("ParameterExpression.sympify and array_to_latex now require the optional sympy package (MissingOptionalLibrary otherwise; sympy is no longer a dependency since 2.1).",
 [N20+"qpy-missing-symengine-ee8265348c992ef3.yaml","releasenotes/notes/2.1/no-sympy-19687d5ca814042c.yaml"],None,"call",
 [T("qiskit.circuit.ParameterExpression","sympify"),T("qiskit.visualization.array_to_latex")],
 "Install sympy explicitly.")
add("Environment: Qiskit 2.x requires 64-bit platforms (2.0), Python >= 3.10 (2.3), NumPy >= 2.0 (2.5), glibc >= 2.28 for Linux wheels (2.4). python-dateutil, symengine and sympy are no longer installed as dependencies (2.1).",
 [N20+"64-bit-only-4132f330ec7804b3.yaml","releasenotes/notes/2.3/drop-python3.9-6aedf82b4aa9ad54.yaml","releasenotes/notes/2.5/bump-numpy-1d0810023b17c90c.yaml","releasenotes/notes/2.4/bump-manylinux-1e139c60ca73b7b4.yaml","releasenotes/notes/2.1/no-dateutil-ca2ca5f5a75fbb22.yaml","releasenotes/notes/2.1/no-sympy-19687d5ca814042c.yaml","releasenotes/notes/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml"],None,"environment",None,
 "Upgrade Python/NumPy; declare dateutil/sympy/symengine directly if used.")
add("Behaviour changes without signature change, not locatable: HLS/MCX/gate-definition changes (2.1), .control(annotated=True) results (2.2/2.3), ControlFlowOp and UnitaryGate stored by value (2.0/2.3), CSPLayout seed results (2.4), VF2 max_trials semantics (2.3), CommutationChecker 1e-12 thresholds (2.0), OpenQASM3 for-loop iterator type (2.4), Clifford+T transpile no longer honouring unitary_synthesis_method (2.5). Only partly verified in source; recorded only.",
 ["releasenotes/notes/2.* (upgrade sections)"],None,"environment",None,
 "No concrete migration; review outputs that depend on exact circuits, seeds or object identity.",True,"Behavioural changes only partially verified in source; no locatable API.")
json.dump({"breaking_changes":bcs},open("bc_final_list.json","w"),indent=1)
print(len(bcs))
