"""Author the qiskit 1.2.0 -> 2.0.0 breaking-change list and verify every target against source.

Writes bc_candidate_list.json (everything considered) and bc_final_list.json (verified entries
only). Every target is checked with api_probe at both tags; `expect` says what the source must show:
  removed -> present at 1.2.0, absent at 2.0.0
  present -> present at both tags (signature / behaviour / default change)
"""
import json
import sys

sys.path.insert(0, "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/stage1__qiskit-1.2.0-2.0.0__r1/work")
import api_probe  # noqa: E402

WORK = "/home/usr/experiment-pybdupdater/runs/claude-haiku-5-5/stage1__qiskit-1.2.0-2.0.0__r1/work"
OLD, NEW = "1.2.0", "2.0.0"
RN = "releasenotes/notes/"
NOTE_PULSE = RN + "2.0/remove-pulse-eb43f66499092489.yaml"
TABLE_NOTE = RN + "1.3/deprecate-basic-simulator-configuration-9d782925196993e9.yaml"


def T(fqn, member=None, unc=False):
    t = {"fqn": fqn}
    if member:
        t["member"] = member
        if unc:
            t["uncertain"] = True
    return t


def BC(desc, refs, bc_type, otype, targets=None, args=None, adapt="", req=None, expect="removed", params=None):
    """One entry. expect and params are used only for verification and are stripped before writing.

    params: {fqn or "*": {"removed": [...], "added": [...], "default_change": {name: (old, new)}}}
    """
    co = {"type": otype}
    if targets is not None:
        co["targets"] = targets
    if args:
        co["argFilters"] = args
    return {
        "BC_description": desc,
        "Reference": refs,
        "bc_type": bc_type,
        "Changed_object": co,
        "Adaptation_method": adapt,
        "RequireInfoFlag": bool(req),
        "RequireInfo": req or "",
        "_expect": expect,
        "_params": params or {},
    }


ENTRIES = []
A = ENTRIES.append

# ---------------------------------------------------------------- Pulse removal (deprecated 1.3, removed 2.0)
A(BC(
    "Qiskit Pulse package removed: all of qiskit.pulse, pulse visualisation, ScheduleBlock support in QPY and "
    "pulse calibrations. Removed in 2.0.0 after deprecation in 1.3.0.",
    [NOTE_PULSE + " (2.0.0)", "releasenotes/notes/1.3/deprecate-pulse-package-07a621be1db7fa30.yaml (1.3)",
     "src 1.2.0: qiskit/pulse/ ; 2.0.0: absent (qiskit.pulse not bound in qiskit/__init__.py)"],
    None, "import", [T("qiskit.pulse")], None,
    "No in-release replacement. The note points to Qiskit Dynamics, whose migration was put on hold; pulse "
    "code must stay on Qiskit 1.x or be removed.",
    "No official migration: the fix depends on how the client used pulse. Source confirms removal; the "
    "replacement path (Qiskit Dynamics) is not in this tree."))

A(BC(
    "Pulse drawing removed: qiskit.visualization.pulse_drawer, pulse_drawer_v2 and the pulse_v2 package "
    "(2.0.0).",
    [NOTE_PULSE + " (2.0.0, upgrade_visualization)", "src 1.2.0 visualization/__init__ exports; 2.0.0 absent"],
    "method_removal", "reference",
    [T("qiskit.visualization.pulse_drawer"), T("qiskit.visualization.pulse_drawer_v2"),
     T("qiskit.visualization.pulse_v2")], None,
    "No replacement; delete the pulse drawing calls.",
    "No replacement exists in the 2.0.0 tree for pulse drawing."))

A(BC(
    "QuantumCircuit.calibrations attribute removed (pulse calibrations); the same attribute is removed from "
    "DAGCircuit and DAGDependency (2.0.0).",
    [NOTE_PULSE + " (2.0.0, upgrade_circuits)", RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml",
     "src 1.2.0: quantumcircuit.py calibrations property; 2.0.0 absent from quantumcircuit.py, dag_circuit.rs, "
     "dagdependency.py"],
    "field_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "calibrations", True), T("qiskit.dagcircuit.DAGCircuit", "calibrations", True),
     T("qiskit.dagcircuit.DAGDependency", "calibrations", True)], None,
    "Delete reads of .calibrations; no replacement (calibrations were pulse data).",
    "No replacement exists for pulse calibrations."))

A(BC(
    "QuantumCircuit.has_calibration_for and add_calibration, and DAGCircuit.has_calibration_for and "
    "add_calibration, removed with pulse calibrations (2.0.0).",
    [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)",
     "src 1.2.0: quantumcircuit.py has_calibration_for/add_calibration; 2.0.0 absent"],
    "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", "has_calibration_for", True),
     T("qiskit.circuit.QuantumCircuit", "add_calibration", True),
     T("qiskit.dagcircuit.DAGCircuit", "has_calibration_for", True),
     T("qiskit.dagcircuit.DAGCircuit", "add_calibration", True)], None,
    "Delete the calls; no replacement (pulse calibrations removed).",
    "No replacement exists for add_calibration / has_calibration_for."))

A(BC(
    "InstructionProperties.calibration property removed with pulse calibration support (2.0.0).",
    [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)",
     "src 1.2.0: transpiler/target.py InstructionProperties.calibration (property); 2.0.0 absent"],
    "field_removal", "reference", [T("qiskit.transpiler.InstructionProperties", "calibration", True)], None,
    "Delete reads of InstructionProperties.calibration; no replacement.",
    "No replacement exists for pulse calibration on InstructionProperties."))

A(BC(
    "Target.has_calibration, get_calibration, instruction_schedule_map and update_from_instruction_schedule_map "
    "removed (2.0.0): pulse calibration support in Target.",
    [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)",
     "src 1.2.0: transpiler/target.py Target methods; 2.0.0 absent"],
    "method_removal", "reference",
    [T("qiskit.transpiler.Target", "has_calibration", True), T("qiskit.transpiler.Target", "get_calibration", True),
     T("qiskit.transpiler.Target", "instruction_schedule_map", True),
     T("qiskit.transpiler.Target", "update_from_instruction_schedule_map", True)], None,
    "Delete the calls; no replacement (calibrations removed from Target).",
    "No replacement exists for these pulse calibration methods."))

A(BC(
    "InstructionProperties constructor argument `calibration` removed (2.0.0).",
    [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)",
     "src 1.2.0 InstructionProperties.__init__(duration, error, calibration); 2.0.0 (duration, error)"],
    "optional_param_removal", "call", [T("qiskit.transpiler.InstructionProperties", "__init__", True)], None,
    "Before: InstructionProperties(duration=d, error=e, calibration=c)\nAfter: InstructionProperties(duration=d, error=e)",
    None))

A(BC(
    "qiskit.transpiler.target.target_to_backend_properties function removed (2.0.0); it converted a Target to "
    "BackendProperties, a BackendV1 type that was removed.",
    [RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)",
     "src 1.2.0: transpiler/target.py:1456 def target_to_backend_properties; 2.0.0 absent"],
    "method_removal", "reference", [T("qiskit.transpiler.target.target_to_backend_properties")], None,
    "No replacement in the note. Callers that needed BackendProperties must not depend on it in 2.x.",
    "No replacement is named for target_to_backend_properties; the note's wording ('Target.target_to_backend_"
    "properties method') is inaccurate, the function is module-level."))

A(BC(
    "BackendV2 pulse-channel methods removed: instruction_schedule_map, drive_channel, measure_channel, "
    "acquire_channel and control_channel (2.0.0).",
    [RN + "2.0/remove-pulse-eb43f66499092489.yaml (2.0.0, upgrade_providers)",
     "src 1.2.0 providers/backend.py BackendV2 methods; 2.0.0 absent"],
    "method_removal", "reference",
    [T("qiskit.providers.BackendV2", m, True) for m in
     ("instruction_schedule_map", "drive_channel", "measure_channel", "acquire_channel", "control_channel")], None,
    "Before: backend.drive_channel(0)\nAfter: remove the call (no replacement; pulse channels no longer exist).",
    None))

