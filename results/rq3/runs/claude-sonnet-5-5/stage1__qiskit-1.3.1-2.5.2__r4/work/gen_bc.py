import json
bcs = []
N = "releasenotes/notes/"
def T(*fqns): return [{"fqn": f, "member": None} for f in fqns]
def M(classes, members, unc=()):
    out = []
    for c in classes:
        for m in members:
            d = {"fqn": c, "member": m, "uncertain": m in unc}
            out.append(d)
    return out
def add(desc, ref, bt, typ, targets, adapt, flag=False, req="", filt=None, extra=None):
    co = {"type": typ}
    if targets is not None: co["targets"] = targets
    if filt: co["argFilters"] = filt
    if extra: co.update(extra)
    bcs.append({"Id": len(bcs), "BC_description": desc, "Reference": ref, "bc_type": bt,
                "Changed_object": co, "Adaptation_method": adapt,
                "RequireInfoFlag": flag, "RequireInfo": req})

QC = ["qiskit.circuit.QuantumCircuit", "qiskit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
DAGC = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]
DAGDEP = ["qiskit.dagcircuit.DAGDependency", "qiskit.dagcircuit.dagdependency.DAGDependency"]
INS = ["qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction", "qiskit.circuit.Gate", "qiskit.circuit.gate.Gate"]
TGT = ["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"]
BV2 = ["qiskit.providers.BackendV2", "qiskit.providers.backend.BackendV2"]
DNODE = ["qiskit.dagcircuit.DAGNode", "qiskit.dagcircuit.dagnode.DAGNode"]
PASSES = "qiskit.transpiler.passes."

# 0 pulse
add("Qiskit Pulse (the whole qiskit.pulse package, ScheduleBlock/Schedule, channels, instruction schedule maps, pulse visualization qiskit.visualization.pulse_v2, and pulse-gate support) was removed in 2.0, after deprecation in 1.3. Verified: qiskit/pulse (37 files at 1.3.1) and qiskit/visualization/pulse_v2 do not exist at 2.5.2.",
    [N+"2.0/remove-pulse-eb43f66499092489.yaml (upgrade)", "git ls-tree 1.3.1 vs 2.5.2: qiskit/pulse, qiskit/visualization/pulse_v2"],
    None, "reference", T("qiskit.pulse", "qiskit.visualization.pulse_v2"),
    "No in-library replacement; pulse-level programs must stay on Qiskit < 2.0 (release note: migration to Qiskit Dynamics is on hold). Remove pulse imports and ScheduleBlock use.", False, "")
# 1 scheduler / compiler schedule sequence
add("qiskit.scheduler, qiskit.compiler.schedule and qiskit.compiler.sequence (also exported as qiskit.schedule / qiskit.sequence) plus ScheduleConfig and schedule_circuit were removed in 2.0 (pulse removal). Verified absent at 2.5.2 (qiskit/scheduler, qiskit/compiler/scheduler.py, sequencer.py); qiskit/__init__.py at 1.3.1 exported schedule and sequence.",
    [N+"2.0/remove-schedule-sequence-a6249577da8d1c86.yaml", N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],
    "method_removal", "reference",
    T("qiskit.schedule", "qiskit.sequence", "qiskit.compiler.schedule", "qiskit.compiler.sequence", "qiskit.compiler.scheduler", "qiskit.compiler.sequencer", "qiskit.scheduler"),
    "No replacement proposed upstream (release note: 'no proposed alternative').", False, "")
# 2 assemble / qobj
add("The assembler and Qobj model were removed in 2.0: qiskit.assemble / qiskit.compiler.assemble, qiskit.assembler (assemble_circuits, assemble_schedules, disassemble, RunConfig), the whole qiskit.qobj package (QasmQobj, PulseQobj, ... ) and Instruction.assemble. Verified absent at 2.5.2. MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result (qiskit/result/models.py at 2.5.2).",
    [N+"2.0/remove-assemble-2d5d9cea4ca504f5.yaml", N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],
    "method_removal", "reference",
    T("qiskit.assemble", "qiskit.compiler.assemble", "qiskit.compiler.assembler", "qiskit.assembler", "qiskit.qobj") + M(INS, ["assemble"], unc=("assemble",)),
    "Before: qobj = assemble(circuits, backend) -> After: transpile and pass circuits straight to a BackendV2 / primitives (StatevectorSampler, BackendSamplerV2). Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType -> After: from qiskit.result import MeasLevel, MeasReturnType.", False, "")
