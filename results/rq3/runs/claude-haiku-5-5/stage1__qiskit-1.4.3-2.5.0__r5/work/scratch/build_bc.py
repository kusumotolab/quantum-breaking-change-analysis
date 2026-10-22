import json, sys

def T(fqn, member=None):
    t = {"fqn": fqn, "member": member}
    if member is not None:
        # precision pass (locatorN.json) decides which '?' to keep
        t["uncertain"] = member != "__init__"
    return t

def C(fqn):
    return {"fqn": fqn, "member": "__init__", "uncertain": False}

def bc(bc_type, ctype, desc, refs, adapt, targets=None, req=None, req_info="", argf=None):
    entry = {
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": {"type": ctype},
        "Adaptation_method": adapt,
        "RequireInfoFlag": bool(req),
        "RequireInfo": req_info if req else "",
    }
    if targets is not None:
        entry["Changed_object"]["targets"] = targets
    if argf is not None:
        entry["Changed_object"]["argFilters"] = argf
    return entry

N = "releasenotes/notes/2.0/"
L = []
# ---- Removals: classes / modules / functions / members (reference: any use) ----
L.append(bc("class_removal", "reference",
  "BackendV1 class removed in 2.5.0 line (2.0.0 release) after deprecation in 1.2. Verified: qiskit/providers/backend.py defines BackendV1 at 1.4.3 and it is absent at 2.5.0; re-exported from qiskit/providers/__init__.py at 1.4.3.",
  [N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)", "releasenotes/notes/1.2/backendv1-d0d0642ed38fed3c.yaml (deprecation, 1.2)", "source 1.4.3 qiskit/providers/backend.py:BackendV1; absent at 2.5.0"],
  "Before: `from qiskit.providers import BackendV1` (or subclassing it). After: depends on use. Hardware description -> build a qiskit.transpiler.Target; execution -> primitives; both -> qiskit.providers.BackendV2 (the 1.2 deprecation note lists these three paths). No single mechanical mapping.",
  [T("qiskit.providers.BackendV1"), T("qiskit.providers.backend.BackendV1")], True,
  "Which replacement applies depends on what the client does with the V1 backend (description, execution, or both); the notes list three paths and no code mapping is given."))
L.append(bc(None, "import",
  "qiskit.providers.models package removed in 2.5.0 line (2.0.0). Contained BackendConfiguration, BackendProperties, BackendStatus, PulseDefaults, GateConfig and related BackendV1-model classes. Verified: qiskit/providers/models/ present at 1.4.3 and absent at 2.5.0.",
  [N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)", "source 1.4.3 qiskit/providers/models/; absent at 2.5.0"],
  "No direct replacement. These models belonged to the BackendV1 workflow; use qiskit.transpiler.Target and BackendV2.",
  [T("qiskit.providers.models")], True,
  "No replacement for the model objects themselves; the migration depends on how the client uses them."))
L.append(bc("class_removal", "reference",
  "BackendV2Converter class removed (2.0.0) with the BackendV1 model. Verified: defined in qiskit/providers/backend_compat.py at 1.4.3; file absent at 2.5.0.",
  [N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)", "source 1.4.3 qiskit/providers/backend_compat.py:BackendV2Converter"],
  "No replacement converter. Use BackendV2 objects directly.",
  [T("qiskit.providers.BackendV2Converter"), T("qiskit.providers.backend_compat.BackendV2Converter")], True,
  "No replacement is given; a BackendV1 client must be moved to BackendV2 by hand."))
L.append(bc("method_removal", "reference",
  "convert_to_target function removed (2.0.0). Verified: defined in qiskit/providers/backend_compat.py and qiskit/providers/fake_provider/utils/backend_converter.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)", "source 1.4.3 qiskit/providers/backend_compat.py:convert_to_target"],
  "No replacement. Build a qiskit.transpiler.Target directly (Target.add_instruction).",
  [T("qiskit.providers.convert_to_target"), T("qiskit.providers.backend_compat.convert_to_target"), T("qiskit.providers.fake_provider.utils.backend_converter.convert_to_target")], True,
  "Target construction from the client's own data depends on the client; no mechanical replacement is given."))
L.append(bc("class_removal", "reference",
  "Provider and ProviderV1 abstract base classes removed (2.0.0), deprecated since 1.1. Verified: qiskit/providers/provider.py defines both at 1.4.3; file absent at 2.5.0.",
  [N+"remove_provider_abc-87b611c223311a40.yaml (2.0.0)", "source 1.4.3 qiskit/providers/provider.py"],
  "Before: `class MyProvider(ProviderV1)`. After: drop the ProviderV1 base class; keep the name, backends and a get_backend(name=None, **kwargs) method on the class, as in the note's example.",
  [T("qiskit.providers.Provider"), T("qiskit.providers.ProviderV1"), T("qiskit.providers.provider.Provider"), T("qiskit.providers.provider.ProviderV1")]))
L.append(bc(None, "import",
  "qiskit.qobj package and qiskit.assembler package removed (2.0.0): Qobj, QasmQobj, PulseQobj and related classes, assemble_circuits, assemble_schedules, disassemble and RunConfig. MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result. Verified: qiskit/qobj/ and qiskit/assembler/ present at 1.4.3 and absent at 2.5.0; MeasLevel is exported from qiskit/result/__init__.py at 2.5.0.",
  [N+"remove-assemble-2d5d9cea4ca504f5.yaml (2.0.0)", N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)", "source 1.4.3 qiskit/qobj/, qiskit/assembler/; 2.5.0 qiskit/result/__init__.py"],
  "Qobj is no longer needed: transpile the circuit and pass it to the backend's run(), or use QPY/OpenQASM for remote submission (per the notes). Qobj-specific code has no replacement. For MeasLevel: `from qiskit.qobj.utils import MeasLevel, MeasReturnType` -> `from qiskit.result import MeasLevel, MeasReturnType`.",
  [T("qiskit.qobj"), T("qiskit.assembler")], True,
  "Remaining Qobj usage has no replacement; the fix depends on how the client builds and submits Qobj objects."))