A(BC(
    "GenericBackendV2 constructor arguments calibrate_instructions and pulse_channels removed (2.0.0).",
    [RN + "2.0/remove-pulse-generic-backendv2-738ad9f7ab64b8fd.yaml (2.0.0)",
     "src 1.2.0 GenericBackendV2.__init__ has calibrate_instructions, pulse_channels; 2.0.0 absent"],
    "optional_param_removal", "call", [T("qiskit.providers.fake_provider.GenericBackendV2", "__init__", True)], None,
    "Before: GenericBackendV2(n, calibrate_instructions=c, pulse_channels=True)\nAfter: GenericBackendV2(n)",
    None))

A(BC(
    "qiskit.compiler.schedule and sequence removed (pulse-based scheduling, deprecated 1.3), qiskit.compiler.assemble "
    "removed (Qobj workflow, deprecated 1.2), and the top-level aliases qiskit.schedule, qiskit.sequence and "
    "qiskit.assemble removed (2.0.0).",
    [RN + "2.0/remove-schedule-sequence-a6249577da8d1c86.yaml (2.0.0)",
     RN + "2.0/remove-assemble-2d5d9cea4ca504f5.yaml (2.0.0)",
     "src 1.2.0 qiskit/__init__ exports schedule/sequence/assemble; 2.0.0 absent"],
    "method_removal", "reference",
    [T("qiskit.compiler.schedule"), T("qiskit.compiler.sequence"), T("qiskit.compiler.assemble"),
     T("qiskit.schedule"), T("qiskit.sequence"), T("qiskit.assemble")], None,
    "assemble: remove it and pass circuits to backend.run() after transpile(). schedule/sequence: no replacement.",
    "schedule and sequence have no proposed alternative in the notes."))

A(BC(
    "qiskit.assembler module removed (assemble_circuits, assemble_schedules, disassemble, RunConfig; "
    "Qobj workflow) in 2.0.0.",
    [RN + "2.0/remove-assemble-2d5d9cea4ca504f5.yaml (2.0.0)", "src 1.2.0: qiskit/assembler/; 2.0.0 absent"],
    None, "import", [T("qiskit.assembler")], None,
    "Remove the assembler calls; transpile() and the primitives take circuits directly.",
    "The note gives no direct replacement for RunConfig or disassemble."))

A(BC(
    "qiskit.qobj module removed (Qobj classes, deprecated 1.2) in 2.0.0.",
    [RN + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)",
     RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)", "src 1.2.0: qiskit/qobj/; 2.0.0 absent"],
    None, "import", [T("qiskit.qobj")], None,
    "Qobj is obsolete in 2.x; the note says the transpile + primitives pipeline replaces it.",
    "The note gives no drop-in replacement for Qobj classes."))

A(BC(
    "qiskit.scheduler module removed (ScheduleConfig, schedule_circuit, the scheduling methods) in 2.0.0.",
    [RN + "2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml (2.0.0)",
     RN + "2.0/remove-pulse-eb43f66499092489.yaml (2.0.0)", "src 1.2.0: qiskit/scheduler/; 2.0.0 absent"],
    None, "import", [T("qiskit.scheduler")], None,
    "No replacement in the notes; scheduling in 2.x uses the *ScheduleAnalysis passes.",
    "No concrete migration for qiskit.scheduler in the notes."))

A(BC(
    "Pulse-based transpiler passes removed: PulseGates, ValidatePulseGates, RXCalibrationBuilder, "
    "RZXCalibrationBuilder, RZXCalibrationBuilderNoEcho, EchoRZXWeylDecomposition and NormalizeRXAngle (2.0.0). "
    "The qiskit.transpiler.passes.calibration module is removed with them.",
    [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)",
     "src 1.2.0: transpiler/passes/__init__.py exports; 2.0.0 absent. NormalizeRXAngle is spelled "
     "'NoramlizeRXAngle' in the note; the real name is NormalizeRXAngle (1.2.0 export)"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.PulseGates"), T("qiskit.transpiler.passes.ValidatePulseGates"),
     T("qiskit.transpiler.passes.RXCalibrationBuilder"), T("qiskit.transpiler.passes.RZXCalibrationBuilder"),
     T("qiskit.transpiler.passes.RZXCalibrationBuilderNoEcho"),
     T("qiskit.transpiler.passes.EchoRZXWeylDecomposition"), T("qiskit.transpiler.passes.NormalizeRXAngle"),
     T("qiskit.transpiler.passes.calibration")], None,
    "Delete the pass from the PassManager; no replacement (pulse-level passes).",
    "No replacement is named for these passes."))

A(BC(
    "qiskit.transpiler.passes.rzx_templates function removed (2.0.0), with the pulse calibration passes.",
    [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)",
     "src 1.2.0: transpiler/passes/calibration rzx_templates; 2.0.0 absent"],
    "method_removal", "reference", [T("qiskit.transpiler.passes.rzx_templates")], None,
    "No replacement.", "No replacement is named for rzx_templates."))

A(BC(
    "qiskit.qpy.binary_io.write_schedule_block removed: QPY no longer serialises ScheduleBlock programs (2.0.0).",
    [RN + "2.0/remove-pulse-qpy-07a96673c8f10e38.yaml (2.0.0)",
     "src 1.2.0 qpy/binary_io exports write_schedule_block; 2.0.0 absent"],
    "method_removal", "reference", [T("qiskit.qpy.binary_io.write_schedule_block")], None,
    "Loading still works (pulse gates load as opaque custom instructions); dumping ScheduleBlock raises.",
    "No replacement; ScheduleBlock payloads cannot be written in 2.x."))

# ---------------------------------------------------------------- Scheduling passes
A(BC(
    "Legacy scheduling passes removed (2.0.0), deprecated in 1.1: ASAPSchedule, ALAPSchedule and "
    "DynamicalDecoupling.",
    [RN + "2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml (2.0.0)",
     "src 1.2.0 transpiler/passes/__init__ exports; 2.0.0 absent"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.ASAPSchedule"), T("qiskit.transpiler.passes.ALAPSchedule"),
     T("qiskit.transpiler.passes.DynamicalDecoupling")], None,
    "Before: PassManager([ASAPSchedule(durations)])\nAfter: PassManager([ASAPScheduleAnalysis(durations)])  "
    "(ALAPSchedule -> ALAPScheduleAnalysis; DynamicalDecoupling -> PadDynamicalDecoupling(durations, dd_sequence))",
    None))

A(BC(
    "AlignMeasures pass removed (2.0.0), deprecated in 1.1.0.",
    [RN + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (2.0.0)",
     RN + "2.0/drop-legacy-scheduling-passes-ee1d593c41fe95c6.yaml (2.0.0)",
     "src 1.2.0 scheduling/alignments exports AlignMeasures; 2.0.0 absent"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.AlignMeasures"), T("qiskit.transpiler.passes.scheduling.AlignMeasures")], None,
    "Before: AlignMeasures(alignment=a)\nAfter: ConstrainedReschedule(acquire_alignment=a, target=target)",
    "The note names ConstrainedReschedule as the replacement but not the parameter mapping; "
    "alignment -> acquire_alignment is an inference and must be checked against the 1.2 AlignMeasures semantics."))

A(BC(
    "PadDelay constructor gains a `durations` argument (default None); without a target or durations the pass "
    "cannot compute instruction durations (2.0.0).",
    [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0, upgrade_transpiler)",
     "src 2.0.0 transpiler/passes/scheduling/padding/base_padding.py:80 'if not self.target and not "
     "self.durations: return None'"],
    "optional_param_addition", "call", [T("qiskit.transpiler.passes.PadDelay", "__init__", True)], None,
    "Before: PadDelay(target=t)\nAfter: PadDelay(target=t) or PadDelay(durations=d)",
    "The note says the pass 'will error' without target or durations; base_padding.py:80 returns None instead. "
    "The resulting behaviour (error or silent skip) is not confirmed from source.", expect="present"))

A(BC(
    "PadDynamicalDecoupling needs a target or durations to run (behaviour change, signature unchanged, 2.0.0).",
    [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0, upgrade_transpiler)",
     "src 1.2.0 and 2.0.0 PadDynamicalDecoupling.__init__ signature identical"],
    None, "call", [T("qiskit.transpiler.passes.PadDynamicalDecoupling", "__init__", True)], None,
    "Pass target= or durations= when constructing the pass.",
    "The note says the pass errors without them; the 2.0.0 body was checked only for the gate-support check at "
    "dynamical_decoupling.py:254. The requirement is not confirmed from source.", expect="present"))

