import json
bcs=[]
RN="releasenotes/notes/2.0/"
def T(fqn,member=None,u=False):
    d={"fqn":fqn}
    if member is not None:
        d["member"]=member
        d["uncertain"]=bool(u)
    return d
def add(desc,ref,typ,targets,adapt,bc=None,flt=None,req=False,reqinfo=""):
    co={"type":typ}
    if targets is not None: co["targets"]=targets
    if flt: co["argFilters"]=flt
    bcs.append({"Id":len(bcs),"BC_description":desc,"Reference":ref,"bc_type":bc,"Changed_object":co,
      "Adaptation_method":adapt,"RequireInfoFlag":req,"RequireInfo":reqinfo})
def mods(*names): return [T(n) for n in names]
SRC="source: git diff 1.4.4 2.2.0 (verified absent at 2.2.0, present at 1.4.4)"

add("Qobj assembler removed in 2.0.0 (deprecated 1.2): modules qiskit.assembler, qiskit.compiler.assembler and the function qiskit.compiler.assemble (also exported from qiskit.compiler) no longer exist, nor does Instruction.assemble.",
 [RN+"remove-assemble-2d5d9cea4ca504f5.yaml","commit 69bb4391b (#13748)",SRC],"reference",
 mods("qiskit.assembler","qiskit.compiler.assemble","qiskit.compiler.assembler")+[T("qiskit.circuit.Instruction","assemble",True)],
 "Before: qobj = assemble(circuits, backend); After: pass circuits directly to backend.run / primitives; bind parameters with QuantumCircuit.assign_parameters (per 1.2 deprecation note releasenotes/notes/1.2/deprecate_assemble-67486b4d0a8d4f96.yaml).","method_removal")

