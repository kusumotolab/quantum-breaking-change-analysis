"""Build bc_candidate_list.json for qiskit 1.3.1 -> 2.5.2 (every entry checked against both tags)."""
import json
import sys

OUT = sys.argv[1]
NOTES = "releasenotes/notes/"


def T(fqn, member=None, uncertain=False):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        t["uncertain"] = uncertain
    return t


def bc(desc, bc_type, otype, targets=None, adapt="", refs=(), flag=False, info="",
       arg_filters=None):
    obj = {"type": otype}
    if targets is not None:
        obj["targets"] = targets
    if arg_filters is not None:
        obj["argFilters"] = arg_filters
    return {
        "BC_description": desc,
        "bc_type": bc_type,
        "Changed_object": obj,
        "Adaptation_method": adapt,
        "Reference": list(refs),
        "RequireInfoFlag": flag,
        "RequireInfo": info if flag else "",
    }


def kw(*names):
    return {"keywords": list(names)}


def omits(name, pos):
    return {"omits": [{"name": name, "position": pos}]}


TRANSPILE = [T("qiskit.transpile"), T("qiskit.compiler.transpile"),
             T("qiskit.transpiler.generate_preset_pass_manager"),
             T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")]
SRC_TRANSPILE = ["1.3.1:qiskit/compiler/transpiler.py", "2.5.2:qiskit/compiler/transpiler.py",
                 "1.3.1:qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py",
                 "2.5.2:qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py",
                 NOTES + "remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (added 246f5f3a1)"]
PULSE_NOTE = NOTES + "remove-pulse-eb43f66499092489.yaml (added fdd5e96d6)"
BACKEND_V1_NOTE = NOTES + "remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (added 9c00a936d)"

class _Entries(list):
    """append() takes arg_filters too, so each call site reads as (entry, filter)."""

    def append(self, item, arg_filters=None):
        if arg_filters is not None:
            item["Changed_object"]["argFilters"] = arg_filters
        super().append(item)


BCS = _Entries()

# ---- Removed packages, classes and functions -------------------------------------------
BCS.append(bc(
    "Qiskit Pulse was removed in 2.0. The package qiskit.pulse (Schedule, ScheduleBlock, "
    "pulse gates, pulse drawing) no longer exists: qiskit/pulse/__init__.py is present at 1.3.1 "
    "and absent at 2.5.2, so import qiskit.pulse fails. Pulse-related removals are separate BCs.",
    None, "reference", [T("qiskit.pulse")],
    "No Before->After in the sources. The note says Pulse migration to Qiskit Dynamics is on hold "
    "and that Pulse remains usable only with Qiskit < 2.0.",
    [PULSE_NOTE, "1.3.1:qiskit/pulse/__init__.py", "2.5.2: (path absent)"],
    True, "No in-library replacement; the fix depends on how the client uses pulse."))

BCS.append(bc(
    "qiskit.visualization.pulse_drawer was removed with Pulse (2.0). It is absent at 2.5.2.",
    "method_removal", "reference", [T("qiskit.visualization.pulse_drawer")],
    "No replacement in the sources; pulse drawing is gone with the pulse package.",
    [PULSE_NOTE, NOTES + "remove-pulse-eb43f66499092489.yaml#upgrade_visualization"],
    True, "No replacement in the sources."))

BCS.append(bc(
    "The scheduling entry points were removed with Pulse in 2.0: the qiskit.scheduler package "
    "(sequence, schedule_circuit, ScheduleConfig), qiskit.compiler.schedule, qiskit.compiler.sequence, "
    "and the top-level qiskit.schedule and qiskit.sequence exports. Confirmed: qiskit/scheduler/ "
    "exists at 1.3.1 and not at 2.5.2; qiskit/__init__.py at 2.5.2 no longer mentions schedule or sequence.",
    "method_removal", "reference",
    [T("qiskit.scheduler"), T("qiskit.compiler.schedule"), T("qiskit.compiler.sequence"),
     T("qiskit.schedule"), T("qiskit.sequence")],
    "No replacement is proposed by the note.",
    [NOTES + "remove-schedule-sequence-a6249577da8d1c86.yaml (added 9ae0a808b)", PULSE_NOTE,
     NOTES + "remove-pulse-calibrations-4486dc101b76ec51.yaml (added 5184ca43d)",
     "1.3.1:qiskit/__init__.py", "2.5.2:qiskit/__init__.py"],
    True, "No replacement in the sources."))

BCS.append(bc(
    "The assembler (Qobj pipeline) was removed in 2.0: qiskit.assembler, qiskit.compiler.assemble, the "
    "top-level qiskit.assemble export and Instruction.assemble. Confirmed absent at 2.5.2 "
    "(qiskit/assembler/__init__.py and qiskit/compiler/assembler.py exist at 1.3.1 only).",
    "method_removal", "reference",
    [T("qiskit.assembler"), T("qiskit.compiler.assemble"), T("qiskit.assemble"),
     T("qiskit.circuit.Instruction", "assemble")],
    "The note says the conversion is unnecessary because transpile and the primitives take circuits "
    "directly. It gives no Before->After code.",
    [NOTES + "remove-assemble-2d5d9cea4ca504f5.yaml (added 69bb4391b)",
     "1.3.1:qiskit/assembler/__init__.py", "2.5.2:qiskit/circuit/instruction.py"],
    True, "The note gives no code migration; the fix depends on the client's use of assemble."))

BCS.append(bc(
    "The qiskit.qobj package (QasmQobj, PulseQobj, ...) was removed in 2.0 along with the BackendV1 "
    "workflow. qiskit/qobj/__init__.py exists at 1.3.1 and not at 2.5.2.",
    None, "reference", [T("qiskit.qobj")],
    "No replacement in the sources; Qobj was only used by the BackendV1 workflow (note).",
    [NOTES + "remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (added 9c00a936d)",
     NOTES + "remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml#upgrade_misc (Qobj classes)",
     "1.3.1:qiskit/qobj/__init__.py"],
    True, "No replacement in the sources."))

BCS.append(bc(
    "The qiskit.providers.models package (BackendConfiguration, BackendProperties, PulseDefaults, ...) "
    "was removed with BackendV1 in 2.0. Absent at 2.5.2.",
    None, "reference", [T("qiskit.providers.models")],
    "Use BackendV2 and its Target instead; the configuration and properties are on backend.target (note).",
    [BACKEND_V1_NOTE, "1.3.1:qiskit/providers/models/__init__.py"],
    True, "Adaptation depends on which model classes the client read."))

BCS.append(bc(
    "BackendV1 was removed in 2.0, with its converters (BackendV2Converter, convert_to_target) and the "
    "module qiskit/providers/backend_compat.py. BackendV1 is exported from qiskit.providers at 1.3.1 "
    "and absent at 2.5.2; transpile, generate_preset_pass_manager and the BackendV2 primitives no longer "
    "accept BackendV1 inputs (per the note).",
    "class_removal", "reference",
    [T("qiskit.providers.BackendV1"), T("qiskit.providers.backend.BackendV1"),
     T("qiskit.providers.backend_compat")],
    "Use a BackendV2 backend (for example GenericBackendV2 or a provider's BackendV2 model).",
    [BACKEND_V1_NOTE, "1.3.1:qiskit/providers/backend.py", "1.3.1:qiskit/providers/backend_compat.py"],
    True, "The replacement backend depends on the client's backend; no direct mapping is given."))

BCS.append(bc(
    "The Provider and ProviderV1 abstract base classes were removed in 2.0, together with the module "
    "qiskit/providers/provider.py. Confirmed: the module exists at 1.3.1 and not at 2.5.2, and "
    "qiskit.providers at 2.5.2 no longer documents Provider classes.",
    "class_removal", "subclass", [T("qiskit.providers.ProviderV1"), T("qiskit.providers.Provider"),
                                  T("qiskit.providers.provider")],
    "Remove ProviderV1 from the base classes. Keep your own get_backend, as in the note: "
    "def get_backend(self, name=None, **kwargs): backends = self.backends(name, **kwargs); "
    "raise if none or several match; return the single backend.",
    [NOTES + "remove_provider_abc-87b611c223311a40.yaml (added b89dd7ff7)", "1.3.1:qiskit/providers/provider.py"],
    False, ""))

BCS.append(bc(
    "The V1 primitives were removed in 2.0: Estimator, Sampler, BackendEstimator, BackendSampler, and the "
    "non-versioned aliases BaseEstimator and BaseSampler. The explicitly versioned BaseEstimatorV1 and "
    "BaseSamplerV1 remain. Confirmed: the classes are defined at 1.3.1 and absent at 2.5.2.",
    "class_removal", "reference",
    [T("qiskit.primitives.Estimator"), T("qiskit.primitives.Sampler"),
     T("qiskit.primitives.BackendEstimator"), T("qiskit.primitives.BackendSampler"),
     T("qiskit.primitives.BaseEstimator"), T("qiskit.primitives.BaseSampler")],
    "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> "
    "BackendEstimatorV2; BackendSampler -> BackendSamplerV2; BaseEstimator -> BaseEstimatorV1 "
    "(the explicit alias the note keeps). The V2 classes exist at 2.5.2. BaseEstimatorV1 and BaseSamplerV1 "
    "remaining is per the note (not checked).",
    [NOTES + "remove-v1-primitive-impl-65ef9518013a1778.yaml (added af52fd978)",
     "2.5.2:qiskit/primitives/statevector_estimator.py", "2.5.2:qiskit/primitives/backend_estimator_v2.py",
     "2.5.2:qiskit/primitives/statevector_sampler.py", "2.5.2:qiskit/primitives/backend_sampler_v2.py"],
    False, ""))

BCS.append(bc(
    "The V1 helper functions init_circuit, init_observable and final_measurement_mapping were removed "
    "from qiskit.primitives.utils. Confirmed: defined at 1.3.1, not defined at 2.5.2 (the module remains).",
    "method_removal", "reference",
    [T("qiskit.primitives.utils.init_circuit"), T("qiskit.primitives.utils.init_observable"),
     T("qiskit.primitives.utils.final_measurement_mapping")],
    "init_circuit -> QuantumCircuit.initialize; init_observable -> the SparsePauliOp constructor; "
    "final_measurement_mapping -> QuantumCircuit.layout with SparsePauliOp.apply_layout (both present at 2.5.2).",
    [NOTES + "remove-v1-primitive-impl-65ef9518013a1778.yaml (added af52fd978)", "1.3.1:qiskit/primitives/utils.py",
     "2.5.2:qiskit/circuit/quantumcircuit.py", "2.5.2:qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py"],
    False, ""))

FAKES = ["FakeBackend", "FakePulseBackend", "FakeQasmBackend", "Fake1Q", "FakeOpenPulse2Q",
         "FakeOpenPulse3Q", "Fake5QV1", "Fake20QV1", "Fake7QPulseV1", "Fake27QPulseV1", "Fake127QPulseV1"]
BCS.append(bc(
    "All BackendV1-based fake backends were removed from qiskit.providers.fake_provider in 2.0: the base "
    "classes FakeBackend, FakePulseBackend, FakeQasmBackend and the fake backends Fake1Q, FakeOpenPulse2Q, "
    "FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1. None is "
    "defined at 2.5.2 (GenericBackendV2 is exported there).",
    "class_removal", "reference", [T("qiskit.providers.fake_provider." + n) for n in FAKES],
    "The note says tests moved to GenericBackendV2 (which implements a simulated run). It gives no "
    "one-to-one mapping of the fake devices' data.",
    [NOTES + "remove-fake-v1-backends-b66bc47886702904.yaml (added fcb5d29c6)",
     "1.3.1:qiskit/providers/fake_provider/__init__.py", "2.5.2:qiskit/providers/fake_provider/__init__.py"],
    True, "GenericBackendV2 is a substitute, not a drop-in for each fake device; the target data must be recreated."))

BCS.append(bc(
    "The qiskit.result.mitigation module was removed in 2.0, with LocalReadoutMitigator and "
    "CorrelatedReadoutMitigator and the utils. Confirmed: module and classes exist at 1.3.1 and not at 2.5.2.",
    "class_removal", "reference",
    [T("qiskit.result.LocalReadoutMitigator"), T("qiskit.result.CorrelatedReadoutMitigator"),
     T("qiskit.result.mitigation")],
    "No in-Qiskit replacement; the note points to the external mthree package.",
    [NOTES + "remove-result-mitigators-e9b97fb2f9349b1c.yaml (added fcb5d29c6)",
     "1.3.1:qiskit/result/mitigation/__init__.py"],
    True, "The mthree replacement is external and was not checked here."))

BCS.append(bc(
    "The c_if conditioning API was removed from Instruction, Gate and InstructionSet in 2.0 (deprecated "
    "in 1.3); Barrier, Delay and Store lost their c_if as well. Confirmed: def c_if is present in "
    "instruction.py and instructionset.py at 1.3.1 and absent at 2.5.2.",
    "method_removal", "call",
    [T("qiskit.circuit.Instruction", "c_if"), T("qiskit.circuit.Instruction", "condition_bits"),
     T("qiskit.circuit.Gate", "c_if"), T("qiskit.circuit.instructionset.InstructionSet", "c_if")],
    "Before: qc.x(0).c_if(0, 1)   After: with qc.if_test((qc.clbits[0], True)): qc.x(0)  "
    "(QuantumCircuit.if_test exists at 2.5.2; the note's example).",
    [NOTES + "remove-deadweight-5d68e3fa42fc19bd.yaml (added 6c7ee8fbc)", "1.3.1:qiskit/circuit/instruction.py",
     "1.3.1:qiskit/circuit/instructionset.py", "2.5.2:qiskit/circuit/quantumcircuit.py"],
    False, ""))

BCS.append(bc(
    "Instruction.condition, Instruction.duration and Instruction.unit (properties) were removed in 2.0. "
    "Confirmed: the properties are defined at 1.3.1 in instruction.py and absent at 2.5.2 "
    "(constructor arguments not checked).",
    "field_removal", "read",
    [T("qiskit.circuit.Instruction", "condition"), T("qiskit.circuit.Instruction", "duration"),
     T("qiskit.circuit.Instruction", "unit"), T("qiskit.circuit.Gate", "duration"),
     T("qiskit.circuit.Gate", "unit")],
    "Gate durations come from the backend Target (InstructionProperties.duration). A circuit's total time "
    "is QuantumCircuit.estimate_duration. Conditions use IfElseOp (see c_if).",
    [NOTES + "remove-deadweight-5d68e3fa42fc19bd.yaml (added 6c7ee8fbc)", "1.3.1:qiskit/circuit/instruction.py"],
    True, "No per-instruction replacement for duration/unit; the fix depends on the client's use."))

BCS.append(bc(
    "QuantumCircuit.add_calibration and QuantumCircuit.has_calibration_for were removed with Pulse in 2.0. "
    "Confirmed: defined at 1.3.1 in quantumcircuit.py, absent at 2.5.2.",
    "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "add_calibration"), T("qiskit.circuit.QuantumCircuit", "has_calibration_for")],
    "No replacement; pulse calibrations are gone.",
    [NOTES + "remove-pulse-calibrations-4486dc101b76ec51.yaml (added 5184ca43d)", "1.3.1:qiskit/circuit/quantumcircuit.py"],
    True, "No replacement in the sources."))

BCS.append(bc(
    "QuantumCircuit.calibrations (property) was removed with Pulse in 2.0. Absent at 2.5.2.",
    "field_removal", "reference", [T("qiskit.circuit.QuantumCircuit", "calibrations")],
    "No replacement; pulse calibrations are gone.",
    [NOTES + "remove-pulse-calibrations-4486dc101b76ec51.yaml (added 5184ca43d)", "1.3.1:qiskit/circuit/quantumcircuit.py"],
    True, "No replacement in the sources."))

BCS.append(bc(
    "Internal QuantumCircuit helpers were removed in 2.0: cast, cbit_argument_conversion, cls_instances, "
    "cls_prefix and qbit_argument_conversion. Confirmed: defined at 1.3.1 and absent at 2.5.2.",
    "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", m) for m in
     ["cast", "cbit_argument_conversion", "cls_instances", "cls_prefix", "qbit_argument_conversion"]],
    "No replacement; the note says these were never public API.",
    [NOTES + "remove-circuit-cruft-30740668cf2f04e0.yaml (added 589b33892)", "1.3.1:qiskit/circuit/quantumcircuit.py"],
    False, ""))