A(BC(
    "CXCancellation pass removed (2.0.0), deprecated in favour of InverseCancellation.",
    [RN + "2.0/remove_cxcancellation_11937-1d225c4331b7b4e2.yaml (2.0.0)",
     "src 1.2.0 transpiler/passes/__init__ exports; 2.0.0 absent"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.CXCancellation"), T("qiskit.transpiler.passes.optimization.CXCancellation")], None,
    "Before: CXCancellation()\nAfter: InverseCancellation([CXGate()])  (the note says these are fully equivalent)",
    None))

A(BC(
    "ConvertConditionsToIfOps pass removed (2.0.0), after Instruction.condition was removed.",
    [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)",
     "src 1.2.0 transpiler/passes/utils exports; 2.0.0 absent"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.ConvertConditionsToIfOps"), T("qiskit.transpiler.passes.utils.ConvertConditionsToIfOps")],
    None, "No pass needed: express the condition directly with IfElseOp (qc.if_test(...)).", None))

A(BC(
    "StochasticSwap pass removed (2.0.0) and the built-in 'stochastic' routing plugin with it; deprecated in 1.3.0.",
    [RN + "2.0/remove-stochastic-swap-88e2d6be4c0d5713.yaml (2.0.0)",
     RN + "1.3/deprecate-StochasticSwap-451f46b273602b7b.yaml (1.3)",
     "src 1.2.0 transpiler/passes/routing StochasticSwap; 2.0.0 absent"],
    "class_removal", "reference",
    [T("qiskit.transpiler.passes.StochasticSwap"), T("qiskit.transpiler.passes.routing.StochasticSwap")], None,
    "Before: transpile(qc, routing_method=\"stochastic\", layout_method=\"dense\", ...)\nAfter: "
    "transpile(qc, routing_method=\"sabre\", layout_method=\"dense\", ...)  (the note keeps layout_method only in "
    "the 2.0 example; the 1.3 example switches it to 'sabre')",
    "Routing results differ; the note's example changes layout_method between two versions of the same note."))

# ---------------------------------------------------------------- Providers / BackendV1 / fakes
A(BC(
    "BackendV1 class removed (2.0.0), along with the providers.models module it used; BackendV1 inputs are no "
    "longer accepted by transpile, generate_preset_pass_manager, the primitives, or plot_gate_map and related "
    "visualisation helpers.",
    [RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)",
     TABLE_NOTE + " (1.3, BackendV1 -> BackendV2 table)", "src 1.2.0 providers/backend.py BackendV1; 2.0.0 absent"],
    "class_removal", "reference", [T("qiskit.providers.BackendV1"), T("qiskit.providers.backend.BackendV1")], None,
    "Before: backend.configuration().n_qubits / backend.configuration().basis_gates\nAfter: backend.num_qubits / "
    "backend.target.operation_names (see the BackendV1 -> BackendV2 table in the 1.3 note)", None))

A(BC(
    "BackendV2Converter, convert_to_target, BackendPropertyError and BackendConfigurationError removed (2.0.0): "
    "they belong to the removed BackendV1 model.",
    [RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)",
     "src 1.2.0 providers exports; 2.0.0 absent"],
    "class_removal", "reference",
    [T("qiskit.providers.BackendV2Converter"), T("qiskit.providers.BackendPropertyError"),
     T("qiskit.providers.BackendConfigurationError"), T("qiskit.providers.convert_to_target")], None,
    "No replacement; a BackendV1 backend cannot be converted in 2.x. Build a Target directly.",
    "The note names no replacement for BackendV2Converter or convert_to_target."))

A(BC(
    "qiskit.providers.models module removed (BackendConfiguration, BackendProperties, GateConfig, "
    "PulseDefaults, JobStatus, ...) in 2.0.0.",
    [RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0)", "src 1.2.0: qiskit/providers/models/; 2.0.0 absent"],
    None, "import", [T("qiskit.providers.models")], None,
    "Read the same information from BackendV2: backend.num_qubits, backend.target, backend.target.operation_names "
    "(1.3 note table).", None))

A(BC(
    "Provider and ProviderV1 abstract base classes removed (2.0.0); providers are plain collections of backends.",
    [RN + "2.0/remove_provider_abc-87b611c223311a40.yaml (2.0.0)",
     "src 1.2.0 providers/provider.py; 2.0.0 absent from qiskit.providers"],
    "class_removal", "reference", [T("qiskit.providers.Provider"), T("qiskit.providers.ProviderV1")], None,
    "Before: class MyProvider(ProviderV1)\nAfter: class MyProvider (drop the base); add get_backend(name=None, **kwargs) "
    "for compatibility as the note shows.", None))

A(BC(
    "All fake backends based on the deprecated BackendV1 removed from qiskit.providers.fake_provider (2.0.0): "
    "FakeBackend, FakePulseBackend, FakeQasmBackend, Fake1Q, FakeOpenPulse2Q, FakeOpenPulse3Q, Fake5QV1, "
    "Fake20QV1, Fake7QPulseV1, Fake27QPulseV1, Fake127QPulseV1 and the backends_v1 module.",
    [RN + "2.0/remove-fake-v1-backends-b66bc47886702904.yaml (2.0.0)",
     "src 1.2.0 fake_provider/__init__ exports (backends_v1); 2.0.0 absent"],
    "class_removal", "reference",
    [T("qiskit.providers.fake_provider.FakeBackend"), T("qiskit.providers.fake_provider.FakePulseBackend"),
     T("qiskit.providers.fake_provider.FakeQasmBackend"), T("qiskit.providers.fake_provider.Fake1Q"),
     T("qiskit.providers.fake_provider.FakeOpenPulse2Q"), T("qiskit.providers.fake_provider.FakeOpenPulse3Q"),
     T("qiskit.providers.fake_provider.Fake5QV1"), T("qiskit.providers.fake_provider.Fake20QV1"),
     T("qiskit.providers.fake_provider.Fake7QPulseV1"), T("qiskit.providers.fake_provider.Fake27QPulseV1"),
     T("qiskit.providers.fake_provider.Fake127QPulseV1"), T("qiskit.providers.fake_provider.backends_v1")], None,
    "Use GenericBackendV2 to build a simulated BackendV2 with the same qubit count, basis gates and coupling map; "
    "the note does not map each fake one-to-one.",
    "GenericBackendV2 is named as the replacement, but the note gives no per-fake mapping (qubits, basis, "
    "coupling map must be re-specified by the client)."))

A(BC(
    "BasicSimulator.configuration and BasicSimulator.run_experiment methods removed (2.0.0), deprecated in 1.3 and "
    "1.2 respectively.",
    [RN + "2.0/remove-backend-configuration-basic-simulator-cac1c2783a5a4e25.yaml (2.0.0)",
     TABLE_NOTE + " (1.3)", "src 1.2.0 providers/basic_provider BasicSimulator methods; 2.0.0 absent"],
    "method_removal", "reference",
    [T("qiskit.providers.basic_provider.BasicSimulator", "configuration", True),
     T("qiskit.providers.basic_provider.BasicSimulator", "run_experiment", True)], None,
    "Before: backend.configuration().n_qubits\nAfter: backend.num_qubits (BackendV2 table in the 1.3 note); "
    "run_experiment: call backend.run(circuits) instead.", None))

# ---------------------------------------------------------------- Primitives
A(BC(
    "Primitive V1 implementations removed (2.0.0): Estimator, Sampler, BackendEstimator and BackendSampler.",
    [RN + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)",
     "src 1.2.0 primitives/__init__ exports; 2.0.0 absent"],
    "class_removal", "reference",
    [T("qiskit.primitives.Estimator"), T("qiskit.primitives.Sampler"), T("qiskit.primitives.BackendEstimator"),
     T("qiskit.primitives.BackendSampler")], None,
    "Estimator -> StatevectorEstimator; Sampler -> StatevectorSampler; BackendEstimator -> BackendEstimatorV2; "
    "BackendSampler -> BackendSamplerV2 (all four exist at 2.0.0).",
    "The V2 primitives take PUBs and return a different result shape. The note does not give the V1->V2 call "
    "mapping, so each call site needs review."))