# 3 BackendV1 etc
add("The BackendV1 model was removed in 2.0: BackendV1, BackendV2Converter, convert_to_target, everything in qiskit.providers.models (BackendConfiguration, BackendProperties, BackendStatus, PulseDefaults, ...), BackendPropertyError and BackendConfigurationError. BackendSamplerV2/BackendEstimatorV2, plot_gate_map, plot_error_map, plot_circuit_layout, transpile and generate_preset_pass_manager no longer accept BackendV1. Verified: qiskit/providers/models and backend_compat.py absent, class BackendV1 absent from backend.py at 2.5.2.",
    [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", N+"1.2/backendv1-d0d0642ed38fed3c.yaml"],
    "class_removal", "reference",
    T("qiskit.providers.BackendV1", "qiskit.providers.backend.BackendV1", "qiskit.providers.BackendV2Converter", "qiskit.providers.convert_to_target", "qiskit.providers.backend_compat", "qiskit.providers.models", "qiskit.providers.BackendPropertyError", "qiskit.providers.BackendConfigurationError", "qiskit.providers.exceptions.BackendPropertyError", "qiskit.providers.exceptions.BackendConfigurationError"),
    "Port the backend to BackendV2 (expose a Target; see https://qisk.it/backendV1-to-V2), or build a Target directly. Per-instruction errors/durations go on Target via Target.add_instruction.", False, "")
# 4 Provider
add("The Provider and ProviderV1 abstract base classes were removed in 2.0 (deprecated since 1.1). Verified: qiskit/providers/provider.py absent at 2.5.2.",
    [N+"2.0/remove_provider_abc-87b611c223311a40.yaml"],
    "class_removal", "reference",
    T("qiskit.providers.Provider", "qiskit.providers.ProviderV1", "qiskit.providers.provider"),
    "Remove ProviderV1 as parent class; implement get_backend yourself if needed (release note gives an example get_backend(self, name=None, **kwargs) that calls self.backends(name, **kwargs) and raises QiskitBackendNotFoundError on 0 or >1 matches).", False, "")
# 5 fake backends v1
fake = ["FakeBackend", "FakePulseBackend", "FakeQasmBackend", "Fake1Q", "FakeOpenPulse2Q", "FakeOpenPulse3Q", "Fake5QV1", "Fake20QV1", "Fake7QPulseV1", "Fake27QPulseV1", "Fake127QPulseV1"]
add("All BackendV1-based fake backends were removed from qiskit.providers.fake_provider in 2.0; only GenericBackendV2 remains (2 files at 2.5.2: __init__.py, generic_backend_v2.py). Verified.",
    [N+"2.0/remove-fake-v1-backends-b66bc47886702904.yaml", "git ls-tree 2.5.2 qiskit/providers/fake_provider"],
    "class_removal", "reference",
    T(*["qiskit.providers.fake_provider."+n for n in fake], "qiskit.providers.fake_provider.backends_v1", "qiskit.providers.fake_provider.fake_backend", "qiskit.providers.fake_provider.fake_1q", "qiskit.providers.fake_provider.fake_openpulse_2q", "qiskit.providers.fake_provider.fake_openpulse_3q", "qiskit.providers.fake_provider.fake_pulse_backend", "qiskit.providers.fake_provider.fake_qasm_backend"),
    "Before: backend = Fake5QV1() -> After: from qiskit.providers.fake_provider import GenericBackendV2; backend = GenericBackendV2(num_qubits=5).", False, "")
# 6 primitives V1
add("Primitive V1 implementations and unversioned aliases were removed in 2.0: Estimator, Sampler, BackendEstimator, BackendSampler, BaseEstimator, BaseSampler (BaseEstimatorV1/BaseSamplerV1 are kept) and the helpers init_circuit, init_observable, final_measurement_mapping. Verified: estimator.py, sampler.py, backend_estimator.py, backend_sampler.py deleted; names gone from qiskit/primitives/__init__.py at 2.5.2.",
    [N+"2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml"],
    "class_removal", "reference",
    T(*["qiskit.primitives."+n for n in ("Estimator", "Sampler", "BackendEstimator", "BackendSampler", "BaseEstimator", "BaseSampler")],
      "qiskit.primitives.estimator", "qiskit.primitives.sampler", "qiskit.primitives.backend_estimator", "qiskit.primitives.backend_sampler",
      "qiskit.primitives.base.BaseEstimator", "qiskit.primitives.base.BaseSampler", "qiskit.primitives.base.base_estimator.BaseEstimator", "qiskit.primitives.base.base_sampler.BaseSampler",
      "qiskit.primitives.utils.init_circuit", "qiskit.primitives.utils.init_observable", "qiskit.primitives.utils.final_measurement_mapping"),
    "Estimator -> StatevectorEstimator, Sampler -> StatevectorSampler, BackendEstimator -> BackendEstimatorV2, BackendSampler -> BackendSamplerV2 (V2 run() takes PUBs and returns different result types). init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp(...); final_measurement_mapping -> QuantumCircuit.layout + SparsePauliOp.apply_layout (or mthree.utils.final_measurement_mapping).", True,
    "Release note gives class-level replacements, but V2 interfaces differ (PUB inputs, DataBin results); the exact rewrite depends on how the client consumed V1 results.")
# 7 mitigation
add("qiskit.result.mitigation (LocalReadoutMitigator, CorrelatedReadoutMitigator, BaseReadoutMitigator and utils) was removed in 2.0. Verified: qiskit/result/mitigation absent at 2.5.2.",
    [N+"2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml"],
    "class_removal", "reference",
    T("qiskit.result.mitigation", "qiskit.result.LocalReadoutMitigator", "qiskit.result.CorrelatedReadoutMitigator", "qiskit.result.BaseReadoutMitigator"),
    "No Qiskit alternative; release note points to the mthree package (https://github.com/Qiskit/qiskit-addon-mthree).", False, "")
# 8 Result ctor
add("Result(...) no longer accepts positional arguments (all keyword-only) and the qobj_id parameter is no longer a named argument (it is now stored as a generic kwarg in metadata). Verified: Result.__init__ is (self, *, backend_name=None, backend_version=None, job_id=None, success=None, results=None, ...) at 2.5.2 versus positional (backend_name, backend_version, qobj_id, job_id, ...) at 1.3.1.",
    [N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", "qiskit/result/result.py"],
    "param_reordering", "call",
    [{"fqn": "qiskit.result.Result", "member": "__init__"}, {"fqn": "qiskit.result.result.Result", "member": "__init__"}],
    "Before: Result('name', 'v1', 'qobj-1', 'job', True, results) -> After: Result(backend_name='name', backend_version='v1', job_id='job', success=True, results=results).", False, "")
# 9 Instruction members
add("Instruction/Gate classical-condition and duration data model removed in 2.0 (deprecated in 1.3): attributes condition, duration, unit and methods c_if, condition_bits, plus InstructionSet.c_if. Verified: none of these are defined in qiskit/circuit/instruction.py at 2.5.2.",
    [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],
    "field_removal", "reference",
    M(INS, ["c_if", "condition_bits", "condition", "duration", "unit"], unc=("c_if", "condition_bits")) + M(["qiskit.circuit.InstructionSet", "qiskit.circuit.instructionset.InstructionSet"], ["c_if"], unc=("c_if",)),
    "Before: qc.x(0).c_if(0, 1) -> After: with qc.if_test((qc.clbits[0], True)): qc.x(0). Durations: set InstructionProperties.duration on a Target instead of Instruction.duration/unit.", False, "")
add("The duration and unit constructor arguments of Instruction (and subclasses) were removed in 2.0: Instruction.__init__(name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None) became (name, num_qubits, num_clbits, params, label=None). Verified in qiskit/circuit/instruction.py. Positional use of label (6th arg before, 5th now) also shifts.",
    [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],
    "optional_param_removal", "call",
    [{"fqn": "qiskit.circuit.Instruction", "member": "__init__"}, {"fqn": "qiskit.circuit.instruction.Instruction", "member": "__init__"}],
    "Drop duration=/unit= from Instruction(...) calls; durations belong in the Target.", False, "")
# 10 QC internal methods
add("QuantumCircuit.cast, cbit_argument_conversion, cls_instances, cls_prefix and qbit_argument_conversion were removed in 2.0 (deprecated in 1.2). Verified: defs present in quantumcircuit.py at 1.3.1, absent at 2.5.2.",
    [N+"2.0/remove-circuit-cruft-30740668cf2f04e0.yaml"],
    "method_removal", "reference",
    M(QC, ["cast", "cbit_argument_conversion", "cls_instances", "cls_prefix", "qbit_argument_conversion"], unc=("cbit_argument_conversion", "cls_instances", "cls_prefix", "qbit_argument_conversion")),
    "No replacement provided upstream (internal helpers).", False, "")
# 11 calibrations on circuits
add("Calibration support removed from circuits in 2.0: QuantumCircuit.calibrations, has_calibration_for, add_calibration and DAGCircuit/DAGDependency calibrations (has_calibration_for on DAGCircuit). Verified absent from quantumcircuit.py at 2.5.2.",
    [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],
    "field_removal", "reference",
    M(QC + DAGC + DAGDEP, ["calibrations"]) + M(QC + DAGC, ["has_calibration_for"], unc=("has_calibration_for",)) + M(QC, ["add_calibration"], unc=("add_calibration",)),
    "No replacement; pulse calibrations no longer exist.", False, "")
add("Target / InstructionProperties / BackendV2 pulse API removed in 2.0: Target.has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map, target_to_backend_properties; InstructionProperties 'calibration' argument and property; BackendV2.instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel. Verified: 'calibration' count in target.py is 70 at 1.3.1 and 0 at 2.5.2; backend.py defs gone.",
    [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml", N+"2.0/remove-pulse-eb43f66499092489.yaml", N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],
    "method_removal", "reference",
    M(TGT, ["has_calibration", "get_calibration", "instruction_schedule_map", "update_from_instruction_schedule_map", "target_to_backend_properties"], unc=("has_calibration", "get_calibration", "update_from_instruction_schedule_map", "target_to_backend_properties"))
    + M(BV2, ["instruction_schedule_map", "drive_channel", "measure_channel", "acquire_channel", "control_channel"], unc=("instruction_schedule_map", "drive_channel", "measure_channel", "acquire_channel", "control_channel"))
    + T("qiskit.transpiler.InstructionProperties", "qiskit.transpiler.target.InstructionProperties"),
    "No replacement; remove pulse/calibration usage. Pass durations and errors via Target.add_instruction / InstructionProperties(duration=, error=).", False, "")
add("GenericBackendV2 lost its pulse parameters in 2.0: calibrate_instructions and pulse_channels (keyword-only) were removed. Verified: signature at 1.3.1 vs 2.5.2.",
    [N+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],
    "optional_param_removal", "call",
    [{"fqn": "qiskit.providers.fake_provider.GenericBackendV2", "member": "__init__"}, {"fqn": "qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2", "member": "__init__"}],
    "Remove calibrate_instructions=/pulse_channels= keywords.", False, "",
    filt={"keywords": ["calibrate_instructions"]})
add("GenericBackendV2 lost its pulse parameter pulse_channels in 2.0 (keyword-only). Verified: signature at 1.3.1 vs 2.5.2.",
    [N+"2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml"],
    "optional_param_removal", "call",
    [{"fqn": "qiskit.providers.fake_provider.GenericBackendV2", "member": "__init__"}, {"fqn": "qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2", "member": "__init__"}],
    "Remove pulse_channels= keyword.", False, "",
    filt={"keywords": ["pulse_channels"]})
# 14 transpiler passes removed
add("Pulse/calibration transpiler passes removed in 2.0: PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and rzx_templates. Verified: qiskit/transpiler/passes/calibration absent; normalize_rx_angle.py and echo_rzx_weyl_decomposition.py deleted.",
    [N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml"],
    "class_removal", "reference",
    T(*[PASSES+n for n in ("PulseGates", "ValidatePulseGates", "RXCalibrationBuilder", "RZXCalibrationBuilder", "RZXCalibrationBuilderNoEcho", "EchoRZXWeylDecomposition", "NormalizeRXAngle", "rzx_templates")],
      "qiskit.transpiler.passes.calibration", "qiskit.transpiler.passes.optimization.echo_rzx_weyl_decomposition", "qiskit.transpiler.passes.optimization.normalize_rx_angle"),
    "No replacement; pulse support is removed.", False, "")
add("Legacy scheduling passes removed in 2.0: ASAPSchedule, ALAPSchedule, DynamicalDecoupling, AlignMeasures (and BaseScheduler module). Verified files deleted.",
    [N+"2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml", N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],
    "class_removal", "reference",
    T(*[PASSES+n for n in ("ASAPSchedule", "ALAPSchedule", "DynamicalDecoupling", "AlignMeasures")],
      "qiskit.transpiler.passes.scheduling.ASAPSchedule", "qiskit.transpiler.passes.scheduling.ALAPSchedule", "qiskit.transpiler.passes.scheduling.DynamicalDecoupling", "qiskit.transpiler.passes.scheduling.AlignMeasures",
      "qiskit.transpiler.passes.scheduling.asap", "qiskit.transpiler.passes.scheduling.alap", "qiskit.transpiler.passes.scheduling.dynamical_decoupling", "qiskit.transpiler.passes.scheduling.base_scheduler", "qiskit.transpiler.passes.scheduling.alignments.align_measures"),
    "ASAPSchedule -> ASAPScheduleAnalysis (+ PadDelay); ALAPSchedule -> ALAPScheduleAnalysis (+ PadDelay); DynamicalDecoupling -> PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule. Pad passes need target= or durations=.", False, "")
add("ConvertConditionsToIfOps removed in 2.0 (Instruction.condition no longer exists). Verified file deleted.",
    [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],
    "class_removal", "reference",
    T(PASSES+"ConvertConditionsToIfOps", "qiskit.transpiler.passes.utils.ConvertConditionsToIfOps", "qiskit.transpiler.passes.utils.convert_conditions_to_if_ops"),
    "Use IfElseOp directly to condition operations.", False, "")
add("CXCancellation removed in 2.0. Verified cx_cancellation.py deleted.",
    [N+"2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml"],
    "class_removal", "reference",
    T(PASSES+"CXCancellation", "qiskit.transpiler.passes.optimization.CXCancellation", "qiskit.transpiler.passes.optimization.cx_cancellation"),
    "Before: CXCancellation() -> After: InverseCancellation([CXGate()]) (release note states full equivalence).", False, "")
add("StochasticSwap and the 'stochastic' routing plugin removed in 2.0 (deprecated 1.3). Verified stochastic_swap.py deleted.",
    [N+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml"],
    "class_removal", "reference",
    T(PASSES+"StochasticSwap", "qiskit.transpiler.passes.routing.StochasticSwap", "qiskit.transpiler.passes.routing.stochastic_swap"),
    "Before: transpile(qc, routing_method='stochastic', ...) -> After: transpile(qc, routing_method='sabre', ...); use SabreSwap instead of StochasticSwap.", False, "")
add("The routing_method='stochastic' built-in plugin name was removed together with StochasticSwap in 2.0; passing it raises an error. The break depends on the value of routing_method (not just on passing it).",
    [N+"2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml"],
    "null" and None, "call",
    T("qiskit.transpile", "qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager", "qiskit.generate_preset_pass_manager", "qiskit.transpiler.generate_preset_pass_manager"),
    "Before: routing_method='stochastic' -> After: routing_method='sabre'.", False, "",
    filt={"keywords": ["routing_method"]})
# transpile args
add("transpile() and generate_preset_pass_manager() lost parameters in 2.0: inst_map, backend_properties, instruction_durations, timing_constraints (and custom basis_gates with unknown names now raise ValueError). Positional order of transpile changes because inst_map (index 3) and backend_properties are removed, shifting coupling_map etc. Verified signatures at both tags.",
    [N+"2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml", N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml"],
    "optional_param_removal", "call",
    T("qiskit.transpile", "qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager", "qiskit.generate_preset_pass_manager", "qiskit.transpiler.generate_preset_pass_manager",
      "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"),
    "Move the information into a Target: Target.from_configuration(basis_gates=..., num_qubits=..., coupling_map=..., instruction_durations=..., timing_constraints=..., custom_name_mapping={...}) and call transpile(qc, target=target). Per-gate errors via Target.add_instruction. Use keyword arguments for the remaining parameters.", False, "")
add("Other transpiler configuration inputs lost their pulse/BackendProperties arguments in 2.0: PassManagerConfig(inst_map=, backend_properties=), Target.from_configuration(inst_map=, backend_properties=), generate_routing_passmanager(backend_properties=) and generate_translation_passmanager(backend_props=), DenseLayout(backend_prop=), VF2Layout(properties=), VF2PostLayout(properties=, coupling_map=), UnitarySynthesis(backend_props=). Verified signatures at both tags (VF2PostLayout at 2.5.2 is (target, seed, call_limit, time_limit, strict_direction, max_trials)).",
    [N+"2.0/remove-backend-props-transpiler-64aa771784084313.yaml", N+"2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml", N+"2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"],
    "optional_param_removal", "call",
    [{"fqn": f, "member": "__init__"} for f in ("qiskit.transpiler.PassManagerConfig", "qiskit.transpiler.passmanager_config.PassManagerConfig", PASSES+"DenseLayout", PASSES+"VF2Layout", PASSES+"VF2PostLayout", PASSES+"UnitarySynthesis")]
    + [{"fqn": f, "member": None} for f in ("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager", "qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager")]
    + M(TGT, ["from_configuration"]),
    "Pass a Target (with errors/durations added through Target.add_instruction) via the target= argument instead of backend_properties/properties/backend_prop(s)/inst_map; for VF2PostLayout, use VF2PostLayout(target=target).", False, "")
add("Default of generate_routing_passmanager(seed_transpiler=) changed from None to -1 in 2.0 (affects the VF2PostLayout in the output); backend_properties, which preceded it at index 4, was removed. Verified signature at both tags.",
    [N+"2.0/vf2-order-3ef2b4ca5ebd0588.yaml"],
    "default_value_change", "call",
    T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),
    "To keep the old behaviour pass seed_transpiler=None explicitly.", False, "",
    filt={"omits": [{"name": "seed_transpiler", "position": 5}]})
add("PadDelay and PadDynamicalDecoupling now require target= or durations= (the passes error at run time when neither is given, because Instruction.duration is gone). PadDelay gained a durations parameter. Verified: base_padding.py at 2.5.2 raises when neither target nor durations is set (line 83).",
    [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", "qiskit/transpiler/passes/scheduling/padding/base_padding.py"],
    "required_param_addition", "call",
    [{"fqn": PASSES+"PadDelay", "member": "__init__"}, {"fqn": "qiskit.transpiler.passes.scheduling.PadDelay", "member": "__init__"}],
    "Before: PadDelay() -> After: PadDelay(target=backend.target) or PadDelay(durations=InstructionDurations([...])).", False, "",
    filt={"omits": [{"name": "target", "position": 1}, {"name": "durations", "position": 2}]})
add("PadDynamicalDecoupling now requires target= or durations= (checked at 2.5.2 base_padding.py line 83); durations was already position 0 and target position 8.",
    [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],
    "required_param_addition", "call",
    [{"fqn": PASSES+"PadDynamicalDecoupling", "member": "__init__"}, {"fqn": "qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling", "member": "__init__"}],
    "Pass durations=InstructionDurations(...) or target=backend.target.", False, "",
    filt={"omits": [{"name": "durations", "position": 0}, {"name": "target", "position": 8}]})
add("DAGCircuit.substitute_node / substitute_node_with_dag: propagate_condition default changed from True to None and the option is deprecated and ignored (still accepted at 2.5.2). NOTE the 2.0 release note 'removal_...' claims it was removed; source at 2.5.2 (crates/circuit/src/dag_circuit.rs, signature ..., propagate_condition=None) shows it is only deprecated, so this is recorded as a behaviour change.",
    [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (upgrade and deprecations sections)", "crates/circuit/src/dag_circuit.rs"],
    "default_value_change", "call",
    M(DAGC, ["substitute_node", "substitute_node_with_dag"], unc=("substitute_node_with_dag",)),
    "Drop propagate_condition=; it has no effect (Instruction.condition no longer exists).", False, "",
    filt={"keywords": ["propagate_condition"]})
add("DAGNode.sort_key was removed in 2.0, and the dag constructor argument of DAGNode/DAGOpNode/DAGInNode/DAGOutNode was removed. Verified: dagnode.py sort_key present at 1.3.1, absent at 2.5.2.",
    [N+"2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml", N+"2.0/removal_13022-13f237b337e3d5fb.yaml"],
    "field_removal", "reference",
    M(DNODE + ["qiskit.dagcircuit.DAGOpNode", "qiskit.dagcircuit.DAGInNode", "qiskit.dagcircuit.DAGOutNode"], ["sort_key"], unc=("sort_key",))
    + [{"fqn": f, "member": "__init__"} for f in ("qiskit.dagcircuit.DAGOpNode", "qiskit.dagcircuit.DAGInNode", "qiskit.dagcircuit.DAGOutNode")],
    "sort_key: rebuild with ','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs)) (str(node.wire) for in/out nodes). dag=: simply stop passing it.", False, "")
add("DAGCircuit.control_flow_op_nodes now always returns a list (empty list instead of None). Verified in dag_circuit.rs: Option<Vec> at 1.3.1, Vec at 2.5.2.",
    [N+"2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml", "crates/circuit/src/dag_circuit.rs"],
    None, "call", M(DAGC, ["control_flow_op_nodes"], unc=("control_flow_op_nodes",)),
    "Before: if nodes is None: ... -> After: if not nodes: ... (works for both versions).", False, "")
add("qiskit.utils.deprecate_function and deprecate_arguments were removed in 2.0 (deprecated 0.24). Verified absent from qiskit/utils/__init__.py and deprecation.py.",
    [N+"2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml"],
    "method_removal", "reference",
    T("qiskit.utils.deprecate_function", "qiskit.utils.deprecate_arguments", "qiskit.utils.deprecation.deprecate_function", "qiskit.utils.deprecation.deprecate_arguments"),
    "Before: @deprecate_function(...) / @deprecate_arguments(...) -> After: @deprecate_func(...) / @deprecate_arg(...).", False, "")
add("qiskit.utils.multiprocessing module file was deleted in 2.0 (qiskit/utils/multiprocessing.py absent at 2.5.2); local_hardware_info and is_main_process remain importable from qiskit.utils (verified in qiskit/utils/__init__.py). No release note: found through the tree diff.",
    ["git diff --diff-filter=D 1.3.1 2.5.2 -- qiskit/utils/multiprocessing.py", "qiskit/utils/__init__.py"],
    "alias_removal", "import",
    T("qiskit.utils.multiprocessing"),
    "Before: from qiskit.utils.multiprocessing import local_hardware_info -> After: from qiskit.utils import local_hardware_info.", False, "")
add("The internal module qiskit.circuit.add_control (function add_control) was removed in 2.0; 2.5.2 only has qiskit/circuit/_add_control.py.",
    [N+"2.0/private-add_control-2367872c0f7136c4.yaml"],
    "method_removal", "reference",
    T("qiskit.circuit.add_control"),
    "Before: add_control(SomeGate(...), n) -> After: SomeGate(...).control(n).", False, "")
add("PhaseOracle in 2.0: the synthesizer parameter was removed, expression must be a str or BooleanExpression, and var_order moved from index 2 to index 1 (tweedledum is no longer used). BooleanExpression and the whole qiskit.circuit.classicalfunction package (ClassicalFunction, classical_function decorator, types) were removed; qiskit.circuit.classicalfunction.boolean_expression is gone (BooleanExpression now lives in qiskit.synthesis.boolean.boolean_expression). Verified signatures and file listing.",
    [N+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml", N+"2.0/remove_classical_function-7d9057bc5c77d268.yaml"],
    "class_removal", "reference",
    T("qiskit.circuit.classicalfunction", "qiskit.circuit.classical_function") if False else T("qiskit.circuit.classicalfunction"),
    "Use PhaseOracleGate / BitFlipOracleGate (see release note) for boolean-expression oracles.", False, "")
add("PhaseOracle.__init__(expression, synthesizer=None, var_order=None) became (expression, var_order=None): synthesizer removed, var_order shifted. Verified.",
    [N+"2.0/boolean_expression_update-39c19edbbe71ba0d.yaml", "qiskit/circuit/library/phase_oracle.py"],
    "optional_param_removal", "call",
    [{"fqn": "qiskit.circuit.library.PhaseOracle", "member": "__init__"}, {"fqn": "qiskit.circuit.library.phase_oracle.PhaseOracle", "member": "__init__"}],
    "Drop synthesizer=; pass var_order by keyword.", False, "")
add("Module qiskit.circuit.library.standard_gates.multi_control_rotation_gates and the functions mcrx, mcry, mcrz exported from qiskit.circuit.library.standard_gates were removed (commit 1cfdf2eb9 / PR #13507); the module qiskit/synthesis/multi_controlled/multi_control_rotation_gates.py keeps only private helpers. Undocumented in release notes; found through the tree diff.",
    ["git show 1cfdf2eb9", "qiskit/circuit/library/standard_gates/__init__.py (1.3.1 line 46)"],
    "alias_removal", "reference",
    T("qiskit.circuit.library.standard_gates.multi_control_rotation_gates", "qiskit.circuit.library.standard_gates.mcrx", "qiskit.circuit.library.standard_gates.mcry", "qiskit.circuit.library.standard_gates.mcrz"),
    "Use the QuantumCircuit methods: qc.mcrx(theta, q_controls, q_target), qc.mcry(...), qc.mcrz(...) (defined in quantumcircuit.py at 2.5.2). The signature of the old free functions took the circuit as first argument.", True,
    "Replacement methods exist at 2.5.2 but their exact keyword differences from the removed free functions were not compared parameter by parameter.")
# Bit/Register
add("Modules qiskit.circuit.bit, qiskit.circuit.register, qiskit.circuit.classicalregister and qiskit.circuit.quantumregister were deleted in 2.0 when Bit/Register moved to Rust. Verified: files absent at 2.5.2 and no module alias installed in qiskit/__init__.py. Names remain importable from qiskit.circuit.",
    [N+"2.0/add-bit-register-rust-979dd113aefb3563.yaml", "git diff --diff-filter=D 1.3.1 2.5.2 -- qiskit/circuit"],
    "alias_removal", "import",
    T("qiskit.circuit.bit", "qiskit.circuit.register", "qiskit.circuit.classicalregister", "qiskit.circuit.quantumregister"),
    "Before: from qiskit.circuit.classicalregister import ClassicalRegister -> After: from qiskit.circuit import ClassicalRegister (same for Bit, Register, QuantumRegister, Qubit, Clbit).", False, "")
add("Bit, Register and all subclasses (Qubit, Clbit, AncillaQubit, QuantumRegister, ClassicalRegister, AncillaRegister) can no longer be subclassed in 2.0, and the bare Bit/Register base classes cannot be instantiated; `is` identity of bits/registers is no longer guaranteed.",
    [N+"2.0/add-bit-register-rust-979dd113aefb3563.yaml"],
    "base_class_removal", "subclass",
    T(*["qiskit.circuit."+n for n in ("Bit", "Register", "Qubit", "Clbit", "AncillaQubit", "QuantumRegister", "ClassicalRegister", "AncillaRegister")]),
    "Compose instead of subclassing; compare with == rather than `is`.", False, "")
add("Directly instantiating the base Bit or Register classes is no longer possible in 2.0.",
    [N+"2.0/add-bit-register-rust-979dd113aefb3563.yaml"],
    None, "call",
    [{"fqn": "qiskit.circuit.Bit", "member": "__init__"}, {"fqn": "qiskit.circuit.Register", "member": "__init__"}],
    "Use Qubit/Clbit or QuantumRegister/ClassicalRegister.", False, "")
add("QuantumCircuit.measure_active now creates a classical register named 'meas' instead of 'measure' (verified in quantumcircuit.py: '\"measure\"' at 1.3.1, '\"meas\"' at 2.5.2). Code that looks the register up by name breaks.",
    [N+"2.0/closes_12345-2356fd2d919e3f4a.yaml"],
    None, "call", M(QC, ["measure_active"], unc=("measure_active",)),
    "Before: counts keyed on creg 'measure' -> After: 'meas'.", False, "")
add("qpy.dump default use_symengine changed from True to False, QPY_COMPATIBILITY_VERSION raised from 10 to 13 (dump can only emit v13+), QPY_VERSION is 17 at 2.5.2 (13 at 1.3.1); pulse ScheduleBlock serialization removed. Verified qiskit/qpy/common.py and interface.py.",
    [N+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml", N+"2.0/remove-pulse-qpy-07a96673c8f10e38.yaml", N+"2.3/add-sparseobservable-qpy-efe8ce85401b04c0.yaml"],
    "default_value_change", "call",
    T("qiskit.qpy.dump", "qiskit.qpy.interface.dump"),
    "Pass use_symengine/version explicitly if a specific payload is required; payloads written with version<13 are no longer possible.", False, "",
    filt={"omits": [{"name": "use_symengine", "position": 3}]})
add("QPY_COMPATIBILITY_VERSION is now 13 (was 10), so dump(version=10..12) fails; the module constants QPY_VERSION changed (13 -> 17).",
    [N+"2.0/qpy-missing-symengine-ee8265348c992ef3.yaml"],
    None, "read", T("qiskit.qpy.QPY_COMPATIBILITY_VERSION", "qiskit.qpy.QPY_VERSION", "qiskit.qpy.common.QPY_COMPATIBILITY_VERSION", "qiskit.qpy.common.QPY_VERSION"),
    "Do not pass version<13 to qpy.dump.", False, "")
add("BasicSimulator.configuration and BasicSimulator.run_experiment were removed in 2.0, and BasicSimulator can no longer simulate classical control flow based on c_if/condition. Verified: defs present in basic_simulator.py at 1.3.1, absent at 2.5.2.",
    [N+"2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml", N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml"],
    "method_removal", "reference",
    M(["qiskit.providers.basic_provider.BasicSimulator", "qiskit.providers.basic_provider.basic_simulator.BasicSimulator"], ["configuration", "run_experiment"], unc=("run_experiment",)),
    "Read configuration elements from the backend or backend.target.", False, "")
add("The timeline drawer (qiskit.visualization.timeline_drawer) needs target= specified in 2.0 because instructions no longer carry durations (2.5.2 interface.py documents it). The default of the parameter stays None, so calls without target fail or lose duration information.",
    [N+"2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", "qiskit/visualization/timeline/interface.py"],
    "required_param_addition", "call",
    T("qiskit.visualization.timeline_drawer", "qiskit.visualization.timeline.draw", "qiskit.visualization.timeline.interface.draw"),
    "Before: timeline_drawer(scheduled_circuit) -> After: timeline_drawer(scheduled_circuit, target=backend.target).", False, "",
    filt={"omits": [{"name": "target", "position": None}]})
add("Circuit drawers' idle_wires default is now 'auto' (hide idle wires when the circuit has a layout; otherwise show) instead of True; the user-config key circuit_idle_wires also defaults to 'auto'. Verified circuit_visualization.py line 231 (config.get('circuit_idle_wires','auto')).",
    [N+"2.0/closes_12361-d3ea2c442a4a74a7.yaml", "qiskit/visualization/circuit/circuit_visualization.py"],
    "default_value_change", "call",
    T("qiskit.visualization.circuit_drawer", "qiskit.visualization.circuit.circuit_visualization.circuit_drawer") + M(QC, ["draw"]),
    "To keep all wires visible pass idle_wires=True.", False, "",
    filt={"omits": [{"name": "idle_wires", "position": None}]})
add("BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit with the same bits/metadata instead of a BlueprintCircuit (copy() still returns a BlueprintCircuit). Verified blueprintcircuit.py changed.",
    [N+"2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml"],
    None, "call", M(["qiskit.circuit.library.BlueprintCircuit", "qiskit.circuit.library.blueprintcircuit.BlueprintCircuit"], ["copy_empty_like"]),
    "Do not rely on the result being a BlueprintCircuit.", False, "")
add("Translation-stage plugins must now respect gate directionality; the preset pass managers no longer add a fix-up stage, and the implicit pre_optimization stage is no longer populated. Clients subclassing PassManagerStagePlugin for a translation stage must add GateDirection themselves.",
    [N+"2.0/translation-direction-40059e267f77e178.yaml"],
    None, "subclass", T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin"),
    "Append GateDirection(pass_manager_config.coupling_map, pass_manager_config.target) to the plugin's PassManager (example in release note).", False, "")
add("SolovayKitaev transpiler pass default recursion_degree changed from 3 to 5 (and a keyword-only depth=12 was added); synthesized circuits differ. Verified signature at both tags.",
    [N+"2.1/sk-rust-cfd5b85115e7e858.yaml", "qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py"],
    "default_value_change", "call",
    [{"fqn": f, "member": "__init__"} for f in (PASSES+"SolovayKitaev", "qiskit.transpiler.passes.synthesis.SolovayKitaev", "qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev")],
    "Pass recursion_degree=3 to keep the previous default.", False, "",
    filt={"omits": [{"name": "recursion_degree", "position": 0}]})
add("qs_decomposition defaults opt_a1 and opt_a2 changed from True to None (auto-selected by whether the unitary is controlled) in 2.2. Verified qsd.py at both tags.",
    [N+"2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml"],
    "default_value_change", "call",
    T("qiskit.synthesis.qs_decomposition", "qiskit.synthesis.unitary.qs_decomposition", "qiskit.synthesis.unitary.qsd.qs_decomposition"),
    "Pass opt_a1=True, opt_a2=True to keep the previous behaviour.", False, "")
add("Gate.control / <Gate>.control no longer returns AnnotatedOperation when annotated=True and a native controlled-gate class exists (2.2 for X/CX/CCX/C3X/C4X/MCX; 2.3 for H, S, Sdg, U3, Y, Z, SX, RX, RY, RZ, Swap, CZ, double-controlled Z, Phase, CPhase, MCPhase, U1, CU1, MCU1, MCMT). Verified for HGate: 1.3.1 'if not annotated and num_ctrl_qubits == 1' versus 2.5.2 'if num_ctrl_qubits == 1'. Only calls with annotated=True are affected.",
    [N+"2.2/fix-controlled-mcx-gates-6972270a555fe418.yaml", N+"2.3/update-gate-control-methods-3d6ea2619fab86fe.yaml"],
    None, "call",
    M(["qiskit.circuit.Gate", "qiskit.circuit.gate.Gate"] + ["qiskit.circuit.library."+n for n in ("HGate", "SGate", "SdgGate", "U3Gate", "YGate", "ZGate", "SXGate", "RXGate", "RYGate", "RZGate", "SwapGate", "CZGate", "XGate", "CXGate", "CCXGate", "C3XGate", "C4XGate", "MCXGate", "PhaseGate", "CPhaseGate", "MCPhaseGate", "U1Gate", "CU1Gate", "MCU1Gate", "MCMT")], ["control"]),
    "Code expecting an AnnotatedOperation must check the returned type; to get the same circuits as before no change is needed (the explicit gate is returned).", False, "")
add("Environment requirements changed: Python >= 3.10 (was >= 3.9); NumPy >= 2.0 (was >=1.17); SciPy >= 1.14 (was >=1.5); rustworkx >= 0.15; sympy, symengine and python-dateutil are no longer installed with Qiskit (sympy is needed only for ParameterExpression.sympify, array_to_latex/Operator.draw latex, TemplateOptimization, SparsePauliOp.simplify with parameters; symengine only for loading QPY v10-12); 64-bit platforms only; QPY loading of ScheduleBlock fails. Verified pyproject.toml and requirements.txt at both tags.",
    [N+"2.3/drop-python3.9-6aedf82b4aa9ad54.yaml", N+"2.5/bump-numpy-1d0810023b17c90c.yaml", N+"2.1/no-sympy-19687d5ca814042c.yaml", N+"2.1/no-dateutil-ca2ca5f5a75fbb22.yaml", N+"2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml", N+"2.0/64-bit-only-4132f330ec7804b3.yaml", "requirements.txt, pyproject.toml"],
    None, "environment", None,
    "Install Python>=3.10, numpy>=2.0, scipy>=1.14; add sympy / symengine / python-dateutil to the client's own dependencies if used directly.", False, "")

for b in bcs:
    for t in b["Changed_object"].get("targets") or []:
        if t.get("member") is not None and "uncertain" not in t: t["uncertain"] = False
json.dump({"breaking_changes": bcs}, open("bc_final_list.json", "w"), indent=2)
print(len(bcs))