BCS.append(bc(
    "The qiskit.circuit.add_control module and its add_control function were removed in 2.0. Confirmed: "
    "qiskit/circuit/add_control.py exists at 1.3.1 and not at 2.5.2.",
    "method_removal", "reference", [T("qiskit.circuit.add_control")],
    "Before: add_control(SomeGate(...), ...)  After: SomeGate(...).control(...) (Gate.control).",
    [NOTES + "private-add_control-2367872c0f7136c4.yaml (added 63445e923)", "1.3.1:qiskit/circuit/add_control.py"],
    False, ""))

BCS.append(bc(
    "The qiskit.circuit.classicalfunction package was removed in 2.0 (tweedledum dependency), with "
    "classical_function, ClassicalFunction and BooleanExpression at that path. Confirmed: the package "
    "exists at 1.3.1 and not at 2.5.2. BooleanExpression is defined at qiskit/synthesis/boolean/boolean_expression.py at 2.5.2.",
    None, "reference", [T("qiskit.circuit.classicalfunction")],
    "Boolean-expression oracles: PhaseOracleGate or BitFlipOracleGate (note). BooleanExpression: "
    "from qiskit.synthesis.boolean.boolean_expression import BooleanExpression (module path verified; "
    "not re-exported from the package).",
    [NOTES + "remove_classical_function-7d9057bc5c77d268.yaml (added b83298bdf)",
     NOTES + "boolean_expression_update-39c19edbbe71ba0d.yaml (added d59e0c22c)",
     "1.3.1:qiskit/circuit/classicalfunction/__init__.py", "2.5.2:qiskit/synthesis/boolean/boolean_expression.py"],
    True, "The classical_function decorator has no confirmed equivalent; the fix depends on its use."))