A(BC(
    "BaseEstimator and BaseSampler non-versioned aliases removed (2.0.0); the versioned BaseEstimatorV1 and "
    "BaseSamplerV1 remain.",
    [RN + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)",
     "src 1.2.0 primitives/__init__ and primitives/base exports; 2.0.0 absent"],
    "alias_removal", "reference",
    [T("qiskit.primitives.BaseEstimator"), T("qiskit.primitives.BaseSampler"),
     T("qiskit.primitives.base.BaseEstimator"), T("qiskit.primitives.base.BaseSampler")], None,
    "Before: from qiskit.primitives import BaseEstimator\nAfter: from qiskit.primitives import BaseEstimatorV1 "
    "(the note says to replace directly).", None))

A(BC(
    "Primitive utility functions init_circuit and init_observable removed (2.0.0).",
    [RN + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)",
     "src 1.2.0 primitives/utils.py; 2.0.0 absent"],
    "method_removal", "reference",
    [T("qiskit.primitives.utils.init_circuit"), T("qiskit.primitives.utils.init_observable")], None,
    "init_circuit(state) -> QuantumCircuit.initialize(...); init_observable(obs) -> SparsePauliOp(...) constructor "
    "(both as the note states).", None))

A(BC(
    "Primitive utility final_measurement_mapping removed (2.0.0).",
    [RN + "2.0/remove-v1-primitive-impl-65ef9518013a1778.yaml (2.0.0)",
     "src 1.2.0 primitives/utils.py; 2.0.0 absent"],
    "method_removal", "reference", [T("qiskit.primitives.utils.final_measurement_mapping")], None,
    "The note suggests QuantumCircuit.layout with SparsePauliOp.apply_layout (both exist at 2.0.0), or mthree's "
    "utility outside Qiskit.",
    "Two alternatives are named and their equivalence to the removed function is not verified."))

# ---------------------------------------------------------------- Result, QPY, mitigation
A(BC(
    "qiskit.result.mitigation module removed (LocalReadoutMitigator, CorrelatedReadoutMitigator, the base class "
    "and utilities), deprecated in 1.3.0.",
    [RN + "2.0/remove-result-mitigators-e9b97fb2f9349b1c.yaml (2.0.0)",
     RN + "1.3/deprecate-mitigation-f5f6ef3233b3d726.yaml (1.3)",
     "src 1.2.0 result/__init__ exports; 2.0.0 absent"],
    "class_removal", "reference",
    [T("qiskit.result.LocalReadoutMitigator"), T("qiskit.result.CorrelatedReadoutMitigator"),
     T("qiskit.result.BaseReadoutMitigator"), T("qiskit.result.mitigation")], None,
    "No Qiskit replacement; the note points to the external mthree package.",
    "Qiskit has no replacement; the note refers to qiskit-addon-mthree, which is outside this tree."))

A(BC(
    "MeasLevel and MeasReturnType moved from qiskit.qobj.utils to qiskit.result (2.0.0).",
    [RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0, upgrade_misc)",
     "src 2.0.0 result/models.py:21,28 defines MeasReturnType and MeasLevel"],
    "alias_removal", "import", [T("qiskit.qobj.utils")], None,
    "Before: from qiskit.qobj.utils import MeasLevel, MeasReturnType\nAfter: from qiskit.result import MeasLevel, "
    "MeasReturnType", None))

A(BC(
    "Result constructor arguments are keyword-only and qobj_id is no longer a named parameter (2.0.0); "
    "a qobj_id keyword still lands in the metadata.",
    [RN + "2.0/remove-backend-v1-et-al-cccd8f6b71a97ffc.yaml (2.0.0, upgrade_misc)",
     "src 1.2.0 result/result.py Result.__init__ positional; 2.0.0 result.py:44 '*' keyword-only marker"],
    None, "call", [T("qiskit.result.Result", "__init__", True)], None,
    "Before: Result('name', '1.0', 'qid', 'jid', True, [])\nAfter: Result(backend_name='name', backend_version='1.0', "
    "job_id='jid', success=True, results=[])", None, expect="present"))

A(BC(
    "qpy.dump default changed: use_symengine now defaults to False (2.0.0), so payloads are serialised without "
    "symengine by default.",
    [RN + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml (2.0.0)",
     "src 1.2.0 qpy/binary_io dump(use_symengine=True) -> 2.0.0 (use_symengine=False)"],
    "default_value_change", "call", [T("qiskit.qpy.dump")], {"omits": [{"name": "use_symengine", "position": 3}]},
    "Before: qpy.dump(circuits, f)\nAfter: qpy.dump(circuits, f, use_symengine=True) to keep the old default "
    "(symengine must be installed).",
    None, expect="present"))

A(BC(
    "qpy.dump emits QPY v13 by default and the minimum emitted version is 13 (2.0.0); payloads cannot be read by "
    "Qiskit releases older than 1.3.",
    [RN + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml (2.0.0, upgrade_qpy)",
     RN + "1.3/add-qpy-v13-3b22ae33045af6c1.yaml (1.3)"],
    None, "call", [T("qiskit.qpy.dump")], None,
    "To write for older readers, use Qiskit 1.x; version= cannot go below 13 in 2.x.", None, expect="present"))

A(BC(
    "Environment: symengine and sympy are no longer hard requirements. QPY v10-12 payloads need symengine "
    "(0.11 or 0.13); ParameterExpression.sympify, Operator.draw and array_to_latex raise MissingOptionalLibrary "
    "without sympy. Requirements cap symengine at <0.14.",
    [RN + "2.0/qpy-missing-symengine-ee8265348c992ef3.yaml (2.0.0)",
     "src 2.0.0 requirements.txt: symengine>=0.11,<0.14 (1.2.0: symengine>=0.11)"],
    None, "environment", None, None,
    "Install sympy (and symengine 0.11 or 0.13 for old QPY payloads) in the new environment.",
    None, expect="none"))

A(BC(
    "Environment: Qiskit 2.0 requires a 64-bit platform (Linux i686 and 32-bit Windows dropped) and Python >=3.9 "
    "(pyproject requires-python >=3.9; 1.2.0 >=3.8). Source builds need Rust >= 1.79 (the MSRV raised from 1.70).",
    [RN + "2.0/64-bit-only-4132f330ec7804b3.yaml (2.0.0)", RN + "2.0/bump-msrv-f655886d03b493f2.yaml (2.0.0)",
     "src pyproject.toml requires-python: 1.2.0 '>=3.8', 2.0.0 '>=3.9'"],
    None, "environment", None, None,
    "Use 64-bit Python 3.9 or newer; source builds need Rust 1.79 or newer.", None, expect="none"))

# ---------------------------------------------------------------- Circuit data model
A(BC(
    "Instruction and Gate attributes duration, unit and condition removed (2.0.0), deprecated in 1.3.0. "
    "QuantumCircuit.duration and DAGCircuit.duration are NOT removed (still present at 2.0.0).",
    [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0, upgrade_circuits)",
     RN + "1.3/deprecate-unit-duration-48b76c957bac5691.yaml (1.3)",
     RN + "2.0/extend-deprecation-duration-0221fcc9887ced0d.yaml (2.0.0)",
     "src 1.2.0 circuit/instruction.py; 2.0.0 absent. QuantumCircuit.duration/unit retained at 2.0.0"],
    "field_removal", "reference",
    [T("qiskit.circuit.Instruction", "duration", True), T("qiskit.circuit.Instruction", "unit", True),
     T("qiskit.circuit.Instruction", "condition", True), T("qiskit.circuit.Gate", "duration", True),
     T("qiskit.circuit.Gate", "unit", True), T("qiskit.circuit.Gate", "condition", True)], None,
    "Before: g = XGate(); g.duration = 100\nAfter: set the duration on the backend: "
    "target['x'][(q,)].duration = 100 (InstructionProperties.duration, in seconds).",
    None))

