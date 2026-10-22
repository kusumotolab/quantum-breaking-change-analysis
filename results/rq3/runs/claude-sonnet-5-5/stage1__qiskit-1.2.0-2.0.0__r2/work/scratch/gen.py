import json, sys
bcs = []
def T(*fqns, member=None, unc=False):
    out = []
    for f in fqns:
        d = {"fqn": f, "member": member}
        if member is not None: d["uncertain"] = bool(unc)
        out.append(d)
    return out
def add(desc, ctype, targets, adapt, ref, bc_type=None, filt=None, req=False, reqinfo=""):
    co = {"type": ctype}
    if targets is not None: co["targets"] = targets
    if filt: co["argFilters"] = filt
    bcs.append({"Id": len(bcs), "BC_description": desc, "Reference": ref, "bc_type": bc_type,
                "Changed_object": co, "Adaptation_method": adapt, "RequireInfoFlag": req, "RequireInfo": reqinfo})
RN = "releasenotes/notes/2.0/"
def mem(classes, members, unc=False):
    t = []
    for m in members:
        t += T(*classes, member=m, unc=unc)
    return t

QC = ["qiskit.QuantumCircuit", "qiskit.circuit.QuantumCircuit", "qiskit.circuit.quantumcircuit.QuantumCircuit"]
DAG = ["qiskit.dagcircuit.DAGCircuit", "qiskit.dagcircuit.dagcircuit.DAGCircuit"]
TARGET = ["qiskit.transpiler.Target", "qiskit.transpiler.target.Target"]
BV2 = ["qiskit.providers.BackendV2", "qiskit.providers.backend.BackendV2"]
TRANSPILE = ["qiskit.transpile", "qiskit.compiler.transpile", "qiskit.compiler.transpiler.transpile"]
GPPM = ["qiskit.transpiler.generate_preset_pass_manager", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager", "qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager.generate_preset_pass_manager"]

# 0 pulse
add("Qiskit Pulse was removed in 2.0.0 (deprecated in 1.3): the whole qiskit.pulse package (37 files at 1.2.0, none at 2.0.0), pulse drawers (qiskit.visualization.pulse_v2, qiskit.visualization.pulse_drawer / pulse_drawer_v2) and ScheduleBlock/Schedule support. No replacement is offered; Pulse migration to Qiskit Dynamics is on hold.",
    "reference", T("qiskit.pulse", "qiskit.visualization.pulse_v2", "qiskit.visualization.pulse_drawer", "qiskit.visualization.pulse_drawer_v2"),
    "No in-library replacement. Code that builds pulse schedules/channels/ScheduleBlock must be removed or kept on Qiskit < 2.0. Before: `from qiskit import pulse; with pulse.build(backend) as s: ...` After: no equivalent in 2.0.0.",
    [RN+"remove-pulse-eb43f66499092489.yaml", "commit fdd5e96d6 (#13872)"], None)
# 1 schedule/sequence
add("qiskit.compiler.schedule and qiskit.compiler.sequence (also exported as qiskit.schedule / qiskit.sequence) and the qiskit.scheduler package (schedule_circuit, sequence, ScheduleConfig) were removed in 2.0.0 with Pulse; no alternative is proposed.",
    "reference", T("qiskit.schedule", "qiskit.sequence", "qiskit.compiler.schedule", "qiskit.compiler.sequence", "qiskit.compiler.scheduler", "qiskit.compiler.sequencer", "qiskit.scheduler"),
    "No replacement. Remove calls such as `schedule(circuit, backend)`; for timing information use `transpile(..., scheduling_method=...)` with a Target that has durations.",
    [RN+"remove-schedule-sequence-a6249577da8d1c86.yaml", RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml", "commit 9ae0a808b (#13809)"], "method_removal")
# 2 assemble / qobj
add("assemble and the Qobj workflow were removed in 2.0.0 (deprecated 1.2): qiskit.assemble, qiskit.compiler.assemble, the qiskit.assembler package (assemble_circuits, assemble_schedules, disassemble, RunConfig), the qiskit.qobj package (QasmQobj, PulseQobj, QobjHeader, ... ). MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result (qiskit.result.models).",
    "reference", T("qiskit.assemble", "qiskit.compiler.assemble", "qiskit.compiler.assembler", "qiskit.assembler", "qiskit.qobj"),
    "Before: `from qiskit import assemble; qobj = assemble(circuits)`; After: pass circuits directly to backend.run()/primitives (BackendV2). Before: `from qiskit.qobj.utils import MeasLevel, MeasReturnType` After: `from qiskit.result import MeasLevel, MeasReturnType`.",
    [RN+"remove-assemble-2d5d9cea4ca504f5.yaml", RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", "commits 69bb4391b (#13748), 9c00a936d (#13793)"], "class_removal")
add("Instruction.assemble (method) was removed in 2.0.0 together with the assembler.",
    "call", T("qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction", member="assemble"),
    "No replacement; Qobj no longer exists. Remove the call.",
    [RN+"remove-assemble-2d5d9cea4ca504f5.yaml", "git show 1.2.0:qiskit/circuit/instruction.py (def assemble, line 371; absent at 2.0.0)"], "method_removal")
# 3 BackendV1
add("The BackendV1 model was removed in 2.0.0 (deprecated 1.2): BackendV1, BackendV2Converter, convert_to_target, BackendPropertyError, BackendConfigurationError and all of qiskit.providers.models (BackendConfiguration, BackendProperties, BackendStatus, QasmBackendConfiguration, PulseBackendConfiguration, GateConfig, PulseDefaults, Nduv, GateProperties, UchannelLO, Command, PulseQobjDef, models.JobStatus). BackendSamplerV2/BackendEstimatorV2, transpile and generate_preset_pass_manager no longer accept BackendV1 backends.",
    "reference", T("qiskit.providers.BackendV1", "qiskit.providers.backend.BackendV1", "qiskit.providers.BackendV2Converter", "qiskit.providers.backend_compat", "qiskit.providers.convert_to_target", "qiskit.providers.BackendPropertyError", "qiskit.providers.BackendConfigurationError", "qiskit.providers.exceptions.BackendPropertyError", "qiskit.providers.exceptions.BackendConfigurationError", "qiskit.providers.models"),
    "Before: `class MyBackend(BackendV1)` After: `class MyBackend(BackendV2)` exposing a `target`. Before: `from qiskit.providers.models import BackendConfiguration` After: read values from `backend.target` / BackendV2 attributes. Before: `from qiskit.providers.models import JobStatus` After: `from qiskit.providers import JobStatus`.",
    [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", "commit 9c00a936d (#13793)"], "class_removal")
# 4 Provider
add("The abstract base classes Provider and ProviderV1 were removed in 2.0.0 (deprecated 1.1); qiskit/providers/provider.py no longer exists.",
    "reference", T("qiskit.providers.Provider", "qiskit.providers.ProviderV1", "qiskit.providers.provider", "qiskit.providers.fake_provider.Provider"),
    "Remove ProviderV1 as parent class; keep a `backends()` method and, if needed, add your own `get_backend(self, name=None, **kwargs)` that filters `self.backends(name, **kwargs)` and raises QiskitBackendNotFoundError when none or several match (example given in the release note).",
    [RN+"remove_provider_abc-87b611c223311a40.yaml", "commit b89dd7ff7 (#13435)"], "class_removal")
# 5 fake backends v1
add("All BackendV1-based fake backends and bases were removed from qiskit.providers.fake_provider in 2.0.0 (deprecated 1.2): FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 (and the backends_v1 subpackage).",
    "reference", T(*["qiskit.providers.fake_provider."+n for n in "FakeBackend FakePulseBackend FakeQasmBackend Fake1Q FakeOpenPulse2Q FakeOpenPulse3Q Fake5QV1 Fake20QV1 Fake7QPulseV1 Fake27QPulseV1 Fake127QPulseV1 backends_v1 fake_backend fake_1q fake_openpulse_2q fake_openpulse_3q fake_pulse_backend fake_qasm_backend".split()]),
    "Before: `Fake5QV1()` After: `GenericBackendV2(num_qubits=5)` (qiskit.providers.fake_provider.GenericBackendV2).",
    [RN+"remove-fake-v1-backends-b66bc47886702904.yaml", "commit fcb5d29c6 (#13805)"], "class_removal")
# 6 primitives V1
add("The V1 primitive implementations and V1-only aliases were removed in 2.0.0 (deprecated 1.2): qiskit.primitives.Estimator, Sampler, BackendEstimator, BackendSampler, and the non-versioned aliases BaseEstimator and BaseSampler (the explicit BaseEstimatorV1/BaseSamplerV1 stay). The utilities init_circuit, init_observable and final_measurement_mapping in qiskit.primitives.utils were also removed.",
    "reference", T(*(["qiskit.primitives."+n for n in "Estimator Sampler BackendEstimator BackendSampler BaseEstimator BaseSampler estimator sampler backend_estimator backend_sampler".split()] +
                    ["qiskit.primitives.base.BaseEstimator", "qiskit.primitives.base.BaseSampler", "qiskit.primitives.utils.init_circuit", "qiskit.primitives.utils.init_observable", "qiskit.primitives.utils.final_measurement_mapping"])),
    "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2; BaseEstimator -> BaseEstimatorV1 (or V2). V2 primitives take PUBs (`run([(circuit, observable, params)])`) and return PrimitiveResult, so call sites must change as well. init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp constructor.",
    [RN+"remove-v1-primitive-impl-65ef9518013a1778.yaml", "commit af52fd978 (#13877)"], "class_removal")
# 7 mitigation
add("qiskit.result.mitigation was removed in 2.0.0 (deprecated 1.3): LocalReadoutMitigator, CorrelatedReadoutMitigator and utils.",
    "reference", T("qiskit.result.mitigation", "qiskit.result.LocalReadoutMitigator", "qiskit.result.CorrelatedReadoutMitigator"),
    "No in-Qiskit alternative; the note points to the mthree addon (https://github.com/Qiskit/qiskit-addon-mthree).",
    [RN+"remove-result-mitigators-e9b97fb2f9349b1c.yaml"], "class_removal")
# 8 classicalfunction
add("qiskit.circuit.classicalfunction was removed in 2.0.0 (deprecated 1.4): ClassicalFunction, classical_function and the BooleanExpression exposed there (tweedledum dependency dropped).",
    "reference", T("qiskit.circuit.classicalfunction"),
    "Use PhaseOracleGate / PhaseOracle (string expressions) or BitFlipOracleGate (replaces BooleanExpression) from qiskit.circuit.library.",
    [RN+"remove_classical_function-7d9057bc5c77d268.yaml", RN+"boolean_expression_update-39c19edbbe71ba0d.yaml", "commit b83298bdf (#13815)"], "class_removal")
add("PhaseOracle no longer accepts a `synthesizer` parameter and `expression` must be a str (ClassicalFunction no longer accepted), 2.0.0.",
    "call", T("qiskit.circuit.library.PhaseOracle", "qiskit.circuit.library.phase_oracle.PhaseOracle", member="__init__"),
    "Before: `PhaseOracle(expr, synthesizer=f)` After: `PhaseOracle('(x0 & x1 | ~x2) & x4')`; drop synthesizer; pass the expression as string.",
    [RN+"boolean_expression_update-39c19edbbe71ba0d.yaml", "git show 1.2.0/2.0.0:qiskit/circuit/library/phase_oracle.py (__init__ signature)"], "optional_param_removal")
# 9 transpiler passes removed
passes = {"StochasticSwap": ["routing"], "CXCancellation": ["optimization"], "ASAPSchedule": ["scheduling"], "ALAPSchedule": ["scheduling"], "DynamicalDecoupling": ["scheduling"], "AlignMeasures": ["scheduling", "scheduling.alignments"], "ConvertConditionsToIfOps": ["utils"], "PulseGates": ["calibration"], "ValidatePulseGates": ["scheduling", "scheduling.alignments"], "RXCalibrationBuilder": ["calibration"], "RZXCalibrationBuilder": ["calibration"], "RZXCalibrationBuilderNoEcho": ["calibration"], "EchoRZXWeylDecomposition": ["optimization"], "NormalizeRXAngle": ["optimization"], "rzx_templates": []}
tg = []
for n, subs in passes.items():
    tg += T("qiskit.transpiler.passes."+n)
    tg += T(*["qiskit.transpiler.passes.%s.%s" % (s, n) for s in subs])
tg += T("qiskit.transpiler.CXCancellation", "qiskit.transpiler.passes.calibration")
add("Transpiler passes removed in 2.0.0: StochasticSwap (and routing_method='stochastic' plugin, dep. 1.3), CXCancellation (dep. 1.1), legacy scheduling ASAPSchedule/ALAPSchedule/DynamicalDecoupling (dep. 1.1), AlignMeasures (dep. 1.1), ConvertConditionsToIfOps, and the pulse/calibration passes PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle and the rzx_templates function.",
    "reference", tg,
    "StochasticSwap -> SabreSwap (`routing_method='sabre'`); CXCancellation() -> InverseCancellation([CXGate()]); ASAPSchedule -> ASAPScheduleAnalysis + PadDelay; ALAPSchedule -> ALAPScheduleAnalysis + PadDelay; DynamicalDecoupling -> PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule; ConvertConditionsToIfOps -> use IfElseOp directly; calibration/pulse passes have no replacement.",
    [RN+"remove-stochastic-swap-88e2d6be4c0d5713.yaml", RN+"remove_cxcancellation_11937-1d225c4331b7b4e2.yaml", RN+"drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml", RN+"remove-deadweight-5d68e3fa42fc19bd.yaml", RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml"], "class_removal")
# 10 c_if etc
add("Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if were removed in 2.0.0 (deprecated 1.3). The result of e.g. `qc.x(0).c_if(...)` is an InstructionSet, so receivers are commonly untraceable.",
    "call", T("qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction", "qiskit.circuit.Gate", "qiskit.circuit.InstructionSet", "qiskit.circuit.instructionset.InstructionSet", member="c_if", unc=True) + T("qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction", "qiskit.circuit.Gate", member="condition_bits", unc=True),
    "Before: `qc.x(0).c_if(0, 1)` After: `with qc.if_test((qc.clbits[0], True)): qc.x(0)` (QuantumCircuit.if_test / IfElseOp).",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml", "commit 6c7ee8fbc (#13506)"], "method_removal")
add("Instruction.condition / Gate.condition attribute removed in 2.0.0 (deprecated 1.3), superseded by IfElseOp. The BasicSimulator can no longer simulate c_if/condition control flow.",
    "read", T("qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction", "qiskit.circuit.Gate", member="condition"),
    "Use IfElseOp (`qc.if_test(...)`) to express classical conditions; inspect `IfElseOp.condition` instead of `instruction.condition`.",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml", "commit 6c7ee8fbc (#13506)"], "field_removal")
add("Instruction.duration and Instruction.unit attributes were removed in 2.0.0 (deprecated 1.3).",
    "reference", T("qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction", "qiskit.circuit.Gate", member="duration") + T("qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction", "qiskit.circuit.Gate", member="unit"),
    "Durations live in the backend Target: mutate `target[op][qargs].duration` (InstructionProperties.duration, seconds). For scheduling pass `target=` / `InstructionDurations`.",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml"], "field_removal")
add("The `duration` and `unit` constructor arguments of Instruction (and Gate) were removed in 2.0.0: signature (name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None) at 1.2.0 became (name, num_qubits, num_clbits, params, label=None). Positional `label` shifts position as well.",
    "call", T("qiskit.circuit.Instruction", "qiskit.circuit.instruction.Instruction", member="__init__"),
    "Drop duration/unit arguments; pass label by keyword (`Instruction(name, n, m, params, label='x')`).",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml", "git show 1.2.0/2.0.0:qiskit/circuit/instruction.py (__init__)"], "optional_param_removal")
add("PadDelay and PadDynamicalDecoupling now need `target` or `durations` at construction (2.0.0); previously they read the removed Instruction.duration. Signature at 2.0.0 adds `durations`. Instances created with neither fail when run.",
    "call", T("qiskit.transpiler.passes.PadDelay", "qiskit.transpiler.passes.scheduling.PadDelay", "qiskit.transpiler.passes.scheduling.padding.PadDelay", "qiskit.transpiler.passes.PadDynamicalDecoupling", "qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling", "qiskit.transpiler.passes.scheduling.padding.PadDynamicalDecoupling", member="__init__"),
    "Before: `PadDelay()` After: `PadDelay(target=backend.target)` or `PadDelay(durations=InstructionDurations(...))`.",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml", "git show 2.0.0:qiskit/transpiler/passes/scheduling/padding/pad_delay.py"], None)
add("The timeline drawer now requires `target` (2.0.0), since instructions no longer carry durations; the argument was added to qiskit.visualization.timeline.draw in this release.",
    "call", T("qiskit.visualization.timeline_drawer", "qiskit.visualization.timeline.draw", "qiskit.visualization.timeline.interface.draw"),
    "Before: `timeline_drawer(scheduled_circuit)` After: `timeline_drawer(scheduled_circuit, target=backend.target)`.",
    [RN+"remove-deadweight-5d68e3fa42fc19bd.yaml", "git diff 1.2.0 2.0.0 -- qiskit/visualization/timeline/interface.py"], None,
    filt={"omits": [{"name": "target", "position": None}]})
# 11 QuantumCircuit removed methods
add("QuantumCircuit.cast, cbit_argument_conversion, cls_instances, cls_prefix and qbit_argument_conversion were removed in 2.0.0 (deprecated 1.2); internal helpers, no replacement.",
    "reference", mem(QC, ["cast", "cbit_argument_conversion", "cls_instances", "cls_prefix", "qbit_argument_conversion"]),
    "No replacement; remove usage (e.g. use `qc.qubits[i]` / `qc.find_bit` directly).",
    [RN+"remove-circuit-cruft-30740668cf2f04e0.yaml", "commit 589b33892 (#13893)"], "method_removal")
add("Calibration APIs removed with Pulse in 2.0.0: QuantumCircuit.calibrations, has_calibration_for, add_calibration; DAGCircuit.calibrations, has_calibration_for; DAGDependency.calibrations.",
    "reference", mem(QC, ["calibrations", "has_calibration_for", "add_calibration"]) + mem(DAG, ["calibrations", "has_calibration_for"]) + mem(["qiskit.dagcircuit.DAGDependency", "qiskit.dagcircuit.dagdependency.DAGDependency"], ["calibrations"]),
    "No replacement (pulse gates are gone). Remove usage.",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml", "commit 5184ca43d (#13861)"], "method_removal")
add("QuantumCircuit.measure_active now names the classical register 'meas' instead of 'measure' (2.0.0).",
    "call", T(*QC, member="measure_active"),
    "Update code that looks up the register by name: `qc.cregs[0].name == 'meas'`.",
    [RN+"closes_12345-2356fd2d919e3f4a.yaml"], None)
add("Circuit drawers' idle_wires default changed from None (show all wires) to 'auto' (2.0.0): circuits with a .layout (e.g. transpiled) now hide idle wires unless idle_wires=True is passed.",
    "call", T(*QC, member="draw"),
    "To keep the old output pass `idle_wires=True` explicitly.",
    [RN+"closes_12361-d3ea2c442a4a74a7.yaml", "git diff 1.2.0 2.0.0 -- qiskit/circuit/quantumcircuit.py (draw signature)"], "default_value_change",
    filt={"omits": [{"name": "idle_wires", "position": 9}]})
add("circuit_drawer: idle_wires default is now 'auto' (see previous BC).",
    "call", T("qiskit.visualization.circuit_drawer", "qiskit.visualization.circuit.circuit_visualization.circuit_drawer"),
    "Pass `idle_wires=True` to keep showing idle wires of laid-out circuits.",
    [RN+"closes_12361-d3ea2c442a4a74a7.yaml"], "default_value_change",
    filt={"omits": [{"name": "idle_wires", "position": 10}]})
# 13 Target
add("Calibration/pulse methods removed from Target in 2.0.0: has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map, and target_to_backend_properties (a module-level function in qiskit.transpiler.target; the note calls it a Target method).",
    "reference", mem(TARGET, ["has_calibration", "get_calibration", "instruction_schedule_map", "update_from_instruction_schedule_map", "target_to_backend_properties"]) + T("qiskit.transpiler.target.target_to_backend_properties"),
    "No replacement for calibration access. Durations/errors: `target.add_instruction(...)` with InstructionProperties.",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml", RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml"], "method_removal")
add("InstructionProperties no longer accepts or exposes `calibration` (2.0.0).",
    "call", T("qiskit.transpiler.InstructionProperties", "qiskit.transpiler.target.InstructionProperties", member="__init__"),
    "Drop the `calibration` argument: `InstructionProperties(duration=..., error=...)`.",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml"], "optional_param_removal")
add("Target.from_configuration lost its `inst_map` and `backend_properties` arguments in 2.0.0 (the 1.2.0 signature had both).",
    "call", T(*TARGET, member="from_configuration"),
    "Remove inst_map/backend_properties; pass instruction_durations / timing_constraints / custom_name_mapping instead.",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml", RN+"remove-backend-props-transpiler-64aa771784084313.yaml", "git diff 1.2.0 2.0.0 -- qiskit/transpiler/target.py"], "optional_param_removal")
add("PassManagerConfig.__init__ lost `inst_map` and `backend_properties` in 2.0.0 and gained qubits_initially_zero.",
    "call", T("qiskit.transpiler.PassManagerConfig", "qiskit.transpiler.passmanager_config.PassManagerConfig", member="__init__"),
    "Remove the arguments; positional callers must re-check the argument order.",
    [RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml", RN+"remove-backend-props-transpiler-64aa771784084313.yaml", "git diff 1.2.0 2.0.0 -- qiskit/transpiler/passmanager_config.py"], "optional_param_removal")
# 14 transpile args
add("transpile() lost the arguments inst_map, backend_properties, instruction_durations and timing_constraints in 2.0.0; custom `basis_gates` together with a backend now warns and unsupported custom basis gates raise ValueError; BackendV1 backends are rejected.",
    "call", T(*TRANSPILE),
    "Build a Target (`Target.from_configuration(..., instruction_durations=..., timing_constraints=..., custom_name_mapping=...)`) and call `transpile(qc, target=target)`.",
    [RN+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", RN+"remove-backend-props-transpiler-64aa771784084313.yaml", RN+"remove-pulse-calibrations-4486dc101b76ec51.yaml", "git diff 1.2.0 2.0.0 -- qiskit/compiler/transpiler.py"], "optional_param_removal")
add("generate_preset_pass_manager() lost the arguments inst_map, backend_properties, instruction_durations and timing_constraints in 2.0.0 (plus warnings/errors for coupling_map/basis_gates together with a backend). generate_routing_passmanager and generate_translation_passmanager lost backend_properties.",
    "call", T(*GPPM, "qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager", "qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager"),
    "Same as transpile(): provide a Target with the durations/constraints.",
    [RN+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", RN+"remove-backend-props-transpiler-64aa771784084313.yaml", "git diff 1.2.0 2.0.0 -- qiskit/transpiler/preset_passmanagers/"], "optional_param_removal")
add("transpile() default optimization_level changed from 1 to 2 in 2.0.0 (1.2.0 source: config.get('transpile_optimization_level', 1)); an implicit trivial layout is no longer produced. Located via calls that omit optimization_level (position 16 in the 1.2.0 signature).",
    "call", T(*TRANSPILE),
    "Before: `transpile(qc, backend)` After: `transpile(qc, backend, optimization_level=1)` to keep old behaviour (or set initial_layout / layout_method='trivial').",
    ["releasenotes/notes/1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml", "git show 1.2.0:qiskit/compiler/transpiler.py (lines 312-315)"], "default_value_change",
    filt={"omits": [{"name": "optimization_level", "position": 16}]})
add("generate_routing_passmanager default seed_transpiler changed from None to -1 (2.0.0).",
    "call", T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),
    "Before: relied on default None. After: pass `seed_transpiler=None` to restore.",
    [RN+"vf2-order-3ef2b4ca5ebd0588.yaml", "git diff 1.2.0 2.0.0 -- qiskit/transpiler/preset_passmanagers/common.py"], "default_value_change",
    filt={"omits": [{"name": "seed_transpiler", "position": 4}]})
# 16 passes target only
cls = [("DenseLayout", "layout"), ("VF2Layout", "layout"), ("VF2PostLayout", "layout"), ("UnitarySynthesis", "synthesis")]
tg = []
for n, s in cls:
    tg += T("qiskit.transpiler.passes."+n, "qiskit.transpiler.passes.%s.%s" % (s, n), member="__init__")
add("Transpiler passes now take only `target`: DenseLayout lost `backend_prop`, VF2Layout lost `properties`, VF2PostLayout lost `properties` and `coupling_map`, UnitarySynthesis lost `backend_props` (2.0.0). Removing parameters in the middle of the signature shifts later positional arguments.",
    "call", tg,
    "Before: `VF2PostLayout(target, coupling_map, properties)` After: `VF2PostLayout(target=target)`; DenseLayout(coupling_map, target=target); VF2Layout(coupling_map, target=target); UnitarySynthesis(..., target=target).",
    [RN+"remove-backend-props-transpiler-64aa771784084313.yaml", "git diff 1.2.0 2.0.0 -- qiskit/transpiler/passes/layout qiskit/transpiler/passes/synthesis/unitary_synthesis.py"], "optional_param_removal")
# DAG
add("DAGNode.sort_key attribute was removed in 2.0.0 (deprecated 1.4); in 1.2.0 it was a Rust-defined attribute on DAGOpNode/DAGInNode/DAGOutNode.",
    "read", T("qiskit.dagcircuit.DAGNode", "qiskit.dagcircuit.DAGOpNode", "qiskit.dagcircuit.DAGInNode", "qiskit.dagcircuit.DAGOutNode", member="sort_key"),
    "Reproduce with: `str(node.wire)` for In/Out nodes, else `','.join(f'{dag.find_bit(q).index:04d}' for q in itertools.chain(node.qargs, node.cargs))`.",
    [RN+"remove-deprecated-sort-key-8921c52db826c8ba.yaml", "git show 1.2.0:crates/circuit/src/dag_node.rs (sort_key)", "commit 75436a485 (#13736)"], "field_removal")
add("DAGOpNode no longer accepts the keyword-only `dag` argument in its constructor (signature `(op, qargs=None, cargs=None, *, dag=None)` at 1.2.0, `(op, qargs=None, cargs=None)` at 2.0.0). DAGInNode/DAGOutNode had no `dag` parameter at 1.2.0.",
    "call", T("qiskit.dagcircuit.DAGOpNode", "qiskit.dagcircuit.dagnode.DAGOpNode", member="__init__"),
    "Drop `dag=`: `DAGOpNode(op, qargs, cargs)`.",
    [RN+"removal_13022-13f237b337e3d5fb.yaml", "git show 1.2.0:crates/circuit/src/dag_node.rs (line 78)", "commit cc64dd72d (#13863)"], "optional_param_removal",
    filt={"keywords": ["dag"]})
add("DAGOpNode objects returned by a DAGCircuit are no longer shared references (since 1.3, in the 1.2.0->2.0.0 range): assigning `node.op = new_op` no longer mutates the DAG.",
    "write", T("qiskit.dagcircuit.DAGOpNode", "qiskit.dagcircuit.dagnode.DAGOpNode", member="op"),
    "Before: `for node in dag.op_nodes(): node.op = new_op` After: `dag.substitute_node(node, new_op)`.",
    ["releasenotes/notes/1.3/dag-oxide-60b3d7219cb21703.yaml"], None)
# qpy
add("qpy.dump now emits QPY format 14 by default; QPY_COMPATIBILITY_VERSION was raised from 10 to 13, so `version=` below 13 raises ValueError; ScheduleBlock can no longer be dumped (TypeError), and loading pulse payloads is unsupported. 1.2.0 QPY_VERSION=12, 2.0.0 QPY_VERSION=14.",
    "call", T("qiskit.qpy.dump", "qiskit.qpy.interface.dump"),
    "Payloads from default dump() need Qiskit >= 1.3/2.0 to load (version 13 stays loadable by 1.3/1.4). Remove version<13 and ScheduleBlock usage.",
    [RN+"qpy-missing-symengine-ee8265348c992ef3.yaml", RN+"remove-pulse-qpy-07a96673c8f10e38.yaml", "releasenotes/notes/1.3/add-qpy-v13-3b22ae33045af6c1.yaml", "git show 1.2.0/2.0.0:qiskit/qpy/common.py"], None)
add("qpy.load can now raise MissingOptionalLibrary when a v10-v12 payload needs symengine/sympy, which are no longer hard requirements in 2.0.0.",
    "call", T("qiskit.qpy.load", "qiskit.qpy.interface.load"),
    "Install sympy / symengine (0.11.0 or 0.13.0) in the environment when loading old payloads.",
    [RN+"qpy-missing-symengine-ee8265348c992ef3.yaml"], None)
add("ParameterExpression.sympify, array_to_latex and Operator.draw can raise MissingOptionalLibrary when sympy is not installed (2.0.0; sympy no longer a hard dependency).",
    "call", T("qiskit.circuit.ParameterExpression", "qiskit.circuit.parameterexpression.ParameterExpression", member="sympify") + T("qiskit.visualization.array_to_latex", "qiskit.visualization.state_visualization.array_to_latex") + T("qiskit.quantum_info.Operator", "qiskit.quantum_info.operators.operator.Operator", member="draw"),
    "Install `sympy` explicitly (pip install sympy).",
    [RN+"qpy-missing-symengine-ee8265348c992ef3.yaml"], None)
# misc
add("The deprecate_function and deprecate_arguments decorators were removed from qiskit.utils in 2.0.0 (deprecated 0.24).",
    "reference", T("qiskit.utils.deprecate_function", "qiskit.utils.deprecate_arguments", "qiskit.utils.deprecation.deprecate_function", "qiskit.utils.deprecation.deprecate_arguments"),
    "deprecate_function -> qiskit.utils.deprecate_func; deprecate_arguments -> qiskit.utils.deprecate_arg.",
    [RN+"deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml", "commit 1ae287bd9 (#13448)"], "method_removal")
add("qiskit.circuit.add_control.add_control was removed in 2.0.0 (internal function).",
    "reference", T("qiskit.circuit.add_control", "qiskit.circuit.add_control.add_control"),
    "Before: `add_control(SomeGate(...), ...)` After: `SomeGate(...).control(...)` (Gate.control).",
    [RN+"private-add_control-2367872c0f7136c4.yaml", "commit 63445e923 (#13177)"], "method_removal")
add("Result.__init__ positional arguments disabled (now keyword-only, 2.0.0: `(*, backend_name=None, backend_version=None, job_id=None, ...)`); the `qobj_id` argument was removed (it only lands in metadata as a generic kwarg).",
    "call", T("qiskit.result.Result", "qiskit.result.result.Result", member="__init__"),
    "Before: `Result('name', 'v1', 'qobj-id', job_id, True, results)` After: `Result(backend_name='name', backend_version='v1', job_id=job_id, success=True, results=results)`.",
    [RN+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", "git diff 1.2.0 2.0.0 -- qiskit/result/result.py"], "param_reordering")
add("BasicSimulator.configuration and BasicSimulator.run_experiment were removed in 2.0.0 (deprecated 1.3).",
    "reference", mem(["qiskit.providers.basic_provider.BasicSimulator", "qiskit.providers.basic_provider.basic_simulator.BasicSimulator"], ["configuration", "run_experiment"]),
    "Read configuration from `backend.target` / backend attributes. run_experiment has no replacement (QasmQobjExperiment is gone); use backend.run(circuit).",
    [RN+"remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml", "commit 4347eb869 (#13743)"], "method_removal")
add("BackendV2.instruction_schedule_map, drive_channel, measure_channel, acquire_channel and control_channel were removed in 2.0.0 (Pulse removal). Backends are usually untraced values, so `?` matching is allowed.",
    "reference", mem(BV2, ["instruction_schedule_map", "drive_channel", "measure_channel", "acquire_channel", "control_channel"], unc=True),
    "No replacement.",
    [RN+"remove-pulse-eb43f66499092489.yaml"], "method_removal")
add("GenericBackendV2 no longer supports pulse: constructor arguments calibrate_instructions and the pulse channel attributes were removed (2.0.0 signature: num_qubits, basis_gates, *, coupling_map, control_flow, dtm, dt, seed, noise_info).",
    "call", T("qiskit.providers.fake_provider.GenericBackendV2", "qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2", member="__init__"),
    "Remove calibrate_instructions=...; no pulse channels exist on the backend.",
    [RN+"remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml", "git diff 1.2.0 2.0.0 -- qiskit/providers/fake_provider/generic_backend_v2.py"], "optional_param_removal")
add("Bit and Register (and subclasses Qubit, Clbit, QuantumRegister, ClassicalRegister, AncillaQubit, AncillaRegister) can no longer be subclassed (2.0.0, now Rust-backed).",
    "subclass", T(*["qiskit.circuit."+n for n in "Bit Register Qubit Clbit QuantumRegister ClassicalRegister AncillaQubit AncillaRegister".split()]),
    "Use composition or the stock Qubit/Clbit/QuantumRegister/ClassicalRegister classes directly.",
    [RN+"add-bit-register-rust-979dd113aefb3563.yaml"], "base_class_removal")
add("Instantiating the base classes Bit and Register directly is no longer possible (2.0.0).",
    "call", T("qiskit.circuit.Bit", "qiskit.circuit.Register", member="__init__"),
    "Instantiate Qubit/Clbit or QuantumRegister/ClassicalRegister instead.",
    [RN+"add-bit-register-rust-979dd113aefb3563.yaml"], None)
add("BlueprintCircuit.copy_empty_like now returns a plain QuantumCircuit (not a BlueprintCircuit); affects library circuits such as NLocal, TwoLocal, ZZFeatureMap (2.0.0).",
    "call", T("qiskit.circuit.library.blueprintcircuit.BlueprintCircuit", "qiskit.circuit.library.NLocal", "qiskit.circuit.library.TwoLocal", "qiskit.circuit.library.ZZFeatureMap", member="copy_empty_like"),
    "Use `.copy()` if a BlueprintCircuit is needed; do not rely on the returned type.",
    [RN+"fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml"], None)
add("The `atomic_evolution` callable of ProductFormula (and QDrift, LieTrotter, SuzukiTrotter) has a new signature: old `(pauli_op, time) -> QuantumCircuit`, new `(evol_circuit, pauli_op, time)` appending in place (2.0.0).",
    "call", T("qiskit.synthesis.ProductFormula", "qiskit.synthesis.QDrift", "qiskit.synthesis.LieTrotter", "qiskit.synthesis.SuzukiTrotter", "qiskit.synthesis.evolution.ProductFormula", "qiskit.synthesis.evolution.QDrift", "qiskit.synthesis.evolution.LieTrotter", "qiskit.synthesis.evolution.SuzukiTrotter", member="__init__"),
    "Before: `def f(op, t): qc = QuantumCircuit(op.num_qubits); ...; return qc` After: `def f(evol_circuit, op, t): ...  # modify evol_circuit in place`.",
    [RN+"fixes_13858-2dacfc0431c1a6ea.yaml"], None)
add("BasePassManager.run: keyword `property_set` is now reserved and no longer forwarded to the conversion of the front-end representation (2.0.0).",
    "call", T("qiskit.passmanager.BasePassManager", "qiskit.passmanager.passmanager.BasePassManager", "qiskit.transpiler.PassManager", "qiskit.transpiler.StagedPassManager", member="run"),
    "Rename any custom conversion keyword called `property_set`.",
    [RN+"pass-call-as-passmanager-7f874917b9b303f0.yaml", "git diff 1.2.0 2.0.0 -- qiskit/passmanager/passmanager.py"], "optional_param_addition",
    filt={"keywords": ["property_set"]})
add("Translation-stage plugins must now respect Target gate directionality (the preset pass managers no longer add GateDirection fix-ups) and the preset managers no longer populate `pre_optimization` (2.0.0).",
    "subclass", T("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin"),
    "Append `GateDirection(pass_manager_config.coupling_map, pass_manager_config.target)` to the translation plugin's PassManager.",
    [RN+"translation-direction-40059e267f77e178.yaml"], None)
add("QuantumVolume circuits for a given seed differ from the previous release because of a new internal RNG (1.3, within range).",
    "call", T("qiskit.circuit.library.QuantumVolume", "qiskit.circuit.library.quantum_volume.QuantumVolume", member="__init__"),
    "To reproduce old circuits, generate with the old release and exchange via qpy.dump/load.",
    ["releasenotes/notes/1.3/add-qv-function-a8990e248d5e7e1a.yaml"], None)
add("Environment changes: Qiskit 2.0.0 requires a 64-bit platform (no i686/32-bit Windows binaries), Python >= 3.9 (raised in 1.3), and sympy/symengine are no longer guaranteed to be installed.",
    "environment", None,
    "Run on 64-bit Python >= 3.9; install sympy explicitly if needed.",
    [RN+"64-bit-only-4132f330ec7804b3.yaml", "releasenotes/notes/1.3/py3.9-min-now-c9781484a0eb288e.yaml", RN+"qpy-missing-symengine-ee8265348c992ef3.yaml"], None)
add("Behaviour-only changes with no stable API handle to locate (recorded, not locatable): UnitaryGate stored by value in circuits and CircuitInstruction.params no longer contains its matrix; CommutationChecker/RemoveIdentityEquivalent tolerances changed to 1e-12; SolovayKitaev no longer raises on unsupported ops; HighLevelSynthesis wraps annotated ops differently; transpile assumes qubits start in |0> (qubits_initially_zero, 1.3); 'default' routing/translation plugin names reserved; PauliEvolutionGate-family now diagonalize Y with SX.",
    "environment", None,
    "Review manually when results differ; see the referenced notes for each item.",
    [RN+"unitary-gate-rs-e51f0928d053accd.yaml", RN+"cc-gate-fidelity-bde7a01dc8c56e29.yaml", RN+"sk-ignore-unsupported-ops-8d7d5f6fca255ffb.yaml", RN+"improve-hls-pass-620389dde24e9707.yaml", "releasenotes/notes/1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml", RN+"default-routing-e63e1bf5a1a78891.yaml", RN+"default-translation-stage-9d0335e354751af0.yaml", "releasenotes/notes/1.3/pauli-evo-plugins-612850146c3f7d49.yaml"], None,
    req=True, reqinfo="Not locatable: the changes are behavioural and have no API entry point to match; each needs a manual check against the referenced notes.")
json.dump({"breaking_changes": bcs}, open(sys.argv[1], "w"), indent=2)
print(len(bcs))