BCS.append(bc(
    "The CXCancellation pass was removed in 2.0. Confirmed: defined at 1.3.1 (optimization/cx_cancellation.py), absent at 2.5.2.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.CXCancellation"), T("qiskit.transpiler.passes.optimization.CXCancellation")],
    "Before: CXCancellation()  After: InverseCancellation([CXGate()]) (the note says these are fully equivalent).",
    [NOTES + "remove_cxcancellation_11937-1d225c4331b7b4e2.yaml (added 76e68ffd1)",
     "1.3.1:qiskit/transpiler/passes/optimization/cx_cancellation.py", "2.5.2:qiskit/transpiler/passes/__init__.py"],
    False, ""))

BCS.append(bc(
    "The AlignMeasures pass was removed in 2.0 (deprecated in 1.1). Confirmed: defined at 1.3.1, absent at 2.5.2.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.AlignMeasures"), T("qiskit.transpiler.passes.scheduling.AlignMeasures")],
    "Before: AlignMeasures()  After: ConstrainedReschedule(...) (the note says it performs the same function "
    "and takes further timing constraints).",
    [NOTES + "remove-pulse-passes-3128f27ed7e42bf6.yaml (added 4ae023a32)", NOTES + "remove-backend-props-transpiler-64aa771784084313.yaml (added d9b8a186e)",
     NOTES + "remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (added 246f5f3a1)"],
    True, "The equivalence is stated in the note only; the constructor arguments were not compared."))