A(BC(
    "Instruction.c_if, Instruction.condition_bits and InstructionSet.c_if removed (2.0.0); classical control is "
    "IfElseOp only.",
    [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)",
     RN + "1.3/deprecate-condition_c_if-9548e5522814fe9c.yaml (1.3)",
     "src 1.2.0 circuit/instruction.py c_if, condition_bits; InstructionSet.c_if; 2.0.0 absent"],
    "method_removal", "reference",
    [T("qiskit.circuit.Instruction", "c_if", True), T("qiskit.circuit.Instruction", "condition_bits", True),
     T("qiskit.circuit.Gate", "c_if", True), T("qiskit.circuit.Gate", "condition_bits", True),
     T("qiskit.circuit.InstructionSet", "c_if", True)], None,
    "Before: qc.x(0).c_if(0, 1)\nAfter: with qc.if_test((qc.clbits[0], True)):\n    qc.x(0)  "
    "(qc.if_test exists at 2.0.0; the note's example uses 'expected.if_test' and 'qc.z(1.c_if(1, 0)' which are typos)",
    None))

A(BC(
    "Instruction and Gate __init__ duration= and unit= arguments removed (2.0.0).",
    [RN + "2.0/remove-deadweight-5d68e3fa42fc19bd.yaml (2.0.0)",
     "src 1.2.0 Instruction.__init__(name, num_qubits, num_clbits, params, duration=None, unit='dt', label=None); "
     "2.0.0 (name, num_qubits, num_clbits, params, label=None)"],
    "optional_param_removal", "call",
    [T("qiskit.circuit.Instruction", "__init__", True), T("qiskit.circuit.Gate", "__init__", True)], None,
    "Before: Instruction(name, n, c, params, duration=10, unit='dt')\nAfter: Instruction(name, n, c, params); set the "
    "duration on the Target.", None))

A(BC(
    "QuantumCircuit helper methods cast, cbit_argument_conversion, cls_instances, cls_prefix and "
    "qbit_argument_conversion removed (2.0.0): internal helpers, no replacement.",
    [RN + "2.0/remove-circuit-cruft-30740668cf2f04e0.yaml (2.0.0)",
     "src 1.2.0 quantumcircuit.py; 2.0.0 absent"],
    "method_removal", "reference",
    [T("qiskit.circuit.QuantumCircuit", m, True) for m in
     ("cast", "cbit_argument_conversion", "cls_instances", "cls_prefix", "qbit_argument_conversion")], None,
    "No replacement; the note says these were never public API.",
    "No replacement is provided by the note."))

A(BC(
    "qiskit.circuit.random_circuit and random_clifford_circuit no longer bound by qiskit.circuit (2.0.0); the "
    "functions still exist in qiskit.circuit.random. Not mentioned in the release notes; found by export diff.",
    ["src 1.2.0 qiskit/circuit/__init__.py exports random_circuit, random_clifford_circuit; 2.0.0 absent; "
     "qiskit/circuit/random/utils.py:298 random_clifford_circuit exists at 2.0.0"],
    "alias_removal", "reference",
    [T("qiskit.circuit.random_circuit"), T("qiskit.circuit.random_clifford_circuit")], None,
    "Before: from qiskit.circuit import random_circuit\nAfter: from qiskit.circuit.random import random_circuit",
    None))

A(BC(
    "Module-level mcrx, mcry and mcrz functions removed from qiskit.circuit.library.standard_gates "
    "(multi_control_rotation_gates module removed) (2.0.0). Not in the release notes; found by source diff. "
    "QuantumCircuit.mcrx/mcry/mcrz methods remain.",
    ["src 1.2.0 standard_gates/multi_control_rotation_gates.py:208 def mcrx; 2.0.0 file absent; "
     "2.0.0 quantumcircuit.py:4736 mcrx method"],
    "method_removal", "reference",
    [T("qiskit.circuit.library.standard_gates.mcrx"), T("qiskit.circuit.library.standard_gates.mcry"),
     T("qiskit.circuit.library.standard_gates.mcrz"),
     T("qiskit.circuit.library.standard_gates.multi_control_rotation_gates")], None,
    "Before: g = mcrx(theta, controls, target)\nAfter: qc.mcrx(theta, controls, target) appends to qc in place "
    "(same arguments, but a method and not a returned object).",
    "Return shape differs (the module function returned a circuit, the method appends); this is not confirmed "
    "from the 1.2.0 function body."))

A(BC(
    "qiskit.circuit.classicalfunction module removed (ClassicalFunction, BooleanExpression, classical_function), "
    "after its 1.4 deprecation, because it depended on tweedledum (2.0.0).",
    [RN + "2.0/remove_classical_function-7d9057bc5c77d268.yaml (2.0.0)",
     RN + "2.0/boolean_expression_update-39c19edbbe71ba0d.yaml (2.0.0)", "src 1.2.0 circuit/classicalfunction; 2.0.0 absent"],
    None, "import", [T("qiskit.circuit.classicalfunction")], None,
    "Before: PhaseOracle(expr, synthesizer=...)\nAfter: PhaseOracleGate(expr) or BitFlipOracleGate(...) "
    "(both exist at 2.0.0).", None))

A(BC(
    "PhaseOracle no longer accepts a `synthesizer` argument, and ClassicalFunction input is gone (2.0.0).",
    [RN + "2.0/boolean_expression_update-39c19edbbe71ba0d.yaml (2.0.0)",
     "src 1.2.0 PhaseOracle.__init__(expression, synthesizer=None, var_order=None); 2.0.0 (expression, var_order=None)"],
    "optional_param_removal", "call", [T("qiskit.circuit.library.PhaseOracle", "__init__", True)], None,
    "Before: PhaseOracle(expr, synthesizer=s)\nAfter: PhaseOracle(expr) (expression must be a string)", None))

A(BC(
    "qiskit.circuit.add_control.add_control function removed (2.0.0); it was internal, with fragile preconditions.",
    [RN + "2.0/private-add_control-2367872c0f7136c4.yaml (2.0.0)", "src 1.2.0 circuit/add_control.py; 2.0.0 absent"],
    "method_removal", "reference", [T("qiskit.circuit.add_control.add_control")], None,
    "Before: add_control(SomeGate(...), ...)\nAfter: SomeGate(...).control(...)  (Gate.control exists at 2.0.0)",
    None))

A(BC(
    "QuantumVolume generates different circuits for the same seed (2.0.0): it now uses a Rust random generator; "
    "signature unchanged.",
    [RN + "1.3/add-qv-function-a8990e248d5e7e1a.yaml (1.3, upgrade_circuits)",
     "src 1.2.0 circuit/library/quantum_volume.py Python RNG path; 2.0.0 uses qv_rs (Rust) for the unitaries"],
    None, "call", [T("qiskit.circuit.library.QuantumVolume", "__init__", True)], None,
    "To reproduce an old circuit, use the previous release with flatten=True, export with qpy.dump, and load it here "
    "(as the 1.3 note says).", None, expect="present"))

A(BC(
    "QuantumCircuit.measure_active names its classical register 'meas' instead of 'measure' (2.0.0).",
    [RN + "2.0/closes_12345-2356fd2d919e3f4a.yaml (2.0.0)",
     "src 1.2.0 quantumcircuit.py:3902 'measure'; 2.0.0 quantumcircuit.py:4062 'meas'"],
    None, "call", [T("qiskit.circuit.QuantumCircuit", "measure_active", True)], None,
    "Before: qc.cregs[-1].name == 'measure'\nAfter: qc.cregs[-1].name == 'meas'.", None, expect="present"))

A(BC(
    "BlueprintCircuit.copy_empty_like returns a plain QuantumCircuit instead of a BlueprintCircuit (2.0.0); "
    "copy() still returns a BlueprintCircuit. Applies to BlueprintCircuit and its direct and indirect subclasses.",
    [RN + "2.0/fix-blueprint-copy-empty-a35d6b01cf1edf62.yaml (2.0.0)",
     "src 1.2.0 circuit/library/blueprintcircuit.py:201; 2.0.0 blueprintcircuit.py:275 returns "
     "QuantumCircuit(*self.qregs, ...)"],
    None, "call", [T("qiskit.circuit.library.blueprintcircuit.BlueprintCircuit", "copy_empty_like", True)] +
    [T("qiskit.circuit.library." + n, "copy_empty_like", True) for n in (
        "EfficientSU2", "EvolvedOperatorAnsatz", "ExcitationPreserving", "FunctionalPauliRotations",
        "IntegerComparator", "LinearPauliRotations", "NLocal", "PauliFeatureMap", "PauliTwoDesign",
        "PiecewiseChebyshev", "PiecewiseLinearPauliRotations", "PiecewisePolynomialPauliRotations",
        "PolynomialPauliRotations", "QAOAAnsatz", "QFT", "RealAmplitudes", "TwoLocal", "WeightedAdder",
        "ZFeatureMap", "ZZFeatureMap")], None,
    "Code that calls blueprint-only methods on the result of copy_empty_like must change.", None, expect="present"))