add("Qiskit Pulse removed completely in 2.0.0: qiskit.pulse, qiskit.scheduler, qiskit.compiler.schedule/sequence (modules scheduler.py, sequencer.py), qiskit.visualization.pulse_drawer and qiskit.visualization.pulse_v2 are gone.",
 [RN+"remove-pulse-eb43f66499092489.yaml",RN+"remove-schedule-sequence-a6249577da8d1c86.yaml",RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml","commit fdd5e96d6 (#13872)","commit 9ae0a808b (#13809)",SRC],"reference",
 mods("qiskit.pulse","qiskit.scheduler","qiskit.compiler.schedule","qiskit.compiler.sequence","qiskit.compiler.scheduler","qiskit.compiler.sequencer","qiskit.visualization.pulse_drawer","qiskit.visualization.pulse_v2"),
 "No replacement exists in Qiskit (release note: removed 'with no proposed alternative'; Pulse users must stay on Qiskit < 2.0).","class_removal",req=True,
 reqinfo="No official migration: fix depends on how the client used pulse/schedule/sequence.")

add("Calibration APIs removed in 2.0.0 (Pulse removal): QuantumCircuit.calibrations / add_calibration / has_calibration_for; DAGCircuit.calibrations / has_calibration_for; DAGDependency.calibrations; Target.has_calibration / get_calibration / instruction_schedule_map / update_from_instruction_schedule_map; BackendV2.instruction_schedule_map / drive_channel / measure_channel / acquire_channel / control_channel. Verified: defs present at 1.4.4 in quantumcircuit.py, target.py, providers/backend.py, absent at 2.2.0. Note QuantumCircuit.duration still exists at 2.2.0 (unrelated).",
 [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml",RN+"remove-pulse-eb43f66499092489.yaml","commit 5184ca43d (#13861)",SRC],"reference",
 [T(c,m,True) for c,ms in [("qiskit.circuit.QuantumCircuit",["calibrations","add_calibration","has_calibration_for"]),
   ("qiskit.dagcircuit.DAGCircuit",["calibrations","has_calibration_for"]),
   ("qiskit.dagcircuit.DAGDependency",["calibrations"]),
   ("qiskit.transpiler.Target",["has_calibration","get_calibration","instruction_schedule_map","update_from_instruction_schedule_map"]),
   ("qiskit.providers.BackendV2",["instruction_schedule_map","drive_channel","measure_channel","acquire_channel","control_channel"])] for m in ms],
 "No replacement; pulse-level calibrations are not supported in 2.x. Remove the calls; gate durations/errors live in Target (Target.add_instruction / InstructionProperties).","method_removal",req=True,
 reqinfo="Release notes give no migration for calibration access; fix depends on the client's use.")

add("Calibration-related transpiler passes and functions removed in 2.0.0: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle, rzx_templates, and the qiskit.transpiler.passes.calibration package. Verified at both tags (exports in qiskit/transpiler/passes/__init__.py, calibration/, scheduling/alignments, optimization/).",
 [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml","commit 4ae023a32 (#13798)",SRC],"reference",
 mods("qiskit.transpiler.passes.PulseGates","qiskit.transpiler.passes.ValidatePulseGates","qiskit.transpiler.passes.RXCalibrationBuilder","qiskit.transpiler.passes.RZXCalibrationBuilder","qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho","qiskit.transpiler.passes.EchoRZXWeylDecomposition","qiskit.transpiler.passes.NormalizeRXAngle","qiskit.transpiler.passes.rzx_templates","qiskit.transpiler.passes.calibration",
  "qiskit.transpiler.passes.optimization.EchoRZXWeylDecomposition","qiskit.transpiler.passes.optimization.NormalizeRXAngle","qiskit.transpiler.passes.scheduling.ValidatePulseGates","qiskit.transpiler.passes.scheduling.alignments.ValidatePulseGates"),
 "No replacement provided; remove the pass from pass managers.","class_removal",req=True,reqinfo="Release note gives no replacement.")

add("Removed arguments of transpile() and generate_preset_pass_manager() in 2.0.0: inst_map, backend_properties, instruction_durations, timing_constraints (all removed from the signatures; verified at both tags). Removing inst_map also shifts positional parameters (coupling_map moved from position 4 to 3 in transpile). Custom basis via basis_gates now raises ValueError; passing coupling_map/basis_gates with a backend warns.",
 [RN+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml",RN+"remove-backend-props-transpiler-64aa771784084313.yaml",RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml",SRC],"call",
 mods("qiskit.compiler.transpile","qiskit.transpile","qiskit.compiler.transpiler.transpile","qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
 "Before: transpile(qc, backend, instruction_durations=d, timing_constraints=tc); After: build target = Target.from_configuration(basis_gates=..., num_qubits=..., instruction_durations=d, timing_constraints=tc) and call transpile(qc, target=target) (from release note remove-deprecated-transpile-args). inst_map/backend_properties: put calibrations/properties into the Target (Target.add_instruction).","optional_param_removal")

add("PassManagerConfig.__init__ no longer accepts inst_map and backend_properties (2.0.0). instruction_durations and timing_constraints are still accepted at 2.2.0 (verified in passmanager_config.py).",
 [RN+"remove-backend-props-transpiler-64aa771784084313.yaml",RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml",SRC],"call",
 [T("qiskit.transpiler.PassManagerConfig","__init__"),T("qiskit.transpiler.passmanager_config.PassManagerConfig","__init__")],
 "Drop inst_map= and backend_properties=; provide the information through target=.","optional_param_removal")

add("Target.from_configuration no longer accepts inst_map and backend_properties (2.0.0); instruction_durations, timing_constraints and custom_name_mapping remain (verified at 2.2.0). Positional parameters after coupling_map shift.",
 [RN+"remove-backend-props-transpiler-64aa771784084313.yaml",RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml",SRC],"call",
 [T("qiskit.transpiler.Target","from_configuration"),T("qiskit.transpiler.target.Target","from_configuration")],
 "Drop inst_map= / backend_properties=; use instruction_durations= and Target.add_instruction for per-instruction properties.","optional_param_removal")

add("generate_routing_passmanager: backend_properties parameter removed and seed_transpiler default changed from None to -1 (2.0.0), which also moves seed_transpiler one position earlier. Verified in preset_passmanagers/common.py.",
 [RN+"vf2-order-3ef2b4ca5ebd0588.yaml",RN+"remove-backend-props-transpiler-64aa771784084313.yaml",SRC],"call",
 [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager")],
 "Before: generate_routing_passmanager(rp, target, coupling_map, vf2_call_limit, backend_properties, seed); After: pass seed_transpiler by keyword; set seed_transpiler=None explicitly to keep the old default.","default_value_change",
 flt={"omits":[{"name":"seed_transpiler","position":None}]} if False else None)

add("BackendV1 model removed in 2.0.0 (deprecated 1.2): BackendV1, qiskit.providers.models (BackendConfiguration, BackendProperties, BackendStatus, ...), BackendV2Converter and convert_to_target (qiskit.providers.backend_compat), Target.target_to_backend_properties (module function in qiskit.transpiler.target), BackendPropertyError. Also removed: qiskit.providers.fake_provider.utils.backend_converter and json_decoder. Verified module/def absent at 2.2.0.",
 [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","commit 9c00a936d (#13793)",SRC],"reference",
 mods("qiskit.providers.BackendV1","qiskit.providers.backend.BackendV1","qiskit.providers.models","qiskit.providers.backend_compat","qiskit.providers.BackendV2Converter","qiskit.providers.convert_to_target","qiskit.providers.fake_provider.utils.backend_converter","qiskit.transpiler.target.target_to_backend_properties"),
 "Port the backend to BackendV2 (see https://qisk.it/backendV1-to-V2 referenced in releasenotes/notes/1.2/backendv1-d0d0642ed38fed3c.yaml) or expose a Target; use primitives for execution.","class_removal",req=True,
 reqinfo="Migration depends on the backend's purpose; no one-to-one replacement for removed model classes.")

add("Provider and ProviderV1 abstract base classes removed in 2.0.0 (deprecated 1.1). qiskit.providers.Provider/ProviderV1 and qiskit.providers.provider module are gone (2.2.0 qiskit/providers/__init__.py only mentions Provider in docs).",
 [RN+"remove_provider_abc-87b611c223311a40.yaml","commit b89dd7ff7 (#13435)",SRC],"reference",
 mods("qiskit.providers.Provider","qiskit.providers.ProviderV1","qiskit.providers.provider"),
 "Remove ProviderV1 as parent class; keep name/backends() and implement get_backend yourself (example in release note).","class_removal")

add("qiskit.qobj module and all Qobj classes removed in 2.0.0 (QasmQobj, PulseQobj, QobjHeader, ...). MeasLevel/MeasReturnType moved from qiskit.qobj.utils to qiskit.result (verified 2.2.0 qiskit/result/__init__.py).",
 [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml","commit 9c00a936d (#13793)",SRC],"reference",
 mods("qiskit.qobj"),
 "Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType; After: from qiskit.result import MeasLevel, MeasReturnType. Other Qobj classes have no replacement.","alias_removal")

add("V1 fake backends and bases removed from qiskit.providers.fake_provider in 2.0.0: FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1. Verified absent in 2.2.0 fake_provider/__init__.py.",
 [RN+"remove-fake-v1-backends-b66bc47886702904.yaml","commit fcb5d29c6 (#13805)",SRC],"reference",
 mods(*["qiskit.providers.fake_provider."+n for n in "FakeBackend FakePulseBackend FakeQasmBackend Fake1Q FakeOpenPulse2Q FakeOpenPulse3Q Fake5QV1 Fake20QV1 Fake7QPulseV1 Fake27QPulseV1 Fake127QPulseV1".split()]+["qiskit.providers.fake_provider.fake_backend","qiskit.providers.fake_provider.fake_qasm_backend","qiskit.providers.fake_provider.fake_1q"]),
 "Use qiskit.providers.fake_provider.GenericBackendV2(num_qubits, ...) (release note remove-fake-v1-backends).","class_removal")

add("GenericBackendV2.__init__ lost the pulse-related keyword-only parameters calibrate_instructions and pulse_channels (2.0.0). Verified signature at both tags.",
 [RN+"remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml",SRC],"call",
 [T("qiskit.providers.fake_provider.GenericBackendV2","__init__"),T("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2","__init__")],
 "Remove calibrate_instructions= and pulse_channels= arguments.","optional_param_removal")

add("Result.__init__ now keyword-only (backend_name, backend_version, job_id, success, results, date, status, header); positional arguments are rejected and qobj_id is no longer consumed (2.0.0). Verified signature at both tags (1.4.4: *args).",
 [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml",SRC],"call",
 [T("qiskit.result.Result","__init__"),T("qiskit.result.result.Result","__init__")],
 "Before: Result('name', 'v', 'id', True, results); After: Result(backend_name='name', backend_version='v', job_id='id', success=True, results=results).","param_reordering")

add("Primitives V1 implementations and unversioned aliases removed in 2.0.0: Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator, BaseSampler (qiskit.primitives); BaseEstimatorV1/BaseSamplerV1 kept. Verified exports absent at 2.2.0.",
 [RN+"remove-v1-primitive-impl-65ef9518013a1778.yaml","commit af52fd978 (#13877)",SRC],"reference",
 [T("qiskit.primitives."+n) for n in "Estimator Sampler BackendEstimator BackendSampler BaseEstimator BaseSampler".split()]+
 [T("qiskit.primitives."+m) for m in ("estimator","sampler","backend_estimator","backend_sampler")],
 "Estimator -> StatevectorEstimator, Sampler -> StatevectorSampler, BackendEstimator -> BackendEstimatorV2, BackendSampler -> BackendSamplerV2, BaseEstimator/BaseSampler -> BaseEstimatorV2/BaseSamplerV2 (or BaseEstimatorV1/BaseSamplerV1 for the V1 interface). V2 primitives use a PUB-based run() API and result shape, so call sites must be rewritten (release note + docs primitives V2 section).","class_removal",req=True,
 reqinfo="V2 interfaces are not drop-in (different run() arguments and result types); BaseEstimator->? mapping chosen by client use.")

add("Primitive utility functions init_circuit, init_observable and final_measurement_mapping removed from qiskit.primitives.utils in 2.0.0.",
 [RN+"remove-v1-primitive-impl-65ef9518013a1778.yaml",SRC],"reference",
 [T("qiskit.primitives.utils.init_circuit"),T("qiskit.primitives.utils.init_observable"),T("qiskit.primitives.utils.final_measurement_mapping")],
 "init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor; final_measurement_mapping -> QuantumCircuit.layout + SparsePauliOp.apply_layout, or mthree.utils.final_measurement_mapping.","method_removal")

add("qiskit.result.mitigation module removed in 2.0.0 (LocalReadoutMitigator, CorrelatedReadoutMitigator and utils); deprecated 1.3. Also removed from qiskit.result namespace.",
 [RN+"remove-result-mitigators-e9b97fb2f9349b1c.yaml",SRC],"reference",
 mods("qiskit.result.mitigation","qiskit.result.LocalReadoutMitigator","qiskit.result.CorrelatedReadoutMitigator"),
 "No alternative in Qiskit; use mthree (https://github.com/Qiskit/qiskit-addon-mthree).","class_removal")

add("qiskit.circuit.classicalfunction module (classical_function, ClassicalFunction, BooleanExpression, ...) removed in 2.0.0. PhaseOracle no longer accepts a synthesizer argument and its expression must be a string or BooleanExpression-like (2.2.0 PhaseOracle.__init__(expression, var_order)).",
 [RN+"remove_classical_function-7d9057bc5c77d268.yaml",RN+"boolean_expression_update-39c19edbbe71ba0d.yaml","commit b83298bdf (#13815)","commit d59e0c22c (#13769)",SRC],"reference",
 mods("qiskit.circuit.classicalfunction")+[T("qiskit.circuit.library.PhaseOracle","__init__"),T("qiskit.circuit.library.phase_oracle.PhaseOracle","__init__")],
 "Use PhaseOracleGate / BitFlipOracleGate for boolean-expression circuits; for PhaseOracle drop the synthesizer argument.","class_removal",req=True,
 reqinfo="Exact PhaseOracleGate/BitFlipOracleGate migration (signatures, qubit ordering) not verified for each use; note PhaseOracle itself is deprecated in 2.2 (releasenotes/notes/2.2/deprecate-circuit-libraries-d39877bc0e962f05.yaml).")

add("Accidentally-public QuantumCircuit helpers removed in 2.0.0: cast, cbit_argument_conversion, cls_instances, cls_prefix, qbit_argument_conversion. Verified defs absent at 2.2.0.",
 [RN+"remove-circuit-cruft-30740668cf2f04e0.yaml","commit 589b33892 (#13893)",SRC],"reference",
 [T("qiskit.circuit.QuantumCircuit",m,m!="cast") for m in ("cast","cbit_argument_conversion","cls_instances","cls_prefix","qbit_argument_conversion")],
 "No replacement provided (release note).","method_removal",req=True,reqinfo="No upstream replacement.")

add("qiskit.circuit.add_control module and its add_control function removed in 2.0.0.",
 [RN+"private-add_control-2367872c0f7136c4.yaml","commit 63445e923 (#13177)",SRC],"reference",
 mods("qiskit.circuit.add_control"),
 "Before: add_control(SomeGate(...), n); After: SomeGate(...).control(n) (Gate.control).","method_removal")

add("The dag keyword argument of DAGNode/DAGOpNode/DAGInNode/DAGOutNode constructors removed in 2.0.0 (keyword-only in 1.4.4 Rust signature `*, dag=None`; absent at 2.2.0).",
 [RN+"removal_13022-13f237b337e3d5fb.yaml","commit cc64dd72d (#13863)","crates/circuit/src/dag_node.rs at both tags"],"call",
 [T(f"qiskit.dagcircuit.{c}","__init__") for c in ("DAGNode","DAGOpNode","DAGInNode","DAGOutNode")],
 "Remove dag=... argument (it was ignored since 1.3).","optional_param_removal",flt={"keywords":["dag"]})

add("DAGNode.sort_key attribute removed in 2.0.0 (Rust PyO3 getter present at 1.4.4 dag_node.rs, absent at 2.2.0).",
 [RN+"remove-deprecated-sort-key-8921c52db826c8ba.yaml","commit 75436a485 (#13736)",SRC],"read",
 [T(f"qiskit.dagcircuit.{c}","sort_key",c=="DAGNode") for c in ("DAGNode","DAGOpNode","DAGInNode","DAGOutNode")],
 "Compute the key manually: str(node.wire) for in/out nodes, else ','.join(f'{dag.find_bit(q).index:04d}' for q in chain(node.qargs,node.cargs)) (release note).","field_removal")

add("deprecate_function and deprecate_arguments decorators removed from qiskit.utils in 2.0.0.",
 [RN+"deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml","commit 1ae287bd9 (#13448)",SRC],"reference",
 mods("qiskit.utils.deprecate_function","qiskit.utils.deprecate_arguments","qiskit.utils.deprecation.deprecate_function","qiskit.utils.deprecation.deprecate_arguments"),
 "@deprecate_function -> @deprecate_func; @deprecate_arguments -> @deprecate_arg (release note).","method_removal")

add("Module qiskit.utils.multiprocessing no longer exists at 2.2.0 (moved into qiskit.utils.parallel by commit cd2bd5244 #12412); local_hardware_info and is_main_process remain importable from qiskit.utils. Not covered by a release note; found via git diff.",
 ["commit cd2bd5244 (#12412)",SRC],"reference",
 mods("qiskit.utils.multiprocessing"),
 "Before: from qiskit.utils.multiprocessing import local_hardware_info; After: from qiskit.utils import local_hardware_info.","alias_removal")

add("Instruction.c_if, Instruction.condition, Instruction.condition_bits and InstructionSet.c_if removed in 2.0.0 (deprecated 1.3). Defs present at 1.4.4 instruction.py/instructionset.py, absent at 2.2.0. Gates inherit from Instruction.",
 [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml","commit 6c7ee8fbc (#13506)",SRC],"reference",
 [T("qiskit.circuit.Instruction","c_if",True),T("qiskit.circuit.Instruction","condition_bits",True),T("qiskit.circuit.Instruction","condition"),
  T("qiskit.circuit.Gate","c_if",True),T("qiskit.circuit.InstructionSet","c_if",True),T("qiskit.circuit.instructionset.InstructionSet","c_if",True)],
 "Before: qc.x(0).c_if(0, 1); After: with qc.if_test((qc.clbits[0], True)): qc.x(0) (IfElseOp, release note remove-deadweight).","method_removal")

add("Instruction.duration and Instruction.unit attributes and the duration/unit constructor arguments removed in 2.0.0 (deprecated 1.3). 1.4.4 Instruction.__init__(name,num_qubits,num_clbits,params,duration=None,unit='dt',label=None); 2.2.0 has no duration/unit. QuantumCircuit.duration is NOT removed.",
 [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml",SRC],"reference",
 [T("qiskit.circuit.Instruction","duration"),T("qiskit.circuit.Instruction","unit"),T("qiskit.circuit.Instruction","__init__"),T("qiskit.circuit.Gate","duration"),T("qiskit.circuit.Gate","unit")],
 "Set durations on the Target (InstructionProperties.duration, in seconds) and pass target= to scheduling/padding passes and timeline drawer.","field_removal")

add("Legacy transpiler passes removed in 2.0.0: StochasticSwap (and the 'stochastic' routing plugin / routing_method='stochastic'), CXCancellation, ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures, ConvertConditionsToIfOps. Verified module and export absent at 2.2.0.",
 [RN+"remove-stochastic-swap-88e2d6be4c0d5713.yaml",RN+"remove_cxcancellation_11937-1d225c4331b7b4e2.yaml",RN+"drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml",RN+"remove-deadweight-5d68e3fa42fc19bd.yaml","commits 682e2d311 76e68ffd1 bd3069333",SRC],"reference",
 mods(*["qiskit.transpiler.passes."+n for n in "StochasticSwap CXCancellation ASAPSchedule ALAPSchedule DynamicalDecoupling AlignMeasures ConvertConditionsToIfOps".split()]+
 ["qiskit.transpiler.passes.routing.StochasticSwap","qiskit.transpiler.passes.routing.stochastic_swap","qiskit.transpiler.passes.optimization.CXCancellation","qiskit.transpiler.passes.scheduling.ASAPSchedule","qiskit.transpiler.passes.scheduling.ALAPSchedule","qiskit.transpiler.passes.scheduling.DynamicalDecoupling","qiskit.transpiler.passes.scheduling.AlignMeasures","qiskit.transpiler.passes.utils.ConvertConditionsToIfOps","qiskit.transpiler.CXCancellation"]),
 "StochasticSwap -> SabreSwap (routing_method='sabre'); CXCancellation -> InverseCancellation([CXGate()]); ASAPSchedule/ALAPSchedule -> ASAPScheduleAnalysis/ALAPScheduleAnalysis + PadDelay; DynamicalDecoupling -> ALAPScheduleAnalysis + PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule; ConvertConditionsToIfOps -> IfElseOp directly.","class_removal")

add("PadDelay and PadDynamicalDecoupling now need a Target or InstructionDurations: they no longer read the removed Instruction.duration, and BasePadding.run raises when neither target nor durations is set (2.2.0 base_padding.py line ~80). PadDelay gained a durations parameter.",
 [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml","qiskit/transpiler/passes/scheduling/padding/base_padding.py at 2.2.0"],"call",
 [T("qiskit.transpiler.passes.PadDelay","__init__"),T("qiskit.transpiler.passes.PadDynamicalDecoupling","__init__")],
 "Before: PadDelay(); After: PadDelay(target=backend.target) or PadDelay(durations=InstructionDurations(...)); likewise PadDynamicalDecoupling(durations=..., dd_sequence=..., target=...).","required_param_addition")

add("The timeline drawer (qiskit.visualization.timeline_drawer) requires target= in 2.0.0 because instructions no longer carry durations (timeline/interface.py raises when target is None at 2.2.0).",
 [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml","qiskit/visualization/timeline/interface.py at 2.2.0"],"call",
 [T("qiskit.visualization.timeline_drawer"),T("qiskit.visualization.timeline.draw"),T("qiskit.visualization.timeline.interface.draw")],
 "Before: timeline_drawer(circuit); After: timeline_drawer(circuit, target=backend.target).","required_param_addition")

add("circuit_drawer / QuantumCircuit.draw: default of idle_wires changed from True-like (False/None -> True) to 'auto' in 2.0.0 (hides idle wires when the circuit has a layout). 1.4.4 default `circuit_idle_wires` True, 2.2.0 'auto' (circuit_visualization.py). omits positions: circuit_drawer idle_wires index 10; QuantumCircuit.draw idle_wires index 9 (self not counted).",
 [RN+"closes_12361-d3ea2c442a4a74a7.yaml","qiskit/visualization/circuit/circuit_visualization.py at both tags"],"call",
 [T("qiskit.visualization.circuit_drawer"),T("qiskit.visualization.circuit.circuit_visualization.circuit_drawer"),T("qiskit.circuit.QuantumCircuit","draw")],
 "To keep the old output for laid-out circuits pass idle_wires=True explicitly.","default_value_change")

add("QuantumCircuit.measure_active now names the created classical register 'meas' instead of 'measure' (2.0.0).",
 [RN+"closes_12345-2356fd2d919e3f4a.yaml"],"call",[T("qiskit.circuit.QuantumCircuit","measure_active")],
 "Update code or result keys that rely on the register name 'measure' to 'meas'.",None)

add("DAGCircuit.control_flow_op_nodes now returns an empty list instead of None when there are none (2.0.0). Verified Rust signature Option<Vec> at 1.4.4, Vec at 2.2.0.",
 [RN+"control-flow-op-nodes-ceece8c398bd30ee.yaml","crates/circuit/src/dag_circuit.rs at both tags"],"call",
 [T("qiskit.dagcircuit.DAGCircuit","control_flow_op_nodes")],
 "Before: if dag.control_flow_op_nodes() is None; After: nodes = dag.control_flow_op_nodes(); if not nodes: ...",None)

add("qiskit.qpy changes in 2.0.0-2.2.0: dump() default use_symengine changed True->False (positional index 3), default version changed from QPY 13 to 16 (index 4) and QPY_COMPATIBILITY_VERSION raised 10->13, so version<13 can no longer be emitted; ScheduleBlock serialization removed. Verified qpy/interface.py and common.py at both tags.",
 [RN+"qpy-missing-symengine-ee8265348c992ef3.yaml","releasenotes/notes/2.2/qpy-circuit-start-table-ac5d23c239bc4c68.yaml",RN+"remove-pulse-qpy-07a96673c8f10e38.yaml",SRC],"call",
 [T("qiskit.qpy.dump"),T("qiskit.qpy.interface.dump")],
 "Pass version= explicitly if an older format (>=13) is needed; versions 10-12 are no longer supported by dump. Loading v10-12 payloads requires symengine to be installed separately.","default_value_change")

add("qs_decomposition defaults opt_a1 and opt_a2 changed from True to None (auto-select based on whether the unitary is controlled) in 2.2.0; the CX count/structure of the output may change. Verified qsd.py at both tags.",
 ["releasenotes/notes/2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml",SRC],"call",
 [T("qiskit.synthesis.qs_decomposition"),T("qiskit.synthesis.unitary.qsd.qs_decomposition")],
 "To keep old behaviour pass opt_a1=True, opt_a2=True.","default_value_change")

add("SolovayKitaev defaults: depth raised (10 -> 12 in config default, 12 in constructor) and reps to 5; basic approximation serialization format changed from .npy to a Rust bincode format; qiskit.synthesis.discrete_basis.commutator_decompose and gate_sequence (GateSequence) modules removed by 2.2.0 (Rust port, commit 892b369ea #14203). Verified solovay_kitaev_synthesis.py defaults and absent modules at 2.2.0.",
 ["releasenotes/notes/2.1/sk-rust-cfd5b85115e7e858.yaml","commit 892b369ea (#14203)",SRC],"reference",
 [T("qiskit.synthesis.discrete_basis.commutator_decompose"),T("qiskit.synthesis.discrete_basis.gate_sequence"),T("qiskit.transpiler.passes.SolovayKitaev","__init__"),T("qiskit.transpiler.passes.synthesis.SolovayKitaev","__init__")],
 "Pass depth=/reps= explicitly to retain previous precision; load old .npy approximation files (still readable) and re-save. Removed modules: no replacement documented.","alias_removal",req=True,reqinfo="No replacement documented for GateSequence/commutator_decompose; reps default of the previous version not re-verified.")

add("BlueprintCircuit.copy_empty_like now returns a QuantumCircuit instead of a BlueprintCircuit (2.0.0); copy() still returns a BlueprintCircuit.",
 [RN+"fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml"],"call",
 [T("qiskit.circuit.library.BlueprintCircuit","copy_empty_like"),T("qiskit.circuit.library.blueprintcircuit.BlueprintCircuit","copy_empty_like")],
 "Do not rely on the result being a BlueprintCircuit (e.g. subclass hooks); use copy() if the blueprint type is required.",None)

add("Bit and Register (and Qubit/Clbit/QuantumRegister/ClassicalRegister) are now Rust-backed: cannot be subclassed, base Bit/Register cannot be instantiated, and identity (`is`) comparison is no longer guaranteed (2.0.0). Modules qiskit.circuit.bit, register, quantumregister, classicalregister were deleted at 2.2.0 (classes still exported from qiskit.circuit).",
 [RN+"add-bit-register-rust-979dd113aefb3563.yaml",SRC],"subclass",
 [T("qiskit.circuit.Bit"),T("qiskit.circuit.Register"),T("qiskit.circuit.Qubit"),T("qiskit.circuit.Clbit"),T("qiskit.circuit.QuantumRegister"),T("qiskit.circuit.ClassicalRegister")],
 "Compose instead of subclassing; compare with == rather than `is`. Imports from the deleted submodules (qiskit.circuit.quantumregister etc.) must switch to qiskit.circuit.",None,req=True,
 reqinfo="Whether the deleted submodule import paths remain resolvable via shims at 2.2.0 not confirmed; no migration given for subclasses.")

add("Plugin API for transpiler stages: translation plugins must now respect Target gate directionality (add GateDirection themselves), preset pass managers no longer populate pre_optimization, and 'default' is a reserved plugin name for routing/translation stages (2.0.0).",
 [RN+"translation-direction-40059e267f77e178.yaml",RN+"default-routing-e63e1bf5a1a78891.yaml",RN+"default-translation-stage-9d0335e354751af0.yaml"],"subclass",
 [T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
 "Append GateDirection(coupling_map, target) at the end of a translation plugin's pass manager (example in release note).",None)

add("UnitaryGate stored in a circuit is no longer shared by reference and its matrix is not in CircuitInstruction.params (2.0.0); control() of UnitaryGate now uses qs_decomposition (2.1).",
 [RN+"unitary-gate-rs-e51f0928d053accd.yaml","releasenotes/notes/2.1/improve-controlled-UnitaryGate-5f3aa3d44034cfa7.yaml"],"read",
 [T("qiskit.circuit.CircuitInstruction","params",False)] if False else [T("qiskit.circuit.library.UnitaryGate","params")],
 "Access the matrix via CircuitInstruction.matrix or UnitaryGate.params; replace instructions with qc.data[i] = qc.data[i].replace(operation=new_op) instead of mutating in place.",None)

add("Environment requirements changed: 32-bit platforms unsupported (2.0.0); sympy and symengine no longer installed with Qiskit (symengine only for loading QPY v10-12, sympy for ParameterExpression.sympify, array_to_latex, Operator.draw latex, TemplateOptimization, SparsePauliOp.simplify with parameters; 2.0/2.1); python-dateutil no longer installed (2.1); Rust >=1.85 to build from source (2.2); Python 3.9 support deprecated, removal planned for 2.3.",
 [RN+"64-bit-only-4132f330ec7804b3.yaml",RN+"qpy-missing-symengine-ee8265348c992ef3.yaml","releasenotes/notes/2.1/no-sympy-19687d5ca814042c.yaml","releasenotes/notes/2.1/no-dateutil-ca2ca5f5a75fbb22.yaml","releasenotes/notes/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml","releasenotes/notes/2.2/bump-msrv-185-42b9306217cb816a.yaml","releasenotes/notes/2.1/deprecate-3.9-b0c1d363a38cafbd.yaml"],"environment",None,
 "Declare sympy, symengine (QPY<=12 only) and python-dateutil as explicit dependencies where the client uses them.",None)

add("Behavioural changes recorded without a locatable symbol (2.0-2.2): preset transpile default routing/translation plugin names are 'default' (aliases of sabre/translator); CommutationChecker / RemoveIdentityEquivalent use fidelity threshold 1e-12; ParameterExpression reimplemented in Rust (minor differences possible); standard gate definitions (HalfAdderGate, ModularAdderGate, ExcitationPreserving, MCX control(annotated=True)) changed; SparsePauliOp.assign_parameters output dtype complex when fully bound; PassManager always sets original_circuit_indices/num_input_qubits; QPY_VERSION is now 16; sympy-based features raise MissingOptionalLibrary.",
 [RN+"default-routing-e63e1bf5a1a78891.yaml",RN+"cc-gate-fidelity-bde7a01dc8c56e29.yaml","releasenotes/notes/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml","releasenotes/notes/2.1/add-new-half-adder-6532be58252b2a86.yaml","releasenotes/notes/2.2/VanRentergem_modular_adder-957957b56b8e57fb.yaml","releasenotes/notes/2.1/excitation-preserving-xx-plus-yy-7c72028cd09f9d04.yaml","releasenotes/notes/2.2/fix-controlled-mcx-gates-6972270a555fe418.yaml","releasenotes/notes/2.2/sparsepauliop-assign_parameters-dtype-c0fef1f957beb1b2.yaml","releasenotes/notes/2.2/default-transpile-properties-610c0f16ec967f34.yaml"],"environment",None,
 "No code change is required by the sources; re-check numerical/structural expectations (gate counts, circuit definitions, register names) in tests.",None,
 req=True,reqinfo="Not verified against the source function bodies; recorded as a non-locatable note only.")

json.dump({"breaking_changes":bcs},open('/home/usr/experiment-pybdupdater/runs/claude-sonnet-5-5/stage1__qiskit-1.4.4-2.2.0__r1/work/bc_final_list.json','w'),indent=1)
print(len(bcs))