BCS.append(bc(
    "The ASAPSchedule and ALAPSchedule passes were removed in 2.0. Confirmed: defined at 1.3.1 "
    "(scheduling/asap.py, alap.py), absent at 2.5.2.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.ASAPSchedule"), T("qiskit.transpiler.passes.ALAPSchedule")],
    "Before: ASAPSchedule(durations)  After: ASAPScheduleAnalysis / ALAPScheduleAnalysis (both defined at "
    "2.5.2). The note calls these replacements.",
    [NOTES + "drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml (added bd3069333)",
     "2.5.2:qiskit/transpiler/passes/scheduling/scheduling/asap.py"],
    True, "The replacements are scheduling passes whose behaviour (analysis or transform) and arguments were not compared with the removed classes."))

BCS.append(bc(
    "The DynamicalDecoupling pass was removed in 2.0. Confirmed: defined at 1.3.1, absent at 2.5.2.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.DynamicalDecoupling"), T("qiskit.transpiler.passes.scheduling.DynamicalDecoupling")],
    "Before: DynamicalDecoupling(...)  After: PadDynamicalDecoupling(durations or target, ...) (note). "
    "PadDynamicalDecoupling exists at 2.5.2 and needs durations or target.",
    [NOTES + "drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml (added bd3069333)",
     NOTES + "remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (added 246f5f3a1)",
     "2.5.2:qiskit/transpiler/passes/scheduling/padding/dynamical_decoupling.py"],
    True, "The note says the new pass needs durations or target; the argument-to-behaviour mapping was not compared."))

BCS.append(bc(
    "The StochasticSwap pass and its 'stochastic' routing plugin were removed in 2.0. Confirmed: defined at "
    "1.3.1, absent at 2.5.2.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.StochasticSwap"), T("qiskit.transpiler.passes.routing.StochasticSwap")],
    "Before: transpile(qc, routing_method=\"stochastic\", layout_method=\"dense\", seed_transpiler=12342, target=target)  "
    "After: the same call with routing_method=\"sabre\" (the note's example; SabreSwap exists at 2.5.2).",
    [NOTES + "remove-stochastic-swap-88e2d6be4c0d5713.yaml (added 682e2d311)",
     "1.3.1:qiskit/transpiler/passes/routing/stochastic_swap.py"],
    True, "One 'stochastic' string remains in qiskit/transpiler/preset_passmanagers/common.py at 2.5.2; the plugin's behaviour was not checked."))

BCS.append(bc(
    "The ConvertConditionsToIfOps pass was removed in 2.0. Confirmed: defined at 1.3.1, absent at 2.5.2.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.ConvertConditionsToIfOps"), T("qiskit.transpiler.passes.utils.ConvertConditionsToIfOps")],
    "The note says to use IfElseOp directly to condition an operation (no code given).",
    [NOTES + "remove-stochastic-swap-88e2d6be4c0d5713.yaml#upgrade_transpiler",
     NOTES + "remove-backend-props-transpiler-64aa771784084313.yaml (added d9b8a186e)",
     "1.3.1:qiskit/transpiler/passes/utils/convert_conditions_to_if_ops.py"],
    True, "The note gives no Before->After code; the fix depends on the conditioned operations."))

BCS.append(bc(
    "Pulse-calibration transpiler passes were removed in 2.0: PulseGates, ValidatePulseGates, "
    "RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition. "
    "Confirmed: all absent at 2.5.2.",
    "class_removal", "reference",
    [T("qiskit.transpiler.passes." + n) for n in
     ["PulseGates", "ValidatePulseGates", "RXCalibrationBuilder", "RZXCalibrationBuilder",
      "RZXCalibrationBuilderNoEcho", "EchoRZXWeylDecomposition"]],
    "No replacement; these depend on the removed Pulse package.",
    [NOTES + "remove-pulse-passes-3128f27ed7e42bf6.yaml (added 4ae023a32)", "1.3.1:qiskit/transpiler/passes/calibration/__init__.py"],
    True, "No replacement in the sources."))