A(BC(
    "DAGOpNode.op can no longer be mutated in place to change a DAG (1.3 note): DAG nodes returned from DAGCircuit "
    "are new objects, so `node.op = x` does not update the DAG.",
    [RN + "1.3/dag-oxide-60b3d7219cb21703.yaml (1.3, upgrade_transpiler)",
     RN + "1.2/fix-cu-rust-6464b6893ecca1b3.yaml (note on 1.2 mutation)",
     "src 1.2.0 and 2.0.0 crates/circuit/src/dag_node.rs set_op setter present in both"],
    None, "write", [T("qiskit.dagcircuit.DAGOpNode", "op", True)], None,
    "Before: for node in dag.op_nodes(): node.op = new_op\nAfter: for node in dag.op_nodes(): dag.substitute_node(node, new_op)",
    "The setter exists at 2.0.0, so the claim that writes no longer reach the DAG is taken from the note and not "
    "confirmed from the setter body."))

A(BC(
    "DAGOpNode constructor and DAGOpNode.from_instruction no longer accept the keyword-only `dag` argument (2.0.0).",
    [RN + "2.0/removal_13022-13f237b337e3d5fb.yaml (2.0.0)",
     "src 1.2.0 crates/circuit/src/dag_node.rs:78 signature (op, qargs=None, cargs=None, *, dag=None) and :131 "
     "from_instruction(..., *, dag=None, ...); 2.0.0 :122 and :222 without dag"],
    "optional_param_removal", "call",
    [T("qiskit.dagcircuit.DAGOpNode", "__init__", True), T("qiskit.dagcircuit.DAGOpNode", "from_instruction", True)],
    {"keywords": ["dag"]},
    "Before: DAGOpNode(op, qargs, cargs, dag=d)\nAfter: DAGOpNode(op, qargs, cargs)", None))

A(BC(
    "sort_key attribute removed from DAGOpNode, DAGInNode and DAGOutNode (2.0.0): the topological sort is internal "
    "to Rust. The base DAGNode has no sort_key in either tag.",
    [RN + "2.0/remove-deprecated-sort-key-8921c52db826c8ba.yaml (2.0.0)",
     "src 1.2.0 crates/circuit/src/dag_node.rs:72 (DAGOpNode), :425 (DAGInNode), :465 (DAGOutNode) pub sort_key; "
     "2.0.0 dag_node.rs struct fields have no sort_key"],
    "field_removal", "reference",
    [T("qiskit.dagcircuit.DAGOpNode", "sort_key", True), T("qiskit.dagcircuit.DAGInNode", "sort_key", True),
     T("qiskit.dagcircuit.DAGOutNode", "sort_key", True)], None,
    "Use the snippet in the note: rebuild the key from node.qargs/cargs and dag.find_bit(q).index.", None))

# ---------------------------------------------------------------- Transpiler and preset pass managers
A(BC(
    "transpile and generate_preset_pass_manager lose the deprecated keyword arguments instruction_durations, "
    "timing_constraints, backend_properties and inst_map (2.0.0). Deprecated in 1.3.",
    [RN + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (2.0.0)",
     RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)",
     RN + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)",
     "src 1.2.0 compiler/transpiler.py:transpile signature; 2.0.0 absent for these four"],
    "optional_param_removal", "call",
    [T("qiskit.transpile"), T("qiskit.compiler.transpile"), T("qiskit.transpiler.generate_preset_pass_manager")], None,
    "Before: transpile(qc, backend, instruction_durations=d, timing_constraints=t, backend_properties=p, inst_map=m)\n"
    "After: pass the same information through a Target: Target.from_configuration(..., instruction_durations=d, "
    "timing_constraints=t) (both still accepted there), with backend= or target= carrying the rest.",
    None))

A(BC(
    "transpile positional parameters are reordered (inst_map, backend_properties, instruction_durations, "
    "timing_constraints and others removed or moved) (2.0.0).",
    [RN + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (2.0.0)",
     "src 1.2.0 transpile(circuits, backend, basis_gates, inst_map, coupling_map, backend_properties, ..., "
     "approximation_degree, timing_constraints, seed_transpiler, optimization_level, ...); "
     "2.0.0 (circuits, backend, basis_gates, coupling_map, initial_layout, ...)"],
    "param_reordering", "call", [T("qiskit.transpile"), T("qiskit.compiler.transpile")], None,
    "Pass every argument after circuits by keyword.", None, expect="present"))

A(BC(
    "transpile default optimization_level changed from 1 to 2 when none is given (2.0.0 body; the 1.2 note also "
    "documents the change). Signature default stays None.",
    [RN + "1.2/default-level-2-generate-preset-passmanager-ec758ddc896ae2d6.yaml (in range, tag 1.2.x)",
     "src 1.2.0 compiler/transpiler.py:312 config.get('transpile_optimization_level', 1); "
     "2.0.0 compiler/transpiler.py:254 config.get('transpile_optimization_level', 2)"],
    None, "call", [T("qiskit.transpile"), T("qiskit.compiler.transpile")],
    {"omits": [{"name": "optimization_level", "position": 16}]},
    "Before: transpile(qc, backend)  (optimization_level 1)\nAfter: transpile(qc, backend, optimization_level=1) "
    "to keep the old default. Layout and discrete-basis results may change at level 2.",
    None, expect="present"))

A(BC(
    "transpile assumes qubits start in |0> (qubits_initially_zero=True default, 2.0.0; added in 1.3). Circuits "
    "relying on this differ with HLS or layout passes.",
    [RN + "1.3/hls-with-ancillas-d6792b41dfcf4aac.yaml (1.3, upgrade_transpiler)",
     "src 2.0.0 compiler/transpiler.py:60 qubits_initially_zero: bool = True"],
    None, "call", [T("qiskit.transpile"), T("qiskit.compiler.transpile")], None,
    "Before: transpile(qc)\nAfter: transpile(qc, qubits_initially_zero=False) if the input is not zero-initialised.",
    None, expect="present"))

A(BC(
    "PassManagerConfig and Target.from_configuration lose the inst_map and backend_properties arguments (2.0.0).",
    [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0)",
     RN + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)",
     "src 1.2.0 PassManagerConfig.__init__ and Target.from_configuration; 2.0.0 without inst_map, backend_properties"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.PassManagerConfig", "__init__", True), T("qiskit.transpiler.Target", "from_configuration", True)],
    None, "Pass the Target (target=) instead of backend_properties / inst_map.", None))

A(BC(
    "generate_routing_passmanager drops its backend_properties argument (2.0.0).",
    [RN + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)",
     "src 1.2.0 preset_passmanagers/common.py:273 backend_properties=None; 2.0.0 absent"],
    "optional_param_removal", "call", [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
    None, "Pass target= instead of backend_properties=.", None))

A(BC(
    "generate_routing_passmanager default seed_transpiler changed from None to -1 (2.0.0); VF2PostLayout no longer "
    "randomised by default.",
    [RN + "2.0/vf2-order-3ef2b4ca5ebd0588.yaml (2.0.0)",
     "src 1.2.0 common.py:273 seed_transpiler=None; 2.0.0 seed_transpiler=-1"],
    "default_value_change", "call",
    [T("qiskit.transpiler.preset_passmanagers.common.generate_routing_passmanager")],
    {"omits": [{"name": "seed_transpiler", "position": 5}]},
    "Before: generate_routing_passmanager(...)\nAfter: generate_routing_passmanager(..., seed_transpiler=None) to keep "
    "the old behaviour.", None, expect="present"))

