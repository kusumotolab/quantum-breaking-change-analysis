"""Author work/bc_final_list.json for qiskit 1.2.0 -> 2.0.0 (Stage 1).

Every entry was checked against the library clone at both tags before it was
written here; the evidence is recorded in its Reference and BC_description.
"""
import json
import sys

NOTES = "releasenotes/notes/"
TAGS = "(tags 1.2.0 -> 2.0.0)"


# Member names specific enough that a match on an untraced receiver is worth
# keeping (objects of these classes are often passed around unannotated: DAG
# pass arguments, backends, circuits). Generic names stay strict.
SPECIFIC_MEMBERS = {
    "c_if", "condition_bits", "measure_active", "add_calibration", "has_calibration_for",
    "control_flow_op_nodes", "copy_empty_like", "drive_channel", "measure_channel",
    "acquire_channel", "control_channel", "instruction_schedule_map", "has_calibration",
    "get_calibration", "update_from_instruction_schedule_map", "run_experiment",
    "sort_key", "calibrations",
}


def tgt(fqn, member=None, uncertain=None):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        if uncertain is None:
            uncertain = member in SPECIFIC_MEMBERS
        t["uncertain"] = uncertain
    return t


def omits(*names):
    return {"omits": [{"name": n, "position": None} for n in names]}


BCS = []


def add(desc, refs, btype, ctype, targets=None, adapt="", flag=False, info="",
        argf=None):
    cobj = {"type": ctype}
    if targets is not None:
        cobj["targets"] = targets
    if argf is not None:
        cobj["argFilters"] = argf
    BCS.append({
        "Id": len(BCS),
        "BC_description": desc,
        "Reference": refs,
        "bc_type": btype,
        "Changed_object": cobj,
        "Adaptation_method": adapt,
        "RequireInfoFlag": flag,
        "RequireInfo": info if flag else "",
    })


SRC = "source: git ls-tree/grep at 1.2.0 vs 2.0.0"

# --- Removed Pulse package and its satellites (deprecated 1.3, removed 2.0) ---
add("qiskit.pulse was removed in 2.0.0 (deprecated in 1.3.0). The package had 37 "
    "files at 1.2.0 and none at 2.0.0. Pulse visualization, ScheduleBlock QPY "
    "serialization and pulse-based fake backends went with it.",
    [NOTES + "2.0/remove-pulse-eb43f66499092489.yaml", NOTES + "1.3/deprecate-pulse-package-07a621be1db7fa30.yaml", SRC],
    None, "reference", [tgt("qiskit.pulse")],
    "No in-library replacement. Upstream says the pulse-to-Dynamics migration is on hold and pulse remains usable only in Qiskit < 2.0.0.",
    True, "The upstream notes give no Before->After. Whether a client can move depends on what it does with pulse; there is no source-backed replacement.")