BCS.append(bc(
    "DAGNode.sort_key was removed in 2.0 (deprecated in 1.4). Confirmed: defined at 1.3.1 "
    "(dagcircuit/dagnode.py) and absent at 2.5.2 (the node classes are Rust-backed).",
    "field_removal", "read", [T("qiskit.dagcircuit.DAGNode", "sort_key")],
    "The note gives get_sort_key(node) that rebuilds the key from node.wire or node.qargs/cargs indices.",
    [NOTES + "remove-deprecated-sort-key-8921c52db826c8ba.yaml (added 75436a485)", "1.3.1:qiskit/dagcircuit/dagnode.py"],
    True, "Subclasses (DAGOpNode, DAGInNode, DAGOutNode) are not covered by the DAGNode target."))

BCS.append(bc(
    "The deprecated dag= keyword of the DAG node constructors was removed in 2.0. Confirmed for DAGOpNode: "
    "the 1.3.1 Rust signature (op, qargs, cargs, *, dag=None) became (op, qargs, cargs) at 2.5.2.",
    "optional_param_removal", "call", [T("qiskit.dagcircuit.DAGOpNode", "__init__")],
    "Before: DAGOpNode(op, dag=dag)  After: DAGOpNode(op)  (the dag argument was unused since 1.3).",
    [NOTES + "removal_13022-13f237b337e3d5fb.yaml (added cc64dd72d)", "1.3.1:crates/circuit/src/dag_node.rs",
     "2.5.2:crates/circuit/src/dag_node.rs"],
    True, "DAGInNode and DAGOutNode constructors were not checked for the same keyword."),
    arg_filters=kw("dag"))

# ---- Argument removals and reorderings in the transpile family --------------------------
for name, adapt, flag, info in [
    ("inst_map", "No replacement: instruction schedule maps are pulse-based.", True,
     "No in-library replacement; pulse-based."),
    ("backend_properties",
     "Before: transpile(qc, backend_properties=props, coupling_map=cm, basis_gates=bg)  "
     "After: build a Target with target.add_instruction(gate, {qargs: InstructionProperties(duration=..., error=...)}) "
     "and call transpile(qc, target=target) (the note describes this route).",
     False, ""),
    ("instruction_durations",
     "Before: transpile(qc, instruction_durations=d)  After: transpile(qc, target=Target.from_configuration("
     "basis_gates=..., num_qubits=..., instruction_durations=d)); Target.from_configuration still takes "
     "instruction_durations at 2.5.2 (the note's route).",
     False, ""),
    ("timing_constraints",
     "Before: transpile(qc, timing_constraints=tc)  After: transpile(qc, target=Target.from_configuration("
     "basis_gates=..., num_qubits=..., timing_constraints=tc)); Target.from_configuration keeps timing_constraints at 2.5.2.",
     False, ""),
]:
    BCS.append(bc(
        f"The '{name}' argument of transpile and generate_preset_pass_manager was removed in 2.0 "
        f"(deprecated in 1.3). Confirmed: it is in the 1.3.1 signature and absent at 2.5.2.",
        "optional_param_removal", "call", TRANSPILE, adapt,
        SRC_TRANSPILE, flag, info, arg_filters=kw(name)))

BCS.append(bc(
    "transpile and generate_preset_pass_manager lost positional parameters in 2.0: inst_map, "
    "backend_properties, instruction_durations and timing_constraints were removed and the later "
    "parameters moved left (for example coupling_map is the third positional parameter at 1.3.1 and the "
    "second at 2.5.2). Positional callers therefore pass the wrong value silently.",
    "param_reordering", "call", TRANSPILE,
    "Pass coupling_map, initial_layout and the other options by keyword.",
    SRC_TRANSPILE, False, ""))