L.append(bc("method_removal", "reference",
  "assemble function and Instruction.assemble method removed (2.0.0), deprecated in 1.2. Verified: qiskit/compiler/assembler.py defines assemble at 1.4.3; absent at 2.5.0. Instruction.assemble defined in qiskit/circuit/instruction.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-assemble-2d5d9cea4ca504f5.yaml (2.0.0)", "releasenotes/notes/1.2/deprecate_assemble-67486b4d0a8d4f96.yaml (deprecation, 1.2)"],
  "Remove the assemble() call. Pass the transpiled circuits to backend.run(...) as the notes state the conversion is unnecessary; BackendV2 run() takes circuits directly.",
  [T("qiskit.compiler.assemble"), T("qiskit.circuit.Instruction", "assemble")], True,
  "The notes say the Qobj conversion is no longer needed but do not give a per-backend run() mapping; confirm each backend's run() signature."))
L.append(bc(None, "import",
  "qiskit.pulse package and qiskit.scheduler package removed (2.0.0) after deprecation in 1.3. Verified: qiskit/pulse/ (37 files) and qiskit/scheduler/ present at 1.4.3 and absent at 2.5.0.",
  [N+"remove-pulse-eb43f66499092489.yaml (2.0.0)", N+"remove-schedule-sequence-a6249577da8d1c86.yaml (2.0.0)", "source 1.4.3 qiskit/pulse/, qiskit/scheduler/"],
  "No replacement in Qiskit 2.x. Pulse functionality remains in Qiskit versions prior to 2.0 (per the note). Pulse migration to Qiskit Dynamics is on hold.",
  [T("qiskit.pulse"), T("qiskit.scheduler")], True,
  "No replacement; the client's pulse usage must be removed or the client must stay on Qiskit <2.0."))
L.append(bc("method_removal", "reference",
  "compiler.schedule and compiler.sequence functions removed (2.0.0) after deprecation in 1.3. Verified: qiskit/compiler/scheduler.py and qiskit/scheduler/sequence.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-schedule-sequence-a6249577da8d1c86.yaml (2.0.0)", "source 1.4.3 qiskit/compiler/scheduler.py:schedule, qiskit/compiler/sequencer.py:sequence"],
  "No replacement (the note says they relied on pulse translation that no longer exists).",
  [T("qiskit.compiler.schedule"), T("qiskit.compiler.sequence")], True,
  "No replacement is given."))
L.append(bc("method_removal", "reference",
  "visualization.pulse_drawer removed (2.0.0). Verified: exported from qiskit/visualization/__init__.py at 1.4.3 (from .pulse_v2 import draw as pulse_drawer); absent at 2.5.0.",
  [N+"remove-pulse-eb43f66499092489.yaml (2.0.0)", "source 1.4.3 qiskit/visualization/__init__.py:pulse_drawer"],
  "No replacement; pulse drawing needs Qiskit <2.0.",
  [T("qiskit.visualization.pulse_drawer")], True,
  "No replacement is given."))
L.append(bc("field_removal", "reference",
  "QuantumCircuit.calibrations, DAGCircuit.calibrations and DAGDependency.calibrations removed (2.0.0) as part of the Pulse removal. Verified: no 'calibrations' attribute in quantumcircuit.py at 2.5.0; present at 1.4.3.",
  [N+"remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", "source 1.4.3 qiskit/circuit/quantumcircuit.py"],
  "No replacement. Remove pulse-calibration usage from the client.",
  [T("qiskit.circuit.QuantumCircuit", "calibrations"), T("qiskit.dagcircuit.DAGCircuit", "calibrations")], True,
  "No replacement is given."))
L.append(bc("method_removal", "reference",
  "QuantumCircuit.has_calibration_for and QuantumCircuit.add_calibration removed (2.0.0). Verified: defined in qiskit/circuit/quantumcircuit.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", "source 1.4.3 qiskit/circuit/quantumcircuit.py:has_calibration_for, add_calibration"],
  "No replacement.",
  [T("qiskit.circuit.QuantumCircuit", "has_calibration_for"), T("qiskit.circuit.QuantumCircuit", "add_calibration")], True,
  "No replacement is given."))
L.append(bc("method_removal", "reference",
  "Target calibration and schedule members removed (2.0.0): has_calibration, get_calibration, instruction_schedule_map, update_from_instruction_schedule_map, and the module function / Target member target_to_backend_properties. Verified: defined in qiskit/transpiler/target.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)", "source 1.4.3 qiskit/transpiler/target.py"],
  "Durations and errors stay on the Target via Target.add_instruction / InstructionProperties(duration=..., error=...). Pulse-calibration members have no replacement.",
  [T("qiskit.transpiler.Target", "has_calibration"), T("qiskit.transpiler.Target", "get_calibration"), T("qiskit.transpiler.Target", "instruction_schedule_map"), T("qiskit.transpiler.Target", "update_from_instruction_schedule_map"), T("qiskit.transpiler.Target", "target_to_backend_properties"), T("qiskit.transpiler.target.target_to_backend_properties")], True,
  "Pulse-calibration members have no replacement; the fix depends on the client's use of them."))
L.append(bc("method_removal", "reference",
  "BackendV2 pulse-channel and schedule-map methods removed (2.0.0): instruction_schedule_map, drive_channel, measure_channel, acquire_channel, control_channel. Verified: defined in qiskit/providers/backend.py and qiskit/providers/fake_provider/generic_backend_v2.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-pulse-eb43f66499092489.yaml (2.0.0)", "source 1.4.3 qiskit/providers/backend.py:drive_channel, instruction_schedule_map"],
  "No replacement; read the channel mapping from the Target if still needed.",
  [T("qiskit.providers.BackendV2", "instruction_schedule_map"), T("qiskit.providers.BackendV2", "drive_channel"), T("qiskit.providers.BackendV2", "measure_channel"), T("qiskit.providers.BackendV2", "acquire_channel"), T("qiskit.providers.BackendV2", "control_channel")], True,
  "No replacement is given for the pulse channel mapping."))