A(BC(
    "generate_translation_passmanager drops its backend_props argument (2.0.0).",
    [RN + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)",
     "src 1.2.0 preset_passmanagers/common.py:407 backend_props=None; 2.0.0 absent"],
    "optional_param_removal", "call", [T("qiskit.transpiler.preset_passmanagers.common.generate_translation_passmanager")],
    None, "Pass target= instead of backend_props=.", None))

A(BC(
    "Layout and synthesis passes lose their backend-properties arguments (2.0.0): DenseLayout(backend_prop), "
    "VF2Layout(properties), VF2PostLayout(properties, coupling_map), UnitarySynthesis(backend_props).",
    [RN + "2.0/remove-backend-props-transpiler-64aa771784084313.yaml (2.0.0)",
     "src 1.2.0 passes/layout and synthesis __init__ signatures; 2.0.0 without these arguments"],
    "optional_param_removal", "call",
    [T("qiskit.transpiler.passes.DenseLayout", "__init__", True), T("qiskit.transpiler.passes.VF2Layout", "__init__", True),
     T("qiskit.transpiler.passes.VF2PostLayout", "__init__", True),
     T("qiskit.transpiler.passes.UnitarySynthesis", "__init__", True)], None,
    "Pass target= instead of the backend-properties argument.", None))

A(BC(
    "visualization timeline drawer requires a target: it raises VisualizationError when target is None (2.0.0).",
    [RN + "2.0/remove-pulse-calibrations-4486dc101b76ec51.yaml (2.0.0, upgrade_visualization)",
     "src 2.0.0 visualization/timeline/interface.py:379 raises when target is None; target param added to signature"],
    "optional_param_addition", "call",
    [T("qiskit.visualization.timeline_drawer"), T("qiskit.visualization.timeline.draw")],
    {"omits": [{"name": "target", "position": None}]},
    "Before: timeline_drawer(schedule)\nAfter: timeline_drawer(schedule, target=backend.target)",
    None, expect="present"))

A(BC(
    "ProductFormula atomic_evolution callable changed signature (2.0.0): it now takes the circuit to append to, "
    "(circuit, pauli_op, time), and appends in place instead of returning a circuit.",
    [RN + "2.0/fixes_13858-2dacfc0431c1a6ea.yaml (2.0.0, upgrade_synthesis)",
     RN + "1.3/product-formula-improvements-1bc40650151cf107.yaml (1.3)",
     "src 2.0.0 synthesis/evolution/product_formula.py:187 self.atomic_evolution(circuit, operator, time=1)"],
    None, "call",
    [T("qiskit.synthesis.evolution.ProductFormula", "__init__", True),
     T("qiskit.synthesis.evolution.LieTrotter", "__init__", True),
     T("qiskit.synthesis.evolution.SuzukiTrotter", "__init__", True),
     T("qiskit.synthesis.evolution.QDrift", "__init__", True)], None,
    "Before: def atomic_evolution(pauli_op, time): return circuit\nAfter: def atomic_evolution(evol_circuit, pauli_op, time): "
    "append to evol_circuit in place (no return).", None, expect="present"))

A(BC(
    "transpile raises ValueError for custom gate names passed in basis_gates (2.0.0; deprecated in 1.3).",
    [RN + "2.0/remove-deprecated-transpile-args-d6e212a659eec7cb.yaml (2.0.0)",
     RN + "1.3/deprecate-custom-basis-gates-transpile-e4b5893377f23acb.yaml (1.3)"],
    None, "call", [T("qiskit.transpile")], None,
    "Add custom gates through a Target (Target.from_configuration(custom_name_mapping=...)) instead of basis_gates.",
    "Only custom (non-standard) names in basis_gates raise; the note does not say how to detect them statically.",
    expect="present"))

# ---------------------------------------------------------------- Visualization and utils
A(BC(
    "circuit drawers' idle_wires default is now 'auto' (2.0.0): idle wires are hidden for circuits with a layout. "
    "The signature default stays None.",
    [RN + "2.0/closes_12361-d3ea2c442a4a74a7.yaml (2.0.0, upgrade_visualization)",
     "src 1.2.0 circuit_visualization.py:206 config default True; 2.0.0 :210 default 'auto'"],
    None, "call",
    [T("qiskit.visualization.circuit_drawer"), T("qiskit.circuit.QuantumCircuit", "draw", True)],
    {"omits": [{"name": "idle_wires", "position": None}]},
    "Before: circuit_drawer(qc, layout) shows every wire\nAfter: circuit_drawer(qc, idle_wires=True) to keep the old "
    "display.", None, expect="present"))

A(BC(
    "qiskit.utils.deprecate_function and deprecate_arguments decorators removed (2.0.0), deprecated since 0.24.",
    [RN + "2.0/deprecate_arguments_and_deprecate_function-5e19f6f049fa489c.yaml (2.0.0)",
     "src 1.2.0 utils/deprecation.py; 2.0.0 deprecate_func/deprecate_arg present, old names absent"],
    "method_removal", "reference",
    [T("qiskit.utils.deprecate_function"), T("qiskit.utils.deprecate_arguments"),
     T("qiskit.utils.deprecation.deprecate_function"), T("qiskit.utils.deprecation.deprecate_arguments")], None,
    "Before: @deprecate_function(msg)\nAfter: @deprecate_func(since=..., additional_msg=...) "
    "(deprecate_arg replaces @deprecate_arguments).", None))

# Parameter-level claims: (description substring, expect for the member, params spec). Applied in main().
PARAM_SPECS = [
    ("constructor argument `calibration` removed", "present", {"*": {"removed": ["calibration"]}}),
    ("GenericBackendV2 constructor arguments calibrate_instructions", "present",
     {"*": {"removed": ["calibrate_instructions", "pulse_channels"]}}),
    ("transpile and generate_preset_pass_manager lose the deprecated keyword arguments", "present",
     {"*": {"removed": ["instruction_durations", "timing_constraints", "backend_properties", "inst_map"]}}),
    ("PassManagerConfig and Target.from_configuration lose", "present",
     {"*": {"removed": ["inst_map", "backend_properties"]}}),
    ("generate_routing_passmanager drops its backend_properties argument", "present",
     {"*": {"removed": ["backend_properties"]}}),
    ("generate_translation_passmanager drops its backend_props argument", "present",
     {"*": {"removed": ["backend_props"]}}),
    ("Layout and synthesis passes lose their backend-properties arguments", "present", {
        "qiskit.transpiler.passes.DenseLayout": {"removed": ["backend_prop"]},
        "qiskit.transpiler.passes.VF2Layout": {"removed": ["properties"]},
        "qiskit.transpiler.passes.VF2PostLayout": {"removed": ["properties", "coupling_map"]},
        "qiskit.transpiler.passes.UnitarySynthesis": {"removed": ["backend_props"]},
    }),
    ("Instruction and Gate __init__ duration= and unit= arguments removed", "present",
     {"*": {"removed": ["duration", "unit"]}}),
    ("PhaseOracle no longer accepts a `synthesizer` argument", "present", {"*": {"removed": ["synthesizer"]}}),
    ("Result constructor arguments are keyword-only", "present", {"*": {"removed": ["qobj_id"]}}),
    ("qpy.dump default changed", "present",
     {"*": {"default_change": {"use_symengine": ("True", "False")}}}),
    ("generate_routing_passmanager default seed_transpiler changed", "present",
     {"*": {"default_change": {"seed_transpiler": ("None", "-1")}}}),
    ("visualization timeline drawer requires a target", "present", {"*": {"added": ["target"]}}),
    ("PadDelay constructor gains a `durations` argument", "present", {"*": {"added": ["durations"]}}),
    ("transpile assumes qubits start in |0>", "present", {"*": {"added": ["qubits_initially_zero"]}}),
    ("transpile positional parameters are reordered", "present", None),
    ("transpile default optimization_level changed", "present", None),
    ("PadDynamicalDecoupling needs a target or durations", "present", None),
]


def apply_param_specs(e):
    for key, expect, spec in PARAM_SPECS:
        if key in e["BC_description"]:
            e["_expect"] = expect
            e["_params"] = spec or {}
            return