BCS.append(bc(
    "generate_routing_passmanager lost its backend_properties parameter in 2.0 (1.3.1 position 4); "
    "transpile-level code moved to target. Confirmed in the 1.3.1 and 2.5.2 signatures of "
    "qiskit/transpiler/preset_passmanagers/common.py.",
    "optional_param_removal", "call", [T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager")],
    "Pass a Target that carries the instruction properties instead (as in the backend_properties adaptation).",
    ["1.3.1:qiskit/transpiler/preset_passmanagers/common.py", "2.5.2:qiskit/transpiler/preset_passmanagers/common.py",
     NOTES + "remove-backend-props-transpiler-64aa771784084313.yaml (added d9b8a186e)"],
    False, ""), arg_filters=kw("backend_properties"))

BCS.append(bc(
    "The default of generate_routing_passmanager's seed_transpiler changed from None to -1 in 2.0. "
    "Confirmed in the signatures at both tags. Calls that rely on the default are affected.",
    "default_value_change", "call", [T("qiskit.transpiler.preset_passmanagers.generate_routing_passmanager")],
    "Pass seed_transpiler=None explicitly to keep the old behaviour (the note's route).",
    [NOTES + "vf2-order-3ef2b4ca5ebd0588.yaml (added 5757fa0a3)",
     "1.3.1:qiskit/transpiler/preset_passmanagers/common.py", "2.5.2:qiskit/transpiler/preset_passmanagers/common.py"],
    False, ""), arg_filters=omits("seed_transpiler", 5))

BCS.append(bc(
    "The default of qs_decomposition's opt_a1 and opt_a2 changed from True to None in 2.0 (the new default "
    "chooses the optimal value by controlled-ness). Confirmed in both signatures.",
    "default_value_change", "call",
    [T("qiskit.synthesis.qs_decomposition"), T("qiskit.synthesis.unitary.qsd.qs_decomposition")],
    "Before: qs_decomposition(mat)  After: qs_decomposition(mat, opt_a1=True, opt_a2=True) keeps the old CX count (the note's route).",
    [NOTES + "improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml (added 271eed859)",
     "1.3.1:qiskit/synthesis/unitary/qsd.py", "2.5.2:qiskit/synthesis/unitary/qsd.py"],
    False, ""))

BCS.append(bc(
    "The default recursion_degree of the SolovayKitaev transpiler pass changed from 3 to 5 in 2.0 "
    "(confirmed in both signatures). The pass also gained keyword-only basis_gates and depth=12 "
    "(depth is not a 1.3.1 parameter of this pass, so it is not counted here).",
    "default_value_change", "call", [T("qiskit.transpiler.passes.SolovayKitaev", "__init__")],
    "Pass recursion_degree=3 to keep the old depth of approximation recursion.",
    [NOTES + "sk-rust-cfd5b85115e7e858.yaml (added 892b369ea)",
     "1.3.1:qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py",
     "2.5.2:qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py"],
    False, ""), arg_filters=omits("recursion_degree", 0))

BCS.append(bc(
    "The atomic_evolution argument of the product formulas changed signature in 2.0. At 2.5.2 it is "
    "Callable[[QuantumCircuit, Pauli | SparsePauliOp, float], None] and the decorator that accepted the "
    "1.3.1 form (Callable[[Pauli | SparsePauliOp, float], QuantumCircuit], pending deprecation since 1.2) is gone. "
    "Calls passing atomic_evolution are affected.",
    None, "call",
    [T("qiskit.synthesis.ProductFormula", "__init__"), T("qiskit.synthesis.LieTrotter", "__init__"),
     T("qiskit.synthesis.SuzukiTrotter", "__init__"), T("qiskit.synthesis.QDrift", "__init__")],
    "Before: atomic_evolution=lambda op, t: circuit_for(op, t)  After: def evolve(circuit, op, t): "
    "circuit.append(...) returning None, as the 2.5.2 signature requires. The fix depends on the callable's body.",
    [NOTES + "fixes_13858-2dacfc0431c1a6ea.yaml (added 59d910eee)",
     "1.3.1:qiskit/synthesis/evolution/product_formula.py", "2.5.2:qiskit/synthesis/evolution/product_formula.py"],
    True, "The runtime behaviour of an old-signature callable at 2.5.2 was not run; the migration depends on the callable."),
    arg_filters=kw("atomic_evolution"))

BCS.append(bc(
    "max_trials for VF2Layout and VF2PostLayout has much less effect in 2.x (it counts complete layouts "
    "only, and only when a better layout is found); call_limit is the runtime limiter. The parameter is "
    "still accepted at 2.5.2 (vf2_layout.py), so the change is silent.",
    None, "call", [T("qiskit.transpiler.passes.VF2Layout", "__init__"), T("qiskit.transpiler.passes.VF2PostLayout", "__init__")],
    "Before: VF2Layout(..., max_trials=N)  After: VF2Layout(..., call_limit=...) for the deterministic limit (the note's route).",
    [NOTES + "vf2-updates-51c215bb041f2c0f.yaml (added 7138ea949)", NOTES + "vf2-layout-prune-4be07f26bdab23db.yaml (added 8e2be8468)",
     "2.5.2:qiskit/transpiler/passes/layout/vf2_layout.py"],
    False, ""), arg_filters=kw("max_trials"))

BCS.append(bc(
    "PhaseOracle no longer takes the synthesizer argument (1.3.1 position 1) and var_order moved to position 1; "
    "the expression must be a string at 2.5.2. Confirmed in both signatures. PhaseOracle is deprecated in 2.2.",
    "optional_param_removal", "call", [T("qiskit.circuit.library.PhaseOracle", "__init__")],
    "Before: PhaseOracle(expr, synthesizer=s)  After: PhaseOracle(expr) (note), or PhaseOracleGate(expr) (the replacement named by the note).",
    [NOTES + "boolean_expression_update-39c19edbbe71ba0d.yaml (added d59e0c22c)",
     NOTES + "deprecate-circuit-libraries-d39877bc0e962f05.yaml (added 0dbd4aff3)",
     "1.3.1:qiskit/circuit/library/phase_oracle.py", "2.5.2:qiskit/circuit/library/phase_oracle.py"],
    False, ""), arg_filters=kw("synthesizer"))

BCS.append(bc(
    "GenericBackendV2 no longer accepts calibrate_instructions (1.3.1, pulse-based, deprecated). Absent at 2.5.2.",
    "optional_param_removal", "call", [T("qiskit.providers.fake_provider.GenericBackendV2", "__init__")],
    "No replacement; the pulse calibrations are removed.",
    [NOTES + "remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml (added 655088434)",
     "1.3.1:qiskit/providers/fake_provider/generic_backend_v2.py"],
    True, "No replacement; the fix depends on the client."), arg_filters=kw("calibrate_instructions"))

BCS.append(bc(
    "InstructionProperties no longer takes calibration (1.3.1, deprecated, pulse-based). Confirmed: the parameter is "
    "in the 1.3.1 signature and absent from the 2.5.2 signature (duration, error only).",
    "optional_param_removal", "call",
    [T("qiskit.transpiler.InstructionProperties", "__init__"), T("qiskit.transpiler.target.InstructionProperties", "__init__")],
    "Drop the calibration argument; there is no replacement.",
    [NOTES + "remove-pulse-calibrations-4486dc101b76ec51.yaml (added 5184ca43d)", "1.3.1:qiskit/transpiler/target.py",
     "2.5.2:qiskit/transpiler/target.py"],
    True, "No replacement in the sources."), arg_filters=kw("calibration"))

BCS.append(bc(
    "Target lost its pulse and calibration API in 2.0: has_calibration, get_calibration, "
    "instruction_schedule_map, update_from_instruction_schedule_map, and the module function "
    "target_to_backend_properties. Confirmed: all defined at 1.3.1 and absent at 2.5.2.",
    "method_removal", "reference",
    [T("qiskit.transpiler.Target", "has_calibration", uncertain=True),
     T("qiskit.transpiler.Target", "get_calibration", uncertain=True),
     T("qiskit.transpiler.Target", "instruction_schedule_map", uncertain=True),
     T("qiskit.transpiler.Target", "update_from_instruction_schedule_map", uncertain=True),
     T("qiskit.transpiler.target.target_to_backend_properties")],
    "No replacement for the calibration methods; target_to_backend_properties returned BackendProperties, "
    "which were removed with BackendV1.",
    [NOTES + "remove-pulse-calibrations-4486dc101b76ec51.yaml (added 5184ca43d)", "1.3.1:qiskit/transpiler/target.py"],
    True, "No replacement in the sources."))

BCS.append(bc(
    "BackendV2 lost its pulse channel API in 2.0: instruction_schedule_map, drive_channel, measure_channel, "
    "acquire_channel and control_channel. Confirmed: defined at 1.3.1 (providers/backend.py), absent at 2.5.2.",
    "method_removal", "call",
    [T("qiskit.providers.BackendV2", m, uncertain=True) for m in
     ["instruction_schedule_map", "drive_channel", "measure_channel", "acquire_channel", "control_channel"]],
    "No replacement; the channel map was pulse-only.",
    [NOTES + "remove-pulse-eb43f66499092489.yaml (added fdd5e96d6)", NOTES + "remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml (added 655088434)",
     "1.3.1:qiskit/providers/backend.py", "2.5.2:qiskit/providers/backend.py"],
    True, "No replacement in the sources."))

BCS.append(bc(
    "BasicSimulator lost configuration() and run_experiment() in 2.0 (BackendV1 workflow). Confirmed: defined at "
    "1.3.1 (basic_simulator.py) and absent at 2.5.2. The note also says it no longer simulates classical control.",
    "method_removal", "call",
    [T("qiskit.providers.basic_provider.BasicSimulator", "configuration"),
     T("qiskit.providers.basic_provider.BasicSimulator", "run_experiment")],
    "configuration: use backend.target (its elements are on the Target). run_experiment: no replacement.",
    [NOTES + "remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml (added 4347eb869)",
     "1.3.1:qiskit/providers/basic_provider/basic_simulator.py", "2.5.2:qiskit/providers/basic_provider/basic_simulator.py"],
    True, "run_experiment has no replacement in the sources."))

BCS.append(bc(
    "qiskit.utils.deprecate_function and deprecate_arguments were removed in 2.0. Confirmed: exported from "
    "qiskit.utils at 1.3.1, absent at 2.5.2.",
    "method_removal", "reference",
    [T("qiskit.utils.deprecate_function"), T("qiskit.utils.deprecate_arguments")],
    "Before: @deprecate_function(...)  After: @deprecate_func(...); Before: @deprecate_arguments(...)  After: "
    "@deprecate_arg(...) (the note's mapping).",
    [NOTES + "deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml (added 1ae287bd9)",
     "1.3.1:qiskit/utils/deprecation.py", "2.5.2:qiskit/utils/deprecation.py"],
    True, "The note says deprecate_func replaces deprecate_function; their argument lists were not compared."))

BCS.append(bc(
    "Result's constructor is keyword-only in 2.5.2 (def __init__(self, *, backend_name=None, ...)); the "
    "positional form used at 1.3.1 is rejected. The qobj_id argument is no longer used in the Result internals.",
    None, "call", [T("qiskit.result.Result", "__init__")],
    "Before: Result(\"name\", ...)  After: Result(backend_name=\"name\", ...) (the note's example).",
    [NOTES + "remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (added 9c00a936d)", "2.5.2:qiskit/result/result.py"],
    False, ""))

BCS.append(bc(
    "qpy.dump can only emit QPY versions 13 and 14 in 2.x: QPY_COMPATIBILITY_VERSION is 13 at 2.5.2 (10 at 1.3.1). "
    "Calls that pass a version below 13 now fail.",
    None, "call", [T("qiskit.qpy.dump")],
    "Pass version=13 or higher (the default QPY_VERSION is 17 at 2.5.2).",
    [NOTES + "qpy-missing-symengine-ee8265348c992ef3.yaml (added 9e455f2f0)",
     "1.3.1:qiskit/qpy/common.py", "2.5.2:qiskit/qpy/common.py", "2.5.2:qiskit/qpy/interface.py"],
    False, ""), arg_filters=kw("version"))

BCS.append(bc(
    "QuantumCircuit.measure_active names its classical register 'meas' instead of 'measure' in 2.x "
    "(the old name clashed with an OpenQASM keyword). Confirmed in the source: 1.3.1 creates 'measure', 2.5.2 creates 'meas'.",
    None, "call", [T("qiskit.circuit.QuantumCircuit", "measure_active")],
    "Before: code that reads the register name 'measure'  After: use 'meas' (or refer to the register object).",
    [NOTES + "closes_12345-2356fd2d919e3f4a.yaml (added 2d389e00e)", "1.3.1:qiskit/circuit/quantumcircuit.py",
     "2.5.2:qiskit/circuit/quantumcircuit.py"],
    False, ""))

BCS.append(bc(
    "DAGCircuit.control_flow_op_nodes always returns a list in 2.x; at 1.3.1 it returned None when there were none. "
    "Confirmed: the Rust signature changed from Option<Vec> to Vec.",
    None, "call", [T("qiskit.dagcircuit.DAGCircuit", "control_flow_op_nodes")],
    "Before: nodes = dag.control_flow_op_nodes(); if nodes is None: ...  After: if not nodes: ... (the note's form, valid in 1.x and 2.x).",
    [NOTES + "control-flow-op-nodes-ceece8c398bd30ee.yaml (added 8e6200ada)",
     "1.3.1:crates/circuit/src/dag_circuit.rs", "2.5.2:crates/circuit/src/dag_circuit.rs"],
    False, ""))

BCS.append(bc(
    "BlueprintCircuit.copy_empty_like returns a plain QuantumCircuit in 2.x (1.3.1 returned a BlueprintCircuit). "
    "Confirmed: the 2.5.2 return annotation is QuantumCircuit. BlueprintCircuit.copy still returns a BlueprintCircuit.",
    None, "call", [T("qiskit.circuit.library.BlueprintCircuit", "copy_empty_like")],
    "Use copy() where a BlueprintCircuit is needed.",
    [NOTES + "fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml (added a3876f6d4)",
     "1.3.1:qiskit/circuit/library/blueprintcircuit.py", "2.5.2:qiskit/circuit/library/blueprintcircuit.py"],
    False, ""))

BCS.append(bc(
    "The idle_wires default in the circuit drawers changed in 2.x: with idle_wires=None the config default is "
    "'auto' (was True), so idle wires are hidden for laid-out circuits. Confirmed in circuit_visualization.py and "
    "QuantumCircuit.draw at both tags.",
    None, "call", [T("qiskit.circuit.QuantumCircuit", "draw"), T("qiskit.visualization.circuit_drawer")],
    "Pass idle_wires=True to keep the old behaviour (the note's route).",
    [NOTES + "closes_12361-d3ea2c442a4a74a7.yaml (added 2ec8f8f66)",
     "1.3.1:qiskit/visualization/circuit/circuit_visualization.py", "2.5.2:qiskit/visualization/circuit/circuit_visualization.py"],
    False, ""))

BCS.append(bc(
    "Gate.control with annotated=True no longer returns an AnnotatedOperation for the gates with a native "
    "controlled class (H, S, Sdg, U3, Y, Z, SX, RX, RY, RZ, Swap, CZ, the MCX and MCPhase families). The note lists them; "
    "the body was not compared at both tags.",
    None, "call", [T("qiskit.circuit.Gate", "control")],
    "Calls that pass annotated=True may see a different class; inspect the result type if the code depends on AnnotatedOperation.",
    [NOTES + "update-gate-control-methods-3d6ea2619fab86fe.yaml (added 016190fbe)",
     NOTES + "fix-controlled-mcx-gates-6972270a555fe418.yaml (added f65ba34ce)"],
    True, "Overrides on XGate, CXGate and the other gates are not covered by the Gate target; the body was not checked."),
    arg_filters=kw("annotated"))

# ---- Environment ------------------------------------------------------------------------
BCS.append(bc(
    "Python 3.9 is no longer supported: pyproject.toml requires-python is >=3.10 at 2.5.2 (>=3.9 at 1.3.1).",
    None, "environment", None,
    "Run the client on Python 3.10 or newer.",
    ["1.3.1:pyproject.toml", "2.5.2:pyproject.toml", NOTES + "drop-python3.9-6aedf82b4aa9ad54.yaml (added 311a48eb8)"],
    False, ""))

BCS.append(bc(
    "numpy must be 2.x: requirements.txt at 2.5.2 has numpy>=2.0,<3 (1.3.1: numpy>=1.17,<3).",
    None, "environment", None,
    "Upgrade numpy to 2.0 or newer; NumPy 1.x environments are not supported.",
    ["1.3.1:requirements.txt", "2.5.2:requirements.txt", NOTES + "bump-numpy-1d0810023b17c90c.yaml (added ab6fbf481)"],
    False, ""))

BCS.append(bc(
    "Building from source needs Rust 1.87 at 2.5.2 (Cargo.toml rust-version; 1.70 at 1.3.1).",
    None, "environment", None,
    "Install Rust 1.87 or newer to build Qiskit from source.",
    ["1.3.1:Cargo.toml", "2.5.2:Cargo.toml", NOTES + "bump-msrv-185-42b9306217cb816a.yaml (added 183e9f407)"],
    False, ""))

BCS.append(bc(
    "sympy, symengine and python-dateutil are no longer hard requirements (requirements.txt at 2.5.2 lists "
    "numpy, scipy, rustworkx, dill, stevedore, typing-extensions only). sympy is needed for visualization and some APIs: "
    "array_to_latex and Operator.draw (latex) raise MissingOptionalLibraryError without it, as the 2.5.2 source shows. "
    "symengine and sympy are needed to load QPY payloads v10-v12.",
    None, "environment", None,
    "Install sympy if the client uses ParameterExpression.sympify, TemplateOptimization, SparsePauliOp.simplify with "
    "parameters, array_to_latex or Operator.draw; install symengine to load QPY v10-v12 files; install python-dateutil "
    "directly if it was implicitly used.",
    ["1.3.1:requirements.txt", "2.5.2:requirements.txt", "2.5.2:qiskit/visualization/array.py",
     "2.5.2:qiskit/quantum_info/operators/operator.py", NOTES + "no-sympy-19687d5ca814042c.yaml (added fe3e00ed7)",
     NOTES + "no-dateutil-ca2ca5f5a75fbb22.yaml (added 841f4bc8e)", NOTES + "qpy-missing-symengine-ee8265348c992ef3.yaml (added 9e455f2f0)"],
    True, "Only array_to_latex and Operator.draw were confirmed in source; the others are from the notes."))

BCS.append(bc(
    "Platform support changed in 2.x: 32-bit Linux and Windows are no longer supported; the wheels need "
    "manylinux_2_28 (glibc 2.28+); macOS x86_64 is tier 2 (tested only at release). The note is the only evidence "
    "checked here.",
    None, "environment", None,
    "Use a 64-bit host with glibc 2.28 or newer; on macOS x86_64 expect no per-change CI.",
    [NOTES + "64-bit-only-4132f330ec7804b3.yaml (added d3a434d46)", NOTES + "bump-manylinux-1e139c60ca73b7b4.yaml (added 228f50c95)",
     NOTES + "macos-x86_64-tier-2-023a00d34984665f.yaml (added 723368665)"],
    True, "Release-note evidence only; the platform matrix in the packaging config was not compared."))

ordered = []
for i, b in enumerate(BCS):
    ordered.append({
        "Id": i,
        "Reference": b["Reference"],
        "BC_description": b["BC_description"],
        "bc_type": b["bc_type"],
        "Changed_object": b["Changed_object"],
        "Adaptation_method": b["Adaptation_method"],
        "RequireInfoFlag": b["RequireInfoFlag"],
        "RequireInfo": b["RequireInfo"],
    })
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump({"breaking_changes": ordered}, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print(len(ordered), "entries written to", OUT)