L.append(bc("method_removal", "reference",
  "BasicSimulator.configuration and BasicSimulator.run_experiment removed (2.0.0). Verified: defined in qiskit/providers/basic_provider/basic_simulator.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml (2.0.0)", "source 1.4.3 qiskit/providers/basic_provider/basic_simulator.py:configuration, run_experiment"],
  "Before: backend.configuration(). After: read the elements from backend.target (per the note).",
  [T("qiskit.providers.basic_provider.BasicSimulator", "configuration"), T("qiskit.providers.basic_provider.BasicSimulator", "run_experiment"), T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator", "configuration"), T("qiskit.providers.basic_provider.basic_simulator.BasicSimulator", "run_experiment")]))
L.append(bc("class_removal", "reference",
  "Fake backends built on BackendV1 removed (2.0.0): FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1. Verified: exported from qiskit/providers/fake_provider/__init__.py at 1.4.3; all absent at 2.5.0 (fake_provider/backends_v1/ removed).",
  [N+"remove-fake-v1-backends-b66bc47886702904.yaml (2.0.0)", "source 1.4.3 qiskit/providers/fake_provider/__init__.py"],
  "Use GenericBackendV2 (a simulated BackendV2 with run()), as the note says tests were moved to it. Simulated results will differ from the removed fake backends.",
  [T("qiskit.providers.fake_provider.FakeBackend"), T("qiskit.providers.fake_provider.FakePulseBackend"), T("qiskit.providers.fake_provider.FakeQasmBackend"), T("qiskit.providers.fake_provider.Fake1Q"), T("qiskit.providers.fake_provider.FakeOpenPulse2Q"), T("qiskit.providers.fake_provider.FakeOpenPulse3Q"), T("qiskit.providers.fake_provider.Fake5QV1"), T("qiskit.providers.fake_provider.Fake20QV1"), T("qiskit.providers.fake_provider.Fake7QPulseV1"), T("qiskit.providers.fake_provider.Fake27QPulseV1"), T("qiskit.providers.fake_provider.Fake127QPulseV1")], True,
  "GenericBackendV2 is a substitute, not a drop-in: the removed fakes carried device-specific data and behaviour."))
# ---- transpiler / primitives / result / circuit removals ----
L.append(bc("class_removal", "reference",
  "Transpiler scheduling passes ASAPSchedule, ALAPSchedule, DynamicalDecoupling and AlignMeasures removed (2.0.0), deprecated earlier. Verified: defined under qiskit/transpiler/passes/scheduling/ and alignments/ at 1.4.3; absent at 2.5.0.",
  [N+"drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml (2.0.0)", N+"remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0, AlignMeasures)", "source 1.4.3 qiskit/transpiler/passes/scheduling/asap.py, alap.py, dynamical_decoupling.py, alignments/align_measures.py"],
  "ASAPSchedule -> ASAPScheduleAnalysis; ALAPSchedule -> ALAPScheduleAnalysis; DynamicalDecoupling -> PadDynamicalDecoupling; AlignMeasures -> ConstrainedReschedule (per the notes). These are not drop-in: the analysis passes write to the property set and need padding or rescheduling passes added.",
  [T("qiskit.transpiler.passes.ASAPSchedule"), T("qiskit.transpiler.passes.ALAPSchedule"), T("qiskit.transpiler.passes.DynamicalDecoupling"), T("qiskit.transpiler.passes.AlignMeasures"), T("qiskit.transpiler.passes.scheduling.ASAPSchedule"), T("qiskit.transpiler.passes.scheduling.ALAPSchedule"), T("qiskit.transpiler.passes.scheduling.DynamicalDecoupling"), T("qiskit.transpiler.passes.scheduling.alignments.AlignMeasures")], True,
  "The notes name replacements but the replacement passes are analysis passes with different inputs and outputs; the padding and rescheduling pipeline depends on the client."))
L.append(bc("class_removal", "reference",
  "StochasticSwap pass removed (2.0.0), deprecated in 1.3; the built-in routing plugin \"stochastic\" and routing_method=\"stochastic\" are removed too. Verified: qiskit/transpiler/passes/routing/stochastic_swap.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-stochastic-swap-88e2d6be4c0d5713.yaml (2.0.0)", "source 1.4.3 qiskit/transpiler/passes/routing/stochastic_swap.py"],
  "Before: transpile(qc, routing_method=\"stochastic\", ...). After: transpile(qc, routing_method=\"sabre\", ...), or use SabreSwap. SabreSwap is present at 2.5.0 (qiskit/transpiler/passes/routing/sabre_swap.py).",
  [T("qiskit.transpiler.passes.StochasticSwap"), T("qiskit.transpiler.passes.routing.StochasticSwap"), T("qiskit.transpiler.StochasticSwap")]))
L.append(bc("class_removal", "reference",
  "CXCancellation pass removed (2.0.0), deprecated in favour of InverseCancellation. Verified: qiskit/transpiler/passes/optimization/cx_cancellation.py at 1.4.3; absent at 2.5.0.",
  [N+"remove_cxcancellation_11937-1d225c4331b7b4e2.yaml (2.0.0)", "source 1.4.3 qiskit/transpiler/passes/optimization/cx_cancellation.py"],
  "Before: CXCancellation(). After: InverseCancellation([CXGate()]), which the note states is semantically equivalent. InverseCancellation is present at 2.5.0.",
  [T("qiskit.transpiler.passes.CXCancellation"), T("qiskit.transpiler.passes.optimization.CXCancellation"), T("qiskit.transpiler.CXCancellation")]))
L.append(bc("class_removal", "reference",
  "ConvertConditionsToIfOps pass removed (2.0.0) because Instruction.condition was removed. Verified: qiskit/transpiler/passes/utils/convert_conditions_to_if_ops.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)", "source 1.4.3 qiskit/transpiler/passes/utils/convert_conditions_to_if_ops.py"],
  "No pass replacement. Build classically conditioned operations directly with IfElseOp (qc.if_test / if_else context managers).",
  [T("qiskit.transpiler.passes.ConvertConditionsToIfOps"), T("qiskit.transpiler.passes.utils.ConvertConditionsToIfOps")], True,
  "The notes say to use IfElseOp but give no code for a generic pass migration; the client's pass usage determines the fix."))