# ----------------------------------------------------------------- Candidates examined and dropped
DROPPED = [
    ("Bit / Register can no longer be subclassed or instantiated",
     "release note 2.0 add-bit-register-rust; source contradicts: crates/circuit/src/bit.rs:149 and Register "
     "#[pyclass(subclass)] still allow subclassing at 2.0.0"),
    ("DAGCircuit.control_flow_op_nodes returns [] (no 1.2 source)",
     "method not present at 1.2.0 (no definition in qiskit/ or crates/ at tag 1.2.0), so not applicable to 1.2 clients"),
    ("QuantumCircuit.duration / QuantumCircuit.unit removal",
     "release note extend-deprecation-duration says not removed; source 2.0.0 keeps QuantumCircuit.duration/unit"),
    ("DAGCircuit.duration removal",
     "not removed in 2.0.0 (dag_circuit.rs keeps duration/unit); see extend-deprecation-duration note"),
    ("generate_pre_op_passmanager removal",
     "deprecated only; still exported from preset_passmanagers at 2.0.0"),
    ("MCMT removal (deprecated 2.0 note)",
     "still present at 2.0.0 (circuit/library/generalized_gates/mcmt.py); deprecation only"),
    ("default routing / translation stage name 'default' alias",
     "alias for the previous default; no call-level break (2.0 notes default-routing, default-translation-stage)"),
    ("cc-gate-fidelity thresholds (RemoveIdentityEquivalent, CommutationChecker)",
     "behaviour inside function bodies not compared; not located as a client call"),
    ("PauliEvolution sqrt(X) basis, LieTrotter wrapped gates (1.3)",
     "decomposition-level changes inside library bodies; not confirmed from the 1.2->2.0 bodies"),
    ("BackendSamplerV2 metadata no longer cleared (1.3)",
     "behaviour not confirmed from source"),
    ("ResetAfterMeasureSimplification uses IfElseOp",
     "internal rewrite, no client-visible signature change"),
    ("PassManager.run property_set keyword reserved (2.0 pass-call-as-passmanager)",
     "only reachable through custom PassManager subclasses; left for Stage 2"),
    ("HighLevelSynthesis layers / SolovayKitaev no longer raises",
     "behaviour inside bodies; SolovayKitaev change is a relaxation (raising -> no-op), not located"),
    ("Result positional arguments", "kept as entry 'Result constructor arguments are keyword-only'"),
    ("NoramlizeRXAngle (note typo)", "not a real name; NormalizeRXAngle used"),
    ("Target.calibration / Target.target_to_backend_properties (as worded in the note)",
     "calibration is InstructionProperties.calibration; target_to_backend_properties is a module function"),
]


def status(x, member):
    """present | absent | manual, for one probe result (inherited members count as present)."""
    if not isinstance(x, dict):
        return "absent"
    f = x.get("found")
    if not member:
        if f is True or f == "getattr" or f == "dir-only":
            return "present"
        return "absent" if f is False else "manual"
    m = x.get("member") or x.get("member_probe")
    if isinstance(m, dict):
        if m.get("found") is True:
            return "present"
        if m.get("unresolved"):
            return "manual"  # a base class lives outside the parsed package (e.g. Rust)
        return "absent"
    # no Python class body to read: Rust-backed (re-exported assignment) or unresolved name
    if f is False:
        return "absent"
    return "manual"


def params_of(x, member):
    """Signature list [[name, default-or-None, ...], ...] for a probe result."""
    if member == "__init__":
        return x.get("init_sig") or (x.get("member") or {}).get("sig") or []
    if member:
        return (x.get("member") or {}).get("sig") or []
    return x.get("sig") or []


def check_params(t, spec_all, spec_fqn):
    """Verify parameter-level claims for one target. Returns (verdict, detail)."""
    spec = spec_fqn if spec_fqn is not None else spec_all
    if not spec:
        return "ok", "no parameter claims"
    member = t.get("member")
    old = params_of(api_probe.probe(OLD, t["fqn"], member), member)
    new = params_of(api_probe.probe(NEW, t["fqn"], member), member)
    if not old and not new:
        return "manual", "no signature found at either tag"
    od = {a[0]: (a[1] if len(a) > 1 else None) for a in old}
    nd = {a[0]: (a[1] if len(a) > 1 else None) for a in new}
    bad = []
    for name in spec.get("removed", []):
        if not (name in od and name not in nd):
            bad.append(f"{name} should be removed (old has={name in od}, new has={name in nd})")
    for name in spec.get("added", []):
        if not (name not in od and name in nd):
            bad.append(f"{name} should be added (old has={name in od}, new has={name in nd})")
    for name, (old_default, new_default) in spec.get("default_change", {}).items():
        if not (name in od and name in nd and od[name] == old_default and nd[name] == new_default):
            bad.append(f"{name} default {od.get(name)!r}->{nd.get(name)!r}, expected {old_default!r}->{new_default!r}")
    if bad:
        return "mismatch", "; ".join(bad)
    return "ok", "signature checks pass"


def check_target(t, expect, params_spec=None):
    member = t.get("member")
    o = status(api_probe.probe(OLD, t["fqn"], member), member)
    n = status(api_probe.probe(NEW, t["fqn"], member), member)
    if expect == "removed":
        if o == "present" and n == "absent":
            verdict, detail = "ok", f"old={o} new={n}"
        elif "manual" in (o, n):
            verdict, detail = "manual", f"old={o} new={n}"
        else:
            return "mismatch", f"expected removed: old={o} new={n}"
    elif expect == "present":
        if o == "present" and n == "present":
            verdict, detail = "ok", f"old={o} new={n}"
        elif "manual" in (o, n):
            verdict, detail = "manual", f"old={o} new={n}"
        else:
            return "mismatch", f"expected present: old={o} new={n}"
    else:
        return "ok", "no member claims"
    if params_spec is not None:
        pv, pd = check_params(t, params_spec.get("*"), params_spec.get(t["fqn"]))
        if pv == "mismatch":
            return "mismatch", detail + " | " + pd
        if pv == "manual":
            return "manual", detail + " | " + pd
        detail += " | " + pd
    return verdict, detail


def main():
    cands, finals, problems, manual = [], [], [], []
    next_id = 0
    for e in ENTRIES:
        apply_param_specs(e)
        expect = e.pop("_expect")
        params_spec = e.pop("_params")
        keep = True
        for t in e["Changed_object"].get("targets", []) or []:
            verdict, detail = check_target(t, expect, params_spec or None)
            label = f"{t['fqn']}#{t['member']}" if t.get("member") else t["fqn"]
            if verdict == "mismatch":
                keep = False
                problems.append(f"MISMATCH {label}: {detail}")
            elif verdict == "manual":
                manual.append(f"BC{next_id} {label}: {detail}")
        e["Id"] = next_id
        next_id += 1
        cands.append({k: v for k, v in e.items() if not k.startswith("_")})
        if keep:
            finals.append({k: v for k, v in e.items() if not k.startswith("_")})
    # keep the schema key order
    order = ["Id", "BC_description", "Reference", "bc_type", "Changed_object", "Adaptation_method", "RequireInfoFlag", "RequireInfo"]
    def ordered(d):
        return {k: d[k] for k in order}
    cands = [ordered(c) for c in cands]
    finals = [ordered(f) for f in finals]
    # ids in the final list are re-sequenced from 0
    for i, f in enumerate(finals):
        f["Id"] = i
    with open(f"{WORK}/bc_candidate_list.json", "w") as fh:
        json.dump({"breaking_changes": cands}, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    with open(f"{WORK}/bc_final_list.json", "w") as fh:
        json.dump({"breaking_changes": finals}, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    with open(f"{WORK}/verification_log.txt", "w") as fh:
        fh.write("MISMATCH (entry dropped from final list):\n" + "\n".join(problems) + "\n")
        fh.write("\nMANUAL (probe cannot read the member: Rust-backed or re-exported assignment; checked by reading source):\n")
        fh.write("\n".join(manual) + "\n")
    print(f"entries={len(ENTRIES)} final={len(finals)} mismatches={len(problems)} manual_targets={len(manual)}")
    for p in problems:
        print("MISMATCH", p)


if __name__ == "__main__":
    main()