add("The qiskit.qobj package was removed in 2.0.0 (Qobj classes deprecated in 1.2.0). "
    "MeasLevel and MeasReturnType moved to qiskit.result.",
    [NOTES + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", SRC],
    None, "reference", [tgt("qiskit.qobj")],
    "from qiskit.qobj.utils import MeasLevel, MeasReturnType  ->  from qiskit.result import MeasLevel, MeasReturnType (verified: qiskit/result/__init__.py exports them at 2.0.0).",
    True, "Only the MeasLevel/MeasReturnType move has a source-backed replacement. Other Qobj classes (QasmQobj, PulseQobj...) have no listed replacement; the note says the transpile and primitives pipeline takes circuits directly.")

add("assemble() and the qiskit.assembler module were removed in 2.0.0 (deprecated in 1.2). "
    "Top-level qiskit.assemble and qiskit.compiler.assemble are gone, as is Instruction.assemble.",
    [NOTES + "2.0/remove-assemble-2d5d9cea4ca504f5.yaml", SRC],
    "method_removal", "reference",
    [tgt("qiskit.assemble"), tgt("qiskit.compiler.assemble"), tgt("qiskit.assembler")],
    "No replacement is listed. Circuits go directly to backend.run() or the primitives.",
    True, "The upstream note names no replacement call; the fix depends on the client's use of assemble().")

add("schedule() and sequence() (qiskit.compiler, also top-level qiskit.schedule/qiskit.sequence) and the qiskit.scheduler module were removed in 2.0.0 (deprecated in 1.3). The removed functions depended on backend pulse definitions.",
    [NOTES + "2.0/remove-schedule-sequence-a6249577da8d1c86.yaml", NOTES + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml", SRC],
    "method_removal", "reference",
    [tgt("qiskit.schedule"), tgt("qiskit.sequence"), tgt("qiskit.compiler.schedule"),
     tgt("qiskit.compiler.sequence"), tgt("qiskit.scheduler")],
    "No alternative is proposed upstream: the note says 'removed with no proposed alternative'.",
    True, "No upstream migration path. Pulse-based scheduling has no replacement in 2.0.0.")

add("qiskit.result.mitigation (LocalReadoutMitigator, CorrelatedReadoutMitigator and utils) was removed in 2.0.0 (deprecated in 1.3).",
    [NOTES + "2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml", NOTES + "1.3/deprecate-mitigation-f5f6ef3233b3d726.yaml", SRC],
    "class_removal", "reference",
    [tgt("qiskit.result.LocalReadoutMitigator"), tgt("qiskit.result.CorrelatedReadoutMitigator"), tgt("qiskit.result.mitigation")],
    "Upstream points to the external qiskit-addon-mthree package. The note gives no API mapping.",
    True, "Replacement is an external package with no mapping in these sources; the client's readout-mitigation calls need rewriting against mthree.")

add("qiskit.circuit.classicalfunction was removed in 2.0.0 (deprecated in 1.4): ClassicalFunction, classical_function and BooleanExpression. PhaseOracle no longer takes a ClassicalFunction or a synthesizer.",
    [NOTES + "2.0/remove_classical_function-7d9057bc5c77d268.yaml", NOTES + "2.0/boolean_expression_update-39c19edbbe71ba0d.yaml", SRC],
    "class_removal", "reference", [tgt("qiskit.circuit.classicalfunction")],
    "Upstream: PhaseOracleGate / PhaseOracle (string expressions) or BitFlipOracleGate replace ClassicalFunction / BooleanExpression (both confirmed exported at 2.0.0). No code-level mapping is given.",
    True, "No Before->After in the notes. Converting a ClassicalFunction to a string expression needs the client's own code.")

add("The BackendV1 model was removed in 2.0.0 (deprecated in 1.2.0): BackendV1, BackendV2Converter, convert_to_target, the qiskit.providers.models package and the BackendV1 inputs to transpile, generate_preset_pass_manager, the plot_*_map functions, BackendSamplerV2 and BackendEstimatorV2. Verified: BackendV1 class at 1.2.0 (qiskit/providers/backend.py) is gone at 2.0.0; qiskit/providers/backend_compat.py and providers/models are absent at 2.0.0.",
    [NOTES + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", NOTES + "1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml", NOTES + "1.3/followup_12629-8bfcf1a3d4e6cabf.yaml", SRC],
    "class_removal", "reference",
    [tgt("qiskit.providers.BackendV1"), tgt("qiskit.providers.backend.BackendV1"),
     tgt("qiskit.providers.backend_compat.BackendV2Converter"),
     tgt("qiskit.providers.backend_compat.convert_to_target"), tgt("qiskit.providers.models")],
    "Use BackendV2 instead. The 1.3 note maps BackendConfiguration fields: backend.configuration().n_qubits / num_qubits -> backend.num_qubits; backend_name -> backend.name; basis_gates -> backend.target.operation_names; coupling_map -> backend.target.build_coupling_map().",
    True, "A custom BackendV1 has to be re-implemented as BackendV2; the field mapping above covers only configuration reads, not the run/execute side.")

add("The Provider and ProviderV1 abstract base classes were removed in 2.0.0 (deprecated in 1.1.0).",
    [NOTES + "2.0/remove_provider_abc-87b611c223311a40.yaml", SRC],
    "class_removal", "reference",
    [tgt("qiskit.providers.Provider"), tgt("qiskit.providers.ProviderV1"), tgt("qiskit.providers.provider")],
    "Remove ProviderV1 from the base classes. A get_backend(name=None, **kwargs) method is optional backwards compatibility (the note's example).",
    False, "")

FAKES = ["FakeBackend", "FakePulseBackend", "FakeQasmBackend", "Fake1Q", "FakeOpenPulse2Q",
         "FakeOpenPulse3Q", "Fake5QV1", "Fake20QV1", "Fake7QPulseV1", "Fake27QPulseV1", "Fake127QPulseV1"]
add("All fake backends built on BackendV1 were removed from qiskit.providers.fake_provider in 2.0.0 (the 11 classes listed at 1.2.0; only GenericBackendV2 remains exported at 2.0.0).",
    [NOTES + "2.0/remove-fake-v1-backends-b66bc47886702904.yaml", SRC],
    "class_removal", "reference",
    [tgt("qiskit.providers.fake_provider." + n) for n in FAKES],
    "Upstream: tests moved to GenericBackendV2, which builds a BackendV2 with a simulated run(). No exact per-backend mapping is given.",
    True, "GenericBackendV2 is not a drop-in for each fake backend (the constructor and simulation differ); the mapping per backend is not in the notes.")

add("BasicSimulator.configuration() and BasicSimulator.run_experiment() were removed in 2.0.0 (configuration deprecated in 1.3). BasicSimulator can no longer simulate classical control flow (.c_if / .condition).",
    [NOTES + "2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml", NOTES + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", NOTES + "1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml", SRC],
    "method_removal", "reference",
    [tgt("qiskit.providers.basic_provider.BasicSimulator", "configuration"),
     tgt("qiskit.providers.basic_provider.BasicSimulator", "run_experiment")],
    "configuration(): backend.configuration().backend_name -> backend.name; .n_qubits / .num_qubits -> backend.num_qubits; .basis_gates -> backend.target.operation_names (filter non-gate entries); .coupling_map -> backend.target.build_coupling_map(). run_experiment(): no replacement in the notes (QasmQobjExperiment was removed); use backend.run().",
    True, "run_experiment has no listed replacement; the fix depends on how the client drives the simulator.")

PRIM_V1 = ["Estimator", "Sampler", "BackendEstimator", "BackendSampler"]
add("The V1 primitive implementations Estimator, Sampler, BackendEstimator and BackendSampler were removed in 2.0.0 (deprecated in 1.2), with their modules qiskit.primitives.estimator, sampler, backend_estimator and backend_sampler.",
    [NOTES + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml", SRC],
    "class_removal", "reference",
    [tgt("qiskit.primitives." + n) for n in PRIM_V1] +
    [tgt("qiskit.primitives." + m) for m in ["estimator", "sampler", "backend_estimator", "backend_sampler"]],
    "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2 (names from the note). The V2 run() takes PUBs and returns PubResult, so call sites change too.",
    True, "The V2 equivalents exist, but their run() signature and result types differ from V1; the call-site rewrite is client-specific and not given as code.")

add("The non-versioned primitive aliases BaseEstimator and BaseSampler were removed in 2.0.0. The versioned BaseEstimatorV1 and BaseSamplerV1 remain.",
    [NOTES + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml", SRC],
    "alias_removal", "reference",
    [tgt("qiskit.primitives.BaseEstimator"), tgt("qiskit.primitives.BaseSampler")],
    "from qiskit.primitives import BaseEstimator  ->  from qiskit.primitives import BaseEstimatorV1 (and BaseSampler -> BaseSamplerV1). Confirmed: class BaseEstimatorV1 and BaseSamplerV1 exist at 2.0.0.",
    False, "")

add("The qiskit.primitives.utils helpers init_circuit, init_observable and final_measurement_mapping were removed in 2.0.0. The module qiskit/primitives/utils.py is absent at 2.0.0.",
    [NOTES + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml", SRC],
    "method_removal", "reference",
    [tgt("qiskit.primitives.utils")],
    "init_circuit(state) -> QuantumCircuit(n) followed by qc.initialize(state); init_observable -> SparsePauliOp(...) constructor; final_measurement_mapping -> QuantumCircuit.layout with SparsePauliOp.apply_layout, or mthree.utils.final_measurement_mapping.",
    True, "The final_measurement_mapping replacement depends on the client's layout handling; the note gives the mapping only in outline.")

add("Instruction.condition, Instruction.duration and Instruction.unit (and the same on Gate) were removed in 2.0.0 (deprecated in 1.3). The setter and getter both go.",
    [NOTES + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", NOTES + "1.3/deprecate-unit-duration-48b76c957bac5691.yaml", NOTES + "1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml", SRC],
    "field_removal", "reference",
    [tgt("qiskit.circuit.Instruction", m) for m in ["condition", "duration", "unit"]] +
    [tgt("qiskit.circuit.Gate", m) for m in ["condition", "duration", "unit"]],
    "Conditions: use IfElseOp, e.g. qc.x(0).c_if(0, 1) -> with qc.if_test((qc.clbits[0], True)): qc.x(0) (the note's example). Durations: set InstructionProperties.duration on the Target, not on the instruction.",
    True, "The note gives an IfElseOp example for conditions; durations are only indicated as 'set on the Target'. The client needs its own Target to be set up.")

add("Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if were removed in 2.0.0. The c_if override on Barrier, Delay, IfElseOp, WhileLoopOp and SwitchCaseOp is gone too (none defined at 2.0.0).",
    [NOTES + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", NOTES + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", SRC],
    "method_removal", "reference",
    [tgt("qiskit.circuit.Instruction", "c_if", True), tgt("qiskit.circuit.Instruction", "condition_bits", True),
     tgt("qiskit.circuit.Gate", "c_if", True), tgt("qiskit.circuit.Gate", "condition_bits", True),
     tgt("qiskit.circuit.InstructionSet", "c_if", True),
     tgt("qiskit.circuit.Barrier", "c_if", True), tgt("qiskit.circuit.Delay", "c_if", True),
     tgt("qiskit.circuit.IfElseOp", "c_if", True), tgt("qiskit.circuit.WhileLoopOp", "c_if", True),
     tgt("qiskit.circuit.SwitchCaseOp", "c_if", True)],
    "Before: qc.x(0).c_if(0, 1). After: with qc.if_test((qc.clbits[0], True)): qc.x(0) (note example, IfElseOp).",
    False, "")

add("The duration= and unit= arguments of Instruction.__init__ and Gate.__init__ were removed in 2.0.0 (deprecated in 1.3). Verified at 1.2.0: Gate(name, num_qubits, params, label=None, duration=None, unit='dt'); at 2.0.0: Gate(name, num_qubits, params, label=None).",
    [NOTES + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", SRC],
    "optional_param_removal", "call",
    [tgt("qiskit.circuit.Instruction", "__init__"), tgt("qiskit.circuit.Gate", "__init__")],
    "Remove the duration= and unit= arguments. Set durations on the Target (InstructionProperties.duration), which the note names as the source of truth.",
    False, "")

LEGACY = [("ASAPSchedule", "ASAPScheduleAnalysis"), ("ALAPSchedule", "ALAPScheduleAnalysis"),
          ("DynamicalDecoupling", "PadDynamicalDecoupling"), ("AlignMeasures", "ConstrainedReschedule")]
add("The legacy scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling and AlignMeasures were removed in 2.0.0 (deprecated in 1.1 and 1.3). Verified at 1.2.0 in transpiler/passes/__init__.py and scheduling/__init__.py; absent at 2.0.0.",
    [NOTES + "2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml", NOTES + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", SRC],
    "class_removal", "reference",
    [tgt("qiskit.transpiler.passes." + o) for o, _ in LEGACY] +
    [tgt("qiskit.transpiler.passes.scheduling." + o) for o, _ in LEGACY],
    "ASAPSchedule -> ASAPScheduleAnalysis; ALAPSchedule -> ALAPScheduleAnalysis; DynamicalDecoupling -> PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule (the note's mapping).",
    True, "The replacements are analysis passes with different usage (they need TimeUnitConversion, and durations or a target). The argument mapping is client-specific.")

add("The StochasticSwap pass and its 'stochastic' routing plugin were removed in 2.0.0 (deprecated in 1.3). Verified: qiskit/transpiler/passes/routing/stochastic_swap.py present at 1.2.0, absent at 2.0.0.",
    [NOTES + "2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml", NOTES + "1.3/deprecate-StochasticSwap-451f46b273602b7b.yaml", SRC],
    "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.StochasticSwap"), tgt("qiskit.transpiler.passes.routing.StochasticSwap"),
     tgt("qiskit.transpiler.passes.routing.stochastic_swap")],
    "transpile(..., routing_method='stochastic', layout_method='dense', ...) -> transpile(..., routing_method='sabre', layout_method='dense', ...) (the 2.0 note's example). Pass manager: StochasticSwap(coupling, 20, 13) -> SabreSwap(backend.target, 'basic') (1.3 note).",
    False, "")

add("The CXCancellation pass was removed in 2.0.0 (deprecated in favour of InverseCancellation).",
    [NOTES + "2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml", SRC],
    "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.CXCancellation"), tgt("qiskit.transpiler.passes.optimization.cx_cancellation")],
    "CXCancellation() -> InverseCancellation([CXGate()]) (the note says these are semantically equivalent; both names are exported at 2.0.0).",
    False, "")

add("ConvertConditionsToIfOps was removed in 2.0.0 (deprecated in 1.3). The condition attribute it converted from is gone.",
    [NOTES + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", NOTES + "1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml", SRC],
    "class_removal", "reference",
    [tgt("qiskit.transpiler.passes.ConvertConditionsToIfOps"),
     tgt("qiskit.transpiler.passes.utils.convert_conditions_to_if_ops")],
    "Use IfElseOp directly to condition an operation (the note gives no conversion code).",
    True, "No mechanical conversion is provided; the rewrite of each conditional depends on the circuit.")

add("The pulse-calibration transpiler passes PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition and NormalizeRXAngle were removed in 2.0.0, along with the rzx_templates() function.",
    [NOTES + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml", SRC],
    "class_removal", "reference",
    [tgt("qiskit.transpiler.passes." + n) for n in ["PulseGates", "ValidatePulseGates", "RXCalibrationBuilder",
                                                   "RZXCalibrationBuilder", "RZXCalibrationBuilderNoEcho",
                                                   "EchoRZXWeylDecomposition", "NormalizeRXAngle"]],
    "No replacement listed (the note frames this as part of the pulse removal).",
    True, "No replacement upstream; the client's calibration-based transpilation has no Qiskit 2.0 equivalent in these notes.")

add("Target.has_calibration, get_calibration, instruction_schedule_map and update_from_instruction_schedule_map were removed in 2.0.0. target_to_backend_properties (a module function in qiskit/transpiler/target.py at 1.2.0) was removed too.",
    [NOTES + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml", NOTES + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", SRC],
    "method_removal", "reference",
    [tgt("qiskit.transpiler.Target", m) for m in ["has_calibration", "get_calibration", "instruction_schedule_map", "update_from_instruction_schedule_map"]] +
    [tgt("qiskit.transpiler.target.target_to_backend_properties")],
    "No replacement listed (pulse removal).",
    True, "No replacement upstream.")

add("InstructionProperties.calibration (constructor argument and property) was removed in 2.0.0.",
    [NOTES + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml", SRC],
    "optional_param_removal", "call",
    [tgt("qiskit.transpiler.InstructionProperties", "__init__")],
    "Drop the calibration= argument. No replacement is listed.",
    True, "No replacement upstream (pulse removal).")

add("transpile() and generate_preset_pass_manager() lost the inst_map, backend_properties, instruction_durations and timing_constraints arguments in 2.0.0 (verified at 1.2.0 and 2.0.0 signatures). PassManagerConfig lost inst_map and backend_properties (verified; it still takes instruction_durations and timing_constraints). Custom gates passed through basis_gates now raise ValueError (release note), so custom gates go through a Target.",
    [NOTES + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml", NOTES + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml", NOTES + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml", SRC],
    "optional_param_removal", "call",
    [tgt("qiskit.transpile"), tgt("qiskit.compiler.transpile"),
     tgt("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager"),
     tgt("qiskit.transpiler.generate_preset_pass_manager"), tgt("qiskit.transpiler.PassManagerConfig", "__init__")],
    "Durations and timing constraints: Target.from_configuration(..., instruction_durations=..., timing_constraints=...), passed as target=. Custom gates: Target.from_configuration(basis_gates=..., num_qubits=..., custom_name_mapping={...}) (the note's example). backend_properties: use the backend's Target.",
    True, "inst_map carried pulse calibrations and has no replacement; the client's pulse-based calibration setup has no Qiskit 2.0 equivalent in the notes.")

add("Layout and synthesis passes lost their backend_properties / backend_prop / properties arguments in 2.0.0: DenseLayout (backend_prop), VF2Layout (properties), VF2PostLayout, UnitarySynthesis (backend_props), and the generate_routing_passmanager and generate_translation_passmanager helpers. Verified in source: DenseLayout, VF2Layout, generate_routing_passmanager and generate_translation_passmanager; VF2PostLayout and UnitarySynthesis rest on the note and the absence of those names in 2.0.0. The passes now take target=.",
    [NOTES + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml", SRC],
    "optional_param_removal", "call",
    [tgt("qiskit.transpiler.passes.DenseLayout", "__init__"), tgt("qiskit.transpiler.passes.VF2Layout", "__init__"),
     tgt("qiskit.transpiler.passes.VF2PostLayout", "__init__"), tgt("qiskit.transpiler.passes.UnitarySynthesis", "__init__"),
     tgt("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager"),
     tgt("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager")],
    "Pass target=<Target> in place of the backend properties (the note's wording; no line-level example in the note).",
    True, "The note gives the target= replacement but no per-argument code; the client's use of each pass needs checking.")

add("Result's constructor no longer accepts positional arguments (keyword-only) from 2.0.0; qobj_id is no longer used internally and lands in metadata. Verified: 1.2.0 Result(backend_name, backend_version, qobj_id, job_id, success, results, ...) with required positionals; 2.0.0 Result(*, backend_name=None, ...).",
    [NOTES + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml", SRC],
    None, "call", [tgt("qiskit.result.Result", "__init__")],
    "Result(backend_name=..., backend_version=..., job_id=..., success=..., results=...) using keyword arguments only.",
    False, "")

add("PhaseOracle lost its synthesizer argument in 2.0.0 and now takes only a string expression (verified: 1.2.0 __init__(expression: Union[str, ClassicalElement], synthesizer=None, var_order=None); 2.0.0 __init__(expression: str, var_order=None)).",
    [NOTES + "2.0/boolean_expression_update-39c19edbbe71ba0d.yaml", SRC],
    "optional_param_removal", "call", [tgt("qiskit.circuit.library.PhaseOracle", "__init__")],
    "PhaseOracle(expr, synthesizer=f) -> PhaseOracle(expr) with a str expression (the note's standard usage).",
    False, "")

add("qiskit.qpy.dump now defaults to format version 14 (1.2.0: QPY_VERSION 12; 2.0.0: QPY_VERSION 14). QPY_COMPATIBILITY_VERSION rose from 10 to 13, so dump(version=...) below 13 raises (verified: qiskit/qpy/interface.py check). Inference, not verified against a 1.x reader: the 2.0 note says QPY v13 still loads in 1.3/1.4, so v14 payloads are presumed not loadable there.",
    [NOTES + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml", NOTES + "1.3/add-qpy-v13-3b22ae33045af6c1.yaml", NOTES + "1.3/storage-var-a00a33fcf9a71f3f.yaml", SRC],
    "default_value_change", "call", [tgt("qiskit.qpy.dump")],
    "Pass version= explicitly when a payload must load in an older release (versions 13 and 14 are the only ones dump can write in 2.0.0; the note's compatibility section lists which Qiskit releases read which QPY version).",
    False, "", omits("version"))

add("transpile() and compiler.transpile() default optimization_level changed from 1 to 2 when neither the argument nor the user config sets it (verified: config fallback 1 at 1.2.0 line 315, 2 at 2.0.0 line 254). Results can change: level 2 may not preserve an implicit trivial layout.",
    [NOTES + "1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml", SRC],
    "default_value_change", "call", [tgt("qiskit.transpile"), tgt("qiskit.compiler.transpile")],
    "Pass optimization_level=1 explicitly to keep the old default (the note's advice); or set transpile_optimization_level in the user config.",
    False, "", omits("optimization_level"))

add("generate_routing_passmanager's seed_transpiler default changed from None to -1 in 2.0.0 (verified: 1.2.0 seed_transpiler=None; 2.0.0 seed_transpiler=-1). The seed only drives VF2PostLayout.",
    [NOTES + "2.0/vf2-order-3ef2b4ca5ebd0588.yaml", SRC],
    "default_value_change", "call",
    [tgt("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
    "Pass seed_transpiler=None explicitly to restore the previous behaviour (the note's advice).",
    False, "", omits("seed_transpiler"))

add("The circuit drawers' idle_wires default changed in 2.0.0: the config default is now 'auto', which hides idle wires when the circuit has a layout (verified: 1.2.0 config default True; 2.0.0 default 'auto' and the auto branch at circuit_visualization.py:228-232). Drawings of laid-out circuits lose wires.",
    [NOTES + "2.0/closes_12361-d3ea2c442a4a74a7.yaml", SRC],
    "default_value_change", "call",
    [tgt("qiskit.visualization.circuit_drawer"), tgt("qiskit.circuit.QuantumCircuit", "draw")],
    "Pass idle_wires=True explicitly to keep the old behaviour (the note's advice).",
    False, "", omits("idle_wires"))

add("transpile() assumes the input qubits start in |0> from 1.3 on, unless qubits_initially_zero=False is passed (verified: the parameter exists at 2.0.0, default True; absent at 1.2.0).",
    [NOTES + "1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml", SRC],
    None, "call", [tgt("qiskit.transpile"), tgt("qiskit.compiler.transpile")],
    "Pass qubits_initially_zero=False when the input circuit does not start in |0>.",
    False, "", omits("qubits_initially_zero"))

add("QuantumCircuit.measure_active names its classical register 'meas' instead of 'measure' from 2.0.0 (verified: the register name literal in measure_active changed between the 1.2.0 and 2.0.0 sources, at quantumcircuit.py:3902 and :4062). Code that looks the register up by name breaks.",
    [NOTES + "2.0/closes_12345-2356fd2d919e3f4a.yaml", SRC],
    None, "call", [tgt("qiskit.circuit.QuantumCircuit", "measure_active")],
    "Refer to the register as 'meas' (e.g. qc.cregs with name == 'meas', as measure_all already uses).",
    False, "")

add("DAGCircuit.control_flow_op_nodes always returns a list in 2.0.0. It returns None when empty in the 1.3.x series. The method is not in the 1.2.0 tree (verified: first present in 1.3.0; return type changed by commit 8e6200ada, which is contained in 1.3.0).",
    [NOTES + "2.0/control-flow-op-nodes-ceece8c398bd30ee.yaml", SRC, "git tag --contains 8e6200ada"],
    None, "call", [tgt("qiskit.dagcircuit.DAGCircuit", "control_flow_op_nodes")],
    "if not dag.control_flow_op_nodes(): ...  (works in both 1.x and 2.x, per the note).",
    False, "")

add("BlueprintCircuit.copy_empty_like returns an empty QuantumCircuit instead of a BlueprintCircuit from 2.0.0 (verified: blueprintcircuit.py signature present at both tags; the note states the return type). copy() still returns a BlueprintCircuit.",
    [NOTES + "2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml", SRC],
    None, "call", [tgt("qiskit.circuit.library.BlueprintCircuit", "copy_empty_like")],
    "Use BlueprintCircuit.copy() where a BlueprintCircuit is needed.",
    False, "")

add("CircuitInstruction.params no longer includes the matrix of a UnitaryGate from 2.0.0 (note). UnitaryGate.params still carries it, and CircuitInstruction.matrix is the other route. Mutating the gate object after adding it to a circuit no longer reflects in the circuit.",
    [NOTES + "2.0/unitary-gate-rs-e51f0928d053accd.yaml", SRC],
    None, "read", [tgt("qiskit.circuit.CircuitInstruction", "params")],
    "Read the matrix from CircuitInstruction.matrix or from operation.params (UnitaryGate). To change a gate in a circuit use qc.data[i] = qc.data[i].replace(operation=new_op).",
    False, "")

add("DAGNode.sort_key was removed in 2.0.0 (deprecated in 1.4). Verified: the attribute is in crates/circuit/src/dag_node.rs at 1.2.0 and absent from the 2.0.0 crate; sorting moved into Rust.",
    [NOTES + "2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml", SRC],
    "field_removal", "read", [tgt("qiskit.dagcircuit.DAGNode", "sort_key", True)],
    "The note gives a reproduction: get_sort_key(node) built from node.qargs/cargs and dag.find_bit(q).index.",
    False, "")

add("The internal module qiskit.circuit.add_control (add_control function) was removed in 2.0.0. The note says it was not public API.",
    [NOTES + "2.0/private-add_control-2367872c0f7136c4.yaml", SRC],
    "method_removal", "reference", [tgt("qiskit.circuit.add_control")],
    "add_control(SomeGate(...), ...) -> SomeGate(...).control(...) (the note's rule).",
    False, "")

add("Bit and Register can no longer be instantiated directly or subclassed, and 'is' identity is no longer guaranteed between Python objects in 2.0.0 (they are Rust pyclasses at 2.0.0; the python module qiskit/circuit/register.py existed at 1.2.0).",
    [NOTES + "2.0/add-bit-register-rust-979dd113aefb3563.yaml", SRC],
    None, "reference", [tgt("qiskit.circuit.Bit"), tgt("qiskit.circuit.Register")],
    "Use the concrete classes (Qubit, Clbit, QuantumRegister, ClassicalRegister) and compare with ==, not is. The note does not name this replacement.",
    True, "The restriction on direct instantiation is only in the note; I did not confirm the runtime error from source. The concrete-class replacement is standard Qiskit but not stated in the notes.")

add("QuantumCircuit methods cast, cbit_argument_conversion, cls_instances, cls_prefix and qbit_argument_conversion were removed in 2.0.0 (deprecated in 1.2). They were internal helpers.",
    [NOTES + "2.0/remove-circuit-cruft-30740668cf2f04e0.yaml", SRC],
    "method_removal", "reference",
    [tgt("qiskit.circuit.QuantumCircuit", m) for m in ["cast", "cbit_argument_conversion", "cls_instances", "cls_prefix", "qbit_argument_conversion"]],
    "No replacement (the note says none is provided).",
    True, "No replacement; the note calls them internal and gives none.")

add("deprecate_function and deprecate_arguments decorators (qiskit.utils.deprecation) were removed in 2.0.0. Verified: both defined at 1.2.0 and absent at 2.0.0; deprecate_func and deprecate_arg remain.",
    [NOTES + "2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml", SRC],
    "method_removal", "reference",
    [tgt("qiskit.utils.deprecation.deprecate_function"), tgt("qiskit.utils.deprecation.deprecate_arguments")],
    "@deprecate_function -> @deprecate_func; @deprecate_arguments -> @deprecate_arg (the note's mapping; both verified present at 2.0.0).",
    False, "")

add("QuantumCircuit.calibrations, and the same property on DAGCircuit and DAGDependency, were removed in 2.0.0 (pulse removal; deprecated in 1.3).",
    [NOTES + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml", NOTES + "1.3/deprecate-pulse-package-07a621be1db7fa30.yaml", SRC],
    "field_removal", "reference",
    [tgt("qiskit.circuit.QuantumCircuit", "calibrations"), tgt("qiskit.dagcircuit.DAGCircuit", "calibrations"),
     tgt("qiskit.dagcircuit.DAGDependency", "calibrations")],
    "No replacement (pulse removal).", True, "No replacement upstream.")

add("QuantumCircuit.add_calibration and has_calibration_for, and DAGCircuit.has_calibration_for, were removed in 2.0.0 (pulse removal).",
    [NOTES + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml", SRC],
    "method_removal", "reference",
    [tgt("qiskit.circuit.QuantumCircuit", "add_calibration"), tgt("qiskit.circuit.QuantumCircuit", "has_calibration_for"),
     tgt("qiskit.dagcircuit.DAGCircuit", "has_calibration_for")],
    "No replacement (pulse removal).", True, "No replacement upstream.")

add("BackendV2.instruction_schedule_map, drive_channel, measure_channel, acquire_channel and control_channel were removed in 2.0.0 (verified: present at 1.2.0 in providers/backend.py, absent at 2.0.0).",
    [NOTES + "2.0/remove-pulse-eb43f66499092489.yaml", NOTES + "1.3/deprecate-pulse-package-07a621be1db7fa30.yaml", SRC],
    "method_removal", "reference",
    [tgt("qiskit.providers.BackendV2", m) for m in ["instruction_schedule_map", "drive_channel", "measure_channel", "acquire_channel", "control_channel"]],
    "No replacement (pulse removal).", True, "No replacement upstream.")

add("GenericBackendV2 lost the calibrate_instructions and pulse_channels arguments in 2.0.0 and gained dt= (verified: 1.2.0 signature has both removed names; 2.0.0 signature has dt).",
    [NOTES + "2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml", SRC],
    "optional_param_removal", "call", [tgt("qiskit.providers.fake_provider.GenericBackendV2", "__init__")],
    "Drop calibrate_instructions= and pulse_channels=. dt= is new.",
    False, "")

add("PadDynamicalDecoupling (and PadDelay) now need target= or durations=. Verified: the signature is unchanged (both are optional at 1.2.0 and 2.0.0); the runtime requirement comes only from the note, and the 2.0.0 source only documents the target/durations interplay.",
    [NOTES + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml", SRC],
    None, "call",
    [tgt("qiskit.transpiler.passes.PadDynamicalDecoupling", "__init__"),
     tgt("qiskit.transpiler.passes.scheduling.PadDynamicalDecoupling", "__init__")],
    "Pass target=<Target> (preferred) or durations=<InstructionDurations>.",
    True, "The error on a missing target/durations is not confirmed in the 2.0.0 source; the pattern is a call with neither argument.",
    )

add("ProductFormula's custom atomic_evolution callable changed signature in 2.0.0: it now takes an output circuit first and appends in place. Verified: 1.2.0 wraps atomic_evolution(operator, time) returning a circuit; 2.0.0 wrap_custom_atomic_evolution takes the circuit as its first argument.",
    [NOTES + "2.0/fixes_13858-2dacfc0431c1a6ea.yaml", SRC],
    None, "call",
    [tgt("qiskit.synthesis.ProductFormula", "__init__"), tgt("qiskit.synthesis.LieTrotter", "__init__"),
     tgt("qiskit.synthesis.SuzukiTrotter", "__init__"), tgt("qiskit.synthesis.QDrift", "__init__")],
    "def atomic_evolution(pauli_op, time) -> QuantumCircuit  ->  def atomic_evolution(evol_circuit, pauli_op, time): ... (append to evol_circuit in place; the note's example).",
    False, "")

add("BackendSamplerV2 no longer clears circuit metadata before passing circuits to the wrapped BackendV2.run() (1.3 upgrade note; the behaviour sits inside run(), not in the signature).",
    [NOTES + "1.3/backend-sampler-v2-level1-dc13af460cd38454.yaml", SRC],
    None, "reference", [tgt("qiskit.primitives.BackendSamplerV2")],
    "None given in the note.",
    True, "No migration in the notes; the impact depends on whether the wrapped backend reads circuit.metadata.")

add("QuantumVolume generates different circuits (unitaries and permutations) for the same seed from 1.3 on (1.3 upgrade note), so seeded circuits change.",
    [NOTES + "1.3/add-qv-function-a8990e248d5e7e1a.yaml", SRC],
    None, "reference", [tgt("qiskit.circuit.library.QuantumVolume")],
    "For exact circuits from the old release, generate with the previous Qiskit version, flatten=True, export with qpy.dump and load here (the note).",
    True, "The note gives a workaround; there is no code-level migration.")

add("SolovayKitaev no longer raises on single-qubit operations that lack to_matrix (measures, barriers, control flow) or on parameterized single-qubit operations; it leaves them unchanged (2.0.0 note).",
    [NOTES + "2.0/sk-ignore-unsupported-ops-8d7d5f6fca255ffb.yaml", SRC],
    None, "reference", [tgt("qiskit.transpiler.passes.SolovayKitaev")],
    "None given in the note.",
    True, "Only code that depended on the exception needs changing; the note does not say what replaces it.")

add("PassManagerStagePlugin translation plugins must respect Target gate directionality in 2.0.0. The preset pass managers no longer add a directionality fix-up stage, and the pre_optimization stage is no longer populated by default.",
    [NOTES + "2.0/translation-direction-40059e267f77e178.yaml", SRC],
    None, "subclass", [tgt("qiskit.transpiler.preset_passmanagers.plugin.PassManagerStagePlugin")],
    "Append GateDirection(pass_manager_config.coupling_map, pass_manager_config.target) to the plugin's PassManager (the note's example).",
    False, "")

add("Python 3.8 support was dropped in 1.3.0 (min Python 3.9). requires-python is >=3.9 at 2.0.0 (1.2.0: >=3.8).",
    [NOTES + "1.3/py3.9-min-now-c9781484a0eb288e.yaml", SRC, "pyproject.toml requires-python at both tags"],
    None, "environment", None, "", False, "")

add("Qiskit 2.0.0 requires a 64-bit platform: Linux i686 and 32-bit Windows are no longer built or supported.",
    [NOTES + "2.0/64-bit-only-4132f330ec7804b3.yaml"],
    None, "environment", None, "", False, "")

add("Building Qiskit from source requires Rust 1.79 or newer (raised from 1.70 in 2.0.0). Environment requirement only; it does not change client Python code.",
    [NOTES + "2.0/bump-msrv-f655886d03b493f2.yaml"],
    None, "environment", None, "", False, "")

add("Dependencies: the note says sympy and symengine are no longer hard requirements in 2.0.0 (MissingOptionalLibrary is raised when needed). requirements.txt at 2.0.0 still lists sympy>=1.3 and symengine>=0.11,<0.14 (the cap is also new). Verified at both tags.",
    [NOTES + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml", NOTES + "1.2/fix-qpy-symengine-compat-858970a9a1d6bc14.yaml", SRC, "requirements.txt at 1.2.0 and 2.0.0"],
    None, "environment", None, "", True,
    "Conflict: the release note says sympy/symengine are optional, but requirements.txt (which pyproject uses as dependencies) still lists them. Whether a 2.0.0 install pulls them in must be checked at install time. The symengine<0.14 cap is confirmed.")

OUT = sys.argv[1]
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump({"breaking_changes": BCS}, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print(len(BCS), "breaking changes written to", OUT)