L.append(bc("class_removal", "reference",
  "Pulse-calibration transpiler passes removed (2.0.0): PulseGates, ValidatePulseGates, RXCalibrationBuilder, RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition, NormalizeRXAngle. Verified: exported from qiskit/transpiler/passes/__init__.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", "source 1.4.3 qiskit/transpiler/passes/__init__.py"],
  "No replacement (pulse removal).",
  [T("qiskit.transpiler.passes.PulseGates"), T("qiskit.transpiler.passes.ValidatePulseGates"), T("qiskit.transpiler.passes.RXCalibrationBuilder"), T("qiskit.transpiler.passes.RZXCalibrationBuilder"), T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho"), T("qiskit.transpiler.passes.EchoRZXWeylDecomposition"), T("qiskit.transpiler.passes.NormalizeRXAngle")], True,
  "No replacement is given."))
L.append(bc("method_removal", "reference",
  "rzx_templates function removed from qiskit.transpiler.passes (2.0.0) with the pulse-calibration passes. Verified: qiskit/transpiler/passes/calibration/rzx_templates.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", "source 1.4.3 qiskit/transpiler/passes/calibration/rzx_templates.py"],
  "No replacement (pulse removal).",
  [T("qiskit.transpiler.passes.rzx_templates")], True,
  "No replacement is given."))
L.append(bc("class_removal", "reference",
  "Primitive V1 implementations removed (2.0.0), deprecated in 1.2: Estimator, Sampler, BackendEstimator, BackendSampler. Verified: exported from qiskit/primitives/__init__.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)", "releasenotes/notes/1.2/deprecate-primitives-v1.yaml (deprecation, 1.2)", "source 1.4.3 qiskit/primitives/estimator.py, sampler.py, backend_estimator.py, backend_sampler.py"],
  "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; BackendSampler -> BackendSamplerV2. All four V2 classes are present at 2.5.0. The V2 interfaces take PUB inputs and return different result containers.",
  [T("qiskit.primitives.Estimator"), T("qiskit.primitives.Sampler"), T("qiskit.primitives.BackendEstimator"), T("qiskit.primitives.BackendSampler"), T("qiskit.primitives.estimator.Estimator"), T("qiskit.primitives.sampler.Sampler"), T("qiskit.primitives.backend_estimator.BackendEstimator"), T("qiskit.primitives.backend_sampler.BackendSampler")], True,
  "The V2 replacements are not drop-in: input (PUBs) and result shape differ, so the adaptation depends on the client's call sites."))
L.append(bc("alias_removal", "reference",
  "Non-versioned aliases BaseEstimator and BaseSampler removed (2.0.0); they aliased BaseEstimatorV1 and BaseSamplerV1, which remain. Verified: qiskit/primitives/base/base_estimator.py and base_sampler.py at 1.4.3 define the aliases; BaseEstimatorV1 and BaseSamplerV1 present at 2.5.0.",
  [N+"remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)", "source 1.4.3 qiskit/primitives/__init__.py, base/__init__.py"],
  "Before: from qiskit.primitives import BaseEstimator. After: from qiskit.primitives import BaseEstimatorV1 (or BaseEstimatorV2 for the V2 interface).",
  [T("qiskit.primitives.BaseEstimator"), T("qiskit.primitives.BaseSampler"), T("qiskit.primitives.base.BaseEstimator"), T("qiskit.primitives.base.BaseSampler")]))
L.append(bc("method_removal", "reference",
  "Primitive V1 utility functions removed (2.0.0), deprecated in 1.2: init_circuit, init_observable, final_measurement_mapping. Verified: defined in qiskit/primitives/utils.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)", "releasenotes/notes/1.2/deprecate-primitives-v1.yaml (deprecation, 1.2)", "source 1.4.3 qiskit/primitives/utils.py"],
  "init_circuit -> QuantumCircuit.initialize; init_observable -> SparsePauliOp(...) constructor; final_measurement_mapping -> QuantumCircuit.layout with SparsePauliOp.apply_layout, or mthree.utils.final_measurement_mapping (per the note).",
  [T("qiskit.primitives.utils.init_circuit"), T("qiskit.primitives.utils.init_observable"), T("qiskit.primitives.utils.final_measurement_mapping")], True,
  "final_measurement_mapping has no drop-in replacement in Qiskit; the note points to layout handling or the mthree package."))
L.append(bc("class_removal", "reference",
  "LocalReadoutMitigator and CorrelatedReadoutMitigator removed with the qiskit.result.mitigation module (2.0.0), deprecated in 1.3. Verified: qiskit/result/mitigation/ present at 1.4.3 and absent at 2.5.0; both classes exported from qiskit/result/__init__.py at 1.4.3.",
  [N+"remove-result-mitigators-e9b97fb2f9349b1c.yaml (2.0.0)", "source 1.4.3 qiskit/result/mitigation/, qiskit/result/__init__.py"],
  "No Qiskit replacement; the note points to the external qiskit-addon-mthree package.",
  [T("qiskit.result.LocalReadoutMitigator"), T("qiskit.result.CorrelatedReadoutMitigator"), T("qiskit.result.mitigation.LocalReadoutMitigator"), T("qiskit.result.mitigation.CorrelatedReadoutMitigator")], True,
  "The replacement is an external package with its own API; the migration depends on the client's use of the mitigators."))
L.append(bc("class_removal", "reference",
  "BooleanExpression and ClassicalElement removed from qiskit.circuit.classicalfunction (2.0.0 and later). BooleanExpression moved to qiskit.synthesis.boolean; ClassicalElement was deprecated in 1.4 and is absent at 2.5.0. Verified: qiskit/circuit/classicalfunction/ present at 1.4.3 and absent at 2.5.0.",
  [N+"boolean_expression_update-39c19edbbe71ba0d.yaml (2.0.0)", N+"remove_classical_function-7d9057bc5c77d268.yaml (2.0.0)", "source 1.4.3 qiskit/circuit/classicalfunction/boolean_expression.py, classical_element.py"],
  "Use PhaseOracleGate or BitFlipOracleGate (both present at 2.5.0) to generate circuits from boolean expressions, as the notes state.",
  [T("qiskit.circuit.classicalfunction.BooleanExpression"), T("qiskit.circuit.classicalfunction.boolean_expression.BooleanExpression"), T("qiskit.circuit.classicalfunction.classical_element.ClassicalElement")], True,
  "The notes name the gate replacements; the BooleanExpression class moved to qiskit.synthesis.boolean but the notes do not say whether it is the same API."))
L.append(bc("method_removal", "reference",
  "classical_function decorator and the qiskit.circuit.classicalfunction package removed (2.0.0) because the tweedledum dependency was dropped. Verified: exported from qiskit/circuit/classicalfunction/__init__.py at 1.4.3; absent at 2.5.0.",
  [N+"remove_classical_function-7d9057bc5c77d268.yaml (2.0.0)", "source 1.4.3 qiskit/circuit/classicalfunction/__init__.py"],
  "Use PhaseOracleGate or BitFlipOracleGate, as the note states.",
  [T("qiskit.circuit.classicalfunction.classical_function"), T("qiskit.circuit.classicalfunction")], True,
  "The decorator's logic cannot be mapped mechanically to the gate classes; the fix depends on the client's expressions."))
L.append(bc("optional_param_removal", "call",
  "PhaseOracle no longer accepts the synthesizer argument and expression must be a string (2.0.0). Verified: PhaseOracle.__init__ at 1.4.3 is (expression, synthesizer=None, var_order=None); at 2.5.0 it is (expression, var_order=None).",
  [N+"boolean_expression_update-39c19edbbe71ba0d.yaml (2.0.0)", "source 1.4.3 qiskit/circuit/library/phase_oracle.py:PhaseOracle.__init__"],
  "Before: PhaseOracle(expr, synthesizer=...). After: PhaseOracle(bool_expr) with a string expression, as in the note's example. For custom synthesis use BitFlipOracleGate.",
  [C("qiskit.circuit.library.PhaseOracle"), C("qiskit.circuit.library.phase_oracle.PhaseOracle")]))
L.append(bc("method_removal", "reference",
  "qiskit.circuit.add_control.add_control function removed (2.0.0) as internal. Verified: qiskit/circuit/add_control.py at 1.4.3; absent at 2.5.0 (the module is now the private qiskit/circuit/_add_control.py).",
  [N+"private-add_control-2367872c0f7136c4.yaml (2.0.0)", "source 1.4.3 qiskit/circuit/add_control.py"],
  "Before: add_control(SomeGate(...), ...). After: SomeGate(...).control(...), as the note states.",
  [T("qiskit.circuit.add_control.add_control")]))
L.append(bc("method_removal", "reference",
  "deprecate_function and deprecate_arguments decorators removed from qiskit.utils (2.0.0), deprecated since 0.24. Verified: exported from qiskit/utils/__init__.py at 1.4.3; absent at 2.5.0 (replaced by deprecate_func and deprecate_arg).",
  [N+"deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml (2.0.0)", "source 1.4.3 qiskit/utils/deprecation.py, qiskit/utils/__init__.py"],
  "Before: @deprecate_function / @deprecate_arguments. After: @deprecate_func / @deprecate_arg, as the note states; both present at 2.5.0.",
  [T("qiskit.utils.deprecate_function"), T("qiskit.utils.deprecate_arguments"), T("qiskit.utils.deprecation.deprecate_function"), T("qiskit.utils.deprecation.deprecate_arguments")]))
L.append(bc("method_removal", "reference",
  "QuantumCircuit internal helper methods removed (2.0.0), deprecated in 1.2: cast, cls_instances, cls_prefix, cbit_argument_conversion, qbit_argument_conversion. Verified: defined in qiskit/circuit/quantumcircuit.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-circuit-cruft-30740668cf2f04e0.yaml (2.0.0)", "releasenotes/notes/1.2/deprecate-circuit-internal-helpers-ee65fbac455de47c.yaml (deprecation, 1.2)", "source 1.4.3 qiskit/circuit/quantumcircuit.py"],
  "No replacement; the notes say these were never public API. Remove the calls.",
  [T("qiskit.circuit.QuantumCircuit", "cast"), T("qiskit.circuit.QuantumCircuit", "cls_instances"), T("qiskit.circuit.QuantumCircuit", "cls_prefix"), T("qiskit.circuit.QuantumCircuit", "cbit_argument_conversion"), T("qiskit.circuit.QuantumCircuit", "qbit_argument_conversion")]))
L.append(bc("field_removal", "reference",
  "Instruction and Gate duration, unit and condition attributes removed (2.0.0), deprecated in 1.3. Verified: properties defined in qiskit/circuit/instruction.py at 1.4.3 (lines 186-384); absent at 2.5.0.",
  [N+"remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)", "source 1.4.3 qiskit/circuit/instruction.py:condition, duration, unit"],
  "duration: set durations on the backend Target (InstructionProperties.duration, in seconds) instead. condition: use IfElseOp (see c_if entry).",
  [T("qiskit.circuit.Instruction", "duration"), T("qiskit.circuit.Instruction", "unit"), T("qiskit.circuit.Instruction", "condition"), T("qiskit.circuit.Gate", "duration"), T("qiskit.circuit.Gate", "unit"), T("qiskit.circuit.Gate", "condition")], True,
  "The fix depends on whether the client sets durations per instruction; the Target route is the notes' suggestion, not a mechanical rewrite."))
L.append(bc("method_removal", "reference",
  "c_if and condition_bits removed from Instruction and Gate, and c_if removed from InstructionSet (2.0.0), deprecated in 1.3. Verified: defined in qiskit/circuit/instruction.py and instructionset.py at 1.4.3; absent at 2.5.0.",
  [N+"remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)", "source 1.4.3 qiskit/circuit/instruction.py:condition_bits, qiskit/circuit/instructionset.py:c_if"],
  "Before: qc.x(0).c_if(0, 1). After: with qc.if_test((qc.clbits[0], True)): qc.x(0). qc.if_test exists at 2.5.0. Same pattern as the note's example with qc in place of the note's undefined expected variable.",
  [T("qiskit.circuit.Instruction", "c_if"), T("qiskit.circuit.Instruction", "condition_bits"), T("qiskit.circuit.Gate", "c_if"), T("qiskit.circuit.Gate", "condition_bits"), T("qiskit.circuit.InstructionSet", "c_if")]))
L.append(bc("optional_param_removal", "call",
  "Instruction constructor duration and unit parameters removed (2.0.0). Verified: Instruction.__init__ at 1.4.3 is (name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None); at 2.5.0 it is (name, num_qubits, num_clbits, params, label=None).",
  [N+"remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)", "source 1.4.3 qiskit/circuit/instruction.py:Instruction.__init__"],
  "Drop duration= and unit= from the constructor call; set durations on the backend Target instead.",
  [C("qiskit.circuit.Instruction")]))
L.append(bc("var_positional_removal", "call",
  "Result positional arguments removed (2.0.0): *args is gone from Result.__init__, and its arguments are keyword-only. Verified: Result.__init__ at 1.4.3 is (self, *args, date=None, status=None, header=None, **kwargs); at 2.5.0 it is (self, *, backend_name=None, backend_version=None, job_id=None, success=None, results=None, date=None, status=None, header=None, **kwargs). qobj_id is no longer used.",
  [N+"remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)", "source 1.4.3 qiskit/result/result.py:Result.__init__"],
  "Before: Result(name, ...) with positional arguments. After: Result(backend_name=\"name\", ...) with keyword arguments, as the note states.",
  [C("qiskit.result.Result"), C("qiskit.result.result.Result")]))
# ---- signature-level: removed optional parameters ----
L.append(bc("optional_param_removal", "call",
  "transpile and generate_preset_pass_manager lost the arguments inst_map and backend_properties (2.0.0), and instruction_durations and timing_constraints (removed after deprecation in 1.3). Custom basis-gate names via basis_gates now raise ValueError, and coupling_map/basis_gates together with backend emit a UserWarning. Verified: transpile at 1.4.3 has all four parameters; at 2.5.0 none of the four appear in its signature. generate_preset_pass_manager has the same four removed at 2.5.0. transpile's positional order also shifted.",
  [N+"remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0, inst_map)", N+"remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)", N+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (2.0.0)", "source 1.4.3 qiskit/compiler/transpiler.py:transpile; qiskit/transpiler/preset_passmanagers/generate_preset_pass_manager.py; 2.5.0 same files"],
  "Before: transpile(qc, backend, instruction_durations=..., timing_constraints=..., backend_properties=..., inst_map=...). After: build a Target with Target.from_configuration(..., instruction_durations=..., timing_constraints=...) and pass target=... to transpile / generate_preset_pass_manager (per the note).",
  [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.compiler.transpiler.transpile"), T("qiskit.transpiler.generate_preset_pass_manager"), T("qiskit.transpiler.preset_passmanagers.generate_preset_pass_manager")], False))
L.append(bc("optional_param_removal", "call",
  "PassManagerConfig constructor lost inst_map and backend_properties (2.0.0). Verified: PassManagerConfig.__init__ at 1.4.3 has both; at 2.5.0 neither appears.",
  [N+"remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", N+"remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)", "source 1.4.3 qiskit/transpiler/passmanager_config.py:PassManagerConfig.__init__"],
  "Drop the removed keywords; pass target=... instead.",
  [C("qiskit.transpiler.PassManagerConfig"), C("qiskit.transpiler.passmanager_config.PassManagerConfig")]))
L.append(bc("optional_param_removal", "call",
  "Target.from_configuration lost inst_map and backend_properties (2.0.0). Verified: classmethod signature at 1.4.3 includes both; at 2.5.0 they are absent (instruction_durations and timing_constraints remain).",
  [N+"remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)", N+"remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (2.0.0)", "source 1.4.3 qiskit/transpiler/target.py:Target.from_configuration"],
  "Drop inst_map and backend_properties. Pass instruction_durations and timing_constraints here, as the note shows.",
  [T("qiskit.transpiler.Target", "from_configuration"), T("qiskit.transpiler.target.Target", "from_configuration")]))
L.append(bc("optional_param_removal", "call",
  "Backend-properties arguments removed from layout and synthesis passes (2.0.0): DenseLayout.backend_prop, VF2Layout.properties, VF2PostLayout.properties and VF2PostLayout.coupling_map, UnitarySynthesis.backend_props. Verified against the 1.4.3 and 2.5.0 __init__ signatures; each class takes target at 2.5.0.",
  [N+"remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)", "source 1.4.3 qiskit/transpiler/passes/layout/dense_layout.py, vf2_layout.py, vf2_post_layout.py, synthesis/unitary_synthesis.py"],
  "Pass target=... in place of the removed properties and backend_props arguments.",
  [C("qiskit.transpiler.passes.DenseLayout"), C("qiskit.transpiler.passes.VF2Layout"), C("qiskit.transpiler.passes.VF2PostLayout"), C("qiskit.transpiler.passes.UnitarySynthesis"), C("qiskit.transpiler.passes.layout.dense_layout.DenseLayout"), C("qiskit.transpiler.passes.layout.vf2_layout.VF2Layout"), C("qiskit.transpiler.passes.layout.vf2_post_layout.VF2PostLayout"), C("qiskit.transpiler.passes.synthesis.unitary_synthesis.UnitarySynthesis")]))
L.append(bc("optional_param_removal", "call",
  "InstructionProperties constructor lost the calibration argument (2.0.0). Verified: __init__ at 1.4.3 is (duration=None, error=None, calibration=None); at 2.5.0 it is (duration=None, error=None).",
  [N+"remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)", "source 1.4.3 qiskit/transpiler/target.py:InstructionProperties.__init__"],
  "Drop calibration=; keep duration and error.",
  [C("qiskit.transpiler.InstructionProperties"), C("qiskit.transpiler.target.InstructionProperties")]))
L.append(bc("optional_param_removal", "call",
  "GenericBackendV2 lost calibrate_instructions and pulse_channels (2.0.0). Verified: __init__ at 1.4.3 has both; at 2.5.0 they are absent (dt was added).",
  [N+"remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml (2.0.0)", "source 1.4.3 qiskit/providers/fake_provider/generic_backend_v2.py:GenericBackendV2.__init__"],
  "Drop calibrate_instructions= and pulse_channels=.",
  [C("qiskit.providers.fake_provider.GenericBackendV2"), C("qiskit.providers.fake_provider.generic_backend_v2.GenericBackendV2")]))
L.append(bc("optional_param_removal", "call",
  "generate_routing_passmanager lost backend_properties (2.0.0). Verified: at 1.4.3 the signature is (routing_pass, target, coupling_map=None, vf2_call_limit=None, backend_properties=None, seed_transpiler=None, ...); at 2.5.0 backend_properties is absent.",
  [N+"remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)", "source 1.4.3 qiskit/transpiler/preset_passmanagers/common.py:generate_routing_passmanager"],
  "Drop backend_properties=; pass target=... instead.",
  [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")]))
# ---- default-value changes ----
L.append(bc("default_value_change", "call",
  "generate_routing_passmanager default for seed_transpiler changed from None to -1 (2.0.0). Verified: at 1.4.3 the default is None; at 2.5.0 it is -1. The seed only configured VF2PostLayout, which now runs deterministically by default.",
  [N+"vf2-order-3ef2b4ca5ebd0588.yaml (2.0.0)", "source 1.4.3 qiskit/transpiler/preset_passmanagers/common.py:generate_routing_passmanager; 2.5.0 same file"],
  "To keep the old behaviour, pass seed_transpiler=None explicitly, as the note says.",
  [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")], False,
  argf={"omits": [{"name": "seed_transpiler", "position": 5}]}))
L.append(bc("default_value_change", "call",
  "SolovayKitaev default recursion_degree changed from 3 to 5 (2.1.0), and a new keyword-only depth argument (default 12) was added. Verified: __init__ at 1.4.3 is (recursion_degree=3, basic_approximations=None); at 2.5.0 it is (recursion_degree=5, basic_approximations=None, *, basis_gates=None, depth=12).",
  ["releasenotes/notes/2.1/sk-rust-cfd5b85115e7e858.yaml (2.1.0)", "source 1.4.3 qiskit/transpiler/passes/synthesis/solovay_kitaev_synthesis.py; 2.5.0 same file"],
  "To keep the old recursion depth, pass recursion_degree=3 explicitly.",
  [C("qiskit.transpiler.passes.SolovayKitaev"), C("qiskit.transpiler.passes.synthesis.SolovayKitaev"), C("qiskit.transpiler.passes.synthesis.solovay_kitaev_synthesis.SolovayKitaev")], False,
  argf={"omits": [{"name": "recursion_degree", "position": 0}]}))
L.append(bc("default_value_change", "call",
  "qs_decomposition defaults for opt_a1 and opt_a2 changed from True to None (2.2.0); None now lets the function pick the value that minimises CX count. Verified: at 1.4.3 the signature is (mat, opt_a1=True, opt_a2=True, ...); at 2.5.0 it is (mat, opt_a1=None, opt_a2=None, ...).",
  ["releasenotes/notes/2.2/improve-qsd-zxz-block-decomposition-73a1a9e155ccc809.yaml (2.2.0)", "releasenotes/notes/2.5/deprecation_15004-27fdb0281d08d502.yaml (2.5.0, deprecates setting opt_a1/opt_a2)", "source 1.4.3 qiskit/synthesis/unitary/qsd.py; 2.5.0 same file"],
  "To keep the old behaviour, pass opt_a1=True and opt_a2=True explicitly, as the note says. Setting them is deprecated in 2.5.0.",
  [T("qiskit.synthesis.qs_decomposition"), T("qiskit.synthesis.unitary.qsd.qs_decomposition")], False))
L.append(bc("default_value_change", "call",
  "Default idle_wires changed to \"auto\" for circuit drawers (2.0.0): with \"auto\", idle wires are hidden when the circuit has a layout. Verified: circuit_visualization.py reads config circuit_idle_wires with default \"auto\" at 2.5.0, and True at 1.4.3 (line 208). The parameter default None is unchanged in the signature.",
  [N+"closes_12361-d3ea2c442a4a74a7.yaml (2.0.0)", "source 1.4.3 qiskit/visualization/circuit/circuit_visualization.py:208; 2.5.0 same file:231"],
  "To keep the old behaviour, pass idle_wires=True explicitly, as the note says.",
  [T("qiskit.visualization.circuit_drawer"), T("qiskit.circuit.QuantumCircuit", "draw")], False,
  argf={"omits": [{"name": "idle_wires", "position": None}]}))
# ---- behaviour-only, signature unchanged ----
L.append(bc(None, "call",
  "ProductFormula and its subclasses (LieTrotter, SuzukiTrotter, QDrift): the atomic_evolution argument changed its signature. A custom atomic_evolution now takes an existing circuit and appends the evolution of the given Pauli to it, rather than returning a circuit (2.0.0, fixes_13858). Verified: wrap_custom_atomic_evolution in qiskit/synthesis/evolution/product_formula.py at 2.5.0 wraps the callable; the keyword-only atomic_evolution_sparse_observable was added.",
  [N+"fixes_13858-2dacfc0431c1a6ea.yaml (2.0.0)", "releasenotes/notes/1.3/product-formula-improvements-1bc40650151cf107.yaml (1.3, first change)", "source 2.5.0 qiskit/synthesis/evolution/product_formula.py"],
  "No before/after code is given. The client's custom atomic_evolution must be rewritten to take the circuit and append to it; the sources show the new call contract, not a migration example.",
  [C("qiskit.synthesis.ProductFormula"), C("qiskit.synthesis.LieTrotter"), C("qiskit.synthesis.SuzukiTrotter"), C("qiskit.synthesis.QDrift")], True,
  "No Before -> After example in the notes or tests; the new callable contract must be read from product_formula.py before any rewrite."))
L.append(bc(None, "call",
  "PadDynamicalDecoupling and PadDelay now need a target or durations: with neither set, the pass returns no duration and the padding cannot run (base_padding.py, 2.5.0 line 83). PadDelay gained a durations argument. Verified: PadDynamicalDecoupling signature unchanged; PadDelay gained durations=None in 2.5.0.",
  [N+"remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)", "source 2.5.0 qiskit/transpiler/passes/scheduling/padding/base_padding.py:83; pad_delay.py"],
  "Before: PadDynamicalDecoupling(dd_sequence=...) with no target. After: pass target=... or durations=... as the note says.",
  [C("qiskit.transpiler.passes.PadDynamicalDecoupling"), C("qiskit.transpiler.passes.PadDelay")]))
L.append(bc(None, "call",
  "QuantumCircuit.measure_active now names the classical register \"meas\" instead of \"measure\" (2.0.0), so code that looks the register up by name breaks. Verified: quantumcircuit.py at 1.4.3 creates the register with \"measure\" (line 3941); at 2.5.0 with \"meas\" (measure_active body).",
  [N+"closes_12345-2356fd2d919e3f4a.yaml (2.0.0)", "source 1.4.3 qiskit/circuit/quantumcircuit.py:3941; 2.5.0 quantumcircuit.py measure_active"],
  "Look up the register by its new name \"meas\" (or by index).",
  [C("qiskit.circuit.QuantumCircuit") if False else T("qiskit.circuit.QuantumCircuit", "measure_active")]))
L.append(bc(None, "call",
  "BlueprintCircuit.copy_empty_like now returns an empty QuantumCircuit instead of a BlueprintCircuit (2.0.0). copy() still returns a BlueprintCircuit. Verified: copy_empty_like in qiskit/circuit/library/blueprintcircuit.py at 2.5.0 (signature unchanged).",
  [N+"fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml (2.0.0)", "source 2.5.0 qiskit/circuit/library/blueprintcircuit.py:copy_empty_like"],
  "Use .copy() when a BlueprintCircuit is needed, as the note says.",
  [T("qiskit.circuit.library.BlueprintCircuit", "copy_empty_like")]))
L.append(bc(None, "call",
  "qpy.dump rejects QPY versions below QPY_COMPATIBILITY_VERSION, which rose from 10 to 13 (2.0.0). Only v13 and v14 can be written. Verified: qiskit/qpy/common.py at 1.4.3 has 10; at 2.5.0 it has 13; qpy/interface.py raises when version is outside the compatibility range.",
  [N+"qpy-missing-symengine-ee8265348c992ef3.yaml (2.0.0)", "source 2.5.0 qiskit/qpy/common.py:27, qiskit/qpy/interface.py:191"],
  "Drop an explicit version= below 13, or use v13 or v14.",
  [T("qiskit.qpy.dump")]))
# ---- environment / runtime requirements (not locatable) ----
L.append(bc(None, "environment",
  "Python 3.9 is no longer supported (2.3.0; deprecated in 2.1.0). Verified: requires-python is >=3.9 in pyproject.toml at 1.4.3 and >=3.10 at 2.5.0.",
  ["releasenotes/notes/2.3/drop-python3.9-6aedf82b4aa9ad54.yaml (2.3.0)", "releasenotes/notes/2.1/deprecate-3.9-b0c1d363a38cafbd.yaml (2.1.0)", "source pyproject.toml requires-python 1.4.3 vs 2.5.0"],
  "Run the client on Python 3.10 or newer.", None, True,
  "The client's runtime Python version must be checked and raised if it is 3.9."))
L.append(bc(None, "environment",
  "NumPy minimum raised to 2.0 (2.5.0 line). Verified: requirements.txt has numpy>=1.17 at 1.4.3 and numpy>=2.0 at 2.5.0.",
  ["releasenotes/notes/2.5/bump-numpy-1d0810023b17c90c.yaml (2.5.0)", "source requirements.txt 1.4.3 vs 2.5.0"],
  "Ensure the client's numpy constraint admits numpy 2.x.", None, True,
  "The client's numpy pin or constraint must be checked; it may need updating."))
L.append(bc(None, "environment",
  "sympy and symengine are no longer hard requirements, and python-dateutil is no longer a dependency (2.1.0). sympy is now optional and needed only for ParameterExpression.sympify, SparsePauliOp.simplify with parameterized coefficients, latex drawing and TemplateOptimization; symengine is needed only to load QPY v10-12 payloads. Verified: python-dateutil is listed in requirements.txt at 1.4.3 and absent at 2.5.0; sympy and symengine appear only in optional dependency groups at 2.5.0.",
  ["releasenotes/notes/2.1/no-sympy-19687d5ca814042c.yaml (2.1.0)", "releasenotes/notes/2.1/no-dateutil-ca2ca5f5a75fbb22.yaml (2.1.0)", "releasenotes/notes/2.1/parameter-expression-rs-6fddbb2556b7e1f7.yaml (2.1.0)", "releasenotes/notes/2.0/qpy-missing-symengine-ee8265348c992ef3.yaml (2.0.0)", "source requirements.txt and pyproject.toml 1.4.3 vs 2.5.0"],
  "If the client uses those features, install sympy, symengine or python-dateutil explicitly.", None, True,
  "Whether the client relies on these transitive dependencies is a client-side question."))

# ---- assign ids, validate, write ----
for i, e in enumerate(L):
    e["Id"] = i
ordered = []
for e in L:
    ordered.append({
        "Id": e["Id"],
        "Reference": e["Reference"],
        "BC_description": e["BC_description"],
        "bc_type": e["bc_type"],
        "Changed_object": e["Changed_object"],
        "Adaptation_method": e["Adaptation_method"],
        "RequireInfo": e["RequireInfo"],
        "RequireInfoFlag": e["RequireInfoFlag"],
    })
out = sys.argv[1]
with open(out, "w") as f:
    json.dump({"breaking_changes": ordered}, f, indent=2, ensure_ascii=False)
    f.write("\n")
print("wrote", len(ordered), "BCs to", out)
